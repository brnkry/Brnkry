# Intro "Der Zweite Weltkrieg, Tag für Tag" v2: Bildrenderer (Teil i von n)
# python3 intro_v2.py WK CV ARCH MED OUT part nparts [zeiten...]
#   CV: Kartenleinwände, ARCH: Archivclips (raw), MED: Fotos + mosaic.png, OUT: Ausgabe (globe/, outro/)
import sys, os, json, math, numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tl import T, N, OFF, VOICE_END, QUOTE, quote_times, P0, SEG1, SEG2, SEG3, TITLE0, TITLE1, TAG1_0, DUR, T1, DATES, TRD, PEAK, T2, DAYCARDS, DG, DAY2_0, T3, TAG2_LEN, VE3, END0, ENDZ, ENDG, ENDS, ENDTV
WK, CV, ARCH, MED, OUT = sys.argv[1:6]
PART, NP = int(sys.argv[6]), int(sys.argv[7])
ONLY = [float(x) for x in sys.argv[8:]]
W, H, FPS = 1920, 1080, 25
FONT = f'{WK}/fonts/Quarterback.otf'
WHITE = (240, 238, 232)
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
GLOBE_T0, GLOBE_T1, XF = 9.0, 22.0, 2.0           # Intro-Globus; Überblendung zur Karte XF s vor GLOBE_T1
FOVF = (1080/2)/math.tan(math.radians(14))
def kmpx_of_D(D): return (D-1)*6371/FOVF
def globe_cam(t):
    u1 = ease((t-GLOBE_T0)/(GLOBE_T1-XF-0.4-GLOBE_T0)); u2 = 1-(1-u1)**2.2
    uD = ease((t-GLOBE_T0)/(GLOBE_T1-GLOBE_T0))
    return dict(lon0=-38 + (17+38)*u2, lat0=22 + (51-22)*ease(u1*1.1), D=7.5*(2.25/7.5)**uD)
def globe_frame(fi, sub='globe'):
    p = f'{OUT}/{sub}/{fi:05d}.jpg'
    return cv2.cvtColor(cv2.imread(p), cv2.COLOR_BGR2RGB).astype(np.float32)/255
# ---------------------------------------------------------------- Kamera (Karte)
# Kameraschlüssel: (t, lon, lat, km/px)
def S_of(canvas, k=1.0):
    """km/px, bei dem die Leinwand das Bild füllt (k: Zoomfaktor)"""
    c = [x for x in CANV if x.name == canvas][0]
    return 1/(c.ppk(c.cam['lon0'], c.cam['lat0'])*W/c.W)/k
S1 = S_of('C1'); S2 = S_of('C2')
KEYS = [
 (GLOBE_T1, 17.0, 51.0, S1), (GLOBE_T1+2.6, 21.5, 54.6, S1*0.68), (T(15.3)+0.3, 21.0, 52.6, S2*0.98),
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
 (T(105.9), 19.3, 52.4, S2*0.98), (P0, 19.2, 52.3, S2*1.02),
 # ---- Tag 1
 (TAG1_0, 19.4, 52.0, S2*1.02), (T1(8.6), 19.3, 51.95, S2*0.99), (T1(19.6), 19.4, 51.6, S2*0.95), (T1(21.4), 19.9, 49.5, S2*0.45),
 (T1(22.4), 19.9, 49.5, S2*0.44), (T1(24.2), 18.656, 54.352, S2*0.10), (T1(36.5), 18.656, 54.352, S2*0.085), (T1(50.8), 18.66, 54.34, S2*0.09),
 (T1(52.6), 18.72, 54.25, S2*0.28), (T1(56.4), 18.72, 54.25, S2*0.27), (T1(58.4), 16.3, 52.6, S2*0.78), (T1(72.0), 16.4, 52.5, S2*0.74),
 (T1(73.8), 19.0, 50.85, S2*0.30), (T1(79.2), 18.98, 50.86, S2*0.28), (T1(81.0), 20.3, 53.15, S2*0.34), (T1(86.9), 20.3, 53.15, S2*0.32),
 (T1(88.8), 17.25, 53.7, S2*0.24), (T1(113.4), 17.22, 53.7, S2*0.21), (T1(115.6), 8.0, 50.0, S1*0.62), (T1(124.9), 8.2, 50.0, S1*0.60),
 (T1(126.7), 12.0, 46.0, S1*0.56), (T1(129.6), 12.2, 46.3, S1*0.55),
 # ---- Tag 2 (Tafel in der Pause davor; Kamera fliegt schon)
 (T2(-0.4), 17.9, 53.5, S2*0.42), (T2(5.8), 18.0, 53.5, S2*0.37), (T2(6.8), 18.3, 53.6, S2*0.50), (T2(9.2), 18.3, 53.65, S2*0.47),
 (T2(10.6), 18.665, 54.405, S2*0.11), (T2(16.2), 18.665, 54.405, S2*0.095), (T2(17.6), 18.95, 54.33, S2*0.22), (T2(29.0), 18.95, 54.33, S2*0.19),
 (T2(30.8), 3.0, 51.6, S1*0.40), (T2(37.0), 3.2, 51.5, S1*0.37), (T2(38.2), 6.5, 47.5, S1*0.55), (T2(39.8), 6.6, 47.4, S1*0.54),
 (T2(41.0), 1.5, 51.6, S1*0.36), (T2(51.9), 1.7, 51.5, S1*0.32),
 # ---- Tag 3
 (T2(52.4), 6.8, 52.2, S1*0.42), (T2(57.4), 7.0, 52.2, S1*0.40), (T2(58.8), 13.4, 52.52, S2*0.40), (T2(76.0), 13.4, 52.52, S2*0.33),
 (T2(77.4), 2.0, 51.2, S1*0.40), (T2(82.2), 2.2, 51.0, S1*0.37), (T2(83.0), 2.5, 49.5, S1*0.40), (T2(85.3), 2.5, 49.5, S1*0.38),
 (T2(86.4), 10.0, 50.0, S1*0.62), (T2(91.4), 10.0, 50.0, S1*0.59), (T2(92.4), 0.0, 54.0, S1*0.50), (T2(95.8), 0.2, 54.0, S1*0.47),
 (T2(97.2), 18.0, 53.12, S2*0.24), (T2(123.2), 18.0, 52.85, S2*0.17), (T2(124.6), 19.4, 50.6, S2*0.38), (T2(128.4), 19.6, 50.5, S2*0.40),
 (T2(130.4), -9.0, 55.8, S1*0.42), (T2(149.6), -9.2, 55.8, S1*0.37), (T2(151.2), 14.8, 52.9, S2*0.70), (T2(154.2), 14.9, 52.9, S2*0.66),
 # ---- Tag 4
 (T2(155.0), 4.5, 54.0, S1*0.40), (T2(163.8), 5.0, 54.0, S1*0.36), (T2(165.0), 7.6, 53.8, S1*0.27), (T2(174.4), 7.8, 53.8, S1*0.25),
 (T2(175.6), 19.12, 50.81, S2*0.30), (T2(184.6), 19.12, 50.81, S2*0.26), (T2(186.4), 15.0, 48.0, S1*0.70), (T2(TAG2_LEN), 15.0, 48.0, S1*0.67),
 # ---- Tag 5
 (T3(-0.4), 17.9, 53.55, S2*0.40), (T3(10.6), 18.1, 53.5, S2*0.34), (T3(14.4), 18.0, 53.12, S2*0.22), (T3(18.6), 18.0, 53.12, S2*0.19),
 (T3(20.0), 20.0, 51.7, S2*0.50), (T3(24.8), 20.1, 51.75, S2*0.46), (T3(32.9), 4.0, 50.5, S1*0.72), (T3(35.0), 4.5, 50.5, S1*0.68),
 # ---- Tag 6
 (T3(35.9), 19.94, 50.1, S2*0.26), (T3(39.6), 19.94, 50.1, S2*0.23), (T3(40.8), 20.2, 51.7, S2*0.72), (T3(47.6), 20.2, 51.7, S2*0.68),
 (T3(50.4), 0.5, 51.8, S1*0.11), (T3(66.6), 0.5, 51.8, S1*0.10), (T3(67.8), 22.3, 52.0, S2*0.34), (T3(73.4), 22.2, 52.0, S2*0.32),
 (T3(74.4), 20.2, 52.05, S2*0.31), (T3(81.2), 20.3, 52.05, S2*0.29),
 # ---- Tag 7
 (T3(82.0), 18.665, 54.405, S2*0.10), (T3(99.6), 18.665, 54.405, S2*0.085), (T3(100.8), 6.8, 49.2, S1*0.095), (T3(112.2), 6.8, 49.2, S1*0.085),
 (T3(113.6), 17.0, 52.3, S2*0.66), (T3(128.4), 17.3, 52.2, S2*0.62), (T3(129.6), 8.0, 50.5, S1*0.62), (T3(139.4), 8.5, 50.5, S1*0.60),
 (T3(140.4), 20.4, 51.85, S2*0.36), (ENDZ, 20.5, 51.9, S2*0.33), (DUR+1, 20.5, 51.9, S2*0.33),
]
for a_, b_ in zip(KEYS, KEYS[1:]): assert b_[0] > a_[0], (a_, b_)
# ---- Übergang Karte -> Globus (Titel) -> Karte: eine stetige Kamera über D (Globusabstand)
def D_of(skm): return 1 + 1.25*skm/S1
def skm_of(D): return S1*(D-1)/1.25
def vcam(t):
    if t > ENDZ: return vcam_end(t)
    la, pa, ka = KEYS[[k[0] for k in KEYS].index(P0)][1:]
    lb, pb, kb = KEYS[[k[0] for k in KEYS].index(TAG1_0)][1:]
    Da, Db, D1, D2 = D_of(ka), D_of(kb), 6.0, 6.4
    def lg(a, b, u): return 1 + math.exp(math.log(a-1) + (math.log(b-1)-math.log(a-1))*u)
    if t < P0 + SEG1:
        u = ease((t-P0)/SEG1); return dict(lon0=la+(4-la)*u, lat0=pa+(44-pa)*u, D=lg(Da, D1, u))
    if t < P0 + SEG1 + SEG2:
        u = (t-P0-SEG1)/SEG2; return dict(lon0=4+4*u, lat0=44+1*u, D=D1+(D2-D1)*u)
    u = ease((t-P0-SEG1-SEG2)/SEG3); return dict(lon0=8+(lb-8)*u, lat0=45+(pb-45)*u, D=lg(D2, Db, u))
_endc = {}
def vcam_end(t):
    """Schluss: Karte -> Globus (D 6) -> Globus schrumpft schnell"""
    if 'a' not in _endc:
        lon, lat, skm = cam_at(ENDZ); _endc['a'] = (lon, lat, D_of(skm))
    la, pa, Da = _endc['a']
    def lg(a, b, u): return 1 + math.exp(math.log(a-1) + (math.log(b-1)-math.log(a-1))*u)
    if t < ENDG:
        u = ease((t-ENDZ)/(ENDG-ENDZ)); return dict(lon0=la+(15-la)*u, lat0=pa+(49-pa)*u, D=lg(Da, 6.0, u))
    u = (t-ENDG)/(DUR-ENDG)                 # Globus steht, dreht sich kaum, Bild wird dunkel
    return dict(lon0=15 - 1.5*u, lat0=49.0, D=6.0 + 0.25*u)
def in_trans(t): return P0 < t < TAG1_0 or t > ENDZ
# USA (5. September): Karte -> Globus, Drehung nach Amerika, zurück zur Karte
USA0, USA1, USA2, USA3, USA4, USA5 = T3(24.8), T3(25.6), T3(26.8), T3(31.0), T3(32.0), T3(32.9)
USAC = (-70.0, 38.0, 3.4)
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
FIT = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'labelfit.json')))
for k, (txt, lon, lat, sz, tr, bend, rot) in list(LAB.items()):
    if k in FIT and k != 'DZ': lon, lat = FIT[k][0], FIT[k][1]; LAB[k] = (txt, lon, lat, sz, tr, bend, rot)
    SPR[k] = (text_sprite(txt, sz*1.25, tr*0.65, bend), lon, lat, sz, rot, 255)
TXW = {k: SPR[k][0][0].shape[1] - 2*int(SPR[k][3]*1.25*2*1.2) for k in LAB}
for txt, lon, lat, sz, tr, bend, rot, al in REG:
    SPR[txt] = (text_sprite(txt, sz*1.25, tr*0.65, bend, color=(214, 220, 228)), lon, lat, sz, rot, al)
CITY = {'MOSKAU': (37.62, 55.75), 'BERLIN': (13.40, 52.52), 'WARSCHAU': (21.01, 52.23), 'LONDON': (-0.13, 51.51), 'PARIS': (2.35, 48.86),
        'ROM': (12.50, 41.90), 'DANZIG': (18.65, 54.35), 'KRAKAU': (19.94, 50.06), 'KÖNIGSBERG': (20.51, 54.71), 'BRESLAU': (17.03, 51.11),
        'POSEN': (16.93, 52.41), 'GLEIWITZ': (18.67, 50.30), 'DIRSCHAU': (18.78, 54.09), 'WIELUŃ': (18.57, 51.22), 'MOSTY': (18.76, 49.53),
        'WESTERPLATTE': (18.665, 54.405), 'KATTOWITZ': (19.02, 50.26),
        'POLNISCHE POST': (18.657, 54.355), 'MOKRA': (18.95, 50.87), 'MLAWA': (20.38, 53.11), 'KROJANTY': (17.63, 53.72),
        'TUCHEL': (17.86, 53.59), 'STUTTHOF': (19.15, 54.33), 'BROMBERG': (18.00, 53.12), 'TSCHENSTOCHAU': (19.12, 50.81),
        'ATHENIA': (-14.1, 56.7), 'WILHELMSHAVEN': (8.13, 53.52), 'BRUNSBÜTTEL': (9.14, 53.90),
        'PIOTRKÓW': (19.70, 51.41), 'BREST': (23.66, 52.10), 'SAARBRÜCKEN': (7.00, 49.23), 'CANEWDON': (0.74, 51.62),
        'NORTH WEALD': (0.15, 51.72), 'HORNCHURCH': (0.21, 51.54), 'IPSWICH': (1.15, 52.06)}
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
CLEFT = {'DANZIG', 'GLEIWITZ', 'WIELUŃ', 'LONDON', 'DIRSCHAU', 'NORTH WEALD', 'HORNCHURCH'}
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
for k_, ws_ in {'PL': [(T1(12.8), T1(16.2))], 'SK': [(T1(19.8), T1(22.2))], 'DZ': [(T1(51.2), T1(56.4))], 'POLNISCHE POST': [(T1(22.9), T1(26.2))],
                'BERLIN': [(T1(57.2), T1(66.4))], 'MOKRA': [(T1(72.6), T1(79.2))], 'MLAWA': [(T1(79.6), T1(86.6))], 'KROJANTY': [(T1(88.0), T1(103.8))],
                'LONDON': [(T1(114.0), T1(119.6))], 'PARIS': [(T1(114.6), T1(119.6))], 'GB': [(T1(114.0), T1(119.6))], 'FR': [(T1(114.6), T1(119.6))],
                'IT': [(T1(125.4), T1(129.5))], 'ROM': [(T1(125.4), T1(129.5))]}.items():
    GLOW.setdefault(k_, []).extend(ws_)
for k_, ws_ in {'TUCHEL': [(T2(4.6), T2(6.0))], 'WESTERPLATTE': [(T2(11.8), T2(16.0))], 'STUTTHOF': [(T2(18.1), T2(29.4))],
                'LONDON': [(T2(30.2), T2(33.0)), (T2(52.6), T2(54.0)), (T2(77.6), T2(82.0))], 'GB': [(T2(29.8), T2(33.0)), (T2(79.6), T2(82.0)), (T2(155.0), T2(157.6))],
                'ROM': [(T2(37.4), T2(39.9))], 'IT': [(T2(37.4), T2(39.9))],
                'BERLIN': [(T2(56.6), T2(58.6)), (T2(68.4), T2(70.4)), (T2(151.4), T2(152.6))], 'PARIS': [(T2(82.7), T2(85.3))], 'FR': [(T2(82.7), T2(85.3))],
                'BROMBERG': [(T2(96.4), T2(99.5))], 'TSCHENSTOCHAU': [(T2(124.6), T2(126.0)), (T2(177.2), T2(179.4))], 'ATHENIA': [(T2(137.8), T2(141.0))],
                'WILHELMSHAVEN': [(T2(162.0), T2(163.0))], 'BRUNSBÜTTEL': [(T2(163.0), T2(164.0))]}.items():
    GLOW.setdefault(k_, []).extend(ws_)
for k_, ws_ in {'TUCHEL': [(T3(0.0), T3(2.0))], 'BROMBERG': [(T3(14.3), T3(18.6))], 'PIOTRKÓW': [(T3(19.2), T3(23.2))], 'WARSCHAU': [(T3(23.3), T3(24.8)), (T3(67.2), T3(70.0)), (T3(74.0), T3(78.8)), (T3(143.2), END0)],
                'KRAKAU': [(T3(36.0), T3(39.5))], 'CANEWDON': [(T3(50.5), T3(54.0))], 'NORTH WEALD': [(T3(54.4), T3(55.6))], 'HORNCHURCH': [(T3(55.6), T3(56.8))],
                'BREST': [(T3(70.6), T3(72.6))], 'WESTERPLATTE': [(T3(81.9), T3(99.6))], 'SAARBRÜCKEN': [(T3(100.4), T3(102.6))], 'BERLIN': [(T3(114.9), T3(118.4))],
                'PL': [(T3(40.2), T3(45.6)), (T3(124.1), T3(128.2)), (T3(136.1), T3(139.3))], 'DE': [(T3(32.6), T3(33.6)), (T3(8.4), T3(10.8))],
                'GB': [(T3(34.0), T3(34.9)), (T3(133.6), T3(135.4))], 'FR': [(T3(35.0), T3(35.6)), (T3(100.0), T3(102.6)), (T3(134.4), T3(135.4))]}.items():
    GLOW.setdefault(k_, []).extend(ws_)
def glow_at(name, t):
    g = 0
    for a, b in GLOW.get(name, []):
        g = max(g, float(ss(t, a-0.1, a+0.35)*(1-ss(t, b, b+0.9))))
    return g
# Fokus: (an, aus, Länder, Abdunklung)
FOCUS = [(T(6.0), T(9.6), ['DE', 'SU'], 0.45), (T(12.9), T(14.7), ['PL', 'FI', 'EE', 'LV', 'LT', 'DE', 'SU'], 0.35),
         (T(15.0), T(24.2), ['PL'], 0.40),
         (T(26.5), T(29.4), ['GB', 'PL'], 0.5), (T(29.6), T(34.2), ['IT'], 0.5), (T(49.6), T(63.0), ['PL'], 0.40),
         (T(73.1), T(85.9), ['DE'], 0.2), (T(105.0), T(108.6), ['PL'], 0.3),
         (T1(12.8), T1(19.5), ['PL'], 0.35), (T1(19.7), T1(22.3), ['SK'], 0.4), (T1(57.2), T1(66.4), ['DE'], 0.25),
         (T1(114.0), T1(120.0), ['GB', 'FR'], 0.45), (T1(125.4), T1(129.8), ['IT'], 0.45),
         (T2(6.6), T2(9.4), ['PL'], 0.3), (T2(29.6), T2(33.3), ['GB'], 0.45), (T2(37.4), T2(40.0), ['IT'], 0.45), (T2(52.4), T2(57.6), ['GB', 'DE'], 0.35),
         (T2(79.6), T2(82.3), ['GB'], 0.45), (T2(82.7), T2(85.3), ['FR'], 0.45), (T2(85.4), T2(91.6), ['GB', 'FR'], 0.35), (T2(155.0), T2(158.0), ['GB'], 0.35),
         (T3(8.4), T3(10.8), ['DE'], 0.3), (T3(32.8), T3(35.65)+0.6, ['DE', 'GB', 'FR'], 0.4), (T3(40.2), T3(47.2), ['PL'], 0.35),
         (T3(124.1), T3(128.2), ['PL'], 0.4), (T3(133.6), T3(135.6), ['GB', 'FR'], 0.4), (T3(136.1), T3(139.3), ['PL'], 0.4)]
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
 'MOSKAU': [(T(3.9), T(15.0))], 'BERLIN': [(T(5.6), T(10.0)), (T(63.6), T(69.0)), (T(105.2), P0+0.8)],
 'WARSCHAU': [(T(14.8), T(41.0)), (T(49.4), T(73.0)), (T(105.2), P0+0.8)],
 'LONDON': [(T(25.5), T(30.2)), (T(52.6), T(55.6))], 'PARIS': [(T(52.9), T(55.6))], 'ROM': [(T(29.6), T(34.8))],
 'DANZIG': [(T(14.8), T(41.0)), (T(49.4), T(73.0)), (T(86.5), T(100.3)), (T(105.2), P0+0.8)],
 'KRAKAU': [(T(14.8), T(39.5)), (T(55.4), T(72.0)), (T(105.2), P0+0.8)], 'KÖNIGSBERG': [(T(14.8), T(41.0)), (T(55.4), T(72.0)), (T(105.2), P0+0.8)],
 'BRESLAU': [(T(14.8), T(39.5)), (T(55.4), T(72.0)), (T(105.2), P0+0.8)], 'POSEN': [(T(55.4), T(72.0))],
 'MOSTY': [(T(41.0), T(49.2))], 'GLEIWITZ': [(T(72.6), T(86.0))], 'KATTOWITZ': [(T(73.2), T(85.6))],
 'DIRSCHAU': [(T(87.4), T(92.4))], 'WIELUŃ': [(T(92.4), T(95.4)), (T(105.2), P0+0.8)], 'WESTERPLATTE': [(T(95.8), T(105.8))],
}
for k_, ws_ in {'WARSCHAU': [(TAG1_0-0.4, T1(22.6)), (T1(56.8), T1(113.8))], 'BERLIN': [(T1(56.8), T1(72.4))],
                'KRAKAU': [(TAG1_0-0.4, T1(22.6)), (T1(72.0), T1(80.0))], 'BRESLAU': [(TAG1_0-0.4, T1(22.6)), (T1(56.8), T1(80.0))],
                'KÖNIGSBERG': [(TAG1_0-0.4, T1(22.6)), (T1(56.8), T1(72.4)), (T1(79.6), T1(87.6))],
                'DANZIG': [(TAG1_0-0.4, T1(22.9)), (T1(50.8), T1(57.0)), (T1(87.6), T1(113.8))], 'POLNISCHE POST': [(T1(22.9), T1(50.8))],
                'MOKRA': [(T1(72.4), T1(80.0))], 'MLAWA': [(T1(79.4), T1(87.6))], 'KROJANTY': [(T1(87.6), T1(113.8))],
                'LONDON': [(T1(113.6), T1(125.2))], 'PARIS': [(T1(113.6), T1(125.2))], 'ROM': [(T1(124.8), T1(130.2))]}.items():
    CVIS.setdefault(k_, []).extend(ws_)
for k_, ws_ in {'TUCHEL': [(T2(3.8), T2(9.6))], 'DANZIG': [(T2(9.6), T2(29.6)), (T2(96.2), T2(123.6))], 'WESTERPLATTE': [(T2(10.2), T2(17.2))],
                'STUTTHOF': [(T2(17.0), T2(29.6))], 'LONDON': [(T2(29.4), T2(51.9)), (T2(52.3), T2(58.0)), (T2(76.8), T2(96.0)), (T2(154.6), T2(174.6))],
                'PARIS': [(T2(76.8), T2(91.8))], 'ROM': [(T2(37.2), T2(40.2))], 'BERLIN': [(T2(52.3), T2(76.6)), (T2(150.4), T2(154.3))],
                'BROMBERG': [(T2(96.2), T2(123.6))], 'WARSCHAU': [(T2(96.2), T2(129.0))], 'KRAKAU': [(T2(123.8), T2(128.9))],
                'TSCHENSTOCHAU': [(T2(123.8), T2(128.9)), (T2(175.0), T2(184.8))], 'ATHENIA': [(T2(129.4), T2(149.8))],
                'WILHELMSHAVEN': [(T2(158.6), T2(174.6))], 'BRUNSBÜTTEL': [(T2(158.6), T2(174.6))]}.items():
    CVIS.setdefault(k_, []).extend(ws_)
for k_, ws_ in {'TUCHEL': [(T3(-0.6), T3(13.6))], 'BROMBERG': [(T3(-0.6), T3(19.2))], 'DANZIG': [(T3(-0.6), T3(13.6))],
                'PIOTRKÓW': [(T3(19.0), T3(25.4))], 'WARSCHAU': [(T3(19.0), T3(25.4)), (T3(40.4), T3(48.0)), (T3(67.0), T3(81.6)), (T3(113.4), T3(128.9)), (T3(140.0), ENDZ+0.6)],
                'KRAKAU': [(T3(35.6), T3(40.2)), (T3(40.4), T3(48.0))], 'LONDON': [(T3(49.8), T3(67.0)), (T3(129.4), T3(139.6))], 'PARIS': [(T3(129.4), T3(139.6))],
                'CANEWDON': [(T3(50.2), T3(67.0))], 'NORTH WEALD': [(T3(54.2), T3(67.0))], 'IPSWICH': [(T3(56.4), T3(67.0))],
                'BREST': [(T3(67.0), T3(81.6))], 'WESTERPLATTE': [(T3(81.6), T3(100.0))], 'SAARBRÜCKEN': [(T3(100.2), T3(112.6))],
                'BERLIN': [(T3(113.4), T3(128.9)), (T3(129.4), T3(139.6))]}.items():
    CVIS.setdefault(k_, []).extend(ws_)
def cvis(n, t):
    return max([float(ss(t, a, a+0.5)*(1-ss(t, b-0.4, b))) for a, b in CVIS.get(n, [])] + [0])
# Explosionen (Zeit, lon, lat, Stärke)
BURST = [(T(44.4), 18.76, 49.53, 0.8), (T(45.6), 18.77, 49.525, 0.5), (T(77.2), 18.67, 50.30, 0.7),
         (T(90.0), 18.78, 54.09, 1.0), (T(90.6), 18.80, 54.10, 0.7), (T(92.9), 18.57, 51.22, 1.0), (T(93.4), 18.58, 51.21, 0.8),
         (T(93.9), 18.56, 51.23, 0.6), (T(99.3), 18.665, 54.405, 1.0), (T(99.9), 18.668, 54.403, 0.8), (T(100.6), 18.662, 54.407, 0.8),
         (T(101.8), 18.666, 54.404, 0.6), (T(103.4), 18.664, 54.406, 0.7),
         (T1(27.0), 18.657, 54.355, 0.45), (T1(28.6), 18.658, 54.354, 0.35), (T1(33.9), 18.657, 54.355, 0.7),
         (T1(73.6), 18.95, 50.87, 0.4), (T1(74.6), 18.96, 50.86, 0.3), (T1(98.3), 17.63, 53.72, 0.55),
         (T2(12.1), 18.665, 54.405, 0.9), (T2(12.5), 18.668, 54.403, 0.7), (T2(13.6), 18.662, 54.407, 0.8), (T2(14.1), 18.666, 54.404, 0.6),
         (T2(99.1), 18.0, 53.12, 0.35), (T2(131.3), -14.1, 56.7, 0.9), (T2(165.0), 8.13, 53.52, 0.5), (T2(170.6), 8.15, 53.53, 0.8)]
# Pfeile: (Punkte, Breite, an, voll, Rückzug an, Rückzug fertig, Stil)
PLAN = [
 [(15.7, 53.9), (17.0, 53.55), (18.1, 53.25)], [(20.0, 53.85), (19.95, 53.3), (19.85, 52.8)],
 [(16.9, 51.3), (17.9, 51.38), (19.1, 51.55)], [(18.6, 50.25), (19.3, 50.25), (19.9, 50.35)], [(20.0, 49.25), (20.7, 49.6), (21.3, 50.05)],
 [(19.6, 54.05), (19.15, 53.85), (18.75, 53.55)],
]
ARROWS = []
for i, p in enumerate(PLAN):
    ARROWS.append((p, 22 if i < 3 else 17, T(19.8)+i*0.25, T(19.8)+i*0.25+1.4, T(35.2)+i*0.15, T(36.7)+i*0.15, 'plan'))
for i, p in enumerate(PLAN):
    ARROWS.append((p, 22 if i < 3 else 17, T(105.4)+i*0.3, T(105.4)+i*0.3+2.0, P0-0.2+i*0.06, P0+0.7+i*0.06, 'real'))
# Tag 1: Pommern 4.1, Schlesien 5.0, Ostpreußen 6.0, Slowakei 7.6 ; slowakische Truppen 20.0
for i, a0 in [(0, 4.1), (2, 5.0), (3, 5.2), (1, 6.0), (5, 6.2), (4, 7.6)]:
    ARROWS.append((PLAN[i], 22 if i < 3 else 17, T1(a0), T1(a0)+1.6, T1(113.6)+i*0.05, T1(114.8)+i*0.05, 'real'))
ARROWS.append(([(21.2, 49.15), (21.35, 49.4), (21.45, 49.62)], 13, T1(20.0), T1(21.2), T1(113.6), T1(114.8), 'real'))
# Tag 2-4 ('plan' = hohl: Weg/Rückzug/Botschaft)
ARROWS += [
 ([(17.05, 53.42), (17.5, 53.38), (18.05, 53.35), (18.6, 53.33)], 20, T2(2.1), T2(4.6), T2(29.0), T2(29.8), 'real'),      # Guderian
 ([(19.5, 53.95), (19.2, 53.72), (19.0, 53.5)], 16, T2(7.4), T2(8.6), T2(29.0), T2(29.8), 'real'),                   # Zange von Ostpreußen
 ([(18.66, 54.35), (18.9, 54.36), (19.12, 54.33)], 10, T2(19.0), T2(20.4), T2(28.8), T2(29.6), 'plan'),                # Danzig -> Stutthof
 ([(-0.13, 51.51), (6.5, 52.8), (13.2, 52.5)], 14, T2(53.0), T2(55.0), T2(57.4), T2(58.4), 'plan'),                     # Ultimatum
 ([(18.4, 50.55), (18.75, 50.7), (19.05, 50.8)], 14, T2(124.0), T2(125.2), T2(128.6), T2(129.4), 'real'),              # Tschenstochau
 ([(19.9, 50.05), (20.5, 50.1), (21.2, 50.25)], 14, T2(126.4), T2(127.9), T2(128.6), T2(129.4), 'plan'),               # Armee Krakau zieht ab
 ([(13.4, 52.52), (14.8, 53.1), (16.07, 53.5)], 12, T2(151.4), T2(153.0), T2(154.0), T2(154.0)+1.6, 'plan'),          # Sonderzug
 ([(1.2, 52.7), (4.5, 53.6), (8.0, 53.6)], 16, T2(159.0), T2(161.0), T2(174.2), T2(175.0), 'real'),                    # RAF
 ([(1.0, 53.2), (5.0, 54.2), (9.0, 53.95)], 16, T2(159.4), T2(161.4), T2(174.2), T2(175.0), 'real'),
]
# Tag 5-7
ARROWS += [
 ([(17.2, 53.45), (18.0, 53.42), (18.9, 53.42)], 16, T3(6.9), T3(8.2), T3(13.4), T3(14.2), 'real'),                    # Korridor durchschnitten
 ([(18.8, 51.0), (19.3, 51.22), (19.62, 51.37)], 14, T3(19.5), T3(20.8), T3(24.6), T3(25.4), 'real'),                  # Panzer bei Piotrków
 ([(19.85, 51.52), (20.35, 51.86), (20.8, 52.1)], 12, T3(23.4), T3(24.6), T3(24.9), T3(25.6), 'plan'),                 # Weg nach Warschau
 ([(19.1, 50.12), (19.5, 50.09), (19.85, 50.07)], 12, T3(36.1), T3(37.2), T3(39.4), T3(40.2), 'real'),                 # Krakau
 ([(17.6, 52.7), (18.8, 52.6), (19.9, 52.5)], 12, T3(44.0), T3(45.2), T3(47.0), T3(47.8), 'plan'),                     # Rückzug hinter Weichsel/San
 ([(18.4, 51.35), (19.6, 51.45), (20.8, 51.55)], 12, T3(44.2), T3(45.4), T3(47.0), T3(47.8), 'plan'),
 ([(19.6, 50.25), (20.8, 50.4), (21.9, 50.45)], 12, T3(44.4), T3(45.6), T3(47.0), T3(47.8), 'plan'),
 ([(0.17, 51.75), (0.6, 51.92), (1.02, 52.02)], 9, T3(54.4), T3(55.4), T3(60.4), T3(61.2), 'real'),                    # Hurricanes (North Weald)
 ([(0.23, 51.56), (0.75, 51.8), (1.05, 51.98)], 9, T3(55.7), T3(56.6), T3(60.4), T3(61.2), 'real'),                    # Spitfires (Hornchurch)
 ([(21.02, 52.08), (21.9, 51.92), (23.5, 52.0)], 14, T3(68.0), T3(70.6), T3(79.0), T3(79.8), 'plan'),                    # Rydz-Śmigły nach Brest
 ([(21.02, 52.08), (21.9, 51.7), (22.8, 51.4)], 12, T3(71.6), T3(73.2), T3(79.0), T3(79.8), 'plan'),                 # Regierung nach Osten
 ([(21.03, 52.31), (21.45, 52.58), (21.85, 52.78)], 8, T3(79.6), T3(80.6), T3(81.2), T3(81.8), 'plan'),                   # Flüchtlinge
 ([(21.04, 52.1), (21.4, 51.8), (21.8, 51.6)], 8, T3(79.9), T3(80.9), T3(81.2), T3(81.8), 'plan'),
 ([(21.1, 52.16), (21.7, 52.08), (22.3, 52.02)], 8, T3(80.2), T3(81.1), T3(81.2), T3(81.8), 'plan'),
 ([(6.68, 49.09), (6.75, 49.17), (6.80, 49.24)], 14, T3(103.4), T3(105.4), T3(111.6), T3(112.4), 'real'),              # Saar: Warndt
 ([(19.75, 51.45), (20.3, 51.85), (20.85, 52.15)], 16, T3(141.1), T3(143.2), ENDZ, ENDZ+0.8, 'real'),                  # 4. Panzerdivision
]
# Radar: Bögen von der Station nach Osten (an, aus, lon, lat)
RADAR = [(T3(50.5), T3(54.6), 0.74, 51.62)]
BURST += [(T3(56.7), 1.04, 52.0, 0.45), (T3(57.2), 1.0, 51.98, 0.35), (T3(63.0), 1.08, 52.04, 0.25)]
# Polnische Kräfte (Mobilmachung): Positionen
PLPINS = [(17.6, 52.95), (17.1, 52.2), (19.6, 52.85), (18.2, 51.7), (19.0, 50.75), (20.7, 49.9), (21.0, 52.0), (22.4, 52.9), (21.6, 51.0),
          (18.6, 53.4), (20.4, 53.1), (17.4, 51.2)]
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
# Flaggen an Hauptstädten, nur wenn das Land im Text handelt (Text entscheidet)
FLAGS = [('SU', 37.62, 57.0, T(6.9), T(9.8)), ('DE', 13.4, 53.6, T(5.8), T(9.8)), ('GB', -1.5, 53.3, T(26.5), T(29.4)),
         ('IT', 12.8, 43.3, T(29.8), T(34.2)), ('PL', 21.0, 53.25, T(26.9), T(29.4)), ('FR', 2.4, 47.6, T(54.3), T(55.8)),
         ('GB', -1.5, 53.3, T(53.6), T(55.6)),
         ('SK', 19.3, 49.05, T1(19.9), T1(22.4)),                                                     # Slowakei schickt Truppen
         ('GB', -1.5, 53.3, T1(113.8), T1(119.8)), ('FR', 2.4, 47.6, T1(114.3), T1(119.8)),             # London und Paris verlangen Rückzug
         ('IT', 12.8, 43.3, T1(125.5), T1(129.8)),                                                     # Italien nicht kriegführend
         ('GB', -1.5, 53.3, T2(29.9), T2(33.2)), ('IT', 12.8, 43.3, T2(37.5), T2(40.0)),
         ('GB', -1.5, 53.3, T2(79.7), T2(82.4)), ('FR', 2.4, 47.6, T2(82.8), T2(85.4)),                 # Kriegserklärungen
         ('GB', -1.5, 53.3, T2(155.1), T2(158.2)),
         ('US', -77.04, 38.9, T3(26.4), T3(30.9)), ('DE', 13.4, 53.6, T3(32.8), T3(35.65)+0.9), ('GB', -1.5, 53.3, T3(34.0), T3(35.65)+0.9),
         ('FR', 2.4, 47.6, T3(34.9), T3(35.65)+0.9),   # Neutralität, Embargo
         ('PL', 21.0, 52.6, T3(40.2), T3(45.8)), ('WF', 18.665, 54.405, T3(89.5), T3(99.7)), ('FR', 6.35, 49.0, T3(100.2), T3(111.8)),
         ('GB', -1.5, 53.3, T3(133.6), T3(136.0)), ('FR', 2.4, 47.6, T3(134.4), T3(136.0)), ('PL', 21.0, 53.25, T3(136.1), T3(139.4))]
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
CARDS = [
 # (an, aus, x, y (Mitte), Karte) – nur dort Text, wo es kein Bild gibt (kurz)
 (T(12.9), T(24.0), W-300, 950, legend()),
 (T(26.4), T(29.3)+0.6, 360, 900, card([('BEISTANDSABKOMMEN', 28, WHITE), ('LONDON, 25. AUGUST', 21, GREY)], 440, accent=(62, 88, 128))),
 (T(50.4), T(53.0)+0.8, 360, 900, card([('GENERALMOBILMACHUNG', 28, WHITE)], 470)),
 (T(66.6), T(68.8)+1.2, 380, 330, card([('WEISUNG NR. 1', 32, WHITE), ('ANGRIFF 1.9.1939, 4.45 UHR', 22, GREY)], 470, accent=(92, 104, 116))),
 (T(76.6), T(78.4), 1560, 300, card([('SENDER GLEIWITZ', 28, WHITE)], 400, accent=(92, 104, 116))),
 (T(80.6), T(85.8), 1560, 300, card([('FRANCISZEK HONIOK', 28, WHITE)], 420)),
 # ---- Tag 1 (nur wo es kein Bild gibt)
 (T1(41.5), T1(46.4), 400, 900, card([('FRANZ KRAUSE', 30, WHITE), ('ONKEL VON GÜNTER GRASS', 21, GREY)], 440)),
 (T1(46.5), T1(50.9), 400, 900, card([('1998', 32, WHITE), ('URTEILE AUFGEHOBEN', 22, GREY)], 400)),
 (T1(63.2), T1(71.9), 430, 820, card([('„SEIT 5.45 UHR WIRD', 26, WHITE), ('ZURÜCKGESCHOSSEN“', 26, WHITE)], 500, accent=(92, 104, 116))),
 (T1(67.0), T1(71.9), 430, 965, card([('ERSTE SCHÜSSE: 4.45 UHR', 26, WHITE), ('VON DEUTSCHER SEITE', 21, GREY)], 500)),
 (T1(104.4), T1(113.2), 440, 880, card([('LEGENDE', 30, WHITE), ('„LANZEN GEGEN PANZER“', 22, GREY), ('DIESEN ANGRIFF GAB ES NICHT', 21, GREY)], 520)),
 # ---- Tag 2
 (T2(13.3), T2(16.3), 420, 900, card([('WACHGEBÄUDE ZERSTÖRT', 26, WHITE), ('DIE BESATZUNG KÄMPFT WEITER', 21, GREY)], 480)),
 (T2(19.2), T2(25.9), 430, 880, card([('LAGER STUTTHOF', 30, WHITE), ('ERSTE HÄFTLINGE: 2. SEPTEMBER 1939', 21, GREY), ('POLEN UND JUDEN AUS DANZIG', 21, GREY)], 520)),
 (T2(26.3), T2(29.4), 430, 880, card([('AB 1942', 30, WHITE), ('KONZENTRATIONSLAGER STUTTHOF', 21, GREY)], 480)),
 (T2(37.5), T2(40.0), 430, 900, card([('KONFERENZ?', 30, WHITE), ('VORSCHLAG MUSSOLINIS', 21, GREY)], 440, accent=(92, 104, 116))),
 (T2(42.4), T2(47.4), 1480, 880, card([('ARTHUR GREENWOOD', 28, WHITE), ('LABOUR', 21, GREY)], 420, accent=(92, 104, 116))),
 (T2(47.6), T2(51.9), 960, 900, card([('„SPRECHEN SIE FÜR ENGLAND!“', 30, WHITE), ('LEO AMERY, KONSERVATIVER', 21, GREY)], 580)),
 # ---- Tag 3
 (T2(52.6), T2(57.6), 430, 900, card([('9.00 UHR', 32, WHITE), ('BRITISCHES ULTIMATUM', 22, GREY)], 420, accent=(62, 88, 128))),
 (T2(58.4), T2(63.2), 430, 900, card([('PAUL SCHMIDT', 30, WHITE), ('DOLMETSCHER IM AUSWÄRTIGEN AMT', 21, GREY)], 520)),
 (T2(63.7), T2(67.0), 430, 900, card([('FRIST: 11.00 UHR', 30, WHITE), ('KEINE ANTWORT', 22, GREY)], 420)),
 (T2(71.0), T2(76.4), 960, 880, card([('„WAS NUN?“', 36, WHITE), ('HITLER ZU RIBBENTROP', 22, GREY), ('NACH PAUL SCHMIDT', 19, GREY)], 440, accent=(92, 104, 116))),
 (T2(79.8), T2(82.4), 430, 900, card([('KRIEGSERKLÄRUNG', 30, WHITE), ('GROSSBRITANNIEN, 11.00 UHR', 21, GREY)], 460, accent=(62, 88, 128))),
 (T2(85.4), T2(91.6), 430, 850, card([('3. SEPTEMBER 1939', 26, WHITE), ('GROSSBRITANNIEN 11.00 UHR', 21, GREY), ('FRANKREICH 17.00 UHR', 21, GREY),
                                      ('AUSTRALIEN, NEUSEELAND', 21, GREY), ('INDIEN (DURCH DEN VIZEKÖNIG)', 21, GREY)], 500, accent=(62, 88, 128))),
 (T2(92.0), T2(95.8), 1460, 900, card([('WINSTON CHURCHILL', 28, WHITE), ('ERSTER LORD DER ADMIRALITÄT', 21, GREY)], 480, accent=(62, 88, 128))),
 (T2(97.0), T2(103.6), 450, 880, card([('BROMBERG, 3. SEPTEMBER', 28, WHITE), ('SCHÜSSE BEIM ABZUG DER POLNISCHEN TRUPPEN', 20, GREY)], 580)),
 (T2(104.4), T2(106.9), 450, 880, card([('WER ZUERST SCHOSS:', 26, WHITE), ('BIS HEUTE UMSTRITTEN', 22, GREY)], 440, accent=(92, 104, 116))),
 (T2(107.4), T2(111.9), 450, 880, card([('MEHRERE HUNDERT', 30, WHITE), ('GETÖTETE VOLKSDEUTSCHE', 21, GREY)], 460)),
 (T2(112.0), T2(117.2), 450, 880, card([('NS-PROPAGANDA', 26, WHITE), ('„BROMBERGER BLUTSONNTAG“', 22, GREY), ('ZAHLEN VERVIELFACHT', 21, GREY)], 480, accent=(92, 104, 116))),
 (T2(117.4), T2(123.3), 450, 880, card([('VERGELTUNG', 30, WHITE), ('HUNDERTE POLNISCHE ZIVILISTEN ERSCHOSSEN', 20, GREY)], 580)),
 (T2(141.1), T2(144.8), 450, 880, card([('MEHR ALS 100 TOTE', 30, WHITE), ('DARUNTER FRAUEN UND KINDER', 21, GREY)], 480)),
 (T2(145.3), T2(149.8), 450, 880, card([('NS-PROPAGANDA', 26, WHITE), ('„CHURCHILL WAR ES“', 24, GREY)], 420, accent=(92, 104, 116))),
 (T2(150.5), T2(154.2), 450, 880, card([('SONDERZUG', 28, WHITE), ('HITLER FÄHRT AN DIE FRONT', 21, GREY)], 440, accent=(92, 104, 116))),
 # ---- Tag 4
 (T2(154.7), T2(158.4), 450, 880, card([('ROYAL AIR FORCE', 28, WHITE), ('ERSTER BOMBENANGRIFF', 21, GREY)], 440, accent=(62, 88, 128))),
 (T2(158.8), T2(164.4), 450, 880, card([('BLENHEIM UND WELLINGTON', 26, WHITE), ('ZIELE: WILHELMSHAVEN, BRUNSBÜTTEL', 20, GREY)], 520, accent=(62, 88, 128))),
 (T2(164.6), T2(167.2), 450, 880, card([('BLINDGÄNGER', 28, WHITE), ('BOMBEN EXPLODIEREN NICHT', 21, GREY)], 440, accent=(62, 88, 128))),
 (T2(167.5), T2(169.2), 450, 880, card([('7 BOMBER', 30, WHITE), ('KEHREN NICHT ZURÜCK', 21, GREY)], 400, accent=(62, 88, 128))),
 (T2(169.4), T2(174.4), 450, 880, card([('KREUZER EMDEN', 28, WHITE), ('EINE BLENHEIM STÜRZT AUF DAS SCHIFF', 20, GREY)], 520)),
 (T2(175.0), T2(184.6), 450, 880, card([('TSCHENSTOCHAU, 4. SEPTEMBER', 26, WHITE), ('MASSAKER AN POLNISCHEN ZIVILISTEN', 21, GREY)], 540)),
 (T2(185.2), T2(TAG2_LEN)+0.3, 450, 850, card([('SÜDAFRIKA', 30, WHITE), ('HERZOG WILL NEUTRAL BLEIBEN', 21, GREY), ('NIEDERLAGE IM PARLAMENT', 21, GREY),
                                    ('NACHFOLGER: JAN SMUTS', 21, GREY)], 480, accent=(62, 88, 128))),
 # ---- Tag 5
 (T3(0.5), T3(2.8), 450, 880, card([('TUCHELER HEIDE', 28, WHITE), ('DIE KÄMPFE SIND VORBEI', 21, GREY)], 440)),
 (T3(6.8), T3(10.9), 450, 880, card([('KORRIDOR DURCHSCHNITTEN', 28, WHITE), ('OSTPREUSSEN MIT DEM REICH VERBUNDEN', 21, GREY)], 540)),
 (T3(16.7), T3(19.0), 450, 880, card([('BROMBERG, 5. SEPTEMBER', 28, WHITE), ('ERSCHIESSUNGEN BEGINNEN', 21, GREY)], 480)),
 (T3(21.2), T3(24.8), 1460, 880, card([('ARMEE PRUSY', 28, WHITE), ('POLNISCHE RESERVEARMEE', 21, GREY)], 420)),
 (T3(25.4), T3(27.8), 450, 880, card([('USA NEUTRAL', 30, WHITE), ('NEUTRALITÄTSERKLÄRUNG, 5. SEPTEMBER', 21, GREY)], 540, accent=(62, 88, 128))),
 (T3(32.9), T3(35.6), 450, 880, card([('WAFFENEMBARGO', 30, WHITE), ('FÜR ALLE KRIEGFÜHRENDEN STAATEN', 21, GREY)], 500, accent=(62, 88, 128))),
 # ---- Tag 6
 (T3(36.4), T3(39.6), 450, 880, card([('KRAKAU, 6. SEPTEMBER', 28, WHITE), ('KAMPFLOS BESETZT', 21, GREY)], 440)),
 (T3(40.2), T3(45.7), 1440, 880, card([('MARSCHALL RYDZ-SMIGLY', 26, WHITE), ('RÜCKZUG HINTER WEICHSEL UND SAN', 21, GREY)], 520)),
 (T3(46.0), T3(47.8), 1440, 880, card([('GRENZSCHLACHT VERLOREN', 28, WHITE)], 460)),
 (T3(48.0), T3(50.3), 450, 880, card([('SÜDAFRIKA', 30, WHITE), ('KRIEGSERKLÄRUNG, 6. SEPTEMBER', 21, GREY)], 460, accent=(62, 88, 128))),
 (T3(50.6), T3(54.3), 450, 880, card([('THEMSEMÜNDUNG, 6. SEPTEMBER', 26, WHITE), ('RADAR MELDET FEINDLICHE FLUGZEUGE', 21, GREY)], 540, accent=(62, 88, 128))),
 (T3(55.8), T3(60.5), 450, 880, card([('FALSCHER ALARM', 28, WHITE), ('SPITFIRES SCHIESSEN 2 HURRICANES AB', 21, GREY)], 520, accent=(62, 88, 128))),
 (T3(60.8), T3(66.9), 450, 880, card([('MONTAGUE HULTON-HARROP', 26, WHITE), ('PILOT OFFICER, 56 SQUADRON', 21, GREY), ('ERSTER GEFALLENER BRITISCHER JAGDFLIEGER', 20, GREY)], 580, accent=(62, 88, 128))),
 (T3(67.4), T3(71.3), 450, 880, card([('NACHT ZUM 7. SEPTEMBER', 26, WHITE), ('OBERKOMMANDO VERLÄSST WARSCHAU', 21, GREY)], 500)),
 (T3(74.0), T3(77.4), 1440, 880, card([('RADIOAPPELL', 28, WHITE), ('OBERST ROMAN UMIASTOWSKI', 21, GREY)], 440)),
 # ---- Tag 7
 (T3(82.4), T3(86.8), 450, 880, card([('WESTERPLATTE, 7. SEPTEMBER', 26, WHITE), ('MUNITION KNAPP', 21, GREY), ('VERWUNDETE UNVERSORGT', 21, GREY)], 480)),
 (T3(91.0), T3(93.5), 1440, 880, card([('12 STUNDEN GEPLANT', 28, WHITE), ('7 TAGE GEHALTEN', 24, GREY)], 420)),
 (T3(93.7), T3(96.1), 1440, 880, card([('RUND 15 GEFALLENE', 28, WHITE), ('POLNISCHE SOLDATEN', 21, GREY)], 420)),
 (T3(96.3), T3(99.8), 1440, 880, card([('MAJOR HENRYK SUCHARSKI', 26, WHITE), ('BEHÄLT SEINEN SÄBEL', 21, GREY)], 480)),
 (T3(104.4), T3(108.6), 450, 880, card([('SAAR-OFFENSIVE', 28, WHITE), ('VORSTOSS IN DEN WARNDT', 21, GREY)], 440, accent=(62, 88, 128))),
 (T3(108.7), T3(112.4), 450, 880, card([('OFFENSIVE GESTOPPT', 28, WHITE), ('KEINE ENTLASTUNG FÜR POLEN', 21, GREY)], 480, accent=(62, 88, 128))),
 (T3(114.9), T3(118.8), 450, 880, card([('REINHARD HEYDRICH', 28, WHITE), ('CHEF DER SICHERHEITSPOLIZEI', 21, GREY)], 480, accent=(92, 104, 116))),
 (T3(119.0), T3(123.8), 450, 860, card([('„FÜHRENDE SCHICHT', 26, WHITE), ('UNSCHÄDLICH MACHEN“', 26, WHITE), ('BERLIN, 7. SEPTEMBER 1939', 20, GREY)], 480, accent=(92, 104, 116))),
 (T3(124.1), T3(128.4), 450, 860, card([('BIS ENDE 1939', 28, WHITE), ('ZEHNTAUSENDE ERMORDET', 22, GREY), ('LEHRER, PRIESTER, ÄRZTE, BEAMTE', 20, GREY)], 500)),
 (T3(136.1), T3(139.4), 450, 880, card([('KEINE HILFE FÜR POLEN', 28, WHITE)], 440)),
 (T3(141.4), END0+0.2, 450, 880, card([('8. SEPTEMBER', 28, WHITE), ('4. PANZERDIVISION VOR WARSCHAU', 21, GREY)], 500)),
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
# x als (lon, lat): Bild automatisch auf die Seite, die dem Ort gegenüberliegt (der Ort bleibt sichtbar)
G_DIRSCHAU, G_WIELUN, G_WP = (18.78, 54.09), (18.57, 51.22), (18.665, 54.405)
G_POST, G_KRO, G_MOK = (18.657, 54.355), (17.63, 53.72), (18.95, 50.87)
MH = 470
MEDIA = [
 (T(4.26)-0.1, T(9.6)+0.9, 'photo', 'mrs.jpg', 'MOSKAU, 23. AUGUST 1939', 0.27, 0.50, 640, None),
 (T(10.54)-0.15, T(15.3)-0.1, 'photo', 'pact.jpg', 'STALIN UND RIBBENTROP', 0.25, 0.50, 640, None),
 (T(30.1)-0.1, T(34.2)+0.9, 'photo', 'mussolini.jpg', 'BENITO MUSSOLINI', 0.76, 0.50, 640, (0, 0, 1, 0.92)),
 (N(72.6), N(75.85), 'clip', 'planes', 'STURZKAMPFFLUGZEUGE', G_DIRSCHAU, 0.50, MH, None),
 (N(75.85), N(77.27)+1.1, 'clip', 'bridge', 'WEICHSELBRÜCKE DIRSCHAU', G_DIRSCHAU, 0.50, MH, None),
 (N(77.42), N(79.57)+1.0, 'photo', 'wielun2.jpg', 'WIELUŃ', G_WIELUN, 0.50, MH+20, None),
 (N(79.9), N(82.95), 'clip', 'ship', 'LINIENSCHIFF SCHLESWIG-HOLSTEIN', G_WP, 0.50, MH, None),
 (N(82.95), N(84.59)+1.0, 'photo', 'shipfire2.jpg', 'VOR DER WESTERPLATTE', G_WP, 0.50, MH+20, None),
 # ---- Tag 1
 (T1(8.9), T1(12.7), 'clip', 'border', 'AN DER GRENZE', (19.4, 52.0), 0.50, MH, None),
 (T1(26.4), T1(31.0), 'clip', 'post1', 'POLNISCHE POST, DANZIG', G_POST, 0.50, MH, None),
 (T1(31.0), T1(36.6), 'clip', 'post2', 'POLNISCHE POST, DANZIG', G_POST, 0.50, MH, None),
 (T1(51.3), T1(55.0), 'clip', 'procl', 'PROKLAMATION IN DANZIG', (18.66, 54.35), 0.50, MH, None),
 (T1(57.4), T1(62.8), 'clip', 'reich', 'REICHSTAG, BERLIN', (13.4, 52.52), 0.50, MH, None),
 (T1(75.2), T1(79.3), 'clip', 'tanks', 'DEUTSCHE PANZER', G_MOK, 0.50, MH, None),
 (T1(89.8), T1(94.9), 'clip', 'cav', 'POLNISCHE KAVALLERIE', G_KRO, 0.50, MH, None),
 (T1(95.4), T1(100.2), 'clip', 'aw', 'PANZERSPÄHWAGEN', G_KRO, 0.50, MH, None),
 (T1(114.0), T1(117.6), 'clip', 'london', 'LONDON', (-0.13, 51.51), 0.50, MH, None),
 (T1(117.8), T1(121.1), 'clip', 'paris', 'PARIS', (2.35, 48.86), 0.50, MH, None),
 (T1(121.3), T1(125.3), 'clip', 'evac', 'EVAKUIERUNG DER KINDER', (-0.13, 51.51), 0.50, MH, None),
 (T1(125.6), T1(129.9), 'clip', 'muss', 'BENITO MUSSOLINI', (12.5, 41.9), 0.50, MH, None),
 # ---- Tag 2
 (T2(1.4), T2(5.9), 'clip', 'pz', 'DEUTSCHE PANZER', (17.9, 53.55, 'L'), 0.50, MH, None),
 (T2(6.6), T2(9.4), 'clip', 'art', 'DEUTSCHE ARTILLERIE', (18.3, 53.5, 'L'), 0.50, MH, None),
 (T2(9.8), T2(13.0), 'clip', 'bomb', 'LUFTWAFFE', G_WP, 0.50, MH, None),
 (T2(29.8), T2(33.3), 'clip', 'bigben', 'LONDON', (-0.13, 51.51), 0.50, MH, None),
 (T2(33.4), T2(37.3), 'clip', 'cham1', 'NEVILLE CHAMBERLAIN', (-0.13, 51.51), 0.50, MH, None),
 (T2(40.0), T2(42.6), 'clip', 'parl', 'UNTERHAUS, LONDON', (-0.13, 51.51), 0.50, MH, None),
 # ---- Tag 3
 (T2(76.7), T2(79.7), 'clip', 'cham2', 'CHAMBERLAIN, 11.15 UHR', (-0.13, 51.51), 0.50, MH, None),
 (T2(82.8), T2(85.4), 'clip', 'fr', 'FRANKREICH', (2.35, 48.86), 0.50, MH, None),
 (T2(91.9), T2(95.8), 'clip', 'navy', 'ROYAL NAVY', (-1.0, 54.0), 0.50, MH, None),
 (T2(124.8), T2(128.8), 'clip', 'tschen', 'TSCHENSTOCHAU', (19.12, 50.81), 0.50, MH, None),
 (T2(131.1), T2(135.2), 'clip', 'uboot', 'DEUTSCHES U-BOOT', (-14.1, 56.7), 0.50, MH, None),
 (T2(136.4), T2(139.0), 'clip', 'athenia', 'SS ATHENIA', (-14.1, 56.7), 0.50, MH, None),
 # ---- Tag 5-7
 (T3(2.8), T3(6.6), 'clip', 'pow', 'POLNISCHE KRIEGSGEFANGENE', (18.0, 53.4), 0.50, MH, None),
 (T3(11.2), T3(14.2), 'clip', 'hitler', 'HITLER AN DER FRONT', (18.0, 53.3), 0.50, MH, None),
 (T3(19.3), T3(23.2), 'clip', 'pz5', 'DEUTSCHE PANZER', (19.7, 51.41, 'L'), 0.50, MH, None),
 (T3(27.9), T3(31.0), 'clip', 'roos', 'FRANKLIN D. ROOSEVELT', (-70.0, 38.0, 'R'), 0.50, MH, None),
 (T3(40.4), T3(44.0), 'clip', 'brk', 'GESPRENGTE BRÜCKE', (20.4, 51.9, 'L'), 0.50, MH, None),
 (T3(74.0), T3(77.4), 'clip', 'wars', 'WARSCHAU', (21.01, 52.23, 'L'), 0.50, MH, None),
 (T3(77.5), T3(81.5), 'clip', 'ref', 'FLÜCHTLINGE', (21.01, 52.23, 'L'), 0.50, MH, None),
 (T3(87.0), T3(91.0), 'photo', 'wp_kap.jpg', 'KAPITULATION DER WESTERPLATTE', (18.665, 54.405), 0.50, MH+20, None),
 (T3(100.0), T3(104.2), 'clip', 'frs', 'FRANZÖSISCHE TRUPPEN', (7.0, 49.25), 0.50, MH, None),
 (T3(129.2), T3(133.4), 'clip', 'pz8', 'DEUTSCHE PANZER', (19.5, 51.5), 0.50, MH, None),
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
            clip = CLIPS[src]; rate = min(1.0, max(0.7, len(clip)/((a1-a0)*FPS)))
            i = min(int((t-a0)*FPS*rate), len(clip)-1)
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
        else: fc, fa, lc, la = np.array(WHITE)/255, 245/255, np.array((30, 30, 32))/255, 1.0
        R = rgb[y0:y1, x0:x1]; A = al[y0:y1, x0:x1]
        for m, c, a in ((mf*fa, fc, None), (np.clip(ml, 0, 1)*la, lc, None)):
            R *= (1-m)[..., None]; R += m[..., None]*c; A *= (1-m); A += m
        # Schatten (1x, versetzt)
        Ps = np.round((P/S + [4, 6])*16).astype(np.int32)
        cv2.fillPoly(sh, [Ps], 120/255, cv2.LINE_AA, shift=4)
    return rgb, al, sh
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
    if lp is None or lp <= 0: return img
    ov = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    shl = Image.new('RGBA', (W*S, H*S), (0, 0, 0, 0)); sd = ImageDraw.Draw(shl)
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
def radar(img, t, scr, zk):
    """Radarbögen, die von der Station nach Osten laufen"""
    for a0, a1, lon, lat in RADAR:
        v = win(t, a0, a1, 0.4, 0.6)
        if v <= 0: continue
        x, y = scr(lon, lat)
        ov = np.zeros((H, W), np.float32)
        for k in range(3):
            ph = ((t-a0)/1.5 + k/3) % 1.0
            R = int(30 + ph*420*max(0.7, min(zk, 1.4)))
            cv2.ellipse(ov, (int(x*4), int(y*4)), (R*4, R*4), 0, -70, 70, float((1-ph)**1.3), 3*4, cv2.LINE_AA, 2)
        ov = cv2.GaussianBlur(ov, (0, 0), 1.2)*v
        g = cv2.GaussianBlur(ov, (0, 0), 7)*0.8
        img = img + (ov*0.75 + g)[..., None]*np.array([0.78, 0.88, 1.0], np.float32)
    return img
# ---------------------------------------------------------------- Datum
DATE_PEAKS = [d[0] + PEAK for d in DATES]
def date_layer(img, t):
    """Datum bleibt oben rechts, feste Größe; beim Wechsel rollen die Ziffern und es leuchtet kurz auf"""
    if t < DATES[0][0]: return img
    dv = float(1 - ss(t, P0+0.6, P0+1.6)*(1-ss(t, TAG1_0-1.6, TAG1_0-0.6)))   # während des Titels ausgeblendet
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
    pul = max(pul, math.exp(-((t - (TAG1_0-0.6))/0.5)**2))   # Wiederkehr zu Tag 1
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
QATTR = ['ADOLF HITLER VOR DEN OBERBEFEHLSHABERN DER WEHRMACHT', 'OBERSALZBERG, 22. AUGUST 1939']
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
TITLES = [('main', TITLE0, TITLE1, [('DER ZWEITE WELTKRIEG', 92, WHITE, -10), ('TAG FÜR TAG', 44, (196, 204, 214), 72)], 0.0),
          ('tag1', TITLE1 + 0.2, TAG1_0 + 0.9, [('TAG 1', 96, WHITE, 0), ('FREITAG, 1. SEPTEMBER 1939', 34, (196, 204, 214), 64)], 1.0)]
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
    g = cv2.resize(GRAIN[fi % 8], (W, H), interpolation=cv2.INTER_LINEAR)
    fl = 1 + 0.012*math.sin(fi*1.7) + 0.008*math.sin(fi*0.61)
    img = img*VIG*fl + g[..., None]*0.016
    img = np.clip(img, 0, 1)
    t = fi/FPS
    if t > ENDS: img = img*(1 - float(ss(t, ENDS, DUR - 0.12)))
    return img
def tv_off(img, p):
    """Bildröhre aus: senkrecht zur hellen Linie, dann zum Punkt, dann schwarz"""
    sy = 1 - 0.996*ease(p/0.24); sx = 1 - 0.997*ease((p-0.2)/0.22)
    wv = float(ss(p, 0.02, 0.22))
    h_, w_ = max(2, int(H*sy)), max(2, int(W*sx))
    sm = cv2.resize(img, (w_, h_), interpolation=cv2.INTER_AREA)
    sm = sm*(1-wv*0.85) + np.array([0.92, 0.95, 1.0], np.float32)*wv*0.85
    out = np.zeros_like(img); y0, x0 = (H-h_)//2, (W-w_)//2
    out[y0:y0+h_, x0:x0+w_] = sm
    gl = cv2.GaussianBlur(out, (0, 0), 9)*1.4*wv
    out = np.clip(out + gl, 0, 1)
    return out*(1-float(ss(p, 0.42, 0.95)))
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
US_LAB = text_sprite('VEREINIGTE STAATEN', 30*1.25, 0.25*0.65, 0.0)
AM_LAB = [(text_sprite('KANADA', 26*1.25, 0.3*0.65, 0.0), -102.0, 56.5), (text_sprite('MEXIKO', 22*1.25, 0.3*0.65, 0.0), -102.5, 24.0)]
def _proj_np(cam, lon, lat, fov=28):
    f = (H/2)/math.tan(math.radians(fov/2)); L, P = math.radians(cam['lon0']), math.radians(cam['lat0']); D = cam['D']
    E = np.array([-math.sin(L), math.cos(L), 0]); F = np.array([math.cos(P)*math.cos(L), math.cos(P)*math.sin(L), math.sin(P)]); N = np.cross(F, E)
    la, lo = np.radians(lat), np.radians(lon)
    w = np.stack([np.cos(la)*np.cos(lo), np.cos(la)*np.sin(lo), np.sin(la)], -1)
    x, y, z = w@E, w@N, w@F; dz = D - z
    return W/2 + x/dz*f, H/2 - y/dz*f, z > 1/D + 0.02
def usa_layer(img, t, cam, gmix):
    a = float(ss(t, USA1+0.2, USA2-0.2)*(1-ss(t, USA3, USA3+0.6)))*gmix
    if a <= 0.003: return img
    k = 2
    fillU = np.zeros((H*k, W*k), np.uint8); fillO = np.zeros_like(fillU); edge = np.zeros_like(fillU)
    for name, polys in AMP.items():
        for pp in polys:
            x, y, v = _proj_np(cam, pp[:, 0], pp[:, 1])
            if not v.all(): continue
            q = np.round(np.stack([x, y], -1)*k*16).astype(np.int32)
            cv2.fillPoly(fillU if name.startswith('United') else fillO, [q], 255, cv2.LINE_AA, 4)
            cv2.polylines(edge, [q], True, 255, 2*k, cv2.LINE_AA, 4)
    fU = cv2.resize(fillU, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    fO = cv2.resize(fillO, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    ed = cv2.resize(edge, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255
    # USA: Farbe wie neutrale Länder der Karte, mit Leuchtkante; Nachbarn gedämpft
    lum = img.mean(axis=2, keepdims=True)
    us = np.clip((img*0.35 + lum*0.65)*0.75 + np.array([0.20, 0.25, 0.16], np.float32), 0, 1)
    ot = (img*0.4 + lum*0.6)*0.6
    img = img*(1-fU[..., None]*0.8*a) + us*fU[..., None]*0.8*a
    img = img*(1-fO[..., None]*0.6*a) + ot*fO[..., None]*0.6*a
    gl = cv2.GaussianBlur(ed*fU, (0, 0), 5)*1.3 + cv2.GaussianBlur(ed*fU, (0, 0), 1.5)*0.6
    img = img*(1-ed[..., None]*0.7*a) + np.array([0.06, 0.06, 0.07], np.float32)*ed[..., None]*0.7*a
    img = img + np.clip(gl, 0, 1)[..., None]*np.array([0.75, 0.82, 0.95], np.float32)*0.30*a
    pr = make_proj(cam, W, H)
    x, y = pr(-98.0, 39.3); b, g, kk = US_LAB; blit(img, b, x, y, 0.55, 0, a)
    for (b, g, kk), lo, la in AM_LAB:
        x, y = pr(lo, la); blit(img, b, x, y, 0.5, 0, a*0.8)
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
            for k_, col in (('DE', (0.80, 0.84, 0.90)), ('SU', (0.24, 0.07, 0.26))):
                a = sph[k_]*sa
                img = img*(1-a[..., None]*0.22)
                img = img*(1-(a*st)[..., None]*0.85) + np.array(col)*(a*st)[..., None]*0.85
    # ---------- Globus: Fokus ist schon im vorgerenderten Bild
    # ---------- Archiv-Abdunklung
    # ---------- Beschriftungen
    for key, ((base, glow, k), lon, lat, sz, rot, al) in SPR.items():
        px = sz*zl
        mx = 80 if key in LAB else 48
        if key in ('DZ', 'DANZIGER BUCHT'): mx = 60
        vis = float(ss(px, 9, 13)*(1-ss(px, mx-14, mx)))
        if key in ('DZ',): vis *= float(ss(px, 9, 13))
        if TR or in_usa(t): vis *= 1-gmix
        else:
            if gmix > 0.5 and key not in ('DE', 'SU'): vis *= 0
            if gmix > 0: vis *= (1-gmix) + gmix*float(ss(t, T(5.8), T(6.6)))
        if vis <= 0 or not visible(lon, lat): continue
        x, y = scr(lon, lat)
        if not (-400 < x < W+400 and -300 < y < H+300): continue
        g = glow_at(key, t) if key in LAB else 0
        fw, fdim = focus_at(t) if ids is not None else ({}, 0)
        sc = zl/2*(1+0.06*g)
        # Label bleibt im eigenen Land: Breite (km) begrenzen
        if key in FIT and key != 'DZ':
            scmax = FIT[key][2]*0.9/(TXW[key]*skm)
            if sc > scmax:
                vis *= float(ss(scmax/sc, 0.5, 0.72)); sc = scmax
                if vis <= 0.003: continue
        # Datumsfeld oben rechts freihalten
        dz = min(max((x - (W-620))/80, 0), 1)*min(max((150 - y)/50, 0), 1)
        vis *= 1 - dz
        if vis <= 0.003: continue
        aa = vis*(al/255)
        if key in LAB: aa *= 1 - 0.45*min(1.0, fdim/0.5)*(1 - fw.get(key, 0))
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
    for k_, lon, lat, a0, a1 in FLAGS:
        v = win(t, a0, a1, 0.35, 0.4)
        if v > 0 and visible(lon, lat):
            x, y = scr(lon, lat); pop = 1 + 0.25*(1-ss(t, a0, a0+0.35))
            if k_ == 'WF':   # Fuß der Stange auf dem Ort, Fahne wächst nach oben
                blit(img, WF_SPR, x + 20*pop, y - 71*pop, 0.5*pop, 0, v); continue
            blit(img, PINS_BIG[k_], x, y-30, 0.5*pop, 0, v)
    # Polnische Truppen (Mobilmachung)
    for i, (lon, lat) in enumerate(PLPINS):
        a0 = T(50.6) + i*0.35 + (2.2 if i % 4 == 3 else 0)
        v = float(ss(t, a0, a0+0.3)*(1-ss(t, T(63.0), T(63.6))))
        if i % 4 == 3: v *= 0.55 + 0.45*ss(t, T(58.6), T(61.0))
        a1 = T1(12.9) + i*0.25          # Tag 1: Mobilmachung erst seit gestern, viele noch unterwegs
        v += float(ss(t, a1, a1+0.3)*(1-ss(t, T1(19.4), T1(20.0))))*(0.5 if i % 3 == 2 else 1.0)
        if v > 0:
            x, y = scr(lon, lat); blit(img, PINS['PL'], x, y, 0.5*min(1.3, max(0.8, zk**0.4)), 0, v)
    for i, (lon, lat) in enumerate([(15.3, 53.6), (15.6, 53.1), (20.0, 53.75), (21.9, 53.75), (16.4, 51.0), (17.6, 50.5), (18.2, 49.85), (19.6, 49.1)]):
        a0 = T(19.4) + i*0.15
        v = float(ss(t, a0, a0+0.3)*(1-ss(t, T(36.4), T(37.0)))) + float(ss(t, T(66.5)+i*0.12, T(66.9)+i*0.12)*(1-ss(t, T(72.3), T(72.9))))
        v += float(ss(t, T(105.2)+i*0.1, T(105.6)+i*0.1)*(1-ss(t, P0-0.3+i*0.05, P0+0.5+i*0.05)))
        v += float(ss(t, T1(0.2)+i*0.1, T1(0.6)+i*0.1)*(1-ss(t, T1(12.9)+i*0.06, T1(13.6)+i*0.06)))   # Tag 1: nur beim Aufmarsch
        if v > 0:
            x, y = scr(lon, lat); blit(img, PINS['DE'], x, y, 0.5*min(1.3, max(0.8, zk**0.4)), 0, min(1, v))
    # Pfeile, Paktlinie
    img = draw_vec(img, t, scr, zk)
    img = burst(img, t, scr, zk)
    img = radar(img, t, scr, zk)
    # Karten
    for a0, a1, cx, cy, c in CARDS:
        v = win(t, a0, a1, 0.4, 0.45)
        if v <= 0: continue
        dx = (1-ease(min(1, (t-a0)/0.5)))*-30
        blit(img, c, cx+dx, cy, 1.0, 0, v)
    img = media_layer(img, t)
    img = title_layer(img, t)
    img = date_layer(img, t)
    return finish(img, fi)
# ---------------------------------------------------------------- Ausgabe
if __name__ == '__main__':
    if os.environ.get('CAMS'):     # Globus-Kameras des Übergangs für globe_v2.py
        out = {}
        for fi in list(range(int(P0*FPS), int(TAG1_0*FPS)+2)) + list(range(int(USA0*FPS)+1, int(USA5*FPS)+1)) + list(range(int(ENDZ*FPS)+1, int(DUR*FPS)+2)):
            c = vcam_usa(fi/FPS) if in_usa(fi/FPS) else vcam(fi/FPS)
            if c['D'] > 1.9: out[fi] = c
        json.dump(out, open(os.environ['CAMS'], 'w')); print(len(out), 'cams'); sys.exit()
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
