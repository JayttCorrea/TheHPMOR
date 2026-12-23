"""What moves in each picture. Times are seconds from the start of the picture; places are metres.

s.camera(time, place, what it looks at, lens, roll, sharp, f)   leave a value out to use the storyboard picture's
s.face('Harry', .5)   half a metre in front of Harry's eyes        s.at('Spell red')   where a shape is
"""
import bpy
from math import radians, sin, cos
from mathutils import Vector
V = Vector; SHOTS = {}
WALK, RUN = .72, 2.1                                 # metres per second
def shot(f): SHOTS[f.__name__[1:]] = f; return f

@shot
def _01(s):                                          # along the marching line, into Hermione's eyes
    all = ('Hermione', 'Susan', 'Ron', 'Anthony', 'Ernie', 'Hannah', 'Lavender'); [s.go(n, (0, 0, 6 * WALK, 0), (13, 0, -7 * WALK, 0), ease='LINEAR') for n in all]; s.travel((0, -WALK, 0), 6); s.go('Flame yellow', (0, 0, 6 * WALK, 0), (13, 0, -7 * WALK, 0), ease='LINEAR'); s.clear((0, 7, 0), (0, -11, 0), 1.7)
    s.camera(0, (-2.75, 2.2, 1.25), s.face('Hannah'), 40, 0); s.camera(3, (-1.95, .35, 1.22), s.face('Ron'), 38, 0); s.camera(6); s.camera(8.4); s.camera(11.4, s.face('Hermione', .55, up=.02), s.face('Hermione'), 40, 0, f=1.2); s.camera(13, s.face('Hermione', .48, up=.02), s.face('Hermione'), 40, 0, f=1.2)
    return s.cycles()
@shot
def _02(s):                                          # both children, down to the hands as the spell starts, up to Draco's face while Draco still pushes; then Draco lets go, worn out
    lock = s.part('Padma Padlock'); face = s.face('Draco'); s.spell('Spell yellow', 3.9, .35, 7.6); s.show('Hit yellow', 4.25, 8.0)
    s.camera(0, s.H['at'] + V((-.05, -.18, .05))); s.camera(1.2); s.camera(3.3, lock + V((.06, -.46, .24)), lock + V((.05, 0, -.01)), 42, 0, lock, f=2); s.camera(4.7, lock + V((.03, -.42, .27)), lock + V((.04, 0, 0)), 42, 0, lock, f=2)
    s.camera(6.0, lock + V((-.34, -.86, -.02)), face + V((-.10, 0, -.05)), 40, 0, face, f=2); s.camera(10, lock + V((-.38, -.76, -.02)), face + V((-.08, 0, -.03)), 40, 0, face, f=2)
    for prop, before, push, after in (('Teeth', 0, 1, 0), ('Strain', 0, 1, 0), ('Squint', 0, 1, .1), ('Brows angry', .2, .6, -.7), ('Lids slant', .1, .35, -.4), ('Mouth open', 0, 0, .45), ('Smile L', 0, 0, -.4), ('Smile R', 0, 0, -.4)):
        s.slider('Draco', 'face', prop, (0, before), (3.3, before), (4.1, push), (7.9, push), (8.5, after), ease='BEZIER')
    for T in 'LR': s.slider('Draco', 'face', 'Blink ' + T, (0, .1), (3.3, .1), (4.1, .32), (7.9, .32), (8.4, .5), (8.9, .95), (9.3, .4), ease='BEZIER')
    s.slider('Draco', 'face', 'Sweat L', (0, 0), (4.6, 0), (5.2, .2), (6.2, .30), (9.6, .92), ease='BEZIER')
    return s.cycles()
@shot
def _02b(s):                                         # slides in until the padlock fills the picture
    p = s.part('Padma Padlock'); s.camera(0, s.H['at'] + V((-.12, -.22, .10))); s.camera(1.6); s.camera(4.2, p + V((-.03, -.16, .03)), p, 40, 8, f=2.5); s.camera(6, p + V((.01, -.13, .02)), p, 40, 10, f=2.5); return s.cycles()
@shot
def _03(s):                                          # from the acorns up to Tess, one lap around the friends, into the searching eyes, and out over everyone
    mid = V((.1, .8, 0)); low = s.rig('Tess').location.z; smooth = lambda t, a, b: (lambda x: x * x * (3 - 2 * x))(max(0, min(1, (t - a) / (b - a))))
    where = lambda t: radians(-45 + 33 * (t - 2.3)); far = lambda t: 4.0 + .45 * sin(t * .9)
    path = lambda t: mid + V((cos(where(t)) * far(t), sin(where(t)) * far(t), low + .35 + .35 * sin(t * .8 + 1)))
    s.fly('Tess', path)
    s.search('Tess', (0, -5, -7, -1.5), (3.9, -8, -2.5, -1.6), (5.0, -3, -9, -.8), (6.3, -8, -5.5, 1.4), (7.2, -3.5, -9, .9), (8.0, -8, -3.8, 1.2), (9.2, -4, -8, -1), (10.6, -8, -2, -1.8), wand=True)
    for prop, a, b in (('Squint', .25, .55), ('Brows angry', .6, .9)): s.slider('Tess', 'face', prop, (6.2, a), (6.7, b), (8.8, b), (9.4, a), ease='BEZIER')
    # the camera beside Tess: how far outward, forward and up from the head
    side = [(0, 1.8, -4.6, .5), (2.5, 1.8, -4.2, .5), (4.4, 2.0, -.1, 1.0), (5.4, 1.9, .7, .95), (6.7, .70, 1.02, .10), (8.5, .60, 1.04, .08), (10.4, 2.4, .5, 1.5), (12, 3.6, .3, 2.5)]
    def beside(t):
        for a, b in zip(side, side[1:]):
            if t <= b[0]: x = smooth(t, a[0], b[0]); return [p + (q - p) * x for p, q in zip(a[1:], b[1:])]
        return side[-1][1:]
    a = s.at('Gingersnap acorns') + V((.04, -.05, .03)); r = s.rig('Tess'); n = 48
    for i in range(n + 1):
        t = i * s.len / n; s.sc.frame_set(round(t * 24) + 1); bpy.context.view_layer.update(); head = s.face('Tess'); w = where(t); out, on = V((cos(w), sin(w), 0)), V((-sin(w), cos(w), 0)); o, f, u = beside(t)
        up = smooth(t, 1.7, 3.7); eye = smooth(t, 1.7, 2.5); wide = smooth(t, 8.6, 11); near = smooth(t, 5.6, 6.7) * (1 - smooth(t, 8.5, 9.6))
        start = a + V((.12 + .06 * t, -.42 - .04 * t, .20)); there = head + out * o + on * f + V((0, 0, u)); turn = V((there.x + out.x * 1.2, there.y + out.y * 1.2, 2.6)); at = start.lerp(turn, up).lerp(turn.lerp(there, up), up)      # out from under the circle first, then up
        aim = head.lerp(mid + V((0, 0, .8)), .16 * (1 - near) * up + .12 * wide); s.camera(t, at, a.lerp(aim, eye), 38 + (27 - 38) * up + 9 * near, 0, a.lerp(head, eye), 1.6 + 1.6 * up * (1 - near), ease='LINEAR' if 0 < i < n else 'BEZIER')
    s.sc.frame_set(0)
    return s.cycles()
@shot
def _03b(s):                                         # into Harry's cauldron, out of Zabini's
    h = s.at('Harry cauldron empty') + V((0, 0, .32)); z = s.at('Zabini cauldron small empty') + V((0, 0, .22)); s.camera(0); s.camera(2.8); s.camera(4.2, h + V((.02, -.22, .42)), h, 26, 0, f=3); s.camera(4.9, h + V((0, -.02, .03)), h + V((0, 0, -.25)), 22, 0, f=3)
    s.camera(4.96, z + V((0, -.03, .0)), s.face('Zabini'), 20, 0, f=3, cut=True); s.camera(6.4, z + V((.10, -.62, .24)), s.face('Zabini'), 34, 0, f=1.2); s.camera(9, z + V((.16, -.66, .26)), s.face('Zabini'), 35, 0, f=1.2)
    return s.cycles(still=('Harry', 'Zabini', 'Tracey'))
@shot
def _04(s):                                          # races ahead of the red spell, through the shield
    s.go('Goyle', (0, 1.9, 1.0, 1.0), (3.6, 0, 0, 0), (11, -.1, 0, .05)); s.show('Shield round', 4.4, None, .3); s.spell('Spell red', 5.0, .8); s.show('Hit red', 5.8, 6.9)
    g = s.at('Goyle Wand'); w = s.at('Shield round'); f = s.face('Harry'); s.camera(0, lens=26); s.camera(3.6); s.camera(4.7, g + V((-.42, -.50, .06)), s.face('Tracey'), 24, 0, f=3); s.camera(5.8, w + V((.22, -.12, .10)), s.face('Tracey'), 24, 0, f=3); s.camera(6.9, s.face('Harry', .55) + V((-.10, -.38, 0)), f, 32, 0, f=1.2); s.camera(8.6, s.face('Harry', .52) + V((-.12, -.38, 0)), f, 34, 0, f=1.2); s.camera(9.8); s.camera(11)
    return s.cycles()
@shot
def _04b(s):                                         # rolls right over while they fly
    a = radians(60); v = V((sin(a), -cos(a), 0)) * 2.6; m = 4.6; s.travel(v, m); s.go('Goyle', (0, *(v * -m)), (5.5, *(v * .9)), (9, *(v * (9 - m) + V((2.6, .6, 1.4)))), ease='LINEAR'); s.go('Neville', (0, *(v * -m)), (9, *(v * (9 - m))), ease='LINEAR')
    s.spell('Spell yellow', 4.1, .5); n = s.clear(V((0, 0, 0)) - v * 5, v * 5, 1.5) + s.clear(s.H['at'] - v * 5, s.H['at'] + v * 5, 1.25)
    s.camera(0, s.face('Neville') + V((.9, -1.0, .1)), s.face('Neville'), 32, -368); s.camera(1.6, s.face('Neville') + V((1.0, -1.1, .05)), s.face('Neville'), 32, -368); s.camera(4.2); s.camera(5.4); s.camera(9, s.H['at'] + V((-.5, -.2, .1)), s.H['look'] + V((.9, 0, .4)), 30, -4)
    return s.cycles(), n
@shot
def _05c(s):                                          # past Draco, into Goyle's eye
    s.camera(0, s.H['at'] + V((.05, -.35, .02))); s.camera(4.4); s.camera(6.2, s.face('Goyle', .32, side=.04, up=.03), s.face('Goyle', side=.067, up=.03), 34, 0, f=2); s.camera(7, s.face('Goyle', .02, side=.067, up=.03), s.face('Goyle', -.1, side=.067, up=.03), 60, 0, f=4); return s.cycles()
@shot
def _05b(s):                                         # Goyle's memory: swoops down, then circles the frozen group
    mid = V((.05, .25, .75)); h = s.H['at'] - mid; s.camera(0, V((-2.6, -5.6, 5.4)), mid, 26, 24); s.camera(2.4)
    for i, a in enumerate((18, 38, 58, 74)): r = radians(a); s.camera(4.2 + i * 1.9, mid + V((h.x * cos(r) - h.y * sin(r), h.x * sin(r) + h.y * cos(r), h.z * (1 - .10 * (i + 1)))), mid + V((0, 0, .1)), 33, 4 - i, sharp=s.face('Harry'), f=1.4)
    return s.cycles()
@shot
def _06(s):                                          # up from the liquid, along the stick, to Harry
    s.camera(0, V((.16, -.66, .66)), V((.02, -.38, .60)), 26, 0, f=2); s.camera(2.0, V((.14, -.80, .72)), V((0, -.05, .88)), 26, 0, f=2); s.camera(4.6); s.camera(9, s.H['at'].lerp(s.face('Harry'), .22), s.face('Harry').lerp(s.H['look'], .5)); return s.cycles()
@shot
def _06b(s):                                         # straight up, until the armies are toys
    ends = [((-4.6, -4.4), (-5.7, -1.4)), ((-8, 3.4), (-6.6, .6)), ((-1.6, 5.8), (.8, 5.7)), ((6.4, 5.4), (3.8, 5.6)), ((8.6, .4), (6.9, -1.2)), ((3.4, -4.6), (5.2, -2.8))]
    for o in list(s.sc.objects):
        if o.name.startswith('Pawn'):
            a, b = min(ends, key=lambda e: (V(e[0]) - o.location.to_2d()).length); d = (V(b) - V(a)) * .62; s.go(o.name, (2, 0, 0, 0), (7.6, d.x, d.y, 0))
    s.camera(0, V((-4.7, -8.2, 1.5)), V((-4.5, -4.2, .6)), 24, 0); s.camera(1.2, V((-4.4, -8.0, 2.6)), V((-4.2, -3.8, .5)), 24, 0); s.camera(4.2); s.camera(8, s.H['at'] + V((0, 0, 1.2)), lens=24)
@shot
def _07(s):                                          # through the glittering wall
    for n in ('Susan', 'Daphne', 'Ernie', 'Anthony'): r = s.rig(n).rotation_euler.z; s.go(n, (0, -sin(r) * 6, cos(r) * 6, 0), (2.4, 0, 0, 0), ease='LINEAR')
    s.show('Hit blue', 1.0, None, .3); s.show('Shield wall', 1.2, None, .5);
    su = s.face('Susan'); s.camera(0); s.camera(3.2); s.camera(5.4, V((.40, .62, 1.22)), su, 28, 0, f=1.6); s.camera(6.9, V((.42, .66, 1.24)), su, 30, 0, f=1.6); s.camera(8, V((.43, .70, 1.25)), su, 31, 0, f=1.6)
    return s.cycles(stop=2.5)
@shot
def _08(s):                                          # the space between them stretches, then snaps to her eyes
    all = ('Hermione', 'Ron', 'Seamus', 'Parvati', 'Lavender'); h = s.face('Hermione')
    for n in all: s.go(n, (0, 0, 5.0, 0), (5, 0, .5, 0), (8, 0, 0, 0), ease='LINEAR')
    dr = s.face('Draco'); s.camera(0, V((-.10, -6.0, 1.05)), V((.2, -1.45, 1.0)), 66, 0, sharp=dr, f=.5); s.camera(4.6, sharp=dr, f=.8); s.camera(5.3, s.H['at'], h + V((0, .4, 0)), 88, 0, sharp=h + V((0, .4, 0)), f=.6); s.camera(8, s.H['at'], h, 104, 0, f=.6); s.clear((-.1, -6, 0), (.1, -3, 0), .9)
    return s.cycles()
@shot
def _09(s):                                          # the world turns around Neville as he falls
    s.show('Hit red', 1.7, 2.6); s.spell('Spell yellow', 1.2, .5)
    for n in ('Spell blue', 'Spell blue.001', 'Spell blue.002'): s.spell(n, 5.0, .5, 10)
    s.go('Neville', (0, 0, 0, .55), (1.7, 0, 0, .6), (4.6, 0, 0, .1), (10, 0, 0, -.35)); n = s.face('Neville')
    for c in ('Nott', 'Tracey', 'Adam'): s.track(c, 'Neville', 0, 10)          # their wands follow him down
    s.camera(0, look=s.H['look'] + V((0, 0, .1))); s.camera(1.7, look=s.H['look'] + V((0, 0, .1))); s.camera(3.6, n + V((-.25, -1.9, -.35)), n + V((0, 0, .1)), 28, 184, f=.8); s.camera(5.4, roll=364); s.camera(10, roll=364, lens=29); return s.cycles()
@shot
def _09b(s):                                         # skims the ground, under his hand, up to his face
    n = s.face('Neville'); s.camera(0, V((1.5, -3.6, .07)), V((-.3, -1.2, .30)), 24, -10, sharp=n, f=1.2); s.camera(2.2, V((.15, -2.05, .10)), V((-.40, -1.2, .45)), 24, -6, sharp=n, f=1.2); s.camera(3.8, n + V((.32, -.72, -.05)), n, 34, 0, f=1); s.camera(4.8, n + V((.32, -.72, -.05)), n, 34, 0, f=1); s.camera(6.6); s.camera(10, lens=33); return s.cycles()
@shot
def _10b(s):                                          # once around the crossed blades while time stands still
    s.go('Neville', (0, -1.3, .3, -.42), (1.5, 0, 0, 0), (9, .05, 0, .03)); s.go('Neville blade', (0, -1.3, .3, -.42), (1.5, 0, 0, 0), (9, .05, 0, .03)); s.go('Hannah', (0, 1.6, 1.2, 0), (1.5, 0, 0, 0), ease='LINEAR'); s.show('Hit yellow', 1.4); s.camera(0)
    mid = s.H['look'].lerp(V((-.02, 0, 1.12)), .5); s.orbit(1.6, 9, mid, 1, sharp=V((-.02, -.2, 1.25)), f=2.2); s.camera(9.6); s.camera(11); return s.cycles(stop=1.6)
@shot
def _10e(s):                                         # his look down to Hannah, her spell back up to his chest
    ha, ne = s.face('Hannah'), s.face('Neville'); s.spell('Spell blue', 5.0, .8); s.camera(0); s.camera(1.6); s.camera(3.4, ha + V((-.75, -.55, .15)), ha, 34, 0, f=1); s.camera(4.6, ha + V((-.75, -.55, .15)), ha, 34, 0, f=1); s.camera(5.8, ne + V((.50, -.75, -.10)), ne, 32, 0, f=1); s.camera(7.0, ne + V((.50, -.75, -.10)), ne, 32, 0, f=1); s.camera(8.2, roll=0); s.camera(12, roll=0); s.fall('Neville', 7.3, 8.3, slide=(.32, -.42)); s.spin('Neville', 2, (7.3, 0), (8.3, 85)); return s.cycles()
@shot
def _11(s):                                          # under the cloth, up to Harry
    c = s.at('Harry cauldron empty'); h = s.face('Harry'); ha = s.face('Hannah'); s.camera(0); s.camera(1.6); s.camera(3.6, c + V((.20, -.55, .02)), c + V((-.04, -.05, .16)), 26, 0, f=2); s.camera(5.2, h + V((.55, -.70, -.10)), h, 32, 0, f=1); s.camera(6.0, h + V((.55, -.70, -.10)), h, 32, 0, f=1); s.camera(7.6, sharp=ha, f=.8); s.camera(12, s.H['at'].lerp(ha, .25), s.H['look'].lerp(ha, .5), sharp=ha, f=.9); return s.cycles(still=('Harry',))
@shot
def _11b(s):                                         # through Harry's green lens: the storm of light turns calm
    s.show('Splash', 1.9, 4.6, .5); s.show('Purple light', 2.3, None, .7); s.show('Purple filter', 2.3, 6.9, .06); s.show('Purple filter light', 2.3, 6.9, .06)
    lens = s.face('Harry', side=-.055); s.camera(0); s.camera(4.2); s.camera(6.0, s.face('Harry', .35, side=-.05), lens, 30, 0, f=3); s.camera(6.9, s.face('Harry', .058, side=-.055), s.face('Harry', -.2, side=-.055), 30, 0, f=4)
    e = s.face('Harry'); d = V((1.35, .05, 1.0)); s.camera(6.96, e, d, 24, 0, f=2.5, cut=True); s.camera(13, e + V((.35, -.02, .03)), d + V((0, 0, -.25)), 24, 0, f=2.5)
    for n in ('Harry', 'Harry cauldron empty'):
        if n == 'Harry': s.go(n, (6.9, 0, 0, 0), (6.96, 0, 0, -30), ease='CONSTANT')
    s.fall('Daphne', 8.4, 9.3); s.fall('Susan', 9.2, 10.1); s.show('Purple light', None, 11.6); return s.cycles()
@shot
def _12(s):                                          # into Zabini's lens, out of Dean's goggles
    for n in ('Shannon', 'Nita', 'Ellie', 'Raymond', 'Crabbe', 'Goyle'): r = s.rig(n).rotation_euler.z; s.go(n, (0, -sin(r) * 3.4, cos(r) * 3.4, 0), (2.6, 0, 0, 0), ease='LINEAR')
    z = s.face('Zabini', side=.055); d = s.face('Dean', side=-.055); s.camera(0); s.camera(3.0); s.camera(4.6, s.face('Zabini', .35, side=.05), z, 32, 0, f=3); s.camera(5.4, s.face('Zabini', .058, side=.055), s.face('Zabini', -.2, side=.055), 32, 0, f=4)
    s.camera(5.46, s.face('Dean', .058, side=-.055), s.face('Dean', -.2, side=-.055), 32, 0, f=4, cut=True); s.camera(7.0, s.face('Dean', .72), s.face('Dean'), 32, 0, f=1.4); s.camera(8.2, s.face('Dean', .76), s.face('Dean'), 32, 0, f=1.4); s.camera(9.8); s.camera(11); return s.cycles(stop=2.6)
@shot
def _13c(s):                                          # rides the spell to the lock, then falls with it
    a, b = V(s.obj('Spell yellow')['from']), s.at('Hit yellow'); d = (b - a).normalized(); p = s.at('Padlock open'); s.spell('Spell yellow', 5.4, .8, 6.7); s.show('Hit yellow', 6.2, 7.2); s.slider('Draco', 'settings', 'Outfit: Padlock', (0, 1), (6.9, 0)); s.show('Padlock open', 6.85, None, .08)
    s.go('Padlock open', (6.9, -.02, -.04, .22), (7.5, -.02, -.05, .24), (9.0, -.05, -.10, -.60)); s.spin('Padlock open', 1, (6.9, -30), (9.0, 200)); s.camera(0); s.camera(4.2); s.camera(5.3, a - d * .45 + V((0, -.10, .12)), b, 26, 0, f=2.5); s.camera(6.4, b + V((-.30, -.36, .05)), b + V((0, -.02, -.05)), 28, 0, f=2.5)
    s.camera(7.5, p + V((-.25, -.60, .22)), p + V((-.02, -.05, .20)), 32, 0, f=1.6); s.camera(9.0, p + V((-.30, -.62, -.42)), p + V((-.05, -.10, -.58)), 32, -8, f=1.6); s.camera(9.5, p + V((-.30, -.62, -.42)), p + V((-.05, -.10, -.58)), 32, -8, f=1.6); s.camera(10.4, p + V((-.40, -.72, .10)), s.face('Draco'), 34, -4, f=1.4); s.camera(11, p + V((-.40, -.72, .10)), s.face('Draco'), 35, -4, f=1.4); return s.cycles()
@shot
def _13d(s):                                         # up with the flying wand, looking down on both
    s.show('Hit yellow', .9, 1.8); s.go('Flying wand', (0, .10, .05, -.45), (1.0, .10, .05, -.45), (3.0, -.10, .1, .95), (4.6, -.35, .2, -1.35)); s.spin('Flying wand', 1, (0, 0), (1.0, 0), (4.6, 1080), ease='LINEAR'); s.camera(0); s.camera(1.0); s.camera(3.0, V((.10, -1.0, 3.3)), V((0, .0, .7)), 24, 366, sharp=V((.02, -.25, 2.4)), f=1.4); s.camera(4.6, roll=366); s.camera(8, lens=32, roll=366); s.relax('Hermione', 2.0, 3.0, 'foot_ik.R', 'foot_ik.L', 'hips', 'knee.R'); s.fall('Draco', 5.0, 5.8); s.spin('Draco', 2, (5.0, 0), (5.8, 48)); return s.cycles()
@shot
def _14d(s):                                          # runs backward before Padma, then lets all of Dragon run past
    all = ('Padma', 'Dean', 'Crabbe', 'Raymond', 'Goyle'); t0 = 5.0
    for n in all: s.go(n, (0, 0, RUN * t0, 0), (8, 0, -RUN * (8 - t0), 0), ease='LINEAR')
    s.spell('Spell red', 3.0, .5); s.go('Purple light', (0, 0, RUN * t0, 0), (6.3, 0, -RUN * 1.3, 0), (8, 0, -RUN * 1.3, 0), ease='LINEAR')
    s.drift((0, 0, RUN * t0, 0), (6.3, 0, -RUN * 1.3, 0), (8, 0, -RUN * 1.3, 0))
    n = s.clear((0, 13, 0), (0, -14, 0), 2.6); s.camera(0); s.camera(6.3); s.camera(8, s.H['at'] + V((-.35, 0, -.2)), s.H['look'] + V((.1, 0, .05)), 24, 0, f=2.5); return s.cycles(), n
@shot
def _15(s):                                          # from inside the open padlock, up into the rain
    p = s.at('Padlock open'); d = s.face('Draco'); s.camera(0, p + V((.16, -.22, .10)), p + V((.0, 0, .02)), 32, 0, f=2); s.camera(1.6, p + V((.18, -.30, .10)), p + V((.0, 0, .04)), 32, 0, f=2); s.camera(3.4); s.camera(5.6); s.camera(7.6, V((.80, -2.10, .62)), V((-.02, -.86, .16)), 32, 0, sharp=d, f=1.2); s.camera(9.8, V((.76, -2.00, .58)), V((.02, -.88, .14)), 33, 0, sharp=p, f=1); s.camera(16, V((.3, -2.6, 6.8)), V((-.05, -.1, .2)), 28, 14, f=2.5)
    s.go('Rain', *[(i / 24, 0, 0, .9 - (i % 6) * .36) for i in range(16 * 24)], ease='LINEAR'); return s.cycles()
