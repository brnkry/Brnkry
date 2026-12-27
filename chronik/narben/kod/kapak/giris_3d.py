"""Narben girişi 3D: gerçek hız, yaraya kilitli takip (spur.py), yaranın kabartısından yüzey + gezen ışık, derinlikle 3D kamera (tiefe.py).
python3 giris_3d.py CIKTI A|B [t]   A: film parçası; B: kamera yaraya girer, ışığın içinden sonraki portrenin yarasından çıkar.  K: kapak karesi (kapak_e.png, 2560x1440)"""
import sys,os,cv2,numpy as np,subprocess
from multiprocessing import get_context
OUT,VAR=sys.argv[1:3]; TEST='t' in sys.argv[3:]; W,H,F=1920,1080,25; HERE=os.path.dirname(os.path.abspath(__file__)); blur=lambda a,s:cv2.GaussianBlur(a,(0,0),float(s)); mix=lambda a,b,k:a+(b-a)*k
ss=lambda a,b,t:float((lambda q:q*q*(3-2*q))(min(1.,max(0.,(t-a)/(b-a))))); LK=np.float32((1.,.96,.90))
NR=[int(n) for n in open(OUT+'/einzel.txt').read().split() if int(n)>=8]; M=len(NR); REF=NR.index(56); E=[cv2.imread(f'{OUT}/e2/{n:02d}.png',0) for n in NR]; SP=np.load(OUT+'/spur.npy').astype('f4'); TI=np.load(OUT+'/tiefe.npy',mmap_mode='r')
Q0=np.percentile(E[REF][::4,::4],(2,30,55,97)); an=lambda x:np.interp(np.arange(256),np.r_[0,np.percentile(x[::4,::4],(2,30,55,97)),255],np.r_[0,Q0,255]).astype('f4'); E=[an(x)[x].clip(0,255).astype('u1') for x in E]
Y,X=np.mgrid[0:H,0:W].astype('f4'); dis=cv2.DISOpticalFlow_create(1); hb=lambda a:cv2.resize(a,(W//2,H//2),interpolation=3)
def ruhig(i):
    o=E[i].astype('f4'); q=[o]
    for j in (i-1,i+1):
        if 0<=j<M: f=cv2.resize(blur(dis.calc(hb(E[i]),hb(E[j]),None),3),(W,H))*2; q.append(cv2.remap(E[j].astype('f4'),X+f[...,0],Y+f[...,1],1,borderMode=1))
    a=np.median(q,0).astype('f4') if len(q)==3 else np.mean(q,0).astype('f4'); return (.4*o+.6*a)
a_,b_=np.percentile(E[REF],(.8,99.5)); tn=lambda x:np.clip((x-a_)/(b_-a_),0,1)**.86
_z=np.load(OUT+'/film_ab2.npz'); AB=[_z[str(n)].astype('f4') for n in NR]
_ht=lambda b:b[(b[...,0]>5)&(b[...,1]>7)].mean(0); _z0=_ht(AB[REF]); AB=[b+(_z0-_ht(b))*np.clip(blur(((b[...,0]>3)&(b[...,1]>4)).astype('f4'),4),0,1)[...,None] for b in AB]; AB=[b*np.float32((.86,.88)) for b in AB]
def farb(x,ab): s=x.shape[::-1]; L=cv2.cvtColor(np.dstack([x]*3).astype('f4'),cv2.COLOR_BGR2Lab)[...,:1]; return cv2.cvtColor(np.dstack([L,cv2.resize(ab,s)]).astype('f4'),cv2.COLOR_Lab2BGR).clip(0,1)
fwd=lambda i:np.c_[SP[i][:,:2],SP[i][:,2]*2].astype('f4')      # yara (56. kare, 1920) -> kare i
# yaranın yüzeyi: takip edilmiş karelerin ortalaması = temiz kabartı; ışık-gölgeden yükseklik ve normal
_S=np.mean([cv2.warpAffine(E[i].astype('f4'),fwd(i),(W,H),flags=1|cv2.WARP_INVERSE_MAP) for i in range(20,M,2)],0); _D=blur(_S,1.8)-blur(_S,14)
# yalnızca gerçek yara çizgileri; yanağın geri kalanına dokunulmaz, gölge eklenmez (yara büyütülmez, yalnızca aydınlatılır)
MA=np.zeros((H,W),'f4'); [cv2.polylines(MA,[np.int32(np.float64(l)*12)],False,1,44,cv2.LINE_AA,3) for l in ([(566,446),(585,420),(602,402),(630,400),(665,401),(712,394)],[(676,326),(716,337)],[(690,372),(724,384)])]; MA=np.clip(blur(MA,10)*1.1,0,1)
_g=np.dstack([cv2.Sobel(_D,5,1,0,ksize=3),cv2.Sobel(_D,5,0,1,ksize=3)]); _g/=np.percentile(np.abs(_g[MA>.6]),93); NX,NY=-_g[...,0]*.55*MA,-_g[...,1]*.55*MA; NZ=1/np.sqrt(1+NX**2+NY**2); NX*=NZ; NY*=NZ
RI=np.clip(_D,0,None)*MA; RI=np.clip(RI/np.percentile(RI[MA>.5],95),0,1.2)**.9
def relief(d):   # d: 0..1; ışık yaranın üstünde bir yaydan geçer: (yayılan, parlak)
    p=.5-.5*np.cos(2*np.pi*(1.5*d+.30)); lx=mix(790,1180,p); ly=mix(700,430,p)-60*np.sin(np.pi*p); dx,dy=lx-X,ly-Y; r2=dx*dx+dy*dy; lz=95.; q=np.sqrt(r2+lz*lz); lx_,ly_,lz_=dx/q,dy/q,lz/q
    fa=np.exp(-r2/(2*185**2)); df=np.clip((NX*lx_+NY*ly_+NZ*lz_)-lz_,0,None); hz=lz_+1; hn=np.sqrt(lx_**2+ly_**2+hz**2); sp=np.clip((NX*lx_+NY*ly_+NZ*hz)/hn,0,1)**30
    base=.42*RI; return (df*fa*MA).astype('f4'),((sp*(.06+.94*np.clip(RI,0,1))*fa*1.35+base)*MA).astype('f4'),fa.astype('f4')
def licht(c,rel,A,kraft=1.):   # A: yara -> görüntü matrisi
    s=(c.shape[1],c.shape[0]); k=s[0]/W; df,sp,fa=[cv2.warpAffine(z,A,s,flags=1) for z in rel]; haut=np.clip((c[...,2]-c[...,0])*7,0,1)
    c=c*(1+kraft*(.55*df+.26*fa*blur(haut,3*k)).clip(-.6,2.))[...,None]; c=c+kraft*(sp*.80)[...,None]*LK*(.35+.65*np.sqrt(c.max(2,keepdims=True)))
    c=np.where(c>.82,.82+.18*np.tanh((c-.82)/.18),c)
    for r,v in ((3,.38),(14,.34),(52,.36)): c=1-(1-c)*(1-(blur(sp,r*k)*v*kraft)[...,None].clip(0,.8)*LK)
    return c.astype('f4')
def kamera(c,ti,z,px,py,ox,oy,dof=1.):   # derinlikle 3D: ön (baş) ve arka farklı kayar; arka plan hafif yumuşak
    ti=blur(cv2.resize(np.asarray(ti,'f4'),(W,H)),3); hg=np.clip((.42-ti)/.25,0,1)[...,None]; c=c*(1-hg*dof)+blur(c,5)*hg*dof
    zz=z*(1+.10*(z-1)*(ti-.5)); mx=px+(X-W/2-ox*(ti-.6))/zz; my=py+(Y-H/2-oy*(ti-.6))/zz; return cv2.remap(c.astype('f4'),mx.astype('f4'),my.astype('f4'),2,borderMode=1)
def zoomblur(c,k,cx=W/2,cy=H/2):
    if k<.004: return c
    q=cv2.resize(c,(W//2,H//2),interpolation=3); a=np.zeros_like(q); n=14
    for j in range(n): s=1+k*j/n; a+=cv2.warpAffine(q,np.float32([[s,0,cx/2*(1-s)],[0,s,cy/2*(1-s)]]),(W//2,H//2),flags=1,borderMode=1)/n
    e=min(1,k/.03); return c*(1-e)+cv2.resize(a,(W,H))*e
VG=np.clip(1.13-.45*(((X-W/2)/1260)**2+((Y-H*.48)/780)**2),.3,1)[...,None]
def ende(c,f,k): return (np.clip(c*(1-k+k*VG),0,1)*255+blur(np.random.default_rng(f).normal(0,4.2,(H,W)).astype('f4'),.7)[...,None]).clip(0,255).astype('u1')
def film(i,vor=0.):   # vor: 0..1 kameranın yaraya girişi (B)
    d=i/(M-1); c=licht(farb(tn(ruhig(i)),AB[i]),relief(d),fwd(i),1+.5*vor); sx,sy=fwd(i)@np.float32((1010,570,1))
    z=1.045+.13*ss(-.3,1.2,d)-.13*ss(-.3,1.2,0); z=z*np.exp(np.log(3.1)*vor); q=1-(1.045/z)**1.6 if vor>0 else 0.; px,py=mix(W/2+(z-1.045)*160,sx,q),mix(H/2,sy,q); px=min(max(px,W/2/z),W-W/2/z); py=min(max(py,H/2/z),H-H/2/z)
    a=-1+2*ss(-.1,1.1,d); return kamera(c,TI[i],z,px,py,26*a,-7*a)
if VAR=='B':
    os.environ.update(NB=os.path.abspath(OUT+'/../v2'),W='1920'); sys.path.insert(0,HERE+'/..'); import mpi as MP
    PO=MP.Szene('sk_por_c',mx=2400,renk=True)
    # portredeki aynı yaranın çizgisi (960x1344 fotoğraf koordinatı)
    _w,_h=PO.w,PO.h; _k=_w/960; PL=np.zeros((_h,_w),'f4'); _p=np.float64([(682,495),(662,497),(645,500),(630,512),(612,526),(598,542),(577,554)])*_k
    for (a,b),w0 in zip(zip(_p[:-1],_p[1:]),(2.2,2.8,3.4,3.6,3.2,2.2)): cv2.line(PL,tuple(np.int32(a*16)),tuple(np.int32(b*16)),1,max(1,int(w0*_k)),cv2.LINE_AA,4)
    PL=blur(PL,1.7*_k); PQ=float(np.median(PO.d[int(505*_k):int(530*_k),int(610*_k):int(650*_k)])); PX=np.mgrid[0:_h,0:_w][1].astype('f4')/_k
NP_=72; VE=22; UE=5     # portre süresi, yaraya giriş kareleri, örtüşme
def portre(j):   # yaranın içinden geri çekilir, yandan döner
    t=j/(NP_-1); e=1-(1-min(1,t*1.02))**3.2; u,v,z=mix(.660,.52,e),mix(.388,.345,e),np.exp(mix(np.log(.105),np.log(.355),e)); tx,ty,dol=mix(95,-34,e),mix(20,-6,e),mix(.5,.05,e); c,_=PO.bild((u,v,z,tx,ty,dol),fo=.62,un=6); c=c/255
    k=H/(z*PO.h)*(1+dol*PQ)/(1+dol*.62); A=np.float32([[k,0,W/2+tx*(PQ-.62)-u*PO.w*k],[0,k,H/2+ty*(PQ-.62)-v*PO.h*k]]); we=np.exp(-((PX-mix(700,560,ss(.12,.62,t)))/26)**2); g=cv2.warpAffine((PL*(.20+.85*we)).astype('f4'),A,(W,H),flags=1)
    c=c*(1+.9*g[...,None]); q=.35/z
    for r_,v_ in ((2*q,.30),(9*q,.45),(34*q,.42)): c=1-(1-c.clip(0,1))*(1-(blur(g,r_)*v_)[...,None].clip(0,.7)*LK)
    return c.astype('f4')
NA=M; N=NA if VAR=='A' else NA+NP_-UE
def kare(f):
    if VAR=='A': return ende(film(f),f,ss(0,.8,f/F))
    vor=(max(0,f-(NA-VE))/VE)**2.1 if f<NA else 1.; c=None
    if f<NA: c=film(f,vor); c=zoomblur(c,.16*vor**1.5)
    j=f-(NA-UE)
    if j>=0:
        p=portre(j); p=zoomblur(p,.20*(1-ss(0,11,j))**2); u=1. if f>=NA else ss(-1,UE,j); c=p if c is None else c*(1-u)+p*u
    b=np.exp(-((f-(NA-2.5))/(3.4 if f<NA-2.5 else 5.))**2); r2=((X-W/2)/760)**2+((Y-H/2)/520)**2; c=1-(1-c.clip(0,1))*(1-(b*.80*np.exp(-r2*(1.7-.7*b)))[...,None]*LK)      # yaradan gelen ışık
    return ende(c,f,ss(0,.8,f/F))
if __name__=='__main__':
    if VAR=='K':   # kapak: 56. kare, 2560x1440
        x=cv2.imread(OUT+'/kapak_e.png',0).astype('f4'); x=np.interp(x,np.percentile(x,(.6,2,30,55,97,99.6)),np.percentile(E[REF],(.6,2,30,55,97,99.6))).astype('f4'); k=2560/1920; A=np.float32([[k,0,0],[0,k,0]]); c=farb(tn(x),AB[REF]); c=licht(c,relief(.10),A,1.25)
        ti=cv2.resize(np.asarray(TI[REF],'f4'),(2560,1440)); hg=np.clip((.42-blur(ti,4))/.25,0,1)[...,None]; c=c*(1-hg)+blur(c,6)*hg; c=c+.35*(c-blur(c,1.6)); cv2.imwrite(OUT+'/kapak_bild.png',(c.clip(0,1)*255)); sys.exit()
    cv2.setNumThreads(1)
    with get_context('fork').Pool(4) as P:
        if TEST: I=[0,14,28,54] if VAR=='A' else [48,51,53,55,58,64,76,121]; R=[cv2.resize(x,(960,540),interpolation=3) for x in P.map(kare,I)]; cv2.imwrite(f'{OUT}/t3_{VAR}.jpg',np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]))
        else:
            o=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -movflags +faststart {OUT}/Giris3D_{VAR}.mp4'.split(),stdin=-1)
            for x in P.imap(kare,range(N),2): o.stdin.write(x.tobytes())
            o.stdin.close(); o.wait()
