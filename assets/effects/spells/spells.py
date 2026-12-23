"""Builds the spells of the pilot, each one being cast in its own scene file.

  blender --background --python spells.py -- Stupefy Somnium

Warning: this replaces "Stupefy.blend" and so on. If you changed one by hand, only render it again (see README.md).
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); from magic import *
SPELLS = {}
def spell(f): SPELLS[f.__name__[1:]] = f; return f
def duel(fx, a, b, seed=51, gap=1.25, fa=70, fb=-70):       # two people, a left, b right
    forest(seed, [(0, 0, 3.4), (0, -4, 3.4), (0, 4, 2.6)], near=[('Tree C', -3.3, 2.9), ('Tree A', 3.4, 3.2)]); return Child(a, -gap, 0, fa), Child(b, gap, 0, fb)

@spell
def _Stupefy():                                      # the Stunning Spell: a red bolt, straight and very fast, like lightning
    fx = Fx('Stupefy', 3.0); h, d = duel(fx, 'Hermione', 'Draco'); T = 1.0; shot(fx, -1, T, T + .16, after=.62, end=3.3)
    ready(h, (1, 0, 1.2)); waits(d, (-1, 0, 1.2)); at = V(d.world('chest', (0, 0, .02))) + V((-.13, 0, 0))
    fx.casts(h, at, T); a = fx.gather(h, T, ('FF2A1F', 'FF5A3C', 'FFC2A8'), 'FF3A28'); fx.faces(h, (0, 'determined'), (T - .25, 'determined'), (T - .05, 'shouting'), (2.3, 'determined')); fx.faces(d, (0, 'determined'), (T + .10, 'surprised'), (T + .24, 'pain'), (T + .6, 'asleep')); hit = T + .16; fx.darken((0, .35), (T - .3, .75), (T + .7, .75), (1.6 + T, .35))
    R = ('FF2A1F', 'FF5A3C', 'FFC2A8')
    fx.glow(T, a, 'FFD0C0', .55, .02, .22, 3); fx.flash(T, a, 'FF2A1F', 45, .06, .3)
    fx.lightning(a, at, T, hit + .16, ('FF3626', 'FFE4DA'), .013, .075, .042, 3); fx.streak([a, a.lerp(at, .5), at], T, hit, 'FFF0EA', .020, .5, 3)
    fx.sparks(a, 'shard', R, 130, T, hit, .45, .013, .7, spread=.9, drag=.1, wild=2.0, path=[(T, a), (hit, at)], along=True)      # left along the way
    fx.glow(hit, at, 'FF4030', .75, .03, .40, 2.6); fx.glow(hit, at, 'FFF0E8', .95, .03, .22, 3); fx.flash(hit, at + V((-.22, -.30, .1)), 'FF2A1F', 95, .03, .5); fx.ring(hit, at, a - at, 'FF6A50', .05, .62, .32, .05)
    fx.sparks(at, 'shard', R, 170, hit, hit + .06, .65, .018, 2.3, spread=.7, gravity=.35, drag=.12, along=True); fx.lightning(at + V((-.05, -.18, .30)), at + V((.08, -.2, -.5)), hit + .1, hit + .55, 'FF6A50', .006, .10, .06, 2)
    fx.drop(d, hit + .10); fx.save()
def shot(fx, x, T, hit, z=1.1, near=1.55, end=3.0, after=None, light=6):      # starts close beside the caster (x: -1 left, 1 right), flies along with the spell and stops wide on the other one
    q = after or -x * .30; e = fx.len
    fx.camera((0, (x * .50, -near, z + .12), (x * .72, 0, z + .04), 34, 1.2, (x * 1.15, -.1, z + .1)), (T - .10, (x * .66, -near - .15, z + .05), (x * .55, 0, z + .02), 34, 1.2, (x * .95, -.1, z + .1)), (hit + .05, (q * .8, -3.0, z - .08), (q * .5, 0, z - .05), 31, 2.5, (-x * .9, 0, z)), (e, (q * 1.4, -end, z - .10), (q, 0, z - .10), 31, 2.5, (-x * 1.1, 0, z)), light=light, whole=2)
def fight(c, at, k=1.):                              # attack stance: feet wide, knees bent, body open to the camera; k: how strong. The front foot is the one that hides less
    right = c.rig.location.x > 0; a, b, s = ('R', 'L', -1) if right else ('L', 'R', 1); c.foot(a, .05, -.30 * k, yaw=4); c.foot(b, .10, .32 * k, 0, 14 * k, 48 * k); c.move('knee.' + a, (.03 * s, -.12, 0)); c.move('knee.' + b, (-.14 * s, -.04, 0))
    at = V(at) + V((0, -.45, 0)); c.fights = (k, at, right); return c      # the eyes go a little to the camera side of the enemy, so that the face shows
def ready(c, at, k=1.): fight(c, at, k); c.look(c.fights[1], .8)
def waits(c, at, face='determined'): fight(c, at, .75); c.move('hips', (0, .05, -.15)); c.turn('hips', x=4, z=14 if c.fights[2] else -16); c.arm('R', (-.35, -.35, -.75), (-.05, -.95, .10)); c.arm('L', (.55, .05, -.55), (.15, -.70, .45)); c.face(face); c.look(c.fights[1], .8)
def spiral(a, b, r0, r1, turns, start=0, n=40):      # points that wind around the line from a to b
    a, b = V(a), V(b); d = b - a; x = d.orthogonal().normalized(); y = d.normalized().cross(x); return [a + d * u + (x * cos(start + 2 * pi * turns * u) + y * sin(start + 2 * pi * turns * u)) * (r0 + (r1 - r0) * u) * min(1, 6 * u) for u in (i / n for i in range(n + 1))]
def run(pts, t0, t1): return [(t0 + (t1 - t0) * i / (len(pts) - 1), p) for i, p in enumerate(pts)]
def wall(x, y0, y1, top, size):                      # places for the glass pieces of a flat wall that faces x
    r = []; i = 0; y = y0
    while y < y1:
        z = size * (.9 + .866 * (i % 2)); 
        while z < top: r.append((V((x, y, z)), (1, 0, 0))); z += 1.732 * size
        y += 1.5 * size; i += 1
    return r
def ball(mid, r, count, front=None):                 # places for the glass pieces of a sphere
    m = V(mid); o = []
    for i in range(count): z = 1 - 2 * (i + .5) / count; a = i * 2.39996; d = V(((1 - z * z) ** .5 * cos(a), (1 - z * z) ** .5 * sin(a), z)); (m + d * r).z > .05 and o.append((m + d * r, d))
    return o

@spell
def _Somnium():                                      # the Sleep Hex: soft and slow, dust and little moons that sink on the eyes
    fx = Fx('Somnium', 4.2); n, h = duel(fx, 'Neville', 'Hannah', 52); T, hit = 1.0, 1.85; B = ('6F63F2', '9A8BFF', 'E4DEFF'); shot(fx, 1, T, hit, after=-.62, end=3.3)
    ready(h, (-1, 0, 1.2)); h.face('determined'); waits(n, (1, 0, 1.2)); at = V(n.world('head', (0, .12, 0))) + V((.16, 0, 0)); fx.casts(h, at, T); a = fx.gather(h, T, B, '8375FF', 'moon', size=.022); fx.darken((0, .4), (T - .3, .8), (3.2, .8), (4.2, .5))
    fx.faces(h, (0, 'determined'), (T - .1, 'shouting'), (T + .6, 'determined')); fx.faces(n, (0, 'determined'), (hit - .3, 'surprised'), (hit + .1, 'surprised'), (hit + .55, 'tired'), (hit + 1.0, 'asleep'))
    fx.field('TURBULENCE', a.lerp(at, .5), .9, size=.35); p = run(spiral(a, at, .03, .02, 1.5), T, hit)
    fx.flash(T, a, '8375FF', 30, .05, .4); fx.glow(T, a, 'B8ADFF', .40, .05, .5, 1.6); fx.glow(T + .1, a, 'A79BFF', .26, .1, .35, 2.2, path=p, hold=hit - T - .1); fx.flash(T + .1, a, '7A6CFF', 26, .1, .5, path=p, hold=hit - T - .1)
    for k in range(3): fx.streak(spiral(a, at, .13, .05, 2.2, k * 2.1), T + .03 * k, hit + .05, B[k], .008, .45, 1.7)
    fx.sparks(a, 'dot', B, 520, T, hit, 1.2, .014, .16, spread=1, wild=.5, path=p, radius=.05, pull=.05); fx.sparks(a, 'moon', B, 70, T, hit, 1.3, .048, .20, spread=1, wild=.4, path=p, radius=.06, spin=1.5, pull=.05); fx.sparks(a, 'dot', B, 50, T, hit, 1.1, .015, .2, spread=1, path=p, radius=.05)
    top = V(n.world('head', (0, .30, 0))); fx.glow(hit + .1, at, 'A79BFF', .60, .15, 1.0, 1.5); fx.flash(hit + .1, at + V((.3, -.35, .1)), '7A6CFF', 40, .15, 1.0); fx.ring(hit, at, (0, -1, .1), 'B8ADFF', .08, .45, .7, .10, .6)
    fx.sparks(top + V((.05, 0, .10)), 'dot', B, 340, hit, hit + .8, 1.2, .015, .12, spread=1, gravity=.06, wild=.3, radius=.26); fx.sparks(top + V((.05, 0, .12)), 'moon', B, 34, hit, hit + .7, 1.3, .056, .10, spread=1, gravity=.05, radius=.28, spin=1.2)
    n.turn('spine', x=0); fx.drop(n, hit + .75, 1.0); fx.save()

def helix_drill(fx, hue, core):                      # a turning drill of light, point forward along its Z
    e = fx.add('Drill', None)
    for k, (h, w) in enumerate(((hue, 1), (core, .55), (hue, .8))):
        bm = bmesh.new(); rows = []
        for i in range(61): u = i / 60; a = 2 * pi * (5.0 * u + k / 3); r = .12 * (1 - u) ** .85 + .003; q = .017 * w * (1 - .6 * u); rows.append([bm.verts.new((r * f * cos(a), r * f * sin(a), .46 * u - .30 + g)) for f, g in ((1, 0), (.80, q), (1.03, q * .9))])
        for x, y in zip(rows, rows[1:]): [bm.faces.new((x[j], x[(j + 1) % 3], y[(j + 1) % 3], y[j])) for j in range(3)]
        fx.add(f'Drill edge {k + 1}', fx.mesh('Drill edge', bm, fx.paint(h, 1.9))).parent = e
    return e
@spell
def _Breaking_Drill():                               # Goyle's Breaking Drill Hex: a drill of light that grinds against Tracey's sphere
    fx = Fx('Breaking_Drill', 3.8); t, g = duel(fx, 'Tracey', 'Goyle', 4); T, hit, out = 1.0, 1.32, 2.45; O = ('FF7A12', 'FFB02E', 'FFE9A8'); shot(fx, 1, T, hit, near=1.7)
    ready(g, (-1, 0, 1.2)); g.face('angry'); waits(t, (1, 0, 1.2)); t.aim((.1, 0, 1.15), bend=.3); mid = V((-1.25, 0, .95)); face = V((-.23, -.02, 1.12)); way = (face - V(g.world('chest'))).normalized(); fx.casts(g, face, T); a = fx.gather(g, T, O, 'FF8A1E', 'streak', size=.016); way = (face - a).normalized(); fx.darken((0, .35), (T - .3, .75), (3.0, .75), (3.8, .4))
    fx.faces(g, (0, 'angry'), (T - .1, 'shouting'), (hit + .1, 'effort'), (out - .1, 'effort'), (out + .15, 'surprised')); fx.faces(t, (0, 'determined'), (hit, 'scared'), (out - .2, 'effort'), (out + .3, 'smirk'))
    fx.tiles(ball(mid, 1.03, 170), .155, alpha=.13); fx.flash(T, a, 'FF8A1E', 45, .05, .3); fx.glow(T, a, 'FFD890', .5, .03, .22, 2.6)
    d = helix_drill(fx, 'FF8A1E', 'FFF0C0'); d.rotation_mode = 'QUATERNION'; d.rotation_quaternion = way.to_track_quat('Z', 'Y'); stop = face - way * .16; key(d, 'location', [(T, a), (hit, stop), (out, stop + way * .03)]); key(d, 'scale', [(0, V((0, 0, 0))), (T, V((.3,) * 3)), (T + .1, V((1.1,) * 3)), (out, V((1.1,) * 3)), (out + .04, V((0, 0, 0)))])
    for o in d.children: key(o, 'rotation_euler', [(0, 0), (4, 2 * pi * 26)], i=2)
    fx.sparks(a, 'streak', O, 150, T, hit, .4, .012, .8, spread=.9, path=[(T, a), (hit, stop)], along=True); fx.glow(hit, face, 'FFA640', .34, .05, .15, 1.8, hold=out - hit); side = V((.75, -.25, .45))
    for k, w in enumerate(((.8, -.5, .9), (.9, -.7, -.2), (.7, .3, .8))): fx.sparks(face, 'streak', O, 330, hit, out, .55, .016, 2.4, V(w), .55, gravity=.75, drag=.08, radius=.04, along=True, power=2)
    for i in range(12): fx.flash(hit + i * .092, face + V((.10, -.28, .05)), 'FF8A1E', 26 + 22 * (i % 2), .03, .10)
    for i in range(4): fx.ring(hit + i * .28, face, -way, 'FFD890', .05, .55, .30, .04, .8)
    fx.glow(out, face, 'FFE0A0', 1.0, .03, .35, 3); fx.flash(out, face + V((.15, -.35, .1)), 'FF9A30', 110, .03, .5); fx.sparks(face, 'shard', O, 240, out, out + .05, .8, .024, 2.2, spread=.8, gravity=.7, drag=.1, along=True); fx.save()

@spell
def _Prismatis():                                    # Tracey's Prismatic Wall: glass in all colours that spreads from the wand
    fx = Fx('Prismatis', 4.0); t, s = duel(fx, 'Tracey', 'Susan', 7); T = 1.0; R = ('FF9AD5', '9AE8FF', 'FFF3A0', 'B6FFB0'); mid = V((.10, 0, 1.12)); hit = T + .14
    fx.camera((0, (-.30, -1.7, 1.2), (-.9, 0, 1.15), 34, 1.2, (-1.2, -.1, 1.2)), (T - .05, (-.6, -1.9, 1.15), (-.6, 0, 1.12), 34, 1.4, (-1.1, -.1, 1.2)), (T + .8, (-2.5, -2.35, 1.45), (.25, .1, 1.02), 30, 2.8, (.1, 0, 1.1)), (4.0, (-2.75, -1.75, 1.35), (.3, .1, 1.05), 30, 2.8, (.1, 0, 1.1)), light=6, whole=2)
    ready(t, (.6, 0, 1.2)); t.face('determined'); fx.casts(t, mid, T); a = fx.gather(t, T, R, 'E8E0FF'); s.act('Base Run', 5); s.face('shouting'); s.look((-1, 0, 1.2), .7); fx.move(s, (0, 3.4, .1, 0), (T + .25, 1.35, 0, 0), (T + .45, 1.2, 0, 0)); fx.darken((0, .35), (T - .3, .7), (3, .6), (4, .5))
    fx.faces(t, (0, 'determined'), (T - .1, 'shouting'), (T + 1, 'smirk')); fx.faces(s, (0, 'shouting'), (T + .3, 'surprised')); fx.tiles(wall(.10, -1.9, 2.4, 2.35, .135), .135, t=hit, middle=mid, speed=3.6, alpha=.30)
    fx.streak([a, a.lerp(mid, .5), mid], T, hit, 'FFFFFF', .012, .6, 2.6); fx.glow(T, a, 'F4EEFF', .45, .03, .2, 2.6); fx.glow(hit, mid, 'FFFFFF', .8, .04, .4, 2.6); fx.flash(hit, mid + V((-.25, -.2, .1)), '9AC8FF', 70, .04, .5)
    for i, c in enumerate(R): fx.ring(hit + .05 * i, mid, (1, 0, 0), c, .1, 2.0, .65, .05, .85); fx.flash(hit + .25 + i * .22, mid + V((-.35, -.6 + .45 * i, .2 * (i % 2))), ('FF5AB8', '4AC8FF', 'FFD23A', '6CFF62')[i], 42, .1, .6)
    def spots(bm): r = random.Random(3); [bm.verts.new((0, r.uniform(-1.8, 1.8), r.uniform(-1.0, 1.1))) for _ in range(400)]
    fx.sparks(mid, 'dot', R, 330, hit + .3, 3.9, .5, .026, .05, (-1, 0, 0), .5, form=spots, grow=True, power=2.2); fx.sparks(mid, 'dot', R, 160, hit, hit + .1, .7, .020, 1.6, spread=.8, drag=.2, wild=1); fx.save()

@spell
def _Finite_Incantatem():                            # Susan ends a spell: a quiet silver wave; what it touches turns white and drifts away
    fx = Fx('Finite_Incantatem', 4.0); t, s = duel(fx, 'Tracey', 'Susan', 48); T = 1.0; W = ('FFFFFF', 'D8E2EA', 'AEBCC8'); mid = V((-.10, 0, 1.12)); hit = T + .42
    fx.camera((0, (.35, -1.7, 1.2), (.85, 0, 1.15), 34, 1.2, (1.2, -.1, 1.2)), (T - .05, (.7, -1.9, 1.15), (.6, 0, 1.12), 34, 1.4, (1.1, -.1, 1.2)), (T + .7, (2.45, -2.35, 1.40), (-.3, .1, 1.05), 30, 2.8, (-.1, 0, 1.1)), (4.0, (2.6, -1.9, 1.3), (-.4, .1, 1.08), 30, 2.8, (-.6, 0, 1.1)), light=6, whole=2)
    ready(s, (-.6, 0, 1.2)); fx.casts(s, mid, T); a = fx.gather(s, T, W, 'EAF2F8', 'dot'); waits(t, (1, 0, 1.2), 'smirk'); fx.faces(s, (0, 'determined'), (T - .1, 'shouting'), (T + .9, 'determined')); fx.faces(t, (0, 'smirk'), (hit + .1, 'smirk'), (hit + .35, 'scared')); fx.darken((0, .7), (hit + .2, .7), (hit + 1.4, .0))
    fx.tiles(wall(-.10, -1.9, 2.4, 2.35, .135), .135, gone=hit, middle=mid, speed=2.4, alpha=.32)
    for i in range(4): o = fx.ring(T + .05 * i, a, mid - a, 'F4F8FB', .05, .50 - .07 * i, .44, .07, .9, 'LINEAR', .15); key(o, 'location', [(T + .05 * i, a), (hit + .05 * i, mid)])
    fx.glow(T, a, 'FFFFFF', .5, .05, .35, 1.6); fx.flash(T, a, 'BFD4E6', 26, .05, .35); fx.glow(hit, mid, 'FFFFFF', 1.1, .08, .8, 1.5)
    for i in range(3): fx.ring(hit + .16 * i, mid, (1, 0, 0), 'FFFFFF', .1, 2.4, 1.0, .02, .75, 'LINEAR')
    def spots(bm): r = random.Random(3); [bm.verts.new((0, r.uniform(-1.6, 1.6), r.uniform(-1.0, 1.0))) for _ in range(500)]
    fx.field('TURBULENCE', mid, .7, size=.5); fx.sparks(mid, 'dot', W, 620, hit + .2, hit + 1.1, 1.5, .012, .18, (.1, 0, 1), .9, gravity=-.05, wild=.5, form=spots, power=1.3); fx.save()

@spell
def _Inflammare():                                   # a line of real-looking fire that runs along the ground where the wand points
    fx = Fx('Inflammare', 4.5); t, s = duel(fx, 'Tracey', 'Susan', 49, 1.45); T = 1.0; F = ('E8300E', 'FF6A12', 'FFB21E', 'FFE680'); q0, q1 = V((.05, -1.15, .03)), V((.05, 2.2, .03)); end = T + 1.0; at = lambda u: q0.lerp(q1, u)
    fx.camera((0, (-.55, -1.9, 1.2), (-1.0, 0, 1.05), 34, 1.2, (-1.4, -.1, 1.2)), (T - .05, (-.5, -2.3, .85), (-.5, 0, .85), 32, 1.6, (-1.2, -.1, 1.1)), (T + .55, (-2.35, -2.35, 1.30), (.05, .25, .62), 27, 2.8, (.05, -.2, .4)), (4.5, (-2.0, -2.75, 1.05), (.05, .25, .68), 27, 2.8, (.05, -.2, .5)), light=6, whole=1)
    ready(t, (.3, -.2, .8)); fx.casts(t, at(0), T); fx.follow(t, [(T + .125 * i, at(i / 8)) for i in range(9)]); fx.sc.frame_set(1); a = fx.gather(t, T, F, 'FF7A1E', 'flame', size=.016); s.act('Base Run', 5); s.look((-1, 0, 1), .7); fx.move(s, (0, 3.9, .1, 0), (T + .35, 1.65, 0, 0), (T + .6, 1.5, 0, 0)); fx.darken((0, .35), (T - .2, .8), (4.5, .8))
    fx.faces(t, (0, 'determined'), (T - .1, 'shouting'), (T + 1.2, 'determined')); fx.faces(s, (0, 'shouting'), (T + .35, 'scared')); tip = fx.tips(t, T, end); fx.glow(T, a, 'FFB060', .30, .05, .3, 2, path=tip, hold=end - T); fx.flash(T, a, 'FF7A1E', 14, .05, .3, path=tip, hold=end - T)
    fx.sparks(a, 'flame', F, 200, T, end, .35, .022, 3.6, at(.3) - a, .12, path=tip, along=True, grow=True, radius=.015); fx.field('TURBULENCE', (0, .5, .8), 1.6, size=.4)
    for i in range(18):
        u = i / 17; b = T + .08 + .95 * u; p = at(u) + V((fx.dice.uniform(-.04, .04), 0, 0))
        fx.sparks(p, 'flame', F, int(52 * (4.4 - b)), b, 4.4, .66, .095, 1.25, (0, 0, 1), .22, drag=.05, radius=.085, along=True, grow=True, power=1.5, vary=.5)
        if i % 3 == 0: fx.sparks(p, 'dot', F, int(26 * (4.4 - b)), b, 4.4, 1.1, .011, 1.5, (0, 0, 1), .6, drag=.03, wild=1.5, radius=.09, power=2.2)
        if i % 4 == 1:
            o = fx.flash(b + .1, p + V((0, 0, .45)), 'FF7A1E', 34, .1, .3); [setattr(o.data, 'energy', 34 * fx.dice.uniform(.55, 1.15)) or o.data.keyframe_insert('energy', frame=f) for f in range(int(fr(b + .2)), int(fr(4.5)) + 1, 2)]; fx.glow(b + .1, p + V((0, 0, .28)), 'FF6A12', .75, .15, .3, .5, hold=4.4 - b - .1)
    fx.save()

@spell
def _Luminos():                                      # Sunshine's light charm: a small sun that hits the broom, and the broom glows red
    fx = Fx('Luminos', 3.8); e, n = duel(fx, 'Ernie', 'Neville', 50); T, hit = 1.0, 1.48; Y = ('FFC21E', 'FFE36A', 'FFFBE0'); n.rig.location = (1.05, .15, .95); n.ride('Base Broom Fast', 1); n.rig.rotation_euler.x = radians(8); red = n.broom(True); fx.shown(red, hit); n.look((-.9, -.4, 1.4), .7)
    fx.camera((0, (-.50, -1.6, 1.15), (-.72, 0, 1.2), 34, 1.2, (-1.2, -.1, 1.2)), (T - .05, (-.66, -1.8, 1.05), (-.5, 0, 1.25), 34, 1.2, (-1.0, -.1, 1.2)), (hit + .05, (.2, -3.3, .85), (.1, 0, 1.35), 30, 2.5, (1, 0, 1.5)), (3.8, (.4, -3.1, .8), (.3, 0, 1.4), 30, 2.5, (1.1, 0, 1.5)), light=6, whole=2)
    ready(e, (1, 0, 1.7)); at = V(n.world('root', (0, -.40, .82))) + V((-.05, 0, 0)); fx.casts(e, at, T); a = fx.gather(e, T, Y, 'FFD94A', 'dot'); p = [(T, a), (hit, at)]; fx.faces(e, (0, 'determined'), (T - .1, 'shouting'), (hit + .4, 'happy')); fx.faces(n, (0, 'shouting'), (hit, 'shouting'), (hit + .12, 'scared')); fx.darken((0, .3), (T - .2, .7), (3, .7), (3.8, .4))
    fx.glow(T, a, 'FFF2B0', .8, .05, .25, 2.4); fx.flash(T, a, 'FFC832', 60, .05, .3); fx.glow(T + .05, a, 'FFE58A', .36, .05, .15, 2.8, path=p, hold=hit - T - .05); fx.glow(T + .05, a, 'FFF6CC', .52, .05, .15, 2.2, path=p, hold=hit - T - .05); fx.flash(T + .05, a, 'FFC832', 45, .05, .2, path=p, hold=hit - T - .05)
    fx.sparks(a, 'dot', Y, 260, T, hit, .8, .020, .30, spread=1, path=p, radius=.07, gravity=-.03); fx.sparks(a, 'dot', Y, 90, T, hit, .7, .022, .5, spread=1, path=p, radius=.08)
    fx.glow(hit, at, 'FFF4C0', 1.35, .04, .45, 3); fx.flash(hit, at + V((-.2, -.45, .1)), 'FFC832', 120, .04, .5); [fx.ring(hit + .1 * i, at, a - at, 'FFE58A', .08, .8, .45, .05, .8) for i in range(2)]; fx.sparks(at, 'dot', Y, 200, hit, hit + .08, .9, .024, 1.5, spread=.8, drag=.15, gravity=.1)
    b = V(n.world('root', (0, -.1, .82))); fx.glow(hit + .3, b, 'FF2A12', .85, .3, .5, 1.2, hold=1.6); fx.flash(hit + .3, b + V((0, -.45, 0)), 'FF2A12', 40, .3, .4, hold=1.6); fx.sparks(b, 'dot', ('FF3A1A', 'FF8A5A'), 160, hit + .15, 3.7, .7, .014, .6, spread=1, gravity=.2, radius=.25); fx.move(n, (hit, 1.05, .15, .95), (hit + .8, 1.12, .15, .82), (3.8, 1.15, .15, .60)); fx.save()

@spell
def _Hover():                                        # the Hover Charm: air you can see; feathers and rings lift the falling Neville
    fx = Fx('Hover', 4.2); t, n = duel(fx, 'Tracey', 'Neville', 9); T, hit = 1.0, 1.35; C = ('4FE0D0', 'A4F5EA', 'F2FFFD'); x = .95; n.set(**{'Outfit: Wand': 0}); n.foot('L', .10, -.25, .22, 15); n.foot('R', .10, .15, .30, 35); n.arm('L', (.85, -.1, .35), (.6, -.2, .7)); n.arm('R', (-.85, -.1, .35), (-.6, -.2, .7)); n.look((-.4, -1, .9), .7); n.P['hair']['Swing back'] = .5
    fx.camera((0, (-.50, -1.6, 1.15), (-.72, 0, 1.2), 34, 1.2, (-1.2, -.1, 1.2)), (T - .05, (-.66, -1.8, 1.05), (-.5, 0, 1.2), 34, 1.2, (-1.0, -.1, 1.2)), (hit + .1, (.25, -3.2, .75), (.15, 0, 1.15), 30, 2.5, (x, 0, 1.3)), (4.2, (.55, -2.9, .75), (.4, 0, 1.0), 30, 2.5, (x, 0, 1.0)), light=6, whole=2)
    fx.move(n, (0, x, 0, 2.3), (T, x, 0, 1.5), (hit, x, 0, .78), (hit + .35, x, 0, .42), (hit + .9, x, 0, .54), (4.2, x, 0, .16)); ready(t, (x, 0, 1.6)); goal = lambda z: V((x - .12, 0, z + .72)); fx.casts(t, goal(.78), T); fx.follow(t, [(hit, goal(.78)), (hit + .35, goal(.42)), (hit + .9, goal(.54)), (4.2, goal(.16))]); a = fx.gather(t, T, C, '7FF0E2', 'dot'); at = goal(.78)
    fx.faces(t, (0, 'scared'), (T - .1, 'shouting'), (hit + .8, 'determined')); fx.faces(n, (0, 'scared'), (hit + .5, 'surprised'), (hit + 1.3, 'happy')); fx.darken((0, .3), (T - .2, .65), (3.4, .6), (4.2, .3))
    for k in range(3): fx.streak(spiral(a, at, .02, .22, 1.6, k * 2.1), T, hit + .1, C[k], .008, .6, 1.7)
    fx.glow(T, a, 'B8FFF4', .4, .05, .3, 1.8); fx.flash(T, a, '4FE0D0', 30, .05, .3); fx.sparks(a, 'feather', C, 40, T, hit, .8, .030, .3, path=[(T, a), (hit, at)], spin=1)
    fx.flash(hit + .1, (x - .1, -.5, .7), '4FE0D0', 55, .15, .7, hold=1.7); low = V((x, 0, .05)); fx.glow(hit + .1, (x, 0, .75), '5FE8D8', 1.0, .2, .8, .8, hold=1.5); fx.field('VORTEX', low, 2.2, size=1)
    for i in range(9): o = fx.ring(hit + .05 + .24 * i, low, (0, 0, 1), C[i % 3], .28, .62, .75, .05, .8, 'LINEAR'); key(o, 'location', [(hit + .05 + .24 * i, low), (hit + .8 + .24 * i, low + V((0, 0, 1.5)))])
    for k in range(6): u = hit + .1 + k * .32; fx.streak(spiral(low, low + V((0, 0, 1.75)), .50, .34, 1.7, k * 1.1), u, u + .75, C[k % 3], .010, .55, 1.6)
    fx.sparks(low, 'feather', C, 110, hit, 3.7, 1.5, .050, .85, (0, 0, 1), .4, radius=.42, spin=1.2, wild=.6, power=1.25, grow=True); fx.sparks(low, 'dot', C, 260, hit, 3.8, 1.2, .010, 1.1, (0, 0, 1), .5, radius=.45); fx.save()

@spell
def _Contego():                                      # Hannah's shield: a round screen that springs open and rings like glass when it is hit
    fx = Fx('Contego', 3.9); h, n = duel(fx, 'Hannah', 'Neville', 53); T, blow = 1.0, 2.25; C = ('4AA8FF', '9AD4FF', 'EAF7FF'); fx.camera((0, (-.45, -1.6, 1.2), (-.75, 0, 1.15), 34, 1.2, (-1.2, -.1, 1.2)), (T - .05, (-.55, -1.8, 1.12), (-.6, 0, 1.12), 34, 1.2, (-1.0, -.1, 1.2)), (T + .5, (1.0, -2.75, 1.05), (-.30, 0, 1.05), 30, 2.5, (-.5, 0, 1.1)), (3.9, (1.45, -2.45, 1.05), (-.25, 0, 1.05), 30, 2.5, (-.5, 0, 1.1)), light=6, whole=2)
    ready(h, (1, 0, 1.2)); waits(n, (-1, 0, 1.2)); mid = V((-.16, 0, 1.08)); fx.casts(h, mid, T); a = fx.gather(h, T, C, '6ABCFF', 'dot'); way = V((.88, -.48, .06)).normalized(); fx.casts(n, mid + V((.03, 0, 0)), blow - .12, wind=.35); b = V(n.tip()); fx.darken((0, .35), (T - .2, .7), (3.2, .7), (3.9, .45))
    fx.faces(h, (0, 'determined'), (T - .1, 'shouting'), (blow - .1, 'determined'), (blow, 'effort'), (blow + .6, 'determined')); fx.faces(n, (0, 'determined'), (blow - .2, 'shouting'), (blow + .3, 'surprised'))
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=64, radius=1); d = fx.add('Screen', fx.mesh('Screen', bm, fx.soft('colour')), mid); d.rotation_euler = way.to_track_quat('Z', 'Y').to_euler(); big = V((.80,) * 3); key(d, 'scale', [(0, V((0, 0, 0))), (T, V((.02,) * 3)), (T + .10, big * 1.15), (T + .18, big * .94), (T + .26, big)]); B = rgb('6ABCFF'); key(d, 'color', [(0, (*B, .8)), (T + .1, (*B, .7)), (T + .5, (*B, .20)), (blow - .01, (*B, .20)), (blow, (*rgb('D8F0FF'), .8)), (blow + .5, (*B, .20))])
    for i, r in enumerate((.82, .60, .36)): fx.ring(T + .03 * i, mid, way, C[2], .02, r, .14, .035, .95, 'SINE', 2.7)
    fx.glow(T, mid, 'CFEAFF', .65, .04, .3, 1.5); fx.flash(T, mid + V((-.15, -.2, 0)), '4AA8FF', 55, .04, .5); fx.sparks(mid, 'streak', C, 130, T + .02, T + .1, .45, .016, 2.2, spread=.4, drag=.2, along=True)
    fx.flash(blow - .12, b, '8375FF', 30, .05, .2); fx.streak([b, b.lerp(mid, .5), mid], blow - .12, blow, '9A8BFF', .024, .55, 2.2); fx.sparks(b, 'dot', ('6F63F2', 'E4DEFF'), 90, blow - .12, blow, .4, .012, .4, path=[(blow - .12, b), (blow, mid)]); fx.glow(blow, mid, 'EAF7FF', .95, .03, .3, 3); fx.flash(blow, mid + V((.25, -.3, .1)), '4AA8FF', 100, .03, .5)
    for i in range(5): fx.ring(blow + .07 * i, mid + way * .012, way, 'F4FBFF', .04, .80, .42, .05, .95)
    fx.sparks(mid + way * .03, 'shard', ('9A8BFF', 'CFEAFF', 'FFFFFF'), 170, blow, blow + .05, .7, .018, 2.0, (.6, -.3, .5), .9, gravity=.5, along=True); fx.save()

@spell
def _Tonare():                                       # the Charm of the Most Ancient Blade: thunder comes down on the wand and becomes a sword
    fx = Fx('Tonare', 4.2); d, n = duel(fx, 'Daphne', 'Neville', 54); T, cut = 1.0, 2.35; G = ('FFB81E', 'FFE27A', 'FFFFFF'); fx.camera((0, (-.40, -1.9, 1.0), (-.95, 0, 1.25), 32, 1.4, (-1.2, -.1, 1.3)), (T, (-.45, -2.5, .62), (-.85, 0, 1.35), 25, 1.8, (-1.2, -.1, 1.5)), (cut - .3, (-.2, -2.6, .75), (-.55, 0, 1.35), 28, 2.0, (-1.1, -.1, 1.3)), (cut + .1, (.35, -2.9, .9), (-.05, 0, 1.1), 30, 2.5, (-.4, 0, 1.1)), (4.2, (.5, -2.7, .9), (.05, 0, 1.1), 30, 2.5, (-.3, 0, 1.1)), light=6, whole=1)
    ready(d, (1, 0, 1.3)); waits(n, (-1, 0, 1.2)); sky = V((-1.05, .1, 4.2)); fx.casts(d, sky, T, back=(-.6, -.5, -.3), lean=(4, 4, -4), bend=.1); a = fx.gather(d, T, G, 'FFD24A', 'streak'); fx.faces(d, (0, 'determined'), (T - .15, 'shouting'), (T + .8, 'determined'), (cut - .15, 'shouting')); fx.faces(n, (0, 'determined'), (T + .1, 'surprised'), (cut, 'scared'), (cut + .6, 'determined'))
    fx.darken((0, .4), (T - .3, .95), (T + .8, .9), (cut, .75), (4.2, .6)); d.aim(sky, bend=.1); h = d.tip(.12); e = shape('Glowing blade', h, label='Daphne blade'); e.rotation_euler = (a - h).to_track_quat('Z', 'Y').to_euler(); fx.hold(d, e); key(e, 'scale', [(0, V((0, 0, 0))), (T + .28, V((1, 1, .02))), (T + .52, V((1.5, 1.5, 1.12))), (T + .62, V((1, 1, 1)))])
    fx.lightning(sky, a, T, T + .34, ('FFF4C8', 'FFFFFF', 'FFD24A'), .022, .16, .042, 5, 3); [fx.lightning(V((-1.1 + 1.0 * cos(k * 1.3), .5 * sin(k * 2.1), .25 + .4 * (k % 3))), a, T + .06 * k, T + .06 * k + .13, 'FFE27A', .007, .10, .042, 1) for k in range(7)]
    fx.glow(T, a, 'FFF6D8', 1.5, .02, .4, 3.4); fx.flash(T, a + V((.1, -.35, 0)), 'FFC832', 170, .02, .45); fx.flash(T + .13, a + V((.1, -.35, 0)), 'FFC832', 130, .02, .4); fx.sparks(a, 'streak', G, 260, T, T + .35, .7, .016, 2.6, spread=.8, gravity=.6, drag=.1, along=True, power=2.2); fx.ring(T, (a.x, a.y, .06), (0, 0, 1), 'FFE27A', .1, 1.4, .5, .05, .8)
    goal = V((.55, 0, 1.0)); fx.casts(d, goal, cut, bend=.1, ready=(-.1, -.25, .97), back=(-.25, .15, .95), lean=(-4, -8, 16), wind=.35, again=True); p = [(t, V(d.tip(1.15))) for t in [0] if 0]; r = []
    for i in range(15): t = cut - .24 + i * .024; fx.sc.frame_set(int(fr(t)), subframe=fr(t) % 1); r.append((t, V(d.tip(.12)) + (V(d.tip()) - V(d.tip(.12))).normalized() * .80))
    for k in range(4): m = [q.lerp(V(d.world('upper_arm.R')), .07 * k) for _, q in r]; fx.streak(m, r[0][0], r[-1][0], G[min(k, 2)], .012, .8, 1.8, end=cut + .35)
    fx.sparks(r[0][1], 'dot', G, 170, r[0][0], cut + .05, .7, .016, .5, spread=1, gravity=.2, path=r, radius=.04); s = fx.tips(d, T + .5, 4.15, .125); fx.flash(T + .55, s[0][1], 'FFC832', 24, .1, .1, path=s, hold=4.1 - T - .55); fx.sparks(s[0][1], 'dot', G, 200, T + .6, 4.1, .6, .010, .35, spread=1, path=s, radius=.05); fx.save()

def dodge(fx, c, T, turn=0):                         # out of the way at the last moment
    y = c.rig.location.y; k = c.rig.rotation_euler.z; fx.move(c, (0, *c.rig.location), (T - .02, *c.rig.location), (T + .16, c.rig.location.x, y + .42, 0)); turn and key(c.rig, 'rotation_euler', [(T - .04, k), (T + .55, k + radians(turn))], 'SINE', 2)
@spell
def _Expelliarmus():                                 # Draco's duelling hex: two bands that wind around each other like a corkscrew, with smoke rings behind
    fx = Fx('Expelliarmus', 3.4); h, d = duel(fx, 'Hermione', 'Draco', 55); T = 1.0; M = ('D22BE0', 'FF7AF0', 'FFE2FC'); far = V((-2.6, 0, 1.18)); shot(fx, 1, T, T + .30, after=-.15, end=3.3); ready(d, (-1, 0, 1.2)); waits(h, (1, 0, 1.2)); near = V((-1.25, 0, 1.12)); fx.casts(d, near, T); a = fx.gather(d, T, M, 'E85AF2', 'streak'); far = a + (near - a) * 1.52; end = T + .42; p = [(T, a), (end, far)]
    fx.faces(d, (0, 'determined'), (T - .1, 'shouting'), (T + .7, 'surprised')); fx.faces(h, (0, 'determined'), (T + .1, 'effort'), (T + .8, 'angry')); dodge(fx, h, T + .10); fx.darken((0, .35), (T - .2, .75), (2.6, .7), (3.4, .4)); fx.glow(T, a, 'FFC8FA', .55, .03, .25, 2.6); fx.flash(T, a, 'E03BEE', 50, .04, .3)
    for k in range(2): fx.streak(spiral(a, far, .10, .10, 6, k * pi, 90), T, end, M[k], .017, .34, 2.0, end=end + .10); fx.streak(spiral(a, far, .055, .055, 6, k * pi + .6, 90), T, end, M[2], .007, .5, 2.4, end=end + .18)
    for i in range(9): u = i / 8; fx.ring(T + .04 + .40 * u, a.lerp(far, .08 + .84 * u), far - a, M[i % 2], .05, .24, .55, .10, .75)
    fx.flash(T + .1, a, 'E03BEE', 48, .06, .12, path=p, hold=.3); fx.sparks(a, 'streak', M, 170, T, end, .5, .013, .9, spread=.8, path=p, along=True, radius=.06, drag=.1); fx.glow(end, far, 'FFC8FA', .8, .03, .35, 2.6); fx.flash(end, far + V((.2, -.4, .1)), 'E03BEE', 80, .03, .4); fx.sparks(far, 'streak', M, 200, end, end + .05, .7, .020, 2.0, spread=.7, drag=.12, gravity=.3, along=True); fx.save()

@spell
def _Densaugeo():                                    # the Tooth-Lengthening Hex: ugly and jumpy, a pack of snapping teeth in sour green mist
    fx = Fx('Densaugeo', 3.6); h, d = duel(fx, 'Hermione', 'Draco', 57); T = 1.0; L = ('A8C42A', 'DCEB6A', 'F6F4DC'); I = ('F6F0DC', 'E6DCB8'); shot(fx, 1, T, T + .50, after=-.15, end=3.3); ready(d, (-1, 0, 1.2)); waits(h, (1, 0, 1.2)); near = V((-1.25, 0, 1.20)); fx.casts(d, near, T); a = fx.gather(d, T, L, 'BCD63A', 'dot'); far = a + (near - a) * 1.52; end = T + .72; x = (far - a).normalized(); up = V((0, 0, 1)); r = random.Random(8)
    line = [a.lerp(far, i / 9) + up * ((.10 if i % 2 else -.10) if 0 < i < 9 else 0) + V((0, (.06 if i % 3 else -.08) if 0 < i < 9 else 0, 0)) for i in range(10)]; p = run(line, T, end); fx.faces(d, (0, 'angry'), (T - .1, 'shouting'), (T + .9, 'surprised')); fx.faces(h, (0, 'determined'), (T + .2, 'effort'), (T + 1.0, 'angry')); dodge(fx, h, T + .22, 360); h.P['hair']['Swing side'] = .8; fx.darken((0, .35), (T - .2, .75), (2.8, .7), (3.6, .4))
    fx.glow(T, a, 'DDF06A', .5, .04, .3, 2); fx.flash(T, a, 'B4D82A', 45, .04, .3); fx.glow(T + .05, a, 'BCD63A', .42, .05, .2, 1.5, path=p, hold=end - T - .05); fx.flash(T + .05, a, 'B4D82A', 40, .05, .2, path=p, hold=end - T - .05)
    big = fx.part('tooth', I, 1.15).data
    for k in range(9):                               # two rows of teeth that bite while they fly
        o = fx.add(f'Tooth {k + 1}', big); q = 1 if k % 2 else -1; off = V((.062 * (k - 4), -.02 * (k % 3), 0)); o.rotation_euler = (0 if q < 0 else pi, 0, 0); steps = []; t = T + .03
        while t < end: u = (t - T) / (end - T) * 9; i = min(8, int(u)); m = line[i].lerp(line[i + 1], u - i); steps.append((t, m + off - up * q * (-.045 - .095 * (int((t - T) / .06) % 2)))); t += .03
        key(o, 'location', steps); key(o, 'scale', [(0, V((0, 0, 0))), (T, V((.01,) * 3)), (T + .12, V((.055,) * 3)), (end, V((.078,) * 3)), (end + .04, V((0, 0, 0)))])
    fx.lightning(a, line[4], T, T + .3, 'DCEB6A', .006, .08, .05, 2, 1.8); fx.field('TURBULENCE', a.lerp(far, .5), 1.2, size=.3); fx.sparks(a, 'dot', L, 420, T, end, .9, .024, .22, spread=1, wild=1.5, path=p, radius=.07, power=1.1, grow=True); fx.sparks(a, 'tooth', I, 46, T, end, .9, .020, .7, spread=1, gravity=.5, path=p, spin=3, power=1.1)
    fx.glow(end, far, 'DDF06A', .85, .04, .4, 2.2); fx.flash(end, far + V((.2, -.4, .1)), 'B4D82A', 75, .04, .4); fx.sparks(far, 'tooth', I, 70, end, end + .05, 1.0, .030, 2.0, spread=.8, gravity=.9, spin=4, power=1.1); fx.sparks(far, 'dot', L, 200, end, end + .2, 1.0, .030, .8, spread=1, drag=.2, grow=True, power=1.1); fx.save()

@spell
def _Colloportus():                                  # Draco locks the glove: eight signs, one for each movement of the wand, then the ring snaps shut
    fx = Fx('Colloportus', 4.6); forest(2, [(0, 0, 3), (-1.4, -1.6, 2.4), (2.4, 2.0, 2.2)], near=[('Tree C', 2.6, 3.2), ('Tree A', -1.9, 4.2)]); G = ('FFB21E', 'FFD96A', 'FFF6D0'); shut = 2.75
    p = Child('Padma', -.45, .0, 86, wand=False); p.stand(.02); p.turn('spine', x=2); w = V((-.155, .02, .80)); p.put_hand('L', w, (1, -.12, -.10), (-.1, 0, -1), (-.2, .5, -1)); p.fingers('L', index=.02, middle=.05, ring=.08, little=.12); p.P['hair']['Swing back'] = -.30; lock = V(p.world('hand.L', (-.025, .045, -.052)))
    d = Child('Draco', .285, .03, -88); d.stand(.03, -.06); d.turn('spine', x=8); d.put_hand('L', w + V((.168, -.012, -.066)), (-1, .10, .02), (0, 0, 1), (.2, -.5, -1)); d.fingers('L', index=.10, middle=.10, ring=.12, little=.16, thumb=.25); d.set(**{'Outfit: Glove': 0, 'Outfit: Padlock': 0}); p.look(lock, .42, lock + V((.03, -.24, .10))); d.look(lock, .42, lock + V((-.02, -.13, .05)))
    fx.camera((0, (-.10, -1.75, 1.16), (-.07, .05, 1.02), 38, 1.2, (.1, 0, 1.1)), (.5, (-.14, -1.05, 1.02), (-.10, 0, .86), 40, 2.4, lock), (shut - .1, (.12, -.86, .98), lock, 40, 2.8, lock), (shut + .25, (.10, -1.0, 1.0), lock + V((0, 0, .05)), 40, 2.4, lock), (4.6, (-.10, -1.75, 1.14), (-.07, .05, 1.0), 38, 1.6, (.1, 0, 1.1)), light=10)
    mid = lock + V((0, -.02, .02)); t0 = .45; step = .27; ang = lambda i: pi / 2 - i * pi / 4
    for i in range(8):                               # the wand always points at the padlock, from eight sides
        k = 2 * pi * i / 8; way = V((-.86 + .16 * sin(k), -.24 + .16 * cos(k), -.36 - .13 * sin(k))); d.point_wand(lock, .11 + .03 * (i % 2), way, (.4, .7, -.9)); fx.pose(d, t0 + i * step, fx.ARM[2:]); i == 0 and fx.pose(d, 0, fx.ARM[2:])
        q = mid + V((.135 * cos(ang(i)), -.05, .135 * sin(ang(i)))); o = fx.rune(i, .040, 'FFC93A'); o.location = q; t = t0 + i * step; none = V((0, 0, 0)); one = V((.040,) * 3); key(o, 'scale', [(0, none), (t - .001, none), (t + .06, one * 1.5), (t + .16, one), (shut - .16, one), (shut, one * .3), (shut + .01, none)]); key(o, 'location', [(t, q), (shut - .16, q), (shut, mid)], 'SINE')
        fx.glow(t + .04, q, 'FFD96A', .10, .04, .25, 2.2); fx.flash(t + .04, q + V((0, -.10, 0)), 'FFB82A', .45, .04, .22); fx.sparks(q, 'dot', G, 22, t, t + .1, .5, .0035, .16, spread=1, gravity=.03)
    d.point_wand(lock, .09, (-.86, -.24, -.36), (.4, .7, -.9)); fx.pose(d, shut - .1, fx.ARM[2:]); a = V(d.tip()); fx.faces(d, (0, 'determined'), (.5, 'effort'), (shut - .15, 'shouting'), (shut + .5, 'tired')); fx.faces(p, (0, 'calm'), (shut, 'surprised'), (shut + .8, 'smile')); fx.darken((0, .5), (t0, .8), (shut + .6, .85), (4.6, .35))
    for i, r in enumerate((.165, .10)): o = fx.ring(t0 + .1 + i * 1.0, mid + V((0, -.045, 0)), (0, -1, .15), G[i], .01, r, .3, .006, .85, 'SINE', 3); key(o, 'scale', [(shut - .16, V((r,) * 3)), (shut, V((.03,) * 3)), (shut + .02, V((0, 0, 0)))])
    fx.sparks(mid, 'dot', G, 260, 1.2, shut - .05, .34, .004, -.42, spread=.3, radius=.17); fx.streak([a, a.lerp(lock, .5), lock], shut - .12, shut, 'FFF6D0', .005, .6, 2.6); fx.glow(shut, lock, 'FFF0B8', .42, .03, .4, 3); fx.glow(shut, lock, 'FFC23A', .30, .03, .7, 1.8); fx.flash(shut, lock + V((.02, -.22, .10)), 'FFB82A', 3.6, .03, .6)
    [fx.ring(shut + .05 * i, lock, (0, -1, .2), 'FFE8A0', .02, .30 + .1 * i, .4, .014, .85) for i in range(3)]; fx.sparks(lock, 'dot', G, 170, shut, shut + .05, .9, .0055, .75, spread=.8, gravity=.18, drag=.1); fx.sparks(lock, 'streak', G, 60, shut, shut + .04, .4, .006, 1.1, spread=.5, along=True, drag=.1); fx.save()

@spell
def _Alohomora():                                    # Hermione opens the padlock: a thin blue-white thread; the eight signs of the lock burst out of it
    fx = Fx('Alohomora', 4.2); forest(33, [(0, 0, 3.4), (0, -4, 3.2), (0, 4, 2.6)], near=[('Tree A', -2.6, 3.4), ('Tree C', 2.6, 3.4)]); T, hit = 1.0, 1.55; C = ('38C6F4', 'A8ECFF', 'FFFFFF'); G = ('FFB21E', 'FFD96A', 'FFF6D0')
    d = Child('Draco', .60, 0, -62); d.stand(.06, .12); d.turn('spine', x=-10); d.arm('L', (.10, -.78, -.55), (-.18, -.86, .30), (-.1, -.35, .95)); d.arm('R', (-.5, .1, -.8), (-.35, -.35, -.8)); h = Child('Hermione', -.70, 0, 60); fight(h, (.6, -.35, 1.2), .8); g = V(d.world('hand.L', (0, .05, 0))); lock = g + V((-.05, -.02, -.03)); h.look((.6, -.35, 1.2)); d.look(g + V((0, 0, -.12)), .6)
    fx.camera((0, (-.40, -1.35, 1.18), (-.55, 0, 1.12), 36, 1.0, (-.6, -.1, 1.2)), (T - .05, (-.35, -1.35, 1.08), (-.35, 0, 1.05), 36, 1.0, (-.5, -.1, 1.1)), (hit, lock + V((-.10, -.62, .08)), lock, 40, 1.0, lock), (hit + .55, lock + V((-.05, -.80, .0)), lock + V((0, 0, -.05)), 36, 1.2, lock), (4.2, (.0, -2.1, 1.02), (.0, 0, .98), 33, 1.8, (.3, 0, 1.1)), light=0, whole=1)
    fx.casts(h, lock, T, lean=(4, -8, 10)); a = fx.gather(h, T, C, '5AD2FA', 'dot', size=.006, trail=.0011); fx.faces(h, (0, 'effort'), (T - .1, 'shouting'), (hit + .8, 'determined')); fx.faces(d, (0, 'determined'), (hit + .15, 'surprised')); fx.darken((0, .4), (T - .2, .8), (3.2, .8), (4.2, .45)); r = d.rig; b = d.P['settings']; [(b.__setitem__('Outfit: Padlock', v), b.keyframe_insert('["Outfit: Padlock"]', frame=fr(t))) for t, v in ((0, 1), (hit + .22, 0))]
    for c in curves(r):
        if 'Padlock' in c.data_path: [setattr(k, 'interpolation', 'CONSTANT') for k in c.keyframe_points]
    fx.glow(T, a, 'DDF7FF', .32, .03, .25, 2.4); fx.flash(T, a, '38C6F4', 12, .04, .3); fx.streak([a, a.lerp(lock, .5), lock], T, hit, 'FFFFFF', .0045, .75, 3, end=hit + .3); [fx.streak(spiral(a, lock, .030, .012, 4, k * pi, 60), T, hit, C[k], .0030, .6, 2.2, end=hit + .3) for k in range(2)]; fx.sparks(a, 'dot', C, 160, T, hit, .7, .0045, .08, spread=1, path=[(T, a), (hit, lock)], wild=.3)
    fx.glow(hit, lock, 'C8F4FF', .16, .04, .3, 2.4); fx.flash(hit, lock + V((-.05, -.18, .04)), '38C6F4', 1.4, .04, .3); go = hit + .22
    for i in range(8):                               # the signs of the locking charm come out and break
        k = pi / 2 - i * pi / 4; q = V((cos(k), -.35, sin(k))); o = fx.rune(i, .034, 'FFC93A'); key(o, 'location', [(go, lock), (go + .28, lock + q * .16), (go + 1.0, lock + q * .30)], 'SINE'); key(o, 'scale', [(0, V((0, 0, 0))), (go, V((.004,) * 3)), (go + .2, V((.036,) * 3)), (go + 1.0, V((.02,) * 3))]); key(o, 'color', [(go, (*rgb('FFC93A'), 1)), (go + .35, (*rgb('FFC93A'), 1)), (go + 1.0, (*rgb('38C6F4'), 0))])
        fx.sparks(lock + q * .18, 'dot', G, 14, go + .30, go + .5, .6, .0040, .14, spread=1, gravity=.08)
    fx.glow(go, lock, 'C8F4FF', .20, .03, .35, 2.4); fx.flash(go, lock + V((-.05, -.25, .06)), '5AD2FA', 6, .03, .6); [fx.ring(go + .06 * i, lock, (0, -1, .1), (C[1], G[1], 'FFFFFF')[i], .02, .34, .45, .014, .9) for i in range(3)]; fx.sparks(lock, 'dot', C + G, 190, go, go + .05, .8, .0055, .85, spread=.8, gravity=.25, drag=.1)
    e = shape('Padlock open', lock + V((0, -.04, -.03)), 0, 1.15, 0, 28); fx.shown(e, go); L = V(e.location); key(e, 'location', [(go, L), (go + .12, L + V((-.01, -.03, .05)))] + [(go + .12 + .06 * i, L + V((-.01 - .01 * i, -.03 - .006 * i, .05 - 4.9 * (.06 * i) ** 2))) for i in range(1, 8)]); key(e, 'rotation_euler', [(go, radians(28)), (go + .6, radians(250))], i=1); fx.save()

@spell
def _Sunlight():                                     # not a spell but a potion: Harry throws the sunlight that made the acorns; only the light that leaves do not use is missing
    fx = Fx('Sunlight', 4.4); T = 1.2; P = ('8A2BFF', 'B45CFF', 'F0DCFF'); h, d = duel(fx, 'Harry', 'Daphne', 31, 1.3, 58, -52); fx.camera((0, (-.45, -1.9, 1.2), (-1.0, 0, 1.1), 34, 1.2, (-1.2, -.1, 1.2)), (T - .1, (-.5, -2.1, 1.0), (-.85, 0, 1.1), 32, 1.2, (-1.2, -.1, 1.2)), (T + .35, (.05, -3.5, .85), (.0, 0, 1.2), 28, 2.5, (-.9, 0, 1.1)), (4.4, (.25, -3.2, .8), (.1, 0, 1.2), 28, 2.5, (.9, 0, 1.1)), light=0, whole=2)
    h.set(**{'Outfit: Wand': 0}); fight(h, (1, 0, 1.3), .7); h.move('hips', (0, .02, -.12)); h.wear('Green glasses'); pot = shape('Cauldron empty', label='Harry cauldron'); h.attach(pot, 'chest', (0, -.52, .66), (0, 0, 0), .9 / h.k); h.look((1, -.45, 1.3), .7)
    for t, up, fo, x in ((0, (.22, -.55, -.75), (.0, -.95, -.05), 4), (T - .35, (.22, -.40, -.85), (.0, -.95, -.25), -6), (T, (.1, -.85, .1), (-.02, -.95, .3), 14)): h.turn('spine', x=x); h.arm('L', up, fo); h.arm('R', (-up[0], *up[1:]), (-fo[0], *fo[1:])); fx.pose(h, t, ('spine', 'upper_arm.L', 'forearm.L', 'hand.L', 'upper_arm.R', 'forearm.R', 'hand.R'))
    key(pot, 'location', [(0, V((0, -.52, .66))), (T - .35, V((0, -.46, .58))), (T, V((0, -.74, 1.16)))], 'SINE'); key(pot, 'rotation_euler', [(0, 0), (T - .35, radians(-12)), (T, radians(74))], 'SINE', 0); fx.faces(h, (0, 'determined'), (T - .3, 'effort'), (T, 'shouting'))
    fight(d, (-1, 0, 1.3), .7); d.move('hips', (0, .05, -.12)); d.turn('spine', x=0); d.look((-1, -.45, 1.3), .5); d.arm('R', (-.4, -.1, -.8), (-.3, -.5, -.6)); L = ('upper_arm.L', 'forearm.L', 'hand.L', 'spine'); d.arm('L', (.4, -.1, -.8), (.3, -.5, -.6)); fx.pose(d, 0, L); fx.pose(d, T, L); d.turn('spine', x=-12); d.arm('L', (.35, -.80, .30), (-.75, -.45, .55)); fx.pose(d, T + .25, L); fx.faces(d, (0, 'determined'), (T, 'surprised'), (T + .2, 'pain'))
    m = V((-.45, -.05, 1.35)); sun = V((.05, .5, 1.85)); fx.darken((0, .3), (T - .3, .8), (T + .3, 1.0), (4.4, .95)); fx.glow(T - .1, (-.80, -.1, .84), 'B45CFF', .45, .8, .2, 1.2); fx.flash(T - .1, (-.8, -.35, 1.1), '9A3CFF', 30, .8, .2)
    for k in range(5): u = V((-.55, -.08 + .05 * k, 1.12)); fx.streak([u, u + V((.35, 0, .55 + .06 * k)), sun + V((.1 * k - .2, 0, .1)), sun + V((.7 + .15 * k, -.2 + .1 * k, -.8))], T - .04 + .02 * k, T + .6, P[k % 3], .030 - .003 * k, .5, 2.4)
    fx.sparks((-.55, 0, 1.12), 'dot', P, 520, T - .04, T + .35, 1.5, .030, 3.6, (.45, .05, .85), .22, gravity=.75, radius=.12, power=2.2); fx.sparks((-.55, 0, 1.12), 'dot', P, 500, T, T + .4, 1.8, .012, 3.2, (.5, 0, .8), .45, gravity=.55, radius=.12, power=2.4)
    b = T + .22; fx.glow(b, sun, 'FFFFFF', 1.3, .10, .8, 2.6, hold=2.6, grow=1); fx.glow(b, sun, '9A3CFF', 4.2, .12, .8, 1.35, hold=2.6, grow=1);
    fx.flash(b, sun + V((0, -.9, -.2)), '9A3CFF', 330, .08, .6, hold=2.7); [fx.ring(b + .15 * i, sun, (0, -1, 0), 'D8B0FF', .2, 3.4, .9, .02, .6, 'LINEAR') for i in range(4)]; fx.sparks(sun, 'dot', P, 420, b, 4.2, 1.1, .022, 1.3, spread=.9, radius=.3, gravity=.06, power=2.4); fx.save()

if __name__ == '__main__':
    for n in sys.argv[sys.argv.index('--') + 1:]: SPELLS[n]()
