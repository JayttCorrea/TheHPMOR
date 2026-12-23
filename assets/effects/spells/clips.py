"""Make the videos and the overview picture from drawn frames. Needs Python with Pillow, and ffmpeg.

  python clips.py FRAMES_FOLDER

Makes videos/<spell>.mp4, "All spells.mp4" (the names are subtitles you can switch on) and Spells.png.
"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
HERE = Path(__file__).resolve().parent; F = Path(sys.argv[1])
SPELLS = [  # file, name, who, what it looks like, frame for the overview
 ('Colloportus', 'Colloportus', 'Draco locks a glove', 'Eight golden signs, a ring that snaps shut', 58), ('Breaking_Drill', 'Breaking Drill Hex', 'Goyle attacks', 'A turning drill, a shower of sparks', 46),
 ('Prismatis', 'Prismatis', 'Tracey blocks the way', 'A wall of coloured glass that spreads', 44), ('Finite_Incantatem', 'Finite Incantatem', 'Susan ends the wall', 'A silver wave; the wall turns to dust', 45),
 ('Inflammare', 'Inflammare', 'Tracey stops the charge', 'A line of fire that follows the wand', 62), ('Luminos', 'Luminos', 'Ernie hits the broom', 'A small sun; the broom glows red', 34),
 ('Hover', 'Hover Charm', 'Tracey slows the fall', 'Rising rings, wind and feathers', 58), ('Contego', 'Contego', 'Hannah shields', 'A round screen that ripples when hit', 57),
 ('Tonare', 'Tonare (Most Ancient Blade)', 'Daphne makes the sword', 'Lightning that becomes a sword', 28), ('Stupefy', 'Stupefy', 'Hermione stuns', 'Red lightning, very fast', 30),
 ('Expelliarmus', 'Expelliarmus', "Draco's duelling hex", 'Two bands that wind like a corkscrew', 32), ('Densaugeo', 'Densaugeo', "Draco's tooth hex", 'Snapping teeth in sour green mist', 36),
 ('Alohomora', 'Alohomora', 'Hermione opens the lock', 'A thin blue thread; the golden signs burst', 47), ('Somnium', 'Somnium', 'Hannah puts Neville to sleep', 'Slow dust and small moons', 50), ('Sunlight', "Harry's sunlight (a potion)", 'Harry throws it', 'Blinding purple light', 46)]
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *map(str, a)], check=True)
V = HERE / 'videos'; V.mkdir(exist_ok=True); clock = lambda t: f'00:{int(t // 60):02}:{int(t % 60):02},{round(t % 1 * 1000):03}'; t = 0; cues = []; code = ('-c:v', 'libx264', '-threads', 3, '-crf', 18, '-pix_fmt', 'yuv420p')
for f, name, who, look, _ in SPELLS:
    n = len(list((F / f).glob('*.jpg'))); ff('-framerate', 24, '-i', F / f / '%04d.jpg', *code, V / f'{f}.mp4'); cues.append((t, t + n / 24, name)); t += n / 24
(HERE / 'All spells.en.srt').write_text('\n'.join(f'{i}\n{clock(a)} --> {clock(b - .05)}\n{n}\n' for i, (a, b, n) in enumerate(cues, 1)), encoding='utf8', newline='\n'); (V / 'list.txt').write_text(''.join(f"file '{f[0]}.mp4'\n" for f in SPELLS), encoding='utf8')
ff('-f', 'concat', '-i', V / 'list.txt', '-i', HERE / 'All spells.en.srt', '-map', '0:v', '-map', 1, '-c:v', 'copy', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-movflags', '+faststart', HERE / 'All spells.mp4'); (V / 'list.txt').unlink()
W, H = 640, 360; sheet = Image.new('RGB', (3 * (W + 20) + 20, 5 * (H + 80) + 20), '#F2F1EC'); d = ImageDraw.Draw(sheet); font = lambda s, b=False: ImageFont.truetype('arialbd.ttf' if b else 'arial.ttf', s)
for i, (f, name, who, look, k) in enumerate(SPELLS): x, y = 20 + i % 3 * (W + 20), 20 + i // 3 * (H + 80); sheet.paste(Image.open(F / f / f'{k:04}.jpg').resize((W, H), Image.LANCZOS), (x, y)); d.text((x, y + H + 6), name, font=font(24, True), fill='#1E1E1E'); d.text((x, y + H + 38), f'{who}. {look}', font=font(18), fill='#444')
sheet.save(HERE / 'Spells.png'); print('videos', len(SPELLS), 'seconds', round(t, 1))
