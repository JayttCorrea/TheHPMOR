"""Make Placeholders.blend: simple stand-in shapes for the storyboard pictures.

  blender --background --python placeholders.py

Each shape is one collection. The scene files link to this file, so a change made here reaches every picture.
This script is only needed to start again from the beginning; it replaces nothing.
"""
import bpy, bmesh, random
from math import sin, cos, pi, radians
from pathlib import Path
from mathutils import Vector, Matrix
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; OUT = HERE / 'Placeholders.blend'
if OUT.exists(): raise FileExistsError('Placeholders.blend already exists; it is never replaced.')
bpy.ops.wm.read_homefile(use_empty=True); random.seed(7)
SKY = 'C3CCD0'
def rgb(h): return [((v / 255 + .055) / 1.055) ** 2.4 for v in bytes.fromhex(h)] + [1]
def mat(name, light, shade=None, fog=False, alpha=1):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N = t.nodes.new; L = t.links.new; m.diffuse_color = rgb(light)
    def mix(f, a, b):
        x = N('ShaderNodeMix'); x.data_type = 'RGBA'
        for i, v in ((0, f), (6, a), (7, b)):
            if isinstance(v, (list, float, int)): x.inputs[i].default_value = v
            else: L(v, x.inputs[i])
        return x.outputs[2]
    c = rgb(light)
    if shade:
        d = N('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (1, 1, 1, 1); s = N('ShaderNodeShaderToRGB'); L(d.outputs[0], s.inputs[0])
        g = N('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .25; L(s.outputs[0], g.inputs[0]); c = mix(g.outputs[0], rgb(shade), rgb(light))
    if fog:                                                                  # far things fade into the sky
        v = N('ShaderNodeCameraData'); r = N('ShaderNodeMapRange'); L(v.outputs['View Distance'], r.inputs[0])
        for i, k in ((1, 5), (2, 38), (3, 0), (4, .82)): r.inputs[i].default_value = k
        c = mix(r.outputs[0], c, rgb(SKY))
    e = N('ShaderNodeEmission'); L(c, e.inputs[0]) if not isinstance(c, list) else setattr(e.inputs[0], 'default_value', c); o = N('ShaderNodeOutputMaterial'); last = e
    if alpha < 1: a = N('ShaderNodeBsdfTransparent'); x = N('ShaderNodeMixShader'); x.inputs[0].default_value = alpha; L(a.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); last = x; m.surface_render_method = 'BLENDED'
    L(last.outputs[0], o.inputs[0]); return m
def thing(coll, name, bm_or_mesh, material, at=(0, 0, 0), shadow=True):
    c = bpy.data.collections.get(coll) or bpy.data.collections.new(coll)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c); c.use_fake_user = True; c.asset_mark()
    me = bm_or_mesh
    if isinstance(me, bmesh.types.BMesh): me = bpy.data.meshes.new(name); bm_or_mesh.to_mesh(me); bm_or_mesh.free()
    if material: me.materials.clear(); me.materials.append(material)
    o = bpy.data.objects.new(name, me); c.objects.link(o); o.location = at; o.visible_shadow = shadow; return o
def B(kind, **k): bm = bmesh.new(); getattr(bmesh.ops, 'create_' + kind)(bm, **k); return bm
def cone(r1, r2, h, n=10, move=(0, 0, 0)): return B('cone', cap_ends=True, segments=n, radius1=r1, radius2=r2, depth=h, matrix=Matrix.Translation(Vector(move) + Vector((0, 0, h / 2))))
def tube(points, radii, n=8):                                                # a bent stick through the points
    bm = bmesh.new(); rings = []
    for i, p in enumerate(points):
        d = (Vector(points[min(i + 1, len(points) - 1)]) - Vector(points[max(i - 1, 0)])).normalized(); q = d.to_track_quat('Z', 'Y')
        rings.append([bm.verts.new(Vector(p) + q @ Vector((radii[i] * cos(2 * pi * k / n), radii[i] * sin(2 * pi * k / n), 0))) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    bm.faces.new(rings[0][::-1]); bm.faces.new(rings[-1]); return bm
def blob(r, squash=(1, 1, 1), rough=.12, sub=2):
    bm = B('icosphere', subdivisions=sub, radius=r)
    for v in bm.verts: v.co *= 1 + random.uniform(-rough, rough); v.co = Vector(a * b for a, b in zip(v.co, squash))
    return bm
def torus(R, r, squash=1, n=20, k=6, at=(0, 0, 0)):                         # a ring in the XZ plane
    bm = bmesh.new(); g = [[bm.verts.new((at[0] + (R + r * cos(2 * pi * j / k)) * cos(2 * pi * i / n), at[1] + r * sin(2 * pi * j / k), at[2] + squash * (R + r * cos(2 * pi * j / k)) * sin(2 * pi * i / n))) for j in range(k)] for i in range(n)]
    for i in range(n):
        for j in range(k): bm.faces.new((g[i][j], g[i][(j + 1) % k], g[(i + 1) % n][(j + 1) % k], g[(i + 1) % n][j]))
    return bm
def disc(r, at=(0, 0, 0), squash=1, n=24): bm = bmesh.new(); bm.faces.new([bm.verts.new((at[0] + r * cos(2 * pi * i / n), at[1], at[2] + squash * r * sin(2 * pi * i / n))) for i in range(n)]); return bm
def flat(pts): bm = bmesh.new(); bm.faces.new([bm.verts.new(p) for p in pts]); return bm

# ---- forest
bark = mat('Bark', '7A6856', '5A4B40', True); bark2 = mat('Bark light', '938674', '6E6256', True); leaf = mat('Leaves', '8FA06A', '6E8054', True); leaf2 = mat('Leaves dark', '7C9064', '5F724E', True)
ground = mat('Forest floor', '9C8F6C', '7D7257', True); rock = mat('Rock', '9AA09D', '737A79', True); dry = mat('Fallen leaves', 'B08A54', '8A6B42', True)
def tree(name, h, r, lean, m, crowns, branches):
    thing(name, name + ' trunk', tube([(0, 0, -.2), (lean * .1, 0, h * .3), (lean * .45, lean * .2, h * .65), (lean, lean * .4, h)], [r * 1.5, r, r * .8, r * .4]), m)
    for z, a, l in branches: x = lean * z / h * .8; thing(name, name + ' branch', tube([(x, 0, z), (x + l * .5 * cos(a), l * .5 * sin(a), z + l * .35), (x + l * cos(a), l * sin(a), z + l * .8)], [r * .42, r * .3, r * .12], 6), m)
    for x, y, z, s in crowns: o = thing(name, name + ' leaves', blob(s, (1, 1, .72)), leaf if s > 1.2 else leaf2, (x, y, z))
tree('Tree A', 7.5, .19, .5, bark, [(.4, 0, 7.4, 1.9), (-1, .6, 6.5, 1.3), (1.6, -.5, 6.3, 1.2), (.2, -1.1, 5.7, 1.1)], [(3.2, .4, 1.6), (3.9, 2.8, 1.5), (4.6, 4.9, 1.4)])
tree('Tree B', 6.4, .11, -.6, bark2, [(-.5, 0, 6.2, 1.3), (.5, .4, 5.4, 1.0), (-1.3, -.4, 5.2, .9)], [(2.6, 2.4, 1.1), (3.3, 5.6, 1.0)])
tree('Tree C', 9, .32, .2, bark, [(.2, 0, 8.8, 2.4), (-1.7, .4, 7.4, 1.5), (1.9, .3, 7.2, 1.5)], [(3.6, 3.4, 2.1), (4.4, .2, 1.9), (4.0, 1.7, 1.8)])
for i, (x, y, s) in enumerate(((0, 0, .42), (.38, .12, .3), (-.34, .1, .32))): thing('Bush', 'Bush', blob(s, (1, 1, .85), .2), leaf2 if i else leaf, (x, y, s * .6))
bm = B('grid', x_segments=60, y_segments=60, size=60)
for v in bm.verts: v.co.z = .05 * sin(v.co.x * 1.1) * sin(v.co.y * .9) - .05 if v.co.length > 4 else -.0
thing('Ground', 'Ground', bm, ground)
bm = bmesh.new()
for _ in range(900):
    a = random.uniform(0, 2 * pi); d = 14 * random.random() ** .6; p = Vector((d * cos(a), d * sin(a), .012)); u = random.uniform(0, 2 * pi); s = random.uniform(.03, .065)
    bm.faces.new([bm.verts.new(p + Vector((s * k * cos(u + w), s * k * sin(u + w), .01 * (k > 1)))) for w, k in ((0, 1.6), (1.5, .7), (pi, 1.1), (4.7, .7))])
thing('Fallen leaves', 'Fallen leaves', bm, dry, shadow=False)
thing('Rock', 'Rock', blob(.45, (1.2, .9, .7), .1), rock, (0, 0, .15))
# ---- magic
for col, h, core in (('red', 'E8402F', 'FFD9CF'), ('blue', '5FA8F0', 'FFFFFF'), ('yellow', 'F6C83A', 'FFFBE6'), ('purple', '8A3FE0', 'F3E3FF')):
    g = mat('Glow ' + col, h, alpha=.55); k = mat('Core ' + col, core)
    # one metre long along +X, so scale X is the length of the spell; the thick end is the front
    turn = Matrix.Rotation(pi / 2, 4, 'Y')
    for r, m, a in ((.045, g, 'glow'), (.018, k, 'core')): bm = cone(.15 * r, r, 1); bm.transform(turn); thing('Spell ' + col, f'Spell {col} {a}', bm, m, shadow=False)
    star = [(cos(pi * i / 8) * (.26 if i % 2 else .10), 0, sin(pi * i / 8) * (.26 if i % 2 else .10)) for i in range(16)]
    thing('Hit ' + col, f'Hit {col}', flat(star), g, shadow=False); thing('Hit ' + col, f'Hit {col} core', flat([Vector(p) * .55 + Vector((0, -.01, 0)) for p in star]), k, shadow=False)
shield = mat('Shield', '9FD8F2', alpha=.30); rim = mat('Shield rim', 'E6F8FF', alpha=.9); prism = [mat('Wall ' + n, h, alpha=.22) for n, h in (('a', 'F2A6C8'), ('b', 'A6D8F2'), ('c', 'C9F2A6'), ('d', 'F2E3A0'), ('e', 'C4AEF2'))]
thing('Shield round', 'Shield round', disc(.55), shield, shadow=False); thing('Shield round', 'Shield round rim', torus(.55, .012, n=32), rim, shadow=False)
for i in range(20):                                                          # wall: 5 m wide, 2.6 m high, in the XZ plane
    x = -2.5 + 5 * (i % 10) / 10; z = 1.3 * (i // 10); q = [(x, 0, z), (x + .5, 0, z), (x + .5, 0, z + 1.3), (x, 0, z + 1.3)]
    for k, p in enumerate((q[:3], [q[0], q[2], q[3]])): thing('Shield wall', 'Shield wall', flat(p), prism[(i * 2 + k * 3 + i // 10) % 5], shadow=False)
def flame(coll, s, outer, inner, at=(0, 0, 0)):
    for k, m, y in ((1, outer, 0), (.55, inner, -.02 * s)):
        pts = [(sin(2 * pi * i / 24) * .5 * (1 - .55 * max(0, -cos(2 * pi * i / 24)) ** .7), -cos(2 * pi * i / 24)) for i in range(24)]
        pts = [(x * k * s, y, (z * .8 if z < 0 else z * 1.5) * k * s + (.02 if k < 1 else 0)) for x, z in [(a, b) for a, b in pts]]
        o = thing(coll, coll, flat(pts), m, at, False)
fy, fyi, fr, fri = mat('Flame yellow', 'F6C22E'), mat('Flame yellow inside', 'FFF4B8'), mat('Flame red', 'DE3B22'), mat('Flame red inside', 'FFB067')
flame('Flame yellow', .11, fy, fyi); flame('Flame red', .11, fr, fri); fo = mat('Flame orange', 'F07A22')
for i in range(17): flame('Line of fire', random.uniform(.2, .36), fo, fyi, (-2 + i * .25, random.uniform(-.06, .06), .22))
glow = mat('Purple glow', 'A25BFF', alpha=.35); white = mat('Purple core', 'FFF4FF')
thing('Purple light', 'Purple light core', B('icosphere', subdivisions=3, radius=.5), white, shadow=False)
for r in (.75, 1.1, 1.6): thing('Purple light', f'Purple light {r}', B('icosphere', subdivisions=3, radius=r), glow, shadow=False)
bm = bmesh.new()
for i in range(28):
    a = 2 * pi * i / 28; w = .035; r0, r1 = .5, random.uniform(3, 6); bm.faces.new([bm.verts.new((r * cos(a + d), 0, r * sin(a + d))) for r, d in ((r0, -w), (r1, -w * .8), (r1, w * .8), (r0, w))])
thing('Purple light', 'Purple rays', bm, mat('Purple rays', 'E9C8FF', alpha=.4), shadow=False)
bm = tube([(0, 0, 0), (.25, 0, .30), (.6, 0, .5), (1.0, 0, .55), (1.4, 0, .42)], [.09, .13, .17, .24, .33]); thing('Splash', 'Splash', bm, white, shadow=False)
for _ in range(14): thing('Splash', 'Drop', B('icosphere', subdivisions=1, radius=random.uniform(.02, .06)), white, (random.uniform(.3, 1.9), random.uniform(-.35, .35), random.uniform(.2, 1)), False)
m = bpy.data.materials.new('Purple filter'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a = t.nodes.new('ShaderNodeBsdfTransparent'); a.inputs[0].default_value = (.80, .52, 1, 1); o = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(a.outputs[0], o.inputs[0]); m.surface_render_method = 'BLENDED'
m2 = m.copy(); m2.name = 'Purple filter light'; next(n for n in m2.node_tree.nodes if n.type == 'BSDF_TRANSPARENT').inputs[0].default_value = (.93, .80, 1, 1); thing('Purple filter light', 'Purple filter light', flat([(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)]), m2, shadow=False)          # for the people in front
thing('Purple filter', 'Purple filter', flat([(-2, -2, 0), (2, -2, 0), (2, 2, 0), (-2, 2, 0)]), m, shadow=False)          # sits in front of the camera
for r, n in ((.035, 'glow'), (.015, 'core')): thing('Glowing blade', 'Glowing blade ' + n, cone(r, r * .4, .85, 8), bpy.data.materials['Glow yellow' if n == 'glow' else 'Core yellow'], shadow=False)
# ---- things to wear, placed on the head of the child base (rig units)
green, frame, strap = mat('Green lens', '3FAE4E'), mat('Glasses frame', '2A3A2C'), mat('Goggles strap', '7A4B2A', '5A3620')
EYE = ((.092, -.218, 1.660), (-.092, -.218, 1.660)); BEND = 14     # each side is turned back a little, to follow the face
def swept(bm, x):
    s = 1 if x > 0 else -1; bm.transform(Matrix.Translation((s * .03, -.222, 0)) @ Matrix.Rotation(radians(BEND * s), 4, 'Z') @ Matrix.Translation((-s * .03, .222, 0))); return bm
def eyewear(coll, R, sq, lens, fr_, r, band=None):
    for x, y, z in EYE:
        if lens: thing(coll, coll + ' lens', swept(disc(R, (x, y, z), sq), x), lens, shadow=False)
        thing(coll, coll + ' frame', swept(torus(R, r, sq, at=(x, y, z)), x), fr_, shadow=False)
        s = 1 if x > 0 else -1; thing(coll, coll + ' side', tube([(s * .165, -.185, z), (s * .235, -.08, z), (s * .25, .06, z)], [band or r] * 3, 6), strap if band else fr_, shadow=False)
    thing(coll, coll + ' bridge', tube([(.095 - R, -.222, 1.665), (0, -.232, 1.67), (R - .095, -.222, 1.665)], [r] * 3, 6), fr_, shadow=False)
eyewear('Green glasses', .078, .78, green, frame, .009); eyewear('Green goggles', .086, 1, green, mat('Goggles rim', 'B98A3C', '8C6528'), .017, .02); eyewear('Round glasses', .078, 1, None, mat('Black frame', '18181C'), .007)
# ---- things to hold
cloth, grey, wood = mat('Camouflage cloth', '6C7A4A', '4C5735'), mat('Cauldron grey', '6A6F75', '464A50'), mat('Stick', '7C5A3A', '5C4029')
bm = B('grid', x_segments=16, y_segments=16, size=.42)
for v in bm.verts:
    d = v.co.xy.length; v.co.z = .06 * (1 - (d / .3) ** 2) if d < .3 else -(d - .3) * 1.0 + .02 * sin(9 * (v.co.x + v.co.y)); v.co.xy *= .31 / d * (1 + .25 * (d - .3)) if d > .3 else 1
thing('Cloth', 'Cloth', bm, cloth)
thing('Bag', 'Bag', blob(.20, (1, .8, 1.15), .07), cloth, (0, 0, 0)); 
for s in (-1, 1): thing('Bag', 'Bag sleeve', tube([(s * .12, 0, .1), (s * .24, -.02, .0), (s * .27, -.03, -.16)], [.055, .05, .06]), cloth)
thing('Stick', 'Stick', tube([(0, 0, 0), (.02, 0, .35), (-.01, .01, .7)], [.012, .011, .009], 6), wood)
thing('Puddle', 'Puddle', blob(.6, (1.3, .8, .01), .1), mat('Water', 'A9C4CE'), (0, 0, .015), False)
thing('Leaf', 'Leaf', flat([(0, 0, -.06), (.035, 0, 0), (0, 0, .07), (-.035, 0, 0)]), leaf)
brass = mat('Padlock', 'D8A93A', 'A67A22'); thing('Padlock open', 'Padlock body', B('cube', size=1, matrix=Matrix.Diagonal((.05, .02, .042, 1))), brass); thing('Padlock open', 'Padlock hook', torus(.017, .0045, 1.3, 14, at=(.018, 0, .034)), mat('Steel', 'B9C0C4', '838B90'))
bm = bmesh.new()
for _ in range(700):
    p = Vector((random.uniform(-5, 5), random.uniform(-3, 6), random.uniform(0, 4.5))); l = random.uniform(.18, .34); w = .0035; bm.faces.new([bm.verts.new(p + Vector(q)) for q in ((-w, 0, 0), (w, 0, 0), (w + .05 * l, 0, l), (-w + .05 * l, 0, l))])
thing('Rain', 'Rain', bm, mat('Rain', 'E8F0F4', alpha=.6), shadow=False)
for n, h, s in (('Chaos', 'C2362B', '8E241C'), ('Dragon', '2F63B8', '1F4483'), ('Sunshine', 'EDB422', 'B78412')): k = mat('Pawn ' + n, h, s); thing('Pawn ' + n, 'Pawn', cone(.34, .16, 1.0, 14), k); thing('Pawn ' + n, 'Pawn head', B('icosphere', subdivisions=2, radius=.27), k, (0, 0, 1.15))
# ---- downloaded models, recoloured
def glb(path, coll, scale, mats, keep=lambda n: True):
    old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(ROOT / 'external' / path)); new = [o for o in bpy.data.objects if o not in old]
    for o in [o for o in new if o.type == 'MESH' and keep(o.name)]:
        me = o.data.copy(); me.transform(Matrix.Scale(scale, 4) @ o.matrix_world); thing(coll, coll + ' ' + o.name, me, next(m for k, m in mats if k in o.name))
    for o in new: bpy.data.objects.remove(o)
for n, k in (('Cauldron', .75), ('Cauldron small', .52)): glb('props/cauldron_v1.glb', n, k, (('potion', bpy.data.materials['Water']), ('', grey))); glb('props/cauldron_v1.glb', n + ' empty', k, (('potion', bpy.data.materials.get('Cauldron inside') or mat('Cauldron inside', '33363B')), ('', grey)))
glb('props/acorns_and_oak_leaves_v1.glb', 'Acorns', .42, (('gold', dry), ('bark', wood), ('', mat('Acorn', 'C98F45', '9A6A2E'))))
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=str(OUT)); print('CHECK shapes', len(bpy.data.collections), sorted(c.name for c in bpy.data.collections))
