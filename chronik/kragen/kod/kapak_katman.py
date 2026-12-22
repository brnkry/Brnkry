# Kapak katmanları: adam (siyah beyaz, yalnızca armalar renkli) + koyu mavi gerçek arka plan. 2560x1440.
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
gf, ga, _ = adam('gf', (-17, 5)); fw, fa, _ = adam('man', (-26, 6))
# A Gefreiter tek; B ikisi; C Feldwebel tek
s = 1.86; bitir(koy(zemin('gf', (640, 1625), (.36, .35)), gf, ga, s, 880 - 855 * s, 1420 - 1352 * s), 'A')
s = 1.36; c = zemin('man', (640, 1625), (.5, .3), .55); c = koy(c, gf, ga, s, 540 - 855 * s, 210 - 487 * s); s = 1.12; bitir(koy(c, fw, fa, s, 1985 - 765 * s, 150 - 612 * s), 'B')
s = 1.42; bitir(koy(zemin('man', (640, 1625), (.36, .35)), fw, fa, s, 880 - 765 * s, -20 - 612 * s), 'C')
