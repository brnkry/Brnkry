"""Vurgu (yaka videosundaki gibi): fotoğraf siyah beyaza ve karanlığa çekilir, anlatılan parça rengiyle kalır, kenarı ışıkla çizilir ve parlar.
Koordinatlar 1600 piksellik fotoğrafa göredir (01_Rahmenfoto_Schmid.jpg)."""
import cv2, numpy as np, math, os
KANTE = [(508, 362), (512, 353), (525, 347), (550, 345), (590, 345), (640, 352), (690, 361), (740, 373), (775, 386), (800, 401), (820, 417), (840, 440), (860, 468), (880, 487), (900, 499), (930, 512), (965, 525), (1000, 541), (1030, 554), (1060, 570), (1085, 588), (1097, 605)]
HELM = [(508, 360), (512, 352), (530, 344), (560, 340), (583, 338), (592, 322), (603, 295), (617, 262), (635, 232), (660, 203), (690, 177), (720, 162), (755, 153), (795, 150), (845, 154), (890, 164), (930, 180), (968, 200), (1003, 224), (1033, 253), (1057, 282), (1073, 310), (1083, 345), (1087, 385), (1085, 425), (1078, 470), (1077, 500), (1083, 535), (1092, 570), (1101, 600), (1098, 612), (1092, 600), (1078, 583), (1060, 571), (1030, 555), (1000, 543), (965, 527), (930, 514), (900, 501), (880, 489), (860, 470), (840, 442), (820, 419), (800, 403), (775, 388), (740, 375), (690, 363), (640, 354), (590, 348), (540, 349)]
BAND1 = [(580, 1200), (580, 1190), (584, 1158), (587, 1138), (606, 1130), (625, 1123), (648, 1118), (662, 1119), (664, 1131), (672, 1139), (683, 1142), (695, 1137), (704, 1128), (708, 1119), (734, 1119), (733, 1123), (725, 1126), (712, 1139), (695, 1153), (676, 1164), (655, 1175), (630, 1183), (600, 1194)]
BAND2 = [(580, 1259), (580, 1202), (600, 1195), (630, 1184), (655, 1176), (676, 1166), (697, 1153), (720, 1135), (718, 1139), (697, 1158), (680, 1179), (661, 1199), (642, 1214), (610, 1238)]
KON = dict(helm=HELM, band1=BAND1, band2=BAND2)
RENK = np.array((255, 236, 214), 'f4')   # kenar ışığı (buz beyazı, BGR)
_M = {}
def maske(n, im):
    """(dolgu, kontur, hale) 0..1, fotoğraf boyutunun yarısı; kontur = çizilme sırası taşıyan yol"""
    if n in _M: return _M[n]
    h, w = im.shape[:2]; k = w / 1600; m = np.zeros((h, w), 'u1'); q = lambda P: np.round(np.float32(P) * k * 16).astype('i4')
    if n in KON: cv2.fillPoly(m, [q(KON[n])], 255, 16, 4); yol = np.float32(KON[n] + KON[n][:1]) * k
    elif n == 'kante': cv2.polylines(m, [q(KANTE)], False, 255, int(9 * k), 16, 4); yol = np.float32(KANTE) * k
    elif n == 'loch': cv2.ellipse(m, (int(952 * k), int(289 * k)), (int(16 * k), int(15 * k)), 20, 0, 360, 255, -1, 16); a = np.linspace(-1.6, 4.7, 60); yol = np.float32(np.stack([952 + 17.5 * np.cos(a), 289 + 16.5 * np.sin(a)], 1)) * k
    elif n in ('adler', 'name'):
        x0, y0, x1, y1 = [int(v * k) for v in ((905, 311, 990, 413) if n == 'adler' else (996, 562, 1084, 600))]
        g = cv2.cvtColor(im[y0:y1, x0:x1], 6).astype('f4'); b = cv2.GaussianBlur(g, (0, 0), 22 * k)
        d = np.clip((g - 158) / 34, 0, 1) if n == 'adler' else np.ones_like(g)
        X, Y = np.meshgrid(np.linspace(0, 1, x1 - x0), np.linspace(0, 1, y1 - y0)); kn = np.clip(np.minimum(np.minimum(X, 1 - X), np.minimum(Y, 1 - Y)) / .05, 0, 1); d = d * kn
        if n == 'name':   # yalnızca iç yüz; miğfer kenarı girmesin
            z = np.zeros((h, w), 'u1'); cv2.fillPoly(z, [q([(996, 560), (1036, 566), (1060, 578), (1082, 592), (1084, 600), (996, 600)])], 255, 16, 4); d = d * cv2.GaussianBlur(z, (0, 0), 4 * k)[y0:y1, x0:x1] / 255.
        m[y0:y1, x0:x1] = (d * 255).astype('u1'); yol = None
    f = cv2.GaussianBlur(m, (0, 0), .8 * k).astype('f4') / 255
    gr = {'helm': 34, 'kante': 16, 'loch': 13, 'adler': 15, 'name': 12}.get(n, 20) * k
    hl = cv2.resize(cv2.GaussianBlur(cv2.resize(f, None, fx=.25, fy=.25, interpolation=3), (0, 0), gr / 4), (w, h)); hl /= max(.05, hl.max())
    if yol is not None:   # sık örnekle
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(yol, axis=0).T))]; s = np.linspace(0, d[-1], 400); yol = np.stack([np.interp(s, d, yol[:, 0]), np.interp(s, d, yol[:, 1])], 1).astype('f4')
    _M[n] = f, hl, yol; return _M[n]
def ss(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def nabiz(t): return ss(t / .20) * (1 - ss((t - .3) / 1.1))
def uygula(o, im, mx, my, cam, liste, koyu):
    """o: renkli ekran karesi; im: fotoğraf; mx,my: ekran->fotoğraf; cam=(X0,Y0,ölçek) fotoğraf=X0+x*ölçek; liste=[(ad, güç, süre)]; koyu 0..1"""
    H, W = o.shape[:2]; f = o.astype('f4'); g = (f @ np.array((.114, .587, .299), 'f4'))[..., None] * np.array((1.05, 1., .96), 'f4')
    A = np.zeros((H, W), 'f4'); S = np.zeros((H, W), 'f4'); L = np.zeros((H, W), 'f4'); X0, Y0, sc = cam; rm = lambda a: cv2.remap(a, mx, my, 1, borderMode=cv2.BORDER_CONSTANT)
    P = []
    for n, k, t in liste:
        m, hl, yol = maske(n, im); a = rm(m) * k; b = rm(hl) * k; A = np.maximum(A, a); S = np.maximum(S, b); P.append((n, k, t, a, b, yol))
    kv = 1 - koyu * (1 - (.56 + .24 * S)); zem = (f * (1 - .92 * koyu) + g * .92 * koyu) * kv[..., None]
    y = g[..., :1]; c = np.clip(y + (f - y) * (1 + .38 * koyu), 0, 255) * (1 + .16 * koyu)
    for n, k, t, a, b, yol in P:
        if n == 'name':   # yazı, boyanmamış arşiv fotoğrafından gelir (i noktası orada okunuyor)
            if 'o' not in _M: _M['o'] = cv2.imread(os.environ['KG'] + '/img/name_original.png', 0)
            v = np.clip((cv2.remap(_M['o'], mx, my, 1).astype('f4') - 24) * (1. + 4.6 * ss(t / .8)) + 9, 5, 225)[..., None] * np.array((.93, 1., 1.04), 'f4'); c = c * (1 - a[..., None]) + v * a[..., None]
        if n == 'adler': c = c * (1 - a[..., None]) + np.minimum(f * 1.04, 226) * a[..., None]
    r = zem * (1 - A[..., None]) + c * A[..., None]
    for n, k, t, a, b, yol in P:
        nb = nabiz(t); r += (b * (1 - a / max(k, 1e-3) * .6) * ((.12 if n == 'adler' else .26) * nb + (.03 if n == 'adler' else .05)))[..., None] * RENK * k   # hale
        r += (a * (.0 if n in ('adler', 'name') else .07 * nb))[..., None] * RENK
        if n in ('helm', 'band1', 'band2', 'kante'):   # parçanın üzerinden geçen parıltı
            x = np.arange(W, dtype='f4')[None]; Y = np.arange(H, dtype='f4')[:, None]; xs = np.where(a.max(0) > .3)[0]
            if len(xs) and .15 < t < 1.9: x0, x1 = xs[0] - 200, xs[-1] + 200; p = x0 + (x1 - x0) * ss((t - .15) / 1.6); q = np.exp(-((x + Y * .45 - p - H * .22) / (90 if n == 'helm' else 60)) ** 2); r += (q * a * .24)[..., None] * RENK
        if yol is not None:   # ışıkla çizilen kenar
            e = ss(t / 1.0); i = max(2, int(len(yol) * e)); Q = np.round((yol[:i] - np.float32((X0, Y0))) / sc * 16).astype('i4'); z = np.zeros((H, W), 'u1'); cv2.polylines(z, [Q], False, 255, 2, 16, 4); w = k * (1 - .72 * ss((t - 1.3) / 1.2)); zz = z.astype('f4') / 255
            sm = cv2.resize(cv2.GaussianBlur(cv2.resize(zz, (W // 4, H // 4), interpolation=3), (0, 0), 2.6), (W, H)); r += ((zz * .85 + sm * 1.5) * w)[..., None] * RENK
            if e < 1: u, v = Q[-1] / 16; d = np.exp(-((np.arange(W, dtype='f4')[None] - u) ** 2 + (np.arange(H, dtype='f4')[:, None] - v) ** 2) / 520); r += (d * w * 1.1)[..., None] * RENK
    return np.clip(r, 0, 255).astype('u1')
