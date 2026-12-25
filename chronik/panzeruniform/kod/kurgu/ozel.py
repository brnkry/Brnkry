"""Bu filme özel görüntüler: yağ damlası, kare dizisi, üst üste kurukafa"""
import os, cv2, numpy as np, math
from motor import *
import motor as mo
V3 = KG + '/../../v3d/a/clip/'
class Kareler:
    """hazır kare dizisi (NARA / Siege filminden, 25 fps)"""
    def __init__(s, k, hiz=1., a=0, z=(1., 1.06), e=None): s.__dict__.update(k=k, hiz=hiz, a=a, z=z); s.lv = None; s.n = e or (len(os.listdir(V3 + k)) if os.path.isdir(V3 + k) else 1)
    def kare(s, t, D):
        f = min(s.n - 1.001, s.a + t * 25 * min(s.hiz, (s.n - 1 - s.a) / 25 / (D + .1))); i = int(f); q = f - i; R = lambda i: cv2.imread(f'{V3}{s.k}/{i:03d}.jpg', 0); g = R(i); g = cv2.addWeighted(g, 1 - q, R(min(s.n - 1, i + 1)), q, 0) if q > .02 else g; z = lerp(*s.z, cl(t / D)); g = cv2.warpAffine(g, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=2)
        if s.lv is None: s.lv = np.percentile(g[::6, ::6], (1, 99.3))
        a, b = s.lv; g = cv2.convertScaleAbs(g, alpha=215 / (b - a), beta=-a * 215 / (b - a) + 6); return cv2.LUT(cv2.cvtColor(g, 8), GL)
class Stapel:
    """karartılan fotoğrafın üstünde beliren metal kurukafa"""
    def __init__(s, bg, png, x, y, w, ph): s.__dict__.update(bg=bg, png=png, x=x, y=y, w=w, ph=ph, t0=1.); s.k = None
    def kare(s, t, D):
        o = s.bg.kare(t, D); a = ss((t - s.t0) / .8)
        if a <= 0: return o
        if s.k is None: k = cv2.imread(f'{KG}/img/{s.png}', -1).astype('f4'); q = s.w / k.shape[1]; k = cv2.resize(k, None, fx=q, fy=q, interpolation=3); l = k[..., :3].mean(2, keepdims=True); s.k = np.dstack([np.clip(l * np.float32((1.02, 1, .97)) * 1.15, 0, 255), k[..., 3:]])
        z = 1.12 - .12 * eo((t - s.t0) / 1.4) + .03 * cl((t - s.t0) / 4); h, w = s.k.shape[:2]; k = cv2.warpAffine(s.k, np.float32([[z, 0, s.x - w / 2 * z], [0, z, s.y - h / 2 * z]]), (W, H), flags=1); al = k[..., 3:] / 255 * a; sh = cv2.GaussianBlur(cv2.resize(al[..., 0] if al.ndim > 2 else al, (240, 135)), (0, 0), 9); sh = cv2.resize(sh, (W, H))[..., None]
        o = o * (1 - .42 * a) * (1 - .6 * sh); return np.clip(o * (1 - al) + k[..., :3] * al, 0, 255).astype('u1')
# --- yağ
CL, CR = (.285, .545), (.735, .545); _O = {}
def _hazir():
    im = cv2.imread(KG + '/img/r_oel.jpg'); im = cv2.resize(im, (1920, 1080), interpolation=3).astype('f4'); h, w = 1080, 1920; X, Y = np.meshgrid(np.arange(w, dtype='f4') / w, np.arange(h, dtype='f4') / h); cl_ = im.copy()
    for (u, v), (rx, ry) in ((CL, (.165, .27)), (CR, (.165, .27))):
        m = np.clip((1.12 - np.sqrt(((X - u) / rx) ** 2 + ((Y - v) / ry) ** 2)) / .25, 0, 1); z = (m > .02).astype('u1'); v0 = ((1 - (cv2.dilate(z, np.ones((25, 25))))) * ((X < .47 - .04 * Y) if u < .5 else (X > .60))).astype('f4'); G = lambda q: cv2.GaussianBlur(cv2.resize(q, (w // 8, h // 8), interpolation=3), (0, 0), 11); lo = G(im * v0[..., None]) / (G(v0)[..., None] + 1e-4); lo = cv2.resize(lo, (w, h), interpolation=2)
        hi = im - cv2.GaussianBlur(im, (0, 0), 14); T = np.zeros_like(im); wt = np.zeros((h, w, 1), 'f4'); r = np.random.default_rng(2); q = 150; win = np.outer(np.hanning(q), np.hanning(q)).astype('f4')[..., None] ** .5 + 1e-4   # temiz kumaştan rastgele parçalar
        quel = [(x, y) for x in range(0, w - q, 20) for y in range(40, h - q - 40, 20) if m[y:y + q, x:x + q].max() < .02 and ((x + q < .40 * w) if u < .5 else (x > .62 * w))]
        for y in range(0, h - q + 1, 50):
            for x in range(0, w - q + 1, 50):
                if z[y:y + q, x:x + q].any(): a, b = quel[r.integers(len(quel))]; T[y:y + q, x:x + q] += hi[b:b + q, a:a + q] * win; wt[y:y + q, x:x + q] += win ** 2
        T /= np.sqrt(np.maximum(wt, 1e-3)); cl_ = cl_ * (1 - m[..., None]) + (lo + T) * m[..., None]
    rng = np.random.default_rng(4); n = sum(cv2.resize(rng.normal(0, 1, (9 * 2 ** i, 16 * 2 ** i)).astype('f4'), (w, h), interpolation=2) / 1.8 ** i for i in range(6)); n /= np.abs(n).max(); d = np.minimum(*[np.sqrt(((X - u) / .155) ** 2 + ((Y - v) / .25) ** 2) for u, v in (CL, CR)]); _O['v'] = (im, cl_.clip(0, 255), d + n * .34, X, Y)
class Oel:
    """aynı damla iki kumaşta: düşer, yayılır; siyahta parlaklık söner. fall: çarpma .95 sn"""
    TH = .95; yol = pq = None
    def __init__(s, art, k0, k1): s.art, s.k0, s.k1, s.v = art, k0, k1, 0.
    def kare(s, t, D):
        if not _O: _hazir()
        im, c, d, X, Y = _O['v']; T = t + dict(fall=0, feld=s.v, schwarz=s.v, ende=9.)[s.art]; a = T - s.TH
        if a <= 0: o = c.copy()
        else: r = .16 + 1.15 * (1 - math.exp(-a * .62)); m = np.clip((r - d) / .16, 0, 1)[..., None]; koyu = 1 - .22 * np.clip(1 - np.abs(r - d) / .10, 0, 1)[..., None] * math.exp(-a * .5); o = c * (1 - m) + im * m; o *= koyu
        if a > 0:   # siyahta parlak noktalar söner
            q = ss((a - 3.2) / 3.) * .78; R = np.clip((X - .52) / .03, 0, 1)[..., None] * q; o = o * (1 - R) + c * R
        if 0 < a < .7:   # çarpma halkası
            for u, v in (CL, CR): rr = np.hypot((X - u) * 16 / 9, Y - v); o += (np.exp(-((rr - .02 - .16 * eo(a / .7)) / .010) ** 2) * 60 * (1 - a / .7) ** 2)[..., None] * np.float32((.8, .95, 1.1))
        if -.55 < a < .02:   # düşen damla: koyu kehribar, parlak nokta, gölge kumaşta toplanır
            p = (a + .55) / .55; p = p * p
            for u, v in (CL, CR):
                y = lerp(-.16, v, p); w0, h0 = .016, .050 + .030 * p; q = np.sqrt(((X - u) / (w0 * (1 - .35 * np.clip((y - Y) / h0, 0, 1)))) ** 2 + ((Y - y) / h0) ** 2); m = np.clip((1.05 - q) / .22, 0, 1)[..., None]; sh = np.exp(-(((X - u - .05 * (1 - p)) / (.02 + .05 * (1 - p))) ** 2 + ((Y - v) / (.03 + .06 * (1 - p))) ** 2))[..., None]; o *= 1 - .55 * p * sh
                kc = np.float32((14, 26, 44)) * (.7 + .8 * np.clip((X - u) / w0, -1, 1)[..., None]); pr = np.exp(-(((X - u + w0 * .35) / (w0 * .22)) ** 2 + ((Y - y + h0 * .15) / (h0 * .35)) ** 2))[..., None] * 210; o = o * (1 - m) + (kc + pr) * m
        p = cl(t / D); e = ss(p) * .6 + p * .4; k0 = [lerp(x, y, e) for x, y in zip(s.k0, s.k1)]
        if s.yol: k0 = s.yol(t); p = s.pq(t) + .5
        k = 1 / k0[2]; tx, ty = W / 2 - k0[0] * W * k, H / 2 - k0[1] * H * k; tx, ty = min(0, max(W - W * k, tx)), min(0, max(H - H * k, ty)); o = cv2.warpAffine(np.clip(o, 0, 255).astype('u1'), np.float32([[k, 0, tx], [0, k, ty]]), (W, H), flags=2, borderMode=1)
        lx = lerp(.35, .60, p) * W; l = .74 + .42 * np.exp(-((mo.xx - lx) / 760) ** 2 - ((mo.yy - H * .48) / 620) ** 2); return np.clip(soguk(o, .75) * l[..., None], 0, 255).astype('u1')
