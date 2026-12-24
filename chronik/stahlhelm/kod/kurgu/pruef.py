"""Sahne uçlarını kontrol panosu (kenar katlanması): pruef.py ÇEKİRDEK KLASÖR"""
import sys
from kurgu import *
cv2.setNumThreads(1);p=int(sys.argv[1]);sp=sys.argv[2]
L=[j for j,s in enumerate(S) if type(s[1]).__name__ in('Foto','Miger','Ikili')]
for j in L[p::4]:
    D=EN[j]-ST[j];cv2.imwrite(sp+f'/{j:03d}.jpg',np.hstack([cv2.resize(ham(j,x*D),(480,270),interpolation=3) for x in(.02,.98)]))
