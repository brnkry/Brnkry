# Woche 2: diagonal geteiltes Thumbnail mit kolorierten Fotos, weicher Rauchübergang ohne Linie.
# python3 make_thumb_diag2.py QB.otf BERLIN.jpg WARSCHAU.jpg OUT.jpg
# Umgebung: TX BX (Übergang oben/unten in Bildbreite), A_* / B_* (Bildpunkt PX PY -> Leinwand CX CY, Zoom Z),
#   ECKEN=1|0 (Berlin/Warschau-Texte), MODE=keine|flach|mitte|split, S1 S2 Schriftgrößen, ANG Winkel (split)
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
def place(path, P, im=None):
    # Bildpunkt (PX, PY) landet auf Leinwandpunkt (CX, CY); fehlender Rand wird gespiegelt (liegt unter Vignette)
    if im is None: im = cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB).astype(np.float32)/255
    h, w = im.shape[:2]; s = max(W/w, H/h)*E(P + 'Z', 1.0)
    im = cv2.resize(im, (int(w*s), int(h*s)), interpolation=cv2.INTER_AREA)
    pad = 900; im = cv2.copyMakeBorder(im, pad, pad, pad, pad, cv2.BORDER_REFLECT)
    x = int(pad + E(P + 'PX', 0.5)*w*s - E(P + 'CX', 0.5)*W); y = int(pad + E(P + 'PY', 0.5)*h*s - E(P + 'CY', 0.5)*H)
    out = im[y:y + H, x:x + W]
    if os.environ.get('FUELL', '0') == '1' and path is not None:
        # Rand nicht spiegeln: Bereich außerhalb des Fotos mit vergrößerter, unscharfer Fassung desselben Fotos füllen
        ok = np.ones(im.shape[:2], np.float32); ok[:pad] = 0; ok[-pad:] = 0; ok[:, :pad] = 0; ok[:, -pad:] = 0
        ok = cv2.GaussianBlur(ok[y:y + H, x:x + W], (0, 0), 30)
        big = cv2.resize(cv2.cvtColor(cv2.imread(path), cv2.COLOR_BGR2RGB).astype(np.float32)/255, (int(W*1.25), int(H*1.25)), interpolation=cv2.INTER_AREA)
        ox, oy = (big.shape[1] - W)//2, (big.shape[0] - H)//2; big = cv2.GaussianBlur(big[oy:oy + H, ox:ox + W], (0, 0), E("FBLUR", 5))*E("FDUNKEL", 0.8)
        out = out*ok[..., None] + big*(1 - ok[..., None])
    return out
def grade(a, mul, sat):
    g = a.mean(2, keepdims=True); a = g + (a - g)*sat
    return np.clip((np.clip(a*np.array(mul), 0, 1) - 0.5)*1.12 + 0.5, 0, 1)
def noise(h, w, s, seed):
    r = np.random.default_rng(seed).random((h//s + 2, w//s + 2)).astype(np.float32)
    return cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)
def fbm(h, w, seed, o=5, base=200):
    out = 0; a = 1; tot = 0
    for i in range(o): out = out + a*noise(h, w, max(2, base >> i), seed + i); tot += a; a *= 0.5
    return out/tot

A = grade(place(TOP, 'A_'), (0.90 - 0.08*E('KONTRAST', 0), 0.97, 1.08 + 0.08*E('KONTRAST', 0)), 0.80 - 0.15*E('KONTRAST', 0))                 # Berlin kühl
CUT = os.environ.get('CUT', '0') == '1'
if CUT:
    # Panzer freistellen (Polygon in Bildkoordinaten 0..1), steht vorne über dem Übergang
    src = cv2.imread(TOP); hh, ww = src.shape[:2]
    poly = [(940,35),(1020,35),(1040,110),(1110,185),(1170,235),(1185,285),(1245,275),(1355,330),(1375,450),(1425,495),(1425,545),(1395,585),
            (1445,800),(1505,1000),(1535,1125),(565,1125),(575,850),(595,640),(635,560),(675,515),(695,420),(735,320),(800,295),(868,325),(868,240),(918,180),(925,100)]
    mk = np.zeros((hh, ww), np.float32); cv2.fillPoly(mk, [np.array([(px/2000*ww, py/1125*hh) for px, py in poly], np.int32)], 1.0)
    mk = cv2.GaussianBlur(mk, (0, 0), ww/700)
    K = place(None, 'A_', np.repeat(mk[..., None], 3, 2))[..., 0]
    os.environ.setdefault('G_PX', os.environ.get('A_PX', '0.5')); os.environ.setdefault('G_PY', os.environ.get('A_PY', '0.5'))
    G = grade(place(TOP, 'G_'), (0.90, 0.97, 1.08), 0.70); G = cv2.GaussianBlur(G, (0, 0), E('GBLUR', 3))   # Graben dahinter, leicht unscharf
Bq = grade(place(BOT, 'B_'), (1.08 + 0.06*E('KONTRAST', 0), 1.00, 0.88 - 0.08*E('KONTRAST', 0)), 0.95 + 0.10*E('KONTRAST', 0))                # Warschau warm
y, x = np.mgrid[0:H, 0:W].astype(np.float32)
TX, BX = E('TX', 0.80), E('BX', 0.30)
d = (x/W - (TX + (BX - TX)*y/H))*0.95                                 # <0 Berlin (links oben), >0 Warschau
d = d + (fbm(H, W, 7, 5, 260) - 0.5)*0.30 + (fbm(H, W, 9, 3, 60) - 0.5)*0.07
m = np.clip(0.5 + d/0.18, 0, 1); m = m*m*(3 - 2*m)
a = (G if CUT else A)*(1 - m[..., None]) + Bq*m[..., None]
seam = np.exp(-(d/0.10)**2); smoke = fbm(H, W, 21, 6, 180)
a = a*(1 - 0.35*seam[..., None]) + seam[..., None]*smoke[..., None]*np.array([0.30, 0.27, 0.25])*0.5
a = a + (seam*np.clip(smoke - 0.5, 0, 1)*2)[..., None]*np.array([0.55, 0.20, 0.05])*0.55
if CUT:
    sh = cv2.GaussianBlur(K, (0, 0), 25); a = a*(1 - 0.5*sh*m)[..., None]        # Schatten des Panzers auf Warschau
    a = a*(1 - K[..., None]) + A*K[..., None]
ECK = os.environ.get('ECKEN', '1') == '1'
if ECK:
    a = a*(1 - 0.50*np.exp(-(((x - 60)/560)**2 + ((y - 60)/240)**2)))[..., None]
    a = a*(1 - 0.45*np.exp(-(((x - W + 60)/560)**2 + ((y - H + 120)/240)**2)))[..., None]
v = 1 - 0.50*np.clip(np.sqrt(((x - W/2)/W)**2*1.2 + ((y - H/2)/H)**2*1.6) - 0.22, 0, 1)**1.3; a = a*v[..., None]
a = a + np.random.default_rng(3).normal(0, 0.016, (H, W))[..., None]
c = Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).convert('RGBA'); dr = ImageDraw.Draw(c)
p = 9
if ECK:
    LS, TS, TW = int(E('LS', 30)), int(E('TS', 84)), int(E('TW', 640))      # Zeilen mit | trennen
    L = tl('BERLIN, 8. SEPTEMBER 1939', qb(LS), 4); dr.rectangle([40, 40, 40 + L.width + 2*p, 40 + L.height + 2*p], fill=WHITE + (255,)); put(c, L, (40 + p, 40 + p), BLACK, shadow=0)
    yy = 40 + L.height + 2*p + 20
    for z in os.environ.get('T1', 'WIR SIND IN WARSCHAU!').split('|'):
        T = fit(z, TS, TW); put(c, T, (40, yy), WHITE); yy += T.height + 14
    Z2 = [fit(z, TS, TW) for z in os.environ.get('T2', 'WOVON REDET IHR?').split('|')]
    y2 = H - 100 - sum(t.height + 14 for t in Z2) + 14; yy = y2
    for T2 in Z2: put(c, T2, (W - 40 - T2.width, yy), WHITE); yy += T2.height + 14
    L2 = tl('WARSCHAU', qb(LS), 4); yl = y2 - 20 - L2.height - 2*p
    dr.rectangle([W - 40 - L2.width - 2*p, yl, W - 40, yl + L2.height + 2*p], fill=RED + (255,)); put(c, L2, (W - 40 - L2.width - p, yl + p), WHITE, shadow=0)
MODE = os.environ.get('MODE', 'flach')
if MODE == 'unten':                               # gut lesbar auch klein: Block unten links, dunkler Verlauf, Kontur, nichts in der Bildmitte
    A1 = tl(os.environ.get('ZEILE1', '2. WELTKRIEG'), qb(int(E('S1', 74))), 6)
    A2 = tl(os.environ.get('WOCHE', 'WOCHE 2'), qb(int(E('S2', 230))), 8)
    x0 = int(E('UX', 48)); yb = H - int(E('UB', 46)); y2 = yb - A2.height; y1 = y2 - int(E('UG', 4)) - A1.height
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    cx, cy = x0 + A2.width*0.45, (y1 + yb)/2
    g = np.clip(1 - (((xx - cx)/(A2.width*0.95))**2 + ((yy - cy)/((yb - y1)*1.25))**2), 0, 1)**0.8
    base = np.asarray(c.convert('RGB')).astype(np.float32)*(1 - E('DUNKEL', 0.72)*g)[..., None]
    c = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).convert('RGBA')
    def kontur(T, xy, col, r):
        m = Image.new('L', c.size, 0); m.paste(T, xy); o = m.filter(ImageFilter.MaxFilter(2*r + 1))
        k = Image.new('RGBA', c.size, BLACK + (0,)); k.putalpha(o.point(lambda v: v*230//255)); c.alpha_composite(k)
        put(c, T, xy, col, shadow=255, blur=14, off=(4, 6))
    kontur(A1, (x0 + 6, y1), WHITE, 3)
    nz = os.environ.get('WOCHE', 'WOCHE 2').split(' ')
    if len(nz) == 2 and os.environ.get('ROTZAHL', '1') == '1':   # Wochenzahl rot
        Aw = tl(nz[0], qb(int(E('S2', 230))), 8); An = tl(nz[1], qb(int(E('S2', 230))), 8)
        kontur(Aw, (x0, y2), WHITE, 5); kontur(An, (x0 + Aw.width + int(E('S2', 230)*0.22), y2), RED, 5)
    else:
        kontur(A2, (x0, y2), WHITE, 5)
elif MODE != 'keine':
    blk = Image.new('L', (1, 1))
    if MODE == 'split':
        A2 = tl(os.environ.get('WOCHE', 'WOCHE 2'), qb(int(E('S2', 190))), 14); blk = Image.new('L', (A2.width + 80, A2.height + 80), 0); blk.paste(A2, (40, 40))
        ang = E('ANG', 14)
    else:
        A1 = tl('DER ZWEITE WELTKRIEG', qb(int(E('S1', 30))), 8); A2 = tl(os.environ.get('WOCHE', 'WOCHE 2'), qb(int(E('S2', 96))), 9)
        bw = max(A1.width, A2.width) + 80; bh = A1.height + A2.height + 18 + 80
        blk = Image.new('L', (bw, bh), 0); blk.paste(A1, ((bw - A1.width)//2, 40)); blk.paste(A2, ((bw - A2.width)//2, 40 + A1.height + 18))
        ang = E('ANG', 22) if MODE == 'mitte' else 0.0
    blk = blk.rotate(ang, resample=Image.BICUBIC, expand=True)
    tm = Image.new('L', (W, H), 0); tm.paste(blk, (int(W*E('MCX', 0.5) - blk.width/2), int(H*E('MCY', 0.5) - blk.height/2)))
    t = np.asarray(tm).astype(np.float32)/255
    base = np.asarray(c.convert('RGB')).astype(np.float32)/255
    halo = cv2.GaussianBlur(t, (0, 0), 20); base = base*(1 - E('HALO', 0.55)*np.clip(halo*1.6, 0, 1))[..., None]
    if MODE == 'split' or os.environ.get('TEILFARBE') == '1':
        ms = np.clip(0.5 + ((x/W - (TX + (BX - TX)*y/H))*0.95 if os.environ.get('GERADE') == '1' else d)/0.05, 0, 1)                                # schärferer Wechsel: jede Hälfte gehört zu ihrem Foto
        col = (1 - ms)[..., None]*np.array([0.90, 0.95, 1.0]) + ms[..., None]*np.array([0.86, 0.08, 0.24])
        glow = cv2.GaussianBlur(t, (0, 0), 10); base = base + (glow*ms*0.35)[..., None]*np.array([0.9, 0.2, 0.1])
    else:
        col = (1 - m)[..., None]*np.array([0.88, 0.93, 1.0]) + m[..., None]*np.array([1.0, 0.92, 0.80])
    wisp = np.clip((fbm(H, W, 33, 5, 120) - 0.45)*2.0, 0, 1)*seam
    ta = (t*(1 - 0.45*wisp))[..., None]
    out = base*(1 - ta) + col*ta
    c = Image.fromarray((np.clip(out, 0, 1)*255).astype(np.uint8)).convert('RGBA')
c.convert('RGB').save(OUT, quality=93)
