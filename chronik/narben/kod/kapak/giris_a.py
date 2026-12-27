"""Giriş A, 1080p, GERÇEK HIZDA (ağır çekim yok), baştan sona renkli ve netleştirilmiş film parçası. python3 giris_a.py CIKTI [t]   (önce enhance.py film, film_ab.py)"""
import sys,os,cv2,numpy as np,subprocess
from multiprocessing import get_context
cv2.setNumThreads(1); OUT=sys.argv[1]; W,H,F,K=1920,1080,25,1.5; Y,X=np.mgrid[0:H,0:W].astype('f4'); LK=np.float32((1.,.97,.92))
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1)); blur=lambda a,s:cv2.GaussianBlur(a,(0,0),float(s)); hb=lambda a:cv2.resize(a,(W//2,H//2),interpolation=3)
dis=cv2.DISOpticalFlow_create(2); fl=lambda a,b,q=3:blur(dis.calc(a,b,None),q)
NR=[int(n) for n in open(OUT+'/einzel.txt').read().split() if os.path.exists(f'{OUT}/e2/{int(n):02d}.png')]; E=[cv2.imread(f'{OUT}/e2/{n:02d}.png',0) for n in NR]; REF=NR.index(56)
def an(x):   # açılış karartması ve titreme: her kare referansın siyah/orta/beyazına çekilir
    q=np.percentile(x[::4,::4],(2,30,55,97)); return np.interp(np.arange(256),np.r_[0,q,255],np.r_[0,Q0,255]).astype('f4')
Q0=np.percentile(E[REF][::4,::4],(2,30,55,97)); LU=[an(x) for x in E]; E=[LU[i][x].clip(0,255).astype('u1') for i,x in enumerate(E)]
# üç kez tekrarlanan karenin önünde kaynakta bir kare eksik: ara kare konur
ZE=[]
for i,n in enumerate(NR):
    if i and (NR[i+1] if i+1<len(NR) else n+1)-n>=3 and n-NR[i-1]==1: ZE.append(i-.5)
    ZE.append(float(i))
N=len(ZE); M=len(E); Hf=[hb(x) for x in E]; VO=[fl(Hf[i],Hf[i+1]) for i in range(M-1)]; ZU=[fl(Hf[i+1],Hf[i]) for i in range(M-1)]; RE=[fl(h,Hf[REF],7) for h in Hf]   # RE: kare i -> kare 56
g2=lambda f:cv2.resize(f,(W,H),interpolation=1)*2; rm=lambda a,f,i=1:cv2.remap(a,X+f[...,0],Y+f[...,1],i,borderMode=1)
def ruhig(i):   # komşu karelerle hafif ortalama: titreme ve toz azalır
    o=E[i].astype('f4'); q=[o]
    if i: q.append(rm(E[i-1].astype('f4'),g2(ZU[i-1])))
    if i<M-1: q.append(rm(E[i+1].astype('f4'),g2(VO[i])))
    a=np.median(q,0) if len(q)==3 else np.mean(q,0); return (.35*o+.65*a).astype('f4')
with get_context('fork').Pool(4) as P: E2=P.map(ruhig,range(M))
a_,b_=np.percentile(E2[REF],(.8,99.5)); tn=lambda x:np.clip((x-a_)/(b_-a_),0,1)**.84
AB=cv2.resize(np.load(OUT+'/film_ab.npz')['ab'].astype('f4'),(W,H),interpolation=1)*np.float32((.86,.88))
def lin(L,b): m=np.zeros((H,W),'f4'); [cv2.polylines(m,[np.int32(np.float64(p)*K*8)],False,1,b,cv2.LINE_AA,3) for p in L]; return np.clip(blur(m,9)*1.2,0,1)
GA=lin([[(566,446),(585,420),(602,402),(630,400),(665,401),(718,394)],[(676,326),(718,336)],[(690,372),(728,386)]],39)
VG=np.clip(1.13-.45*(((X-W/2)/1260)**2+((Y-H*.48)/780)**2),.3,1)[...,None]
def kare(f):
    t=f/F; s=ZE[f]; i=min(M-2,int(s)); u=float(s-i); x=E2[i] if u<1e-3 else rm(E2[i],g2(ZU[i])*0+(-g2(VO[i])*u))*(1-u)+rm(E2[i+1],-g2(ZU[i])*(1-u))*u
    x=tn(x); r=g2(RE[i]*(1-u)+RE[i+1]*u); ab=rm(AB,r); L=cv2.cvtColor(np.dstack([x]*3).astype('f4'),cv2.COLOR_BGR2Lab)[...,:1]; c=cv2.cvtColor(np.dstack([L,ab]).astype('f4'),cv2.COLOR_Lab2BGR).clip(0,1)
    q=float(ss(.1,N/F-.7,t)); mx=rm(X,r); g=rm(GA,r)*(.22+.85*np.exp(-(((mx/K-560)/170-(-.4+1.8*q))/.24)**2))     # ışık yaranın üstünden geçer
    c=c*(1+.5*g[...,None]); c=np.where(c>.76,.76+.24*np.tanh((c-.76)/.24),c)
    for s_,v in ((18,.12),(60,.15)): c=1-(1-c)*(1-(blur(g,s_)*v)[...,None].clip(0,.6)*LK)
    z=1+.20*float(ss(-1.,N/F+.4,t)-ss(-1.,N/F+.4,0)); px,py=690*K,360*K; c=cv2.warpAffine(c.astype('f4'),np.float32([[z,0,px-z*px],[0,z,py-z*py]]),(W,H),flags=2,borderMode=1)
    k=float(ss(0,.8,t)); return (np.clip(c*(1-k+k*VG),0,1)*255+blur(np.random.default_rng(f).normal(0,5.5,(H,W)).astype('f4'),.8)[...,None]).clip(0,255).astype('u1')
if __name__=='__main__':
    with get_context('fork').Pool(4) as P:
        if 't' in sys.argv[2:]: R=P.map(kare,[0,N//3,2*N//3,N-1]); cv2.imwrite(OUT+'/ta.jpg',np.vstack([np.hstack(R[:2]),np.hstack(R[2:])])); cv2.imwrite(OUT+'/A_ilk.png',R[0])
        else:
            o=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p {OUT}/A_farbe.mp4'.split(),stdin=-1)
            for x in P.imap(kare,range(N),2): o.stdin.write(x.tobytes())
            o.stdin.close(); o.wait()
