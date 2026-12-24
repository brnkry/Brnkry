"""9:16 sürüm (Facebook): python3 dik.py bild KLASÖR N@.8 .. | teil 0 1 AUS.mp4 KARE0 KARE1. Aynı sahne listesi ve zamanlar, her çekime dikey kadraj.
Film: tam boy dikey kesit, (cx0, cx1) = kadraj ortası (karenin eni 0..1). Fotoğraf: kamera genişletilir, konu üst %42'de. İkili sahneler alt alta. Yazılar 270..1490 arasında."""
import os; os.environ['DIK'] = '1'
from motor import *
import motor, sahneler
from sahneler import S, R as SCH
FILM = {10: (.52, .46), 11: (.55, .70), 14: (.64, .68), 15: (.53, .53), 16: (.49, .48), 17: (.55, .43), 18: (.50, .50), 19: (.48, .47), 20: (.40, .52), 21: (.42, .38), 26: (.42, .42), 30: (.66, .70), 32: (.60, .64), 38: (.455, .455), 39: (.52, .56), 42: (.455, .455), 43: (.64, .68), 44: (.53, .58), 45: (.45, .36), 46: (.47, .47), 48: (.50, .54), 58: (.52, .52), 60: (.54, .58), 66: (.62, .66), 73: (.64, .68), 74: (.63, .56), 75: (.40, .50), 76: (.47, .47), 77: (.54, .57), 78: (.62, .53), 79: (.56, .56), 80: (.57, .62), 81: (.50, .50), 82: (.42, .46), 83: (.50, .51), 84: (.42, .29), 85: (.55, .58), 86: (.38, .46), 100: (.51, .51)}
HOCH = {'A': (.025, .975), 'C': (.02, .98), 'D': (.02, .98), 'E': (.06, .975), 'N': (.045, .955), 'F': (.03, .96)}   # filmin kullanılabilir yüksekliği (E: üstte kanal adı)
class FilmD(Film):
    def kare(s, t, D):
        im = s.ham(s.t0 + t * s.hiz); h0, w0 = im.shape[:2]; p = cl(t / D); z = lerp(*s.z, p); ya, yb = [v * h0 for v in s.hoch]; h2 = (yb - ya) / z; w2 = h2 * W / H; cy = (ya + yb) / 2; cx = lerp(*s.cx, ss(p)) * w0; k = H / h2
        g = cv2.warpAffine(cv2.cvtColor(im, 6), np.float32([[k, 0, W / 2 - cx * k], [0, k, H / 2 - cy * k]]), (W, H), flags=cv2.INTER_CUBIC, borderMode=1)
        if s.lv is None: s.lv = np.percentile(g[::6, ::6], (1, 99.3))
        a, b = s.lv; b = max(b, a + 70); g = cv2.convertScaleAbs(g, alpha=222 * s.br / (b - a), beta=-a * 222 * s.br / (b - a) + 6); g = cv2.addWeighted(g, 1.35, cv2.GaussianBlur(g, (0, 0), 2.2), -.35, 0); return cv2.LUT(cv2.cvtColor(g, 8), GL)
class Stapel(Ikili):
    """alt alta portreler, ince ayraçlar"""
    def kare(s, t, D):
        o = np.zeros((H, W, 3), 'u1'); n = len(s.L); hh = H / n
        for j, f in enumerate(s.L):
            a = ss((t - s.gir[j]) / .5)   # sırası gelmeyen yarı siyah kalmaz: koyu ön görüntü
            g = f.kare(t, D); c = int((H - hh) / 2); y = int(j * hh); q = g[c:c + int(hh) + 1]; q = q[:H - y]; o[y:y + q.shape[0]] = (q * (.24 + .76 * a)).astype('u1')
        for j in range(1, n): cv2.line(o, (0, int(j * hh)), (W, int(j * hh)), (30, 24, 18), 6)
        return o
class EinschlagD(Einschlag):
    """16:9 hesaplanır, çarpma noktası çevresinden dikey kesilir"""
    def kare(s, t, D):
        g = motor.__dict__; al = {k: g[k] for k in ('W', 'H', 'xx', 'yy')}; g['W'], g['H'] = 1920, 1080; g['yy'], g['xx'] = np.mgrid[0:1080, 0:1920].astype('f4')
        try: im = Einschlag.kare(s, t, D)
        finally: g.update(al)
        e = ss(cl(t / D)); k = H / 1080; c0 = [(PXY - c) / z + .5 for PXY, c, z in ((s.PX, lerp(s.k0[0], s.k1[0], e), lerp(s.k0[2], s.k1[2], e)),)][0]; cx = cl(c0 * 1920, W / 2 / k, 1920 - W / 2 / k)
        return cv2.warpAffine(im, np.float32([[k, 0, W / 2 - cx * k], [0, k, 0]]), (W, H), flags=2, borderMode=1)
class LichtD(Licht):
    """KP: [(u, v, yükseklik oranı) kaynak kesit, (x, y) hedef merkez, piksel yüksekliği]; tek baş ya da 2+1 düzen"""
    def kopfe(s, p): return [((lerp(a[0], b[0], ss(p)), lerp(a[1], b[1], ss(p)), a[2]), z, lerp(h0, h1, ss(p)), wq) for a, b, z, h0, h1, wq in s.KP]
    def yer(s, u, v, p):
        for (cu, cv_, cz), (x, y), hp, wq in s.kopfe(p):
            if abs(u - cu) < wq / 2 + .02: k = hp / (cz * 1080); return x + (u - cu) * 1920 * k, y + (v - cv_) * 1080 * k
        return -999, -999
    def kare(s, t, D):
        p = cl(t / D); e = ss(p) * .5 + p * .5; f = lerp(s.q0, s.q1, e); i = int(f); q = f - i; im = s.R(i) * (1 - q) + (s.R(i + 1) * q if q else 0); b = s.bg.kare(t, D); z = lerp(1.04, 1.12, p)
        b = cv2.warpAffine(b, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H * .42 * (1 - z)]]), (W, H), flags=1, borderMode=2); b = cv2.resize(cv2.GaussianBlur(cv2.resize(b, (W // 4, H // 4), interpolation=3), (0, 0), 1.2), (W, H)).astype('f4') * np.array((.70, .64, .59), 'f4'); o = b
        sis = cv2.resize(cv2.GaussianBlur(cv2.resize(b, (135, 240)), (0, 0), 12), (W, H))
        for (cu, cv_, cz), (x, y), hp, wq in s.kopfe(p):
            a0, a1 = int(max(0, (cu - wq / 2) * 1920)), int(min(1920, (cu + wq / 2) * 1920)); q = im[:, a0:a1]; fe = np.clip(np.minimum(np.arange(q.shape[1]), np.arange(q.shape[1])[::-1]) / 14., 0, 1)[None, :, None]; q = q * np.concatenate([np.ones((1, q.shape[1], 3)), fe], 2).astype('f4')
            k = hp / (cz * 1080); g = cv2.warpAffine(q, np.float32([[k, 0, x - (cu * 1920 - a0) * k], [0, k, y - cv_ * 1080 * k]]), (W, H), flags=2 if k > 1 else 1, borderMode=cv2.BORDER_CONSTANT); al = np.clip(g[..., 3:] / 255, 0, 1); yb = y + (1 - cv_) * 1080 * k; al = al * np.clip((yb - yy) / 90, 0, 1)[..., None]
            kz = 1 - .45 * cv2.resize(cv2.GaussianBlur(cv2.resize(al[..., 0], (135, 240)), (0, 0), 7), (W, H))[..., None]; fg = np.clip(g[..., :3], 0, 255) * s.br; fg = np.where(fg > 165, 165 + 60 * (1 - np.exp(-(fg - 165) / 60)), fg); o = o * kz * (1 - al) + fg * al + sis * .08 * al
        X = int(t * 46 / 4) % 480; d = cv2.resize(np.roll(DUM, -X, 1)[:, :240], (W, H)); o = o + (d * np.clip((yy / H - .30) * 1.5, 0, 1))[..., None] * np.array((40, 35, 30), 'f4'); return np.clip(o, 0, 255).astype('u1')
# --- kadraj
PAD = 620   # 16:9 stüdyo render'ları ve beyaz sayfa: zemini yukarı ve aşağı sürer
def hoch(n):
    a, e = n.rsplit('.', 1); z = f'{KG}/img/{a}_h.{e}'
    if not os.path.exists(z) or not os.path.exists(f'{KG}/img/{a}_h_d.png'):
        for q, o in ((f'{KG}/img/{a}_d.png', f'{KG}/img/{a}_h_d.png'), (f'{KG}/img/{n}', z)):
            im = cv2.imread(q, -1); p = int(round(PAD * im.shape[1] / 1920)); g = cv2.copyMakeBorder(im, p, p, 0, 0, cv2.BORDER_REPLICATE); m = cv2.blur(g[p:-p], (41, 5)); w = np.clip(np.arange(p) / 40., 0, 1); w = w.reshape((-1, 1) + (1,) * (im.ndim - 2))
            T = cv2.blur(np.repeat(im[:12].mean(0, keepdims=True), p, 0).astype('f4'), (61, 1)); B = cv2.blur(np.repeat(im[-12:].mean(0, keepdims=True), p, 0).astype('f4'), (9 if n.endswith('png') else 1601, 1)); g[:p] = T.reshape(g[:p].shape); g[-p:] = B.reshape(g[-p:].shape); cv2.imwrite(o + f'.tmp{os.getpid()}.' + o.rsplit('.', 1)[1], g); os.replace(o + f'.tmp{os.getpid()}.' + o.rsplit('.', 1)[1], o)
    return f'{a}_h.{e}'
_yer = Foto.yer
Foto.vo = None
Foto.yer = lambda s, u, v, p: _yer(s, u, v if s.vo is None else (v * s.vo[0] + s.vo[1]) / s.vo[2], p)
def breit(f, B, pad):
    """B = ((u, v, görünen en oranı), ..): kamerayı ene göre kurar; konu merkezi yüksekliğin %42'sinde"""
    im = cv2.imread(f'{KG}/img/{f.n}', -1); h0, w = im.shape[:2]; a = 0
    if pad: f.n = hoch(f.n); a = int(round(PAD * w / 1920)); f.vo = (h0, a, h0 + 2 * a)
    h = h0 + 2 * a
    def ein(k): u, v, b = k; z = b * w * H / (W * h); vv = (v * h0 + a) / h + .08 * z; return u, (cl(vv, z / 2 + .004, 1 - z / 2 - .004) if z < .992 else .5), z
    f.k0, f.k1 = map(ein, B); f.par = tuple(p * .4 for p in f.par); f.dz *= .6; return f
def foto(f, k0=None, k1=None, fk=None, B=None, pad=False, band=1):
    if B: return breit(f, B, pad)
    im = cv2.imread(f'{KG}/img/{f.n}', -1); h, w = im.shape[:2]
    def ein(k):
        u, v, z = k; fz = fk or ((2.0 if z >= .28 else 1.6) if f.n == SCH else 1.7); z = min(z * fz, .985 * band, .985 * w * H / (W * h)); v = v + (.07 * z if band == 1 else 0); hw = z * h * W / H / w / 2; return (cl(u, hw + .004, 1 - hw - .004) if hw < .496 else .5, cl(v, z / 2 / band + .004, 1 - z / 2 / band - .004), z)
    f.k0, f.k1 = k0 or ein(f.k0), k1 or ein(f.k1); f.vo = None; f.par = tuple(p * .55 for p in f.par); return f
def belge(b):
    im = cv2.imread(f'{KG}/img/{b.n}'); h, w = im.shape[:2]
    def ein(k, cap):
        u, v, z = k; br = min(z * h * 16 / 9 / w, cap); z = br * w * H / (W * h); return (lerp(u, .5, .75) if br > .8 else u, cl(v, z / 2 - .05, max(z / 2 - .05, 1.05 - z / 2)), z)
    b.k0, b.k1 = ein(b.k0, 1.0), ein(b.k1, .92); return b
def miger(m, y1=830):
    if len(m.L) == 1: n, x, y, w = m.L[0]; m.L = [(n, W / 2, y1, min(960, w * 1.02))]
    else: m.L = [(n, W / 2, (520, 1180)[i], 690) for i, (n, x, y, w) in enumerate(m.L)]
    m.z = tuple(1 + (z - 1) * .45 for z in m.z); return m
motor.STU[:] = 0; _b = np.exp(-((xx - W * .5) / 700) ** 2 - ((yy - H * .43) / 900) ** 2); motor.STU += np.dstack([_b * 50 + 12, _b * 38 + 9, _b * 29 + 7]).astype('f4')
motor.VGu[:] = (np.dstack([1 - .40 * np.clip((((xx - W / 2) / (W * .70)) ** 2 + ((yy - H / 2) / (H * .66)) ** 2) - .22, 0, 1)] * 3) * 255).astype('u1')
K1, K2, K3 = .17, .5, .82   # ışık deneyindeki üç başın yeri
from dik_kamera import KAM, LICHT, NEU
for j, s in enumerate(S):
    g = s[1]; q = KAM.get(j, {}); ty = type(g)
    if j in NEU: g = NEU[j]()
    elif j == 112: f = lambda u: Foto('rueckkehr.png', (u, .47, 1.62), (u, .47, 1.48), par=(30, 0), dz=.05, sat=.85); g = Stapel([f(.23), f(.755)], (-1, .4))
    elif ty is Film: g = FilmD(g.k, g.t0, g.hiz, z=g.z, br=g.br); g.cx, g.hoch = FILM[j], q.get('hoch', HOCH[g.k[0]])
    elif ty is Foto: foto(g, q.get('k0'), q.get('k1'), q.get('f'), q.get('B'), q.get('pad', False))
    elif ty is Belge: belge(g); g.k0, g.k1 = q.get('k0', g.k0), q.get('k1', g.k1); g.k0, g.k1 = [(k[0] + q.get('du', 0), *k[1:]) for k in (g.k0, g.k1)]
    elif ty is Miger: miger(g, 930 if any(y[0] == 'K' for y in s[2]) else 830)
    elif ty is Ikili: [foto(f, fk=q.get('f', 2.), band=2) for f in g.L]; g = Stapel(g.L, g.gir)
    elif ty is Einschlag: g = EinschlagD()
    elif ty is Licht: b = g.bg; f = FilmD(b.k, b.t0, b.hiz, z=b.z, br=b.br); f.cx, f.hoch = (.5, .5), HOCH[b.k[0]]; g = LichtD(g.q0, g.q1, bg=f); g.KP = LICHT[j]
    S[j] = (s[0], g, *s[2:])
import kurgu
from kurgu import ic, ST, EN, ICE, KZ, BEY
def brt(s, sz, wt, tr): return yazi(s, sz, wt, tr, BEY)[0].shape[1]
def pas(s, sz, wt, tr, mx=900): return min(sz, int(sz * mx / max(1, brt(s, sz, wt, tr))))
def teile(s, sz, wt, tr, mx=900, enaz=.74):
    """satırlara böl: sığmıyorsa en dengeli yerden iki satır"""
    if pas(s, sz, wt, tr, mx) >= sz * enaz or ' ' not in s: return [s], pas(s, sz, wt, tr, mx)
    w = s.split(' '); b = min(range(1, len(w)), key=lambda i: max(len(' '.join(w[:i])), len(' '.join(w[i:]))) + (9 if w[i] in '·' else 0)); l = [' '.join(w[:b]).rstrip(' ·'), ' '.join(w[b:])]; return l, min(pas(x, sz, wt, tr, mx) for x in l)
def ust(im, j, t):
    s = S[j]; D = EN[j] - ST[j]; g = s[1]; X = 80; hat = lambda k: any(y[0] in k for y in s[2])
    if hat('WBESL'): alt(im, 1050, (.80 if hat('SL') else .66) * (1 if hat('L') and any(y[0] == 'L' for y in S[j - 1][2]) else ss(t / .5)))
    elif hat('C'): alt(im, 760, KAM.get(j, {}).get('alt', .5) * ss(t / .5))
    if hat('K'): im[:620] = (im[:620] * (1 - .5 * ss(t / .5) * np.linspace(1, 0, 620)[:, None, None])).astype('u1')
    for y in s[2]:
        k = y[0]
        if k == 'K':
            p = (t - .3) / .8; q = ss((min(D, 5.5) - t) / .4) if D > 5.5 else 1.
            bas(im, f'KAPITEL {y[1]}', X, 270, 34, 600, .22, ICE, q, p); dik(im, X, 338, 90 * eo(p), 3, ICE, q * cl(p * 3)); bas(im, y[2], X, 334, pas(y[2], 78, 700, .08, 940), 700, .08, BEY, q, p - .25)
        elif k in 'WB':
            t0 = ic(j, y[2]) if k == 'W' else .25; p = (t - t0) / .55; tx = y[1] if k == 'W' else y[2]; ls, sz = teile(tx, 128, 700, .05, 880); zh = int(sz * 1.10); y0 = 1400 - zh * len(ls) - (56 if k == 'B' else 0)
            dik(im, X, y0 + sz * .34, 7, (zh * len(ls) + (56 if k == 'B' else 0)) * eo(p), ICE, cl(p * 3))
            if k == 'B': bas(im, f'BLICK {y[1]}', X + 32, y0 + 14, 44, 600, .22, BEY, 1, p)
            for i, l in enumerate(ls): bas(im, l, X + 32, y0 + i * zh + (56 if k == 'B' else 0) + (1 - eo(p)) * 18, sz, 700, .05, BEY, 1, p - .15 * i - (.2 if k == 'B' else 0))
        elif k == 'C':
            p = (t - .5) / .7; ls, sz = teile(y[1], 36, 600, .10, 920, .74)
            for i, l in enumerate(ls): bas(im, l, X, KAM.get(j, {}).get('cy', 1440) + i * 46, sz, 600, .10, KAM.get(j, {}).get('farbe', (226, 232, 242)), .92, p - .15 * i)
        elif k == 'T':
            _, tx, u, v, dx, dy, ph = y; dx, dy = KAM.get(j, {}).get('T', {}).get((tx, u), (dx * .6, dy)); t0 = ic(j, ph, .45 + .25 * u); p = (t - t0) / .5
            if p <= 0: continue
            px, py = g.yer(u, v, t / D); e = eo(p); ex, ey = px + dx * e, py + dy * e; cv2.circle(im, (int(px), int(py)), 8, ICE[::-1], -1, 16); cv2.circle(im, (int(px), int(py)), int(8 + 17 * e), ICE[::-1], 2, 16)
            r = 26 / max(1., math.hypot(dx, dy)); cv2.line(im, (int(px + dx * r * e), int(py + dy * r * e)), (int(ex), int(ey)), BEY[::-1], 2, 16); sz = 46; w = brt(tx, sz, 700, .08); lx = ex - w / 2; lx = cl(lx, 50, W - 50 - w); bas(im, tx, lx, ey - (78 if dy < 0 else 6), sz, 700, .08, BEY, 1, p - .4)
        elif k == 'X':
            p = (t - .7) / .4; bas(im, y[2], 540, 978, 54, 700, .16, BEY, 1, p, 'c')
            if p > 0: bas(im, y[1], 540, 838, 74, 700, .14, KZ, 1, p, 'c')
        elif k == 'Y':
            a, b = (790, 1440) if type(g) is Miger else (845, 978); bas(im, y[1], 540, a, 62, 700, .12, BEY, 1, (t - .4) / .5, 'c'); bas(im, y[2], 540, b, 62, 700, .12, BEY, 1, (t - max(.9, D * .35)) / .5, 'c')
        elif k == 'D':
            t0 = ic(j, y[1], 1.); p = (t - t0) / .5
            for i, (n, c) in enumerate((('BRITISCH', ICE), ('DEUTSCH', BEY))):
                x = 270 + 540 * i; Y = int(H * g.LIN[i])
                if p > -.6: e = eo(p + .6); cv2.line(im, (int(x - 240 * e), Y), (int(x + 240 * e), Y), c[::-1], 4, 16)
                bas(im, n, x, 290, 50, 700, .16, BEY, 1, (t - .4) / .5, 'c')
            alt(im, 900, .6 * ss(p)); bas(im, 'ÜBER 5 CM TIEFER', 540, 1290, pas('ÜBER 5 CM TIEFER', 110, 700, .05, 920), 700, .05, BEY, 1, p, 'c')
        elif k == 'S':
            t0 = ic(j, y[4]); p = (t - t0) / .9; e1 = 1 - eo(p); bas(im, y[1], 540, 1010 + e1 * 10, 32, 600, .22, (205, 222, 244), ss(p * 1.4), 9, 'c'); z = pas(y[2], 150, 700, .05, 960); bas(im, y[2], 540, 1050 + e1 * 22, z, 700, .05, BEY, ss(p * 1.2), 9, 'c'); e = eo(p - .25); dik(im, 540 - 210 * e, 1070 + z * 1.35, 420 * e, 2, ICE, .9 * cl(p * 2)); ls, sz = teile(y[3], 44, 600, .14, 900, .95)
            for i, l in enumerate(ls): bas(im, l, 540, 1084 + z * 1.35 + i * 58, sz, 600, .14, (222, 230, 242), ss((p - .4) * 1.4), 9, 'c')
        elif k == 'L':
            p = (t - max(.4, D * .42)) / .5
            for n in range(1, y[1] + 1):
                u, v = [(q[2], q[3]) for q2 in S[-20:] for q in q2[2] if q[0] == 'L' and q[1] == n][0]; pp = 9 if n < y[1] else p; Y = 1110 + (n - 1) * 132; dik(im, X, Y + 14, 6, 98 * eo(pp), ICE, cl(pp * 3)); bas(im, f'{n}  {u}', X + 30, Y - 4, 36, 600, .18, ICE, 1, pp); bas(im, v, X + 30, Y + 34, 62, 700, .05, BEY, 1, pp - .15)
        elif k == 'E':
            for i, (l, sz, ph) in enumerate((('ANGEHÖRIGER', 104, 'ein Angehöriger'), ('DER WEHRMACHT', 104, 'ein Angehöriger'), ('MIT STAHLHELM', 58, 'mit Stahlhelm'))): bas(im, l, 540, 1090 + i * 118, sz, 700 if i < 2 else 600, .08 if i < 2 else .22, BEY, 1, (t - ic(j, ph)) / .8 - .15 * (i == 1), 'c')
kurgu.ust = ust
if __name__ == '__main__': kurgu.haupt()
