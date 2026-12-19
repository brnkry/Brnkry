# Woche 3 "Der Zweite Weltkrieg, die dritte Woche": Bildrenderer (Teil i von n), aufgebaut auf kod/w2/render_w2.py
# python3 render_w3.py WK CV ARCH MED OUT part nparts [zeiten...]
#   CV: Kartenleinwände (C1..C10), ARCH: Archivclips (raw), MED: Fotos (jpg/png) + mosaic.png, OUT: Ausgabe (globe/, trans/)
import sys, os, json, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl_w3 import QUOTE, QATTR, quote_times, QA0, QX0, QX1, OFF, N, P0, TITLE0, TITLE1, DAY0, WD, TD, DATES, TRD, PEAK, VEND, END0, ENDZ, ENDG, ENDS, DUR, TCARDS, TDT, WARN0, WARN1
def D15(v): return TD(15, v)
def D16(v): return TD(16, v)
def D17(v): return TD(17, v)
def D18(v): return TD(18, v)
def D19(v): return TD(19, v)
def D20(v): return TD(20, v)
def D21(v): return TD(21, v)
WK, CV, ARCH, MED, OUT = sys.argv[1:6]
PART, NP = int(sys.argv[6]), int(sys.argv[7])
ONLY = [float(x) for x in sys.argv[8:]]
W, H, FPS = 1920, 1080, 25
FONT = f'{WK}/fonts/Quarterback.otf'
WHITE = (240, 238, 232)
NF = int(DUR*FPS)
HERE = os.path.dirname(os.path.abspath(__file__))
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
CANV = [Canvas(n) for n in ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7', 'C8', 'C9', 'C10']]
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
        a = 1.0 if c is C1 else float(ss(cv_, 0.0, 0.015))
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
    def scr(glon, glat):
        x = y = 0
        for c, A, p0, w in layers:
            q = c.pr(glon, glat); x += (W/2 + (q[0]-p0[0])*A)*w; y += (H/2 + (q[1]-p0[1])*A)*w
        return (x, y)
    # Jede Leinwand wird auf die gemeinsame (gemischte) Geometrie scr() entzerrt: keine doppelten Linien beim Überblenden
    Ms = []
    if len(layers) == 1:
        c, A, p0, w = layers[0]
        Ms.append(np.float64([[A, 0, W/2-A*p0[0]], [0, A, H/2-A*p0[1]], [0, 0, 1]]))
    else:
        km = W/2*skm*1.35; dla = km/111.2; dlo = km/(111.2*max(0.2, math.cos(math.radians(lat))))
        G = [(lon+dlo*i/4, min(84, max(-84, lat+dla*j/4))) for i in range(-4, 5) for j in range(-4, 5)]
        dst = np.float64([scr(*g) for g in G])
        for c, A, p0, w in layers:
            src = np.float64([c.pr(*g) for g in G])
            Ms.append(cv2.findHomography(src, dst, 0)[0])
    def wp(im, M, l, interp=cv2.INTER_LINEAR):
        M2 = M @ np.diag([2.0**l, 2.0**l, 1.0])
        return cv2.warpPerspective(im, M2, (W, H), flags=interp, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    img = np.zeros((H, W, 3), np.float32)
    for (c, A, p0, w), M in zip(layers, Ms):
        # trilinear: zwei Mip-Stufen weich mischen (kein Schärfesprung, kein Flimmern)
        lf = min(3.0, max(0.0, math.log2(0.8/A)))
        l0 = int(math.floor(lf)); fr = lf - l0; l1 = min(3, l0+1)
        a0 = wp(c.mip[l0], M, l0).astype(np.float32)
        if fr > 0.01 and l1 != l0:
            a1 = wp(c.mip[l1], M, l1).astype(np.float32)
            a0 = a0*(1-fr) + a1*fr
        img += a0*w
    img /= 255
    di = max(range(len(layers)), key=lambda i: layers[i][3])
    c, M = layers[di][0], Ms[di]
    ids = wp(c.ids, M, 0, cv2.INTER_NEAREST)
    sph = {k: wp(v, M, 0).astype(np.float32)/255 for k, v in c.sph.items()}
    return img, ids, sph, scr
# ---------------------------------------------------------------- Globus (vorgerendert, mit Archiv-Mosaik dahinter)
GLOBE_T0, GLOBE_T1, XF = QX0, N(4.6), 1.4          # Intro: Globus dreht nach Moskau; Überblendung zur Karte XF s vor GLOBE_T1
FOVF = (1080/2)/math.tan(math.radians(14))
def kmpx_of_D(D): return (D-1)*6371/FOVF
def globe_cam(t):
    u = ease((t-GLOBE_T0)/(GLOBE_T1-XF-0.3-GLOBE_T0))
    uD = ease((t-GLOBE_T0)/(GLOBE_T1-GLOBE_T0))
    return dict(lon0=18.0 + (37.6-18.0)*u, lat0=50.0 + (55.7-50.0)*u, D=6.0*(2.25/6.0)**uD)
def globe_frame(fi, sub='globe'):
    p = f'{OUT}/{sub}/{fi:05d}.jpg'
    return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)/255
# ---------------------------------------------------------------- Kamera (Karte)
def S_of(canvas, k=1.0):
    c = [x for x in CANV if x.name == canvas][0]
    return 1/(c.ppk(c.cam['lon0'], c.cam['lat0'])*W/c.W)/k
S1 = S_of('C1'); S2 = S_of('C2')
WAR = (20.98, 52.23)
TBACK = D15(29.4)                                  # Globus (Moskau, Chalchin Gol) -> zurück zur Karte bei Warschau
KEYS = [
 # ---- Intro: Moskau, Note; Polen kämpft noch; Ostgrenze
 (GLOBE_T1, 37.6, 55.7, S1), (N(7.4), 37.62, 55.75, S1*0.40), (N(22.8), 37.62, 55.75, S1*0.36),
 (N(26.4), 21.6, 51.9, S2*0.55), (N(32.4), 21.8, 51.9, S2*0.52), (N(34.2), 23.6, 52.0, S2*0.68), (P0, 23.8, 52.0, S2*0.66),
 # ---- Tag 15 (ab TBACK)
 (TBACK, 21.0, 52.23, S2*0.065), (D15(37.4), 21.02, 52.235, S2*0.06), (D15(39.4), 19.75, 52.2, S2*0.14), (D15(51.6), 19.75, 52.2, S2*0.13),
 # ---- Tag 16
 (D16(3.4), 20.98, 52.23, S2*0.055), (D16(19.8), 20.98, 52.23, S2*0.05), (D16(21.6), 20.0, 52.25, S2*0.13), (D16(29.6), 20.05, 52.27, S2*0.125),
 (D16(31.4), 20.25, 52.30, S2*0.10), (D16(36.4), 20.3, 52.30, S2*0.095),
 # ---- Tag 17
 (D17(3.6), 23.4, 51.8, S2*0.64), (D17(22.2), 23.6, 51.8, S2*0.62), (D17(24.4), 23.6, 50.2, S2*0.55), (D17(31.4), 23.8, 50.0, S2*0.52),
 (D17(33.2), 25.18, 48.28, S2*0.09), (D17(40.2), 25.18, 48.28, S2*0.085), (D17(41.6), 23.70, 52.08, S2*0.06), (D17(50.2), 23.74, 52.08, S2*0.055),
 (D17(52.0), -10.0, 51.5, S1*0.16), (D17(54.2), -14.6, 50.2, S1*0.035), (D17(69.2), -14.6, 50.2, S1*0.032),
 # ---- Tag 18
 (D18(3.0), 22.0, 57.8, S1*0.14), (D18(6.0), 24.74, 59.45, S1*0.125), (D18(37.6), 24.74, 59.45, S1*0.12), (D18(41.4), 24.3, 59.5, S1*0.12),
 (D18(45.0), 21.5, 58.3, S1*0.12), (D18(54.0), 20.0, 57.6, S1*0.12), (D18(58.2), 17.5, 56.5, S1*0.13), (D18(60.8), 8.0, 57.0, S1*0.24),
 (D18(61.4), 7.6, 57.0, S1*0.245), (D18(63.4), 25.0, 54.5, S1*0.30), (D18(77.6), 25.5, 54.5, S1*0.29), (D18(79.2), 25.5, 54.7, S2*0.12),
 (D18(85.4), 25.45, 54.7, S2*0.115),
 # ---- Tag 19
 (D19(3.4), 18.65, 54.35, S2*0.05), (D19(18.0), 18.65, 54.36, S2*0.047), (D19(20.0), 18.5, 54.57, S2*0.035), (D19(36.0), 18.5, 54.57, S2*0.033),
 (D19(37.6), 19.85, 52.2, S2*0.13), (D19(43.2), 19.9, 52.2, S2*0.125), (D19(44.4), 20.7, 52.3, S2*0.07), (D19(53.2), 20.72, 52.3, S2*0.068),
 (D19(54.6), 24.0, 52.3, S2*0.62), (D19(55.6), 24.0, 52.0, S2*0.60), (D19(57.0), 24.03, 49.84, S2*0.09), (D19(61.6), 24.03, 49.84, S2*0.085),
 # ---- Tag 20
 (D20(3.4), 24.03, 49.84, S2*0.085), (D20(10.6), 24.03, 49.84, S2*0.08), (D20(12.4), 22.6, 51.0, S2*0.55), (D20(17.4), 22.7, 51.0, S2*0.53),
 (D20(19.0), 23.3, 50.5, S2*0.10), (D20(33.4), 23.3, 50.5, S2*0.095), (D20(35.0), 23.83, 53.68, S2*0.07), (D20(43.2), 23.83, 53.68, S2*0.066),
 # ---- Tag 21
 (D21(3.6), 13.4, 52.52, S2*0.22), (D21(13.8), 13.6, 52.5, S2*0.21), (D21(16.0), 19.8, 51.9, S2*0.55), (D21(28.8), 19.9, 51.9, S2*0.53),
 (D21(30.6), 26.1, 44.43, S2*0.10), (D21(40.6), 26.1, 44.43, S2*0.095), (D21(42.6), 21.0, 52.23, S2*0.06), (D21(48.8), 21.0, 52.24, S2*0.058),
 (D21(50.4), 20.9, 53.0, S2*0.28), (D21(66.0), 20.9, 53.0, S2*0.27), (D21(68.2), 22.8, 51.8, S2*0.64), (ENDZ, 23.0, 51.8, S2*0.62), (DUR+1, 23.0, 51.8, S2*0.62),
]
for a_, b_ in zip(KEYS, KEYS[1:]): assert b_[0] > a_[0], (a_, b_)
def D_of(skm): return 1 + 1.25*skm/S1
def skm_of(D): return S1*(D-1)/1.25
def _key(t): return [k for k in KEYS if k[0] == t][0]
# Globus-Abschnitt nach dem Einstieg: Titel, Moskau, Chalchin Gol, zurück nach Warschau (t, lon, lat, D)
_k0, _k1 = _key(P0), _key(TBACK)
OPEN = [(P0, _k0[1], _k0[2], D_of(_k0[3])), (P0 + 2.8, 24.0, 50.0, 3.4), (D15(1.0), 32.0, 53.5, 3.5), (D15(6.4), 37.6, 55.7, 2.75),
        (D15(11.0), 41.0, 55.0, 2.8), (D15(14.4), 114.0, 48.5, 2.75), (D15(26.0), 117.5, 47.9, 2.45), (TBACK, _k1[1], _k1[2], D_of(_k1[3]))]
def vcam(t):
    if t > ENDZ: return vcam_end(t)
    for a, b in zip(OPEN, OPEN[1:]):
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            lD = math.log(a[3]-1) + (math.log(b[3]-1) - math.log(a[3]-1))*u
            deg = math.hypot((b[1]-a[1])*math.cos(math.radians((a[2]+b[2])/2)), b[2]-a[2])
            bump = min(1.4, 0.013*max(0, deg-12))*math.sin(math.pi*u)
            return dict(lon0=a[1]+(b[1]-a[1])*u, lat0=a[2]+(b[2]-a[2])*u, D=1 + math.exp(lD) + bump)
    a = OPEN[-1]; return dict(lon0=a[1], lat0=a[2], D=a[3])
_endc = {}
def vcam_end(t):
    """Schluss: Karte -> Globus (D 6) -> Globus steht, Bild wird dunkel"""
    if 'a' not in _endc:
        lon, lat, skm = cam_at(ENDZ); _endc['a'] = (lon, lat, D_of(skm))
    la, pa, Da = _endc['a']
    def lg(a, b, u): return 1 + math.exp(math.log(a-1) + (math.log(b-1)-math.log(a-1))*u)
    if t < ENDG:
        u = ease((t-ENDZ)/(ENDG-ENDZ)); return dict(lon0=la+(20-la)*u, lat0=pa+(51-pa)*u, D=lg(Da, 6.0, u))
    u = (t-ENDG)/(DUR-ENDG)
    return dict(lon0=20 - 1.5*u, lat0=51.0, D=6.0 + 0.25*u)
def in_trans(t): return P0 < t < TBACK or t > ENDZ
def in_usa(t): return False
def cam_at(t):
    if in_trans(t):
        c = vcam(t); return (c['lon0'], c['lat0'], skm_of(c['D']))
    if t <= KEYS[0][0]: return KEYS[0][1:]
    for a, b in zip(KEYS, KEYS[1:]):
        if a[0] <= t <= b[0]:
            u = ease((t-a[0])/(b[0]-a[0]))
            ls = math.log(a[3]) + (math.log(b[3])-math.log(a[3]))*u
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
_pyr = {}
LVK = 1.0
def _pyramid(spr, cache):
    k = id(spr)
    if cache and k in _pyr and _pyr[k][0] is spr: return _pyr[k][1]
    L = [spr]
    while min(L[-1].shape[:2]) > 8 and len(L) < 6: L.append(cv2.pyrDown(L[-1]))
    if cache: _pyr[k] = (spr, L)
    return L
def blit(dst, spr, cx, cy, scale=1.0, angle=0.0, alpha=1.0, add=False, cache=True):
    """Subpixelgenau: Mip-Pyramide (zwei Stufen gemischt), alle Stufen exakt auf denselben Mittelpunkt
    und dasselbe Zielfenster registriert -> kein Zittern beim Zoomen"""
    if alpha <= 0.003 or scale <= 0: return
    P = _pyramid(spr, cache)
    Q = 2                                             # 2x überabgetastet zeichnen, dann Box-Filter -> kein Aliasing-Wackeln
    lf = min(len(P)-1.0, max(0.0, math.log2(LVK/(scale*Q))))
    l0 = int(math.floor(lf)); fr = lf - l0; l1 = min(len(P)-1, l0+1)
    h0, w0 = spr.shape[:2]
    c0x, c0y = (w0-1)/2, (h0-1)/2                     # Mittelpunkt in Stufe-0-Pixeln (Pixelmitten-Konvention)
    ca, sa = abs(math.cos(math.radians(angle))), abs(math.sin(math.radians(angle)))
    bw = int(scale*(h0*sa + w0*ca)) + 6; bh = int(scale*(h0*ca + w0*sa)) + 6
    x0, y0 = int(math.floor(cx - bw/2)), int(math.floor(cy - bh/2))
    if x0 > W or y0 > H or x0+bw < 0 or y0+bh < 0: return
    def one(l):
        src = P[l]; k = 2**l
        M = cv2.getRotationMatrix2D((c0x/k, c0y/k), angle, scale*Q*k)
        # Zielpixel (Pixelmitten) im Q-fachen Raster: Q*(p+0.5)-0.5
        M[0, 2] += Q*(cx - x0 + 0.5) - 0.5 - c0x/k; M[1, 2] += Q*(cy - y0 + 0.5) - 0.5 - c0y/k
        return cv2.warpAffine(src, M, (bw*Q, bh*Q), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    o = one(l0)
    if fr > 0.01 and l1 != l0: o = o*(1-fr) + one(l1)*fr
    o = cv2.resize(o, (bw, bh), interpolation=cv2.INTER_AREA)
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0+bw), min(H, y0+bh)
    o = o[ya-y0:yb-y0, xa-x0:xb-x0]*alpha
    d = dst[ya:yb, xa:xb]
    if add: d += o[..., :3]
    else: d *= (1-o[..., 3:4]); d += o[..., :3]
# Länder: Anker, Grundgröße (px bei S2), Laufweite, Bogen, Zusatzdrehung
# Länder: Anker, Grundgröße (px bei S2), Laufweite, Bogen, Zusatzdrehung (wie Woche 1, ohne Freie Stadt Danzig)
LAB = {
 'DE': ('DEUTSCHES REICH', 10.6, 51.1, 40, .32, .03, 0), 'PL': ('POLEN', 23.3, 51.55, 58, .4, .03, 0),
 'SU': ('SOWJETUNION', 32.0, 54.3, 44, .4, .03, 0),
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
       ('DANZIGER BUCHT', 19.05, 54.62, 7, .3, 0, 0, 120), ('ÄRMELKANAL', -2.2, 50.15, 9, .3, 0, 0, 120)]
SPR = {}
FIT = json.load(open(os.path.join(HERE, '..', 'v2', 'labelfit.json')))
for k, (txt, lon, lat, sz, tr, bend, rot) in list(LAB.items()):
    if k in FIT: lon, lat = FIT[k][0], FIT[k][1]; LAB[k] = (txt, lon, lat, sz, tr, bend, rot)
    SPR[k] = (text_sprite(txt, sz*1.25, tr*0.65, bend), lon, lat, sz, rot, 255)
TXW = {k: SPR[k][0][0].shape[1] - 2*int(SPR[k][3]*1.25*2*1.2) for k in LAB}
for txt, lon, lat, sz, tr, bend, rot, al in REG:
    SPR[txt] = (text_sprite(txt, sz*1.25, tr*0.65, bend, color=(214, 220, 228)), lon, lat, sz, rot, al)
CITY = {'MOSKAU': (37.62, 55.75), 'BERLIN': (13.40, 52.52), 'WARSCHAU': (21.01, 52.23), 'LEMBERG': (24.03, 49.84), 'HELA': (18.80, 54.60),
        'GDYNIA': (18.53, 54.52), 'BREST': (23.66, 52.10), 'KUTNO': (19.36, 52.23), 'TALLINN': (24.75, 59.44), 'ROSYTH': (-3.40, 56.02),
        'DANZIG': (18.65, 54.35), 'WILNA': (25.28, 54.69), 'GRODNO': (23.83, 53.68), 'KUTY': (25.18, 48.26), 'TOMASZOW LUBELSKI': (23.42, 50.45),
        'WOLKA WEGLOWA': (20.86, 52.29), 'MODLIN': (20.70, 52.44), 'BUKAREST': (26.10, 44.43), 'CHALCHIN GOL': (118.3, 47.75),
        'COURAGEOUS': (-14.75, 50.17), 'U 29': (-15.02, 50.10), 'LODZ': (19.46, 51.76), 'KRAKAU': (19.94, 50.06)}
CAPS = {'MOSKAU', 'BERLIN', 'WARSCHAU', 'BUKAREST', 'TALLINN'}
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
CLEFT = {'U 29', 'GDYNIA'}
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
# Glühen (Name -> Liste (an, aus)); Namen: Länder (LAB) oder Städte (CITY)
GLOW = {
 'MOSKAU': [(N(0.0), N(6.2)), (D15(6.5), D15(11.0)), (D18(65.8), D18(66.8))],
 'SU': [(N(19.4), N(23.0)), (N(33.4), P0+0.6), (D17(4.2), D17(22.0)), (D20(15.2), D20(17.8)), (D21(72.4), ENDZ+0.6)],
 'WARSCHAU': [(N(27.7), N(29.4)), (D15(29.4), D15(31.0)), (D15(35.4), D15(37.6)), (D16(4.2), D16(6.6)), (D16(15.8), D16(17.8)),
              (D19(47.6), D19(49.0)), (D19(51.8), D19(53.2)), (D21(42.0), D21(44.4)), (D21(64.4), D21(65.6)), (D21(68.7), D21(70.0)), (D21(79.4), ENDZ+0.4)],
 'LEMBERG': [(N(31.1), N(32.6)), (D19(55.7), D19(57.6)), (D20(4.5), D20(6.6)), (D20(15.2), D20(17.4))],
 'HELA': [(N(31.8), N(33.0))],
 'CHALCHIN GOL': [(D15(16.5), D15(19.0))],
 'DE': [(D17(15.2), D17(17.8)), (D21(72.6), ENDZ+0.6)],
 'RO': [(D17(25.1), D17(26.4)), (D17(37.8), D17(40.4)), (D21(37.5), D21(40.4))], 'HU': [(D17(25.8), D17(27.2))],
 'KUTY': [(D17(35.8), D17(38.0))], 'BREST': [(D17(40.5), D17(44.6))],
 'U 29': [(D17(54.5), D17(57.0))], 'COURAGEOUS': [(D17(57.4), D17(60.6))], 'IE': [(D17(53.0), D17(54.4))],
 'TALLINN': [(D18(5.8), D18(8.4))], 'EE': [(D18(24.5), D18(27.0))], 'ROSYTH': [(D18(60.3), D18(61.6))],
 'BERLIN': [(D18(65.2), D18(66.4)), (D21(4.8), D21(7.0))], 'WILNA': [(D18(80.3), D18(82.6)), (D19(54.6), D19(55.8))],
 'DANZIG': [(D19(4.2), D19(6.8))], 'GDYNIA': [(D19(23.3), D19(25.0))], 'WOLKA WEGLOWA': [(D19(43.5), D19(46.4))],
 'TOMASZOW LUBELSKI': [(D20(18.2), D20(21.0))], 'GRODNO': [(D20(33.9), D20(37.0)), (D21(66.7), D21(68.2))],
 'BUKAREST': [(D21(29.6), D21(32.0))],
}
def glow_at(name, t):
    g = 0
    for a, b in GLOW.get(name, []):
        g = max(g, float(ss(t, a-0.1, a+0.35)*(1-ss(t, b, b+0.9))))
    return g
# Fokus: (an, aus, Länder, Abdunklung); leere Liste = ganze Karte gedämpft
FOCUS = [(N(0.0), N(23.2), ['SU'], 0.40), (N(33.3), P0+0.6, ['SU'], 0.35),
         (D17(4.2), D17(14.9), ['SU'], 0.30), (D17(15.2), D17(17.9), ['SU', 'DE'], 0.30), (D17(24.6), D17(31.0), ['RO', 'HU'], 0.35),
         (D18(3.8), D18(42.4), [], 0.40), (D18(42.8), D18(58.2), [], 0.62), (D18(62.6), D18(77.8), ['DE', 'SU'], 0.35),
         (D19(4.2), D19(18.2), [], 0.35), (D20(11.0), D20(17.8), ['SU'], 0.30),
         (D21(4.6), D21(29.2), [], 0.50), (D21(72.4), ENDZ+1.0, ['DE', 'SU'], 0.30)]
def focus_at(t):
    fw = {}; dim = 0
    for a, b, cs, d in FOCUS:
        e = float(ss(t, a-0.1, a+0.5)*(1-ss(t, b-0.2, b+0.8)))
        if e <= 0: continue
        dim = max(dim, d*e)
        for c in cs: fw[c] = max(fw.get(c, 0), e)
    return fw, dim
# Städte sichtbar (Name -> (an, aus))
FIN = (D21(67.6), ENDZ+0.6)
CVIS = {
 'MOSKAU': [(GLOBE_T1-1.0, N(23.4)), (D15(5.6), D15(12.0)), (D18(62.8), D18(78.0))],
 'WARSCHAU': [(N(25.8), P0+0.8), (TBACK-1.0, D15(38.6)), (D16(2.0), D16(20.6)), (D17(3.0), D17(31.8)), (D19(43.8), D19(53.6)), (D20(11.6), D20(18.4)),
              (D21(14.8), D21(29.0)), (D21(41.8), ENDZ+0.6)],
 'LEMBERG': [(N(30.6), P0+0.8), (D17(3.0), D17(31.8)), (D19(53.8), D20(18.4)), FIN], 'HELA': [(N(31.4), P0+0.8), (D19(19.2), D19(36.2)), FIN],
 'GDYNIA': [(D19(19.2), D19(36.2))], 'BREST': [(D17(3.0), D17(51.0))],
 'KUTNO': [(D15(38.4), D15(52.6)), (D16(20.8), D16(36.8)), (D19(36.8), D19(43.6))], 'TALLINN': [(D18(2.8), D18(56.0))], 'ROSYTH': [(D18(59.6), D18(62.4))],
 'DANZIG': [(D19(2.6), D19(36.2))], 'WILNA': [(D17(3.0), D17(22.4)), (D18(78.6), D18(86.0)), (D19(53.8), D19(56.0)), (D20(34.4), D20(43.6))],
 'GRODNO': [(D17(3.0), D17(22.4)), (D20(33.4), D20(43.6)), (D21(66.4), ENDZ+0.6)], 'KUTY': [(D17(31.6), D17(40.8))],
 'TOMASZOW LUBELSKI': [(D20(18.2), D20(33.6))], 'WOLKA WEGLOWA': [(D19(43.6), D19(53.4))], 'MODLIN': [(D19(43.6), D19(53.4)), FIN],
 'BUKAREST': [(D21(29.4), D21(41.0))], 'CHALCHIN GOL': [(D15(12.6), D15(26.6))], 'COURAGEOUS': [(D17(53.4), D17(69.4))], 'U 29': [(D17(53.6), D17(62.0))],
 'BERLIN': [(D18(62.8), D18(78.0)), (D21(2.8), D21(15.0))], 'LODZ': [(D21(15.2), D21(29.0))], 'KRAKAU': [(D21(15.2), D21(29.0))],
}
def cvis(n, t):
    return max([float(ss(t, a, a+0.5)*(1-ss(t, b-0.4, b))) for a, b in CVIS.get(n, [])] + [0])
# Explosionen (Zeit, lon, lat, Stärke)
_rb = np.random.default_rng(23)
BURST = [(D17(59.8), -14.75, 50.17, 0.55), (D17(60.2), -14.73, 50.18, 0.45), (D17(45.7), 23.655, 52.083, 0.35), (D17(46.1), 23.66, 52.078, 0.3)]
for i in range(10):    # Stukas an den Bzura-Übergängen
    BURST.append((D16(24.6) + i*0.42, 20.05 + 0.32*_rb.random(), 52.22 + 0.09*_rb.random(), 0.22 + 0.1*_rb.random()))
for i in range(6):     # Oxhöfter Kämpe, letzter Tag
    BURST.append((D19(29.4) + i*0.4, 18.45 + 0.04*_rb.random(), 54.565 + 0.025*_rb.random(), 0.22 + 0.08*_rb.random()))
# Brände (Flackern): (an, aus, lon, lat)
FIRES = [(D17(60.0) + i*0.3, D17(63.6), -14.75 + _rb.uniform(-0.02, 0.02), 50.17 + _rb.uniform(-0.01, 0.01)) for i in range(4)]
# Pfeile: (Punkte, Breite, an, voll, Rückzug an, Rückzug fertig, Stil); Stil: 'real' (deutsch), 'plan' (hohl), 'pl' (polnisch), 'su' (sowjetisch)
SUA = [[(28.0, 55.4), (26.8, 55.05), (25.7, 54.8)], [(27.4, 54.1), (26.3, 53.9), (25.3, 53.75)], [(27.1, 53.2), (26.0, 53.0), (24.8, 52.9)],
       [(27.7, 52.3), (26.6, 52.15), (25.4, 52.1)], [(27.7, 51.25), (26.5, 51.05), (25.5, 50.9)], [(26.7, 50.15), (25.8, 50.05), (24.9, 49.95)],
       [(26.4, 49.05), (25.6, 48.9), (24.8, 48.8)]]
DEA = [[(17.8, 52.55), (18.7, 52.4), (19.4, 52.3)], [(18.9, 50.3), (20.2, 50.5), (21.3, 50.75)], [(18.7, 53.8), (19.7, 53.4), (20.5, 53.05)]]
def _half(p): return [p[0], ((p[0][0]+p[1][0])/2, (p[0][1]+p[1][1])/2)]
ARROWS = [(_half(p), 12, N(35.0)+i*0.12, N(36.2)+i*0.12, P0+0.2, P0+1.0, 'su') for i, p in enumerate(SUA)] + \
         [(p, 14, D17(7.8)+i*0.25, D17(10.2)+i*0.25, D17(22.0), D17(23.0), 'su') for i, p in enumerate(SUA)] + \
         [(p, 14, D17(15.4)+i*0.2, D17(17.0)+i*0.2, D17(22.0), D17(23.0), 'real') for i, p in enumerate(DEA)] + \
         [(p, 12, D21(70.6)+i*0.15, D21(72.4)+i*0.15, ENDZ+0.4, ENDZ+1.2, 'su') for i, p in enumerate(SUA[1:6])] + \
         [(p, 12, D21(70.8)+i*0.15, D21(72.6)+i*0.15, ENDZ+0.4, ENDZ+1.2, 'real') for i, p in enumerate(DEA)] + [
 # Tag 15: Praga
 ([(21.42, 52.36), (21.22, 52.29), (21.075, 52.255)], 16, D15(30.6), D15(32.8), D15(37.4), D15(38.4), 'real'),
 ([(20.72, 52.15), (20.85, 52.19), (20.94, 52.21)], 14, D15(35.5), D15(36.8), D15(37.4), D15(38.4), 'real'),
 # Tag 15: Bzura, Druck von drei Seiten
 ([(19.45, 52.85), (19.5, 52.65), (19.55, 52.47)], 16, D15(46.7), D15(48.0), D15(51.8), D15(52.6), 'real'),
 ([(18.55, 52.12), (18.78, 52.15), (19.0, 52.2)], 16, D15(47.3), D15(48.6), D15(51.8), D15(52.6), 'real'),
 ([(19.5, 51.72), (19.58, 51.86), (19.68, 51.98)], 16, D15(47.9), D15(49.2), D15(51.8), D15(52.6), 'real'),
 # Tag 16: Durchbruch nach Kampinos
 ([(19.95, 52.30), (20.2, 52.33), (20.42, 52.34)], 14, D16(32.6), D16(34.2), D16(36.0), D16(36.8), 'pl'),
 # Tag 17: Rückzug nach Rumänien und Ungarn, Kuty, Brest
 ([(23.4, 50.6), (24.3, 49.4), (25.1, 48.4)], 12, D17(24.8), D17(26.4), D17(31.0), D17(31.8), 'plan'),
 ([(22.6, 50.4), (22.6, 49.5), (22.9, 48.95)], 12, D17(25.8), D17(27.2), D17(31.0), D17(31.8), 'plan'),
 ([(25.10, 48.33), (25.18, 48.265), (25.28, 48.20)], 10, D17(36.4), D17(37.9), D17(40.0), D17(40.6), 'plan'),
 ([(23.75, 52.35), (23.70, 52.2), (23.665, 52.105)], 16, D17(45.2), D17(46.8), D17(50.0), D17(50.8), 'real'),
 ([(24.45, 52.16), (24.2, 52.13), (24.0, 52.11)], 14, D17(47.8), D17(49.6), D17(50.0), D17(50.8), 'su'),
] + [([(-15.02, 50.10+0.004*i), (-14.9, 50.135+0.003*i), (-14.77, 50.168)], 5, D17(56.4)+i*0.18, D17(58.2)+i*0.18, D17(59.6), D17(60.1), 'plan') for i in range(3)] + [
 # Tag 18: Orzel läuft aus; Wilna
 ([(24.75, 59.445), (24.70, 59.49), (24.58, 59.58)], 10, D18(38.6), D18(40.6), D18(42.0), D18(42.8), 'pl'),
 ([(26.6, 54.85), (25.9, 54.76), (25.36, 54.70)], 14, D18(79.6), D18(81.0), D18(85.0), D18(85.6), 'su'),
 ([(26.1, 55.3), (25.65, 55.0), (25.31, 54.73)], 12, D18(79.9), D18(81.3), D18(85.0), D18(85.6), 'su'),
 # Tag 19: Kämpe, Wolka Weglowa, Lemberg
 ([(18.40, 54.50), (18.44, 54.545), (18.465, 54.57)], 12, D19(29.4), D19(31.0), D19(35.6), D19(36.2), 'real'),
 ([(18.56, 54.50), (18.52, 54.55), (18.49, 54.575)], 12, D19(29.6), D19(31.2), D19(35.6), D19(36.2), 'real'),
 ([(20.45, 52.34), (20.66, 52.31), (20.86, 52.29), (20.98, 52.27)], 14, D19(44.6), D19(47.6), D19(53.0), D19(53.6), 'pl'),
 ([(23.55, 49.72), (23.8, 49.79), (23.97, 49.83)], 14, D19(56.8), D19(58.2), D19(61.8), D19(62.6), 'real'),
 ([(24.75, 50.0), (24.4, 49.92), (24.1, 49.86)], 14, D19(59.8), D19(61.2), D19(61.8), D19(62.6), 'su'),
 # Tag 20: Lemberg (Rückzug der Deutschen), Tomaszow, Grodno
 ([(23.55, 49.72), (23.8, 49.79), (23.97, 49.83)], 14, D20(4.4), D20(5.4), D20(12.2), D20(14.4), 'real'),
 ([(24.75, 50.0), (24.4, 49.92), (24.1, 49.86)], 14, D20(5.0), D20(6.0), D20(17.4), D20(18.2), 'su'),
 ([(23.2, 50.5), (23.45, 50.38), (23.6, 50.3)], 12, D20(19.6), D20(21.0), D20(28.6), D20(29.4), 'pl'),
 ([(23.0, 50.58), (23.25, 50.42), (23.35, 50.33)], 12, D20(19.9), D20(21.3), D20(28.6), D20(29.4), 'pl'),
 ([(24.5, 53.75), (24.15, 53.7), (23.9, 53.68)], 14, D20(35.6), D20(37.2), D20(43.0), D20(43.8), 'su'),
 ([(24.3, 53.95), (24.05, 53.8), (23.87, 53.71)], 12, D20(35.9), D20(37.5), D20(43.0), D20(43.8), 'su'),
 # Tag 21: Ausreise über Ostpreußen
 ([(21.0, 52.3), (20.9, 52.9), (20.6, 53.5), (20.5, 54.0)], 12, D21(49.3), D21(51.0), D21(65.4), D21(66.2), 'plan'),
]
# Gestrichelte Linien: Punkte, an, Zeichendauer, aus, Breite, (Farbe, max. Fortschritt, zweite Lage + Morph)
def _ring(lon, lat, rlo, rla, a0=0, n=72):
    return [(lon + rlo*math.cos(a0 + 2*math.pi*i/n), lat + rla*math.sin(a0 + 2*math.pi*i/n)) for i in range(n+1)]
SUC = (196, 70, 80)
BORDER_E = [(28.15, 55.85), (27.65, 55.2), (27.2, 54.6), (27.15, 54.05), (26.75, 53.5), (27.25, 53.0), (27.65, 52.45), (27.7, 51.95), (27.8, 51.5),
            (27.35, 51.1), (26.85, 50.6), (26.4, 50.2), (26.3, 49.8), (26.2, 49.3), (26.35, 48.95), (26.55, 48.55)]
KES1 = [(19.0, 52.45), (19.6, 52.52), (20.3, 52.38), (20.42, 52.12), (19.95, 51.98), (19.3, 51.97), (18.9, 52.12), (19.0, 52.45)]
KES2 = [(19.7, 52.42), (20.1, 52.45), (20.45, 52.36), (20.45, 52.22), (20.1, 52.15), (19.75, 52.2), (19.6, 52.3), (19.7, 52.42)]
ROUTE1 = [(24.58, 59.58), (23.2, 59.35), (21.6, 58.75), (20.2, 58.1), (19.2, 57.6), (18.95, 57.35)]
ROUTE2 = [(18.95, 57.35), (18.6, 56.6), (17.2, 55.9), (15.6, 55.4), (13.9, 55.45), (12.75, 55.9), (12.55, 56.2), (11.8, 57.0), (10.6, 57.85),
          (8.0, 57.95), (4.0, 57.4), (0.0, 56.6), (-2.3, 56.15), (-3.4, 56.03)]
DASH = [
 dict(pts=BORDER_E, t0=N(33.4), dur=2.0, t1=P0+0.8, w=5, col=SUC),
 dict(pts=BORDER_E, t0=D17(4.4), dur=2.0, t1=D17(23.0), w=5, col=SUC),
 dict(pts=_ring(21.0, 52.23, 0.20, 0.12), t0=D15(35.4), dur=2.0, t1=D15(38.2), w=5),
 dict(pts=KES1, t0=D15(39.6), dur=1.6, t1=D15(52.4), w=6, pts2=KES2, m0=D15(44.0), m1=D15(51.6)),
 dict(pts=KES2, t0=D16(20.8), dur=0.8, t1=D16(36.6), w=6),
 dict(pts=_ring(20.5, 52.33, 0.22, 0.08), t0=D16(34.4), dur=1.4, t1=D16(36.8), w=4, col=(150, 196, 150)),
 dict(pts=KES2, t0=D19(36.8), dur=0.6, t1=D19(42.8), w=6),
 dict(pts=ROUTE1, t0=D18(49.2), dur=3.8, t1=D18(61.8), w=4, col=(214, 120, 128)),
 dict(pts=ROUTE2, t0=D18(54.4), dur=6.2, t1=D18(61.8), w=4, col=(214, 120, 128)),
 dict(pts='PACT', t0=D20(12.6), dur=2.4, t1=D20(18.2), w=5),
 dict(pts=_ring(23.3, 50.5, 0.35, 0.20), t0=D20(19.0), dur=1.6, t1=D20(29.6), w=5),
 dict(pts=_ring(21.0, 52.23, 0.42, 0.26, -0.6), t0=D21(68.8), dur=2.0, t1=ENDZ+1.0, w=5, pmax=0.95),
 dict(pts='PACT', t0=D21(72.6), dur=2.0, t1=ENDZ+1.0, w=5),
]
DOTS = []
DOTS_END = 0
# Flaggen-Pins mit Zeitfenster (Land, lon, lat, an, aus)
PINS_T = [('PL', 21.05, 52.36, N(27.7), P0+0.6), ('PL', 19.75, 52.12, N(30.3), P0+0.6), ('PL', 24.1, 49.97, N(31.1), P0+0.6), ('PL', 18.86, 54.68, N(31.8), P0+0.6),
          ('PL', 21.0, 52.245, D15(29.6), D15(38.0)), ('DE', 21.27, 52.31, D15(31.4), D15(38.0)), ('DE', 20.78, 52.17, D15(35.6), D15(38.0)),
          ('PL', 19.75, 52.25, D15(44.4), D15(52.4)), ('DE', 19.5, 52.62, D15(47.0), D15(52.4)), ('DE', 18.95, 52.26, D15(47.6), D15(52.4)), ('DE', 19.62, 51.97, D15(48.2), D15(52.4)),
          ('PL', 21.0, 52.245, D16(18.6), D16(20.6)), ('PL', 20.45, 52.36, D16(34.2), D16(36.8)),
          ('RO', 25.36, 48.14, D17(37.8), D17(40.6)), ('DE', 23.66, 52.15, D17(46.8), D17(50.8)),
          ('PL', 24.70, 59.465, D18(7.6), D18(38.6)), ('EE', 24.82, 59.40, D18(24.6), D18(31.4)),
          ('PL', 18.47, 54.588, D19(20.0), D19(33.6)), ('SU', 25.3, 54.74, D19(54.6), D19(56.2)),
          ('DE', 23.92, 49.79, D19(58.0), D19(62.6)), ('SU', 24.16, 49.89, D19(61.0), D19(62.6)),
          ('DE', 23.92, 49.79, D20(4.6), D20(13.6)), ('SU', 24.16, 49.89, D20(5.2), D20(18.2)), ('PL', 23.42, 50.52, D20(19.0), D20(29.2)),
          ('PL', 23.83, 53.74, D20(35.0), D20(43.6))]
# Beschriftungen mit Zeitfenster (Text, lon, lat, Größe, an, aus); auch auf dem Globus
TLAB = [('PRAGA', 21.07, 52.27, 22, D15(32.0), D15(38.0)), ('ARMEE POSEN', 19.35, 52.08, 20, D15(45.2), D15(52.4)),
        ('ARMEE POMMERELLEN', 19.8, 52.42, 20, D15(45.6), D15(52.4)), ('WALD VON KAMPINOS', 20.5, 52.36, 20, D16(34.2), D16(36.8)),
        ('WALD VON KAMPINOS', 20.5, 52.36, 20, D19(44.0), D19(53.4)), ('TSCHEREMOSCH', 25.36, 48.36, 18, D17(36.4), D17(40.6)),
        ('ZITADELLE', 23.655, 52.07, 20, D17(42.0), D17(50.6)), ('MONGOLEI', 105.0, 47.0, 26, D15(12.8), D15(26.4)),
        ('MANDSCHUKUO', 125.0, 46.0, 26, D15(12.8), D15(26.4)), ('JAPAN', 138.5, 37.5, 24, D15(8.8), D15(26.4)),
        ('GOTLAND', 18.5, 57.45, 22, D18(51.6), D18(58.4)), ('ÖRESUND', 12.9, 55.75, 18, D18(56.6), D18(61.6)),
        ('OXHÖFTER KÄMPE', 18.43, 54.615, 20, D19(20.0), D19(36.2)), ('ARTUSHOF', 18.655, 54.335, 18, D19(6.0), D19(11.6)),
        ('MEMEL', 23.95, 53.615, 18, D20(34.6), D20(43.6))]
# Flüsse (Natural Earth): Name -> Linien; Glühen (an, aus); Beschriftung
RIV = json.load(open(os.path.join(HERE, '..', 'w2', 'rivers_w2.json')))
RGLOW = {'WEICHSEL': [(D15(33.6), D15(36.0))], 'BZURA': [(N(30.2), N(31.4)), (D15(38.2), D15(40.6)), (D16(26.6), D16(29.0)), (D19(36.6), D19(38.4))],
         'BUG': [(D17(40.6), D17(42.6))]}
RLAB = {'WEICHSEL': (19.0, 53.25), 'SAN': (22.3, 50.35), 'NAREW': (22.05, 53.13), 'BZURA': (19.95, 52.035), 'BUG': (24.0, 51.55)}
def rglow(n, t):
    return max([float(ss(t, a-0.1, a+0.4)*(1-ss(t, b, b+0.8))) for a, b in RGLOW.get(n, [])] + [0])
# ---------------------------------------------------------------- Flaggen-Pins
FLP = {k: Image.open(f'{WK}/flagpng/{v}.png').convert('RGB') for k, v in
       {'DE': 'Flag_of_Germany_(1935–1945)', 'PL': 'Flag_of_Poland', 'GB': 'Flag_of_the_United_Kingdom', 'IT': 'Flag_of_Italy_(1861–1946)',
        'SU': 'Flag_of_the_Soviet_Union_(1936–1955)', 'FR': 'Flag_of_France', 'SK': 'Flag_of_Slovakia_(1939–1945)',
        'EE': 'Flag_of_Estonia', 'RO': 'Flag_of_Romania'}.items()}
def _soft_blur(im, cx, cy, d):
    # Symbol im Flaggenbild weich abdecken: kleiner Kreis, weich auslaufend
    a = np.array(im).astype(np.float32); h, w = a.shape[:2]; r = d*h/2
    b = cv2.GaussianBlur(a, (0, 0), r*0.45)
    yy, xx = np.mgrid[0:h, 0:w]; dist = np.hypot(xx - cx*w, yy - cy*h)
    m = np.clip((r*1.08 - dist)/(r*0.35), 0, 1)[..., None]
    return Image.fromarray((a*(1-m) + b*m).clip(0, 255).astype(np.uint8))
FLP['DE'] = _soft_blur(FLP['DE'], 0.45, 0.50, 0.80)
def _us_flag():
    # USA 1939: 13 Streifen, 48 Sterne (6 x 8)
    w, h = 760, 400; im = Image.new('RGB', (w, h), (255, 255, 255)); d = ImageDraw.Draw(im)
    for i in range(13):
        if i % 2 == 0: d.rectangle([0, round(i*h/13), w, round((i+1)*h/13)], fill=(178, 34, 52))
    cw, ch = int(w*0.4), round(7*h/13); d.rectangle([0, 0, cw, ch], fill=(60, 59, 110))
    for r in range(6):
        for c in range(8):
            cx, cy = (c+0.5)*cw/8, (r+0.5)*ch/6; R = ch/6*0.36
            pts = [(cx + (R if j % 2 == 0 else R*0.4)*math.sin(j*math.pi/5), cy - (R if j % 2 == 0 else R*0.4)*math.cos(j*math.pi/5)) for j in range(10)]
            d.polygon(pts, fill=(255, 255, 255))
    return im
FLP['US'] = _us_flag()
FLP['WF'] = Image.new('RGB', (300, 186), (236, 236, 232))
def white_flag_sprite():
    # weiße Fahne an einer Stange (Fuß der Stange = Ankerpunkt unten Mitte)
    k = 4; Wd, Hd = 120*k, 150*k
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    px = 40*k
    top = [(px + i*k, 12*k + 5*k*math.sin(i/62*2*math.pi)) for i in range(0, 64, 2)]
    bot = [(px + i*k, 62*k + 5*k*math.sin(i/62*2*math.pi + 0.4)) for i in range(62, -2, -2)]
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x+4*k, y+6*k) for x, y in top+bot], fill=(0, 0, 0, 150))
    sh = sh.filter(ImageFilter.GaussianBlur(4*k)); im.alpha_composite(sh); d = ImageDraw.Draw(im)
    d.polygon(top+bot, fill=(238, 238, 232, 255), outline=(40, 40, 44, 255), width=2*k)
    for i in range(8, 60, 14):   # Faltenschatten
        x = px + i*k; d.line([(x, 14*k + 5*k*math.sin(i/62*2*math.pi)), (x, 60*k + 5*k*math.sin(i/62*2*math.pi+0.4))], fill=(200, 200, 196, 255), width=5*k)
    d.rectangle([px-3*k, 6*k, px+3*k, 146*k], fill=(70, 62, 54, 255), outline=(25, 22, 20, 255), width=k)
    d.ellipse([px-5*k, 2*k, px+5*k, 12*k], fill=(90, 82, 70, 255))
    im = im.resize((Wd//k*2, Hd//k*2), Image.LANCZOS)
    a = np.array(im).astype(np.float32)/255; a[..., :3] *= a[..., 3:4]
    return a
WF_SPR = white_flag_sprite()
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
def _ca_flag():
    # Kanada 1939: Red Ensign (rot, Union Jack im Obereck, Wappenschild von 1921 vereinfacht)
    w, h = 760, 380; im = Image.new('RGB', (w, h), (196, 30, 40)); d = ImageDraw.Draw(im)
    uj = FLP['GB'].resize((w//2, h//2), Image.LANCZOS); im.paste(uj, (0, 0))
    cx, cy, sw, sh_ = int(w*0.74), int(h*0.52), 120, 150
    shield = [(cx-sw/2, cy-sh_/2), (cx+sw/2, cy-sh_/2), (cx+sw/2, cy+sh_*0.12), (cx, cy+sh_/2), (cx-sw/2, cy+sh_*0.12)]
    d.polygon(shield, fill=(236, 232, 222), outline=(40, 30, 30))
    q = [(196, 30, 40), (226, 190, 60), (40, 60, 140), (40, 60, 140)]
    for i in range(4):
        x0 = cx - sw/2 + (i % 2)*sw/2; y0 = cy - sh_/2 + (i//2)*sh_*0.3
        d.rectangle([x0+3, y0+3, x0+sw/2-3, y0+sh_*0.3-3], fill=q[i])
    for j in (-1, 0, 1):
        lx, ly = cx + j*22, cy + sh_*0.2 - abs(j)*4
        d.polygon([(lx, ly-16), (lx+10, ly-2), (lx+5, ly+12), (lx-5, ly+12), (lx-10, ly-2)], fill=(40, 110, 50))
    return im
FLP['CA'] = _ca_flag()
PINS['CA'] = pin_sprite('CA')
# Flaggen an Hauptstädten, nur wenn das Land im Text handelt
def _jp_flag():
    w, h = 600, 400; im = Image.new('RGB', (w, h), (245, 245, 242)); d = ImageDraw.Draw(im)
    r = h*0.3; d.ellipse([w/2-r, h/2-r, w/2+r, h/2+r], fill=(188, 0, 45)); return im
FLP['JP'] = _jp_flag()
PINS['JP'] = pin_sprite('JP')
# Flaggen bei Nennung (Land, lon, lat, an, aus)
FLAGS = [('SU', 37.62, 56.55, N(0.4), N(6.4)),
         ('SU', 36.9, 56.6, D15(7.8), D15(11.4)), ('JP', 38.4, 56.6, D15(9.6), D15(11.4)),
         ('SU', 114.6, 48.6, D15(13.4), D15(26.2)), ('JP', 121.6, 47.6, D15(13.6), D15(26.2)),
         ('WF', 20.90, 52.215, D16(5.0), D16(11.6)),
         ('SU', 28.6, 54.4, D17(4.4), D17(22.0)), ('DE', 15.5, 52.6, D17(15.2), D17(18.0)),
         ('DE', 13.4, 53.4, D18(64.6), D18(77.8)), ('SU', 37.62, 56.55, D18(65.4), D18(77.8)),
         ('RO', 26.1, 45.1, D21(37.4), D21(40.6))]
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
    for j, (txt, col, bg) in enumerate([('DEUTSCHE INTERESSENSPHÄRE', (204, 214, 229), (168, 58, 70)), ('SOWJETISCHE INTERESSENSPHÄRE', (62, 18, 66), (168, 58, 70))]):
        y = y0 + (20 + j*38)*k; sx = x0+22*k
        sw = Image.new('RGBA', (34*k, 24*k), bg+(255,)); sd = ImageDraw.Draw(sw)
        for q in range(-30*k, 60*k, 9*k): sd.line([(q, 24*k), (q+24*k, 0)], fill=col+(255,), width=3*k)
        im.paste(sw, (sx, y)); d.rectangle([sx, y, sx+34*k, y+24*k], outline=(205, 208, 212, 255), width=1*k)
        d.text((sx+50*k, y+12*k), txt, font=font(20*k), fill=WHITE+(255,), anchor='lm')
    a = np.array(im.resize((im.width//2, im.height//2), Image.LANCZOS)).astype(np.float32)/255
    a[..., :3] *= a[..., 3:4]
    return a
GB_ = (62, 88, 128); DOC = (92, 104, 116); SU_ = (112, 26, 34)
L, R = 450, 1460
def C(lines, w, acc=None): return card(lines, w) if acc is None else card(lines, w, accent=acc)
CARDS = [
 # ---- Intro
 (N(0.6), N(6.2), R, 880, C([('MOSKAU, 17. SEPTEMBER 1939', 26, WHITE), ('3 UHR MORGENS', 21, GREY)], 460, SU_)),
 (N(6.6), N(12.6), L, 880, C([('WACLAW GRZYBOWSKI', 28, WHITE), ('POLNISCHER BOTSCHAFTER IN MOSKAU', 21, GREY)], 500)),
 (N(12.9), N(16.4), L, 220, C([('WLADIMIR POTJOMKIN', 26, WHITE), ('STELLV. VOLKSKOMMISSAR DES ÄUSSEREN', 20, GREY)], 520, SU_)),
 (N(23.5), N(25.6), L, 880, C([('GRZYBOWSKI WEIST DIE NOTE ZURÜCK', 24, WHITE)], 520)),
 (N(25.9), N(32.8), L, 880, C([('POLEN KÄMPFT NOCH', 28, WHITE), ('WARSCHAU, BZURA, LEMBERG, HELA', 21, GREY)], 480)),
 (N(33.2), N(37.6), L, 880, C([('DIE ROTE ARMEE', 28, WHITE), ('AUF DER GANZEN LÄNGE DER OSTGRENZE', 20, GREY)], 520, SU_)),
 # ---- Tag 15
 (D15(7.8), D15(11.4), L, 880, C([('WAFFENSTILLSTAND', 28, WHITE), ('SOWJETUNION UND JAPAN, MOSKAU', 21, GREY)], 480, SU_)),
 (D15(13.0), D15(17.6), R, 880, C([('CHALCHIN GOL', 28, WHITE), ('KÄMPFE SEIT MAI 1939', 21, GREY)], 420, SU_)),
 (D15(19.6), D15(23.8), R, 880, C([('GEORGI SCHUKOW', 28, WHITE), ('KOMMANDEUR DER ROTEN ARMEE', 21, GREY)], 460, SU_)),
 (D15(24.0), D15(26.4), R, 880, C([('WAFFENRUHE AB 16. SEPTEMBER', 26, WHITE)], 480, SU_)),
 (D15(32.3), D15(35.2), R, 880, C([('PRAGA', 28, WHITE), ('RECHTES WEICHSELUFER', 21, GREY)], 380)),
 (D15(35.4), D15(37.8), R, 880, C([('WARSCHAU VON BEIDEN SEITEN BEDROHT', 24, WHITE)], 520)),
 (D15(39.6), D15(44.0), R, 880, C([('BZURA: DAS BLATT WENDET SICH', 26, WHITE)], 480)),
 (D15(44.2), D15(51.8), R, 880, C([('ARMEEN POSEN UND POMMERELLEN', 26, WHITE), ('VON DREI SEITEN EINGEKREIST', 21, GREY)], 500)),
 # ---- Tag 16
 (D16(7.8), D16(12.0), L, 880, C([('AUFFORDERUNG ZUR KAPITULATION', 26, WHITE), ('16. SEPTEMBER 1939', 21, GREY)], 500, DOC)),
 (D16(12.2), D16(18.0), L, 880, C([('ZIVILISTEN DÜRFEN DIE STADT VERLASSEN', 23, WHITE), ('DANACH: MILITÄRISCHES ZIEL', 21, GREY)], 540, DOC)),
 (D16(18.6), D16(20.4), L, 880, C([('ABGELEHNT', 32, WHITE)], 340)),
 (D16(23.4), D16(29.0), R, 880, C([('STURZKAMPFFLUGZEUGE', 26, WHITE), ('ANGRIFFE AN DEN BZURA-ÜBERGÄNGEN', 20, GREY)], 500, DOC)),
 (D16(29.6), D16(36.4), R, 880, C([('DURCHBRUCH NACH OSTEN', 26, WHITE), ('KAVALLERIE UND ZWEI INFANTERIEDIVISIONEN', 19, GREY)], 540)),
 # ---- Tag 17
 (D17(4.4), D17(11.0), R, 880, C([('17. SEPTEMBER 1939', 30, WHITE), ('DIE ROTE ARMEE MARSCHIERT EIN', 22, GREY)], 500, SU_)),
 (D17(12.0), D17(15.0), R, 880, C([('AN DER GRENZE', 26, WHITE), ('NUR DER POLNISCHE GRENZSCHUTZ', 21, GREY)], 460)),
 (D17(18.2), D17(22.2), R, 880, C([('BEGRÜNDUNG AUS MOSKAU', 26, WHITE), ('„HILFE“ FÜR UKRAINER UND WEISSRUSSEN', 20, GREY)], 520, SU_)),
 (D17(22.6), D17(25.0), R, 880, C([('MARSCHALL RYDZ-SMIGLY', 26, WHITE), ('OBERBEFEHLSHABER', 21, GREY)], 440)),
 (D17(25.2), D17(31.2), R, 880, C([('RÜCKZUG NACH RUMÄNIEN UND UNGARN', 24, WHITE), ('GEGEN DIE SOWJETS NUR IM NOTFALL KÄMPFEN', 19, GREY)], 540)),
 (D17(32.0), D17(38.0), L, 880, C([('PRÄSIDENT, REGIERUNG, OBERBEFEHL', 24, WHITE), ('ÜBER DIE BRÜCKE BEI KUTY', 21, GREY)], 520)),
 (D17(38.4), D17(40.4), L, 880, C([('IN RUMÄNIEN INTERNIERT', 28, WHITE)], 440)),
 (D17(44.6), D17(50.0), L, 880, C([('ZITADELLE BREST-LITOWSK', 26, WHITE), ('XIX. ARMEEKORPS, GENERAL GUDERIAN', 20, GREY)], 500, DOC)),
 (D17(54.4), D17(58.6), L, 880, C([('U 29', 30, WHITE), ('KAPITÄNLEUTNANT OTTO SCHUHART', 21, GREY)], 440, DOC)),
 (D17(58.8), D17(61.0), L, 880, C([('HMS COURAGEOUS', 28, WHITE), ('FLUGZEUGTRÄGER', 21, GREY)], 400, GB_)),
 (D17(63.4), D17(65.3), L, 880, C([('MEHR ALS 500 TOTE', 30, WHITE)], 420, GB_)),
 (D17(65.4), D17(69.4), L, 880, C([('ERSTES VERLORENES', 26, WHITE), ('BRITISCHES KRIEGSSCHIFF', 26, WHITE)], 440, GB_)),
 # ---- Tag 18
 (D18(7.4), D18(8.6), L, 880, C([('ORP ORZEL', 30, WHITE), ('POLNISCHES U-BOOT', 21, GREY)], 400)),
 (D18(15.8), D18(18.4), L, 880, C([('SEIT KRIEGSBEGINN IN DER OSTSEE', 24, WHITE)], 480)),
 (D18(18.6), D18(24.2), L, 880, C([('KOMMANDANT ERKRANKT', 26, WHITE), ('EINLAUFEN IN TALLINN, 15. SEPTEMBER', 20, GREY)], 500)),
 (D18(24.6), D18(27.2), L, 880, C([('ESTLAND INTERNIERT DAS BOOT', 26, WHITE), ('AUF DEUTSCHEN DRUCK', 21, GREY)], 480)),
 (D18(27.4), D18(31.6), L, 880, C([('SEEKARTEN VON BORD GEHOLT', 26, WHITE), ('ENTWAFFNUNG BEGINNT', 21, GREY)], 460)),
 (D18(37.8), D18(42.4), L, 880, C([('NACHT ZUM 18. SEPTEMBER', 26, WHITE), ('FLUCHT, ZWEI WACHEN AN BORD', 21, GREY)], 480)),
 (D18(42.9), D18(48.8), L, 880, C([('OHNE SEEKARTEN', 28, WHITE), ('KÜSTEN AUS DEM GEDÄCHTNIS GEZEICHNET', 20, GREY)], 500)),
 (D18(49.4), D18(54.2), L, 880, C([('GOTLAND', 28, WHITE), ('DIE ESTNISCHEN WACHEN GEHEN AN LAND', 20, GREY)], 500)),
 (D18(54.4), D18(58.2), L, 880, C([('WOCHENLANG IN DER OSTSEE', 26, WHITE)], 440)),
 (D18(58.6), D18(61.4), L, 880, C([('14. OKTOBER 1939', 28, WHITE), ('ANKUNFT IN SCHOTTLAND', 21, GREY)], 420, GB_)),
 (D18(78.4), D18(85.4), L, 880, C([('WILNA', 30, WHITE), ('VERTEIDIGT VON FREIWILLIGEN UND SCHÜLERN', 19, GREY)], 520)),
 # ---- Tag 19
 (D19(4.4), D19(11.4), L, 880, C([('HITLER IN DANZIG', 28, WHITE), ('ARTUSHOF, 19. SEPTEMBER 1939', 21, GREY)], 480, DOC)),
 (D19(12.2), D19(18.2), L, 880, C([('DROHUNG AN', 24, WHITE), ('GROSSBRITANNIEN UND FRANKREICH', 24, WHITE)], 500, DOC)),
 (D19(19.6), D19(24.2), L, 880, C([('OXHÖFTER KÄMPE', 28, WHITE), ('LETZTER KAMPFTAG', 21, GREY)], 420)),
 (D19(24.3), D19(29.0), L, 880, C([('ZEHN TAGE GEHALTEN', 26, WHITE), ('MARINESOLDATEN UND RESERVISTEN', 21, GREY)], 480)),
 (D19(31.4), D19(36.2), L, 880, C([('OBERST STANISLAW DABEK', 26, WHITE), ('1892 BIS 1939', 21, GREY)], 460)),
 (D19(36.8), D19(43.0), L, 880, C([('KESSEL AN DER BZURA', 26, WHITE), ('DIE MEISTEN GEHEN IN GEFANGENSCHAFT', 20, GREY)], 520)),
 (D19(44.0), D19(49.6), R, 880, C([('WOLKA WEGLOWA', 28, WHITE), ('ULANEN BRECHEN NACH WARSCHAU DURCH', 20, GREY)], 520)),
 (D19(50.2), D19(53.4), R, 880, C([('GENERAL KUTRZEBA', 26, WHITE), ('ERREICHT WARSCHAU', 21, GREY)], 420)),
 (D19(53.6), D19(55.6), R, 880, C([('WILNA FÄLLT', 30, WHITE)], 360, SU_)),
 (D19(57.6), D19(61.8), L, 880, C([('LEMBERG', 28, WHITE), ('VON WESTEN UND VON OSTEN', 21, GREY)], 420)),
 # ---- Tag 20
 (D20(4.4), D20(10.4), L, 880, C([('ZWEI ARMEEN VOR LEMBERG', 26, WHITE), ('ÜBER DIE STADT IST LÄNGST ENTSCHIEDEN', 20, GREY)], 520)),
 (D20(10.8), D20(15.0), L, 880, C([('RÜCKZUG AUF DIE VEREINBARTE LINIE', 24, WHITE), ('BEFEHL DER DEUTSCHEN FÜHRUNG', 21, GREY)], 520, DOC)),
 (D20(15.2), D20(17.8), L, 880, C([('LEMBERG: DEN SOWJETS VERSPROCHEN', 24, WHITE)], 500, SU_)),
 (D20(20.4), D20(24.0), L, 880, C([('ARMEEN KRAKAU UND LUBLIN', 26, WHITE), ('DURCHBRUCHSVERSUCHE NACH SÜDOSTEN', 20, GREY)], 520)),
 (D20(24.1), D20(26.8), L, 880, C([('KEINE MUNITION, KEIN TREIBSTOFF', 24, WHITE)], 480)),
 (D20(27.0), D20(30.0), L, 880, C([('GENERAL TADEUSZ PISKOR', 26, WHITE), ('UNTERSCHREIBT DIE KAPITULATION', 21, GREY)], 480)),
 (D20(34.2), D20(39.6), L, 880, C([('GRODNO AN DER MEMEL', 26, WHITE), ('KAMPF GEGEN DIE ROTE ARMEE', 21, GREY)], 460)),
 (D20(39.8), D20(43.4), L, 880, C([('SOLDATEN, POLIZISTEN', 24, WHITE), ('SCHÜLER UND PFADFINDER', 24, WHITE)], 440)),
 # ---- Tag 21
 (D21(9.6), D21(12.2), L, 880, C([('REINHARD HEYDRICH', 28, WHITE), ('CHEF DER SICHERHEITSPOLIZEI', 21, GREY)], 460, DOC)),
 (D21(29.8), D21(34.4), L, 880, C([('BUKAREST', 28, WHITE), ('ANSCHLAG DER EISERNEN GARDE', 21, GREY)], 440)),
 (D21(34.8), D21(40.4), L, 880, C([('ARMAND CALINESCU', 26, WHITE), ('RUMÄNISCHER MINISTERPRÄSIDENT, ERMORDET', 19, GREY)], 520)),
 (D21(42.2), D21(45.2), R, 880, C([('KURZE WAFFENRUHE', 26, WHITE), ('VOR WARSCHAU', 21, GREY)], 400)),
 (D21(45.4), D21(50.8), R, 880, C([('AUSLÄNDER VERLASSEN DIE STADT', 24, WHITE), ('MIT DEM ZUG ÜBER OSTPREUSSEN', 21, GREY)], 500)),
 (D21(66.6), D21(69.4), R, 880, C([('GRODNO KÄMPFT WEITER', 26, WHITE)], 420)),
 (D21(69.6), D21(72.4), R, 880, C([('WARSCHAU EINGESCHLOSSEN', 26, WHITE)], 440)),
 (D21(72.6), D21(78.4), R, 880, C([('ZWISCHEN ZWEI ARMEEN', 26, WHITE), ('DIE LINIE IST SCHON GEZOGEN', 21, GREY)], 460)),
 (D21(78.6), ENDZ+0.4, R, 880, C([('WIE LANGE HÄLT WARSCHAU?', 28, WHITE)], 460)),
]
# ---------------------------------------------------------------- Archivbilder und -filme (groß, kurze Bildunterschrift)
def load_clip(name):
    a = np.memmap(f'{ARCH}/{name}.raw', np.uint8, mode='r')     # memmap: Prozesse teilen sich den Seitencache
    return a.reshape(-1, 540, 720)
def load_photo(fn, crop=None):
    im = cv2.cvtColor(cv2.imread(f'{MED}/{fn}'), cv2.COLOR_BGR2RGB).astype(np.float32)/255
    if crop:
        h, w = im.shape[:2]; x0, y0, x1, y1 = crop; im = im[int(y0*h):int(y1*h), int(x0*w):int(x1*w)]
    g = im.mean(axis=2)
    lo, hi = np.percentile(g, 1), np.percentile(g, 99.5)
    g = np.clip((g-lo)/(hi-lo+1e-6), 0, 1)
    return np.stack([g*0.985+0.01, g*0.975+0.012, g*0.95+0.02], -1).astype(np.float32)
# (an, aus, Art, Quelle, Bildunterschrift, x, y, Höhe des Bildes, Zuschnitt)
# (an, aus, Art, Quelle, Bildunterschrift, Ort/Seite, y, Höhe des Bildes, Zuschnitt); Art 'full' = Foto bildfüllend
MH = 560; PH = 600
MEDIA = [
 # ---- Intro
 (N(6.8), N(12.6), 'photo', 'p_grzyb.jpg', 'WACLAW GRZYBOWSKI', 'R', 0.46, PH, None),
 # ---- Tag 15
 (D15(17.8), D15(23.6), 'photo', 'p_khalkhin.jpg', 'CHALCHIN GOL, SOMMER 1939', 'L', 0.46, PH, None),
 (D15(29.6), D15(34.4), 'clip', 'warburn', 'RAUCH ÜBER WARSCHAU, SEPTEMBER 1939', 'L', 0.46, MH, None),
 # ---- Tag 16
 (D16(12.4), D16(18.4), 'clip', 'sg_bridge', 'WARSCHAU, SEPTEMBER 1939', 'L', 0.46, MH, None),
 (D16(23.6), D16(29.2), 'clip', 'bzbomb', 'DEUTSCHER LUFTANGRIFF, SEPTEMBER 1939', 'L', 0.46, MH, None),
 # ---- Tag 17
 (D17(12.0), D17(17.6), 'clip', 'sutank', 'SOWJETISCHE PANZER, SEPTEMBER 1939', 'L', 0.46, MH, None),
 (D17(22.6), D17(31.0), 'photo', 'p_rydz.jpg', 'MARSCHALL EDWARD RYDZ-SMIGLY', 'L', 0.46, PH, None),
 (D17(50.8), D17(58.6), 'clip', 'u29_in', 'U 29 LÄUFT IN WILHELMSHAVEN EIN, SEPTEMBER 1939', 'R', 0.46, MH, None),
 (D17(58.8), D17(64.0), 'clip', 'cour_air', 'HMS COURAGEOUS AUS DER LUFT', 'R', 0.46, MH, None),
 (D17(64.1), D17(66.0), 'photo', 'p_cour_sink.jpg', 'DIE COURAGEOUS SINKT, 17. SEPTEMBER 1939', 'R', 0.46, PH, None),
 # ---- Tag 18
 (D18(8.6), D18(15.6), 'full', 'p_orzel1.jpg', 'ORP ORZEL, 1939', None, 0.5, 0, None),
 (D18(15.8), D18(24.2), 'photo', 'p_orzel2.jpg', 'ORP ORZEL IN GDYNIA', 'R', 0.46, PH, None),
 (D18(33.4), D18(37.6), 'photo', 'p_grudz.jpg', 'KAPITÄNLEUTNANT JAN GRUDZINSKI', 'R', 0.46, PH, None),
 (D18(79.6), D18(85.4), 'clip', 'sutank', 'SOWJETISCHE PANZER, SEPTEMBER 1939', 'R', 0.46, MH, None),
 # ---- Tag 19
 (D19(4.4), D19(8.0), 'clip', 'danzig', 'DANZIG, SEPTEMBER 1939', 'R', 0.46, MH, None),
 (D19(19.6), D19(24.2), 'clip', 'oks1', 'BESCHUSS DER KÜSTE BEI GDYNIA', 'R', 0.46, MH, None),
 (D19(24.3), D19(29.2), 'clip', 'oks2', 'RAUCH ÜBER GDYNIA', 'R', 0.46, MH, None),
 (D19(31.4), D19(36.2), 'photo', 'p_dabek.jpg', 'OBERST STANISLAW DABEK', 'R', 0.46, PH, None),
 (D19(37.0), D19(42.8), 'clip', 'wreck2', 'ZURÜCKGELASSENES POLNISCHES GERÄT', 'R', 0.46, MH, None),
 # ---- Tag 20
 (D20(26.4), D20(30.4), 'photo', 'p_piskor.jpg', 'GENERAL TADEUSZ PISKOR', 'R', 0.46, PH, None),
 (D20(30.6), D20(33.8), 'clip', 'pow474', 'POLNISCHE KRIEGSGEFANGENE', 'R', 0.46, MH, None),
 # ---- Tag 21
 (D21(15.6), D21(22.0), 'clip', 'zwang', 'ZWANGSARBEIT IM BESETZTEN POLEN, 1939', 'L', 0.40, MH, None),
 (D21(34.8), D21(40.4), 'photo', 'p_calin.jpg', 'ARMAND CALINESCU', 'R', 0.46, PH, None),
 (D21(51.0), D21(54.4), 'clip', 'bryan', 'JULIEN BRYAN', 'L', 0.46, MH, None),
 (D21(54.6), D21(58.8), 'clip', 'sg_night', 'FILM: JULIEN BRYAN, WARSCHAU 1939', 'L', 0.46, MH, None),
 (D21(59.0), D21(65.6), 'clip', 'sg_faces', 'FILM: JULIEN BRYAN, WARSCHAU 1939', 'L', 0.46, MH, None),
]
MEDIA = [m for m in MEDIA if m[2] == 'clip' or os.path.exists(f'{MED}/{m[3]}')]   # fehlende Fotos überspringen
CLIPS = {m[3]: load_clip(m[3]) for m in MEDIA if m[2] == 'clip'}
_side = {}
def media_x(i, a0, a1, g):
    """Bildposition (fx, fy): Ort, aktive Pfeile, Tafeln und Datum bleiben frei"""
    if i in _side: return _side[i]
    if len(g) == 3: _side[i] = ({'L': 0.265, 'R': 0.735}[g[2]], 0.50); return _side[i]
    def sxy(t, lo, la):
        lon, lat, skm = cam_at(t); k = 111.32/skm
        return W/2 + (lo-lon)*math.cos(math.radians(lat))*k, H/2 - (la-lat)*k
    ts = [a0 + (a1-a0)*u for u in (0.15, 0.5, 0.85)]
    pts = []                                  # (x, y, Gewicht)
    for t in ts:
        x, y = sxy(t, *g); pts.append((x, y, 60.0))
        for ap, w, b0, b1, r0, r1, st in ARROWS:
            if b0 - 1.0 < t < r1 + 0.5:
                Q = catmull(list(ap), 8)
                for q in Q: x, y = sxy(t, *q); pts.append((x, y, 6.0))
        # sichtbare Städte und genannte Länder nicht verdecken
        for n, (lo, la) in CITY.items():
            if cvis(n, t) > 0:
                x, y = sxy(t, lo, la); wt = 14.0 + (30.0 if glow_at(n, t) > 0 else 0)
                pts.append((x, y, wt)); pts.append((x + 70, y, wt*0.6))
        fw_, _ = focus_at(t)
        for k_ in fw_:
            if k_ in LAB: x, y = sxy(t, LAB[k_][1], LAB[k_][2]); pts.append((x, y, 20.0))
    rects = [(W-520, 0, W, 150)] + [(cx-300, cy-90, cx+300, cy+90) for c0, c1, cx, cy, _ in CARDS if c0 < a1 and c1 > a0]
    pw, ph = MH*720/540 + 60, MH + 110
    best = None
    for fx in (0.265, 0.735, 0.22, 0.78):
        for fy in (0.50, 0.42, 0.58):
            x0, y0 = W*fx - pw/2, H*fy - ph/2 + 20; x1, y1 = x0 + pw, y0 + ph
            sc = sum(wt for x, y, wt in pts if x0-30 < x < x1+30 and y0-30 < y < y1+30)
            sc += sum(8 for r in rects if not (r[2] < x0 or r[0] > x1 or r[3] < y0 or r[1] > y1))
            sc += abs(fy-0.5)*6 + (0.6 if fx in (0.22, 0.78) else 0)
            if best is None or sc < best[0]: best = (sc, fx, fy)
    _side[i] = best[1:]
    return _side[i]
PHOTOS = {}
for m in MEDIA:
    if m[2] in ('photo', 'full'): PHOTOS[m[3]] = load_photo(m[3], m[8])
def cap_text(d, xy, txt, f, fill, anchor):
    """Text mit Ń-Ersatz (Schrift hat kein Ń)"""
    nm = txt.replace('Ń', 'N'); d.text(xy, nm, font=f, fill=fill, anchor=anchor)
    if 'Ń' in txt:
        tw = f.getlength(nm); x0 = xy[0] - tw/2 if anchor[0] == 'm' else xy[0]
        i = txt.index('Ń'); ax = x0 + f.getlength(nm[:i]) + f.getlength('N')/2
        d.text((ax + f.size*0.08, xy[1] - f.size*0.78), '´', font=f, fill=fill, anchor='mm')
_mfr = {}
def media_frame(key, cw, ch, cap):
    """Rahmen + Bildunterschrift (RGBA vormultipliziert), Inhaltsfeld bei (p, p)"""
    if key in _mfr: return _mfr[key]
    k = 2; p = 14; capH = 66; sh = 30
    Wf, Hf = cw + 2*p, ch + p + capH
    im = Image.new('RGBA', ((Wf+2*sh)*k, (Hf+2*sh)*k), (0, 0, 0, 0))
    s_ = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(s_).rectangle([(sh+6)*k, (sh+10)*k, (sh+Wf+6)*k, (sh+Hf+10)*k], fill=(0, 0, 0, 200))
    im.alpha_composite(s_.filter(ImageFilter.GaussianBlur(14*k)))
    d = ImageDraw.Draw(im)
    d.rectangle([sh*k, sh*k, (sh+Wf)*k, (sh+Hf)*k], fill=(14, 15, 18, 250), outline=(196, 198, 202, 255), width=2*k)
    cap_text(d, ((sh+Wf/2)*k, (sh+p+ch+capH/2+2)*k), cap, font(29*k), WHITE+(255,), 'mm')
    a = np.array(im.resize((im.width//k, im.height//k), Image.LANCZOS)).astype(np.float32)/255
    a[..., :3] *= a[..., 3:4]
    _mfr[key] = (a, sh+p, sh+p)
    return _mfr[key]
def media_layer(img, t):
    for mi, (a0, a1, kind, src, cap, fx, fy, hh, crop) in enumerate(MEDIA):
        v = win(t, a0, a1, 0.45, 0.45)
        if v <= 0: continue
        if isinstance(fx, tuple): fx, fy = media_x(mi, a0, a1, fx)
        if isinstance(fx, str): fx = {'L': 0.265, 'R': 0.735}[fx]
        if kind == 'full':
            img = full_photo(img, t, a0, a1, src, cap, v); continue
        if kind == 'clip':
            clip = CLIPS[src]; rate = min(1.0, max(0.7, len(clip)/((a1-a0)*25)))
            i = min(int((t-a0)*25*rate), len(clip)-1)
            fr = clip[i].astype(np.float32)/255
            fr = np.clip((fr-0.5)*1.12+0.5 + 0.02*math.sin(t*37), 0, 1)
            content = np.stack([fr*0.98+0.01, fr*0.97+0.012, fr*0.94+0.02], -1)
            ch = hh; cw = int(round(ch*720/540))
            content = cv2.resize(content, (cw, ch), interpolation=cv2.INTER_LINEAR)
        else:
            ph = PHOTOS[src]; ch = hh; cw = int(round(ch*ph.shape[1]/ph.shape[0]))
            if cw > 1000: cw = 1000; ch = int(round(cw*ph.shape[0]/ph.shape[1]))
            # langsamer Zoom (Ken Burns), subpixelgenau
            z = 1.0 + 0.06*ease((t-a0)/(a1-a0))
            Hs, Ws = ph.shape[:2]; sc = cw/Ws*z
            M = np.float32([[sc, 0, cw/2 - sc*Ws/2], [0, sc, ch/2 - sc*Hs/2]])
            content = cv2.warpAffine(ph, M, (cw, ch), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        fa, ox, oy = media_frame((src, cw, ch), cw, ch, cap)
        a = fa.copy(); a[oy:oy+ch, ox:ox+cw, :3] = content; a[oy:oy+ch, ox:ox+cw, 3] = 1
        img = img*(1-0.28*v)
        e = ease(min(1, (t-a0)/0.5))
        blit(img, a, W*fx, H*fy, 0.95 + 0.05*e, 0, v, cache=False)
    return img
_fcap = {}
def full_photo(img, t, a0, a1, src, cap, v):
    """Foto bildfüllend (HD), langsamer Zoom, Bildunterschrift unten links"""
    ph = PHOTOS[src]; Hs, Ws = ph.shape[:2]
    z = 1.0 + 0.07*ease((t-a0)/(a1-a0))
    sc = max(W/Ws, H/Hs)*z
    M = np.float32([[sc, 0, W/2 - sc*Ws/2], [0, sc, H/2 - sc*Hs/2 - 10*ease((t-a0)/(a1-a0))]])
    content = cv2.warpAffine(ph, M, (W, H), flags=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    content = content*(1 - 0.55*np.clip((_by - (H-260))/260.0, 0, 1)[..., None]**1.5)
    img = img*(1-v) + content*v
    if cap not in _fcap:
        k = 2; im = Image.new('RGBA', (1200*k, 90*k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([0, 18*k, 7*k, 72*k], fill=(168, 58, 70, 255))
        cap_text(d, (26*k+2*k, 45*k+3*k), cap, font(34*k), (0, 0, 0, 160), 'lm'); cap_text(d, (26*k, 45*k), cap, font(34*k), WHITE+(255,), 'lm')
        a = np.array(im.resize((1200, 90), Image.LANCZOS)).astype(np.float32)/255; a[..., :3] *= a[..., 3:4]; _fcap[cap] = a
    a = _fcap[cap]; e = ease(min(1, (t-a0-0.3)/0.6))
    blit(img, a, 70 + 600 + (1-e)*-20, H - 92, 1.0, 0, v*e)
    return img
# Hinweis oben links (Holocaust-Abschnitt): klein, schlicht, halbtransparenter Grund
_warn = {}
def warn_layer(img, t):
    v = win(t, WARN0, WARN1, 0.8, 0.8)
    if v <= 0: return img
    if 'a' not in _warn:
        k = 2; f = ImageFont.truetype('/usr/share/fonts/opentype/inter/Inter-Medium.otf', 15*k)
        L1, L2 = 'Hinweis: Dieser Abschnitt behandelt', 'die Verfolgung der Juden im besetzten Polen.'
        w = int(max(f.getlength(L1), f.getlength(L2)) + 36*k); h = 66*k
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rectangle([0, 0, w-1, h-1], fill=(10, 11, 13, 150))
        d.text((18*k, 20*k), L1, font=f, fill=(214, 216, 220, 235), anchor='lm'); d.text((18*k, 46*k), L2, font=f, fill=(214, 216, 220, 235), anchor='lm')
        a = np.array(im.resize((w//k, h//k), Image.LANCZOS)).astype(np.float32)/255; a[..., :3] *= a[..., 3:4]; _warn['a'] = a
    a = _warn['a']
    blit(img, a, 40 + a.shape[1]/2, 40 + a.shape[0]/2, 1.0, 0, v*0.9)
    return img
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
    """Pfeilumriss; alles stetig (Kopfansatz exakt interpoliert, kein Springen zwischen Stützpunkten)"""
    acc = [0]
    for i in range(1, len(C)): acc.append(acc[-1]+math.hypot(C[i][0]-C[i-1][0], C[i][1]-C[i-1][1]))
    Ltot = acc[-1]*prog
    if Ltot < 4: return None
    D = [C[0]]
    for i in range(1, len(C)):
        if acc[i] <= Ltot: D.append(C[i])
        else:
            u = (Ltot-acc[i-1])/(acc[i]-acc[i-1]); D.append((C[i-1][0]+(C[i][0]-C[i-1][0])*u, C[i-1][1]+(C[i][1]-C[i-1][1])*u)); break
    acc = [0]
    for i in range(1, len(D)): acc.append(acc[-1]+math.hypot(D[i][0]-D[i-1][0], D[i][1]-D[i-1][1]))
    L = acc[-1]
    if L < 2: return None
    def at(sv):
        sv = min(max(sv, 0.0), L)
        j = max(1, min(len(D)-1, int(np.searchsorted(acc, sv))))
        seg = acc[j]-acc[j-1]; u = 0 if seg <= 1e-9 else (sv-acc[j-1])/seg
        return (D[j-1][0]+(D[j][0]-D[j-1][0])*u, D[j-1][1]+(D[j][1]-D[j-1][1])*u)
    hl = min(34*S, L*0.6); end = L-hl
    sv = [x for x in acc if x < end] + [end]
    left, right = [], []
    for s_ in sv:
        p = at(s_); q0 = at(s_-2*S); q1 = at(s_+2*S)
        a = math.atan2(q1[1]-q0[1], q1[0]-q0[0])
        ww = (w*0.35 + w*0.65*(s_/max(end, 1)))*S/2
        left.append((p[0]-math.sin(a)*ww, p[1]+math.cos(a)*ww)); right.append((p[0]+math.sin(a)*ww, p[1]-math.cos(a)*ww))
    base = at(end); tip = D[-1]; a = math.atan2(tip[1]-base[1], tip[0]-base[0]); B = w*1.25*S
    head = [(base[0]-math.sin(a)*B, base[1]+math.cos(a)*B), tip, (base[0]+math.sin(a)*B, base[1]-math.cos(a)*B)]
    return left + head + right[::-1]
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
# ---------------------------------------------------------------- Woche 2: neue Ebenen
def _vec_layer(items):
    """Pfeile mit cv2 (Subpixel, Kantenglättung) in 2x; Schatten in 1x. -> (rgb premult, alpha, schatten)"""
    S = 2
    rgb = np.zeros((H*S, W*S, 3), np.float32); al = np.zeros((H*S, W*S), np.float32); sh = np.zeros((H, W), np.float32)
    for poly, st in items:
        P = np.array(poly, np.float64)
        x0, y0 = np.floor(P.min(0)).astype(int) - 8; x1, y1 = np.ceil(P.max(0)).astype(int) + 8
        x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W*S, x1), min(H*S, y1)
        if x1 <= x0 or y1 <= y0: continue
        Pi = np.round((P - [x0, y0])*16).astype(np.int32)
        mf = np.zeros((y1-y0, x1-x0), np.float32); cv2.fillPoly(mf, [Pi], 1.0, cv2.LINE_AA, shift=4)
        ml = np.zeros_like(mf); cv2.polylines(ml, [Pi], True, 1.0, thickness=2*S, lineType=cv2.LINE_AA, shift=4)
        if st == 'plan': fc, fa, lc, la = np.array(WHITE)/255, 70/255, np.array(WHITE)/255, 235/255
        elif st == 'pl': fc, fa, lc, la = np.array((178, 52, 64))/255, 245/255, np.array((30, 30, 32))/255, 1.0
        elif st == 'su': fc, fa, lc, la = np.array((92, 18, 26))/255, 245/255, np.array((214, 168, 168))/255, 1.0
        else: fc, fa, lc, la = np.array(WHITE)/255, 245/255, np.array((30, 30, 32))/255, 1.0
        R = rgb[y0:y1, x0:x1]; A = al[y0:y1, x0:x1]
        for m, c in ((mf*fa, fc), (np.clip(ml, 0, 1)*la, lc)):
            R *= (1-m)[..., None]; R += m[..., None]*c; A *= (1-m); A += m
        Ps = np.round((P/S + [4, 6])*16).astype(np.int32)
        cv2.fillPoly(sh, [Ps], 120/255, cv2.LINE_AA, shift=4)
    return rgb, al, sh
def _dash_pts(dd, t):
    if dd['pts'] == 'PACT': return LINE_GEO
    P = dd['pts']
    if 'pts2' in dd:
        u = ease((t-dd['m0'])/(dd['m1']-dd['m0'])); P = [(a[0]+(b[0]-a[0])*u, a[1]+(b[1]-a[1])*u) for a, b in zip(P, dd['pts2'])]
    return catmull(list(P), 10) if len(P) < 20 else P
def draw_vec(img, t, scr, zoomk):
    """Pfeile + gestrichelte Linien (Front, Kessel, Westwall, Paktlinie) in 2x-Überlagerung"""
    items = []
    for pts, w, a0, a1, r0, r1, st in ARROWS:
        if t < a0 or t > r1: continue
        prog = ease((t-a0)/(a1-a0)) * (1-ease((t-r0)/(r1-r0)) if t > r0 else 1)
        if prog <= 0.01: continue
        items.append((pts, w, prog, st))
    dl = [dd for dd in DASH if dd['t0'] <= t <= dd['t1']]
    if not items and not dl: return img
    S = 2
    ws = min(1.6, max(0.55, zoomk))
    polys = []
    for pts, w, prog, st in items:
        Q = [tuple(v*S for v in scr(*p)) for p in pts]
        poly = arrow_poly(catmull(Q, 40), w*ws, prog, S)
        if poly: polys.append((poly, st))
    if polys:
        rgb, al, sh = _vec_layer(polys)
        sh = cv2.GaussianBlur(sh, (0, 0), 5)
        img = img*(1-sh[..., None])
        rgb = cv2.resize(rgb, (W, H), interpolation=cv2.INTER_AREA); al = cv2.resize(al, (W, H), interpolation=cv2.INTER_AREA)
        img = img*(1-al[..., None]) + rgb
    if not dl: return img
    ov = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    shl = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0)); sd = ImageDraw.Draw(shl)
    for dd in dl:
        lp = ease((t-dd['t0'])/dd['dur'])*dd.get('pmax', 1.0)
        if lp <= 0.002: continue
        Q = [tuple(v*S for v in scr(*p)) for p in _dash_pts(dd, t)]
        acc = [0]
        for i in range(1, len(Q)): acc.append(acc[-1]+math.hypot(Q[i][0]-Q[i-1][0], Q[i][1]-Q[i-1][1]))
        Lm = acc[-1]*lp; R = [Q[0]]
        for i in range(1, len(Q)):
            if acc[i] <= Lm: R.append(Q[i])
            else:
                u = (Lm-acc[i-1])/(acc[i]-acc[i-1]); R.append((Q[i-1][0]+(Q[i][0]-Q[i-1][0])*u, Q[i-1][1]+(Q[i][1]-Q[i-1][1])*u)); break
        al = int(255*(1-ss(t, dd['t1']-0.6, dd['t1'])))
        wd = dd['w']
        sd.line(R, fill=(0, 0, 0, int(150*al/255)), width=(wd+4)*S, joint='curve'); dc = tuple(dd.get('col', (255, 255, 255)))
        dash, gap = 16*S, 9*S; pos = 0
        for i in range(1, len(R)):
            x0, y0 = R[i-1]; x1, y1 = R[i]; seg = math.hypot(x1-x0, y1-y0)
            if seg <= 1e-6: continue
            s0 = 0
            while s0 < seg:
                ph = (pos + s0) % (dash+gap)
                if ph < dash:
                    e = min(seg, s0 + dash-ph)
                    d.line([(x0+(x1-x0)*s0/seg, y0+(y1-y0)*s0/seg), (x0+(x1-x0)*e/seg, y0+(y1-y0)*e/seg)], fill=dc+(al,), width=wd*S)
                    s0 = e
                else: s0 += dash+gap-ph
            pos += seg
        if lp < dd.get('pmax', 1.0)*0.999 and R:
            x, y = R[-1]; d.ellipse([x-(wd+3)*S, y-(wd+3)*S, x+(wd+3)*S, y+(wd+3)*S], fill=dc+(al,))
    shl = shl.filter(ImageFilter.GaussianBlur(5*S))
    shl.alpha_composite(ov)
    a = np.array(shl.resize((W, H), Image.LANCZOS)).astype(np.float32)/255
    return img*(1-a[..., 3:4]) + a[..., :3]*a[..., 3:4]
# Warschau: Stadtgebiet 1939 (vereinfacht), damit die Stadt in der Nahansicht erkennbar ist
WSTADT = [(20.915, 52.232), (20.925, 52.258), (20.952, 52.284), (20.985, 52.297), (21.02, 52.292), (21.045, 52.28), (21.075, 52.272), (21.105, 52.255),
          (21.11, 52.232), (21.09, 52.215), (21.06, 52.205), (21.045, 52.18), (21.02, 52.168), (20.985, 52.172), (20.955, 52.185), (20.93, 52.205)]
def city_layer(img, t, scr, skm, gmix):
    v = float(1 - ss(skm, S2*0.06, S2*0.12))*(1-gmix)
    if v <= 0.01: return img
    P = np.array([scr(*p) for p in WSTADT + [WSTADT[0]]], np.float64)
    if P[:, 0].max() < 0 or P[:, 0].min() > W or P[:, 1].max() < 0 or P[:, 1].min() > H: return img
    Pi = np.round(P*2*16).astype(np.int32)
    m = np.zeros((H*2, W*2), np.uint8); cv2.fillPoly(m, [Pi], 255, cv2.LINE_AA, 4)
    e = np.zeros_like(m); cv2.polylines(e, [Pi], True, 255, 3, cv2.LINE_AA, 4)
    m = cv2.resize(m, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None]/255
    e = cv2.resize(e, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None]/255
    lum = img.mean(axis=2, keepdims=True)
    img = img*(1-m*0.55*v) + (img*0.4 + lum*0.6 + 0.10)*m*0.55*v
    img = img*(1-e*0.6*v) + np.array([0.86, 0.87, 0.89], np.float32)*e*0.6*v
    return img
# Flüsse
_RSPR = {n: text_sprite(n, 21*1.25, 0.35*0.65, 0.0, color=(206, 222, 238), glowcol=(170, 200, 235)) for n in RLAB}
def river_layer(img, t, scr, skm, gmix):
    base = float(1 - ss(skm, S2*0.30, S2*0.75))*(1-gmix)
    gl = {n: rglow(n, t)*(1-gmix) for n in RIV}
    if base <= 0.01 and max(gl.values()) <= 0.01: return img
    S = 2
    mb = np.zeros((H*S, W*S), np.uint8); mg = np.zeros_like(mb)
    wb = max(1.4, min(7.0, 2.0*(S2*0.12/skm)**0.6))
    for n, lines in RIV.items():
        g = gl[n]
        for ln in lines:
            Q = np.array([scr(*p) for p in ln], np.float64)
            if Q[:, 0].max() < -50 or Q[:, 0].min() > W+50 or Q[:, 1].max() < -50 or Q[:, 1].min() > H+50: continue
            Qi = np.round(Q*S*16).astype(np.int32)
            if base > 0.01: cv2.polylines(mb, [Qi], False, 255, max(1, int(round(wb*S))), cv2.LINE_AA, 4)
            if g > 0.01: cv2.polylines(mg, [Qi], False, int(255*g), max(2, int(round((wb+2.2)*S))), cv2.LINE_AA, 4)
    if base > 0.01:
        m = cv2.resize(mb, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)[..., None]/255*0.55*base
        img = img*(1-m) + np.array([0.56, 0.66, 0.78], np.float32)*m
    if mg.any():
        m = cv2.resize(mg, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255
        bl = cv2.GaussianBlur(m, (0, 0), 6)*1.2
        img = img*(1-m[..., None]*0.85) + np.array([0.80, 0.88, 0.97], np.float32)*m[..., None]*0.85
        img = img + np.clip(bl, 0, 1)[..., None]*np.array([0.45, 0.58, 0.75], np.float32)*0.45
    for n, g in gl.items():
        if g > 0.01:
            x, y = scr(*RLAB[n]); b, gw, k = _RSPR[n]
            blit(img, gw, x, y, 0.5, 0, g*0.6); blit(img, b, x, y, 0.5, 0, g)
    return img
# Zeitlich begrenzte Beschriftungen
_TLS = {}
def tlab_layer(img, t, scr, visible=lambda lo, la: True):
    for txt, lon, lat, sz, a0, a1 in TLAB:
        v = win(t, a0, a1, 0.4, 0.45)
        if v <= 0 or not visible(lon, lat): continue
        if (txt, sz) not in _TLS: _TLS[(txt, sz)] = text_sprite(txt, sz*1.25, 0.25*0.65, 0.0, color=(226, 230, 236))
        b, g, k = _TLS[(txt, sz)]
        x, y = scr(lon, lat)
        blit(img, b, x, y, 0.5, 0, v)
    return img
def pins_layer(img, t, scr, zk):
    for k_, lon, lat, a0, a1 in PINS_T:
        v = win(t, a0, a1, 0.3, 0.4)
        if v <= 0: continue
        x, y = scr(lon, lat); pop = 1 + 0.2*(1-ss(t, a0, a0+0.3))
        blit(img, PINS[k_], x, y, 0.5*pop*min(1.3, max(0.8, zk**0.4)), 0, v)
    return img
DOTVIS = []
def dots_layer(img, t, scr):
    vv = max([win(t, a, b, 0.3, 0.6) for a, b in DOTVIS] + [0])
    if vv <= 0: return img
    k = 4
    for lon, lat, a0, tf in DOTS:
        v = float(ss(t, a0, a0+0.3))*vv
        if v <= 0: continue
        x, y = scr(lon, lat); f = float(ss(t, tf, tf+0.35))
        s = (7 - 1.5*f)
        col = np.array(WHITE, np.float32)/255*(1-f) + np.array([0.30, 0.30, 0.32], np.float32)*f
        x0, y0, x1, y1 = int(x-s-3), int(y-s-3), int(x+s+4), int(y+s+4)
        if x0 < 0 or y0 < 0 or x1 > W or y1 > H: continue
        m = np.zeros(((y1-y0)*k, (x1-x0)*k), np.float32)
        cx, cy = (x-x0)*k, (y-y0)*k
        cv2.rectangle(m, (int(cx-(s+2)*k), int(cy-(s+2)*k)), (int(cx+(s+2)*k), int(cy+(s+2)*k)), 1.0, -1)
        m = cv2.resize(m, (x1-x0, y1-y0), interpolation=cv2.INTER_AREA)
        mi = np.zeros(((y1-y0)*k, (x1-x0)*k), np.float32)
        cv2.rectangle(mi, (int(cx-s*k), int(cy-s*k)), (int(cx+s*k), int(cy+s*k)), 1.0, -1)
        mi = cv2.resize(mi, (x1-x0, y1-y0), interpolation=cv2.INTER_AREA)
        reg = img[y0:y1, x0:x1]
        reg *= (1 - m[..., None]*v); reg += m[..., None]*v*np.array([0.08, 0.08, 0.09], np.float32)
        reg *= (1 - mi[..., None]*v); reg += mi[..., None]*v*col
        if 0 < t - tf < 1.2:   # kurzer Blitz beim Fall
            fl = math.exp(-(t-tf)*4)*0.8
            img = burst_one(img, x, y, 0.18*fl/0.8 + 0.001, t - tf)
    return img
def burst_one(img, x, y, st, age, zk=1.0):
    R = int(260*st*max(0.5, min(zk, 1.6)))
    x0, y0, x1, y1 = int(max(0, x-R)), int(max(0, y-R)), int(min(W, x+R)), int(min(H, y+R))
    if x1 <= x0 or y1 <= y0: return img
    yy_, xx_ = np.mgrid[y0:y1, x0:x1].astype(np.float32)
    r = np.sqrt((xx_-x)**2 + (yy_-y)**2)/R
    flash = math.exp(-age*3.2)*st*3
    core = np.exp(-(r/0.15)**2)*flash*1.2
    img[y0:y1, x0:x1] = img[y0:y1, x0:x1] + core[..., None]*np.array([1.0, 0.95, 0.88])*(1-img[y0:y1, x0:x1]*0.5)
    return img
def fires_layer(img, t, scr, zk):
    for i, (a0, a1, lon, lat) in enumerate(FIRES):
        v = win(t, a0, a1, 0.6, 0.8)
        if v <= 0: continue
        x, y = scr(lon, lat)
        R = int(34*max(0.6, min(zk, 1.6)))
        x0, y0, x1, y1 = int(max(0, x-R)), int(max(0, y-R)), int(min(W, x+R)), int(min(H, y+R))
        if x1 <= x0 or y1 <= y0: continue
        yy_, xx_ = np.mgrid[y0:y1, x0:x1].astype(np.float32)
        r = np.sqrt((xx_-x)**2 + (yy_-y)**2)/R
        fl = 0.65 + 0.2*math.sin(t*11 + i*2.3) + 0.15*math.sin(t*23.7 + i*1.1)
        g = (np.exp(-(r/0.18)**2)*0.9 + np.exp(-(r/0.5)**2)*0.35)*fl*v
        img[y0:y1, x0:x1] = img[y0:y1, x0:x1] + g[..., None]*np.array([1.0, 0.93, 0.86], np.float32)*0.38
    return img
# Telegramme aus Moskau (Schreibmaschine)
_tcc = {}
def tcard_layer(img, t):
    for ci, c in enumerate(TCARDS):
        v = win(t, c['a0'], c['a1'], 0.4, 0.45)
        if v <= 0: continue
        ns = tuple(max(0, min(len(txt), int((t - t0)/TDT) + 1)) if t >= t0 else 0 for txt, t0 in c['typed'])
        key = (ci, ns)
        if key not in _tcc:
            lines = [(c['head'][0], 26, WHITE), (c['head'][1], 20, GREY), (' ', 10, GREY)] + [(txt[:n] if n else ' ', 25, WHITE) for (txt, _), n in zip(c['typed'], ns)]
            if len(_tcc) > 60: _tcc.clear()
            _tcc[key] = card(lines, 640, accent=DOC)
        dx = (1-ease(min(1, (t-c['a0'])/0.5)))*-30
        crd = _tcc[key]
        blit(img, crd, c.get('x', 960)+dx, H - 70 - crd.shape[0]/2, 1.0, 0, v, cache=False)
    return img
# ---------------------------------------------------------------- Datum
DATE_PEAKS = [d[0] + PEAK for d in DATES]
def date_layer(img, t):
    """Datum bleibt oben rechts, feste Größe; beim Wechsel rollen die Ziffern und es leuchtet kurz auf"""
    if t < DATES[0][0]: return img
    dv = float(1 - ss(t, P0+0.6, P0+1.6)*(1-ss(t, DAY0[15]-1.6, DAY0[15]-0.6)))   # während des Titels ausgeblendet
    if dv <= 0.003: return img
    mv = float(ss(t, END0, END0+1.3))                      # Schluss: Datum wandert zur Mitte
    dv *= 1 - float(ss(t, ENDZ+1.0, ENDZ+2.0))
    if dv <= 0.003: return img
    img = img*(1-0.55*DSH*ss(t, DATES[0][0], DATES[0][0]+0.8)*dv*(1-mv))
    idx = max(i for i, d in enumerate(DATES) if d[0] <= t)
    t0, day, mon, wd = DATES[idx]
    prev = DATES[idx-1] if idx > 0 else None
    if prev is not None and prev[1] > day: prev = None      # Sprung zurück (17. -> 15.): neu einblenden
    u = (t - t0)/TRD
    if u < 1:
        pul = math.exp(-((t - t0 - PEAK)/0.55)**2)          # Puls
        roll = ss(u, 0.22, 0.62) if prev is not None else 1.0
        fade = ss(u, 0.0, 0.25) if prev is None else 1.0
    else:
        pul = 0.0; roll = 1.0; fade = 1.0
    pul = max(pul, 0.7*math.exp(-((t - (END0+1.3))/0.45)**2))
    fade *= dv
    small = 58
    sz = small
    if prev is not None and roll < 1:
        d0, m0 = prev[1], prev[2]
        seq = [d0]; x = d0
        while x != day:
            x = x+1 if not (mon != m0 and x == 31) else 1
            seq.append(x)
            if len(seq) > 12: break
        pos = roll*(len(seq)-1)
    else:
        seq = [day]; pos = 0; m0 = mon
    k = 2
    f = font(sz*k)
    restw_new = f.getlength(f' {mon} 1939'); restw_old = f.getlength(f' {m0} 1939')
    mfr_ = ss(roll, 0.55, 1.0) if (prev is not None and m0 != mon and roll < 1) else 1.0
    restw = max(restw_new, restw_old)
    restw_eff = restw_old + (restw_new - restw_old)*mfr_
    dw = max(f.getlength(f'{d}.') for d in seq)
    tw = dw + restw
    Hh = int(sz*k*1.6)
    canvas = Image.new('RGBA', (int(tw+40*k), Hh), (0, 0, 0, 0))
    cd = ImageDraw.Draw(canvas)
    i0 = int(math.floor(pos)); fr = ease(pos - i0)
    ylin = Hh/2; lh = sz*k*1.15
    for j, dd in [(i0, 0), (i0+1, 1)]:
        if j >= len(seq): continue
        yy = ylin + (dd - fr)*lh
        a = max(0, 1-abs(dd-fr)*1.15)
        if a <= 0: continue
        cd.text((20*k+dw, yy), f'{seq[j]}.', font=f, fill=WHITE+(int(255*a),), anchor='rm')
    if prev is not None and m0 != mon and roll < 1:
        mfr = ss(roll, 0.55, 1.0)
        cd.text((20*k+dw, ylin - mfr*lh), f' {m0} 1939', font=f, fill=WHITE+(int(255*(1-mfr)),), anchor='lm')
        cd.text((20*k+dw, ylin + (1-mfr)*lh), f' {mon} 1939', font=f, fill=WHITE+(int(255*mfr),), anchor='lm')
    else:
        mm = mon if (prev is None or roll >= 1 or m0 == mon) else m0
        cd.text((20*k+dw, ylin), f' {mm} 1939', font=f, fill=WHITE+(255,), anchor='lm')
    arr = np.array(canvas).astype(np.float32)/255
    if 0 < roll < 1 and prev is not None:
        sp = abs(math.sin(math.pi*fr))
        if sp > 0.1: arr = cv2.blur(arr, (1, max(1, int(sp*9*k))))
    arr = cv2.resize(arr, (arr.shape[1]//2, arr.shape[0]//2), interpolation=cv2.INTER_AREA)
    al = arr[..., 3].copy()
    arr[..., :3] *= arr[..., 3:4]
    hh, ww = arr.shape[:2]
    xr, yc = W-56, 44 + small*0.8
    fx_ = xr - (20*k + dw + restw_eff)/2; x0 = int(math.floor(fx_)); y0 = int(yc - hh/2)
    if fx_ - x0 > 0.02:     # subpixel, damit das Gleiten nicht stuft
        arr = cv2.warpAffine(arr, np.float32([[1, 0, fx_ - x0], [0, 1, 0]]), (ww, hh), flags=cv2.INTER_LINEAR); al = arr[..., 3].copy()
    if mv > 0:
        sc_ = 1 + 0.9*mv; e_ = ease(mv)
        cx_, cy_ = x0 + ww/2, y0 + hh/2
        arr = cv2.resize(arr, None, fx=sc_, fy=sc_, interpolation=cv2.INTER_LINEAR); al = arr[..., 3].copy()
        hh, ww = arr.shape[:2]
        cx_ = cx_*(1-e_) + W/2*e_; cy_ = cy_*(1-e_) + (H/2-10)*e_
        x0, y0 = int(cx_ - ww/2), int(cy_ - hh/2)
    def comp(a_rgb, a_a, ox, oy, add=False):
        xa, ya = max(0, ox), max(0, oy); xb, yb = min(W, ox+ww), min(H, oy+hh)
        if xb <= xa or yb <= ya: return
        if add: img[ya:yb, xa:xb] = img[ya:yb, xa:xb] + a_rgb[ya-oy:yb-oy, xa-ox:xb-ox]
        else: img[ya:yb, xa:xb] = img[ya:yb, xa:xb]*(1-a_a[ya-oy:yb-oy, xa-ox:xb-ox, None]) + a_rgb[ya-oy:yb-oy, xa-ox:xb-ox]
    sha = cv2.GaussianBlur(al, (0, 0), 3)*0.6*fade
    comp(np.zeros((hh, ww, 3), np.float32), sha, x0+3, y0+4)
    if pul > 0.01:   # Leuchten
        gl = np.clip(cv2.GaussianBlur(al, (0, 0), 9)*1.3 + cv2.GaussianBlur(al, (0, 0), 3)*0.5, 0, 1)*pul*0.75*fade
        comp(gl[..., None]*np.array([0.78, 0.86, 1.0], np.float32), gl, x0, y0, add=True)
    comp(arr[..., :3]*fade, al*fade, x0, y0)
    wds = [(wd, fade)]
    if prev is not None and roll < 1 and prev[3] != wd:
        wds = [(prev[3], fade*(1-ss(roll, 0.3, 0.55))), (wd, fade*ss(roll, 0.45, 0.7))]
    for wd, wdal in wds:
      wdal *= 1 - float(ss(mv, 0.0, 0.4))
      if wdal > 0.01:
        f2 = font(26*2)
        cv_ = Image.new('RGBA', (int(f2.getlength(wd)+20), 80), (0, 0, 0, 0)); ImageDraw.Draw(cv_).text((10, 40), wd, font=f2, fill=(200, 206, 212, 255), anchor='lm')
        a = np.array(cv_.resize((cv_.width//2, cv_.height//2), Image.LANCZOS)).astype(np.float32)/255; a[..., :3] *= a[..., 3:4]
        h2, w2 = a.shape[:2]; ox = int(W-58-w2+5); oy = int(112-h2/2+14)
        img[oy:oy+h2, ox:ox+w2] = img[oy:oy+h2, ox:ox+w2]*(1-a[..., 3:4]*wdal) + a[..., :3]*wdal
    return img
# ---------------------------------------------------------------- Zitat (Kaltstart)
QTIMES = quote_times()
_qbg = None
_fog = None
def quote_frame(t):
    """Kaltstart: Zitat über nebliger, unscharfer Weltkarte"""
    global _qbg, _fog
    if _qbg is None:
        e = cv2.cvtColor(cv2.imread(f'{WK}/earth_g.jpg'), cv2.COLOR_BGR2RGB).astype(np.float32)/255
        h, w = e.shape[:2]
        e = e[int(h*15/180):int(h*150/180)]            # 75N .. 60S
        e = cv2.resize(e, (2300, int(2300*e.shape[0]/e.shape[1])), interpolation=cv2.INTER_AREA)
        g = e.mean(axis=2, keepdims=True)
        g = cv2.GaussianBlur(g, (0, 0), 7)[..., None] if g.ndim == 3 and False else cv2.GaussianBlur(g[..., 0], (0, 0), 7)[..., None]
        _qbg = np.clip((g-0.05)*1.6, 0, 1)*np.array([0.86, 0.92, 1.0], np.float32)*0.30
        r = np.random.default_rng(5)
        _fog = []
        for sc in (90, 40):
            n = r.normal(0, 1, (1500//sc*4+8, 2600//sc*4+8)).astype(np.float32)
            n = cv2.resize(n, (2600, 1500), interpolation=cv2.INTER_CUBIC)
            n = cv2.GaussianBlur(n, (0, 0), sc*0.6)
            n = (n - n.min())/(n.max()-n.min())
            _fog.append(n)
    hq, wq = _qbg.shape[:2]
    s = 1.0 + 0.035*t/8
    cx, cy = wq*0.53 + 18*t, hq*0.40
    M = np.float32([[s*W/wq*1.35, 0, 0], [0, s*W/wq*1.35, 0]])
    sc_ = s*W/wq*1.35
    M[0, 2] = W/2 - sc_*cx; M[1, 2] = H/2 - sc_*cy
    img = cv2.warpAffine(_qbg, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    fog = np.zeros((H, W), np.float32)
    for i, (n, sp) in enumerate(zip(_fog, (14, -22))):
        x0 = int((200 if sp > 0 else 450) + sp*t); y0 = int(150 + 4*t*(i+1))
        fog += n[y0:y0+H, x0:x0+W]*(0.55 if i == 0 else 0.45)
    fog = np.clip((fog-0.25)*1.4, 0, 1)
    img = img*(1-0.55*fog[..., None]) + fog[..., None]*np.array([0.17, 0.18, 0.2], np.float32)*0.75
    shown = sum(1 for _, _, tc in QTIMES if tc <= t)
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
    al = int(255*ss(t, QA0, QA0+0.6))
    f2 = font(24*k); y += 40*k
    for l in QATTR:
        d.text((W*k/2, y), l, font=f2, fill=(186, 192, 200, al), anchor='ms'); y += 38*k
    a = np.array(im.resize((W, H), Image.LANCZOS)).astype(np.float32)/255
    img = img*(1-a[..., 3:4]) + a[..., :3]*a[..., 3:4]
    return img
# ---------------------------------------------------------------- Endtitel
def _title_img(lines):
    k = 2
    im = Image.new('RGBA', (W*k, H*k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for txt, sz, col, dy in lines: d.text((W*k/2, H*k/2+dy*k), txt, font=font(sz*k), fill=col+(255,), anchor='ms')
    ar = np.array(im.resize((W, H), Image.LANCZOS)).astype(np.float32)/255
    ar[..., :3] *= ar[..., 3:4]
    sh = np.clip(cv2.GaussianBlur(ar[..., 3], (0, 0), 14)*1.2 + cv2.GaussianBlur(ar[..., 3], (0, 0), 4)*0.6, 0, 1)*0.75
    return ar, sh
_TT = {}
_by, _bx = np.mgrid[0:H, 0:W]
BAND = (np.exp(-((_by-(H/2+14))/170.0)**4)*np.exp(-((_bx-W/2)/760.0)**4)*0.62).astype(np.float32)[..., None]
TITLES = [('main', TITLE0, TITLE1, [('DER ZWEITE WELTKRIEG', 92, WHITE, -10), ('DIE DRITTE WOCHE', 44, (196, 204, 214), 72)], 0.0)]
TITLES += [(f'tag{d}', DAY0[d] - 0.1, DAY0[d] + 3.7, [(f'TAG {d}', 96, WHITE, 0), (f'{WD[d]}, {d}. SEPTEMBER 1939', 34, (196, 204, 214), 64)], 1.0)
           for d in range(15, 22)]
def title_layer(img, t):
    for key, a0, a1, lines, band in TITLES:
        if not (a0 < t < a1): continue
        a = float(ss(t, a0, a0+0.6)*(1-ss(t, a1-0.6, a1)))
        if a <= 0: continue
        if band: img = img*(1-BAND*a*band)
        if key not in _TT: _TT[key] = _title_img(lines)
        ar, sh = _TT[key]
        sp = 1.04 - 0.04*ease((t-a0)/(a1-a0))
        M = cv2.getRotationMatrix2D((W/2, H/2), 0, sp)
        ar = cv2.warpAffine(ar, M, (W, H)); sh = cv2.warpAffine(sh, M, (W, H))
        img = img*(1-0.25*a)
        img = img*(1-sh[..., None]*a)
        img = img*(1-ar[..., 3:4]*a) + ar[..., :3]*a
    return img
# ---------------------------------------------------------------- Finish
rng = np.random.default_rng(3)
GRAIN = [rng.normal(0, 1, (H//2, W//2)).astype(np.float32) for _ in range(8)]
yy, xx = np.mgrid[0:H, 0:W]; RAD = np.sqrt(((xx-W/2)/(W/2))**2 + ((yy-H/2)/(H/2))**2).astype(np.float32)
VIG = (1-0.42*np.clip(RAD-0.55, 0, 1))[..., None]
DSH = (np.clip(1 - np.sqrt(((xx-(W-250))/600.0)**2 + ((yy-60)/150.0)**2), 0, 1)**1.4)[..., None].astype(np.float32)
def finish(img, fi):
    fk = int(fi*25/FPS)                 # Filmkörnung/Flackern im 25er-Takt wie Woche 1
    g = cv2.resize(GRAIN[fk % 8], (W, H), interpolation=cv2.INTER_LINEAR)
    fl = 1 + 0.012*math.sin(fk*1.7) + 0.008*math.sin(fk*0.61)
    img = img*VIG*fl + g[..., None]*0.016
    img = np.clip(img, 0, 1)
    t = fi/FPS
    if t > ENDS: img = img*(1 - float(ss(t, ENDS, DUR - 0.12)))
    return img
# ---------------------------------------------------------------- Bild t
def ref_scale(skm): return (S2/skm)**0.5
def render(fi):
    t = fi/FPS
    if t < QX1:
        q = quote_frame(t)
        if t > QX0:          # weich in den Globus, ohne Schwarz
            k_ = float(ss(t, QX0, QX1)); q = q*(1-k_) + globe_frame(fi)*k_
        return finish(q, fi)
    gmix = 0.0; gimg = None; gcam = None; TR = in_trans(t)
    if t < GLOBE_T1:
        gimg = globe_frame(fi); gcam = globe_cam(t)
        gmix = 1 - ss(t, GLOBE_T1-XF, GLOBE_T1)
    elif TR:
        gcam = vcam(t)
        gmix = float(ss(gcam['D'], 1.95, 2.3))
        if gmix > 0: gimg = globe_frame(fi, 'trans')
    if TR and gmix >= 1:
        img = title_layer(gimg, t)
        img = date_layer(img, t)
        return finish(img, fi)
    if gmix < 1:
        lon, lat, skm = cam_at(t)
        if gcam is not None:   # Kamera folgt exakt dem Globus (gleiche Projektion wie C1)
            lon, lat = gcam['lon0'], gcam['lat0']; skm = S1*kmpx_of_D(gcam['D'])/kmpx_of_D(2.25)
        mimg, ids, sph, scr = view_map(lon, lat, skm)
    else:
        mimg = None
    if gmix >= 1:
        img = gimg; ids = None; sph = None
        cam = gcam
        kmpx = kmpx_of_D(cam['D'])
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
    # ---------- Fokus/Abdunklung (nur Karte)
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
            m = (F > 0.02).astype(np.uint8)
            if m.any():
                er = cv2.erode(m, np.ones((3, 3), np.uint8))
                edge = (m - er).astype(np.float32)*F
                gl = cv2.GaussianBlur(edge, (0, 0), 1.5)*1.6 + cv2.GaussianBlur(edge, (0, 0), 6)*1.2
                gl = cv2.resize(np.clip(gl, 0, 1), (W, H))[..., None]
                img = img + gl*np.array([0.75, 0.82, 0.95])*0.28*(1-gmix)
    # ---------- Flüsse (unter den Beschriftungen)
    if gmix < 1: img = city_layer(img, t, scr, skm, gmix); img = river_layer(img, t, scr, skm, gmix)
    # ---------- Beschriftungen
    fw, fdim = focus_at(t) if ids is not None else ({}, 0)
    for key, ((base, glow, k), lon, lat, sz, rot, al) in SPR.items():
        px = sz*zl
        mx = 80 if key in LAB else 48
        if key in ('DANZIGER BUCHT', 'ÄRMELKANAL'): mx = 60
        vis = float(ss(px, 9, 13)*(1-ss(px, mx-14, mx)))
        vis *= 1-gmix
        if vis <= 0 or not visible(lon, lat): continue
        x, y = scr(lon, lat)
        if not (-400 < x < W+400 and -300 < y < H+300): continue
        g = glow_at(key, t) if key in LAB else 0
        sc = zl/2*(1+0.06*g)
        if key in FIT:
            scmax = FIT[key][2]*0.9/(TXW[key]*skm)
            if sc > scmax:
                vis *= float(ss(scmax/sc, 0.5, 0.72)); sc = scmax
                if vis <= 0.003: continue
        dz = min(max((x - (W-620))/80, 0), 1)*min(max((150 - y)/50, 0), 1)
        vis *= 1 - dz
        if vis <= 0.003: continue
        aa = vis*(al/255)
        if key in LAB: aa *= 1 - 0.45*min(1.0, fdim/0.5)*(1 - fw.get(key, 0))
        if g > 0: blit(img, glow, x, y, sc, rot, aa*g*(0.8+0.2*math.sin(t*5)), add=False)
        blit(img, base, x, y, sc, rot, aa)
    img = tlab_layer(img, t, scr, visible)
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
    # Fahnen bei Nennung
    for k_, lon, lat, a0, a1 in FLAGS:
        v = win(t, a0, a1, 0.35, 0.4)
        if v > 0 and visible(lon, lat):
            x, y = scr(lon, lat); pop = 1 + 0.25*(1-ss(t, a0, a0+0.35))
            if k_ == 'WF':
                blit(img, WF_SPR, x + 20*pop, y - 71*pop, 0.5*pop, 0, v); continue
            blit(img, PINS_BIG[k_], x, y-30, 0.5*pop, 0, v)
    if gmix < 1:
        img = pins_layer(img, t, scr, zk)
        img = dots_layer(img, t, scr)
    img = draw_vec(img, t, scr, zk)
    img = burst(img, t, scr, zk)
    img = fires_layer(img, t, scr, zk)
    # Karten
    for a0, a1, cx, cy, c in CARDS:
        v = win(t, a0, a1, 0.4, 0.45)
        if v <= 0: continue
        dx = (1-ease(min(1, (t-a0)/0.5)))*-30
        blit(img, c, cx+dx, cy, 1.0, 0, v)
    img = tcard_layer(img, t)
    img = media_layer(img, t)
    img = title_layer(img, t)
    img = date_layer(img, t)
    img = warn_layer(img, t)
    return finish(img, fi)
# ---------------------------------------------------------------- Ausgabe
if __name__ == '__main__':
    if os.environ.get('CAMS'):     # Globus-Kameras der Übergänge für globe_w2.py
        out = {}
        for fi in list(range(int(P0*FPS), int(TBACK*FPS)+2)) + list(range(int(ENDZ*FPS)+1, int(DUR*FPS)+2)):
            c = vcam(fi/FPS)
            if c['D'] > 1.9: out[fi] = c
        json.dump(out, open(os.environ['CAMS'], 'w')); print(len(out), 'cams'); sys.exit()
    if ONLY:
        for tt in ONLY:
            fi = int(round(tt*FPS))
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
        if (fi-n0) % 50 == 0:
            el = time.time()-t0; done = fi-n0+1
            open(f'{OUT}/prog{TAG}.txt', 'w').write(f'{done}/{n1-n0} {el:.0f}s eta {el/done*(n1-n0-done):.0f}s\n')
    p.stdin.close(); p.wait()
    open(f'{OUT}/prog{TAG}.txt', 'w').write('done\n')
