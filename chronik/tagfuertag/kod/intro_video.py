# Intro "Der Zweite Weltkrieg, Tag für Tag": Bildrenderer (Teil i von n)
# python3 intro_video.py WK CV ARCH INTRO OUT part nparts [frames...]
import sys, os, json, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(__file__))
WK, CV, ARCH, INTRO, OUT = sys.argv[1:6]
PART, NP = int(sys.argv[6]), int(sys.argv[7])
ONLY = [float(x) for x in sys.argv[8:]]
W, H, FPS = 1920, 1080, 25
FONT = f'{WK}/fonts/Quarterback.otf'
WHITE = (240, 238, 232)
cuts = json.load(open(f'{INTRO}/cuts.json'))
OFF = 9.5
def T(v): return OFF + v + sum(p for c, p in cuts if c < v)
DUR = OFF + 129.95 + 5.0
NF = int(DUR*FPS)
def ss(x, a, b):
    t = np.clip((x-a)/(b-a), 0, 1) if b != a else float(x >= a); return t*t*(3-2*t)
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
def ease2(t): t = min(max(t, 0), 1); return 1-(1-t)**3 if t > 0.5 else 4*t*t*t if False else (t*t*t*4 if t < 0.5 else 1-((-2*t+2)**3)/2)
def win(t, a, b, fi=0.35, fo=0.5):
    return float(ss(t, a, a+fi)*(1-ss(t, b-fo, b)))
# ---------------------------------------------------------------- Projektion
def make_proj(cam, Wc, Hc, fov=28):
    f = (Hc/2)/math.tan(math.radians(fov/2))
    L, P = math.radians(cam['lon0']), math.radians(cam['lat0'])
    E = np.array([-math.sin(L), math.cos(L), 0]); F = np.array([math.cos(P)*math.cos(L), math.cos(P)*math.sin(L), math.sin(P)])
    N = np.cross(F, E); D = cam['D']
    def pr(lon, lat):
        la, lo = math.radians(lat), math.radians(lon)
        w = np.array([math.cos(la)*math.cos(lo), math.cos(la)*math.sin(lo), math.sin(la)])
        x, y, z = w@E, w@N, w@F; dz = D - z
        return (Wc/2 + x/dz*f, Hc/2 - y/dz*f)
    return pr
class Canvas:
    def __init__(s, name):
        m = json.load(open(f'{CV}/{name}.json'))
        s.name, s.W, s.H, s.cam = name, m['W'], m['H'], m['cam']
        s.codes = m['codes']
        im = cv2.cvtColor(cv2.imread(f'{CV}/{name}.png'), cv2.COLOR_BGR2RGB)
        s.mip = [im]
        for _ in range(3): s.mip.append(cv2.pyrDown(s.mip[-1]))
        s.ids = cv2.imread(f'{CV}/{name}_ids.png', cv2.IMREAD_UNCHANGED)
        s.sph = {k: cv2.imread(f'{CV}/{name}_sph{k}.png', cv2.IMREAD_UNCHANGED) for k in ('DE', 'SU')}
        s.pr = make_proj(s.cam, s.W, s.H)
    def ppk(s, lon, lat):
        a = s.pr(lon, lat); b = s.pr(lon, lat+0.1)
        return math.hypot(b[0]-a[0], b[1]-a[1])/11.12
    def xf(s, lon, lat, skm):
        """Affine Leinwand->Bild für Kamera (lon,lat,km/px)"""
        p0 = s.pr(lon, lat); A = 1/(skm*s.ppk(lon, lat))
        return A, p0
    def cover(s, A, p0):
        hw, hh = W/2/A, H/2/A
        m = min(p0[0]-hw, s.W-(p0[0]+hw), p0[1]-hh, s.H-(p0[1]+hh))
        return m/(2*hw)
CANV = [Canvas(n) for n in ['C1', 'C2', 'C3', 'C4', 'C5', 'C6']]
CODES = CANV[0].codes
CID = {c: i+1 for i, c in enumerate(CODES)}
C1 = CANV[0]
def warp(img, A, p0, interp=cv2.INTER_LINEAR, border=0):
    M = np.float32([[A, 0, W/2-A*p0[0]], [0, A, H/2-A*p0[1]]])
    return cv2.warpAffine(img, M, (W, H), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=border)
def view_map(lon, lat, skm):
    """Kartenbild aus den Leinwänden mit weichen Übergängen"""
    act = []
    for c in CANV:
        A, p0 = c.xf(lon, lat, skm)
        cv_ = c.cover(A, p0)
        if cv_ <= 0 and c is not C1: continue
        a = 1.0 if c is C1 else float(ss(cv_, 0.0, 0.08))
        # sehr starke Vergrößerung einer groben Leinwand braucht feinere
        act.append((c, A, p0, a))
    # von fein (großes ppk) nach grob
    act.sort(key=lambda x: -x[0].ppk(lon, lat))
    layers = []; rem = 1.0
    for c, A, p0, a in act:
        w = rem*a
        if w > 0.002: layers.append((c, A, p0, w))
        rem -= w
        if rem <= 0.002: break
    img = np.zeros((H, W, 3), np.float32); ws = 0
    for c, A, p0, w in layers:
        lv = 0; AA = A
        while AA < 0.55 and lv < 3: AA *= 2; lv += 1
        src = c.mip[lv]
        img += warp(src, AA, (p0[0]/2**lv, p0[1]/2**lv)).astype(np.float32)*w
    img /= 255
    dom = max(layers, key=lambda x: x[3])
    c, A, p0, w = dom
    ids = warp(c.ids, A, p0, cv2.INTER_NEAREST)
    sph = {k: warp(v, A, p0).astype(np.float32)/255 for k, v in c.sph.items()}
    def scr(glon, glat):
        x = y = 0
        for c, A, p0, w in layers:
            q = c.pr(glon, glat); x += (W/2 + (q[0]-p0[0])*A)*w; y += (H/2 + (q[1]-p0[1])*A)*w
        return (x, y)
    return img, ids, sph, scr
# ---------------------------------------------------------------- Globus (vorgerendert)
GLOBE_T0, GLOBE_T1 = 9.0, 20.2
def globe_cam(t):
    u = ease((t-GLOBE_T0)/(GLOBE_T1-1.3-GLOBE_T0))
    u2 = 1-(1-u)**2.2
    return dict(lon0=-38 + (17+38)*u2, lat0=22 + (51-22)*ease(u*1.1), D=7.5*(2.25/7.5)**u)
def globe_frame(fi):
    p = f'{OUT}/globe/{fi:05d}.jpg'
    return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)/255
# ---------------------------------------------------------------- Kamera (Karte)
# Kameraschlüssel: (t, lon, lat, km/px)
def S_of(canvas, k=1.0):
    """km/px, bei dem die Leinwand das Bild füllt (k: Zoomfaktor)"""
    c = [x for x in CANV if x.name == canvas][0]
    return 1/(c.ppk(c.cam['lon0'], c.cam['lat0'])*W/c.W)/k
S1 = S_of('C1'); S2 = S_of('C2')
KEYS = [
 (GLOBE_T1, 17.0, 51.0, S1), (GLOBE_T1+2.0, 20.5, 53.6, S1*0.70),
 (T(10.3), 22.0, 54.5, S1*0.62), (T(14.6), 21.5, 53.0, S2*0.95),
 (T(19.0), 20.0, 52.2, S2*0.92),
 (T(24.3), 20.0, 52.2, S2*0.92), (T(25.6), 10.0, 51.0, S1*0.50), (T(28.2), 10.5, 50.5, S1*0.50), (T(29.9), 12.0, 48.3, S1*0.50),
 (T(33.9), 12.3, 48.3, S1*0.48), (T(35.2), 19.5, 51.8, S2*0.95),
 (T(37.6), 19.4, 51.5, S2*0.90), (T(40.3), 18.9, 50.0, S2*0.35), (T(41.6), 18.75, 49.72, S2*0.15), (T(48.9), 18.75, 49.7, S2*0.13),
 (T(49.4), 18.9, 50.5, S2*0.5), (T(50.6), 19.6, 52.0, S2*0.95), (T(52.2), 11.0, 51.0, S1*0.50), (T(55.0), 11.5, 50.8, S1*0.50), (T(56.4), 19.6, 52.0, S2*0.95),
 (T(63.2), 19.6, 52.1, S2*0.92),
 (T(69.0), 19.6, 52.1, S2*0.86), (T(73.0), 18.9, 50.6, S2*0.40), (T(74.0), 18.8, 50.25, S2*0.22), (T(85.7), 18.75, 50.25, S2*0.19),
 (T(86.4), 18.75, 51.5, S2*0.45), (T(87.6), 18.75, 53.6, S2*0.30), (T(90.6), 18.78, 54.1, S2*0.15), (T(92.3), 18.6, 52.6, S2*0.50),
 (T(94.9), 18.6, 52.6, S2*0.50),
 (T(95.6), 18.70, 54.35, S2*0.16), (T(97.6), 18.72, 54.33, S2*0.10), (T(100.6), 18.70, 54.35, S2*0.085), (T(104.9), 18.72, 54.33, S2*0.09),
 (T(105.9), 19.3, 52.4, S2*0.98), (T(108.6), 19.0, 52.2, S2*1.12),
]
def cam_at(t):
    if t <= KEYS[0][0]: return KEYS[0][1:]
    for a, b in zip(KEYS, KEYS[1:]):
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            ls = math.log(a[3]) + (math.log(b[3])-math.log(a[3]))*u
            # Bogen: beim Weitflug zwischendurch etwas herauszoomen
            dist = math.hypot((b[1]-a[1])*math.cos(math.radians(a[2])), b[2]-a[2])*111/math.exp(ls)
            bump = math.log(1 + max(0, dist-700)/1800)*math.sin(math.pi*u)*0.9
            return (a[1]+(b[1]-a[1])*u, a[2]+(b[2]-a[2])*u, math.exp(ls+bump))
    k = KEYS[-1]; return k[1:]
# ---------------------------------------------------------------- Beschriftungen
_fc = {}
def font(sz):
    sz = int(sz)
    if sz not in _fc: _fc[sz] = ImageFont.truetype(FONT, sz)
    return _fc[sz]
def text_sprite(text, size, track=0.3, bend=0.0, color=WHITE, shadow=True, glowcol=(200, 222, 255)):
    """RGBA-Sprites (normal, Glühen) als float32 vormultipliziert, Mitte = Anker"""
    k = 2; f = font(size*k)
    ws = [f.getlength(ch) for ch in text]; tr = size*k*track
    tot = sum(ws) + tr*(len(text)-1)
    pad = int(size*k*1.2)
    Wd, Hd = int(tot + 2*pad), int(size*k*2.4 + abs(bend)*tot*0.6 + 2*pad*0.4)
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    sh = Image.new('L', (Wd, Hd), 0)
    x = pad; cy = Hd/2
    for ch, w in zip(text, ws):
        u = (x + w/2 - pad)/max(tot, 1)
        off = -4*bend*tot*u*(1-u) + bend*tot*0.66
        slope = math.atan(-4*bend*(1-2*u))
        lay = Image.new('RGBA', (int(size*k*2), int(size*k*2)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay); c = (lay.width/2, lay.height/2)
        ld.text(c, ch, font=f, fill=color+(255,), anchor='mm')
        lay = lay.rotate(-math.degrees(slope), resample=Image.BICUBIC)
        pos = (int(x + w/2 - lay.width/2), int(cy + off - lay.height/2))
        im.alpha_composite(lay, pos)
        x += w + tr
    a = np.array(im).astype(np.float32)/255
    al = a[..., 3]
    shadow_a = cv2.GaussianBlur(np.roll(np.roll(al, int(3*k), 0), int(2*k), 1), (0, 0), 2.2*k)*0.55 if shadow else al*0
    glow_a = np.clip(cv2.GaussianBlur(al, (0, 0), 5*k)*1.0 + cv2.GaussianBlur(al, (0, 0), 1.8*k)*0.35, 0, 1)*0.75
    base = np.zeros_like(a)
    base[..., :3] = a[..., :3]*al[..., None]
    base[..., 3] = al + shadow_a*(1-al)
    glow = np.zeros_like(a)
    gc = np.array(glowcol, np.float32)/255
    glow[..., :3] = gc*glow_a[..., None]*0.9
    glow[..., 3] = glow_a*0.9
    return base, glow, size*k
def blit(dst, spr, cx, cy, scale=1.0, angle=0.0, alpha=1.0, add=False):
    if alpha <= 0.003: return
    h, w = spr.shape[:2]
    M = cv2.getRotationMatrix2D((w/2, h/2), angle, scale)
    cs, sn = abs(M[0, 0]), abs(M[0, 1])
    bw, bh = int(h*sn + w*cs) + 2, int(h*cs + w*sn) + 2
    M[0, 2] += bw/2 - w/2; M[1, 2] += bh/2 - h/2
    x0, y0 = int(round(cx - bw/2)), int(round(cy - bh/2))
    if x0 > W or y0 > H or x0+bw < 0 or y0+bh < 0: return
    interp = cv2.INTER_AREA if scale < 0.7 and angle == 0 else cv2.INTER_LINEAR
    if scale < 0.6:  # erst verkleinern, dann drehen (Aliasing vermeiden)
        sm = cv2.resize(spr, (max(1, int(w*scale)), max(1, int(h*scale))), interpolation=cv2.INTER_AREA)
        return blit(dst, sm, cx, cy, 1.0, angle, alpha, add)
    o = cv2.warpAffine(spr, M, (bw, bh), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0+bw), min(H, y0+bh)
    o = o[ya-y0:yb-y0, xa-x0:xb-x0]*alpha
    d = dst[ya:yb, xa:xb]
    if add: d += o[..., :3]
    else: d *= (1-o[..., 3:4]); d += o[..., :3]
# Länder: Anker, Grundgröße (px bei S2), Laufweite, Bogen, Zusatzdrehung
LAB = {
 'DE': ('DEUTSCHES REICH', 10.6, 51.1, 40, .32, .03, 0), 'PL': ('POLEN', 23.3, 51.55, 58, .4, .03, 0),
 'SU': ('SOWJETUNION', 32.0, 54.3, 44, .4, .03, 0), 'DZ': ('FREIE STADT DANZIG', 18.98, 54.2, 9, .25, 0, 0),
 'SK': ('SLOWAKEI', 19.6, 48.75, 19, .3, .02, 0), 'HU': ('UNGARN', 19.4, 47.0, 22, .35, .02, 0),
 'LT': ('LITAUEN', 23.8, 55.45, 19, .3, 0, 0), 'LV': ('LETTLAND', 25.2, 56.85, 19, .3, 0, 0), 'EE': ('ESTLAND', 25.9, 58.75, 18, .3, 0, 0),
 'FI': ('FINNLAND', 26.6, 63.2, 30, .35, 0, 0), 'SE': ('SCHWEDEN', 15.6, 62.6, 30, .35, 0, 62), 'NO': ('NORWEGEN', 9.3, 61.6, 26, .35, 0, 55),
 'DK': ('DÄNEMARK', 9.15, 56.05, 13, .25, 0, 0), 'NL': ('NIEDERLANDE', 5.7, 52.45, 11, .2, 0, 0), 'BE': ('BELGIEN', 4.6, 50.65, 11, .2, 0, 0),
 'LU': ('LUXEMBURG', 6.1, 49.75, 6, .15, 0, 0), 'FR': ('FRANKREICH', 2.6, 46.9, 40, .35, .02, 0), 'CH': ('SCHWEIZ', 8.1, 46.8, 11, .2, 0, 0),
 'IT': ('ITALIEN', 15.4, 41.0, 30, .35, 0, -47), 'ES': ('SPANIEN', -3.6, 40.0, 38, .4, .02, 0), 'PT': ('PORTUGAL', -8.1, 39.9, 13, .2, 0, 78),
 'GB': ('GROSSBRITANNIEN', -1.6, 52.9, 17, .2, 0, 70), 'IE': ('IRLAND', -8.0, 53.2, 15, .25, 0, 0),
 'RO': ('RUMÄNIEN', 25.0, 45.9, 30, .35, .02, 0), 'YU': ('JUGOSLAWIEN', 19.6, 44.2, 24, .3, .02, 0), 'BG': ('BULGARIEN', 25.3, 42.75, 20, .3, 0, 0),
 'GR': ('GRIECHENLAND', 22.0, 39.7, 17, .25, 0, 0), 'AL': ('ALBANIEN', 20.05, 41.05, 8, .15, 0, 72), 'TR': ('TÜRKEI', 33.5, 39.3, 34, .4, .02, 0),
}
REG = [('OSTPREUSSEN', 21.7, 54.08, 19, .3, 0, 0, 170), ('PROTEKTORAT', 15.6, 49.75, 12, .25, 0, 0, 160),
       ('OSTSEE', 18.6, 56.3, 26, .5, 0, 0, 120), ('NORDSEE', 3.8, 56.2, 26, .5, 0, 0, 120), ('SCHWARZES MEER', 34.0, 43.4, 24, .4, 0, 0, 120),
       ('MITTELMEER', 17.5, 35.6, 26, .5, 0, 0, 120), ('ATLANTIK', -13.0, 47.0, 26, .5, 0, 0, 120),
       ('DANZIGER BUCHT', 19.05, 54.62, 7, .3, 0, 0, 120), ('BESSARABIEN', 28.6, 47.0, 11, .25, 0, 0, 150)]
SPR = {}
for k, (txt, lon, lat, sz, tr, bend, rot) in LAB.items():
    SPR[k] = (text_sprite(txt, sz*1.25, tr*0.65, bend), lon, lat, sz, rot, 255)
for txt, lon, lat, sz, tr, bend, rot, al in REG:
    SPR[txt] = (text_sprite(txt, sz*1.25, tr*0.65, bend, color=(214, 220, 228)), lon, lat, sz, rot, al)
CITY = {'MOSKAU': (37.62, 55.75), 'BERLIN': (13.40, 52.52), 'WARSCHAU': (21.01, 52.23), 'LONDON': (-0.13, 51.51), 'PARIS': (2.35, 48.86),
        'ROM': (12.50, 41.90), 'DANZIG': (18.65, 54.35), 'KRAKAU': (19.94, 50.06), 'KÖNIGSBERG': (20.51, 54.71), 'BRESLAU': (17.03, 51.11),
        'POSEN': (16.93, 52.41), 'GLEIWITZ': (18.67, 50.30), 'DIRSCHAU': (18.78, 54.09), 'WIELUŃ': (18.57, 51.22), 'MOSTY': (18.76, 49.53),
        'WESTERPLATTE': (18.665, 54.405), 'KATTOWITZ': (19.02, 50.26)}
CAPS = {'MOSKAU', 'BERLIN', 'WARSCHAU', 'LONDON', 'PARIS', 'ROM'}
def city_sprite(name, cap):
    k = 2; sz = 22 if cap else 19
    f = font(sz*k)
    tw = f.getlength(name); r = (7 if cap else 5)*k
    Wd = int(tw + 3*r + 40*k)*2; Hd = int(sz*k*4)
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    cx, cy = Wd/2, Hd/2
    d.rectangle([cx-r-2*k, cy-r-2*k, cx+r+2*k, cy+r+2*k], fill=(20, 20, 22, 235))
    d.rectangle([cx-r, cy-r, cx+r, cy+r], fill=WHITE+(255,))
    if cap: d.rectangle([cx-3*k, cy-3*k, cx+3*k, cy+3*k], fill=(20, 20, 22, 255))
    tx = cx + r + 10*k
    nm = name.replace('Ń', 'N')
    d.text((tx+2*k, cy+3*k), nm, font=f, fill=(0, 0, 0, 150), anchor='lm')
    d.text((tx, cy), nm, font=f, fill=WHITE+(255,), anchor='lm')
    if 'Ń' in name:
        i = name.index('Ń'); ax = tx + f.getlength(nm[:i]) + f.getlength('N')/2
        d.text((ax+2*k, cy - sz*k*0.62), '´', font=f, fill=WHITE+(255,), anchor='mm')
    a = np.array(im).astype(np.float32)/255
    base = a.copy(); base[..., :3] *= a[..., 3:4]
    ga = np.clip(cv2.GaussianBlur(a[..., 3], (0, 0), 6*k)*1.5, 0, 1)
    glow = np.zeros_like(a); glow[..., :3] = np.array([0.8, 0.88, 1.0])*ga[..., None]*0.9; glow[..., 3] = ga*0.9
    return base, glow, k
CSPR = {n: city_sprite(n, n in CAPS) for n in CITY}
# Labelvarianten links vom Punkt
CLEFT = {'DANZIG', 'GLEIWITZ', 'WIELUŃ', 'LONDON', 'DIRSCHAU'}
def city_sprite_left(name, cap):
    b, g, k = CSPR[name]
    return b[:, ::-1].copy(), g[:, ::-1].copy(), k
for n in CLEFT:
    # links: Text neu setzen (nicht spiegeln)
    k = 2; cap = n in CAPS; sz = 22 if cap else 19; f = font(sz*k); tw = f.getlength(n); r = (7 if cap else 5)*k
    Wd = int(tw + 3*r + 40*k)*2; Hd = int(sz*k*4)
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im); cx, cy = Wd/2, Hd/2
    d.rectangle([cx-r-2*k, cy-r-2*k, cx+r+2*k, cy+r+2*k], fill=(20, 20, 22, 235)); d.rectangle([cx-r, cy-r, cx+r, cy+r], fill=WHITE+(255,))
    if cap: d.rectangle([cx-3*k, cy-3*k, cx+3*k, cy+3*k], fill=(20, 20, 22, 255))
    tx = cx - r - 10*k
    nm = n.replace('Ń', 'N')
    d.text((tx+2*k, cy+3*k), nm, font=f, fill=(0, 0, 0, 150), anchor='rm'); d.text((tx, cy), nm, font=f, fill=WHITE+(255,), anchor='rm')
    if 'Ń' in n:
        ax = tx - f.getlength(nm[nm.index('N')+1:]) - f.getlength('N')/2 if False else tx - f.getlength(nm) + f.getlength(nm[:n.index('Ń')]) + f.getlength('N')/2
        d.text((ax+2*k, cy - sz*k*0.62), '´', font=f, fill=WHITE+(255,), anchor='mm')
    a = np.array(im).astype(np.float32)/255; base = a.copy(); base[..., :3] *= a[..., 3:4]
    ga = np.clip(cv2.GaussianBlur(a[..., 3], (0, 0), 6*k)*1.5, 0, 1)
    glow = np.zeros_like(a); glow[..., :3] = np.array([0.8, 0.88, 1.0])*ga[..., None]*0.9; glow[..., 3] = ga*0.9
    CSPR[n] = (base, glow, k)
# ---------------------------------------------------------------- Ereignisse
# Glühen (Name -> Liste (an, aus))
GLOW = {
 'MOSKAU': [(T(4.2), T(9.6))], 'DE': [(T(6.0), T(9.6)), (T(15.0), T(19.0))], 'SU': [(T(7.1), T(9.6)), (T(15.0), T(19.0))],
 'PL': [(T(18.0), T(24.2)), (T(27.7), T(29.4)), (T(49.6), T(58.6)), (T(105.0), T(108.6))],
 'GB': [(T(26.5), T(29.4))], 'LONDON': [(T(26.5), T(29.4)), (T(53.6), T(55.2))], 'PARIS': [(T(54.4), T(55.6))],
 'IT': [(T(29.6), T(34.2))], 'ROM': [(T(30.0), T(34.2))], 'MOSTY': [(T(44.3), T(48.9))],
 'GLEIWITZ': [(T(77.1), T(86.0))], 'DIRSCHAU': [(T(90.9), T(92.3))], 'WIELUŃ': [(T(94.1), T(95.2))],
 'WESTERPLATTE': [(T(99.9), T(105.8))], 'DANZIG': [(T(95.6), T(97.5))], 'BERLIN': [(T(64.0), T(68.3))],
 'FI': [(T(12.9), T(14.8))], 'EE': [(T(12.9), T(14.8))], 'LV': [(T(12.9), T(14.8))], 'LT': [(T(12.9), T(14.8))],
}
def glow_at(name, t):
    g = 0
    for a, b in GLOW.get(name, []):
        g = max(g, float(ss(t, a-0.1, a+0.35)*(1-ss(t, b, b+0.9))))
    return g
# Fokus: (an, aus, Länder, Abdunklung)
FOCUS = [(T(6.0), T(9.6), ['DE', 'SU'], 0.45), (T(12.9), T(14.7), ['PL', 'FI', 'EE', 'LV', 'LT', 'DE', 'SU'], 0.35),
         (T(15.0), T(24.2), ['PL'], 0.40),
         (T(26.5), T(29.4), ['GB', 'PL'], 0.5), (T(29.6), T(34.2), ['IT'], 0.5), (T(49.6), T(63.0), ['PL'], 0.40),
         (T(73.1), T(85.9), ['DE'], 0.2), (T(105.0), T(108.6), ['PL'], 0.3)]
def focus_at(t):
    fw = {}; dim = 0
    for a, b, cs, d in FOCUS:
        e = float(ss(t, a-0.1, a+0.5)*(1-ss(t, b-0.2, b+0.8)))
        if e <= 0: continue
        dim = max(dim, d*e)
        for c in cs: fw[c] = max(fw.get(c, 0), e)
    return fw, dim
# Städte sichtbar (Name -> (an, aus))
CVIS = {
 'MOSKAU': [(T(3.9), T(15.0))], 'BERLIN': [(T(5.6), T(10.0)), (T(63.6), T(69.0)), (T(105.2), 999)],
 'WARSCHAU': [(T(14.8), T(41.0)), (T(49.4), T(73.0)), (T(105.2), 999)],
 'LONDON': [(T(25.5), T(30.2)), (T(52.6), T(55.6))], 'PARIS': [(T(52.9), T(55.6))], 'ROM': [(T(29.6), T(34.8))],
 'DANZIG': [(T(14.8), T(41.0)), (T(49.4), T(73.0)), (T(86.5), T(100.3)), (T(105.2), 999)],
 'KRAKAU': [(T(14.8), T(39.5)), (T(55.4), T(72.0)), (T(105.2), 999)], 'KÖNIGSBERG': [(T(14.8), T(41.0)), (T(55.4), T(72.0)), (T(105.2), 999)],
 'BRESLAU': [(T(14.8), T(39.5)), (T(55.4), T(72.0)), (T(105.2), 999)], 'POSEN': [(T(55.4), T(72.0))],
 'MOSTY': [(T(41.0), T(49.2))], 'GLEIWITZ': [(T(72.6), T(86.0))], 'KATTOWITZ': [(T(73.2), T(85.6))],
 'DIRSCHAU': [(T(87.4), T(92.4))], 'WIELUŃ': [(T(92.4), T(95.4)), (T(105.2), 999)], 'WESTERPLATTE': [(T(95.8), T(105.8))],
}
def cvis(n, t):
    return max([float(ss(t, a, a+0.5)*(1-ss(t, b-0.4, b))) for a, b in CVIS.get(n, [])] + [0])
# Explosionen (Zeit, lon, lat, Stärke)
BURST = [(T(44.4), 18.76, 49.53, 0.8), (T(45.6), 18.77, 49.525, 0.5), (T(77.2), 18.67, 50.30, 0.7),
         (T(90.0), 18.78, 54.09, 1.0), (T(90.6), 18.80, 54.10, 0.7), (T(92.9), 18.57, 51.22, 1.0), (T(93.4), 18.58, 51.21, 0.8),
         (T(93.9), 18.56, 51.23, 0.6), (T(99.3), 18.665, 54.405, 1.0), (T(99.9), 18.668, 54.403, 0.8), (T(100.6), 18.662, 54.407, 0.8),
         (T(101.8), 18.666, 54.404, 0.6), (T(103.4), 18.664, 54.406, 0.7)]
# Pfeile: (Punkte, Breite, an, voll, Rückzug an, Rückzug fertig, Stil)
PLAN = [
 [(15.7, 53.9), (17.0, 53.55), (18.1, 53.25)], [(20.8, 53.85), (20.75, 53.3), (20.6, 52.8)],
 [(16.9, 51.3), (17.9, 51.38), (19.1, 51.55)], [(18.6, 50.25), (19.3, 50.25), (19.9, 50.35)], [(20.0, 49.25), (20.7, 49.6), (21.3, 50.05)],
 [(19.6, 54.05), (19.15, 53.85), (18.75, 53.55)],
]
ARROWS = []
for i, p in enumerate(PLAN):
    ARROWS.append((p, 22 if i < 3 else 17, T(19.8)+i*0.25, T(19.8)+i*0.25+1.4, T(35.2)+i*0.15, T(36.7)+i*0.15, 'plan'))
for i, p in enumerate(PLAN):
    ARROWS.append((p, 22 if i < 3 else 17, T(105.4)+i*0.3, T(105.4)+i*0.3+2.0, 999, 999, 'real'))
# Polnische Kräfte (Mobilmachung): Positionen
PLPINS = [(17.6, 52.95), (17.1, 52.2), (19.6, 52.85), (18.2, 51.7), (19.0, 50.75), (20.7, 49.9), (21.0, 52.0), (22.4, 52.9), (21.6, 51.0),
          (18.6, 53.4), (20.4, 53.1), (17.4, 51.2)]
# ---------------------------------------------------------------- Flaggen-Pins
FLP = {k: Image.open(f'{WK}/flagpng/{v}.png').convert('RGB') for k, v in
       {'DE': 'Flag_of_Germany_(1935–1945)', 'PL': 'Flag_of_Poland', 'GB': 'Flag_of_the_United_Kingdom', 'IT': 'Flag_of_Italy_(1861–1946)',
        'SU': 'Flag_of_the_Soviet_Union_(1936–1955)', 'FR': 'Flag_of_France'}.items()}
def pin_sprite(k, w=34):
    w *= 2; h = int(w*0.62)
    fl = FLP[k].resize((w, h), Image.LANCZOS).convert('RGBA')
    im = Image.new('RGBA', (w+40, h+40), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([22, 26, 22+w, 26+h], fill=(0, 0, 0, 160))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    fr = Image.new('RGBA', (w+4, h+4), (18, 18, 20, 255)); fr.paste(fl, (2, 2)); im.alpha_composite(fr, (18, 18))
    a = np.array(im).astype(np.float32)/255; a[..., :3] *= a[..., 3:4]
    return a
PINS = {k: pin_sprite(k) for k in FLP}
PINS_BIG = {k: pin_sprite(k, 54) for k in FLP}
# ---------------------------------------------------------------- Karten/Infotafeln
def card(lines, width=560, pad=26, accent=(168, 58, 70)):
    """lines: (Text, Größe, Farbe)"""
    k = 2
    hs = [int(sz*1.32) for _, sz, _ in lines]
    Hc = int((sum(hs) + 2*pad + 6)*k); Wc = int(width*k)
    im = Image.new('RGBA', (Wc+40*k, Hc+40*k), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([24*k, 28*k, 20*k+Wc, 24*k+Hc], fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10*k)))
    d = ImageDraw.Draw(im); x0, y0 = 20*k, 20*k
    d.rectangle([x0, y0, x0+Wc, y0+Hc], fill=(16, 18, 22, 228), outline=(205, 208, 212, 255), width=2*k)
    d.rectangle([x0, y0, x0+7*k, y0+Hc], fill=accent+(255,))
    y = y0 + pad*k
    for (txt, sz, col), hh in zip(lines, hs):
        d.text((x0+(pad+8)*k, y), txt, font=font(sz*k), fill=col+(255,), anchor='la'); y += hh*k
    a = np.array(im.resize((im.width//2, im.height//2), Image.LANCZOS)).astype(np.float32)/255
    a[..., :3] *= a[..., 3:4]
    return a
GREY = (176, 184, 194)
def legend():
    k = 2; Wc, Hc = 470*k, 96*k
    im = Image.new('RGBA', (Wc+40*k, Hc+40*k), (0, 0, 0, 0))
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([24*k, 28*k, 20*k+Wc, 24*k+Hc], fill=(0, 0, 0, 170))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10*k)))
    d = ImageDraw.Draw(im); x0, y0 = 20*k, 20*k
    d.rectangle([x0, y0, x0+Wc, y0+Hc], fill=(16, 18, 22, 228), outline=(205, 208, 212, 255), width=2*k)
    for j, (txt, col, bg) in enumerate([('DEUTSCHE INTERESSENSPHÄRE', (204, 214, 229), (168, 58, 70)), ('SOWJETISCHE INTERESSENSPHÄRE', (76, 8, 8), (168, 58, 70))]):
        y = y0 + (20 + j*38)*k; sx = x0+22*k
        sw = Image.new('RGBA', (34*k, 24*k), bg+(255,)); sd = ImageDraw.Draw(sw)
        for q in range(-30*k, 60*k, 9*k): sd.line([(q, 24*k), (q+24*k, 0)], fill=col+(255,), width=3*k)
        im.paste(sw, (sx, y)); d.rectangle([sx, y, sx+34*k, y+24*k], outline=(205, 208, 212, 255), width=1*k)
        d.text((sx+50*k, y+12*k), txt, font=font(20*k), fill=WHITE+(255,), anchor='lm')
    a = np.array(im.resize((im.width//2, im.height//2), Image.LANCZOS)).astype(np.float32)/255
    a[..., :3] *= a[..., 3:4]
    return a
CARDS = [
 # (an, aus, x, y (Mitte), Karte)
 (T(10.2), T(14.9), 330, 300, card([('GEHEIMES ZUSATZPROTOKOLL', 30, WHITE), ('ZUM NICHTANGRIFFSPAKT', 22, GREY), ('MOSKAU, 23. AUGUST 1939', 22, GREY)], 520, accent=(112, 44, 40))),
 (T(12.9), T(24.0), 300, 930, legend()),
 (T(26.4), T(29.3), 360, 880, card([('BRITISCH-POLNISCHES', 26, WHITE), ('BEISTANDSABKOMMEN', 26, WHITE), ('LONDON, 25. AUGUST 1939', 21, GREY)], 500, accent=(62, 88, 128))),
 (T(41.3), T(48.8), 1560, 250, card([('NACHT ZUM 26. AUGUST', 24, WHITE), ('BAHNHOF MOSTY, JABLUNKAPASS', 20, GREY)], 470, accent=(92, 104, 116))),
 (T(49.7), T(62.9), 360, 880, card([('POLEN', 22, GREY), ('GENERALMOBILMACHUNG', 30, WHITE), ('ERSTER TAG: 31. AUGUST 1939', 21, GREY)], 500)),
 (T(64.4), T(72.6), 420, 330, card([('WEISUNG NR. 1', 34, WHITE), ('FÜR DIE KRIEGFÜHRUNG', 22, GREY), ('', 10, GREY), ('ANGRIFFSTAG   1.9.1939', 26, WHITE), ('ANGRIFFSZEIT   4.45 UHR', 26, WHITE), ('', 10, GREY), ('BERLIN, 31. AUGUST 1939', 19, GREY)], 520, accent=(92, 104, 116))),
 (T(73.4), T(78.0), 1540, 300, card([('SENDER GLEIWITZ', 30, WHITE), ('31. AUGUST 1939, ABENDS', 21, GREY), ('VON DER SS INSZENIERTER ÜBERFALL', 19, GREY)], 520, accent=(92, 104, 116))),
 (T(78.2), T(85.8), 1540, 300, card([('FRANCISZEK HONIOK', 30, WHITE), ('OBERSCHLESIER', 21, GREY), ('IN GLEIWITZ ERMORDET', 21, GREY)], 520)),
 (T(101.3), T(105.8), 1500, 300, card([('WESTERPLATTE', 30, WHITE), ('RUND 200 POLNISCHE SOLDATEN', 22, GREY)], 520)),
]
CARD_12 = (T(104.1), T(105.8), 1500, 400, card([('BEFEHL: 12 STUNDEN HALTEN', 24, WHITE)], 520))
CARDS.append(CARD_12)
# ---------------------------------------------------------------- Archivfilm
def load_clip(name):
    a = np.fromfile(f'{ARCH}/{name}.raw', np.uint8)
    return a.reshape(-1, 540, 720)
CLIPS = {n: load_clip(n) for n in ('bridge', 'planes', 'ship')}
ARCHV = [  # (an, aus, Clip, Bildunterschrift)
 (T(87.7), T(90.3), 'planes', 'DEUTSCHE STURZKAMPFFLUGZEUGE, SEPTEMBER 1939'),
 (T(90.35), T(92.6), 'bridge', 'WEICHSELBRÜCKE DIRSCHAU, VON POLNISCHEN PIONIEREN GESPRENGT'),
 (T(96.4), T(101.0), 'ship', 'LINIENSCHIFF SCHLESWIG-HOLSTEIN VOR DER WESTERPLATTE'),
]
SRC = 'UFA-TONWOCHE NR. 470, 7. SEPTEMBER 1939'
_capc = {}
def arch_card(name, t, t0, cap):
    clip = CLIPS[name]; i = min(int((t-t0)*FPS), len(clip)-1)
    fr = clip[i].astype(np.float32)/255
    # Filmlook: Kontrast, leichte Tönung, Flackern
    fr = np.clip((fr-0.5)*1.12+0.5 + 0.02*math.sin(t*37), 0, 1)
    rgb = np.stack([fr*0.98+0.01, fr*0.97+0.012, fr*0.94+0.02], -1)
    if cap not in _capc:
        k = 2; Wc, Hc = 720+24, 540+24+70
        im = Image.new('RGBA', (Wc*k+60, Hc*k+60), (0, 0, 0, 0))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([36, 44, 30+Wc*k, 38+Hc*k], fill=(0, 0, 0, 190))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
        d = ImageDraw.Draw(im)
        d.rectangle([30, 30, 30+Wc*k, 30+Hc*k], fill=(16, 18, 22, 245), outline=(205, 208, 212, 255), width=4)
        d.text((30+12*k, 30+(540+24+14)*k), cap, font=font(19*k), fill=WHITE+(255,), anchor='la')
        d.text((30+12*k, 30+(540+24+44)*k), SRC, font=font(14*k), fill=GREY+(255,), anchor='la')
        a = np.array(im.resize((im.width//2, im.height//2), Image.LANCZOS)).astype(np.float32)/255
        a[..., :3] *= a[..., 3:4]
        _capc[cap] = a
    a = _capc[cap].copy()
    a[15+12:15+12+540, 15+12:15+12+720, :3] = rgb; a[15+12:15+12+540, 15+12:15+12+720, 3] = 1
    return a
# ---------------------------------------------------------------- Zeichnen: Pfeile, Linien, Explosionen
def catmull(Q, n=24):
    C = []
    for i in range(len(Q)-1):
        p0 = Q[max(i-1, 0)]; p1, p2 = Q[i], Q[i+1]; p3 = Q[min(i+2, len(Q)-1)]
        for k in range(n):
            t = k/n; t2, t3 = t*t, t*t*t
            C.append(tuple(0.5*((2*p1[j])+(-p0[j]+p2[j])*t+(2*p0[j]-5*p1[j]+4*p2[j]-p3[j])*t2+(-p0[j]+3*p1[j]-3*p2[j]+p3[j])*t3) for j in range(2)))
    C.append(Q[-1]); return C
def arrow_poly(C, w, prog, S=2):
    acc = [0]
    for i in range(1, len(C)): acc.append(acc[-1]+math.hypot(C[i][0]-C[i-1][0], C[i][1]-C[i-1][1]))
    Ltot = acc[-1]*prog
    if Ltot < 4: return None
    # Kurve bis Ltot abschneiden
    D = [C[0]]
    for i in range(1, len(C)):
        if acc[i] <= Ltot: D.append(C[i])
        else:
            u = (Ltot-acc[i-1])/(acc[i]-acc[i-1]); D.append((C[i-1][0]+(C[i][0]-C[i-1][0])*u, C[i-1][1]+(C[i][1]-C[i-1][1])*u)); break
    acc = [0]
    for i in range(1, len(D)): acc.append(acc[-1]+math.hypot(D[i][0]-D[i-1][0], D[i][1]-D[i-1][1]))
    hl = min(34*S, acc[-1]*0.6); end = acc[-1]-hl
    left, right = [], []
    n = len(D)
    for i in range(n):
        if acc[i] > end: break
        j = min(i+1, n-1); i0 = max(i-1, 0)
        a = math.atan2(D[j][1]-D[i0][1], D[j][0]-D[i0][0])
        ww = (w*0.35 + w*0.65*(acc[i]/max(end, 1)))*S/2
        left.append((D[i][0]-math.sin(a)*ww, D[i][1]+math.cos(a)*ww)); right.append((D[i][0]+math.sin(a)*ww, D[i][1]-math.cos(a)*ww))
    if not left: return None
    k = len(left)-1; a = math.atan2(D[-1][1]-D[k][1], D[-1][0]-D[k][0]); B = w*1.25*S
    head = [(D[k][0]-math.sin(a)*B, D[k][1]+math.cos(a)*B), D[-1], (D[k][0]+math.sin(a)*B, D[k][1]-math.cos(a)*B)]
    return left + head + right[::-1]
def draw_vec(img, t, scr, zoomk):
    """Pfeile + Paktlinie in 2x-Überlagerung"""
    items = []
    for pts, w, a0, a1, r0, r1, st in ARROWS:
        if t < a0 or t > r1: continue
        prog = ease((t-a0)/(a1-a0)) * (1-ease((t-r0)/(r1-r0)) if t > r0 else 1)
        if prog <= 0.01: continue
        items.append((pts, w, prog, st))
    lp = None
    if T(15.3) <= t <= T(24.6):
        lp = ease((t-T(15.3))/2.6)*(1-ss(t, T(24.0), T(24.6)))
    if not items and lp is None: return img
    S = 2
    ov = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    shl = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0)); sd = ImageDraw.Draw(shl)
    ws = min(1.6, max(0.55, zoomk))
    for pts, w, prog, st in items:
        Q = [tuple(v*S for v in scr(*p)) for p in pts]
        poly = arrow_poly(catmull(Q), w*ws, prog, S)
        if not poly: continue
        sd.polygon([(x+4*S, y+6*S) for x, y in poly], fill=(0, 0, 0, 120))
        if st == 'plan':
            d.polygon(poly, fill=(240, 238, 232, 70), outline=(240, 238, 232, 235), width=2*S)
        else:
            d.polygon(poly, fill=WHITE+(245,), outline=(30, 30, 32, 255), width=2*S)
    if lp is not None and lp > 0:
        import importlib
        pts = LINE_GEO
        Q = [tuple(v*S for v in scr(*p)) for p in pts]
        acc = [0]
        for i in range(1, len(Q)): acc.append(acc[-1]+math.hypot(Q[i][0]-Q[i-1][0], Q[i][1]-Q[i-1][1]))
        Lm = acc[-1]*lp; R = [Q[0]]
        for i in range(1, len(Q)):
            if acc[i] <= Lm: R.append(Q[i])
            else:
                u = (Lm-acc[i-1])/(acc[i]-acc[i-1]); R.append((Q[i-1][0]+(Q[i][0]-Q[i-1][0])*u, Q[i-1][1]+(Q[i][1]-Q[i-1][1])*u)); break
        al = int(255*min(1, (1-ss(t, T(24.0), T(24.6)))))
        sd.line(R, fill=(0, 0, 0, 150), width=9*S, joint='curve')
        # gestrichelt
        dash, gap = 16*S, 9*S; pos = 0
        for i in range(1, len(R)):
            x0, y0 = R[i-1]; x1, y1 = R[i]; seg = math.hypot(x1-x0, y1-y0)
            s0 = 0
            while s0 < seg:
                ph = (pos + s0) % (dash+gap)
                if ph < dash:
                    e = min(seg, s0 + dash-ph)
                    d.line([(x0+(x1-x0)*s0/seg, y0+(y1-y0)*s0/seg), (x0+(x1-x0)*e/seg, y0+(y1-y0)*e/seg)], fill=(255, 255, 255, al), width=5*S)
                    s0 = e
                else: s0 += dash+gap-ph
            pos += seg
        if lp < 1 and R:
            x, y = R[-1]; d.ellipse([x-8*S, y-8*S, x+8*S, y+8*S], fill=(255, 255, 255, al))
    shl = shl.filter(ImageFilter.GaussianBlur(5*S))
    shl.alpha_composite(ov)
    a = np.array(shl.resize((W, H), Image.LANCZOS)).astype(np.float32)/255
    return img*(1-a[..., 3:4]) + a[..., :3]*a[..., 3:4]
# Paktlinie dichter: geo-Punkte
from shapely.geometry import LineString
_LG = [(21.9, 53.6), (21.88, 53.23), (21.57, 53.08), (21.4, 52.88), (21.08, 52.70), (21.06, 52.51), (20.70, 52.43), (21.03, 52.23),
       (21.2, 51.98), (21.85, 51.56), (21.97, 51.42), (21.85, 50.88), (21.85, 50.8), (22.05, 50.58), (22.14, 50.52), (22.42, 50.26),
       (22.68, 50.02), (22.77, 49.78), (22.2, 49.56), (22.33, 49.47), (22.65, 49.0)]
LINE_GEO = [LineString(_LG).interpolate(i/120, normalized=True).coords[0] for i in range(121)]
def burst(img, t, scr, zk):
    for t0, lon, lat, st in BURST:
        age = t - t0
        if age < 0 or age > 2.4: continue
        x, y = scr(lon, lat)
        if not (-200 < x < W+200 and -200 < y < H+200): continue
        R = int(260*st*max(0.5, min(zk, 1.6)))
        x0, y0, x1, y1 = int(max(0, x-R)), int(max(0, y-R)), int(min(W, x+R)), int(min(H, y+R))
        if x1 <= x0 or y1 <= y0: continue
        yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        r = np.sqrt((xx-x)**2 + (yy-y)**2)/R
        flash = math.exp(-age*3.2)*st
        core = np.exp(-(r/0.12)**2)*flash*1.4 + np.exp(-(r/0.35)**2)*flash*0.45
        rr = 0.15 + 0.85*(1-math.exp(-age*2.2))
        ring = np.exp(-((r-rr)/0.03)**2)*math.exp(-age*1.6)*0.55*st
        add = (core[..., None]*np.array([1.0, 0.93, 0.84]) + ring[..., None]*np.array([0.9, 0.93, 1.0]))
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] + add*(1-img[y0:y1, x0:x1]*0.5)
    return img
# ---------------------------------------------------------------- Datum
DATES = [  # (Start Übergang, Tag, Monat, Wochentag) ; erster ohne Vorgänger
 (9.15, 23, 'AUGUST', 'MITTWOCH'), (T(24.35)-0.15, 25, 'AUGUST', 'FREITAG'), (T(63.3)-0.2, 31, 'AUGUST', 'DONNERSTAG'),
 (T(86.08)-0.25, 1, 'SEPTEMBER', 'FREITAG')]
TRD = 2.4  # Dauer Übergang
def date_layer(img, t):
    """Datum oben rechts / zentraler Übergang; gibt Bild zurück"""
    if t < DATES[0][0]: return img
    img = img*(1-0.55*DSH*ss(t, DATES[0][0]+2.6, DATES[0][0]+3.6))
    idx = max(i for i, d in enumerate(DATES) if d[0] <= t)
    t0, day, mon, wd = DATES[idx]
    prev = DATES[idx-1] if idx > 0 else None
    u = (t - t0)/TRD
    first = idx == 0
    if first: TR = 3.6; u = (t-t0)/TR
    if u < 1:
        # Phasen: 0-0.25 ins Zentrum, 0.25-0.7 rollen, 0.7-1 zurück
        if first:
            cen = 1-ss(u, 0.72, 1.0); roll = 1.0; fade = ss(u, 0.0, 0.12)
        else:
            cen = ss(u, 0.0, 0.22)*(1-ss(u, 0.74, 1.0)); roll = ss(u, 0.25, 0.68); fade = 1
        bg = cen if not first else 0.0
    else:
        cen = 0; roll = 1; fade = 1; bg = 0
    if bg > 0:
        sm = cv2.resize(img, (W//8, H//8), interpolation=cv2.INTER_AREA)
        sm = cv2.GaussianBlur(sm, (0, 0), 2.2)
        bl = cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR)
        img = img*(1-bg) + bl*0.42*bg
    # Größe/Position interpolieren
    big, small = 150, 58
    sz = small + (big-small)*cen
    # Inhalt
    if prev is not None and roll < 1:
        d0, m0 = prev[1], prev[2]
        seq = [d0]
        x = d0
        while x != day:
            x = x+1 if not (mon != m0 and x == 31) else 1
            if mon != m0 and x == 31 and day == 1: pass
            seq.append(x)
            if len(seq) > 12: break
        pos = roll*(len(seq)-1)
    else:
        seq = [day]; pos = 0; m0 = mon
    k = 2
    f = font(sz*k)
    # Layout: rechtsbündig oben rechts bzw. zentriert
    rest = f' {mon} 1939'
    restw = f.getlength(rest)
    dw = max(f.getlength(f'{d}.') for d in seq)
    tw = dw + restw
    Hh = int(sz*k*1.6)
    canvas = Image.new('RGBA', (int(tw+40*k), Hh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(canvas)
    # Tag rollend
    i0 = int(math.floor(pos)); fr = pos - i0
    fr = ease(fr)
    ylin = Hh/2
    lh = sz*k*1.15
    for j, dd in [(i0, 0), (i0+1, 1)]:
        if j >= len(seq): continue
        yy = ylin + (dd - fr)*lh
        a = max(0, 1-abs(dd-fr)*1.15)
        if a <= 0: continue
        cd.text((20*k+dw, yy), f'{seq[j]}.', font=f, fill=WHITE+(int(255*a),), anchor='rm')
    # Monat (rollt mit, wenn er wechselt)
    if prev is not None and m0 != mon and roll < 1:
        mfr = ss(roll, 0.55, 1.0)
        cd.text((20*k+dw, ylin - mfr*lh), f' {m0} 1939', font=f, fill=WHITE+(int(255*(1-mfr)),), anchor='lm')
        cd.text((20*k+dw, ylin + (1-mfr)*lh), f' {mon} 1939', font=f, fill=WHITE+(int(255*mfr),), anchor='lm')
    else:
        mm = mon if (prev is None or roll >= 1 or m0 == mon) else m0
        cd.text((20*k+dw, ylin), f' {mm} 1939', font=f, fill=WHITE+(255,), anchor='lm')
    # vertikale Unschärfe bei Bewegung
    arr = np.array(canvas).astype(np.float32)/255
    if 0 < roll < 1 and prev is not None:
        sp = abs(math.sin(math.pi*fr))
        if sp > 0.1: arr = cv2.blur(arr, (1, max(1, int(sp*9*k))))
    arr = cv2.resize(arr, (arr.shape[1]//2, arr.shape[0]//2), interpolation=cv2.INTER_AREA)
    arr[..., :3] *= arr[..., 3:4]
    hh, ww = arr.shape[:2]
    # Ziel
    xr_small, y_small = W-56, 44 + small*0.8
    cxb, cyb = W/2 + ww/2 - 20, H/2
    xr = xr_small + (cxb - xr_small)*cen
    yc = y_small + (cyb - y_small)*cen
    x0 = int(xr - ww + 20); y0 = int(yc - hh/2)
    # Schatten
    sha = cv2.GaussianBlur(arr[..., 3], (0, 0), 3)*0.6*fade
    def comp(a_rgb, a_a, ox, oy):
        xa, ya = max(0, ox), max(0, oy); xb, yb = min(W, ox+ww), min(H, oy+hh)
        if xb <= xa or yb <= ya: return
        img[ya:yb, xa:xb] = img[ya:yb, xa:xb]*(1-a_a[ya-oy:yb-oy, xa-ox:xb-ox, None]) + a_rgb[ya-oy:yb-oy, xa-ox:xb-ox]
    comp(np.zeros((hh, ww, 3), np.float32), sha, x0+3, y0+4)
    comp(arr[..., :3]*fade, arr[..., 3]*fade, x0, y0)
    # Wochentag
    wdal = fade*(1-cen)**8
    wsprite_key = wd
    if wdal > 0.01:
        f2 = font(26*2)
        cv_ = Image.new('RGBA', (int(f2.getlength(wd)+20), 80), (0, 0, 0, 0)); ImageDraw.Draw(cv_).text((10, 40), wd, font=f2, fill=(200, 206, 212, 255), anchor='lm')
        a = np.array(cv_.resize((cv_.width//2, cv_.height//2), Image.LANCZOS)).astype(np.float32)/255; a[..., :3] *= a[..., 3:4]
        h2, w2 = a.shape[:2]; ox = int(W-58-w2+5); oy = int(112-h2/2+14)
        img[oy:oy+h2, ox:ox+w2] = img[oy:oy+h2, ox:ox+w2]*(1-a[..., 3:4]*wdal) + a[..., :3]*wdal
    return img
# ---------------------------------------------------------------- Zitat (Kaltstart)
QUOTE = ['„ICH WERDE PROPAGANDISTISCHEN ANLASS', 'ZUR AUSLÖSUNG DES KRIEGES GEBEN,', 'GLEICHGÜLTIG, OB GLAUBHAFT.',
         'DER SIEGER WIRD SPÄTER NICHT DANACH GEFRAGT,', 'OB ER DIE WAHRHEIT GESAGT HAT ODER NICHT.“']
QATTR = ['ADOLF HITLER VOR DEN OBERBEFEHLSHABERN DER WEHRMACHT', 'OBERSALZBERG, 22. AUGUST 1939']
_qbg = None
def quote_frame(t):
    global _qbg
    if _qbg is None:
        b = C1.mip[1].astype(np.float32)/255
        b = cv2.resize(b, (W, H), interpolation=cv2.INTER_AREA)
        b = cv2.GaussianBlur(b, (0, 0), 9)
        _qbg = b.mean(axis=2, keepdims=True)*np.array([0.9, 0.95, 1.05])*0.22
    s = 1.04 + 0.02*t/9
    M = cv2.getRotationMatrix2D((W/2, H/2), 0, s)
    img = cv2.warpAffine(_qbg, M, (W, H))
    nchar = sum(len(l) for l in QUOTE)
    shown = int(ss(t, 0.5, 5.6)*nchar) if t < 5.6 else nchar
    k = 2
    im = Image.new('RGBA', (W*k, H*k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = font(46*k); y = 300*k; cnt = 0
    for l in QUOTE:
        n = max(0, min(len(l), shown-cnt)); cnt += len(l)
        if n > 0:
            full = f.getlength(l); x = W*k/2 - full/2
            d.text((x+3*k, y+4*k), l[:n], font=f, fill=(0, 0, 0, 160), anchor='ls')
            d.text((x, y), l[:n], font=f, fill=WHITE+(255,), anchor='ls')
            if n < len(l) and int(t*8) % 2 == 0:
                cx = x + f.getlength(l[:n]) + 6*k; d.rectangle([cx, y-40*k, cx+4*k, y+4*k], fill=WHITE+(230,))
        y += 74*k
    al = int(255*ss(t, 6.0, 6.8))
    f2 = font(24*k); y += 40*k
    for l in QATTR:
        d.text((W*k/2, y), l, font=f2, fill=(186, 192, 200, al), anchor='ms'); y += 38*k
    a = np.array(im.resize((W, H), Image.LANCZOS)).astype(np.float32)/255
    img = img*(1-a[..., 3:4]) + a[..., :3]*a[..., 3:4]
    img *= (1-ss(t, 8.5, 9.25))*ss(t, 0, 0.6)
    return img
# ---------------------------------------------------------------- Endtitel
def end_title(img, t):
    t0 = T(108.6) + 0.6
    if t < t0: return img
    a = ss(t, t0, t0+1.2)
    img = img*(1-0.55*a)
    k = 2
    im = Image.new('RGBA', (W*k, H*k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((W*k/2, H*k/2-10*k), 'DER ZWEITE WELTKRIEG', font=font(84*k), fill=WHITE+(255,), anchor='ms')
    d.text((W*k/2, H*k/2+70*k), 'TAG FÜR TAG', font=font(44*k), fill=(196, 204, 214, 255), anchor='ms')
    ar = np.array(im.resize((W, H), Image.LANCZOS)).astype(np.float32)/255
    sh = cv2.GaussianBlur(ar[..., 3], (0, 0), 6)*0.7
    img = img*(1-sh[..., None]*a)
    img = img*(1-ar[..., 3:4]*a) + ar[..., :3]*ar[..., 3:4]*a
    return img*(1-ss(t, DUR-2.2, DUR-0.2))
# ---------------------------------------------------------------- Finish
rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 1, (H//2, W//2)).astype(np.float32) for _ in range(8)]
yy, xx = np.mgrid[0:H, 0:W]; RAD = np.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H/2)/(H/2))**2).astype(np.float32)
VIG = (1-0.42*np.clip(RAD-0.55, 0, 1))[..., None]
DSH = (np.clip(1 - np.sqrt(((xx-(W-250))/600.0)**2 + ((yy-60)/150.0)**2), 0, 1)**1.4)[..., None].astype(np.float32)
def finish(img, fi):
    g = cv2.resize(GRAIN[fi % 8], (W, H), interpolation=cv2.INTER_LINEAR)
    fl = 1 + 0.012*math.sin(fi*1.7) + 0.008*math.sin(fi*0.61)
    img = img*VIG*fl + g[..., None]*0.016
    return np.clip(img, 0, 1)
# ---------------------------------------------------------------- Bild t
def ref_scale(skm): return (S2/skm)**0.5
def render(fi):
    t = fi/FPS
    if t < 9.0:
        return finish(quote_frame(t), fi)
    gmix = 0.0
    if t < GLOBE_T1:
        gimg = globe_frame(fi)
        gmix = 1 - ss(t, GLOBE_T1-1.2, GLOBE_T1)
    if t >= GLOBE_T1-1.2:
        lon, lat, skm = cam_at(t)
        mimg, ids, sph, scr = view_map(lon, lat, skm)
    else:
        mimg = None
    if gmix >= 1:
        img = gimg; ids = None; sph = None
        cam = globe_cam(t)
        f = (H/2)/math.tan(math.radians(14)); kmpx = (cam['D']-1)*6371/f
        pr = make_proj(cam, W, H)
        def scr(lo, la): return pr(lo, la)
        skm = kmpx
        def visible(lo, la):
            L, P = math.radians(cam['lon0']), math.radians(cam['lat0'])
            c = math.sin(math.radians(la))*math.sin(P) + math.cos(math.radians(la))*math.cos(P)*math.cos(math.radians(lo)-L)
            return c > 1/cam['D'] + 0.05
    else:
        img = mimg if gmix <= 0 else mimg*(1-gmix) + gimg*gmix
        def visible(lo, la): return True
    zk = ref_scale(skm); zl = (S2/skm)**0.75
    # ---------- Fokus/Abdunklung/Sphären (nur Karte)
    if ids is not None:
        fw, dim = focus_at(t)
        lut = np.zeros(256, np.float32)
        for c, v in fw.items(): lut[CID[c]] = v
        if dim > 0 or fw:
            idh = ids[::2, ::2]
            F = lut[idh]
            Fb = cv2.resize(F, (W, H), interpolation=cv2.INTER_LINEAR)[..., None]
            grey = img.mean(axis=2, keepdims=True)
            dimmed = (img*0.55 + grey*0.45)*0.55
            img = img*(1-dim*(1-Fb)) + dimmed*dim*(1-Fb)
            img = img*(1 + 0.10*Fb)
            # Leuchtkante am Fokusland
            m = (F > 0.02).astype(np.uint8)
            if m.any():
                er = cv2.erode(m, np.ones((3, 3), np.uint8))
                edge = (m - er).astype(np.float32)*F
                gl = cv2.GaussianBlur(edge, (0, 0), 1.5)*1.6 + cv2.GaussianBlur(edge, (0, 0), 6)*1.2
                gl = cv2.resize(np.clip(gl, 0, 1), (W, H))[..., None]
                img = img + gl*np.array([0.75, 0.82, 0.95])*0.28*(1-gmix)
        # Interessensphären (schraffiert)
        sa = float(ss(t, T(12.9), T(13.9))*(1-ss(t, T(24.0), T(24.8))))
        if sa > 0:
            st = ((xx + yy) % 18 < 7).astype(np.float32)
            for k_, col in (('DE', (0.80, 0.84, 0.90)), ('SU', (0.30, 0.03, 0.03))):
                a = sph[k_]*sa
                img = img*(1-a[..., None]*0.22)
                img = img*(1-(a*st)[..., None]*0.85) + np.array(col)*(a*st)[..., None]*0.85
    # ---------- Globus: Fokus ist schon im vorgerenderten Bild
    # ---------- Archiv-Abdunklung
    arch_a = max([win(t, a, b, 0.4, 0.5) for a, b, _, _ in ARCHV] + [0])
    # ---------- Beschriftungen
    labA = 1 - 0.0*arch_a
    for key, ((base, glow, k), lon, lat, sz, rot, al) in SPR.items():
        px = sz*zl
        mx = 80 if key in LAB else 48
        if key in ('DZ', 'DANZIGER BUCHT'): mx = 60
        vis = float(ss(px, 9, 13)*(1-ss(px, mx-14, mx)))
        if key in ('DZ',): vis *= float(ss(px, 9, 13))
        if gmix > 0.5 and key not in ('DE', 'SU'): vis *= 0
        if gmix > 0: vis *= (1-gmix) + gmix*float(ss(t, T(5.8), T(6.6)))
        if vis <= 0 or not visible(lon, lat): continue
        x, y = scr(lon, lat)
        if not (-400 < x < W+400 and -300 < y < H+300): continue
        g = glow_at(key, t) if key in LAB else 0
        fw, _ = focus_at(t) if ids is not None else ({}, 0)
        sc = zl/2*(1+0.06*g)
        aa = vis*(al/255)
        if fw and key in LAB and key not in fw: aa *= 0.55
        if g > 0: blit(img, glow, x, y, sc, rot, aa*g*(0.8+0.2*math.sin(t*5)), add=False)
        blit(img, base, x, y, sc, rot, aa)
    # Städte
    for n, (lon, lat) in CITY.items():
        v = cvis(n, t)
        if v <= 0 or not visible(lon, lat): continue
        x, y = scr(lon, lat)
        base, glow, k = CSPR[n]
        sc = (1/k)*min(1.25, max(0.85, zk**0.4))
        g = glow_at(n, t)
        if g > 0: blit(img, glow, x, y, sc*(1+0.05*g), 0, v*g)
        blit(img, base, x, y, sc*(1+0.05*g), 0, v)
    # Fahnen: GB/IT/PL/DE/SU an Hauptstädten bei Nennung
    for k_, lon, lat, a0, a1 in [('SU', 37.62, 57.0, T(6.9), T(9.8)), ('DE', 13.4, 53.6, T(5.8), T(9.8)), ('GB', -1.5, 53.3, T(26.5), T(29.4)),
                                 ('IT', 12.8, 43.3, T(29.8), T(34.2)), ('PL', 21.0, 53.25, T(26.9), T(29.4)), ('FR', 2.4, 47.6, T(54.3), T(55.8)),
                                 ('GB', -1.5, 53.3, T(53.6), T(55.6))]:
        v = win(t, a0, a1, 0.35, 0.4)
        if v > 0 and visible(lon, lat):
            x, y = scr(lon, lat); pop = 1 + 0.25*(1-ss(t, a0, a0+0.35))
            blit(img, PINS_BIG[k_], x, y-30, 0.5*pop, 0, v)
    # Polnische Truppen (Mobilmachung)
    for i, (lon, lat) in enumerate(PLPINS):
        a0 = T(50.6) + i*0.35 + (2.2 if i % 4 == 3 else 0)
        v = float(ss(t, a0, a0+0.3)*(1-ss(t, T(63.0), T(63.6))))
        if i % 4 == 3: v *= 0.55 + 0.45*ss(t, T(58.6), T(61.0))
        if v > 0:
            x, y = scr(lon, lat); blit(img, PINS['PL'], x, y, 0.5*min(1.3, max(0.8, zk**0.4)), 0, v)
    for i, (lon, lat) in enumerate([(15.3, 53.6), (15.6, 53.1), (20.0, 53.75), (21.9, 53.75), (16.4, 51.0), (17.6, 50.5), (18.2, 49.85), (19.6, 49.1)]):
        a0 = T(19.4) + i*0.15
        v = float(ss(t, a0, a0+0.3)*(1-ss(t, T(36.4), T(37.0)))) + float(ss(t, T(66.5)+i*0.12, T(66.9)+i*0.12)*(1-ss(t, T(72.3), T(72.9))))
        v += float(ss(t, T(105.2)+i*0.1, T(105.6)+i*0.1))
        if v > 0:
            x, y = scr(lon, lat); blit(img, PINS['DE'], x, y, 0.5*min(1.3, max(0.8, zk**0.4)), 0, min(1, v))
    # Pfeile, Paktlinie
    img = draw_vec(img, t, scr, zk)
    img = burst(img, t, scr, zk)
    # Karten
    for a0, a1, cx, cy, c in CARDS:
        v = win(t, a0, a1, 0.4, 0.45)
        if v <= 0: continue
        dx = (1-ease(min(1, (t-a0)/0.5)))*-30
        blit(img, c, cx+dx, cy, 1.0, 0, v)
    # Archivfilme
    for a0, a1, nm, cap in ARCHV:
        v = win(t, a0, a1, 0.4, 0.5)
        if v <= 0: continue
        img = img*(1-0.2*v)
        a = arch_card(nm, t, a0, cap)
        s = 0.84 + 0.03*ease((t-a0)/(a1-a0))
        blit(img, a, W*0.73, H*0.53, s, 0, v)
    img = date_layer(img, t)
    img = end_title(img, t)
    return finish(img, fi)
# ---------------------------------------------------------------- Ausgabe
if __name__ == '__main__':
    if ONLY:
        for tt in ONLY:
            fi = int(tt*FPS)
            im = render(fi)
            cv2.imwrite(f'{OUT}/test_{tt:07.2f}.jpg', cv2.cvtColor((im*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 90])
            print('ok', tt, flush=True)
        sys.exit()
    import subprocess, time
    n0, n1 = NF*PART//NP, NF*(PART+1)//NP
    TAG = str(PART)
    if os.environ.get('FR'):
        n0, n1 = map(int, os.environ['FR'].split(':')); TAG = f'x{n0}'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', f'{OUT}/part{TAG}.mp4'], stdin=subprocess.PIPE)
    t0 = time.time()
    for fi in range(n0, n1):
        im = render(fi)
        p.stdin.write((im*255+0.5).astype(np.uint8).tobytes())
        if (fi-n0) % 25 == 0:
            el = time.time()-t0; done = fi-n0+1
            open(f'{OUT}/prog{TAG}.txt', 'w').write(f'{done}/{n1-n0} {el:.0f}s eta {el/done*(n1-n0-done):.0f}s\n')
    p.stdin.close(); p.wait()
    open(f'{OUT}/prog{TAG}.txt', 'w').write('done\n')
