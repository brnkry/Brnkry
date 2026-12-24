# Stahlhelm filmi kapakları: python3 kapak_helm.py KESIM_KLASORU YIKINTI_KLASORU Quarterback.otf CIKTI_KLASORU [1 2]   (AKZENT=rot: Woche kapaklarının kırmızısı)
# 1 = tek asker, soru ve ok   2 = İngiliz ve Alman miğferi yan yana
import cv2, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFont
KD, YD, FN, OD = sys.argv[1:5]; NR = sys.argv[5:] or ['1', '2']
W, H = 2560, 1440; X, Y = np.meshgrid(np.arange(W, dtype='f4'), np.arange(H, dtype='f4'))
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
def gur(sx, sy, seed, k=6, d=.55):
    r = np.random.default_rng(seed); o = np.zeros((H, W), 'f4')
    for i in range(k): o += cv2.resize(r.normal(0, 1, (int(H / sy * 2 ** i) + 3, int(W / sx * 2 ** i) + 3)).astype('f4'), (W, H), interpolation=cv2.INTER_CUBIC) * d ** i
    return (o - o.min()) / (o.max() - o.min())
RN = np.random.default_rng(5); DOKU, LEK, LIF = gur(60, 60, 5, 5, .7), gur(700, 500, 8), blur(RN.normal(0, 1, (H, W)).astype('f4'), 1.1) * 2.2
def grund(ad, renk, ayna=False, hell=1.):                                     # gerçek yıkıntı ya da duman, bulanık ve soğuk
    y = cv2.imread(f'{YD}/{ad}', 0).astype('f4')[8:-8, 14:-14] / 255; y = y[:, ::-1] if ayna else y; z = max(W / y.shape[1], H / y.shape[0]) * 1.02
    y = cv2.resize(y, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); a, b = (y.shape[0] - H) // 2, (y.shape[1] - W) // 2; y = blur(y[a:a + H, b:b + W], 9)
    y = np.clip((y - .1) * .85, 0, .78); n = gur(1000, 520, 3); y = y * (1 - .55 * n) + .30 * n
    return np.clip(y[..., None] * np.float32(renk) * 1.25 * hell, 0, 1)
def figur(c, ad, sc, dx, dy, weich=0., hell=1.15, satt=1.12, maske=None, glanz=.35, knack=1.):
    k = cv2.imread(f'{KD}/{ad}', -1).astype('f4') / 255; im, al = k[..., :3], cv2.erode(k[..., 3], np.ones((3, 3)))
    if weich: im = blur(im, weich)
    M = np.float32([[sc, 0, dx], [0, sc, dy]]); fl = cv2.INTER_AREA if sc < 1 else cv2.INTER_LANCZOS4
    q = cv2.resize(im, None, fx=sc, fy=sc, interpolation=fl); qa = cv2.resize(al, (q.shape[1], q.shape[0]), interpolation=cv2.INTER_LINEAR); T = np.float32([[1, 0, dx], [0, 1, dy]])
    P = cv2.warpAffine(q, T, (W, H), borderMode=cv2.BORDER_REPLICATE).clip(0, 1); a = blur(cv2.warpAffine(qa, T, (W, H)), 1.2).clip(0, 1)
    if maske is not None: a = a * maske
    L = P.mean(2); P = P * np.clip(1 + knack * (blur(L, 1.8) - blur(L, 8)) / (L + .2) + .42 * knack * (L - blur(L, 50)) / (L + .25), .5, 1.65)[..., None]
    P = P * hell; P = np.where(P > .62, .62 + .36 * np.tanh((P - .62) / .36), P); g = P.mean(2, keepdims=True); P = np.clip(g + (P - g) * satt, 0, 1); P = P * (.80 + .27 * P)
    rim = np.clip((1 - blur(a, 16)) * 2.0 - .3, 0, 1) * a; P = 1 - (1 - P) * (1 - rim[..., None] * glanz * np.float32([1., .90, .78]))      # soğuk kenar ışığı
    c = c * (1 - .55 * blur(np.roll(a, 14, 0), 40))[..., None]; return c * (1 - a[..., None]) + P * a[..., None], a
AKZ, WEISS, DUNKEL = (.24, .08, .90) if os.environ.get('AKZENT') == 'rot' else (.055, .80, .97), (.933, .957, .965), (.075, .06, .055)     # CDM sarısı ya da Woche kırmızısı, kırık beyaz, siyah
HALO = np.float32(AKZ) * np.float32([.4, .80, 1.03]) if AKZ[1] > .5 else np.float32(AKZ)                 # sarı ışık yeşile kaçmasın
def schrift(c, t, x, y, hm, fg, sp=6):                                         # Woche 1 ve 2 gibi: düz yazı, ince koyu kenar, yumuşak gölge
    f = ImageFont.truetype(FN, 400); b = f.getbbox('H'); f = ImageFont.truetype(FN, int(400 * hm / (b[3] - b[1]))); bh = f.getbbox('H'); m = Image.new('L', (W, H)); d = ImageDraw.Draw(m)
    for z in t:
        if z == 'Z':                                                           # Quarterback'in Z'si 2 gibi okunuyor: aynı kalınlıkta düz Z
            e = d.textlength('E', f); l, w, s, k = x + e * .06, e * .86, hm * .235, hm * .07
            d.polygon([(l + k, y), (l + w - k, y), (l + w, y + k), (l + w, y + s * 1.12), (l + s * 1.55, y + hm - s), (l + w - k, y + hm - s), (l + w, y + hm - s + k), (l + w, y + hm - k), (l + w - k, y + hm), (l + k, y + hm), (l, y + hm - k), (l, y + hm - s * 1.12), (l + w - s * 1.55, y + s), (l + k, y + s), (l, y + s - k), (l, y + k)], 255); x += e + sp
        else: d.text((x, y - bh[1]), z, 255, f); x += d.textlength(z, f) + sp
    m = np.asarray(m, 'f4') / 255; k = blur(cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))), 2); g = np.roll(k, (10, 6), (0, 1))
    c = c * (1 - .85 * blur(g, 26))[..., None]; c = c * (1 - .7 * blur(g, 7))[..., None]; c = c * (1 - .8 * k)[..., None]; return c * (1 - m[..., None]) + np.float32(fg) * m[..., None], x, y + hm
def poly(p):
    q = np.zeros((H, W), 'f4'); cv2.fillPoly(q, [np.int32(np.float64(p) * 8)], 1, cv2.LINE_AA, 3); return q
def pfeil(c, p0, p1, p2, g0=20, g1=40, kopf=130):                              # düz sarı ok, koyu dış çizgi
    p0, p1, p2 = map(np.float64, (p0, p1, p2)); yn = (p2 - p1) / np.linalg.norm(p2 - p1); e2 = p2 - yn * kopf * 1.1; t = np.linspace(0, 1, 160)[:, None]; e = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t ** 2 * e2
    tg = np.gradient(e, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; n = np.stack([-tg[:, 1], tg[:, 0]], 1); g = g0 + (g1 - g0) * t; dk = np.array([-yn[1], yn[0]])
    ok = np.maximum(poly(np.concatenate([e + n * g, (e - n * g)[::-1]])), poly([p2, e2 + dk * kopf - yn * 26, e2 - yn * 10, e2 - dk * kopf - yn * 26])); k = cv2.dilate(ok, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
    c = c * (1 - .7 * blur(np.roll(k, (14, 8), (0, 1)), 16))[..., None]; c = c * (1 - k[..., None]) + np.float32(DUNKEL) * k[..., None]; return c * (1 - ok[..., None]) + np.float32(AKZ) * ok[..., None]
def lichtkante(c, pk):                                                         # filmdeki gibi parlayan miğfer kenarı
    pk = np.float64(pk); s = np.r_[0, np.cumsum(np.hypot(*np.diff(pk, axis=0).T))]; u = np.linspace(0, s[-1], 500); e = np.stack([np.interp(u, s, pk[:, i]) for i in (0, 1)], 1); e = np.stack([np.convolve(np.pad(e[:, i], 14, 'edge'), np.ones(29) / 29, 'valid') for i in (0, 1)], 1)
    m = np.zeros((H, W), 'f4'); cv2.polylines(m, [np.int32(e * 8)], False, 1, 9, cv2.LINE_AA, 3); m = blur(m, .8)
    for s_, v in ((60, 5.), (24, 2.4), (8, 1.1)): c = 1 - (1 - c.clip(0, 1)) * (1 - (blur(m, s_) * v).clip(0, .8)[..., None] * HALO)
    return c * (1 - m[..., None]) + np.float32([.80, .97, 1.]) * m[..., None]
def ende(c, ad):
    c = c + RN.normal(0, .010, (H, W, 1)); cv2.imwrite(f'{OD}/{ad}.jpg', (np.clip(c, 0, 1) * 255).astype('u1'), [1, 93])
vig = lambda c, v=.34: c * (1 - v * np.clip((X / W * 2 - 1) ** 2 + (Y / H * 2 - 1) ** 2 - .7, 0, 1.3))[..., None]
if '1' in NR:
    c = grund('leipzig_ruinen_178.png', (1., .97, .94), hell=.80); c = c * (.55 + .75 * np.exp(-(((X - 1750) / 900) ** 2 + ((Y - 620) / 700) ** 2)))[..., None]
    sc, dx, dy = 1.04, 930, -75; c, _ = figur(c, '07.png', sc, dx, dy, 0, 1.42, .84, knack=.7); c = vig(c)
    K = [(277, 842), (290, 825), (350, 812), (450, 800), (560, 793), (660, 793), (740, 788), (800, 776), (850, 752), (920, 708), (980, 672), (1030, 650), (1100, 640), (1200, 637), (1300, 642), (1380, 650), (1440, 658), (1480, 672), (1502, 690)]
    c = lichtkante(c, [(x * sc + dx, y * sc + dy) for x, y in K])
    c, _, y = schrift(c, 'WARUM', 84, 120, 180, WEISS); c, _, y = schrift(c, 'DIESE', 84, y + 62, 180, WEISS); c, _, y = schrift(c, 'FORM?', 84, y + 62, 228, AKZ)
    c = pfeil(c, (640, 1200), (1090, 1300), (1212, 872), 20, 38, 104); ende(c, 'Stahlhelm_1_Warum_diese_Form')
if '2' in NR:
    xs = lambda y: 1320 - (y - 560) * .10; lm = np.clip(xs(Y) - X, 0, 1); A = grund('san_pietro_rauchsaeule.png', (.95, .97, 1.), hell=.9); B = grund('leipzig_ruinen_178.png', (1., .97, .94), True, .85)
    A, _ = figur(A, '13k.png', .63, -50, 40, 1.5, 1.2, .95, knack=.6); B, _ = figur(B, '15k.png', .63, 1300, 22, 1.5, 1.2, .95, knack=.6); c = vig(A * lm[..., None] + B * (1 - lm)[..., None])
    d = np.abs(X - xs(Y)); c = c * (1 - .6 * np.exp(-(d / 34) ** 2))[..., None]; q = np.clip(9 - d, 0, 1)[..., None]; c = c * (1 - q) + np.float32(WEISS) * q
    c = c * (1 - .93 * np.clip((Y - 1035) / 185, 0, 1) ** 1.3)[..., None]          # alt taraf yumuşakça kararır, omuz kesiği görünmez
    c, x, _ = schrift(c, 'WELCHER SCHÜTZT', 80, 1186, 128, WEISS); c, x, _ = schrift(c, 'BESSER?', x + 50, 1186, 128, AKZ)
    c = pfeil(c, (1424, 1055), (1412, 940), (1424, 762), 26, 32, 80); ende(c, 'Stahlhelm_2_Welcher_schuetzt_besser')
