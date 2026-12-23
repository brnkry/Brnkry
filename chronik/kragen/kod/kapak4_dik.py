# Kapak 4: gerçek asker + gerçek yıkıntı (Leipzig 1945, US Army) + gerçek ateş (Iwo Jima 1945, US Navy), düz yazı yırtık kağıtta
# python3 kapak4.py KESIM.png YIKINTI.png ATES_KLASORU FONT.woff OUT.jpg olcek dx dy okx oky METIN1 METIN2 [bulanik x,y,r ...]
import cv2, json, os, numpy as np, sys
from PIL import Image, ImageDraw, ImageFont
KS, YK, AT, FN, OUT = sys.argv[1:6]; sc, dx, dy, ox, oy = map(float, sys.argv[6:11]); T1, T2 = sys.argv[11:13]; BL = [list(map(float, a.split(','))) for a in sys.argv[13:]]
W, H = 3413, 1920; rng = np.random.default_rng(11)
X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
rd = lambda p: cv2.imread(p).astype(np.float32) / 255
def gur(sx, sy, seed, k=6, d=.55):
    r = np.random.default_rng(seed); o = np.zeros((H, W), np.float32)
    for i in range(k): o += cv2.resize(r.normal(0, 1, (int(H / sy * 2 ** i) + 3, int(W / sx * 2 ** i) + 3)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * d ** i
    return (o - o.min()) / (o.max() - o.min())
ekran = lambda a, b: 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(b, 0, 1))
# --- arka plan
y = cv2.cvtColor(rd(YK), cv2.COLOR_BGR2GRAY)[8:-8, 14:-14]; z = max(W / y.shape[1], H / y.shape[0]) * 1.02
y = cv2.resize(y, None, fx=z, fy=z, interpolation=cv2.INTER_CUBIC); y0 = (y.shape[0] - H) // 2; x0 = (y.shape[1] - W) // 2; y = blur(np.clip(y[y0:y0 + H, x0:x0 + W], 0, 1), 3.4)
gk = ((y > .72) & (Y < 960)).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(gk); gk = np.isin(lb, [i for i in range(1, n) if st[i, 1] < 12 and st[i, 4] > 9000]).astype(np.float32)
gk = blur(cv2.dilate(gk, np.ones((9, 9))), 5)
t = np.clip(y + .7 * (y - blur(y, 40)) - .12, 0, 1) ** 1.25; alt = np.array([.20, .165, .14], np.float32); ust = np.array([.60, .72, .88], np.float32)
bg = (t[..., None] * ust * 1.02 + (1 - t)[..., None] * alt * .42)
n1 = gur(1100, 620, 3); gok = (np.clip((n1 - .25) * 1.5, 0, 1))[..., None] * np.array([.26, .46, .86], np.float32) * (0.62 + .75 * np.clip(Y / 1013, 0, 1))[..., None] + .03
bg = bg * (1 - gk[..., None]) + gok * gk[..., None]
def ates(ad, kes, cx, by, gen, g=1., ayna=False, b=2.5):                  # gerçek film karesinden alev, ışık olarak eklenir
    f = rd(f'{AT}/{ad}'); a, c, d, e = kes; f = f[c:e, a:d]; f = f[:, ::-1] if ayna else f; s = gen / f.shape[1]
    sic = np.clip((f[..., 2] - .30) * 1.6, 0, 1) * np.clip((f[..., 2] - f[..., 0]) * 2.6, 0, 1); f = f * blur(sic, 1.5)[..., None]
    h, w = f.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; k = np.clip(np.minimum(xx, w - xx) / (w * .34), 0, 1) * np.clip(np.minimum(yy, h - yy) / (h * .30), 0, 1); f = f * (k * k * (3 - 2 * k))[..., None]
    M = np.float32([[s, 0, cx - w * s / 2], [0, s, by - h * s]]); return blur(cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC), b).clip(0, 1) * g
F = np.zeros((H, W, 3), np.float32)
A1, A2 = ('f_1036.5.png', (350, 0, 540, 250)), ('f_950.5.png', (240, 110, 544, 330))
for ad, kes, cx, by, gen, g, ay in [(*A1, 2300, 1010, 560, 1.35, False), (*A2, 1990, 1085, 640, 1.05, False), (*A1, 215, 1030, 600, 1.3, True), (*A2, 1500, 1040, 560, 1.0, True), (*A1, 1560, 1000, 210, .8, True), (*A2, 520, 1080, 420, .7, False)]: F = ekran(F, ates(ad, kes, cx*4/3, by*4/3, gen*4/3, g, ay, 2.2))
F = np.clip(F * np.array([.45, .86, 1.30], np.float32), 0, 1) ** 1.2
isi = blur(F, 70); bg = bg * (1 + 3.0 * isi[..., 2:3] * np.array([.5, 1.05, 1.75], np.float32)); bg = ekran(bg, F); bg = ekran(bg, isi * np.array([.12, .46, 1.0], np.float32) * 1.15)
d = np.clip((gur(900, 420, 21) - .42) * 1.7, 0, .42)[..., None] * np.clip(1.25 - Y / 1467, .15, 1)[..., None]; bg = bg * (1 - d) + d * np.array([.12, .125, .15], np.float32)
# --- asker
k = cv2.imread(KS, -1).astype(np.float32) / 255; al = cv2.erode(k[..., 3], np.ones((3, 3))); im = (k[..., :3] * 255).astype(np.uint8)
# Freisteller-Saum entfernen: Maske nach innen, Randfarbe durch die nächste Farbe weiter innen ersetzen
EL = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (n, n)); fest = (k[..., 3] > .9).astype(np.uint8); al = blur(cv2.erode(cv2.copyMakeBorder(fest, 30, 30, 30, 30, cv2.BORDER_REPLICATE), EL(9))[30:-30, 30:-30].astype(np.float32), 1.0)
inn = cv2.erode(cv2.copyMakeBorder(fest, 30, 30, 30, 30, cv2.BORDER_REPLICATE), EL(19))[30:-30, 30:-30]; _, lab_ = cv2.distanceTransformWithLabels(1 - inn, cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL)
yy_, xx_ = np.where(inn > 0); tab = np.zeros((lab_.max() + 1, 3), np.uint8); tab[lab_[yy_, xx_]] = im[yy_, xx_]; dol = tab[lab_]; q_ = blur(inn.astype(np.float32), 1.5)[..., None]
im = (im * q_ + cv2.GaussianBlur(dol, (0, 0), 2.0) * (1 - q_)).astype(np.uint8)
gu = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.int16); lk = (np.abs(gu - cv2.medianBlur(gu.astype(np.uint8), 15)) > 40).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(lk)      # toz ve çizik
ten = cv2.inRange(cv2.cvtColor(cv2.medianBlur(im, 21), cv2.COLOR_BGR2YCrCb), (50, 139, 80), (255, 185, 127)) > 0; tb = np.isin(lb, [i for i in range(1, n) if st[i, 4] < 60]) & ten & (np.mgrid[0:im.shape[0], 0:im.shape[1]][0] > (480 if BL else 9999))
im = cv2.inpaint(im, cv2.dilate(tb.astype(np.uint8), np.ones((5, 5))), 4, cv2.INPAINT_TELEA); lb = cv2.cvtColor(im.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)            # film kumu yumuşar, çizgi ve kenar kalır
ham = lb[..., 0].copy(); g1, g3 = blur(lb[..., 0], 1.5), blur(lb[..., 0], 3.0); kn_ = np.clip((np.abs(blur(lb[..., 0], 1.1) - blur(lb[..., 0], 5)) - 2.5) / 6, 0, 1); kn_ = blur(kn_, 1.5); lb[..., 0] = g1 * kn_ + (.55 * g1 + .45 * g3) * (1 - kn_)
for j in (1, 2): lb[..., j] = blur(lb[..., j], 1.6)
VU = [np.float32(q) for q in json.loads(os.environ.get('VURGU', '[]'))]; vm = np.zeros(im.shape[:2], np.float32)                                    # yaka şeritleri: ışık ve kontrast
for q in VU:
    t_ = np.zeros_like(vm); cv2.fillPoly(t_, [np.int32(q * 8)], 1, cv2.LINE_AA, 3); vm = np.maximum(vm, t_); l = blur(ham, 1.3); i_ = t_ > .9; yr_ = blur(l * t_, 16) / (blur(t_, 16) + 1e-3); f_ = l - yr_; y_ = 64 + 17 * np.tanh(f_ / f_[i_].std() * 1.0) - 24 * np.clip(-f_ / f_[i_].std() - .7, 0, 1.4); q_ = blur(t_, 1.0)
    lb[..., 0] = lb[..., 0] * (1 - q_) + y_ * q_; ko = 1 - .55 * q_; lb[..., 1] *= ko; lb[..., 2] *= ko
im = cv2.cvtColor(lb, cv2.COLOR_LAB2BGR).clip(0, 1)
for bx, by, r in BL: yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]; q = np.clip((r - np.hypot(xx - bx, yy - by)) / (r * .3), 0, 1)[..., None].astype(np.float32); im = im * (1 - q) + blur(im, r * .5) * q
M = np.float32([[sc, 0, dx], [0, sc, dy]]); P = cv2.warpAffine(im, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE).clip(0, 1); a = blur(cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_CUBIC), 1.6).clip(0, 1); a = np.clip((a - .12) / .80, 0, 1)
L = P.mean(2); P = P * np.clip(1 + 1.1 * (blur(L, 1.5) - blur(L, 7)) / (L + .2) + .40 * (L - blur(L, 45)) / (L + .25), .5, 1.6)[..., None]     # netlik ve hacim
P = np.clip(P, 0, 1); P = np.clip(P * 1.20, 0, 1); P = P * (.80 + .28 * P)
ic = 1 - blur(a, 22); rim = np.clip(ic * 2.1 - .25, 0, 1) * a                                                    # ateşten kenar ışığı
yon = blur(isi[..., 2], 30); yon = yon / (yon.max() + 1e-6); P = P * (1 + 0 * rim[..., None] * np.array([.25, .75, 1.6], np.float32) * (.45 + .9 * yon[..., None])); P = ekran(P, (rim ** 1.6 * (.25 + .75 * yon) * 0)[..., None] * np.array([.10, .42, 1.], np.float32))
if VU:                                                                       # spot ışık: yaka aydınlık, omuz ve göğüs geri çekilir
    vw = cv2.warpAffine(vm, M, (W, H)); sp_ = blur(cv2.dilate(vw, np.ones((41, 41))), 46); sp_ = np.clip(sp_ / sp_.max() * 1.25, 0, 1); asg = 1 / (1 + np.exp(-(Y - 1400) / 60))
    P = P * (1 - asg * .30 * (1 - .8 * np.clip(L * 2.2 - 1.1, 0, 1)) * (1 - sp_))[..., None] * (1 + .22 * sp_ * asg * (1 - vw))[..., None]; P = ekran(P, (blur(vw, 16) * (1 - vw) * .13)[..., None] * np.array([.85, .95, 1.], np.float32))
bg = bg * (1 - .45 * blur(a, 40))[..., None]; c = bg * (1 - a[..., None]) + P * a[..., None]
# --- kıvılcım: önde ve arkada
s = np.zeros((H, W), np.float32); s2 = s.copy()
for i in range(230):
    x, yy = rng.uniform(0, W), H * rng.beta(1.6, 1.1); r = rng.choice([2, 3, 4, 6], p=[.45, .3, .18, .07]); an = rng.uniform(-1.2, -.4); u = r * rng.uniform(1, 3.2)
    cv2.line(s if r < 6 else s2, (int(x), int(yy)), (int(x + u * np.cos(an)), int(yy + u * np.sin(an))), float(rng.uniform(.5, 1)), int(r), cv2.LINE_AA)
yz = 1 - .93 * blur(cv2.warpAffine(al, M, (W, H)), 12)
s = (blur(s, 1.2) + 1.3 * blur(s, 9) + blur(s2, 6) * .9) * yz; c = ekran(c, s[..., None] * np.array([.16, .52, 1.], np.float32))
r = ((X / W * 2 - 1) ** 2 + (Y / H * 2 - 1) ** 2); c = c * (1 - .34 * np.clip(r - .7, 0, 1.3))[..., None]
# --- yazı: yırtık kağıt ve koyu kırmızı şerit
def yirtik(x, y0, w, h, seed, amp=11):
    r = np.random.default_rng(seed); q = np.zeros((H, W), np.float32)
    def cizgi(n):
        o = np.zeros(n, np.float32)
        for i, f in enumerate((7, 16, 40, 110, 300)): o += np.interp(np.arange(n), np.linspace(0, n, f), r.normal(0, 1, f)) * .62 ** i
        return o * amp * .55
    u, al_, so, sa = cizgi(int(w)), cizgi(int(w)), cizgi(int(h)), cizgi(int(h)); n = np.arange(0, int(w), 3); m_ = np.arange(0, int(h), 3)
    p = np.concatenate([np.stack([x + n, y0 + u[n]], 1), np.stack([x + w + sa[m_], y0 + m_], 1), np.stack([x + n, y0 + h + al_[n]], 1)[::-1], np.stack([x + so[m_], y0 + m_], 1)[::-1]])
    cv2.fillPoly(q, [np.int32(p * 8)], 1, cv2.LINE_AA, 3); return q
doku = gur(60, 60, 5, 5, .7); lek = gur(700, 500, 8); lif = blur(rng.normal(0, 1, (H, W)).astype(np.float32), 1.1) * 2.2
AC = -2.6; RM = cv2.getRotationMatrix2D((1900, 380), -AC, 1); don = lambda q: cv2.warpAffine(q, RM, (W, H), flags=cv2.INTER_CUBIC)
def yaz(t, w, hm):
    f = ImageFont.truetype(FN, 400); b = f.getbbox(t); s = min(w / (b[2] - b[0]), hm / (f.getbbox('H')[3] - f.getbbox('H')[1])); f = ImageFont.truetype(FN, int(400 * s)); return f, f.getbbox(t), f.getbbox('H')
def serit(c, t, x, y0, hm, renk, yr, seed, wmax, py=30, px=46):
    f, b, bh = yaz(t, wmax - 2 * px, hm); w = b[2] - b[0] + 2 * px; h = bh[3] - bh[1] + 2 * py
    g = don(yirtik(x, y0, w, h, seed)); kn = don(yirtik(x - 5, y0 - 5, w + 11, h + 11, seed + 50, 13)); m = Image.new('L', (W, H)); ImageDraw.Draw(m).text((x + px - b[0], y0 + py - bh[1]), t, 255, f); m = don(np.asarray(m, np.float32) / 255)
    go = blur(np.roll(kn, (22, 12), (0, 1)), 20); c = c * (1 - .80 * go)[..., None]; go = blur(np.roll(kn, (6, 4), (0, 1)), 4); c = c * (1 - .5 * go)[..., None]
    kg = (np.array([.74, .82, .86], np.float32) * (.90 + .14 * lif)[..., None]).clip(0, 1); c = c * (1 - kn[..., None]) + kg * kn[..., None]                                             # yırtık kenarın açık lifi
    yz_ = np.float32(renk) * (.80 + .30 * lek + .16 * (doku - .5) + .05 * lif)[..., None]; c = c * (1 - g[..., None]) + yz_.clip(0, 1) * g[..., None]
    asi = np.clip((doku - .27) * 9, 0, 1) * .5 + .5; asi = np.where(gur(26, 26, seed + 9, 4) < .17, .25, asi)                                                                  # matbaa aşınması
    c = c * (1 - (.35 * blur(np.roll(m, (5, 4), (0, 1)), 4) * g)[..., None]) if sum(yr) > 1 else c
    q = (m * asi.clip(.25, 1) if sum(yr) > 1 else m * (.5 * asi + .5))[..., None]; return c * (1 - q) + np.float32(yr) * (.93 + .10 * lek)[..., None] * q, x + w, y0 + h
XS = int(os.environ.get('XS', 1440))
if os.environ.get('KATMAN'):                                                   # story/topluluk için ayrı katmanlar
    K_ = os.environ['KATMAN']; cv2.imwrite(f'{K_}/sahne.jpg', (np.clip(c + rng.normal(0, .012, (H, W, 1)), 0, 1) * 255).astype(np.uint8), [1, 95]); s0, s1 = np.zeros_like(c), np.ones_like(c)
    A1 = (T1, XS + 40, 90, 185, (.70, .80, .85), (.055, .05, .06), 3, 1010); y_ = serit(s0, *A1)[2]; A2 = (T2, XS, y_ - 18, 270 if len(T2) < 6 else 230, (.035, .03, .60), (.90, .95, .97), 14, 1070)
    for ad, q in (('t1', A1), ('t2', A2)):
        k0, k1 = serit(s0, *q)[0].clip(0, 1), serit(s1, *q)[0].clip(0, 1); al_ = (1 - (k1 - k0).mean(2)).clip(0, 1); r_ = np.where(al_[..., None] > .01, k0 / np.maximum(al_, .01)[..., None], 0).clip(0, 1)
        cv2.imwrite(f'{K_}/{ad}.png', (np.dstack([r_, al_]) * 255).astype(np.uint8)[20:620, 1380:2560])
    sys.exit()
c, x1, y1 = serit(c, T1, XS + 40, 90, 185, (.70, .80, .85), (.055, .05, .06), 3, 1010)
c, x2, y2 = serit(c, T2, XS, y1 - 18, 270 if len(T2) < 6 else 230, (.035, .03, .60), (.90, .95, .97), 14, 1070)
# --- ok: şeritten çıkan fırça darbesi, siyah kenar
bx = min(x2 - 190, 2060); p0, p1, p2 = np.array([bx, y2 - 30.]), np.array([bx + 40, oy - 30.]), np.array([ox + 175, oy + 6.])
tt = np.linspace(0, 1, 160)[:, None]; e = (1 - tt) ** 2 * p0 + 2 * tt * (1 - tt) * p1 + tt ** 2 * p2; tg = np.gradient(e, axis=0); tg /= np.linalg.norm(tg, axis=1)[:, None]; nr = np.stack([-tg[:, 1], tg[:, 0]], 1); g = 30 + 26 * tt
g2 = g + np.interp(np.arange(160), np.linspace(0, 160, 40), rng.normal(0, 1.6, 40))[:, None]; sp = np.concatenate([e + nr * g2, (e - nr * g)[::-1]])
yn = np.array([ox, oy]) - e[-1]; yn /= np.linalg.norm(yn); dk = np.array([-yn[1], yn[0]]); u = e[-1]; bas = np.array([[ox, oy], u + dk * 142 - yn * 42, u + dk * 40 + yn * 6, u - dk * 40 + yn * 6, u - dk * 142 - yn * 42])
ok = np.zeros((H, W), np.float32); [cv2.fillPoly(ok, [np.int32(p * 8)], 1, cv2.LINE_AA, 3) for p in (sp, bas)]
serm = don(np.float32((X > XS) & (X < x2) & (Y > 90) & (Y < y2 + 4))); ok = ok * (1 - serm)
ok = cv2.morphologyEx(ok, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31)))
kn = cv2.dilate(ok, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19))) * (1 - serm); go = blur(np.roll(kn, (16, 10), (0, 1)), 14); c = c * (1 - .7 * go * (1 - serm))[..., None]
c = c * (1 - kn[..., None]) + .02 * kn[..., None]; kir = np.array([.03, .025, .74], np.float32) * (.78 + .34 * lek + .22 * (doku - .5) + .05 * lif)[..., None]
isk = blur(ok, 9); kir = kir * (.72 + .42 * np.clip(isk * 1.2 - .1, 0, 1))[..., None]; c = c * (1 - ok[..., None]) + kir.clip(0, 1) * ok[..., None]
c += rng.normal(0, .012, (H, W, 1)); cv2.imwrite(OUT, (np.clip(c, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
