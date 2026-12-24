# Stahlhelm filmi kapakları: python3 kapak_helm.py KESIM_KLASORU YIKINTI_KLASORU anton.woff CIKTI_KLASORU [1 2 3]
# 1 = tek asker, soru ve ok   2 = İngiliz ve Alman miğferi yan yana   3 = reddedilen Amerikan miğferi (Dean, Model 5)
import cv2, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
KD, YD, FN, OD = sys.argv[1:5]; NR = sys.argv[5:] or ['1', '2', '3']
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
def rand(w, r, amp):
    o = np.zeros(int(w), 'f4')
    for i, f in enumerate((7, 16, 40, 110, 300)): o += np.interp(np.arange(int(w)), np.linspace(0, w, f), r.normal(0, 1, f)) * .62 ** i
    return o * amp * .55
def yirtik(x, y, w, h, seed, amp=11):
    r = np.random.default_rng(seed); q = np.zeros((H, W), 'f4'); u, l, so, sa = rand(w, r, amp), rand(w, r, amp), rand(h, r, amp), rand(h, r, amp); n, m = np.arange(0, int(w), 3), np.arange(0, int(h), 3)
    p = np.concatenate([np.stack([x + n, y + u[n]], 1), np.stack([x + w + sa[m], y + m], 1), np.stack([x + n, y + h + l[n]], 1)[::-1], np.stack([x + so[m], y + m], 1)[::-1]]); cv2.fillPoly(q, [np.int32(p * 8)], 1, cv2.LINE_AA, 3); return q
PAPIER, ROT, SCHWARZ, WEISS = (.70, .80, .85), (.035, .03, .62), (.055, .05, .06), (.92, .96, .98)
def serit(c, t, x, y, hm, bg, fg, seed, wi=-2.6, mitte=None, py=30, px=46):
    f = ImageFont.truetype(FN, 400); b = f.getbbox('H'); f = ImageFont.truetype(FN, int(400 * hm / (b[3] - b[1]))); b, bh = f.getbbox(t), f.getbbox('H'); w, h = b[2] - b[0] + 2 * px, bh[3] - bh[1] + 2 * py
    if mitte is not None: x = mitte - w / 2
    R = cv2.getRotationMatrix2D((x + w / 2, y + h / 2), -wi, 1); don = lambda q: cv2.warpAffine(q, R, (W, H), flags=cv2.INTER_LINEAR)
    g, kn = don(yirtik(x, y, w, h, seed)), don(yirtik(x - 5, y - 5, w + 11, h + 11, seed + 50, 13)); m = Image.new('L', (W, H)); ImageDraw.Draw(m).text((x + px - b[0], y + py - bh[1]), t, 255, f); m = don(np.asarray(m, 'f4') / 255)
    for s, v, k in ((20, .8, (22, 12)), (4, .5, (6, 4))): c = c * (1 - v * blur(np.roll(kn, k, (0, 1)), s))[..., None]
    kg = (np.float32([.74, .82, .86]) * (.90 + .14 * LIF)[..., None]).clip(0, 1); c = c * (1 - kn[..., None]) + kg * kn[..., None]
    c = c * (1 - g[..., None]) + (np.float32(bg) * (.82 + .28 * LEK + .14 * (DOKU - .5) + .05 * LIF)[..., None]).clip(0, 1) * g[..., None]
    q = (m * (.8 + .2 * np.clip((DOKU - .27) * 9, 0, 1)))[..., None]; return c * (1 - q) + np.float32(fg) * q, (x, y, w, h)
def pfeil(c, p0, p1, p2, g0=22, g1=44, kopf=132):                               # kırmızı fırça oku, siyah kenar, beyaz dış çizgi
    p0, p1, p2 = map(np.float64, (p0, p1, p2)); yn = (p2 - p1) / np.linalg.norm(p2 - p1); e2 = p2 - yn * kopf * 1.05; t = np.linspace(0, 1, 160)[:, None]; e = (1 - t) ** 2 * p0 + 2 * t * (1 - t) * p1 + t ** 2 * e2
    tg = np.gradient(e, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; n = np.stack([-tg[:, 1], tg[:, 0]], 1); g = g0 + (g1 - g0) * t; g_ = g + np.interp(np.arange(160), np.linspace(0, 160, 30), np.random.default_rng(3).normal(0, 1.5, 30))[:, None]
    dk = np.array([-yn[1], yn[0]]); u = e[-1]; ok = np.zeros((H, W), 'f4')
    for p in (np.concatenate([e + n * g_, (e - n * g)[::-1]]), np.array([p2, u + dk * kopf - yn * 40, u + dk * 30, u - dk * 30, u - dk * kopf - yn * 40])): cv2.fillPoly(ok, [np.int32(p * 8)], 1, cv2.LINE_AA, 3)
    el = lambda r: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (r, r)); ws, kn = cv2.dilate(ok, el(27)), None
    c = c * (1 - .75 * blur(np.roll(ws, (16, 8), (0, 1)), 16))[..., None]; c = c * (1 - ws[..., None]) + .96 * ws[..., None]
    f = np.float32([.05, .04, .86]) * (.80 + .30 * LEK + .15 * (DOKU - .5))[..., None]; return c * (1 - ok[..., None]) + f.clip(0, 1) * ok[..., None]
def stempel(c, t, cx, cy, hm, wi, seed=4):                                     # kırmızı lastik damga
    f = ImageFont.truetype(FN, 400); b = f.getbbox('H'); f = ImageFont.truetype(FN, int(400 * hm / (b[3] - b[1]))); m = Image.new('L', (W, H)); d = ImageDraw.Draw(m); w = d.textlength(t, f) + (len(t) - 1) * 14; bh = f.getbbox('H'); x = cx - w / 2
    for z in t: d.text((x, cy - (bh[1] + bh[3]) / 2), z, 255, f); x += d.textlength(z, f) + 14
    a, h = w / 2 + 62, hm / 2 + 54; d.rounded_rectangle((cx - a, cy - h, cx + a, cy + h), 26, outline=255, width=24); m = cv2.warpAffine(np.asarray(m, 'f4') / 255, cv2.getRotationMatrix2D((cx, cy), -wi, 1), (W, H))
    v = .80 + .2 * np.clip((gur(34, 34, seed, 4) - .30) * 9, 0, 1); v *= np.clip((gur(420, 300, 12) - .12) * 6, .55, 1); hof = cv2.dilate(m, np.ones((9, 9))); c = c * (1 - .55 * blur(hof, 9))[..., None]
    q = (m * v)[..., None]; return c * (1 - q) + np.float32([.06, .05, .84]) * q
def ende(c, ad):
    c = c + RN.normal(0, .010, (H, W, 1)); cv2.imwrite(f'{OD}/{ad}.jpg', (np.clip(c, 0, 1) * 255).astype('u1'), [1, 93])
vig = lambda c, v=.34: c * (1 - v * np.clip((X / W * 2 - 1) ** 2 + (Y / H * 2 - 1) ** 2 - .7, 0, 1.3))[..., None]
if '1' in NR:
    c = grund('leipzig_ruinen_178.png', (.98, .90, .82)); c, _ = figur(c, '07.png', 1.04, 930, -75, 0, 1.42, .84, knack=.7); c = vig(c)
    c, a = serit(c, 'WARUM DIESE', 70, 95, 190, PAPIER, SCHWARZ, 3); c, b = serit(c, 'FORM?', 95, a[1] + a[3] - 16, 320, ROT, WEISS, 14)
    c = pfeil(c, (520, 850), (600, 1200), (1215, 885)); ende(c, 'Stahlhelm_1_Warum_diese_Form')
if '2' in NR:
    r = np.random.default_rng(9); tx = np.interp(np.arange(H), np.linspace(0, H, 60), np.cumsum(r.normal(0, 7, 60))) + 1262 + rand(H, r, 16) - np.arange(H) * .03; tx -= tx.mean() - 1262
    lm = np.clip(tx[:, None] - X, 0, 1).astype('f4'); rm = 1 - lm
    A = grund('san_pietro_rauchsaeule.png', (.80, .92, 1.0), hell=1.0); B = grund('leipzig_ruinen_178.png', (1.05, .92, .80), True)
    A, _ = figur(A, '13m.png', .63, -30, 40, 1.5, 1.2, .95, knack=.6); B, _ = figur(B, '15m.png', .63, 1262, 22, 1.5, 1.2, .95, knack=.6)
    c = A * lm[..., None] + B * rm[..., None]; c = vig(c); d = np.abs(X - tx[:, None]); pb = np.clip(17 + rand(H, r, 9)[:, None] - d, 0, 1).astype('f4')
    c = c * (1 - .7 * blur(np.roll(pb, 8, 1), 14))[..., None]; c = c * (1 - pb[..., None]) + (np.float32([.86, .92, .95]) * (.92 + .1 * LIF)[..., None]).clip(0, 1) * pb[..., None]
    c = c * (1 - .97 * np.clip((Y - 1090) / 205, 0, 1) ** 1.4)[..., None]                    # unten ins Dunkel, Schulterkante verschwindet
    c, a = serit(c, 'WELCHER SCHÜTZT', 0, 1046, 112, PAPIER, SCHWARZ, 3, -1.6, 1240, 22); c, b = serit(c, 'BESSER?', 0, a[1] + a[3] - 12, 172, ROT, WEISS, 14, -1.6, 1240, 24)
    ende(c, 'Stahlhelm_2_Welcher_schuetzt_besser')
if '3' in NR:
    c = grund('leipzig_ruinen_178.png', (1.0, .92, .84), True, .8); c, _ = figur(c, '06m.png', 1.62, 800, -235, 0, 1.15, 1., knack=.8); c = vig(c)
    c, a = serit(c, 'DIESER HELM WAR', 60, 110, 134, PAPIER, SCHWARZ, 3, py=26); c, b = serit(c, 'ZU DEUTSCH', 60, a[1] + a[3] - 14, 215, ROT, WEISS, 14)
    c = stempel(c, 'ABGELEHNT', 1700, 1215, 180, -7); ende(c, 'Stahlhelm_3_Zu_deutsch')
