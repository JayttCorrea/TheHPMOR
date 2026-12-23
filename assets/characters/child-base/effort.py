"""The effort face: clenched teeth, a squeezed face and sweat drops. Four sliders on the green smiling face.

  blender "Child Base.blend" --background --python effort.py       adds them to a base that does not have them yet

Teeth    the lips pull wide and apart and show clenched teeth (0 = the normal mouth)
Strain   squeezes the face: cheeks up, brows down and together, folds beside the nose and between the brows
Sweat L, Sweat R    a drop appears at the temple (0.15) and runs down to the jaw (1)
The teeth are painted on the filling of the mouth by the material "Mouth", so the lips always cut them off correctly.
"""
import bpy
from math import sin, cos, pi, exp
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
SLIDERS = {'Teeth': 'Lips pulled apart over clenched teeth', 'Strain': 'Squeeze the face, as in hard effort', 'Sweat L': 'A sweat drop on the left: 0.15 at the temple, 1 at the jaw', 'Sweat R': 'As left'}
bell = lambda v, w: exp(-(v / w) ** 2)
def linear(h): return tuple((c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4) for c in (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))) + (1,)
def drive(rig, owner, path, text, name, index=-1):
    d = (owner.driver_add(path, index) if index >= 0 else owner.driver_add(path)).driver; d.type = 'SCRIPTED'; v = d.variables.new(); v.name = 'v'; v.targets[0].id = rig; v.targets[0].data_path = f'pose.bones["face"]["{name}"]'; d.expression = text
def add(rig):
    face = rig.pose.bones['face']
    if 'Teeth' in face: return False
    body, brows = bpy.data.objects['Body'], bpy.data.objects['Eyebrows']; home = body.users_collection[0]
    if bpy.context.object and bpy.context.object.mode != 'OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    for n, note in SLIDERS.items(): face[n] = 0.; face.id_properties_ui(n).update(min=0, max=1, soft_min=0, soft_max=1, default=0., description=note); face.property_overridable_library_set(f'["{n}"]', True)
    # the smooth face, to keep moved points on it
    old = {m: m.show_viewport for m in body.modifiers}; muted = [f for f in body.animation_data.drivers if 'modifiers' in f.data_path] if body.animation_data else []
    for f in muted: f.mute = True
    def surface():
        for m in old: m.show_viewport = m.type == 'SUBSURF'
        bpy.context.view_layer.update(); me = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data; t = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [p.vertices[:] for p in me.polygons]); return t
    skin = surface(); at = lambda x, z, t=None: (t or skin).ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
    def moved(p, q):
        a, b = at(p.x, p.z)[0], at(q.x, q.z)[0]; return Vector((q.x, q.y + b.y - a.y, q.z)) if a and b else q
    key = body.data.shape_keys.key_blocks; co = [d.co.copy() for d in key[0].data]; part = {d.value: i for i, d in enumerate(body.data.attributes['Face part'].data) if d.value}; lids = {i for k, i in part.items() if k % 100 < 41}
    slit = [(k, part[81 + k + o]) for o in (0, 100) for k in range(12) if 81 + k + o in part]; mz = sum(co[i].z for _, i in slit) / len(slit); wide = max(co[i].x for _, i in slit)
    # ---- lips apart over the teeth
    def grin(p):
        x, z = p.x, p.z - mz
        if p.y > -.09 or not -.085 < z < .055 or abs(x) > .10: return p
        span = max(0, 1 - (abs(x) / (wide * 1.05)) ** 5); beside = 1 if abs(x) < wide else bell(abs(x) - wide, .036)
        dx = .62 * (x if abs(x) < wide else wide * (1 if x > 0 else -1)) * beside * bell(z, .032); dz = (.0150 * span * bell(max(0, z - .006), .024)) if z > .00005 else (-.0165 * span * bell(max(0, -z - .006), .036)) if z < -.00005 else 0
        dz -= .0035 * (1 - span) * beside * bell(z, .02) * bell(max(0, abs(x) - wide), .02); return moved(p, p + Vector((dx, 0, dz)))
    # ---- the squeezed face
    zb = [v.co for v in brows.data.vertices]; inner = min((v for v in zb if v.x > 0), key=lambda v: v.x); eye = rig.data.bones['eye.L'].head_local
    def squeeze(i, p):
        if p.y > -.03 or p.z < mz - .10 or i in lids: return p
        s = 1 if p.x > 0 else -1; k = bell(abs(p.x) - .074, .030) * bell(p.z - (eye.z - .058), .021); n = bell(p.x, .026) * bell(p.z - (mz + .042), .02); c = bell(p.x, .035) * bell(p.z - (mz - .045), .022)
        return p + Vector((0, 0, .0125 * k + .0045 * n + .0060 * c)) + Vector((.45 * s, -.9, 0)) * .0095 * k
    def shape(o, name, new):
        k = o.shape_key_add(name=name, from_mix=False)
        for d, q in zip(k.data, new): d.co = q
        drive(rig, k, 'value', 'v', name); return k
    shape(body, 'Teeth', [grin(p) for p in co]); shape(body, 'Strain', [squeeze(i, p) for i, p in enumerate(co)])
    base = [d.co.copy() for d in brows.data.shape_keys.key_blocks[0].data]; far = max(p.x for p in base); out = []
    for p in base:
        s = 1 if p.x > 0 else -1; t = (abs(p.x) - inner.x) / (far - inner.x); out.append(moved(p, p + Vector((-s * .011 * (1 - t), 0, -.0125 - .0050 * (1 - t)))))
    shape(brows, 'Strain', out)
    # ---- folds: ink lines on the squeezed face, with no width until Strain is used
    face['Teeth'] = face['Strain'] = 1.; rig.update_tag(); tight = surface(); face['Teeth'] = face['Strain'] = 0.
    def curve(a, b, c, n=12): return [(a[0] * (1 - t) ** 2 + 2 * b[0] * t * (1 - t) + c[0] * t * t, a[1] * (1 - t) ** 2 + 2 * b[1] * t * (1 - t) + c[1] * t * t) for t in (i / n for i in range(n + 1))]
    zi = inner.z - .017; lines = [(curve((.031, mz + .044), (.056, mz + .038), (.068, mz + .004)), .0019), (curve((.050, eye.z - .049), (.078, eye.z - .058), (.104, eye.z - .046)), .0013), (curve((.0105, zi + .017), (.0065, zi + .004), (.0100, zi - .012)), .0016)]; thin, full, quads = [], [], []
    for pts, w in lines:
        for s in (1, -1):
            for i, (x, z) in enumerate(pts):
                t = i / (len(pts) - 1); d = Vector((pts[min(i + 1, len(pts) - 1)][0] - pts[max(i - 1, 0)][0], pts[min(i + 1, len(pts) - 1)][1] - pts[max(i - 1, 0)][1])).normalized(); h = w * (sin(pi * min(1, t * .9 + .1)) ** .7)
                for side in (1, -1):
                    for lst, hh in ((thin, 0), (full, h)): x_, z_ = (x - d.y * hh * side) * s, z + d.x * hh * side; q, nn, _, _ = at(x_, z_, tight); lst.append(q + nn * .0022)
                if i: k = len(thin); quads.append((k - 4, k - 3, k - 1, k - 2) if s > 0 else (k - 3, k - 4, k - 2, k - 1))
    m = bpy.data.meshes.new('Effort lines'); m.from_pydata(thin, [], quads); o = bpy.data.objects.new('Effort lines', m); home.objects.link(o); ink = bpy.data.materials['Lash'].copy(); ink.name = 'Fold line'; ink.use_backface_culling = False; m.materials.append(ink)
    o.shape_key_add(name='Basis'); shape(o, 'Strain', full); g = o.vertex_groups.new(name='head'); g.add(range(len(thin)), 1, 'REPLACE'); a = o.modifiers.new('Skeleton', 'ARMATURE'); a.object = rig; o.parent = rig
    for p in ('hide_viewport', 'hide_render'): drive(rig, o, p, 'v < .05', 'Strain')
    # ---- teeth: painted by the material on the filling of the mouth
    q = body.data.attributes.new('Teeth place', 'FLOAT_VECTOR', 'POINT')
    for k, i in slit: q.data[i].vector = (co[i].x / wide, 0 if k < 6 else 1, 0)
    body['Teeth'] = 0.; drive(rig, body, '["Teeth"]', 'v', 'Teeth'); t = bpy.data.materials['Mouth'].node_tree; N, L = t.nodes, t.links
    def math(op, a, b=None, c=None):
        n = N.new('ShaderNodeMath'); n.operation = op
        for s, v in zip(n.inputs, (a, b, c)):
            if v is None: continue
            if isinstance(v, (int, float)): s.default_value = v
            else: L.new(v, s)
        return n.outputs[0]
    def attr(kind, name): n = N.new('ShaderNodeAttribute'); n.attribute_type = kind; n.attribute_name = name; return n
    xyz = N.new('ShaderNodeSeparateXYZ'); L.new(attr('GEOMETRY', 'Teeth place').outputs['Vector'], xyz.inputs[0]); u, v = xyz.outputs[0], xyz.outputs[1]
    gap = math('LESS_THAN', math('ABSOLUTE', math('SUBTRACT', math('FRACT', math('ADD', math('MULTIPLY', u, 3.0), .5)), .5)), .045); bite = math('LESS_THAN', math('ABSOLUTE', math('SUBTRACT', v, .47)), .040); line = math('MAXIMUM', gap, bite); edge = math('GREATER_THAN', math('ABSOLUTE', u), .93)
    def mix(f, a, b, name):
        n = N.new('ShaderNodeMix'); n.data_type = 'RGBA'; n.name = n.label = name; L.new(f, n.inputs[0])
        for s, c in ((n.inputs[6], a), (n.inputs[7], b)):
            if isinstance(c, tuple): s.default_value = c
            else: L.new(c, s)
        return n.outputs[2]
    dark = N['Color'].outputs[0]; goes = [l.to_socket for l in dark.links]; teeth = mix(line, linear('FFFBF2'), linear('A98F86'), 'Teeth and gaps'); teeth = mix(edge, teeth, dark, 'Dark corners')
    shown = mix(math('GREATER_THAN', attr('OBJECT', 'Teeth').outputs['Fac'], .12), dark, teeth, 'Teeth shown'); [L.new(shown, s) for s in goes]
    # ---- sweat drops
    ring, rows = 14, 10; H, Wd = .056, .0175; prof = [(Wd * sin(pi * j / rows) * sin(pi * j / rows / 2) ** 1.4 * 1.25, H * (.5 - j / rows)) for j in range(rows + 1)]; P, F, M = [], [], []
    def part_(prof, grow, turned, mat, shift=(0, 0, 0), flat=.62):
        k = len(P)
        for r, z in prof:
            for i in range(ring): a_ = 2 * pi * i / ring; P.append(Vector(((r + grow) * cos(a_), (r + grow) * sin(a_) * flat, z + (grow if z > 0 else -grow) * (abs(z) / (H / 2)))) + Vector(shift))
        for j in range(len(prof) - 1):
            for i in range(ring): f = (k + j * ring + i, k + (j + 1) * ring + i, k + (j + 1) * ring + (i + 1) % ring, k + j * ring + (i + 1) % ring); F.append(f[::-1] if turned else f); M.append(mat)
    part_(prof, 0, False, 0); part_(prof, .0021, True, 1); part_([(.0034 * sin(pi * j / 6), .0120 * (.5 - j / 6)) for j in range(7)], 0, False, 2, (-.0058, -.0092, -.0119), .4)
    m = bpy.data.meshes.new('Sweat drop'); m.from_pydata(P, [], F); m.polygons.foreach_set('material_index', M)
    for f in m.polygons: f.use_smooth = True
    def plain(name, colour): w = bpy.data.materials['Lash'].copy(); w.name = name; w.node_tree.nodes['Color'].outputs[0].default_value = linear(colour); w.diffuse_color = linear(colour); w.use_backface_culling = False; return w
    for w in (plain('Sweat', '8FD3F2'), bpy.data.materials['Ink'], plain('Sweat shine', 'FFFFFF')): m.materials.append(w)
    for s, T in ((1, 'L'), (-1, 'R')):
        way = Vector((-s * .80, .60, 0)); pts = [skin.ray_cast(Vector((0, 0, eye.z + dz)) - way * .5 + Vector((s * dx, 0, 0)), way) for dz, dx in ((.058, .012), (-.020, .012), (-.105, .012))]; A, B_, C = (h[0] - way * .008 for h in pts)
        o = bpy.data.objects.new('Sweat ' + T, m); home.objects.link(o); b = rig.data.bones['head']; o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
        o.rotation_euler = (0, 0, (-way).to_track_quat('-Y', 'Z').to_euler().z)
        for k in range(3): a_, b_, c_ = A[k], -3 * A[k] + 4 * B_[k] - C[k], 2 * A[k] - 4 * B_[k] + 2 * C[k]; drive(rig, o, 'location', f'{a_:.5f} + {b_:.5f} * max(0, v - .15) / .85 + {c_:.5f} * (max(0, v - .15) / .85) ** 2', 'Sweat ' + T, k); drive(rig, o, 'scale', 'min(1, .01 + v / .15)', 'Sweat ' + T, k)
        for p in ('hide_viewport', 'hide_render'): drive(rig, o, p, 'v < .01', 'Sweat ' + T)
    for m_, on in old.items(): m_.show_viewport = on
    for f in muted: f.mute = False
    bpy.context.view_layer.update(); return True
if __name__ == '__main__':
    rig = bpy.data.objects['Child rig']; new = add(rig)
    if new:
        rig.select_set(True); bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='POSE'); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile()
    print('CHECK effort face', 'added' if new else 'was already there')
