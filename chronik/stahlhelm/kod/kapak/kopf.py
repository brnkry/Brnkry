# Siyah zeminde kaybolan ense ve saç: elle ölçülen kafa çizgisi maskeye eklenir (13m.png -> 13k.png, 15m.png -> 15k.png)
import cv2, numpy as np
P = {'13': [[(150, 822), (200, 832), (300, 845), (440, 838), (456, 856), (463, 890), (470, 940), (490, 980), (508, 1020), (520, 1060), (528, 1100), (533, 1150), (533, 1200), (529, 1260), (521, 1310), (620, 1310), (760, 1000), (760, 770), (400, 795)]],
     '15': [[(383, 1140), (386, 1190), (397, 1240), (409, 1300), (418, 1350), (424, 1400), (419, 1440), (412, 1462), (600, 1462), (600, 1140)], [(420, 1430), (385, 1433), (365, 1445), (352, 1468), (343, 1498), (430, 1500)]]}
for k in P:
    p = cv2.imread(f'{k}m.png', -1); a = p[..., 3].astype('f4') / 255; m = np.zeros_like(a); [cv2.fillPoly(m, [np.int32(w)], 1.) for w in P[k]]
    a = np.maximum(a, np.clip((cv2.GaussianBlur(m, (0, 0), 2.2) - .3) / .5, 0, 1)); g = cv2.GaussianBlur(m, (0, 0), 14)[..., None]; im = p[..., :3].astype('f4') / 255; im = im * (1 - g) + im ** .80 * g
    cv2.imwrite(f'{k}k.png', np.dstack([(im * 255).clip(0, 255).astype('u1'), (a * 255).astype('u1')]))
