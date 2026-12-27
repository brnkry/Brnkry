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
def kamera(c,ti,z,px,py,ox,oy,dof=1.,th=0.):   # derinlikle 3D: ön (baş) ve arka farklı kayar; arka plan hafif yumuşak
    ti=blur(cv2.resize(np.asarray(ti,'f4'),(W,H)),3); hg=np.clip((.42-ti)/.25,0,1)[...,None]; c=c*(1-hg*dof)+blur(c,5)*hg*dof
    zz=z*(1+.10*(z-1)/z**1.6*(ti-.5)); dx,dy=(X-W/2-ox*(ti-.6))/zz,(Y-H/2-oy*(ti-.6))/zz; ct,st=np.cos(th),np.sin(th); mx=px+ct*dx+st*dy; my=py-st*dx+ct*dy; return cv2.remap(c.astype('f4'),mx.astype('f4'),my.astype('f4'),2,borderMode=1)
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
if VAR in 'BC':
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
# ---- C: yaradan yaraya. Işık çizgisi yarayı çizer, ekranda kalır, portredeki aynı yaraya oturur; portre yaradan dışa doğru açılır
if VAR=='C':
    def dicht(p,n=90): p=np.float64(p); l=np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]; l/=l[-1]; u=np.linspace(0,1,n); q=np.c_[np.interp(u,l,p[:,0]),np.interp(u,l,p[:,1])]; k=np.exp(-.5*(np.arange(-9,10)/3.5)**2); k/=k.sum(); e=np.pad(q,((9,9),(0,0)),mode='reflect',reflect_type='odd'); return np.c_[np.convolve(e[:,0],k,'valid'),np.convolve(e[:,1],k,'valid')]
    PF=dicht(np.float64([(566,446),(585,420),(602,402),(630,400),(665,401),(712,394)])*1.5); PP=dicht(_p[::-1])     # ikisi de ağızdan kulağa
    chord=lambda q:q[-1]-q[0]; wink=lambda v:np.arctan2(v[1],v[0]); T0,T1=22,NA-1; NC=NA+72
    _Q=np.array([PF@fwd(i)[:,:2].T+fwd(i)[:,2] for i in range(M)]); _k=np.exp(-.5*(np.arange(-3,4)/1.1)**2); _k/=_k.sum(); _e=np.pad(_Q,((3,3),(0,0),(0,0)),mode='edge'); QF=sum(_k[j]*_e[j:j+M] for j in range(7))    # kare titremesi süzülür
    LP=float(np.hypot(*chord(PP)))
    def camF(i):
        v=ss(T0,T1,i); d=i/(M-1); z=1.045+.05*d; z=z*np.exp(np.log(2.75)*v); m=QF[i].mean(0); q=1-(1.045/z)**1.7 if v>0 else 0.; px,py=mix(W/2+60*d,m[0],q),mix(H/2,m[1],q); th=v*(wink(chord(PP))-wink(chord(QF[i]))); R=abs(th); hw=(W/2*np.cos(R)+H/2*np.sin(R))/z; hh=(H/2*np.cos(R)+W/2*np.sin(R))/z
        px=min(max(px,min(hw,W/2)),max(W-hw,W/2)); py=min(max(py,min(hh,H/2)),max(H-hh,H/2)); a=-1+2*ss(-.1,1.1,d); return z,px,py,26*a*(1-v),-7*a*(1-v),th
    def scrF(i):
        z,px,py,ox,oy,th=camF(i); ct,st=np.cos(th),np.sin(th); d=QF[i]-(px,py); ti=cv2.resize(np.asarray(TI[i],'f4'),(W,H)); t=float(np.median([ti[int(np.clip(b,0,H-1)),int(np.clip(a,0,W-1))] for a,b in QF[i]])); zz=z*(1+.10*(z-1)/z**1.6*(t-.5)); return np.c_[ct*d[:,0]-st*d[:,1],st*d[:,0]+ct*d[:,1]]*zz+(W/2+ox*(t-.6),H/2+oy*(t-.6))
    DO=.30; fak=lambda dol:(1+dol*PQ)/(1+dol*.62)
    def camP(f):   # örtüşmede portrenin yarası filmdekinin tam üstünde (yer, boy, açı); sonra yumuşakça geri çekilir
        q=scrF(min(f,NA-1)); k=float(np.hypot(*chord(q)))/LP; z=H/(k*PO.h)*fak(DO); m=q.mean(0); c=PP.mean(0); u=(c[0]-(m[0]-W/2)/k)/PO.w; v=(c[1]-(m[1]-H/2)/k)/PO.h
        e=0. if f<NA else ss(0,1,(1-(1-(f-NA+1)/(NC-NA))**1.5)); return mix(u,.52,e),mix(v,.345,e),float(np.exp(mix(np.log(z),np.log(.355),e))),-34*e+70*np.sin(np.pi*e),-6*e+16*np.sin(np.pi*e),mix(DO,.05,e)
    def scrP(f): u,v,z,tx,ty,dol=camP(f); k=H/(z*PO.h)*fak(dol); return np.c_[W/2+tx*(PQ-.62)+(PP[:,0]-u*PO.w)*k,H/2+ty*(PQ-.62)+(PP[:,1]-v*PO.h)*k]
    RNG=np.random.default_rng(11).random((420,8))
    def linie(f,q,q_alt):   # çizgi + üstünde gezen parıltı + 3D kıvılcımlar
        o=np.zeros((H,W),'f4'); hell=np.zeros((H,W),'f4'); n=len(q); L=float(np.hypot(*chord(q))); kopf=mix(-.05,1.08,ss(16,40,f)); ab=1-.90*ss(NA+16,NA+52,f); stark=ss(16,24,f)*ab; br=max(1.6,min(6.,L/150)); s_=np.linspace(0,1,n)
        pu=((f*.034)%1.5)-.2; hl=.62+.20*np.sin(s_*37+f*.55)*np.sin(s_*17-f*.31)+.95*np.exp(-((s_-pu)/.07)**2)*(f>40)+1.3*np.exp(-((s_-kopf)/.05)**2); tap=np.clip(np.minimum(s_,1-s_)/.16,0,1)**.7
        nr=np.random.default_rng(5); no=lambda k:np.interp(s_,np.linspace(0,1,k),nr.random(k)); t_=np.gradient(q,axis=0); nv=np.c_[-t_[:,1],t_[:,0]]/np.maximum(np.hypot(t_[:,0],t_[:,1]),1e-3)[:,None]; q=q+nv*((no(26)-.5)*L*.022+(no(60)-.5)*L*.009)[:,None]; dw=.35+1.1*no(34); hl=hl*(.45+.85*no(48))
        for j in range(n-1):
            if s_[j]>kopf: break
            cv2.line(o,tuple(np.int32(q[j]*16)),tuple(np.int32(q[j+1]*16)),float(hl[j]*stark*(.35+.65*tap[j])),max(1,int(round(br*1.25*dw[j]*(.45+.75*tap[j])))),cv2.LINE_AA,4)
        for a,b,c,e,g,h,l,m in RNG:   # kıvılcım: doğum, yer, yön, derinlik
            t0=20+a*(NA+36-20); al=(f-t0)/(12+20*c)
            if not 0<=al<1: continue
            sp=min(b,max(0.,kopf-.01)) if f<44 else b
            if t0<40: sp=float(np.clip(mix(-.05,1.08,ss(16,40,t0))-.04*b,0,1))
            p=q[int(sp*(n-1))]; tief=.35+1.9*e*e; sc=L/620; w=-np.pi/2+(g-.5)*3.6; weg=(1-(1-al)**2)*(60+230*h)*tief*sc; x=p[0]+np.cos(w)*weg+9*np.sin(al*7+l*6); y=p[1]+np.sin(w)*weg*.8-26*al*tief*sc+70*al*al*sc
            hz=(1-al)**1.3*min(1,al*9)*(.55+.45*np.sin(f*(.8+m)+l*6))*stark*1.7; rr=(1.1+2.1*tief*(.5+m))*max(.6,sc); ziel=hell if tief>1.5 else o
            v=(np.cos(w)*2.2*tief,np.sin(w)*2.2*tief+1.5*al); cv2.line(ziel,(int((x-v[0])*16),int((y-v[1])*16)),(int((x+v[0])*16),int((y+v[1])*16)),float(max(hz,0)),max(1,int(rr)),cv2.LINE_AA,4)
        return np.maximum(o,0)+blur(hell,3.2)*1.5
    def tongleich():   # portre teni geçişte filmdeki tene yaklaşır
        f=NA-6; z,px,py,ox,oy,th=camF(f); a=kamera(farb(tn(E[f].astype('f4')),AB[f]),TI[f],z,px,py,ox,oy,0.,th); u,v,zz,tx,ty,dol=camP(f); b=PO.bild((u,v,zz,tx,ty,dol),fo=.62)[0]/255; m=np.zeros((H,W),'u1'); cv2.polylines(m,[np.int32(scrP(f))],False,1,230); m=(m>0)&(X<scrP(f)[-1,0]); return np.clip(np.median(a[m],0)/np.median(b[m],0),.85,1.75).astype('f4')
    TG=tongleich(); print('ten',TG)
    def kare_c(f):
        c=None; w=ss(NA-20,NA+1,f)
        if f<NA: i=f; z,px,py,ox,oy,th=camF(i); b=licht(farb(tn(ruhig(i)),AB[i]),relief(i/(M-1)),fwd(i),1.-.55*ss(24,44,f)); c=kamera(b,TI[i],z,px,py,ox,oy,1.,th); q=scrF(i)
        if f>=NA-20:
            u,v,z,tx,ty,dol=camP(f); p,_=PO.bild((u,v,z,tx,ty,dol),fo=.62,un=6); p=p/255; p=p*(1+(mix(TG,mix(TG,np.ones(3,'f4'),.6),ss(NA+4,NA+50,f))-1)*(np.clip(1-1.25*p.mean(2,keepdims=True),0,1))); p=np.where(p>.78,.78+.22*np.tanh((p-.78)/.22),p).astype('f4'); q2=scrP(f)
            if c is None: c,q=p,q2
            else:
                m=np.zeros((H//4,W//4),'u1'); cv2.polylines(m,[np.int32(q2/4)],False,255,2); D=cv2.resize(cv2.distanceTransform(255-m,cv2.DIST_L2,5)*4,(W,H)); D=D*(1+.10*np.sin(np.arctan2(Y-H/2,X-W/2)*3+f*.12)); R=1450*w**1.6-60; ma=np.clip((R-D)/260+.5,0,1); ma=ma*ma*(3-2*ma); rand=np.exp(-((D-R)/80)**2)*np.sin(np.pi*min(1,w*1.02))
                c=c*(1-ma[...,None])+p*ma[...,None]; c=c*(1+.65*rand[...,None]*LK)+.07*rand[...,None]*LK; c=np.where(c>.8,.8+.2*np.tanh((c-.8)/.2),c); q=mix(q,q2,w)
        l=linie(f,q,None) if f>=15 else 0.
        if f>=15:
            sc=min(1.6,max(.5,float(np.hypot(*chord(q)))/620)); dk=.30*ss(24,42,f)*(1-ss(NA+4,NA+34,f)); r2=((X-W/2)/1000)**2+((Y-H/2)/640)**2; c=c*(1-dk*np.clip(r2,0,1))[...,None]     # kenarlar kararır, çizgi öne çıkar
            c=c+l[...,None]*LK*.95
            for r_,v_ in ((3*sc,.55),(12*sc,.55),(46*sc,.60),(150*sc,.38)):
                g=blur(cv2.resize(l,(W//4,H//4),interpolation=3),max(.6,r_/4)) if r_>8 else blur(l,r_); g=cv2.resize(g,(W,H)) if r_>8 else g; c=1-(1-c.clip(0,1))*(1-(g*v_*(1+r_/14))[...,None].clip(0,.85)*LK)
        return ende(c,f,ss(0,.8,f/F))
    N=NC; kare=kare_c
# ---- D: çizgi yok. Yaranın kendisi görüntüden ayrılıp öne çıkar ve ışıldar; hızlı geçişle yeni görseldeki aynı yaraya; yüz ortak noktalar üzerinden dönerek oturur
if VAR in 'DE':
    P0=cv2.resize(cv2.imread(OUT+'/../d3/sk_neu.jpg'),(W,H),interpolation=3).astype('f4')/255; PG=cv2.cvtColor((P0*255).astype('u1'),6).astype('f4'); PTI=cv2.imread(OUT+'/../d3/sk_neu_d.png',0).astype('f4')/255; PTI=cv2.dilate(cv2.resize(PTI,(960,540),interpolation=3),np.ones((9,9)))
    LF=np.float64([(694,377),(898,380),(655,407),(370,465),(576,643),(639,613),(444,613),(761,809),(1163,745),(1205,343),(1126,724),(1089,433),(528,1073),(849,669),(903,603),(997,601),(1068,591),(1014,489),(1074,505)])     # film, 56. kare
    LP_=np.float64([(1046,304),(1194,322),(1009,322),(710,317),(909,624),(993,587),(777,597),(1105,809),(1617,634),(1733,148),(1559,655),(1506,299),(898,1067),(1246,648),(1325,572),(1430,515),(1517,493),(1480,421),(1554,407)])   # yeni görsel
    def flaeche(G,linien,br,kr):
        m=np.zeros((H,W),'f4'); [cv2.polylines(m,[np.int32(np.float64(l)*8)],False,1,br,cv2.LINE_AA,3) for l in linien]; m=np.clip(blur(m,br*.22)*1.1,0,1); D=blur(G,1.6)-blur(G,13); g=np.dstack([cv2.Sobel(D,5,1,0,ksize=3),cv2.Sobel(D,5,0,1,ksize=3)]); g/=np.percentile(np.abs(g[m>.6]),93); nx,ny=-g[...,0]*kr*m,-g[...,1]*kr*m; nz=1/np.sqrt(1+nx**2+ny**2); r=np.clip(D,0,None)*m; r=np.clip(r/np.percentile(r[m>.5],95),0,1.2)**.9; return nx*nz,ny*nz,nz,r,m
    FF=(NX,NY,NZ,RI,MA); HAUPT=[(1194,676),(1246,648),(1300,597),(1342,560),(1416,518),(1480,505),(1517,493)]; OBEN=[(1445,436),(1480,421),(1554,407)]; UNTEN=[(1194,676),(1147,729),(1131,787),(1105,835),(1089,883),(1041,935),(1015,994),(994,1041)]
    FP=flaeche(PG,[HAUPT,OBEN,UNTEN],40,.5)
    def rel(FL,lx,ly,base,rad=185.):
        nx,ny,nz,ri,ma=FL; dx,dy=lx-X,ly-Y; r2=dx*dx+dy*dy; q=np.sqrt(r2+95**2); a,b,c=dx/q,dy/q,95/q; fa=np.exp(-r2/(2*rad**2)); df=np.clip(nx*a+ny*b+nz*c-c,0,None); hz=c+1; sp=np.clip((nx*a+ny*b+nz*hz)/np.sqrt(a*a+b*b+hz*hz),0,1)**30; return (df*fa*ma).astype('f4'),((sp*(.06+.94*np.clip(ri,0,1))*fa*1.35+base*ri)*ma).astype('f4'),fa.astype('f4')
    def heb(FL): m=cv2.dilate(FL[4],cv2.getStructuringElement(2,(25,25))); return np.clip(blur(m,11),0,1)      # öne çıkan parça: yara + çevresindeki ten, yumuşak kenar
    HF=heb(FF); FPh=flaeche(PG,[HAUPT,OBEN],40,.5); HP=heb(FPh); TC=NA-3.5; T0,T1=16,NA+1; ND=NA+103
    _k=np.exp(-.5*(np.arange(-3,4)/1.1)**2); _k/=_k.sum(); tp=lambda A,q:np.float64(q)@A[:,:2].T+A[:,2]; SF=np.float64([(849,669),(1068,591)]); SPp=np.float64([(1246,648),(1517,493)])
    _Q=np.array([tp(fwd(i),SF) for i in range(M)]); _e=np.pad(_Q,((3,3),(0,0),(0,0)),mode='edge'); QF=sum(_k[j]*_e[j:j+M] for j in range(7)); ch=lambda q:q[1]-q[0]; wi=lambda v:np.arctan2(v[1],v[0]); la=lambda v:float(np.hypot(*v))
    def clamp(z,px,py,th): R=abs(th); hw=(W/2*np.cos(R)+H/2*np.sin(R))/z; hh=(H/2*np.cos(R)+W/2*np.sin(R))/z; return min(max(px,min(hw,W/2)),max(W-hw,W/2)),min(max(py,min(hh,H/2)),max(H-hh,H/2))
    def camF(f):
        i=min(int(f),M-1); v=min(1,max(0,(f-T0)/(T1-T0)))**2.0; d=i/(M-1); z=(1.045+.05*d)*np.exp(np.log(2.9)*v); m=QF[i].mean(0); q=1-(1.045/z)**1.7 if v>0 else 0.; th=0.; px,py=clamp(z,mix(W/2+60*d,m[0],q),mix(H/2,m[1],q),th); a=-1+2*ss(-.1,1.1,d); return z,px,py,26*a*(1-v),-7*a*(1-v),th
    def scr(cam,q,t=.6): z,px,py,ox,oy,th=cam; d=np.float64(q)-(px,py); ct,st=np.cos(th),np.sin(th); return np.c_[ct*d[:,0]-st*d[:,1],st*d[:,0]+ct*d[:,1]]*z+(W/2+ox*(t-.6),H/2+oy*(t-.6))
    CE=camF(NA-1); QE=scr(CE,QF[-1])
    ZP=la(ch(QE))/la(ch(SPp)); _m=SPp.mean(0); PM=clamp(ZP,*(_m-(QE.mean(0)-(W/2,H/2))/ZP),0.); Z1=1.09; PE=clamp(Z1,W/2+14,H/2-4,0.)
    def camP(f):   # portre hep dik ve sabit: tek bir noktadan yavaş geri çekilme (merkez 1/z ile doğrusal, savrulma yok)
        a=min(1,max(0.,(f-TC)/(ND-1-TC))); e=.35*a+.65*(a*a*(3-2*a)); z=float(np.exp(mix(np.log(ZP),np.log(Z1),e))); q=(1/z-1/ZP)/(1/Z1-1/ZP); return z,mix(PM[0],PE[0],q),mix(PM[1],PE[1],q),mix(-7,7,e),0.,0.
    def hebe(c4,l,mit):   # l 0..1: yara öne gelir; arkası yumuşar, kararır, rengi çekilir
        c,m=c4[...,:3],np.clip(c4[...,3],0,1)
        if l<.01: return c,c,np.zeros((H,W),'f4')
        k=1+.17*l; S=np.float32([[k,0,mit[0]*(1-k)],[0,k,mit[1]*(1-k)-16*l]]); lc=cv2.warpAffine(c,S,(W,H),flags=1,borderMode=1); lm=cv2.warpAffine(m,S,(W,H),flags=1); sh=cv2.warpAffine(m,np.float32([[k,0,mit[0]*(1-k)+20*l],[0,k,mit[1]*(1-k)+30*l]]),(W,H),flags=1)
        g=cv2.resize(blur(cv2.resize(c,(W//2,H//2),interpolation=3),.5+6.5*l),(W,H)); g=mix(g,g.mean(2,keepdims=True),.22*l)*(1-.42*l); g=g*(1-.50*l*blur(sh,16)[...,None]); a=np.clip(lm*1.25,0,1)[...,None]*min(1,l*3); lc=lc+.30*l*(lc-blur(lc,7)); return g.astype('f4'),(lc*(1+.05*l)).astype('f4'),a[...,0].astype('f4')
    lif=lambda q,l:(q-q.mean(0))*(1+.17*l)+q.mean(0)-(0,16*l)
    def bildF(f):
        i=min(int(f),M-1); v=ss(14,NA-4,f); p=.5-.5*np.cos(2*np.pi*(1.5*i/(M-1)+.30)); R=rel(FF,mix(850,1120,p),mix(660,500,p),.34+.10*v,185-45*v); c=licht(farb(tn(ruhig(i)),AB[i]),R,fwd(i),1-.18*v); m=cv2.warpAffine(HF,fwd(i),(W,H),flags=1); cam=camF(f); o=kamera(np.dstack([c,m]),TI[i],*cam[:5],1.,cam[5]); l=ss(18,NA-7,f); q=scr(cam,QF[i]); return hebe(o,l,q.mean(0)),lif(q,l)
    PFAD=np.float64(HAUPT[::-1]+UNTEN[1:])
    def bildP(f):
        g=max(0.,f-TC); u=ss(10,95,g); s_=u*(len(PFAD)-1); j=min(int(s_),len(PFAD)-2); lx,ly=mix(PFAD[j],PFAD[j+1],s_-j); aus=(1-ss(14,ND-4-TC,g))**.65     # ışıltı portre boyunca yavaşça söner
        R=rel(FP,lx,ly,.36*aus,190); c=licht(P0,R,np.float32([[1,0,0],[0,1,0]]),.75*aus); cam=camP(f); o=kamera(np.dstack([c,HP]),PTI,*cam[:5],0.,0.); l=1-ss(9,46,g); q=scr(cam,SPp); return hebe(o,l,q.mean(0)),lif(q,l)
    def leg(L_,A_,von,nach):   # yalnızca yara parçası: döner, boyu değişir, yerine oturur
        d0,d1=ch(von),ch(nach); k=la(d1)/la(d0); t=wi(d1)-wi(d0); C=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])*k; S=np.float32(np.c_[C,nach.mean(0)-C@von.mean(0)]); return cv2.warpAffine(L_,S,(W,H),flags=1,borderMode=1),cv2.warpAffine(A_,S,(W,H),flags=1)
    def kare_d(f):
        w=ss(TC-2.2,TC+2.2,f); v=ss(TC-5,TC+10,f)
        if v<=0: (g,lc,a),_=bildF(f)
        elif w>=1 and v>=1: (g,lc,a),_=bildP(f)
        else:
            (gb,lb,ab),qb=bildP(f); (ga,la_,aa),qa=bildF(f) if f<NA else (*[bildF(NA-1)[0]],bildF(NA-1)[1]); e0,e1=ch(qa),ch(qb); t=mix(wi(e0),wi(e1),v); n=np.exp(mix(np.log(la(e0)),np.log(la(e1)),v)); m=mix(qa.mean(0),qb.mean(0),v); h=np.array([np.cos(t),np.sin(t)])*n/2; q=np.array([m-h,m+h])
            x=ss(TC-3.5,TC+4.5,f); La,Aa=leg(la_,aa,qa,q); Lb,Ab=leg(lb,ab,qb,q); Aa,Ab=Aa*(1-x),Ab*x; a=Aa+Ab; lc=(La*Aa[...,None]+Lb*Ab[...,None])/np.maximum(a,1e-4)[...,None]; g=ga*(1-w)+gb*w
        c=g*(1-a[...,None])+lc*a[...,None]; bl=np.exp(-((f-TC)/(2.0 if f<TC else 4.5))**2); mt=QE.mean(0); r2=((X-mt[0])/620)**2+((Y-mt[1])/300)**2; c=1-(1-c.clip(0,1))*(1-(bl*.34*np.exp(-r2))[...,None]*LK)
        return ende(c,f,ss(0,.8,f/F))
    N=ND; kare=kare_d
# ---- E: kamera yaranın içine girer, ortam kararır, ışığı yalnızca yara verir. Parlayan yara iki görüntüde birebir aynı; yüz karanlıkta değişir; yavaş geri çekilme. Kesme, bulanıklık, yüz dönüşü yok
if VAR=='E':
    TC=48.; N=ND=NA+118; FE=flaeche(PG,[HAUPT],24,.5); FE=(FE[0],FE[1],FE[2],FE[3],FE[4]); PO=SPp; LT=1020.; ZT=LT/la(ch(PO)); S0=.026; TAU=6.
    pts=np.float64([(849,669),(903,603),(997,601),(1068,591)])
    def hoehe(p):   # yaranın kiriş üstündeki yüksekliği, boya göre
        d=ch(p[[0,-1]]); L_=la(d); e=d/L_; n=np.array([e[1],-e[0]]); q=(p[1:-1]-p[0]); s_=q@e/L_; h=q@n/L_; A=np.c_[s_*(1-s_),s_*s_*(1-s_)]; return np.linalg.lstsq(A,h,rcond=None)[0]
    hF=hoehe(pts); hP=hoehe(np.float64(HAUPT[1:]))
    def biegen(I_,q,c):   # görüntü içeriğini kiriş boyunca c(s) kadar kaydır (yara eğrisi eşlensin)
        d=ch(q); L_=la(d); e=d/L_; n=np.array([e[1],-e[0]]); sx=((X-q[0][0])*e[0]+(Y-q[0][1])*e[1])/L_; nn=((X-q[0][0])*n[0]+(Y-q[0][1])*n[1])/L_; t=np.clip(sx,0,1); k=(t*(1-t)*(c[0]+c[1]*t)*np.exp(-(nn/.42)**2)*L_).astype('f4'); return cv2.remap(I_,(X-k*n[0]).astype('f4'),(Y-k*n[1]).astype('f4'),1,borderMode=1)
    # --- sarsıntısız film: kafanın hareketi yumuşatılır (zamanla güçlenir), yaklaşmada tamamen durur; doku titremesin diye yanak tek temiz kareye geçer
    FW=np.array([fwd(i) for i in range(M)],'f8'); _BQ=np.float64([(700,420),(1150,420),(925,880)]); QB=np.array([tp(FW[i],_BQ) for i in range(M)]); FIX=np.average(QB[28:46],0,np.hanning(18))
    def _gl(i):
        sg=mix(1.6,6.,ss(4,16,i)); n=np.arange(-30,M+30); g=np.exp(-.5*((n-i)/sg)**2); A=np.concatenate([2*QB[0]-QB[30:0:-1],QB,2*QB[-1]-QB[-2:-32:-1]]); return np.einsum('i,ijk->jk',g/g.sum(),A)
    QG=np.array([mix(_gl(i),FIX,ss(14,40,i)) for i in range(M)]); QG=np.array([np.average(np.concatenate([QG[:1]]*3+[QG]+[QG[-1:]]*3)[i:i+7],0,(1,3,6,7,6,3,1)) for i in range(M)])
    AS=np.array([cv2.getAffineTransform(_BQ.astype('f4'),QG[i].astype('f4')) for i in range(M)])     # yara (56. kare) -> sarsıntısız kare i
    _h3=lambda A:np.vstack([A,[0,0,1]])
    def _kopf(n=24):   # ilk kareler: yaranın değil bütün kafanın hareketi (öklid ECC); sarsıntı bu yoldan silinir
        def hp(x): x=cv2.resize(x,(480,270),interpolation=3).astype('f4'); d=blur(x,1.2)-blur(x,12); return (d/(np.sqrt(blur(d*d,14))+4)).astype('f4')
        m=np.zeros((270,480),'u1'); cv2.ellipse(m,(165,140),(120,125),0,0,360,255,-1); K=[hp(E[i]) for i in range(n)]; T=[(0.,0.,0.)]; c0=np.float64([165,140])
        for i in range(n-1):
            b=(-1,None)
            for dx in (0,-6,6):
                for dy in (0,-6,6):
                    try: b=max(b,cv2.findTransformECC(K[i],K[i+1],np.float32([[1,0,dx],[0,1,dy]]),cv2.MOTION_EUCLIDEAN,(3,150,1e-6),m,5),key=lambda t:t[0])
                    except cv2.error: pass
            w=b[1]; d=(w@[*c0,1]-c0)*4; T.append((T[-1][0]+d[0],T[-1][1]+d[1],T[-1][2]+float(np.arctan2(w[1,0],w[0,0]))))
        T=np.array(T); P_=np.concatenate([2*T[0]-T[12:0:-1],T,2*T[-1]-T[-2:-14:-1]]); g=np.exp(-.5*(np.arange(-12,13)/3.2)**2); g/=g.sum(); G=np.array([(g[:,None]*P_[i:i+25]).sum(0) for i in range(n)]); R_=[]
        for a,b in zip(T,G): t=b[2]-a[2]; C=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]); z0=c0*4+a[:2]; R_.append(np.c_[C,c0*4+b[:2]-C@z0])
        return np.array(R_)
    KS=_kopf(); print('kafa duzeltme en fazla px',np.round(np.abs([k@[660,560,1]-[660,560] for k in KS[:16]]).max(0),1),flush=True)
    def stab(j,i):   # ham kare j -> sarsıntısız kare i
        S=(_h3(AS[i])@np.linalg.inv(_h3(FW[j])))[:2]; w=ss(7,17,i)
        if w>=1: return S
        return mix((_h3(KS[i])@(_h3(FW[i])@np.linalg.inv(_h3(FW[j]))))[:2] if j!=i else KS[i],S,w)
    _AR=np.array([(_h3(stab(i,i))@_h3(FW[i]))[:2] for i in range(M)]); _AP=np.concatenate([2*_AR[0]-_AR[12:0:-1],_AR]); _g=np.exp(-.5*(np.arange(-12,13)/3.4)**2); _g/=_g.sum()
    AL=np.array([mix(np.einsum('i,ijk->jk',_g,_AP[i:i+25]),_AR[i],ss(12,20,i)) if i<20 else _AR[i] for i in range(M)])     # ışığın yolu: ilk karelerde tende kaymasın
    _he=cv2.resize(cv2.imread(OUT+'/kapak_e.png',0),(W,H),interpolation=3).astype('f4'); _he=np.interp(_he,np.percentile(_he,(.6,2,30,55,97,99.6)),np.percentile(E[REF],(.6,2,30,55,97,99.6))).astype('f4'); HELD=farb(tn(_he),AB[REF])
    WA=np.zeros((H,W),'f4'); cv2.fillPoly(WA,[np.int32([(700,560),(840,420),(960,330),(1240,320),(1250,760),(1130,960),(820,960),(760,760)])],1.); WA=blur(WA,45)
    HTI=np.mean([cv2.warpAffine(cv2.resize(np.asarray(TI[j],'f4'),(W,H)),FW[j].astype('f4'),(W,H),flags=1|cv2.WARP_INVERSE_MAP,borderMode=1) for j in range(26,46,3)],0)
    def filmbild(i):   # sarsıntısız kare + derinlik
        S=stab(i,i).astype('f4'); w2=ss(24,38,i); w1=ss(17,28,i); h=cv2.warpAffine(HELD,AS[i].astype('f4'),(W,H),flags=2,borderMode=1); ti=cv2.warpAffine(HTI,AS[i].astype('f4'),(W,H),flags=1,borderMode=1)
        h=np.clip(h,0,1)
        if w2>=1: return h,ti
        c=cv2.warpAffine(farb(tn(ruhig(i)),AB[i]),S,(W,H),flags=2,borderMode=1); a=np.clip(w2+(1-w2)*w1*cv2.warpAffine(WA,AS[i].astype('f4'),(W,H),flags=1),0,1)[...,None]; wt=ss(12,26,i)
        if wt<1:
            J=[j for j in range(i-5,i+6) if 0<=j<M]; g=[np.exp(-.5*((j-i)/2.4)**2) for j in J]; t=sum(k*cv2.warpAffine(np.asarray(TI[j],'f4'),(lambda A,r:np.c_[A[:,:2],A[:,2]*r].astype('f4'))(stab(j,i),TI[j].shape[1]/W),TI[j].shape[::-1],flags=1,borderMode=1) for j,k in zip(J,g))/sum(g); ti=mix(cv2.resize(t,(W,H)),ti,wt)
        return np.clip(c*(1-a)+h*a,0,1),ti
    # --- tek kamera hareketi: hız eğrisi baştan sona sürekli (içeri -> an durma -> yavaş uzaklaşma)
    QE_=tp(AS[M-1],SF); LE=la(ch(QE_)); mE=QE_.mean(0); _t=np.linspace(0,N-1,(N-1)*40+1); _b=lambda a,b:np.where((_t>a)&(_t<b),np.clip((_t-a)*(b-_t),0,None)**2,0.); TU=64; _c=lambda v:np.r_[0,np.cumsum((v[1:]+v[:-1])/2)]
    _p=_c(_b(-2,TU)); C1=np.log(LT/LE/1.045); _p*=C1/np.interp(TC,_t,_p); _q=_c(_b(TU,N+22)); C2=np.log(1.09/ZT)+C1; _q*=(C2-_p[-1])/_q[-1]; CK=_p+_q; KC=lambda f:float(np.interp(f,_t,CK))
    PE=clamp(1.09,W/2+14,H/2-4,0.); mP=PO.mean(0)
    def camP(f): z=float(np.exp(np.log(ZT)+KC(f)-C1)); q=ss(0,1,(1/z-1/ZT)/(1/1.09-1/ZT)); return z,mix(mP[0],PE[0],q),mix(mP[1],PE[1],q),0.,0.,0.
    def camF(f): z=float(1.045*np.exp(KC(f))); zt=LT/LE; q=ss(0,1,(1/1.045-1/z)/(1/1.045-1/zt)); th=ss(16,TC+2,f)*(wi(ch(PO))-wi(ch(QE_))); return z,mix(W/2,mE[0],q),mix(H/2,mE[1],q),14*(1-ss(0,TC-6,f))*(-1+2*ss(-6,TC,f)),0.,th
    def glut(f):   # yaranın ışığı: yalnızca portre yarasının kendi kabartısından, iki tarafta da aynı işlev
        p=.5-.5*np.cos(2*np.pi*(f-10)/64); lx,ly=mix(1250,1500,p),mix(640,490,p); R=rel(FE,lx,ly,.50,120); return (.75*R[1]+.25*R[0]).astype('f4')
    AN=lambda f:ss(14,42,f)*(1-ss(TC+16,N-6,f))**.8
    DU=lambda f:ss(20,TC-3,f)*(1-ss(TC+6,TC+66,f))
    TON=None
    def szene(c,Gs,q,f,a):   # c ekranda temiz görüntü, Gs ekranda yara ışığı
        d=ch(q); L_=la(d); e=d/L_; m=q.mean(0); al=((X-m[0])*e[0]+(Y-m[1])*e[1])/L_; nn=(-(X-m[0])*e[1]+(Y-m[1])*e[0])/L_; D=DU(f); fall=np.exp(-(al/.62)**2-(nn/.30)**2); c=c*((1-D)+D*(.055+.66*fall))[...,None]
        k=L_/1000; kl=lambda s_:cv2.resize(blur(cv2.resize(Gs,(W//4,H//4),interpolation=3),max(.6,s_*k/4)),(W,H)); b1,b2,b3=kl(9),kl(38),kl(120); return c*(1+a*(2.2*b2+2.6*b3)[...,None]*LK)+a*((1.05*Gs+.42*b1+.16*b2+.05*b3)[...,None]*LK)
    def filmE(f):
        i=min(int(f),M-1); u=ss(16,TC-3,f); p=.5-.5*np.cos(2*np.pi*(1.5*f/(M-1)+.30)); st=1-ss(16,42,f); A=AL[i].astype('f4'); R=rel(FF,mix(850,1120,p),mix(660,500,p),.34*st,185); c,ti=filmbild(i); c=licht(c,R,A,1.*st); cam=camF(f); o=kamera(c,ti,*cam[:5],0.,cam[5]); q=scr(cam,tp(AS[i],SF)); o=biegen(o,q,(hP-hF)*u)
        d0,d1=ch(PO),ch(q); k=la(d1)/la(d0); t=wi(d1)-wi(d0); C=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]])*k; S=np.float32(np.c_[C,q.mean(0)-C@mP]); G=biegen(cv2.warpAffine(glut(f),S,(W,H),flags=2),q,(hF-hP)*(1-u)); return o,np.clip(G,0,None),q
    PGL=blur(PTI,24)
    def portE(f): cam=camP(f); o=kamera(np.dstack([P0,glut(f)]),PGL,*cam[:5],0.,0.); return o[...,:3],o[...,3],scr(cam,PO)
    _kl=lambda c:cv2.resize(blur(cv2.resize(c.astype('f4'),(W//8,H//8),interpolation=3),9),(W,H),interpolation=1)
    _a,_b0=_kl(filmE(TC)[0]),_kl(portE(TC)[0]); _m=np.exp(-((X-W/2)/420)**2-((Y-H/2)/230)**2)[...,None]; _f=(_a*_m).sum((0,1))/(_b0*_m).sum((0,1)); _la,_lb=_a.mean(2,keepdims=True),_b0.mean(2,keepdims=True)
    ANG=np.clip((_la+.012)/(_lb+.012),.25,4.)*(_f/_f.mean())     # geçiş anında ten rengi (tek ton) ve gölge aynı; fark sonra ışıkla birlikte yavaşça açılır
    def kare_e(f):
        w=ss(TC-2,TC+12,f)
        if w<=0: c,G,q=filmE(f)
        else:
            c,G,q=portE(f); r=1-ss(TC+8,TC+56,f); c=c*ANG**r if r>0 else c
            if w<1: c=filmE(f)[0]*(1-w)+c*w
        c=szene(c,G,q,f,AN(f)); v=abs(KC(min(N-1,f+.5))-KC(max(0,f-.5))); c=zoomblur(c.astype('f4'),max(0,.5*v-.003),*q.mean(0))
        return ende(c.clip(0,1).astype('f4'),f,ss(0,.8,f/F))
    kare=kare_e
if __name__=='__main__':
    if VAR=='K':   # kapak: 56. kare, 2560x1440
        x=cv2.imread(OUT+'/kapak_e.png',0).astype('f4'); x=np.interp(x,np.percentile(x,(.6,2,30,55,97,99.6)),np.percentile(E[REF],(.6,2,30,55,97,99.6))).astype('f4'); k=2560/1920; A=np.float32([[k,0,0],[0,k,0]]); c=farb(tn(x),AB[REF]); c=licht(c,relief(.10),A,1.25)
        ti=cv2.resize(np.asarray(TI[REF],'f4'),(2560,1440)); hg=np.clip((.42-blur(ti,4))/.25,0,1)[...,None]; c=c*(1-hg)+blur(c,6)*hg; c=c+.35*(c-blur(c,1.6)); cv2.imwrite(OUT+'/kapak_bild.png',(c.clip(0,1)*255)); sys.exit()
    cv2.setNumThreads(1)
    with get_context('fork').Pool(4) as P:
        if TEST: I=[0,14,28,54] if VAR=='A' else [12,20,28,36,41,45,48,51,55,64,90,120] if VAR=='E' else [24,42,47,49,51,53,56,60,68,84,110,157] if VAR=='D' else [26,36,42,46,49,52,56,66,80,126] if VAR=='C' else [48,51,53,55,58,64,76,121]; R=[cv2.resize(x,(960,540),interpolation=3) for x in P.map(kare,I)]; cv2.imwrite(f'{OUT}/t3_{VAR}.jpg',np.vstack([np.hstack(R[k:k+2]) for k in range(0,len(R),2)]))
        else:
            o=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r {F} -i - -c:v libx264 -crf 15 -preset medium -pix_fmt yuv420p -movflags +faststart {OUT}/Giris3D_{VAR}.mp4'.split(),stdin=-1)
            for x in P.imap(kare,range(N),2): o.stdin.write(x.tobytes())
            o.stdin.close(); o.wait()
