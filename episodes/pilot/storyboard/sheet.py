"""Put the pictures on one page: Storyboard.png.   python sheet.py   (needs Python with Pillow)"""
import json
from math import atan2, cos, sin
from pathlib import Path
from textwrap import wrap
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; PATCH = HERE.parents[2] / 'assets/characters/uniform/textures'
P = [  # picture, title, what happens
 ('01', 'Sunshine marches', 'Hermione is tired and watches the trees. Susan worries.'),
 ('01b', 'The fear', 'Hermione fears a plot by Draco. So she is angry later.'),
 ('02', 'Dragon makes gloves', 'Draco locks each glove with a spell. It wears him out.'),
 ('02b', 'The padlock', 'Each glove is locked at the wrist. Remember this.'),
 ('02c', 'Two brooms take off', 'Draco sends Goyle and Dylan to attack Chaos.'),
 ('03', 'Chaos collects acorns', 'Acorns go into a shirt. Green glasses go into pockets.'),
 ('03b', 'The secret', 'Harry and Zabini shape something grey and round.'),
 ('03c', 'Enemy!', 'Tess sees Dylan coming and screams.'),
 ('03d', 'The trick', 'All shoot at Dylan. Goyle comes from behind.'),
 ('04', 'Goyle attacks', "He wants to break the cauldrons. Tracey's shield saves them."),
 ('04b', 'The chase', 'Neville hunts Goyle between the trees, and loses him.'),
 ('04c', 'Shaking hands', 'Neville is back. Nott praises him. His hands shake.'),
 ('05', 'Goyle reports', 'His arms show something big and round.'),
 ('05b', 'What Goyle saw', 'From the air: a cauldron, and green glasses.'),
 ('05c', 'The goggles', 'Goyle shows with his hands what some of them wore.'),
 ('05d', 'Copy the goggles', 'Draco does not understand, and copies them anyway.'),
 ('06', 'The brew', 'Harry stirs. Acorns and water go into the cauldron.'),
 ('06b', 'From above', 'Each army splits in two. All move together.'),
 ('07', 'Tracey stops Sunshine', 'The charge halts at a glittering wall.'),
 ('07b', 'The wall breaks', 'Susan is stronger than Tracey.'),
 ('07c', 'The line of fire', 'Tracey draws a line of flames across the grass.'),
 ('07d', 'Neville dives', 'He comes out of the sky onto Sunshine.'),
 ('08', 'Dragon meets Sunshine', 'Draco sees Hermione coming, furious.'),
 ('08b', "The generals' duel", 'Spell against spell. Draco does not know why she is so angry.'),
 ('09', 'Neville falls', 'His broom glows red. His friends slow his fall.'),
 ('09b', 'The landing', 'One knee. Everyone stops and stares.'),
 ('10', 'The leap', 'Daphne and Hannah fly over their own soldiers at Neville.'),
 ('10b', 'Two against Neville', 'Daphne and Hannah attack. Glowing blades clash.'),
 ('10c', 'Daphne is thrown down', 'Neville is stronger, but lands badly. Hannah does not give up.'),
 ('10d', 'The kick', 'Neville kicks Hannah, much too hard. Everybody stares.'),
 ('10e', 'Too kind', 'He has hurt Hannah and reaches out. Both girls hit him.'),
 ('11', 'Harry stops the fight', 'He asks that Hannah be taken to safety. She refuses.'),
 ('11b', "Harry's sunlight", 'Blinding purple light. Only green glasses help.'),
 ('12', 'The trick fails', 'Dragon has green goggles too. Zabini is outraged.'),
 ('12b', 'Get their glasses!', "Each side tries to take the other's glasses."),
 ('13', 'Why so angry?', 'She says she knows his plan. He has none.'),
 ('13b', 'You too?', 'Draco strikes back, hurt and angry. She is faster.'),
 ('13c', 'The padlock', "Hermione's spell opens the lock on Draco's glove."),
 ('13d', 'The kick', 'She kicks his wand away, and stuns him.'),
 ('14', 'Dragon comes running', 'Draco has fallen. Hermione can hardly stand.'),
 ('14b', 'Glasses for everyone', 'Dean has beaten Zabini and brings the captured glasses.'),
 ('14c', 'The last light', 'Harry throws the last potion. Sunshine is blind; Dragon is not.'),
 ('14d', 'Dragon wins', 'Padma leads the charge through the light.'),
 ('15', 'Draco wakes', 'Padma is proud: they won. He sees only the open padlock.'),
 ('15b', 'The walk home', 'His army is happy. Draco walks alone: he lost.'),
 ('16', 'Invitation', 'The three army signs, and a call to join the project.'),
]
CAMERA = {  # planned camera moves, shown under each picture
 '01': "Slides along the line of soldiers, through Hermione's curls, into her eyes.",
 '01b': 'Drifts from the marching line to the two girls, until only their whispering is sharp.',
 '02': "Rides the spell from Draco's wand to the glove.",
 '02b': 'Shrinks and flies through the padlock as it snaps shut.',
 '02c': "Lies in the grass, then jumps up onto Goyle's broom and flies off with it.",
 '03': 'Falls with an acorn into the shirt, then out through the cloth.',
 '03b': "Dives into Harry's cauldron and comes out of Zabini's.",
 '03c': "Sits behind Dylan's shoulder, then shoots along the line of the wand into Tess's eye.",
 '03d': 'Falls with Dylan, then turns right round: Goyle is there, close and dark.',
 '04': 'Races ahead of the red spell and passes through the shield as it hits.',
 '04b': 'Threads between trunks, rolls right over, and passes through a branch.',
 '04c': 'Starts between his shaking fingers, then goes slowly up to his face.',
 '05': 'Goes through the empty ring of his arms; a grey cauldron begins to appear in it.',
 '05b': "Is Goyle's memory: swoops down, freezes, and circles the frozen group.",
 '05c': "Flies from behind Draco's head into Goyle's eye.",
 '05d': 'Looks through the half-made goggles: the picture turns green.',
 '06': "Rises out of the liquid, up the stick, to Harry's eyes.",
 '06b': 'Shoots straight up through the leaves until the armies are toys.',
 '07': 'Goes through the wall; colours bend; stops at Susan.',
 '07b': 'Flies between the turning pieces; each one shows Susan.',
 '07c': 'Runs ahead of the fire along the ground, with the flames right behind.',
 '07d': 'Falls beside him, upside down, until the grass fills the picture.',
 '08': 'World slows. Stretches the space between them, then snaps to her eyes.',
 '08b': 'Rides her red spell past his ear, turns, and rides his spell back.',
 '09': 'Falls with Neville while the world turns around him.',
 '09b': 'Skims the ground, slides under his hand, stops at his face.',
 '10': 'Goes under their boots while time almost stops.',
 '10b': 'Circles the crossed blades with time almost stopped.',
 '10c': "Slides along Daphne's blade on the ground, up to Neville's face.",
 '10d': 'Follows the boot. At the hit everything stops, and the focus jumps to the shocked faces.',
 '10e': 'Follows his look down to Hannah, then her spell back to his chest.',
 '11': "Passes under the cloth: a glimpse of the cauldron, then Harry's face.",
 '11b': "Flies through Harry's green lens: the blinding light turns calm.",
 '12': "Goes into Zabini's lens and out of Dean's goggles.",
 '12b': 'Changes from green to white light each time a pair of glasses is pulled off.',
 '13': 'Circles both slowly; the forest behind them melts away.',
 '13b': 'Turns with her, once around, while the curse passes over her hair.',
 '13c': 'Rides the spell into the keyhole and turns with the lock inside.',
 '13d': 'Spins with the flying wand, looking down on both of them.',
 '14': "Lies beside Draco's sleeping face; the running boots come closer.",
 '14b': 'Goes through one lens after another, from Dean to Padma.',
 '14c': 'Rises with the splash and looks down on the three armies.',
 '14d': 'Runs backward low, then lets all of Dragon run through it.',
 '15': 'Starts inside the open padlock, pulls out, and rises with the rain going up past it.',
 '15b': 'Stays with Draco while the others walk out of focus into the rain.',
}
# seconds of each picture: from the "length" rows in ../animatic/lines.txt
SECONDS = {l.split()[0]: float(l.split()[2]) for l in (HERE.parent / 'animatic/lines.txt').read_text(encoding='utf8').splitlines() if ' length ' in l and l[0] != '#'}
W, H, T, G, C = 640, 360, 124, 22, 4
def font(size, bold=False):
    try: return ImageFont.truetype('arialbd.ttf' if bold else 'arial.ttf', size)
    except OSError: return ImageFont.load_default(size)
f = HERE / 'pictures/arrows.json'; arrows = json.loads(f.read_text()) if f.exists() else {}
card = Image.new('RGB', (1280, 720), '#20262B'); d = ImageDraw.Draw(card)
for i, n in enumerate(('Sunshine', 'Chaos', 'Dragon')):
    p = Image.open(PATCH / f'{n} patch.png').convert('RGBA').resize((300, 300), Image.LANCZOS); m = Image.new('L', (1200, 1200)); ImageDraw.Draw(m).ellipse((14, 14, 1186, 1186), fill=255); card.paste(p, (130 + i * 360, 130), m.resize((300, 300), Image.LANCZOS))
d.text((640, 520), 'Help us make TheHPMOR', font=font(54, True), fill='#F4F1E8', anchor='mm'); d.text((640, 592), 'github.com/JayttCorrea/TheHPMOR', font=font(30), fill='#B9C4CA', anchor='mm'); card.save(HERE / 'pictures/Scene 16.png')
rows = -(-len(P) // C); page = Image.new('RGB', (G + C * (W + G), 90 + rows * (H + T + G)), '#F3F1EC'); d = ImageDraw.Draw(page)
total = round(sum(SECONDS[p[0]] for p in P)); d.text((G, 24), 'Pilot storyboard: the battle of Chapter 78', font=font(34, True), fill='#22282C'); d.text((page.width - G, 36), f'16 scenes, {len(P)} pictures, about {total // 60}:{total % 60:02}. Orange: arrows show movement, text is the planned camera move.', font=font(20), fill='#5A646A', anchor='ra')
for i, (n, title, text) in enumerate(P):
    sec = round(SECONDS[n])
    x, y = G + i % C * (W + G), 90 + i // C * (H + T + G); im = Image.open(HERE / f'pictures/Scene {n}.png').convert('RGB').resize((W * 2, H * 2), Image.LANCZOS); q = ImageDraw.Draw(im)
    for a, b in arrows.get('Scene ' + n, []):
        (x0, y0), (x1, y1) = [(p[0] * W * 2, (1 - p[1]) * H * 2) for p in (a, b)]; t = atan2(y1 - y0, x1 - x0)
        for c, w, r in (('#FFFFFF', 20, 46), ('#F0661E', 11, 38)): q.line((x0, y0, x1, y1), fill=c, width=w); q.polygon([(x1 + (r * .75) * cos(t), y1 + (r * .75) * sin(t))] + [(x1 + r * cos(t + s), y1 + r * sin(t + s)) for s in (2.2, -2.2)], fill=c)
    page.paste(im.resize((W, H), Image.LANCZOS), (x, y)); d.rectangle((x, y, x + W - 1, y + H - 1), outline='#22282C', width=2)
    d.text((x, y + H + 10), f'{n.lstrip("0")}  {title}', font=font(23, True), fill='#22282C')
    if sec: d.text((x + W, y + H + 13), f'{sec} s', font=font(19), fill='#5A646A', anchor='ra')
    for k, l in enumerate(wrap(text, 66)[:2]): d.text((x, y + H + 42 + 22 * k), l, font=font(19), fill='#3B444A')
    if n in CAMERA:
        for k, l in enumerate(wrap('Camera: ' + CAMERA[n], 72)[:2]): d.text((x, y + H + 68 + 21 * k), l, font=font(18), fill='#B4480F')
page.save(HERE / 'Storyboard.png', optimize=True); print('Storyboard.png', page.size, len(P), 'pictures,', total, 'seconds')
