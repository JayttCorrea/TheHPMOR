"""Build and draw the storyboard scenes.

  blender --background --python pictures.py -- "Scene 01" "Scene 02"

Warning: this replaces "Scene 01.blend" and its picture. If you changed a scene by hand, use draw.py instead.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent)); import stage; from stage import *
BOARDS = {}
GUARD = 5.6                                          # how high the lowest part of the guard's flight is, in metres (scene 3)
def board(f): BOARDS['Scene ' + f.__name__[1:]] = f; return f

def soldiers(rows, action='Base Run', face='shouting'):      # name, x, y, facing
    r = []
    for n, x, y, f in rows: c = Child(n, x, y, f); c.act(action, 1 + (sum(map(ord, n)) * 5) % 16); c.face(face); r.append(c)
    return r
def sit(c, x=0):                                      # on the ground, legs forward
    c.move('hips', (0, 0, -.62)); c.turn('hips', x=-12); c.turn('spine', x=14); c.turn('chest', x=8)
    for t in 'LR': c.foot(t, .02, -.62, .02, -55, 8); c.move('knee.' + t, (0, -.2, .5))
    return c
def kneel(c, down='R', lean=12):                      # one knee on the ground
    up = 'L' if down == 'R' else 'R'; c.move('hips', (0, 0, -.36)); c.turn('spine', x=lean); c.foot(up, .02, -.22, 0); c.foot(down, 0, .34, .05, 62); c.move('knee.' + down, (0, .1, -.55)); return c
def crouch(c, k=1): c.move('hips', (0, .10 * k, -.20 * k)); c.turn('hips', x=14 * k); c.turn('spine', x=12 * k); c.foot('L', .06, -.12, yaw=12); c.foot('R', .06, .16, yaw=14); return c
def held(c, name, at, scale=1, rot=(0, 0, 0), bone='chest'): return c.attach(shape(name, label=f'{c.name} {name.lower()}'), bone, at, rot, scale / c.k)

def grey(c, small=False, on=True): return held(c, 'Cauldron small empty' if small else 'Cauldron empty', (0, -.42, .80 if small else .70), 1)
def shaping(c, small=False):                         # walking, wand on the thing being made
    grey(c, small); c.arm('L', (.35, -.25, -.9), (-.35, -.85, .05)); c.arm('R', (-.55, -.30, -.70), (.10, -.80, .30), (.55, -.60, -.45))
def blade(c, t='R'): tip = c.tip(); h = c.tip(.12); e = shape('Glowing blade', h, label=c.name + ' blade'); e.rotation_euler = (tip - h).to_track_quat('Z', 'Y').to_euler(); return e

@board
def _01():                                           # Sunshine marches: Hermione right, looking into the empty side; the others in a line behind her
    forest(1, [(0, 0, 3.4), (-1.5, -3, 3), (-1, 4, 3)], near=[('Tree C', 1.75, -.75), ('Tree A', -4.0, 3.2), ('Tree B', 2.6, 5.5)])
    shape('Flame yellow', (-1.0, -.7, 1.32), -10, .8)
    h = Child('Hermione', .50, -.55, -14); h.act('Base Walk', 3); h.face('worried', Blink=.28); h.look((-2.6, -1.6, 1.25), .85)
    s = Child('Susan', -.02, .55, 4); s.act('Base Walk', 15); s.face('worried'); s.look((.5, -.55, 1.2), .8)
    for n, x, y, f, look, at in (('Ron', -.72, 1.35, 4, 'angry', (.15, .35, 1.2)), ('Anthony', -.05, 2.3, 0, 'worried', (-.9, 1.3, 1.2)), ('Ernie', -1.35, 2.3, 6, 'determined', None), ('Hannah', -1.9, 3.5, 6, 'calm', None), ('Lavender', -1.3, 4.3, 5, 'calm', None)):
        c = Child(n, x, y, f); c.act('Base Walk', 1 + sum(map(ord, n)) % 24); c.face(look); c.look(at) if at else None
    camera((-.05, -3.0, 1.02), (-.03, .2, .98), 34); focus(h); finish()

@board
def _01b():                                          # why Hermione is angry later: a whispered fear, away from the others
    forest(41, [(0, 0, 3.0), (0, -3, 3), (-1, 5, 2.6)], near=[('Tree C', 2.3, 2.6), ('Tree A', -2.9, 4.0)])
    h = Child('Hermione', -.34, -.45, 24); h.act('Base Walk', 3); h.face('worried', Eyes_wide=.35, Mouth_open=.3); h.look((.42, -.75, 1.22), .8)
    s = Child('Susan', .27, -.30, -26, wand=False); s.act('Base Walk', 15); s.face('worried', Brows_angry=.2); s.look((-.30, -.62, 1.28), .8); s.put_hand('R', h.world('shoulder.L', (.02, .15, .04)), (-.9, -.2, -.1), (0, 0, -1), (.2, -.2, -1))
    for n, x, y, f in (('Ron', -1.9, 4.2, 6), ('Anthony', -1.1, 4.9, 4), ('Ernie', -2.5, 5.4, 8)): c = Child(n, x, y, f); c.act('Base Walk', 1 + sum(map(ord, n)) % 24); c.face('calm')
    camera((.16, -2.35, 1.12), (.02, .0, 1.10), 40, light=10); focus(h, .7); finish()
@board
def _02():                                           # Dragon makes gloves, like putting on a ring: Padma gives the hand, Draco holds it from below and points the wand at the padlock
    forest(2, [(0, 0, 3), (-1.4, -1.6, 2.4), (2.4, 2.0, 2.2)], near=[('Tree C', 2.6, 3.2), ('Tree A', -1.9, 4.2)])
    p = Child('Padma', -.45, .0, 86, wand=False); p.stand(.02); p.turn('spine', x=2); p.face('calm'); w = Vector((-.155, .02, .80)); p.put_hand('L', w, (1, -.12, -.10), (-.1, 0, -1), (-.2, .5, -1)); p.fingers('L', index=.02, middle=.05, ring=.08, little=.12); p.P['hair']['Swing back'] = -.30
    lock = p.world('hand.L', (-.025, .045, -.052)); d = Child('Draco', .285, .03, -88); d.stand(.03, -.06); d.turn('spine', x=8); d.face('tired', Blink=.25, Mouth_open=.3)
    d.put_hand('L', w + Vector((.168, -.012, -.066)), (-1, .10, .02), (0, 0, 1), (.2, -.5, -1)); d.fingers('L', index=.10, middle=.10, ring=.12, little=.16, thumb=.25)
    d.set(**{'Outfit: Glove': 0, 'Outfit: Padlock': 0}); d.point_wand(lock, .11, (-.86, -.24, -.36), (.4, .7, -.9)); d.cast('Spell yellow', lock, .45, aim=False); shape('Hit yellow', lock + Vector((.012, -.02, .012)), -10, .24)
    near = lock + Vector((-.02, -.24, .10)); p.look(lock, .42, near + Vector((.05, 0, 0))); d.look(lock, .42, lock + Vector((-.02, -.13, .05)))    # eyes a little towards the camera: from there it is the same spot, and the iris shows
    p.face('calm', Blink=.15); d.face('effort', Sweat_L=.42)
    c = Child('Goyle', 2.12, 2.9, -30, wand=False, face='calm'); c.stand(.05); c.look(lock)
    shape('Flame red', (-.10, 3.2, 1.72), -30, 1.1); camera((-.10, -1.95, 1.12), (-.07, .05, .98), 38, light=10); focus(lock, .9); finish()
@board
def _02b():                                          # the clue: a padlock on the glove
    forest(22, [(0, 0, 3), (0, -3, 3)], near=[('Tree C', -2.2, 3.0), ('Tree A', 2.4, 3.4)])
    p = Child('Padma', .27, .30, 0, wand=False); p.stand(); p.arm('L', (.35, -.25, -.9), (-.78, -.50, .14)); p.face('smirk'); g = p.world('hand.L', (0, .03, 0))
    d = Child('Draco', -.62, 1.15, 22); d.set(**{'Outfit: Glove': 0, 'Outfit: Padlock': 0}); d.stand(.05); d.turn('spine', x=20); d.face('tired', Mouth_open=.4); d.turn('head', x=14); d.arm('R', (-.2, -.3, -.9), (0, -.3, -1)); d.arm('L', (.2, -.4, -.9), (-.2, -.3, -1))
    camera((g.x - .10, g.y - .62, g.z + .05), (g.x - .10, g.y, g.z + .045), 34, light=0); focus(g, 1.0); finish()

@board
def _02c():                                          # where Goyle comes from: Draco sends two brooms to the left, towards Chaos
    forest(42, [(0, 0, 3.6), (-2.5, 1.5, 3.2), (0, -4, 3)], near=[('Tree C', 3.0, 2.8), ('Tree A', -4.4, 4.4)])
    d = Child('Draco', 1.02, -.75, -76); d.stand(.06, .1); d.face('shouting'); d.aim(d=(.10, -.92, .22)); d.look((-1.2, -.9, 1.9), .8); d.arm('L', (.35, .05, -.9), (.1, -.45, -.8))
    g = Child('Goyle', -.42, -.15, -72, z=.86, wand=False); g.ride('Base Broom Fast', 1); g.rig.rotation_euler.x = radians(-16); g.face('determined'); g.look((-3.4, -1.6, 2.4), .7)
    y = Child('Dylan', -1.55, 1.15, -72, z=1.36, wand=False); y.ride('Base Broom Fast', 11); y.rig.rotation_euler.x = radians(-18); y.face('determined'); y.look((-4.4, -.4, 3.0), .7)
    for n, x, yy, f, k in (('Padma', 1.72, .75, -62, 'determined'), ('Crabbe', 2.35, 1.9, -58, 'calm'), ('Dean', .50, 3.0, -40, 'surprised')): c = Child(n, x, yy, f, wand=False, face=k); c.stand(.05); c.look((-.9, .2, 1.9))
    shape('Flame red', (1.45, 1.6, 2.0), -20, 1.0); camera((.12, -3.9, .72), (-.02, 0, 1.22), 31, 3, light=-8); focus(g, 1.0); finish([((-.75, -.4, 1.05), (-1.45, -.4, 1.30)), ((-1.95, .9, 1.62), (-2.65, .9, 1.88))])
@board
def _03():                                           # Tess guards from the air, 6 m up, eyes outward; below, Chaos collects acorns
    forest(3, [(.1, .8, 9)], near=[('Tree C', -7.5, 8.2), ('Tree A', 7.8, 7.6), ('Tree B', 1.2, 11), ('Bush', -3.6, 3.9), ('Bush', 4.0, 3.4), ('Rock', 3.4, -2.2)], count=60)
    s = Child('Shannon', .02, -.55, -58, wand=False, face='happy'); s.stand(.05); held(s, 'Bag', (0, -.42, 1.02), .95); s.arm('L', (.3, -.4, -.7), (-.15, -.8, .35)); s.arm('R', (-.3, -.4, -.7), (.15, -.8, .35)); s.look((-1, -.7, 1.15), .8)
    g = Child('Gingersnap', -1.08, -.62, 62, wand=False, face='worried'); g.stand(.02, .12); g.turn('spine', x=10); g.look((-.35, -.7, 1.0), .8); g.cup('Acorn')
    n = Child('Nita', .98, 1.1, 66, wand=False, face='smile'); n.stand(); n.arm('R', (-.1, -.5, -.7), (.05, -1, .15)); a = Child('Adam', 1.92, 1.1, -66, wand=False, eyes='Green glasses', face='smile'); a.stand(); a.arm('L', (.1, -.4, -.8), (-.1, -.9, .1))
    m = n.world('hand.R', (0, .13, 0)); shape('Green glasses', m + Vector((.02, -.05, -1.18)), 0, .74)
    t = Child('Nott', -1.25, 3.0, 5, face='angry'); t.stand(); t.arm('R', (-.4, 0, -.8), (.5, -.35, .1)); t.arm('L', (.4, 0, -.8), (-.5, -.35, .1)); t.look((0, -.5, 1.1))
    q = Child('Tess', .1, -3.2, 90, z=GUARD, eyes='Green glasses'); q.ride('Base Broom Cruise', 1); q.face('determined', Squint=.25); q.P['hair']['Swing back'] = .5; q.aim(d=(-.45, -.75, -.30), bend=.35); q.look((3.6, -10, 5.2), .8)
    camera((1.5, -5.5, GUARD + 2.3), (.60, -2.4, GUARD + .30), 23, light=20); focus(q, 2.8); finish([((-.55, -3.2, GUARD + .9), (1.6, -3.0, GUARD + .9))])
@board
def _03b():                                          # the secret: Harry left and near, Zabini right and further
    forest(13, [(0, 0, 3), (.3, -4, 3), (.4, 4, 2.4)], near=[('Tree A', -2.2, 2.6), ('Tree C', 2.7, 3.4)])
    h = Child('Harry', -.42, -.35, 16, eyes='Green glasses'); h.act('Base Walk', 5); h.face('determined', Smile=0); shaping(h); h.look((.25, -1.4, .95), .7)
    z = Child('Zabini', .78, .85, -6, eyes='Green glasses'); z.act('Base Walk', 17); z.face('tired', Mouth_open=.3); shaping(z, True); z.turn('spine', x=12); z.look((.7, -.4, .9), .8)
    t = Child('Tracey', .18, 2.9, 10, eyes='Green glasses'); t.act('Base Walk', 3); t.face('determined'); t.look((-4, 0, 1.3))
    for c, sm in ((h, 0), (z, 1)): shape('Hit yellow', c.tip() + Vector((0, -.04, -.02)), 0, .32)
    camera((.12, -2.6, .95), (.10, .2, .92), 33, light=10); focus(h, .7); finish()

@board
def _03c():                                          # the guard sees the enemy: over Dylan's shoulder, Tess points straight at him and screams
    forest(43, [(0, -2, 6.5), (0, 4, 4)], near=[('Tree C', -5.0, 6.5), ('Tree A', 4.6, 6.8), ('Tree B', -1.6, 9.5)], count=60)
    y = Child('Dylan', 1.02, -4.15, 222, z=GUARD - .25); y.ride('Base Broom Fast', 1); y.face('angry'); y.look((-.5, -1.2, GUARD + 1), .7); at = Vector(y.world('chest'))
    q = Child('Tess', -.55, -2.85, 40, z=GUARD, eyes='Green glasses'); q.ride('Base Broom Hover', 5); q.face('shouting', Eyes_wide=.5); q.aim(at, bend=.15); q.look(at, .8, at + Vector((-.4, -.6, .3))); q.P['hair']['Swing back'] = .4
    camera((.20, -5.95, GUARD + 1.05), (.10, -2.0, GUARD + .76), 31, -5, light=14); focus(q, 1.2); finish()
@board
def _03d():                                          # the trick: all shoot at Dylan far away; Goyle near, dark, behind Harry's back
    forest(44, [(0, 0, 3.6), (.2, -4, 2.2), (0, 5, 4)], near=[('Tree C', 2.05, -1.7), ('Tree A', -2.6, -1.4), ('Tree A', 3.4, 3.4)])
    y = Child('Dylan', .10, 3.5, -20, z=1.95, wand=False); y.ride('Base Broom Hover', 5, red=True); y.rig.rotation_euler.y = radians(24); y.rig.rotation_euler.x = radians(-16); y.face('scared', Mouth_open=1); y.arm('L', (.8, -.2, .5), (.5, -.3, .8)); at = Vector((.0, 3.4, 2.22)); shape('Hit yellow', at + Vector((-.05, -.30, -.05)), 0, 1.3)
    for n, x, yy, f, e in (('Nott', -1.35, 2.1, 150, 'Green glasses'), ('Adam', .72, 2.4, 195, 'Green glasses'), ('Ellie', -.55, 2.9, 165, None)): c = Child(n, x, yy, f, eyes=e); c.stand(.08, .12); c.face('shouting'); c.look(at); c.cast('Spell yellow', at, .8, .8)
    h = Child('Harry', -.62, .55, 118, eyes='Green glasses'); h.stand(.05, .08); shaping(h); h.face('surprised'); h.look((.0, 4, 2.4), .7); z = Child('Zabini', .10, 1.05, 236, eyes='Green glasses'); z.stand(.05, .06); shaping(z, True); z.look((.1, 4, 2.4), .7)
    t = Child('Tracey', -1.40, .35, 75, eyes='Green glasses'); t.stand(.08, .1); t.face('surprised'); t.look((.8, -1.8, 1.5), .9); t.arm('R', (-.3, -.35, -.85), (-.1, -.85, -.3))
    g = Child('Goyle', .92, -1.75, 208, z=.66); g.ride('Base Broom Fast', 1); g.face('angry'); g.aim((-.55, .55, 1.2)); g.look((-.5, .5, 1.2), .8)
    camera((.30, -4.25, 1.62), (-.10, .8, 1.32), 28, 0, light=16); focus((.92, -1.75, 1.6), 1.6); finish([((.62, -1.2, 1.12), (.02, -.1, 1.05))])
@board
def _04():                                           # broom attack: Chaos left, Goyle comes from the right on a falling line
    forest(4, [(0, 0, 3.8), (0, -4, 4), (3, 2, 2.4)], near=[('Tree C', -2.75, 1.9), ('Tree A', 3.7, 3.4)])
    g = Child('Goyle', 1.45, .15, -78, z=1.02); g.ride('Base Broom Fast', 1); g.rig.rotation_euler.x = radians(18); g.face('angry'); g.look((-.6, -2.2, 1.9), .8)
    t = Child('Tracey', -.72, -.05, 80, eyes='Green glasses'); crouch(t, .8); t.face('shouting'); t.aim((.9, .1, 1.5)); t.arm('L', (.5, .3, -.6), (.3, -.3, -.6)); hit = t.line(.26); e = shape('Shield round', hit, 72, 1.2); shape('Hit red', hit + Vector((.07, -.05, .06)), -20, 1.0); g.cast('Spell red', hit, 1.1)
    h = Child('Harry', -1.52, -.25, 62, eyes='Green glasses'); crouch(h, .8); shaping(h); h.face('scared'); h.look((1, 0, 1.6)); z = Child('Zabini', -2.42, 1.05, 60, eyes='Green glasses'); crouch(z, .8); shaping(z, True); z.face('scared'); z.look((1, .1, 1.6))
    d = Child('Dylan', 1.95, 3.0, 75); d.lie(-90, .13); d.face('asleep'); d.arm('L', (.8, 0, -.4), (.6, 0, -.5)); d.arm('R', (-.8, 0, .4), (-.4, 0, .8))
    camera((-.25, -3.6, .82), (-.12, .2, 1.08), 31, 3, light=20); focus(t, 1.0); finish([((1.45, -.3, 2.12), (.65, -.3, 1.92))])
@board
def _04b():                                          # the chase, between dark trunks
    forest(24, [(0, 0, 2.8), (.6, -3.4, 2.6), (0, 3.4, 2.4), (1.6, 6, 2.6)], near=[('Tree C', -1.72, -1.6), ('Tree B', -.9, 4.4), ('Tree A', -4, 3), ('Tree A', 3.6, 3.4)], count=80, size=22)
    g = Child('Goyle', .72, -.65, 60, z=.88); g.ride('Base Broom Fast', 1); g.rig.rotation_euler.y = radians(-16); g.face('determined', Eyes_wide=.3); g.look((-.05, -2.3, 1.75))
    n = Child('Neville', -1.02, .75, 64, z=.92); n.ride('Base Broom Fast', 13); n.rig.rotation_euler.y = radians(18); n.face('shouting'); n.P['hair']['Swing back'] = .8
    n.cast('Spell yellow', (.42, .35, 1.50), 1.2, bend=.1); camera((.30, -3.7, 1.25), (.05, 0, 1.58), 32, -8, light=10); focus(g, .8); finish([((-.75, 0, 1.05), (.10, -.2, 1.12))])

@board
def _04c():                                          # after the chase: brave, and shaking
    forest(45, [(0, 0, 3.2), (0, -3, 2.6), (.6, 4, 2.6)], near=[('Tree C', -2.6, 2.6), ('Tree A', 3.0, 3.8)])
    n = Child('Neville', -.26, -.45, 16, wand=False); n.stand(.05); n.turn('spine', x=8); n.face('worried', Eyes_wide=.5, Mouth_open=.3); L = n.world('chest')
    for t, x in (('L', 1), ('R', -1)): n.put_hand(t, Vector(L) + Vector((.10 + .13 * x, -.33, .02)), (-.12 * x + .28, -1, .12), (0, 0, -1), (.6 * x, .3, -1)); n.fingers(t, index=.05 if x > 0 else .22, middle=.18, ring=.10 if x > 0 else .3, little=.2, thumb=.1)
    n.look(Vector(L) + Vector((.12, -.75, .10)), .4, Vector(L) + Vector((.12, -.62, .05))); n.P['hair']['Swing side'] = .4
    b = n.broom(); b.parent = None; b.matrix_parent_inverse.identity(); b.location = (.70, -.35, .05); b.rotation_euler = (0, 0, radians(38)); b.scale = (n.k,) * 3
    t = Child('Nott', .82, 1.05, -30); t.act('Base Walk', 5); t.face('smile'); t.look((-.26, -.45, 1.2), 1); h = Child('Harry', 1.75, 2.6, -14, eyes='Green glasses'); h.act('Base Walk', 14); shaping(h); h.face('worried'); h.look((-.2, -.4, 1.2), .8)
    camera((.22, -2.45, 1.10), (.06, 0, 1.0), 36, light=10); focus(n, .8); finish()
@board
def _05():                                           # the report: Goyle left, his arms show something big and round; Draco right
    forest(46, [(0, 0, 3.2), (0, -4, 3), (0, 4, 2.2)], near=[('Tree C', -2.9, 2.6), ('Tree A', 2.9, 3.2)])
    g = Child('Goyle', -.62, -.05, 14, wand=False); g.stand(.06); g.face('worried', Mouth_open=.5, Eyes_wide=.3); C = Vector(g.world('chest')); f = Vector((.24, -.97, 0)); s = Vector((.97, .24, 0))
    for t, x in (('L', 1), ('R', -1)): g.put_hand(t, C + f * .27 + s * .27 * x + Vector((0, 0, -.06)), f * .8 - s * .45 * x + Vector((0, 0, -.1)), -s * x, s * x * .8 + Vector((0, 0, -.5))); g.fingers(t, index=.15, middle=.18, ring=.2, little=.22, thumb=.1)
    d = Child('Draco', .72, -.18, -56); d.stand(.05); d.face('tired', Brows_angry=.3, Blink=.2, Sweat_L=.3); d.look((-.55, -.35, 1.15), .85); d.arm('L', (.3, -.2, -.9), (-.1, -.6, -.7)); g.look((.68, -.45, 1.25), .85)
    p = Child('Padma', .30, 1.25, -20, wand=False, face='worried'); p.stand(); p.look((-.5, -.1, 1.0), .9); c = Child('Dean', 1.45, 1.35, -36, wand=False, face='surprised'); c.stand(.04); c.look((-.5, -.1, 1.0), .9)
    camera((.04, -2.75, 1.08), (.04, .1, .98), 35, light=6); focus(g, .9); finish()
@board
def _05b():                                          # what he saw from the air: green glasses, and something round and grey
    forest(25, [(0, 0, 3.6), (0, -3, 2.6)], near=[('Bush', -1.9, 1.5), ('Bush', 2.1, 1.2)], count=30)
    h = Child('Harry', .38, .30, -6, eyes='Green glasses'); h.stand(); shaping(h); h.face('worried'); h.look((0, -1.5, 2.6), .7)
    for n, x, y, f in (('Adam', -.52, -.35, 6), ('Ellie', -1.05, .85, 14), ('Nott', 1.18, .75, -14)): c = Child(n, x, y, f, eyes='Green glasses', face='surprised' if n != 'Nott' else 'angry'); c.stand(.05, .06); c.look((0, -2.2, 3.0), 1.1); c.aim((.2, -2.2, 2.9)) if n != 'Ellie' else None
    camera((-.1, -2.65, 2.95), (.02, .42, .74), 33, 4, light=10); focus((-.52, -.35, 1.15), 1.0); finish()
@board
def _05c():                                           # Goyle reports: over Draco's shoulder, Goyle's hands make the goggles
    forest(5, [(-.3, 0, 2.6), (.6, -2.4, 2.4), (-.8, 3, 2.4)], near=[('Tree C', -2.7, 2.2), ('Tree A', 2.4, 4.6)])
    g = Child('Goyle', -.36, .35, 20, wand=False); g.stand(.05); g.face('worried', Mouth_open=.4, Eyes_wide=.4)
    g.goggles()
    d = Child('Draco', .60, -.78, 208, wand=False); d.stand(); d.face('smirk'); d.look((-.36, .35, 1.2), 1); d.reach('R', (-.07, -.30, 1.36), (.3, .12, .9), (-.5, -.3, .8))
    c = Child('Dean', -1.45, 2.1, 22, wand=False, face='surprised'); c.stand(); c.look((-.36, .35, 1.25))
    camera((.52, -2.25, 1.22), (.08, .2, 1.08), 34, light=-10); focus(g, .7); finish()
@board
def _05d():                                          # the order: copy what you do not understand. Two goggles are being made; Draco smiles between them
    forest(47, [(0, 0, 3.2), (0, -4, 3), (0, 4, 2.2)], near=[('Tree A', -2.9, 3.0), ('Tree C', 2.8, 3.4)])
    d = Child('Draco', .04, .12, -4, wand=False); d.stand(.05); d.face('smirk'); d.look((.1, -2.4, 1.3), .6); d.reach('L', (.12, -.30, 1.12), (-.9, -.1, .1), (.7, -.2, 1.0)); d.reach('R', (-.12, -.27, 1.05), (.9, -.1, .1), (-.7, -.2, .95))
    for n, x, y, f, k in (('Padma', .98, -.25, -28, 'determined'), ('Dean', -.94, -.30, 28, 'surprised')):
        c = Child(n, x, y, f); c.stand(.05); q = 1 if x > 0 else -1; v = Vector((sin(radians(f)), -cos(radians(f)), 0)); u = Vector((cos(radians(f)), sin(radians(f)), 0)); C = Vector(c.world('chest')); w = C + v * .30 + u * .06 + Vector((0, 0, -.02))
        c.put_hand('L', w, v * .5 - u * .8 + Vector((0, 0, .1)), (0, 0, 1), u * .6 + Vector((0, 0, -1))); at = w - u * .10 + v * .05 + Vector((0, 0, .10)); e = shape('Green goggles', at, f, .72); e.location = at - Matrix.Rotation(radians(f), 3, 'Z') @ (Vector((0, -.17, 1.62)) * .72)
        c.face(k); c.look(at, .45, at); c.point_wand(at + u * -.02, .06, u * .75 + v * .25 + Vector((0, 0, -.45)), -u * .8 + Vector((0, 0, -.6))); shape('Hit yellow', at + u * -.09 + Vector((0, -.10, .05)), 0, .22)
    g = Child('Goyle', -.95, 1.9, 14, wand=False, face='worried'); g.stand(.05); g.look((0, .5, 1.2)); camera((.04, -2.75, 1.16), (.03, .1, 1.04), 33, light=6); focus((.0, -.1, 1.1), 1.4); finish()
@board
def _06():                                           # the brew: a triangle of heads over the cauldron
    forest(6, [(0, 0, 3), (.2, -4, 3), (0, 3, 1.6)], near=[('Tree C', -2.5, 2.6), ('Tree A', 2.8, 3.0)])
    shape('Cauldron', (0, -.40, 0), 20, 1.2); shape('Acorns', (-.60, -.75, 0), 30, 1.2); shape('Bag', (-1.02, -.35, .2), 30, .85); shape('Cloth', (.78, -.60, .10), 10, .8)
    h = Child('Harry', -.02, .30, 0, wand=False); crouch(h, 1.0); h.face('smirk', Brows_up=.2); h.look((0, -.62, .52), .6); h.arm('R', (-.1, -.62, -.7), (.10, -.95, .0)); h.fist('R'); h.arm('L', (.3, -.35, -.8), (-.25, -.9, -.25))
    k = h.world('hand.R', (0, .06, 0)); low = Vector((.06, -.46, .18)); e = shape('Stick', low); e.rotation_euler = (k - low).to_track_quat('Z', 'Y').to_euler(); e.scale = (1.6, 1.6, ((k - low).length + .16) / .7)
    z = Child('Zabini', -.92, .22, 58, wand=False, face='worried'); crouch(z, 1.2); z.look((-.08, -.42, .50)); z.cup('Acorn', .36, .16)
    n = Child('Neville', .92, .25, -58, wand=False, face='surprised'); crouch(n, 1.2); n.look((.08, -.42, .50), .7); n.arm('L', (.2, -.2, -.9), (0, -.6, -.7)); n.arm('R', (-.2, -.2, -.9), (0, -.6, -.7))
    camera((.0, -2.45, .84), (0, .1, .66), 32, light=8); focus(h, .8); finish()
@board
def _06b():                                          # from above: three pairs, each on a collision line
    r = random.Random(5); shape('Ground'); groups = [('Sunshine', -4.6, -4.4), ('Chaos', -8.0, 3.4), ('Chaos', -1.6, 5.8), ('Dragon', 6.4, 5.4), ('Dragon', 8.6, .4), ('Sunshine', 3.4, -4.6)]; aims = [(-5.7, -1.4), (-6.6, .6), (.8, 5.7), (3.8, 5.6), (6.9, -1.2), (5.2, -2.8)]
    for (n, x, y), sz in zip(groups, (14, 8, 8, 11, 14, 14)):
        for i in range(sz): shape('Pawn ' + n, (x + (i % 4) * .85 - 1.3 + r.uniform(-.1, .1), y + (i // 4) * .85 - 1.0 + r.uniform(-.1, .1), 0), 0, .78)
    lines = list(zip([(x, y, 1) for _, x, y in groups], [(x, y, 1) for x, y in aims])); n = 0; k = 0
    while n < 70 and k < 9000:
        k += 1; x, y = r.uniform(-15, 15), r.uniform(-7.2, 11)
        if any((x - a) ** 2 + (y - b) ** 2 < 10.5 for _, a, b in groups) or any((Vector(a).lerp(Vector(b), q / 4) - Vector((x, y, 1))).length < 2.3 for a, b in lines for q in range(5)): continue
        shape(r.choice(('Tree A', 'Tree B', 'Tree C')), (x, y, -2.8), r.uniform(0, 360), r.uniform(.5, .68)); n += 1
    camera((0, -5.0, 16.0), (0, .5, 0), 24); finish(lines)

@board
def _07():                                           # Tracey left with her back to us, Susan right behind the wall
    forest(7, [(0, 0, 3.6), (0, -4, 3), (.6, 5, 3)], near=[('Tree C', -2.7, 1.2), ('Tree A', 4.3, 3.0)])
    t = Child('Tracey', -.62, -.95, 160); t.stand(.12, -.12); t.aim((.7, 1.6, 1.2)); t.arm('L', (.75, .1, -.4), (.5, .1, -.8)); t.face('smirk'); t.look((1.6, .4, 1.3), 1)
    shape('Shield wall', (.5, .75, 0), -8, (1.3, 1, .82)); shape('Hit blue', t.tip(), 20, .4)
    s = Child('Susan', .72, 1.35, -26); s.stand(.05, .15); s.aim((-.4, -.6, 1.2)); s.face('determined'); s.look((-.6, -.9, 1.3))
    for c in soldiers([('Daphne', 1.75, 2.4, -14), ('Ernie', -.12, 2.5, -8), ('Anthony', 2.2, 3.6, -10)], face='scared'): c.look((-.6, -.9, 1.3))
    camera((-.12, -3.35, 1.12), (.22, .8, 1.16), 30, light=-10); focus(s, 1.0); finish()
@board
def _07b():                                          # Susan is stronger: the wall flies apart
    forest(48, [(0, 0, 3.6), (0, -4, 3), (.6, 5, 3)], near=[('Tree C', -3.2, 2.8), ('Tree A', 4.0, 3.2)])
    s = Child('Susan', .98, -.05, -66); s.stand(.08, .16); s.turn('spine', x=8); s.face('shouting'); hit = Vector((-.08, -.12, 1.18)); s.look((-.9, -.2, 1.2), .8); s.cast('Spell yellow', hit, 1.0, bend=.2); s.arm('L', (.6, .2, -.6), (.4, -.3, -.7)); s.P['hair']['Swing back'] = .4
    shape('Hit yellow', hit, 0, 1.0); r = random.Random(4)
    for i in range(22): a = r.uniform(0, 2 * pi); k = r.uniform(.35, 1.25); shape('Shield wall', hit + Vector((cos(a) * k * .8 - .1, r.uniform(-.5, .7), sin(a) * k)), r.uniform(-50, 50), (r.uniform(.05, .11), 1, r.uniform(.09, .17)), r.uniform(-50, 50), r.uniform(0, 360))
    t = Child('Tracey', -1.12, -.10, 66); t.stand(.08, -.14); t.turn('spine', x=-12); t.face('scared'); t.look((.9, -.2, 1.25), .8); t.arm('L', (.35, -.75, .1), (-.2, -.5, .8)); t.arm('R', (-.4, -.3, -.7), (-.2, -.8, .1))
    for n, x, y, f in (('Daphne', 1.62, 1.35, -48), ('Ernie', .75, 2.0, -34), ('Anthony', 2.3, 2.4, -46)): c = Child(n, x, y, f); c.act('Base Run', 1 + (sum(map(ord, n)) * 5) % 16); c.face('shouting')
    camera((-.02, -3.45, .92), (.0, .2, 1.04), 32, -3, light=-6); focus(s, 1.2); finish([((1.55, -.4, .40), (.95, -.4, .40))])
@board
def _07c():                                          # a line of fire from her wand, away from us, between the two sides
    forest(49, [(0, 0, 3.8), (0, -4, 3), (.4, 5, 3.4)], near=[('Tree C', -3.4, 3.0), ('Tree A', 4.0, 3.6)])
    t = Child('Tracey', -1.02, -.65, 74); t.stand(.10, .14); t.turn('spine', x=8); t.face('shouting'); t.aim((.0, -.55, .22), bend=.2); t.look((.5, -.5, .9), .8); t.arm('L', (.7, .1, -.4), (.5, -.1, -.8)); r = random.Random(6)
    for i in range(30, -1, -1): y = -.95 + i * .17; q = r.uniform(1.5, 2.9); shape('Flame yellow' if i % 3 else 'Flame red', (-.12 + .062 * i + r.uniform(-.12, .12), y, .085 * q), r.uniform(-15, 15), q)
    for n, x, y, f, k in (('Susan', 1.18, -.35, -72, 'determined'), ('Ernie', 1.45, .95, -60, 'scared'), ('Daphne', 2.15, .35, -66, 'scared'), ('Anthony', 1.9, 2.2, -50, 'surprised')):
        c = Child(n, x, y, f); c.stand(.07, .12); c.turn('spine', x=-8); c.face(k); c.look((.0, -.5, .8), .8)
        if n == 'Susan': c.aim((.12, -.35, .25), bend=.3)
        else: c.arm('L', (.3, -.75, -.1), (-.2, -.6, .7))
    camera((.02, -3.6, .95), (.16, .2, .86), 31, light=4); focus((.0, -.6, .9), 1.6); finish()
@board
def _07d():                                          # Neville dives out of the sky onto them: big, on a falling line
    forest(50, [(0, 0, 3.8), (0, -4, 3), (.4, 5, 3)], near=[('Tree C', -3.4, 3.6), ('Tree A', 3.8, 3.8)])
    n = Child('Neville', -.45, -.15, 62, z=1.22); n.ride('Base Broom Fast', 1); n.rig.rotation_euler.x = radians(24); n.face('shouting'); n.P['hair']['Swing back'] = 1; at = Vector((.95, .20, 1.0)); n.look((.9, -1.0, .9), .7); n.cast('Spell yellow', at, .9, .8, bend=.2)
    for m, x, y, f, k in (('Ernie', 1.02, .25, -52, 'scared'), ('Susan', .42, 1.25, -30, 'surprised'), ('Daphne', 1.85, 1.2, -50, 'scared'), ('Anthony', 1.2, 2.5, -36, 'scared')): c = Child(m, x, y, f); crouch(c, .7); c.face(k); c.look((-.4, -.5, 2.0), .9); c.arm('L', (.4, -.7, .2), (-.1, -.3, .9))
    t = Child('Tracey', -1.55, .95, 60); t.stand(.08, .1); t.face('smirk'); t.look((.6, .2, 1.1)); camera((.10, -4.0, .70), (.08, .1, 1.40), 29, 6, light=8); focus(n, 1.2); finish([((-1.20, -.5, 2.45), (-.72, -.5, 2.18))])
@board
def _08():                                           # Hermione left, coming; Draco right, near, with his back to us
    forest(8, [(0, 0, 3.4), (0, -4, 3), (-.6, 5, 4)], near=[('Tree C', -3.0, 1.6), ('Tree A', 3.0, 3.4)])
    d = Child('Draco', .66, -1.45, 196); d.stand(.06, .12); d.face('surprised'); d.look((-1.6, -.9, 1.2), 1); d.aim(d=(.05, -.75, -.62)); d.arm('L', (.35, -.1, -.9), (.15, -.65, -.6))
    h = Child('Hermione', -.42, .45, 10); h.act('Base Run', 5); h.face('angry'); h.aim((.55, -1.4, 1.1)); h.look((.6, -1.6, 1.2)); h.P['hair']['Swing back'] = .5
    soldiers([('Ron', -1.35, 2.3, 8), ('Seamus', .55, 2.6, 4), ('Parvati', .0, 3.8, 4), ('Lavender', -2.7, 3.9, 10)]); camera((.12, -3.05, .98), (.06, .8, .98), 34, light=6); focus(h, .6); finish([((-.92, .30, .42), (-.72, -.45, .42))])

@board
def _08b():                                          # the duel begins: both fire straight at each other, and duck; armies clash behind
    forest(51, [(0, 0, 3.6), (0, -4, 3), (0, 5, 3.6)], near=[('Tree C', -3.3, 3.2), ('Tree A', 3.5, 3.4)])
    h = Child('Hermione', -.98, -.10, 66); h.stand(.10, -.18); h.turn('spine', x=10); h.face('shouting'); h.look((1.0, -.25, 1.2), .8); h.arm('L', (.6, .3, -.4), (.5, .1, -.7)); h.cast('Spell red', (.96, .05, 1.02), 1.2, .62, bend=.2); h.P['hair']['Swing back'] = .7
    d = Child('Draco', 1.00, .12, -66); crouch(d, .8); d.turn('spine', x=-4, y=-14); d.face('surprised', Brows_angry=.3); d.look((-.9, -.35, 1.2), .8); d.arm('L', (.6, .2, -.5), (.5, -.2, -.6)); d.cast('Spell yellow', (-.96, -.12, 1.02), 1.0, .55, bend=.3)
    for n, x, y, f in (('Ron', -1.75, 2.0, 62), ('Seamus', -.85, 3.0, 62), ('Parvati', -2.5, 3.6, 60), ('Padma', 1.45, 2.2, -62), ('Crabbe', .75, 3.2, -62), ('Raymond', 2.4, 3.6, -60)): c = Child(n, x, y, f); c.act('Base Run', 1 + (sum(map(ord, n)) * 5) % 16); c.face('shouting'); c.aim(d=(0, -.9, .1))
    camera((.0, -3.55, .82), (.0, .1, 1.02), 31, 4, light=6); focus(h, 1.0); finish()
@board
def _09():                                           # Neville falls: every wand and look points up at him
    forest(9, [(0, 0, 3.2), (.3, -4.5, 3.5), (.4, 3.6, 2.8)], near=[('Tree C', -3.0, 3.0), ('Tree A', 3.6, 3.4)])
    n = Child('Neville', .42, .3, 28, z=1.52); n.ride('Base Broom Hover', 5, red=True); n.rig.rotation_euler.y = radians(24); n.rig.rotation_euler.x = radians(-14); n.face('scared', Mouth_open=1); n.arm('L', (.8, -.2, .5), (.5, -.3, .8)); n.look((.1, -4, .3)); at = Vector((.42, .3, 1.75))
    shape('Hit red', (.72, .85, 1.98), 10, 2.0); along('Spell yellow', (3.6, 2.2, 1.6), (1.0, .8, 2.0), 1.1)
    for m, x, y, f in (('Nott', -1.42, -.35, 62), ('Tracey', -1.02, 1.3, 40), ('Adam', 1.72, 1.1, -45)): c = Child(m, x, y, f); c.face('scared'); c.stand(.06, .1); c.look(at + Vector((0, 0, .3))); c.cast('Spell blue', at, .7, .6)
    camera((-.15, -3.35, .48), (.02, .3, 1.36), 28, 4, light=12); focus(n, 1.0); finish([((1.05, -.1, 2.12), (1.05, -.1, 1.45))])
@board
def _09b():                                          # the landing: low, he looks across the empty side
    forest(29, [(0, 0, 3.4), (0, -4.5, 3.5), (.6, 4, 2.6)], near=[('Tree C', -2.6, 2.4), ('Tree A', 3.9, 3.6)])
    n = Child('Neville', -.42, -1.15, 24); n.move('hips', (0, .05, -.42)); n.turn('hips', x=26); n.turn('spine', x=22); n.turn('chest', x=10); n.foot('L', .10, -.18, 0, 0, 14); n.foot('R', .06, .40, .06, 64); n.move('knee.R', (-.05, .1, -.6)); n.move('knee.L', (.15, 0, 0))
    n.reach('L', (.30, -.50, .16), (.05, -.45, -.6), (.6, 0, .6)); n.reach('R', (-.30, -.46, .16), (.1, -.6, -.35), (-.6, 0, .6)); n.turn('neck', x=-20, z=6); n.turn('head', x=-30, z=14); n.face('determined')
    for m, x, y, f in (('Tracey', -1.62, .55, 42), ('Nott', -1.05, 1.9, 22), ('Susan', 1.30, .55, -48), ('Ernie', .82, 1.7, -28), ('Adam', -.12, 2.8, 5)): c = Child(m, x, y, f); c.stand(.05, .08); c.face('surprised'); c.look((-.42, -1.15, .7)); c.arm('R', (-.3, -.25, -.9), (-.1, -.75, -.6))
    camera((.12, -3.35, .34), (.06, .2, .80), 32, light=12); focus(n, .6); finish()

@board
def _10():                                           # two girls leap over their own soldiers; Neville waits, small, with his back to us
    forest(52, [(0, 0, 3.8), (0, -5, 3), (0, 5, 3)], near=[('Tree C', -3.4, 3.4), ('Tree A', 3.7, 3.6)])
    n = Child('Neville', -.95, -1.55, 158); n.stand(.12, .12); crouch(n, .5); n.face('determined'); n.look((.2, .2, 1.9), 1); n.aim(d=(.05, -.8, .1), bend=.4); n.arm('L', (.6, .1, -.4), (.4, -.4, -.5))
    d = Child('Daphne', .02, .05, -34, z=1.02); d.turn('spine', x=10); d.foot('L', .05, -.32, .30, 10); d.foot('R', .04, .34, .26, 55); d.move('knee.L', (0, -.3, .2)); d.face('shouting'); d.aim(d=(-.30, -.35, .92)); d.arm('L', (.7, .1, .1), (.5, -.3, .5)); d.look((-.9, -1.4, 1.1), .8); blade(d); d.P['hair']['Swing back'] = 1
    h = Child('Hannah', 1.12, .35, -40, z=.88); h.turn('spine', x=12); h.foot('L', .05, .30, .28, 50); h.foot('R', .04, -.30, .28, 10); h.face('shouting'); h.aim((-.9, -1.5, 1.1)); h.arm('L', (.5, -.6, .0), (.1, -.9, .1)); h.look((-.9, -1.4, 1.1), .8); shape('Shield round', h.line(.18), -40, .95); h.P['hair']['Swing back'] = 1
    for m, x, y, f in (('Ernie', -.55, 1.7, -14), ('Anthony', .55, 1.95, -20), ('Susan', 1.75, 1.8, -34)): c = Child(m, x, y, f); crouch(c, .9); c.face('surprised'); c.look((.4, .1, 2.2), 1); c.aim((.4 if m != 'Susan' else 1.1, .3, 1.5))
    camera((.02, -4.3, .42), (.12, .2, 1.36), 28, -3, light=8); focus(d, 1.2); finish([((.62, .4, 2.42), (.30, -.1, 2.52))])
@board
def _10b():                                           # the blades cross on the upper third; both faces show
    forest(10, [(0, 0, 3.4), (0, -4.5, 3.2), (0, 4, 2.4)], near=[('Tree A', -3.0, 3.4), ('Tree C', 3.4, 3.6)])
    n = Child('Neville', -.82, .1, 62, z=.44); n.face('shouting'); n.turn('spine', x=10); n.foot('L', .05, -.18, .22, 25); n.foot('R', .02, .22, .20, 50); n.aim(d=(.34, -.90, .02)); n.arm('L', (.8, .3, -.2), (.5, .1, -.6)); n.look((.6, -.2, 1.35)); blade(n)
    d = Child('Daphne', .52, -.10, -58); d.face('effort', Sweat_L=.35, Sweat_R=.35); d.move('hips', (0, .08, -.14)); d.turn('spine', x=-10); d.foot('L', .05, -.18); d.foot('R', .05, .26); d.aim(d=(-.02, -.70, .70)); d.arm('L', (.4, -.3, -.7), (.1, -.6, .5)); d.look((-.7, -.3, 1.6)); blade(d); d.P['hair']['Swing back'] = .5
    h = Child('Hannah', 1.52, .85, -56, z=.1); h.act('Base Run', 7); h.face('shouting'); h.aim((-.7, 0, 1.4)); h.P['hair']['Swing back'] = .8
    shape('Hit yellow', (-.02, -.30, 1.42), 0, .9); camera((-.05, -3.15, .78), (.12, .1, 1.03), 31, -4, light=8); focus(n, .9); finish([((-1.32, 0, 1.05), (-1.18, 0, 1.45))])
@board
def _10c():                                          # Daphne on the ground, Neville on one knee in pain, Hannah between them
    forest(53, [(0, 0, 3.4), (0, -4, 3.2), (0, 4, 2.6)], near=[('Tree A', -3.1, 3.2), ('Tree C', 3.3, 3.6)])
    d = Child('Daphne', .98, -.22, -58); sit(d); d.turn('spine', x=-16); d.turn('chest', x=-6); d.face('pain', Blink=.3, Teeth=.6); d.arm('L', (.45, .55, -.7), (.2, .2, -1)); d.aim(d=(-.45, -.65, .02)); blade(d); d.look((-.7, -.3, 1.0), .8); d.P['hair']['Swing back'] = .6
    n = Child('Neville', -.88, -.15, 62); kneel(n, 'R', 20); n.face('effort', Sweat_L=.4, Sweat_R=.4); n.aim(d=(-.55, -.35, .55)); blade(n); n.arm('L', (.2, -.5, -.8), (.0, -.3, -.95)); n.look((.4, -.1, 1.2), .8)
    h = Child('Hannah', .22, .95, -44); h.stand(.08, .16); h.turn('spine', x=8); h.face('shouting'); h.cast('Spell blue', n.world('chest'), 1.0, .5, bend=.2); h.arm('L', (.6, .2, -.5), (.3, -.4, -.6)); h.look((-.8, -.15, 1.1), .8)
    camera((.06, -3.05, .74), (.04, .1, .80), 32, 3, light=8); focus(n, 1.0); finish()
@board
def _10d():                                          # the kick: too hard. Low and tilted; everybody behind stares
    forest(54, [(0, 0, 3.4), (0, -4, 3.2), (0, 4, 2.8)], near=[('Tree C', -3.0, 3.2), ('Tree A', 3.3, 3.2)])
    n = Child('Neville', -.52, 0, 74); n.move('hips', (0, .06, -.04)); n.turn('hips', x=-22); n.turn('spine', x=6); n.foot('L', 0, .02, 0, 0, 20); n.foot('R', -.06, -.70, .82, -50); n.move('knee.R', (0, -.3, .5)); n.face('shouting'); n.arm('L', (.7, .3, .1), (.5, -.3, .4)); n.aim(d=(-.6, .1, -.3)); n.look((.55, -.15, 1.1), .8); n.P['hair']['Swing side'] = .5
    h = Child('Hannah', .56, .02, -76, z=.10); h.move('hips', (0, .16, -.03)); h.turn('hips', x=26); h.turn('spine', x=20); h.turn('chest', x=8); h.foot('L', .04, -.22, .06, 25); h.foot('R', .04, -.12, .10, 30); h.face('pain', Blink=.15, Eyes_wide=.6, Mouth_open=.9); h.arm('L', (.5, -.6, -.5), (.1, -.95, -.3)); h.arm('R', (-.5, -.6, -.5), (-.3, -.9, -.3)); h.look((-.5, -.9, .9), .5); h.P['hair']['Swing back'] = -.6
    shape('Hit red', (.26, -.20, .74), 0, .75)
    for m, x, y, f in (('Daphne', .78, 1.35, -26), ('Tracey', -1.55, 1.5, 34), ('Ernie', 1.75, 2.3, -34), ('Nott', -.55, 2.5, 10)): c = Child(m, x, y, f); c.stand(.06, .08); c.face('surprised'); c.look((.4, 0, 1.0), .9)
    camera((.02, -2.95, .62), (.02, 0, .88), 32, 7, light=8); focus(h, .9); finish([((.98, -.1, 1.02), (1.32, -.1, 1.00))])
@board
def _10e():                                          # too kind: one falling line from blade to Neville to Hannah
    forest(30, [(0, 0, 3.2), (1.4, -3.5, 3.4), (-1.6, 3.4, 2.6)], near=[('Tree A', -3.8, 2.6), ('Tree C', 1.6, 3.8)])
    n = Child('Neville', -.28, .05, 58); n.stand(.05, -.12); n.turn('hips', x=12); n.turn('spine', x=12); n.face('worried', Mouth_open=.5, Eyes_wide=.6); n.arm('L', (.05, -.8, -.45), (.05, -.95, -.2)); n.arm('R', (-.35, .15, -.9), (-.15, -.1, -1)); n.look((.85, -.75, .95), .75)
    h = Child('Hannah', .98, -.50, -70); sit(h, 0); h.face('angry', Mouth_open=.3, Brows_angry=.5); h.arm('L', (.25, -.35, -.8), (-.55, -.6, .1)); h.look((-.28, 0, 1.2)); h.cast('Spell blue', (-.10, -.05, .92))
    d = Child('Daphne', -1.28, .62, 60); d.stand(.06, .16); d.face('determined'); d.turn('spine', x=8); d.aim(d=(-.15, -.62, .76)); d.arm('L', (.3, -.35, -.8), (0, -.8, .3)); d.look((-.28, 0, 1.0)); blade(d)
    t = Child('Tracey', .50, 2.6, -8); t.stand(); t.face('surprised'); t.look((.9, -.4, .6)); camera((.55, -2.75, .80), (-.10, .1, .87), 31, light=14); focus(n, .8); finish([((-.92, .3, 1.55), (-.62, .2, 1.22))])

@board
def _11():                                           # Harry left, the hurt Hannah in the near corner he looks at
    forest(11, [(0, 0, 3.4), (1.2, -3.8, 3.2), (-1, 3.4, 2.4)], near=[('Tree C', -3.3, 2.6), ('Tree A', 1.0, 4.4)])
    h = Child('Harry', -.72, .20, 46, wand=False); h.act('Base Walk', 3); h.face('determined', Mouth_open=.5, Mouth_narrow=-.2); h.arm('R', (-.40, -.75, -.25), (-.15, -.80, .45), (0, -.2, 1)); h.arm('L', (.55, -.2, -.8), (-.25, -.95, -.1)); held(h, 'Cauldron empty', (.36, -.20, .72), .82); held(h, 'Cloth', (.36, -.20, 1.13), .88); h.look((.9, -.9, .9), .8)
    a = Child('Hannah', 1.15, -.90, -52, wand=False); sit(a); a.face('pain'); a.turn('spine', x=26); a.arm('L', (.2, -.4, -.8), (-.6, -.5, .1)); a.arm('R', (-.2, -.4, -.8), (.6, -.5, .1)); a.turn('head', x=6)
    d = Child('Daphne', .62, .85, -50); d.stand(.08, .12); d.face('determined'); d.aim((-.7, .2, 1.0)); d.look((-.72, .2, 1.25)); s = Child('Susan', 1.45, 2.3, -45); s.stand(.06, .1); s.face('angry'); s.aim((-.7, .2, 1.0)); s.look((-.72, .2, 1.25))
    t = Child('Tracey', -2.05, 1.5, 45); t.stand(); t.face('worried'); t.look((1.0, -.7, .6)); camera((.42, -3.25, .94), (.12, .1, .82), 33, light=12); focus(h, .8); finish()
@board
def _11b():                                          # the stored sunlight between the two sides
    forest(31, [(0, 0, 3.6), (0, -4.5, 3.2), (.2, 4, 3)], near=[('Tree C', -3.2, 3.0), ('Tree A', 3.7, 3.4)])
    h = Child('Harry', -1.02, -.45, 58, wand=False, eyes='Green glasses'); h.stand(.08, -.16); h.turn('spine', x=8); h.face('shouting'); h.arm('L', (.1, -.85, .1), (-.02, -.95, .3)); h.arm('R', (-.1, -.85, .1), (.02, -.95, .3)); held(h, 'Cauldron empty', (0, -.72, 1.18), .9, (72, 0, 0))
    shape('Splash', (-.38, -.65, 1.10), 0, .62); shape('Purple light', (.30, 1.8, 1.75), 0, .8)
    d = Child('Daphne', .92, -.48, -52); d.stand(.06, .16); d.turn('spine', x=-10); d.face('pain'); d.reach('L', (.06, -.36, 1.62), (-.8, 0, .35), (.6, -.4, 1.2)); d.look((-1, 0, 1.3), .5); s = Child('Susan', 1.72, .65, -52); crouch(s, .8); s.face('pain'); s.reach('L', (.06, -.36, 1.50), (-.8, 0, .35), (.6, -.4, 1.1))
    for m, x, y, f in (('Tracey', -1.95, .55, 55), ('Adam', -1.25, 1.5, 45)): c = Child(m, x, y, f, eyes='Green glasses'); c.face('determined'); c.stand(.06, .1); c.aim((1.5, .3, 1.2))
    camera((-.02, -3.35, .88), (.02, .2, 1.05), 31, light=0); focus(h, .9); purple(3.1); finish()

@board
def _12():                                           # the trick fails: a mirror, both sides in green glasses
    forest(12, [(0, 0, 3.8), (0, -4.5, 3.2), (0, 5, 3)], near=[('Tree C', -3.4, 3.0), ('Tree C', 3.4, 3.0)])
    z = Child('Zabini', -.78, -.55, 34, eyes='Green glasses'); z.stand(.1, .1); z.face('shouting', Eyes_wide=.6); z.arm('L', (.25, -.90, .0), (.40, -.90, .08)); z.fist('L', .9); z.P['fingers.L']['Curl index'] = -.9; z.arm('R', (-.6, .1, -.6), (-.3, -.4, -.7)); z.look((.8, -1.0, 1.25), .45)
    d = Child('Dean', .78, -.55, -34, eyes='Green goggles'); d.stand(.1, .1); d.face('happy'); d.aim(d=(-.45, -.25, .90)); d.arm('L', (.55, 0, -.8), (-.35, -.55, -.5)); d.look((-.8, -1.0, 1.25), .45)
    for m, x, y, f, e in (('Shannon', -1.70, .65, 35, 0), ('Nita', -.58, 1.9, 14, 0), ('Ellie', -2.0, 2.3, 30, 0), ('Raymond', 1.70, .65, -35, 1), ('Crabbe', .58, 1.9, -14, 1), ('Goyle', 2.0, 2.3, -30, 1)): c = Child(m, x, y, f, eyes='Green goggles' if e else 'Green glasses'); c.act('Base Run', 1 + (sum(map(ord, m)) * 5) % 16); c.face('shouting')
    shape('Purple light', (0, 3.4, 1.7), 0, .95); camera((0, -3.35, .98), (0, .3, .98), 32, light=0); focus(z, .8); purple(2.98); finish()

@board
def _12b():                                          # each pulls at the other's glasses; the light is on all of them
    forest(55, [(0, 0, 3.8), (0, -4.5, 3.2), (0, 5, 3)], near=[('Tree C', -3.5, 3.2), ('Tree C', 3.5, 3.2)])
    z = Child('Zabini', -.29, -.45, 78, eyes='Green glasses'); d = Child('Dean', .29, -.45, -78, eyes='Green goggles')
    for c, x in ((z, 1), (d, -1)): c.stand(.10, .14 * x); c.turn('spine', x=7)
    z.face('shouting'); d.face('effort'); z.look(d.world('head', (0, .1, -.12)), .8, (.35, -.75, 1.3)); d.look(z.world('head', (0, .1, -.12)), .8, (-.35, -.75, 1.3))
    for a, b, x in ((z, d, 1), (d, z, -1)): p = Vector(b.world('head', (0, .06, -.10))); t = 'R' if x > 0 else 'L'; a.put_hand(t, p + Vector((-.20 * x, -.14, .01 if x > 0 else -.08)), (x, .15, .15), (0, 1, -.1), (0, -.3, -1)); a.fingers(t, index=.5, middle=.55, ring=.6, little=.6, thumb=.3)
    z.set(**{'Outfit: Wand': 0}); z.arm('L', (.3, -.2, -.8), (-.1, -.8, -.2)); d.arm('R', (-.3, -.1, -.8), (-.1, -.7, -.5))
    s = Child('Shannon', -1.62, .75, 62, eyes='Green glasses'); s.stand(.1, .14); s.face('shouting'); r = Child('Raymond', 1.62, .85, -62, eyes='Green goggles'); r.stand(.1, .14); r.face('shouting'); s.cast('Spell yellow', r.world('head', (0, .1, -.15)), .8, .55); r.look((-1.6, .75, 1.3)); s.look((1.6, .8, 1.3)); r.arm('L', (.3, -.75, .0), (-.1, -.6, .7))
    n = Child('Nita', -1.05, 2.5, 20); sit(n); n.face('pain'); n.reach('L', (.06, -.34, 1.60), (-.8, 0, .35), (.6, -.4, 1.2)); g = Child('Goyle', 1.0, 2.4, -35, eyes='Green goggles'); g.act('Base Run', 7); g.face('shouting')
    shape('Purple light', (0, 3.9, 1.8), 0, .95); camera((0, -3.0, 1.04), (0, .3, 1.02), 33, -4, light=0); focus(z, 1.0); purple(2.9); finish()
@board
def _13():                                           # worn out, they shout: close, both faces, the wand between them
    forest(56, [(0, 0, 3.4), (0, -4, 3.2), (0, 4, 2.6)], near=[('Tree A', -2.8, 3.2), ('Tree C', 2.9, 3.6)])
    d = Child('Draco', .66, .05, -52); d.stand(.08, .10); d.turn('spine', x=14); d.face('surprised', Mouth_narrow=.2, Sweat_L=.4, Sweat_R=.2, Brows_angry=-.3); d.arm('L', (.25, -.55, -.7), (-.25, -.75, .35)); d.arm('R', (-.35, .05, -.9), (-.15, -.35, -.9)); d.look((-.55, -.35, 1.25), .8)
    h = Child('Hermione', -.66, -.02, 52); h.stand(.08, -.14); h.turn('spine', x=12); h.face('shouting', Sweat_L=.45, Sweat_R=.45, Lids_slant=1); h.look((.6, -.30, 1.22), .8); h.aim((.50, -.10, 1.08), bend=.4); h.arm('L', (.35, .1, -.85), (.15, -.5, -.7)); h.fist('L', .9)
    for n, x, y, f in (('Ron', -1.9, 3.0, 60), ('Padma', 1.6, 3.2, -60), ('Lavender', -1.0, 3.9, 55), ('Crabbe', .8, 4.0, -55)): c = Child(n, x, y, f); c.stand(.1, .1); c.aim(d=(0, -.9, .1)); c.face('shouting')
    camera((.0, -2.25, 1.12), (.0, .1, 1.10), 36, light=2); focus(h, .8); finish()
@board
def _13b():                                          # his curse flies at her; she whirls round
    forest(57, [(0, 0, 3.4), (0, -4, 3.2), (0, 4, 2.6)], near=[('Tree A', -3.0, 3.0), ('Tree C', 2.9, 3.0)])
    d = Child('Draco', .92, .05, -68); d.stand(.10, .20); d.turn('spine', x=14); d.face('shouting', Sweat_L=.4); d.look((-.7, -.25, 1.2), .8); d.cast('Spell red', (-.62, .12, 1.05), 1.2, .5, bend=.15); d.arm('L', (.5, .3, -.6), (.4, -.1, -.8))
    h = Child('Hermione', -.62, .20, -28); crouch(h, .7); h.turn('spine', y=14, z=24, x=8); h.face('determined', Mouth_open=.3, Teeth=.5); h.look((.8, -.5, 1.25), .8); h.arm('L', (.75, .1, .0), (.6, -.3, .2)); h.arm('R', (-.8, .1, -.2), (-.7, -.2, .3)); h.P['hair']['Swing side'] = 1; h.P['hair']['Swing back'] = .6
    camera((.0, -2.95, .92), (.02, .1, 1.02), 32, -6, light=6); focus(h, 1.0); finish([((-.92, -.25, .34), (-.30, -.45, .34))])
@board
def _13c():                                           # wand, glove and padlock in one line; both faces clear
    forest(33, [(0, 0, 3.4), (0, -4, 3.2), (0, 4, 2.6)], near=[('Tree A', -2.6, 3.4), ('Tree C', 2.6, 3.4)])
    d = Child('Draco', .60, 0, -62); d.stand(.06, .12); d.turn('spine', x=-10); d.arm('L', (.10, -.78, -.55), (-.18, -.86, .30), (-.1, -.35, .95)); d.set(**{'Outfit: Padlock': 0}); d.arm('R', (-.5, .1, -.8), (-.35, -.35, -.8)); d.face('surprised', Mouth_narrow=.2)
    h = Child('Hermione', -.70, 0, 60); h.stand(.08, -.16); h.turn('spine', x=8); h.face('effort', Sweat_L=.35, Sweat_R=.35); g = d.world('hand.L', (0, .05, 0)); h.look((.6, -.35, 1.2)); d.look(g + Vector((0, 0, -.12)), .6); h.cast('Spell yellow', g + Vector((-.05, 0, 0)), .6)
    shape('Hit yellow', g + Vector((-.02, .10, 0)), 0, .75); shape('Padlock open', g + Vector((-.02, -.10, -.30)), 0, 2.1, 0, 28); camera((.0, -2.05, 1.00), (.0, 0, .98), 34, light=0); focus(g, .8); finish([((g.x + .30, -.16, g.z - .14), (g.x + .30, -.16, g.z - .40))])
@board
def _13d():                                          # the kick: low and tilted, the wand alone against the sky
    forest(34, [(0, 0, 3.4), (0, -4, 3.2), (.1, 4, 2.6), (.2, 8, 2.6)], near=[('Tree C', -2.8, 3.0), ('Tree A', 3.1, 3.2)])
    d = Child('Draco', .58, .05, -62, wand=False); d.stand(.08, .18); d.face('scared'); d.turn('hips', x=-6); d.turn('spine', x=-12); d.set(**{'Outfit: Padlock': 0}); d.arm('R', (-.25, -.8, -.25), (-.1, -.85, .25), (-.1, -.6, .7)); d.arm('L', (.55, -.1, -.6), (.3, -.55, -.3)); d.look((-.1, -.4, 1.5))
    h = Child('Hermione', -.58, 0, 62); h.move('hips', (0, .06, -.04)); h.turn('hips', x=-20); h.turn('spine', x=8); h.foot('L', 0, .02, 0, 0, 20); h.foot('R', -.06, -.66, .92, -50); h.move('knee.R', (0, -.3, .5)); h.face('angry', Mouth_open=.6); h.aim(d=(-.5, -.4, -.5)); h.arm('L', (.7, .2, .1), (.5, -.3, .5)); h.look((.6, -.4, 1.2)); h.P['hair']['Swing side'] = .4
    with bpy.data.libraries.load(str(ROOT / 'assets/props/wands/Wands.blend'), link=True, relative=True) as (a, b): b.collections = ['Draco wand']
    e = bpy.data.objects.new('Flying wand', None); e.instance_type = 'COLLECTION'; e.instance_collection = b.collections[0]; stage.scene.collection.objects.link(e); e.location = (.12, -.35, 1.46); e.rotation_euler = (0, radians(35), radians(10)); e.scale = (1.7,) * 3
    shape('Hit yellow', (.10, .12, 1.06), 0, .8); camera((.0, -2.95, .60), (.0, 0, .86), 31, 6, light=6); focus(h, 1.0); finish([((-.08, -.3, 1.18), (-.02, -.3, 1.40))])

@board
def _14():                                           # Draco has fallen, Hermione can hardly stand, and all of Dragon comes running
    forest(58, [(0, 0, 3.4), (0, -4, 3.2), (1.2, 4, 3.4)], near=[('Tree A', -3.0, 3.0), ('Tree C', 4.0, 4.4)])
    d = Child('Draco', .30, -1.05, 78, wand=False); d.set(**{'Outfit: Padlock': 0}); d.lie(-90, .13); d.face('asleep'); d.arm('L', (.8, 0, -.4), (.6, 0, -.5)); d.arm('R', (-.8, 0, .4), (-.4, 0, .8))
    h = Child('Hermione', -.92, .0, 30); h.stand(.10, .08); h.turn('hips', y=5); h.turn('spine', x=16, y=8); h.face('tired', Eyes_wide=.2, Mouth_open=.6, Sweat_L=.4, Sweat_R=.4); h.arm('R', (-.25, -.15, -.95), (-.05, -.35, -.9)); h.arm('L', (.35, -.2, -.9), (.15, -.45, -.8)); h.look((.0, -1.1, .55), .7)
    for n, x, y, f in (('Padma', .92, 1.05, -44), ('Crabbe', 1.85, 1.75, -42), ('Raymond', .95, 2.7, -36), ('Goyle', 2.4, 3.2, -40)): c = Child(n, x, y, f); c.act('Base Run', 1 + (sum(map(ord, n)) * 5) % 16); c.face('shouting'); c.aim((-.85, .0, 1.15)) if n in ('Padma', 'Raymond') else None; c.P['hair']['Swing back'] = .5
    camera((.08, -3.45, .80), (.10, .3, .86), 31, light=8); focus((.9, 1.0, 1.2), 1.4); finish([((1.45, .5, .45), (.85, .3, .45))])
@board
def _14b():                                          # Dean brings the captured glasses to Padma
    forest(59, [(0, 0, 3.2), (0, -4, 3.2), (-1, 4, 3)], near=[('Tree C', -3.2, 3.2), ('Tree A', 3.0, 3.0)])
    e = Child('Dean', -.50, -.05, 60, wand=False, eyes='Green goggles'); e.stand(.06, .12); e.turn('spine', x=8); e.face('happy'); C = Vector(e.world('chest')); v = Vector((.87, -.5, 0)); u = Vector((.5, .87, 0))
    for t, x in (('L', 1), ('R', -1)): e.put_hand(t, C + v * .32 + u * .11 * x + Vector((0, 0, -.10)), v - u * .15 * x, (0, 0, 1), u * .5 * x + Vector((0, 0, -1)))
    for i, (a, b, z, r) in enumerate(((.40, -.02, -.055, 8), (.44, .03, .02, -6))): q = C + v * a + u * b + Vector((0, 0, z)); g = shape('Green glasses', q, r, .72); g.location = q - Matrix.Rotation(radians(r), 3, 'Z') @ (Vector((0, -.17, 1.62)) * .72)
    p = Child('Padma', .66, -.02, -60, eyes=None); p.stand(.05); p.face('smile', Brows_up=.5); p.look(C + v * .45, .8); p.put_hand('L', C + v * .72 + Vector((0, 0, -.02)), (-1, .2, .1), (0, 0, -1), (.3, -.3, -1)); e.look((.6, -.35, 1.25), .8)
    for n, x, y, f, w in (('Raymond', -1.45, 1.1, 40, 1), ('Goyle', -.55, 1.9, 24, 1), ('Crabbe', 1.35, 1.2, -36, 0)): c = Child(n, x, y, f, eyes='Green goggles' if w else None); c.act('Base Walk', 1 + sum(map(ord, n)) % 24); c.face('happy' if w else 'surprised'); c.look(C + v * .45, .8)
    camera((.08, -2.85, 1.10), (.08, .1, .98), 34, light=6); focus(C + v * .4, 1.4); finish()
@board
def _14c():                                          # the last fight, from a little above: Chaos left, blind Sunshine in the middle, Dragon right
    forest(60, [(0, 0, 4.4), (0, -5, 3.6), (0, 5, 4)], near=[('Tree C', -4.6, 3.6), ('Tree A', 4.7, 3.4)])
    h = Child('Harry', -1.75, -.65, 66, wand=False, eyes='Green glasses'); h.stand(.08, -.16); h.face('shouting'); h.arm('L', (.1, -.85, .1), (-.02, -.95, .3)); h.arm('R', (-.1, -.85, .1), (.02, -.95, .3)); held(h, 'Cauldron empty', (0, -.72, 1.18), .9, (72, 0, 0)); shape('Splash', (-1.15, -.80, 1.15), 0, .5); h.look((.6, -.5, 1.2), .7)
    for n, x, y, f in (('Tracey', -2.75, 1.0, 70), ('Adam', -1.65, 1.9, 58)): c = Child(n, x, y, f, eyes='Green glasses'); c.stand(.08, .12); c.face('shouting'); at = (-.30, .35, .95) if n == 'Tracey' else (-.35, 2.0, .95); c.cast('Spell blue', at, .9, .6); c.look(at)
    for n, x, y, f, k in (('Ron', -.30, .35, -20, 0), ('Parvati', .52, 1.15, 14, 0), ('Seamus', -.35, 2.0, 10, 0), ('Lavender', .25, -.55, 24, 1)):
        c = Child(n, x, y, f); c.face('pain')
        if k: sit(c); c.reach('L', (.06, -.34, 1.60 - .62), (-.8, 0, .35), (.6, -.4, .6))
        else: crouch(c, 1); c.reach('L', (.06, -.36, 1.44), (-.8, 0, .35), (.6, -.4, 1.1))
    for n, x, y, f, e in (('Padma', 1.62, -.45, -62, 'Green goggles'), ('Dean', 2.30, .85, -62, 'Green goggles'), ('Crabbe', 1.65, 2.0, -56, 'Green glasses'), ('Raymond', 2.9, 2.3, -56, 'Green goggles')): c = Child(n, x, y, f, eyes=e); c.act('Base Run', 1 + (sum(map(ord, n)) * 5) % 16); c.face('shouting'); c.aim(d=(0, -.9, .05))
    shape('Purple light', (-.2, 4.6, 2.2), 0, 1.0); camera((.0, -5.0, 2.05), (.02, .4, .92), 30, light=0); focus((0, 0, 1), 2.8); purple(4.3); finish([((2.05, -.8, .45), (1.35, -.8, .45))])
@board
def _14d():                                           # Dragon wins: low, Padma big, the others a wedge behind her
    forest(14, [(0, 0, 3.4), (0, -4.5, 3.4), (0, 4, 3)], near=[('Tree C', -3.0, 2.6), ('Tree A', 3.6, 2.6)])
    p = Child('Padma', .34, -1.0, -8, eyes='Green goggles'); p.act('Base Run', 5); p.face('shouting', Smile=.2); p.P['hair']['Swing back'] = .5
    for m, x, y, f, e in (('Dean', 1.20, .35, -8, 'Green goggles'), ('Crabbe', -.72, .45, -4, 'Green glasses'), ('Raymond', 1.95, 1.8, -8, 'Green goggles'), ('Goyle', -1.45, 1.9, 0, 'Green goggles')): c = Child(m, x, y, f, eyes=e); c.act('Base Run', 1 + (sum(map(ord, m)) * 7) % 16); c.face('shouting')
    p.cast('Spell red', Vector(p.world('chest')) + Vector((-1.05, -1.9, .10)), 1.0, .45); shape('Purple light', (-.3, 4.2, 2.1), 0, 1.05)
    camera((-.02, -3.35, .48), (.02, .3, .98), 30, light=4); focus(p, .6); purple(2.62); finish()
@board
def _15():                                           # Draco wakes: from above, small, the padlock nearest to us
    forest(15, [(0, 0, 3.2), (0, -4, 3.2)], near=[('Tree C', -2.9, 3.0), ('Tree A', 3.4, 3.4)])
    d = Child('Draco', -.46, -.55, 26, wand=False); sit(d); d.set(**{'Outfit: Padlock': 0}); d.arm('L', (.15, -.55, -.75), (-.1, -.90, .2), (-.1, -.9, .1)); d.arm('R', (-.35, .3, -.85), (-.2, .25, -.95)); d.face('sad'); d.turn('neck', x=2); d.look((.30, -.98, .05), .35, (.27, -1.45, .37)); d.turn('head', x=6, z=10)
    shape('Padlock open', (.30, -.98, .035), 20, 3.0, 0, 80); p = Child('Padma', .82, .75, -28, wand=False); p.stand(.06); p.face('smile', Smile=1, Mouth_open=.4); p.look((-.4, -.5, .8), .8); p.arm('L', (.62, .15, -.75), (-.65, -.35, -.35)); p.arm('R', (-.62, .15, -.75), (.65, -.35, -.35))
    for m, x, y, f, k in (('Dean', 1.75, 2.1, -25, 'smile'), ('Crabbe', -1.45, 1.6, 30, 'worried'), ('Goyle', -.35, 2.4, 0, 'worried')): c = Child(m, x, y, f, wand=False); c.stand(.05); c.face(k); c.look((-.4, -.5, .7))
    shape('Rain', (0, 1.4, 0)); camera((.12, -3.3, 1.62), (.08, .0, .50), 29, light=-6); focus((.30, -.98, .05), .7); finish()

@board
def _15b():                                          # the walk home: the winners ahead, Draco alone and near, looking at the glove
    forest(61, [(0, 0, 3.4), (-1.5, -2, 3), (-2, 4, 3.4)], near=[('Tree C', 2.7, 2.6), ('Tree A', -4.6, 4.4)])
    d = Child('Draco', .62, -.85, -34, wand=False); d.act('Base Walk', 3); d.set(**{'Outfit: Padlock': 0}); d.turn('spine', x=12); d.face('sad'); d.arm('L', (.15, -.50, -.80), (-.35, -.85, .15), (-.35, -.85, .05)); g = d.world('hand.L', (0, .04, 0)); d.look(g, .5, g); d.turn('neck', x=16)
    for n, x, y, f, k in (('Padma', -.62, 1.15, -40, 'worried'), ('Dean', -1.45, 1.75, -48, 'happy'), ('Raymond', -2.2, 2.5, -46, 'happy'), ('Goyle', -.95, 3.0, -42, 'calm'), ('Crabbe', -1.9, 3.9, -44, 'calm')): c = Child(n, x, y, f, wand=False); c.act('Base Walk', 1 + sum(map(ord, n)) % 24); c.face(k); c.look((.55, -.8, 1.2), .9) if n == 'Padma' else None
    shape('Rain', (0, 1.4, 0)); camera((-.02, -3.35, 1.02), (.0, .1, .92), 32, light=-14); focus(d, .7); finish()

names = sys.argv[sys.argv.index('--') + 1:]
for n in names: new_scene(n); BOARDS[n]()
