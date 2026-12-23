"""Draws the Dragon Army and Sunshine Regiment patches in the style of "Chaos patch.png".

  python make_patches.py            (needs Pillow and numpy; writes into the textures folder)

Change the colours, words or shapes below and run it again. A picture made another way can replace these:
save it as textures/Dragon patch.png or textures/Sunshine patch.png, square, with the circle touching all four edges.
"""
from pathlib import Path
from math import cos, sin, pi, radians
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
N = 2048; C = N / 2                                  # drawn at double size, saved at half
OUT = Path(__file__).with_name('textures'); FONT = 'arialbd.ttf'
rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
yy, xx = np.mgrid[0:N, 0:N].astype(float); X, Y = xx - C, yy - C; R = np.hypot(X, Y); A = np.arctan2(Y, X)
rng = np.random.default_rng(3)
def blur(a, r): return np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(r)), float) / 255
grain = blur(rng.random((N, N)), 3); grain = (grain - grain.mean()) / grain.std()
twill = np.sin((X + Y * .55) * 2 * pi / 13)          # diagonal weave of the cloth
def lay(img, mask, colour, thread=0., along=None):   # paint a colour through a soft mask, with thread shading
    tone = rgb(colour) * (1 + .035 * grain + thread * (twill if along is None else along))[..., None]
    return img * (1 - mask[..., None]) + tone * mask[..., None]
def ring(r, w): return np.clip((w / 2 - abs(R - r)) / 2 + .5, 0, 1)
def disc(r): return np.clip((r - R) / 2 + .5, 0, 1)
def shape(points):
    m = Image.new('L', (N, N)); ImageDraw.Draw(m).polygon([(C + x, C + y) for x, y in points], fill=255); return np.asarray(m.filter(ImageFilter.GaussianBlur(1.5)), float) / 255
def grow(mask, px):
    m = Image.fromarray(np.uint8(mask * 255))
    for _ in range(px // 4): m = m.filter(ImageFilter.MaxFilter(9))
    return np.asarray(m.filter(ImageFilter.GaussianBlur(1.5)), float) / 255
def curve(knots, steps=24):                          # smooth closed line through the points; a point marked 1 is a sharp tip
    out = []; k = len(knots); P = [np.array(p[:2], float) for p in knots]; sharp = [len(p) > 2 for p in knots]
    for i in range(k):
        a, b = P[i], P[(i + 1) % k]
        ta = (b - P[i - 1]) / 2 if not sharp[i] else (b - a) * .4; tb = (P[(i + 2) % k] - a) / 2 if not sharp[(i + 1) % k] else (b - a) * .4
        for t in np.linspace(0, 1, steps, endpoint=False):
            out.append((2*t**3-3*t**2+1) * a + (t**3-2*t**2+t) * ta + (-2*t**3+3*t**2) * b + (t**3-t**2) * tb)
    return out
def words(text, r, size, top, gap=10):               # letters that follow the circle
    f = ImageFont.truetype(FONT, size); wide = [f.getlength(c) + gap for c in text]; total = sum(wide); at = -total / 2; page = Image.new('L', (N, N))
    for c, w in zip(text, wide):
        a = (at + w / 2) / r; at += w; t = Image.new('L', (size * 2, size * 2)); ImageDraw.Draw(t).text((size, size), c, fill=255, font=f, anchor='mm')
        t = t.rotate(-np.degrees(a) if top else np.degrees(a), Image.BICUBIC); x, y = C + r * sin(a), C - r * cos(a) if top else C + r * cos(a)
        page.paste(255, (round(x - size), round(y - size)), t)
    return np.asarray(page.filter(ImageFilter.GaussianBlur(1.2)), float) / 255
INK = '1E1414'
def patch(name, top, bottom, field, inner, letters, letter_shade, emblem, size):
    img = np.zeros((N, N, 3)) + rgb(INK)
    img = lay(img, disc(980), field, .035); img = lay(img, disc(650), inner, .035)
    for word, up, r in ((top, True, 806), (bottom, False, 806)):
        m = words(word, r, size, up); img = lay(img, np.roll(m, 7, 0) * .55, INK); img = lay(img, m, letter_shade); core = np.clip(blur(m, 7) * 2 - .95, 0, 1); img = lay(img, core, letters, .03, np.sin(A * 800))
    img = emblem(img)
    img = lay(img, ring(652, 46), INK); img = lay(img, ring(652, 34), 'C9962E', .16, np.sin(A * 330 + R * .12)); img = lay(img, ring(647, 9), 'F0CB6A')
    img = lay(img, ring(944, 12), INK)
    rim = np.clip((R - 948) / 76, 0, 1); round_ = (1 - (rim * 2 - 1) ** 2) * .5 - .22
    img = lay(img, disc(1022) * np.clip((R - 948) / 2 + .5, 0, 1), 'D9A93C', 1., round_ + .13 * np.sin(A * 520 + rim * 1.2))
    img = img * disc(1022)[..., None] + rgb(INK) * (1 - disc(1022))[..., None]
    Image.fromarray(np.uint8(np.clip(img, 0, 255))).resize((1024, 1024), Image.LANCZOS).save(OUT / name); print('Saved', name)

def flame(img):
    big = curve([(-10, -560, 1), (70, -400), (55, -270), (120, -200), (190, -290), (195, -400, 1), (320, -190), (365, 60), (310, 300), (150, 465), (-20, 500), (-190, 455), (-320, 290), (-355, 70), (-300, -110), (-265, -250, 1), (-190, -140), (-130, -150), (-95, -300), (-60, -430)])
    mid = curve([(-5, -290, 1), (50, -130), (110, -40), (165, -130, 1), (240, 60), (215, 280), (90, 410), (-20, 430), (-140, 400), (-235, 260), (-235, 90), (-190, -40, 1), (-125, 20), (-70, -80), (-35, -190)])
    hot = curve([(0, -20, 1), (55, 110), (110, 210), (85, 340), (-10, 390), (-110, 345), (-130, 215), (-70, 110)])
    m = shape(big); img = lay(img, grow(m, 16), INK); img = lay(img, m, 'E2481F', .03, np.sin(Y / 2.2))
    side = m * (1 - np.roll(m, -26, 1)); img = lay(img, side, 'A92C18')
    m = shape(mid); img = lay(img, m, 'F7941D', .03, np.sin(Y / 2.2)); m = shape(hot); return lay(img, m, 'FFE27A', .03, np.sin(Y / 2.2))
def smile(img):
    face = disc(500); img = lay(img, disc(518), INK); img = lay(img, face, 'E9A81C'); lit = np.clip((492 - np.hypot(X + 34, Y + 34)) / 2 + .5, 0, 1) * face; img = lay(img, lit, 'FFD93B', .025, np.sin((X - Y) / 2.6))
    for s in (-1, 1):
        e = np.clip((1 - np.hypot((X - s * 165) / 58, (Y + 135) / 112)) * 30 + .5, 0, 1); img = lay(img, e, INK)
        g = np.clip((1 - np.hypot((X - s * 165 + 16) / 17, (Y + 185) / 30)) * 14 + .5, 0, 1); img = lay(img, g, 'FFFFFF')
    r = np.hypot(X, Y + 20); a = np.degrees(np.arctan2(Y + 20, X)); m = np.clip((23 - abs(r - 318)) / 2 + .5, 0, 1) * ((a > 18) & (a < 162))
    for d in (18, 162): m = np.maximum(m, np.clip((30 - np.hypot(X - 318 * cos(radians(d)), Y + 20 - 318 * sin(radians(d)))) / 2 + .5, 0, 1))
    return lay(img, m, INK)
OUT.mkdir(exist_ok=True)
patch('Dragon patch.png', 'DRAGON', 'ARMY', '1F4FA8', '183C82', 'FBF1D3', 'CDBB90', flame, 236)
patch('Sunshine patch.png', 'SUNSHINE', 'REGIMENT', 'F2B51D', 'E9791F', '43210F', '2A130A', smile, 206)
