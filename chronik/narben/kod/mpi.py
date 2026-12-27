"""Gerçek 3D kamera: foto + derinlik -> katmanlar (arkaları doldurulmuş) -> kamera gezer. Kamera: u,v (merkez), z (ekran yüksekliği / foto yüksekliği), tx,ty (yan kayma px), dol (ileri), odak derinliği"""
import cv2,numpy as np,os,sys,subprocess,math
from multiprocessing import get_context
cv2.setNumThreads(1); D=os.environ.get('NB',os.path.dirname(os.path.abspath(__file__))); W=int(os.environ.get('W',1920)); H=W*9//16; F=25; K=W/1920; NP=30
ss=lambda a,b,t:(lambda q:q*q*(3-2*q))(min(1.,max(0.,(t-a)/(b-a)))); mix=lambda a,b,k:a+(b-a)*k
YY,XX=np.mgrid[0:H,0:W].astype('f4'); VG=np.clip(1.16-.62*(((XX-W/2)/(1250*K))**2+((YY-H*.48)/(760*K))**2),.12,1)[...,None]
def fill(im,m):   # im: f4 renk, m: geçerli maske -> boşlukları komşudan doldur
    py=[(im*m[...,None],m)]
    while min(py[-1][1].shape)>4: a,b=py[-1]; s=(max(1,a.shape[1]//2),max(1,a.shape[0]//2)); py.append((cv2.resize(a,s,interpolation=3),cv2.resize(b,s,interpolation=3)))
    a,b=py[-1]; c=a/np.maximum(b,1e-4)[...,None]
    for a,b in py[-2::-1]: u=cv2.resize(c,(a.shape[1],a.shape[0]),interpolation=1); k=np.clip(b,0,1)[...,None]; c=np.where(k>1e-3,a/np.maximum(k,1e-3),0)*k+u*(1-k)
    return c
def ton(im,renk,he=1.):
    g=cv2.cvtColor(im,6).astype('f4'); lo,hi=np.percentile(g,(.7,99.6)); hi=lo+(hi-lo)*he; f=lambda x:np.clip((x-lo)/(hi-lo),0,1)
    if renk: q=f(im.astype('f4')); y=q@np.array((.114,.587,.299),'f4'); q=y[...,None]+(q-y[...,None])*(.62 if renk is True or renk==1 else renk)
    else: q=np.dstack([f(g)]*3)
    if renk and renk!=1: q=np.clip(q,0,1)**.90; return np.clip(q*np.array((.985,.99,1.),'f4')+np.array((.022,.019,.017),'f4')*(1-q),0,1)*245      # Boran'ın renklendirdiği foto: renkler olduğu gibi
    q=np.clip(q,0,1)**1.12; return np.clip(q*np.array((1.02,.97,.90),'f4')*(1-.10*(1-q))+np.array((.035,.024,.017),'f4')*(1-q),0,1)*245
class Szene:
    def __init__(s,n,mx=2300,renk=False,gam=1.,entz=0,rand=0,flach=0,he=1.):
        im=cv2.imread(f'{D}/../d3/{n}.jpg'); d=cv2.imread(f'{D}/../d3/{n}_d.png',0).astype('f4')/255; k=min(1.,mx/im.shape[1]); im=cv2.resize(im,None,fx=k,fy=k,interpolation=3) if k<1 else im
        if im.shape[1]<1800: im=cv2.resize(im,None,fx=1800/im.shape[1],fy=1800/im.shape[1],interpolation=2)
        if entz: im=cv2.fastNlMeansDenoisingColored(im,None,entz,entz,5,11)
        s.h,s.w=im.shape[:2]; d=cv2.medianBlur((cv2.resize(d,(s.w,s.h))*255).astype('u1'),7).astype('f4')/255; d=d**gam
        # kenarda ara değer kalmasın: ya ön ya arka
        ks=int(s.w/95)|1; a,b=cv2.erode(d,np.ones((ks,ks))),cv2.dilate(d,np.ones((ks,ks))); d=np.where(b-a>.06,np.where(d>a*.72+b*.28,b,a),d); d=cv2.medianBlur(cv2.medianBlur((d*255).astype('u1'),7),7).astype('f4')/255; s.d=d
        d=cv2.bilateralFilter(d,0,.05,s.w/420) if flach else d; s.d=d; jr=int(s.w/130)|1; J=((cv2.dilate(d,np.ones((jr,jr)))-d)>.055).astype('u1')
        im=ton(im,renk,he); s.P=[]; e=1/NP
        el=lambda r:cv2.getStructuringElement(2,(2*r+1,2*r+1)); R=int(s.w*.045); u2=lambda a,r:cv2.resize(cv2.dilate(cv2.resize(a,None,fx=.25,fy=.25,interpolation=3),el(max(1,r//4))),(s.w,s.h),interpolation=0)
        for k in range(NP):
            lo=k*e; own=((d>=lo)&(d<lo+e)).astype('u1') if k<NP-1 else (d>=lo).astype('u1')
            if own.sum()<40: continue
            near=(d>=lo+e).astype('u1')
            if k==0: al=np.ones((s.h,s.w),'f4')
            else:
                gr=cv2.morphologyEx(own,cv2.MORPH_OPEN,el(max(2,s.w//500))); al=own|(near&cv2.dilate(own,el(9)))|(near&u2(gr,R)); al=cv2.GaussianBlur(al.astype('f4'),(0,0),.8)
            val=((d>=lo-1.5*e)&(d<lo+2.6*e)).astype('u1')&(1-J)
            if val.sum()<200: val=own
            c=fill(im,val.astype('f4')); c=np.where((val>0)[...,None],im,c)
            if rand: x=np.arange(s.w)/s.w; c=c*(np.clip(np.minimum(x,1-x)/rand,0,1)**.8)[None,:,None]
            s.P.append((lo+e/2,np.dstack([c,al*255]).clip(0,255).astype('u1')))
    def bild(s,cam,fo=None,un=0.,licht=None):
        u,v,z,tx,ty,dol=cam; tx*=K; ty*=K; un*=K; o=np.zeros((H,W,3),'f4'); S=H/(z*s.h); zf=cam_f=.5 if fo is None else fo; Zm=np.zeros((H,W),'f4')
        for q,p in s.P:
            k=S*(1+dol*q)/(1+dol*zf); r=abs(q-zf)*un; X=W/2+tx*(q-zf)-u*s.w*k; Y=H/2+ty*(q-zf)-v*s.h*k; M=np.float32([[k,0,X],[0,k,Y]]); a=cv2.warpAffine(p,M,(W,H),flags=1 if k>.6 else cv2.INTER_AREA,borderMode=cv2.BORDER_CONSTANT if q>1.5/NP else cv2.BORDER_REPLICATE)
            if r>1.2: f=2 if r<5 else 4; a=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(W//f,H//f),interpolation=3),(0,0),r/f),(W,H))
            m=a[...,3:].astype('f4')/255; o=o*(1-m)+a[...,:3]*m; Zm=Zm*(1-m[...,0])+q*m[...,0]
        if fo is not None:
            k=S*(1+dol*Zm)/(1+dol*zf); mx,my=(XX-W/2-tx*(Zm-zf))/k+u*s.w,(YY-H/2-ty*(Zm-zf))/k+v*s.h; Zm=cv2.remap(cv2.GaussianBlur(s.d,(0,0),2),mx.astype('f4'),my.astype('f4'),1,borderMode=cv2.BORDER_REPLICATE)
        return o,Zm
def strahlen(o,cx,cy,k,thr=190):   # pencere ışığı huzmeleri
    q=cv2.resize(np.clip(o.max(2)-thr,0,60),(W//4,H//4),interpolation=3); a=q.copy(); s=1.
    for i in range(5): s=1+.05*2**i; a=(a+cv2.warpAffine(a,np.float32([[s,0,cx/4*(1-s)],[0,s,cy/4*(1-s)]]),(W//4,H//4)))*.5
    return o+cv2.resize(cv2.GaussianBlur(a,(0,0),2),(W,H))[...,None]*k*np.array((1.,.93,.84),'f4')
ST=np.random.default_rng(4).random((150,5))
def staub(o,t,k=1.,tx=0):
    l=np.zeros((H//2,W//2),'f4')
    for a,b,c,e,f in ST: x=((a*W+(c-.5)*40*t+tx*(.4+1.2*e))%W)/2; y=((b*H+(9+18*e)*t+12*math.sin(t*.8+f*9))%H)/2; cv2.circle(l,(int(x*8),int(y*8)),int((.6+2.6*e*e)*8),float(.12+.3*f),-1,16,3)
    return o+cv2.resize(cv2.GaussianBlur(l,(0,0),1.1),(W,H))[...,None]*k*np.array((150,140,125),'f4')
GR=[cv2.resize(np.random.default_rng(i).normal(0,6,(H*2//3,W*2//3)).astype('f4'),(W,H)) for i in range(4)]
def fin(o,f): return np.clip(o*VG+GR[f%4][...,None],0,255).astype('u1')
def bump(o,Zm,lx,ly,k):  # gezen yan ışık, hacim derinlikten
    z=cv2.GaussianBlur(cv2.resize(Zm,(W//2,H//2)),(0,0),9)*300; gx,gy=cv2.Sobel(z,5,1,0,ksize=3)/8,cv2.Sobel(z,5,0,1,ksize=3)/8; gx,gy=[cv2.resize(cv2.GaussianBlur(np.clip(a,-3,3),(0,0),3),(W,H)) for a in(gx,gy)]
    dx,dy=(XX-lx*K)/(900*K),(YY-ly*K)/(900*K); n=np.sqrt(gx*gx+gy*gy+1); q=np.sqrt(dx*dx+dy*dy+.55); dif=(gx*dx+gy*dy+.74)/(n*q); return o*(1-k+k*np.clip(1.35*dif*np.exp(-(dx*dx+dy*dy)*.55)+.10,0,1.2))[...,None]
# ---- sahneler: (dosya ayarı, süre, kamera(t))
def s1(S,t):   # salona giriş
    p=ss(-.6,4.6,t); o,Z=S.bild((mix(.5,.535,p),mix(.44,.62,p),mix(.72,.46,p),mix(-45,30,p),mix(26,-10,p),mix(-.10,.17,p)),fo=.30,un=5); return staub(strahlen(o,W/2,H*.1,.34),t,.9)*1.12
def s2(S,t):   # iki düellocu
    p=ss(-1.,5.4,t); o,Z=S.bild((mix(.556,.590,p),mix(.61,.645,p),mix(.42,.35,p),mix(62,-62,p),0,mix(-.05,.08,p)),fo=.42,un=4); o=o*(.62+.75*np.exp(-((XX-W*.5)/560)**2-((YY-H*.5)/480)**2))[...,None]; return staub(strahlen(o,W/2,0,.22),t+9,1.)
def s3(S,t):   # sargılı öğrenciler
    p=ss(-.8,4.6,t); o,Z=S.bild((mix(.47,.56,p),.47,mix(.78,.62,p),mix(110,-110,p),0,mix(0,.18,p)),fo=.62,un=0); return staub(bump(o,Z,mix(100,1750,p),180,.45),t+4,.8)
def s4(S,t):   # Closs tablosu
    p=ss(-.8,4.8,t); o,Z=S.bild((mix(.46,.50,p),mix(.60,.62,p),mix(.74,.56,p),mix(55,-50,p),0,mix(-.05,.12,p)),fo=.35,un=7); return staub(o,t+2,1.1)
def s5(S,t):   # portre
    p=ss(-.8,5.,t); o,Z=S.bild((mix(.50,.535,p),mix(.36,.40,p),mix(.50,.31,p),mix(100,-100,p),0,mix(0,.10,p)),fo=.62,un=0); return staub(bump(o,Z,mix(300,1750,p),mix(160,330,p),.38),t+6,.7)
SZ=[('m25',dict(mx=2600,flach=1),s1,4.4),('m25',dict(mx=3000,flach=1),s2,4.8),('juden06',dict(rand=.05),s3,3.8),('clo',dict(renk=True,flach=1),s4,4.0),('sk_por',dict(rand=.16),s5,4.4)]
def job(a):
    i,ts=a; n,kw,fn,_=SZ[i]; S=Szene(n,**kw); return [cv2.resize(fin(fn(S,t),j),(960,540),interpolation=3) for j,t in enumerate(ts)]
def seg(a):
    i,f0,f1=a; fn=SZ[i][2]; p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 16 -preset fast -pix_fmt yuv420p {D}/s{i}_{f0:03d}.mp4'.split(),stdin=-1)
    for f in range(f0,f1): p.stdin.write(fin(fn(G,f/F),f).tobytes())
    p.stdin.close(); p.wait()
if __name__=='__main__':
    if sys.argv[1]=='t':
        with get_context('fork').Pool(3) as p: R=p.map(job,[(i,(.1,SZ[i][3]-.1)) for i in map(int,sys.argv[2:])],1)
        cv2.imwrite(D+'/mpi.jpg',np.vstack([np.hstack(r) for r in R]))
    else:
        l=''
        for i in map(int,sys.argv[2:]):
            n,kw,fn,du=SZ[i]; G=Szene(n,**kw); N=int(du*F); E=np.linspace(0,N,5).astype(int)
            with get_context('fork').Pool(4) as p: p.map(seg,[(i,E[j],E[j+1]) for j in range(4)],1)
            print(i,flush=True)
