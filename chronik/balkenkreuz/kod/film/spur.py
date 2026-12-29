"""Punkte in den Aufnahmen verfolgen: spuren.json = {name: {sid, von, p: [[x, y, massstab, winkel], ...]}} in 1080p-Pixeln

  python spur.py NAME ID BILD u0 v0 u1 v1 [erstes letztes]      (Kasten in Anteilen, im Bild BILD)
"""
import sys, os, json, cv2, numpy as np
from plan import V
D = os.path.dirname(os.path.abspath(__file__)) + '/spuren.json'


def spur(sid, f0, box, lo=0, hi=None):
    c = cv2.VideoCapture(f'{V}/{sid}.mp4'); G = []
    while True:
        ok, im = c.read()
        if not ok: break
        G.append(cv2.cvtColor(cv2.resize(im, (960, 540), interpolation=cv2.INTER_AREA), 6))
    n = len(G); hi = min(n - 1, n - 1 if hi is None else hi); u0, v0, u1, v1 = box; q0 = np.float32([[u0 * 960, v0 * 540], [u1 * 960, v0 * 540], [u1 * 960, v1 * 540], [u0 * 960, v1 * 540]]); P = {f0: q0}
    for r in (1, -1):
        q = q0.copy(); i = f0
        while lo <= i + r <= hi:
            m = np.zeros((540, 960), 'u1'); cv2.fillConvexPoly(m, np.int32(q), 255); a = cv2.goodFeaturesToTrack(G[i], 120, .01, 4, mask=m); M = None
            if a is not None and len(a) >= 6:
                b, ok, _ = cv2.calcOpticalFlowPyrLK(G[i], G[i + r], a, None, winSize=(25, 25), maxLevel=3); z, ok2, _ = cv2.calcOpticalFlowPyrLK(G[i + r], G[i], b, None, winSize=(25, 25), maxLevel=3)
                k = (ok[:, 0] == 1) & (ok2[:, 0] == 1) & (np.abs(z - a).max((1, 2)) < 1.)
                if k.sum() >= 5: M, inl = cv2.estimateAffinePartial2D(a[k], b[k], ransacReprojThreshold=1.2)
            if M is None: print(sid, 'verloren bei', i + r); break
            q = q @ M[:, :2].T.astype('f4') + M[:, 2].astype('f4'); i += r; P[i] = q
    ks = sorted(P); g0 = np.linalg.norm(q0[1] - q0[0]); R = [[*(P[k].mean(0) * 2), np.linalg.norm(P[k][1] - P[k][0]) / g0, np.arctan2(*(P[k][1] - P[k][0])[::-1])] for k in ks]; R = np.array(R)
    if len(R) > 9: w = np.hanning(7)[1:-1]; w /= w.sum(); R = np.stack([np.convolve(np.pad(R[:, i], 2, mode='reflect', reflect_type='odd'), w, 'valid') for i in range(4)], 1)
    return dict(sid=sid, von=int(ks[0]), p=[[round(float(x), 4) for x in r] for r in R])


if __name__ == '__main__':
    a = sys.argv; T = json.load(open(D)) if os.path.exists(D) else {}; T[a[1]] = spur(a[2], int(a[3]), [float(x) for x in a[4:8]], *(int(x) for x in a[8:10])); json.dump(T, open(D, 'w')); p = T[a[1]]['p']; print(a[1], 'Bilder', T[a[1]]['von'], 'bis', T[a[1]]['von'] + len(p) - 1, 'Anfang', p[0], 'Ende', p[-1])
