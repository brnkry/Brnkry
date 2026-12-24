"""Stahlhelm kurgu motoru: film, derinlikli foto, miğfer kesmesi, belge, ışık dizisi + yazılar. 1920x1080, 25 fps."""
import cv2, numpy as np, os, math
from PIL import Image, ImageDraw, ImageFont
W, H, FPS = 1920, 1080, 25
KG = os.environ.get('KG', '/tmp/claude-0/s/732440802147/scratchpad/ana/kg'); FT = '/tmp/claude-0/s/732440802147/scratchpad/v3d/fonts/saira-condensed-latin-%d-normal.woff'
cl = lambda x, a=0., b=1.: a if x < a else b if x > b else x
ss = lambda x: (lambda t: t * t * (3 - 2 * t))(cl(x))
eo = lambda x: 1 - (1 - cl(x)) ** 3
lerp = lambda a, b, t: a + (b - a) * t
# --- renk
def lut(cont=1.08, tint=(1.05, 1.0, .955)):
    x = np.linspace(0, 1, 256); y = x + (cont - 1) * np.sin((x - .5) * 2 * np.pi) * -.09; y = np.clip(y, 0, 1) ** 1.06
    return np.dstack([np.clip(y * k * 238 + a, 0, 255) for k, a in zip(tint, (7, 4, 3))]).astype('u1').reshape(256, 1, 3)
GL = lut()
def soguk(im, sat=.62):
    g = cv2.cvtColor(cv2.cvtColor(im, 6), 8); im = cv2.addWeighted(im, sat, g, 1 - sat, 0); return cv2.LUT(im, GL)
yy, xx = np.mgrid[0:H, 0:W].astype('f4'); VG = 1 - .62 * np.clip((((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .72)) ** 2) - .18, 0, 1); VG = np.dstack([VG] * 3)
VGu = (VG * 255).astype('u1'); rng = np.random.default_rng(5)
GR = [cv2.resize(rng.normal(0, 7.5, (H // 2 + 40, W // 2 + 40)).astype('f4'), (W + 80, H + 80)) for _ in range(3)]; GR = [np.dstack([np.clip(g + 128, 0, 255).astype('u1')] * 3) for g in GR]
def bitir(im, i):
    im = cv2.multiply(im, VGu, scale=1 / 255); g = GR[i % 3]; a, b = (i * 37) % 80, (i * 53) % 80; return cv2.addWeighted(im, 1, g[b:b + H, a:a + W], 1, -128)
# --- yazı
_T = {}
def yazi(s, sz, wt=700, tr=.10, col=(238, 243, 250)):
    k = (s, sz, wt, tr, col)
    if k in _T: return _T[k]
    f = ImageFont.truetype(FT % wt, sz * 2); x = 20; xs = []
    for c in s: xs.append(x); x += f.getlength(c) + sz * 2 * tr
    im = Image.new('L', (int(x + 30), int(sz * 2.9))); d = ImageDraw.Draw(im)
    for c, a in zip(s, xs): d.text((a, sz * .35), c, 255, f)
    a = cv2.resize(np.array(im), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA).astype('f4') / 255
    g = cv2.GaussianBlur(a, (0, 0), max(2, sz * .16)); _T[k] = (a, np.clip(g * .85, 0, 1), np.array(col[::-1], 'f4')); return _T[k]
def bas(im, s, x, y, sz, wt=700, tr=.10, col=(238, 243, 250), a=1., p=1., al='l'):
    """y = üst kenar. p: soldan açılma."""
    if a <= 0 or p <= 0: return 0
    m, g, c = yazi(s, sz, wt, tr, col); h, w = m.shape; x = int(x - (w / 2 if al == 'c' else w if al == 'r' else 10)); y = int(y)
    x0, y0, x1, y1 = max(0, x), max(0, y), min(im.shape[1], x + w), min(im.shape[0], y + h)
    if x1 <= x0 or y1 <= y0: return w
    m, g = m[y0 - y:y1 - y, x0 - x:x1 - x], g[y0 - y:y1 - y, x0 - x:x1 - x]
    if p < 1: r = np.clip((eo(p) * (w + 40) - np.arange(x0 - x, x1 - x)) / 40, 0, 1)[None]; m, g = m * r, g * r
    R = im[y0:y1, x0:x1].astype('f4'); R *= 1 - (g * a)[..., None]; R += (c - R) * (m * a)[..., None]; im[y0:y1, x0:x1] = np.clip(R, 0, 255); return w
def dik(im, x, y, w, h, col, a=1.):
    x, y, w, h = map(int, (x, y, w, h))
    if w > 0 and h > 0 and a > 0: R = im[max(0, y):y + h, max(0, x):x + w]; R[:] = np.clip(R * (1 - a) + np.array(col[::-1]) * a, 0, 255)
_F = {}
def alt(im, h, k):
    if k <= 0: return
    if h not in _F: _F[h] = np.linspace(0, 1, h, dtype='f4')[:, None, None] ** 1.3
    im[H - h:] = (im[H - h:] * (1 - _F[h] * k)).astype('u1')
# --- foto (derinlik)
_I = {}
def yukle(n, mx=2600):
    if n not in _I:
        im = cv2.imread(f'{KG}/img/{n}', -1); d = cv2.imread(f'{KG}/img/{n.rsplit(".", 1)[0]}_d.png', 0); k = min(1, mx / max(im.shape[:2]))
        if k < 1: im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
        d = cv2.resize(d, (480, max(2, int(480 * im.shape[0] / im.shape[1])))).astype('f4') / 255; d = cv2.GaussianBlur(cv2.dilate(d, np.ones((5, 5))), (0, 0), 2.2); _I[n] = (im, d)
    return _I[n]
class Foto:
    """k0,k1 = (u, v, yükseklik oranı); par = kamera kayması (piksel); f = netlik derinliği (None = hepsi net)"""
    def __init__(s, n, k0, k1, par=(46, 10), dz=.05, f=None, sat=.62, isik=None, renk=True, br=1.):
        s.__dict__.update(n=n, k0=k0, k1=k1, par=par, dz=dz, f=f, sat=sat, isik=isik, br=br); s.g = None
    def cam(s, p): e = ss(p); return [lerp(a, b, e) for a, b in zip(s.k0, s.k1)]
    def yer(s, u, v, p): im, _ = yukle(s.n); h, w = im.shape[:2]; c = s.cam(p); sc = c[2] * h / H; return ((u - c[0]) * w / sc + W / 2, (v - c[1]) * h / sc + H / 2)
    def kare(s, t, D):
        p = cl(t / D); im, d = yukle(s.n)
        if s.g is None:
            s.g = soguk(im[..., :3], s.sat); s.b = cv2.GaussianBlur(cv2.resize(s.g, (240, 135)), (0, 0), 9)
            zz = min(s.k0[2], s.k1[2]); px = H / (zz * d.shape[0])   # ekran pikseli / derinlik pikseli
            s.PF = min(1., 62 / (abs(s.par[0]) + W * .5 * s.dz)); atl = s.PF * (math.hypot(*s.par) + W * .5 * s.dz); s.dd = cv2.GaussianBlur(d, (0, 0), max(1., .62 * atl / px))   # kenar katlanmasın
        d = s.dd
        h, w = s.g.shape[:2]; c = s.cam(p); sc = c[2] * h / H; q = (p - .5); gx, gy = np.meshgrid(np.linspace(0, W, 241), np.linspace(0, H, 136)); gx, gy = gx.astype('f4') - W / 2, gy.astype('f4') - H / 2
        X, Y = c[0] * w + gx * sc, c[1] * h + gy * sc; dx, dy = s.par[0] * q * s.PF, s.par[1] * q * s.PF; dzz = s.dz * s.PF; Z = np.full_like(X, .5); dh, dw = d.shape
        for _ in range(4): Xs, Ys = X - (dx + gx * dzz * q) * sc * (Z - .5) * 2, Y - (dy + gy * dzz * q) * sc * (Z - .5) * 2; Z = cv2.remap(d, (Xs * dw / w).astype('f4'), (Ys * dh / h).astype('f4'), 1, borderMode=cv2.BORDER_REPLICATE)
        up = lambda m: cv2.resize(m.astype('f4'), (W + 16, H + 16))[8:-8, 8:-8]; mx, my = up(Xs), up(Ys); o = cv2.remap(s.g, mx, my, cv2.INTER_LINEAR if sc > 1 else cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        if s.f is not None:
            fo = s.f(p) if callable(s.f) else s.f; a = cv2.resize(np.clip((np.abs(Z - fo) - .10) * 3.2, 0, 1).astype('f4'), (W, H))[..., None]; bl = cv2.resize(cv2.GaussianBlur(cv2.resize(o, (W // 4, H // 4), interpolation=3), (0, 0), 3.2), (W, H)); o = (o * (1 - a) + bl * a).astype('u1')
        if Xs.min() < 0 or Ys.min() < 0 or Xs.max() > w or Ys.max() > h:
            fe = 46 * sc; a = np.clip(np.minimum(np.minimum(mx, w - mx), np.minimum(my, h - my)) / fe, 0, 1)[..., None]; z = 1.15 + .1 * p; b = cv2.resize(s.b, (int(W * z), int(H * z)), interpolation=cv2.INTER_CUBIC); y0, x0 = (b.shape[0] - H) // 2, (b.shape[1] - W) // 2; o = (o * a + b[y0:y0 + H, x0:x0 + W] * .30 * (1 - a)).astype('u1')
        if s.isik:   # gezen ışık
            lx = lerp(s.isik[0], s.isik[1], p) * W; g = .52 + .62 * np.exp(-((xx - lx) / 620) ** 2 - ((yy - H * .42) / 760) ** 2); o = np.clip(o * g[..., None], 0, 255).astype('u1')
        return o if s.br == 1 else cv2.convertScaleAbs(o, alpha=s.br)
# --- müze miğferi: karanlık stüdyo, dönen ışık, hafif dönüş
bgx = np.exp(-((xx - W * .5) / 900) ** 2 - ((yy - H * .46) / 520) ** 2); STU = np.dstack([bgx * 44 + 7, bgx * 33 + 5, bgx * 25 + 4]).astype('f4')
class Miger:
    """L = [(ad, x, y, genişlik)] ekran pikseli; al = her parçanın giriş anı"""
    def __init__(s, L, z=(1., 1.07), don=(-34, 34), sat=.55, gir=None, isik=(-1.2, 1.2), ton=None, br=1.15): s.__dict__.update(L=L, z=z, don=don, sat=sat, gir=gir, isik=isik, ton=ton or {}, br=br); s.R = None
    def yer(s, i, u, v, p): n, x, y, w = s.L[i]; im, _ = yukle(n, 1700); h0, w0 = im.shape[:2]; k = lerp(*s.z, ss(p)); hh = w * h0 / w0; return ((x + (u - .5) * w - W / 2) * k + W / 2, (y + (v - .5) * hh - H / 2) * k + H / 2)
    def kare(s, t, D):
        p = cl(t / D); o = STU.copy(); k = lerp(*s.z, ss(p))
        if s.R is None:
            s.R = []
            for n, x, y, w in s.L:
                im, d = yukle(n, 1700); g = im[..., :3].astype('f4')
                if n in s.ton: g = cv2.cvtColor(im[..., :3], 6)[..., None] * np.array(s.ton[n], 'f4')
                g = cv2.LUT(cv2.addWeighted(np.clip(g, 0, 255).astype('u1'), s.sat if n not in s.ton else 1, cv2.cvtColor(cv2.cvtColor(np.clip(g, 0, 255).astype('u1'), 6), 8), 1 - (s.sat if n not in s.ton else 1), 0), GL)
                D2 = cv2.resize(d, (im.shape[1], im.shape[0]), interpolation=3); D2 = cv2.GaussianBlur(D2, (0, 0), im.shape[1] / 26); sx = cv2.Sobel(D2, 5, 1, 0, ksize=5); sy = cv2.Sobel(D2, 5, 0, 1, ksize=5); q = np.percentile(np.abs(sx), 92) + 1e-6
                s.R.append((np.dstack([g, im[..., 3]]), D2, np.clip(sx / q, -1.6, 1.6), np.clip(sy / q, -1.6, 1.6)))
        li = lerp(*s.isik, ss(p)); dn = lerp(*s.don, p)
        for j, ((n, x, y, w), (g, dd, nx, ny)) in enumerate(zip(s.L, s.R)):
            a = 1. if not s.gir else ss((t - s.gir[j]) / .55)
            if a <= 0: continue
            h0, w0 = g.shape[:2]; sc = w0 / (w * k); ww, hh = int(w * k), int(w * k * h0 / w0); cx, cy = (x - W / 2) * k + W / 2 + (1 - a) * 70, (y - H / 2) * k + H / 2; x0, y0 = cx - ww / 2, cy - hh / 2
            X0, Y0, X1, Y1 = max(0, int(x0) - 40), max(0, int(y0) - 40), min(W, int(x0) + ww + 40), min(H, int(y0) + hh + 40)
            if X1 <= X0 or Y1 <= Y0: continue
            mx, my = (xx[Y0:Y1, X0:X1] - x0) * sc, (yy[Y0:Y1, X0:X1] - y0) * sc; z = cv2.remap(dd, mx, my, 1); mx = mx - .8 * dn * sc * (z - .45); c = cv2.remap(g, mx, my, cv2.INTER_LINEAR if sc > 1 else 2, borderMode=cv2.BORDER_CONSTANT, borderValue=0).astype('f4')
            A = cv2.remap(nx, mx, my, 1); B = cv2.remap(ny, mx, my, 1); lg = np.clip(.62 - .42 * A * li + .20 * B, .10, 1.7); sp = np.clip(-A * li * .8 + B * .5 - .75, 0, 1) ** 2 * 46
            al = c[..., 3:] / 255 * a; sh = cv2.GaussianBlur(al[..., 0], (0, 0), 26)[..., None]; R = o[Y0:Y1, X0:X1]; R *= 1 - .55 * sh; R += (np.clip(c[..., :3] * lg[..., None] * s.br + sp[..., None] * (1.1, 1., .9), 0, 255) - R) * al
        return np.clip(o, 0, 255).astype('u1')
# --- film
SRC = {'A': 'yt_TfVoyq6dRz4.mp4', 'C': 'ancre2.mp4', 'D': '111-m-60-r1_HD_2Mbps.mp4', 'E': 'youtube-WCj2iuaLruo.webm', 'F': '../teslim/Clip_02_M1916_Nahaufnahme.mp4', **{f'N{i}': f'nk{i}.mp4' for i in range(6)}}
BOX = {'A': (150, 90, 975, 548), 'C': (256, 130, 1430, 804), 'D': (256, 130, 1430, 804), 'E': (252, 235, 1416, 796), 'F': (22, 125, 596, 335), 'N': (20, 125, 600, 337)}
class Film:
    def __init__(s, k, t0, hiz=1., box=None, z=(1.0, 1.06), dy=0, br=1.): s.__dict__.update(k=k, t0=t0, hiz=hiz, box=box or BOX[k[0]], z=z, br=br, cap=None, i=-1, lv=None); s.box = (s.box[0], s.box[1] + dy, *s.box[2:])
    def ham(s, ts):
        if s.cap is None: s.cap = cv2.VideoCapture(KG + '/../film/' + SRC[s.k]); s.fps = s.cap.get(5)
        n = max(0, int(ts * s.fps + .02))
        if s.i < 0 or n < s.i or n > s.i + 90: s.cap.set(cv2.CAP_PROP_POS_MSEC, max(0, (n + .3) / s.fps * 1000)); s.i = n - 1
        while s.i < n:
            ok = s.cap.grab(); s.i += 1
            if not ok: return s.son
            if s.i == n: _, s.son = s.cap.retrieve()
        return s.son
    def kare(s, t, D):
        im = s.ham(s.t0 + t * s.hiz); x, y, w, h = s.box; z = lerp(*s.z, cl(t / D)); w2, h2 = w / z, h / z; M = np.float32([[W / w2, 0, -(x + (w - w2) / 2) * W / w2], [0, H / h2, -(y + (h - h2) / 2) * H / h2]]); g = cv2.warpAffine(cv2.cvtColor(im, 6), M, (W, H), flags=cv2.INTER_CUBIC, borderMode=1)
        if s.lv is None: s.lv = np.percentile(g[::6, ::6], (1, 99.3))
        a, b = s.lv; b = max(b, a + 70); g = cv2.convertScaleAbs(g, alpha=222 * s.br / (b - a), beta=-a * 222 * s.br / (b - a) + 6); g = cv2.addWeighted(g, 1.35, cv2.GaussianBlur(g, (0, 0), 2.2), -.35, 0); return cv2.LUT(cv2.cvtColor(g, 8), GL)
# --- belge: karanlık masada sayfa, mavi vurgular [(x0,y0,x1,y1,gecikme)]
class Belge:
    def __init__(s, n, k0, k1, aci=(-3, 2), egim=.22, vur=(), sat=.35): s.__dict__.update(n=n, k0=k0, k1=k1, aci=aci, egim=egim, vur=vur, sat=sat); s.g = None
    def kare(s, t, D):
        p = cl(t / D)
        if s.g is None: im, _ = yukle(s.n); s.g = cv2.convertScaleAbs(soguk(im[..., :3], s.sat), alpha=.92)
        g = s.g; h, w = g.shape[:2]; vs = [v for v in s.vur if t > v[4]]
        if vs:
            g = g.copy()
            for x0, y0, x1, y1, a in vs: q = eo((t - a) / .7); X0, X1, Y0, Y1 = int(x0 * w), int((x0 + (x1 - x0) * q) * w), int(y0 * h), int(y1 * h); R = g[Y0:Y1, X0:X1]; R[:] = cv2.multiply(R, np.full_like(R, (255, 205, 150)), scale=1 / 255)
        e = ss(p); u, v, z = [lerp(a, b, e) for a, b in zip(s.k0, s.k1)]; r = math.radians(lerp(*s.aci, e)); c, q = math.cos(r), math.sin(r); K = H / (z * h); P = []
        for X, Y in ((0, 0), (w, 0), (w, h), (0, h)): a, b = (X - u * w) * K, (Y - v * h) * K; a, b = a * c - b * q, a * q + b * c; d = 1 - s.egim * b / H; P.append((W / 2 + a / d, H / 2 + b * (1 - s.egim * .4) / d))
        M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (w, h), (0, h)]), np.float32(P)); o = np.clip(STU * .8, 0, 255).astype('u1'); m = cv2.warpPerspective(np.full((h, w), 255, 'u1'), M, (W, H)); sh = cv2.resize(cv2.GaussianBlur(cv2.resize(m, (W // 8, H // 8)), (0, 0), 5), (W, H)); o = (o * (1 - .8 * (sh / 255.)[..., None])).astype('u1')
        f = cv2.warpPerspective(g, M, (W, H), flags=cv2.INTER_LINEAR if K > .8 else cv2.INTER_AREA); m = m[..., None] > 127; o = np.where(m, f, o); l = np.exp(-((xx - W * lerp(.35, .6, p)) / 900) ** 2 - ((yy - H * .45) / 640) ** 2); return (o * (.42 + .62 * l)[..., None]).clip(0, 255).astype('u1')
# --- ışık deneyi dizisi (Blender kareleri)
class Dizi:
    def __init__(s, a, b, k0=(.5, .5, 1.), k1=(.5, .5, 1.)): s.__dict__.update(a=a, b=b, k0=k0, k1=k1)
    def yer(s, u, v, p): c = [lerp(a, b, ss(p)) for a, b in zip(s.k0, s.k1)]; return ((u - c[0]) / c[2] * W + W / 2, (v - c[1]) / c[2] * H + H / 2)
    def kare(s, t, D):
        p = cl(t / D); f = lerp(s.a, s.b, p); i = int(f); q = f - i; R = lambda j: cv2.imread(f'{KG}/../blend/bew/{min(95, j):03d}.png'); im = cv2.addWeighted(R(i), 1 - q, R(i + 1), q, 0); h, w = im.shape[:2]; c = [lerp(a, b, ss(p)) for a, b in zip(s.k0, s.k1)]; k = W / (c[2] * w); M = np.float32([[k, 0, W / 2 - c[0] * w * k], [0, k, H / 2 - c[1] * h * k]]); return cv2.convertScaleAbs(cv2.warpAffine(im, M, (W, H), flags=2, borderMode=1), alpha=1.12)
class Ikili:
    """yan yana iki/üç portre, ince ayraçlar"""
    def __init__(s, L, gir): s.L, s.gir = L, gir
    def kare(s, t, D):
        o = np.zeros((H, W, 3), 'u1'); n = len(s.L); w = W / n
        for j, f in enumerate(s.L):
            a = ss((t - s.gir[j]) / .5)
            if a <= 0: continue
            g = f.kare(t, D); c = int((W - w) / 2); x = int(j * w); q = g[:, c:c + int(w) + 1]; q = q[:, :W - x]; yo = int((1 - a) * 90) * (1 if j % 2 else -1); q = np.roll(q, yo, 0) if yo else q; o[:, x:x + q.shape[1]] = (q * a).astype('u1')
        for j in range(1, n): cv2.line(o, (int(j * w), 0), (int(j * w), H), (30, 24, 18), 6)
        return o
class Punkte:
    """100 figür: her nokta 1 yara"""
    def __init__(s, bg, t1, t2): s.bg, s.t1, s.t2 = bg, t1, t2
    def kare(s, t, D):
        o = cv2.GaussianBlur(cv2.convertScaleAbs(s.bg.kare(t, D), alpha=.30), (0, 0), 5)
        for i in range(100):
            c, r = i % 20, i // 20; x, y = 300 + c * 70, 330 + r * 84; a = ss((t - i * .008) / .4); q1 = ss((t - s.t1 - i * .012) / .3) if i < 51 else 0; q2 = ss((t - s.t2 - (i - 51) * .016) / .3) if 51 <= i < 85 else 0
            col = np.array((96, 88, 80.)); col = lerp(col, np.array((250, 214, 168.)), q1); col = lerp(col, np.array((150, 128, 236.)), q2); R = 17 + 4 * math.sin(math.pi * cl(q1 + q2)); lay = tuple(float(v * a) for v in col)
            cv2.ellipse(o, (x, y), (int(R * 1.15), int(R)), 0, 180, 360, lay, -1, 16); cv2.ellipse(o, (x, y), (int(R * 1.55), int(R * .34)), 0, 0, 360, lay, -1, 16)
        return o
