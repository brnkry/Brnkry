# bitmiş videoda yanak/yara çevresinin kareden kareye hareketi: LK noktaları + benzerlik dönüşümü
import cv2,numpy as np,sys
f=sys.argv[1]; a,b=int(sys.argv[2]),int(sys.argv[3]); cap=cv2.VideoCapture(f); G=[]
while 1:
    ok,x=cap.read()
    if not ok: break
    g=cv2.cvtColor(x,6); G.append(g)
clh=cv2.createCLAHE(4,(8,8)); H,W=G[0].shape; pr=None
print('kare  dx     dy    olcek%  don°  | ivme  parlaklik fark')
for i in range(a,b):
    p,q=clh.apply(G[i]),clh.apply(G[i+1]); P=cv2.goodFeaturesToTrack(p,400,.01,14); Q,s,_=cv2.calcOpticalFlowPyrLK(p,q,P,None,winSize=(31,31),maxLevel=4); B,s2,_=cv2.calcOpticalFlowPyrLK(q,p,Q,None,winSize=(31,31),maxLevel=4)
    k=(s[:,0]>0)&(np.abs(B-P)[:,0].max(1)<.6); A,inl=cv2.estimateAffinePartial2D(P[k],Q[k],ransacReprojThreshold=1.5)
    if A is None: print(i,'yok'); continue
    sc=np.hypot(A[0,0],A[1,0]); th=np.degrees(np.arctan2(A[1,0],A[0,0])); c=A@[W/2,H/2,1]-[W/2,H/2]; v=np.array([*c,(sc-1)*100,th]); ac=0 if pr is None else np.hypot(*(v-pr)[:2]); pr=v
    print(f'{i:3d} {v[0]:6.1f} {v[1]:6.1f} {v[2]:6.2f} {v[3]:6.2f} | {ac:5.1f} {"<<<" if ac>3 else "":3s} {G[i].mean():6.1f} {np.abs(G[i+1].astype(int)-G[i]).mean():5.1f} n{int(inl.sum())}/{int(k.sum())}')
