"""Zeichen in den Klips verfolgen: python3 spur2.py -> spur2.json {Klip: [[x,y,Breite] je Bild]} (Pixel 1920x1080), Kontrollblatt"""
import cv2,json,sys,glob,numpy as np
from multiprocessing import Pool
U='/tmp/claude-0/s/732440802147/scratchpad/bk_mat/up1/'; K='/tmp/claude-0/s/732440802147/scratchpad/bk/kon/'
S={'05':('05_',70,545,518,150),'06a':('06_',36,749,766,150),'06b':('06_',72,1543,463,130),'09':('09_',52,1074,937,230),'12':('12_',72,1238,460,130),'14':('14_',46,1819,775,170),'14n':('14_',46,1585,785,330),'15':('15_',92,1780,452,230)}
def lauf(n):
    d,i0,x,y,b=S[n]; v=cv2.VideoCapture(glob.glob(U+d+'*_renkli.mp4')[0]); F=[]; fps=v.get(5)
    while 1:
        ok,f=v.read()
        if not ok: break
        F.append(cv2.resize(cv2.cvtColor(f,6),(960,540),interpolation=3))
    P={i0:(x/2,y/2,b/2)}
    for ri in (1,-1):
        i=i0; X,Y,B=P[i0]
        while 0<=i+ri<len(F):
            m=np.zeros((540,960),'u1'); r=B*.62; m[max(0,int(Y-r)):int(max(0,Y+r))+1,max(0,int(X-r)):int(max(0,X+r))+1]=1
            q=cv2.goodFeaturesToTrack(F[i],80,.01,3,mask=m); A=None
            if q is not None and len(q)>5:
                p,s,_=cv2.calcOpticalFlowPyrLK(F[i],F[i+ri],q,None,winSize=(25,25),maxLevel=4); z,s2,_=cv2.calcOpticalFlowPyrLK(F[i+ri],F[i],p,None,winSize=(25,25),maxLevel=4); g=(s[:,0]>0)&(np.abs(z-q).max((1,2))<1)
                if g.sum()>4: A,_=cv2.estimateAffinePartial2D(q[g],p[g],ransacReprojThreshold=1.2)
            if A is None: break
            X,Y=A@[X,Y,1]; B*=float(np.clip(np.hypot(A[0,0],A[1,0]),.93,1.07)); i+=ri; P[i]=(X,Y,B)
    o=[[*[round(float(c)*2,2) for c in P[j]]] if j in P else None for j in range(len(F))]; T=[]
    for j in np.linspace(0,len(F)-1,7).astype(int):
        c=cv2.cvtColor(F[j],8); 
        if o[j]: x,y,b=[int(k/2) for k in o[j]]; cv2.rectangle(c,(x-b//2,y-b//2),(x+b//2,y+b//2),(0,0,255),3)
        cv2.putText(c,f'{n} {j}',(8,40),0,1.3,(0,255,255),3); T.append(cv2.resize(c,(364,205),interpolation=3))
    return n,o,fps,np.hstack(T)
if __name__=='__main__':
    with Pool(3) as p: R=p.map(lauf,S,1)
    json.dump({n:o for n,o,_,_ in R},open('spur2.json','w')); cv2.imwrite(K+'spur2.jpg',np.vstack([r[3] for r in R])); print([(n,round(f,2),len(o),sum(x is None for x in o)) for n,o,f,_ in R])
