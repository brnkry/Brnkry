"""Estimate the static semi-transparent watermarks (top logo, left 'WW2').
Linear model per pixel: obs = s*I + k  (s = 1-alpha, k = alpha*C).  I is estimated per frame by
inpainting the watermark strokes; only smooth frames are used so the estimate is good."""
import subprocess, numpy as np, cv2, sys
src, out = sys.argv[1], sys.argv[2]
W, H = 1200, 1920
BOX = {'logo': (200, 1000, 0, 245), 'ww': (40, 320, 730, 880)}
def frames(ss, to, fps):
    p = subprocess.Popen(['ffmpeg','-v','error','-ss',str(ss),'-to',str(to),'-i',src,'-vf',f'fps={fps}','-f','rawvideo','-pix_fmt','rgb24','-'], stdout=subprocess.PIPE)
    while True:
        b = p.stdout.read(W*H*3)
        if len(b) < W*H*3: break
        yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
fr = [f.copy() for f in frames(34, 118, 6)] + [f.copy() for f in frames(7.5, 25.5, 6)]
res = {}
for name, (x0, x1, y0, y1) in BOX.items():
    rois = np.stack([f[y0:y1, x0:x1] for f in fr]).astype(np.float32)
    if name == 'logo':   # exact shape: logo over pure black in the letterbox part (26-33 s)
        lb = np.median(np.stack([f[y0:y1, x0:x1] for f in frames(26, 33, 2)]).astype(np.float32), 0).mean(2)
        mask = (lb > 12).astype(np.uint8)
    else:                # 'WW2' is red: mean redness over all frames
        r = rois.mean(0); red = r[..., 0] - (r[..., 1] + r[..., 2]) / 2
        red = red - np.median(red)
        mask = (red > 6).astype(np.uint8)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    mdil = cv2.dilate(mask, np.ones((5, 5), np.uint8))
    # smoothness of each frame outside the mask (low texture = better inpainting)
    tex = np.array([np.abs(cv2.Laplacian(r.mean(2), cv2.CV_32F))[mdil == 0].mean() for r in rois])
    keep = tex < np.percentile(tex, 60)
    R = rois[keep].astype(np.uint8)
    X = np.stack([cv2.inpaint(r, cv2.dilate(mdil, np.ones((3, 3), np.uint8)) * 255, 9, cv2.INPAINT_TELEA) for r in R]).astype(np.float32)
    Y = R.astype(np.float32)
    mx, my = X.mean(0), Y.mean(0)
    s = ((X - mx) * (Y - my)).sum(0) / (((X - mx) ** 2).sum(0) + 1e-3)
    s = np.clip(s, 0.15, 1.0)
    k = my - s * mx
    s[mdil == 0] = 1; k[mdil == 0] = 0
    s = cv2.GaussianBlur(s, (3, 3), 0); k = cv2.GaussianBlur(k, (3, 3), 0)
    res[name + '_s'] = s; res[name + '_k'] = k; res[name + '_box'] = np.array((x0, x1, y0, y1)); res[name + '_mask'] = mdil
    print(name, 'frames used', int(keep.sum()), 'mask px', int(mask.sum()), 'min s', s.min().round(2))
np.savez(out, **res)
