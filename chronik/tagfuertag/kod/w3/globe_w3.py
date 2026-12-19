# Globus-Bilder Woche 3 vorrendern: Intro (Überblendung aus dem Zitat, Drehung nach Moskau) und Übergänge (Kameras aus render_w2 CAMS-JSON), Archiv-Mosaik als Hintergrund
# python3 globe_w3.py WK OUT MOSAIC CAMS.json part nparts
import sys, os, math, json, numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from globe import Globe
WK, OUT, MOS, CAMS, PART, NP = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]), int(sys.argv[6])
FPS = 25; W, H = 1920, 1080
def ease(t): t = min(max(t, 0), 1); return t*t*(3-2*t)
def ss(x, a, b): return ease((x-a)/(b-a))
from tl_w3 import QX0, N
GLOBE_T0, GLOBE_T1, XF = QX0, N(4.6), 1.4
def globe_cam(t):
    u = ease((t-GLOBE_T0)/(GLOBE_T1-XF-0.3-GLOBE_T0))
    uD = ease((t-GLOBE_T0)/(GLOBE_T1-GLOBE_T0))
    return dict(lon0=18.0 + (37.6-18.0)*u, lat0=50.0 + (55.7-50.0)*u, D=6.0*(2.25/6.0)**uD)
mos = cv2.cvtColor(cv2.imread(MOS), cv2.COLOR_BGR2RGB).astype(np.float32)/255
def mosaic_bg(t, k):
    hm, wm = mos.shape[:2]
    s = 0.80 + 0.03*math.sin(t*0.05)
    cx = wm/2 + 140*math.sin(t*0.031) + 6*(t if t < 60 else t - 100); cy = hm/2 + 60*math.cos(t*0.027)   # stetig (früher t % 120: Sprung bei 2:00)
    M = np.float32([[1/s, 0, W/2 - cx/s], [0, 1/s, H/2 - cy/s]])
    return cv2.warpAffine(mos, M, (W, H), borderMode=cv2.BORDER_REFLECT)*0.42*k
g = Globe(WK, ss=1.0)
CAM = {int(k): v for k, v in json.load(open(CAMS)).items()}
os.makedirs(f'{OUT}/globe', exist_ok=True); os.makedirs(f'{OUT}/trans', exist_ok=True)
jobs = ([] if os.environ.get('ONLYTRANS') else [('globe', fi) for fi in range(int(QX0*FPS), int(GLOBE_T1*FPS)+1)]) + [('trans', fi) for fi in sorted(CAM)]
for sub, fi in jobs[PART::NP]:
    t = fi/FPS
    if sub == 'globe':
        cam = globe_cam(t)
        foc = 0
        flat = 0.88*ss(t, GLOBE_T1-XF-1.6, GLOBE_T1-XF); bk = 1.0
    else:
        cam = CAM[fi]; foc = 0
        flat = 0.88*(1-ss(cam['D'], 2.3, 3.2)); bk = ss(cam['D'], 2.2, 3.0)
    img = g.render(**cam, sun=(12, 18), flat=flat, flags=0.0, focus={'DE': 1, 'SU': 1} if foc > 0 else None, dim=0.6*foc, lift=foc,
                   bgimg=mosaic_bg(t, bk))
    if flat > 0:
        lum = img.mean(axis=2, keepdims=True); k = flat/0.88
        img = img*(1-k) + np.clip((img*0.55 + lum*0.45)*np.array([0.94, 0.98, 1.04])*1.05, 0, 1)*k
    cv2.imwrite(f'{OUT}/{sub}/{fi:05d}.jpg', cv2.cvtColor((np.clip(img, 0, 1)*255).astype(np.uint8), cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 95])
print('done', PART)
