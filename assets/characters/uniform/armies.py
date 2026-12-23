"""What the three armies wear: patch pictures, ribbon colours and Dragon Army's padlocked left glove.

These parts belong to Child Base.blend; ../child-base/shared.py adds them when the base is made from the start.
Every character has all of them, and the slider "Outfit: Army" on the gear chooses: 0 Chaos, 1 Dragon, 2 Sunshine.
"""
import bpy, bmesh, math, sys
from math import cos, sin, pi
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
HERE = Path(__file__).resolve().parent
#            patch picture        ribbon light, shade
ARMIES = {'Chaos': ('Chaos patch.png', 'C8322E', '8C1F28'),
          'Dragon': ('Dragon patch.png', '2F62C4', '1D3E8A'),
          'Sunshine': ('Sunshine patch.png', 'F5C02B', 'C08A18')}
LEATHER, STRAP, LOCK, SHACKLE = ('54382A', '35231C'), ('2E2724', '1D1817'), ('E0A93A', '9A6A1E'), ('B9BCC2', '73767F')
THICK = .0042          # how far the leather stands off the skin
FROM = .80             # where the glove starts: share of the forearm, under the sleeve cuff
STRAP_AT, STRAP_WIDE, STRAP_TILT = .30, .017, .024   # place along the hand (0 is the wrist joint), width, and how much higher it sits at the thumb
LOCK_SIZE = (.030, .012, .026)        # padlock body: wide, deep, high

def linear(h): return [((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3295 for c in bytes.fromhex(h)] + [1]
def material(name, light, shade):      # the ribbon's two-tone material in another colour
    m = bpy.data.materials.get(name)
    if not m: m = bpy.data.materials['Ribbon'].copy(); m.name = name
    n = m.node_tree.nodes; n['Color'].outputs[0].default_value = linear(light); n['Mix'].inputs[6].default_value = linear(shade); m.diffuse_color = linear(light); return m
def grid(rows, wide, base=0): return [(base + i * wide + k, base + i * wide + (k + 1) % wide, base + (i + 1) * wide + (k + 1) % wide, base + (i + 1) * wide + k) for i in range(rows - 1) for k in range(wide)]

def glove(rig, body, uniform):
    bones = rig.data.bones; to_body = body.matrix_world.inverted() @ rig.matrix_world
    elbow, wrist, palm = (to_body @ p for p in (bones['forearm.L'].head_local, bones['hand.L'].head_local, bones['hand.L'].tail_local))
    arm = wrist - elbow; names = {g.index: g.name for g in body.vertex_groups}; src = body.data
    on_arm = lambda p: (p - elbow).dot(arm) / arm.length_squared
    left = {v.index for v in src.vertices if any(names[g.group].endswith('.L') and names[g.group].split('.')[0] in ('forearm', 'hand', 'index', 'middle', 'ring', 'little', 'thumb') and g.weight > .3 for g in v.groups)}
    keep = {i for i in left if on_arm(src.vertices[i].co) > FROM}
    # the leather: the skin of the hand, moved outward, with the same weights
    ids = sorted(keep); new = {i: k for k, i in enumerate(ids)}; faces = [tuple(new[i] for i in f.vertices) for f in src.polygons if all(i in keep for i in f.vertices)]
    mesh = bpy.data.meshes.new('Dragon glove'); mesh.from_pydata([src.vertices[i].co + src.vertices[i].normal * THICK for i in ids], [], faces); mesh.update()
    leather = bpy.data.objects.new('Dragon glove', mesh); uniform.objects.link(leather)
    for i in ids:
        for g in src.vertices[i].groups:
            n = names[g.group]
            if not n.startswith('Under'): (leather.vertex_groups.get(n) or leather.vertex_groups.new(name=n)).add([new[i]], g.weight, 'REPLACE')
    tree = BVHTree.FromPolygons([v.co.copy() for v in mesh.vertices], [f.vertices[:] for f in mesh.polygons])
    def follow(o, points=None):        # cloth pieces take the weights of the leather under them, so they never drift apart
        for k, v in enumerate(o.data.vertices):
            near, _, f, _ = tree.find_nearest(points[k] if points else v.co); corner = mesh.polygons[f].vertices
            for i, share in zip(corner, poly_3d_calc([mesh.vertices[i].co for i in corner], near)):
                for g in mesh.vertices[i].groups:
                    n = leather.vertex_groups[g.group].name
                    if n != 'Outline' and share * g.weight > 0: (o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([k], share * g.weight, 'ADD')
    # the strap: a flat band around the wrist
    along = (palm - wrist).normalized(); centre = wrist.lerp(palm, STRAP_AT)
    inside = [v.co for v in mesh.vertices if abs((v.co - centre).dot(along)) < .02]; centre = sum(inside, Vector()) / len(inside); centre -= along * (centre - wrist.lerp(palm, STRAP_AT)).dot(along)
    back = Vector((1, 0, 0)); back = (back - along * back.dot(along)).normalized(); side = along.cross(back); K = 28
    thumb = to_body @ bones['thumb.2.L'].head_local - centre; to_thumb = math.atan2(thumb.dot(side), thumb.dot(back)); tilt = lambda a: -STRAP_TILT * max(-.6, cos(a - to_thumb))
    def skin(a, slide):
        d = back * cos(a) + side * sin(a); c = centre + along * (slide + tilt(a)); hit = tree.ray_cast(c + d * .2, -d); return (hit[0] if hit[0] and (hit[0] - c).length < .12 else c + d * .04), d
    def edge(slide):               # distance of the leather all around, evened out so the band has no kinks
        q = [(skin(2 * pi * k / K, slide)[0] - centre - along * (slide + tilt(2 * pi * k / K))).length for k in range(K)]
        for _ in range(3): q = [max(q[k], (q[k - 1] + q[k] + q[(k + 1) % K]) / 3) for k in range(K)]
        return q
    ends = {-1: edge(-STRAP_WIDE / 2), 1: edge(STRAP_WIDE / 2)}; reach = [max(p) for p in zip(*ends.values())]; rows = []
    for slide, lift in ((-1, .0004), (-1, .0050), (1, .0050), (1, .0004)):
        for k in range(K):
            a = 2 * pi * k / K; rows.append(centre + along * (slide * STRAP_WIDE / 2 + tilt(a)) + (back * cos(a) + side * sin(a)) * (ends[slide][k] + lift))
    verts = rows; faces = grid(4, K); base = len(verts)
    # its loose end hangs from the band
    a = -pi * .30; d = back * cos(a) + side * sin(a); k0 = round((a % (2 * pi)) / (2 * pi) * K) % K; root = centre + along * tilt(a) + d * (reach[k0] + .0050); down = (along * .8 - d.cross(along) * .25 + d * .12).normalized(); across = down.cross(d).normalized()
    for i in range(6):
        t = i / 5; m = root + down * .052 * t + d * (.004 * sin(t * 3) + .006 * t); w = STRAP_WIDE * (.42 if i < 5 else .22)
        verts += [m - across * w, m + across * w, m + across * w + d * .003, m - across * w + d * .003]
    faces += grid(6, 4, base) + [(base + 3, base + 2, base + 1, base), tuple(range(base + 20, base + 24))]
    m = bpy.data.meshes.new('Glove strap'); m.from_pydata(verts, [], faces); strap = bpy.data.objects.new('Glove strap', m); uniform.objects.link(strap)
    follow(strap, [v if i < base else root for i, v in enumerate(verts)])
    # the padlock: box and shackle on the back of the hand, stiff
    seat = centre + along * tilt(0) + back * (reach[0] + .0052); u, v, w = side, back, along; W, D, H = LOCK_SIZE; bm = bmesh.new()
    lift = v * (D / 2 + .0015); mid = seat + lift + w * (H * .62)
    box = [bm.verts.new(mid + u * x * W / 2 + v * y * D / 2 + w * z * H / 2) for x, y, z in ((-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1))]
    for f in ((3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): bm.faces.new([box[i] for i in f])
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=.0032, segments=2, affect='EDGES', profile=.6)
    for f in bm.faces: f.material_index = 0
    top = mid - w * H / 2; rings = []
    path = [top + u * W * .30 + w * .004] + [top + u * W * .30 * cos(pi * i / 8) - w * (.006 + W * .34 * sin(pi * i / 8)) for i in range(9)] + [top - u * W * .30 + w * .004]
    for i, p in enumerate(path):
        t = (path[min(i + 1, 10)] - path[max(i - 1, 0)]).normalized(); q = v.cross(t).normalized(); rings.append([bm.verts.new(p + (v * cos(pi * k / 3) + q * sin(pi * k / 3)) * .0030) for k in range(6)])
    for r, s in zip(rings, rings[1:]):
        for k in range(6): bm.faces.new((r[k], r[(k + 1) % 6], s[(k + 1) % 6], s[k])).material_index = 2
    hole = mid + v * (D / 2 + .0004)           # keyhole
    dot = [bm.verts.new(hole + u * .0034 * cos(pi * k / 5) + w * (.0034 * sin(pi * k / 5) - .002)) for k in range(10)]; slot = [bm.verts.new(hole + u * x + w * z) for x, z in ((-.0014, 0), (.0014, 0), (.0024, .0072), (-.0024, .0072))]
    for loop in (dot, slot):
        f = bm.faces.new(loop); f.material_index = 1; f.normal_update()
        if f.normal.dot(v) < 0: f.normal_flip()
    body_faces = [f for f in bm.faces if f.material_index != 1]; bmesh.ops.recalc_face_normals(bm, faces=body_faces)
    m = bpy.data.meshes.new('Padlock'); bm.to_mesh(m); bm.free(); lock = bpy.data.objects.new('Padlock', m); uniform.objects.link(lock)
    follow(lock, [seat] * len(m.vertices))          # one set of weights for all of it: it stays stiff and on the strap
    ink = bpy.data.materials['Ink']
    looks = {leather: [material('Glove leather', *LEATHER), ink], strap: [material('Glove strap', *STRAP), ink], lock: [material('Padlock', *LOCK), ink, material('Padlock shackle', *SHACKLE), ink]}   # an outline uses the slot after its face's own
    for o, mats in looks.items():
        bmesh_ = bmesh.new(); bmesh_.from_mesh(o.data)
        if o is strap: bmesh.ops.recalc_face_normals(bmesh_, faces=bmesh_.faces)
        bmesh_.to_mesh(o.data); bmesh_.free()
        for q in mats: o.data.materials.append(q)
        for f in o.data.polygons: f.use_smooth = o is not lock
        paint = o.data.attributes.new('Toon paint', 'FLOAT', 'POINT')
        for q in paint.data: q.value = .06 if o is lock else 0
        o.parent = rig; o.matrix_parent_inverse = body.matrix_parent_inverse.copy(); o.matrix_basis = body.matrix_basis.copy()
        t = o.modifiers.new('Skeleton', 'ARMATURE'); t.object = rig
        if o is leather: t = o.modifiers.new('Smooth', 'SUBSURF'); t.levels = t.render_levels = 2
        t = o.modifiers.new('Outline', 'SOLIDIFY'); t.thickness = {leather: .0045, strap: .0030, lock: .0026}[o]; t.offset = 1; t.use_flip_normals = True; t.use_rim = False; t.material_offset = 1
        if o is leather and 'Outline' in o.vertex_groups: t.vertex_group = 'Outline'
    # the hand under the leather is hidden, never deleted
    g = body.vertex_groups.get('Under glove') or body.vertex_groups.new(name='Under glove'); g.add([i for i in keep if on_arm(src.vertices[i].co) > FROM + .04], 1, 'REPLACE')
    k = body.modifiers.get('Hide under glove') or body.modifiers.new('Hide under glove', 'MASK'); k.vertex_group = g.name; k.invert_vertex_group = True; body.modifiers.move(list(body.modifiers).index(k), 1)
    return leather, strap, lock, k

def choose(tree, army, options):              # nodes that pick one of three colours by army number
    N, L = tree.nodes, tree.links; got = options[0]
    for k in (1, 2):
        test = N.new('ShaderNodeMath'); test.operation = 'GREATER_THAN'; L.new(army, test.inputs[0]); test.inputs[1].default_value = k - .5
        m = N.new('ShaderNodeMix'); m.data_type = 'RGBA'; L.new(test.outputs[0], m.inputs[0]); L.new(got, m.inputs[6]); L.new(options[k], m.inputs[7]); got = m.outputs[2]
    return got
def number(tree): a = tree.nodes.new('ShaderNodeAttribute'); a.attribute_type = 'OBJECT'; a.attribute_name = 'Army'; return a.outputs['Fac']
def looks():                                   # the patch and the ribbon follow the army number
    t = bpy.data.materials['Army patch'].node_tree; first = next(n for n in t.nodes if n.type == 'TEX_IMAGE'); goes = [l.to_socket for l in first.outputs[0].links]; pictures = []
    for name, (file, *_) in ARMIES.items():
        n = first if name == 'Chaos' else t.nodes.new('ShaderNodeTexImage'); n.name = n.label = name + ' patch'; pictures.append(n.outputs[0])
        if n is first and n.image: old = n.image; n.image = None; bpy.data.images.remove(old)
        n.image = bpy.data.images.load(str(HERE / 'textures' / file)); n.image.name = file; n.image.filepath = bpy.path.relpath(str(HERE / 'textures' / file))     # not packed, so a new picture reaches everyone
    got = choose(t, number(t), pictures); [t.links.new(got, s) for s in goes]
    t = bpy.data.materials['Ribbon'].node_tree; mix = t.nodes['Mix']; army = number(t); t.nodes.remove(t.nodes['Color'])
    for slot, tone, which in ((7, 'light', 1), (6, 'shade', 2)):
        q = []
        for name, look in ARMIES.items(): n = t.nodes.new('ShaderNodeRGB'); n.name = n.label = f'{name} ribbon {tone}'; n.outputs[0].default_value = linear(look[which]); q.append(n.outputs[0])
        t.links.new(choose(t, army, q), mix.inputs[slot])
