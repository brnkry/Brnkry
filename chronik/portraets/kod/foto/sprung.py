"""Bewegungsprüfung: Bilddifferenzen je Bild; meldet Standbilder und harte Sprünge. sprung.py video f0 [Bogen.jpg abstand spalten]"""
import sys,cv2,numpy as np
v=cv2.VideoCapture(sys.argv[1]); f0=int(sys.argv[2]); D=[]; p=None; T=[]; n=0; B=[]
ab=int(sys.argv[4]) if len(sys.argv)>4 else 0
while True:
    ok,i=v.read()
    if not ok: break
    g=cv2.resize(cv2.cvtColor(i,6),(108,192),interpolation=3).astype('f4'); g=cv2.GaussianBlur(g,(0,0),1.)
    if p is not None: D.append(float(np.abs(g-p).mean()))
    p=g
    if ab and n%ab==0: s=cv2.resize(i,(180,320),interpolation=3); cv2.putText(s,f'{(f0+n)/30:.2f}',(4,314),0,.42,(0,255,255),1); B.append(s)
    n+=1
D=np.array(D); m=np.array([np.median(D[max(0,k-7):k+8]) for k in range(len(D))]); 
print('Bilder',n,'Mittel',round(D.mean(),2),'Standbild:',[round((f0+k+1)/30,2) for k in range(len(D)) if D[k]<.12][:12],'Sprünge:',[(round((f0+k+1)/30,2),round(float(D[k]),1)) for k in range(len(D)) if D[k]>14 and D[k]>4*m[k]+3])
if ab:
    c=int(sys.argv[5]); 
    while len(B)%c: B.append(np.zeros_like(B[0]))
    cv2.imwrite(sys.argv[3],np.vstack([np.hstack(B[k:k+c]) for k in range(0,len(B),c)]))
