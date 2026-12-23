# 3D yazı katmanını kapağa oturtur: siyah kenar, düşen gölge, kırmızı yansıma, parlama. python3 kapak3d_birlestir.py KATMAN.png YAZI.png OUT.jpg
import cv2, numpy as np, sys
c = cv2.imread(sys.argv[1]).astype(np.float32) / 255; y = cv2.imread(sys.argv[2], -1).astype(np.float32) / 255; H, W = c.shape[:2]; rng = np.random.default_rng(3)
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s); kay = lambda a, x, yy: cv2.warpAffine(a, np.float32([[1, 0, x], [0, 1, yy]]), (W, H))
a = y[..., 3]; P = y[..., :3]; P = np.clip(P + .45 * (P - cv2.GaussianBlur(P, (0, 0), 2.0)), 0, 1)                                                   # canvas PNG: düz alfa
X, Yy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
c *= (1 - .28 * np.clip((X - 1250) / 500, 0, 1) * np.clip((1250 - Yy) / 300, 0, 1))[..., None]      # yazının arkası biraz koyu
c *= (1 - np.clip(.62 * blur(kay(a, 26, 40), 26) + .55 * blur(kay(a, 10, 16), 9), 0, .92))[..., None]
kirm = a * np.clip((P[..., 2] - P[..., 1]) * 2.2, 0, 1); c += (blur(kirm, 70) * .20)[..., None] * np.array([.04, .06, 1.0], np.float32)
ken = blur(cv2.dilate(a, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))), 1.0); c = c * (1 - ken[..., None]) + np.array([.030, .025, .022], np.float32) * ken[..., None]
c = c * (1 - a[..., None]) + P * a[..., None]
pr = np.clip(P.max(2) - .86, 0, 1) * a; c += (blur(pr, 22) * .55)[..., None] * np.array([1.0, .97, .94], np.float32)
# ön duman: yazının alt kısmına ve oka hafifçe karışır
o = np.zeros((H, W), np.float32)
for i in range(6): o += cv2.resize(rng.normal(0, 1, (int(3 * 2 ** i) + 2, int(4 * 2 ** i) + 2)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC) * .55 ** i
o = np.clip((o - o.mean()) / o.std() * .5 + .25, 0, 1) * np.clip((X - 1250) / 300, 0, 1) * (.35 + .65 * np.clip((Yy - 250) / 700, 0, 1)); c = c * (1 - .20 * o)[..., None] + (.20 * o * .42)[..., None] * np.array([1.03, 1, .96], np.float32)
c += rng.normal(0, .007, (H, W, 1)); cv2.imwrite(sys.argv[3], (np.clip(c, 0, 1) * 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 90])
