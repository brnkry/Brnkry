"""Frame strips (every 0.5 s) around picks, to choose cut-free ranges by eye. strip.py OUT.jpg json[[src,from,to],...]"""
import subprocess, sys, json, numpy as np, cv2
from concurrent.futures import ThreadPoolExecutor
FORD = 'https://archive.org/download/gov.archives.arc.65422.b/gov.archives.arc.65422.b.mkv'
P = json.loads(sys.argv[2])
def grab(a):
    src, t = a; url = FORD if src == 'F' else f'https://archive.org/download/{src}/{src}.mov'
    b = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t:.2f}', '-i', url, '-frames:v', '1', '-vf', 'scale=160:90', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], capture_output=True).stdout
    im = np.frombuffer(b, np.uint8).reshape(90, 160, 3).copy() if len(b) == 43200 else np.zeros((90, 160, 3), np.uint8)
    cv2.putText(im, f'{t:.1f}', (3, 14), 0, 0.45, (0, 255, 255), 1); return im
rows = []
for src, a, b in P:
    ts = list(np.arange(a, b + 0.01, 0.5))[:16]
    with ThreadPoolExecutor(12) as ex: ims = list(ex.map(grab, [(src, t) for t in ts]))
    while len(ims) < 16: ims.append(np.zeros((90, 160, 3), np.uint8))
    rows.append(np.hstack(ims))
cv2.imwrite(sys.argv[1], np.vstack(rows))
