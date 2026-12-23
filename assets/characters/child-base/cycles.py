"""Make the base child cycles: idle, walk, run and five ways of riding a broom.

  blender --background "Child Base.blend" --python cycles.py -- "Child Cycles new.blend" "../../../external/props/witch_broom_v1.glb"

Each cycle is an action with a few key poses on the control shapes of "Child rig". Edit the poses in Blender;
this script is only needed to start again from the beginning.
Angles are in degrees, lengths in rig units (the rig is 1.9 units tall before Body: Height scales it).
X is the character's left, -Y is forward, Z is up. A positive X turn leans forward and swings limbs back.
"""
import bpy, sys
from math import sin, cos, pi, radians
from pathlib import Path
from mathutils import Vector, Matrix, Euler, Quaternion
out, broom_file = [Path(p).resolve() for p in sys.argv[sys.argv.index('--') + 1:][:2]]
if out.exists(): raise FileExistsError('Choose a new file name; existing edits are never replaced.')
sys.path.insert(0, str(Path(__file__).resolve().parent)); import new_child
bpy.ops.wm.save_as_mainfile(filepath=str(out)); new_child.empty_scene(); new_child.connect(bpy.context.scene.collection)     # the child stays linked to Child Base.blend
scene = bpy.context.scene; rig = bpy.data.objects['Child rig', None]; PB = rig.pose.bones; SIDES = (('L', 1), ('R', -1))
scene.render.fps = 24
REST = {b.name: b.matrix_local.to_3x3() for b in rig.data.bones}
HEAD = {b.name: b.head_local.copy() for b in rig.data.bones}
ANKLE = HEAD['foot_ik.L']; HEEL, TOE = .125, -.192                          # ends of the boot sole, along Y
def turn(x=0, y=0, z=0): return Euler([radians(a) for a in (x, y, z)]).to_matrix()
def wave(p, peak=0): return cos(2 * pi * (p - peak))                         # 1 at the peak, -1 half a cycle later
CLEAR = [('face', n) for n in ('Blink L', 'Blink R', 'Brows angry', 'Lids slant', 'Mouth open', 'Squint')]

class Cycle:
    def __init__(s, name, frames, fist, hands=0):
        s.name, s.frames, s.last = name, frames, {}
        s.action = bpy.data.actions.new(name); s.action.use_fake_user = True
        rig.animation_data_create(); rig.animation_data.action = s.action
        rig.animation_data.action_slot = s.action.slots.new('OBJECT', 'Child rig')
        for p in PB: p.matrix_basis = Matrix()
        s.move(1, 'root', (0, 0, 0)); s.rotate(1, 'root', turn())
        for home, n in CLEAR: s.slider(1, home, n, 0)                       # so nothing is left over from another cycle
        for t, _ in SIDES:
            s.slider(1, 'settings', 'Drag: Foot ' + t, 1); s.slider(1, 'settings', 'Drag: Hand ' + t, hands); s.slider(1, 'fingers.' + t, 'Fist', fist)
    def slider(s, frame, bone, name, value): PB[bone][name] = float(value); PB[bone].keyframe_insert(f'["{name}"]', frame=frame, group=bone)
    def rotate(s, frame, bone, m, own=False):  # m turns the bone about the character's axes, or about its own
        p = PB[bone]; q = m if own else REST[bone].inverted() @ m @ REST[bone]
        if p.rotation_mode == 'QUATERNION':
            r = q.to_quaternion(); r.make_compatible(s.last.get(bone, Quaternion())); s.last[bone] = r.copy(); p.rotation_quaternion = r; path = 'rotation_quaternion'
        else: r = q.to_euler(p.rotation_mode, s.last.get(bone, Euler())); s.last[bone] = r.copy(); p.rotation_euler = r; path = 'rotation_euler'
        p.keyframe_insert(path, frame=frame, group=bone)
    def move(s, frame, bone, v): p = PB[bone]; p.location = REST[bone].inverted() @ Vector(v); p.keyframe_insert('location', frame=frame, group=bone)
    def poses(s, count): return [(1 + s.frames * i // count, i / count) for i in range(count + 1)]        # the last pose repeats the first
    def curves(s): return [f for layer in s.action.layers for strip in layer.strips for bag in strip.channelbags for f in bag.fcurves]
    def finish(s, marks=(), rolling=()):       # rolling: frames, counted from landing, where a foot leaves a key at steady speed
        for f in s.curves():
            keys = f.keyframe_points
            if len(keys) < 2: continue
            assert keys[-1].co.x - keys[0].co.x == s.frames, (s.name, f.data_path, 'does not span the cycle')
            f.modifiers.new('CYCLES')          # repeats before and after, and keeps the join smooth
            for k in keys:
                if f.data_path.startswith('pose.bones') and '["' in f.data_path.split('"]', 1)[1]: k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
                if 'foot_ik' in f.data_path and rolling:
                    since = round(k.co.x - 1 - (0 if 'foot_ik.L' in f.data_path else s.frames / 2)) % s.frames
                    if since in rolling: k.interpolation = 'LINEAR'
            f.update()
        for frame, name in marks: s.action.pose_markers.new(name).frame = frame
        s.action.use_frame_range = True; s.action.frame_start, s.action.frame_end = 1, s.frames + 1; s.action.use_cyclic = True

def on_ground(back, pitch):                    # ankle (y, z) when the rolling edge of the sole rests on the ground
    pivot = HEEL if pitch < 0 else TOE; a = radians(pitch); y, z = ANKLE.y - pivot, ANKLE.z
    return pivot + back + y * cos(a) - z * sin(a), y * sin(a) + z * cos(a)
def feet(c, stride, ground, air, toe, narrow): # ground: {frame from landing: pitch}, starting `ahead` of rest; air: {frame: (y, z, pitch)}
    ahead = ground.pop('ahead'); path = {f: (*on_ground(-ahead + stride * f / c.frames, a), a) for f, a in ground.items()}; path.update(air)
    for t, side in SIDES:
        frames = {}
        for f, k in path.items():
            g = 1 + (f + (0 if side > 0 else c.frames // 2)) % c.frames; frames[g] = k
        frames[c.frames + 1] = frames[1]
        for g in sorted(frames):
            y, z, pitch = frames[g]; c.move(g, 'foot_ik.' + t, (-narrow * side, y - ANKLE.y, z - ANKLE.z)); c.rotate(g, 'foot_ik.' + t, turn(z=toe * side) @ turn(x=pitch))
def knees(c, y=-.60, z=0, x=.03):              # aimed well ahead so the knees never flip
    for t, side in SIDES: c.move(1, 'knee.' + t, (x * side, y, z))
def arm(c, f, t, side, swing, out_, bend):     # out_: degrees away from the body; bend: elbow
    c.rotate(f, 'upper_arm.' + t, turn(x=swing) @ turn(y=(36 - out_) * side)); c.rotate(f, 'forearm.' + t, turn(x=bend), True)
def blink(c, *frames):
    for t, _ in SIDES:
        for f in frames:
            for d, v in ((-2, 0), (0, 1), (1, 1), (4, 0)): c.slider(f + d, 'face', 'Blink ' + t, v)
        c.slider(c.frames + 1, 'face', 'Blink ' + t, 0)

# ------------------------------------------------------------------ idle: 4 seconds, two breaths, one shift of weight
c = Cycle('Base Idle', 96, .22)
for f, p in c.poses(8):
    breath = wave(p * 2, .5); sway = wave(p, .25); late = wave(p * 2, .625)
    c.move(f, 'hips', (.016 * sway, .004 * breath, -.012 + .004 * breath)); c.rotate(f, 'hips', turn(y=-1.6 * sway, z=1.5 * sway))
    c.rotate(f, 'spine', turn(x=1 - .8 * breath, y=sway)); c.rotate(f, 'chest', turn(x=-1.8 * breath, y=.9 * sway, z=-1.5 * sway))
    c.rotate(f, 'neck', turn(x=.8 * breath)); c.rotate(f, 'head', turn(x=.7 * breath - 1, y=1.5 * wave(p, .375), z=4 * wave(p, .375)))
    for t, side in SIDES:
        c.rotate(f, 'shoulder.' + t, turn(y=-2 * breath * side)); arm(c, f, t, side, 1.5 * late - 2, 14 + breath, 16 + 2 * late)
for t, side in SIDES: c.move(1, 'foot_ik.' + t, (0, 0, 0)); c.rotate(1, 'foot_ik.' + t, turn(z=5 * side))
knees(c); blink(c, 22, 70); c.finish([(1, 'Breathe out'), (25, 'Breathe in, weight left'), (49, 'Breathe out'), (73, 'Breathe in, weight right')])

# ------------------------------------------------------------------ walk: 1 second for two steps
WALK = .94                                     # ground covered in one cycle
c = Cycle('Base Walk', 24, .30)
feet(c, WALK, {'ahead': .245, 0: -18, 3: 0, 8: 0, 12: 16, 14: 32}, {18: (.09, .222, 30), 22: (-.20, .150, -12)}, toe=4, narrow=.035)
for f, p in c.poses(8):
    step = wave(p); stand = wave(p, .28)       # step: left leg ahead; stand: weight on the left leg
    c.move(f, 'hips', (.020 * stand, 0, -.034 - .016 * wave(p * 2, .20))); c.rotate(f, 'hips', turn(x=2.5, y=-3 * stand, z=-8 * step))
    c.rotate(f, 'spine', turn(x=1.5, y=1.8 * stand, z=7 * step)); c.rotate(f, 'chest', turn(x=1 + 1.2 * wave(p * 2, .24), y=1.8 * stand, z=8 * step))
    c.rotate(f, 'neck', turn(x=-2, z=-3 * step)); c.rotate(f, 'head', turn(x=-2 - 1.5 * wave(p * 2, .30), y=-.8 * stand, z=-4 * step))
    for t, side in SIDES:
        half = 0 if side > 0 else .5; s = wave(p, .02 + half)                                             # 1 when this arm is back
        arm(c, f, t, side, 25 * s - 1, 13, 20 - 10 * wave(p, .08 + half)); c.rotate(f, 'hand.' + t, turn(x=-7 * wave(p, .14 + half)), True); c.rotate(f, 'shoulder.' + t, turn(z=3 * s))
knees(c); c.finish([(1, 'Left foot lands'), (4, 'Weight down'), (7, 'Right leg passes'), (10, 'Rise'), (13, 'Right foot lands'), (16, 'Weight down'), (19, 'Left leg passes'), (22, 'Rise')], (0, 3, 8, 12))

# ------------------------------------------------------------------ run: 2/3 second for two strides, both feet off the ground in between
RUN = 1.84
c = Cycle('Base Run', 16, .85)
feet(c, RUN, {'ahead': .235, 0: -6, 1: 0, 3: 10, 5: 38}, {8: (.50, .44, 88), 11: (.02, .37, 34), 14: (-.30, .20, -8)}, toe=2, narrow=.055)
for f, p in c.poses(8):
    step = wave(p, -.04); stand = wave(p, .16)
    c.move(f, 'hips', (.012 * stand, -.01, -.040 - .040 * wave(p * 2, .30))); c.rotate(f, 'hips', turn(x=9, y=-3 * stand, z=-11 * step))
    c.rotate(f, 'spine', turn(x=5, y=1.5 * stand, z=10 * step)); c.rotate(f, 'chest', turn(x=4 + 2 * wave(p * 2, .36), y=1.5 * stand, z=12 * step))
    c.rotate(f, 'neck', turn(x=-6, z=-5 * step)); c.rotate(f, 'head', turn(x=-9 - 2 * wave(p * 2, .42), z=-6 * step))
    for t, side in SIDES:
        s = wave(p, -.02 + (0 if side > 0 else .5)); arm(c, f, t, side, 42 * s + 4, 17, 84 - 12 * s); c.rotate(f, 'shoulder.' + t, turn(z=5 * s))
for n, v in (('Brows angry', .35), ('Lids slant', .25), ('Mouth open', .25)): c.slider(1, 'face', n, v)
knees(c, z=.05); c.finish([(1, 'Left foot lands'), (3, 'Weight down'), (6, 'Push off'), (8, 'In the air'), (9, 'Right foot lands'), (11, 'Weight down'), (14, 'Push off'), (16, 'In the air')], (0, 1, 3))

# ------------------------------------------------------------------ broom: a separate object that follows the "Ground" control
def colour(name, h):
    lin = [((v / 255 + .055) / 1.055) ** 2.4 for v in bytes.fromhex(h)] + [1]; m = bpy.data.materials['Boots'].copy(); m.name = name
    m.node_tree.nodes['Color'].outputs[0].default_value = lin; m.diffuse_color = lin; return m
have = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=str(broom_file)); broom = next(o for o in bpy.data.objects if o not in have and o.type == 'MESH')
broom.name = broom.data.name = 'Broom'; me = broom.data; me.transform(broom.matrix_world); broom.parent = None; broom.matrix_world = Matrix()
wood, twigs, cord = [colour(*q) for q in (('Broom handle', '8A5A34'), ('Broom twigs', 'C79A52'), ('Broom cord', '4A2C1E'))]; me.materials.clear()
for m in (wood, twigs, cord): me.materials.append(m)
for f in me.polygons:
    z = sum(me.vertices[i].co.z for i in f.vertices) / len(f.vertices); r = max(me.vertices[i].co.xy.length for i in f.vertices)
    f.material_index = 0 if z > .47 or (z > .34 and r < .022) else 1
    f.use_smooth = True
SIZE, LEVEL = 1.22, .635                       # rig units per metre of the original model; height of the handle above the Ground control
me.transform(Matrix.Translation((0, .98, LEVEL)) @ Matrix.Rotation(pi / 2, 4, 'X') @ Matrix.Scale(SIZE, 4))
def handle(y):                                 # middle of the (slightly crooked) handle at this distance along it
    p = [v.co for v in me.vertices if abs(v.co.y - y) < .05 and abs(v.co.z - LEVEL) < .08 and abs(v.co.x) < .08]
    return Vector(((min(v.x for v in p) + max(v.x for v in p)) / 2, y, (min(v.z for v in p) + max(v.z for v in p)) / 2))
flight = bpy.data.collections.new('Broom'); scene.collection.children.link(flight)
control = bpy.data.objects.new('Broom control', None); control.empty_display_type = 'CIRCLE'; control.empty_display_size = .16; control.show_in_front = True
for o in (control, broom):
    for q in list(o.users_collection): q.objects.unlink(o)
    flight.objects.link(o)
control.parent = rig; control.parent_type = 'BONE'; control.parent_bone = 'root'; b = rig.data.bones['root']
control.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted(); control.location = (0, -.86, .635)
broom.parent = control; broom.matrix_parent_inverse = Matrix.Translation((0, .86, -.635)); broom.hide_select = True

# ------------------------------------------------------------------ broom riding: five cycles
# The poses follow joint angles measured on drawings of broom riders. All angles in RIDES are as seen from the side, against the
# horizon: up = how far the front of the broom points up; pelvis, back = lean forward; thigh = below level; shin = foot behind the knee.
# The Ground control tips and moves the broom and the rider together, so the seat and the hands stay on the handle.
THIGH = (HEAD['shin.L'] - HEAD['thigh.L']).length; SHIN = (HEAD['foot.L'] - HEAD['shin.L']).length
PIVOT = Vector((0, .10, LEVEL))
def frame_of(fingers, palm):                   # hand direction: where the fingers point and where the palm faces
    fingers = fingers.normalized(); palm = (palm - fingers * palm.dot(fingers)).normalized(); return Matrix((fingers.cross(palm), fingers, palm)).transposed()
def ride(name, frames, r, move, marks, blinks=()):
    c = Cycle(name, frames, .80, hands=1); up = r['up']; yaw = r.get('yaw', 0); spin = turn(z=yaw); level = turn(x=up)      # level: from the horizon to the broom
    for f, p in c.poses(8):
        m = dict(lift=0, side=0, pitch=0, roll=0, breathe=0, look=0, nod=0, tilt=0, swing=(0, 0)); m.update(move(p))
        R = turn(y=m['roll']) @ turn(x=-up + m['pitch']); c.rotate(f, 'root', R); c.move(f, 'root', PIVOT - R @ PIVOT + Vector((m['side'], r.get('shift', 0), m['lift'])))
        H = level @ (spin @ turn(x=r['pelvis']) if not yaw else turn(x=r['pelvis']) @ spin); seat = Vector((r.get('seat_x', 0), r['seat_y'], r['seat_z'])); c.move(f, 'hips', seat); c.rotate(f, 'hips', H)
        lean = (r['back'] - r['pelvis']) / 2; twist = r.get('twist', 0); b = m['breathe']
        to_front = lambda a, z: turn(z=-z) @ turn(x=a) @ turn(z=z)                                       # lean toward the front of the broom, whichever way the body faces
        c.rotate(f, 'spine', to_front(lean + b, yaw) @ turn(z=twist * .4)); c.rotate(f, 'chest', to_front(lean + b, yaw + twist * .4) @ turn(z=twist * .6))
        rest = r.get('gaze', 0) - r['back'] - 2 * b + m['nod']; look = -yaw - twist + r.get('face', 0) + m['look']
        c.rotate(f, 'neck', to_front(rest * .4, yaw + twist) @ turn(z=look * .4)); c.rotate(f, 'head', to_front(rest * .6, yaw + twist + look * .4) @ turn(y=m['tilt'], z=look * .6))
        for i, (t, side) in enumerate(SIDES):
            c.rotate(f, 'shoulder.' + t, turn(z=-r['reach'] * side))
            hip = HEAD['hips'] + seat + H @ (HEAD['thigh.' + t] - HEAD['hips']); a = radians(r['thigh'][i]); s = radians(r['shin'][i] + m['swing'][i]); o = radians(r['spread'][i]) * side; q = radians(r['splay'][i]) * side
            knee = hip + level @ spin @ Vector((sin(o) * cos(a), -cos(o) * cos(a), -sin(a))) * THIGH
            ankle = knee + level @ spin @ Vector((sin(q) * cos(s), sin(s), -cos(q) * cos(s))) * SHIN
            c.move(f, 'foot_ik.' + t, ankle - HEAD['foot_ik.' + t]); c.rotate(f, 'foot_ik.' + t, level @ spin @ turn(z=r['toe_out'] * side) @ turn(x=r['shin'][i] + m['swing'][i] + r['point']))
            middle = (hip + ankle) / 2; c.move(f, 'knee.' + t, knee + (knee - middle).normalized() * .42 - HEAD['knee.' + t])
            if f == 1: c.path = getattr(c, 'path', []) + [(hip, knee, ankle)]
    for i, (t, side) in enumerate(SIDES):
        n = 'hand_ik.' + t
        if r['hands'][i] is None:              # resting on the thigh
            hip, knee, _ = c.path[i]; along = (knee - hip).normalized(); top = level @ Vector((0, 0, 1)); top = (top - along * top.dot(along)).normalized()
            c.move(1, n, hip.lerp(knee, .50) + top * .125 - along * .02 - HEAD[n]); c.rotate(1, n, REST[n].inverted() @ frame_of(along + Vector((0, -.35, 0)), -top), True); c.slider(1, 'fingers.' + t, 'Fist', .22)
        else:
            grip = handle(r['hands'][i]); c.move(1, n, grip + Vector((.047 * side, 0, .060)) - HEAD[n]); c.rotate(1, n, REST[n].inverted() @ frame_of(Vector((-.22 * side, 0, -1)), Vector((-side, 0, 0))), True)
        c.move(1, 'elbow.' + t, Vector(r['elbow'][i]) - HEAD['elbow.' + t])
    for n, v in r['face_sliders'].items(): c.slider(1, 'face', n, v)
    if blinks: blink(c, *blinks)
    c.finish(marks)
LEVELS = lambda n: [(1, 'Level'), (1 + n // 4, 'Top'), (1 + n // 2, 'Level'), (1 + 3 * n // 4, 'Bottom')]
WIDE = [(.62, .10, .86), (-.62, .10, .86)]
RIDES = {
    'Base Broom Hover': dict(up=22, pelvis=22, back=20, thigh=(20, 24), shin=(28, 38), spread=(20, 20), splay=(3, 3), toe_out=6, point=22, seat_y=.10, seat_z=.015, reach=14, hands=(-.335, -.21), elbow=WIDE, face_sliders={'Smile L': .15, 'Smile R': .15}),
    'Base Broom Cruise': dict(up=15, pelvis=30, back=34, thigh=(24, 28), shin=(52, 60), spread=(17, 17), splay=(0, 0), toe_out=5, point=30, seat_y=.10, seat_z=.015, reach=14, hands=(-.42, -.295), elbow=WIDE, face_sliders={'Brows angry': .2, 'Lids slant': .15}),
    'Base Broom Fast': dict(up=4, pelvis=48, back=70, thigh=(40, 44), shin=(72, 78), spread=(14, 14), splay=(-2, -2), toe_out=3, point=38, seat_y=.13, seat_z=.015, reach=10, hands=(-.50, -.375), elbow=[(.62, .15, .80), (-.62, .15, .80)], face_sliders={'Brows angry': .55, 'Lids slant': .45, 'Squint': .35}),
    'Base Broom Side Idle': dict(up=18, yaw=60, twist=-36, pelvis=9, back=29, thigh=(6, 6), shin=(4, 10), spread=(-3, -3), splay=(3, 3), toe_out=3, point=18, seat_x=-.03, seat_y=.08, seat_z=.02, reach=14, hands=(None, -.145), elbow=[(.45, .40, .80), (-.45, .05, .86)], face=6, face_sliders={'Smile L': .45, 'Smile R': .45}),
    'Base Broom Side Cruise': dict(up=18, yaw=52, twist=-40, pelvis=17, back=38, thigh=(8, 12), shin=(16, 26), spread=(-3, -3), splay=(3, 3), toe_out=3, point=26, seat_x=-.03, seat_y=.08, seat_z=.02, reach=18, hands=(-.295, -.17), elbow=[(.62, .05, .80), (-.62, .05, .86)], face_sliders={'Smile L': .3, 'Smile R': .3}),
}
ride('Base Broom Hover', 72, RIDES['Base Broom Hover'], lambda p: dict(lift=.030 * wave(p, .25), side=.014 * wave(p), pitch=-1.6 * wave(p, .15), roll=1.6 * wave(p, .1), breathe=.8 * wave(p * 2, .3), look=5 * wave(p, .4), nod=-1.5 * wave(p, .35), tilt=-1.2 * wave(p, .1), swing=(4 * wave(p, .40), 4 * wave(p, .52))), LEVELS(72), (30,))
ride('Base Broom Cruise', 48, RIDES['Base Broom Cruise'], lambda p: dict(lift=.018 * wave(p, .25), side=.012 * wave(p), pitch=-1.2 * wave(p, .12), roll=2.2 * wave(p, .2), breathe=.8 * wave(p, .4), nod=-1.2 * wave(p, .35), tilt=-1.8 * wave(p, .2), swing=(2.5 * wave(p, .40), 2.5 * wave(p, .5))), LEVELS(48), (20,))
ride('Base Broom Fast', 24, RIDES['Base Broom Fast'], lambda p: dict(lift=.007 * wave(p * 2, .25) + .005 * wave(p), side=.004 * wave(p * 3), pitch=-.5 * wave(p * 2, .1), roll=1.0 * wave(p, .2), breathe=.5 * wave(p * 2, .4), nod=-.7 * wave(p * 2, .4), swing=(1.8 * wave(p * 2, .4), 1.8 * wave(p * 2, .6))), LEVELS(24))
ride('Base Broom Side Idle', 96, RIDES['Base Broom Side Idle'], lambda p: dict(lift=.026 * wave(p, .25), side=.010 * wave(p), pitch=-1.2 * wave(p, .15), roll=1.2 * wave(p, .1), breathe=.8 * wave(p * 2, .3), look=7 * wave(p, .45), nod=-1.2 * wave(p * 2, .4), tilt=3 * wave(p, .45), swing=(9 * wave(p * 2), 9 * wave(p * 2, .5))), LEVELS(96), (22, 70))
ride('Base Broom Side Cruise', 48, RIDES['Base Broom Side Cruise'], lambda p: dict(lift=.018 * wave(p, .25), side=.012 * wave(p), pitch=-1.2 * wave(p, .12), roll=1.8 * wave(p, .2), breathe=.8 * wave(p, .4), nod=-1.2 * wave(p, .35), tilt=-1.4 * wave(p, .2), swing=(2.5 * wave(p, .4), 2.5 * wave(p, .45))), LEVELS(48), (34,))

# ------------------------------------------------------------------ leave the file ready to play
scene['Walk cycle covers'] = WALK; scene['Run cycle covers'] = RUN
idle = bpy.data.actions['Base Idle']; rig.animation_data.action = idle; rig.animation_data.action_slot = idle.slots[0]
scene.frame_start, scene.frame_end = 1, 96; scene.sync_mode = 'FRAME_DROP'; scene.frame_set(1); flight.hide_viewport = flight.hide_render = True
for a in bpy.data.actions:
    if a.name.startswith('Base '): a.asset_mark()
print('CHECK keys', {a.name: (len({k.co.x for f in (q for l in a.layers for s in l.strips for b in s.channelbags for q in b.fcurves) for k in f.keyframe_points})) for a in bpy.data.actions if a.name.startswith('Base ')}, 'other actions', [a.name for a in bpy.data.actions if not a.name.startswith('Base ')])
bpy.ops.outliner.orphans_purge(do_recursive=True); bpy.context.preferences.filepaths.save_version = 0
bpy.ops.file.pack_all(); bpy.ops.wm.save_as_mainfile(filepath=str(out), relative_remap=False)
