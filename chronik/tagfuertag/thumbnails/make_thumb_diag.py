# Woche 2: diagonal geteiltes Thumbnail ohne Linie. Oben links Berlin, unten rechts Warschau, weicher Rauchübergang.
# python3 make_thumb_diag.py QB.otf TOP.png BOTTOM.png OUT.jpg   (Ausschnitt per Umgebung: TCX TCY TZ BCX BCY BZ)
import sys, os, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
QB, TOP, BOT, OUT = sys.argv[1:5]
W, H = 1280, 720
WHITE, RED, BLACK = (250, 248, 242), (220, 20, 60), (12, 12, 14)
E = lambda k, d: float(os.environ.get(k, d))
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
def put(c, T, xy, col, shadow=245, blur=12, off=(3, 5)):
    x0, y0 = int(xy[0]), int(xy[1])
    if shadow:
        mm = Image.new('L', c.size, 0); mm.paste(T, (x0 + off[0], y0 + off[1]))
        sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v*shadow//255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, col + (0,)); mm = Image.new('L', c.size, 0); mm.paste(T, (x0, y0)); t.putalpha(mm); c.alpha_composite(t)
def place(path, cx, cy, zoom):
    im = Image.open(path).convert('L'); s = max(W/im.width, H/im.height)*zoom
    im = im.resize((int(im.width*s + 1), int(im.height*s + 1)), Image.LANCZOS)
    x = int((im.width - W)*cx); y = int((im.height - H)*cy); return np.asarray(im.crop((x, y, x + W, y + H))).astype(np.float32)/255
def tone(a, lo, hi, con=1.3):
    a = np.clip((a - 0.5)*con + 0.5, 0, 1); return a[..., None]*np.array(hi) + (1 - a[..., None])*np.array(lo)
def noise(h, w, s, seed):
    r = np.random.default_rng(seed).random((h//s + 2, w//s + 2)).astype(np.float32)
    return cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)
def fbm(h, w, seed, o=5, base=200):
    out = 0; a = 1; tot = 0
    for i in range(o): out = out + a*noise(h, w, max(2, base >> i), seed + i); tot += a; a *= 0.5
    return out/tot

A = tone(place(TOP, E('TCX', 0.5), E('TCY', 0.6), E('TZ', 1.0)), (0.02, 0.03, 0.05), (0.80, 0.87, 0.96))
Bq = tone(place(BOT, E('BCX', 0.5), E('BCY', 0.5), E('BZ', 1.0)), (0.06, 0.02, 0.01), (1.0, 0.80, 0.56))
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
# Diagonale von oben rechts nach unten links; weicher Rauchrand statt Linie
d = (x/W)*0.95 + (y/H)*1.0 - 1.0                         # <0 oben links, >0 unten rechts
d = d + (fbm(H, W, 7, 5, 260) - 0.5)*0.42 + (fbm(H, W, 9, 3, 60) - 0.5)*0.10
m = np.clip(0.5 + d/0.22, 0, 1); m = m*m*(3 - 2*m)        # 0 = Berlin, 1 = Warschau
a = A*(1 - m[..., None]) + Bq*m[..., None]
seam = np.exp(-(d/0.12)**2)                               # im Übergang: Rauch und Glut, keine Kante
smoke = fbm(H, W, 21, 6, 180)
a = a*(1 - 0.45*seam[..., None]) + seam[..., None]*smoke[..., None]*np.array([0.30, 0.26, 0.24])*0.6
a = a + (seam*np.clip(smoke - 0.45, 0, 1)*2)[..., None]*np.array([0.50, 0.17, 0.04])*0.7
# Text-Ecken abdunkeln, Vignette, Glut unten rechts
a = a*(1 - 0.55*np.exp(-(((x - 60)/560)**2 + ((y - 60)/260)**2)))[..., None]
a = a*(1 - 0.50*np.exp(-(((x - W + 60)/560)**2 + ((y - H + 60)/260)**2)))[..., None]
v = 1 - 0.55*np.clip(np.sqrt(((x - W/2)/W)**2*1.2 + ((y - H/2)/H)**2*1.6) - 0.2, 0, 1)**1.3; a = a*v[..., None]
a = a + np.random.default_rng(3).normal(0, 0.022, (H, W))[..., None]
c = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).convert('RGBA'); dr = ImageDraw.Draw(c)
p = 9
L = tl('BERLIN, 8. SEPTEMBER 1939', qb(30), 4); dr.rectangle([40, 40, 40 + L.width + 2*p, 40 + L.height + 2*p], fill=WHITE + (255,)); put(c, L, (40 + p, 40 + p), BLACK, shadow=0)
T = fit(os.environ.get('T1', 'WIR SIND IN WARSCHAU!'), 92, 720); put(c, T, (40, 40 + L.height + 2*p + 22), WHITE)
T2 = fit(os.environ.get('T2', 'WOVON REDET IHR?'), 92, 720); y2 = H - 100 - T2.height; put(c, T2, (W - 40 - T2.width, y2), WHITE)
L2 = tl('WARSCHAU', qb(30), 4); yl = y2 - 22 - L2.height - 2*p
dr.rectangle([W - 40 - L2.width - 2*p, yl, W - 40, yl + L2.height + 2*p], fill=RED + (255,)); put(c, L2, (W - 40 - L2.width - p, yl + p), WHITE, shadow=0)
MODE = os.environ.get('MODE', 'ecke')                        # ecke | mitte (gedreht entlang Übergang) | flach (mittig waagerecht)
if MODE == 'ecke':
    from serie import serie; serie(c, 2, qb, tl, put)
else:
    # Serientitel im Übergang: kein Feld, Schrift nimmt links das kalte, rechts das warme Licht auf, Rauch zieht darüber
    A1 = tl('DER ZWEITE WELTKRIEG', qb(int(E('S1', 38))), 9); A2 = tl('WOCHE 2', qb(int(E('S2', 128))), 10)
    bw = max(A1.width, A2.width) + 80; bh = A1.height + A2.height + 22 + 80
    blk = Image.new('L', (bw, bh), 0); blk.paste(A1, ((bw - A1.width)//2, 40)); blk.paste(A2, ((bw - A2.width)//2, 40 + A1.height + 22))
    ang = float(np.degrees(np.arctan(0.95*H/W))) if MODE == 'mitte' else 0.0
    blk = blk.rotate(ang, resample=Image.BICUBIC, expand=True)
    tm = Image.new('L', (W, H), 0); tm.paste(blk, (int(W/2 - blk.width/2 + E('MX', 0)), int(H/2 - blk.height/2 + E('MY', 0))))
    t = np.asarray(tm).astype(np.float32)/255
    base = np.asarray(c.convert('RGB')).astype(np.float32)/255
    halo = cv2.GaussianBlur(t, (0, 0), 22); base = base*(1 - 0.55*np.clip(halo*1.6, 0, 1))[..., None]
    glow = cv2.GaussianBlur(t, (0, 0), 9)
    base = base + (glow*m*0.55)[..., None]*np.array([0.95, 0.38, 0.10]) + (glow*(1 - m)*0.35)[..., None]*np.array([0.45, 0.60, 0.95])
    col = (1 - m)[..., None]*np.array([0.86, 0.92, 1.0]) + m[..., None]*np.array([1.0, 0.91, 0.78])
    wisp = np.clip((fbm(H, W, 33, 5, 120) - 0.42)*2.2, 0, 1)*seam             # Rauchfahnen über der Schrift
    ta = (t*(1 - 0.55*wisp))[..., None]
    out = base*(1 - ta) + col*ta + np.random.default_rng(5).normal(0, 0.018, (H, W))[..., None]*t[..., None]
    c = Image.fromarray((np.clip(out, 0, 1)*255).astype(np.uint8)).convert('RGBA')
c.convert('RGB').save(OUT, quality=93)
