"""Narben v4 motoru: katmanlı gerçek 3D foto (ön/arka ayrı, arkası doldurulmuş), eğik kitap sayfası, film geçişleri."""
import cv2,numpy as np,os
cv2.setNumThreads(1); NB=os.environ['NB']; W=int(os.environ.get('W',1920)); H=W*9//16; F=25; K=W/1920; NP=26
YY,XX=np.mgrid[0:H,0:W].astype('f4'); ss=lambda p:(lambda q:q*q*(3-2*q))(min(1.,max(0.,p))); mix=lambda a,b,k:a+(b-a)*k
def fill(im,m):
    py=[(im*m[...,None],m)]
    while min(py[-1][1].shape)>4: a,b=py[-1]; s=(max(1,a.shape[1]//2),max(1,a.shape[0]//2)); py.append((cv2.resize(a,s,interpolation=3),cv2.resize(b,s,interpolation=3)))
    a,b=py[-1]; c=a/np.maximum(b,1e-4)[...,None]
    for a,b in py[-2::-1]: u=cv2.resize(c,(a.shape[1],a.shape[0]),interpolation=1); k=np.clip(b,0,1)[...,None]; c=np.where(k>1e-3,a/np.maximum(k,1e-3),0)*k+u*(1-k)
    return c
def ton(im,stich):
    """Fotoğraf: renk olduğu gibi. Gravür (stich): sıcak siyah, kırık beyaz; bembeyaz kâğıt göz almasın."""
    if not stich: return im
    y=cv2.cvtColor(im.clip(0,255).astype('u1'),6).astype('f4'); lo,hi=np.percentile(y,(1.5,98.5)); y=np.clip((y-lo)/(hi-lo),0,1)[...,None]; return np.array((19,20,24),'f4')*(1-y)+np.array((188,203,214),'f4')*y*stich
class Foto:
    """k: n, u,v,b (merkez, görünen genişlik oranı) başlangıç/bitiş; tx: yan kayma px; dol: içeri giriş; fo: odak derinliği; un: odak dışı bulanıklık; li: ışık kayması; st: ışık huzmesi"""
    def __init__(s,k):
        s.k=k; n=k['n']; im=cv2.imread(f'{NB}/d3/{n}.jpg'); d=cv2.imread(f'{NB}/d3/{n}_d.png',0).astype('f4')/255; bm=min(k['a'][2],k['b'][2]); q=W*1.06/(bm*im.shape[1]); q=min(q,2.0); im=cv2.resize(im,None,fx=q,fy=q,interpolation=3 if q<1 else 2)
        g=cv2.GaussianBlur(im,(0,0),1.4).astype('f4'); im=ton(np.clip(im+.4*(im-g),0,255),k.get('stich',0)); im=(lambda y:(y+(im-y)*.55)*np.array((.93,.90,.86),'f4'))(im.mean(2,keepdims=True)) if k.get('zeich') else im; s.h,s.w=im.shape[:2]; w,h=s.w,s.h
        d=cv2.medianBlur((cv2.resize(d,(w,h))*255).clip(0,255).astype('u1'),7).astype('f4')/255; ks=int(w/95)|1; a,b=cv2.erode(d,np.ones((ks,ks))),cv2.dilate(d,np.ones((ks,ks))); d=np.where(b-a>.06,np.where(d>a*.72+b*.28,b,a),d); d=cv2.medianBlur(cv2.medianBlur((d*255).astype('u1'),7),7).astype('f4')/255
        s.zk=cv2.GaussianBlur(cv2.resize(d,(w//4,h//4),interpolation=3),(0,0),3); jr=int(w/(330 if k.get('stich') or k.get('zeich') else 130))|1; J=((cv2.dilate(d,np.ones((jr,jr)))-d)>.055).astype('u1'); s.P=[]; e=1/NP
        el=lambda r:cv2.getStructuringElement(2,(2*r+1,2*r+1)); R=int(w*.045); u2=lambda a,r:cv2.resize(cv2.dilate(cv2.resize(a,None,fx=.25,fy=.25,interpolation=3),el(max(1,r//4))),(w,h),interpolation=0)
        for i in range(NP):
            lo=i*e; own=((d>=lo)&(d<lo+e)).astype('u1') if i<NP-1 else (d>=lo).astype('u1')
            if i and own.sum()<60: continue
            near=(d>=lo+e).astype('u1')
            if i==0: al=np.ones((h,w),'f4')
            else: gr=cv2.morphologyEx(own,cv2.MORPH_OPEN,el(max(2,w//500))); al=own|(near&cv2.dilate(own,el(9)))|(near&u2(gr,R)); al=cv2.GaussianBlur(al.astype('f4'),(0,0),.8)
            val=((d>=lo-1.5*e)&(d<lo+2.6*e)).astype('u1')&(1-J)
            if val.sum()<200: val=own if own.sum()>200 else np.ones_like(own)
            y,x=np.nonzero(al>.004); p=40; y0,y1,x0,x1=max(0,y.min()-p),min(h,y.max()+p),max(0,x.min()-p),min(w,x.max()+p)
            f=.5; c=fill(cv2.resize(im,None,fx=f,fy=f,interpolation=3),cv2.resize(val.astype('f4'),(int(round(w*f)),int(round(h*f))),interpolation=3)); c=cv2.resize(c,(w,h)); vm=cv2.GaussianBlur(cv2.erode(val,np.ones((3,3))).astype('f4'),(0,0),.7)[...,None]; c=c*(1-vm)+im*vm
            s.P.append((lo+e/2 if i else 0.,x0,y0,np.dstack([c,al*255])[y0:y1,x0:x1].clip(0,255).astype('u1')))
        T=k.get('tx',60); T=(T,-T) if np.isscalar(T) else T; s.tx=T; s.dol=k.get('dol',(-.03,.13)); s.fo=k.get('fo',.45); s.un=k.get('un',(0,0)); s.a,s.b=[s.klemm(*k[c],i) for i,c in enumerate('ab')]
    def klemm(s,u,v,b,i):   # hiçbir katmanda foto kenarı görünmesin
        t=abs(s.tx[i])*K; D=s.dol[i]; fo=s.fo; g=lambda S:[((W/2+t*abs(q-fo))/(S*(1+D*q)/(1+D*fo)),(H/2)/(S*(1+D*q)/(1+D*fo))) for q in(0.,1.)]
        for _ in range(40):
            S=W/(b*s.w); mx=max(a for a,_ in g(S)); my=max(a for _,a in g(S))
            if mx<=s.w/2 and my<=s.h/2: break
            b*=.985
        return min(max(u*s.w,mx),s.w-mx)/s.w,min(max(v*s.h,my),s.h-my)/s.h,b
    def bild(s,p,tiefe=False):
        p=p+.0; q_=lambda x,y:mix(x,y,p); b=s.a[2]*(s.b[2]/s.a[2])**p; r=(b-s.a[2])/(s.b[2]-s.a[2]) if abs(s.b[2]-s.a[2])>1e-4 else p; u,v=mix(s.a[0],s.b[0],r),mix(s.a[1],s.b[1],r); tx=q_(*s.tx)*K; dol=q_(*s.dol); fo=s.fo; un=q_(*s.un)*K; S=W/(b*s.w); o=np.zeros((H,W,3),'f4')
        for q,x0,y0,im in s.P:
            k=S*(1+dol*q)/(1+dol*fo); X=W/2+tx*(q-fo)-u*s.w*k; Y=H/2-v*s.h*k; h,w=im.shape[:2]; r=abs(q-fo)*un; m=int(3*r)+2
            ax,ay=(max(0,int(X+x0*k)-m),max(0,int(Y+y0*k)-m)) if q else (0,0); bx,by=(min(W,int(X+(x0+w)*k)+m+1),min(H,int(Y+(y0+h)*k)+m+1)) if q else (W,H)
            if bx-ax<3 or by-ay<3: continue
            a=cv2.warpAffine(im,np.float32([[k,0,X+x0*k-ax],[0,k,Y+y0*k-ay]]),(bx-ax,by-ay),flags=1,borderMode=0 if q else 1)
            if r>1.2: f=2 if r<5 else 4; c=a.shape; a=cv2.resize(cv2.GaussianBlur(cv2.resize(a,(max(1,c[1]//f),max(1,c[0]//f)),interpolation=3),(0,0),r/f),(c[1],c[0]))
            if not q: o[:]=a[...,:3]; continue
            m=cv2.merge([a[...,3]]*3).astype('f4')/255; R=o[ay:by,ax:bx]; R+=(a[...,:3].astype('f4')-R)*m
        z=None; li=s.k.get('li',.42)
        if li or tiefe:
            c=1/S; mx=(u*s.w+(XX[::4,::4]-W/2)*c)/4; my=(v*s.h+(YY[::4,::4]-H/2)*c)/4; z=cv2.remap(s.zk,mx,my,1,borderMode=1); e=(1+dol*z)/(1+dol*fo); mx=(u*s.w+(XX[::4,::4]-W/2-tx*(z-fo))*c/e)/4; my=(v*s.h+(YY[::4,::4]-H/2)*c/e)/4; z=cv2.remap(s.zk,mx,my,1,borderMode=1)
        if li:   # gezen yan ışık: hacim derinlikten gelir, kamera ile aynı yöne yürür
            sg=1 if s.tx[1]<=s.tx[0] else -1; lx=W/2-sg*W*.42+sg*W*.84*p; ly=H*.22; zz=cv2.GaussianBlur(z,(0,0),5)*(38 if s.k.get('stich') else 60); gx,gy=[np.clip(cv2.Sobel(zz,5,*d,ksize=3)/8,-3,3) for d in((1,0),(0,1))]; dx,dy=(XX[::4,::4]-lx)/(1000*K),(YY[::4,::4]-ly)/(850*K); n=np.sqrt(gx*gx+gy*gy+1); q=np.sqrt(dx*dx+dy*dy+.55); f=np.clip(1.42*(gx*dx+gy*dy+.74)/(n*q)*np.exp(-(dx*dx+dy*dy)*.36)+.18,0,1.22); f=cv2.resize(cv2.GaussianBlur(f.astype('f4'),(0,0),2.2),(W,H)); o*=cv2.merge([1-li+li*f]*3)
        if s.k.get('st'): o=strahlen(o,W/2,H*.08,s.k['st'],s.k.get('thr',165))
        return o,z
def strahlen(o,cx,cy,k,thr):
    q=cv2.resize(np.clip(o.max(2)-thr,0,60),(W//4,H//4),interpolation=3); q[int(H/4*.55):]*=.15; a=q.copy()
    for i in range(5): z=1+.05*2**i; a=(a+cv2.warpAffine(a,np.float32([[z,0,cx/4*(1-z)],[0,z,cy/4*(1-z)]]),(W//4,H//4)))*.5
    return o+cv2.resize(cv2.GaussianBlur(a,(0,0),2),(W,H))[...,None]*k*np.array((1.,.95,.88),'f4')
class Seite:
    """Gerçek kitap sayfası masada: eğik perspektif, kamera yaklaşır, okunan satır buz mavisiyle işaretlenir. a,b: (u,v,b,yatış,eğim)"""
    def __init__(s,k):
        im=cv2.imread(f"{NB}/buch/j/{k['n']}.jpg").astype('f4'); s.h,s.w=im.shape[:2]; y=im.mean(2,keepdims=True); im=y+(im-y)*.35; im=np.clip((im-28)/(205-28),0,1)*np.array((196,208,216),'f4'); s.im=np.clip(im,0,255); s.k=k; s.mm=[]
        for x0,y0,x1,y1,t,d in k['mark']: s.mm.append((int(x0*s.w),int(y0*s.h),int(x1*s.w),int(y1*s.h),t,d))
    def bild(s,p,tiefe=False,t=0.):
        im=s.im.copy()
        for x0,y0,x1,y1,t0,d in s.mm:
            e=ss((t-t0)/d)
            if e>0: x=int(x0+(x1-x0)*e); R=im[y0:y1,x0:x]; m=np.ones(R.shape[:2],'f4'); q=np.arange(x-x0)[::-1]; m*=np.clip(q/14,0,1); R[:]=R*(1-m[...,None]*(1-np.array((1.06,.80,.56),'f4')))
        u,v,b,rx,ry=[mix(x,y,p) for x,y in zip(s.k['a'],s.k['b'])]; f=2.2*W; a,c=np.radians(rx),np.radians(ry); R=np.array([[np.cos(c),0,np.sin(c)],[0,1,0],[-np.sin(c),0,np.cos(c)]])@np.array([[1,0,0],[0,np.cos(a),-np.sin(a)],[0,np.sin(a),np.cos(a)]]); k=W/(b*s.w); A=np.array([[k,0,-u*s.w*k],[0,k,-v*s.h*k],[0,0,1.]]); P=np.array([[R[0,0],R[0,1],0],[R[1,0],R[1,1],0],[R[2,0],R[2,1],f]]); M=np.array([[f,0,W/2],[0,f,H/2],[0,0,1.]])@P@A
        o=cv2.warpPerspective(im,M,(W,H),flags=1 if k>.7 else 3,borderMode=cv2.BORDER_CONSTANT,borderValue=(17,18,20)); r=np.abs(YY-H/2)/(H/2); g=cv2.GaussianBlur(cv2.resize(o,(W//4,H//4),interpolation=3),(0,0),2.6*K); g=cv2.resize(g,(W,H)); m=np.clip((r-.42)/.5,0,1)[...,None]*min(1.,abs(rx)/7); o=o*(1-m)+g*m
        l=np.exp(-((XX-W*(.25+.5*p))/(W*.52))**2-((YY-H*.44)/(H*.62))**2)*.72+.36; return o*np.minimum(l,1.04)[...,None],None
# ---------- geçişler: hepsi (eski, yeni, p, z_eski) -> kare
_r=np.random.default_rng(8); RK=sum(cv2.resize(_r.random((3*2**n,5*2**n)).astype('f4'),(W,H),interpolation=2)/1.7**n for n in range(6)); RK=(RK-RK.min())/(RK.max()-RK.min()); eo=lambda p:1-(1-min(1,max(0,p)))**3
def zo(im,z,dx=0): return im if abs(z-1)<1e-4 and not dx else cv2.warpAffine(im,np.float32([[z,0,W/2*(1-z)+dx],[0,z,H/2*(1-z)]]),(W,H),flags=1,borderMode=1)
def bl(im,r):
    r*=K
    if r<.6: return im
    k=4 if r>5 else 2; q=np.clip(cv2.resize(im,(W//k,H//k),interpolation=3)/255,0,1)**1.8; return cv2.resize(cv2.GaussianBlur(q,(0,0),r/k),(W,H))**(1/1.8)*255
sm=lambda m:m*m*(3-2*m)
def ueber(g,A,B,p,z,j):
    e=ss(p); yon=1 if j%2 else -1
    if g=='t' and z is None: g='p'
    if g=='t':   # derinliğe dalış: kamera öndeki kişilerin arasından geçer, arkada yeni sahne açılır
        q=1+.42*e*e; Z=cv2.resize(cv2.warpAffine(z,np.float32([[q,0,z.shape[1]/2*(1-q)],[0,q,z.shape[0]/2*(1-q)]]),z.shape[::-1],borderMode=1),(W,H)); m=sm(np.clip((e*1.62-Z*.92)/.62,0,1))[...,None]; return bl(zo(A,q),13*e)*(1-m)+bl(zo(B,1.10-.10*eo(p)),7*(1-ss(p*1.3)))*m
    if g=='p': return bl(zo(A,1+.16*e),6*e)*(1-e)+bl(zo(B,1.09-.09*eo(p)),6*(1-e))*e
    if g=='q': q=ss((p-.24)/.52); return bl(zo(A,1+.03*e),24*ss(p/.6))*(1-q)+bl(zo(B,1.05-.05*eo(p)),24*(1-ss((p-.35)/.65)))*q
    if g=='s': m=sm(np.clip((e*1.55-RK)/.55,0,1))[...,None]; return zo(A,1+.05*e)*(1-m)+zo(B,1.06-.06*eo(p))*m+4*m*(1-m)*np.array((36,33,31),'f4')*(1-p)
    if g=='l': x0=mix(-700*K,W+700*K,e); q=(XX if yon>0 else W-XX)+(YY-H/2)*.35; m=sm(np.clip((x0-q)/(760*K)+.5,0,1))[...,None]; return A*(1-m)+zo(B,1.05-.05*eo(p))*m+np.exp(-((q-x0)/(340*K))**2)[...,None]*np.array((74,84,96),'f4')*np.sin(np.pi*p)
    if g=='k': x0=mix(-1050*K,W+1050*K,p*.5+e*.5); q=(XX if yon>0 else W-XX)+(YY-H/2)*.22; m=sm(np.clip((x0-q)/(260*K)+.5,0,1))[...,None]; k=sm(1-np.clip((700*K-np.abs(q-x0))/(420*K),0,1))[...,None]; return (zo(A,1+.03*ss(p*2.2))*(1-m)+zo(B,1.04-.04*eo(p))*m)*(.03+.97*k)
    return A*(1-e)+B*e
