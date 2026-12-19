# Kinoreife Thumbnails aus dem Globus des Videos (Woche 1 und 2): Erde mit Tag-Nacht-Grenze, Polen rot leuchtend,
# Brände als Lichtpunkte, gekrümmte Pfeile auf der Kugel, Farbkorrektur, Quarterback.
# python3 make_thumbs_cine.py WK GEO QB.otf OUT_DIR WOCHE [VARIANTEN...]   (WOCHE 1 oder 2; Varianten 1..5)
import sys, os, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFilter, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'kod')); sys.path.insert(0, HERE)
from globe import Globe
from borders1939 import borders
from serie import serie
WK, GEO, QB, OUT, WEEK = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5])
ONLY = set(sys.argv[6:])
W, H = 1280, 720
RW, RH = 2560, 1440
WHITE, RED, IVORY = (246, 244, 238), (220, 20, 60), (236, 232, 222)
B = borders(GEO)
RNG = np.random.default_rng(11)

# ---------------- Geometrie
def slerp(a, b, n=60):
    def v(p): lo, la = map(math.radians, p); return np.array([math.cos(la)*math.cos(lo), math.cos(la)*math.sin(lo), math.sin(la)])
    A, C = v(a), v(b); om = math.acos(np.clip(A @ C, -1, 1))
    out = []
    for t in np.linspace(0, 1, n):
        p = A if om < 1e-6 else (math.sin((1-t)*om)*A + math.sin(t*om)*C)/math.sin(om)
        out.append((math.degrees(math.atan2(p[1], p[0])), math.degrees(math.asin(np.clip(p[2], -1, 1)))))
    return out
def path(pts, n=40):
    out = []
    for a, b in zip(pts[:-1], pts[1:]): out += slerp(a, b, n)[:-1]
    return out + [pts[-1]]
class Scene:
    def __init__(self, g, cam, sun, crop=None):
        self.g, self.cam, self.sun = g, cam, sun
        self.img = g.render(**cam, sun=sun)
        self.crop = crop                      # (y0) für hohe Bilder (Horizontblick)
    def P(self, lon, lat):
        p = self.g.project(lon, lat, self.cam['lon0'], self.cam['lat0'], self.cam['D'], fov=self.cam.get('fov', 28))
        if p is None: return None
        return (p[0], p[1] - (self.crop or 0))
    def poly_mask(self, geom, s=1.0):
        h, w = self.img.shape[:2]
        if self.crop is not None: h = RH
        m = np.zeros((h, w), np.uint8)
        for q in getattr(geom, 'geoms', [geom]):
            ring = q.exterior.segmentize(0.15).coords
            pts = [self.P(*c) for c in ring]
            pts = [p for p in pts if p is not None]
            if len(pts) > 2: cv2.fillPoly(m, [np.int32(np.round(pts))], 255, cv2.LINE_AA)
        return m.astype(np.float32)/255
    def outline(self, geom, th=3):
        h, w = (RH if self.crop is not None else self.img.shape[0]), self.img.shape[1]
        m = np.zeros((h, w), np.uint8)
        for q in getattr(geom, 'geoms', [geom]):
            pts = [self.P(*c) for c in q.exterior.segmentize(0.15).coords]
            pts = [p for p in pts if p is not None]
            if len(pts) > 2: cv2.polylines(m, [np.int32(np.round(pts))], True, 255, th, cv2.LINE_AA)
        return m.astype(np.float32)/255

def view(sc):
    return sc.img if sc.crop is None else sc.img[sc.crop:sc.crop+RH]
def tint(img, m, col, a):
    lum = img.mean(axis=2, keepdims=True)
    t = np.clip(lum*np.array(col)*2.2 + np.array(col)*0.08, 0, 1)
    return img*(1 - a*m[..., None]) + t*a*m[..., None]
def glow_add(img, m, col, sigma, k):
    return img + cv2.GaussianBlur(m, (0, 0), sigma)[..., None]*np.array(col)*k
def fires(img, sc, pts, big=1.0):
    h, w = img.shape[:2]; core = np.zeros((h, w), np.float32); halo = np.zeros((h, w), np.float32)
    for lon, lat, s in pts:
        p = sc.P(lon, lat)
        if p is None: continue
        for _ in range(int(6*s) + 2):
            x = p[0] + RNG.normal(0, 7*s*big); y = p[1] + RNG.normal(0, 5*s*big)
            cv2.circle(core, (int(x), int(y)), max(1, int(RNG.uniform(1.5, 3.5)*big)), RNG.uniform(0.6, 1.0), -1, cv2.LINE_AA)
        cv2.circle(halo, (int(p[0]), int(p[1])), int(16*s*big), s, -1, cv2.LINE_AA)
    img = img + cv2.GaussianBlur(halo, (0, 0), 22*big)[..., None]*np.array([1.0, 0.30, 0.16])*0.9
    img = img + cv2.GaussianBlur(core, (0, 0), 2.2*big)[..., None]*np.array([1.0, 0.78, 0.60])*1.3
    img = img + cv2.GaussianBlur(core, (0, 0), 9*big)[..., None]*np.array([1.0, 0.36, 0.20])*0.8
    return img
def arrow(img, sc, pts, col, w0=6, w1=16, head=34, stop=None, glow=1.0):
    """gekrümmter Pfeil entlang Großkreisen; stop: Querbalken statt Spitze (Angriff angehalten)"""
    h, w = img.shape[:2]; m = np.zeros((h, w), np.float32)
    P = [sc.P(*p) for p in path(pts)]; P = [p for p in P if p is not None]
    n = len(P)
    if n < 3: return img
    end = n - 1
    for i in range(end - 1):
        t = i/(end - 1); th = int(round(w0 + (w1 - w0)*t))
        cv2.line(m, tuple(np.int32(P[i])), tuple(np.int32(P[i+1])), 1.0, th, cv2.LINE_AA)
    a, b = np.array(P[-4]), np.array(P[-1]); d = b - a; d = d/(np.linalg.norm(d) + 1e-6); nrm = np.array([-d[1], d[0]])
    if stop:
        q = b + d*4
        cv2.line(m, tuple(np.int32(q + nrm*head*0.9)), tuple(np.int32(q - nrm*head*0.9)), 1.0, int(w1*0.9), cv2.LINE_AA)
    else:
        tip = b + d*head*0.9
        cv2.fillPoly(m, [np.int32([tip, b + nrm*head*0.75 - d*head*0.2, b - nrm*head*0.75 - d*head*0.2])], 1.0, cv2.LINE_AA)
    img = img*(1 - 0.35*cv2.GaussianBlur(m, (0, 0), 10)[..., None])                 # Schatten
    img = img*(1 - m[..., None]) + m[..., None]*np.array(col)
    return img + cv2.GaussianBlur(m, (0, 0), 14)[..., None]*np.array(col)*0.55*glow

def grade(img, vig=0.75, warm=0.0):
    img = np.clip(img, 0, None)
    img = img/(1 + img*0.35)*1.25                                                   # weiche Lichter
    lum = img.mean(axis=2, keepdims=True)
    img = img*(np.array([0.92, 0.98, 1.08])*(1 - lum) + np.array([1.05 + warm, 1.0, 0.94 - warm])*lum)   # kühle Schatten
    img = np.clip((img - 0.5)*1.08 + 0.5, 0, 1)
    h, w = img.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    v = 1 - vig*np.clip(np.sqrt(((x - w/2)/w)**2*1.2 + ((y - h*0.52)/h)**2*1.6) - 0.18, 0, 1)**1.3
    img = img*v[..., None]
    bl = cv2.GaussianBlur(np.clip(img - 0.7, 0, 1), (0, 0), 30); img = img + bl*0.5       # Bloom
    img = cv2.resize(img, (W, H), interpolation=cv2.INTER_AREA)
    img = img + np.random.default_rng(3).normal(0, 0.014, (H, W))[..., None]
    return Image.fromarray((np.clip(img, 0, 1)*255).astype(np.uint8)).convert('RGBA')

# ---------------- Schrift
def qb(n): return ImageFont.truetype(QB, n)
def tl(s, font, track=0):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    wid = int(sum(d.textlength(c, font=font) for c in s) + track*(len(s) - 1))
    a, de = font.getmetrics(); T = Image.new('L', (wid + 40, a + de + 40), 0); dd = ImageDraw.Draw(T); xx = 20
    for c in s: dd.text((xx, 20), c, font=font, fill=255); xx += dd.textlength(c, font=font) + track
    return T.crop(T.getbbox())
def put(c, T, xy, col, shadow=220, blur=10):
    x0, y0 = int(xy[0]), int(xy[1])
    if shadow:
        mm = Image.new('L', c.size, 0); mm.paste(T, (x0 + 3, y0 + 5))
        sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); sh.putalpha(mm.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: v*shadow//255)); c.alpha_composite(sh)
    t = Image.new('RGBA', c.size, col + (0,)); mm = Image.new('L', c.size, 0); mm.paste(T, (x0, y0)); t.putalpha(mm); c.alpha_composite(t)
def text(c, s, size, xy, col=WHITE, track=5, anchor='l'):
    T = tl(s, qb(size), track); x, y = xy
    if anchor == 'c': x = (W - T.width)/2
    if anchor == 'r': x = x - T.width
    put(c, T, (x, y), col); return T
def block(c, lines, x, y, anchor='l'):
    """lines: (Text, Größe, Farbe, Abstand danach)"""
    for s, size, col, gap in lines:
        T = text(c, s, size, (x, y), col, anchor=anchor); y += T.height + gap
    return y

# ---------------- Inhalte je Woche
WAW = (21.01, 52.23)
if WEEK == 1:
    DATE = '1. BIS 7. SEPTEMBER 1939'; WORD = 'ERSTE'
    FIRE = [(21.01, 52.23, 1.0), (18.55, 51.22, 0.8), (18.67, 54.41, 0.7), (19.94, 50.06, 0.6), (18.0, 53.12, 0.6), (19.12, 50.81, 0.5)]
    ARR = [('real', [(13.0, 51.6), (16.0, 51.5), (18.6, 51.4)]), ('real', [(20.4, 54.6), (20.6, 53.8), (20.8, 53.0)]),
           ('real', [(19.3, 48.6), (19.8, 49.6), (20.2, 50.3)]), ('real', [(13.2, 53.9), (15.8, 53.8), (17.9, 53.4)])]
    STOP = []
else:
    DATE = '8. BIS 14. SEPTEMBER 1939'; WORD = 'ZWEITE'
    FIRE = [(21.01, 52.23, 1.4), (20.98, 52.25, 1.0), (22.67, 50.68, 0.8), (19.7, 52.15, 0.7), (21.15, 51.40, 0.5), (24.03, 49.84, 0.6),
            (22.77, 49.78, 0.5), (23.65, 52.08, 0.5), (18.53, 54.52, 0.5)]
    ARR = [('real', [(15.0, 51.3), (18.0, 51.6), (20.6, 52.05)]), ('real', [(20.7, 54.6), (21.0, 53.5), (21.05, 52.5)]),
           ('real', [(19.6, 48.8), (21.0, 50.0), (21.2, 51.9)]), ('real', [(21.8, 54.3), (23.0, 53.3), (23.6, 52.3)])]
    STOP = [[(3.0, 48.2), (5.2, 48.7), (6.7, 49.1)]]          # Frankreich an der Saar: angehalten
if WEEK == 1:
    PHOTO, PHX, TITLE4 = os.environ.get('PHOTO1', ''), 0.55, 'DER ANGRIFF AUF POLEN'
    FIRE5 = [(18.55, 51.22, 1.4), (18.67, 54.41, 1.1), (21.01, 52.23, 0.9), (19.94, 50.06, 0.7), (19.12, 50.81, 0.6)]
    BIG5 = ('1. SEPTEMBER 1939', 'DER ZWEITE WELTKRIEG BEGINNT')
else:
    PHOTO, PHX, TITLE4 = os.path.join(HERE, 'quellen', 'Woche2_H_Bryan_0934_farbig_Boran.jpg'), 0.5, 'WO BLEIBT DIE HILFE?'
    FIRE5 = [(21.01, 52.23, 2.2), (20.95, 52.27, 1.4), (21.05, 52.20, 1.2), (22.67, 50.68, 0.9), (19.7, 52.15, 0.9), (24.03, 49.84, 0.7)]
    BIG5 = ('WARSCHAU HÄLT STAND', '8. BIS 14. SEPTEMBER 1939')
COL = {'real': (0.98, 0.96, 0.92), 'pl': (0.86, 0.12, 0.22)}
SUN = (-62, 6)                                                    # Dämmerung über Polen, Osten schon Nacht

def base(sc, pl=0.62, de=0.0, su=0.0, outl=True):
    img = view(sc).copy()
    m = sc.poly_mask(B['PL']); m = m if sc.crop is None else m[:RH]
    img = tint(img, cv2.GaussianBlur(m, (0, 0), 1.2), (0.95, 0.16, 0.2), pl)
    if su:
        ms = sc.poly_mask(B['SU']); img = tint(img, cv2.GaussianBlur(ms, (0, 0), 1.2), (0.45, 0.05, 0.08), su)
    if de:
        md = sc.poly_mask(B['DE']); img = img*(1 - de*0.5*md[..., None]) + img.mean(axis=2, keepdims=True)*de*0.5*md[..., None]
    if outl:
        o = sc.outline(B['PL'], 3); img = img*(1 - 0.8*o[..., None]) + o[..., None]*np.array([1.0, 0.55, 0.55])
        img = glow_add(img, o, (1.0, 0.15, 0.2), 10, 1.1)
    return img

def V1(g):   # Erde im All, Abenddämmerung über Europa, Polen glüht
    sc = Scene(g, dict(lon0=4.0, lat0=49.0, D=2.6), SUN)
    img = base(sc, pl=0.7); img = fires(img, sc, FIRE, 0.7)
    c = grade(img, vig=0.55)
    x = 70; y = 150
    y = block(c, [('DER ZWEITE WELTKRIEG', 34, IVORY, 18), (f'DIE {WORD}', 104, WHITE, 14), ('WOCHE', 104, WHITE, 26), (DATE, 32, IVORY, 0)], x, y)
    put_red_bar(c, x, 150 - 26); return c
def put_red_bar(c, x, y, w=120, h=8):
    ImageDraw.Draw(c).rectangle([x, y, x + w, y + h], fill=RED + (255,))

def V2(g):   # Karte auf der Kugel: Krümmung sichtbar, wenige große Pfeile
    sc = Scene(g, dict(lon0=14.0, lat0=49.5, D=1.85), (-40, 12))
    img = base(sc, pl=0.6, de=0.55, su=0.0)
    for kind, pts in ARR: img = arrow(img, sc, pts, COL[kind], w0=8, w1=22, head=48)
    for pts in STOP: img = arrow(img, sc, pts, (0.40, 0.58, 1.0), w0=8, w1=22, head=48, stop=True)
    img = fires(img, sc, FIRE, 1.1)
    if WEEK == 2:
        p = sc.P(*WAW); r = np.zeros(img.shape[:2], np.float32); cv2.circle(r, (int(p[0]), int(p[1])), 46, 1.0, 5, cv2.LINE_AA)
        img = img*(1 - r[..., None]) + r[..., None]*np.array([1.0, 0.95, 0.9]); img = glow_add(img, r, (1, 0.3, 0.3), 12, 1.0)
    c = grade(img, vig=0.7)
    t = 'ES BEGANN IN POLEN' if WEEK == 1 else 'POLEN KÄMPFT ALLEIN'
    text(c, t, 84, (0, 30), anchor='c')
    if WEEK == 2: lab(c, sc, (5.2, 48.7), 'FRANKREICH WARTET', -150, 30)
    serie(c, WEEK, qb, tl, put); return c
def lab(c, sc, ll, s, dx, dy, size=26, col=WHITE):
    p = sc.P(*ll); x = p[0]*W/RW + dx; y = p[1]*H/RH + dy; text(c, s, size, (x, y), col, track=3)

def V3(g):   # Blick vom Orbit: Horizont oben, Polen am Rand der Nacht
    global G2
    if 'G2' not in globals(): G2 = Globe(WK, W=RW, H=4000, ss=1.0)
    sc = Scene(G2, dict(lon0=20.0, lat0=21.0, D=2.71, fov=50), (-28, 14), crop=0)
    img = base(sc, pl=0.65, de=0.0, su=0.35 if WEEK == 2 else 0.0)
    img = fires(img, sc, FIRE, 1.0)
    h, w = img.shape[:2]; y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    fl = np.exp(-(((x - 520)/260)**2 + ((y - 470)/150)**2)) + 0.25*np.exp(-(((x - 520)/900)**2 + ((y - 470)/260)**2))
    img = img + fl[..., None]*np.array([1.0, 0.9, 0.8])*0.9                                # Sonne hinter dem Horizont
    img[1000:] *= np.linspace(1, 0.45, h - 1000)[:, None, None]
    c = grade(img, vig=0.5, warm=0.03)
    y = block(c, [('DER ZWEITE WELTKRIEG', 34, IVORY, 14), (f'WOCHE {WEEK}', 130, WHITE, 0)], 0, 470, anchor='c')
    text(c, DATE, 30, (0, y + 14), IVORY, anchor='c'); return c

def V4(g):   # Foto aus dem Video links, Globus rechts
    sc = Scene(g, dict(lon0=6.0, lat0=50.0, D=2.2), (-55, 8))
    img = base(sc, pl=0.7); img = fires(img, sc, FIRE, 0.8)
    c = grade(img, vig=0.5)
    ph = Image.open(PHOTO).convert('RGB'); s_ = H/ph.height; ph = ph.resize((int(ph.width*s_), H), Image.LANCZOS)
    cx = int(ph.width*PHX); ph = ph.crop((max(0, cx - 380), 0, max(0, cx - 380) + 760, H))
    a = np.clip((1 - np.linspace(0, 1, 760))/0.45, 0, 1)**1.5; m = Image.fromarray((np.tile(a, (H, 1))*255).astype(np.uint8))
    c.paste(ph, (0, 0), m)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([0, 0, W, 170], fill=(0, 0, 0, 120))
    c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(60)))
    text(c, TITLE4, 76, (0, 30), anchor='c')
    serie(c, WEEK, qb, tl, put); return c

def V5(g):   # Nacht über Polen, nur die Brände leuchten
    sc = Scene(g, dict(lon0=WAW[0] + 0.5, lat0=WAW[1] - 1.0, D=1.62), (-150, 4))
    day = g.render(**sc.cam, sun=(20, 30)); lum = day.mean(axis=2, keepdims=True)
    img = view(sc)*0.5 + lum*np.array([0.30, 0.42, 0.7])*0.85
    m = sc.poly_mask(B['PL']); o = sc.outline(B['PL'], 3)
    img = img*(1 - 0.15*m[..., None]) + o[..., None]*np.array([0.9, 0.25, 0.3])*0.8; img = glow_add(img, o, (1, 0.1, 0.15), 8, 0.6)
    img = fires(img, sc, FIRE5, 2.8)
    c = grade(img, vig=0.75, warm=0.04)
    y = block(c, [(BIG5[0], 96, WHITE, 16), (BIG5[1], 34, IVORY, 0)], 0, 40, anchor='c')
    serie(c, WEEK, qb, tl, put); return c

VARS = {'1': ('Erde', V1), '2': ('Karte', V2), '3': ('Orbit', V3), '4': ('Foto', V4), '5': ('Nacht', V5)}
g = Globe(WK, W=RW, H=RH, ss=1.0)
for k, (name, fn) in VARS.items():
    if ONLY and k not in ONLY: continue
    fn(g).convert('RGB').save(f'{OUT}/Woche{WEEK}_cine{k}_{name}_1280.jpg', quality=93); print(k, name, flush=True)
