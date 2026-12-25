"""Filmin bütün görselleri -> KG/img. Portre: kaydedilmiş renkli hâl + okunur kurukafalar; maskeler (parçalar kendi renginde parlasın)."""
import cv2, numpy as np, glob, os
KG = os.environ['KG']; I = KG + '/img/'; D = os.path.dirname(os.path.abspath(__file__)) + '/../../'; G = D + 'gorsel/'; A = KG + '/../ars/'; K = KG + '/../kap/kd/'
def yaz(n, im, mx=2600):
    k = min(1, mx / max(im.shape[:2])); im = cv2.resize(im, None, fx=k, fy=k, interpolation=cv2.INTER_AREA) if k < 1 else im; cv2.imwrite(I + n, im, [1, 95])
g = lambda p: cv2.imread(glob.glob(p)[0])
blur = lambda a, s: cv2.GaussianBlur(a, (0, 0), s)
import yama; yama.main()
# --- portre
f = cv2.imread(K + 'p08.png').astype('f4') / 255
for x0, y0, x1, y1 in ((350, 1970, 474, 2082), (1412, 1970, 1546, 2072)):   # okunmayan beyaz leke yerine kumaş
    z = np.zeros(f.shape[:2], 'u1'); cv2.ellipse(z, ((x0 + x1) // 2, (y0 + y1) // 2), ((x1 - x0) // 2, (y1 - y0) // 2), 0, 0, 360, 255, -1); u = cv2.inpaint((f * 255).clip(0, 255).astype('u1'), z, 5, cv2.INPAINT_TELEA).astype('f4') / 255; r = blur(np.random.default_rng(2).normal(0, 1, f.shape[:2]).astype('f4'), 1.5)[..., None] * .012; z = blur(z.astype('f4') / 255, 4)[..., None]; f = f * (1 - z) + (u + r) * z
KM = np.zeros(f.shape[:2], 'f4'); H, W = f.shape[:2]
for x0_, x1_ in ((270, 545), (1375, 1585)):   # eski lekenin silinmesinden kalan gri izler: biye yine kendi pembesinde
    r_ = f[1900:2210, x0_:x1_]; l_ = r_.mean(2); p_ = (r_[..., 2] - r_[..., 1] > .16) & (l_ > .3); c_ = np.median(r_[p_] / l_[p_][:, None], 0); m_ = np.clip((l_ - .27) / .10, 0, 1)[..., None]; r_[:] = r_ * (1 - m_) + l_[..., None] * c_ * m_
# Gerçek yama çiftinden, eğimleri aynen (ikisi ayna gibi zıt eğik). Boyuna bakan köşesi sivri olan yama fotoğrafta sağda durur, adamın sağ yakasına (bizde sol) aittir.
for yan, cx, cy in (('r', 410, 2036), ('l', 1483, 2014)):
    k = cv2.imread(K + '../../ciz/rozet_%s.png' % yan, -1).astype('f4') / 255; k[..., :3] *= k[..., 3:]; y_, x_ = np.nonzero(k[..., 3] > .5); o_, u_ = np.float64((x_.min(), y_.min())), np.float64((x_.max(), y_.max())); qx, qy = 108 / (u_[0] - o_[0]), 97 / (u_[1] - o_[1]); P_ = np.float64([[qx, 0, cx - qx * (o_[0] + u_[0]) / 2], [0, qy, cy - qy * (o_[1] + u_[1]) / 2], [0, 0, 1]])
    q = cv2.warpPerspective(blur(k, 6.), P_, (W, H), flags=1); a = q[..., 3]; s = q[..., :3] / np.maximum(a, .02)[..., None]
    l = np.clip((s.mean(2, keepdims=True) - .05) * 1.12, 0, 1) ** .92; s = l * np.float32([.90, .92, .94]); f = f * (1 - .75 * blur(np.roll(a, (4, 3), (0, 1)), 3.5))[..., None]; f = f * (1 - a[..., None]) + s * a[..., None]; KM = np.maximum(KM, a)
yaz('p08.jpg', (f * 255).clip(0, 255).astype('u1'), 3192)
sil = cv2.imread(K + 'p08.png', -1)[..., 3].astype('f4') / 255; L = f.mean(2)
def pol(P, y=2.): m = np.zeros((H, W), 'u1'); cv2.fillPoly(m, [np.round(np.float32(P) * 1.33 * 16).astype('i4')], 255, 16, 4); return blur(m.astype('f4') / 255, y)
hemd = pol([(505, 1215), (520, 1165), (540, 1160), (560, 1250), (640, 1360), (720, 1415), (800, 1420), (900, 1345), (950, 1300), (965, 1310), (880, 1480), (830, 1600), (690, 1770), (640, 1760), (560, 1610), (490, 1360)])
schlips = pol([(690, 1420), (800, 1420), (815, 1470), (800, 1600), (700, 1800), (655, 1762), (700, 1640), (712, 1590), (665, 1490)], 1.5); hemd = np.clip(hemd - schlips, 0, 1)
muetze = pol([(425, 490), (520, 380), (585, 320), (700, 275), (880, 250), (945, 285), (1005, 340), (1015, 400), (1075, 560), (1060, 590), (930, 650), (700, 695), (520, 745), (440, 795), (432, 700), (430, 560)]) * sil
unten = np.zeros((H, W), 'f4'); unten[int(1150 * 1.33):] = 1; haut = pol([(520, 1050), (1000, 1050), (1030, 1225), (960, 1305), (800, 1420), (720, 1415), (640, 1360), (555, 1240)]); jacke = np.clip(sil * unten - hemd - schlips - haut, 0, 1)
adler = pol([(85, 2020), (285, 2100), (285, 2240), (85, 2240)], 6) * np.clip((L - .42) / .25, 0, 1)
rosa = cv2.imread(K + 'rosa08.png', 0).astype('f4') / 255; rosa[:int(H * .45)] = 0; rosa = np.clip(blur(rosa, 1.2) * 1.8, 0, 1)
np.savez_compressed(I + 'mask08.npz', **{n: (cv2.resize(m, (W // 2, H // 2), interpolation=3) * 255).clip(0, 255).astype('u1') for n, m in dict(kopf=KM, hemd=hemd, schlips=schlips, muetze=muetze, jacke=jacke, adler=adler, rosa=rosa).items()})
# --- fotoğraflar
yaz('f01.jpg', cv2.resize(g(G + '01_*'), None, fx=1.6, fy=1.6, interpolation=4)); yaz('f02.jpg', cv2.resize(g(G + '02_*'), None, fx=1.6, fy=1.6, interpolation=4))
for n in (3, 4, 5, 6, 7, 9, 12, 13, 14, 15): yaz(f'f{n:02d}.jpg', g(A + f'{n:02d}_*'))
i = g(A + '10_*'); h, w = i.shape[:2]; yaz('f10.jpg', i[:int(.90 * h)])
i = g(A + '11_*'); h, w = i.shape[:2]; yaz('f11.jpg', i[int(.16 * h):int(.985 * h), int(.02 * w):int(.97 * w)])
i = g(G + '16_*'); h, w = i.shape[:2]; yaz('f16.jpg', cv2.resize(i[int(.03 * h):int(.965 * h), int(.03 * w):int(.965 * w)], None, fx=1.6, fy=1.6, interpolation=4))
for n, p in dict(r_desk='Blank_paper*', r_innen='Crewman*', r_oel='Engine_oil*', r_rad='Mechanic*', r_kopf='Metal_skull*', r_muetze='Military_cap*').items(): yaz(n + '.jpg', g(A + p), 2688)
i = cv2.imread(I + 'r_innen.jpg'); h, w = i.shape[:2]; yaz('r_innen2.jpg', i[int(.0 * h):h, int(.415 * w):w])
# --- belgeler
for n, p in dict(b34t='AHM_1934_Blatt7*', b34='AHM_1934_S23*', b35='AHM_1935*', b40m='AHM_1940_S175*', b41='AHM_1941*', b43='AHM_1943*').items(): i = g(G + 'belge/' + p); k = 2600 / i.shape[0]; yaz(n + '.jpg', cv2.resize(i, None, fx=k, fy=k, interpolation=4 if k > 1 else 3))
yaz('b45.jpg', cv2.imread(KG + '/../kur/tm/orig.jpg'))
# --- yaka makrosu: görseldeki uydurma kurukafa silinir, gerçek ölçülü rozet oturur
o = cv2.imread(I + 'r_kopf.jpg'); h, w = o.shape[:2]; z = np.zeros((h, w), 'u1'); z[395:1215, 915:1745] = 255; q = cv2.imread(K + 'schaedel.png', -1)[..., 3]; m = np.zeros((h, w), 'u1'); m[410:410 + q.shape[0], 930:930 + q.shape[1]] = q; m = cv2.dilate((m > 8).astype('u1') * 255, np.ones((45, 45))); lo = cv2.resize(cv2.inpaint(cv2.resize(o, (w // 8, h // 8), interpolation=3), cv2.resize(m, (w // 8, h // 8), interpolation=0), 9, cv2.INPAINT_TELEA), (w, h), interpolation=2).astype('f4'); lo = blur(lo, 10)
hi = o.astype('f4') - blur(o.astype('f4'), 14); ku = np.repeat(hi[1190:1330, 1330:1570].mean(2, keepdims=True), 3, 2); ku = np.vstack([np.hstack([ku, ku[:, ::-1]] * 7), np.hstack([ku[::-1], ku[::-1, ::-1]] * 7)] * 6)[:h, :w]; m = blur(m.astype('f4') / 255, 9)[..., None]; o = o * (1 - m) + (lo + ku) * m
pm = np.zeros((h, w), 'u1'); cv2.fillPoly(pm, [np.int32([(1262, 100), (1932, 540), (1566, 1415), (800, 968)])], 255, 16); pm = (blur(pm.astype('f4') / 255, 22) > .5).astype('u1'); e = np.abs(cv2.distanceTransform(pm, 2, 5) - cv2.distanceTransform(1 - pm, 2, 5)); X, Y = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4'))
q = np.clip((15 - e) / 2.5, 0, 1); ro = np.sqrt(np.clip(1 - (e / 15.5) ** 2, .04, 1)); isi = np.clip(blur(o.mean(2), 60) / 30, .35, 1.25); kord = (.80 + .14 * np.sin((X * .8 + Y) * .62) + .05 * np.random.default_rng(1).normal(0, 1, (h, w))) * ro * isi; o = o * (1 - .5 * blur(np.clip((22 - e) / 8, 0, 1), 6))[..., None]; o = o * (1 - q[..., None]) + (np.float32((104, 96, 176)) * .95) * kord[..., None] * q[..., None]
b = cv2.imread(I + 'b_kopf.png', -1).astype('f4'); n = 700; T = cv2.getRotationMatrix2D((575, 575), -23, n / 1150); T[:, 2] += np.float32((1384 - 575, 748 - 575)); b = cv2.warpAffine(blur(b, .8), T, (w, h), flags=2); a = b[..., 3:] / 255; o = o * (1 - .82 * blur(np.roll(a[..., 0], (20, 20), (0, 1)), 15))[..., None]; o = o * (1 - a) + b[..., :3].clip(0, 255) * a; cv2.imwrite(I + 'r_kopf.jpg', o.clip(0, 255).astype('u1'), [1, 95])
