"""Teil 1 (0 bis 18,36 s, echte Zeit der Stimme): Offizier -> Schuss -> Carius im Turm -> Treffer, dunkel -> Porträt an der Wand -> Reißschwenk -> Kasernentor -> Musterung -> Einzug"""
from hilf import *
def offizier(z,t):
    F=Foto('kombat'); P=F.ort(.223,.030,'mann'); s=t-1.50; q=F.q(.36,.26,'mann')
    K=weg(F,[(-.3,(.300,.335,.70,-.16,-.03,.06)),(.58,(.285,.265,.62,-.06,-.07,-.02)),(1.20,(.262,.170,.50,.03,-.10,-.09)),(1.5,(.250,.135,.45,.07,-.12,-.12)),(2.0,(.243,.115,.41,.09,-.13,-.13))],'mann',q,hand=.5,s=2.,stoss=[(1.50,1.0)])
    b=puls(t,1.50,.06); L=[pnl(P+[0,.03,.05],.55,(6.2*b,4.4*b,2.4*b)),rl((-.5,-.3,-.6),(.0,.0,.0))]
    k=cam(z,K,t,L); F.hinten(hell=.80,klar=.95); je=(-.012*puls(t,1.50,.07),-.014*puls(t,1.50,.07),0) if s>0 else (0,0,0)
    F(hell=.86,klar=1.,gam=1.06,fl=t/7.5,eb={'mann':dict(je=je,hell=.92,licht=1.),'hg':dict(hell=.80,licht=.05)})
    return dict(fok=float(np.linalg.norm(F.ort(.30,.22,'mann')-k.p)),blende=7,maxc=14,grenze=260),P,s
def turm(z,t):
    F=Foto('turm'); q=F.q(.515,.34,'mann'); T=3.42
    K=weg(F,[(1.3,(.500,.415,1.00,-.05,.05,.22,.02)),(2.1,(.506,.395,.84,.0,.02,.12,.01)),(T,(.514,.385,.60,.08,-.02,-.04,-.004)),(3.9,(.512,.390,.565,.09,-.03,-.06,.018)),(4.5,(.508,.398,.55,.09,-.04,-.07,.034))],'mann',q,hand=.35,s=5.,stoss=[(T,1.1)])
    k=cam(z,K,t); d=mix(1.,.0,ss(T+.05,4.10,t)**.8); sa=mix(1.,.25,ss(T+.02,3.95,t)); F.hinten(hell=.75*d,klar=sa,lod=4.)
    F(hell=.88*d,klar=sa,eb={'hg':dict(hell=.80*d),'deckel':dict(hell=.70*d),'mann':dict(hell=1.0*d),'kuppel':dict(hell=.80*d)},ohne=('deckel',))   # Lukendeckel weggelassen: am Bildrand wirkte er wie ein Fremdkörper
    return dict(fok=float(np.linalg.norm(F.ort(.515,.34,'mann')-k.p)),blende=mix(7.,11.,ss(T,4.1,t)),maxc=18,grenze=240)
RA=[(.1505,.0225),(.4822,.0675),(.4822,.3552),(.1505,.3465)]; RB=.8307; LO=(.2538,.7311,.1519,.8562)  # Rahmen an der Wand (Ecken im Foto), Seitenverhältnis, Bildausschnitt im Rahmen
def loch_(P): a=lambda x,y:P[0]+(P[1]-P[0])*x+(P[3]-P[0])*y; x0,x1,y0,y1=LO; return np.array([a(x0,y0),a(x1,y0),a(x1,y1),a(x0,y1)])
def eichen(z,t):
    """Porträt (schwarzweiß wie das gerahmte Bild): aus dem Dunkel, von den Augen langsam zurück bis zum ganzen Bild im Rahmen"""
    F=Foto('eichen'); q=F.q(.49,.33,'mann'); x,y,b=bahn([(4.0,(.485,.325,.50)),(4.6,(.485,.345,.56)),(5.45,(.5,.5,.985)),(6,(.5,.5,.985))],t); u=ss(4.35,5.45,t); K=lambda t:F.blick(x,y,b,((.045-.045*(t-4.1))*(1-u*.8)-.012*u,.012*(1-u),0),'mann',0,q)
    k=cam(z,K,t); F.hinten(hell=.80,klar=0.); e=ss(4.10,4.62,t); F(hell=.80*e,klar=0.,eb={'hg':dict(hell=.64*e*ss(4.2,4.9,t),klar=0.)}); return dict(fok=float(np.linalg.norm(F.ort(.49,.33,'mann')-k.p)),blende=3.5*(1-u),maxc=8)
def dreh(k,w):
    """Kamera k um die Hochachse schwenken (Grad, + = nach rechts)"""
    a=-math.radians(w); d=k.z-k.p; c,s_=math.cos(a),math.sin(a); return Kam(k.p,k.p+np.array([c*d[0]+s_*d[2],d[1],-s_*d[0]+c*d[2]]),k.fov,getattr(k,'rl',0.))
SCH=8.70   # Schnittpunkt im Reißschwenk
def stube(z,t,port):
    """Zimmer von Otto Carius: das Porträt hängt wirklich hinter ihm an der Wand. Aus dem Bild zurück und hinunter zu ihm; am Ende Reißschwenk nach rechts"""
    F=Foto('alt'); P=tafel_ecken(F,RA,RB,'hg'); H1=loch_(P); c0=H1.mean(0); n=np.cross(P[1]-P[0],P[0]-P[3]); n/=np.linalg.norm(n); h=float(np.linalg.norm(H1[0]-H1[3])); D=2.8
    p,c,u=c0+n*D,c0,(H1[0]-H1[3])/h; f0=2*math.degrees(math.atan(h/2/D))*.997; qa=F.q(.52,.27,'alt'); fz=lambda b:2*math.degrees(math.atan(b*F.av)); m=lambda x,y,b,p:[*p,*F.ort(x,y,q=qa),fz(b),0.]
    E1=m(.468,.405,.86,(.10,.06,.02)); KE=[(4.7,[*p,*c,f0,roll_zu(p,c,u)]),(4.86,[*p,*c,f0,roll_zu(p,c,u)]),(6.35,E1),(7.3,m(.470,.400,.78,(.05,.03,-.02))),(8.75,m(.474,.396,.73,(.01,.01,-.06)))]
    def K(t):
        v=np.array(KE[0][1]) if t<4.86 else None
        if v is None:
            if t<6.35: e=ss(4.86,6.35,t); e2=ss(4.86,6.20,t); a_,b_=np.array(KE[1][1]),np.array(E1); v=lerp(a_,b_,e); v[6]=2*math.degrees(math.atan(math.exp(mix(math.log(math.tan(math.radians(a_[6])/2)),math.log(math.tan(math.radians(b_[6])/2)),e2))))
            else: v=bahn(KE[2:],t)
        w=wack(t,3.)*.004*ss(6.0,6.8,t); k=Kam(v[:3]+w,v[3:6],v[6],v[7]); k.rl=v[7]; g=lin(8.26,SCH+.02,t); return dreh(k,78*g**2.7) if g>0 else k
    k=cam(z,K,t); F.hinten(hell=.75); F(hell=.80,ohne=('rahmen','alt')); T=bild('rahmen')
    ctx.disable(mgl.DEPTH_TEST); tafel(T,P,hell=.74,lin_=False,vor=.05); tafel(port,H1,hell=mix(1.,.92,ss(4.95,5.7,t)),vor=.056); ctx.enable(mgl.DEPTH_TEST)
    F(hell=.80,klar=.86,ton=(.98,1.,1.02),nur=('alt',)); d=ss(7.08,7.34,t)*(1-ss(8.12,8.30,t))
    if d>0: x=schrift('OTTO CARIUS',170,22); c=K(min(t,8.25)); o=c.p+c.w*.62-c.u*.060+c.r*(.006+.010*(1-aus(lin(7.08,8.2,t),3))); b=.112; M=np.eye(4); M[:3,0]=c.r*b; M[:3,1]=c.u*b/x.extra; M[:3,2]=-c.w; M[:3,3]=o; schild(x,M,hell=.92,deck=d)
    fk=float(np.linalg.norm(F.ort(.52,.27,'alt')-k.p)); fw=float(np.linalg.norm(H1.mean(0)-k.p)); return dict(fok=mix(fw,fk,ss(5.0,5.5,t)),blende=mix(1.2,8.,ss(6.1,7.1,t)),maxc=14,grenze=240 if t<8.3 else 420)
def tor(z,t):
    """Kasernentor: der Schwenk landet am Tor, Schub auf den Durchgang zu; bei "gar nicht haben" bleibt die Kamera stehen und das Licht geht zurück"""
    F=Foto('tor'); q=F.q(.43,.66,'hg')
    K0=weg(F,[(8.4,(.470,.560,.84,-.14,.04,.12)),(9.2,(.462,.567,.81,-.11,.035,.05)),(10.45,(.440,.610,.72,-.03,.01,-.24)),(11.0,(.437,.618,.695,-.02,.01,-.28)),(11.8,(.437,.620,.69,-.02,.01,-.29))],'hg',q,hand=.45,s=9.)
    def K(t): k=K0(t); g=1-lin(SCH-.02,9.24,t); return dreh(k,-62*g**2.9) if g>0 else k
    k=cam(z,K,t,[rl((.15,-.55,1.),(.9,1.,1.1))]); d=mix(1.,.34,ss(10.42,11.45,t)); F.hinten(hell=.30*d,klar=.4)
    m=dict(hell=.24,ton=(.90,1.,1.10),klar=.45,sil=.90,silf=(.0040,.0055,.0075),licht=.10)
    F(hell=.92,klar=.62,ton=(.97,1.,1.04),licht=0.,ohne=('banner',),eb={'hg':dict(hell=1.0*d),'haus':dict(hell=.62*d),**{x:m for x in ('p1','p2','p3','rad','hin')}})
    return dict(fok=float(np.linalg.norm(F.ort(.34,.70,'p1')-k.p)),blende=6,maxc=12,grenze=200 if t>9.2 else 420)
def helm(z,t):
    """Kammer: ein ruhiger Schub auf den Jungen unter dem zu großen Helm, dann hinüber zu den schmalen Burschen, hinunter an den Helmen vorbei"""
    F=Foto('helm'); w=ss(12.75,13.55,t); q=mix(F.q(.33,.28,'junge'),F.q(.50,.26,'r2'),w)
    K=weg(F,[(11.3,(.232,.272,.70,-.11,.0,.10)),(11.52,(.237,.270,.68,-.10,.0,.09)),(12.45,(.275,.255,.52,-.05,.0,.03)),(12.95,(.330,.250,.47,-.02,.0,.0)),(13.45,(.455,.258,.455,.02,.0,-.02)),(13.95,(.510,.264,.44,.04,.0,-.03)),(14.20,(.520,.275,.44,.05,.0,-.03)),(14.45,(.545,.62,.46,.05,-.05,-.02)),(14.62,(.560,1.06,.48,.05,-.10,.0))],'junge',q,hand=.35,s=14.)
    k=cam(z,K,t); F.hinten(hell=.5); F(hell=.84,klar=.92,ton=(1.02,1.,.96),eb={'hg':dict(hell=.62,klar=.80),'helme':dict(hell=.78)})
    fa,fb=[float(np.linalg.norm(F.ort(*p,e)-k.p)) for p,e in (((.33,.24),'junge'),((.50,.25),'r2'))]; return dict(fok=mix(fa,fb,ss(12.9,13.5,t)),blende=8,maxc=13,grenze=260 if t<14.2 else 420)
def einzug(z,t):
    """Kran aus den Bäumen herunter, unter dem Spruchband hindurch, den Männern nach"""
    F=Foto('einzug'); q=F.q(.46,.47,'hg'); K=weg(F,[(14.34,(.47,-.42,.80,.0,.09,.30,.02)),(14.66,(.47,.17,.80,.0,.085,.29,.01)),(15.05,(.469,.372,.79,-.005,.070,.22,.0)),(15.6,(.466,.410,.78,-.01,.055,.15,.0)),(16.25,(.455,.435,.75,-.02,.04,.02,.0)),(17.15,(.39,.465,.62,-.03,.02,-.16,.0)),(17.85,(.21,.55,.38,-.03,.0,-.30,.0)),(18.30,(.103,.735,.12,-.02,.0,-.36,.0)),(18.6,(.106,.76,.08,-.02,.0,-.38,.0))],'hg',q,hand=.45,s=21.)
    k=cam(z,K,t); F.hinten(hell=.85); h=mix(1.35,1.,ss(14.5,15.05,t)); F(hell=.90*h,klar=.82,ton=(1.05,1.,.88),blatt=.0030,vor=.5,eb={'menge':dict(hell=.92*h),'banner':dict(hell=.86*h)})
    fa=float(np.linalg.norm(F.ort(.46,.44,'hg')-k.p))*mix(.8,1.,ss(15.3,16.6,t)); fb=float(np.linalg.norm(F.ort(.10,.52,'menge')-k.p)); return dict(fok=mix(fa,fb,ss(17.1,17.75,t)),blende=7,maxc=12,grenze=260 if t>14.9 else 420)
C_=None
def bild1(t):
    global C_
    if C_ is None: C_=Ziel()
    z=A; i=round(t*FPS); g={}
    if t<1.62:
        o,P,s=offizier(z,t); linse(z,**o)
        if 0<=s<.16: ueber(z); feuer(P,.105,s*1.6+.03,hell=30*math.exp(-s*14),saat=3.); feuer(P+[0,.05,0],.06,s*1.6+.02,hell=26*math.exp(-s*16),saat=8.)
        e=ss(1.51,1.62,t); g=dict(belicht=1.06+.55*puls(t,1.50,.05)+5.*e*e,weiss=.80*e,weissf=(1.,.97,.90))
    elif t<4.12: linse(z,**turm(z,t)); e=1-ss(1.62,2.05,t); g=dict(belicht=1.05+3.2*e*e+.45*puls(t,3.42,.05),weiss=.80*(1-ss(1.62,1.86,t)),weissf=(1.,.97,.90),vig=mix(.45,1.0,ss(3.45,4.0,t)))
    elif t<SCH:
        y=z if t<4.86 else B_; linse(y,**eichen(y,min(t,5.6))); g=dict(belicht=1.05,vig=mix(1.0,.45,ss(4.2,5.4,t)))
        if t>=4.86: linse(z,**stube(z,t,B_.c2))
        if t>SCH-.06: linse(C_,**tor(C_,t)); mische(z,C_,lin(SCH-.06,SCH+.02,t))
    elif t<11.52: linse(z,**tor(z,t)); g=dict(vig=mix(.45,1.0,ss(10.45,11.4,t)))
    elif t<14.51:
        linse(z,**helm(z,t))
        if t>14.41: linse(B_,**einzug(B_,t)); mische(z,B_,lin(14.40,14.53,t))
    else: linse(z,**einzug(z,t)); g=dict(belicht=1.0,glanz=.10)
    return ausgabe(z,i,(),**g)
