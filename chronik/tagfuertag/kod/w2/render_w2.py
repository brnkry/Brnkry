# Woche 2 "Der Zweite Weltkrieg, die zweite Woche": Bildrenderer (Teil i von n), aufgebaut auf kod/v2/intro_v2.py (Woche 1)
# python3 render_w2.py WK CV ARCH MED OUT part nparts [zeiten...]
#   CV: Kartenleinwände (C1..C10), ARCH: Archivclips (raw), MED: mosaic.png, OUT: Ausgabe (globe/, trans/)
import sys, os, json, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl_w2 import QUOTE, QATTR, quote_times, OFF, N, P0, SEG1, SEG2, SEG3, TITLE0, TITLE1, TAG8_0, T8, TD, DAYCARDS, DG, DATES, TRD, PEAK, VEND, END0, ENDZ, ENDG, ENDS, DUR, TCARDS, TDT
def D9(v): return TD(9, v)
def D10(v): return TD(10, v)
def D11(v): return TD(11, v)
def D12(v): return TD(12, v)
def D13(v): return TD(13, v)
def D14(v): return TD(14, v)
WK, CV, ARCH, MED, OUT = sys.argv[1:6]
PART, NP = int(sys.argv[6]), int(sys.argv[7])
ONLY = [float(x) for x in sys.argv[8:]]
W, H, FPS = 1920, 1080, 50          # 50 fps: flüssige Fahrten; Körnung und Archivclips bleiben bei 25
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
GLOBE_T0, GLOBE_T1, XF = 9.0, 14.6, 1.6          # Intro-Globus (Fortsetzung vom Schluss der ersten Woche); Überblendung zur Karte XF s vor GLOBE_T1
FOVF = (1080/2)/math.tan(math.radians(14))
def kmpx_of_D(D): return (D-1)*6371/FOVF
def globe_cam(t):
    u = ease((t-GLOBE_T0)/(GLOBE_T1-XF-0.4-GLOBE_T0))
    uD = ease((t-GLOBE_T0)/(GLOBE_T1-GLOBE_T0))
    return dict(lon0=13.5 + (17-13.5)*u, lat0=49.0 + (51-49.0)*u, D=6.25*(2.25/6.25)**uD)
def globe_frame(fi, sub='globe'):
    p = f'{OUT}/{sub}/{fi:05d}.jpg'
    return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)/255
# ---------------------------------------------------------------- Kamera (Karte)
def S_of(canvas, k=1.0):
    c = [x for x in CANV if x.name == canvas][0]
    return 1/(c.ppk(c.cam['lon0'], c.cam['lat0'])*W/c.W)/k
S1 = S_of('C1'); S2 = S_of('C2')
# Kanada (10. September): Karte -> Globus, Drehung nach Nordamerika, zurück (wie USA in Woche 1)
CAN0, CAN1, CAN2, CAN3, CAN4, CAN5 = D10(34.2), D10(35.0), D10(36.4), D10(42.8), D10(43.6), D10(44.4)
WAR = (20.98, 52.23)
KEYS = [
 # ---- Intro
 (GLOBE_T1, 17.0, 51.0, S1), (N(6.4), 19.0, 52.3, S2*0.55), (N(10.4), 19.2, 52.1, S2*0.55), (N(16.8), 19.6, 51.9, S2*0.50),
 (N(18.4), 4.0, 50.4, S1*0.42), (N(19.9), 4.3, 50.2, S1*0.40), (N(21.0), 6.85, 49.25, S1*0.10), (N(22.4), 6.85, 49.25, S1*0.095),
 (N(23.6), 18.8, 52.0, S2*0.42), (N(25.4), 18.9, 52.0, S2*0.40), (N(27.4), 20.2, 52.0, S2*0.30), (P0, 20.6, 52.1, S2*0.26),
 # ---- Tag 8
 (TAG8_0, 20.98, 52.23, S2*0.07), (T8(44.6), 20.98, 52.23, S2*0.065), (T8(46.0), 20.95, 52.22, S2*0.040), (T8(66.0), 20.96, 52.225, S2*0.039),
 (T8(75.6), 22.40, 53.21, S2*0.060), (T8(89.8), 22.40, 53.21, S2*0.052), (T8(91.6), 19.13, 50.33, S2*0.070), (T8(98.0), 19.13, 50.33, S2*0.065),
 # ---- Tag 9
 (D9(0.6), 25.5, 54.5, S1*0.33), (D9(10.6), 25.8, 54.5, S1*0.31), (D9(12.0), 20.95, 52.225, S2*0.042), (D9(30.4), 20.96, 52.225, S2*0.040),
 (D9(32.6), 19.6, 52.22, S2*0.12), (D9(53.0), 19.6, 52.17, S2*0.11), (D9(54.6), 21.40, 51.33, S2*0.07), (D9(68.0), 21.40, 51.33, S2*0.065),
 # ---- Tag 10
 (D10(0.0), 19.55, 52.10, S2*0.12), (D10(11.6), 19.50, 52.06, S2*0.115), (D10(13.0), 22.40, 53.21, S2*0.052), (D10(22.6), 22.40, 53.21, S2*0.048),
 (D10(24.0), 18.00, 53.12, S2*0.060), (CAN0, 18.00, 53.12, S2*0.056), (CAN5, -1.2, 50.3, S1*0.12), (D10(50.0), -1.3, 50.2, S1*0.115),
 (D10(51.6), 33.0, 55.0, S1*0.30), (D10(62.6), 33.2, 55.0, S1*0.29),
 # ---- Tag 11
 (D11(0.0), 19.7, 51.95, S2*0.15), (D11(17.6), 19.7, 51.95, S2*0.145), (D11(19.0), 21.30, 51.30, S2*0.10), (D11(26.6), 21.30, 51.30, S2*0.095),
 (D11(28.0), 22.60, 49.80, S2*0.10), (D11(31.0), 22.60, 49.80, S2*0.095),
 # ---- Tag 12
 (D12(0.4), 2.5, 50.0, S1*0.26), (D12(11.6), 2.8, 50.0, S1*0.25), (D12(13.4), 6.85, 49.25, S1*0.10), (D12(22.4), 6.85, 49.25, S1*0.095),
 (D12(24.4), 18.4, 50.9, S2*0.12), (D12(43.8), 18.4, 50.9, S2*0.11), (D12(45.8), 23.8, 49.85, S2*0.10), (D12(54.0), 23.8, 49.85, S2*0.095),
 # ---- Tag 13
 (D13(0.2), 20.95, 52.24, S2*0.045), (D13(19.4), 20.95, 52.24, S2*0.043), (D13(21.0), 22.67, 50.68, S2*0.050), (D13(41.6), 22.67, 50.68, S2*0.046),
 (D13(43.0), 20.0, 52.2, S2*0.12), (D13(47.4), 20.1, 52.2, S2*0.115),
 # ---- Tag 14
 (D14(0.2), 18.50, 54.55, S2*0.050), (D14(12.8), 18.50, 54.55, S2*0.046), (D14(14.4), 23.0, 51.4, S2*0.24), (D14(20.6), 23.0, 51.4, S2*0.23),
 (D14(22.4), -9.6, 58.1, S1*0.14), (D14(25.2), -11.72, 58.5, S1*0.032), (D14(40.0), -11.72, 58.5, S1*0.030), (D14(41.6), 33.0, 55.0, S1*0.30), (D14(54.8), 33.2, 55.0, S1*0.29),
 (D14(56.4), 21.0, 52.15, S2*0.28), (D14(59.2), 21.05, 52.15, S2*0.30), (D14(61.4), 21.0, 52.4, S2*0.45), (D14(63.8), 22.6, 52.0, S2*0.60), (ENDZ, 22.8, 52.0, S2*0.60), (DUR+1, 22.8, 52.0, S2*0.60),
]
for a_, b_ in zip(KEYS, KEYS[1:]): assert b_[0] > a_[0], (a_, b_)
def D_of(skm): return 1 + 1.25*skm/S1
def skm_of(D): return S1*(D-1)/1.25
def vcam(t):
    if t > ENDZ: return vcam_end(t)
    la, pa, ka = KEYS[[k[0] for k in KEYS].index(P0)][1:]
    lb, pb, kb = KEYS[[k[0] for k in KEYS].index(TAG8_0)][1:]
    Da, Db, D1, D2 = D_of(ka), D_of(kb), 6.0, 6.4
    def lg(a, b, u): return 1 + math.exp(math.log(a-1) + (math.log(b-1)-math.log(a-1))*u)
    if t < P0 + SEG1:
        u = ease((t-P0)/SEG1); return dict(lon0=la+(4-la)*u, lat0=pa+(44-pa)*u, D=lg(Da, D1, u))
    if t < P0 + SEG1 + SEG2:
        u = (t-P0-SEG1)/SEG2; return dict(lon0=4+4*u, lat0=44+1*u, D=D1+(D2-D1)*u)
    u = ease((t-P0-SEG1-SEG2)/SEG3); return dict(lon0=8+(lb-8)*u, lat0=45+(pb-45)*u, D=lg(D2, Db, u))
_endc = {}
def vcam_end(t):
    """Schluss: Karte -> Globus (D 6) -> Globus steht, Bild wird dunkel"""
    if 'a' not in _endc:
        lon, lat, skm = cam_at(ENDZ); _endc['a'] = (lon, lat, D_of(skm))
    la, pa, Da = _endc['a']
    def lg(a, b, u): return 1 + math.exp(math.log(a-1) + (math.log(b-1)-math.log(a-1))*u)
    if t < ENDG:
        u = ease((t-ENDZ)/(ENDG-ENDZ)); return dict(lon0=la+(18-la)*u, lat0=pa+(50-pa)*u, D=lg(Da, 6.0, u))
    u = (t-ENDG)/(DUR-ENDG)
    return dict(lon0=18 - 1.5*u, lat0=50.0, D=6.0 + 0.25*u)
def in_trans(t): return P0 < t < TAG8_0 or t > ENDZ
USA0, USA1, USA2, USA3, USA4, USA5 = CAN0, CAN1, CAN2, CAN3, CAN4, CAN5
USAC = (-86.0, 52.0, 3.4)
def in_usa(t): return USA0 < t < USA5
_uc = {}
def vcam_usa(t):
    if 'a' not in _uc:
        lon, lat, skm = cam_at(USA0); _uc['a'] = (lon, lat, D_of(skm))
        lon, lat, skm = cam_at(USA5); _uc['b'] = (lon, lat, D_of(skm))
    (la, pa, Da), (lb, pb, Db) = _uc['a'], _uc['b']
    lc, pc_ = C1.cam['lon0'], C1.cam['lat0']
    lu, pu, Du = USAC
    def lg(a, b, u): return 1 + math.exp(math.log(a-1) + (math.log(b-1)-math.log(a-1))*u)
    if t < USA1:
        u = ease((t-USA0)/(USA1-USA0)); return dict(lon0=la+(lc-la)*u, lat0=pa+(pc_-pa)*u, D=lg(Da, 3.2, u))
    if t < USA2:
        u = ease((t-USA1)/(USA2-USA1)); return dict(lon0=lc+(lu-lc)*u, lat0=pc_+(pu-pc_)*u, D=3.2+(Du-3.2)*u+0.6*math.sin(math.pi*u))
    if t < USA3:
        u = (t-USA2)/(USA3-USA2); return dict(lon0=lu-1.5*u, lat0=pu, D=Du-0.15*u)
    if t < USA4:
        u = ease((t-USA3)/(USA4-USA3)); l0 = lu-1.5
        return dict(lon0=l0+(lc-l0)*u, lat0=pu+(pc_-pu)*u, D=(Du-0.15)+(3.2-Du+0.15)*u+0.6*math.sin(math.pi*u))
    u = ease((t-USA4)/(USA5-USA4)); return dict(lon0=lc+(lb-lc)*u, lat0=pc_+(pb-pc_)*u, D=lg(3.2, Db, u))
def cam_at(t):
    if in_trans(t):
        c = vcam(t); return (c['lon0'], c['lat0'], skm_of(c['D']))
    if in_usa(t):
        c = vcam_usa(t); return (c['lon0'], c['lat0'], skm_of(c['D']))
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
CITY = {'MOSKAU': (37.62, 55.75), 'BERLIN': (13.40, 52.52), 'WARSCHAU': (21.01, 52.23), 'LONDON': (-0.13, 51.51), 'PARIS': (2.35, 48.86),
        'KRAKAU': (19.94, 50.06), 'WESTERPLATTE': (18.665, 54.405), 'SAARBRÜCKEN': (7.00, 49.23), 'BROMBERG': (18.00, 53.12),
        'TSCHENSTOCHAU': (19.12, 50.81), 'WIZNA': (22.38, 53.195), 'BEDZIN': (19.13, 50.33), 'KUTNO': (19.36, 52.23), 'LECZYCA': (19.21, 52.06),
        'LOWICZ': (19.94, 52.11), 'SOCHACZEW': (20.24, 52.23), 'RADOM': (21.15, 51.40), 'CIEPIELOW': (21.57, 51.25), 'PRZEMYSL': (22.77, 49.78),
        'LEMBERG': (24.03, 49.84), 'BREST': (23.66, 52.10), 'ABBEVILLE': (1.83, 50.11), 'CHERBOURG': (-1.62, 49.64), 'SOUTHAMPTON': (-1.40, 50.90),
        'FRAMPOL': (22.67, 50.68), 'GDYNIA': (18.53, 54.52), 'HELA': (18.80, 54.60), 'SONDERZUG HITLERS': (18.07, 50.78), 'OTTAWA': (-75.70, 45.42),
        'ARK ROYAL': (-11.55, 58.62), 'U 39': (-11.95, 58.45), 'LODZ': (19.46, 51.76)}
CAPS = {'MOSKAU', 'BERLIN', 'WARSCHAU', 'LONDON', 'PARIS', 'OTTAWA'}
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
CLEFT = {'U 39', 'LECZYCA', 'GDYNIA', 'WIZNA'}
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
 'WESTERPLATTE': [(N(2.2), N(6.4))], 'KRAKAU': [(N(8.7), N(10.4))], 'WARSCHAU': [(N(14.4), N(16.8)), (N(27.6), P0)],
 'GB': [(N(17.6), N(19.9))], 'FR': [(N(17.9), N(19.9))], 'LONDON': [(N(17.7), N(19.9))], 'PARIS': [(N(18.0), N(19.9))],
 'SAARBRÜCKEN': [(N(20.5), N(22.4))], 'BROMBERG': [(N(23.2), N(25.2))], 'TSCHENSTOCHAU': [(N(23.5), N(25.2))],
 # Tag 8
 'WIZNA': [(T8(75.2), T8(77.4))], 'BEDZIN': [(T8(90.8), T8(95.0))],
 # Tag 9
 'MOSKAU': [(D9(4.4), D9(10.6)), (D10(51.2), D10(62.8)), (D14(41.0), D14(55.0))], 'SU': [(D9(8.9), D9(10.6)), (D10(51.2), D10(62.8)), (D14(41.0), D14(55.0)), (D14(64.4), ENDZ+0.6)],
 'CIEPIELOW': [(D9(54.0), D9(60.0))],
 # Tag 10-14
 'LECZYCA': [(D10(9.0), D10(12.4))], 'BROMBERG_': [], 'CHERBOURG': [(D10(43.8), D10(47.0))], 'OTTAWA': [(D10(35.2), D10(42.8))],
 'RADOM': [(D11(18.4), D11(21.4))], 'PRZEMYSL': [(D11(27.6), D11(31.6)), (D14(18.6), D14(21.0))],
 'ABBEVILLE': [(D12(0.3), D12(5.0))], 'SONDERZUG HITLERS': [(D12(24.6), D12(29.0))], 'LEMBERG': [(D12(44.8), D12(47.6)), (D14(62.6), D14(64.2))],
 'FRAMPOL': [(D13(20.6), D13(24.2))], 'GDYNIA': [(D14(0.2), D14(3.4))], 'BREST': [(D14(14.2), D14(17.6))],
 'KUTNO': [(D14(59.7), D14(61.2))], 'HELA': [(D14(63.3), D14(64.8))],
}
GLOW['BROMBERG'] = GLOW['BROMBERG'] + [(D10(23.6), D10(33.0))]
GLOW['WARSCHAU'] += [(D14(61.0), D14(62.6))]
GLOW['WIZNA'] += [(D10(13.2), D10(16.2))]
GLOW['GB'] += [(D12(5.3), D12(12.2))]; GLOW['FR'] += [(D12(6.5), D12(12.2))]
def glow_at(name, t):
    g = 0
    for a, b in GLOW.get(name, []):
        g = max(g, float(ss(t, a-0.1, a+0.35)*(1-ss(t, b, b+0.9))))
    return g
# Fokus: (an, aus, Länder, Abdunklung); leere Liste = ganze Karte gedämpft (Verbrechen)
FOCUS = [(N(17.6), N(20.0), ['GB', 'FR'], 0.40), (N(22.9), N(25.4), [], 0.45),
         (T8(90.4), T8(99.6), [], 0.45),
         (D9(8.9), D9(10.8), ['SU'], 0.35), (D9(53.8), D9(69.4), [], 0.45),
         (D10(23.4), D10(34.0), [], 0.45), (D10(51.2), D10(63.0), ['SU'], 0.35),
         (D12(5.3), D12(12.4), ['GB', 'FR'], 0.35), (D12(33.0), D12(44.4), [], 0.35),
         (D13(20.4), D13(42.0), [], 0.40), (D14(41.0), D14(55.4), ['SU'], 0.35), (D14(64.4), ENDZ+1.0, ['SU'], 0.30)]
def focus_at(t):
    fw = {}; dim = 0
    for a, b, cs, d in FOCUS:
        e = float(ss(t, a-0.1, a+0.5)*(1-ss(t, b-0.2, b+0.8)))
        if e <= 0: continue
        dim = max(dim, d*e)
        for c in cs: fw[c] = max(fw.get(c, 0), e)
    return fw, dim
# Städte sichtbar (Name -> (an, aus))
BZ = ['KUTNO', 'LECZYCA', 'LOWICZ', 'SOCHACZEW']
CVIS = {
 'WESTERPLATTE': [(N(2.0), N(6.8))], 'KRAKAU': [(N(8.0), N(10.8))],
 'WARSCHAU': [(N(6.4), N(17.4)), (N(25.6), P0+0.8), (TAG8_0-0.6, T8(75.0)), (D9(11.2), D9(53.8)), (D10(-0.4), D10(12.4)),
              (D10(63.4), D11(27.2)), (D13(-0.6), D13(20.2)), (D13(42.4), D14(0.0)), (D14(13.4), D14(21.2)), (D14(55.4), ENDZ+0.6)],
 'LONDON': [(N(17.4), N(20.2)), (D12(-0.6), D12(12.4))], 'PARIS': [(N(17.4), N(20.2)), (D12(-0.6), D12(12.4))],
 'SAARBRÜCKEN': [(N(20.3), N(22.8)), (D12(12.4), D12(22.9))], 'BROMBERG': [(N(23.0), N(25.6)), (D10(22.8), CAN0+0.4)],
 'TSCHENSTOCHAU': [(N(23.0), N(25.6))],
 'WIZNA': [(T8(74.8), T8(90.2)), (D10(12.4), D10(23.0))], 'BEDZIN': [(T8(90.0), T8(99.9))],
 'MOSKAU': [(D9(-1.6), D9(11.4)), (D10(50.6), D10(63.4)), (D14(40.4), D14(55.6))], 'BERLIN': [(D9(-1.6), D9(11.4))],
 'RADOM': [(D9(53.2), D9(69.6)), (D11(17.8), D11(27.2))], 'CIEPIELOW': [(D9(53.2), D9(69.6))],
 'OTTAWA': [(D10(35.2), D10(43.2))], 'CHERBOURG': [(D10(43.6), D10(50.8))], 'SOUTHAMPTON': [(D10(43.6), D10(50.8))],
 'PRZEMYSL': [(D11(27.0), D12(-1.0)), (D14(13.4), D14(21.2))], 'LEMBERG': [(D12(44.4), D12(55.6)), (D14(13.4), D14(21.2)), (D14(55.4), ENDZ+0.6)],
 'ABBEVILLE': [(D12(-0.6), D12(12.4))], 'SONDERZUG HITLERS': [(D12(23.8), D12(44.4))],
 'FRAMPOL': [(D13(20.0), D13(42.2))], 'GDYNIA': [(D13(48.6), D14(13.2))], 'HELA': [(D13(48.6), D14(13.2)), (D14(55.4), ENDZ+0.6)],
 'BREST': [(D14(13.4), D14(21.2))], 'ARK ROYAL': [(D14(21.2), D14(40.4))], 'U 39': [(D14(21.2), D14(40.4))],
}
for n_ in BZ:
    CVIS[n_] = [(D9(32.0), D9(53.8)), (D10(-0.4), D10(12.4)), (D10(63.4), D11(18.2)), (D13(42.4), D14(0.0))]
CVIS['KUTNO'] += [(D14(55.4), ENDZ+0.6)]
def cvis(n, t):
    return max([float(ss(t, a, a+0.5)*(1-ss(t, b-0.4, b))) for a, b in CVIS.get(n, [])] + [0])
# Explosionen (Zeit, lon, lat, Stärke)
BURST = [(T8(52.6), 20.955, 52.205, 0.35), (T8(53.1), 20.95, 52.21, 0.30), (T8(53.6), 20.96, 52.203, 0.35), (T8(54.2), 20.945, 52.208, 0.25),
         (D9(19.4), 20.965, 52.212, 0.35), (D9(19.9), 20.96, 52.236, 0.35), (D9(20.5), 20.95, 52.21, 0.3), (D9(21.0), 20.955, 52.238, 0.3),
         (D12(51.5), 23.97, 49.82, 0.45), (D12(52.0), 23.99, 49.83, 0.35),
         (D14(16.7), 23.66, 52.09, 0.5), (D14(17.3), 23.64, 52.11, 0.4),
         (D14(27.6), -11.72, 58.56, 0.55), (D14(27.9), -11.66, 58.58, 0.45),
         (D14(29.5), -11.93, 58.45, 0.4), (D14(30.0), -11.97, 58.44, 0.35), (D14(30.6), -11.92, 58.47, 0.4), (D14(31.2), -11.96, 58.46, 0.3)]
_rb = np.random.default_rng(13)
for i in range(18):    # Warschau, 13. September: Nordwesten, jüdisches Viertel
    BURST.append((D13(4.2) + i*0.27, 20.975 + _rb.uniform(-0.03, 0.02), 52.248 + _rb.uniform(-0.015, 0.02), 0.22 + 0.1*_rb.random()))
for i in range(10):    # Frampol
    BURST.append((D13(28.0) + i*0.32, 22.67 + _rb.uniform(-0.012, 0.012), 50.68 + _rb.uniform(-0.008, 0.008), 0.25 + 0.1*_rb.random()))
# Brände (Flackern): (an, aus, lon, lat)
FIRES = [(D13(5.0) + i*0.4, D13(20.4), 20.975 + _rb.uniform(-0.03, 0.02), 52.248 + _rb.uniform(-0.015, 0.02)) for i in range(14)]
FIRES += [(D13(29.0) + i*0.35, D13(42.0), 22.67 + _rb.uniform(-0.01, 0.01), 50.68 + _rb.uniform(-0.007, 0.007)) for i in range(8)]
# Pfeile: (Punkte, Breite, an, voll, Rückzug an, Rückzug fertig, Stil); Stil: 'real' (deutsch/Bewegung), 'plan' (hohl), 'pl' (polnisch)
RETR = [[(17.6, 52.7), (18.8, 52.6), (19.9, 52.5)], [(18.4, 51.35), (19.6, 51.45), (20.8, 51.55)], [(19.6, 50.25), (20.8, 50.4), (21.9, 50.45)]]
ARROWS = [
 # Intro
 ([(17.2, 53.45), (18.0, 53.42), (18.9, 53.42)], 16, N(6.9), N(8.0), N(10.2), N(10.9), 'real'),                  # Korridor durchschnitten
 ([(19.1, 50.12), (19.5, 50.09), (19.85, 50.07)], 12, N(8.7), N(9.6), N(10.2), N(10.9), 'real'),                 # Krakau
] + [(p, 12, N(11.9)+i*0.2, N(13.1)+i*0.2, N(16.4), N(17.2), 'plan') for i, p in enumerate(RETR)] + [
 ([(21.02, 52.08), (21.9, 51.92), (23.5, 52.0)], 14, N(14.6), N(16.2), N(16.6), N(17.3), 'plan'),                # Oberkommando nach Brest
 ([(21.02, 52.08), (21.9, 51.7), (22.8, 51.4)], 12, N(14.9), N(16.4), N(16.6), N(17.3), 'plan'),                 # Regierung nach Osten
 ([(6.68, 49.09), (6.75, 49.17), (6.80, 49.24)], 14, N(20.5), N(21.4), N(22.3), N(23.0), 'real'),                # Saar
 ([(19.75, 51.45), (20.3, 51.85), (20.85, 52.15)], 16, N(27.0), N(28.8), P0-0.2, P0+0.7, 'real'),                # 4. Panzerdivision
 # Tag 8
 ([(20.78, 52.16), (20.88, 52.19), (20.955, 52.208)], 18, T8(46.4), T8(50.8), T8(55.6), T8(57.4), 'real'),       # Ochota
 ([(22.25, 53.55), (22.38, 53.38), (22.43, 53.24)], 16, T8(81.6), T8(83.4), T8(89.6), T8(90.4), 'real'),          # Wizna
 ([(22.66, 53.52), (22.58, 53.38), (22.51, 53.245)], 14, T8(82.0), T8(83.8), T8(89.6), T8(90.4), 'real'),
 # Tag 9
 ([(37.4, 55.8), (26.0, 56.2), (13.6, 52.8)], 12, D9(1.2), D9(3.6), D9(10.4), D9(11.2), 'plan'),               # Telegramm Moskau -> Berlin
 ([(20.78, 52.16), (20.88, 52.19), (20.975, 52.214)], 18, D9(12.0), D9(19.0), D9(19.9), D9(21.2), 'real'),      # Ochota
 ([(20.80, 52.262), (20.88, 52.248), (20.97, 52.238)], 18, D9(13.4), D9(19.0), D9(19.9), D9(21.2), 'real'),     # Wola
 ([(17.6, 52.30), (18.3, 52.28), (19.0, 52.30)], 16, D9(34.6), D9(36.4), D9(45.6), D9(46.4), 'pl'),             # Armee Posen
 ([(18.3, 52.95), (18.8, 52.68), (19.2, 52.45)], 14, D9(35.0), D9(36.8), D9(45.6), D9(46.4), 'pl'),             # Armee Pommerellen
 ([(19.4, 52.32), (20.1, 52.34), (20.85, 52.27)], 12, D9(38.6), D9(40.2), D9(41.0), D9(41.8), 'plan'),          # deutsche Annahme
] + [([(x, 52.27), (x+0.02, 52.12), (x+0.05, 51.99)], 16, D9(46.2)+i*0.3, D9(47.8)+i*0.3, D10(11.6), D10(12.4), 'pl')
     for i, x in enumerate((19.15, 19.45, 19.75))] + [
 # Tag 10
 ([(22.25, 53.55), (22.38, 53.38), (22.43, 53.24)], 16, D10(12.6), D10(13.4), D10(22.2), D10(23.0), 'real'),
 ([(22.66, 53.52), (22.58, 53.38), (22.51, 53.245)], 14, D10(12.8), D10(13.6), D10(22.2), D10(23.0), 'real'),
 ([(-1.40, 50.84), (-1.52, 50.25), (-1.60, 49.72)], 14, D10(44.6), D10(46.2), D10(50.2), D10(51.0), 'real'),    # Southampton -> Cherbourg
 ([(-0.95, 50.76), (-1.25, 50.22), (-1.52, 49.71)], 12, D10(45.0), D10(46.6), D10(50.2), D10(51.0), 'real'),
 # Tag 11: Kessel an der Bzura
 ([(20.4, 51.55), (20.15, 51.8), (19.98, 52.0)], 16, D11(4.4), D11(6.0), D11(17.4), D11(18.2), 'real'),          # 10. Armee
 ([(18.9, 52.75), (19.2, 52.55), (19.35, 52.38)], 16, D11(5.2), D11(6.8), D11(17.4), D11(18.2), 'real'),         # 4. Armee
 ([(18.4, 52.12), (18.75, 52.17), (19.05, 52.2)], 14, D11(5.6), D11(7.2), D11(17.4), D11(18.2), 'real'),         # 8. Armee
 ([(18.95, 51.62), (19.15, 51.8), (19.25, 51.97)], 12, D11(7.6), D11(9.0), D11(17.4), D11(18.2), 'real'),        # Heeresgruppe Süd
 ([(20.85, 52.2), (20.5, 52.24), (20.2, 52.27)], 16, D11(11.9), D11(13.4), D11(17.4), D11(18.2), 'real'),        # Panzer von Warschau
 ([(21.25, 51.42), (21.55, 51.46), (21.84, 51.5)], 12, D11(25.4), D11(26.6), D11(26.8), D11(27.6), 'real'),       # an die Weichsel
 ([(22.3, 49.35), (22.55, 49.55), (22.72, 49.72)], 14, D11(28.6), D11(30.4), D11(32.4), D12(0.0), 'real'),       # Gebirgsjäger vor Przemysl
 # Tag 12
 ([(6.68, 49.09), (6.75, 49.17), (6.80, 49.24)], 14, D12(12.2), D12(12.9), D12(13.4), D12(14.6), 'real'),        # Saar: angehalten
 ([(23.45, 49.55), (23.75, 49.71), (23.95, 49.81)], 14, D12(45.6), D12(47.6), D12(51.8), D12(52.8), 'real'),     # Schörner vor Lemberg
 # Tag 13
 ([(21.9, 51.25), (22.3, 50.95), (22.64, 50.70)], 12, D13(25.6), D13(27.4), D13(31.4), D13(32.2), 'real'),       # Bomber nach Frampol
 ([(19.6, 52.25), (20.1, 52.30), (20.55, 52.32)], 16, D13(45.8), D13(47.4), D13(48.6), D13(49.2), 'pl'),         # Kutrzeba nach Osten
 # Tag 14
 ([(18.53, 54.50), (18.515, 54.545), (18.50, 54.585)], 10, D14(6.0), D14(7.6), D14(12.4), D14(13.0), 'pl'),      # Rückzug auf die Kämpe
 ([(22.75, 52.75), (23.25, 52.5), (23.62, 52.15)], 16, D14(14.6), D14(16.6), D14(20.4), D14(21.2), 'real'),         # Guderian -> Brest
 ([(-11.93, 58.47), (-11.78, 58.53), (-11.62, 58.60)], 5, D14(23.6), D14(25.4), D14(27.4), D14(27.8), 'plan'),   # Torpedos
 ([(-11.93, 58.45), (-11.76, 58.50), (-11.60, 58.58)], 5, D14(23.8), D14(25.6), D14(27.6), D14(28.0), 'plan'),
]
# Gestrichelte Linien: Punkte, an, Zeichendauer, aus, Breite, geschlossen, max. Fortschritt, (zweite Lage, Morph an, Morph aus)
def _ring(lon, lat, rlo, rla, a0=0, n=72):
    return [(lon + rlo*math.cos(a0 + 2*math.pi*i/n), lat + rla*math.sin(a0 + 2*math.pi*i/n)) for i in range(n+1)]
KESSEL = [(19.0, 52.45), (19.6, 52.52), (20.3, 52.38), (20.42, 52.12), (19.95, 51.98), (19.3, 51.97), (18.9, 52.12), (19.0, 52.45)]
DASH = [
 dict(pts=[(18.9, 52.03), (19.3, 52.0), (19.7, 52.02), (20.15, 52.06)], t0=D10(-0.2), dur=1.0, t1=D10(12.2), w=5,
      pts2=[(18.9, 51.93), (19.3, 51.87), (19.7, 51.92), (20.15, 52.03)], m0=D10(5.0), m1=D10(8.6)),
 dict(pts=KESSEL, t0=D11(14.8), dur=2.8, t1=D11(18.4), w=6), dict(pts=KESSEL, t0=D13(42.6), dur=0.8, t1=D13(49.0), w=6),
 dict(pts=[(6.42, 49.55), (6.68, 49.31), (7.0, 49.26), (7.4, 49.23), (7.9, 49.15), (8.2, 49.06)], t0=D12(15.4), dur=1.6, t1=D12(22.8), w=5),
 dict(pts=_ring(21.0, 52.23, 0.42, 0.26, -0.6), t0=D14(55.8), dur=2.6, t1=ENDZ+1.0, w=5, pmax=0.88),
 dict(pts='PACT', t0=D14(64.4), dur=2.6, t1=ENDZ+1.0, w=5),
]
# Bunker bei Wizna (16), fallen am 10. September
DOTS = [(22.40 + 0.13*i/15, 53.178 + 0.026*i/15 + 0.006*math.sin(i*1.7), T8(80.4)+i*0.06, D10(13.8)+i*0.11) for i in range(16)]
DOTS_END = D10(23.0)
# Flaggen-Pins mit Zeitfenster (Land, lon, lat, an, aus)
PINS_T = [('PL', 22.47, 53.145, T8(76.0), T8(90.2)), ('PL', 22.47, 53.145, D10(12.4), D10(16.4)),
          ('DE', 20.78, 52.16, T8(46.0), T8(57.6)), ('PL', 20.99, 52.216, T8(52.0), T8(66.0)), ('PL', 20.99, 52.215, D9(12.0), D9(30.4)),
          ('PL', 18.9, 52.35, D9(36.4), D10(12.2)), ('PL', 19.45, 52.33, D9(36.8), D10(12.2)), ('PL', 19.95, 52.32, D9(46.0), D10(12.2)),
          ('PL', 21.0, 51.47, D11(17.0), D11(20.0)), ('PL', 21.35, 51.33, D11(17.0), D11(20.2)), ('PL', 21.55, 51.52, D11(17.0), D11(20.4)),
          ('DE', 22.72, 49.70, D14(18.6), D14(21.2)), ('PL', 24.06, 49.86, D12(52.6), D12(55.6)), ('DE', 23.88, 49.76, D12(52.8), D12(55.6)),
          ('PL', 18.47, 54.585, D14(8.4), D14(13.0)), ('PL', 18.535, 54.60, D14(8.7), D14(13.0)), ('DE', 18.56, 54.49, D14(0.4), D14(13.0)),
          ('FR', 6.35, 49.0, N(20.6), N(22.4)), ('FR', 6.35, 49.0, D12(12.6), D12(22.6)), ('GB', -1.40, 51.06, D10(44.2), D10(50.6))]
for i, (lo, la) in enumerate([(18.9, 51.86), (19.3, 51.88), (19.7, 51.93), (20.1, 51.99)]):
    PINS_T.append(('DE', lo, la, D9(38.0)+i*0.15, D10(12.2)))
# Beschriftungen mit Zeitfenster (Text, lon, lat, Größe, an, aus)
TLAB = [('OCHOTA', 20.963, 52.192, 22, T8(45.6), T8(66.0)), ('WOLA', 20.945, 52.243, 22, T8(45.6), T8(66.0)), ('PRAGA', 21.085, 52.255, 22, T8(45.6), T8(66.0)),
        ('OCHOTA', 20.963, 52.192, 22, D9(11.8), D9(30.4)), ('WOLA', 20.945, 52.243, 22, D9(11.8), D9(30.4)), ('PRAGA', 21.085, 52.255, 22, D9(11.8), D9(30.4)),
        ('ARMEE POSEN', 18.2, 52.42, 22, D9(33.4), D9(46.2)), ('ARMEE POMMERELLEN', 18.75, 52.86, 22, D9(33.6), D9(46.2)),
        ('8. ARMEE', 19.45, 51.76, 22, D9(38.4), D10(12.2)), ('30. INFANTERIEDIVISION', 19.35, 51.80, 20, D10(3.4), D10(9.0)),
        ('10. ARMEE', 20.55, 51.50, 20, D11(4.6), D11(17.6)), ('4. ARMEE', 18.75, 52.82, 20, D11(5.4), D11(17.6)),
        ('WESTWALL', 7.6, 49.08, 22, D12(15.8), D12(22.6)), ('OBERSCHLESIEN', 18.75, 50.35, 22, D12(26.8), D12(44.0)),
        ('JÜDISCHES VIERTEL', 20.985, 52.258, 22, D13(6.8), D13(20.0)), ('OXHÖFTER KÄMPE', 18.46, 54.615, 20, D14(3.6), D14(13.0)),
        ('FAULKNOR', -12.12, 58.38, 18, D14(28.8), D14(33.4)), ('FIREDRAKE', -11.80, 58.36, 18, D14(29.0), D14(33.4)),
        ('FOXHOUND', -12.15, 58.53, 18, D14(29.2), D14(33.4))]
# Flüsse (Natural Earth): Name -> Linien; Glühen (an, aus); Beschriftung
RIV = json.load(open(os.path.join(HERE, 'rivers_w2.json')))
RGLOW = {'WEICHSEL': [(N(12.4), N(16.6)), (D11(25.0), D11(27.4))], 'SAN': [(N(12.6), N(16.6)), (D11(29.6), D11(32.6))],
         'NAREW': [(T8(76.2), T8(78.8))], 'BZURA': [(D9(43.6), D9(53.0)), (D14(59.6), D14(61.4))], 'BUG': [(D14(15.2), D14(18.4))]}
RLAB = {'WEICHSEL': (19.0, 53.25), 'SAN': (22.3, 50.35), 'NAREW': (22.05, 53.13), 'BZURA': (19.95, 52.035), 'BUG': (24.0, 51.55)}
def rglow(n, t):
    return max([float(ss(t, a-0.1, a+0.4)*(1-ss(t, b, b+0.8))) for a, b in RGLOW.get(n, [])] + [0])
# ---------------------------------------------------------------- Flaggen-Pins
FLP = {k: Image.open(f'{WK}/flagpng/{v}.png').convert('RGB') for k, v in
       {'DE': 'Flag_of_Germany_(1935–1945)', 'PL': 'Flag_of_Poland', 'GB': 'Flag_of_the_United_Kingdom', 'IT': 'Flag_of_Italy_(1861–1946)',
        'SU': 'Flag_of_the_Soviet_Union_(1936–1955)', 'FR': 'Flag_of_France', 'SK': 'Flag_of_Slovakia_(1939–1945)'}.items()}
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
FLAGS = [('WF', 18.665, 54.405, N(4.3), N(6.6)), ('PL', 21.0, 52.6, N(10.6), N(14.4)),
         ('GB', -1.5, 53.3, N(17.8), N(19.9)), ('FR', 2.4, 47.6, N(18.0), N(19.9)),
         ('DE', 13.4, 53.6, D9(1.0), D9(4.4)), ('SU', 37.62, 56.55, D9(4.4), D9(10.6)),
         ('WF', 22.47, 53.19, D10(16.4), D10(22.6)), ('CA', -75.7, 47.4, D10(35.4), D10(43.2)),
         ('SU', 37.62, 56.55, D10(51.4), D10(62.8)),
         ('GB', -1.5, 53.3, D12(5.4), D12(12.0)), ('FR', 2.4, 47.6, D12(6.6), D12(12.0)),
         ('SU', 37.62, 56.55, D14(41.2), D14(55.0))]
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
GB_ = (62, 88, 128); DOC = (92, 104, 116)
L, R = 450, 1460
CARDS = [
 # (an, aus, x, y (Mitte), Karte)
 # ---- Intro
 (N(10.6), N(14.2), R, 880, card([('MARSCHALL RYDZ-SMIGLY', 26, WHITE), ('RÜCKZUG HINTER WEICHSEL UND SAN', 21, GREY)], 520)),
 (N(23.2), N(25.4), L, 880, card([('HINTER DER FRONT', 28, WHITE), ('ERSCHIESSUNGEN VON ZIVILISTEN', 21, GREY)], 480)),
 # ---- Tag 8
 (T8(33.0), T8(37.8), R, 880, card([('STEFAN STARZYNSKI', 28, WHITE), ('STADTPRÄSIDENT VON WARSCHAU', 21, GREY)], 480)),
 (T8(40.0), T8(44.8), R, 880, card([('GENERAL WALERIAN CZUMA', 26, WHITE), ('BEFEHLSHABER DER VERTEIDIGUNG', 21, GREY)], 500)),
 (T8(45.4), T8(51.6), L, 880, card([('PANZER-REGIMENT 35', 28, WHITE), ('4. PANZERDIVISION', 21, GREY)], 420, accent=DOC)),
 (T8(57.2), T8(62.9), L, 870, card([('OKW-BERICHT, 8. SEPTEMBER', 26, WHITE), ('„DEUTSCHE TRUPPEN SIND IN', 22, GREY), ('WARSCHAU EINGEDRUNGEN“', 22, GREY)], 500, accent=DOC)),
 (T8(63.2), T8(66.4), L, 880, card([('FALSCH', 32, WHITE), ('DER ANGRIFF WURDE ABGEWIESEN', 21, GREY)], 460)),
 (T8(67.0), T8(70.8), R, 880, card([('AMERIKANISCHER FILMEMACHER', 26, WHITE), ('IN WARSCHAU, 7. BIS 21. SEPTEMBER', 21, GREY)], 520, accent=GB_)),
 (T8(76.0), T8(83.4), L, 880, card([('WIZNA AM NAREW', 28, WHITE), ('RUND 700 POLNISCHE SOLDATEN', 21, GREY)], 460)),
 (T8(84.4), T8(89.9), L, 880, card([('HAUPTMANN WLADYSLAW RAGINIS', 26, WHITE), ('SCHWUR: DIE STELLUNG NICHT LEBEND VERLASSEN', 19, GREY)], 580)),
 (T8(91.0), T8(94.9), L, 880, card([('BEDZIN, OBERSCHLESIEN', 28, WHITE), ('SYNAGOGE IN BRAND GESETZT', 21, GREY)], 460)),
 (T8(95.1), T8(99.6), L, 880, card([('ZAHL DER TOTEN', 28, WHITE), ('BIS HEUTE NICHT GENAU BEKANNT', 21, GREY)], 460)),
 # ---- Tag 9
 (D9(26.8), D9(30.4), L, 880, card([('HOHE PANZERVERLUSTE', 28, WHITE), ('4. PANZERDIVISION', 21, GREY)], 420, accent=DOC)),
 (D9(41.2), D9(45.4), R, 880, card([('GENERAL TADEUSZ KUTRZEBA', 26, WHITE), ('ARMEE POSEN', 21, GREY)], 480)),
 (D9(50.6), D9(53.4), R, 880, card([('SCHLACHT AN DER BZURA', 28, WHITE), ('GRÖSSTER POLNISCHER GEGENANGRIFF', 21, GREY)], 520)),
 (D9(54.0), D9(59.8), L, 880, card([('CIEPIELOW, 9. SEPTEMBER', 28, WHITE), ('74. INFANTERIEREGIMENT ERGIBT SICH', 21, GREY)], 520)),
 (D9(60.2), D9(66.6), L, 880, card([('RUND 250 GEFANGENE ERSCHOSSEN', 26, WHITE), ('29. INFANTERIEDIVISION (MOT.)', 21, GREY)], 520)),
 (D9(66.8), D9(69.6), L, 880, card([('EIN DEUTSCHES FOTO', 28, WHITE), ('DER ERSCHIESSUNG IST ERHALTEN', 21, GREY)], 480, accent=DOC)),
 # ---- Tag 10
 (D10(3.2), D10(8.8), R, 880, card([('30. INFANTERIEDIVISION', 26, WHITE), ('RUND 30 KILOMETER FRONT', 21, GREY)], 460, accent=DOC)),
 (D10(9.2), D10(12.6), R, 880, card([('LECZYCA ZURÜCKEROBERT', 26, WHITE), ('VIELE DEUTSCHE GEFANGENE', 21, GREY)], 460)),
 (D10(13.4), D10(19.4), L, 880, card([('WIZNA, 7. BIS 10. SEPTEMBER', 26, WHITE), ('RUND 700 GEGEN EIN ARMEEKORPS', 21, GREY)], 500)),
 (D10(19.6), D10(22.8), L, 880, card([('WLADYSLAW RAGINIS', 28, WHITE), ('1908 BIS 1939', 21, GREY)], 400)),
 (D10(23.8), D10(29.9), L, 880, card([('BROMBERG, ALTER MARKT', 28, WHITE), ('9. UND 10. SEPTEMBER', 21, GREY)], 440)),
 (D10(30.2), D10(34.0), L, 880, card([('GEISELN ÖFFENTLICH ERSCHOSSEN', 26, WHITE), ('DIE TOTEN BLEIBEN STUNDENLANG LIEGEN', 20, GREY)], 540)),
 (D10(35.0), D10(38.8), L, 880, card([('KANADA ERKLÄRT DEN KRIEG', 28, WHITE), ('OTTAWA, 10. SEPTEMBER 1939', 21, GREY)], 480, accent=GB_)),
 (D10(39.0), D10(43.6), L, 880, card([('ERSTE EIGENE KRIEGSERKLÄRUNG', 26, WHITE), ('IN DER GESCHICHTE KANADAS', 21, GREY)], 500, accent=GB_)),
 (D10(44.0), D10(49.0), L, 880, card([('BRITISCHES EXPEDITIONSKORPS', 26, WHITE), ('ERSTE GROSSE TRANSPORTE NACH CHERBOURG', 20, GREY)], 560, accent=GB_)),
 (D10(49.1), D10(50.9), L, 880, card([('BIS ZUR FRONT: WOCHEN', 26, WHITE)], 420, accent=GB_)),
 # ---- Tag 11
 (D11(14.8), D11(18.2), R, 880, card([('AUS DEM GEGENANGRIFF', 26, WHITE), ('WIRD EIN KESSEL', 26, WHITE)], 440)),
 (D11(18.4), D11(21.4), L, 880, card([('ARMEE PRUSY ZERSCHLAGEN', 26, WHITE), ('RESTE IN GEFANGENSCHAFT', 21, GREY)], 460)),
 (D11(28.2), D11(32.6), L, 880, card([('FESTUNG PRZEMYSL', 28, WHITE), ('AM SAN', 21, GREY)], 400)),
 # ---- Tag 12
 (D12(0.6), D12(5.2), L, 880, card([('OBERSTER KRIEGSRAT', 28, WHITE), ('ABBEVILLE, 12. SEPTEMBER', 21, GREY)], 440, accent=GB_)),
 (D12(5.4), D12(12.4), L, 880, card([('CHAMBERLAIN UND DALADIER', 26, WHITE), ('BILLIGEN DIE ENTSCHEIDUNG GAMELINS', 20, GREY)], 520, accent=GB_)),
 (D12(13.0), D12(18.6), L, 880, card([('SAAR-OFFENSIVE ANGEHALTEN', 26, WHITE), ('HALT VOR DEM WESTWALL', 21, GREY)], 480, accent=GB_)),
 (D12(18.8), D12(22.8), L, 880, card([('MATERIAL FÜR POLEN', 26, WHITE), ('ABER KEINE ENTLASTUNG IM WESTEN', 21, GREY)], 500, accent=GB_)),
 (D12(23.8), D12(29.0), L, 880, card([('ADMIRAL WILHELM CANARIS', 26, WHITE), ('CHEF DER ABWEHR', 21, GREY)], 460, accent=DOC)),
 (D12(29.2), D12(33.2), L, 880, card([('WILHELM KEITEL', 28, WHITE), ('CHEF DES OBERKOMMANDOS DER WEHRMACHT', 20, GREY)], 540, accent=DOC)),
 (D12(33.4), D12(39.0), L, 870, card([('WARNUNG', 28, WHITE), ('ERSCHIESSUNGEN IN POLEN GEPLANT', 21, GREY), ('VOR ALLEM ADEL UND GEISTLICHKEIT', 21, GREY)], 520, accent=DOC)),
 (D12(39.2), D12(44.4), L, 860, card([('„BEREITS ENTSCHIEDEN“', 28, WHITE), ('ZWISCHEN HITLER UND GÖRING', 21, GREY),
                                      ('QUELLE: AUSSAGE ERWIN LAHOUSEN, NÜRNBERG 1945', 17, GREY)], 540, accent=DOC)),
 (D12(45.4), D12(51.6), L, 880, card([('1. GEBIRGSDIVISION', 28, WHITE), ('OBERST FERDINAND SCHÖRNER', 21, GREY)], 440, accent=DOC)),
 (D12(52.4), D12(55.4), L, 880, card([('DER KAMPF UM LEMBERG BEGINNT', 26, WHITE)], 480)),
 # ---- Tag 13
 (D13(9.2), D13(12.0), R, 880, card([('RUND 250 BRÄNDE', 30, WHITE)], 380)),
 (D13(12.2), D13(17.2), R, 880, card([('RUND 350.000 JÜDISCHE EINWOHNER', 26, WHITE), ('DAZU TAUSENDE FLÜCHTLINGE', 21, GREY)], 520)),
 (D13(17.4), D13(20.4), R, 880, card([('ABENDS: ROSCH HA-SCHANA', 26, WHITE), ('JÜDISCHES NEUJAHRSFEST', 21, GREY)], 460)),
 (D13(21.0), D13(25.0), L, 880, card([('FRAMPOL', 30, WHITE), ('KEIN MILITÄR, KEINE FLUGABWEHR', 21, GREY)], 460)),
 (D13(25.2), D13(31.6), L, 880, card([('VIII. FLIEGERKORPS', 28, WHITE), ('WOLFRAM VON RICHTHOFEN', 21, GREY)], 440, accent=DOC)),
 (D13(39.5), D13(42.4), L, 880, card([('VIELE HISTORIKER:', 26, WHITE), ('EIN ERPROBUNGSANGRIFF', 22, GREY)], 440)),
 # ---- Tag 14
 (D14(0.2), D14(3.6), L, 880, card([('GDYNIA BESETZT', 28, WHITE), ('DER EINZIGE GROSSE HAFEN POLENS', 21, GREY)], 480)),
 (D14(3.8), D14(8.8), L, 880, card([('OBERST STANISLAW DABEK', 26, WHITE), ('SCHONT DIE STADT, KÄMPFT AUF DER KÄMPE', 20, GREY)], 540)),
 (D14(14.4), D14(18.4), L, 880, card([('XIX. ARMEEKORPS', 28, WHITE), ('GENERAL HEINZ GUDERIAN', 21, GREY)], 420, accent=DOC)),
 (D14(18.6), D14(21.2), L, 880, card([('PRZEMYSL BESETZT', 28, WHITE)], 380, accent=DOC)),
 (D14(21.8), D14(27.4), L, 880, card([('U 39', 30, WHITE), ('ANGRIFF AUF DIE ARK ROYAL', 21, GREY)], 420, accent=DOC)),
 (D14(27.6), D14(30.4), L, 880, card([('TORPEDOS EXPLODIEREN ZU FRÜH', 26, WHITE)], 480, accent=GB_)),
 (D14(30.6), D14(33.4), L, 880, card([('ZERSTÖRER FAULKNOR, FIREDRAKE, FOXHOUND', 22, WHITE), ('WASSERBOMBEN', 21, GREY)], 560, accent=GB_)),
 (D14(33.6), D14(40.4), L, 880, card([('ERSTES VERLORENES DEUTSCHES U-BOOT', 24, WHITE), ('DIE GANZE BESATZUNG ÜBERLEBT', 21, GREY)], 540, accent=DOC)),
 (D14(55.8), D14(59.4), L, 880, card([('WARSCHAU', 30, WHITE), ('FAST EINGESCHLOSSEN', 21, GREY)], 400)),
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
MH = 470
MEDIA = [
 # ---- Tag 8
 (T8(29.9), T8(32.5), 'clip', 'barr', 'BARRIKADEN IN WARSCHAU', (20.98, 52.23, 'L'), 0.50, MH, None),
 (T8(32.5), T8(39.6), 'clip', 'dig', 'EINWOHNER HEBEN GRÄBEN AUS', (20.98, 52.23, 'L'), 0.50, MH, None),
 (T8(39.7), T8(44.9), 'clip', 'barr2', 'WARSCHAU, SEPTEMBER 1939', (20.98, 52.23, 'L'), 0.50, MH, None),
 (T8(66.6), T8(70.9), 'clip', 'bryan', 'JULIEN BRYAN', (20.98, 52.23, 'L'), 0.50, MH, None),
 (T8(71.0), T8(74.6), 'clip', 'street', 'WARSCHAU, SEPTEMBER 1939', (20.98, 52.23, 'L'), 0.50, MH, None),
 # ---- Tag 9
 (D9(21.8), D9(26.6), 'clip', 'pz12', 'DEUTSCHE LEICHTE PANZER', (20.95, 52.22, 'L'), 0.50, MH, None),
 # ---- Tag 11
 (D11(7.4), D11(11.7), 'clip', 'fighters', 'LUFTWAFFE', (19.7, 51.95), 0.50, MH, None),
 (D11(21.6), D11(25.2), 'clip', 'pow1', 'POLNISCHE KRIEGSGEFANGENE', (21.3, 51.3), 0.50, MH, None),
 # ---- Tag 13
 (D13(0.2), D13(4.0), 'clip', 'plane', 'FLUGZEUG ÜBER WARSCHAU', (20.97, 52.24, 'L'), 0.50, MH, None),
 (D13(4.1), D13(8.9), 'clip', 'bombing', 'DEUTSCHER LUFTANGRIFF', (20.97, 52.24, 'L'), 0.50, MH, None),
 (D13(9.0), D13(12.0), 'clip', 'fire2', 'BRÄNDE IN WARSCHAU', (20.97, 52.24, 'L'), 0.50, MH, None),
 (D13(12.1), D13(17.2), 'clip', 'bombed', 'WARSCHAU, SEPTEMBER 1939', (20.97, 52.24, 'L'), 0.50, MH, None),
 (D13(17.3), D13(20.3), 'clip', 'refug', 'FLÜCHTLINGE IN WARSCHAU', (20.97, 52.24, 'L'), 0.50, MH, None),
 (D13(42.8), D13(47.8), 'clip', 'wreck', 'ZERSTÖRTES POLNISCHES GERÄT', (20.0, 52.2), 0.50, MH, None),
 # ---- Tag 14
 (D14(8.9), D14(12.8), 'clip', 'smoke', 'KÄMPFE AN DER KÜSTE', (18.5, 54.55, 'R'), 0.50, MH, None),
]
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
    if m[2] == 'photo': PHOTOS[m[3]] = load_photo(m[3], m[8])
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
        sd.line(R, fill=(0, 0, 0, int(150*al/255)), width=(wd+4)*S, joint='curve')
        dash, gap = 16*S, 9*S; pos = 0
        for i in range(1, len(R)):
            x0, y0 = R[i-1]; x1, y1 = R[i]; seg = math.hypot(x1-x0, y1-y0)
            if seg <= 1e-6: continue
            s0 = 0
            while s0 < seg:
                ph = (pos + s0) % (dash+gap)
                if ph < dash:
                    e = min(seg, s0 + dash-ph)
                    d.line([(x0+(x1-x0)*s0/seg, y0+(y1-y0)*s0/seg), (x0+(x1-x0)*e/seg, y0+(y1-y0)*e/seg)], fill=(255, 255, 255, al), width=wd*S)
                    s0 = e
                else: s0 += dash+gap-ph
            pos += seg
        if lp < dd.get('pmax', 1.0)*0.999 and R:
            x, y = R[-1]; d.ellipse([x-(wd+3)*S, y-(wd+3)*S, x+(wd+3)*S, y+(wd+3)*S], fill=(255, 255, 255, al))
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
def tlab_layer(img, t, scr):
    for txt, lon, lat, sz, a0, a1 in TLAB:
        v = win(t, a0, a1, 0.4, 0.45)
        if v <= 0: continue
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
DOTVIS = [(T8(80.2), T8(90.4)), (D10(12.4), DOTS_END)]
def dots_layer(img, t, scr):
    vv = max(win(t, a, b, 0.3, 0.6) for a, b in DOTVIS)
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
        blit(img, crd, 960+dx, H - 70 - crd.shape[0]/2, 1.0, 0, v, cache=False)
    return img
# Frampol: Schema (Straßenraster, Marktplatz, Zerstörung)
FR0, FR1 = D13(32.0), D13(41.8)
def _frampol_base():
    n = 7; cell = 60; m = 38; sz = n*cell + 2*m
    blocks = []
    for i in range(n):
        for j in range(n):
            if 2 <= i <= 4 and 2 <= j <= 4: continue          # Marktplatz in der Mitte
            blocks.append((m + i*cell + 7, m + j*cell + 7, m + (i+1)*cell - 7, m + (j+1)*cell - 7))
    r = np.random.default_rng(21); order = r.permutation(len(blocks))
    tdest = {int(b): D13(32.9) + 4.6*k/len(blocks) + r.uniform(0, 0.35) for k, b in enumerate(order[:int(len(blocks)*0.8)])}
    return sz, blocks, tdest, m, cell, n
FRB = _frampol_base()
def frampol_layer(img, t):
    v = win(t, FR0, FR1, 0.5, 0.6)
    if v <= 0: return img
    sz, blocks, tdest, m, cell, n = FRB
    k = 2; capH = 60
    im = Image.new('RGBA', ((sz+28)*k, (sz+28+capH)*k), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    o = 14*k
    d.rectangle([0, 0, im.width-1, im.height-1], fill=(14, 15, 18, 245), outline=(196, 198, 202, 255), width=2*k)
    d.rectangle([o, o, o+sz*k, o+sz*k], fill=(40, 42, 46, 255))
    # Marktplatz
    d.rectangle([o+(m+2*cell+7)*k, o+(m+2*cell+7)*k, o+(m+5*cell-7)*k, o+(m+5*cell-7)*k], fill=(70, 72, 76, 255), outline=(150, 152, 156, 255), width=k)
    for bi, (x0, y0, x1, y1) in enumerate(blocks):
        td = tdest.get(bi)
        f = float(ss(t, td, td+0.4)) if td is not None else 0.0
        c0 = np.array([182, 184, 188]); c1 = np.array([64, 60, 58])
        col = tuple(int(v_) for v_ in c0*(1-f) + c1*f)
        d.rectangle([o+x0*k, o+y0*k, o+x1*k, o+y1*k], fill=col+(255,))
        if td is not None and 0 < t-td < 0.5:
            a = int(255*(1-(t-td)/0.5)); cx, cy = o+(x0+x1)/2*k, o+(y0+y1)/2*k; rr = (12 + 30*(t-td))*k
            d.ellipse([cx-rr, cy-rr, cx+rr, cy+rr], outline=(240, 236, 228, a), width=3*k)
    d.text((im.width/2, (sz+28+capH/2)*k), 'FRAMPOL (SCHEMA)', font=font(26*k), fill=WHITE+(255,), anchor='mm')
    a = np.array(im.resize((im.width//k, im.height//k), Image.LANCZOS)).astype(np.float32)/255
    a[..., :3] *= a[..., 3:4]
    img = img*(1-0.25*v)
    e = ease(min(1, (t-FR0)/0.5))
    blit(img, a, W*0.73, H*0.50, 0.95 + 0.05*e, 0, v, cache=False)
    return img
# ---------------------------------------------------------------- Datum
DATE_PEAKS = [d[0] + PEAK for d in DATES]
def date_layer(img, t):
    """Datum bleibt oben rechts, feste Größe; beim Wechsel rollen die Ziffern und es leuchtet kurz auf"""
    if t < DATES[0][0]: return img
    dv = float(1 - ss(t, P0+0.6, P0+1.6)*(1-ss(t, TAG8_0-1.6, TAG8_0-0.6)))   # während des Titels ausgeblendet
    if dv <= 0.003: return img
    mv = float(ss(t, END0, END0+1.3))                      # Schluss: Datum wandert zur Mitte
    dv *= 1 - float(ss(t, ENDZ+1.0, ENDZ+2.0))
    if dv <= 0.003: return img
    img = img*(1-0.55*DSH*ss(t, DATES[0][0], DATES[0][0]+0.8)*dv*(1-mv))
    idx = max(i for i, d in enumerate(DATES) if d[0] <= t)
    t0, day, mon, wd = DATES[idx]
    prev = DATES[idx-1] if idx > 0 else None
    u = (t - t0)/TRD
    if u < 1:
        pul = math.exp(-((t - t0 - PEAK)/0.55)**2)          # Puls
        roll = ss(u, 0.22, 0.62) if prev is not None else 1.0
        fade = ss(u, 0.0, 0.25) if prev is None else 1.0
    else:
        pul = 0.0; roll = 1.0; fade = 1.0
    pul = max(pul, math.exp(-((t - (TAG8_0-0.6))/0.5)**2))   # Wiederkehr zu Tag 1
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
    s = 1.0 + 0.035*t/9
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
    al = int(255*ss(t, 7.15, 7.8))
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
TITLES = [('main', TITLE0, TITLE1, [('DER ZWEITE WELTKRIEG', 92, WHITE, -10), ('DIE ZWEITE WOCHE', 44, (196, 204, 214), 72)], 0.0),
          ('tag8', TITLE1 + 0.2, TAG8_0 + 0.9, [('TAG 8', 96, WHITE, 0), ('FREITAG, 8. SEPTEMBER 1939', 34, (196, 204, 214), 64)], 1.0)]
TITLES += [(f'tag{d}', g + 0.15, g + DG + 0.6, [(f'TAG {d}', 96, WHITE, 0), (f'{wd}, {d}. SEPTEMBER 1939', 34, (196, 204, 214), 64)], 1.0)
           for g, d, wd in DAYCARDS]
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
# ---------------------------------------------------------------- Amerika 1939 (CShapes, Alaska aus Natural Earth)
def _am_polys():
    d = json.load(open(f'{WK}/dl/cshapes.geojson'))
    out = {}
    for f in d['features']:
        p = f['properties']
        if p['cntry_name'] not in ('United States of America', 'Canada', 'Mexico'): continue
        if not (p['gwsyear'] <= 1939 < p['gweyear']): continue
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        out.setdefault(p['cntry_name'], []).extend(np.array(pp[0], np.float64) for pp in polys)
    ne = json.load(open(f'{WK}/dl/ne_50m_admin_0_countries.geojson'))
    for f in ne['features']:
        if f['properties'].get('ADM0_A3') != 'USA': continue
        g = f['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
        for pp in polys:
            a = np.array(pp[0], np.float64)
            if a[:, 1].mean() > 51 and a[:, 0].mean() < -129: out['United States of America'].append(a)   # Alaska (Territorium)
    return out
AMP = _am_polys()
CA_LAB = text_sprite('KANADA', 34*1.25, 0.3*0.65, 0.0)
AM_LAB = [(text_sprite('VEREINIGTE STAATEN', 22*1.25, 0.25*0.65, 0.0), -98.0, 39.3)]
def _proj_np(cam, lon, lat, fov=28):
    f = (H/2)/math.tan(math.radians(fov/2)); L, P = math.radians(cam['lon0']), math.radians(cam['lat0']); D = cam['D']
    E = np.array([-math.sin(L), math.cos(L), 0]); F = np.array([math.cos(P)*math.cos(L), math.cos(P)*math.sin(L), math.sin(P)]); N_ = np.cross(F, E)
    la, lo = np.radians(lat), np.radians(lon)
    w = np.stack([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)], -1)
    x, y, z = w@E, w@N_, w@F; dz = D - z
    return W/2 + x/dz*f, H/2 - y/dz*f, z > 1/D + 0.02
def usa_layer(img, t, cam, gmix):
    """Kanada 1939 hervorgehoben (ohne Neufundland), Nachbarn gedämpft"""
    a = float(ss(t, USA1+0.2, USA2-0.2)*(1-ss(t, USA3, USA3+0.6)))*gmix
    if a <= 0.003: return img
    k = 2
    fillC = np.zeros((H*k, W*k), np.uint8); fillO = np.zeros_like(fillC); edge = np.zeros_like(fillC)
    for name, polys in AMP.items():
        for pp in polys:
            x, y, v = _proj_np(cam, pp[:, 0], pp[:, 1])
            if not v.all(): continue
            q = np.round(np.stack([x, y], -1)*k*16).astype(np.int32)
            cv2.fillPoly(fillC if name == 'Canada' else fillO, [q], 255, cv2.LINE_AA, 4)
            cv2.polylines(edge, [q], True, 255, 2*k, cv2.LINE_AA, 4)
    fC = cv2.resize(fillC, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    fO = cv2.resize(fillO, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    ed = cv2.resize(edge, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    lum = img.mean(axis=2, keepdims=True)
    ca = np.clip((img*0.35 + lum*0.65)*0.75 + np.array([0.24, 0.16, 0.16], np.float32), 0, 1)
    ot = (img*0.4 + lum*0.6)*0.6
    img = img*(1-fC[..., None]*0.8*a) + ca*fC[..., None]*0.8*a
    img = img*(1-fO[..., None]*0.6*a) + ot*fO[..., None]*0.6*a
    gl = cv2.GaussianBlur(ed*fC, (0, 0), 5)*1.3 + cv2.GaussianBlur(ed*fC, (0, 0), 1.5)*0.6
    img = img*(1-ed[..., None]*0.7*a) + np.array([0.06, 0.06, 0.07], np.float32)*ed[..., None]*0.7*a
    img = img + np.clip(gl, 0, 1)[..., None]*np.array([0.75, 0.82, 0.95], np.float32)*0.30*a
    pr = make_proj(cam, W, H)
    x, y = pr(-100.0, 57.5); b, g, kk = CA_LAB; blit(img, b, x, y, 0.55, 0, a)
    for (b, g, kk), lo, la in AM_LAB:
        x, y = pr(lo, la); blit(img, b, x, y, 0.5, 0, a*0.75)
    return img
# ---------------------------------------------------------------- Bild t
def ref_scale(skm): return (S2/skm)**0.5
def render(fi):
    t = fi/FPS
    if t < 9.2:
        q = quote_frame(t)
        if t > 8.4:          # weich in den Globus, ohne Schwarz
            k_ = float(ss(t, 8.4, 9.2)); q = q*(1-k_) + globe_frame(fi)*k_
        return finish(q, fi)
    gmix = 0.0; gimg = None; gcam = None; TR = in_trans(t)
    if t < GLOBE_T1:
        gimg = globe_frame(fi); gcam = globe_cam(t)
        gmix = 1 - ss(t, GLOBE_T1-XF, GLOBE_T1)
    elif TR or in_usa(t):
        gcam = vcam(t) if TR else vcam_usa(t)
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
    if in_usa(t) and gmix > 0: img = usa_layer(img, t, gcam, gmix)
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
    if gmix < 1: img = tlab_layer(img, t, scr)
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
    img = frampol_layer(img, t)
    img = media_layer(img, t)
    img = title_layer(img, t)
    img = date_layer(img, t)
    return finish(img, fi)
# ---------------------------------------------------------------- Ausgabe
if __name__ == '__main__':
    if os.environ.get('CAMS'):     # Globus-Kameras der Übergänge für globe_w2.py
        out = {}
        for fi in list(range(int(P0*FPS), int(TAG8_0*FPS)+2)) + list(range(int(USA0*FPS)+1, int(USA5*FPS)+1)) + list(range(int(ENDZ*FPS)+1, int(DUR*FPS)+2)):
            c = vcam_usa(fi/FPS) if in_usa(fi/FPS) else vcam(fi/FPS)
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
