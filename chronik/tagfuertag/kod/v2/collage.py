# Mosaik aus Archivfilm-Standbildern (Hintergrund hinter dem Globus); python3 collage.py COLDIR OUT.png
import sys, glob, os, numpy as np, cv2
D, OUT = sys.argv[1], sys.argv[2]
skip = {'f21.png', 'f27.png'}
fs = [f for f in sorted(glob.glob(f'{D}/f*.png')) if os.path.basename(f) not in skip]
rng = np.random.default_rng(11)
cols, rows, tw, th, gap = 7, 5, 470, 352, 14
Wc, Hc = cols*(tw+gap)+gap, rows*(th+gap)+gap
can = np.full((Hc, Wc), 0.06, np.float32)
order = list(range(len(fs))); rng.shuffle(order)
k = 0
for r in range(rows):
    for c in range(cols):
        im = cv2.imread(fs[order[k % len(order)]], cv2.IMREAD_GRAYSCALE).astype(np.float32)/255; k += 1
        im = cv2.resize(im, (tw, th), interpolation=cv2.INTER_AREA)
        lo, hi = np.percentile(im, 2), np.percentile(im, 98); im = np.clip((im-lo)/(hi-lo+1e-6), 0, 1)
        x = gap + c*(tw+gap) + (tw+gap)//2*(r % 2) - (tw+gap)//4; y = gap + r*(th+gap)
        M = cv2.getRotationMatrix2D((tw/2, th/2), float(rng.uniform(-1.5, 1.5)), 1.0)
        rim = cv2.warpAffine(im, M, (tw, th), borderValue=0.06)
        x0, x1 = max(0, x), min(Wc, x+tw)
        can[y:y+th, x0:x1] = rim[:, x0-x:x1-x]
can = cv2.GaussianBlur(can, (0, 0), 3.2)
rgb = np.stack([can*1.0, can*0.97, can*0.90], -1)
cv2.imwrite(OUT, cv2.cvtColor((rgb*255).astype(np.uint8), cv2.COLOR_RGB2BGR))
print(Wc, Hc)
