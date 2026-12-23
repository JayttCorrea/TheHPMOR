"""Build the all-quad Child Base v3 cage over the shape of Child Base v2.

The body follows v2. The jaw, eyes, ears and throat are redesigned here in a cartoon style.
Colours and toon settings: SKIN, SHIRT, SHORTS, INK, TOON_EDGE and the Outline modifier. Render with render_toon.py.

  blender --background "Child Base v2.blend" --python build.py -- "Child Base v3.blend"

One half (x >= 0) is built from loops and mirrored, so left and right always match.
Units: normalized model space, feet at z=0, head top at z=1.8, front is -Y.
Main settings: the row tables TORSO, ARM, LEG, FINGERS, HEAD and the EYE / MOUTH rings.
"""
import bpy, bmesh, sys
from math import sin, cos, radians, sqrt, exp
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree

target_file = Path(sys.argv[sys.argv.index('--') + 1]).resolve()
if target_file.exists():
    raise FileExistsError('Choose a new file name; existing edits are never replaced.')
FIT = 16                          # passes that pull the smoothed surface onto the original
FAIR = 4                          # smoothing passes on the finished face
RELAX = 8                         # spacing passes; higher = more even loops
SCALE, LIFT = 1.055215, Vector((0, 0, .9))
old = bpy.data.objects['Body']
ref = bmesh.new(); ref.from_mesh(old.data)
for v in ref.verts: v.co = v.co / SCALE + LIFT
def ease(t): t = max(0, min(1, t)); return t * t * (3 - 2 * t)
def table(rows_, s):                          # linear interpolation in a measured table
    for a, b in zip(rows_, rows_[1:]):
        if s <= b[0] or b is rows_[-1]:
            t = (s - a[0]) / (b[0] - a[0]); return [u + (v - u) * t for u, v in zip(a[1:], b[1:])]
# Cartoon face: narrower jaw and a soft, set-back chin (the original head was a box).
JAW = [(1.36,.78), (1.39,.80), (1.427,.885), (1.47,.965), (1.52,1)]      # height, width factor
def jaw(y, z):
    return 1 + (min(1, max(.78, table(JAW, z)[0])) - 1) * ease((.01 - y) / .10)
def skull_x(y, z):                             # head surface under the ear
    ahead = .148 + (z - 1.48) * .185
    behind = table([(1.46,.118), (1.48,.128), (1.495,.139), (1.517,.147), (1.54,.154), (1.56,.158)], z)[0]
    return ahead + (behind - ahead) * max(0, min(1, (y - .026) / .042))
for v in ref.verts:
    x, y, z = v.co
    if 0 < y < .095 and 1.45 < z < 1.585 and abs(x) > skull_x(y, z): v.co.x = skull_x(y, z) * (1 if x > 0 else -1)
    elif z > 1.36 and y < -.04 or z > 1.40:
        v.co.x = x * jaw(y, z)
        y += .004 * exp(-(x / .022) ** 2) * ease((z - 1.485) / .03) * ease((1.57 - z) / .05)              # softer nose bridge
        v.co.y = y + .010 * ease((1.45 - z) / .06) * ease((-.06 - y) / .08)
for step in (.5, -.53) * 4:                    # the original is made of flat triangles; round them off
    new = {v: v.co.lerp(sum((e.other_vert(v).co for e in v.link_edges), Vector()) / len(v.link_edges), step)
           for v in ref.verts if v.co.z > 1.385 and v.link_edges}
    for v, q in new.items(): v.co = q
surf = BVHTree.FromBMesh(ref)
UP, BACK = Vector((0, 0, 1)), Vector((0, 1, 0))

P, FACES, SEAMS = [], [], []
PIN, DIRECT, EXACT = set(), set(), set()   # not relaxed / cage given directly / fitted to a point
#    # wanted surface positions, quads, UV seams (half model)
def V(p):
    P.append(Vector(p)); return len(P) - 1
def snap(p):
    return surf.find_nearest(Vector(p))[0]
def ray(centre, direction, limit):
    d = Vector(direction).normalized()
    hit = surf.ray_cast(Vector(centre), d, limit)[0]
    return hit if hit else Vector(centre) + d * limit
def front(x, z, depth=0):
    hit = surf.ray_cast(Vector((x, -.6, z)), BACK)[0]
    return Vector((x, hit.y + depth, z))
def quad(*f): FACES.append(f)
def bridge(A, B, closed=True):
    for i in range(len(A) if closed else len(A) - 1):
        j = (i + 1) % len(A); quad(A[i], A[j], B[j], B[i])
def perimeter(w, h):
    return ([(i, 0) for i in range(w)] + [(w, j) for j in range(h)] +
            [(i, h) for i in range(w, 0, -1)] + [(0, j) for j in range(h, 0, -1)])
def block(rows, c, r, w, h): return [rows[r + j][c + i] for i, j in perimeter(w, h)]
def tiled(rows, holes):
    for r in range(len(rows) - 1):
        for c in range(len(rows[r]) - 1):
            if not any(x <= c < x + w and y <= r < y + h for x, y, w, h in holes):
                quad(rows[r][c], rows[r][c+1], rows[r+1][c+1], rows[r+1][c])
def fill(loop, w, h, project=None):
    G = dict(zip(perimeter(w, h), loop))
    for i in range(1, w):
        for j in range(1, h):
            u, v = i / w, j / h
            q = (P[G[i,0]].lerp(P[G[i,h]], v) + P[G[0,j]].lerp(P[G[w,j]], u)) / 2
            G[i,j] = V(project(q) if project else q)
    for i in range(w):
        for j in range(h): quad(G[i,j], G[i+1,j], G[i+1,j+1], G[i,j+1])
def seam(loop, closed=False):
    SEAMS.extend(zip(loop, loop[1:] + (loop[:1] if closed else [])))

# ---------------------------------------------------------------- torso, 18 columns (10 in the half)
TORSO = [  # height, half width, half depth, centre y
    (.695,.178,.118,.012), (.755,.178,.13,.012), (.82,.157,.115,.0), (.885,.149,.112,-.008),
    (.945,.149,.113,-.010), (1.005,.157,.12,-.003), (1.06,.16,.122,.004)]
rows = []
for n, (z, w, d, y) in enumerate(TORSO):
    row = []
    for c in range(10):
        a = radians(20 * c)
        q = snap((w * sin(a), y - d * cos(a), z + (.035 * sin(a) ** 2 if n == 0 else 0)))
        row.append(V((0 if c in (0, 9) else q.x, q.y, q.z)))
    rows.append(row)
SHOULDER = [  # armpit, chest, upper chest and shoulder-line loops
    [(0,-.12,1.112),(.055,-.115,1.112),(.108,-.095,1.112),(.148,-.052,1.11),(.166,-.004,1.106),
     (.166,.042,1.106),(.148,.09,1.11),(.108,.128,1.112),(.055,.142,1.112),(0,.142,1.112)],
    [(0,-.112,1.162),(.053,-.107,1.162),(.105,-.09,1.163),(.150,-.056,1.165),(.17,0,1.16),
     (.17,.04,1.16),(.150,.098,1.165),(.105,.126,1.163),(.054,.136,1.162),(0,.136,1.162)],
    [(0,-.095,1.212),(.051,-.09,1.212),(.100,-.077,1.215),(.148,-.050,1.222),(.17,0,1.22),
     (.17,.04,1.22),(.148,.096,1.222),(.100,.116,1.215),(.051,.123,1.212),(0,.123,1.212)],
    [(0,-.066,1.258),(.047,-.064,1.26),(.094,-.052,1.266),(.140,-.026,1.274),(.156,.010,1.286),
     (.156,.044,1.286),(.140,.078,1.274),(.094,.096,1.266),(.047,.104,1.26),(0,.104,1.258)]]
for line in SHOULDER:
    row = []
    for c, p in enumerate(line):
        q = snap(p); row.append(V((0 if c in (0, 9) else q.x, q.y, q.z)))
    rows.append(row)
# neck: windpipe down the middle, neck muscles running from behind the ear to the notch
COLLAR = rows[-1]
for c, push in enumerate((.006, -.003, -.004, -.0045, -.003)):         # notch, then collarbone
    P[COLLAR[c]].y += push
PIN.update(COLLAR[:5]); EXACT.update(COLLAR[:5])
ANGLE = [0,17,38,60,82,100,120,140,160,180]
NECK = [  # height at front, side, back; outward push of the first six columns
    (1.284,1.312,1.306, (-.0005,.0005, .0040, .0020, .0000, .0000)),
    (1.302,1.324,1.320, (.0065, .0040,-.0020, .0045, .0010, .0000)),
    (1.320,1.337,1.333, (.0092, .0055,-.0040, .0035, .0030, .0000)),
    (1.337,1.351,1.349, (.0075, .0045,-.0040, .0005, .0035, .0010))]
for zf, zs, zb, push in NECK:
    row = []
    for c, a in enumerate(ANGLE):
        a = radians(a); z = zf + (zs - zf) * min(1, c / 4) if c < 6 else zs + (zb - zs) * (c - 5) / 4
        d = Vector((sin(a), -cos(a), 0)); q = ray((0, .032, z), d, .125) + d * (push[c] if c < 6 else 0)
        row.append(V((0 if c in (0, 9) else q.x, q.y, q.z)))
    PIN.update(row[:5]); EXACT.update(row[:4]); rows.append(row)

# ---------------------------------------------------------------- arm, 10 sides
shoulder, elbow, wrist = Vector((.19,.024,1.21)), Vector((.321,.029,1.023)), Vector((.455,-.031,.84))
ARM = [  # centre, ring normal, twist toward the palm layout
    ((.196,.022,1.208), (.92,0,-.39), 0), ((.219,.023,1.168), (.74,0,-.67), 0), ((.250,.025,1.122), (.62,0,-.78), 0),
    ((.283,.027,1.077), (.57,0,-.82), 0), (elbow.lerp(shoulder,.09), (.58,-.02,-.81), 2),
    (elbow.lerp(wrist,.03), (.58,-.12,-.80), 4), (elbow.lerp(wrist,.17), (.58,-.22,-.78), 6),
    (elbow.lerp(wrist,.45), (.57,-.25,-.78), 9), (elbow.lerp(wrist,.72), (.55,-.22,-.80), 13)]
arm = block(rows, 3, 7, 3, 3); seam(arm, True); under = [arm[1]]; arms = []
for centre, normal, twist in ARM:
    normal = Vector(normal).normalized()
    side = (BACK - normal * BACK.dot(normal)).normalized()
    down = side.cross(normal).normalized()
    if down.z > 0: down.negate()
    ring = []
    for k in range(12):
        a = radians(-45 + 30 * k + twist)
        ring.append(V(ray(centre, down * cos(a) + side * sin(a), .10)))
    bridge(arm, ring); arm = ring; arms.append(ring); under.append(ring[1])
seam(under); wrist_ring = arm; seam(arm, True)

# ---------------------------------------------------------------- hand, traced from the original
along = Vector((.40, 0, -.916)).normalized()
out = Vector((.916, 0, .40)).normalized()     # back of the hand
HANDF = len(FACES)
INNER, OUTER, FRONT, REAR = [11,0,1,2,3], [9,8,7,6,5], 10, 4      # 4 x 2 palm section
PALM_AXIS = [(0,.4505,.839), (.04,.4795,.808), (.055,.488,.795), (.07,.494,.7805), (.08,.498,.7705), (.09,.502,.761)]
PALM = [  # distance from the wrist, and the five lines that run into the finger gaps
    (-.014, (-.055,-.040,-.022,-.005,.006)), (.034, (-.068,-.051,-.026,-.002,.011)),
    (.060, (-.0725,-.0545,-.0275,-.001,.0125)), (.083, (-.0735,-.0565,-.0285,-.0005,.0135))]
palms = []
for s, lines in PALM:
    x, z = table(PALM_AXIS, s); ring = [None] * 12
    for j, y in enumerate(lines):
        ring[INNER[j]] = V(ray((x, y, z), -out, .026)); ring[OUTER[j]] = V(ray((x, y, z), out, .026))
    ring[FRONT] = V(ray((x, lines[1], z), -BACK, .034)); ring[REAR] = V(ray((x, lines[3], z), BACK, .034))
    last = palms[-1] if palms else arm
    for i in range(12):
        j = (i + 1) % 12
        if not (len(palms) == 1 and i in (9, 10)): quad(last[i], last[j], ring[j], ring[i])
    palms.append(ring)
FINGER0 = len(P)
def hexagon(centre, a, b, limit, pattern):
    return [V(ray(centre, a * u + b * v, limit)) for u, v in pattern]
FINGERS = [  # measured centres (distance, x, y, z) and the fingertip distance
    ([(.09,.497,-.0685,.7635),(.12,.505,-.0715,.7345),(.14,.5105,-.0725,.715)], .1475),
    ([(.09,.505,-.0425,.7635),(.13,.5145,-.0430,.7255),(.15,.5195,-.0440,.7055)], .1585),
    ([(.09,.5045,-.0155,.7615),(.11,.510,-.0155,.7425),(.14,.5175,-.0145,.7125)], .1475),
    ([(.09,.496,.0085,.756),(.10,.4985,.0095,.746),(.11,.5015,.010,.736)], .1185)]
knuckle = palms[-1]; x, z = table(PALM_AXIS, .084)
mids = [knuckle[FRONT]] + [V((x, PALM[-1][1][j], z)) for j in (1, 2, 3)] + [knuckle[REAR]]
SIX = [(-.5,-.87), (.5,-.87), (1,0), (.5,.87), (-.5,.87), (-1,0)]
SPREAD = (-.0050, -.0024, .0032, .0052)        # sideways opening at the fingertips
for f, (axis, tip) in enumerate(FINGERS):
    base = [knuckle[INNER[f]], knuckle[INNER[f+1]], mids[f+1], knuckle[OUTER[f+1]], knuckle[OUTER[f]], mids[f]]
    for t in (.17, .42, .68, .945):
        c = Vector(table(axis, .084 + (tip - .084) * t)); ring = hexagon(c, BACK, out, .0135, SIX)
        slim = Vector((1, .84 if t < .5 else .95, 1))   # room between neighbouring knuckles
        for i in ring: P[i] = c + (P[i] - c) * slim * .98 + BACK * (SPREAD[f] * (.45 + .55 * t))
        EXACT.update(ring)
        bridge(base, ring); base = ring
    fill(base, 1, 2)
# thumb: grows from two palm columns, so its muscle pad is part of the palm
a, c = palms[0], palms[1]
base = [a[9], a[10], a[11], c[11], c[10], c[9]]
THUMB = [((.4375,-.076,.812),(.02,-.34,-.94),.0185), ((.4390,-.0845,.794),(.05,-.36,-.93),.0175),
         ((.4403,-.0905,.778),(.05,-.32,-.95),.0145), ((.4408,-.0935,.7668),(.05,-.2,-.98),.0120)]
for centre, t, limit in THUMB:
    t = Vector(t).normalized(); side = (BACK - t * BACK.dot(t)).normalized(); b = (out - t * out.dot(t)).normalized()
    ring = hexagon(centre, side, b, limit, [(-.5,.87), (-1,0), (-.5,-.87), (.5,-.87), (1,0), (.5,.87)])
    bridge(base, ring); base = ring
fill(base, 2, 1)
HANDF = (HANDF, len(FACES)); PIN.update(range(FINGER0, len(P))); PIN.update(knuckle)

# ---------------------------------------------------------------- leg, 12 sides
seat = [V(ray((0, y, .5), UP, .4)) for y in (.060, -.036)]
LEG = [(.62,.094,.016), (.555,.099,.01), (.495,.103,.006), (.45,.105,.004), (.412,.107,.006), (.375,.110,.016),
       (.30,.118,.035), (.215,.124,.048), (.135,.128,.048), (.092,.130,.045), (.045,.133,.042), (.008,.135,.040)]
leg = rows[0] + seat; seam(leg, True); inner = [seat[0]]; legs = []
for z, x, y in LEG:
    limit = .115 if z > .3 else .068
    ring = [V(ray((x, y, z), (sin(radians(-45+30*k)), -cos(radians(-45+30*k)), 0), limit)) for k in range(12)]
    bridge(leg, ring); leg = ring; legs.append(ring); inner.append(ring[10])
SPAN = [11, 0, 1, 2, 3, 4]                     # open the front of the ankle, five faces wide
for r in (9, 10):
    for k, m in zip(SPAN, SPAN[1:]): FACES.remove((legs[r][k], legs[r][m], legs[r+1][m], legs[r+1][k]))
seam(inner)
fill(legs[-1][1:] + legs[-1][:1], 3, 3)
foot = [([legs[9], legs[10], legs[11]][j])[SPAN[i]] for i, j in perimeter(5, 2)]
def section(line):
    """line = six (x, y) points across the foot, inner to outer"""
    (xa, _), (xb, _) = line[0], line[-1]; mid = (xa + xb) / 2; ring = []
    for i, j in perimeter(5, 2):
        x, y = line[i]
        if j == 1: ring.append(V(ray((mid, y, .016), (1 if i else -1, 0, 0), .07)))
        else:
            x = mid + (x - mid) * .90
            hit = surf.ray_cast(Vector((x, y, .30 if j == 0 else -.2)), -UP if j == 0 else UP)[0]
            ring.append(V(hit if hit else (x, y, .022 if j == 0 else .004)))
    return ring
across = lambda x0, x1, y0, y1: [(x0 + (x1 - x0) * i / 5, y0 + (y1 - y0) * i / 5) for i in range(6)]
for line in (across(.100,.204,-.040,-.022), across(.100,.209,-.082,-.060)):
    ring = section(line); bridge(foot, ring); foot = ring
GAPS = [(.1045,-.124), (.1360,-.1365), (.1580,-.1345), (.1755,-.1265), (.1900,-.1155), (.2035,-.0985)]
TOE0 = len(P); ring = section(GAPS); bridge(foot, ring)
at = dict(zip(perimeter(5, 2), ring))
for i in (1, 2, 3, 4): at[i, 1] = V((GAPS[i][0], GAPS[i][1], .015))
TOES = [  # tip x, tip y, half width, height
    (.1220,-.1605,.0162,.029), (.1485,-.1550,.0106,.0265), (.1665,-.1475,.0091,.0245),
    (.1835,-.1370,.0085,.0225), (.1980,-.1240,.0080,.0210)]
for n, (x, y, w, h) in enumerate(TOES):
    base = [at[n,0], at[n+1,0], at[n+1,1], at[n+1,2], at[n,2], at[n,1]]
    start = (Vector((*GAPS[n], 0)) + Vector((*GAPS[n+1], 0))) / 2; end = Vector((x, y, 0))
    fwd = (end - start).normalized(); across_ = UP.cross(fwd)
    if across_.x < 0: across_.negate()
    for t, k, lift in ((.50, 1, .97), (.92, .76, .70)):
        c = start.lerp(end, t)
        ring = [V(c + across_ * (u * w * k) + UP * z) for u, z in
                ((-.72, h * lift), (.72, h * lift), (.90, .013), (.72, .001 if t < .6 else .004), (-.72, .001 if t < .6 else .004), (-.90, .013))]
        DIRECT.update(ring); bridge(base, ring); base = ring
    fill(base, 1, 2)
DIRECT.update(at[i, 1] for i in (1, 2, 3, 4)); PIN.update(range(TOE0, len(P)))

# ---------------------------------------------------------------- head, 18 columns
CX = [0,.13,.33,.57,.79,.94,1,.95,.70,0]
CY = [-1,-.993,-.944,-.822,-.61,-.36,.09,.34,.72,1]
SIDE = [0,0,0,.06,.28,.60,1,1,1,1]             # how far each column follows the side height
HEAD = [  # z front, z side, z back, half width, y front, y back
    (1.352,1.366,1.368,.072,-.036,.094), (1.366,1.392,1.392,.098,-.095,.094),
    (1.380,1.416,1.416,.118,-.157,.096), (1.398,1.434,1.434,.132,-.172,.102),
    (1.418,1.450,1.450,.142,-.176,.114), (1.438,1.466,1.466,.149,-.181,.134),
    (1.456,1.481,1.481,.153,-.186,.150), (1.462,1.498,1.498,.157,-.186,.166),
    (1.476,1.515,1.515,.159,-.189,.172),
    (1.512,1.536,1.536,.161,-.181,.180), (1.548,1.584,1.584,.163,-.175,.187), (1.585,1.608,1.608,.165,-.179,.192),
    (1.622,1.632,1.632,.167,-.183,.194), (1.672,1.672,1.672,.163,-.181,.189),
    (1.722,1.722,1.722,.148,-.162,.170), (1.762,1.762,1.762,.118,-.127,.138)]
head = [rows[-1]]; seam(rows[-1])
for r, (zf, zs, zb, w, yf, yb) in enumerate(HEAD):
    row = []
    for c in range(10):
        z = zf + (zs - zf) * SIDE[c] + (.020 * min(1, c / 3) * (c < 5) if r == 8 else 0)
        if c > 7: z = zb
        p = Vector((w * CX[c], (yf + yb) / 2 + (yb - yf) / 2 * CY[c], z)); p.x *= jaw(p.y, z)
        if 3 <= r <= 12 and c <= 4: p = front(p.x, p.z)
        else: p = snap(p)
        row.append(V((0 if c in (0, 9) else p.x, p.y, p.z)))
    head.append(row)
NOSE, EYE_ROW, MOUTH_ROW, EAR_ROW = 9, 10, 3, 6
P[head[NOSE][0]].y -= .001; P[head[NOSE][1]] = front(.0170, 1.477, -.0015)
tiled(rows, [(3, 7, 3, 3)])
tiled(head, [(1, EYE_ROW, 3, 3), (0, MOUTH_ROW, 3, 5), (6, EAR_ROW, 1, 4)])
seam([r[9] for r in rows]); seam([r[9] for r in head])
# crown: 4 x 5 grid, half of it here
top = head[-1]
G = {(0,0):top[0],(1,0):top[1],(2,0):top[2],(2,1):top[3],(2,2):top[4],(2,3):top[5],(2,4):top[6],(2,5):top[7],(1,5):top[8],(0,5):top[9]}
for j in range(1, 5):
    for i in (0, 1):
        q = P[G[2,j]] * (i / 2) + Vector((0, P[top[0]].y + (P[top[9]].y - P[top[0]].y) * j / 5, 1.76)) * (1 - i / 2)
        q = surf.ray_cast(Vector((q.x, q.y, 2)), -UP)[0]
        G[i,j] = V((0 if i == 0 else q.x, q.y, q.z))
for i in range(2):
    for j in range(5): quad(G[i,j], G[i+1,j], G[i+1,j+1], G[i,j+1])
# eye loops
FEATURE = len(P)
loop = block(head, 1, EYE_ROW, 3, 3)
EYE_AT, OPEN = (.083, 1.565), (.0345, .0262, .0292)          # opening: centre; half width, height above, height below
BALL, RADIUS = Vector((.0745, -.1135, 1.565)), .046          # eyeball
def rim(grow, k):
    a = radians(-135 + 30 * k)
    return EYE_AT[0] + (OPEN[0] + grow) * cos(a), EYE_AT[1] + (OPEN[1 if sin(a) > 0 else 2] + grow) * sin(a)
def on_ball(x, z, gap):
    q = (RADIUS + gap) ** 2 - (x - BALL.x) ** 2 - (z - BALL.z) ** 2
    return Vector((x, BALL.y - sqrt(max(q, 0)), z))
for k, i in enumerate(loop): x, z = rim(.0240, k); P[i] = front(max(x, .024), z)
PIN.update(loop)
EYE0 = len(P)
ring = [V(front(*rim(.0115, k), .004 * max(0, -cos(radians(-135 + 30 * k))))) for k in range(12)]   # dips at the inner corner; bridge(loop, ring); loop = ring
for grow, gap in ((.0045, .0065), (0, .0016)):                # lid edge, then where the lid meets the eyeball
    ring = [V(on_ball(*rim(grow, k), gap)) for k in range(12)]
    if grow == 0: LASH = range(len(FACES) + 4, len(FACES) + 11)      # upper lid edge
    bridge(loop, ring); loop = ring
EXACT.update(range(EYE0, len(P))); POCKET = len(P)
for turn in (102, 135):                                        # socket wrapped behind the eyeball
    t = radians(turn)
    ring = [V(BALL + Vector((sin(t) * cos(a), -cos(t), sin(t) * sin(a))) * (RADIUS + .0035)) for a in (radians(-135 + 30 * k) for k in range(12))]
    bridge(loop, ring); loop = ring
fill(loop, 3, 3, lambda q: BALL + (q - BALL).normalized() * (RADIUS + .003))
DIRECT.update(range(POCKET, len(P))); POCKET = range(POCKET, len(P)); MOUTH_START = len(P)
# mouth: rings fan out from the lips to the nose, cheeks and chin (face reference)
h = lambda i, j: head[MOUTH_ROW + j][i]
border = [h(i,0) for i in range(3)] + [h(3,j) for j in range(5)] + [h(i,5) for i in range(3, -1, -1)]
MOUTH_Z, LIPS, SLIT = 1.427, (.036, .0100), (.0285, .0011)
def lip(size, k):
    a = radians(-90 + 180 * k / 11); return size[0] * cos(a), MOUTH_Z + size[1] * sin(a)
FAN = (.20, .40, .59, .78)
CHEEK = (.080, .0455)                          # half width and height of the outermost ring
for k, b in enumerate(border):                 # make the outer ring round before filling it
    a = radians(-90 + 180 * k / 11)
    if k not in (0, 11): P[b] = front(CHEEK[0] * cos(a), MOUTH_Z + (CHEEK[1] if a < 0 else .035) * sin(a))
PIN.update(border)
loop = border; MOUTH0 = len(P)
def mouth_ring(points, depth):
    ring = []
    for k, (x, z) in enumerate(points):
        q = front(x, z, depth); ring.append(V((0 if k in (0, 11) else q.x, q.y, q.z)))
    return ring
for t in FAN:
    ring = mouth_ring([(P[b].x + (lip(LIPS, k)[0] - P[b].x) * t, P[b].z + (lip(LIPS, k)[1] - P[b].z) * t) for k, b in enumerate(border)], 0)
    bridge(loop, ring, False); loop = ring
FANS = range(MOUTH0, len(P))                   # these only follow the surface, so no ripples
LIP0 = 0
for size, depth in ((LIPS, -.0005), ((.0325, .0048), -.0010), (SLIT, .0025)):
    ring = mouth_ring([lip(size, k) for k in range(12)], depth); LIP0 = len(FACES) if size == LIPS else LIP0; bridge(loop, ring, False); loop = ring
LIP = range(LIP0 + 11, len(FACES)); MOUTH = range(len(FACES), len(FACES) + 5)
for k in range(5): quad(loop[k], loop[k+1], loop[10-k], loop[11-k])
FACE = len(P); DIRECT.update(range(FACE - 24, FACE))   # inner lip rings
# ear
EAR0 = len(P)
loop = block(head, 6, EAR_ROW, 1, 4)
EAR_AT = (.046, 1.514)
EAR = [  # outline (back, up), how much it is joined to the face, depth of the bowl
    (-.009,-.055,.4,.2), (.008,-.058,0,.2), (.024,-.033,0,.8), (.032,-.003,0,1), (.036,.026,0,1),
    (.026,.055,0,1), (-.003,.059,.2,1), (-.020,.032,1,.8), (-.022,.001,1,.3), (-.018,-.028,1,.4)]
def ear_plane(u): return .1545 + (u + .022) * .66
for i, (u, v, f, _) in zip(loop, EAR):                         # where the ear joins the head
    k = .60 + .32 * f; y, z = EAR_AT[0] + u * k - .003, EAR_AT[1] + v * k
    P[i] = Vector((skull_x(y, z) + .002, y, z))
EARBLOCK = list(loop)
for size, join, layer in ((.80,.13,0), (.98,0,1), (1,0,2), (.83,0,3), (.70,0,4), (.44,0,5)):
    ring = []
    for u, v, f, g in EAR:
        k = size + join * f; y, z = EAR_AT[0] + u * k, EAR_AT[1] + v * k; s = skull_x(y, z); e = ear_plane(u * k)
        x = (s + (e - s) * .45, e - .005, e + .004, e + .005, e - .006 * g, e - .015 * g)[layer]
        ring.append(V((max(x, s + (.004, .005, .010, .010, .006, .004)[layer]), y, z)))
    bridge(loop, ring); loop = ring
fill(loop, 1, 4)
DIRECT.update(range(EAR0, len(P)))

PIN.update(range(FEATURE, len(P))); EXACT.update(set(range(MOUTH_START, FACE)) - set(FANS))
PIN.update(EARBLOCK); DIRECT.update(EARBLOCK)
PIN.update(head[NOSE][:2]); EXACT.update(head[NOSE][:2])

# Even out the spacing: slide points along the surface, never off it.
near = {}
for f in FACES:
    for a, b in zip(f, f[1:] + f[:1]): near.setdefault(a, set()).add(b); near.setdefault(b, set()).add(a)
for _ in range(RELAX):
    new = {}
    for i, others in near.items():
        if i in PIN: continue
        centre = abs(P[i].x) < 1e-6
        q = sum((P[j] for j in others), Vector())
        n = len(others)
        if centre:
            side = [j for j in others if abs(P[j].x) > 1e-6]
            q += sum((Vector((-P[j].x, P[j].y, P[j].z)) for j in side), Vector()); n += len(side)
        q = snap(P[i].lerp(q / n, .45))
        if centre: q.x = 0
        new[i] = q
    for i, q in new.items(): P[i] = q

# ---------------------------------------------------------------- mirror and assemble
half = len(P); mirror = {}; want = list(P)
for i in range(half):
    if abs(P[i].x) < 1e-6: mirror[i] = i
    else: mirror[i] = len(want); want.append(Vector((-P[i].x, P[i].y, P[i].z)))
faces = FACES + [tuple(mirror[i] for i in reversed(f)) for f in FACES]
used = sorted({i for f in faces for i in f}); index = {i: n for n, i in enumerate(used)}
want = [want[i] for i in used]; faces = [tuple(index[i] for i in f) for f in faces]
pairs = [(index[i], index[m]) for i, m in mirror.items() if i in index]
world = [(p - LIFT) * SCALE for p in want]
mesh = bpy.data.meshes.new('Child Base v3')
mesh.from_pydata(world, [], faces); mesh.update()
bm = bmesh.new(); bm.from_mesh(mesh)
bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
for f in bm.faces: f.smooth = True
bm.to_mesh(mesh); bm.free()
mesh.materials.append(old.data.materials[0])
old.data = mesh; old.modifiers.clear(); body = old
sub = body.modifiers.new('Smooth', 'SUBSURF'); sub.levels = sub.render_levels = 2
# Move the cage outward until the SMOOTHED surface passes through the wanted points.
direct = {index[k] for i in DIRECT for k in (i, mirror[i]) if k in index}
links = [set() for _ in world]
for f in faces:
    for a, b in zip(f, f[1:] + f[:1]): links[a].add(b); links[b].add(a)
exact = {index[k] for i in EXACT for k in (i, mirror[i]) if k in index}
def pull(i, now):
    if i in direct: return Vector()
    if i in exact: return world[i] - now
    return (surf.find_nearest(now / SCALE + LIFT)[0] - LIFT) * SCALE - now
first = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
from mathutils.kdtree import KDTree
kd = KDTree(len(world))
for i in range(len(world)): kd.insert(first.vertices[i].co, i)
kd.balance(); area = [[] for _ in world]
for n, v in enumerate(first.vertices):
    i = kd.find(v.co)[1]
    if i not in direct and i not in exact: area[i].append(n)
for _ in range(FIT):
    dep = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dep).data
    gap = [pull(i, ev.vertices[i].co.copy()) for i in range(len(world))]
    for i, group in enumerate(area):
        if group:
            q = sum((pull(i, ev.vertices[n].co.copy()) for n in group), Vector()) / len(group)
            gap[i] = gap[i] * .3 + q * .7
    for i, v in enumerate(mesh.vertices):      # share each correction with its neighbours
        if i not in direct:
            v.co += (gap[i] * .5 + sum((gap[j] for j in links[i]), Vector()) / len(links[i]) * .5) * .8
    for i, m in pairs:
        if i == m: mesh.vertices[i].co.x = 0
        else: mesh.vertices[m].co = Vector((-1, 1, 1)) * mesh.vertices[i].co
    mesh.update()

soft = {index[k] for i in [*FANS, *border[1:11]] for k in (i, mirror[i])}      # iron out the mouth fan
for step in (.5, -.53) * FAIR:                    # smooths without shrinking
    new = {i: mesh.vertices[i].co.lerp(sum((mesh.vertices[j].co for j in links[i]), Vector()) / len(links[i]), step) for i in soft}
    for i, q in new.items(): mesh.vertices[i].co = q
mesh.update()

# ---------------------------------------------------------------- checks
bm = bmesh.new(); bm.from_mesh(mesh); bm.faces.ensure_lookup_table()
assert all(len(f.verts) == 4 for f in bm.faces), 'not all quads'
bad = [tuple(round(q, 3) for q in e.verts[0].co / SCALE + LIFT) for e in bm.edges if not e.is_manifold]
assert not bad, bad[:12]
assert len(bm.verts) - len(bm.edges) + len(bm.faces) == 2, 'not one closed surface'
tree = BVHTree.FromBMesh(bm)
hits = [(i, j) for i, j in tree.overlap(tree) if i < j and not set(bm.faces[i].verts) & set(bm.faces[j].verts)]
print('CHECK quads', len(bm.faces), 'verts', len(bm.verts), 'crossing faces', len(hits),
      'poles>5', sum(len(v.link_edges) > 5 for v in bm.verts), 'volume %.4f' % bm.calc_volume(signed=True))
for spot in sorted({tuple(round(q, 2) for q in bm.faces[i].calc_center_median() / SCALE + LIFT) for i, j in hits}):
    if spot[0] >= 0: print('CROSS cage', spot)
fine = bmesh.new(); fine.from_mesh(body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data); fine.faces.ensure_lookup_table()
ft = BVHTree.FromBMesh(fine)
fh = [(i, j) for i, j in ft.overlap(ft) if i < j and not set(fine.faces[i].verts) & set(fine.faces[j].verts)]
print('CHECK smoothed surface crossings', len(fh), sorted({tuple(round(q, 2) for q in fine.faces[i].calc_center_median() / SCALE + LIFT) for i, j in fh})[:12])
fine.free()
key = {tuple(sorted(e.verts[k].index for k in (0, 1))): e for e in bm.edges}
def mark(a, b):
    e = key.get(tuple(sorted((a, b))))
    if e: e.seam = True
for a, b in SEAMS:
    if a in index and b in index:
        mark(index[a], index[b]); mark(index[mirror[a]], index[mirror[b]])
n = len(FACES)
for s in (0, n):                               # split the hand into palm and back
    hand = {s + i for i in range(*HANDF)}
    o = Vector((out.x if s == 0 else -out.x, 0, out.z))
    for i in hand:
        for e in bm.faces[i].edges:
            g = [f for f in e.link_faces if f.index in hand]
            if len(g) == 2 and (g[0].normal.dot(o) > 0) != (g[1].normal.dot(o) > 0): e.seam = True
for f in bm.faces:                             # separate the sole
    if f.normal.z < -.7 and f.calc_center_median().z < -.9 * SCALE + .03:
        for e in f.edges:
            if any(g.normal.z >= -.7 for g in e.link_faces): e.seam = True
bm.to_mesh(mesh); bm.free()
# ---------------------------------------------------------------- colours and toon shading
def linear(h): return [((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 3295 for c in bytes.fromhex(h)] + [1]
def material(name, light):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.diffuse_color = linear(light); m.use_nodes = True; m.node_tree.nodes.clear()
    return m, m.node_tree.nodes, m.node_tree.links
def finish(nodes, links_, colour):
    e = nodes.new('ShaderNodeEmission'); o = nodes.new('ShaderNodeOutputMaterial')
    links_.new(colour, e.inputs['Color']); links_.new(e.outputs[0], o.inputs['Surface'])
def banded(nodes, links_, shader, edge, dark, light):
    k = nodes.new('ShaderNodeShaderToRGB'); g = nodes.new('ShaderNodeValToRGB'); g.color_ramp.interpolation = 'CONSTANT'
    a, b_ = g.color_ramp.elements; a.position, b_.position = 0, edge; a.color, b_.color = dark, light
    links_.new(shader.outputs[0], k.inputs[0]); 
    paint = nodes.new('ShaderNodeAttribute'); paint.attribute_name = 'Toon paint'
    add = nodes.new('ShaderNodeMath'); links_.new(k.outputs[0], add.inputs[0]); links_.new(paint.outputs['Fac'], add.inputs[1])
    links_.new(add.outputs[0], g.inputs[0]); return g.outputs[0]
def toon(name, light, shade):                  # two flat tones: lit and shaded
    m, n, l = material(name, light)
    finish(n, l, banded(n, l, n.new('ShaderNodeBsdfDiffuse'), TOON_EDGE, linear(shade), linear(light))); return m
def flat(name, light, shine=False):            # one tone, with an optional hard highlight
    m, n, l = material(name, light)
    c = n.new('ShaderNodeRGB'); c.outputs[0].default_value = linear(light); out_ = c.outputs[0]
    if shine:
        g = n.new('ShaderNodeBsdfAnisotropic'); g.inputs['Roughness'].default_value = .22
        x = n.new('ShaderNodeMix'); x.data_type = 'RGBA'; w = linear('FFFFFF')
        l.new(banded(n, l, g, .5, [0, 0, 0, 1], w), x.inputs[0]); l.new(out_, x.inputs[6]); x.inputs[7].default_value = w; out_ = x.outputs[2]
    finish(n, l, out_); return m
TOON_EDGE = .15
SKIN, SHIRT, SHORTS = ('F6C9A4', 'D9956F'), ('4F8FC0', '34618F'), ('5B5F78', '3D405A')
INK = '2A1A1C'
ink = flat('Ink', INK); ink.use_backface_culling = True; ink.use_backface_culling_shadow = True
slots = [toon('Skin', *SKIN), toon('Shirt', *SHIRT), toon('Shorts', *SHORTS), flat('Lash', INK), toon('Lips', 'EDB292', 'CC8764'), flat('Mouth', '6B2B2E'), ink]
mesh.materials.clear()
for m in slots: mesh.materials.append(m)
flatten = lambda loops: {i for loop_ in loops for i in loop_}
shirt = flatten(rows[3:12]) | flatten(arms[:3]); shorts = flatten(rows[:4]) | flatten(legs[:4]) | set(seat)
for f, q in enumerate(FACES):
    slot = 5 if f in MOUTH else 4 if f in LIP else 3 if f in LASH else 1 if set(q) <= shirt else 2 if set(q) <= shorts else 0
    for g in (f, f + len(FACES)): mesh.polygons[g].material_index = slot
# hand-placed light: above 0 stays lit, below 0 falls in shade
paint = mesh.attributes.new('Toon paint', 'FLOAT', 'POINT')
tone = {}
for i in used:
    if i >= half: continue
    p = P[i]; tone[i] = .30 * ease((-.095 - p.y) / .03) * ease((p.z - 1.395) / .012) * ease((1.63 - p.z) / .04) * ease((.115 - abs(p.x)) / .03)
for c, dark in enumerate((-.15, -.15, -1.2, -.25, 0)): tone[rows[12][c]] = dark        # beside the windpipe
for c, dark in enumerate((-.10, -.10, -1.6, -.80, 0)): tone[rows[13][c]] = dark
for c, dark in enumerate((-1.6, -1.6, -1.6, -1.6, -.8)): tone[rows[14][c]] = dark      # under the chin
for c in range(5): tone[head[1][c]] = -1.6
tone[rows[14][0]] = -.45; tone[rows[14][1]] = -.75; tone[rows[13][0]] = tone[rows[13][1]] = .15
tone[border[11]] = -1.3; tone[border[10]] = -.35                                       # under the nose
for i in [*rows[0], *rows[1], *seat, *legs[0]]: tone[i] = .45 * ease((.13 - P[i].x) / .05)                          # no blotch where the legs meet
for i, t in tone.items():
    for k in (i, mirror[i]): paint.data[index[k]].value = t
# ink outline: a slightly larger shell seen from the inside; none in the eye sockets and mouth
line_ = body.vertex_groups.new(name='Outline')
bare = {index[k] for i in [*range(EYE0 + 12, MOUTH_START), *range(FANS[-1] + 13, FACE)] for k in (i, mirror[i]) if k in index}
line_.add([i for i in range(len(world)) if i not in bare], 1, 'REPLACE')
shell = body.modifiers.new('Outline', 'SOLIDIFY'); shell.thickness = .0045; shell.offset = 1; shell.use_flip_normals = True
shell.use_rim = False; shell.material_offset = len(slots); shell.vertex_group = 'Outline'
EYE_MATS = [flat('Eye white', 'FBF7F0', True), flat('Iris', '7A4524', True), flat('Pupil', '1C1112', True), flat('Iris edge', '3A1D14', True)]
sun = bpy.data.objects.new('Toon Sun', bpy.data.lights.new('Toon Sun', 'SUN')); bpy.context.scene.collection.objects.link(sun)
sun.data.energy = 3.14159; sun.data.angle = 0; sun.data.use_shadow = False; sun.rotation_euler = (radians(48), 0, radians(-24))
scene = bpy.context.scene; scene.render.engine = 'BLENDER_EEVEE'
scene.view_settings.view_transform = 'Standard'; scene.view_settings.look = 'None'
if scene.world: scene.world.use_nodes = False; scene.world.color = (0, 0, 0)
for side, tag in ((1, 'L'), (-1, 'R')):
    turns, stops = 32, [0, 6, 12, 18, 25, 32, 38, 42, 47, 50, 62, 75, 90, 105, 120, 135, 150, 165]
    pts, quads, mats = [Vector((0, -1, 0))], [], []
    for a in stops[1:]:
        for k in range(turns):
            b = 2 * 3.14159265 * k / turns; a_ = radians(a); pts.append(Vector((sin(a_) * cos(b), -cos(a_), sin(a_) * sin(b))))
    pts.append(Vector((0, 1, 0)))
    for n in range(len(stops)):
        for k in range(turns):
            j = (k + 1) % turns; A = 1 + (n - 1) * turns; B = A + turns
            quads.append((0, B + k, B + j) if n == 0 else (A + k, len(pts) - 1, A + j) if n == len(stops) - 1 else (A + k, B + k, B + j, A + j))
            mats.append(2 if n < 3 else 1 if n < 6 else 3 if n < 7 else 0)
    m = bpy.data.meshes.new('Eye ' + tag); m.from_pydata([p * RADIUS * SCALE for p in pts], [], quads)
    for w in EYE_MATS: m.materials.append(w)
    for f, w in zip(m.polygons, mats): f.material_index = w; f.use_smooth = True
    em = bmesh.new(); em.from_mesh(m); bmesh.ops.recalc_face_normals(em, faces=em.faces[:]); em.to_mesh(m); em.free()
    e = bpy.data.objects.new('Eye ' + tag, m); bpy.context.scene.collection.objects.link(e)
    e.location = (Vector((BALL.x * side, BALL.y, BALL.z)) - LIFT) * SCALE; e.rotation_euler.z = radians(9 * side); e.parent = body
EYE_IDS = index[EYE0 + 12], index[EYE0 + 24]; MOUTH_IDS = [index[FANS[-1] + 1 + 12 * k] for k in range(3)]; SMOOTH = 3
# ---------------------------------------------------------------- face proportions (project lead's guide lines)
# Head height is split 1/2 to the eye line and ear tops, 3/4 to the nose and ear bottoms, 7/8 to just under the
# mouth, 1 to the chin. Works on the finished cage, so the loops above stay as they are.
from mathutils.kdtree import KDTree as _KD
TOP, CHIN = 1.8, 1.373
def bell(d, r): return exp(-(d / r) ** 2)
def line(points, s):                           # smooth-ended lookup
    if s <= points[0][0]: return points[0][1]
    for (a, u), (b_, v) in zip(points, points[1:]):
        if s <= b_: return u + (v - u) * (s - a) / (b_ - a)
    return points[-1][1]
cage = [v.co / SCALE + LIFT for v in mesh.vertices]
RISE = [(1.396,0), (1.427,.012), (1.457,.021), (1.472,.021), (1.505,.012), (1.535,0)]     # nose and mouth move up
def reshape(p):
    s = 1 if p.x > 0 else -1; x, y, z = abs(p.x), p.y, p.z
    if z < 1.345: return p
    ear = ease((x - .118) / .025) * ease((1.75 - sqrt(((y - .050) / .042) ** 2 + ((z - 1.515) / .062) ** 2)) / .75)
    z += ((1.533 - 1.515) + (z - 1.515) * -.06) * ear
    if y < 0: z += line(RISE, p.z) * ease((-.03 - y) / .06) * ease((.078 - x) / .045)
    y -= .006 * bell(x, .013) * bell(z - 1.492, .013) * ease((-.1 - y) / .04)                           # small pointed nose
    x -= .0055 * bell(z - 1.585, .030) * ease((x - .09) / .04) * ease((.0 - y) / .05)                  # eye hollow in the outline
    return Vector((x * s, y, z))
cage = [reshape(p) for p in cage]
near_ = [[] for _ in cage]
for e in mesh.edges: a, b_ = e.vertices; near_[a].append(b_); near_[b_].append(a)
twin = _KD(len(mesh.vertices))
for v in mesh.vertices: twin.insert(v.co, v.index)
twin.balance(); other = [twin.find(Vector((-v.co.x, v.co.y, v.co.z)))[1] for v in mesh.vertices]
# eye opening: twelve points from the inner bottom corner round the outside, as (across, up)
EYE_C = (.0785, 1.5600)
EYE_SHAPE = [(-.022,-.0195), (-.006,-.0245), (.012,-.0245), (.027,-.0180), (.0365,-.0060), (.0390,.0085), (.0300,.0200), (.0130,.0262), (-.0070,.0258), (-.0235,.0175), (-.0335,.0030), (-.0315,-.0120)]
LASHES = [(-.002,-.003), (0,-.003), (.001,-.003), (.003,-.002), (.0085,.0010), (.0115,.0075), (.0060,.0100), (.0015,.0085), (-.0010,.0066), (-.0022,.0042), (-.0024,.0010), (-.002,-.001)]
EDGE12, IN12 = [list(range(a, a + 12)) for a in EYE_IDS]            # lash edge, lid edge
known = {*EDGE12, *IN12}; BLOCK12 = [next(j for j in near_[i] if j not in known) for i in EDGE12]
ball = BALL
def fit_plane(points):                         # y of the face round the eye as a quadratic in x and z
    import numpy as np
    f = lambda x, z: [1, x, z, x * x, x * z, z * z]
    k = np.linalg.lstsq(np.array([f(p.x - ball.x, p.z - ball.z) for p in points]), np.array([p.y for p in points]), rcond=None)[0]
    return lambda x, z: float(np.dot(k, f(x - ball.x, z - ball.z)))
skin_y = fit_plane([p for i, p in enumerate(cage) if i not in known and p.x > .015 and p.y < -.06 and .055 < ((p.x - EYE_C[0]) ** 2 + (p.z - EYE_C[1]) ** 2) ** .5 < .095])
def on_eye(x, z, gap):
    q = (RADIUS + gap) ** 2 - (x - ball.x) ** 2 - (z - ball.z) ** 2; y = skin_y(x, z)
    return Vector((x, min(ball.y - sqrt(q), y + .004) if q > 0 else y, z))
goal = {}
for k in range(12):
    (u, v), (du, dv) = EYE_SHAPE[k], LASHES[k]; x, z = EYE_C[0] + u, EYE_C[1] + v
    goal[IN12[k]] = on_eye(x, z, .0016); goal[EDGE12[k]] = on_eye(x + du, z + dv, .0062)
    r = Vector((u, v)).normalized()
    a, c = max(.0150, x + du + r.x * .017), z + dv + r.y * .017; goal[BLOCK12[k]] = Vector((a, skin_y(a, c), c))
for i in BLOCK12: goal[i] = cage[i].lerp(goal[i], .75)
SOFT12 = set(BLOCK12)
for i, p in goal.items(): cage[i] = p.copy()
# mouth: one ink line, no painted lips
LIP12, MID12, SLIT12 = [list(range(a, a + 12)) for a in MOUTH_IDS]
mz = sum(cage[i].z for i in SLIT12) / 12
for ids, w, h_ in ((LIP12, .0285, .0060), (MID12, .0245, .0017), (SLIT12, .0234, .0007)):
    for k, i in enumerate(ids): a = radians(-90 + 180 * k / 11); cage[i].x, cage[i].z = w * cos(a) if k not in (0, 11) else 0, mz + h_ * sin(a)
for i in range(len(cage)):                     # mirror
    if cage[i].x > 1e-5: cage[other[i]] = Vector((-cage[i].x, cage[i].y, cage[i].z))
    elif other[i] == i: cage[i].x = 0
# relax the skin between the features, then make the smoothed lids pass through the drawn points
free = [i for i, p in enumerate(cage) if p.z > 1.405 and p.y < .02 and abs(p.x) < .125 and i not in goal and other[i] not in goal and i not in {*LIP12, *MID12, *SLIT12} and other[i] not in {*LIP12, *MID12, *SLIT12}]
pocket = {i for i in free if (Vector((abs(cage[i].x), cage[i].y, cage[i].z)) - ball).length < RADIUS + .0045 and cage[i].y > -.155}
free = [i for i in free if i not in pocket]
for _ in range(SMOOTH):
    for step in (.45, -.47):
        new = {i: cage[i].lerp(sum((cage[j] for j in near_[i]), Vector()) / len(near_[i]), step) for i in free}
        for i, q in new.items(): cage[i] = q
for v, p in zip(mesh.vertices, cage): v.co = (p - LIFT) * SCALE
others_ = [(m, m.show_viewport) for m in body.modifiers if m.type != 'SUBSURF']
for m, _ in others_: m.show_viewport = False
tight = {i: p for i, p in goal.items() if i not in SOFT12}
for _ in range(14):
    mesh.update(); bpy.context.view_layer.update(); ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    for i, p in tight.items():
        d = ((p - LIFT) * SCALE - ev.vertices[i].co) * .7; mesh.vertices[i].co += d; j = other[i]; mesh.vertices[j].co = Vector((-1, 1, 1)) * mesh.vertices[i].co
for m, on in others_: m.show_viewport = on
band = {*MID12, *SLIT12}; band |= {other[i] for i in band}; slots_ = [m.name for m in mesh.materials]
for f in mesh.polygons:
    if mesh.materials[f.material_index].name == 'Lips': f.material_index = slots_.index('Lash') if set(f.vertices) <= band else slots_.index('Skin')
mesh.update()
part = mesh.attributes.new('Face part', 'INT', 'POINT')         # names the lid and mouth points for the rig; right side +100
for start, ids in ((1, IN12), (21, EDGE12), (41, LIP12), (61, MID12), (81, SLIT12)):
    for k, i in enumerate(ids):
        part.data[i].value = start + k
        if other[i] != i: part.data[other[i]].value = start + k + 100
body.modifiers['Outline'].show_viewport = False; bpy.context.view_layer.update()
fine = bmesh.new(); fine.from_mesh(body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data); fine.faces.ensure_lookup_table(); ft = BVHTree.FromBMesh(fine)
fh = [(i, j) for i, j in ft.overlap(ft) if i < j and not set(fine.faces[i].verts) & set(fine.faces[j].verts)]
print('CHECK final surface crossings', len(fh), sorted({tuple(round(q, 2) for q in fine.faces[i].calc_center_median() / SCALE + LIFT) for i, j in fh})[:12])
fine.free(); body.modifiers['Outline'].show_viewport = True
bpy.context.view_layer.objects.active = body; body.select_set(True)
bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='ANGLE_BASED', margin=.004); bpy.ops.object.mode_set(mode='OBJECT')
body.use_mesh_mirror_x = True; body.show_wire = True; body.show_all_edges = True
sub.show_on_cage = False
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(target_file))
