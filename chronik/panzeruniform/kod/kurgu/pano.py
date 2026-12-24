"""önizleme panosu: pano.py KLASÖR AUS BAŞ SON"""
import sys,cv2,numpy as np,os
d,o,a,b=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);L=[]
for j in range(a,b):
    f=f'{d}/{j:03d}.jpg';i=cv2.resize(cv2.imread(f),(640,360),interpolation=3) if os.path.exists(f) else np.zeros((360,640,3),'u1');cv2.putText(i,str(j),(6,24),0,.7,(255,255,255),2);L.append(i)
while len(L)%4:L.append(L[0]*0)
cv2.imwrite(o,np.vstack([np.hstack(L[i:i+4]) for i in range(0,len(L),4)]))
