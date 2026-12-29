"""Klip 04: Bewegung der Turmflaeche mit dem Kreuz (affin, Bezug Bild 82) -> spur04.json"""
import cv2,json,numpy as np
v=cv2.VideoCapture('/tmp/claude-0/s/732440802147/scratchpad/bk_mat/up1/04_Turm_hinten_weisses_Kreuz_renkli.mp4'); F=[]
while 1:
    ok,x=v.read()
    if not ok: break
    F.append(cv2.GaussianBlur(cv2.resize(cv2.cvtColor(x,6),(640,360),interpolation=3),(0,0),1.).astype('f4'))
R=82; ref=F[R]; m=np.zeros_like(ref,'u1'); cv2.rectangle(m,(330,83),(443,167),255,-1); out={R:np.eye(3)[:2].tolist()}; cc=[]
for d in (1,-1):
    A=np.eye(3,dtype='f4')[:2]
    for i in range(R+d,150 if d>0 else 59,d):
        try: c,A=cv2.findTransformECC(ref,F[i],A,cv2.MOTION_AFFINE,(3,60,1e-4),m,5)
        except cv2.error: print('ende',i); break
        B=A.copy(); B[:,2]*=3; out[i]=B.tolist(); cc.append((i,round(c,3)))
json.dump({str(k):out[k] for k in sorted(out)},open('spur04.json','w')); print(sorted(cc)[::8]); 
