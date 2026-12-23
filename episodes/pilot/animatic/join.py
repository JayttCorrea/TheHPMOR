"""Join the frames into one video and add the subtitles from lines.txt.   python join.py FRAMES_FOLDER 12
                                                                 python join.py FRAMES_FOLDER 12 02 04   only the videos of scenes 02 and 04 (quick)
(12: pictures per second of the frames. Needs ffmpeg and Python with Pillow.)

Makes:  Pilot video.mp4           no words in the picture; English subtitles are a track that the player switches on or off
        Pilot video.en.srt        the same subtitles as a file, for any player or for translators
        scenes/Scene 01.mp4, .en.srt ... one video for each scene (2, 2b and 2c together, and so on)
A picture without frames is shown as a still that comes slowly closer.
"""
import subprocess, sys
from pathlib import Path
from PIL import Image
HERE = Path(__file__).resolve().parent; frames = Path(sys.argv[1]); fps = int(sys.argv[2]); W, H = 960, 540
only = sys.argv[3:]; order, length, lines = [], {}, []
for l in (HERE / 'lines.txt').read_text(encoding='utf8').splitlines():
    if not l.strip() or l[0] == '#': continue
    if '|' in l: n, a, d, t = [x.strip() for x in l.split('|', 3)]; lines.append((n, float(a), float(d), t.replace(' / ', '\n')))
    else: n, _, s = l.split(); order.append(n); length[n] = float(s)
if only: order = [n for n in order if n[:2] in only]; lines = [l for l in lines if l[0] in order]
start = {n: sum(length[m] for m in order[:i]) for i, n in enumerate(order)}
def clock(t): ms = round(t * 1000); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
cues = [(start[n] + a, start[n] + min(a + d, length[n]), t) for n, a, d, t in lines]; assert all(b <= c for (_, b, _), (c, _, _) in zip(cues, cues[1:])), 'two subtitles overlap'
for a, b, t in cues:
    if len(t) / (b - a) > 17: print(f'Fast to read ({len(t) / (b - a):.0f} letters a second):', t.replace('\n', ' '))
def write(name, cues): (HERE / name).write_text('\n'.join(f'{i}\n{clock(a)} --> {clock(b)}\n{t}\n' for i, (a, b, t) in enumerate(cues, 1)), encoding='utf8', newline='\n')
film = 'Pilot video' if not only else '_part'; write(film + '.en.srt', cues)
def ff(*a, **k): return ['ffmpeg', '-v', 'error', '-y', *a]
code = ['-c:v', 'libx264', '-threads', '3', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', '-movflags', '+faststart']
SUBS = ['-map', '0:v', '-map', '1', '-c:s', 'mov_text', '-metadata:s:s:0', 'language=eng', '-metadata:s:s:0', 'title=English']
p = subprocess.Popen(ff('-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-i', str(HERE / f'{film}.en.srt'), *SUBS, *code, str(HERE / f'{film}.mp4')), stdin=subprocess.PIPE)
for n in order:
    count = round(length[n] * fps); folder = frames / f'Scene {n}'; still = HERE.parent / f'storyboard/pictures/Scene {n}.png'
    if folder.exists():
        pics = sorted(folder.glob('*.jpg'))[:count]
        if len(pics) < count: print(f'Scene {n}: {count - len(pics)} frames missing; the last one is held')
        for i in range(count): p.stdin.write(Image.open(pics[min(i, len(pics) - 1)]).convert('RGB').tobytes())
    else:                                            # a flat card: come slowly closer
        im = Image.open(still).convert('RGB')
        for i in range(count): z = 1 + .06 * i / count; w, h = im.width / z, im.height / z; x, y = (im.width - w) / 2, (im.height - h) / 2; p.stdin.write(im.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h)).tobytes())
p.stdin.close(); assert p.wait() == 0
(HERE / 'scenes').mkdir(exist_ok=True)
for k in dict.fromkeys(n[:2] for n in order):        # one video for each scene
    part = [n for n in order if n[:2] == k]; a = start[part[0]]; long = sum(length[n] for n in part); name = f'scenes/Scene {k}'
    write(name + '.en.srt', [(b - a, c - a, w) for b, c, w in cues if a <= b < a + long]); words = (HERE / f'{name}.en.srt').stat().st_size > 0
    subprocess.run(ff('-ss', f'{a:.3f}', '-i', f'{film}.mp4', *(['-i', f'{name}.en.srt', *SUBS] if words else ['-map', '0:v']), '-t', f'{long:.3f}', *code[:6], '-crf', '18', *code[8:], f'{name}.mp4'), cwd=HERE, check=True)
    if not words: (HERE / f'{name}.en.srt').unlink()
if only: [(HERE / (film + e)).unlink() for e in ('.mp4', '.en.srt')]
t = sum(length[n] for n in order); print(f'{int(t // 60)}:{int(t % 60):02}, {len(order)} pictures, {len(cues)} subtitles')
