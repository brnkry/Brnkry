# Woche 2: horizontal geteiltes Thumbnail. Oben Berlin meldet, unten Warschau antwortet (zugespitzt, keine wörtlichen Zitate).
# python3 make_thumb_split.py QB.otf TOP.png BOTTOM.png OUT.jpg
import sys, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
QB, TOP, BOT, OUT = sys.argv[1:5]
W, H = 1280, 720; MID = 360; GAP = 8
WHITE, RED, BLACK = (250, 248, 242), (220, 20, 60), (12, 12, 14)
def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track*(len(s) - 1))
    a, de = font.getmetrics(); T = Image.new('L', (wid + 60, a + de + 60), 0); dd = ImageDraw.Draw(T); xx = 30
    for c in s: dd.text((xx, 30), c, font=font, fill=255); xx += dd.textlength(c, font=font) + track
    return T.crop(T.getbbox())
def fit(s, size, maxw, track=4):
    while True:
        T = tl(s, qb(size), track)
        if T.width <= maxw: return T
        size -= 3
def put(c, T, xy, col, shadow=240, blur=10, off=(3, 5)):
    x0, y0 = int(xy[0]), int(xy[1])
    if shadow:
        mm = Image.new('L', c.size, 0); mm.paste(T, (x0 + off[0], y0 + off[1]))
        sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v*shadow//255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, col + (0,)); mm = Image.new('L', c.size, 0); mm.paste(T, (x0, y0)); t.putalpha(mm); c.alpha_composite(t)
def cover(im, w, h, cx=0.5, cy=0.5):
    s = max(w/im.width, h/im.height); im = im.resize((int(im.width*s + 1), int(im.height*s + 1)), Image.LANCZOS)
    x = int((im.width - w)*cx); y = int((im.height - h)*cy); return im.crop((x, y, x + w, y + h))
def grade(im, lo, hi, con=1.25, vig=0.7, side=0):
    a = np.asarray(im.convert('L')).astype(np.float32)/255
    a = np.clip((a - 0.5)*con + 0.5, 0, 1)
    a = a[..., None]*np.array(hi) + (1 - a[..., None])*np.array(lo)
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - vig*np.clip(np.sqrt(((x - w*0.5)/w)**2*1.2 + ((y - h/2)/h)**2*1.0) - 0.15, 0, 1)**1.3
    a = a*v[..., None]
    if side:  # Text-Seite abdunkeln
        g = np.clip(1 - x/(w*0.75), 0, 1)**1.2; a = a*(1 - 0.55*g[..., None])
    return a
PW = 820
def half(path, cx, cy, lo, hi):
    g = grade(cover(Image.open(path), PW, MID - GAP//2, cx, cy), lo, hi, 1.3, 0.35)
    out = np.zeros((MID - GAP//2, W, 3), np.float32) + np.array(lo)*0.6
    ramp = np.clip(np.linspace(0, 1, PW)/0.45, 0, 1)**1.5
    out[:, W - PW:] = out[:, W - PW:]*(1 - ramp[None, :, None]) + g*ramp[None, :, None]
    return out
import os
TCX, TCY = float(os.environ.get('TCX', 0.5)), float(os.environ.get('TCY', 0.75))
BCX, BCY = float(os.environ.get('BCX', 0.5)), float(os.environ.get('BCY', 0.6))
top = half(TOP, TCX, TCY, (0.02, 0.03, 0.05), (0.80, 0.86, 0.94))
bot = half(BOT, BCX, BCY, (0.05, 0.02, 0.01), (1.0, 0.80, 0.58))
h2 = bot.shape[0]; y, x = np.mgrid[0:h2, 0:W].astype(np.float32)
bot = bot + np.exp(-(((x - 1050)/380)**2 + ((y - h2)/170)**2))[..., None]*np.array([0.55, 0.20, 0.05])   # Glut von unten
a = np.zeros((H, W, 3), np.float32); a[:MID - GAP//2] = top; a[MID + GAP//2:] = bot
a = a + np.random.default_rng(3).normal(0, 0.022, (H, W))[..., None]
c = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).convert('RGBA')
d = ImageDraw.Draw(c); d.rectangle([0, MID - GAP//2, W, MID + GAP//2], fill=RED + (255,))
# oben: Berlin
L = tl('BERLIN, 8. SEPTEMBER 1939', qb(30), 4); p = 9
d.rectangle([40, 40, 40 + L.width + 2*p, 40 + L.height + 2*p], fill=WHITE + (255,)); put(c, L, (40 + p, 40 + p), BLACK, shadow=0)
T = fit('WIR SIND IN WARSCHAU!', 96, 760); put(c, T, (40, 40 + L.height + 2*p + 26), WHITE)
# unten: Warschau
y0 = MID + 40
L2 = tl('WARSCHAU', qb(30), 4); d.rectangle([40, y0, 40 + L2.width + 2*p, y0 + L2.height + 2*p], fill=RED + (255,)); put(c, L2, (40 + p, y0 + p), WHITE, shadow=0)
T2 = fit('WOVON REDET IHR?', 96, 760); put(c, T2, (40, y0 + L2.height + 2*p + 26), WHITE)
# Serie oben rechts
S = tl('WOCHE 2', qb(36), 4); d.rectangle([W - 40 - S.width - 20, 40, W - 40, 40 + S.height + 20], fill=RED + (255,)); put(c, S, (W - 50 - S.width, 50), WHITE, shadow=0)
c.convert('RGB').save(OUT, quality=93)
