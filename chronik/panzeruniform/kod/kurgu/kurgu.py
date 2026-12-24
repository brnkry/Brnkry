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
ST = [0.] + [max(0, T[k] - .12) for k in KI[1:]]; EN = ST[1:] + [SON]; NF = int(SON * FPS)
ICE = (169, 196, 230); BEY = (240, 244, 250)
def ic(j, ph, d=.35):
    """ifade -> sahne içi saniye"""
    if not ph: return d
    e = KI[j + 1] if j + 1 < len(KI) else len(WD); k = bul(ph, KI[j]); assert k < e + 1, (S[j][0], ph); return max(.1, T[k] - ST[j] - .08)
def sinir(v):
    """kamera fotoğrafın dışına taşmasın (kenarda koyu şerit olmaz)"""
    h, w = yukle(v.n)[0].shape[:2]; at = min(1., 62 / max(1e-3, abs(v.par[0]) + W * .5 * v.dz)) * (abs(v.par[0]) + W * .5 * v.dz) / 2 + 6; ay = abs(v.par[1]) / 2 + H * .25 * v.dz + 6
    def g(k): u, y, z = k; z = min(z, .995 / (1 + 2 * ay / H), .995 * w / h * H / (W + 2 * at)); a = z * h / H * (W / 2 + at) / w; b = z * (.5 + ay / H); return min(max(u, a), 1 - a), min(max(y, b), 1 - b), z
    v.k0, v.k1 = g(v.k0), g(v.k1)
SINIR = [j for j, s in enumerate(S) for v in [s[1].bg if type(s[1]) is Stapel else s[1]] if type(v) is Foto for a in [(v.k0, v.k1)] if sinir(v) or max(abs(x - y) for p, q in zip(a, (v.k0, v.k1)) for x, y in zip(p, q)) > .002]
OP = lambda j: S[j][1] if type(S[j][1]) is Foto and S[j][1].n == 'p08.jpg' else None
for j, s in enumerate(S):
    v = s[1]
    if type(v) is Foto:
        v.D = EN[j] - ST[j]
        if s[3] == 'g': v.on = S[j - 1][1].k1
    if type(v) is Belge: v.vur = [(*q[:4], ic(j, q[4]) if isinstance(q[4], str) else q[4]) for q in v.vur]
    if type(v) is Stapel: v.t0 = ic(j, v.ph); v.bg.D = EN[j] - ST[j]
    if type(v) is Miger and v.gir: v.gir = [ic(j, g) if isinstance(g, str) else g for g in v.gir]
    if type(v) is Oel and v.art in ('feld', 'schwarz'): v.v = ST[j] - ST[[i for i, q in enumerate(S) if type(q[1]) is Oel][0]]
    if getattr(v, 'rel', 0): v.hl = (lambda v: lambda t: ([('RELIEF', v.n, cl(t / v.D), yukle(v.n)[0].shape[:2])], 1.))(v)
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
            if a < T0 < b + (.5 if bag(b) else 0) and any(ST[k] <= T0 + .6 and EN[k] >= a - 1.1 for k in (j,)): li.append((n, ss((T0 - a) / .4) * (1 - ss((T0 - b) / .5)), T0 - a))
        return li, lerp(o, h, ss((T0 - ilk) / .6))
    return f
for j in KO: S[j][1].hl = vurgu(j)
def ust(im, j, t):
    s = S[j]; D = EN[j] - ST[j]; g = s[1]
    if any(y[0] in ('W', 'N') for y in s[2]): alt(im, 420, .62 * ss(t / .5))
    if any(y[0] == 'C' for y in s[2]): im[:150] = (im[:150] * (1 - .6 * ss(t / .5) * np.linspace(1, 0, 150)[:, None, None])).astype('u1')
    for y in s[2]:
        k = y[0]
        if k in ('W', 'W3'):
            t0 = ic(j, y[2]); p = (t - t0) / .55; X = 110 if k == 'W' else 1090; dik(im, X, 806, 7, 118 * eo(p), ICE, cl(p * 3)); bas(im, y[1], X + 32, 768 + (1 - eo(p)) * 18, 112 if len(y[1]) < 20 else 84, 700, .05, BEY, 1, p)
        elif k == 'N':
            p = (t - .15) / .5; bas(im, f'{y[1]}', 118, 742, 150, 700, .02, ICE, 1, p); w = 100; bas(im, y[2], 118 + w, 768, 112, 700, .05, BEY, 1, p - .2)
        elif k == 'C': bas(im, y[1], 1810, 52, 28, 600, .12, (226, 232, 242), .92, (t - .3) / .6, 'r')
        elif k == 'T':
            _, tx, u, v, dx, dy, ph = y; t0 = ic(j, ph, .45); p = (t - t0) / .5
            if p <= 0: continue
            px, py = g.yer(u, v, t / D); e = eo(p); ex, ey = px + dx * e, py + dy * e; cv2.circle(im, (int(px), int(py)), 7, ICE[::-1], -1, 16); cv2.circle(im, (int(px), int(py)), int(7 + 15 * e), ICE[::-1], 2, 16)
            r = 24 / max(1., math.hypot(dx, dy)); cv2.line(im, (int(px + dx * r * e), int(py + dy * r * e)), (int(ex), int(ey)), BEY[::-1], 2, 16); bas(im, tx, ex + (12 if dx >= 0 else -12), ey - 44, 46, 700, .08, BEY, 1, p - .4, 'l' if dx >= 0 else 'r')
        elif k == 'Y':
            for x, tx, m in ((540, y[1], .25), (1390, y[2], max(.5, g.gir[1] + .15))): bas(im, tx, x, 850, 60, 700, .12, BEY, 1, (t - m) / .5, 'c')
_r = np.random.default_rng(8); RK = sum(cv2.resize(_r.random((3 * 2 ** n, 5 * 2 ** n)).astype('f4'), (W, H), interpolation=2) / 1.7 ** n for n in range(6)); RK = (RK - RK.min()) / (RK.max() - RK.min())
def ham(j, t): return S[j][1].kare(max(0, t), EN[j] - ST[j])
def zoomla(im, z): return cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=1, borderMode=2)
def kare(i):
    t = i / FPS; j = max(k for k in range(len(S)) if ST[k] <= t + 1e-6); tt = t - ST[j]; g = S[j][3]; im = ham(j, tt).copy(); DU = dict(c=0, g=0, o=0, f=.40, p=.80, s=1.05, l=.95, d=.60, b=.70)[g]
    if j and tt < DU:
        p = tt / DU
        if g == 'f': im = cv2.convertScaleAbs(im, alpha=1 + .55 * (1 - p) ** 2, beta=22 * (1 - p) ** 2)
        else:
            pr = lambda: ham(j - 1, EN[j - 1] - ST[j - 1] + tt); e = ss(p)
            if g == 'd': im = cv2.addWeighted(pr(), 1 - e, im, e, 0)
            elif g == 'p': im = cv2.addWeighted(zoomla(pr(), 1 + .10 * e), 1 - e, zoomla(im, 1.07 - .07 * eo(p)), e, 0)   # içine süzülme
            elif g == 's':   # duman: eski görüntü sis gibi dağılır
                m = np.clip((e * 1.5 - RK) / .42, 0, 1)[..., None]; k = 4 * m * (1 - m); im = np.clip(pr() * (1 - m) + im * m + k * np.array((34, 28, 24), 'f4') * (1 - p), 0, 255).astype('u1')
            elif g == 'l':   # ışık süzülür, arkasından yeni görüntü gelir
                x0 = lerp(-500, W + 500, e); q = xx + (yy - H / 2) * .35; m = np.clip((x0 - q) / 420 + .5, 0, 1)[..., None]; k = np.exp(-((q - x0) / 300) ** 2)[..., None]; im = np.clip(pr() * (1 - m) + im * m + k * np.array((92, 78, 66), 'f4') * math.sin(math.pi * p), 0, 255).astype('u1')
            elif g == 'b': im = cv2.addWeighted(zoomla(pr(), 1 + .16 * e), 1 - e, zoomla(im, 1.10 - .10 * eo(p)), e, 0)   # bölüm: hızlanan iç içe geçiş, siyah ara yok
    im = bitir(im, i)
    son = EN[j] - ST[j] - tt; 
    if j + 1 < len(S) and S[j + 1][3] == 'g' and son < .4: tm = im.copy(); ust(im, j, tt); q = ss(son / .4); im = cv2.addWeighted(im, q, tm, 1 - q, 0)
    else: ust(im, j, tt)
    return im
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
