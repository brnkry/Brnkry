"""9:16 (Facebook Reels): python3 dik.py bild KLASÖR N@.8 .. | teil 0 1 AUS.mp4 KARE0 KARE1. 16:9 filmle aynı sahne listesi, zaman ve ses; her sahneye dikey kadraj, siyah bant yok.
Yazılar güvenli alanda: üstte 270, altta 1250 pikselin arası. KAM = (u, v, görünen en oranı); konu yüksekliğin %42'sinde durur."""
import os; os.environ['DIK'] = '1'
import sahneler
from sahneler import *
import ozel, motor as mo, glanz
glanz.M = {k: glanz.M[k].copy() for k in glanz.M.files}; _c, _l, _s, _ = cv2.connectedComponentsWithStats(np.uint8(glanz.M['jacke'] > 8)); glanz.M['jacke'][_l != 1 + int(np.argmax(_s[1:, 4]))] = 0   # çenedeki maske artığı
W, H = mo.W, mo.H
KAM = {
0: ((.50, .34, .84), (.50, .41, .86)), 1: ((.48, .60, .80), (.47, .625, .72)), 2: ((.60, .63, .55), (.73, .632, .30)), 5: ((.50, .36, .80), (.50, .345, .66)), 6: ((.48, .62, .86), (.48, .64, .86)),
27: ((.50, .54, .86), (.50, .50, .86)), 29: ((.50, .70, .86), (.50, .72, .80)), 31: ((.47, .58, .62), (.47, .575, .52)), 32: ((.47, .60, .50), (.48, .62, .42)),
39: ((.50, .68, .86), (.50, .72, .84)), 40: ((.50, .72, .84), (.53, .74, .74)), 41: ((.56, .85, .60), (.62, .88, .46)), 42: ((.50, .72, .64), (.53, .74, .56)), 45: ((.52, .20, .80), (.54, .19, .62)),
68: ((.50, .74, .86), (.50, .68, .86)), 81: ((.50, .34, .78), (.50, .40, .86)), 82: ((.46, .62, .64), (.462, .632, .60)), 85: ((.30, .86, .60), (.19, .90, .29)), 86: ((.50, .50, .86), (.50, .46, .86)),
87: ((.47, .62, .74), (.66, .632, .44)), 88: ((.73, .632, .36), (.725, .632, .28)), 89: ((.725, .632, .28), (.62, .63, .46)), 90: ((.50, .42, .86), (.50, .36, .84)), 91: ((.48, .66, .86), (.48, .66, .86)), 92: ((.50, .35, .72), (.50, .33, .56)),
7: ((.50, .50, .39), (.57, .44, .32)), 25: ((.66, .50, .37), (.54, .50, .39)), 8: ((.82, .50, .31), (.74, .60, .26)), 13: ((.47, .50, .31), (.52, .50, .28)), 14: ((.56, .50, .28), (.60, .45, .24)),
15: ((.62, .40, .50), (.68, .36, .42)), 36: ((.40, .54, .52), (.36, .58, .46)), 38: ((.36, .62, .46), (.34, .66, .36)), 16: ((.42, .22, .72), (.44, .22, .82)), 37: ((.50, .24, .80), (.48, .21, .64)),
18: ((.30, .45, .34), (.36, .45, .32)), 19: ((.36, .45, .32), (.62, .50, .34)), 28: ((.37, .45, .31), (.35, .43, .27)), 43: ((.42, .45, .28), (.62, .50, .31)), 30: ((.47, .55, .36), (.46, .60, .28)), 47: ((.58, .50, .365), (.48, .55, .34)),
46: ((.57, .42, .36), (.57, .38, .26)), 51: ((.50, .50, .315), (.505, .50, .29)), 52: ((.505, .50, .29), (.51, .50, .255)), 58: ((.51, .50, .25), (.51, .50, .30)), 53: ((.45, .22, .50), (.46, .28, .62)), 54: ((.50, .30, .75), (.50, .22, .55)),
55: ((.46, .42, .345), (.38, .40, .30)), 56: ((.30, .50, .39), (.24, .42, .34)), 59: ((.64, .60, .37), (.67, .66, .30)), 62: ((.84, .45, .30), (.74, .60, .27)), 79: ((.78, .55, .29), (.72, .60, .25)),
70: ((.30, .45, .37), (.42, .45, .37)), 71: ((.42, .45, .37), (.42, .43, .30)), 72: ((.42, .45, .37), (.41, .38, .28)), 73: ((.62, .48, .36), (.605, .47, .26)), 80: ((.40, .50, .365), (.58, .45, .34))}
FILM = {3: (.62, .72), 4: (.32, .36), 12: (.42, .47), 24: (.46, .42), 35: (.62, .66), 44: (.62, .66), 49: (.36, .34), 63: (.60, .56), 64: (.74, .72), 67: (.32, .34), 74: (.40, .38), 76: (.66, .62), 78: (.22, .79), 93: (.78, .68)}
KAR = {66: (.42, .72), 69: (.42, .56)}
YER = {10: 770, 11: 960, 59: 900, 85: 1020}     # yazının alt kenarı (varsayılan 1235)
TX = {41: (-150, -330)}
class FilmD(Film):
    """tam yüksek dikey kesit; cx = kadraj ortası"""
    def kare(s, t, D):
        im = s.ham(min(s.enson, s.t0 + t * s.hiz)); h0, w0 = im.shape[:2]; p = cl(t / D); z = lerp(1., 1.06, p); ya, yb = .05 * h0, .955 * h0; h2 = (yb - ya) / z; cy = (ya + yb) / 2; cx = lerp(*s.cx, ss(p)) * w0; k = H / h2
        g = cv2.warpAffine(cv2.cvtColor(im, 6), np.float32([[k, 0, W / 2 - cx * k], [0, k, H / 2 - cy * k]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=1)
        if s.lv is None: s.lv = np.percentile(g[::6, ::6], (1, 99.3))
        a, b = s.lv; b = max(b, a + 70); g = cv2.convertScaleAbs(g, alpha=222 * s.br / (b - a), beta=-a * 222 * s.br / (b - a) + 6); g = cv2.addWeighted(g, 1.35, cv2.GaussianBlur(g, (0, 0), 2.2), -.35, 0); return cv2.LUT(cv2.cvtColor(g, 8), GL)
_X9, _Y9 = np.meshgrid(np.arange(1920, dtype='f4'), np.arange(1080, dtype='f4'))
def quer(f, *a):
    """görüntüyü 16:9 hesaplar"""
    al = (ozel.W, ozel.H, mo.xx, mo.yy); ozel.W, ozel.H, mo.xx, mo.yy = 1920, 1080, _X9, _Y9
    try: return f(*a)
    finally: ozel.W, ozel.H, mo.xx, mo.yy = al
class KarelerD(Kareler):
    def kare(s, t, D): im = quer(Kareler.kare, s, t, D); k = H / 1080; cx = lerp(*s.cx, ss(cl(t / D)) * .6 + cl(t / D) * .4) * 1920; return cv2.warpAffine(im, np.float32([[k, 0, W / 2 - cx * k], [0, k, 0]]), (W, H), flags=2, borderMode=1)
class OelD(Oel):
    """iki kumaş alt alta: üstte feldgrau, altta siyah, aynı anda düşen damla. ende: tek damla"""
    TEIL = 800
    def __init__(s, o): s.art, s.v = o.art, 0.; s.k0 = s.k1 = (.5, .5, 1.)
    def kare(s, t, D):
        im = quer(Oel.kare, s, .5, 1.) if 0 else quer(s.roh, t, D); T = t + s.v; g = lambda u, y, k: cv2.warpAffine(im, np.float32([[k, 0, W / 2 - u * 1920 * k], [0, k, min(0, max(H - 1080 * k, y - .545 * 1080 * k)) if s.art == 'ende' else y - .545 * 1080 * k]]), (W, H), flags=2, borderMode=2)
        if s.art == 'ende': p = cl(t / D); return g(lerp(.30, .285, ss(p)), 860, lerp(2.35, 1.80, ss(p)))
        k = lerp(1.62, 1.80, cl(T / 8.)); a, b = g(.278, 430, k), g(.765, 1130, k); f, q = (1., 1.) if s.art == 'fall' else (1., lerp(1, .55, ss(t / .6))) if s.art == 'feld' else (lerp(1, .55, ss(t / .6)), lerp(.55, 1.12, ss(t / .6)))
        o = np.vstack([cv2.convertScaleAbs(a[:s.TEIL], alpha=f), cv2.convertScaleAbs(b[s.TEIL:], alpha=q)]); o[s.TEIL - 3:s.TEIL + 3] = (24, 18, 14); return o
    def roh(s, t, D): return Oel.kare(s, t, 1e9)
def breit(f, B):
    im = cv2.imread(f'{KG}/img/{f.n}', -1); h, w = im.shape[:2]
    def ein(k): u, v, b = k; z = min(.985, b * w * H / (W * h)); hb = z * h * W / H / w / 2; return cl(u, hb + .004, 1 - hb - .004) if hb < .496 else .5, cl(v + .08 * z, z / 2 + .004, 1 - z / 2 - .004), z
    f.k0, f.k1 = map(ein, B); f.par = tuple(p * .5 for p in f.par); f.dz *= .6; return f
def belge(b):
    """işaretli satır ekranın enini doldurur, %42 yükseklikte"""
    im = cv2.imread(f'{KG}/img/{b.n}'); h, w = im.shape[:2]; q = list(b.vur) + [(*n, 0) for n in b.net]; L = [(c - e / 2, c + e / 2) for _, c, _, e, _ in b.tr]
    def ein(k, i):
        u, v, z = k; br = min(z * h * 16 / 9 / w, (.98, .80)[i])
        if q: a, e = min([x[0] for x in q] + [x[0] for x in L]), max([x[2] for x in q] + [x[1] for x in L]); u = lerp(u, (a + e) / 2, (.6, 1.)[i]); br = min(br, max((e - a) * (1.35, 1.14)[i], .52))
        z = br * w * H / (W * h); return cl(u, br / 2 - .03, 1.03 - br / 2), cl(v + .06 * z, z / 2 - .06, max(z / 2 - .06, 1.20 - z / 2)), z
    b.k0, b.k1 = ein(b.k0, 0), ein(b.k1, 1); return b
MIG = {61: [(540, 690, 820)], 65: [(540, 520, 480), (540, 1050, 620)], 83: [(540, 530, 680), (540, 1040, 680)], 84: [(540, 650, 980)]}; MY = {65: (790, 1254), 83: (752, 1262)}
mo.STU[:] = 0; _b = np.exp(-((mo.xx - W * .5) / 700) ** 2 - ((mo.yy - H * .43) / 900) ** 2); mo.STU += np.dstack([_b * 50 + 12, _b * 38 + 9, _b * 29 + 7]).astype('f4')
mo.VGu[:] = (np.dstack([1 - .40 * np.clip((((mo.xx - W / 2) / (W * .70)) ** 2 + ((mo.yy - H / 2) / (H * .66)) ** 2) - .22, 0, 1)] * 3) * 255).astype('u1')
for j, s in enumerate(S):
    g = s[1]; ty = type(g)
    if ty is Film: f = FilmD(g.k, g.t0, g.hiz, box=KU, br=g.br, son=g.enson); f.cx = FILM[j]; g = f
    elif ty is Kareler: f = KarelerD(g.k, g.hiz, g.a, g.z, g.n); f.cx = KAR[j]; g = f
    elif ty is Oel: g = OelD(g)
    elif ty is Foto: breit(g, KAM[j])
    elif ty is Stapel: breit(g.bg, KAM[j]); g.x, g.y, g.w = 540, 640, 520
    elif ty is Belge: belge(g)
    elif ty is Miger: g.L = [(n, *q) for (n, *_), q in zip(g.L, MIG[j])]; g.z = tuple(1 + (z - 1) * .45 for z in g.z)
    S[j] = (s[0], g, *s[2:])
import kurgu
from kurgu import ic, ST, EN, ICE, BEY, YZ
_o0 = [j for j, s in enumerate(S) if type(s[1]) is OelD][0]
for j, s in enumerate(S):
    if type(s[1]) is OelD and s[1].art != 'ende': s[1].v = ST[j] - ST[_o0]
def brt(s, sz, wt, tr): return yazi(s, sz, wt, tr, BEY)[0].shape[1]
def pas(s, sz, wt, tr, mx=900): return min(sz, int(sz * mx / max(1, brt(s, sz, wt, tr))))
def teile(s, sz, wt, tr, mx=900, enaz=.74):
    """satırlara böl: sığmıyorsa en dengeli yerden iki satır"""
    if pas(s, sz, wt, tr, mx) >= sz * enaz or ' ' not in s: return [s], pas(s, sz, wt, tr, mx)
    w = s.split(' '); b = min(range(1, len(w)), key=lambda i: max(len(' '.join(w[:i])), len(' '.join(w[i:])))); l = [' '.join(w[:b]), ' '.join(w[b:])]; return l, min(pas(x, sz, wt, tr, mx) for x in l)
def band(im, y0, y1, k):
    """yazının arkasında yumuşak gölge"""
    if k <= 0: return
    a, b = max(0, y0 - 170), min(H, y1 + 170); y = np.arange(a, b, dtype='f4'); m = np.clip(np.minimum((y - a) / 170, (b - y) / 170), 0, 1); m = m * m * (3 - 2 * m); im[a:b] = (im[a:b] * (1 - k * m[:, None, None])).astype('u1')
def yazilar(im, T0):
    A = [o for o in YZ if o['a'] - .3 <= T0 < o['b']]
    if not A: return im
    so = lambda o: ss((o['b'] - T0) / .32); X = 80
    LL = [o for o in A if o['k'] == 'L']
    if LL: band(im, 850, 1240, .55 * max(ss((T0 - o['a'] + .25) / .5) * so(o) for o in LL))
    for o in A:
        t = T0 - o['a']; y = o['y']; k = o['k']; j = o['j']; q = so(o); g = ss((t + .25) / .5) * q; tm = im
        if k in ('W', 'W3', 'N'):
            ls, sz = teile(y[2] if k == 'N' else y[1], 122, 700, .05, 860 if k != 'N' else 770); zh = int(sz * 1.10); y1 = YER.get(j, 1235) if k != 'W3' else 1235; y0 = y1 - zh * len(ls) - int(sz * .2); band(im, y0, y1, .42 * g)
            if t <= 0: continue
            if q < 1: tm = im.copy()
            p = t / .55
            if k == 'N': bas(tm, f'{y[1]}', X, y0 - 14, int(sz * 1.25), 700, .02, ICE, 1, p); dx = 100
            else: dik(tm, X, y0 + sz * .34, 7, zh * len(ls) - sz * .08, ICE, cl(p * 3)) if p > .3 else dik(tm, X, y0 + sz * .34, 7, (zh * len(ls) - sz * .08) * eo(p * 3), ICE, 1); dx = 32
            for i, l in enumerate(ls): bas(tm, l, X + dx, y0 + i * zh + (1 - eo(p)) * 18, sz, 700, .05, BEY, 1, p - .15 * i - (.2 if k == 'N' else 0))
        elif t <= 0: continue
        elif k == 'L':
            if q < 1: tm = im.copy()
            p = t / .55; son_ = max(r['r'] for r in LL if r['a'] < T0) == o['r']; Y = 815 + o['r'] * 84; dik(tm, X, Y + 18, 7, 60 * eo(p), ICE, cl(p * 3)); bas(tm, y[1], X + 30, Y, 74, 700, .05, BEY, 1 if son_ else .66, p)
        elif k == 'C':
            band(im, 290, 320, .34 * g)
            if q < 1: tm = im.copy()
            ls, sz = teile(y[1], 42, 600, .08, 880)
            for i, l in enumerate(ls): bas(tm, l, X, 262 + i * 54, sz, 600, .08, (226, 232, 242), .95, t / .6 - .15 * i)
        if q < 1: im[:] = cv2.addWeighted(tm, q, im, 1 - q, 0)
    return im
def ust(im, j, t):
    s = S[j]; D = EN[j] - ST[j]; g = s[1]
    for y in s[2]:
        k = y[0]
        if k == 'T':
            _, tx, u, v, _, _, ph = y; dx, dy = TX[j]; t0 = ic(j, ph, .45); p = (t - t0) / .5
            if p <= 0: continue
            px, py = g.yer(u, v, t / D); e = eo(p); ex, ey = px + dx * e, py + dy * e; ls, sz = teile(tx, 66, 700, .06, 800); wm = max(brt(l, sz, 700, .06) for l in ls); lx = cl(ex - wm / 2, 80, W - 80 - wm); band(im, int(ey) - 20 - 74 * len(ls), int(ey) - 20, .35 * ss(p)); cv2.circle(im, (int(px), int(py)), 9, ICE[::-1], -1, 16); cv2.circle(im, (int(px), int(py)), int(9 + 18 * e), ICE[::-1], 2, 16)
            r = 27 / max(1., math.hypot(dx, dy)); cv2.line(im, (int(px + dx * r * e), int(py + dy * r * e)), (int(ex), int(ey)), BEY[::-1], 2, 16)
            for i, l in enumerate(ls): bas(im, l, lx, ey - 30 - 74 * (len(ls) - i), sz, 700, .06, BEY, 1, p - .4 - .15 * i)
        elif k == 'Y':
            for tx, yy_, m in ((y[1], MY[j][0], .25), (y[2], MY[j][1], max(.5, g.gir[1] + .15))): bas(im, tx, W / 2, yy_, 58, 700, .12, BEY, 1, (t - m) / .5, 'c')
kurgu.ust = ust; kurgu.yazilar = yazilar
if __name__ == '__main__': kurgu.haupt()
