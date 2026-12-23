"""Tools for spell effects: particles, flashes of light, streaks, lightning, rings. spells.py uses them. Metres and seconds.

Every scene made with these is an ordinary Blender file. Things you can change by hand there:
  Particles - select "... sparks" and open the Particles tab.   Lights - the lamps called "Flash ...".   Camera - "Look here", "Sharp here".
"""
import bpy, bmesh, random, sys
from math import sin, cos, pi, radians
from pathlib import Path
from mathutils import Vector, Matrix, Quaternion
HERE = Path(__file__).resolve().parent; ROOT = HERE.parents[2]; FPS = 24
sys.path.insert(0, str(ROOT / 'episodes/pilot/storyboard')); import stage
from stage import Child, forest, shape
V = Vector
def rgb(h): return tuple(((v / 255 + .055) / 1.055) ** 2.4 if v > 10 else v / 255 / 12.92 for v in bytes.fromhex(h))
def fr(t): return 1 + t * FPS
def curves(o):
    a = o.animation_data; return a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves if a and a.action and a.action.layers else ()
def key(o, path, steps, ease='LINEAR', i=-1):        # steps: (time, value), (time, value) ...
    for t, v in steps:
        if path.startswith('["'): o[path[2:-2]] = v
        elif i >= 0: getattr(o, path)[i] = v
        else: setattr(o, path, v)
        o.keyframe_insert(path, index=i, frame=fr(t))
    for c in curves(o):
        if c.data_path == path:
            for k in c.keyframe_points: k.interpolation = ease; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
    return o
class Fx:
    def __init__(s, file, seconds, dusk=.6):
        s.sc = stage.new_scene(f'../../../assets/effects/spells/{file}'); s.sc.name = file; s.len = seconds; s.sc.frame_start, s.sc.frame_end = 1, round(seconds * FPS); s.sc.render.fps = FPS; s.dice = random.Random(5); s.n = 0
        s.home = bpy.data.collections.new('Spell'); s.sc.collection.children.link(s.home); s.models = bpy.data.collections.new('Particle shapes'); s.sc.collection.children.link(s.models); s.mats = {}; s.parts = {}; s.burn = []
        t = bpy.data.node_groups.new('Glow of magic', 'CompositorNodeTree'); t.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor'); a, g, o = t.nodes.new('CompositorNodeRLayers'), t.nodes.new('CompositorNodeGlare'), t.nodes.new('NodeGroupOutput')
        for k, v in (('Type', 'Bloom'), ('Threshold', 1.02), ('Strength', .60), ('Size', .72), ('Maximum', 24.)): g.inputs[k].default_value = v
        t.links.new(a.outputs[0], g.inputs[0]); t.links.new(g.outputs[0], o.inputs[0]); s.sc.compositing_node_group = t; s.sc.render.use_compositing = True; s.sc.render.compositor_device = 'GPU'
    def add(s, name, data, at=(0, 0, 0), home=None): o = bpy.data.objects.new(name, data); (home or s.home).objects.link(o); o.location = at; o.visible_shadow = False; return o
    def mesh(s, name, bm, mat): me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); mat and me.materials.append(mat); return me
    # ---- materials
    def paint(s, hues, power=1.6):                   # every particle takes one of these colours
        hues = (hues,) if isinstance(hues, str) else tuple(hues); k = (hues, power)
        if k not in s.mats:
            m = s.mats[k] = bpy.data.materials.new('Magic ' + ' '.join(hues)); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; e, o, r, i = N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'), N('ShaderNodeValToRGB'), N('ShaderNodeObjectInfo')
            c = r.color_ramp; c.interpolation = 'CONSTANT'; c.elements[0].color = (*rgb(hues[0]), 1); c.elements.remove(c.elements[1]) if len(c.elements) > 1 else None
            for n, h in enumerate(hues[1:], 1): c.elements.new(n / len(hues)).color = (*rgb(h), 1)
            e.inputs[1].default_value = power; L(i.outputs['Random'], r.inputs[0]); L(r.outputs[0], e.inputs[0]); L(e.outputs[0], o.inputs[0])
        return s.mats[k]
    def soft(s, kind):                               # see-through light; colour and strength come from the object (Object tab, Viewport Display, Color)
        if kind not in s.mats:
            m = s.mats[kind] = bpy.data.materials.new('Magic ' + kind); m.use_nodes = True; m.surface_render_method = 'BLENDED'; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; e, o, i, a, b = N('ShaderNodeEmission'), N('ShaderNodeOutputMaterial'), N('ShaderNodeObjectInfo'), N('ShaderNodeBsdfTransparent'), N('ShaderNodeMixShader' if kind == 'colour' else 'ShaderNodeAddShader')
            L(i.outputs['Color'], e.inputs[0]); L(b.outputs[0], o.inputs[0])
            if kind in ('glow', 'flash'):                       # strongest in the middle, nothing at the edge; adds light
                c, l, q, p, w = N('ShaderNodeTexCoord'), N('ShaderNodeVectorMath'), N('ShaderNodeMath'), N('ShaderNodeMath'), N('ShaderNodeMath'); l.operation = 'LENGTH'; L(c.outputs['Object'], l.inputs[0]); q.operation = 'SUBTRACT'; q.use_clamp = True; q.inputs[0].default_value = 1; L(l.outputs['Value'], q.inputs[1]); p.operation = 'POWER'; p.inputs[1].default_value = 2.2; L(q.outputs[0], p.inputs[0])
                w.operation = 'MULTIPLY'; L(p.outputs[0], w.inputs[0]); L(i.outputs['Alpha'], w.inputs[1]); L(w.outputs[0], e.inputs[1]); L(e.outputs[0], b.inputs[0]); L(a.outputs[0], b.inputs[1])
                if kind == 'flash':                  # like a real flash on film: far too bright in the middle, then it falls off fast; a little uneven, as in thin mist
                    def m(op, x, y): q = N('ShaderNodeMath'); q.operation = op; [L(v, q.inputs[k]) if hasattr(v, 'links') else setattr(q.inputs[k], 'default_value', v) for k, v in enumerate((x, y))]; return q.outputs[0]
                    n = N('ShaderNodeTexNoise'); n.noise_dimensions = '4D'; n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 3; L(c.outputs['Object'], n.inputs['Vector']); L(m('MULTIPLY', i.outputs['Random'], 40), n.inputs['W']); far = m('MULTIPLY', l.outputs['Value'], m('ADD', .72, m('MULTIPLY', n.outputs[0], .56)))
                    L(m('MULTIPLY', m('MULTIPLY', 6, m('POWER', m('ADD', 1, m('POWER', m('DIVIDE', far, .065), 2)), -1.1)), m('MINIMUM', m('MULTIPLY', q.outputs[0], 2.5), 1)), w.inputs[0])
            else: e.inputs[1].default_value = 1.25; L(i.outputs['Alpha'], b.inputs[0]); L(a.outputs[0], b.inputs[1]); L(e.outputs[0], b.inputs[2])
        return s.mats[kind]
    # ---- shapes for particles
    def part(s, kind, hues, power=1.6):
        k = (kind, hues if isinstance(hues, str) else tuple(hues), power)
        if k in s.parts: return s.parts[k]
        bm = bmesh.new()
        def flat(pts): f = bm.faces.new([bm.verts.new((*p, 0)) for p in pts]); return f
        if kind == 'dot': bmesh.ops.create_icosphere(bm, subdivisions=2, radius=.7)
        elif kind == 'shard': bmesh.ops.create_cone(bm, segments=3, radius1=.32, radius2=0, depth=2.6); bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(pi / 2, 3, 'Y'))
        elif kind == 'streak': bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bmesh.ops.scale(bm, vec=(2.6, .22, .22), verts=bm.verts)
        elif kind == 'moon': n = 12; flat([(sin(pi * i / n), cos(pi * i / n)) for i in range(n + 1)] + [(.62 * sin(pi * i / n) - .0, cos(pi * i / n) * .98) for i in range(n - 1, 0, -1)])
        elif kind == 'feather':
            n = 10; w = lambda u: .30 * sin(pi * u ** .75) + .01; c = [V((2 * u - 1, 0, .35 * (2 * u - 1) ** 2)) for u in (i / n for i in range(n + 1))]; a = [[bm.verts.new(p + V((0, k * w(i / n), 0))) for i, p in enumerate(c)] for k in (-1, 0, 1)]
            for x, y in zip(a, a[1:]): [bm.faces.new((x[i], x[i + 1], y[i + 1], y[i])) for i in range(n)]
        elif kind == 'tooth':
            bmesh.ops.create_cube(bm, size=1); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
            for v in bm.verts: z = v.co.z; v.co = V((v.co.x * (.95 if z < 0 else .75), v.co.y * .6, z * 1.5)); (z > .4 and abs(v.co.x) < .2) and setattr(v.co, 'z', .5)
        elif kind == 'flame': bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1); [setattr(v, 'co', V((v.co.x * (.55 if v.co.z < 0 else .55 * (1 - v.co.z ** 1.5)), v.co.y * (.55 if v.co.z < 0 else .55 * (1 - v.co.z ** 1.5)), v.co.z * (1.7 if v.co.z > 0 else .6)))) for v in bm.verts]; bmesh.ops.rotate(bm, verts=bm.verts, matrix=Matrix.Rotation(pi / 2, 3, 'Y'))
        elif kind == 'tile': flat([(cos(pi / 3 * i), sin(pi / 3 * i)) for i in range(6)])
        o = s.parts[k] = s.add(f'{kind} {len(s.parts) + 1}', s.mesh(kind, bm, s.paint(hues, power)), (len(s.parts) * 3, 0, -40), s.models); return o
    # ---- particles
    def sparks(s, at, kind, hues, count, t0, t1=None, life=.7, size=.02, speed=1., way=None, spread=.4, gravity=.0, drag=.0, wild=0., radius=.02, vary=.6, power=1.6, spin=0., grow=False, along=False, path=None, pull=0., form=None):
        """count pieces leave 'at' between t0 and t1. speed: metres a second, outwards, or in direction 'way'. path: the source moves, (time, place)... wild: how much they wander."""
        s.n += 1; name = f'{kind.capitalize()} sparks {s.n}'; bm = bmesh.new()
        if form: form(bm)
        else: bmesh.ops.create_icosphere(bm, subdivisions=3, radius=radius)
        o = s.add(name, s.mesh(name, bm, None), at); path and key(o, 'location', [(t, V(p)) for t, p in path]); m = o.modifiers.new(name, 'PARTICLE_SYSTEM'); y = m.particle_system; y.seed = s.n * 7; q = y.settings; q.name = name; o.show_instancer_for_render = False; o.show_instancer_for_viewport = False
        q.count = count; q.frame_start = fr(t0); q.frame_end = fr(t1 if t1 is not None else t0 + .05); q.lifetime = life * FPS; q.lifetime_random = .55; q.emit_from = 'VERT' if form else 'FACE'; q.use_emit_random = True
        q.normal_factor = 0 if way else speed; q.factor_random = speed * spread
        if way: q.object_align_factor = V(way).normalized() * speed
        q.object_factor = pull; q.effector_weights.gravity = gravity; q.drag_factor = drag; q.brownian_factor = wild; q.render_type = 'OBJECT'; q.instance_object = s.part(kind, hues, power); q.particle_size = size; q.size_random = vary; q.use_scale_instance = False
        q.use_rotations = True; q.rotation_mode = 'VEL' if along else 'GLOB_X'; q.rotation_factor_random = 0 if along else 1; q.phase_factor_random = 2; q.use_dynamic_rotation = False
        if spin: q.angular_velocity_mode = 'RAND'; q.angular_velocity_factor = spin
        x = bpy.data.textures.new(name + ' size', 'BLEND'); x.use_color_ramp = True; c = x.color_ramp; c.elements[0].color = (.05,) * 3 + (1,) if grow else (1, 1, 1, 1); c.elements[1].color = (0, 0, 0, 1); z = c.elements.new(.30 if grow else .45); z.color = (1, 1, 1, 1) if grow else (.85, .85, .85, 1)
        l = q.texture_slots.add(); l.texture = x; l.texture_coords = 'STRAND'; l.use_map_time = False; l.use_map_size = True; l.size_factor = 1; l.blend_type = 'MULTIPLY'; return o
    def field(s, kind, at, power, t0=0, t1=None, size=1., reach=0.):       # a force: TURBULENCE, VORTEX, FORCE (minus pulls), WIND
        bpy.ops.object.effector_add(type=kind, location=at); o = bpy.context.object; o.name = kind.capitalize(); f = o.field; f.size = size
        if reach: f.use_max_distance = True; f.distance_max = reach
        for t, v in ((0, 0), (t0, power), (t1 or s.len, 0)) if t0 or t1 else ((0, power),): f.strength = v; o.keyframe_insert('field.strength', frame=fr(t))
        for c in curves(o):
            for k in c.keyframe_points: k.interpolation = 'CONSTANT'
        return o
    # ---- light
    FADE = ((.10, .52), (.20, .66), (.32, .30), (.44, .36), (.60, .13), (.78, .07), (1, 0))       # a flash dies fast and unevenly: (part of the time, strength)
    def life(s, t, rise, hold, fade, start=0):       # (time, strength) of a light
        r = [(0, 0)] if t - rise > .001 else []; r += [(max(0, t - rise), 0), (t, 1)]; k = .084
        while k < hold: r.append((t + k, s.dice.uniform(.78, 1.08))); k += .084        # a light that stays trembles a little
        return r + [(t + hold + fade * a, b) for a, b in s.FADE]
    def flash(s, t, at, hue, watts=60, rise=.04, fade=.35, path=None, hold=0):       # a real lamp: it lights people, ground and trees
        if watts > 8: off = V((0, -.20, .10)); at = V(at) + off; path = path and [(a, V(b) + off) for a, b in path]       # a little beside the wand, or the hand would throw its shadow over the caster
        s.n += 1; d = bpy.data.lights.new(f'Flash {s.n}', 'POINT'); d.color = rgb(hue); d.shadow_soft_size = .06; o = s.add(d.name, d, at); path and key(o, 'location', [(a, V(b)) for a, b in path])
        key(d, 'energy', [(a, b * watts) for a, b in s.life(t, rise, hold, fade)]); watts >= 70 and s.burn.append((t, min(.9, watts / 170))); return o
    def glow(s, t, at, hue, size=.4, rise=.04, fade=.3, power=2., path=None, hold=0, grow=1.25):       # the light you see in the air. power 1.3 and more: a white-hot middle; less: only a soft shine
        s.n += 1; bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=40, radius=1); hot = power >= 1.3; size *= 1.35 if hot else 1
        o = s.add(f'Glow {s.n}', s.mesh('Glow', bm, s.soft('flash' if hot else 'glow')), at); c = o.constraints.new('COPY_ROTATION'); c.target = s.cam; path and key(o, 'location', [(a, V(b)) for a, b in path])
        h = rgb(hue); m = max(h); h = tuple(.03 + .97 * v / m for v in h); key(o, 'color', [(a, (*h, b * power)) for a, b in s.life(t, rise, hold, fade)]); key(o, 'scale', [(max(0, t - rise), V((size * .5,) * 3)), (t, V((size,) * 3)), (t + hold, V((size,) * 3)), (t + hold + fade, V((size * grow,) * 3))]); return o
    def ring(s, t, at, way, hue, r0, r1, time=.4, wide=.03, alpha=.9, ease='SINE', fade=None):       # a circle that opens (or closes) around the direction 'way'
        s.n += 1; bm = bmesh.new(); n = 64; a = [[bm.verts.new((k * cos(2 * pi * i / n), k * sin(2 * pi * i / n), 0)) for i in range(n)] for k in (1 - wide / max(r0, r1), 1)]
        for i in range(n): j = (i + 1) % n; bm.faces.new((a[0][i], a[0][j], a[1][j], a[1][i]))
        o = s.add(f'Ring {s.n}', s.mesh('Ring', bm, s.soft('colour')), at); o.rotation_euler = V(way).to_track_quat('Z', 'Y').to_euler(); h = rgb(hue); key(o, 'scale', [(0, V((0, 0, 0))), (t - .001, V((0, 0, 0))), (t, V((r0,) * 3)), (t + time, V((r1,) * 3))], ease); f = fade or time; key(o, 'color', [(0, (*h, 0)), (t, (*h, alpha)), (t + time, (*h, alpha * (.0 if f == time else 1))), (t + time + (0 if f == time else f), (*h, 0))]); return o
    def streak(s, pts, t0, t1, hue, width=.012, tail=.5, power=1.8, end=None, name='Streak'):       # a line of light that runs along the points; tail: how much of the line you see at once
        s.n += 1; c = bpy.data.curves.new(f'{name} {s.n}', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = width; c.bevel_resolution = 1; c.resolution_u = 4; p = c.splines.new('NURBS'); p.points.add(len(pts) - 1); p.use_endpoint_u = True; p.order_u = 3
        for q, v in zip(p.points, pts): q.co = (*v, 1)
        if 'taper' not in s.mats:
            q = bpy.data.curves.new('Thin ends', 'CURVE'); q.dimensions = '2D'; z = q.splines.new('POLY'); z.points.add(12); [setattr(z.points[i], 'co', (i / 12, sin(pi * (i / 12) ** 1.8) ** .8 + .001, 0, 1)) for i in range(13)]; s.mats['taper'] = s.add('Thin ends', q, (0, 0, -40), s.models)
        c.taper_object = s.mats['taper']; c.use_map_taper = True; c.materials.append(s.paint(hue, power)); o = s.add(c.name, c); run = (t1 - t0); end = end or t1 + run * tail
        key(c, 'bevel_factor_end', [(0, 0), (t0, 0), (t1, 1)]); key(c, 'bevel_factor_start', [(0, 0), (t0 + run * tail, 0), (end, 1)]); key(o, 'scale', [(0, V((0, 0, 0))), (max(.001, t0), V((1, 1, 1))), (end, V((0, 0, 0)))], 'CONSTANT'); return o
    def lightning(s, a, b, t0, t1, hue, width=.012, rough=.10, every=.05, forks=2, power=2.2, core=None):       # broken lines that jump to a new shape again and again
        a, b = V(a), V(b); t = t0; r = s.dice; made = []
        while t < t1 - .001:
            bm = bmesh.new(); d = b - a; side = d.orthogonal().normalized(); up = d.normalized().cross(side)
            def line(p, q, w, rough, n=11):
                pts = [p.lerp(q, i / n) + (side * r.uniform(-1, 1) + up * r.uniform(-1, 1)) * rough * (0 if i in (0, n) else 1) for i in range(n + 1)]; rows = []
                for i, v in enumerate(pts):
                    e = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized(); x = e.orthogonal().normalized(); y = e.cross(x); k = w * (1 - .75 * i / n); rows.append([bm.verts.new(v + (x * cos(2 * pi * j / 4) + y * sin(2 * pi * j / 4)) * k) for j in range(4)])
                for x, y in zip(rows, rows[1:]): [bm.faces.new((x[j], x[(j + 1) % 4], y[(j + 1) % 4], y[j])) for j in range(4)]
                return pts
            pts = line(a, b, width, rough)
            for _ in range(forks): p = r.choice(pts[2:-2]); line(p, p + d * r.uniform(.12, .28) + (side * r.uniform(-1, 1) + up * r.uniform(-1, 1)) * d.length * .16, width * .55, rough * .5, 6)
            s.n += 1; o = s.add(f'Lightning {s.n}', s.mesh('Lightning', bm, s.paint(hue, power))); key(o, 'scale', [(0, V((0, 0, 0))), (max(.001, t), V((1, 1, 1))), (t + every, V((0, 0, 0)))], 'CONSTANT'); made.append(o); t += every
        return made
    def rune(s, k, size, hue):                       # one of eight little signs
        S = [((0, 0), (0, 2), (1, 1), (0, 1)), ((0, 0), (1, 2), (2, 0)), ((0, 2), (0, 0), (2, 2), (2, 0)), ((0, 0), (2, 0), (1, 2), (0, 0)), ((1, 0), (1, 2), (0, 1), (1, 2), (2, 1)), ((0, 2), (2, 2), (0, 0), (2, 0)), ((0, 1), (1, 2), (2, 1), (1, 0), (0, 1)), ((0, 0), (1, 1), (0, 2), (1, 1), (2, 1))][k % 8]; bm = bmesh.new()
        for a, b in zip(S, S[1:]): a, b = (V((x - 1, y - 1, 0)) * .5 for x, y in (a, b)); d = (b - a).normalized() * .09; q = V((-d.y, d.x, 0)); bm.faces.new([bm.verts.new(p) for p in (a - d + q, a - d - q, b + d - q, b + d + q)])
        s.n += 1; o = s.add(f'Rune {k + 1}', s.mesh('Rune', bm, s.soft('colour'))); o.color = (*rgb(hue), 1); o.scale = (size,) * 3; c = o.constraints.new('COPY_ROTATION'); c.target = s.cam; return o
    def darken(s, *steps):                           # the world gets darker, magic does not
        key(s.sc, '["Magic dusk"]', [(t, float(v)) for t, v in steps]); n = next(n for n in s.sc.world.node_tree.nodes if n.type == 'MIX'); a = n.inputs[7].default_value[:3]
        for t, v in steps: n.inputs[7].default_value = (*[x * (1 - v + v * k) for x, k in zip(a, (.20, .25, .42))], 1); n.inputs[7].keyframe_insert('default_value', frame=fr(t))
    # ---- people
    BODY = ('hips', 'neck', 'head', 'look_at', 'upper_arm.L', 'forearm.L', 'hand.L')
    ARM = ('spine', 'chest', 'upper_arm.R', 'forearm.R', 'hand.R')
    def pose(s, c, t, bones, last={}):               # remember these controls as they are now
        for n in bones:
            b = c.P[n]; path = 'rotation_quaternion' if b.rotation_mode == 'QUATERNION' else 'rotation_euler'; v = getattr(b, path).copy(); k = (s.sc.name, c.name, n)
            if isinstance(v, Quaternion):
                if k in last and v.dot(last[k]) < 0: v = -v
                setattr(b, path, v); last[k] = v
            b.keyframe_insert(path, frame=fr(t)); n in ('hips', 'look_at') and b.keyframe_insert('location', frame=fr(t))
    def casts(s, c, at, t, bend=.25, ready=(-.22, -.75, -.60), back=(-.55, -.12, .80), lean=(4, -8, 12), first=0, wind=.42, again=False):
        """The arm swings back and forward; from t on the wand points exactly at 'at'."""
        f = getattr(c, 'fights', None)               # (how low, where the eyes go), set by fight() in spells.py
        def step(when, d, x, aim=False):
            w = 2 if aim else 1 if d == back else 0  # 0 on guard, 1 weight on the back foot, 2 weight thrown forward
            if f: k = f[0]; c.move('hips', V(((0, .02, -.15), (0, .12, -.21), (0, -.15, -.23))[w]) * k); c.turn('hips', x=(5, 1, 13)[w] * k, z=((20, 6, 30) if f[2] else (-20, -34, 2))[w] * k); c.arm('L', *(((.55, .15, -.45), (.05, -.75, .35)), ((.50, -.55, -.10), (.10, -.80, .35)), ((.60, .55, -.20), (.45, .35, .55)))[w])
            z = ((0, -16, 10) if f[2] else (-4, -16, 0))[w] * f[0] if f else 0; c.turn('spine', x=x * .6, z=z * .5); c.turn('chest', x=x * .4, z=z * .5); f and c.look(f[1], .8); c.aim(at, bend=bend) if aim else c.aim(d=d, bend=bend + .1); s.pose(c, when, s.ARM + (s.BODY if f else ()))
        if not again: step(first, ready, lean[0])
        step(t - wind - .12, ready, lean[0]); step(t - .14, back, lean[1]); step(t, None, lean[2], True); return c.tip()
    def tips(s, c, t0, t1, step=1 / 24):             # where the point of the wand is: (time, place), (time, place) ...
        r = []; t = t0
        while t < t1 + .001: s.sc.frame_set(int(fr(t)), subframe=fr(t) % 1); r.append((t, V(c.tip()))); t += step
        return r
    def gather(s, c, T, hues, light, kind='dot', wind=.46, size=.013, count=70, trail=.0035):    # magic comes together at the wand while the arm swings
        p = s.tips(c, T - wind, T); s.sparks(p[0][1], kind, hues, count, T - wind, T - .03, .34, size, .18, spread=.9, wild=1.0, path=p, pull=.12, radius=.02); s.streak([q for _, q in p], T - wind, T, hues[-1], trail, .45, 1.6)
        s.glow(T, p[-1][1], light, .17, wind, .12, 1.7, path=p); s.flash(T - .02, p[-1][1], light, 9, wind * .8, .1, path=p); return p[-1][1]
    def follow(s, c, steps, bend=.25):               # the wand keeps pointing at something that moves: (time, place)
        for t, at in steps: c.aim(at, bend=bend); s.pose(c, t, s.ARM)
    def move(s, c, *steps, ease='SINE'):             # (time, x, y, z): the whole child
        key(c.rig, 'location', [(t, V(p)) for t, *p in steps], ease)
    def hold(s, c, e):                               # fasten something to the right hand, where it is now
        bpy.context.view_layer.update(); b = c.P['hand.R']; e.parent = c.rig; e.parent_type = 'BONE'; e.parent_bone = 'hand.R'; e.matrix_parent_inverse = (c.rig.matrix_world @ b.matrix @ Matrix.Translation((0, b.bone.length, 0))).inverted(); return e
    def shown(s, o, t0=None, t1=None):               # there from t0 until t1
        for q in [o, *o.children_recursive]:
            for p in ('hide_render', 'hide_viewport'): key(q, p, [(0, t0 is not None)] + ([(t0, False)] if t0 is not None else []) + ([(t1, True)] if t1 is not None else []), 'CONSTANT')
    def tiles(s, spots, size, t=None, gone=None, middle=(0, 0, 0), speed=4., alpha=.34):     # a wall of six-sided glass pieces in all colours. t: it spreads from the middle; gone: it falls apart from the middle
        import colorsys
        m = bpy.data.meshes.get('Glass piece')
        if not m: bm = bmesh.new(); bm.faces.new([bm.verts.new((.95 * cos(pi / 3 * i), .95 * sin(pi / 3 * i), 0)) for i in range(6)]); m = s.mesh('Glass piece', bm, s.soft('colour'))
        r = random.Random(9); none = V((0, 0, 0)); full = V((size,) * 3); made = []
        for p, way in spots:
            p = V(p); o = s.add('Glass piece', m, p); o.rotation_euler = V(way).to_track_quat('Z', 'Y').to_euler(); far = (p - V(middle)).length; h = colorsys.hsv_to_rgb((.55 * far + .35 * p.z + r.uniform(-.05, .05)) % 1, .42, 1); hot = (*(.6 + .4 * x for x in h), .95); calm = (*h, alpha * r.uniform(.6, 1.35)); made.append(o); o.color = calm; o.scale = full
            if t is not None: a = t + far / speed; key(o, 'scale', [(0, none), (a, none), (a + .10, full * 1.15), (a + .18, full)]); key(o, 'color', [(a, hot), (a + .12, hot), (a + .45, calm)])
            if gone is not None: a = gone + far / speed + r.uniform(0, .1); key(o, 'color', [(0, calm), (a, calm), (a + .06, (1, 1, 1, .95)), (a + .45, (1, 1, 1, 0))]); key(o, 'scale', [(0, full), (a + .06, full), (a + .45, full * .15)]); key(o, 'location', [(0, p), (a + .06, p), (a + .5, p + V((r.uniform(-.1, .1), r.uniform(-.1, .1), r.uniform(.1, .35))))])
        return made
    def faces(s, c, *steps):                         # (time, face name)
        for t, f in steps:
            c.face(f); b = c.P['face']; [b.keyframe_insert(f'["{n}"]', frame=fr(t)) for n in b.keys() if isinstance(b[n], float)]
    def drop(s, c, t, time=.75, side=0):             # falls onto the back
        r = c.rig; key(r, 'rotation_euler', [(t, r.rotation_euler.x), (t + time, radians(-88))], 'QUAD', 0); key(r, 'location', [(t, r.location.z), (t + time, .12)], 'QUAD', 2)
    def camera(s, *steps, light=0, ease='BEZIER', whole=0):   # (time, at, look, lens, f-stop, sharp). whole: in the first steps, go back far enough to show the whole child
        steps = [(q[0], (q[1][0], -2.75, .86), (q[2][0], 0, .80), 31, q[4], q[5]) if n < whole else q for n, q in enumerate(steps)]
        t, at, look, lens, f, sharp = steps[0]; s.cam = stage.camera(at, look, lens, light=light); s.cam.name = 'Camera'; d = s.cam.data; d.clip_start = .008; d.dof.use_dof = True; e = {}
        for n in ('Look here', 'Sharp here'): e[n] = s.add(n, None, home=s.sc.collection); e[n].empty_display_size = .1
        c = s.cam.constraints.new('TRACK_TO'); c.target = e['Look here']; c.track_axis = 'TRACK_NEGATIVE_Z'; c.up_axis = 'UP_Y'; d.dof.focus_object = e['Sharp here']; w = [(q[0], *map(lambda v: v, q[1:])) for q in steps]
        key(s.cam, 'location', [(q[0], V(q[1])) for q in w], ease); key(e['Look here'], 'location', [(q[0], V(q[2])) for q in w], ease); key(d, 'lens', [(q[0], q[3]) for q in w], ease); key(e['Sharp here'], 'location', [(q[0], V(q[5])) for q in w], ease)
        for q in w: d.dof.aperture_fstop = q[4]; d.keyframe_insert('dof.aperture_fstop', frame=fr(q[0]))
    def save(s):
        if s.burn:                                   # a big flash is too much for the camera: the whole picture is too bright for a moment
            done = [(0, 0.)]
            for t, k in sorted(s.burn): t > done[-1][0] + .06 and done.append((t - .05, 0.)); done += [(t, k), (t + .05, k * .45), (t + .13, k * .15), (t + .30, 0.)] if t > done[-1][0] else []
            for t, k in done: s.sc.view_settings.exposure = k; s.sc.keyframe_insert('view_settings.exposure', frame=fr(t))
        bpy.context.view_layer.update(); s.sc.frame_set(1); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_mainfile(); print('CHECK saved', s.sc.name, s.n, 'effects', len(bpy.data.particles), 'particle systems')
