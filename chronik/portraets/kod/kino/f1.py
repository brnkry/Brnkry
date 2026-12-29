"""Teil 1 (0 bis 21,6 s): Offizier -> Schuss -> Carius im Turm -> Porträt an der Wand -> Kasernentor -> Musterung -> Einzug"""
from hilf import *
def offizier(z,t):
    F=Foto('kombat'); P=F.ort(.223,.030,'mann'); s=t-1.80; q=F.q(.36,.26,'mann')
    K=weg(F,[(-.3,(.300,.335,.70,-.16,-.03,.06)),(.7,(.285,.265,.62,-.06,-.07,-.02)),(1.45,(.262,.170,.50,.03,-.10,-.09)),(1.8,(.250,.135,.45,.07,-.12,-.12)),(2.6,(.250,.135,.45,.07,-.12,-.12))],'mann',q,hand=.5,s=2.,stoss=[(1.80,1.6)])
    def flug(t):
        k=K(t); s=t-1.86
        if s<=0: return k
        d=F.ort(.42,-.02,'hg'); d=d/np.linalg.norm(d); e=s**2.6; return Kam(k.p+d*e*95,mix(k.z,k.p+d*40,ss(0,.22,s)),mix(k.fov,64,ss(0,.35,s)),k_roll(s))
    k_roll=lambda s:.35*ss(0,.5,s)
    b=puls(t,1.80,.045); L=[pnl(P+[0,.03,.05],.55,(6.2*b,4.4*b,2.4*b)),rl((-.5,-.3,-.6),(.0,.0,.0))]
    k=cam(z,flug,t,L); F.hinten(hell=.80,klar=.95); je=(-.012*puls(t,1.80,.07),-.014*puls(t,1.80,.07),0) if s>0 else (0,0,0)
    F(hell=.86,klar=1.,gam=1.06,fl=t/9.,eb={'mann':dict(je=je,hell=.92,licht=1.),'hg':dict(hell=.80,licht=.05)})
    return dict(fok=float(np.linalg.norm(F.ort(.30,.22,'mann')-k.p)),blende=7,maxc=14,grenze=260),P,s
def turm(z,t):
    F=Foto('turm'); q=F.q(.515,.34,'mann'); h=ss(4.56,4.66,t)
    K=weg(F,[(1.95,(.50,.42,1.10,0,.16,1.9,.10)),(2.25,(.505,.40,.86,0,.05,.55,.03)),(2.55,(.512,.375,.66,.02,.0,.08,0)),(3.2,(.514,.375,.60,.05,-.01,.0,-.004)),(4.55,(.514,.385,.52,.11,-.03,-.09,-.012)),(4.75,(.508,.392,.50,.10,-.05,-.10,.030)),(5.2,(.49,.42,.48,.06,-.13,-.12,.10))],'mann',q,hand=.35,s=5.,stoss=[(4.56,1.7)])
    b=puls(t,4.56,.05); k=cam(z,K,t,[rl((.4,-.25,-.85),(5*b,4.6*b,4.*b))]); d=mix(1.,.42,ss(4.60,5.0,t)); sa=mix(1.,.18,ss(4.58,4.85,t)); F.hinten(hell=.75*d,klar=sa,lod=4.)
    F(hell=.88*d,klar=sa,eb={'hg':dict(hell=.80*d),'deckel':dict(hell=.70*d),'mann':dict(hell=1.0*d),'kuppel':dict(hell=.80*d)})
    return dict(fok=float(np.linalg.norm(F.ort(.515,.34,'mann')-k.p)),blende=mix(7.,13.,ss(4.6,5.1,t)),maxc=18,grenze=240)
RA=[(.1505,.0225),(.4822,.0675),(.4822,.3552),(.1505,.3465)]; RB=.8307; LO=(.2538,.7311,.1519,.8562)  # Rahmen an der Wand (Ecken im Foto), Seitenverhältnis, Bildausschnitt im Rahmen
def loch_(P): a=lambda x,y:P[0]+(P[1]-P[0])*x+(P[3]-P[0])*y; x0,x1,y0,y1=LO; return np.array([a(x0,y0),a(x1,y0),a(x1,y1),a(x0,y1)])
def eichen(z,t):
    """Porträt: von den Augen langsam zurück bis zum ganzen Bild, das dann im Rahmen steht"""
    F=Foto('eichen'); q=F.q(.49,.33,'mann'); x,y,b=bahn([(4.97,(.485,.325,.50)),(5.5,(.485,.345,.565)),(6.5,(.5,.5,.985)),(7,(.5,.5,.985))],t); u=ss(5.2,6.5,t); K=lambda t:F.blick(x,y,b,((.055-.045*(t-4.97))*(1-u*.8)-.012*u,.012*(1-u),0),'mann',0,q)
    k=cam(z,K,t); F.hinten(hell=.80,klar=.9); e=mix(1.25,1.,ss(4.97,5.3,t)); sa=mix(.30,1.,ss(4.97,5.45,t))*mix(1.,.0,ss(6.3,7.5,t)); g=mix(1.,.80,ss(6.3,7.5,t)); F(hell=.84*e*g,klar=sa,eb={'hg':dict(hell=.66*e*g,klar=sa)}); return dict(fok=float(np.linalg.norm(F.ort(.49,.33,'mann')-k.p)),blende=3.5*(1-u),maxc=8)
def stube(z,t,port,tor_):
    """Zimmer von Otto Carius: das Porträt hängt im Rahmen, er steht davor; danach Flug in das zweite Bild"""
    F=Foto('alt'); P=tafel_ecken(F,RA,RB,'hg'); P2=P+(P[3]-P[0])*1.035; H1,H2=loch_(P),loch_(P2); f0=40.; qa=F.q(.52,.27,'alt')
    def vor(Q,f,g=1.): p,c,u=vor_tafel(Q,f,g); return [*p,*c,f,roll_zu(p,c,u)]
    a=vor(H1,f0,1.004); a2=vor(H1,f0,.80); e=vor(H2,f0,1.004); fz=lambda b:2*math.degrees(math.atan(b*F.av)); m=lambda x,y,b,p:[*p,*F.ort(x,y,q=qa),fz(b),0.]
    g=lerp(P[0],P[1],.1); KE=[(5.6,a),(6.15,a),(6.75,[*(np.array(a2[:3])+[.10,.02,.55]),*(np.array(a[3:6])+[.10,-.05,0]),41.,a[7]*.6]),(7.75,m(.475,.395,.74,(.10,.03,-.02))),(8.80,m(.470,.400,.71,(.03,.02,-.08))),(9.24,[-.60,-.03,-1.25,*(H2.mean(0)+[.12,0,0]),46.,e[7]*.6]),(9.62,e),(9.8,e)]
    def K(t): v=bahn(KE,t); w=wack(t,3.)*.004*ss(6.6,7.4,t)*(1-ss(9.0,9.4,t)); return Kam(v[:3]+w,v[3:6],v[6],v[7])
    k=cam(z,K,t); F.hinten(hell=.75); F(hell=.80,ohne=('rahmen','alt')); T=bild('rahmen')
    ctx.disable(mgl.DEPTH_TEST); tafel(T,P,hell=.74,lin_=False,vor=.05); tafel(port,H1,hell=.92 if t>7. else mix(1.,.92,ss(6.15,7.,t)),vor=.056); tafel(T,P2,hell=.70,lin_=False,vor=.05)
    if tor_ is not None: tafel(tor_,H2,hell=mix(.80,1.,ss(9.0,9.55,t)),vor=.056)
    ctx.enable(mgl.DEPTH_TEST); F(hell=.80,klar=.86,ton=(.98,1.,1.02),nur=('alt',)); d=ss(7.55,7.85,t)*(1-ss(8.88,9.08,t))
    if d>0: x=schrift('OTTO CARIUS',170,22); c=K(max(8.4,t)); o=c.p+c.w*.62-c.u*.060+c.r*(.006+.010*(1-aus(lin(7.55,8.9,t),3))); b=.112; M=np.eye(4); M[:3,0]=c.r*b; M[:3,1]=c.u*b/x.extra; M[:3,2]=-c.w; M[:3,3]=o; schild(x,M,hell=.92,deck=d)
    fk=float(np.linalg.norm(F.ort(.52,.27,'alt')-k.p)); fw=float(np.linalg.norm(H1.mean(0)-k.p)); f2=float(np.linalg.norm(H2.mean(0)-k.p)); return dict(fok=mix(mix(fw,fk,ss(6.9,7.6,t)),f2,ss(8.9,9.3,t)),blende=9,maxc=16,grenze=240)
def tor(z,t):
    """Kasernentor: Blick zwischen den Posten hindurch in den hellen Durchgang; dann geht das Licht aus und die Kamera weicht zurück"""
    F=Foto('tor'); q=F.q(.43,.66,'hg')
    K=weg(F,[(8.4,(.47,.52,.96,-.16,.06,.30)),(9.6,(.455,.575,.84,-.09,.04,.02)),(11.9,(.428,.655,.56,.02,-.01,-.50)),(12.12,(.428,.655,.56,.02,-.01,-.52)),(12.9,(.440,.62,.80,-.03,.03,-.06)),(13.6,(.450,.585,.90,-.05,.04,.08))],'hg',q,hand=.45,s=9.,stoss=[(12.06,.6),(12.42,.6),(12.80,.9)])
    a,b,c=ss(12.06,12.09,t),ss(12.42,12.45,t),ss(12.80,12.83,t); k=cam(z,K,t,[rl((.15,-.55,1.),(.9*(1-.8*c),1.*(1-.8*c),1.1*(1-.8*c)))]); v=float(np.linalg.norm(k.p-[0,0,0]))*(1 if k.p[2]<0 else -1); n=mix(mix(mix(9.,3.0,a),2.15,b),1.62,c)-v; d=mix(mix(1.,.80,b),.42,c); F.hinten(hell=.30*d,klar=.4)
    m=dict(hell=.24,ton=(.90,1.,1.10),klar=.45,sil=.90,silf=(.0040,.0055,.0075),licht=.10)
    F(hell=.92,klar=.62,ton=(.97,1.,1.04),licht=0.,ohne=('banner',),eb={'hg':dict(hell=1.0*d,fern=(n*.90,n*1.10,a,.0025)),'haus':dict(hell=.62*d),**{x:m for x in ('p1','p2','p3','rad','hin')}})
    return dict(fok=float(np.linalg.norm(F.ort(.34,.70,'p1')-k.p)),blende=6,maxc=12,grenze=200)
def helm(z,t):
    """Kammer: Helm auf dem Kopf des Jungen, zwei harte Stöße (zweimal, abgelehnt), dann Fahrt hinter den Helmen an den schmalen Burschen entlang"""
    F=Foto('helm')
    if t<15.30:
        q=F.q(.33,.28,'junge'); K=weg(F,[(13.4,(.235,.270,.70,-.10,.0,.10)),(13.53,(.235,.270,.70,-.10,.0,.10)),(13.66,(.240,.262,.56,-.07,.0,.0)),(14.05,(.243,.260,.545,-.06,.0,.0)),(14.18,(.285,.245,.41,-.02,.0,-.02)),(14.63,(.287,.243,.40,-.01,.0,-.03)),(14.76,(.322,.232,.235,.05,.01,-.06)),(15.4,(.324,.232,.222,.065,.01,-.07))],'junge',q,hand=.35,s=14.,stoss=[(13.53,.5),(14.05,.5),(14.67,.9)]); d=mix(1.,.78,ss(14.67,14.85,t)); e='junge'; pf=(.33,.24)
    else:
        q=F.q(.50,.26,'r2'); K=weg(F,[(15.1,(.62,.80,.46,-.14,-.10,-.02)),(15.45,(.60,.72,.46,-.12,-.09,-.03)),(16.12,(.505,.34,.42,-.02,-.05,-.05)),(17.2,(.560,.27,.40,.09,.02,-.02)),(17.40,(.575,.265,.40,.11,.02,-.02)),(17.62,(.60,1.45,.50,.12,-.20,.0))],'r2',q,hand=.35,s=15.); d=1.; e='r2'; pf=(.50,.25)
    k=cam(z,K,t); F.hinten(hell=.5*d); F(hell=.84*d,klar=.92,ton=(1.02,1.,.96),eb={'hg':dict(hell=.62*d,klar=.80),'helme':dict(hell=.78*d)})
    ff=float(np.linalg.norm(F.ort(*pf,e)-k.p)); fv=float(np.linalg.norm(F.ort(.62,.80,'helme')-k.p)); return dict(fok=mix(fv,ff,ss(15.45,16.05,t)) if t>=15.30 else ff,blende=9,maxc=15,grenze=260)
def einzug(z,t):
    """Kran aus den Bäumen herunter, unter dem Spruchband hindurch, den Männern nach"""
    F=Foto('einzug'); q=F.q(.46,.47,'hg'); K=weg(F,[(17.45,(.47,-.42,.86,.0,.10,.40,.03)),(17.80,(.47,.12,.84,.0,.09,.34,.02)),(18.4,(.468,.235,.82,-.01,.07,.28,.0)),(19.6,(.460,.31,.76,-.02,.04,.04,.0)),(20.5,(.40,.40,.62,-.03,.02,-.16,.0)),(21.15,(.21,.55,.38,-.03,.0,-.30,.0)),(21.55,(.103,.735,.12,-.02,.0,-.36,.0)),(21.9,(.106,.76,.08,-.02,.0,-.38,.0))],'hg',q,hand=.45,s=21.)
    k=cam(z,K,t); F.hinten(hell=.85); h=mix(1.35,1.,ss(17.5,18.1,t)); F(hell=.90*h,klar=.82,ton=(1.05,1.,.88),blatt=.0030,eb={'menge':dict(hell=.92*h),'banner':dict(hell=.86*h)})
    fa=float(np.linalg.norm(F.ort(.46,.44,'hg')-k.p))*mix(.8,1.,ss(18.5,20.0,t)); fb=float(np.linalg.norm(F.ort(.10,.52,'menge')-k.p)); return dict(fok=mix(fa,fb,ss(20.4,21.1,t)),blende=7,maxc=12,grenze=260)
C_=None
def bild1(t):
    global C_
    if C_ is None: C_=Ziel()
    z=A; i=round(t*FPS); g={}; T=[]
    if t<2.40:
        o,P,s=offizier(z,t); linse(z,**o); k=Z['_k']
        if 0<=s<.16: ueber(z); feuer(P,.105,s*1.6+.03,hell=30*math.exp(-s*20),saat=3.); feuer(P+[0,.05,0],.06,s*1.6+.02,hell=26*math.exp(-s*22),saat=8.)
        g=dict(belicht=1.06+.55*puls(t,1.80,.05))
    if t<1.95: pass
    elif t<4.97:
        y=A if t>=2.40 else B_; linse(y,**turm(y,t))
        if t<2.40: rauchwisch(A,B_,ss(1.90,2.40,t),farbe=(.62,.64,.68),korn=1.6,zug=(.9,1.6),mitte=(.5,.62))
        else: g=dict(belicht=1.05+1.6*puls(t,4.56,.045),stoss=(.5,.47,(t-4.56)*2.2,.020*(1-ss(4.56,4.95,t)) if t>4.56 else 0.),vig=mix(.45,1.0,ss(4.6,4.97,t)))
    elif t<9.62:
        y=A if t<6.0 else B_; linse(y,**eichen(y,min(t,7.6)))
        if t>=6.0:
            if t>=6.9: linse(C_,**tor(C_,max(t,8.4)))
            linse(A,**stube(A,t,B_.c2,C_.c2 if t>=6.9 else None))
        g=dict(belicht=1.05)
    elif t<13.53: linse(A,**tor(A,t))
    elif t<17.54: linse(A,**helm(A,t))
    else: linse(A,**einzug(A,t)); g=dict(belicht=1.0,glanz=.10)
    return ausgabe(z,i,T,**g)
def probe_tor(t): linse(A,**tor(A,t)); return ausgabe(A,round(t*FPS))
