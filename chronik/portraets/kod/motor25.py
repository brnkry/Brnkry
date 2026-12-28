"""2,5D-Motor: Foto + Tiefenkarte -> Ebenen mit eigener Tiefe, echte Perspektivkamera, Schärfeverlagerung, Dunst, Staub."""
import cv2,numpy as np
cv2.setNumThreads(1); W,H,F=1080,1920,30
YY,XX=np.mgrid[0:H,0:W].astype('f4'); X2,Y2=XX[1::2,1::2]-W/2,YY[1::2,1::2]-H/2
ss=lambda p:(lambda q:q*q*(3-2*q))(np.clip(p,0,1)); mix=lambda a,b,k:a+(b-a)*k
def fuell(im,m): # Lücken weich aus der Umgebung füllen (Bildpyramide)
    im=im if im.ndim==3 else im[...,None]; py=[(im*m[...,None],m)]
    while min(py[-1][1].shape)>3: a,b=py[-1]; s=(max(1,b.shape[1]//2),max(1,b.shape[0]//2)); r=cv2.resize(a,s,interpolation=3); py.append((r if r.ndim==3 else r[...,None],cv2.resize(b,s,interpolation=3)))
    a,b=py[-1]; c=a/np.maximum(b,1e-4)[...,None]
    for a,b in py[-2::-1]:
        u=cv2.resize(c,b.shape[::-1],interpolation=1); u=u if u.ndim==3 else u[...,None]; k=np.clip(b,0,1)[...,None]; c=np.where(k>1e-3,a/np.maximum(k,1e-3),0)*k+u*(1-k)
    return c
class Foto:
    """im BGR 0..255, d Tiefe 0..1 (1 = nah), gr: Ebenengrenzen aufsteigend, q0/q1: Kehrwert der Entfernung hinten/vorn"""
    def __init__(s,im,d,gr,q0=.03,q1=1.):
        im=im.astype('f4'); h,w=d.shape; s.h,s.w=h,w; s.E=[]; d=cv2.medianBlur((d*255).clip(0,255).astype('u1'),5).astype('f4')/255; B=[-1]+list(gr)+[9]; el=lambda r:cv2.getStructuringElement(2,(2*r+1,2*r+1)); s.q=lambda v:q0+v*(q1-q0)
        for _ in range(2): lo_,hi_=cv2.erode(d,el(4)),cv2.dilate(d,el(4)); d=np.where(hi_-lo_>.09,np.where(d>lo_+(hi_-lo_)*.30,hi_,lo_),d).astype('f4')
        kan=(cv2.dilate(d,el(3))-cv2.erode(d,el(3)))>.07
        for i in range(len(B)-1):
            lo,hi=B[i],B[i+1]; own=(d>=lo)&(d<hi); hint=d<hi
            if own.sum()<400: continue
            rand=(cv2.dilate(kan.astype('u1'),el(7))>0)&(cv2.dilate((d>=hi).astype('u1'),el(11))>0)&own; val=own&~kan&~rand
            if val.sum()<400: val=own; rand=rand&False
            c=fuell(im,val.astype('f4')); near=cv2.dilate((d>=hi).astype('u1'),el(5))>0; back=near[...,None]&True
            if i<len(B)-2: g=cv2.GaussianBlur(c,(0,0),5); m=cv2.GaussianBlur((~(own)).astype('f4'),(0,0),4)[...,None]; c=c*(1-m)+g*m
            weich=(cv2.dilate(own.astype('u1'),el(16))>0)&(d>=lo-.07)&(d<lo)&(cv2.dilate(kan.astype('u1'),el(2))==0) if i else own&False
            keep=(own|weich)[...,None]; c=np.where(keep&~kan[...,None],im,np.where(keep,im*.35+c*.65,c))
            c=np.where(rand[...,None],fuell(im,val.astype('f4')),c)
            dd=fuell(d,val.astype('f4'))[...,0]; dd=np.where(val|weich,d,dd); dd=cv2.GaussianBlur(dd,(0,0),3)
            if i==0: al=np.ones((h,w),'f4')
            else:
                al=fuell(own.astype('f4'),hint.astype('f4'))[...,0]; al=np.where(hint,own,al>.5).astype('f4'); al=np.maximum(al,weich.astype('f4')); al=cv2.GaussianBlur(al,(0,0),1.1); al=np.clip((al-.28)/.6,0,1)
            y,x=np.nonzero(al>.01); s.E.append((np.dstack([c,al*255]).clip(0,255).astype('u1'),s.q(dd).astype('f4'),float(np.median(s.q(dd[own])))))
    def bild(s,S,u,v,tx=0,ty=0,tz=0,roll=0,fo=None,un=0,dunst=0,t=0,dcol=(196,206,214)):
        """S: px je Fotopixel, u,v: Bildmitte im Foto, tx/ty/tz Kamerafahrt, fo Schärfeebene (q), un Unschärfe px"""
        o=np.zeros((H,W,3),'f4'); z=np.zeros((H//2,W//2),'f4'); c,n=np.cos(roll),np.sin(roll); Xs=(X2*c+Y2*n)/S; Ys=(-X2*n+Y2*c)/S
        for k,(im,q,qm) in enumerate(s.E):
            x=(u+Xs*(1-tz*qm)+tx*qm).astype('f4'); y=(v+Ys*(1-tz*qm)+ty*qm).astype('f4')
            for _ in range(5):
                a=cv2.remap(q,x,y,1,borderMode=1); e=np.maximum(1-tz*a,.02); x=(.3*x+.7*(u+Xs*e+tx*a)).astype('f4'); y=(.3*y+.7*(v+Ys*e+ty*a)).astype('f4')
            a=cv2.remap(q,x,y,1,borderMode=1); mx=cv2.resize(x,(W,H),interpolation=1); my=cv2.resize(y,(W,H),interpolation=1); r=0 if fo is None else abs(qm-fo)*un
            L=cv2.remap(im,mx,my,1 if S*1/(max(.05,1-tz*qm))<1.6 else 2,borderMode=1)
            if r>.8: f=1 if r<2 else 2 if r<6 else 4; g=cv2.cvtColor(L,cv2.COLOR_BGRA2RGBA).astype('f4'); g=L.astype('f4'); g[...,:3]*=g[...,3:]/255; g=cv2.resize(cv2.GaussianBlur(cv2.resize(g,(W//f,H//f),interpolation=3),(0,0),r/f),(W,H)); A=g[...,3:]/255; o=o*(1-A)+g[...,:3]
            else: A=L[...,3:].astype('f4')/255; o=o*(1-A)+L[...,:3]*A
            z=np.where(cv2.resize(A[...,0],(W//2,H//2),interpolation=3)>.5,a,z)
            if dunst and k<len(s.E)-1: # Dunst zwischen den Ebenen, zieht langsam
                nx=((X2/(2.2)+W+t*26*(k+1))%RW).astype('f4'); ny=((Y2/2.2+H+k*90)%RH).astype('f4'); f=cv2.remap(RAU,nx,ny,1,borderMode=3); f=f*ss((Y2+H*.5)/(H*.75))*dunst*(1-.18*k); f=cv2.resize(f.astype('f4'),(W,H))[...,None]; o=o*(1-f)+np.float32(dcol)*f
        return o,z
RW,RH=1024,1024; _r=np.random.default_rng(4); _n=np.zeros((RH,RW),'f4')
for j,a in enumerate((1,.6,.36,.2)): m=4*2**j; b=_r.random((m,m)).astype('f4'); b=np.pad(b,2,mode='wrap'); _n+=a*cv2.resize(b,None,fx=RW//m,fy=RH//m,interpolation=2)[2*(RH//m):2*(RH//m)+RH,2*(RW//m):2*(RW//m)+RW]
RAU=np.clip((_n-_n.min())/(_n.max()-_n.min())*1.7-.55,0,1)
_p=np.random.default_rng(9); P=np.c_[_p.uniform(-1.3,1.3,150),_p.uniform(-1.3,1.3,150),_p.uniform(.5,2.6,150),_p.uniform(.6,1.5,150),_p.uniform(0,6,150)]
def staub(o,t,tx,tz,farbe=(210,225,240),k=.5): # Staubkörner im Raum, laufen mit der Kamera
    L=np.zeros((H//2,W//2),'f4')
    for x,y,q,g,f in P:
        q_=q; e=1-tz*q_*.55
        if e<.06: continue
        X=((x+.05*np.sin(t*.7+f)+t*.02)*W/2-tx*q_*.5)/e; Y=((y+.04*np.cos(t*.5+f)-t*.03)*H/2)/e; r=g*q_*1.25/e; px,py=(X+W/2)/2,(Y+H/2)/2
        if -30<px<W/2+30 and -30<py<H/2+30 and r<26: cv2.circle(L,(int(px*8),int(py*8)),max(2,int(r*8)),float(.42*(.6+.4*np.sin(t*1.7+f*3))/(1+r*.22)),-1,cv2.LINE_AA,3)
    L=cv2.GaussianBlur(L,(0,0),1.3); return o+cv2.resize(L,(W,H))[...,None]*np.float32(farbe)*k
VIG=(1-.40*np.clip(((XX-W/2)/(W*.80))**2+((YY-H/2)/(H*.66))**2,0,1)**1.3)[...,None]
def film(o,i,hell=1.): # gemeinsame Farbstimmung: kühle Schatten, warmes Licht, Glanz, Vignette, Korn
    o=o.clip(0,255)/255; y=o.mean(2,keepdims=True); o=y+(o-y)*.98; b=cv2.resize(np.clip(o-.70,0,1),(W//8,H//8),interpolation=3); b=cv2.resize(cv2.GaussianBlur(b,(0,0),9),(W,H)); o=o+b*.55
    o=np.clip(o*1.02-.012,0,1.3); o=o/(1+.16*o*o); o=o+.28*(o-.42)*np.clip(1-abs(o-.42)*1.5,0,1); y=np.clip(y,0,1); o=o*(1+(np.float32((.90,.985,1.07))-1)*y+(np.float32((1.10,1.0,.93))-1)*(1-y)); g=np.random.default_rng(i).normal(0,.020,(H//2,W//2)).astype('f4'); g=cv2.resize(g,(W,H))[...,None]
    return ((o*VIG*hell+g*(.4+.6*(1-y)))*255).clip(0,255).astype('u1')
def tiefenblende(A,zA,B,p): # hinten zuerst: die nahen Dinge der alten Szene ziehen als letzte vorbei
    z=cv2.GaussianBlur(zA,(0,0),2); m=ss((p*1.45-z*1.05)/.38); return A*(1-(m:=cv2.resize(m.astype('f4'),(W,H))[...,None]))+B*m
