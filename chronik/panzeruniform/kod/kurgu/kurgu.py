"""python3 kurgu.py zeit | bild KLASÖR SAHNE@ORAN.. | teil K N AUS.mp4 [A B]. Zaman: zaman.json (ses.py)."""
import sys, json, re, os, subprocess
from sahneler import *
import glanz
HERE = os.path.dirname(os.path.abspath(__file__)); Z = json.load(open(HERE + '/zaman.json')); WD = [z[0] for z in Z]; T = [z[1] for z in Z]
nz = lambda w: re.sub(r'[^\wäöüß.]', '', w.lower()).strip('.')
NW = [nz(w) for w in WD]
def bul(ph, a=0):
    q = [nz(w) for w in ph.split()]
    for i in range(a, len(NW) - len(q) + 1):
        if NW[i:i + len(q)] == q: return i
    raise SystemExit(f'ifade yok ({a}): {ph}')
KI = []; a = 0
for s in S: a = bul(s[0], a); KI.append(a); a += 1
SES = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', KG + '/stimme.wav'], capture_output=True, text=True).stdout); SON = SES + 2.4
# geçiş süreleri; sahne, sözünden biraz önce başlar ki yeni görüntü söz söylendiğinde yerinde olsun
DUR = dict(c=0, g=0, f=.80, p=.90, s=1.25, l=1.05, d=.90, b=1.20, w=.60, k=.95, q=.85); TAIL = 1.4
ST = [0.] + [max(0, T[k] - .12 - .38 * DUR[S[j + 1][3]]) for j, k in enumerate(KI[1:])]; EN = ST[1:] + [SON]; NF = int(SON * FPS)
ICE = (169, 196, 230); BEY = (240, 244, 250)
def ic(j, ph, d=.35):
    """ifade -> sahne içi saniye"""
    if not ph: return d
    e = KI[j + 1] if j + 1 < len(KI) else len(WD); k = bul(ph, KI[j]); assert k < e + 1, (S[j][0], ph); return max(.1, T[k] - ST[j] - .08)
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
class Yol:
    """kesintisiz kamera: duraklar tek yumuşak eğriye bağlanır; sahne sınırında ne yer ne hız sıçrar"""
    def __init__(s, P, a, b, sinir=None, sg=.40):
        X, Q = [], []
        for t, k in P:
            if not X or t > X[-1] + .15: X.append(t); Q.append(k)
        t = np.arange(a - 2, b + 2, .01); Q = np.array(Q, 'f8'); Q[:, 2] = np.log(Q[:, 2]); u = PchipInterpolator(X, Q)(np.clip(t, X[0], X[-1])) if len(P) > 2 else Q[0] + (Q[-1] - Q[0]) * ((np.clip(t, a, b) - a) / (b - a))[:, None]
        if len(P) > 2: u = gaussian_filter1d(u, sg * 100, axis=0, mode='nearest')
        u[:, 2] = np.exp(u[:, 2]); s.t0 = a - 2; s.u = np.array([sinir(k) for k in u]) if sinir else u
        if sinir: s.u = gaussian_filter1d(s.u, 25, axis=0, mode='nearest')
    def __call__(s, T): x = min(max(0., (T - s.t0) * 100), len(s.u) - 1.001); i = int(x); return s.u[i] + (s.u[i + 1] - s.u[i]) * (x - i)
def sinirla(v):
    """kamera fotoğrafın dışına taşmasın (kenarda koyu şerit olmaz)"""
    h, w = yukle(v.n)[0].shape[:2]; at = min(1., 62 / max(1e-3, abs(v.par[0]) + W * .5 * v.dz)) * (abs(v.par[0]) + W * .5 * v.dz) / 2 + 6; ay = abs(v.par[1]) / 2 + H * .25 * v.dz + 6
    def g(k): u, y, z = k[:3]; z = min(z, .995 / (1 + 2 * ay / H), .995 * w / h * H / (W + 2 * at)); a = z * h / H * (W / 2 + at) / w; b = z * (.5 + ay / H); return min(max(u, a), 1 - a), min(max(y, b), 1 - b), z
    return g
def gorunen(j): v = S[j][1]; return v.bg if type(v) is Stapel else v
GR_ = []
for j, s in enumerate(S):
    if type(gorunen(j)) in (Foto, Belge, Oel): GR_[-1].append(j) if s[3] == 'g' else GR_.append([j])
for G_ in GR_:
    vs = [gorunen(j) for j in G_]; assert all(v.__dict__.get('n') == vs[0].__dict__.get('n') for v in vs); a, b = ST[G_[0]], EN[G_[-1]] + TAIL; P = []
    for j, v in zip(G_, vs):
        k0, k1 = ([*v.k0, v.aci[0]], [*v.k1, v.aci[1]]) if type(v) is Belge else (v.k0, v.k1); D = EN[j] - ST[j]; P += [(ST[j], k0)] if j == G_[0] else []; P.append((EN[j] + (TAIL if j == G_[-1] else 0), k1))
    f = vs[0]
    for v in vs:
        if type(v) is Foto: v.par, v.dz = f.par, f.dz; v.zmin = min(k[1][2] for k in P)
    for u_, v in zip(vs, vs[1:]):
        if type(v) is Foto and v.br != u_.br: v.bro = u_.br
    y = Yol(P, a, b, sinirla(f) if type(f) is Foto else None)
    for j, v in zip(G_, vs): v.yol = (lambda q: lambda t: y(t + q))(ST[j]) if 0 else (lambda t, q=ST[j], y=y: y(t + q)); v.pq = (lambda t, q=ST[j], a=a, b=b: min(1., max(0., (t + q - a) / (b - a))) - .5)
OP = lambda j: S[j][1] if type(S[j][1]) is Foto and S[j][1].n == 'p08.jpg' else None
for j, s in enumerate(S):
    v = s[1]
    if type(v) is Foto:
        v.D = EN[j] - ST[j]
    if type(v) is Belge: v.vur = [(*q[:4], ic(j, q[4]) if isinstance(q[4], str) else q[4]) for q in v.vur]
    if type(v) is Belge and s[3] == 'g': v.vur = [(*q[:4], q[4] - (ST[j] - ST[j - 1])) for q in S[j - 1][1].vur] + v.vur
    if type(v) is Stapel: v.t0 = ic(j, v.ph); v.bg.D = EN[j] - ST[j]
    if type(v) is Miger and v.gir: v.gir = [ic(j, g) if isinstance(g, str) else g for g in v.gir]
    if type(v) is Oel and v.art in ('feld', 'schwarz'): v.v = ST[j] - ST[[i for i, q in enumerate(S) if type(q[1]) is Oel][0]]
    if getattr(v, 'rel', 0): v.hl = (lambda v: lambda t: ([('RELIEF', v.n, v.pq(t) + .5, yukle(v.n)[0].shape[:2])], 1.))(v)
# --- parlayan parçalar: [ad, başlangıç, bitiş]; 0 = önceki sahneden sürer, -1 = sahne başından
OL = []; KO = {}
for j, s in enumerate(S):
    if s[4] is None: continue
    zin = s[3] == 'g' and S[j - 1][4] is not None; once = KO[j - 1][1] if zin else 0.; hed = 1. if s[4] else 0.; ilk = ST[j]
    for i, (n, ph) in enumerate(s[4]):
        a = ST[j] + (ic(j, ph) if isinstance(ph, str) else 0.); ilk = a if i == 0 else ilk
        if ph == 0 and OL and OL[-1][0] == n: OL[-1][2] = EN[j]
        else: OL.append([n, a if ph != -1 or s[3] == 'g' else a - 1., EN[j]])
    if s[4] and s[4][0][1] == -1 and not zin: once = 1.
    KO[j] = (once, hed, ilk)
def vurgu(j):
    o, h, ilk = KO[j]; bag = lambda e: any(abs(ST[k] - e) < .01 and S[k][3] == 'g' for k in KO)
    def f(t):
        T0 = ST[j] + t; li = []
        for n, a, b in OL:
            if a < T0 < b + (.5 if bag(b) else 9) and any(ST[k] <= T0 + .6 and EN[k] >= a - 1.1 for k in (j,)): li.append((n, ss((T0 - a) / .4) * (1 - (ss((T0 - b) / .5) if bag(b) else 0)), T0 - a))
        return li, lerp(o, h, ss((T0 - ilk) / .6))
    return f
for j in KO: S[j][1].hl = vurgu(j)
# --- yazılar sahneden bağımsız: her biri okunacak kadar durur (belirme .45 + okuma + sönme .32)
def plan():
    O = []
    for j, s in enumerate(S):
        for y in s[2]:
            k = y[0]
            if k not in ('W', 'W3', 'N', 'C', 'L'): continue
            tx = y[2] if k == 'N' else y[1]; a = ST[j] + (ic(j, y[2]) if k in ('W', 'W3') else .15 if k == 'N' else .3); O.append(dict(j=j, k=k, y=y, a=a, b=EN[j], n=.77 + max(1.5, .06 * len(tx) + .7)))
    for i, o in enumerate(O):   # aynı fotoğraf sürüyorsa köşe notu da sürer
        while o['k'] == 'C' and o['j'] + 1 < len(S) and abs(EN[o['j']] - o['b']) < .01 and S[o['j'] + 1][3] == 'g' and not any(q[0] == 'C' for q in S[o['j'] + 1][2]): o['j'] += 1; o['b'] = EN[o['j']]
    L = [o for o in O if o['k'] == 'L']
    for o in L: o['b'] = L[-1]['b'] + .5; o['r'] = L.index(o)
    X = 110
    for o in L: o['x'] = X; X += mo.yazi(o['y'][1], 64, 700, .05, BEY)[0].shape[1] + 62
    for yer in (('W', 'N'), ('W3',), ('C',)):
        G = [o for o in O if o['k'] in yer]
        for i, o in enumerate(G):
            if o['b'] - o['a'] < o['n']:   # önce geçişin içine uzar, yetmezse biraz erken gelir
                sinir = min([EN[o['j']] + .9, SON] + [q['a'] - .05 for q in G[i + 1:i + 2]] + [q['a'] - .05 for q in L[:1] if q['a'] > o['a']]); o['b'] = max(o['b'], min(o['a'] + o['n'], sinir))
                o['a'] = min(o['a'], max(o['b'] - o['n'], ST[o['j']] + .3, G[i - 1]['b'] + .05 if i else 0))
    return O
YZ = plan()
def yazilar(im, T0):
    A = [o for o in YZ if o['a'] - .3 <= T0 < o['b']]
    if not A: return im
    so = lambda o: ss((o['b'] - T0) / .32); g = max([ss((T0 - o['a'] + .25) / .5) * so(o) for o in A if o['k'] != 'C'] + [0]); c = max([ss((T0 - o['a'] + .25) / .5) * so(o) for o in A if o['k'] == 'C'] + [0]); alt(im, 420, .62 * g)
    if c > 0: im[:150] = (im[:150] * (1 - .6 * c * np.linspace(1, 0, 150)[:, None, None])).astype('u1')
    for o in A:
        t = T0 - o['a']; y = o['y']; k = o['k']
        if t <= 0: continue
        q = so(o); tm = im if q >= 1 else im.copy(); p = t / .55
        if k in ('W', 'W3'): X = 110 if k == 'W' else min(1090, 1778 - mo.yazi(y[1], 112 if len(y[1]) < 20 else 84, 700, .05, BEY)[0].shape[1]); dik(tm, X, 806, 7, 118 * eo(p), ICE, cl(p * 3)); bas(tm, y[1], X + 32, 768 + (1 - eo(p)) * 18, 112 if len(y[1]) < 20 else 84, 700, .05, BEY, 1, p)
        elif k == 'N': bas(tm, f'{y[1]}', 118, 742, 150, 700, .02, ICE, 1, p); bas(tm, y[2], 218, 768, 112, 700, .05, BEY, 1, p - .2)
        elif k == 'L': son_ = max(r['r'] for r in A if r['k'] == 'L' and r['a'] < T0) == o['r']; X = o['x']; dik(tm, X, 899, 6, 52 * eo(p), ICE, cl(p * 3)); bas(tm, y[1], X + 24, 884, 64, 700, .05, BEY, 1 if son_ else .66, p)
        else: bas(tm, y[1], 1810, 52, 28, 600, .12, (226, 232, 242), .92, t / .6, 'r')
        if q < 1: im[:] = cv2.addWeighted(tm, q, im, 1 - q, 0)
    return im
def ust(im, j, t):
    s = S[j]; D = EN[j] - ST[j]; g = s[1]
    for y in s[2]:
        k = y[0]
        if 0: pass
        elif k == 'T':
            _, tx, u, v, dx, dy, ph = y; t0 = ic(j, ph, .45); p = (t - t0) / .5
            if p <= 0: continue
            px, py = g.yer(u, v, t / D); e = eo(p); ex, ey = px + dx * e, py + dy * e; cv2.circle(im, (int(px), int(py)), 7, ICE[::-1], -1, 16); cv2.circle(im, (int(px), int(py)), int(7 + 15 * e), ICE[::-1], 2, 16)
            r = 24 / max(1., math.hypot(dx, dy)); cv2.line(im, (int(px + dx * r * e), int(py + dy * r * e)), (int(ex), int(ey)), BEY[::-1], 2, 16); bas(im, tx, ex + (12 if dx >= 0 else -12), ey - 44, 46, 700, .08, BEY, 1, p - .4, 'l' if dx >= 0 else 'r')
        elif k == 'Y':
            for x, tx, m in ((540, y[1], .25), (1390, y[2], max(.5, g.gir[1] + .15))): bas(im, tx, x, 850, 60, 700, .12, BEY, 1, (t - m) / .5, 'c')
_r = np.random.default_rng(8); RK = sum(cv2.resize(_r.random((3 * 2 ** n, 5 * 2 ** n)).astype('f4'), (W, H), interpolation=2) / 1.7 ** n for n in range(6)); RK = (RK - RK.min()) / (RK.max() - RK.min())
def ham(j, t): v = S[j][1]; D = EN[j] - ST[j]; return v.kare(max(0, t), D if type(v) in (Foto, Belge) else D + TAIL)
def zoomla(im, z, dx=0, dy=0): return cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z) + dx], [0, z, H / 2 * (1 - z) + dy]]), (W, H), flags=1, borderMode=2)
def dalgin(im, r):   # netlik kaybı, parlak yerler açılır
    if r < .6: return im
    k = 4 if r > 5 else 2; q = cv2.resize(im, (W // k, H // k), interpolation=3).astype('f4') / 255; q = cv2.GaussianBlur(q ** 1.8, (0, 0), r / k); return (cv2.resize(q, (W, H)) ** (1 / 1.8) * 255).clip(0, 255).astype('u1')
def karis(a, b, m): return np.clip(a * (1 - m) + b * m, 0, 255)
def kare(i):
    t = i / FPS; j = max(k for k in range(len(S)) if ST[k] <= t + 1e-6); tt = t - ST[j]; g = S[j][3]; im = ham(j, tt).copy(); DU = DUR[g]
    if j and tt < DU:
        p = tt / DU; e = ss(p); on = ham(j - 1, EN[j - 1] - ST[j - 1] + tt); yon = 1 if j % 2 else -1
        if g == 'd': im = cv2.addWeighted(zoomla(on, 1 + .04 * e), 1 - e, zoomla(im, 1.04 - .04 * eo(p)), e, 0)
        elif g in 'pb':   # içine süzülme: iki görüntü aynı yöne büyür
            q = .13 if g == 'p' else .20; r = 9 if g == 'b' else 4; im = cv2.addWeighted(dalgin(zoomla(on, 1 + q * e), r * e), 1 - e, dalgin(zoomla(im, 1 + q * .7 * (1 - eo(p))), r * (1 - e)), e, 0)
        elif g == 'q':   # netlik kayar: eski bulanıklaşır, yenisi bulanıktan netleşir
            q = ss((p - .22) / .56); im = cv2.addWeighted(dalgin(zoomla(on, 1 + .03 * e), 26 * ss(p / .6)), 1 - q, dalgin(zoomla(im, 1.05 - .05 * eo(p)), 26 * (1 - ss((p - .35) / .65))), q, 0)
        elif g == 's':   # duman: eski görüntü sis gibi dağılır
            m = np.clip((e * 1.55 - RK) / .55, 0, 1)[..., None]; m = m * m * (3 - 2 * m); k = 4 * m * (1 - m); im = np.clip(zoomla(on, 1 + .05 * e) * (1 - m) + zoomla(im, 1.06 - .06 * eo(p)) * m + k * np.array((34, 28, 24), 'f4') * (1 - p), 0, 255).astype('u1')
        elif g == 'l':   # ışık süzülür, arkasından yeni görüntü gelir
            x0 = lerp(-700, W + 700, e); q = xx + (yy - H / 2) * .35; m = np.clip((x0 - q) / 760 + .5, 0, 1)[..., None]; m = m * m * (3 - 2 * m); k = np.exp(-((q - x0) / 340) ** 2)[..., None]; im = np.clip(on * (1 - m) + zoomla(im, 1.05 - .05 * eo(p)) * m + k * np.array((92, 78, 66), 'f4') * math.sin(math.pi * p), 0, 255).astype('u1')
        elif g == 'k':   # objektifin önünden geçen karanlık: kesme gölgenin içinde kaybolur
            x0 = lerp(-1050, W + 1050, p * .5 + e * .5); q = (xx if yon > 0 else W - xx) + (yy - H / 2) * .22; m = np.clip((x0 - q) / 260 + .5, 0, 1)[..., None]; k = 1 - np.clip((700 - np.abs(q - x0)) / 420, 0, 1); k = (k * k * (3 - 2 * k))[..., None]; d = 34 * yon * p; im = np.clip((zoomla(on, 1 + .03 * ss(p * 2.2), d) * (1 - m) + zoomla(im, 1.04 - .04 * eo(p), -34 * yon * (1 - eo(p))) * m) * (.03 + .97 * k), 0, 255).astype('u1')
        elif g == 'w':   # hızlı kamera kayması: iki görüntü aynı hareketin iki ucu
            q = p * p * p * (p * (6 * p - 15) + 10); v = 30 * p * p * (1 - p) ** 2 / 1.875; s = W * .62; n = int(230 * v) | 1; A = zoomla(on, 1 + .02 * ss(p * 2.2), -yon * s * q); B_ = zoomla(im, 1.02 - .02 * eo(p), yon * s * (1 - q)); m = ss((p - .34) / .32); im = cv2.addWeighted(A, 1 - m, B_, m, 0); im = cv2.blur(cv2.blur(im, (n, 1)), (max(1, n // 2) | 1, 1)) if n > 2 else im
        elif g == 'f':   # işaret tabancası ateşlenir: ışık namludan açılır, söndüğünde yeni görüntü
            a = ss(p / .28) * (1 - ss((p - .30) / .70)); r = np.hypot(xx - .50 * W, yy - .40 * H); R_ = 120 + 1700 * ss(p / .34); G_ = np.exp(-(r / R_) ** 2)[..., None]; m = ss((p - .20) / .22); im = np.clip(karis(on.astype('f4'), zoomla(im, 1.05 - .05 * eo(p)).astype('f4'), m) + (G_ * .85 + .25) * a * np.array((255, 246, 236), 'f4'), 0, 255).astype('u1')
    im = bitir(im, i)
    son = EN[j] - ST[j] - tt
    if j + 1 < len(S) and son < .32: tm = im.copy(); ust(im, j, tt); q = ss(son / .32); im = cv2.addWeighted(im, q, tm, 1 - q, 0)
    else: ust(im, j, tt)
    return yazilar(im, t)
def haupt():
    m = sys.argv[1]
    if m == 'zeit':
        print(f'{SON:.1f} sn, {NF} kare, {len(S)} sahne, ort {SON/len(S):.1f}')
        for j, s in enumerate(S): print(f'{j:3d} {ST[j]:6.1f} {EN[j]-ST[j]:4.1f} {type(s[1]).__name__:7s} {s[0]}')
    elif m == 'bild':
        for x in sys.argv[3:]: j, f = (x.split('@') + ['.8'])[:2]; j = int(j); cv2.imwrite(f'{sys.argv[2]}/{j:03d}.jpg', cv2.resize(kare(int((ST[j] + (EN[j] - ST[j]) * float(f)) * FPS)), (W // 2, H // 2), interpolation=3), [1, 88])
    elif m == 'teil':
        k, n, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; cv2.setNumThreads(1); a, b = (NF * k // n, NF * (k + 1) // n) if len(sys.argv) < 7 else (int(sys.argv[5]), min(NF, int(sys.argv[6])))
        P = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', os.environ.get('CRF', '21'), '-maxrate', os.environ.get('MAXR', '12M'), '-bufsize', '20M', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(a, b):
            P.stdin.write(kare(i).tobytes())
            if (i - a) % 100 == 0: open(out + '.log', 'w').write(f'{i-a}/{b-a}')
        P.stdin.close(); P.wait(); open(out + '.log', 'w').write('fertig')

if __name__ == '__main__': haupt()
