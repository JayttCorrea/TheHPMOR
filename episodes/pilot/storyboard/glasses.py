"""Green safety glasses for Placeholders.blend: one curved see-through piece with a nose notch, and broad arms. Also one single acorn.

  blender Placeholders.blend --background --python glasses.py

Replaces the shapes inside the collections "Green glasses" (Chaos), "Green goggles" (Dragon: the same, with a brass edge) and "Acorn".
Every scene file follows. In Blender: the material "Green glass" sets how green it is (node "Glass colour").
"""
import bpy
from math import sin, cos, pi
from mathutils import Vector
W, FRONT, DEEP = .178, -.236, .130            # half width, front of the glass, how far the sides go back (rig units)
def rgb(h): return [((v / 255 + .055) / 1.055) ** 2.4 for v in bytes.fromhex(h)] + [1]
def fresh(name):
    if name in bpy.data.materials: bpy.data.materials.remove(bpy.data.materials[name])
    m = bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m, m.node_tree.nodes, m.node_tree.links
def glass(name, tint, milk, colour):          # the colour of what is behind is filtered, plus a little green of its own
    m, N, L = fresh(name); m.surface_render_method = 'BLENDED'; m.use_transparency_overlap = False; m.diffuse_color = (*rgb(colour)[:3], .5)
    t = N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*tint, 1); t.name = t.label = 'Glass colour'; e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = rgb(colour); x = N.new('ShaderNodeMixShader'); x.inputs[0].default_value = milk; x.label = 'How milky'
    L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0]); return m
def shine(m):                                 # light on the glass: two slanting bands on each side, part of the glass itself
    N, L = m.node_tree.nodes, m.node_tree.links; a = N.new('ShaderNodeAttribute'); a.attribute_name = 'place'; q = N.new('ShaderNodeSeparateXYZ'); L.new(a.outputs['Vector'], q.inputs[0])
    def math(op, a_, b_):
        n = N.new('ShaderNodeMath'); n.operation = op
        for k, v in enumerate((a_, b_)): L.new(v, n.inputs[k]) if hasattr(v, 'node') else setattr(n.inputs[k], 'default_value', v)
        return n.outputs[0]
    u, v = q.outputs[0], q.outputs[1]; t = math('SUBTRACT', u, math('MULTIPLY', math('SUBTRACT', v, .5), .14)); band = None
    for at, wide in ((.37, .042), (.485, .017), (-.55, .042), (-.435, .017)): b = math('LESS_THAN', math('ABSOLUTE', math('SUBTRACT', t, at), 0), wide); band = math('MAXIMUM', band, b) if band else b
    band = math('MULTIPLY', band, math('LESS_THAN', math('ABSOLUTE', math('SUBTRACT', v, .52), 0), .36)); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (1, 1, 1, 1); x = N.new('ShaderNodeMixShader'); out = next(n for n in N if n.type == 'OUTPUT_MATERIAL'); L.new(math('MULTIPLY', band, .30), x.inputs[0]); L.new(out.inputs[0].links[0].from_socket, x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], out.inputs[0]); return m
def flat(name, colour): m, N, L = fresh(name); m.diffuse_color = rgb(colour); e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = rgb(colour); L.new(e.outputs[0], N.new('ShaderNodeOutputMaterial').inputs[0]); return m

ease = lambda t: (lambda t: t * t * (3 - 2 * t))(max(0, min(1, t)))
# upper and lower edge of the glass, from the nose (0) to the hinge (1): change these heights to change the shape
TOP = [(0, 1.735), (.25, 1.740), (.50, 1.739), (.75, 1.729), (1, 1.706)]
LOW = [(0, 1.667), (.09, 1.658), (.18, 1.616), (.29, 1.583), (.43, 1.573), (.60, 1.583), (.80, 1.612), (1, 1.646)]
def smooth(row, u):                           # a smooth line through the points
    u = abs(u); P = [(-row[1][0], row[1][1]), *row, (2 - row[-2][0], 2 * row[-1][1] - row[-2][1])]; i = max(k for k in range(1, len(P) - 2) if P[k][0] <= u + 1e-9); (x0, a), (x1, b), (x2, c), (x3, d) = P[i - 1:i + 3]; w = x2 - x1; t = (u - x1) / w
    m, n = (c - a) / (x2 - x0) * w, (d - b) / (x3 - x1) * w; return (2 * t ** 3 - 3 * t * t + 1) * b + (t ** 3 - 2 * t * t + t) * m + (3 * t * t - 2 * t ** 3) * c + (t ** 3 - t * t) * n
top = lambda u: smooth(TOP, u)
low = lambda u: smooth(LOW, u)
def spot(u, v, out=0): k = abs(u) ** 2.5; return Vector((u * W, FRONT - out + DEEP * k, low(u) + (top(u) - low(u)) * v))         # u from side to side, v from bottom to top
def put(coll, name, verts, faces, mat, smooth=True):
    m = bpy.data.meshes.new(name); m.from_pydata(verts, [], faces); m.materials.append(mat); o = bpy.data.objects.new(name, m); coll.objects.link(o); o.visible_shadow = False
    for f in m.polygons: f.use_smooth = smooth
    return o
def tube(way, r, n=6, ring=True):             # a thin round edge along a closed or open way
    P, F, k = [], [], len(way)
    for i, p in enumerate(way):
        d = (way[(i + 1) % k if ring else min(i + 1, k - 1)] - way[i - 1 if ring or i else 0]).normalized(); a = d.cross(Vector((0, 1, 0))); a = a.normalized() if a.length > .2 else d.cross(Vector((0, 0, 1))).normalized(); b = d.cross(a)
        P += [p + (a * cos(2 * pi * j / n) + b * sin(2 * pi * j / n)) * r for j in range(n)]
    for i in range(k if ring else k - 1):
        for j in range(n): F.append((i * n + j, i * n + (j + 1) % n, (i + 1) % k * n + (j + 1) % n, (i + 1) % k * n + j))
    return P, F
def arm(s):                                   # broad at the hinge, narrower and bent down behind the ear: upper and lower edge
    U, D = [], []
    for i in range(17):
        t = i / 16; y = FRONT + DEEP + .005 + .252 * t; x = s * (W + .003 + .010 * sin(pi * min(1, t * 1.2)) - .010 * ease((t - .7) / .3)); mid = 1.676 + .008 * t - .062 * ease((t - .60) / .40) ** 1.4; h = .0235 - .012 * ease(t / .7) - .002 * t
        U.append(Vector((x, y, mid + h))); D.append(Vector((x, y, mid - h)))
    return U, D
def make(name, edge, clear, arms):
    c = bpy.data.collections[name]
    for o in list(c.objects): bpy.data.objects.remove(o)
    n, h = 64, 10; at = lambda i, j: spot(-1 + 2 * i / n, j / h)
    put(c, name + ' lens', [at(i, j) for i in range(n + 1) for j in range(h + 1)], [(i * (h + 1) + j, (i + 1) * (h + 1) + j, (i + 1) * (h + 1) + j + 1, i * (h + 1) + j + 1) for i in range(n) for j in range(h)], clear); q = c.objects[name + ' lens'].data.attributes.new('place', 'FLOAT_VECTOR', 'POINT'); q.data.foreach_set('vector', [x for i in range(n + 1) for j in range(h + 1) for x in (-1 + 2 * i / n, j / h, 0)])
    put(c, name + ' edge', *tube([at(i, 0) for i in range(n)] + [at(n, j) for j in range(h)] + [at(i, h) for i in range(n, 0, -1)] + [at(0, j) for j in range(h, 0, -1)], .0030 if name == 'Green glasses' else .0052), edge)
    for s, T in ((1, 'left'), (-1, 'right')):
        U, D = arm(s); k = len(U); put(c, f'{name} arm {T}', U + D, [(i, i + 1, k + i + 1, k + i) for i in range(k - 1)], arms); put(c, f'{name} arm edge {T}', *tube(U + D[::-1], .0026 if name == 'Green glasses' else .0045), edge)
        hinge = [Vector((s * (W + .002), FRONT + DEEP + .002, 1.676 + .017 * q)) for q in (-1, 1)]; put(c, f'{name} hinge {T}', *tube([hinge[0], hinge[1]], .0062, 8, False), edge)
clear = shine(glass('Green glass', (.34, .90, .42), .10, '3FAE4E')); arms = glass('Green glass arms', (.22, .72, .30), .35, '3FAE4E')
make('Green glasses', flat('Green glass edge', '1F6B34'), clear, arms); make('Green goggles', flat('Goggles edge', '9A7430'), clear, arms)
# ---- one acorn, taken out of the bunch
c = bpy.data.collections.get('Acorn') or bpy.data.collections.new('Acorn')
for o in list(c.objects): bpy.data.objects.remove(o)
if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
c.use_fake_user = True; c.asset_mark(); got = []
for o in bpy.data.collections['Acorns'].objects:
    if 'gold' in o.name: continue
    m = o.data; near = {}; root = list(range(len(m.vertices)))
    def find(i):
        while root[i] != i: root[i] = root[root[i]]; i = root[i]
        return i
    for e in m.edges: a, b = map(find, e.vertices); root[a] = b
    same = {}                                 # pieces that touch count as one
    for v in m.vertices: near.setdefault(find(v.index), []).append(v.index)
    co = [o.matrix_world @ v.co for v in m.vertices]; edge = min(p.x for p in co) + .052; keep = {i for g in near.values() if sum(co[i].x for i in g) / len(g) < edge for i in g}; ids = {v: k for k, v in enumerate(sorted(keep))}; F = [[ids[v] for v in f.vertices] for f in m.polygons if all(v in keep for v in f.vertices)]
    got.append((o, [co[v] for v in ids], F))
mid = lambda k: (max(p[k] for g in got for p in g[1]) + min(p[k] for g in got for p in g[1])) / 2; at = Vector((mid(0), mid(1), mid(2)))
for o, V, F in got: put(c, 'Acorn ' + o.name.split('-')[-1], [v - at for v in V], F, o.data.materials[0]); print('CHECK acorn part', o.name, len(V), len(F), [round(max(v[k] for v in V) - min(v[k] for v in V), 3) for k in range(3)])
bpy.data.orphans_purge(do_local_ids=True, do_linked_ids=False, do_recursive=True); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile(); print('CHECK glasses made')
