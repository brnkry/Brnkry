# Woche 2: Thumbnail-Ideen A bis E (nach TimeGhost, fern, Johnny Harris, Real Time History, Mark Felton)
# python3 make_thumbs_ae.py WK GEO QB.otf FRAMES FLAGS OUT [BUCHSTABEN]
import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
HERE = os.path.dirname(os.path.abspath(__file__)); CH = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'kod')); sys.path.insert(0, HERE)
from borders1939 import borders
from serie import serie
WK, GEO, QB, FR, FLAGS, OUT = sys.argv[1:7]; ONLY = set(sys.argv[7:])
W, H = 1280, 720
WHITE, RED, IVORY, BLACK = (250, 248, 242), (220, 20, 60), (236, 232, 222), (14, 14, 16)
SERIF_B = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
SERIF_R = '/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf'
GIRL = os.path.join(HERE, 'quellen', 'Woche2_H_Bryan_0934_farbig_Boran.jpg')
rng = np.random.default_rng(5)

def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track*(len(s) - 1))
    a, de = font.getmetrics(); T = Image.new('L', (wid + 60, a + de + 60), 0); dd = ImageDraw.Draw(T); xx = 30
    for c in s: dd.text((xx, 30), c, font=font, fill=255); xx += dd.textlength(c, font=font) + track
    return T.crop(T.getbbox())
def put(c, T, xy, col, shadow=230, blur=10, off=(4, 6)):
    x0, y0 = int(xy[0]), int(xy[1])
    if shadow:
        mm = Image.new('L', c.size, 0); mm.paste(T, (x0 + off[0], y0 + off[1]))
        sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v*shadow//255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, col + (0,)); mm = Image.new('L', c.size, 0); mm.paste(T, (x0, y0)); t.putalpha(mm); c.alpha_composite(t)
def toRGBA(a): return Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).convert('RGBA')
def arr(im): return np.asarray(im.convert('RGB')).astype(np.float32)/255
def cover(im, w, h, cx=0.5, cy=0.5):
    s = max(w/im.width, h/im.height); im = im.resize((int(im.width*s + 1), int(im.height*s + 1)), Image.LANCZOS)
    x = int((im.width - w)*cx); y = int((im.height - h)*cy); return im.crop((x, y, x + w, y + h))
def noise(h, w, s, seed):
    r = np.random.default_rng(seed).random((h//s + 2, w//s + 2)).astype(np.float32)
    return cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)
def fbm(h, w, seed, o=5, base=128):
    out = 0; a = 1; tot = 0
    for i in range(o): out = out + a*noise(h, w, max(2, base >> i), seed + i); tot += a; a *= 0.5
    return out/tot
def vignette(a, k=0.7):
    h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - k*np.clip(np.sqrt(((x - w/2)/w)**2*1.3 + ((y - h/2)/h)**2*1.8) - 0.15, 0, 1)**1.4
    return a*v[..., None]
def grain(c, k=0.018):
    a = arr(c); a = a + np.random.default_rng(3).normal(0, k, a.shape[:2])[..., None]; return toRGBA(a)
def cut(name, h):
    p = os.path.join(HERE, name) if os.path.exists(os.path.join(HERE, name)) else os.path.join(CH, 'serie', 'thumbs_personen', name)
    im = Image.open(p).convert('RGBA'); im = im.crop(im.split()[3].getbbox()); s = h/im.height
    return im.resize((int(im.width*s), h), Image.LANCZOS)
def paste_cut(c, im, xy, rim=None, glow=10, rimk=255):
    x, y = int(xy[0]), int(xy[1]); a = im.split()[3]
    if rim:
        m = Image.new('L', c.size, 0); m.paste(a.filter(ImageFilter.MaxFilter(11)), (x, y))
        for bl, k in ((glow*3, rimk), (glow, rimk)):
            r = Image.new('RGBA', c.size, rim + (0,)); r.putalpha(m.filter(ImageFilter.GaussianBlur(bl)).point(lambda v: min(255, v*k//255))); c.alpha_composite(r)
    sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); m = Image.new('L', c.size, 0); m.paste(a, (x + 12, y + 8))
    sh.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: v*170//255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, (0, 0, 0, 0)); t.paste(im, (x, y), im); c.alpha_composite(t)
def frame(n): return Image.open(os.path.join(FR, n)).convert('RGB')
def paper(h, w, seed, base):
    n = fbm(h, w, seed, 6, 256); f = fbm(h, w, seed + 20, 3, 24)
    a = np.array(base)[None, None]*(0.82 + 0.25*n[..., None]) - 0.05*(f[..., None] > 0.62)
    st = np.clip((fbm(h, w, seed + 40, 3, 300) - 0.58)*4, 0, 1); return a*(1 - 0.15*st[..., None])
def flag(name, w, h, wave=0.0, holes=0, seed=1):
    f = Image.open(os.path.join(FLAGS, name)).convert('RGB').resize((w, h), Image.LANCZOS); a = arr(f)
    if wave:
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); s = np.sin(xx/w*2*math.pi*1.3 + 0.6)
        a = cv2.remap(a, xx, (yy + s*h*wave).astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        a = a*(0.82 + 0.18*(np.cos(xx/w*2*math.pi*1.3 + 0.6))[..., None])
    a = a*(0.85 + 0.2*fbm(h, w, seed, 4, 80)[..., None])
    al = np.ones((h, w), np.float32)
    r = np.random.default_rng(seed)
    for _ in range(holes):
        cx, cy, rad = r.uniform(0.15, 0.85)*w, r.uniform(0.15, 0.85)*h, r.uniform(7, 13)
        yy, xx = np.mgrid[0:h, 0:w]; d = np.sqrt((xx - cx)**2 + (yy - cy)**2)
        al[d < rad] = 0; a[(d >= rad) & (d < rad*2.0)] *= 0.35
    im = toRGBA(a); im.putalpha(Image.fromarray((al*255).astype(np.uint8))); return im

# ---------------------------------------------------------------- A: TimeGhost-Serienkarte
def A():
    a = paper(H, W, 2, (0.88, 0.86, 0.82))
    red = paper(H, W, 9, (0.66, 0.08, 0.10))
    yy, xx = np.mgrid[0:H, 0:W]; m = (xx > 560 - (yy - H)*0.35).astype(np.float32); m = cv2.GaussianBlur(m, (0, 0), 1.5)
    a = a*(1 - m[..., None]) + red*m[..., None]
    c = toRGBA(vignette(a, 0.45))
    for name, xy, rot, sd in (('Flag_of_the_United_Kingdom.png', (40, 170), 8, 3), ('Flag_of_France.png', (210, 360), -6, 4)):
        f = flag(name, 420, 260, wave=0.035, holes=5, seed=sd).rotate(rot, expand=True, resample=Image.BICUBIC)
        sh = Image.new('RGBA', f.size, (0, 0, 0, 0)); sh.putalpha(f.split()[3].filter(ImageFilter.GaussianBlur(10)).point(lambda v: v*150//255))
        c.alpha_composite(sh, (xy[0] + 10, xy[1] + 12)); c.alpha_composite(f, xy)
    ch = cut('Teil1_Chamberlain_freigestellt.png', 690); paste_cut(c, ch, (520, H - ch.height + 30))
    # Datum oben links
    T = tl('8. SEPTEMBER 1939', qb(54), 4); p = 14
    ImageDraw.Draw(c).rectangle([0, 34, 40 + T.width + 2*p, 34 + T.height + 2*p], fill=BLACK + (255,)); put(c, T, (40 + p, 34 + p), WHITE, shadow=0)
    # rechte Frage
    for i, s in enumerate(('WO BLEIBT', 'DIE HILFE?')):
        T = tl(s, qb(74), 4); put(c, T, (W - 30 - T.width, 300 + i*92), WHITE, shadow=255)
    serie(c, 2, qb, tl, put); return c

# ---------------------------------------------------------------- B: fern, ein Gesicht vor Collage
def collage():
    a = np.zeros((H, W, 3), np.float32) + 0.1; c = toRGBA(a)
    tiles = [('s267.png', (-40, -30), -4, 520), ('s323.png', (440, -50), 3, 520), ('s99.png', (880, 10), -5, 480), ('s120.png', (-60, 330), 5, 540),
             ('s339.png', (420, 360), -3, 520), ('s83.png', (860, 360), 4, 520)]
    for n, xy, rot, w in tiles:
        p = FR if os.path.exists(os.path.join(FR, n)) else FR2
        im = Image.open(os.path.join(p, n)).convert('L').resize((w, int(w*440/720))); im = ImageOps.autocontrast(im, 2).convert('RGBA')
        im = im.rotate(rot, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0, 0)); c.alpha_composite(im, xy)
    # Zeitungsfetzen
    P = toRGBA(paper(330, 300, 13, (0.80, 0.78, 0.72))); d = ImageDraw.Draw(P)
    d.text((150, 40), 'EXTRABLATT', font=ImageFont.truetype(SERIF_B, 34), fill=(30, 26, 22), anchor='mm')
    d.text((150, 100), 'WARSCHAU', font=ImageFont.truetype(SERIF_B, 46), fill=(30, 26, 22), anchor='mm')
    for i in range(9): d.line([(20, 150 + i*18), (280 - rng.integers(0, 50), 150 + i*18)], fill=(70, 64, 58), width=6)
    P = ImageOps.grayscale(P).convert('RGBA').rotate(-8, expand=True, fillcolor=(0, 0, 0, 0)); c.alpha_composite(P, (60, 120))
    a = arr(c); a = a.mean(2, keepdims=True)*np.array([1, 1, 1])*0.55; return a
FR2 = None
def B():
    a = collage(); a = vignette(a, 0.5); c = toRGBA(a)
    hi = cut('hitler_cut.png', 600); paste_cut(c, hi, ((W - hi.width)/2 + 40, H - hi.height + 20), rim=(235, 20, 40), glow=14)
    T = tl('WARUM FIEL WARSCHAU NICHT?', qb(60), 3); p = 16; x = (W - T.width)/2 - p; y = 26
    bx = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(bx).polygon([(x - 10, y + 6), (x + T.width + 2*p + 10, y), (x + T.width + 2*p + 4, y + T.height + 2*p + 4), (x - 4, y + T.height + 2*p + 10)], fill=(214, 18, 40, 255))
    c.alpha_composite(bx); put(c, T, (x + p, y + p + 2), WHITE, shadow=0)
    serie(c, 2, qb, tl, put); return c

# ---------------------------------------------------------------- C: Johnny Harris, zwei Tafeln
def C():
    from globe import Globe
    g = Globe(WK, W=1200, H=1400, ss=1.0); cam = dict(lon0=21.5, lat0=51.0, D=1.32, fov=28)
    img = g.render(**cam, sun=(-160, 10)); day = g.render(**cam, sun=(20, 40))
    img = img*0.4 + day.mean(2, keepdims=True)*np.array([0.30, 0.38, 0.52])*1.25
    B_ = borders(GEO); m = np.zeros(img.shape[:2], np.uint8)
    for q in getattr(B_['PL'], 'geoms', [B_['PL']]):
        pts = [g.project(*cc, cam['lon0'], cam['lat0'], cam['D'], fov=28) for cc in q.exterior.segmentize(0.1).coords]
        pts = [p for p in pts if p]; cv2.polylines(m, [np.int32(pts)], True, 255, 6, cv2.LINE_AA)
    m = m.astype(np.float32)/255
    img = img*(1 - m[..., None]) + m[..., None]*np.array([1, 0.3, 0.35]) + cv2.GaussianBlur(m, (0, 0), 18)[..., None]*np.array([1, 0.1, 0.15])*1.6
    right = toRGBA(img).resize((600, 700), Image.LANCZOS)
    left = cover(Image.open(GIRL).convert('RGB'), 600, 700, 0.12, 1.0).convert('RGBA')
    c = toRGBA(np.zeros((H, W, 3)) + np.array([0.08, 0.08, 0.09]))
    def panel(im, x):
        mk = Image.new('L', im.size, 0); ImageDraw.Draw(mk).rounded_rectangle([0, 0, im.width - 1, im.height - 1], 22, fill=255)
        t = Image.new('RGBA', im.size, (0, 0, 0, 0)); t.paste(im, (0, 0), mk); c.alpha_composite(t, (x, 10))
    panel(left, 26); panel(right, W - 626)
    T = tl('POLEN', qb(104), 6); x = W - 326 - T.width/2 - 18; y = 430
    ImageDraw.Draw(c).rectangle([x, y, x + T.width + 36, y + T.height + 36], fill=BLACK + (255,)); put(c, T, (x + 18, y + 18), WHITE, shadow=0)
    T2 = tl('ALLEIN', qb(104), 6); x2 = W - 326 - T2.width/2 - 18; y2 = y + T.height + 44
    ImageDraw.Draw(c).rectangle([x2, y2, x2 + T2.width + 36, y2 + T2.height + 36], fill=RED + (255,)); put(c, T2, (x2 + 18, y2 + 18), WHITE, shadow=0)
    serie(c, 2, qb, tl, put, x=50, bottom=36); return c

# ---------------------------------------------------------------- D: Real Time History, Schlachtname
def skew(T, k=0.22):
    w, h = T.size; return T.transform((int(w + k*h) + 4, h), Image.AFFINE, (1, k, -k*h, 0, 1, 0), Image.BICUBIC)
def D():
    p = os.path.join(FR2, 's120.png'); im = cover(Image.open(p).convert('RGB'), W, H, 0.5, 0.75)
    a = arr(im).mean(2, keepdims=True); a = np.clip((a - 0.5)*1.25 + 0.5, 0, 1)
    a = a*np.array([0.98, 0.90, 0.78])                                         # warmes Duoton
    top = np.clip(1 - np.linspace(0, 1, H)/0.55, 0, 1)[:, None, None]
    a = a*(1 - 0.75*top) + np.array([0.95, 0.93, 0.89])*0.75*top
    c = toRGBA(vignette(a, 0.35))
    T = skew(tl('DIE SCHLACHT', qb(118), 2)); put(c, T, (40, 26), BLACK, shadow=0)
    T2 = skew(tl('AN DER BZURA', qb(150), 2)); put(c, T2, (30, 40 + T.height), (200, 16, 40), shadow=0)
    serie(c, 2, qb, tl, put); return c

# ---------------------------------------------------------------- E: Mark Felton, Bild ohne Text
def E():
    p = os.path.join(FR2, 's83.png'); im = cover(Image.open(p).convert('RGB'), W, H, 0.5, 0.5)
    a = arr(im).mean(2, keepdims=True); a = np.clip((a - 0.5)*1.3 + 0.5, 0, 1)*np.array([0.92, 0.95, 1.0])
    c = toRGBA(vignette(a, 0.5)); serie(c, 2, qb, tl, put); return c

FR2 = os.environ.get('FR2', FR)
V = {'A': A, 'B': B, 'C': C, 'D': D, 'E': E}
for k, fn in V.items():
    if ONLY and k not in ONLY: continue
    grain(fn()).convert('RGB').save(f'{OUT}/Woche2_{k}_1280.jpg', quality=93); print(k, flush=True)
