"""Turn the dressed Child Base v3 into the shared base for every child character.

  blender --background "../uniform/Uniform.blend" --python rig.py -- "Child Base.blend"

Adds a skeleton with leg and arm IK, eyebrows, face controls, body variations and an outfit switch.
Sliders sit on the control bones "face", "settings" and "fingers"; click one in Pose Mode and open the
sidebar (N), tab Item. Feet stand at z = 0, front is -Y.
"""
import bpy, sys
from math import acos, degrees, radians, sin, cos, sqrt, exp, pi
from pathlib import Path
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
from mathutils.interpolate import poly_3d_calc
target = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
if target.exists(): raise FileExistsError('Choose a new file name; existing edits are never replaced.')
SC, FLOOR, TALL = 1.055215, .95, 1.90          # model scale; lift that puts the boots on z = 0; height of the model
HEIGHT = 1.45                                  # default height in metres
def W(p): p = Vector(p); return Vector((p.x, p.y, p.z - .9)) * SC + Vector((0, 0, FLOOR))
def N(p): return (p - Vector((0, 0, FLOOR))) / SC + Vector((0, 0, .9))
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def bell(d, r): return exp(-(d / r) ** 2)
scene = bpy.context.scene; body = bpy.data.objects['Body']
clothes = {o.name: o for o in bpy.data.collections['Uniform'].objects}
eyes = {t: bpy.data.objects['Eye ' + t] for t in 'LR'}
seen = set()
for o in [body, *clothes.values()]:            # stand on the floor
    if o.data.name not in seen: o.data.transform(Matrix.Translation((0, 0, FLOOR))); seen.add(o.data.name)
for e in eyes.values(): e.location.z += FLOOR
bpy.context.view_layer.update()

# ---------------------------------------------------------------- skeleton
arm = bpy.data.armatures.new('Child skeleton'); rig = bpy.data.objects.new('Child rig', arm)
scene.collection.objects.link(rig); rig.show_in_front = True; arm.display_type = 'WIRE'
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = rig; rig.select_set(True); bpy.ops.object.mode_set(mode='EDIT')
FRONT_, REAR_, UP = Vector((0, -1, 0)), Vector((0, 1, 0)), Vector((0, 0, 1))
def bone(name, a, z, parent=None, bend=FRONT_, joined=False, deform=True):   # +X rotation bends toward `bend`
    e = arm.edit_bones.new(name); e.head, e.tail = a, z; e.align_roll(bend); e.use_deform = deform
    if parent: e.parent = arm.edit_bones[parent]; e.use_connect = joined
    return e
bone('root', (0, 0, 0), (0, -.25, 0), None, UP, deform=False)
bone('hips', W((0, .01, .72)), W((0, -.005, .90)), 'root')
bone('spine', W((0, -.005, .90)), W((0, .02, 1.10)), 'hips', joined=True)
bone('chest', W((0, .02, 1.10)), W((0, .032, 1.30)), 'spine', joined=True)
bone('neck', W((0, .032, 1.30)), W((0, .03, 1.42)), 'chest', joined=True)
bone('head', W((0, .03, 1.42)), W((0, 0, 1.79)), 'neck', joined=True)
FINGERS = {  # knuckle, two joints and tip; the joints sit in the middle of the rings of the mesh, where it can bend
    'index': ((0.4964, -0.0712, 0.7681), (0.5029, -0.074, 0.743), (0.5066, -0.0759, 0.729), (0.5144, -0.0782, 0.7027)),
    'middle': ((0.5035, -0.0425, 0.769), (0.5112, -0.0444, 0.7389), (0.5154, -0.0451, 0.7229), (0.5233, -0.0465, 0.6919)),
    'ring': ((0.5035, -0.0155, 0.767), (0.5103, -0.0134, 0.7416), (0.5137, -0.0121, 0.7267), (0.5211, -0.0108, 0.6999)),
    'little': ((0.4955, 0.008, 0.7625), (0.4983, 0.0128, 0.7476), (0.5003, 0.0143, 0.7392), (0.5049, 0.0155, 0.7238))}
THUMB = ((.456, -.045, .826), (.4382, -.078, .806), (.4400, -.089, .782), (.4412, -.0955, .757))
for side, t in ((1, 'L'), (-1, 'R')):
    P = lambda x, y, z: W((x * side, y, z)); inward = Vector((-side, 0, 0))
    bone('shoulder.' + t, P(.03, .02, 1.25), P(.17, .024, 1.235), 'chest', UP)
    bone('upper_arm.' + t, P(.18, .024, 1.215), P(.321, .029, 1.023), 'shoulder.' + t)
    bone('forearm.' + t, P(.321, .029, 1.023), P(.455, -.031, .84), 'upper_arm.' + t, joined=True)
    bone('hand.' + t, P(.455, -.031, .84), P(.495, -.030, .772), 'forearm.' + t, inward, True)
    for f, pts in {**FINGERS, 'thumb': THUMB}.items():
        parent = 'hand.' + t
        for k in range(3):
            bone(f'{f}.{k + 1}.{t}', P(*pts[k]), P(*pts[k + 1]), parent, REAR_ + inward * .3 if f == 'thumb' else inward, k > 0)
            parent = f'{f}.{k + 1}.{t}'
    hip, knee, ankle, toe = P(.098, .014, .72), P(.107, .004, .412), P(.129, .047, .091), P(.145, -.13, .02)
    bone('thigh.' + t, hip, knee, 'hips'); bone('shin.' + t, knee, ankle, 'thigh.' + t, REAR_, True)
    bone('foot.' + t, ankle, toe, 'shin.' + t, UP, True)
    bone('foot_ik.' + t, ankle, toe, 'root', UP, deform=False)
    bone('hand_ik.' + t, P(.455, -.031, .84), P(.495, -.030, .772), 'root', inward, deform=False)
    for name, a, m, z in (('knee', hip, knee, ankle), ('elbow', P(.18, .024, 1.215), P(.321, .029, 1.023), P(.455, -.031, .84))):
        away = FRONT_ if name == 'knee' else REAR_; spot = m + away * .42
        bone(f'{name}.{t}', spot, spot + away * .07, 'root', UP, deform=False)
bone('look', Vector((0, -.75, eyes['L'].location.z)), Vector((0, -.85, eyes['L'].location.z)), 'head', UP, deform=False)
for side, t in ((1, 'L'), (-1, 'R')):
    c = eyes[t].location; d = Vector((sin(radians(9)) * side, -cos(radians(9)), 0)); far = c + d * .62
    bone('eye.' + t, c, c + d * .07, 'head', UP, deform=False); bone('look.' + t, far, far + d * .05, 'look', UP, deform=False)
top = W((0, 0, 1.80)).z
bone('face', Vector((0, -.30, eyes['L'].location.z - .10)), Vector((0, -.30, eyes['L'].location.z)), 'head', FRONT_, deform=False)
bone('settings', Vector((0, 0, top + .12)), Vector((0, 0, top + .20)), 'root', FRONT_, deform=False)
for side, t in ((1, 'L'), (-1, 'R')):
    a = W((.575 * side, -.03, .775)); bone('fingers.' + t, a, a + Vector((.02 * side, 0, -.05)), 'hand.' + t, Vector((-side, 0, 0)), deform=False)
    for f in (*FINGERS, 'thumb'): bone(f'curl_{f}.{t}', a, a + Vector((0, 0, -.03)), 'hand.' + t, Vector((-side, 0, 0)), deform=False)
bpy.ops.object.mode_set(mode='OBJECT')

# ---------------------------------------------------------------- controls: sliders on the control bones
HOME = {}                                      # slider name -> the bone it sits on
def control(home, name, value, low, high, note):
    p = rig.pose.bones[home]; key = name if home in ('face', 'settings') else f'{name} {home[-1]}'; HOME[key] = (home, name)
    p[name] = value; ui = p.id_properties_ui(name)
    ui.update(min=low, max=high, soft_min=low, soft_max=high, default=value, description=note)
    p.property_overridable_library_set(f'["{name}"]', True)
def drive(owner, path, text, index=-1, **uses):                              # text is an expression of the named controls
    f = owner.driver_add(path, index) if index >= 0 else owner.driver_add(path)
    d = f.driver; d.type = 'SCRIPTED'
    for var, name in uses.items():
        v = d.variables.new(); v.name = var; v.targets[0].id = rig; v.targets[0].data_path = 'pose.bones["{}"]["{}"]'.format(*HOME[name])
    d.expression = text
CONTROLS = [
    ('settings', 'Body: Height', HEIGHT, 1.0, 1.9, 'Standing height in metres, with boots'),
    ('settings', 'Body: Build', 0.0, -1, 1, 'Slim to heavy; the clothes follow'),
    ('settings', 'Body: Head size', 1.0, .85, 1.15, 'Larger heads look younger'),
    ('settings', 'Look: Face', 0.0, -1, 1, 'Narrow to round cheeks and jaw'),
    ('settings', 'Look: Chin', 0.0, -1, 1, 'Short to long and pointed'),
    ('settings', 'Look: Nose', 0.0, -1, 1, 'Small to large'),
    ('settings', 'Look: Ears', 0.0, -1, 1, 'Small to large'),
    ('settings', 'Look: Eye size', 0.0, -1, 1, 'Small to large'),
    ('settings', 'Look: Brows', 0.0, -1, 1, 'Thin to thick'),
    ('face', 'Blink L', 0.0, 0, 1, 'Close the left eye'), ('face', 'Blink R', 0.0, 0, 1, 'Close the right eye'),
    ('face', 'Eyes wide', 0.0, 0, 1, 'Raise the upper lids'), ('face', 'Squint', 0.0, 0, 1, 'Raise the lower lids'),
    ('face', 'Lids slant', 0.0, -1, 1, 'Sad to angry upper lids'), ('face', 'Happy eyes', 0.0, 0, 1, 'Closed in an upward arc'), ('face', 'Iris size', 0.0, -1, 1, 'Small when frightened, large when moved'),
    ('face', 'Brows up L', 0.0, -1, 1, 'Lower to raise'), ('face', 'Brows up R', 0.0, -1, 1, 'Lower to raise'),
    ('face', 'Brows angry', 0.0, -1, 1, 'Worried to angry'),
    ('face', 'Mouth open', 0.0, 0, 1, 'Open the mouth'), ('face', 'Mouth narrow', 0.0, -1, 1, 'Wide to small and round'),
    ('face', 'Smile L', 0.0, -1, 1, 'Frown to smile'), ('face', 'Smile R', 0.0, -1, 1, 'Frown to smile'),
    ('settings', 'Outfit: Uniform', 1, 0, 1, '1 = army uniform, 0 = T-shirt and shorts'),
    ('settings', 'Outfit: Ribbon', 1, 0, 1, 'Arm ribbon on the uniform'), ('settings', 'Outfit: Patch', 1, 0, 1, 'Army patch on the uniform'),
    ('settings', 'Drag: Foot L', 1.0, 0, 1, '1 = drag the foot box, 0 = rotate the leg joints'), ('settings', 'Drag: Foot R', 1.0, 0, 1, 'As left'),
    ('settings', 'Drag: Hand L', 0.0, 0, 1, '1 = drag the hand box, 0 = rotate the arm joints'), ('settings', 'Drag: Hand R', 0.0, 0, 1, 'As left')]
for t in 'LR':
    CONTROLS.append(('fingers.' + t, 'Fist', 0.0, 0, 1, 'Close the whole hand'))
    CONTROLS += [('fingers.' + t, 'Curl ' + f, 0.0, -.3, 1, 'Bend this finger') for f in (*FINGERS, 'thumb')]
for c in CONTROLS: control(*c)
rig.lock_scale = (True,) * 3

def pole_angle(first, last, spot):
    n = (last.tail_local - first.head_local).cross(spot - first.head_local); along = first.tail_local - first.head_local
    v = n.cross(along); u = first.matrix_local.to_3x3().col[0]; a = u.angle(v)
    return -a if u.cross(v).angle(along) < 1 else a
for t in 'LR':
    for part, a, b, end, spot in (('Foot', 'thigh', 'shin', 'foot', 'knee'), ('Hand', 'upper_arm', 'forearm', 'hand', 'elbow')):
        k = rig.pose.bones[f'{b}.{t}'].constraints.new('IK'); k.name = 'Limb IK'; k.target = k.pole_target = rig
        k.subtarget, k.pole_subtarget, k.chain_count = f'{end}_ik.{t}', f'{spot}.{t}', 2; k.use_stretch = False
        k.pole_angle = pole_angle(arm.bones[f'{a}.{t}'], arm.bones[f'{b}.{t}'], arm.bones[f'{spot}.{t}'].head_local)
        r = rig.pose.bones[f'{end}.{t}'].constraints.new('COPY_ROTATION'); r.name = 'Follow IK control'; r.target = rig; r.subtarget = f'{end}_ik.{t}'
        for c in (k, r): drive(c, 'influence', 'i', i=f'Drag: {part} {t}')
    k = rig.pose.bones['eye.' + t].constraints.new('DAMPED_TRACK'); k.name = 'Look at'; k.target = rig; k.subtarget = 'look.' + t; k.track_axis = 'TRACK_Y'
# fingers: hidden helper bones turn with the sliders, and each finger joint adds that turn to its own
for t in 'LR':
    for f in (*FINGERS, 'thumb'):
        h = rig.pose.bones[f'curl_{f}.{t}']; h.rotation_mode = 'XYZ'; most = 45 if f == 'thumb' else 82
        drive(h, 'rotation_euler', f'radians({most}) * min(1, a + c)', 0, a='Fist ' + t, c=f'Curl {f} {t}')
        for k in (1, 2, 3):
            c = rig.pose.bones[f'{f}.{k}.{t}'].constraints.new('COPY_ROTATION'); c.name = 'Finger sliders'; c.target = rig; c.subtarget = h.name
            c.mix_mode = 'ADD'; c.owner_space = c.target_space = 'LOCAL'

# clickable shapes: plain wire objects that never render
def wire(name, loops):
    pts, edges = [], []
    for loop, closed in loops:
        n = len(pts); pts += loop; edges += [(n + i, n + i + 1) for i in range(len(loop) - 1)] + ([(n + len(loop) - 1, n)] if closed else [])
    m = bpy.data.meshes.new('Control ' + name); m.from_pydata(pts, edges, []); o = bpy.data.objects.new('Control ' + name, m); return o
def ring(axis, r=1, n=32, at=(0, 0, 0)):
    out = []
    for i in range(n):
        a = 2 * pi * i / n; p = [cos(a) * r, sin(a) * r]; p.insert(axis, 0); out.append(tuple(q + w for q, w in zip(p, at)))
    return out
arrow = [(-.12, 1.0, 0), (-.12, 1.25, 0), (-.28, 1.25, 0), (0, 1.55, 0), (.28, 1.25, 0), (.12, 1.25, 0), (.12, 1.0, 0)]
cube = [([(x, y, z) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], True) for z in (-1, 1)] + [([(x, y, -1), (x, y, 1)], False) for x in (-1, 1) for y in (-1, 1)]
gear = [(cos(2 * pi * i / 32) * (1 if i % 4 < 2 else .76), sin(2 * pi * i / 32) * (1 if i % 4 < 2 else .76), 0) for i in range(32)]
flat = lambda loop: [(x, z, y) for x, y, z in loop]
SHAPE = {'ground': wire('ground', [(ring(2), True), (arrow, False)]), 'ring': wire('ring', [(ring(1), True)]), 'box': wire('box', cube),
         'ball': wire('ball', [(ring(k), True) for k in range(3)]), 'gear': wire('gear', [(gear, True), (ring(2, .35), True)]),
         'target': wire('target', [([(cos(a) * (1.9 if abs(cos(a)) > .01 else 1) , sin(a), 0) for a in [2 * pi * i / 40 for i in range(40)]], True)]),
         'eye': wire('eye', [(ring(1), True), ([(-.4, 0, 0), (.4, 0, 0)], False), ([(0, 0, -.4), (0, 0, .4)], False)]),
         'face': wire('face', [(ring(2), True), (ring(2, .12, 12, (-.38, .25, 0)), True), (ring(2, .12, 12, (.38, .25, 0)), True), ([(-.42, -.3, 0), (-.2, -.47, 0), (0, -.52, 0), (.2, -.47, 0), (.42, -.3, 0)], False)]),
         'hand': wire('hand', [([(-1, 0, 0), (-1, .7, 0), (-.8, 1, 0), (.8, 1, 0), (1, .7, 0), (1, 0, 0), (-1, 0, 0)], False), *[([(x, .35, 0), (x, 1, 0)], False) for x in (-.5, 0, .5)]])}
def look(name, shape_, size, shift=(0, 0, 0), turn=(0, 0, 0), wide=2.0):       # size in metres of the 1.9 m model
    p = rig.pose.bones[name]; p.custom_shape = SHAPE[shape_]; p.use_custom_shape_bone_size = False
    p.custom_shape_scale_xyz = size if isinstance(size, tuple) else (size,) * 3; p.custom_shape_translation = shift
    p.custom_shape_rotation_euler = turn; p.custom_shape_wire_width = wide
COLOUR = {'middle': (.98, .80, .20), 'L': (.25, .62, 1.0), 'R': (1.0, .33, .30), 'slider': (.45, .90, .45)}
def paint(name, key):
    c = arm.bones[name].color; c.palette = 'CUSTOM'; q = COLOUR[key]; c.custom.normal = q; c.custom.select = [(1 + v) / 2 for v in q]; c.custom.active = (1, 1, 1)
look('root', 'ground', .36, turn=(0, 0, 0), wide=3); look('hips', 'ring', .235, (0, .05, 0), wide=3); look('spine', 'ring', .205, (0, .10, 0)); look('chest', 'ring', .235, (0, .10, 0))
look('neck', 'ring', .105, (0, .07, 0)); look('head', 'ring', .235, (0, .43, 0)); look('look', 'target', .085, turn=(pi / 2, 0, 0), wide=3)
look('face', 'face', .075, (.27, 0, 0), wide=3); look('settings', 'gear', .055, wide=3)
for t in 'LR':
    look('look.' + t, 'eye', .035)
    look('shoulder.' + t, 'ring', .075, (0, .13, 0)); look('upper_arm.' + t, 'ring', .095, (0, .09, 0)); look('forearm.' + t, 'ring', .080, (0, .09, 0)); look('hand.' + t, 'ring', .068, (0, .015, 0))
    look('thigh.' + t, 'ring', .125, (0, .12, 0)); look('shin.' + t, 'ring', .10, (0, .14, 0)); look('foot.' + t, 'ring', .085, (0, .09, 0))
    look('foot_ik.' + t, 'box', (.075, .15, .05), (0, .075, -.015), wide=3); look('hand_ik.' + t, 'box', (.055, .085, .055), (0, .06, 0), wide=3)
    look('knee.' + t, 'ball', .035); look('elbow.' + t, 'ball', .035); look('fingers.' + t, 'hand', .035, turn=(0, pi / 2, 0), wide=3)
    for f in (*FINGERS, 'thumb'):
        for k in (1, 2, 3): look(f'{f}.{k}.{t}', 'ring', .017, (0, .010, 0))
GROUPS = [  # name, shown at first, bones
    ('Body', True, ['root', 'hips', 'spine', 'chest', 'neck', 'head', 'shoulder']), ('Face and eyes', True, ['face', 'look']),
    ('Arms - rotate joints', True, ['upper_arm', 'forearm', 'hand']), ('Arms - drag hand', True, ['hand_ik', 'elbow']),
    ('Legs - drag foot', True, ['foot_ik', 'knee']), ('Legs - rotate joints', True, ['thigh', 'shin', 'foot']),
    ('Finger sliders', True, ['fingers']), ('Finger joints', False, [*FINGERS, 'thumb']), ('Settings', True, ['settings']),
    ('Each eye target', False, ['look.L', 'look.R']), ('Technical - do not animate', False, ['eye', *['curl_' + f for f in (*FINGERS, 'thumb')]])]
for q in arm.collections[:]: arm.collections.remove(q)
taken = {'look.L', 'look.R'}
for title, shown, names in GROUPS:
    c = arm.collections.new(title); c.is_visible = shown
    for b in arm.bones:
        if b.name in names or (b.name not in taken and b.name.split('.')[0] in names): c.assign(b)
for b in arm.bones: paint(b.name, 'slider' if b.name.split('.')[0] in ('face', 'settings', 'fingers') else b.name[-1] if b.name[-2:] in ('.L', '.R') else 'middle')
# only the controls of the mode in use are shown
for t in 'LR':
    for part, turn_, drag in (('Foot', ('thigh', 'shin', 'foot'), ('foot_ik', 'knee')), ('Hand', ('upper_arm', 'forearm', 'hand'), ('hand_ik', 'elbow'))):
        for n in turn_: drive(rig.pose.bones[f'{n}.{t}'], 'hide', 'i > .5', i=f'Drag: {part} {t}')
        for n in drag: drive(rig.pose.bones[f'{n}.{t}'], 'hide', 'i <= .5', i=f'Drag: {part} {t}')
for p in rig.pose.bones:                       # block the channels that would only break the pose
    stem = p.name.split('.')[0]; free = stem in ('upper_arm', 'thigh', 'shoulder', 'foot_ik', 'hand_ik')
    p.rotation_mode = 'QUATERNION' if free else 'XYZ'; p.lock_scale = (True,) * 3
    if stem not in ('root', 'hips', 'look', 'foot_ik', 'hand_ik', 'knee', 'elbow'): p.lock_location = (True,) * 3
    if stem in ('knee', 'elbow', 'look', 'face', 'settings', 'fingers'): p.lock_rotation = (True,) * 3
    if stem == 'shin': p.lock_rotation = (False, True, True)
    if stem == 'forearm': p.lock_rotation = (False, False, True)
    if stem in FINGERS and p.name[-3] in '23': p.lock_rotation = (False, True, True)

# ---------------------------------------------------------------- skin weights
for o in [body, *clothes.values()]:
    w = o.matrix_world.copy(); o.parent = None; o.matrix_world = w
keep = {g.index for g in body.vertex_groups}
for e in eyes.values(): e.parent = None
save = [(m, m.show_viewport) for m in body.modifiers]
bpy.context.view_layer.update(); body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
bpy.ops.object.parent_set(type='ARMATURE_AUTO')
skin = next(m for m in body.modifiers if m.type == 'ARMATURE'); skin.name = 'Skeleton'; body.modifiers.move(len(body.modifiers) - 1, 0)
deform = [b.name for b in arm.bones if b.use_deform]; label = {g.index: g.name for g in body.vertex_groups}
def weights(o):
    names = {g.index: g.name for g in o.vertex_groups}
    return [{names[g.group]: g.weight for g in v.groups if names[g.group] in deform and g.weight > 0} for v in o.data.vertices]
def total(w): s = sum(w.values()) or 1; return {n: x / s for n, x in w.items() if x / s > .004}
skinned = [total(w) for w in weights(body)]
assert all(skinned), 'some skin vertices follow no bone'
for side, t in ((1, 'L'), (-1, 'R')):          # a finger bends exactly at its rings of six points: half of each bone there
    for f, pts in FINGERS.items():
        own = [i for i, w in enumerate(skinned) if sum(x for n, x in w.items() if n.startswith(f) and n.endswith(t)) > .5]
        for k in (1, 2, 3):
            p = W((pts[k][0] * side, *pts[k][1:])); ring = sorted(own, key=lambda i: (body.matrix_world @ body.data.vertices[i].co - p).length)[:6]
            for i in ring: skinned[i] = {f'{f}.{k}.{t}': .5, f'{f}.{k + 1}.{t}': .5} if k < 3 else {f'{f}.3.{t}': 1.}
def store(o, table_):
    for n in deform:
        if n not in o.vertex_groups: o.vertex_groups.new(name=n)
    every = list(range(len(o.data.vertices)))
    for n in deform: o.vertex_groups[n].remove(every)
    for i, w in enumerate(table_):
        for n, x in total(w).items(): o.vertex_groups[n].add([i], x, 'REPLACE')
store(body, skinned)
class Surface:                                 # reads values off a mesh at the nearest point of its surface
    def __init__(s, o):
        s.faces = [f.vertices[:] for f in o.data.polygons]; s.co = [v.co.copy() for v in o.data.vertices]; s.tree = BVHTree.FromPolygons(s.co, s.faces)
    def at(s, p):
        q, _, i, _ = s.tree.find_nearest(p); f = s.faces[i]; return list(zip(f, poly_3d_calc([s.co[k] for k in f], q)))
def mix(spots, table_):
    w = {}
    for k, x in spots:
        for n, v in table_[k].items(): w[n] = w.get(n, 0) + v * x
    return w
def near(o):
    l = [[] for _ in o.data.vertices]
    for e in o.data.edges: a, b = e.vertices; l[a].append(b); l[b].append(a)
    return l
skin_at = Surface(body); BOOTS = ('Boots', 'Soles', 'Laces', 'Toe seam'); followed = {}
cloth = {}
for n in ('Shirt', 'Trousers'):
    o = clothes[n]; spots = [skin_at.at(v.co) for v in o.data.vertices]; w = [mix(s, skinned) for s in spots]; l = near(o)
    for _ in range(4): w = [total({q: sum((w[j].get(q, 0) for j in l[i]), w[i].get(q, 0)) / (len(l[i]) + 1) for q in {q for j in [i, *l[i]] for q in w[j]}}) for i in range(len(w))]
    store(o, w); cloth[n] = (Surface(o), w); followed[n] = ('skin', spots)
for n, o in clothes.items():
    if n in cloth: continue
    w, plan = [], []
    for v in o.data.vertices:
        if n in BOOTS:
            t = ease((v.co.z - .10) / .06); k = 'L' if v.co.x > 0 else 'R'; w.append({'shin.' + k: t, 'foot.' + k: 1 - t}); plan.append(None); continue
        c = 'Trousers' if v.co.z < .74 and n != 'Belt' else 'Shirt'
        s = cloth[c][0].at(v.co); w.append(mix(s, cloth[c][1])); plan.append((c, s))
    store(o, w); followed[n] = ('cloth', plan)
for o in clothes.values():
    m = o.modifiers.new('Skeleton', 'ARMATURE'); m.object = rig; o.modifiers.move(len(o.modifiers) - 1, 0); o.parent = rig

# ---------------------------------------------------------------- eyebrows
dep = bpy.context.evaluated_depsgraph_get(); hide = body.modifiers['Hide under uniform']; line = body.modifiers['Outline']
hide.show_viewport = line.show_viewport = False; bpy.context.view_layer.update(); dep = bpy.context.evaluated_depsgraph_get()
fine = bpy.data.meshes.new_from_object(body.evaluated_get(dep)); face_at = BVHTree.FromPolygons([v.co.copy() for v in fine.vertices], [p.vertices[:] for p in fine.polygons])
hide.show_viewport = line.show_viewport = True
def on_face(x, z, lift=0):
    hit, normal, _, _ = face_at.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0))); return hit + normal * lift
BROW = dict(inner=.036, outer=.124, z=1.630, arch=.015, thick=.0058)          # normalized units
STEPS = 14
def brow(side, up=0, angry=0, thick=0):
    pts = []
    for i in range(STEPS + 1):
        t = i / STEPS; x = BROW['inner'] + (BROW['outer'] - BROW['inner']) * t
        z = BROW['z'] + BROW['arch'] * (1 - ((t - .55) / .55) ** 2) - .010 * t + up * .017 + angry * (-.021 * (1 - t) ** 1.3 + .006 * t)
        x -= angry * .004 * (1 - t); half = BROW['thick'] * (1 + .40 * thick) * (sqrt(max(0, 1 - ((t - .32) / (.36 if t < .32 else .72)) ** 2)) * .92 + .08)
        for v in (1, 0, -1): p = W((x, 0, z + v * half)); pts.append(on_face(p.x, p.z, .0050))
    return [Vector((p.x * side, p.y, p.z)) for p in pts]
rows = [(i * 3 + k, i * 3 + k + 1, i * 3 + k + 4, i * 3 + k + 3) for i in range(STEPS) for k in (0, 1)]; half = (STEPS + 1) * 3
bm = bpy.data.meshes.new('Eyebrows'); rest = brow(1) + brow(-1)
bm.from_pydata(rest, [], rows + [tuple(half + k for k in reversed(f)) for f in rows]); brows = bpy.data.objects.new('Eyebrows', bm); scene.collection.objects.link(brows)
for f in bm.polygons: f.use_smooth = True
m = bpy.data.materials['Lash'].copy(); m.name = 'Eyebrows'; bm.materials.append(m)
m.node_tree.nodes['Color'].outputs[0].default_value = (.055, .026, .014, 1); m.diffuse_color = (.055, .026, .014, 1); m.use_backface_culling = False
store(brows, [{'head': 1} for _ in rest]); k = brows.modifiers.new('Skeleton', 'ARMATURE'); k.object = rig; brows.parent = rig

# ---------------------------------------------------------------- shapes
co = [v.co.copy() for v in body.data.vertices]; nrm = [v.normal.copy() for v in body.data.vertices]; E = {t: eyes[t].location.copy() for t in 'LR'}
PART = {v.value: i for i, v in enumerate(body.data.attributes['Face part'].data) if v.value}
SMOOTH = [fine.vertices[i].co.copy() for i in range(len(co))]                 # where each point sits on the smoothed face
def fitted(goal):                              # cage points that make the smoothed lids pass through the goals
    now = list(co); hide.show_viewport = line.show_viewport = False
    for _ in range(10):
        for i in goal: body.data.vertices[i].co = now[i]
        body.data.update(); bpy.context.view_layer.update(); ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
        for i, q in goal.items(): now[i] = now[i] + (q - ev.vertices[i].co) * .7
    for i in goal: body.data.vertices[i].co = co[i]
    body.data.update(); hide.show_viewport = line.show_viewport = True; return now
def lids(place):                               # place(t, upper, lash, z, line, raw) -> new height; t runs from the inner to the outer corner, raw past it
    goal = {}
    for side, t_ in ((1, 'L'), (-1, 'R')):
        c = E[t_]; off = 0 if side > 0 else 100; a, b = SMOOTH[PART[1 + 10 + off]], SMOOTH[PART[1 + 5 + off]]
        for lash, start in ((False, 1), (True, 21)):
            for k in range(12):
                i = PART[start + k + off]; p = SMOOTH[i]; raw = (p.x - a.x) / (b.x - a.x); t = max(0, min(1, raw)); z = place(t, 5 <= k <= 10, lash, p.z, a.z + (b.z - a.z) * t, raw)
                q = (R_EYE + ((.0105 if lash else .0070) if 5 <= k <= 10 else (.0040 if lash else .0005))) ** 2 - (p.x - c.x) ** 2 - (z - c.z) ** 2; d = min(1, abs(z - p.z) / .006)
                y = min(p.y, c.y - sqrt(q)) if q > 0 else p.y; goal[i] = Vector((p.x, p.y + (y - p.y) * d, z))
    return fitted(goal)
R_EYE = .046 * SC
def arc(t): return 4 * t * (1 - t)
def closed(sag):
    def f(t, upper, lash, z, line_, raw):
        m = line_ + sag * max(-.55, arc(raw)); return m + ((.0032 + .0035 * t) if upper else -.0040) if lash else m - (.0014 if upper else -.0004) * min(1, arc(t) * 2)
    return f
LID = {'Blink': lids(closed(-.0150)), 'Happy eyes': lids(closed(.0110)),
       'Eyes wide': lids(lambda t, upper, lash, z, l, raw: z + (.0080 if upper else -.0020) * arc(t)),
       'Squint': lids(lambda t, upper, lash, z, l, raw: z + (-.0040 if upper else .0110) * arc(t)),
       'Lids slant': lids(lambda t, upper, lash, z, l, raw: z + (.0085 * t - .0205 * (1 - t)) * (arc(t) ** .5 * .8 + .2) if upper else z)}
body.shape_key_add(name='Basis'); brows.shape_key_add(name='Basis')
def shape(o, name, moved, low=0):
    k = o.shape_key_add(name=name, from_mix=False); k.slider_min = low
    for d, p in zip(k.data, moved): d.co = p
    return k
def key_drive(o, name, text='v', **uses): drive(o.data.shape_keys.key_blocks[name], 'value', text, **uses)
def bend_to_face(old, new):                    # keep a moved face point on the rounded face
    a, b = on_face(old.x, old.z), on_face(new.x, new.z); return Vector((new.x, new.y + b.y - a.y, new.z))
MOUTH_AT = sum((co[PART[81 + k]] for k in range(12)), Vector()) / 12; MOUTH_AT.x = 0; WIDE = .0245 * SC
for t in 'LR':
    for n, new in LID.items():
        shape(body, f'{n} {t}', [q if (p.x > 0) == (t == 'L') else p for p, q in zip(co, new)], -1 if n == 'Lids slant' else 0)
        if n == 'Blink': key_drive(body, f'{n} {t}', 'v * (1 - h)', v='Blink ' + t, h='Happy eyes')
        elif n == 'Happy eyes': key_drive(body, f'{n} {t}', v=n)
        else: key_drive(body, f'{n} {t}', 'v * (1 - b) * (1 - h)', v=n, b='Blink ' + t, h='Happy eyes')
for t, e in eyes.items():
    e.shape_key_add(name='Basis'); new = []
    for v in e.data.vertices:
        d = v.co.normalized(); a = acos(max(-1, min(1, -d.y))); g = degrees(a); w = a * .24 * (1 if g < 42.5 else max(0, (75 - g) / 32.5)); r_ = sqrt(d.x ** 2 + d.z ** 2)
        new.append(Vector((d.x / r_ * sin(a + w), -cos(a + w), d.z / r_ * sin(a + w))) * v.co.length if r_ > 1e-5 else v.co.copy())
    shape(e, 'Iris size', new, -1); key_drive(e, 'Iris size', v='Iris size')
def mouth(field):                              # field(x, z) -> (dx, dz), metres, only near the mouth
    out = []
    for p in co:
        if p.y > -.09 or not MOUTH_AT.z - .085 < p.z < MOUTH_AT.z + .06 or abs(p.x) > .11: out.append(p); continue
        dx, dz = field(p.x, p.z - MOUTH_AT.z); out.append(bend_to_face(p, p + Vector((dx, 0, dz))) if abs(dx) + abs(dz) > 1e-6 else p)
    return out
def open_(x, z):
    span = max(0, 1 - (x / (WIDE * 1.04)) ** 2) ** .5; skirt = bell(x, .055)
    if z > .0001: return -.10 * x * bell(z, .02), .0045 * span * bell(z, .012)
    low = -z; fade = 1 - .78 * ease(low / .050) if low < .050 else .22 * (1 - ease((low - .050) / .03))
    return -.10 * x * bell(z, .02), -.0225 * fade * (span + (skirt - span) * ease(low / .02))
shape(body, 'Mouth open', mouth(open_)); key_drive(body, 'Mouth open', v='Mouth open')
def smile(side):
    def f(x, z):
        s = max(0, x * side) / WIDE; far = 1 - ease((s - 1) / .9); near_ = bell(z, .020); return side * .0050 * min(1, s) * far * near_, (.0098 * min(1.1, s) ** 2 * far - .0020 * (1 - ease(s / .8)) * (.5 if abs(x) < 1e-6 else 1 if s > 0 else 0)) * near_
    return f
for t, side in (('L', 1), ('R', -1)): shape(body, 'Smile ' + t, mouth(smile(side)), -1); key_drive(body, 'Smile ' + t, v='Smile ' + t)
shape(body, 'Mouth narrow', mouth(lambda x, z: (-.36 * x * bell(x, .055) * bell(z, .026), 0)), -1); key_drive(body, 'Mouth narrow', 'v if v > 0 else .8 * v', v='Mouth narrow')

# variations: moved on the skin, then copied to every garment so nothing pokes through
NOSE, CHIN = W((0, -.200, 1.487)), W((0, -.156, 1.373))
def region(p):                                 # how much a point gains with build
    q = N(p); x, y, z = abs(q.x), q.y, q.z
    if z > 1.33 and x < .22: return .006 * ease((1.52 - z) / .05) * ease((z - 1.33) / .04) * ease((x - .03) / .06)
    arm_ = ease((x - .165) / .05) if z > .70 else 0
    if arm_ and x > .15: a = .014 * (1 - .9 * ease((x - .33) / .10)); t = .022 * ease((z - .78) / .1); return a * arm_ + t * (1 - arm_)
    if z < .80: return .020 * ease((z - .27) / .25) * (1 + .25 * ease((z - .62) / .1))
    belly = bell(z - .95, .17) * (.036 if y < 0 else .016); return belly + .012 * ease((1.33 - z) / .1)
def flatten(v, z=.25): v = Vector((v.x, v.y, v.z * z)); return v.normalized() if v.length > .15 else Vector()
gain = [region(p) * SC * 1.7 for p in co]; links = near(body)
for _ in range(3): gain = [(gain[i] + sum(gain[j] for j in links[i])) / (len(links[i]) + 1) for i in range(len(co))]
def grow(p, n, g):                             # thighs and arms grow outward only, and the sides stay clear of the arms
    v, q, s = flatten(n) * g, N(p), 1 if p.x > 0 else -1
    limb = q.z < .80 or abs(q.x) > .19
    if limb and v.x * s < 0: v.x = 0
    if limb and q.z > .80 and v.z < 0: v.z = 0
    if .13 < abs(q.x) < .32 and q.z > .90 and (n.z < .1 or n.x * s < 0): v *= .15                # armpit
    if not limb and abs(q.x) > .06: v.x *= 1 - .9 * ease((q.z - .93) / .09) * ease((1.30 - q.z) / .04)
    return v
VARY = {'Build': [p + grow(p, n, g) for p, n, g in zip(co, nrm, gain)]}
def eye_guard(p): return min(1, min(ease(((p - E[t]).length - .060) / .045) for t in 'LR'))
def cheeks(p):
    z = N(p).z; k = ease((z - 1.355) / .05) * ease((1.585 - z) / .11) * eye_guard(p); return Vector((p.x * (1 + .115 * k), p.y, p.z)) if z > 1.35 and p.y < .13 else p
VARY['Face width'] = [cheeks(p) for p in co]
VARY['Chin'] = [p + Vector((0, -.006, -.017)) * bell(p.x, .060) * bell(p.z - CHIN.z, .032) * ease((-.055 - p.y) / .06) if N(p).z > 1.33 else p for p in co]
def nose(p):
    d = p - NOSE; k = bell(d.x, .026) * bell(d.z - .006, .030) * (p.y < -.12); return p + Vector((d.x * .30, -.013, -.003)) * k
VARY['Nose'] = [nose(p) for p in co]
def ear(p):
    q = N(p); s = 1 if p.x > 0 else -1; x = abs(q.x)
    if not (1.465 < q.z < 1.60 and .015 < q.y < .10): return p
    k = ease((x - .1605) / .012); a = W((.158 * s, .035, 1.532)); return p + (p - a) * .28 * k
VARY['Ears'] = [ear(p) for p in co]
def eye_size(p):
    for t in 'LR':
        d = p - E[t]
        if d.length < .125: return p + d * .16 * (1 - ease((d.length - .063) / .062))
    return p
VARY['Eye size'] = [eye_size(p) for p in co]
AMOUNT = {'Face width': ('Look: Face', 'v'), 'Build': ('Body: Build', 'v if v > 0 else .6 * v'), 'Eye size': ('Look: Eye size', 'v')}
for n, new in VARY.items(): home, text = AMOUNT.get(n, ('Look: ' + n, 'v')); shape(body, n, new, -1); key_drive(body, n, text, v=home)
move = [b - a for a, b in zip(co, VARY['Build'])]; moved = {}
def carry(spots, table_): return sum((table_[k] * x for k, x in spots), Vector())
for n in ('Shirt', 'Trousers'):
    o = clothes[n]; l = near(o); d = [carry(s, move) for s in followed[n][1]]
    for _ in range(3): d = [(d[i] + sum((d[j] for j in l[i]), Vector())) / (len(l[i]) + 1) for i in range(len(d))]
    moved[n] = [q * 1.06 for q in d]
for n, (kind, plan) in followed.items():
    o = clothes[n]; d = moved[n] if kind == 'skin' else [carry(s[1], moved[s[0]]) if s else Vector() for s in plan]
    if max(q.length for q in d) < 1e-5: continue
    o.shape_key_add(name='Basis'); shape(o, 'Build', [v.co + q for v, q in zip(o.data.vertices, d)], -1); key_drive(o, 'Build', AMOUNT['Build'][1], v='Body: Build')
def left(new): return new[:half] + rest[half:]
def right(new): return rest[:half] + new[half:]
up = brow(1, up=1) + brow(-1, up=1); mad = brow(1, angry=1) + brow(-1, angry=1); fat = brow(1, thick=1) + brow(-1, thick=1)
shape(brows, 'Brows up L', left(up), -1); shape(brows, 'Brows up R', right(up), -1); shape(brows, 'Brows angry', mad, -1); shape(brows, 'Brow thickness', fat, -1)
for n in ('Brows up L', 'Brows up R', 'Brows angry'): key_drive(brows, n, v=n)
key_drive(brows, 'Brow thickness', v='Look: Brows')
shape(brows, 'Eye size', [p + Vector((0, 0, .004)) for p in rest], -1); key_drive(brows, 'Eye size', v='Look: Eye size')

# ---------------------------------------------------------------- eyes follow the eye bones
for side, t in ((1, 'L'), (-1, 'R')):
    e = eyes[t]; w = e.matrix_world.copy(); e.parent = rig; e.parent_type = 'BONE'; e.parent_bone = 'eye.' + t
    b = arm.bones['eye.' + t]; e.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
    e.matrix_basis = w
    for k in range(3): drive(e, 'delta_scale', '(1 + .16 * s) * (1 - .22 * max(b, h) ** 3)', k, s='Look: Eye size', b='Blink ' + t, h='Happy eyes')

# size, set last so that everything above is fitted at the model's own scale
for k in range(3): drive(rig, 'scale', f'h / {TALL}', k, h='Body: Height'); drive(rig, 'pose.bones["head"].scale', 's', k, s='Body: Head size')
# ---------------------------------------------------------------- outfit switch
for n, o in clothes.items():
    extra = {'Arm ribbon': 'Outfit: Ribbon', 'Army patch': 'Outfit: Patch'}.get(n)
    for path in ('hide_viewport', 'hide_render'):
        drive(o, path, 'not (u and x)' if extra else 'not u', u='Outfit: Uniform', **({'x': extra} if extra else {}))
for path in ('show_viewport', 'show_render'): drive(hide, path, 'u', u='Outfit: Uniform')
child = bpy.data.collections.new('Child'); scene.collection.children.link(child)
for o in [rig, body, brows, *eyes.values()]:
    for c in list(o.users_collection): c.objects.unlink(o)
    child.objects.link(o)
u = bpy.data.collections['Uniform']; scene.collection.children.unlink(u); child.children.link(u)
child.asset_mark(); child.asset_data.description = 'Shared base for the child characters. Pose and adjust the object "Child rig".'
for o in bpy.context.selected_objects: o.select_set(False)
bpy.context.view_layer.objects.active = rig; rig.select_set(True); arm.bones.active = arm.bones['hips']; bpy.ops.object.mode_set(mode='POSE')
extra = bpy.data.collections.new('Hair and accessories'); child.children.link(extra)      # empty: parent these to the head bone
body.show_wire = body.show_all_edges = False
world = scene.world = scene.world or bpy.data.worlds.new('World'); world.use_nodes = True; t_ = world.node_tree; t_.nodes.clear()
seen_ = t_.nodes.new('ShaderNodeLightPath'); shade = t_.nodes.new('ShaderNodeMix'); shade.data_type = 'RGBA'; back = t_.nodes.new('ShaderNodeBackground'); end_ = t_.nodes.new('ShaderNodeOutputWorld')
shade.inputs[6].default_value = (0, 0, 0, 1); shade.inputs[7].default_value = (.55, .60, .64, 1)      # visible to the camera, but it lights nothing
t_.links.new(seen_.outputs['Is Camera Ray'], shade.inputs[0]); t_.links.new(shade.outputs[2], back.inputs[0]); t_.links.new(back.outputs[0], end_.inputs[0])
for screen in bpy.data.screens:                # open ready to pose: toon colours, sidebar, framed from the front
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            v = area.spaces.active; v.shading.show_backface_culling = True; v.shading.type = 'MATERIAL'; v.shading.use_scene_lights = v.shading.use_scene_world = True; v.show_region_ui = True; v.overlay.show_relationship_lines = False
            q = v.region_3d; q.view_perspective = 'ORTHO'; q.view_rotation = Matrix.Rotation(pi / 2, 3, 'X').to_quaternion(); q.view_location = (0, 0, .78); q.view_distance = 2.6
bpy.data.meshes.remove(fine); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(target), relative_remap=True)
print('CHECK saved', target.name, 'bones', len(arm.bones), 'sliders', len(CONTROLS), 'keys', [k.name for k in body.data.shape_keys.key_blocks[1:]])
