"""Vurgu: portre siyah beyaza ve karanlığa çekilir, anlatılan parça kendi renginde kalır ve parlar (pembe kenar fotoğraftaki renkte: RGB 207,156,168). Ayrıca kabartma ışığı (3D)."""
import cv2, numpy as np, os
from motor import KG, ss, W, H
M = np.load(KG + '/img/mask08.npz'); SIL = np.array((255, 250, 242), 'f4'); ROSA = np.array((168, 156, 207), 'f4'); R = dict(rosa=ROSA); BUZ = np.array((255, 236, 214), 'f4'); _C = {}
def maske(n, sh):
    if n not in _C:
        f = cv2.resize(M[n], (sh[1] // 2, sh[0] // 2), interpolation=3).astype('f4') / 255; gr = {'kopf': 13, 'adler': 13, 'rosa': 9}.get(n, 26)
        h = cv2.resize(cv2.GaussianBlur(cv2.resize(f, None, fx=.25, fy=.25, interpolation=3), (0, 0), gr / 4), (f.shape[1], f.shape[0])); h /= max(.05, h.max()); e = np.uint8(f > .5) * 255; e = cv2.GaussianBlur((cv2.dilate(e, np.ones((3, 3))) - cv2.erode(e, np.ones((3, 3)))).astype('f4') / 255, (0, 0), 1.); _C[n] = f, h, e
    return _C[n]
def nabiz(t): return ss(t / .25) * (1 - ss((t - .5) / 1.4))
def uygula(o, im, mx, my, cam, li, ko):
    if li and li[0][0] == 'RELIEF': return relief(o, mx, my, *li[0][1:])
    f = o.astype('f4'); g = (f @ np.array((.114, .587, .299), 'f4'))[..., None] * np.array((1.05, 1., .96), 'f4'); mx2, my2 = mx / 2, my / 2; rm = lambda a: cv2.remap(a, mx2, my2, 1, borderMode=cv2.BORDER_CONSTANT); S = np.zeros((H, W), 'f4'); P = []
    for n, k, t in li: m, h, e = maske(n, im.shape); a, b = rm(m) * k, rm(h) * k; S = np.maximum(S, b * (.55 if n in ('kopf', 'adler', 'rosa') else 1)); P.append((n, k, t, a, b, rm(e) * k))
    r = (f * (1 - .92 * ko) + g * .92 * ko) * (1 - ko * (1 - (.50 + .22 * S)))[..., None]
    for n, k, t, a, b, e in P:
        nb = nabiz(t); kl = n in ('kopf', 'adler', 'rosa'); c = R.get(n, SIL)
        if kl: r = r + (255 - r) * np.clip(b * (.16 + .34 * nb), 0, .85)[..., None] * (c / 255)   # kendi renginde ışıma
        q = np.clip(f * (1.12 + .25 * nb) + (6 if n != 'rosa' else 0), 0, 250) if kl else np.clip(f * (1.18 if n in ('jacke', 'muetze') else 1.2 if n == 'schlips' else 1.2), 0, 225); r = r * (1 - a[..., None]) + q * a[..., None]
        if not kl:
            r += (e * (.55 + .45 * nb))[..., None] * BUZ * .55; xs = np.where(a.max(0) > .3)[0]
            if len(xs) and .1 < t < 2.2: x0, x1 = xs[0] - 250, xs[-1] + 250; p = x0 + (x1 - x0) * ss((t - .1) / 2.); r += (np.exp(-((np.arange(W, dtype='f4')[None] + np.arange(H, dtype='f4')[:, None] * .45 - p - H * .22) / 110) ** 2) * a * .20)[..., None] * BUZ
    return np.clip(r, 0, 255).astype('u1')
_N = {}
def normal(n):
    if n not in _N:
        g = cv2.imread(f'{KG}/img/{n}', 0); g = cv2.resize(g, (1344, int(1344 * g.shape[0] / g.shape[1])), interpolation=3).astype('f4') / 255; d = cv2.resize(cv2.imread(f'{KG}/img/{n[:-4]}_d.png', 0), g.shape[::-1]).astype('f4') / 255
        z = cv2.GaussianBlur(d, (0, 0), 6) * 26 + cv2.GaussianBlur(g, (0, 0), 1.2) * 3.2 + cv2.GaussianBlur(g, (0, 0), 5) * 5; x, y = cv2.Sobel(z, 5, 1, 0, ksize=3), cv2.Sobel(z, 5, 0, 1, ksize=3); q = np.percentile(np.abs(x), 95); _N[n] = np.clip(x / q, -1.6, 1.6), np.clip(y / q, -1.6, 1.6), g.shape
    return _N[n]
def relief(o, mx, my, n, p, sh):
    """hareketli ışık yüzeyin girinti çıkıntısını yalar"""
    x, y, s = normal(n); k = s[1] / sh[1]; a, b = cv2.remap(x, mx * k, my * k, 1), cv2.remap(y, mx * k, my * k, 1); u = -1.1 + 2.2 * p; X = np.arange(W, dtype='f4')[None] / W; Y = np.arange(H, dtype='f4')[:, None] / H
    l = .50 + .62 * np.exp(-((X - (.12 + .76 * p)) / .34) ** 2 - ((Y - .42) / .52) ** 2); l = l * np.clip(1 - .34 * a * -u * 1. - .16 * b, .45, 1.6); return np.clip(o.astype('f4') * l[..., None], 0, 255).astype('u1')
