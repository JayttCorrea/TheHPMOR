"""Give the storyboard scenes movement: camera, focus, spells and people.

  blender --background --python moves.py -- 01 02 02b

This opens ../storyboard/Scene 01.blend and adds the movement written in shots.py. It removes any movement already
in that scene, so do not run it on a scene you animated by hand. Frame 0 always keeps the storyboard picture;
the film starts at frame 1, at 24 frames per second.

The camera is moved by three helpers that you can grab in Blender:
  Camera place - where the camera is.   Look here - what it points at.   Sharp here - what is in focus.
"""
import bpy, sys
from math import radians, degrees, sin, cos, pi, atan2
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
HERE = Path(__file__).resolve().parent; BOARD = HERE.parent / 'storyboard'; ROOT = HERE.parents[2]; FPS = 24
CYCLES = {'Base Walk': 24, 'Base Run': 16, 'Base Broom Hover': 72, 'Base Broom Fast': 24, 'Base Broom Cruise': 48}
def lengths(): return {l.split()[0]: float(l.split()[2]) for l in (HERE / 'lines.txt').read_text(encoding='utf8').splitlines() if ' length ' in l and '|' not in l and l[0] != '#'}
def fr(t): return round(t * FPS) + 1
def curves(o):
    a = o.animation_data; return a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves if a and a.action and a.action.layers else ()
def key(o, path, t, v, i=-1, ease='BEZIER', owner=None):
    """Set a property at time t. The first key also stores the storyboard value on frame 0."""
    full = (f'pose.bones["{o.name}"].' if owner else '') + path; root = owner or o; now = [c for c in curves(root) if c.data_path == full and i in (-1, c.array_index)]
    if not now: o.keyframe_insert(path, index=i, frame=0)
    if path.startswith('["'): o[path[2:-2]] = v
    elif i >= 0: getattr(o, path)[i] = v
    else: setattr(o, path, v)
    o.keyframe_insert(path, index=i, frame=fr(t))
    for c in curves(root):
        if c.data_path == full and i in (-1, c.array_index):
            for k in c.keyframe_points:
                if k.co.x == 0: k.interpolation = 'CONSTANT'
                elif k.co.x == fr(t): k.interpolation = ease; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
class Shot:
    def __init__(s, name):
        s.name = name; bpy.ops.wm.open_mainfile(filepath=str(BOARD / f'Scene {name}.blend')); s.sc = bpy.context.scene; s.sc.frame_set(0); s.len = lengths()[name]; s.sc.render.fps = FPS
        for o in list(s.sc.objects):
            if o.animation_data and o.animation_data.action: a = o.animation_data.action; o.animation_data_clear() if not o.override_library else setattr(o.animation_data, 'action', None); a.users or bpy.data.actions.remove(a)
        c = s.cam = s.sc.camera; d = c.data; d.animation_data_clear(); d.clip_start = .008
        if not s.sc.objects.get('Camera place'):
            m = c.matrix_world.copy(); far = d.dof.focus_distance if d.dof.use_dof else 5; look = m @ Vector((0, 0, -far)); q = (look - m.translation).to_track_quat('-Z', 'Y').to_matrix(); roll = (q.inverted() @ m.to_3x3()).to_euler().z
            for n, at in (('Travels along', (0, 0, 0)), ('Camera place', m.translation), ('Look here', look), ('Sharp here', look)):
                e = bpy.data.objects.new(n, None); s.sc.collection.objects.link(e); e.location = at; e.empty_display_size = .15; e.empty_display_type = {'Look here': 'CONE', 'Sharp here': 'SPHERE'}.get(n, 'PLAIN_AXES')
                if n != 'Travels along': e.parent = s.sc.objects['Travels along']
            t = s.sc.objects['Camera place'].constraints.new('TRACK_TO'); t.target = s.sc.objects['Look here']; t.track_axis = 'TRACK_NEGATIVE_Z'; t.up_axis = 'UP_Y'
            c.parent = s.sc.objects['Camera place']; c.matrix_parent_inverse.identity(); c.location = (0, 0, 0); c.rotation_mode = 'XYZ'; c.rotation_euler = (0, 0, roll); d.dof.focus_object = s.sc.objects['Sharp here']
        s.place, s.look, s.sharp, s.follow = (s.sc.objects[n] for n in ('Camera place', 'Look here', 'Sharp here', 'Travels along')); s.dof = d.dof.use_dof
        s.H = dict(at=s.place.location.copy(), look=s.look.location.copy(), lens=d.lens, roll=degrees(c.rotation_euler.z), sharp=s.sharp.location.copy(), f=d.dof.aperture_fstop); s.last = {}; s.moving = set()
        bpy.context.view_layer.update()
    # ---- finding places
    def obj(s, name): return s.sc.objects[name]
    def rig(s, name): return s.sc.objects[name + ' rig']
    def face(s, name, d=0, side=0, up=0):            # a place d metres in front of this child's eyes
        r = s.rig(name); m = r.matrix_world @ r.pose.bones['head'].matrix; k = m.to_scale().x; return m @ Vector((side / k, .13 + up / k, .20 + d / k))
    def at(s, name): return s.obj(name).matrix_world.translation.copy()
    def part(s, name):                               # the middle of a mesh, as it is posed now
        o = s.obj(name).evaluated_get(bpy.context.evaluated_depsgraph_get()); return sum((o.matrix_world @ Vector(c) for c in o.bound_box), Vector()) / 8
    # ---- camera
    def camera(s, t, at=None, look=None, lens=None, roll=None, sharp=None, f=None, cut=False, ease='BEZIER'):
        """Where the camera is at time t. Anything left out is as in the storyboard picture. cut: jump here, do not travel."""
        v = dict(at=at, look=look, lens=lens, roll=roll, sharp=sharp if sharp is not None else look, f=f); v = {k: s.H[k] if x is None else x for k, x in v.items()}
        props = [(s.place, 'location', -1, v['at']), (s.look, 'location', -1, v['look']), (s.sharp, 'location', -1, v['sharp']), (s.cam.data, 'lens', -1, v['lens']), (s.cam, 'rotation_euler', 2, radians(v['roll']))]
        if s.dof: props.append((s.cam.data, 'dof.aperture_fstop', -1, v['f']))
        for o, p, i, x in props:
            if p.startswith('dof.'): o = o.dof; q = 'aperture_fstop'; s._dof(t, x, ease)
            else: key(o, p, t, x, i, ease)
        if cut:
            for o in (s.place, s.look, s.sharp, s.cam, s.cam.data):
                for c in curves(o):
                    k = sorted(c.keyframe_points, key=lambda k: k.co.x); k[-2].interpolation = 'CONSTANT'
    def _dof(s, t, x, ease):
        d = s.cam.data
        if not any(c.data_path == 'dof.aperture_fstop' for c in curves(d)): d.keyframe_insert('dof.aperture_fstop', frame=0)
        d.dof.aperture_fstop = x; d.keyframe_insert('dof.aperture_fstop', frame=fr(t))
    def orbit(s, t0, t1, mid, turns=1, n=16, **k):   # circle around a place, starting and ending where the picture was taken
        v = s.H['at'] - Vector(mid)
        for i in range(n + 1): a = turns * 2 * pi * i / n; w = i / n; s.camera(t0 + (t1 - t0) * w, Vector(mid) + Matrix.Rotation(a, 3, 'Z') @ v, Vector(mid), ease='LINEAR' if 0 < i < n else 'BEZIER', **k)
    def travel(s, v, t0=0, stop=None):               # the camera and its helpers move steadily; at t0 they are where the picture was
        stop = stop or s.len
        for t in (0, stop): key(s.follow, 'location', t, Vector(v) * (t - t0), ease='LINEAR')
    def drift(s, *steps):                            # the same, by hand: (time, x, y, z)
        for t, *d in steps: key(s.follow, 'location', t, Vector(d), ease='LINEAR')
    # ---- people and things
    def go(s, name, *steps, ease='BEZIER'):          # steps: (time, x, y, z) away from the place in the picture
        o = s.sc.objects.get(name + ' rig') or s.obj(name); p = Vector(o.location)
        for t, *d in steps: key(o, 'location', t, p + Vector(d), ease=ease)
    def fly(s, name, path, t0=0, t1=None, step=.25, lean=1.0):      # path(t) gives a place; the child faces where it flies, leans into the turns and tips when it climbs
        r = s.rig(name); t1 = t1 or s.len; n = round((t1 - t0) / step); turn = None; g = lambda t: Vector(path(t))
        for i in range(n + 1):
            t = t0 + i * step; v = (g(t + .1) - g(t - .1)) / .2; w = (g(t + .35) - g(t + .15)) / .2; a = atan2(v.x, -v.y); bend = (atan2(w.x, -w.y) - a + pi) % (2 * pi) - pi; turn = a if turn is None else turn + (a - turn + pi) % (2 * pi) - pi
            key(r, 'location', t, g(t)); key(r, 'rotation_euler', t, (-atan2(v.z, v.xy.length) * .8, max(-.6, min(.6, bend / .25 * v.length / 9.8 * lean)), turn))
    def child(s, name):                              # the posing tools of stage.py for someone in this scene
        from stage import Child
        r = s.rig(name); c = object.__new__(Child); c.name = name; c.rig = r; c.P = r.pose.bones; c.B = r.data.bones; c.rest = {b.name: b.matrix_local.copy() for b in c.B}; c.k = c.P['settings']['Body: Height'] / 1.9; return c
    def track(s, name, target, t0, t1, bend=.45, step=.25, head=False):   # the wand keeps pointing at someone who moves. target: name; do this after the movement of both
        c = s.child(name); r = c.rig; bones = ('upper_arm.R', 'forearm.R', 'hand.R') + (('neck', 'head', 'look_at') if head else ()); last = {}; found = []; now = s.sc.frame_current
        spells = [o for o in s.sc.objects if 'trail' in o.keys() and o.parent == r]; goal = Vector(spells[0]['to']) if spells else None; q = s.rig(target); start = q.matrix_world.copy() if s.sc.frame_current == 0 else None
        for i in range(round((t1 - t0) / step) + 1):
            t = t0 + i * step; s.sc.frame_set(round(fr(t))); place = q.matrix_world @ start.inverted() @ goal; c.aim(place, bend=bend); head and c.look(place); found.append((t, {n: getattr(c.P[n], 'location' if n == 'look_at' else 'rotation_quaternion' if c.P[n].rotation_mode == 'QUATERNION' else 'rotation_euler').copy() for n in bones}))
        s.sc.frame_set(now)
        for t, d in found:
            for n, v in d.items():
                if isinstance(v, Quaternion) and n in last and v.dot(last[n]) < 0: v = -v
                last[n] = v; b = c.P[n]; key(b, 'location' if n == 'look_at' else 'rotation_quaternion' if isinstance(v, Quaternion) else 'rotation_euler', t, v, owner=r, ease='LINEAR')
    def search(s, name, *steps, quick=.25, wand=False):   # steps: (time, x, y, z): from then on the child looks at this place, given from the child: x its left, -y ahead, z up. wand: the wand points there too
        r = s.rig(name); c = s.child(name); done = []; bones = ('neck', 'head', 'look_at') + (('upper_arm.R', 'forearm.R', 'hand.R') if wand else ()); late = {'look_at': 0, 'neck': .08, 'head': .08}; took = {'look_at': .10, 'neck': quick, 'head': quick}
        path = lambda b: 'location' if b.name == 'look_at' else 'rotation_quaternion' if b.rotation_mode == 'QUATERNION' else 'rotation_euler'
        for t, *d in steps:
            there = r.location + r.rotation_euler.to_matrix() @ Vector(d); c.look(there); wand and c.aim(there, bend=.12); now = [getattr(c.P[n], path(c.P[n])).copy() for n in bones]
            if done: now = [q if not isinstance(q, Quaternion) or q.dot(o) >= 0 else -q for q, o in zip(now, done[-1][1])]
            done.append((t, now))
        for i, (t, now) in enumerate(done):          # the eyes jump first, the head follows, then the wand
            for n, q in zip(bones, now):
                b = c.P[n]; w = t + late.get(n, .14)
                if i: key(b, path(b), w, done[i - 1][1][bones.index(n)], owner=r)
                key(b, path(b), w + (took.get(n, quick + .08) if i else 0), q, owner=r)
    def spin(s, name, i, *steps, ease='BEZIER'):     # degrees away from the picture. i: 0 tips, 1 leans, 2 turns
        o = s.sc.objects.get(name + ' rig') or s.obj(name); b = o.rotation_euler[i]
        for t, a in steps: key(o, 'rotation_euler', t, b + radians(a), i, ease)
    def fall(s, name, t0, t1=None, z=.12, slide=(0, 0)):           # onto the back
        r = s.rig(name); t1 = t1 or t0 + .7; b = r.rotation_euler.x; h = r.location.z
        for t, a, q in ((t0, b, h), (t1, radians(-88), z)): key(r, 'rotation_euler', t, a, 0); key(r, 'location', t, q, 2)
        for i in (0, 1):
            if slide[i]: v = r.location[i]; key(r, 'location', t0, v, i); key(r, 'location', t1, v + slide[i], i)
    def relax(s, name, t0, t1, *bones):              # these controls go back to standing
        r = s.rig(name)
        for n in bones:
            b = r.pose.bones[n]; p = 'rotation_quaternion' if b.rotation_mode == 'QUATERNION' else 'rotation_euler'; rest = {'location': Vector((0, 0, 0)), p: Quaternion((1, 0, 0, 0)) if 'quat' in p else (0, 0, 0)}
            for q, v in rest.items(): key(b, q, t0, getattr(b, q).copy(), owner=r); key(b, q, t1, v, owner=r)
    def spell(s, name, t0, fly=.3, hold=None):       # leaves the wand at t0 and arrives after 'fly' seconds; its trail fades at once, or stays until 'hold'
        o, tr = s.obj(name), s.obj(s.obj(name)['trail']); a, b = Vector(o['from']), Vector(o['to']); t1 = t0 + fly; v = Vector(o.scale); w = Vector(tr.scale); none = Vector((0, 0, 0)); far = Vector(((b - a).length, w.y, w.z))
        key(o, 'scale', 0, none, ease='CONSTANT'); key(o, 'location', t0, a, ease='LINEAR'); key(o, 'location', t1, b, ease='LINEAR'); key(o, 'scale', t0, v * .3); key(o, 'scale', t0 + min(.1, fly / 3), v); key(o, 'scale', t1, v); key(o, 'scale', t1 + .08, none, ease='CONSTANT')
        key(tr, 'scale', 0, none, ease='CONSTANT'); key(tr, 'scale', t0, Vector((.01, w.y, w.z)), ease='LINEAR'); key(tr, 'scale', t1, far, ease='LINEAR'); end = max(t1, hold or 0); key(tr, 'scale', end, far, ease='LINEAR'); key(tr, 'scale', end + .45, Vector((far.x, 0, 0)), ease='CONSTANT')
    def show(s, name, t0=None, t1=None, grow=.2):    # appears at t0, gone at t1
        o = s.obj(name); v = Vector(o.scale); none = v * .001
        if t0 is not None:
            if t0 > 0: key(o, 'scale', 0, v * 0, ease='CONSTANT')
            key(o, 'scale', t0, none); key(o, 'scale', t0 + grow, v)
        if t1 is not None: key(o, 'scale', t1, v); key(o, 'scale', t1 + .12, v * 0, ease='CONSTANT')
    def slider(s, name, bone, prop, *steps, ease='CONSTANT'):
        r = s.rig(name); b = r.pose.bones[bone]
        for t, v in steps: key(b, f'["{prop}"]', t, float(v) if isinstance(b[prop], float) else v, ease=ease, owner=r)
    def clear(s, a, b, r=1.0):                       # hide trees and bushes standing in the way between two places
        a, b = (Vector(p).to_2d() for p in (a, b)); d = b - a; n = 0
        for o in s.sc.objects:
            if o.instance_type == 'COLLECTION' and o.name.split('.')[0] in ('Tree A', 'Tree B', 'Tree C', 'Bush', 'Rock'):
                p = o.location.to_2d(); w = max(0, min(1, (p - a).dot(d) / max(d.length_squared, 1e-6)))
                if (a + d * w - p).length < r: key(o, 'scale', 0, Vector((0, 0, 0)), ease='CONSTANT'); n += 1
        return n
    def cycles(s, still=(), stop=None):
        """Find which base cycle each child is in and let it run. Parts posed by hand (looks, wands) stay as they are."""
        with bpy.data.libraries.load(str(ROOT / 'assets/characters/child-base/Child Cycles.blend'), link=True, relative=True) as (a, b): b.actions = list(CYCLES)
        src = {act.name: [c for l in act.layers for st in l.strips for bag in st.channelbags for c in bag.fcurves] for act in b.actions}; res = {}
        for r in [o for o in s.sc.objects if o.type == 'ARMATURE']:
            n = r.name[:-4]; best = (0, None, 0, [])
            def now(c):
                head, _, tail = c.data_path.partition('"]'); bone = r.pose.bones.get(head.split('["')[1]); tail = tail.lstrip('.')
                try: return bone[tail[2:-2]] if tail.startswith('["') else getattr(bone, tail)[c.array_index]
                except (KeyError, TypeError, AttributeError): return 1e9
            if n not in still:
                for an, cs in src.items():
                    live = [(c, now(c)) for c in cs if len(c.keyframe_points) > 1 and max(k.co.y for k in c.keyframe_points) - min(k.co.y for k in c.keyframe_points) > 1e-3]
                    for f in range(1, CYCLES[an] + 1):
                        hit = [c for c, v in live if abs(c.evaluate(f) - v) < 1e-4]
                        if len(hit) > best[0]: best = (len(hit), an, f, hit, len(live))
            if best[1] and best[0] > .3 * best[4]:
                _, an, f0, hit, _ = best; paths = {}
                for c in hit: paths.setdefault(c.data_path, []).append(c)
                for p, cs in paths.items():
                    if p.endswith('rotation_quaternion') and len(cs) < sum(1 for c in src[an] if c.data_path == p and len(c.keyframe_points) > 1 and max(k.co.y for k in c.keyframe_points) - min(k.co.y for k in c.keyframe_points) > 1e-3): continue
                    head, _, tail = p.partition('"]'); bone = r.pose.bones[head.split('["')[1]]; bone.keyframe_insert(tail.lstrip('.'), frame=0)
                    for c in cs:
                        q = next(x for x in curves(r) if x.data_path == p and x.array_index == c.array_index); pts = [(k.co.x - f0, k.co.y, k.handle_left[:], k.handle_right[:], k.interpolation) for k in c.keyframe_points]; q.keyframe_points.clear(); q.keyframe_points.add(len(pts))
                        for k, (x, y, hl, hr, ip) in zip(q.keyframe_points, pts): k.co = (x, y); k.handle_left_type = k.handle_right_type = 'FREE'; k.handle_left = (hl[0] - f0, hl[1]); k.handle_right = (hr[0] - f0, hr[1]); k.interpolation = ip
                        m = q.modifiers.new('CYCLES')
                        if stop: m.use_restricted_range = True; m.frame_start = -500; m.frame_end = fr(stop)
                        q.update()
                res[n] = (an, len(hit), best[4])
            else: s._breathe(r, sum(map(ord, n)) % 60)
            s._blink(r, sum(map(ord, n)))
        return res
    def _breathe(s, r, off):
        b = r.pose.bones['chest']; path = 'rotation_quaternion' if b.rotation_mode == 'QUATERNION' else 'rotation_euler'; v = getattr(b, path).copy(); b.keyframe_insert(path, frame=0)
        w = (v @ Quaternion((1, 0, 0), radians(-1.6))) if path == 'rotation_quaternion' else v.copy()
        if path == 'rotation_euler': w.x -= radians(1.6)
        for f in range(0, fr(s.len) + 72, 36): setattr(b, path, w if f // 36 % 2 else v); b.keyframe_insert(path, frame=f)
        setattr(b, path, v)
    def _blink(s, r, seed):
        b = r.pose.bones['face']
        for side in 'LR':
            p = 'Blink ' + side; v = b[p]
            if v > .6: continue
            b.keyframe_insert(f'["{p}"]', frame=0); t = .8 + seed % 23 / 10
            while t < s.len - .3:
                for d, x in ((0, v), (.10, 1.), (.24, v)): b[p] = x; b.keyframe_insert(f'["{p}"]', frame=fr(t + d))
                t += 2.4 + (seed * 7 + int(t * 10)) % 21 / 10
            b[p] = v
    def save(s):
        s.sc.frame_start, s.sc.frame_end = 1, round(s.len * FPS); s.sc.frame_set(0); bpy.ops.wm.save_mainfile(); old = Path(bpy.data.filepath + '1'); old.exists() and old.unlink()
if __name__ == '__main__':
    sys.modules['moves'] = sys.modules['__main__']; sys.path[:0] = [str(HERE), str(BOARD)]; import shots
    for n in sys.argv[sys.argv.index('--') + 1:]: s = Shot(n); r = shots.SHOTS[n](s); s.save(); print('CHECK', n, f'{s.len} s', r or '')
