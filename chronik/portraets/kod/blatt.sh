D3=$1; O=$2; for i in 1 2 3 4; do a=$((i+2)); python3 probe.py $D3 $O/b$i.jpg blatt ${!a} & done; wait
python3 -c "
import cv2,numpy as np
cv2.imwrite('$O/m.jpg',np.vstack([cv2.imread(f'$O/b{i}.jpg') for i in (1,2,3,4)]))"
