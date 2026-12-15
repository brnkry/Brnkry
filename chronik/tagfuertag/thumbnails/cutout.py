# Kolorierte Fotos (grauer Hintergrund) freistellen: Hintergrund = mit dem Rand verbundene Fläche nahe der Grundfarbe.
# python3 cutout.py IN.png OUT.png [halo]   (halo: auch hellgrauen Saum entfernen)
import sys, numpy as np, cv2
from scipy import ndimage
a = cv2.cvtColor(cv2.imread(sys.argv[1]), cv2.COLOR_BGR2RGB).astype(np.float32)
h, w, _ = a.shape
bgc = np.median(np.concatenate([a[:8].reshape(-1, 3), a[:, -8:].reshape(-1, 3)]), 0)
sm = cv2.GaussianBlur(a, (0, 0), 2)
d = np.sqrt(((sm - bgc) ** 2).sum(2))
sat = sm.max(2) - sm.min(2)
HALO = 'halo' in sys.argv[3:]
near = (d < 30) | (((d < 75) & (sat < 22)) if HALO else False)   # auch den hellgrauen Kolorierungs-Saum
lab, n = ndimage.label(near)
edge = set(np.unique(np.concatenate([lab[0], lab[:, -1], lab[:, 0], lab[-1]]))) - {0}
bg = np.isin(lab, list(edge))
# eingeschlossene Hintergrundflächen (z. B. zwischen Arm und Kopf): groß und nahe der Grundfarbe
lab2, n2 = ndimage.label((d < 25) & (sat < 20) & ~bg)
sz = np.bincount(lab2.ravel()); big = np.flatnonzero(sz > 4000); big = big[big > 0]
bg |= np.isin(lab2, big)
bg = ndimage.binary_opening(bg, iterations=2)
fg = ~bg
fg = ndimage.binary_erosion(fg, iterations=3)
al = cv2.GaussianBlur(fg.astype(np.float32), (0, 0), 2.0)
out = np.dstack([a, al * 255]).clip(0, 255).astype(np.uint8)
cv2.imwrite(sys.argv[2], cv2.cvtColor(out, cv2.COLOR_RGBA2BGRA))
print(sys.argv[2], fg.mean())
