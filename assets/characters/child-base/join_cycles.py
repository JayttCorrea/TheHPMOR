"""Join the pictures from render_cycles.py into looping videos (needs Python with Pillow, and ffmpeg).

  python join_cycles.py pictures_folder videos_folder
"""
import subprocess, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
src, dst = map(Path, sys.argv[1:3]); W, H, SECONDS = 1280, 720, 8
CYCLES = {'Base Idle': 96, 'Base Walk': 24, 'Base Run': 16, 'Base Broom Hover': 72, 'Base Broom Cruise': 48, 'Base Broom Fast': 24, 'Base Broom Side Idle': 96, 'Base Broom Side Cruise': 48}       # frames in each cycle
MOVING = {'Base Broom Cruise': 1, 'Base Broom Fast': 3, 'Base Broom Side Cruise': 1}       # air rushing past: how many sets of streaks; the others hang still
try: font = ImageFont.truetype('arialbd.ttf', 30)
except OSError: font = ImageFont.load_default(30)
def cloud(d, x, y, s, c):
    for dx, dy, r in ((-60, 8, 26), (-25, -8, 36), (18, -14, 42), (58, 6, 30)): d.ellipse((x + (dx - r) * s, y + (dy - r) * s, x + (dx + r) * s, y + (dy + r) * s), fill=c)
    d.rounded_rectangle((x - 88 * s, y + 4 * s, x + 90 * s, y + 36 * s), 16 * s, fill=c)
def sky(t, streaks):                                    # t runs 0 to 1; everything drifts back by a whole tile, so it loops
    im = Image.new('RGB', (800, 900), (168, 206, 228)); d = ImageDraw.Draw(im); far, near, line = (198, 224, 238), (232, 242, 247), (246, 250, 252)
    for k in range(-1, 3): x = (k + t) * 400; cloud(d, x, 170, .8, far); cloud(d, x + 210, 700, .9, far)
    for k in range(-1, 2): x = (k + t) * 800; cloud(d, x + 120, 330, 1.5, near); cloud(d, x + 560, 830, 1.7, near); cloud(d, x + 640, 90, 1.2, near)
    for k in range(-1, 2) if streaks else ():
        for x, y, l in ((90, 250, 230), (820, 420, 170), (430, 620, 260), (1190, 780, 200), (1330, 140, 180), (300, 60, 300), (980, 540, 320), (620, 860, 280), (200, 480, 260), (1100, 330, 300), (700, 220, 280), (60, 700, 320), (1420, 620, 300), (520, 380, 260), (900, 800, 300))[:5 * streaks]: x += (k + t) * 1600; d.rounded_rectangle((x, y, x + l, y + 4), 2, fill=line)
    return im.resize((W // 2, H), Image.LANCZOS)
def video(pattern, target, loops):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-stream_loop', str(max(loops, 1) - 1), '-framerate', '24', '-start_number', '1', '-i', str(src / pattern), '-c:v', 'libx264', '-threads', '2', '-crf', '16', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', str(dst / target)], check=True)
small = {}
for name, n in CYCLES.items():
    for f in range(1, n + 1):
        im = Image.new('RGB', (W, H), (226, 232, 236))
        for i, v in enumerate(('three', 'side')):
            if 'Broom' in name: im.paste(sky((f - 1) / n if name in MOVING else 0, MOVING.get(name, 0)), (W // 2 * i, 0))
            a = Image.open(src / f'{name} {v} {f:03}.png'); im.paste(a, (W // 2 * i, 0), a)
        d = ImageDraw.Draw(im); d.rectangle((W // 2 - 2, 0, W // 2 + 1, H), fill=(255, 255, 255)); d.text((28, 24), name, (42, 26, 28), font)
        im.save(src / f'joined {name} {f:03}.png'); small[name, f] = im.crop((0, 0, W // 2, H)).resize((480, 540), Image.LANCZOS)
    video(f'joined {name} %03d.png', f'{name}.mp4', SECONDS * 24 // n)
for f in range(288):
    im = Image.new('RGB', (1920, 1080))
    for i, (name, n) in enumerate(CYCLES.items()): im.paste(small[name, f % n + 1], (480 * (i % 4), 540 * (i // 4)))
    im.save(src / f'all {f + 1:03}.png')
video('all %03d.png', 'All cycles.mp4', 1)
