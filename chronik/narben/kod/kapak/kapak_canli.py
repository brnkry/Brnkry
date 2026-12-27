"""Canlanan kapak: ilk kare kapağın aynısı, sonra kamera derinlikle hareket eder, ışık yaranın üstünden geçer.
python3 kapak_canli.py KATMAN.npz DERINLIK.png CIKTI.mp4 [sure] [t: yalnızca kontrol kareleri]"""
import sys,cv2,numpy as np,subprocess
from multiprocessing import get_context
cv2.setNumThreads(1); Z=np.load(sys.argv[1]); W,H=1280,720; F=25; SU=float(sys.argv[4]) if len(sys.argv)>4 else 3.6; N=round(SU*F)
r=lambda a:cv2.resize(a.astype('f4'),(W,H),interpolation=3); B=r(Z['c'])/65535; G=r(Z['g'])/255; T=r(Z['T']); A=r(Z['A']); Y,X=np.mgrid[0:H,0:W].astype('f4')
d=cv2.imread(sys.argv[2],0).astype('f4')/255; k=H/150; D=cv2.warpAffine(d,np.float32([[k,0,-68*k],[0,k,-104*k]]),(W,H),flags=2,borderMode=cv2.BORDER_REPLICATE); D=cv2.GaussianBlur(cv2.dilate(D,np.ones((9,9))),(0,0),5)
blur=lambda a,s:cv2.GaussianBlur(a,(0,0),s); ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); LK=np.float32((1.,.96,.88))
ST=np.random.default_rng(4).random((55,5)); PX,PY=1110,455
def kare(f):
    t=f/F; p=t/SU; z=1+.42*p**1.15; tx,ty=150*p,-46*p
    q=D
    for _ in range(3):   # yakın olan daha çok kayar ve büyür
        zz=z*(1+.35*p*(q-.52)); mx=(X-PX)/zz+PX-tx*(q-.52)+(PX-W*.62)*p*.55; my=(Y-PY)/zz+PY-ty*(q-.52); q=cv2.remap(D,mx,my,1,borderMode=cv2.BORDER_REPLICATE)
    c=cv2.remap(B,mx,my,2,borderMode=cv2.BORDER_REPLICATE).clip(0,1); g=cv2.remap(G,mx,my,1)
    gm=cv2.remap(X,mx,my,1); u=(gm-1025)/(1160-1025); l=.8*ss(0,.4,t); puls=1+l*np.exp(-((u-(-.4+1.8*ss(.1,1.9,t)))/.22)**2)+.25*ss(1.6,3.,t)   # ışık yara boyunca ilerler
    g=(g*puls)[...,None]; c=c*(1+.55*g); c=np.where(c>.72,.72+.28*np.tanh((c-.72)/.28),c)
    for s,v in ((15,.13),(45,.16)): c=1-(1-c)*(1-(blur(g[...,0],s)*v)[...,None].clip(0,.6)*LK)
    s=np.zeros((H//2,W//2),'f4'); e_=ss(0,.6,t)
    for a,b,cc,e,h in ST: cv2.circle(s,(int(((a*W+(cc-.5)*40*t-tx*(.3+e))%W)*4),int(((b*H+(9+18*e)*t)%H)*4)),int((.5+2.2*e*e)*8),float(.10+.25*h),-1,16,3)
    c=c+blur(cv2.resize(s,(W,H)),1.3)[...,None]*.5*e_
    w=1-ss(2.2,2.8,t); c=c*(1-w*(1-A))+w*T                     # yazı kapaktaki yerinde durur, sonra silinir
    return (c.clip(0,1)*255+np.random.default_rng(f).normal(0,2.4*e_+.6,(H,W,1))).clip(0,255).astype('u1')
if __name__=='__main__':
    with get_context('fork').Pool(4) as P:
        if 't' in sys.argv[5:]: cv2.imwrite(sys.argv[3]+'.jpg',np.vstack([np.hstack(P.map(kare,L)) for L in ([0,14],[30,48],[66,N-1])]))
        else:
            o=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p {sys.argv[3]}'.split(),stdin=-1)
            for x in P.imap(kare,range(N),2): o.stdin.write(x.tobytes())
            o.stdin.close(); o.wait()
