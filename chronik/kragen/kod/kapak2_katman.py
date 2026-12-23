# Kapak katmanları, kendi üslubumuz (yarım yüz, karanlık yaka, şerit gözler, rütbe okuma): adam (siyah beyaz, yalnızca armalar renkli) + koyu mavi gerçek arka plan. 2560x1440.
import cv2, numpy as np, sys
A, O = sys.argv[1], sys.argv[2]; W, H = 2560, 1440
def adam(n, acc):
    a = cv2.imread(f'{A}/{n}.png', -1); m = cv2.imread(f'{A}/{n}_mask.png')
    rgb = a[..., :3].astype(np.float32); al = a[..., 3].copy()
    if n == 'gf': al[840:1010, 600:745] = cv2.morphologyEx(al, cv2.MORPH_OPEN, cv2.getStructuringElement(2, (41, 41)))[840:1010, 600:745]   # kulak altı maske artığı
    al = cv2.GaussianBlur(cv2.erode(al, np.ones((5, 5))), (0, 0), 1.6).astype(np.float32) / 255
    g = cv2.cvtColor(a[..., :3], cv2.COLOR_BGR2GRAY)
    g = cv2.GaussianBlur(g, (0, 0), 1.5)
    g = cv2.createCLAHE(1.5, (4, 4)).apply(g).astype(np.float32) / 255
    g = np.clip(g + .6 * (g - cv2.GaussianBlur(g, (0, 0), 4)), 0, 1)
    g = np.clip((g - .07) / .84, 0, 1) ** .98
    bw = np.dstack([g * 1.0, g * .965, g * .93])
    lab = cv2.cvtColor(np.clip(rgb / 255, 0, 1), cv2.COLOR_BGR2LAB)
    L = lab[..., 0]; Lb = cv2.GaussianBlur(L, (0, 0), 14)
    N = np.clip(Lb + (L - Lb) * 1.9 + 6, 0, 100)
    hi = np.clip((L - Lb + 3) / 12, 0, 1)                      # şerit (açık) / zemin (koyu)
    ga_, gb_ = acc; lab[..., 0] = np.clip(N * (1 - hi) * .8 + N * hi * 1.1, 0, 97)
    lab[..., 1] = ga_ * (1 - hi) - 1 * hi; lab[..., 2] = gb_ * (1 - hi) + 7 * hi   # zemin koyu yeşil, şerit gümüş beyazı (sarı değil: sarı = süvari)
    col = np.clip(cv2.cvtColor(lab, cv2.COLOR_LAB2BGR), 0, 1)
    k = cv2.GaussianBlur((m.max(2) > 100).astype(np.float32), (0, 0), 2)[..., None]
    return bw * (1 - k) + col * k, al, k[..., 0]
def zemin(n, y, light=(.5, .35), up=.5):
    b = cv2.imread(f'{A}/{n}_bg.png', 0).astype(np.float32) / 255
    c = b[y[0]:y[1]]; c = cv2.resize(cv2.GaussianBlur(c, (0, 0), 5), (W, H))
    c = np.clip((c - .1) / .8, 0, 1) ** 1.5
    X, Y = np.meshgrid(np.linspace(0, 1, W), np.linspace(0, 1, H))
    v = np.exp(-(((X - light[0]) / .42) ** 2 + ((Y - light[1]) / .55) ** 2))
    c = c * (.17 + up * .82 * v)
    return np.dstack([c * 1.08, c * .93, c * .80])
def koy(can, p, al, s, x, y, k=None, sh=.55):
    """p kaynağının (0,0) noktasını (x,y) konumuna, s ölçeğiyle koyar; arkasına yumuşak gölge"""
    M = np.float32([[s, 0, x], [0, s, y]]); f = cv2.INTER_LANCZOS4
    pp = cv2.warpAffine(p.astype(np.float32), M, (W, H), flags=f, borderMode=cv2.BORDER_REPLICATE); aa = np.clip(cv2.warpAffine(al, M, (W, H), flags=cv2.INTER_LINEAR), 0, 1)
    can = can * (1 - sh * cv2.GaussianBlur(aa, (0, 0), 38)[..., None]); aa = aa[..., None]
    return np.clip(can * (1 - aa) + pp * aa, 0, 1)
def bitir(c, name):
    X, Y = np.meshgrid(np.linspace(-1, 1, W), np.linspace(-1, 1, H)); v = 1 - .42 * np.clip((X ** 2 + Y ** 2) - .55, 0, 1.4)
    c = c * v[..., None]; c += np.random.default_rng(3).normal(0, .012, (H, W, 1))
    cv2.imwrite(f'{O}/{name}.png', (np.clip(c, 0, 1) * 255).astype(np.uint8))

gf, ga, gk = adam('gf', (-17, 5)); fw, fa, fk = adam('man', (-26, 6))
def yer(p, s, rot, src, dst):
    """src noktası dst konumuna gelir; s ölçek, rot derece"""
    r = np.deg2rad(rot); c, q = s * np.cos(r), s * np.sin(r)
    M = np.float32([[c, -q, dst[0] - c * src[0] + q * src[1]], [q, c, dst[1] - q * src[0] - c * src[1]]])
    return cv2.warpAffine(p.astype(np.float32), M, (W, H), flags=cv2.INTER_LANCZOS4 if p.ndim == 3 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if p.ndim == 3 else cv2.BORDER_CONSTANT)
def kat(can, p, a, sh=.5):
    a = np.clip(a, 0, 1); can = can * (1 - sh * cv2.GaussianBlur(a, (0, 0), 38)[..., None]); return np.clip(can * (1 - a[..., None]) + p * a[..., None], 0, 1)
X, Y = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def isik(cx, cy, rx, ry): return np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2))
def parla(c, k, g=.55):   # armadan buz mavisi ışık
    b = cv2.GaussianBlur(k, (0, 0), 46); b2 = cv2.GaussianBlur(k, (0, 0), 120)
    return np.clip(c + (b * g + b2 * g)[..., None] * np.array([.62, .47, .33], np.float32), 0, 1)
GE, FE = (855, 845), (740, 1048)   # göz ortaları
will = sys.argv[3] if len(sys.argv) > 3 else 'N1N2N3N4'
if 'N1' in will:   # 1 tek yüz, iki rütbe
    s = 1.78; e = (1280, 560); bg = zemin('man', (640, 1625), (.5, .34), .5)
    cx = 1280
    L = kat(bg, yer(gf, s, 0, GE, e), yer(ga, s, 0, GE, e)); R = kat(bg, yer(fw, s * .834, 6, FE, e), yer(fa, s * .834, 6, FE, e))
    R = R * np.array([1.0, .97, .95]); m = (X >= cx).astype(np.float32)[..., None]
    kk = np.where(m[..., 0] > 0, yer(fk, s * .834, 6, FE, e), yer(gk, s, 0, GE, e))
    c = parla(L * (1 - m) + R * m, kk, .22); d = np.abs(X - cx); c = c + ((d < 3) * .9 + np.exp(-d / 16) * .28)[..., None] * np.array([1., .86, .72], np.float32)
    bitir(c, 'N1')
if 'N2' in will:   # 2 karanlıktan: yüz gölgede, yaka ışıkta
    s = 2.12; e = (900, 420); p = yer(gf, s, 0, GE, e); a = yer(ga, s, 0, GE, e); k = yer(gk, s, 0, GE, e)
    l = .10 + 1.0 * isik(900, 430, 430, 190) + .34 * isik(1000, 700, 380, 420) + .85 * isik(1180, 1330, 420, 330) + .35 * isik(640, 1340, 300, 260); l = np.clip(l, 0, 1.05)
    p = p * (l * (1 - k) + k * (.35 + .75 * l))[..., None]
    bitir(parla(kat(zemin('gf', (640, 1625), (.62, .5), .22) * .7, p, a, .3), k * np.clip(l, 0, 1), .45), 'N2')
if 'N3' in will:   # 3 iki şerit, iki bakış
    g = np.random.default_rng(5).normal(0, 1, (H, W)).astype(np.float32); f = cv2.GaussianBlur(g, (0, 0), 2.2) * 2.2 + cv2.GaussianBlur(g, (0, 0), 9, sigmaY=3) * 4
    kum = np.dstack([.10 + .025 * f, .165 + .04 * f, .055 + .02 * f]) * (.45 + .75 * isik(1100, 640, 1300, 800))[..., None]; can = np.clip(kum, 0, 1).astype(np.float32)
    def serit(can, box, p):
        x0, y0, x1, y1 = box; r = 26
        d = np.zeros((H, W), np.float32); cv2.rectangle(d, (x0, y0), (x1, y1), 1, -1); d = cv2.GaussianBlur(d, (0, 0), 3)
        can = can * (1 - .75 * cv2.GaussianBlur(np.roll(d, (16, 8), (0, 1)), (0, 0), 20)[..., None])
        dok = .74 + .10 * np.sin((X + Y) * .55) * np.sin((X - Y) * .55) + .035 * g; kenar = np.dstack([dok * .97, dok, dok * 1.0])
        can = can * (1 - d[..., None]) + kenar * d[..., None]
        b = 34; i = np.zeros((H, W), np.float32); cv2.rectangle(i, (x0 + b, y0 + b), (x1 - b, y1 - b), 1, -1); i = cv2.GaussianBlur(i, (0, 0), 1.2)
        ic = 1 - .5 * np.clip(cv2.GaussianBlur(1 - i, (0, 0), 16), 0, 1)
        return can * (1 - i[..., None]) + p * ic[..., None] * i[..., None]
    s = 3.5; bg3 = np.ones((H, W, 3), np.float32) * np.array([.42, .36, .31], np.float32)
    b1, b2 = (90, 120, 1620, 640), (90, 780, 1620, 1300)
    p1 = kat(bg3, yer(gf, s, 0, GE, (855, 385)), yer(ga, s, 0, GE, (855, 385))); p2 = kat(bg3, yer(fw, s * 1.0, 6, FE, (855, 1045)), yer(fa, s * 1.0, 6, FE, (855, 1045)))
    c = serit(serit(can, b1, p1), b2, p2); M = cv2.getRotationMatrix2D((855, 710), 4, 1.04)
    bitir(cv2.warpAffine(c, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT), 'N3')
if 'N4' in will:   # 4 rütbeyi oku
    s = 1.5; e = (980, 545); p = yer(fw, s, 3, FE, e); a = yer(fa, s, 3, FE, e); k = yer(fk, s, 3, FE, e)
    l = .62 + .42 * isik(980, 560, 520, 420) + .3 * isik(980, 1250, 900, 260)
    bitir(parla(kat(zemin('man', (640, 1625), (.38, .34), .5), p * np.clip(l, 0, 1.08)[..., None], a), k, .22), 'N4')
