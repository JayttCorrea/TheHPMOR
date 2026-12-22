"""Make the Chapter 78 camouflage uniform on Child Base v3.

  blender --background "../child-base/Child Base v3.blend" --python build.py -- Uniform.blend

The shirt and trousers are cut from the body's own faces, loosened, then draped once with
Blender's cloth simulation. The settled shape is kept as a normal mesh.
"""
import bpy, bmesh, sys, os, json, math
from math import sin, cos, pi, radians
from mathutils import Vector, Matrix, noise
from mathutils.bvhtree import BVHTree
out = sys.argv[sys.argv.index('--') + 1]
SC = 1.055215                                  # the base is modelled 1.8 units tall, then scaled
def norm(p): return Vector(p) / SC + Vector((0, 0, .9))
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
scene = bpy.context.scene; body = bpy.data.objects['Body']
GROUND, BELT_Z = -.95, .012                    # belt height, world
uniform = bpy.data.collections.new('Uniform'); scene.collection.children.link(uniform)
def add(name, verts, faces, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in verts], [], faces); m.validate()
    b = bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b, faces=b.faces[:]); b.to_mesh(m); b.free()
    for f in m.polygons: f.use_smooth = smooth
    o = bpy.data.objects.new(name, m); uniform.objects.link(o); return o
def evaluated(o):
    d = bpy.context.evaluated_depsgraph_get(); return bpy.data.meshes.new_from_object(o.evaluated_get(d), depsgraph=d)
def grid(rows, closed=True, base=0):           # quads between equal rows
    n = len(rows[0]); w = n if closed else n - 1
    return [(base + r * n + k, base + r * n + (k + 1) % n, base + (r + 1) * n + (k + 1) % n, base + (r + 1) * n + k) for r in range(len(rows) - 1) for k in range(w)]

# ------------------------------------------------------------------ boots: stacked outlines
TURN = 24
def outline(z, w, front, back, a, grow=0):
    s, c = sin(a), cos(a); w += grow; long_ = (front if c > 0 else back) + grow
    x = w * (abs(s) ** .72 if c > 0 and front > .12 else abs(s) ** .92) * (1 if s >= 0 else -1)
    y = .045 - long_ * c
    return Vector((.133 + x + (.045 - y) * .13, y, GROUND + z))
BOOT = [  # height, half width, length to the front and to the back of the ankle
    (.024,.073,.229,.077), (.045,.077,.233,.080), (.072,.078,.229,.081), (.096,.074,.210,.080), (.114,.067,.180,.078), (.128,.061,.146,.076),
    (.143,.058,.112,.074), (.162,.057,.088,.072), (.188,.058,.076,.070), (.216,.061,.072,.070), (.246,.066,.073,.072), (.268,.069,.075,.074)]
SOLE = [(0,.076,.234,.081), (.010,.081,.240,.086), (.026,.081,.240,.086), (.030,.077,.235,.082)]
angles = [2 * pi * k / TURN for k in range(TURN)]
def both(rows_of):                             # left side, then its mirror image
    left = [p for r in rows_of for p in r]; return left + [Vector((-p.x, p.y, p.z)) for p in left]
rows = [[outline(*b, a) for a in angles] for b in BOOT]
boots = add('Boots', both(rows), grid(rows) + grid(rows, base=len(rows) * TURN))
rows = [[outline(*b, a) for a in angles] for b in SOLE]
for r in (0, 1):
    for p in rows[r]: p.z += .012 * ease((p.y + .055) / .02) * ease((.050 - p.y) / .015)   # arch in front of the heel
n = len(rows) * TURN; cap = [tuple(range(TURN)), tuple(range(n, n + TURN))]
def capped(base, row):                         # close an outline with quads across the foot
    i = base + row * TURN; h = TURN // 2
    return [(i + k, i + k + 1, i + (TURN - k - 1), i + (TURN - k) % TURN) for k in range(1, h - 1)] + [(i, i + 1, i + TURN - 1), (i + h - 1, i + h, i + h + 1)]
soles = add('Soles', both(rows), grid(rows) + grid(rows, base=n) + capped(0, 0) + capped(n, 0) )

# ------------------------------------------------------------------ cut the cloth from the body
E, W, S = Vector((.321,.029,1.023)), Vector((.455,-.031,.84)), Vector((.19,.024,1.21))
def arm_t(p):                                  # 0 at the shoulder, 1 elbow, 2 wrist
    a = Vector((abs(p.x), p.y, p.z)); u = (a - E).dot(W - E) / (W - E).length_squared
    return 1 + u if u > 0 else max(0, (a - S).dot(E - S) / (E - S).length_squared)
def cut(name, keep):
    m = body.data; pts = [norm(v.co) for v in m.vertices]
    faces = [f.vertices[:] for f in m.polygons if all(keep(pts[v]) for v in f.vertices)]
    used = sorted({v for f in faces for v in f}); at = {v: i for i, v in enumerate(used)}
    return add(name, [m.vertices[v].co for v in used], [[at[v] for v in f] for f in faces])
def boundary(m):                               # open edges as separate loops
    b = bmesh.new(); b.from_mesh(m); b.edges.index_update(); left = {e for e in b.edges if e.is_boundary}; loops = []
    while left:
        e = min(left, key=lambda q: q.index); left.discard(e); loop = [e.verts[0].index, e.verts[1].index]; v = e.verts[1]
        while True:
            nxt = next((k for k in v.link_edges if k in left), None)
            if not nxt: break
            left.discard(nxt); v = nxt.other_vert(v)
            if v.index != loop[0]: loop.append(v.index)
        loops.append(loop)
    b.free(); return loops
def subdivide(o):
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = 1; s.boundary_smooth = 'ALL'
    m = evaluated(o); o.modifiers.remove(s); m.name = o.data.name; o.data = m; return o
def push(o, amount):                           # move out along the body's normals
    m = o.data; nm = [v.normal.copy() for v in m.vertices]
    for v, q in zip(m.vertices, nm): v.co += q * amount(norm(v.co))

shirt = cut('Shirt', lambda p: (arm_t(p) < 2.0 and p.z > .7) if abs(p.x) > .24 else .74 < p.z < 1.315)
m = shirt.data; hem = min(boundary(m), key=lambda l: sum(m.vertices[i].co.z for i in l) / len(l))
pts = [v.co.copy() for v in m.vertices]; faces = [f.vertices[:] for f in m.polygons]; last = hem
for drop, flare in ((.022, .005), (.045, .008)):  # the shirt tail, below the hips
    new = []
    for i in hem:
        p = pts[i]; d = Vector((p.x, p.y - .012, 0)).normalized(); new.append(len(pts)); pts.append(p + d * flare - Vector((0, 0, drop)))
    faces += [(last[k], last[(k + 1) % len(hem)], new[(k + 1) % len(hem)], new[k]) for k in range(len(hem))]; last = new
bpy.data.objects.remove(shirt); shirt = add('Shirt', pts, faces)
HEM = min(v.co.z for v in shirt.data.vertices)
belt_n = BELT_Z / SC + .9
def loose_shirt(p):
    if abs(p.x) > .2 and arm_t(p) > .1: t = arm_t(p); return .012 + .012 * ease(t / .5) - .012 * ease((t - 1.6) / .3)
    z = p.z; return .010 + .016 * ease((1.27 - z) / .08) - .018 * ease(1 - abs(z - belt_n) / .06) + .004 * ease((belt_n - z) / .1)
push(shirt, loose_shirt)

trousers = cut('Trousers', lambda p: abs(p.x) < .235 and .18 < p.z < .96)
def loose_legs(p):
    if p.z > .68: return .008
    return .008 + .020 * ease((.68 - p.z) / .15) - .026 * ease((.300 - p.z) / .040)
push(trousers, loose_legs)

# ------------------------------------------------------------------ drape
def collider(name, o, thick):
    c = bpy.data.objects.new(name, evaluated(o)); scene.collection.objects.link(c); c.modifiers.new('c', 'COLLISION')
    c.collision.thickness_outer = thick; c.collision.cloth_friction = 8; return c
bare = body.modifiers['Outline']; bare.show_viewport = False
fine_ = next(q for q in body.modifiers if q.type == 'SUBSURF'); level, fine_.levels = fine_.levels, 1   # a lighter body is enough to collide with
solid = [collider('c1', body, .004)]; bare.show_viewport = True; fine_.levels = level
KEEP = os.environ.get('DRAPE'); ONLY = os.environ.get('ONLY')   # optional: store settled shapes, simulate just one
def drape(o, held, extra, frames, **set_):
    """Simulate a finer copy, then return the settled positions to the cleaner mesh."""
    subdivide(o); saved = f'{KEEP}/{o.name}.json' if KEEP else None
    if ONLY and ONLY != o.name: return
    if saved and not ONLY:
        for v, q in zip(o.data.vertices, json.load(open(saved)), strict=True): v.co = q
        return
    fine = o.copy(); fine.data = o.data.copy(); scene.collection.objects.link(fine); subdivide(fine)
    g = fine.vertex_groups.new(name='held')
    for v in fine.data.vertices: g.add([v.index], held(norm(v.co)), 'REPLACE')
    c = fine.modifiers.new('Cloth', 'CLOTH'); s = c.settings
    s.quality = 7; s.mass = .25; s.air_damping = 2; s.vertex_group_mass = 'held'; s.pin_stiffness = 5
    s.tension_stiffness = s.compression_stiffness = 25; s.shear_stiffness = 12; s.bending_stiffness = 2.5
    s.shrink_min = -extra                      # negative shrink = spare cloth, which makes the folds
    for k, v in set_.items(): setattr(s, k, v)
    q = c.collision_settings; q.collision_quality = 3; q.distance_min = .004; q.use_self_collision = True; q.self_distance_min = .004
    c.point_cache.frame_start, c.point_cache.frame_end = 1, frames
    scene.frame_start, scene.frame_end = 1, frames
    for f in range(1, frames + 1): scene.frame_set(f); bpy.context.view_layer.update()
    m = evaluated(fine); fast = max((a.co - b.co).length for a, b in zip(m.vertices, fine.data.vertices))
    print('CHECK', o.name, 'drape moved up to %.3f' % fast, 'verts', len(m.vertices))
    for v in o.data.vertices: v.co = m.vertices[v.index].co
    bpy.data.objects.remove(fine); scene.frame_set(1)
    if saved: json.dump([tuple(v.co) for v in o.data.vertices], open(saved, 'w'))
def hold_shirt(p):
    if abs(p.x) > .24 and p.z > .7: return ease((arm_t(p) - 1.78) / .08)
    return max(ease((p.z - 1.262) / .025), ease(1.6 - abs(p.z - belt_n) / .012), .35 * ease((.80 - p.z) / .06))   # the tail hangs almost as cut
def hold_legs(p): return max(ease((p.z - .86) / .03), ease((.262 - p.z) / .012))
solid.append(collider('c2', trousers, .003)); solid[1].modifiers['c'].show_viewport = True
drape(shirt, hold_shirt, .05, 45)
bpy.data.objects.remove(solid.pop())           # the trousers only collide with the body
drape(trousers, hold_legs, .05, 45)
for c in solid: bpy.data.objects.remove(c)
if ONLY: sys.exit()
def untangle(o):                               # relax the few spots where the cloth crosses itself
    b = bmesh.new(); b.from_mesh(o.data)
    for n in range(80):
        b.faces.ensure_lookup_table(); t = BVHTree.FromBMesh(b)
        bad = {v for i, j in t.overlap(t) if not set(b.faces[i].verts) & set(b.faces[j].verts) for k in (i, j) for v in b.faces[k].verts}
        if not bad: break
        bad |= {e.other_vert(v) for v in bad for e in v.link_edges}
        new = {v: v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges), .5) for v in bad if not v.is_boundary}
        for v, p in new.items(): v.co = p
    print('CHECK', o.name, 'untangled in', n, 'steps'); b.to_mesh(o.data); b.free(); o.data.update()
for o in (shirt, trousers): untangle(o)
PATCH = .086, .281, .104                       # army patch: sideways, height, diameter
FOLD = .55                                     # how strongly folds are shaded
# ------------------------------------------------------------------ sewn parts, fitted on the settled cloth
def surface(o):
    s = o.modifiers.new('s', 'SUBSURF'); s.levels = 1; m = evaluated(o); o.modifiers.remove(s)
    t = BVHTree.FromPolygons([v.co.copy() for v in m.vertices], [f.vertices[:] for f in m.polygons]); return t
on_shirt, on_legs = surface(shirt), surface(trousers)
def even(a, times, closed):                    # smooth a row of numbers but never cut into the cloth
    low = list(a); n = len(a)
    for _ in range(times): a = [(a[(k - 1) % n] + 2 * a[k] + a[(k + 1) % n]) / 4 if closed or 0 < k < n - 1 else a[k] for k in range(n)]
    lift = max(0, max(l - x for l, x in zip(low, a))); return [x + min(lift, .010) for x in a]
def band(name, tree, centre, axis, height, offset, reach, turns=40, times=6):
    """closed strap around a limb or the waist; returns the object and its outer middle line"""
    axis = Vector(axis).normalized(); side = Vector((0, -1, 0)); side = (side - axis * side.dot(axis)).normalized(); other = axis.cross(side)
    dirs = [side * cos(2 * pi * k / turns) + other * sin(2 * pi * k / turns) for k in range(turns)]; radii = []
    for h in (-.5, 0, .5):
        c = Vector(centre) + axis * height * h; row = []
        for d in dirs:
            hit = tree.ray_cast(c + d * reach, -d, reach)[0]; row.append((hit - c).length if hit else None)
        row = [r if r else sum(filter(None, row)) / len([*filter(None, row)]) for r in row]; radii.append(row)
    r = even([max(q) for q in zip(*radii)], times, True)
    prof = [(-.5, -.006), (-.5, offset * .8), (-.42, offset), (.42, offset), (.5, offset * .8), (.5, -.006)]
    rows = [[Vector(centre) + axis * height * h + d * (q + g) for d, q in zip(dirs, r)] for h, g in prof]
    o = add(name, [p for row in rows for p in row], grid(rows)); return o, [Vector(centre) + d * (q + offset) for d, q in zip(dirs, r)]
def panel(name, tree, centre, right, up, w, h, lift, nu=6, nv=6, point=0, disc=False):
    """flat piece laid on the cloth: pocket, flap, button strip or badge, with its edge tucked down"""
    right, up = Vector(right).normalized(), Vector(up).normalized(); inward = up.cross(right).normalized() * -1
    if inward.dot(Vector(tree.find_nearest(Vector(centre))[0]) - Vector(centre)) < 0: inward = -inward
    pts, depth = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            u, v = 2 * i / nu - 1, 2 * j / nv - 1
            if disc: u, v = u * (1 - v * v / 2) ** .5, v * (1 - u * u / 2) ** .5
            p = Vector(centre) + right * u * w / 2 + up * (v * h / 2 - (point * (1 - abs(u)) * (1 - v) / 2))
            hit = tree.ray_cast(p - inward * .08, inward, .25); pts.append(p); depth.append((hit[0] - p).dot(inward) if hit[0] else None)
    ok = [x for x in depth if x is not None]; depth = [x if x is not None else sum(ok) / len(ok) for x in depth]
    W = nu + 1; soft = list(depth)
    for _ in range(3): soft = [sum(q) / len(q) for q in ([soft[b * W + a] for a in range(max(0, i - 1), min(nu, i + 1) + 1) for b in range(max(0, j - 1), min(nv, j + 1) + 1)] for j in range(nv + 1) for i in range(W))]
    depth = [min(a, b + .003) for a, b in zip(soft, depth)]
    top = [p + inward * (x - lift) for p, x in zip(pts, depth)]
    faces = [(j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i) for j in range(nv) for i in range(nu)]
    rim = [*range(W), *[j * W + nu for j in range(1, nv + 1)], *[nv * W + i for i in range(nu - 1, -1, -1)], *[j * W for j in range(nv - 1, 0, -1)]]
    n = len(top); low = [pts[i] + inward * (depth[i] + .005) for i in rim]
    faces += [(rim[(k + 1) % len(rim)], rim[k], n + k, n + (k + 1) % len(rim)) for k in range(len(rim))]
    o = add(name, top + low, faces); uv = o.data.uv_layers.new(name='UVMap')
    flat = [((i / nu), (j / nv)) for j in range(nv + 1) for i in range(W)]
    if disc:
        flat = []
        for j in range(nv + 1):
            for i in range(W): u, v = 2 * i / nu - 1, 2 * j / nv - 1; flat.append((.5 + .5 * u * (1 - v * v / 2) ** .5, .5 + .5 * v * (1 - u * u / 2) ** .5))
    flat += [flat[i] for i in rim]
    for l in o.data.loops: uv.data[l.index].uv = flat[l.vertex_index]
    return o, inward
def button(name, p, out, r=.0068, thick=.004):
    out = Vector(out).normalized(); a = out.orthogonal().normalized(); b_ = out.cross(a); n = 12
    rows = [[Vector(p) + out * h + (a * cos(2 * pi * k / n) + b_ * sin(2 * pi * k / n)) * r * g for k in range(n)] for h, g in ((-.003, 1), (thick * .7, 1), (thick, .8), (thick * .75, .45))]
    return add(name, [q for row in rows for q in row], grid(rows) + [tuple(range(3 * n, 4 * n))])
def tube(path, r, n=6):
    rows = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized(); a = t.orthogonal().normalized() if abs(t.z) > .9 else t.cross(Vector((0, 0, 1))).normalized(); b_ = t.cross(a)
        rows.append([p + (a * cos(2 * pi * k / n) + b_ * sin(2 * pi * k / n)) * r for k in range(n)])
    return rows
def join(name, parts):
    v, f = [], []
    for o in parts:
        n = len(v); v += [q.co.copy() for q in o.data.vertices]; f += [tuple(n + i for i in p.vertices) for p in o.data.polygons]; bpy.data.objects.remove(o)
    return add(name, v, f)
def world(p): return (Vector(p) - Vector((0, 0, .9))) * SC
def nearest_front(x, z): return on_shirt.ray_cast(Vector((x, -.5, z)), Vector((0, 1, 0)))

belt, line = band('Belt', on_shirt, (0, .0, BELT_Z), (0, 0, 1), .040, .007, .26, 48, 10)
front_y = min(p.y for p in line)
def box_ring(w, h, t, d, y, z):                # open rectangular buckle
    rows = [[Vector((sx * (w / 2 - g), y + dd, z + sz * (h / 2 - g))) for sx, sz in ((-1, -1), (0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0))] for g, dd in ((0, d), (0, 0), (t, 0), (t, d))]
    return add('b', [p for r in rows for p in r], grid(rows))
buckle = join('Buckle', [box_ring(.062, .054, .010, .010, front_y - .007, BELT_Z), add('b', *(lambda t: ([p for r in t for p in r], grid(t)))(tube([Vector((-.024, front_y - .006, BELT_Z)), Vector((0, front_y - .007, BELT_Z)), Vector((.024, front_y - .006, BELT_Z))], .0035)))])
cuffs, studs = [], []
for s in (1, -1):
    c = E.lerp(W, .88); c = world((c.x * s, c.y, c.z)); ax = (W - E); ax = Vector((ax.x * s, ax.y, ax.z))
    o, ring = band('c', on_shirt, c, ax, .040, .005, .085, 28, 6); cuffs.append(o)
    p = max(ring, key=lambda q: q.x * s - q.y * .6); studs.append(button('b', p, p - c))
cuffs = join('Cuffs', cuffs)

# collar: a stand around the neck and a leaf folded over it, open at the front
loop = [shirt.data.vertices[i].co.copy() for i in max(boundary(shirt.data), key=lambda l: sum(shirt.data.vertices[i].co.z for i in l) / len(l))]
centre = Vector((0, .028, 0)); turn = lambda p: math.atan2(p.x, -(p.y - centre.y)); loop.sort(key=turn)
def neck(a):
    ang = [turn(p) for p in loop]; k = next((i for i, x in enumerate(ang) if x > a), 0); p, q = loop[k - 1], loop[k]; u, v = ang[k - 1], ang[k]
    if v < u: v += 2 * pi; a = a + 2 * pi if a < u else a
    return p.lerp(q, (a - u) / (v - u))
STEPS = 34; gap = radians(7); leaf = []
turns_ = [gap + (2 * pi - 2 * gap) * k / STEPS for k in range(STEPS + 1)]
ring = [neck((a + pi) % (2 * pi) - pi) for a in turns_]
for _ in range(4): ring = [ring[0]] + [(ring[k - 1] + ring[k] * 2 + ring[k + 1]) / 4 for k in range(1, STEPS)] + [ring[-1]]
for grow, rise in ((-.001, -.006), (-.008, .012), (-.010, .024), (-.004, .031), (.006, .026), (.017, .010), (.027, -.008)):
    row = []
    for a, p in zip(turns_, ring):
        a_ = min(a, 2 * pi - a); d = Vector((sin(a), -cos(a), 0)); tip = ease((radians(62) - a_) / radians(50)); s = 1 if a < pi else -1
        q = p + d * grow + Vector((0, 0, rise - .006 * tip * (rise > 0)))
        if rise < .02 and grow > 0:             # collar points reach down and outward
            q += (Vector((.016 * s, 0, -.030)) * tip) * ((.026 - rise) / .034)
            near, nor, _, dist = on_shirt.find_nearest(q)
            if (q - near).dot(nor) < .007: q = near + nor * .007
        row.append(q)
    leaf.append(row)
collar = add('Collar', [p for r in leaf for p in r], grid(leaf, False))

# button strip, pockets, badge
top = min(leaf[0], key=lambda p: p.y).z - .004; low = min(v.co.z for v in shirt.data.vertices if abs(v.co.x) < .03 and v.co.y < 0) + .006
strip, inward = panel('Button strip', on_shirt, (0, -.2, (top + low) / 2), (1, 0, 0), (0, 0, 1), .034, top - low, .0060, 4, 26)
strip_line = panel('l', on_shirt, (0, -.2, (top + low) / 2), (1, 0, 0), (0, 0, 1), .040, top - low, .0034, 4, 26)[0]
strip_top = BVHTree.FromPolygons([v.co.copy() for v in strip.data.vertices], [f.vertices[:] for f in strip.data.polygons])
for z in (top - .030, top - .100, top - .170, top - .240, top - .310, BELT_Z - .075):
    if abs(z - BELT_Z) < .035 or z < low + .015: continue
    hit = strip_top.ray_cast(Vector((0, -.5, z)), Vector((0, 1, 0)))
    studs.append(button('b', hit[0], hit[1]))
pockets, flaps, lines = [], [], []
def pocket(tree, c, right, up, w, h, stud=True, lift=.0066):
    right, up = Vector(right).normalized(), Vector(up).normalized(); c = Vector(c)
    pockets.append(panel('p', tree, c, right, up, w, h, lift)[0]); LINE = .007
    lines.append(panel('l', tree, c, right, up, w + LINE, h + LINE, lift - .0026)[0])          # ink edge, so pockets read against the pattern
    lines.append(panel('l', tree, c + up * (h * .36), right, up, w * 1.10 + LINE, h * .34 + LINE, lift + .0030, 6, 4, point=h * .13)[0])
    o, inward = panel('p', tree, c + up * (h * .36), right, up, w * 1.10, h * .34, lift + .0056, 6, 4, point=h * .13); flaps.append(o)
    t = BVHTree.FromPolygons([v.co.copy() for v in o.data.vertices], [f.vertices[:] for f in o.data.polygons])
    hit = t.ray_cast(c + up * (h * .25) - inward * .1, inward)
    if stud and hit[0]: studs.append(button('b', hit[0], -inward))
for s in (1, -1): pocket(on_shirt, (s * .078, -.2, .175), (1, 0, 0), (0, 0, 1), .076, .082)
for s in (1, -1): pocket(on_legs, (s * .24, .02, -.335), (0, 1, 0), (-.02 * s, 0, 1), .100, .125, lift=.0074)
lines.append(panel('l', on_shirt, (*PATCH[:1], -.2, PATCH[1]), (1, 0, 0), (0, 0, 1), PATCH[2] + .007, PATCH[2] + .007, .0032, 12, 12, disc=True)[0])   # ink edge of the army patch
pockets, flaps, studs = join('Pockets', pockets), join('Pocket flaps', flaps), join('Buttons', studs); lines = join('Ink edges', lines + [strip_line])
badge, _ = panel('Army patch', on_shirt, (*PATCH[:1], -.2, PATCH[1]), (1, 0, 0), (0, 0, 1), PATCH[2], PATCH[2], .005, 12, 12, disc=True)

# ribbon on the left arm
c = S.lerp(E, .80); ax = E - S
ribbon, ring = band('r', on_shirt, world(c), ax, .034, .007, .115, 32, 8)
out_ = Vector((.75, -.62, .2)).normalized(); knot = max(ring, key=lambda p: (p - world(c)).dot(out_)); parts = [ribbon]
def blob(p, r):
    rows = [[Vector(p) + Vector((cos(t) * cos(a) * r[0], cos(t) * sin(a) * r[1], sin(t) * r[2])) for a in [2 * pi * k / 10 for k in range(10)]] for t in (-1.35, -.8, 0, .8, 1.35)]
    return add('r', [q for row in rows for q in row], grid(rows) + [tuple(range(10)), tuple(range(40, 50))])
parts.append(blob(knot + out_ * .003, (.011, .011, .013)))
flat_ = out_.cross(Vector((0, 0, 1))).normalized()
for lean, length, w in ((-.35, .105, .024), (.30, .085, .024)):
    rows = []
    for i in range(8):
        t = i / 7; mid = knot + out_ * (.006 + .016 * sin(t * 2.4) + .010 * sin(t * 6)) + Vector((0, 0, -length * t)) + flat_ * lean * length * t
        ww = w * (.35 + .65 * ease(t * 3)) / 2; notch = Vector((0, 0, .012)) if i == 7 else Vector()
        front_ = [mid - flat_ * ww, mid + notch, mid + flat_ * ww]; rows.append(front_ + [p + out_ * .003 for p in reversed(front_)])
    parts.append(add('r', [p for r in rows for p in r], grid(rows) + [(0, 1, 4, 5), (1, 2, 3, 4), (42, 43, 46, 47), (43, 44, 45, 46)]))
ribbon = join('Arm ribbon', parts)

# laces and toe cap
on_boots = surface(boots); parts = []; caps = []
for s in (1, -1):
    def spot(z, a, lift):
        k = next(i for i in range(len(BOOT) - 1) if BOOT[i + 1][0] >= z); u = (z - BOOT[k][0]) / (BOOT[k + 1][0] - BOOT[k][0])
        b = [x + (y - x) * u for x, y in zip(BOOT[k], BOOT[k + 1])]; p = outline(*b, a); p.x *= s
        q, nor, *_ = on_boots.find_nearest(p); return q + nor * lift
    heights = [.133, .158, .183, .208, .233, .256]
    for i, (z0, z1) in enumerate(zip(heights, heights[1:])):
        for flip in (1, -1):
            parts.append(tube([spot(z0 + (z1 - z0) * t, flip * radians(34) * (1 - 2 * t), .0035 + (.002 if flip > 0 else 0)) for t in [k / 8 for k in range(9)]], .0042))
    parts.append(tube([spot(heights[0], radians(34) * (1 - 2 * k / 8), .003) for k in range(9)], .0042))
    for flip in (1, -1):                       # bow
        c = spot(.256, 0, .008); side_ = Vector((flip, 0, 0)); fwd = Vector((0, -1, 0))
        parts.append(tube([c + side_ * .030 * sin(t * pi) * (1 if t < 2 else 1) + fwd * .012 * sin(t * pi) + Vector((0, 0, -.022 * sin(t * 2 * pi) - .012 * sin(t * pi))) for t in [k / 10 for k in range(11)]], .0036))
        parts.append(tube([c + side_ * .020 * t + fwd * .010 * sin(t * pi) + Vector((0, 0, -.045 * t)) for t in [k / 6 for k in range(7)]], .0036))
    ring_ = []
    for k in range(17):                        # stitched line across the toes
        a = radians(-90 + 180 * k / 16); p = Vector((s * (.133 + .085 * sin(a) + .02), -.108 - .012 * cos(a), GROUND + .02 + .16 * cos(a)))
        hit = on_boots.ray_cast(p + Vector((s * .1 * sin(a), 0, .1 * cos(a))), Vector((-s * sin(a), 0, -cos(a)))); q = hit[0] if hit[0] else on_boots.find_nearest(p)[0]
        if q.z > GROUND + .03: ring_.append(q)
    caps.append(tube(ring_, .0028))
v, f = [], []
for r in parts: f += grid(r, base=len(v)) + [tuple(range(len(v), len(v) + 6)), tuple(range(len(v) + 6 * len(r) - 6, len(v) + 6 * len(r)))]; v += [p for q in r for p in q]
laces = add('Laces', v, f); v, f = [], []
for r in caps: f += grid(r, base=len(v)); v += [p for q in r for p in q]
caps = add('Toe seam', v, f)

# ------------------------------------------------------------------ toon materials
def linear(h): return [((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3295 for c in bytes.fromhex(h)] + [1]
def toon(name, colour, shade=None, tint=('8F95A8')):
    """two flat tones; colour is a hex value or a function that builds a colour socket"""
    m = bpy.data.materials.new(name); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear()
    def node(kind, **k):
        q = n.new(kind)
        for a, b_ in k.items(): setattr(q, a, b_)
        return q
    def math_(op, a, b_):
        q = node('ShaderNodeMath', operation=op)
        for i, x in enumerate((a, b_)):
            if isinstance(x, (int, float)): q.inputs[i].default_value = x
            else: l.new(x, q.inputs[i])
        return q.outputs[0]
    def mix(fac, a, b_, blend='MIX'):
        q = node('ShaderNodeMix', data_type='RGBA', blend_type=blend)
        for i, x in ((0, fac), (6, a), (7, b_)):
            if isinstance(x, (int, float, list)): q.inputs[i].default_value = x
            else: l.new(x, q.inputs[i])
        return q.outputs[2]
    if callable(colour): lit = colour(node, l, math_, mix); m.diffuse_color = linear(CAMO[0])
    else: q = node('ShaderNodeRGB'); q.outputs[0].default_value = linear(colour); lit = q.outputs[0]; m.diffuse_color = linear(colour)
    dark = linear(shade) if shade else mix(1.0, lit, linear(tint), 'MULTIPLY')
    diff = node('ShaderNodeBsdfDiffuse'); rgb = node('ShaderNodeShaderToRGB'); l.new(diff.outputs[0], rgb.inputs[0])
    paint = node('ShaderNodeAttribute', attribute_name='Toon paint')
    bright = math_('GREATER_THAN', math_('ADD', rgb.outputs[0], paint.outputs['Fac']), .15)
    e = node('ShaderNodeEmission'); l.new(mix(bright, dark, lit), e.inputs[0]); o = node('ShaderNodeOutputMaterial'); l.new(e.outputs[0], o.inputs[0]); return m
CAMO = ('66793F', '7B5A3A', 'B9A673', '34372E')  # green, brown, tan, near-black
def camouflage(node, l, math_, mix):
    at = node('ShaderNodeAttribute', attribute_name='Rest'); colour = linear(CAMO[0])
    for k, (c, size, limit) in enumerate(((CAMO[1], 4.4, .53), (CAMO[2], 4.6, .59), (CAMO[3], 5.2, .615))):
        place = node('ShaderNodeMapping'); place.inputs['Location'].default_value = (3.7 * k, 9.1 * k, 5.3 * k); place.inputs['Scale'].default_value = (1, 1, 1.7)
        l.new(at.outputs['Vector'], place.inputs[0]); t = node('ShaderNodeTexNoise'); l.new(place.outputs[0], t.inputs['Vector'])
        t.inputs['Scale'].default_value = size; t.inputs['Detail'].default_value = .6; t.inputs['Roughness'].default_value = .45; t.inputs['Distortion'].default_value = .6
        colour = mix(math_('GREATER_THAN', t.outputs[0], limit), colour, linear(c))
    return colour
picture = bpy.data.images.load(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'textures', 'Chaos patch.png')); picture.pack()
def emblem(node, l, math_, mix): t = node('ShaderNodeTexImage', image=picture); return t.outputs[0]
ink = bpy.data.materials['Ink']; camo = toon('Camouflage', camouflage)
LOOK = {'Ink edges': ink, 'Shirt': camo, 'Trousers': camo, 'Collar': camo, 'Cuffs': camo, 'Button strip': camo, 'Pockets': camo, 'Pocket flaps': camo,
        'Belt': toon('Belt', '4A4A38', '323328'), 'Buckle': toon('Buckle', 'A8A28C', '6F6B5E'), 'Buttons': toon('Buttons', '8A8560', '5F5C44'), 'Army patch': toon('Army patch', emblem),
        'Arm ribbon': toon('Ribbon', 'C8322E', '8C1F28'), 'Boots': toon('Boots', '7A4A2C', '52301F'), 'Soles': toon('Soles', '3A2C26', '281E1B'), 'Laces': toon('Laces', 'C9B48A', '94815F'), 'Toe seam': toon('Toe seam', '52301F', '3A2217')}
PART = {'Collar': (.4, 0, .1), 'Cuffs': (.2, .3, 0), 'Button strip': (0, .5, .23), 'Pockets': (.31, 0, .17), 'Pocket flaps': (0, .27, .4)}  # each cut piece gets its own bit of pattern
OPEN = {'Shirt': .004, 'Trousers': .004, 'Collar': .004, 'Boots': .006}                      # single sheets that need thickness
FINE = {'Belt': .0036, 'Pockets': .0034, 'Pocket flaps': .0034, 'Button strip': .0028, 'Cuffs': .0036, 'Buckle': .0028, 'Buttons': .0020, 'Laces': .0022, 'Army patch': 0, 'Toe seam': 0, 'Ink edges': 0}
def folds(o):                                  # hollows of the cloth fall in shade, ridges catch light
    m = o.data; b = bmesh.new(); b.from_mesh(m); b.normal_update()
    v = [0 if q.is_boundary else (sum((e.other_vert(q).co for e in q.link_edges), Vector()) / len(q.link_edges) - q.co).dot(q.normal) / (sum(e.calc_length() for e in q.link_edges) / len(q.link_edges)) for q in b.verts]
    for _ in range(5): v = [(v[q.index] + sum(v[e.other_vert(q).index] for e in q.link_edges) / len(q.link_edges)) / 2 for q in b.verts]   # keep only the large folds
    b.free(); return v
for name, mat in LOOK.items():
    o = bpy.data.objects[name]; m = o.data; m.materials.append(mat); m.materials.append(ink); o.parent = body
    rest = m.attributes.new('Rest', 'FLOAT_VECTOR', 'POINT'); shift = Vector(PART.get(name, (0, 0, 0)))
    for v in m.vertices: rest.data[v.index].vector = v.co + shift
    paint = m.attributes.new('Toon paint', 'FLOAT', 'POINT')
    if name in ('Shirt', 'Trousers'):
        for i, x in enumerate(folds(o)): paint.data[i].value = -FOLD * ease((x - .022) / .05)
    if name in ('Army patch', 'Button strip', 'Pockets', 'Pocket flaps', 'Buttons'):
        for q in paint.data: q.value = .12
    if name in OPEN: t = o.modifiers.new('Thickness', 'SOLIDIFY'); t.thickness = OPEN[name]; t.offset = -1
    if name not in ('Buckle', 'Buttons', 'Laces', 'Toe seam', 'Pockets', 'Pocket flaps', 'Button strip', 'Army patch', 'Cuffs', 'Belt', 'Ink edges'): t = o.modifiers.new('Smooth', 'SUBSURF'); t.levels = t.render_levels = 1
    if FINE.get(name, 1):
        t = o.modifiers.new('Outline', 'SOLIDIFY'); t.thickness = FINE.get(name, .0045); t.offset = 1; t.use_flip_normals = True; t.use_rim = False; t.material_offset = 1
# the body under the clothes is hidden, never deleted
g = body.vertex_groups.new(name='Under uniform')
def covered(p):
    if abs(p.x) > .24: return arm_t(p) < 1.86
    return p.z < 1.30
g.add([v.index for v in body.data.vertices if covered(norm(v.co))], 1, 'REPLACE')
k = body.modifiers.new('Hide under uniform', 'MASK'); k.vertex_group = g.name; k.invert_vertex_group = True; body.modifiers.move(len(body.modifiers) - 1, 0)
print('CHECK pieces', {o.name: len(o.data.polygons) for o in uniform.objects})
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out))
