"""python3 kurgu.py zeit | bild N.. | teil K N AUS.mp4 | kontakt AUS.jpg
Zaman: zaman.json (seslendirmenin kelime başlangıçları [[kelime, sn], ...]) varsa ondan, yoksa kelime uzunluğuna göre tahmin."""
import sys, json, re, os, subprocess
from motor import *
from sahneler import S
HERE = os.path.dirname(os.path.abspath(__file__)); TXT = open(HERE + '/../../script_de.txt').read().strip(); WD = TXT.split()
REHBER = os.environ.get('REHBER', '1') == '1'
nz = lambda w: re.sub(r'[^\wäöüß.]', '', w.lower()).strip('.')
NW = [nz(w) for w in WD]
def bul(ph, a=0):
    q = [nz(w) for w in ph.split()]
    for i in range(a, len(NW) - len(q) + 1):
        if NW[i:i + len(q)] == q: return i
    raise SystemExit(f'ifade yok ({a}): {ph}')
KI = []; a = 0
for s in S: a = bul(s[0], a); KI.append(a); a += 1
bolum = {k for k, s in zip(KI, S) if any(y[0] == 'K' for y in s[2])}
def zaman():
    z = HERE + '/zaman.json'
    if os.path.exists(z):
        T = [t for _, t in json.load(open(z))]; assert len(T) == len(WD); return T, T[-1] + 4.
    t, T = .6, []
    sy = lambda w: 1 if not re.search(r'\d', w) else 5 if len(w) > 3 else 3
    hc = lambda w: max(1, len(re.findall(r'[aeiouyäöü]+', w.lower())))
    for i, w in enumerate(WD):
        if i in bolum: t += .75
        T.append(t); t += .105 + .163 * (hc(w) if sy(w) == 1 else sy(w)) + (.44 if w[-1] in '.!' else .17 if w[-1] == ',' else 0)
    return [x * .94 for x in T], t * .94 + 3.
T, SON = zaman(); ST = [0.] + [max(0, T[k] - .10) for k in KI[1:]]
for j, s in enumerate(S):
    if j and any(y[0] == 'K' for y in s[2]): ST[j] -= .55
EN = ST[1:] + [SON]; NF = int(SON * FPS)
SN = []; b = 0      # rehber altyazı satırları
for i, w in enumerate(WD):
    ln = len(' '.join(WD[b:i + 1]))
    if w[-1] in '.!' or (w[-1] == ',' and ln > 34) or ln > 62 or i == len(WD) - 1: SN.append((T[b], T[min(i + 1, len(WD) - 1)] if i + 1 < len(WD) else SON, ' '.join(WD[b:i + 1]))); b = i + 1
ICE = (169, 196, 230); KZ = (232, 130, 130); BEY = (240, 244, 250)
_L = {}
def ic(j, ph, d=.35):
    """ifade -> sahne içi saniye"""
    if not ph: return d
    e = KI[j + 1] if j + 1 < len(KI) else len(WD); k = bul(ph, KI[j]); assert k < e + 1, (S[j][0], ph); return max(.1, T[k] - ST[j] - .08)
def ust(im, j, t):
    s = S[j]; D = EN[j] - ST[j]; g = s[1]; cik = ss((D - t) / .25)
    ws = any(y[0] in 'WBE' for y in s[2])
    if ws: alt(im, 420, .62 * ss(t / .5))
    if any(y[0] == 'L' for y in s[2]): im[:, 1100:] = (im[:, 1100:] * (1 - .72 * ss(t / .5) * np.clip(np.linspace(0, 2.2, W - 1100), 0, 1)[None, :, None])).astype('u1')
    if any(y[0] == 'C' for y in s[2]): im[:150] = (im[:150] * (1 - .6 * ss(t / .5) * np.linspace(1, 0, 150)[:, None, None])).astype('u1')
    for y in s[2]:
        k = y[0]
        if k == 'K':
            p = (t - .3) / .8; q = ss((min(D, 5.5) - t) / .4) if D > 5.5 else 1.
            n = bas(im, f'KAPITEL {y[1]}', 110, 70, 30, 600, .22, ICE, q, p); dik(im, 110, 128, 90 * eo(p), 3, ICE, q * cl(p * 3)); bas(im, y[2], 110, 128, 62, 700, .08, BEY, q, p - .25)
        elif k == 'W':
            t0 = ic(j, y[2]); p = (t - t0) / .55; dik(im, 110, 806, 7, 118 * eo(p), ICE, cl(p * 3)); bas(im, y[1], 142, 768 + (1 - eo(p)) * 18, 112 if len(y[1]) < 22 else 84, 700, .05, BEY, 1, p)
        elif k == 'B':
            p = (t - .25) / .5; bas(im, f'BLICK {y[1]}', 142, 748, 38, 600, .22, BEY, 1, p); dik(im, 110, 770, 7, 158 * eo(p), ICE, cl(p * 3)); bas(im, y[2], 142, 780, 112, 700, .05, BEY, 1, p - .2)
        elif k == 'C':
            p = (t - .5) / .7; X = 1810; bas(im, y[1], X, 52, 28, 600, .12, (226, 232, 242), .92, p, 'r')
        elif k == 'T':
            _, tx, u, v, dx, dy, ph = y; t0 = ic(j, ph, .45 + .25 * u); p = (t - t0) / .5
            if p <= 0: continue
            px, py = g.yer(u, v, t / D); e = eo(p); ex, ey = px + dx * e, py + dy * e; cv2.circle(im, (int(px), int(py)), 7, ICE[::-1], -1, 16); cv2.circle(im, (int(px), int(py)), int(7 + 15 * e), ICE[::-1], 2, 16)
            r = 24 / max(1., math.hypot(dx, dy)); cv2.line(im, (int(px + dx * r * e), int(py + dy * r * e)), (int(ex), int(ey)), BEY[::-1], 2, 16); bas(im, tx, ex + (12 if dx >= 0 else -12), ey - 44, 42, 700, .08, BEY, 1, p - .4, 'l' if dx >= 0 else 'r')
        elif k == 'X':
            t0 = ic(j, None, .7); p = (t - t0) / .4; bas(im, y[2], 1440, 915, 46, 700, .16, BEY, 1, p, 'c')
            if len(y[1]) and p > 0: e = eo(p); bas(im, y[1], 480, 905, 62, 700, .14, KZ, 1, p, 'c'); cv2.line(im, (190, 250), (int(190 + 580 * e), int(250 + 560 * e)), KZ[::-1], 5, 16)
        elif k == 'Y':
            bas(im, y[1], 540, 900, 58, 700, .12, BEY, 1, (t - .4) / .5, 'c'); bas(im, y[2], 1390, 900, 58, 700, .12, BEY, 1, (t - max(.9, D * .35)) / .5, 'c')
        elif k == 'D':
            t0 = ic(j, y[1], 1.); p = (t - t0) / .5
            for x, m, c in ((480, .345, ICE), (1440, .60, BEY)):   # kasket alt kenarı
                X, Y = x, int(H * m)
                if p > -.6: e = eo(p + .6); cv2.line(im, (int(X - 330 * e), Y), (int(X + 330 * e), Y), c[::-1], 3, 16)
            bas(im, 'BRITISCH', 480, 905, 46, 700, .16, BEY, 1, (t - .4) / .5, 'c'); bas(im, 'DEUTSCH', 1440, 905, 46, 700, .16, BEY, 1, (t - .4) / .5, 'c'); bas(im, 'ÜBER 5 CM TIEFER', 960, int(H * .68), 76, 700, .05, BEY, 1, p, 'c')
        elif k == 'P':
            bas(im, 'ERFASSTE WUNDEN, FRANKREICH 1918', 960, 200, 34, 600, .16, (205, 215, 230), 1, (t - .3) / .6, 'c')
            bas(im, 'SPLITTER UND SCHRAPNELL  ETWA 1/2', 300, 770, 50, 700, .05, ICE, 1, (t - g.t1) / .5); bas(im, 'GEWEHR UND MG  ETWA 1/3', 1660, 770, 50, 700, .05, KZ, 1, (t - g.t2) / .5, 'r')
        elif k == 'L':
            p = (t - max(.4, D * .42)) / .5
            for n in range(1, y[1] + 1):
                u, v = [(q[2], q[3]) for q2 in S[-12:] for q in q2[2] if q[0] == 'L' and q[1] == n][0]; pp = 9 if n < y[1] else p; Y = 330 + (n - 1) * 130; dik(im, 1330, Y + 14, 5, 92 * eo(pp), ICE, cl(pp * 3)); bas(im, f'{n}  {u}', 1356, Y - 4, 32, 600, .18, ICE, 1, pp); bas(im, v, 1356, Y + 30, 56, 700, .05, BEY, 1, pp - .15)
        elif k == 'E':
            bas(im, 'ANGEHÖRIGER DER WEHRMACHT', 960, 800, 74, 700, .10, BEY, 1, (t - ic(j, 'ein Angehöriger')) / .8, 'c'); bas(im, 'MIT STAHLHELM', 960, 898, 46, 600, .24, BEY, 1, (t - ic(j, 'mit Stahlhelm')) / .8, 'c')
_O = [None]
def hiz(im, kx, ky):
    s = cv2.resize(im, (W // 2, H // 2), interpolation=3); s = cv2.blur(s, (max(1, int(kx) | 1), max(1, int(ky) | 1))); return cv2.resize(s, (W, H))
def ham(j, t): return S[j][1].kare(max(0, t), EN[j] - ST[j])
def zoomla(im, z): return cv2.warpAffine(im, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=1, borderMode=2)
def kare(i):
    t = i / FPS; j = max(k for k in range(len(S)) if ST[k] <= t + 1e-6); tt = t - ST[j]; g = S[j][3]; im = ham(j, tt).copy(); DU = dict(c=0, f=.36, z=.40, w=.36, d=.60, b=.9)[g]
    if j == 0: im = cv2.convertScaleAbs(im, alpha=.5 + .5 * ss(tt / .4))
    elif tt < DU:
        p = tt / DU
        if g == 'f': im = cv2.convertScaleAbs(im, alpha=1 + 1.5 * (1 - p) ** 2, beta=60 * (1 - p) ** 2)
        else:
            pr = lambda: ham(j - 1, EN[j - 1] - ST[j - 1] + tt); e = ss(p)
            if g == 'd': im = cv2.addWeighted(pr(), 1 - e, im, e, 0)
            elif g == 'z': im = zoomla(pr(), 1 + .45 * (p * 2) ** 2) if p < .5 else zoomla(im, 1 + .30 * (2 - 2 * p) ** 2); q = 1 - abs(2 * p - 1); im = hiz(im, 1 + 26 * q, 1 + 16 * q) if q > .12 else im
            elif g == 'w':
                o = int(W * (4 * p ** 3 if p < .5 else 1 - (2 - 2 * p) ** 3 / 2)); q = math.sin(math.pi * p); a = pr(); n = np.empty_like(im); n[:, :W - o] = a[:, o:]; n[:, W - o:] = im[:, :o]; im = hiz(n, 1 + 110 * q, 1) if q > .1 else n
            elif g == 'b': im = cv2.convertScaleAbs(pr(), alpha=1 - p / .4) if p < .4 else cv2.convertScaleAbs(im, alpha=(p - .4) / .6)
    im = bitir(im, i)
    if not (g == 'w' and tt < DU * .6): ust(im, j, tt)
    if REHBER:
        alt(im, 150, .55)
        for a, b, x in [q for q in SN if q[0] <= t + .05][-1:]:
            if t < b + .4: bas(im, x, 960, 1002, 30, 500, .02, (226, 232, 240), .95, 1, 'c')
    if t > SON - 1.2: im = cv2.convertScaleAbs(im, alpha=cl((SON - t - .1) / 1.1))
    return im
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'zeit':
        print(f'{SON:.1f} sn, {NF} kare, {len(S)} sahne, ort {SON/len(S):.1f}')
        for j, s in enumerate(S): print(f'{j:3d} {ST[j]:6.1f} {EN[j]-ST[j]:4.1f} {type(s[1]).__name__:7s} {s[0]}')
    elif m == 'bild':
        for x in sys.argv[3:]: j, f = (x.split('@') + ['.8'])[:2]; j = int(j); cv2.imwrite(f'{sys.argv[2]}/{j:03d}.jpg', cv2.resize(kare(int((ST[j] + (EN[j] - ST[j]) * float(f)) * FPS)), (960, 540), interpolation=3), [1, 88])
    elif m == 'teil':
        k, n, out = int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]; cv2.setNumThreads(1); a, b = NF * k // n, NF * (k + 1) // n
        P = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', '23', '-maxrate', '12M', '-bufsize', '20M', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
        for i in range(a, b):
            P.stdin.write(kare(i).tobytes())
            if (i - a) % 100 == 0: open(out + '.log', 'w').write(f'{i-a}/{b-a}')
        P.stdin.close(); P.wait(); open(out + '.log', 'w').write('fertig')
