# Kapak 3: Feldwebel kendi siperinde, ufukta gerçek duman; armalar Boran'ın renkli fotoğrafından. python3 kapak3_katman.py ASSET GORSEL OUT W1|W2
import cv2, numpy as np, sys
A, G, O, MOD = sys.argv[1:5]; W, H = 2560, 1440; rng = np.random.default_rng(5)
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
hd = cv2.imread(f'{G}/renk/feldwebel_hd_sb.jpg', 0).astype(np.float32) / 255
col = cv2.imread(f'{G}/kapak/feldwebel_farbe.jpg').astype(np.float32) / 255
def temiz(im):                                   # yüzdeki toz noktaları
    gu = cv2.cvtColor((im * 255).astype(np.uint8), cv2.COLOR_BGR2GRAY) if im.ndim == 3 else (im * 255).astype(np.uint8)
    t = (np.abs(gu.astype(np.int16) - cv2.medianBlur(gu, 13)) > 34).astype(np.uint8); y = np.zeros_like(t); y[1175:1420, 640:985] = 1
    n_, lb_, st, _ = cv2.connectedComponentsWithStats(t * y); t = np.isin(lb_, [i for i in range(1, n_) if st[i, 4] < 160]).astype(np.uint8)
    return cv2.inpaint((im * 255).astype(np.uint8), cv2.dilate(t, np.ones((5, 5), np.uint8)), 5, cv2.INPAINT_TELEA).astype(np.float32) / 255
tam = lambda im: cv2.copyMakeBorder(im, 0, 2336 - im.shape[0], 0, 0, cv2.BORDER_REPLICATE)            # dosyalar göğüs hizasında kesik
hd, col = tam(temiz(hd)), tam(temiz(col))
al = cv2.imread(f'{A}/man.png', -1)[..., 3]; al = blur(cv2.erode(al, np.ones((5, 5))).astype(np.float32) / 255, 1.3)
m = cv2.imread(f'{A}/man_mask.png'); k = blur((m[..., 1:].max(2) > 100).astype(np.float32), 1.8)
# renk senin fotoğrafından, ışık HD siyah beyazdan
lab = cv2.cvtColor(col, cv2.COLOR_BGR2LAB); L = lab[..., 0] / 100
hl = cv2.cvtColor(cv2.merge([hd] * 3), cv2.COLOR_BGR2LAB)[..., 0] / 100
hl = np.clip((hl - hl[al > .5].mean()) / hl[al > .5].std() * L[al > .5].std() + L[al > .5].mean(), 0, 1)
L1 = .6 * L + .4 * hl; L1 = np.clip(L1 + .30 * (L1 - blur(L1, 28)), 0, 1)
sat = (.80 if MOD == 'W2' else 0.0)
def lb(L, a, b): return np.clip(cv2.cvtColor(np.dstack([L * 100, a, b]).astype(np.float32), cv2.COLOR_LAB2BGR), 0, 1)
man = lb(np.clip((L1 - .04) * 1.12, 0, 1), lab[..., 1] * sat, lab[..., 2] * sat)
La = np.clip(.5 + (L - .5) * 1.25 + .17, 0, 1); arma = lb(La, lab[..., 1] * 3.3, lab[..., 2] * 1.0)
man = man * (1 - k[..., None]) + arma * k[..., None]
# zemin: aynı fotoğrafın siperi ve ufku
s, dx, dy = 1.42, 880 - 765 * 1.42, -28 - 612 * 1.42; M = np.float32([[s, 0, dx], [0, s, dy]])
f = lb(L, lab[..., 1] * sat, lab[..., 2] * sat); f[1400:, 1575:] = f[1400:, 1575 - 177:1575][:, ::-1]                    # sağdaki kişi yerine siper toprağı
bz = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
a = np.clip(cv2.warpAffine(al, M, (W, H)), 0, 1); P = np.clip(cv2.warpAffine(man, M, (W, H), flags=cv2.INTER_LANCZOS4), 0, 1); ks = np.clip(cv2.warpAffine(k, M, (W, H)), 0, 1)
for q in ([(1205, 930), (1232, 985), (1262, 1012), (1310, 1030), (1378, 1046), (1445, 1038), (1445, 930)], [(470, 1080), (510, 1066), (588, 1030), (600, 960), (470, 960)]):
    t = np.zeros((H, W), np.float32); cv2.fillPoly(t, [np.int32(q)], 1); a = a * (1 - blur(t, 2.5))
wa = blur(1 - cv2.dilate((a > .02).astype(np.uint8), np.ones((25, 25))).astype(np.float32), 14)[..., None] + 1e-3; bz = blur(bz * wa, 5) / blur(wa, 5)[..., None]
# gerçek duman sütunu (San Pietro 1943, US Army Signal Corps, gemeinfrei)
d = cv2.cvtColor(cv2.imread(f'{G}/kapak/san_pietro_rauchsaeule.png'), cv2.COLOR_BGR2GRAY)[0:172, 150:300].astype(np.float32); sky = np.percentile(d, 85)
da = np.clip((sky - 12 - blur(d, .8)) / (sky - 62), 0, 1); yy, xx = np.mgrid[0:172, 0:150]; da *= np.clip((150 - xx) / 14, 0, 1) * np.clip(xx / 10, 0, 1) * np.clip((165 - yy) / 40, 0, 1)
def duman(bg, cx, by, sc, op, ton, flip=False, b=3):
    t, v = (da[:, ::-1], d[:, ::-1]) if flip else (da, d); T = np.float32([[sc, 0, cx - 75 * sc], [0, sc, by - 150 * sc]])
    t = blur(cv2.warpAffine(t, T, (W, H), flags=cv2.INTER_CUBIC), b); v = blur(cv2.warpAffine(v, T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE), b)
    v = np.clip((v - 40) / 90, 0, 1); c = (ton * (.55 + 1.3 * v))[..., None] * np.array([1.05, 1.0, .97], np.float32)
    q = np.clip(t * op, 0, 1)[..., None]; return bg * (1 - q) + c * q
def bulut(sx, sy, seed):
    r = np.random.default_rng(seed); o = np.zeros((H, W), np.float32)
    for i in range(6):
        n = r.normal(0, 1, (int(H / sy * 2 ** i) + 3, int(W / sx * 2 ** i) + 3)).astype(np.float32); o += cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC) * .56 ** i
    return (o - o.min()) / (o.max() - o.min())
gok = np.clip((1080 - Y) / 160, 0, 1); hz = np.clip(1 - np.abs(Y - 960) / 520, 0, 1)
n = bulut(900, 420, 3); bg = bz * (.62 + .10 * hz)[..., None]                                   # kapalı, isli gökyüzü
bg = bg * (1 - (gok * np.clip((n - .36) * 1.9, 0, .62) * np.clip(1.15 - Y / 1250, .3, 1)))[..., None]
bg = duman(bg, 2290, 1085, 6.4, .94, .13, False, 4); bg = duman(bg, 110, 1100, 8.6, .86, .16, True, 5)
# sağda savaş alanı: çıplak ağaçlar ve toprak (aynı film, kişisiz kesit)
fz = cv2.fastNlMeansDenoising(cv2.cvtColor(cv2.imread(f'{G}/kapak/san_pietro_feld.png'), cv2.COLOR_BGR2GRAY)[6:178, 300:632], None, 5, 5, 15)
Z = 3.35; T = np.float32([[Z, 0, W - 332 * Z], [0, Z, 1085 - 76 * Z]]); fz = blur(cv2.warpAffine(fz.astype(np.float32), T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT), 2.2) / 255
sag = 1 / (1 + np.exp(np.clip(-(X - 1640) / 45, -50, 50))); alt = 1 / (1 + np.exp(np.clip(-(Y - 1080) / 7, -50, 50))); toprak = np.dstack([fz * 1.05 * v for v in ((1, 1, 1) if MOD == 'W1' else (.80, .95, 1.06))])
oran = np.clip(fz / (blur(fz, 40) + .02), .25, 1.05) ** 1.6; ust = np.clip((Y - 880) / 60, 0, 1) * (1 - alt) * sag
ufuk = blur(bg[..., 0], 1)[..., None] * 0 + np.where(Y[..., None] > 905, bg[900:905].mean(0)[None] * .85 + .02, bg)
q = (np.clip((Y - 890) / 40, 0, 1) * sag)[..., None]; bg = bg * (1 - q) + blur(ufuk.astype(np.float32), 6) * q
bg = bg * (1 - ust + ust * oran)[..., None]; q = (alt * sag)[..., None]; bg = bg * (1 - q) + toprak * q
pus = np.clip(1 - np.abs(Y - 1030) / 150, 0, 1) * (.35 + .65 * bulut(700, 160, 9)); bg = bg * (1 - .38 * pus)[..., None] + (.38 * pus * .46)[..., None]
bg = bg * (1 - .45 * np.clip((Y - 1040) / 300, 0, 1))[..., None]
bg = bg * (1 - .30 * blur(a, 60))[..., None]
c = bg * (1 - a[..., None]) + P * a[..., None]
r = ((X / W * 2 - 1) ** 2 + (Y / H * 2 - 1) ** 2); c = c * (1 - .30 * np.clip(r - .75, 0, 1.25) * (1 - ks))[..., None] + rng.normal(0, .010, (H, W, 1))
cv2.imwrite(f'{O}/{MOD}.png', (np.clip(c, 0, 1) * 255).astype(np.uint8))
