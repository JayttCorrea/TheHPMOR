"""Tools used by pictures.py to place and pose characters. Metres and degrees.

A character's own directions: +X is its left, -Y is forward, +Z is up. Facing 0 looks toward -Y; 90 looks toward +X.
"""
import bpy, json, random, sys
from math import radians, degrees, atan2, sin, cos, pi
from pathlib import Path
from mathutils import Vector, Matrix, Euler, Quaternion
from bpy_extras.object_utils import world_to_camera_view
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; CAST = ROOT / 'assets/characters'
sys.path.append(str(CAST / 'child-base')); import shoulder
FACES = {  # from the table in child-base/README.md
 'smile': dict(Squint=.2, Smile=.8), 'happy': dict(Mouth_open=.9, Mouth_narrow=-.3, Smile=1, Brows_up=.4), 'determined': dict(Brows_angry=.6, Lids_slant=.5, Smile=-.2),
 'angry': dict(Brows_angry=1, Lids_slant=1, Squint=.3, Smile=-.7, Brows_up=-.4), 'shouting': dict(Brows_angry=1, Lids_slant=.8, Mouth_open=1, Mouth_narrow=-.5, Smile=-.3, Brows_up=-.2),
 'sad': dict(Brows_angry=-1, Lids_slant=-1, Squint=.2, Smile=-.8), 'scared': dict(Brows_angry=-1, Eyes_wide=1, Iris_size=-1, Mouth_open=.5, Mouth_narrow=-.2, Smile=-.5, Brows_up=.6),
 'surprised': dict(Eyes_wide=1, Mouth_open=.8, Mouth_narrow=.6, Brows_up=1), 'smirk': dict(Smile_L=1, Smile_R=-.1, Brows_up_L=.7, Brows_up_R=-.3, Lids_slant=.4, Squint=.3),
 'tired': dict(Brows_angry=-.7, Lids_slant=-.4, Blink=.45, Smile=-.4), 'effort': dict(Teeth=1, Strain=1, Squint=1, Blink=.32, Brows_angry=.6, Lids_slant=.35), 'asleep': dict(Blink=1), 'worried': dict(Brows_angry=-.8, Brows_up=.4, Smile=-.5), 'calm': {}, 'pain': dict(Blink=1, Brows_angry=-1, Mouth_open=.4, Mouth_narrow=-.4, Smile=-.8)}
def new_scene(name, sky=(.55, .6, .64)):
    global scene, out
    out = HERE / f'{name}.blend'; bpy.ops.wm.read_homefile(use_empty=True); bpy.ops.wm.save_as_mainfile(filepath=str(out)); scene = bpy.context.scene; scene.name = name
    w = scene.world = bpy.data.worlds.new('Sky'); w.use_nodes = True; t = w.node_tree; t.nodes.clear(); l = t.nodes.new('ShaderNodeLightPath'); m = t.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; b = t.nodes.new('ShaderNodeBackground'); o = t.nodes.new('ShaderNodeOutputWorld')
    m.inputs[6].default_value = (0, 0, 0, 1); m.inputs[7].default_value = (*sky, 1); t.links.new(l.outputs[0], m.inputs[0]); t.links.new(m.outputs[2], b.inputs[0]); t.links.new(b.outputs[0], o.inputs[0])
    sun = bpy.data.objects.new('Toon Sun', bpy.data.lights.new('Toon Sun', 'SUN')); sun.data.energy = pi; sun.data.angle = 0; scene.collection.objects.link(sun)
    scene.render.engine = 'BLENDER_EEVEE'; scene.view_settings.view_transform = 'Standard'; scene.render.resolution_x, scene.render.resolution_y, scene.render.resolution_percentage = 1280, 720, 100; scene.eevee.taa_render_samples = 16
    return scene
shapes = {}
def shape(name, at=(0, 0, 0), turn=0, scale=1, tilt=0, roll=0, label=None):
    """Put a placeholder shape in the picture. turn is about the vertical, tilt about its X, roll about its Y."""
    if name not in shapes or shapes[name][0] is not scene.as_pointer():
        with bpy.data.libraries.load(str(HERE / 'Placeholders.blend'), link=True, relative=True) as (a, b): b.collections = [name]
        shapes[name] = (None, b.collections[0])
    e = bpy.data.objects.new(label or name, None); e.instance_type = 'COLLECTION'; e.instance_collection = shapes[name][1]; e.empty_display_size = .2; scene.collection.objects.link(e)
    e.location = at; e.rotation_euler = (radians(tilt), radians(roll), radians(turn)); e.scale = scale if hasattr(scale, '__len__') else (scale,) * 3; return e
def along(name, a, b, thick=1, part=.78):            # a spell on its way from a to b. In the picture it has flown this part of the way; the film moves it from "from" to "to"
    a, b = Vector(a), Vector(b); far = (b - a).length; turn = (b - a).to_track_quat('X', 'Z').to_euler(); size = min(thick, 1.2 * far)
    e = shape(name, a.lerp(b, part), scale=size); e.rotation_euler = turn; t = shape(name.replace('Spell', 'Spell trail'), a, label=name + ' trail'); t.rotation_euler = turn; t.scale = (max(.02, far * part - .10 * size), size, size)
    e['from'], e['to'], e['trail'] = a, b, t.name; return e
def forest(seed, clear, keep=(), near=(), count=46, size=26):
    """Ground, leaves and trees at random places. clear: areas (x, y, radius) without trees."""
    r = random.Random(seed); shape('Ground'); shape('Fallen leaves', turn=seed * 40); done = []
    for n, x, y in near: shape(n, (x, y, 0), r.uniform(0, 360)); done.append((x, y))
    tries = 0
    while len(done) < count and tries < 3000:
        tries += 1; x, y = r.uniform(-size, size), r.uniform(-size, size)
        if any((x - a) ** 2 + (y - b) ** 2 < c * c for a, b, c in clear) or any((x - a) ** 2 + (y - b) ** 2 < 5 for a, b in done): continue
        if Vector((x, y)).length > size: continue
        done.append((x, y)); shape(r.choice(('Tree A', 'Tree A', 'Tree B', 'Tree C')), (x, y, 0), r.uniform(0, 360), r.uniform(.85, 1.2))
        if r.random() < .55: shape(r.choice(('Bush', 'Bush', 'Rock')), (x + r.uniform(-1.4, 1.4), y + r.uniform(-1.4, 1.4), 0), r.uniform(0, 360), r.uniform(.7, 1.3))
def camera(at, target, lens=35, roll=0, light=-24):     # light: 0 shines from behind the camera, minus from its left, plus from its right
    c = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera')); scene.collection.objects.link(c); scene.camera = c; c.data.lens = lens; c.location = at; d = Vector(target) - Vector(at)
    c.rotation_euler = (d.to_track_quat('-Z', 'Y').to_matrix() @ Matrix.Rotation(radians(roll), 3, 'Z')).to_euler(); sun = bpy.data.objects['Toon Sun']; view = atan2(-d.x, d.y); sun.rotation_euler = (.84, 0, radians(light) + view); return c
def focus(on, f=.9):                                 # sharp at this child's face, or at a place. f: small numbers blur more
    p = on.world('head', (0, .1, -.12)) if isinstance(on, Child) else Vector(on); d = scene.camera.data; m = scene.camera.matrix_basis.inverted()
    d.dof.use_dof = True; d.dof.focus_distance = -(m @ p).z; d.dof.aperture_fstop = f
def purple(behind=3.6):                              # purple light: strong beyond this distance from the camera, weak on the people in front
    for n, d in (('Purple filter light', .3), ('Purple filter', behind)): e = shape(n); e.parent = scene.camera; e.location = (0, 0, -d); e.scale = (max(1, d / 2),) * 3
def side(d, n, s=''): return {(k.replace('_', ' ') + t): v for k, v in d.items() for t in ((' L', ' R') if k in ('Smile', 'Brows_up', 'Blink') else ('',))}
actions = {}; count = {}
class Child:
    """One character, linked to its own file. Pose it with the calls below, or by hand in the finished scene file."""
    def __init__(s, name, x, y, facing=0, z=0, wand=True, face=None, eyes=None):
        with bpy.data.libraries.load(str(CAST / name.lower() / f'{name}.blend'), link=True, relative=True) as (a, b): b.collections = [name]
        c = b.collections[0]; scene.collection.children.link(c); ov = c.override_hierarchy_create(scene, bpy.context.view_layer, do_fully_editable=True)
        for q in [q for q in scene.collection.children if q.library]: scene.collection.children.unlink(q)
        s.name = name; s.rig = next(o for o in ov.all_objects if o.type == 'ARMATURE'); s.P = s.rig.pose.bones; s.B = s.rig.data.bones; s.rest = {b.name: b.matrix_local.copy() for b in s.B}
        s.rig.location = (x, y, z); s.rig.rotation_euler = (0, 0, radians(facing)); s.k = s.P['settings']['Body: Height'] / 1.9; s.set(**{'Outfit: Wand': int(wand)})
        s.arm('L', (.24, .02, -1), (.12, -.22, -1)); s.arm('R', (-.24, .02, -1), (-.12, -.22, -1))
        if name == 'Harry' and eyes is None: eyes = 'Round glasses'
        if eyes: s.wear(eyes)
        if face: s.face(face)
    def set(s, **k):
        for n, v in k.items(): s.P['settings'][n] = float(v) if isinstance(s.P['settings'][n], float) else v
    def face(s, look=None, **more):
        for n in ([k for k in s.P['face'].keys()] if look else ()): s.P['face'][n] = 0.
        for n, v in side({**FACES.get(look, {}), **more}, None).items(): s.P['face'][n] = float(v)
    def fist(s, t, v=.8): s.P['fingers.' + t]['Fist'] = float(v)
    def lie(s, tilt, z, roll=0): s.rig.rotation_euler.x = radians(tilt); s.rig.rotation_euler.y = radians(roll); s.rig.location.z = z
    def act(s, name, frame):                         # start from a frame of a base cycle; the pose can be changed afterwards
        if name not in actions or actions[name][0] != scene.name:
            with bpy.data.libraries.load(str(CAST / 'child-base/Child Cycles.blend'), link=True, relative=True) as (a, b): b.actions = [name]
            actions[name] = (scene.name, b.actions[0])
        a = actions[name][1]
        for f in [f for l in a.layers for st in l.strips for bag in st.channelbags for f in bag.fcurves]:
            v = f.evaluate(frame); head, _, tail = f.data_path.partition('"]'); bone = s.P[head.split('["')[1]]; tail = tail.lstrip('.')
            if tail.startswith('["'): bone[tail[2:-2]] = v
            else: getattr(bone, tail)[f.array_index] = v
        s.face(); return s
    def pose_of(s, n):                               # where a bone is now, in the character's space
        b = s.B[n]; own = s.rest[n]
        if n[:-1] == 'shoulder.' and 'shoulder_follow.L' in s.B:       # the collarbone follows the arm
            k = s.P['settings']['Shoulder follows ' + n[-1]] * (1 - s.P['settings']['Drag: Hand ' + n[-1]])
            if k: own = own @ Quaternion().slerp(shoulder.turn(shoulder.rest_way(s.B['upper_arm.' + n[-1]]), s.P['upper_arm.' + n[-1]].rotation_quaternion, 1 if n[-1] == 'L' else -1).to_quaternion(), k).to_matrix().to_4x4()
        if not b.parent: return own @ s.P[n].matrix_basis
        return s.pose_of(b.parent.name) @ s.rest[b.parent.name].inverted() @ own @ s.P[n].matrix_basis
    def turn(s, bone, x=0, y=0, z=0):                # x leans forward, y leans to its left, z turns to its left
        p = s.P[bone]; R = s.rest[bone].to_3x3(); m = R.inverted() @ Euler([radians(a) for a in (x, y, z)]).to_matrix() @ R; loc = p.location.copy()
        if p.rotation_mode == 'QUATERNION': p.rotation_quaternion = m.to_quaternion()
        else: p.rotation_euler = m.to_euler(p.rotation_mode)
        return s
    def move(s, bone, v): s.P[bone].location = s.rest[bone].to_3x3().inverted() @ Vector(v); return s
    def _put(s, n, want):                            # give a bone this rotation in the character's space
        b = s.B[n]; p = s.P[n]
        for i in range(8 if n.startswith('upper_arm.') else 1):        # the collarbone answers to the upper arm, so come closer in a few steps
            before = s.pose_of(b.parent.name) @ s.rest[b.parent.name].inverted() @ s.rest[n]; m = before.to_3x3().normalized().inverted() @ want
            if p.rotation_mode == 'QUATERNION': p.rotation_quaternion = m.to_quaternion()
            else: p.rotation_euler = m.to_euler(p.rotation_mode)
    def arm(s, t, upper, fore, hand=None):           # directions of the upper arm, forearm and hand
        s.set(**{'Drag: Hand ' + t: 0.})
        for n, d in (('upper_arm.', upper), ('forearm.', fore), ('hand.', hand or fore)):
            R = s.rest[n + t].to_3x3(); s._put(n + t, (R @ Vector((0, 1, 0))).rotation_difference(Vector(d)).to_matrix() @ R)
        return s
    def reach(s, t, wrist, hand, elbow=None):        # wrist at a place in rig units (as the bones at rest), hand pointing in a direction
        n = 'hand_ik.' + t; s.set(**{'Drag: Hand ' + t: 1.}); s.move(n, Vector(wrist) - s.rest[n].translation); R = s.rest[n].to_3x3()
        s._put(n, (R @ Vector((0, 1, 0))).rotation_difference(Vector(hand)).to_matrix() @ R)
        if elbow: s.move('elbow.' + t, Vector(elbow) - s.rest['elbow.' + t].translation)
        return s
    def local(s, p): return (Matrix.Translation(s.rig.location) @ s.rig.rotation_euler.to_matrix().to_4x4()).inverted() @ Vector(p) / s.k
    def aim(s, at=None, d=None, t='R', bend=.45):    # point the wand itself exactly at a place, or the arm roughly in a direction
        if at is None or t == 'L': return s._aim(at, d, t, bend)
        want = s.local(at); start = want - s.pose_of('upper_arm.R').translation; best = (9, None, bend)
        for more in (0, .1, .2, .3, -.1, -.2):       # turn the whole arm in small steps until the line of the wand runs through the place; if it cannot, bend the elbow differently
            d = start.normalized()
            for i in range(80):
                s._aim(None, d, t, bend + more); a, b = s.local(s.tip(0)), s.local(s.tip()); off = (b - a).rotation_difference(want - b)
                if off.angle < best[0]: best = (off.angle, d.copy(), bend + more)
                if off.angle < .0005: return s
                d = Quaternion().slerp(off, .35) @ d
        s._aim(None, best[1], t, best[2]); print('CHECK', s.name, 'cannot point the wand there; still off by', round(degrees(best[0]), 1), 'degrees'); return s
    def way(s, v): return s.rig.rotation_euler.to_matrix().inverted() @ Vector(v).normalized()      # a direction in the picture, seen from this child
    def put_hand(s, t, wrist, to, palm, elbow=(0, 0, -1)):   # wrist exactly at a place, fingers pointing 'to', palm facing 'palm', elbow falling towards 'elbow' (all in the picture)
        R = s.rest['hand.' + t].to_3x3(); y = s.way(to); z = s.way(palm); z = (z - y * z.dot(y)).normalized(); s._arm_to(t, s.local(wrist), Matrix((y.cross(z), y, z)).transposed(), s.way(elbow))
    def point_wand(s, at, gap, along, elbow=(0, 0, -1)):     # wand tip this far from a place, pointing exactly at it; 'along' is the direction in which the wand points
        d = s.way(along); u = Vector((0, 0, 1)); u = (u - d * u.dot(d)).normalized(); H = Matrix((u, d, u.cross(d))).transposed() @ Matrix.Rotation(radians(26), 3, 'Z')
        W = s.rest['hand.R'].inverted() @ s.rest['wand']; H = (H @ W.to_3x3() @ Vector((0, 1, 0))).rotation_difference(d).to_matrix() @ H
        s._arm_to('R', s.local(at) - d * (gap / s.k + s.reach_of_wand()) - H @ W.translation, H, s.way(elbow))
    def _arm_to(s, t, W, hand, pole):                # bend shoulder and elbow so that the wrist comes to W; the forearm takes half of the hand's twist
        s.set(**{'Drag: Hand ' + t: 0.}); a, b = s.B['upper_arm.' + t].length, (s.rest['hand.' + t].translation - s.rest['forearm.' + t].translation).length
        for i in range(8):                           # the shoulder joint moves with the arm, so come closer in a few steps
            S = s.pose_of('upper_arm.' + t).translation; v = W - S; c = v.length
            if c > (a + b) * .998: i == 7 and print('CHECK', s.name, t, 'arm is too short by', round((c - a - b) * s.k * 100, 1), 'cm'); c = min(c, (a + b) * .998)
            v.normalize(); p = (pole - v * pole.dot(v)).normalized(); h = (a * a + c * c - b * b) / (2 * c); E = S + v * h + p * max(0, a * a - h * h) ** .5; fore = (S + v * c - E).normalized()
            R = s.rest['upper_arm.' + t].to_3x3(); s._put('upper_arm.' + t, (R @ Vector((0, 1, 0))).rotation_difference(E - S).to_matrix() @ R)
            R = s.rest['forearm.' + t].to_3x3(); r = s.rest['hand.' + t].to_3x3().col[2]; y = R.col[1]; plain = y.rotation_difference(fore)
            f = lambda y, z: (lambda z: Matrix((y.cross(z), y, z)).transposed())((z - y * z.dot(y)).normalized()); full = (f(fore, hand.col[2]) @ f(y, r).inverted()).to_quaternion()
            s._put('forearm.' + t, plain.slerp(full, .5).to_matrix() @ R); s._put('hand.' + t, hand)
    def cup(s, name, out=.34, down=.10, count=7, scale=.62):   # both hands together, palms up, with a small pile of things lying in them. out: how far in front of the chest, down: how far below it (rig units)
        import random
        dice = random.Random(3); C = s.pose_of('chest').translation; q = s.rig.rotation_euler.to_matrix(); put = lambda v: s.rig.location + q @ (Vector(v) * s.k); mid = Vector((0, C.y - out, C.z - down))
        for t, x in (('L', 1), ('R', -1)): s.put_hand(t, put(mid + Vector((.062 * x, 0, 0))), q @ Vector((-.22 * x, -1, .10)), q @ Vector((-.30 * x, .05, 1)), q @ Vector((.7 * x, .3, -1))); s.fingers(t, index=.22, middle=.24, ring=.26, little=.28, thumb=.05)
        bpy.context.view_layer.update(); b = s.P['hand.R']; hand = (s.rig.matrix_world @ b.matrix @ Matrix.Translation((0, b.bone.length, 0))).inverted(); made = []
        low = [(-.030, -.055), (.028, -.050), (-.026, -.108), (.030, -.104), (.0, -.080)]; spots = [(x, y, .040) for x, y in low] + [(-.012, -.070, .072), (.016, -.092, .070)]
        for i, (x, y, z) in enumerate(spots[:count]):
            e = shape(name, put(mid + Vector((x, y, z))), dice.uniform(0, 360), scale * s.k, dice.uniform(60, 105), dice.uniform(-20, 20), label=f'{s.name} {name.lower()}s' if not i else f'{s.name} {name.lower()} {i + 1}'); made.append(e)
            e.parent = s.rig; e.parent_type = 'BONE'; e.parent_bone = 'hand.R'; e.matrix_parent_inverse = hand
        return made
    GOGGLES = dict(wrist=(0.1656, -0.2376, 1.6278), turn=((0.6047, 0.1958, 0.772), (0.0264, -0.9737, 0.2262), (0.796, -0.1164, -0.594)), thumb=(40, 0, 68), curl=dict(index=.52, middle=.26, ring=.06, little=0., thumb=.3), elbow=(.75, -.25, -1))
    def goggles(s):                                  # both hands make rings around the eyes; they follow the head, so turn the head first
        g = s.GOGGLES; H = s.pose_of('head') @ s.rest['head'].inverted(); D = Matrix(g['turn']); M = Matrix.Diagonal((-1, 1, 1))
        for t, x in (('L', 1), ('R', -1)):
            d = D if x > 0 else M @ D @ M; w = Vector(g['wrist']); w.x *= x; s.P['fingers.' + t]['Hold wand'] = 0.; s._arm_to(t, H @ w, (H.to_3x3() @ d @ s.rest['hand.' + t].to_3x3()).normalized(), Vector((g['elbow'][0] * x, *g['elbow'][1:])))
            p = s.P['thumb.1.' + t]; p.rotation_mode = 'XYZ'; p.rotation_euler = [radians(a) * (1 if x > 0 or k == 0 else -1) for k, a in enumerate(g['thumb'])]; s.fingers(t, **g['curl'])
    def fingers(s, t, **k):                          # bend single fingers: index, middle, ring, little, thumb (0 straight, 1 closed)
        for n, v in k.items(): s.P['fingers.' + t]['Curl ' + n] = float(v)
    def cast(s, spell, at, thick=1, part=1, bend=.45, aim=True):   # a spell: flies straight out of the wand to the place. part: how far it has come in the picture
        if aim: s.aim(at, bend=bend)
        e = along(spell, s.tip(), at, thick, min(part, .78)); bpy.context.view_layer.update(); b = s.P['hand.R']; hand = (s.rig.matrix_world @ b.matrix @ Matrix.Translation((0, b.bone.length, 0))).inverted()
        for q in (e, bpy.data.objects[e['trail']]): q.parent = s.rig; q.parent_type = 'BONE'; q.parent_bone = 'hand.R'; q.matrix_parent_inverse = hand
        return e
    def line(s, far): a, b = s.tip(0), s.tip(); return b + (b - a).normalized() * far      # a place this far in front of the wand
    def _aim(s, at, d, t, bend):
        s.set(**{'Drag: Hand ' + t: 0.}); x = -1 if t == 'R' else 1; shoulder = s.pose_of('upper_arm.' + t).translation
        d = (Vector(d) if d else s.local(at) - shoulder).normalized()
        def frame(y): y = y.normalized(); u = Vector((-x * .25, 0, 1)) if abs(y.z) < .85 else Vector((-x * .25, 1, .2)); u = (u - y * u.dot(y)).normalized(); return Matrix((u, y, u.cross(y))).transposed()
        if t == 'L': return s.arm(t, d * (1 - bend) + Vector((.12, 0, -bend)), d)
        H = s.rest['hand.R'].to_3x3(); low = d * (1 - bend) + Vector((x * .14, .05, -bend))
        s._put('upper_arm.R', frame(low) @ H.inverted() @ s.rest['upper_arm.R'].to_3x3()); s._put('forearm.R', frame(d) @ H.inverted() @ s.rest['forearm.R'].to_3x3()); s._put('hand.R', frame(d) @ Matrix.Rotation(radians(26), 3, 'Z')); return s
    def eyes(s, at):                                 # both eyes on a place (the look-at point of the rig); the head does not turn
        s.move('look_at', s.local(at) - s.rest['look_at'].translation); return s
    def look(s, at, part=.75, eyes=None):            # turn the head (and neck) to a place; both eyes aim exactly at it, or at another place
        s.eyes(at if eyes is None else eyes)
        v = s.local(at) - Vector((0, .03, 1.62)); z = max(-75, min(75, degrees(atan2(v.x, -v.y)))); x = max(-35, min(40, -degrees(atan2(v.z, Vector(v.xy).length))))
        want = s.local(at if eyes is None else eyes); mid = (s.rest['eye.L'].translation + s.rest['eye.R'].translation) / 2; hz, hx = z * .7, x * .7; s.turn('neck', z=z * .3, x=x * .3)
        for i in range(12):                          # the eyes turn a little (20 degrees sideways, 12 up or down); the head does the rest
            s.turn('head', z=hz, x=hx); m = s.pose_of('head') @ s.rest['head'].inverted(); v = m.to_3x3().inverted() @ (want - m @ mid); side, up = degrees(atan2(v.x, -v.y)), degrees(atan2(v.z, Vector(v.xy).length))
            more_z, more_x = side - max(-20, min(20, side)), up - max(-12, min(12, up))
            if abs(more_z) + abs(more_x) < .5: break
            hz, hx = max(-60, min(60, hz + .8 * more_z)), max(-45, min(45, hx - .8 * more_x))
        else: print('CHECK', s.name, 'cannot turn the head far enough; the eyes are', round(more_z), 'and', round(more_x), 'degrees past comfortable')
        return s
    def foot(s, t, x=0, y=0, z=0, pitch=0, yaw=0):   # moved from its place; pitch 90 is toes down, yaw turns the toes outward
        q = 1 if t == 'L' else -1; s.set(**{'Drag: Foot ' + t: 1.}); s.move('foot_ik.' + t, (x * q, y, z)); s.turn('foot_ik.' + t, x=pitch, z=yaw * q); return s
    def stand(s, wide=.03, step=0): s.foot('L', wide, -step, yaw=8); s.foot('R', wide, step, yaw=8); return s
    def attach(s, e, bone, at=(0, 0, 0), rot=(0, 0, 0), scale=1):   # at is in rig units, where the bone was at rest
        b = s.B[bone]; e.parent = s.rig; e.parent_type = 'BONE'; e.parent_bone = bone; e.matrix_parent_inverse = (s.rest[bone] @ Matrix.Translation((0, b.length, 0))).inverted(); e.location = at; e.rotation_euler = [radians(a) for a in rot]; e.scale = (scale,) * 3; return e
    def wear(s, name): return s.attach(shape(name, label=f'{s.name} {name.lower()}'), 'head')
    def world(s, bone, off=(0, 0, 0)):               # where a bone is in the picture (arms with Drag 0 only)
        m = Matrix.Translation(s.rig.location) @ s.rig.rotation_euler.to_matrix().to_4x4() @ Matrix.Scale(s.k, 4); return m @ (s.pose_of(bone) @ Vector(off))
    def reach_of_wand(s):                            # how far the real wand model of this child goes past the grip: wands have different lengths
        if not hasattr(s, 'wand_end'):
            bpy.context.view_layer.update(); far = []; inv = (s.rig.matrix_world @ s.P['wand'].matrix).inverted()
            for i in bpy.context.evaluated_depsgraph_get().object_instances:
                if i.is_instance and i.parent and i.parent.original.name == s.name + ' Wand' and i.object.type == 'MESH': m = inv @ i.matrix_world; far += [(m @ v.co).y for v in i.object.data.vertices]
            s.wand_end = max(far) - .004 if far else .30
        return s.wand_end
    def tip(s, far=None):                            # the point of the wand in the right hand (far: rig units from the grip)
        far = s.reach_of_wand() if far is None else far
        m = Matrix.Translation(s.rig.location) @ s.rig.rotation_euler.to_matrix().to_4x4() @ Matrix.Scale(s.k, 4); return m @ (s.pose_of('hand.R') @ s.rest['hand.R'].inverted() @ s.rest['wand'] @ Vector((0, far, 0)))
    def broom(s, red=False):
        with bpy.data.libraries.load(str(CAST / 'child-base/Child Cycles.blend'), link=True, relative=True) as (a, b): b.meshes = ['Broom']
        o = bpy.data.objects.new(s.name + ' broom', b.meshes[0]); scene.collection.objects.link(o); s.attach(o, 'root')
        if red: tint(o, 'Red broom', (1, .06, .03))
        return o
    def ride(s, name='Base Broom Fast', frame=1, red=False): s.act(name, frame); return s.broom(red)
def tint(o, name, c):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (*c, 1); q = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], q.inputs[0])
    for sl in o.material_slots: sl.link = 'OBJECT'; sl.material = m
def finish(arrows=()):
    """Save the scene, open it again as a person would, and draw the picture. arrows: movements, as pairs of places."""
    import time
    path = str(out); name = out.stem; bpy.context.view_layer.update(); bpy.ops.wm.save_mainfile(); bpy.ops.wm.open_mainfile(filepath=path); sc = bpy.context.scene; cam = sc.camera
    marks = [[list(world_to_camera_view(sc, cam, Vector(p)))[:2] for p in a] for a in arrows]; f = HERE / 'pictures/arrows.json'; d = json.loads(f.read_text()) if f.exists() else {}; d[name] = marks; f.write_text(json.dumps(d, indent=1, sort_keys=True))
    sc.render.filepath = f'//pictures/{name}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print(f'RENDER {name}: {time.time() - t:.1f} s; missing files:', [l.filepath for l in bpy.data.libraries if not Path(bpy.path.abspath(l.filepath)).exists()], 'absolute links:', [l.filepath for l in bpy.data.libraries if not l.filepath.startswith('//')])
    old = Path(path + '1'); old.exists() and old.unlink()
