"""Hair for the child characters: locks that follow simple guide curves.

new_child.py uses this when a child in children.json has a "hair" style. Every guide curve in the collection
"... hair guides" becomes one lock of hair. Move the curves by hand in Blender; this file only makes the first version.

Places on the head: `round` is the angle around the head (0 front, 90 the character's left, 180 back, -90 right);
`up` is the angle above the middle of the head (90 is the top); `off` is the distance from the skin. Lengths are in rig units.
"""
import bpy, random
from math import sin, cos, pi, radians, hypot
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree
MIDDLE = Vector((0, .02, 1.68))                # middle of the head
HAIRLINE = ((0, 50), (25, 47), (45, 38), (62, 22), (74, 2), (84, 22), (108, 24), (118, -8), (135, -34), (180, -42))
def between(table, x):
    x = max(table[0][0], min(table[-1][0], x))
    for (a, p), (b, q) in zip(table, table[1:]):
        if x <= b: return p + (q - p) * (x - a) / (b - a)
def way(round_, up): a, e = radians(round_), radians(up); return Vector((sin(a) * cos(e), -cos(a) * cos(e), sin(e)))

class Head:
    """The shape of the skull, without the ears."""
    def __init__(s, rig, body):
        m = rig.matrix_world.inverted() @ body.matrix_world; s.tree = BVHTree.FromPolygons([m @ v.co for v in body.data.vertices], [p.vertices[:] for p in body.data.polygons])
    def size(s, round_, up):
        side = abs((round_ + 180) % 360 - 180); up = max(-40, min(90, up)); hit = s.tree.ray_cast(MIDDLE, way(round_, up))[0]; r = (hit - MIDDLE).length if hit else .2
        return min(r, .185 + .035 * max(0, sin(radians(up)))) if 65 < side < 125 and up < 32 else r
    def at(s, round_, up, off=0): return MIDDLE + way(round_, up) * (s.size(round_, up) + off)

# ------------------------------------------------------------------ the two first styles
def harry(head, lock, r):
    """Short, black, messy; sticks up at the back; the fringe leaves part of the scar in view."""
    def flow(group, round_, ups, offs, width, drift=0, wild=5):
        n = len(ups); lock(group, [(head.at(round_ + drift * k / (n - 1) + (r.uniform(-wild, wild) if k else 0), u + (r.uniform(-wild, wild) * .7 if k else 0), o), 1) for k, (u, o) in enumerate(zip(ups, offs))], width * r.uniform(.88, 1.12))
    for k in range(11): a = 112 + k * 13.6; flow('Back', a, (12, -14, r.uniform(-44, -34)), (.006, .030, r.uniform(.020, .045)), .036, r.uniform(-14, 14), 6)
    for k in range(12): a = 104 + k * 13.8; flow('Back', a, (44, 16, r.uniform(-22, -8)), (.010, .042, r.uniform(.050, .080)), .040, r.uniform(-22, 22), 8)
    for side in (1, -1):
        for a, u in ((66, -8), (74, -14), (84, 0), (95, -2), (108, -10)): flow('Sides', side * a, (56, 32, u + r.uniform(-4, 4)), (.012, .042, r.uniform(.026, .046)), .034, side * r.uniform(-14, 6))
    for k in range(10): a = 98 + k * 18.2; flow('Back', a, (72, 46, r.uniform(8, 24)), (.014, .052, r.uniform(.075, .110)), .042, r.uniform(-26, 26), 9)
    for a, tip, drift, w in ((-68, 0, -6, .036), (-56, 8, -10, .036), (-44, 14, -14, .038), (-32, 11, -16, .036), (-20, 19, -20, .036), (-9, 15, -24, .034), (3, 27, -18, .028), (15, 25, 14, .030), (24, 14, 18, .036), (36, 17, 14, .036), (48, 9, 12, .036), (60, 3, 8, .034)):
        flow('Fringe', a, (80, 58, 38, tip), (.012, .054, .052, r.uniform(.022, .040)), w, drift, 4)
    for a, tip, drift in ((-50, 26, 26), (-26, 30, -28), (-6, 34, 30), (20, 30, -26), (42, 27, 24)): flow('Fringe', a, (84, 64, tip), (.020, .070, r.uniform(.060, .085)), .030, drift, 6)
    for a in (-84, -58, -34, -10, 14, 38, 62, 86): flow('Top', a, (86, 68, r.uniform(42, 54)), (.018, .064, r.uniform(.075, .105)), .038, r.uniform(-44, 44), 9)
    for a, u, o, w in ((128, 50, .100, .028), (146, 62, .135, .030), (160, 46, .120, .030), (172, 66, .155, .032), (186, 52, .135, .030), (200, 64, .125, .030), (214, 46, .115, .028), (230, 58, .105, .028)):       # sticking up at the back
        lock('Crown', [(head.at(a, u - 4, .010), 1), (head.at(a, u, .046), 1.15), (head.at(a + r.uniform(-16, 16), u + 3, o * .80), 1)], w * .92)

def hermione(head, lock, r):
    """A big loose cloud of chestnut curls to below the shoulders, parted on top, with stray curls at the cheeks."""
    # how far the hair stands from the middle line at each height, for the inner, middle and outer layer
    WIDE = (((1.90, .10), (1.80, .20), (1.68, .235), (1.50, .225), (1.30, .215), (1.05, .20)), ((1.93, .12), (1.82, .235), (1.68, .280), (1.50, .285), (1.30, .270), (1.05, .235)), ((1.955, .13), (1.84, .262), (1.68, .322), (1.50, .338), (1.30, .312), (1.05, .260)))
    def fall(group, layer, round_, end, width, start=80, wild=1.0, sweep=.70):
        table = sorted(WIDE[layer]); side = 1 if round_ > 0 else -1; back = max(0, (abs(round_) - 90) / 90)
        pts = [(head.at(round_ * .55 if abs(round_) < 90 else round_, start, .010 + .008 * layer), 1)]
        for z in ((1.84, 1.68, 1.48, 1.28, 1.10) if end < 1.2 else (1.84, 1.66, 1.45)):
            if z < end + .06: break
            pts.append((z, r.uniform(-4, 4) * wild))
        pts.append((end, r.uniform(-8, 8) * wild)); out = [pts[0]]
        for z, d in pts[1:]:
            q = between(table, z) * r.uniform(.97, 1.04); a = radians((round_ + d) * (sweep if z > 1.8 and abs(round_) < 90 else 1)); out.append((Vector((sin(a) * q * 1.02, MIDDLE.y - cos(a) * q * (.86 if abs(round_) < 90 else .92) + .02 * back, z)), 1))
        lock(group, out, width * r.uniform(.9, 1.12))
    for layer, count, end in ((0, 19, 1.20), (1, 22, 1.17), (2, 23, 1.22)):
        for k in range(count):
            a = -180 + 360 * (k + .5 * (layer % 2)) / count
            if abs(a) < 74: continue
            short = max(0, (105 - abs(a)) / 50)
            fall(('Under', 'Middle', 'Outer')[layer], layer, a, end + .10 * short + r.uniform(-.06, .06), .043)
    for side in (1, -1):                       # framing the face
        for a, end, w in ((62, 1.42, .034), (68, 1.32, .038), (74, 1.27, .040)): fall('Front', 1, side * a, end, w, 78, sweep=.60)
        for a, u in ((1, 51), (3, 56), (5, 62)):   # sideways from the parting, over the edge of the forehead
            lock('Hairline', [(head.at(side * -a, u, .010), 1), (head.at(side * (a + 14), u - 1, .014), 1), (head.at(side * (a + 32), u - 8, .026), 1), (head.at(side * (a + 48), 28, .048), 1), (head.at(side * (a + 58), 6, .070), 1)], .036)
        for a in (3, 13, 23, 34): lock('Hairline', [(head.at(side * a, 47, .001), .7), (head.at(side * (a + 8), 60, .026), 1), (head.at(side * (a + 26), 54, .046), 1), (head.at(side * (a + 44), 34, .064), 1), (head.at(side * (a + 50), 12, .080), 1)], .038)
        for a, z in ((33, 1.60), (41, 1.52)):      # stray curls
            lock('Stray curls', [(head.at(side * 10, 74, .020), 1), (head.at(side * 27, 50, .040), 1), (head.at(side * a, 22, .030), 1), (head.at(side * (a + 13), (z - 1.68) * 200, .030), .8)], .022)
        for k in range(5): a = 14 + 34 * k; lock('Top', [(head.at(side * 4, 88 - 6 * k * .3, .020), 1), (head.at(side * (a + 14), 66, .046 + .016 * min(1, k)), 1), (head.at(side * (a + 24 + 8 * (k == 0)), 40, .060 + .012 * min(1, k)), 1), (head.at(side * (a + 28), 14, .085), 1)], .040)
        for a in (80, 112, 146, 172):              # flyaways
            lock('Stray curls', [(head.at(side * a, 60, .06), 1), (head.at(side * a, 34, .105), 1), (head.at(side * (a + r.uniform(-10, 10)), r.uniform(4, 20), .150), 1), (head.at(side * a, r.uniform(-28, -10), .170), .8)], .018)
# ------------------------------------------------------------------ building blocks for the other styles
def fits(table, a): return between(table, a if table[0][0] < 0 else abs(a))
def dome(head, lock, r, lift, width, part=None, wild=6, low=48):
    """Rounds off the top of the head, from the crown or along the parting."""
    for i in range(12):
        a = -180 + 30 * i + r.uniform(-wild, wild)
        if part is None: lock('Top', [(head.at(a, 88, lift * 1.6 + .012), 1), (head.at(a, 74, lift * 1.65), 1.1), (head.at(a, low + r.uniform(-wild, wild), lift * 1.35), 1)], width * 1.15)
        elif abs((a - part + 180) % 360 - 180) > 55: lock('Top', [(head.at(part, 80, lift * .55), 1), (head.at(a, 78, lift * 1.15), 1.1), (head.at(a, 64, lift * 1.45), 1.1), (head.at(a, low - 6 + r.uniform(-wild, wild), lift * 1.3), 1)], width * 1.15)
def short(head, lock, r, tips, part=None, width=.040, wild=4, lift=.045, tip_off=.024, layers=((1, 1), (.66, 1.25), (.36, 1.5)), count=22, crown=0):
    """Short hair. tips: how far down it reaches at each angle around the head, as (round, up). part: angle of the parting, or None."""
    for n, (k, puff) in enumerate(layers):
        for i in range(count):
            a = -180 + 360 * (i + .5 * (n % 2)) / count; tip = fits(tips, a); tip += (76 - tip) * (1 - k) + r.uniform(-wild, wild); j = lambda: r.uniform(-wild, wild)
            if part is None or abs(a - part) > 125: pts = [(a, 85, .010), (a + j(), tip + (85 - tip) * .62, lift * puff * .9), (a + j(), tip + (85 - tip) * .28, lift * puff), (a + 2 * j(), tip, tip_off * puff)]
            else:
                t = abs(a - part) / 125; top = 54 + 32 * t; pts = [(part, top, .008), (part + (a - part) * (.5 + .5 * t ** 2), max(tip + 6, top - (top - tip) * .22 + 6), lift * puff * .8), (part + (a - part) * (.86 + .14 * t), tip + (top - tip) * .42, lift * puff), (a + j(), tip, tip_off * puff)]
            lock('Fringe' if abs(a) < 60 else 'Sides' if abs(a) < 120 else 'Back', [(head.at(*p), 1) for p in pts], width * r.uniform(.88, 1.12))
    dome(head, lock, r, lift, width, part, wild)
    for i in range(crown): a = 180 + (i - (crown - 1) / 2) * 46 + r.uniform(-9, 9); u = 60 + 11 * (i % 2) + r.uniform(-5, 5); lock('Crown', [(head.at(a, u, .020), 1), (head.at(a, u, .068), 1), (head.at(a + r.uniform(-18, 18), u - 7, .100 + r.uniform(0, .025)), 1)], .030)
def cropped(head, lock, r, long=12, stand=.02, width=.026, step=11, hairline=HAIRLINE, wild=6):
    """Very short hair all over. long: length along the skin in degrees; stand: how far the tips stand off the skin."""
    up = 86
    while up > -44:
        n = max(3, round(360 * max(.12, cos(radians(up))) / (step * 1.15)))
        turn = r.random()
        for i in range(n):
            a = (360 * (i + turn + r.uniform(-.3, .3)) / n) % 360 - 180
            if up < fits(hairline, a) + 1: continue
            group = 'Top' if up > 48 else 'Front' if abs(a) < 60 else 'Sides' if abs(a) < 125 else 'Back'; b = a + r.uniform(-wild, wild)
            lock(group, [(head.at(a, up + long * .4, .001), 1), (head.at((a + b) / 2, up, stand * .7 + .006), 1.2), (head.at(b, up - long * .6, stand), 1)], width * r.uniform(.9, 1.1))
        up -= step
    n = round(360 / step * 1.1)                # one row along the hairline itself
    for i in range(n): a = -180 + 360 * i / n; u = fits(hairline, a); lock('Hairline', [(head.at(a, u + long * .5 + 3, .002), 1), (head.at(a, u + 3, stand * .45 + .006), 1.2), (head.at(a + r.uniform(-wild, wild), u - long * .35, stand * .7), 1)], width)
def fringe(head, lock, r, tip=14, spread=56, width=.036, wild=3, sweep=0, off=.022, count=11):
    for n in range(2):
        for i in range(count - n): a = -spread + 2 * spread * (i + .5 * n) / (count - 1); lock('Fringe', [(head.at(a * .9, 84, .026), 1), (head.at(a, 62, .030 + .006 * n), 1), (head.at(a + sweep * .5, 38, .032 + .006 * n), 1), (head.at(a + sweep + r.uniform(-wild, wild), tip + 7 * n + abs(a) * -.10 + r.uniform(-wild, wild), off + .006 * n), 1)], width)
def parting(head, lock, r, part, width=.038, low=4, off=.040):
    """The front hair, drawn from the parting to both sides of the face."""
    for side in (1, -1):
        for i, up in enumerate((50, 55, 61, 68, 76)): lock('Front', [(head.at(part - side * 2, up, .008), 1), (head.at(part + (side * 34 - part) * .55, up + 1, off * .55), 1), (head.at(side * (46 + 3 * i), min(up, 40 + 3 * i), off * .9), 1), (head.at(side * (68 + 4 * i), 22, off), 1), (head.at(side * (80 + 5 * i), low + r.uniform(-4, 4), off * .95), 1)], width)
def long(head, lock, r, part=0, end=1.15, volume=1.0, width=.044, wild=3, face=68, count=22, layers=2, ragged=.03, inward=0, front_end=None):
    """Loose hair. end: height of the tips (1.39 is the collar, 1.15 the middle of the back). volume: 1 lies close, 2 is full."""
    for n in range(layers):
        for i in range(count):
            a = -180 + 360 * (i + .5 * (n % 2)) / count; side = 1 if a > 0 else -1; far = abs(a)
            if far < face: continue
            v = volume * (.030 + .020 * n); t = min(1, (far - face) / 60); low = far if far > 118 else 66 + (far - face) * .5 if far < 94 else 112 + (far - 94) * .3          # hair at the shoulder goes in front of it or behind it
            pts = [head.at(part + (a - part) * .12 if far < 118 else a, 64 + 20 * t, .010)] + [head.at(part + (a - part) * .7 if far < 118 else a, 52, .018 + v * .7), head.at(a, 22, .014 + v)]
            last = (end if front_end is None or low > 100 else front_end) + r.uniform(-ragged, ragged) + (.04 if n else 0)
            for z in (1.66, 1.50, 1.34, 1.18, 1.02):
                if z < last + .05: break
                k = min(1, max(0, (1.52 - z) / .3)); b = radians(side * (far + (low - far) * k) + r.uniform(-wild, wild)); q = .200 + v * (1 + .25 * k); pts.append(Vector((sin(b) * q, MIDDLE.y - cos(b) * q, z)))
            b = radians(side * low + r.uniform(-wild, wild)); q = .200 + v * 1.2 - inward; pts.append(Vector((sin(b) * q, MIDDLE.y - cos(b) * q, last)))
            lock('Front' if far < 92 else 'Sides' if far < 125 else 'Back', [(p, 1) for p in pts], width * r.uniform(.92, 1.08))
def tied(head, lock, r, ties, part=None, width=.034, step=11, off=.012):
    """Hair combed flat to one tie, or to one on each side. ties: (round, up) of each."""
    ends = [head.at(a, u, .012) for a, u in ties]; dirs = [(e - MIDDLE).normalized() for e in ends]
    def comb(start, k, w=1):
        d = (start - MIDDLE).normalized(); pts = [(start, 1)]
        for t in (.3, .62, .86):
            q = d.lerp(dirs[k], t).normalized(); hit = head.tree.ray_cast(MIDDLE, q)[0]; pts.append((MIDDLE + q * (min((hit - MIDDLE).length, .235) + off * (1 + .5 * t)), 1))
        lock('Combed', pts + [(ends[k] + dirs[k] * .008, .8)], width * w, True)
    n = round(360 / step)
    for i in range(n):
        a = -180 + 360 * (i + .5) / n; start = head.at(a, between(HAIRLINE, abs(a)) + 1, .002)
        comb(start, 0 if len(ties) == 1 else (0 if a * ties[0][0] > 0 else 1))
    line = [(part or 0, u) for u in (54, 64, 74, 84)] + ([(180, u) for u in (80, 66, 52, 38, 24, 10, -4, -18, -30)] if len(ties) == 2 else [])
    for a, u in line:
        for k in range(len(ties)): comb(head.at(a + (3 if a < 90 else -3) * (1 if ties[k][0] > 0 else -1) * (len(ties) > 1), u, .003), k, 1.15)
    if len(ties) == 1:
        for a in (-80, -45, 45, 80, 120, -120): comb(head.at(a, 62, .004), 0, 1.2)
def along_path(path, t):                       # a smooth walk through the points of a path
    t = max(0, min(.9999, t)) * (len(path) - 1); i = int(t); u = t - i; p = [Vector(path[max(0, min(len(path) - 1, i + k))]) for k in (-1, 0, 1, 2)]
    return .5 * (2 * p[1] + (p[2] - p[0]) * u + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * u * u + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * u ** 3)
def plait(lock, path, thick=.026, turns=4.5, width=.030, across=(1, 0, 0)):
    """Three strands woven around a path."""
    n = round(turns * 8); X = Vector(across).normalized()
    for s in range(3):
        pts = []
        for i in range(n + 1):
            t = i / n; f = 2 * pi * (turns * t + s / 3); c = along_path(path, t); d = (along_path(path, t + .02) - along_path(path, t - .02)).normalized(); out = d.cross(X).normalized(); k = thick * (1 - .45 * t); pts.append((c + X * sin(f) * k + out * sin(2 * f) * k * .55, 1))
        lock('Plait', pts, width)
def tail(lock, r, path, count=9, spread=.05, width=.036, name='Tail'):
    """A bunch of loose locks from one tie."""
    for i in range(count):
        f = 2 * pi * i / count; o = Vector((cos(f), sin(f) * .8, 0)) * spread * r.uniform(.7, 1.1); n = 5; cut = r.uniform(.86, 1)
        lock(name, [(along_path(path, cut * k / n) + o * sin(pi * min(.62, k / n * .8)) * (.25 + .75 * min(1, k / 2)), 1) for k in range(n + 1)], width * r.uniform(.9, 1.1))

# ------------------------------------------------------------------ the other pupils of the Chapter 78 battle
NAPE = [(0, .205, 1.60), (0, .245, 1.47), (0, .262, 1.32), (0, .262, 1.16), (0, .255, 1.02)]
def one_plait_back(head, lock, r): tied(head, lock, r, [(180, -22)]); fringe(head, lock, r, 24, 50, .032, 3, 0, .020, 9); plait(lock, NAPE, .032, 5, .036)
def plait_over_shoulder(head, lock, r):
    tied(head, lock, r, [(142, -26)], part=-14); parting(head, lock, r, -14, .032, 8, .026)
    plait(lock, [(.115, .165, 1.585), (.175, .12, 1.48), (.185, -.02, 1.405), (.155, -.165, 1.30), (.135, -.205, 1.14), (.13, -.205, .98)], .029, 5.5, .033, (.8, .6, 0))
def pigtails(head, lock, r):
    tied(head, lock, r, [(112, -12), (-112, -12)], part=0); fringe(head, lock, r, 24, 46, .032, 3, 0, .020, 9)
    for s in (1, -1): tail(lock, r, [(s * .185, .085, 1.635), (s * .245, .09, 1.60), (s * .268, .06, 1.48), (s * .262, .02, 1.34), (s * .25, -.01, 1.22)], 9, .040, .038)
def little_bunches(head, lock, r):
    tied(head, lock, r, [(125, 38), (-125, 38)], part=0); fringe(head, lock, r, 18, 52, .034, 4, 8)
    for s in (1, -1): tail(lock, r, [(s * .15, .125, 1.815), (s * .215, .165, 1.86), (s * .275, .185, 1.80), (s * .295, .18, 1.70)], 9, .040, .032)
def high_ponytail(head, lock, r):
    tied(head, lock, r, [(180, 46)]); fringe(head, lock, r, 20, 60, .030, 4, 16, .024, 10)
    tail(lock, r, [(0, .185, 1.84), (0, .27, 1.89), (0, .345, 1.80), (0, .355, 1.62), (0, .335, 1.44), (0, .32, 1.30)], 12, .055, .044)
def parted_long(head, lock, r, part=0, **more): dome(head, lock, r, .018 + .012 * more.get('volume', 1), .044, part, 3); parting(head, lock, r, part); long(head, lock, r, part, **more)
def fringed_long(head, lock, r, tip=14, sweep=0, **more): dome(head, lock, r, .038, .044, None, 2); fringe(head, lock, r, tip, 60, .036, 2, sweep, .024, 12); long(head, lock, r, 0, **more)
def curly_puff(head, lock, r):
    short(head, lock, r, ((0, 26), (45, 18), (70, -4), (110, -22), (180, -40)), None, .036, 6, .070, .062, ((1, 1), (.75, 1.35), (.5, 1.6), (.25, 1.7)), 20)

LOW = ((0, 37), (30, 34), (50, 27), (64, 16), (74, 2), (84, 22), (108, 24), (118, -8), (135, -34), (180, -42))
def style(make, seed, sliders={}, hairline=HAIRLINE, **options): return dict(make=make, seed=seed, sliders=sliders, hairline=hairline, options=options)
STYLES = {
    'Harry': style(harry, 7), 'Hermione': style(hermione, 11, {'Curl': .022, 'Curl size': .15, 'Clearance': .035}),
    # Chaos Legion
    'Neville': style(short, 21, tips=((0, 20), (40, 14), (70, -4), (110, -18), (180, -38)), part=None, wild=4, lift=.050, count=22),
    'Nott': style(short, 22, tips=((-180, -44), (-110, -26), (-72, -14), (-45, 6), (0, 16), (30, 26), (60, 4), (80, -14), (110, -26), (180, -44)), part=26, wild=3, lift=.030, tip_off=.018, width=.034, count=26),
    'Zabini': style(cropped, 23, long=15, stand=.012, width=.030, step=10, wild=3),
    'Tracey': style(fringed_long, 24, {'Clearance': .02}, tip=12, end=1.43, volume=1.35, inward=.045, ragged=.012, wild=2),
    'Tess': style(little_bunches, 25), 'Shannon': style(parted_long, 26, {'Curl': .010, 'Curl size': .24, 'Clearance': .025}, part=-22, end=1.40, volume=1.6, ragged=.04),
    'Gingersnap': style(curly_puff, 27, {'Curl': .020, 'Curl size': .10}), 'Ellie': style(high_ponytail, 28, {'Curl': .006, 'Curl size': .22}),
    'Nita': style(parted_long, 29, {'Curl': .018, 'Curl size': .13, 'Clearance': .03}, part=0, end=1.32, volume=2.1, ragged=.05, layers=3, count=20),
    'Adam': style(short, 30, tips=((0, 34), (45, 26), (70, 0), (110, -12), (180, -34)), part=None, wild=8, lift=.055, tip_off=.045, width=.034, count=22, crown=3),
    # Dragon Army
    'Draco': style(short, 31, tips=((-180, -38), (-110, -16), (-72, -8), (-45, 8), (-15, 21), (12, 36), (30, 47), (46, 30), (62, 8), (80, -8), (110, -16), (180, -38)), part=32, wild=1.5, lift=.034, tip_off=.014, width=.034, layers=((1, 1), (.80, 1.25)), count=30),
    'Padma': style(parted_long, 32, {'Clearance': .04}, part=0, end=1.02, volume=1.0, wild=1.5, ragged=.02),
    'Crabbe': style(short, 33, tips=((0, 15), (55, 11), (75, 6), (110, 2), (135, -6), (180, -14)), part=None, wild=1, lift=.052, tip_off=.036, width=.044, layers=((1, 1), (.85, 1.2), (.5, 1.25)), count=26),
    'Goyle': style(cropped, 34, hairline=LOW, long=17, stand=.044, width=.017, step=8, wild=9),
    'Dean': style(cropped, 35, {'Curl': .010, 'Curl size': .05}, long=14, stand=.046, width=.028, step=10, wild=10),
    'Dylan': style(short, 36, tips=((-180, -34), (-110, -10), (-70, 2), (-30, 30), (0, 30), (45, 18), (70, 2), (110, -10), (180, -34)), part=-36, wild=5, lift=.050, tip_off=.030, count=22),
    'Raymond': style(short, 37, {'Curl': .012, 'Curl size': .12}, tips=((0, 26), (45, 20), (70, -2), (110, -16), (180, -36)), part=None, wild=6, lift=.052, tip_off=.040, width=.036, count=20),
    # Sunshine Regiment
    'Susan': style(one_plait_back, 41, {'Clearance': .035}), 'Hannah': style(pigtails, 42, {'Clearance': .02}), 'Parvati': style(plait_over_shoulder, 43, {'Clearance': .02}),
    'Daphne': style(parted_long, 44, {'Clearance': .04}, part=24, end=1.10, volume=1.25, wild=2, ragged=.03),
    'Lavender': style(parted_long, 45, {'Curl': .014, 'Curl size': .22, 'Clearance': .03}, part=-10, end=1.20, volume=1.7, ragged=.05),
    'Anthony': style(short, 46, {'Curl': .008, 'Curl size': .16}, tips=((-180, -40), (-110, -18), (-70, -4), (-40, 18), (0, 22), (45, 22), (70, -2), (110, -18), (180, -40)), part=-28, wild=4, lift=.048, count=22),
    'Ernie': style(short, 47, tips=((-180, -32), (-110, -8), (-72, 4), (-50, 26), (0, 40), (25, 46), (38, 46), (55, 18), (75, 2), (110, -8), (180, -32)), part=38, wild=1.5, lift=.040, tip_off=.018, count=24),
    'Seamus': style(short, 48, tips=((0, 30), (45, 24), (70, 2), (110, -8), (180, -30)), part=None, wild=9, lift=.046, tip_off=.050, width=.032, count=24, crown=3),
    'Ron': style(short, 49, tips=((0, 15), (35, 11), (70, -10), (110, -24), (180, -42)), part=None, wild=6, lift=.044, tip_off=.026, width=.038, count=24)}

# ------------------------------------------------------------------ the part that turns guides into hair
SLIDERS = [  # name, start, low, high, help, kind
    ('Swing back', 0, -1, 1, 'Hair falls back; minus is forward'), ('Swing side', 0, -1, 1, "Hair falls to the character's left; minus is right"),
    ('Wind', 0, 0, 1, 'Hair flutters by itself'), ('Wind frames', 24, 4, 240, 'Frames in one flutter. Use the cycle length, or a number it can be divided by'),
    ('Curl', 0, 0, .06, 'How far the locks curl'), ('Curl size', .12, .04, .5, 'Length of one turn of a curl'),
    ('Lock width', 1, .3, 2, 'Thin to thick locks'), ('Clearance', .012, 0, .1, 'Space kept between the hair and the shirt')]
def grow():
    """Geometry nodes: every curve in the collection becomes a tapered lock."""
    t = bpy.data.node_groups.new('Hair locks', 'GeometryNodeTree'); t.is_modifier = True; N, L = t.nodes, t.links; face = t.interface
    face.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); face.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ids = {}
    for n, kind in (('Guides', 'Collection'), ('Keep out of', 'Object'), ('Material', 'Material')): ids[n] = face.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + kind).identifier
    for n, start, low, high, tip in SLIDERS: q = face.new_socket(n, in_out='INPUT', socket_type='NodeSocketFloat'); q.default_value, q.min_value, q.max_value, q.description = start, low, high, tip; ids[n] = q.identifier
    gi, go = N.new('NodeGroupInput'), N.new('NodeGroupOutput'); I = lambda n: gi.outputs[n]
    def node(kind, *values, out=0, **settings):
        n = N.new(kind)
        for k, v in settings.items(): setattr(n, k, v)
        slots = [i for i in n.inputs if i.enabled]
        for i, v in zip(slots, values): put(i, v)
        outs = [o for o in n.outputs if o.enabled]; return outs[out] if isinstance(out, int) else next(o for o in outs if o.name == out)
    def put(i, v):
        if v is None: return
        if isinstance(v, bpy.types.NodeSocket): L.new(v, i)
        else: i.default_value = v
    def m(op, a, b=None, c=None): return node('ShaderNodeMath', a, b, c, operation=op)
    def vec(op, a, b=None): return node('ShaderNodeVectorMath', a, b, operation=op)
    def scale(a, k): n = N.new('ShaderNodeVectorMath'); n.operation = 'SCALE'; put(n.inputs[0], a); put(n.inputs['Scale'], k); return n.outputs[0]
    def ramp(x, a, b, c, d): n = N.new('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; [put(n.inputs[k], v) for k, v in zip(('Value', 'From Min', 'From Max', 'To Min', 'To Max'), (x, a, b, c, d))]; return n.outputs['Result']
    def keep(geo, value, kind='FLOAT'):        # remember a value on every point
        n = N.new('GeometryNodeCaptureAttribute'); n.capture_items.new(kind, 'Value'); L.new(geo, n.inputs[0]); L.new(value, n.inputs['Value']); return n.outputs[0], n.outputs['Value']
    def shift(geo, position=None, offset=None): n = N.new('GeometryNodeSetPosition'); L.new(geo, n.inputs['Geometry']); position and L.new(position, n.inputs['Position']); offset and L.new(offset, n.inputs['Offset']); return n.outputs[0]
    pos = node('GeometryNodeInputPosition')
    ci = N.new('GeometryNodeCollectionInfo'); ci.transform_space = 'RELATIVE'; L.new(I('Guides'), ci.inputs['Collection']); g = node('GeometryNodeRealizeInstances', ci.outputs[0])
    g, held = keep(g, m('MINIMUM', m('ABSOLUTE', node('GeometryNodeInputCurveTilt')), 1.0)); n = N.new('GeometryNodeSetCurveTilt'); L.new(g, n.inputs[0]); n.inputs['Tilt'].default_value = 0; g = n.outputs[0]; free = m('SUBTRACT', 1.0, held)
    rs = N.new('GeometryNodeResampleCurve'); L.new(g, rs.inputs['Curve']); fit = N.new('ShaderNodeClamp'); L.new(m('DIVIDE', node('GeometryNodeSplineLength', out='Length'), .017), fit.inputs[0]); fit.inputs[1].default_value = 12; fit.inputs[2].default_value = 90; L.new(fit.outputs[0], rs.inputs['Count']); g = rs.outputs[0]
    g, along = keep(g, node('GeometryNodeSplineParameter', out='Factor')); g, long = keep(g, node('GeometryNodeSplineLength', out='Length'))
    curve = node('GeometryNodeCurveOfPoint', out='Curve Index'); g, which = keep(g, curve)
    pc = N.new('GeometryNodePointsOfCurve'); L.new(which, pc.inputs['Curve Index']); at = N.new('GeometryNodeFieldAtIndex'); at.data_type = 'FLOAT_VECTOR'; at.domain = 'POINT'; L.new(pc.outputs['Point Index'], at.inputs['Index']); L.new(pos, next(i for i in at.inputs if i.name == 'Value' and i.enabled)); g, root = keep(g, next(o for o in at.outputs if o.enabled), 'VECTOR')
    def chance(low, high, seed): n = N.new('FunctionNodeRandomValue'); n.data_type = 'FLOAT'; q = [i for i in n.inputs if i.enabled]; put(q[0], low); put(q[1], high); put(next(i for i in q if i.name == 'ID'), which); put(next(i for i in q if i.name == 'Seed'), seed); return next(o for o in n.outputs if o.enabled)
    # swing and wind: turn each lock about its own root, more toward the tip
    reach = m('MULTIPLY', m('MULTIPLY', m('POWER', along, 1.4), ramp(long, .12, .55, .35, 1.0)), free); clock = m('MULTIPLY', m('DIVIDE', node('GeometryNodeInputSceneTime', out='Frame'), I('Wind frames')), 2 * pi)
    flutter = lambda seed, k: m('MULTIPLY', m('SINE', m('SUBTRACT', m('MULTIPLY_ADD', clock, k, chance(0, 1.6, seed)), m('MULTIPLY', along, 2.4))), m('MULTIPLY', I('Wind'), .22))
    for axis, slider, sign, seed, k in (('X_AXIS', 'Swing back', 1.0, 3, 1), ('Y_AXIS', 'Swing side', -1.0, 5, 1)):
        angle = m('MULTIPLY', m('ADD', m('MULTIPLY', I(slider), sign), flutter(seed, k)), reach)
        n = N.new('ShaderNodeVectorRotate'); n.rotation_type = axis; L.new(pos, n.inputs['Vector']); L.new(root, n.inputs['Center']); L.new(angle, n.inputs['Angle']); g = shift(g, n.outputs[0])
    # stay outside the shirt
    oi = N.new('GeometryNodeObjectInfo'); oi.transform_space = 'RELATIVE'; L.new(I('Keep out of'), oi.inputs['Object'])
    def stay_out(geo, space):
        near = N.new('GeometryNodeProximity'); near.target_element = 'FACES'; L.new(oi.outputs['Geometry'], near.inputs[0])
        sn = N.new('GeometryNodeSampleNearestSurface'); sn.data_type = 'FLOAT_VECTOR'; L.new(oi.outputs['Geometry'], sn.inputs[0]); L.new(node('GeometryNodeInputNormal'), next(i for i in sn.inputs if i.enabled and i.name == 'Value')); out = next(o for o in sn.outputs if o.enabled and o.name == 'Value')
        depth = m('SUBTRACT', space, node('ShaderNodeVectorMath', vec('SUBTRACT', pos, near.outputs['Position']), out, operation='DOT_PRODUCT', out='Value'))
        return shift(geo, None, scale(out, m('MULTIPLY', m('MULTIPLY', m('MULTIPLY', m('MAXIMUM', depth, 0.0), ramp(near.outputs['Distance'], .14, .22, 1.0, 0.0)), ramp(along, .15, .4, 0.0, 1.0)), free)))
    g = stay_out(g, I('Clearance'))
    # curls, wound around the guide
    flat = vec('MULTIPLY', vec('SUBTRACT', pos, tuple(MIDDLE)), (1, 1, 0)); hang = m('MAXIMUM', node('ShaderNodeSeparateXYZ', vec('SUBTRACT', pos, tuple(MIDDLE)), out='Z'), 0.0)
    outward = vec('NORMALIZE', vec('ADD', flat, node('ShaderNodeCombineXYZ', 0.0, 0.0, hang))); g, outward = keep(g, outward, 'VECTOR')
    across = vec('NORMALIZE', vec('CROSS_PRODUCT', node('GeometryNodeInputTangent'), outward)); g, across = keep(g, across, 'VECTOR')
    turn = m('ADD', m('MULTIPLY', m('DIVIDE', m('MULTIPLY', along, long), m('MULTIPLY', I('Curl size'), chance(.8, 1.25, 8))), 2 * pi), chance(0.0, 2 * pi, 9)); size = m('MULTIPLY', m('MULTIPLY', m('MULTIPLY', I('Curl'), free), chance(.7, 1.3, 10)), ramp(along, .12, .5, 0.0, 1.0))
    g = shift(g, None, vec('ADD', scale(outward, m('MULTIPLY', m('COSINE', turn), size)), scale(across, m('MULTIPLY', m('SINE', turn), size))))
    g = stay_out(g, m('MULTIPLY', I('Clearance'), .5)); g = stay_out(g, m('MULTIPLY', I('Clearance'), .5))      # again: a curl or a push from one side can end up in the other
    # thickness: a little narrow at the root, pointed at the tip
    n = N.new('GeometryNodeSetCurveNormal'); L.new(g, n.inputs[0])
    for i in n.inputs:
        if i.name == 'Mode': i.default_value = 'Free'
    if hasattr(n, 'mode'): n.mode = 'FREE'
    L.new(outward, n.inputs['Normal']); g = n.outputs[0]
    fc = N.new('ShaderNodeFloatCurve'); L.new(along, fc.inputs['Value']); c = fc.mapping.curves[0]; c.points[0].location = (0, .55); c.points[1].location = (1, .02)
    for x, y in ((.25, .95), (.55, 1), (.82, .62)): c.points.new(x, y)
    fc.mapping.update(); thick = m('MULTIPLY', m('MULTIPLY', fc.outputs[0], node('GeometryNodeInputRadius')), I('Lock width'))
    # a band of shine across each lock, on the parts that face up
    place = m('ADD', along, chance(-.07, .07, 12)); band = m('SUBTRACT', 1.0, m('DIVIDE', m('ABSOLUTE', m('SUBTRACT', place, .33)), m('DIVIDE', chance(.022, .044, 13), long)))
    sa = N.new('GeometryNodeStoreNamedAttribute'); L.new(g, sa.inputs['Geometry']); sa.inputs['Name'].default_value = 'Hair shine'; L.new(m('MULTIPLY', m('MULTIPLY', band, free), ramp(long, .10, .18, 0.0, 1.0)), sa.inputs['Value']); g = sa.outputs[0]
    ring = N.new('GeometryNodeCurvePrimitiveCircle'); ring.inputs['Resolution'].default_value = 8; next(i for i in ring.inputs if i.name == 'Radius' and i.enabled).default_value = 1
    tf = N.new('GeometryNodeTransform'); L.new(ring.outputs[0], tf.inputs['Geometry']); tf.inputs['Scale'].default_value = (.42, 1, 1)
    cm = N.new('GeometryNodeCurveToMesh'); L.new(g, cm.inputs['Curve']); L.new(tf.outputs[0], cm.inputs['Profile Curve']); cm.inputs['Fill Caps'].default_value = True
    if 'Scale' in cm.inputs: L.new(thick, cm.inputs['Scale'])
    else: raise RuntimeError('This Blender has no Scale on Curve to Mesh')
    mt = N.new('GeometryNodeSetMaterial'); L.new(cm.outputs[0], mt.inputs['Geometry']); L.new(I('Material'), mt.inputs['Material'])
    j = N.new('GeometryNodeJoinGeometry'); L.new(mt.outputs[0], j.inputs[0]); L.new(gi.outputs['Geometry'], j.inputs[0]); s = N.new('GeometryNodeSetShadeSmooth'); L.new(j.outputs[0], s.inputs[0]); L.new(s.outputs[0], go.inputs[0]); return t, ids

def shine(mat):                                # a lighter colour where the locks catch the light
    t = mat.node_tree; N, L = t.nodes, t.links; e = N['Emission']; old = e.inputs[0].links[0].from_socket
    a = N.new('ShaderNodeAttribute'); a.attribute_name = 'Hair shine'; lit = N['Math.001'].outputs[0]; c = N.new('ShaderNodeMath'); c.operation = 'GREATER_THAN'; L.new(a.outputs['Fac'], c.inputs[0]); c.inputs[1].default_value = .5
    k = N.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; L.new(c.outputs[0], k.inputs[0]); L.new(lit, k.inputs[1]); x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.name = x.label = 'Shine'; L.new(k.outputs[0], x.inputs[0]); L.new(old, x.inputs[6]); x.inputs[7].default_value = (.5, .5, .5, 1); L.new(x.outputs[2], e.inputs[0])
def on_head(o, rig):                           # follow the head; the object's own space is the rig in its rest pose
    b = rig.data.bones['head']; o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
def control(rig):                              # a green shape above the head that holds the sliders
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT'); e = rig.data.edit_bones.new('hair'); f = rig.data.edit_bones['face']
    e.head = Vector((.33, 0, 1.86)); e.tail = e.head + (f.tail - f.head); e.roll = f.roll; e.parent = rig.data.edit_bones['head']; e.use_deform = False; bpy.ops.object.mode_set(mode='OBJECT')
    p, f, b = rig.pose.bones['hair'], rig.pose.bones['face'], rig.data.bones['hair']; rig.data.collections_all['Face and eyes'].assign(b)
    p.custom_shape = bpy.data.objects['Control ball']; p.custom_shape_scale_xyz = Vector((.045,) * 3) / b.length if p.use_custom_shape_bone_size else Vector((.045,) * 3); p.custom_shape_wire_width = 3
    p.color.palette = f.color.palette; b.color.palette = rig.data.bones['face'].color.palette
    for q, w in ((p.color, f.color), (b.color, rig.data.bones['face'].color)):
        if w.palette == 'CUSTOM': q.custom.normal, q.custom.select, q.custom.active = w.custom.normal, w.custom.select, w.custom.active
    b.show_wire = rig.data.bones['face'].show_wire; p.rotation_mode = 'XYZ'; p.lock_location = p.lock_rotation = p.lock_scale = (True,) * 3; return p
def prepare(rig, home):
    """Put the shared part of the hair in the base: the tool, the material, the sliders and the shirt shape that hair stays outside of."""
    mat = bpy.data.materials['Boots'].copy(); mat.name = 'Hair'; shine(mat); mat.use_fake_user = True
    tree, ids = grow(); tree.use_fake_user = True
    keep = bpy.data.objects['Shirt'].copy(); keep.name = 'Hair keep-out'; home.objects.link(keep); keep.display_type = 'WIRE'; keep.hide_select = True
    for m in keep.modifiers[:]:
        if m.type != 'ARMATURE': keep.modifiers.remove(m)
    keep.driver_remove('hide_viewport'); keep.driver_remove('hide_render'); keep.hide_render = True; keep.hide_viewport = False
    p = control(rig)
    for n, start, low, high, tip in SLIDERS:
        p[n] = float(start); p.id_properties_ui(n).update(min=low, max=high, soft_min=low, soft_max=high, default=float(start), description=tip); p.property_overridable_library_set(f'["{n}"]', True)
    return mat
def build(style, home, rig, body, keep, tree, mat, ink):
    """Give the open child a hairstyle. The guides and the cap are the child's own; everything else is shared."""
    plan = STYLES[style]; head = Head(rig, body); r = random.Random(plan['seed']); guides = bpy.data.collections.new('Hair guides'); home.children.link(guides); groups = {}
    def lock(group, points, width, hold=False): groups.setdefault(group, []).append((points, width, hold))
    plan['make'](head, lock, r, **plan['options'])
    for group, locks in groups.items():
        d = bpy.data.curves.new('Hair ' + group.lower(), 'CURVE'); d.dimensions = '3D'; d.resolution_u = 8; o = bpy.data.objects.new('Hair ' + group.lower(), d); guides.objects.link(o); on_head(o, rig); o.show_in_front = True; o.hide_render = True
        for points, width, hold in locks:
            s = d.splines.new('BEZIER'); s.bezier_points.add(len(points) - 1)
            for q, (co, k) in zip(s.bezier_points, points): q.co = co; q.handle_left_type = q.handle_right_type = 'AUTO'; q.radius = width * k; q.tilt = float(hold)        # tilt 1 (57 degrees) holds a lock to the head
    # the cap: the hair colour on the scalp itself
    V, F, rows, cols = [], [], 9, 72
    for k in range(cols):
        a = -180 + 360 * k / cols; low = between(plan['hairline'], abs(a)); V += [head.at(a, low + (88 - low) * j / rows, .001 + .009 * min(1, j / 1.5)) for j in range(rows + 1)]
    for k in range(cols):
        p, q = k * (rows + 1), (k + 1) % cols * (rows + 1); F += [(p + j, q + j, q + j + 1, p + j + 1) for j in range(rows)]
    F.append([k * (rows + 1) + rows for k in range(cols)]); d = bpy.data.meshes.new('Hair'); d.from_pydata(V, [], F); d.update(); d.materials.append(mat); d.materials.append(ink)
    hair = bpy.data.objects.new('Hair', d); home.objects.link(hair); on_head(hair, rig); hair.hide_select = True
    ids = {i.name: i.identifier for i in tree.interface.items_tree if i.item_type == 'SOCKET' and i.in_out == 'INPUT'}; g = hair.modifiers.new('Hair', 'NODES'); g.node_group = tree
    for k, v in (('Guides', guides), ('Keep out of', keep), ('Material', mat)): getattr(g.properties.inputs, ids[k]).value = v
    w = hair.modifiers.new('Outline', 'SOLIDIFY'); w.thickness = .0045; w.offset = 1; w.use_flip_normals = True; w.material_offset = 1; w.use_rim = False
    p = rig.pose.bones['hair']
    for n, start, *_ in SLIDERS:
        p[n] = float(plan['sliders'].get(n, start)); d = getattr(g.properties.inputs, ids[n]).driver_add('value').driver; d.type = 'AVERAGE'; v = d.variables.new(); v.targets[0].id = rig; v.targets[0].data_path = f'pose.bones["hair"]["{n}"]'
    return hair, guides
