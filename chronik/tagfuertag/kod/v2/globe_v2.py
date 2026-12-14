# Globus-Bilder v2 vorrendern: Intro (9.0 .. 22.0 s) und Outro, Archiv-Mosaik als Hintergrund
# python3 globe_v2.py WK OUT MOSAIC part nparts
import sys, os, math, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from globe import Globe
from tl import T, VOICE_END
WK, OUT, MOS, PART, NP = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
FPS = 25; W, H = 1920, 1080
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
def ss(x, a, b): return ease((x-a)/(b-a))
GLOBE_T0, GLOBE_T1, XF = 9.0, 22.0, 2.0
OUTRO0 = VOICE_END + 0.2; DUR = OUTRO0 + 10.5; OG0 = OUTRO0 + 2.0
def globe_cam(t):
    u1 = ease((t-GLOBE_T0)/(GLOBE_T1-XF-0.4-GLOBE_T0)); u2 = 1-(1-u1)**2.2
    uD = ease((t-GLOBE_T0)/(GLOBE_T1-GLOBE_T0))
    return dict(lon0=-38 + (17+38)*u2, lat0=22 + (51-22)*ease(u1*1.1), D=7.5*(2.25/7.5)**uD)
def outro_cam(t):
    u = ease((t-OG0)/7.0)
    return dict(lon0=17 - 26*u**1.3, lat0=51 - 16*u, D=2.25*(6.8/2.25)**u)
mos = cv2.cvtColor(cv2.imread(MOS), cv2.COLOR_BGR2RGB).astype(np.float32)/255
def mosaic_bg(t, k):
    """langsam treibender Ausschnitt, gedämpft"""
    hm, wm = mos.shape[:2]
    s = 0.80 + 0.03*math.sin(t*0.05)
    cx = wm/2 + 140*math.sin(t*0.031) + 6*t; cy = hm/2 + 60*math.cos(t*0.027)
    M = np.float32([[1/s, 0, W/2 - cx/s], [0, 1/s, H/2 - cy/s]])
    b = cv2.warpAffine(mos, M, (W, H), borderMode=cv2.BORDER_REFLECT)
    return b*0.42*k
g = Globe(WK, ss=1.0)
os.makedirs(f'{OUT}/globe', exist_ok=True); os.makedirs(f'{OUT}/outro', exist_ok=True)
jobs = [('globe', fi) for fi in range(int(GLOBE_T0*FPS), int(GLOBE_T1*FPS)+1)] + [('outro', fi) for fi in range(int(OG0*FPS), int(DUR*FPS)+2)]
for sub, fi in jobs[PART::NP]:
    t = fi/FPS
    if sub == 'globe':
        cam = globe_cam(t)
        foc = ss(t, T(5.8), T(6.6))*(1-ss(t, GLOBE_T1-XF-1.6, GLOBE_T1-XF-0.4))
        flat = 0.88*ss(t, GLOBE_T1-XF-1.6, GLOBE_T1-XF)
        bk = 1.0
    else:
        cam = outro_cam(t); foc = 0
        flat = 0.88*(1-ss(t, OG0+0.8, OG0+3.5))
        bk = ss(t, OG0+0.5, OG0+2.5)
    img = g.render(**cam, sun=(12, 18), flat=flat, flags=0.0, focus={'DE': 1, 'SU': 1} if foc > 0 else None, dim=0.6*foc, lift=foc,
                   bgimg=mosaic_bg(t, bk))
    if flat > 0:
        lum = img.mean(axis=2, keepdims=True); k = flat/0.88
        img = img*(1-k) + np.clip((img*0.55 + lum*0.45)*np.array([0.94, 0.98, 1.04])*1.05, 0, 1)*k
    cv2.imwrite(f'{OUT}/{sub}/{fi:05d}.jpg', cv2.cvtColor((np.clip(img, 0, 1)*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
print('done', PART)
