"""sahne uçları panosu: uclar.py ÇEKİRDEK KLASÖR SAHNE.."""
import sys
from kurgu import *
cv2.setNumThreads(1); p = int(sys.argv[1])
for j in [int(x) for x in sys.argv[3:]][p::4]: D = EN[j] - ST[j]; cv2.imwrite(f'{sys.argv[2]}/{j:03d}.jpg', np.hstack([cv2.resize(S[j][1].kare(x * D, D), (400, 225), interpolation=3) for x in (.0, 1.)]))
