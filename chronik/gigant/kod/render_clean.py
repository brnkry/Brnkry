# Me 323 clean video: logo crop, WW2 removal, swastika blur, blurred canvas 1080x1920
import sys, subprocess, numpy as np, cv2
sys.path.insert(0, __file__.rsplit('/', 1)[0])
from wm_rm import WM
SRC, WMF, OUT, A, B = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5])
LB = (769, 1009)            # letterbox frames
SW = (1, 0)                 # no symbol blur (Boran: not needed for this video)
wm = WM(WMF)
x0, x1, y0, y1 = wm.parts[1][0]
wwm = cv2.dilate(wm.parts[1][3].astype(np.uint8) * 255, np.ones((7, 7), np.uint8))
ref = cv2.cvtColor(cv2.imread(sys.argv[6]), cv2.COLOR_BGR2GRAY)[230:480, 530:780]
track = {}

def swpos(i, g):
    r = cv2.matchTemplate(g[0:900], ref, cv2.TM_CCOEFF_NORMED)
    _, mx, _, loc = cv2.minMaxLoc(r)
    return (loc[0] + 125, loc[1] + 125) if mx > 0.8 else None

def softblur(f, cx, cy, d):
    r = d // 2; h, w = f.shape[:2]
    xa, xb, ya, yb = max(0, cx - r - 20), min(w, cx + r + 20), max(0, cy - r - 20), min(h, cy + r + 20)
    if xa >= xb or ya >= yb: return
    roi = f[ya:yb, xa:xb]
    bl = cv2.GaussianBlur(roi, (0, 0), 22)
    m = np.zeros(roi.shape[:2], np.float32)
    cv2.circle(m, (cx - xa, cy - ya), r, 1, -1)
    m = cv2.GaussianBlur(m, (0, 0), 10)[..., None]
    f[ya:yb, xa:xb] = (roi * (1 - m) + bl * m).astype(np.uint8)

def canvas(img):
    h, w = img.shape[:2]
    s = max(1080 / w, 1920 / h)
    big = cv2.resize(img, (int(w * s + 1), int(h * s + 1)))
    oy, ox = (big.shape[0] - 1920) // 2, (big.shape[1] - 1080) // 2
    bg = big[oy:oy + 1920, ox:ox + 1080]
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(bg, (135, 240)), (0, 0), 4), (1080, 1920))
    bg = (bg * 0.72).astype(np.uint8)
    fh = int(round(h * 1080 / w)) // 2 * 2
    fg = cv2.resize(img, (1080, fh), interpolation=cv2.INTER_AREA)
    y = (1920 - fh) // 2
    bg[y:y + fh] = fg
    return bg

cap = cv2.VideoCapture(SRC); cap.set(cv2.CAP_PROP_POS_FRAMES, A)
enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', '1080x1920', '-r', '30',
                        '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
last = None
for i in range(A, B):
    ok, f = cap.read()
    if not ok: break
    f = wm.clean(f)
    f[y0:y1, x0:x1] = cv2.inpaint(f[y0:y1, x0:x1], wwm, 5, cv2.INPAINT_TELEA)
    if SW[0] <= i <= SW[1]:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY); p = swpos(i, g)
        if p is None:   # entering or leaving the frame: extrapolate at -27 px/frame
            p = (1013 + (2883 - i) * 27, 352) if i < 2883 else (128 - (i - 2916) * 27, 344)
        softblur(f, p[0], p[1], 280)
    img = f[506:1411] if LB[0] <= i <= LB[1] else f[245:1920]
    enc.stdin.write(canvas(img).tobytes())
enc.stdin.close(); enc.wait()
