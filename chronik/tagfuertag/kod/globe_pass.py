# Globus-Bilder für das Intro vorrendern (Teil i von n)
import sys, os, math, numpy as np, cv2
sys.path.insert(0, os.path.dirname(__file__))
from globe import Globe
WK, OUT, PART, NP = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
import importlib.util
FPS = 25; T0, T1 = 9.0, 20.2
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
def ss(x, a, b): return ease((x-a)/(b-a))
import json
cuts = json.load(open(sys.argv[5]))
def T(v): return 9.5 + v + sum(p for c, p in cuts if c < v)
def globe_cam(t):
    u = ease((t-T0)/(T1-1.3-T0)); u2 = 1-(1-u)**2.2
    return dict(lon0=-38 + 55*u2, lat0=22 + 29*ease(u*1.1), D=7.5*(2.25/7.5)**u)
os.makedirs(f'{OUT}/globe', exist_ok=True)
g = Globe(WK, ss=1.0)
fr = list(range(int(T0*FPS), int(T1*FPS)+1))
for fi in fr[PART::NP]:
    t = fi/FPS
    cam = globe_cam(t)
    flags = 0.0
    foc = ss(t, T(5.8), T(6.6))*(1-ss(t, T1-2.4, T1-1.3))
    flat = 0.88*ss(t, T1-2.6, T1-1.3)
    img = g.render(**cam, sun=(12, 18), flat=flat, flags=flags, focus={'DE': 1, 'SU': 1} if foc > 0 else None, dim=0.6*foc, lift=foc)
    if flat > 0:
        lum = img.mean(axis=2, keepdims=True)
        k = flat/0.88
        img = img*(1-k) + np.clip((img*0.55 + lum*0.45)*np.array([0.94, 0.98, 1.04])*1.05, 0, 1)*k
    cv2.imwrite(f'{OUT}/globe/{fi:05d}.jpg', cv2.cvtColor((np.clip(img, 0, 1)*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
print('done', PART)
