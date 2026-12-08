import numpy as np, cv2
class WM:
    def __init__(self, path):
        d = np.load(path); self.parts = []
        for n in ('logo', 'ww'):
            self.parts.append((tuple(int(v) for v in d[n + '_box']), d[n + '_s'].astype(np.float32), d[n + '_k'].astype(np.float32), d[n + '_mask']))
    def clean(self, f):
        f = f.copy()
        for (x0, x1, y0, y1), s, k, m in self.parts:
            r = f[y0:y1, x0:x1].astype(np.float32)
            c = np.clip((r - k) / s, 0, 255).astype(np.uint8)
            # tiny residual: soften only the stroke area a little
            sm = cv2.GaussianBlur(c, (3, 3), 0)
            mm = (cv2.GaussianBlur(m.astype(np.float32), (5, 5), 0) * 0.6)[..., None]
            f[y0:y1, x0:x1] = (c * (1 - mm) + sm * mm).astype(np.uint8)
        return f
