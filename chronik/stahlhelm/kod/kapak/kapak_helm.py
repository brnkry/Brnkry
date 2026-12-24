# Stahlhelm filmi kapakları: python3 kapak_helm.py KESIM_KLASORU YIKINTI_KLASORU Quarterback.otf CIKTI_KLASORU [1 2 | story | post | dik]   (SPRACHE=en: İngilizce; AKZENT=rot: Woche kapaklarının kırmızısı)
# 1 = tek asker, soru ve ok   2 = İngiliz ve Alman miğferi yan yana
import cv2, numpy as np, os, sys
from PIL import Image, ImageDraw, ImageFont
KD, YD, FN, OD = sys.argv[1:5]; NR = sys.argv[5:] or ['1', '2']
W, H = {'story': (2160, 3840), 'dik': (2160, 3840), 'post': (2160, 2160)}.get(NR[0], (2560, 1440)); X, Y = np.meshgrid(np.arange(W, dtype='f4'), np.arange(H, dtype='f4'))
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
        if z == 'Z':                                                           # Quarterback'in Z'si 2 gibi okunuyor: aynı kalınlık ve eğik uçlarla, köşeli Z
            u = hm / 119; bz = f.getbbox('S'); l = x + bz[0]; w = bz[2] - bz[0]; v = 29 * u; o = 23 * u; q = 6 * u
            d.polygon([(l + q, y), (l + w, y), (l + w, y + 36 * u), (l + v, y + hm - o), (l + w, y + hm - o), (l + w - q, y + hm), (l, y + hm), (l, y + hm - 36 * u), (l + w - v, y + o), (l, y + o)], 255); x += d.textlength('S', f) + sp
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
mitte = lambda s, hm: (W - schrift(np.zeros((H, W, 3), 'f4'), s, 0, 100, hm, WEISS)[1]) / 2
vig = lambda c, v=.34: c * (1 - v * np.clip((X / W * 2 - 1) ** 2 + (Y / H * 2 - 1) ** 2 - .7, 0, 1.3))[..., None]
EN = os.environ.get('SPRACHE') == 'en'; T1, T2 = (('WHY', 'THIS', 'SHAPE?'), ('WHICH PROTECTS', 'BETTER?')) if EN else (('WARUM', 'DIESE', 'FORM?'), ('WELCHER SCHÜTZT', 'BESSER?')); HF = 200 if EN else 228
K = [(277, 842), (290, 825), (350, 812), (450, 800), (560, 793), (660, 793), (740, 788), (800, 776), (850, 752), (920, 708), (980, 672), (1030, 650), (1100, 640), (1200, 637), (1300, 642), (1380, 650), (1440, 658), (1480, 672), (1502, 690)]
if '1' in NR:
    c = grund('leipzig_ruinen_178.png', (1., .97, .94), hell=.80); c = c * (.55 + .75 * np.exp(-(((X - 1750) / 900) ** 2 + ((Y - 620) / 700) ** 2)))[..., None]
    sc, dx, dy = 1.04, 930, -75; c, _ = figur(c, '07.png', sc, dx, dy, 0, 1.42, .84, knack=.7); c = vig(c)
    c = lichtkante(c, [(x * sc + dx, y * sc + dy) for x, y in K])
    c, _, y = schrift(c, T1[0], 84, 120, 180, WEISS); c, _, y = schrift(c, T1[1], 84, y + 62, 180, WEISS); c, _, y = schrift(c, T1[2], 84, y + 62, HF, AKZ)
    c = pfeil(c, (640, 1200), (1090, 1300), (1212, 872), 20, 38, 104); ende(c, 'Helmet_1_Why_This_Shape_EN' if EN else 'Stahlhelm_1_Warum_diese_Form')
if '2' in NR:
    xs = lambda y: 1320 - (y - 560) * .10; lm = np.clip(xs(Y) - X, 0, 1); A = grund('san_pietro_rauchsaeule.png', (.95, .97, 1.), hell=.9); B = grund('leipzig_ruinen_178.png', (1., .97, .94), True, .85)
    A, _ = figur(A, '13k.png', .63, -50, 40, 1.5, 1.2, .95, knack=.6); B, _ = figur(B, '15k.png', .63, 1300, 22, 1.5, 1.2, .95, knack=.6); c = vig(A * lm[..., None] + B * (1 - lm)[..., None])
    d = np.abs(X - xs(Y)); c = c * (1 - .6 * np.exp(-(d / 34) ** 2))[..., None]; q = np.clip(9 - d, 0, 1)[..., None]; c = c * (1 - q) + np.float32(WEISS) * q
    c = c * (1 - .93 * np.clip((Y - 1035) / 185, 0, 1) ** 1.3)[..., None]          # alt taraf yumuşakça kararır, omuz kesiği görünmez
    c, x, _ = schrift(c, T2[0], 80, 1186, 128, WEISS); c, x, _ = schrift(c, T2[1], x + 50, 1186, 128, AKZ)
    c = pfeil(c, (1424, 1055), (1412, 940), (1424, 762), 26, 32, 80); ende(c, 'Helmet_2_Which_Protects_Better_EN' if EN else 'Stahlhelm_2_Welcher_schuetzt_besser')
if NR[0] in ('story', 'post'):                                                  # story 1080x1920 (kesikli çerçeve: link çıkartması), topluluk gönderisi 1080x1080
    st = NR[0] == 'story'; sc, dx, dy = (1.25, -10, 1230) if st else (1.15, 340, 500); my = dy + 620 * sc
    c = grund('leipzig_ruinen_178.png', (1., .97, .94), hell=.80); c = c * (.5 + .75 * np.exp(-(((X - W * .55) / 1000) ** 2 + ((Y - my) / 850) ** 2)))[..., None]
    c, _ = figur(c, '07.png', sc, dx, dy, 0, 1.42, .84, knack=.7); c = vig(c); c = lichtkante(c, [(x * sc + dx, y * sc + dy) for x, y in K])
    if st:
        c = c * (1 - np.clip((Y - 2790) / 330, 0, 1) ** 1.1)[..., None]
        c, _, _ = schrift(c, 'WARUM DIESE', mitte('WARUM DIESE', 200), 540, 200, WEISS); c, _, _ = schrift(c, 'FORM?', mitte('FORM?', 340), 830, 340, AKZ)
        c = pfeil(c, (150, 2800), (150, 2600), (262, 2350), 22, 38, 100)
        c, _, _ = schrift(c, 'HIER KLICKEN', mitte('HIER KLICKEN', 78), 3140, 78, WEISS); m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); x0, y0, x1, y1 = 480, 3290, 1680, 3550
        for a in range(x0, x1, 75): d.rectangle([a, y0, a + 42, y0 + 10], 255); d.rectangle([a, y1, a + 42, y1 + 10], 255)
        for a in range(y0, y1, 65): d.rectangle([x0, a, x0 + 10, a + 36], 255); d.rectangle([x1, a, x1 + 10, a + 36], 255)
        m = np.asarray(m, 'f4')[..., None] / 255; c = c * (1 - m) + np.float32(WEISS) * m
    else:
        c, _, y = schrift(c, 'WARUM DIESE', 90, 110, 170, WEISS); c, _, _ = schrift(c, 'FORM?', 90, y + 62, 250, AKZ); c = pfeil(c, (110, 1880), (500, 2040), (606, 1572), 22, 40, 108)
    c = cv2.resize(np.clip(c, 0, 1).astype('f4'), (1080, H // 2), interpolation=cv2.INTER_AREA); cv2.imwrite(f"{OD}/{'Stahlhelm_Story_Bild' if st else 'YouTube_Post_Stahlhelm_DE'}.jpg", (c * 255).astype('u1'), [1, 93])
if NR[0] == 'dik':                                                              # Facebook 9:16 kapağı: yazı ve yüz 4:5 kırpmada da (y 570..3270) görünür
    sc, dx, dy = 1.62, -355, 1240; my = dy + 620 * sc
    c = grund('leipzig_ruinen_178.png', (1., .97, .94), hell=.80); c = c * (.5 + .75 * np.exp(-(((X - W * .55) / 1100) ** 2 + ((Y - my) / 1000) ** 2)))[..., None]
    c, _ = figur(c, '07.png', sc, dx, dy, 0, 1.42, .84, knack=.7); c = vig(c); c = lichtkante(c, [(x * sc + dx, y * sc + dy) for x, y in K])
    c, _, y = schrift(c, 'WARUM DIESE', mitte('WARUM DIESE', 204), 636, 204, WEISS); c, _, _ = schrift(c, 'FORM?', mitte('FORM?', 380), y + 76, 380, AKZ)
    c = pfeil(c, (170, 3230), (110, 2960), (225, 2720), 26, 46, 120)
    c = cv2.resize(np.clip(c, 0, 1).astype('f4'), (1080, 1920), interpolation=cv2.INTER_AREA); cv2.imwrite(f'{OD}/Stahlhelm_Facebook_9x16.jpg', (c * 255).astype('u1'), [1, 94])
