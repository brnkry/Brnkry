# yara ışığı tene kilitli mi: çıktıda, yaranın hemen çevresindeki ten ile ışığın hareketini ayrı ölç
import cv2,numpy as np
o=cv2.VideoCapture('gir2/Giris3D_E.mp4'); O=[]
while 1:
    ok,x=o.read()
    if not ok: break
    O.append(cv2.cvtColor(x,6))
def mv(a,b,m):
    p=cv2.goodFeaturesToTrack(a,300,.01,7,mask=m)
    if p is None or len(p)<8: return None
    q,s,_=cv2.calcOpticalFlowPyrLK(a,b,p,None,winSize=(25,25),maxLevel=4); r,s2,_=cv2.calcOpticalFlowPyrLK(b,a,q,None,winSize=(25,25),maxLevel=4); k=(np.abs(r-p).max((1,2))<.6)
    if k.sum()<8: return None
    A,_=cv2.estimateAffinePartial2D(p[k],q[k],ransacReprojThreshold=2); return A
L=[];Z=[]
for i in range(0,34):
    a,b=O[i],O[i+1]; hell=(a>205).astype('u1'); hell[:, :500]=0; hell[:,1330:]=0; hell[:300]=0; hell[850:]=0; n,l,s,c=cv2.connectedComponentsWithStats(cv2.dilate(hell,np.ones((25,25)))); 
    if n<2: L.append(None); continue
    k=1+np.argmax(s[1:,4]); N=(l==k).astype('u1')*255; ring=cv2.dilate(N,np.ones((120,120),'u1'))&~cv2.dilate(N,np.ones((9,9),'u1')); A,B=mv(a,b,N),mv(a,b,ring)
    if A is None or B is None: L.append(None); continue
    x=np.r_[c[k],1]; L.append(round(float(np.hypot(*(A@x-B@x))),1))
print('ışık - ten farkı px:',L)
g=[float(np.abs(O[i+1].astype('f4')-O[i]).mean()) for i in range(len(O)-1)]; print('kare farkı',np.round(g,1).tolist()); print('parlaklık',[int(x[::8,::8].mean()) for x in O[::5]])
