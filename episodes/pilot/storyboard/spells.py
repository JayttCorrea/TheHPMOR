"""The look of all spells and of the sword charm, for every scene at once.

  blender Placeholders.blend --background --python spells.py

A spell is a small ball of magic that flies: a bright head, curling wisps behind it, loose sparks. It is never a solid bar.
"Spell red" is the flying part (the head is at its origin, it flies towards +X). "Spell trail red" is what stays in the air
for a moment behind it: one metre long, from the wand (0) to the head (1). Everything curls by itself when the scene plays.
To change them by hand, open Placeholders.blend instead; do not run this file after that: it makes them again.
"""
import bpy, bmesh, random
assert bpy.data.filepath.endswith('Placeholders.blend'), 'Run this only on Placeholders.blend: it saves into the open file'
from math import sin, cos, pi
from mathutils import Vector, Matrix
COLOURS = {'red': ('F0402A', 'FFB199'), 'blue': ('4E9CF5', 'C4E4FF'), 'yellow': ('F7B92B', 'FFF0A8'), 'purple': ('8A3FE0', 'E0C2FF')}   # wisps, sparks
LONG, CURL = .46, .062                               # metres: length of the wisps behind the head; how wide they curl
def rgb(h): return (*[((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in bytes.fromhex(h)], 1)
def glow(name, colour, alpha=1):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; e = N('ShaderNodeEmission'); e.inputs[0].default_value = rgb(colour); o = N('ShaderNodeOutputMaterial'); last = e
    if alpha < 1: a = N('ShaderNodeBsdfTransparent'); x = N('ShaderNodeMixShader'); x.inputs[0].default_value = alpha; L(a.outputs[0], x.inputs[1]); L(e.outputs[0], x.inputs[2]); last = x; m.surface_render_method = 'BLENDED'
    L(last.outputs[0], o.inputs[0]); return m
def empty(coll):
    c = bpy.data.collections.get(coll) or bpy.data.collections.new(coll); c.use_fake_user = True
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c); c.asset_mark()
    for o in list(c.objects): bpy.data.objects.remove(o)
    return c
def add(c, name, bm, m, turns=0):                    # turns: how often it curls round in a second
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); me.materials.append(m); o = bpy.data.objects.new(name, me); c.objects.link(o); o.visible_shadow = False
    if turns:
        for f, a in ((0, 0), (24, 2 * pi * turns)): o.rotation_euler.x = a; o.keyframe_insert('rotation_euler', index=0, frame=f)
        o.rotation_euler.x = 0; k = next(k for l in o.animation_data.action.layers for s in l.strips for b in s.channelbags for k in b.fcurves); k.extrapolation = 'LINEAR'
        for p in k.keyframe_points: p.interpolation = 'LINEAR'
    return o
def ribbon(bm, points, width, n=5):                  # a round thread through the points; width(0 to 1)
    rings = []
    for i, p in enumerate(points):
        d = (points[min(i + 1, len(points) - 1)] - points[max(i - 1, 0)]).normalized(); q = d.to_track_quat('X', 'Z').to_matrix(); r = width(i / (len(points) - 1)); rings.append([bm.verts.new(p + q @ Vector((0, r * cos(2 * pi * k / n), r * sin(2 * pi * k / n)))) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
def spark(bm, p, r):                                 # a little star with four points, seen from every side
    six = [bm.verts.new(p + Vector(v) * r) for v in ((1.5, 0, 0), (-1.5, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]; mid = [bm.verts.new(p + Vector((x, y, z)) * r * .17) for x in (1, -1) for y in (1, -1) for z in (1, -1)]
    for i, (x, y, z) in enumerate((x, y, z) for x in (0, 1) for y in (0, 1) for z in (0, 1)): a, b, c = six[x], six[2 + y], six[4 + z]; m = mid[i]; [bm.faces.new(f) for f in ((a, b, m), (b, c, m), (c, a, m))]
for col, (wisp, light) in COLOURS.items():
    r = random.Random(11); far, near, soft = glow(f'Magic {col}', wisp, .80), glow(f'Magic {col} light', light), glow(f'Magic {col} soft', wisp, .28); white = glow('Magic white', 'FFFDF2')
    c = empty('Spell ' + col)
    for name, m, size in ((' halo', soft, .105), (' head', far, .062), (' heart', white, .036)):       # a drop, pointed behind and uneven
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1)
        for v in bm.verts: k = 1 + .10 * sin(5 * v.co.y + 3 * v.co.z) + .08 * sin(7 * v.co.z - 4 * v.co.x); back = max(0, -v.co.x); v.co = Vector((v.co.x * (1 + 1.5 * back), v.co.y * k * (1 - .55 * back), v.co.z * k * (1 - .55 * back))) * size
        add(c, 'Spell ' + col + name, bm, m, 2)
    for j, (m, w, turns) in enumerate(((far, .019, 1.5), (near, .010, -2), (far, .013, 2.5), (near, .007, 1.5))):        # wisps that curl and end in nothing
        bm = bmesh.new(); long = LONG * (1, .8, .65, 1.1)[j]; a = j * 1.7
        ribbon(bm, [Vector((-long * u, CURL * (.35 + 1.1 * u) * sin(a + (7 + j) * u) * (1 - .25 * u), CURL * (.35 + 1.1 * u) * cos(a + (7 + j) * u) * (1 - .25 * u))) for u in (i / 26 for i in range(27))], lambda u, w=w: w * (1 - u) ** .8 * (.75 + .25 * sin(19 * u)) + .0006); add(c, f'Spell {col} wisp {j + 1}', bm, m, turns)
    bm = bmesh.new()
    for i in range(20): u = r.random(); a = r.uniform(0, 2 * pi); q = .03 + .11 * u * r.uniform(.4, 1.2); spark(bm, Vector((-LONG * 1.25 * u + .05, q * cos(a), q * sin(a))), r.uniform(.007, .020) * (1.1 - .6 * u))
    add(c, f'Spell {col} sparks', bm, near, .8)
    c = empty('Spell trail ' + col); bm = bmesh.new(); r = random.Random(5)
    for j in range(7):                               # short broken threads, fainter towards the wand
        u0 = j / 7 + r.uniform(0, .04); u1 = u0 + r.uniform(.07, .12); a = r.uniform(0, 6); ribbon(bm, [Vector((u, .030 * sin(a + 16 * u), .030 * cos(a + 16 * u))) for u in (u0 + (u1 - u0) * i / 9 for i in range(10))], lambda k, u0=u0: .0055 * (.35 + .65 * u0) * sin(pi * k) + .0004)
    add(c, f'Spell trail {col} threads', bm, glow(f'Magic {col} faint', wisp, .55), 1); bm = bmesh.new()
    for i in range(26): u = r.random() ** .7; a = r.uniform(0, 2 * pi); q = r.uniform(.008, .060); spark(bm, Vector((u * .97 + .02, q * cos(a), q * sin(a))), r.uniform(.004, .011) * (.5 + .6 * u))
    add(c, f'Spell trail {col} sparks', bm, near, .5)
# ---- the sword charm (the Most Ancient Blade): a real sword made of light, not a tube
c = empty('Glowing blade'); far, near, soft = (bpy.data.materials[n] for n in ('Magic yellow', 'Magic yellow light', 'Magic yellow soft'))
def sword(w, t, long, wave=0, z0=.02):               # four edges and a point; wave makes the edge burn
    bm = bmesh.new(); rings = []
    for i in range(33):
        u = i / 32; k = (1 - .30 * u) * (1 if u < .84 else max(.0, (1 - u) / .16)); f = 1 + wave * sin(26 * u + .8); g = 1 + wave * sin(26 * u + 3.6); rings.append([bm.verts.new((x, y, z0 + long * u)) for x, y in ((w * k * f, 0), (0, t * k), (-w * k * g, 0), (0, -t * k))])
    for a, b in zip(rings, rings[1:]): [bm.faces.new((a[k], a[(k + 1) % 4], b[(k + 1) % 4], b[k])) for k in range(4)]
    bm.faces.new(rings[0][::-1]); return bm
add(c, 'Blade glow', sword(.062, .040, .88, .22, .0), soft); add(c, 'Blade', sword(.038, .020, .83, .06), far); add(c, 'Blade light', sword(.013, .023, .74), bpy.data.materials['Magic white'])
bm = bmesh.new(); ribbon(bm, [Vector((x, 0, .02 + .9 * x * x * 4)) for x in (-.12 + .24 * i / 14 for i in range(15))], lambda u: .013 * (.45 + .55 * sin(pi * u))); add(c, 'Blade guard', bm, near)
bm = bmesh.new(); r = random.Random(3); [spark(bm, Vector((r.uniform(-.10, .10), r.uniform(-.06, .06), r.uniform(.05, .95))), r.uniform(.006, .015)) for _ in range(16)]; add(c, 'Blade sparks', bm, near)
bpy.data.orphans_purge(do_recursive=False); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile()
print('CHECK spells made:', [k.name for k in bpy.data.collections if k.name.startswith(('Spell', 'Glowing'))], 'faces', sum(len(o.data.polygons) for o in bpy.data.collections['Spell red'].objects))
