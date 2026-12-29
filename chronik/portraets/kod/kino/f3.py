"""Teil 3 (46,25 bis 86,69 s): Fernglas -> sowjetische Panzer -> acht Tiger -> zwei -> ins Dorf -> Gefecht -> 22 / 13 -> die Neuen -> Motorrad -> Hinterhalt -> sechs Kugeln -> die Tiger kommen"""
from hilf import *
# kleine Wörter unter den Zahlen 22 und 13, je Sprachfassung (SPR=de|en|es|pt); letzte Zahl = Schrifthöhe
WORT=dict(de=('gemeldet','laut Historiker',.0299),en=('reported','historian\'s count',.0257),es=('reportados','según un historiador',.0206),pt=('relatados','diz um historiador',.0237))[os.environ.get('SPR','de')]
def glas(z,t):
    """Kommandant hebt das Fernglas; die Kamera schiebt an seine Augen heran"""
    F=Foto('glas'); q=F.q(.36,.30,'mann'); K=weg(F,[(46.1,(.40,.48,.95,-.16,.05,.10)),(46.7,(.41,.465,.92,-.12,.04,.05)),(47.6,(.455,.40,.76,-.02,.0,-.05)),(48.5,(.49,.36,.60,.05,-.02,-.13))],'mann',q,hand=.45,s=111.)
    k=cam(z,K,t); F.hinten(hell=.85); F(hell=.84,klar=.86,ton=(1.03,1.,.94),blatt=.0022,eb={'hg':dict(hell=.86),'kuppel':dict(hell=.74)}); return dict(fok=ab(F,k,.42,.30,'mann'),blende=9,maxc=15,grenze=240)
def is2(z,t):
    """Blick durchs Glas: am Rohr entlang bis zur Besatzung, dann reißt der Kommandant das Glas nach links zu den eigenen Panzern"""
    F=Foto('is2'); q=F.q(.5,.5,'panzer'); K=weg(F,[(48.2,(-.03,.43,1.30,.0,.0,.0)),(48.65,(.11,.42,1.30,.0,.0,.0)),(49.5,(.33,.43,1.30,.05,.0,.0)),(50.35,(.525,.44,1.26,.09,.0,-.02)),(50.78,(.535,.44,1.25,.09,.0,-.02)),(51.0,(.46,.44,1.25,.07,.0,.0)),(51.24,(.17,.445,1.25,.02,.0,.0)),(51.4,(-.10,.45,1.25,.0,.0,.0))],'panzer',q,hand=1.3,s=121.,f=1.5)
    k=cam(z,K,t); F.hinten(hell=.7); F(hell=.82,klar=.72,ton=(1.,1.,.96),blatt=.0045); f=ab(F,k,.45,.45,'panzer'); return dict(fok=f*mix(mix(.38,1.12,ss(48.35,48.75,t)),1.,ss(48.75,49.0,t)),blende=16,maxc=24)
def reihe(z,t):
    """Tiger ziehen über das Feld, die Kamera fährt dicht über dem Boden mit; die 8 steht hinter ihnen im Himmel"""
    F=Foto('reihe'); q=F.q(.5,.52,'t4'); s=t-51.24; X=[(51.1,(.850,.470,.66,.08,-.04,.08)),(51.24,(.838,.470,.66,.08,-.04,.08)),(52.0,(.760,.467,.66,.02,-.04,.0)),(53.3,(.600,.462,.68,-.10,-.03,-.07))]; K=weg(F,X,'t4',q,hand=.6,s=131.); xm=float(np.atleast_1d(bahn(X,t))[0])
    k=cam(z,K,t); d=ss(52.55,53.05,t); to=(mix(1.03,1.55,d),mix(1.,.72,d),mix(.93,.38,d)); F.hinten(hell=.85,ton=to); v={'t6':-.050,'t5':-.047,'t4':-.044}
    F(hell=mix(.84,.74,d),klar=mix(.86,.8,d),ton=to,fl=t/14.,nur=('hg',)); e=ss(51.44,51.68,t)*(1-ss(52.58,52.82,t)); ctx.disable(mgl.DEPTH_TEST); zahl('8',F,k,xm*.88+.12*.74,.335+.02*(1-e),.05,.135,e,hell=.98); ctx.enable(mgl.DEPTH_TEST)
    F(hell=mix(.84,.74,d),klar=mix(.86,.8,d),ton=to,ohne=('hg',),eb={n:dict(je=schub(F,x,y,n,v[n]*s),sil=mix(.42,.85,d),silf=(.012,.009,.006)) for n,x,y in [('t6',.97,.54),('t5',.81,.51),('t4',.5,.51)]},vor=.5)   # vor: sonst verdeckt der nahe Ackerboden die Ketten
    return dict(fok=ab(F,k,.81,.51,'t5'),blende=5,maxc=8)
def zwei(z,t):
    """Zwei Tiger vor dem Feuer: der hintere rollt, das Rohr des vorderen schiebt sich davor"""
    F=Foto('zwei'); q=F.q(.24,.70,'hinten'); s=t-53.07; K=weg(F,[(52.9,(.235,.615,.70,-.08,.02,.0)),(54.2,(.265,.600,.82,.0,.0,.0)),(54.62,(.33,.610,.74,.03,.0,-.02)),(55.03,(.62,.70,.34,.05,.0,-.06)),(55.3,(.70,.74,.24,.05,.0,-.08))],'hinten',q,hand=.45,s=141.)
    f=1+.06*math.sin(t*17)+.05*math.sin(t*29+1)+.05*math.sin(t*7.3); k=cam(z,K,t); F.hinten(hell=.75*f); a=.34*(1-aus(lin(53.0,54.75,t),1.6)); F(hell=.92*f,klar=.95,fl=t/2.6,nur=('hg',)); e=ss(53.42,53.62,t)*(1-ss(54.42,54.62,t)); ctx.disable(mgl.DEPTH_TEST); zahl('2',F,k,.245,.485,.10,.185,e,hell=1.0,dy=-.03*(1-e)); ctx.enable(mgl.DEPTH_TEST); F(vor=.25,hell=.92*f,klar=.95,ohne=('hg',),eb={'vorn':dict(je=schub(F,.24,.525,'vorn',a),hell=.80),'hinten':dict(je=schub(F,.24,.7,'hinten',.030-.022*s),hell=.86*f)}); return dict(fok=mix(ab(F,k,.24,.7,'hinten'),ab(F,k,.35,.53,'vorn'),ss(53.9,54.3,t)),blende=8,maxc=13)
RADD=[('panzer',x,y,.0185,.041) for x,y in [(.633,.582),(.678,.588),(.728,.585)]]
def dorf(z,t):
    """Zwischen den Scheunen: der Tiger rollt hinter der rechten hervor"""
    F=Foto('dorf'); q=F.q(.66,.45,'panzer'); K=weg(F,[(54.9,(.36,.50,.50,.12,.0,-.10)),(55.2,(.47,.49,.64,.07,-.01,-.08)),(55.8,(.625,.465,.70,.0,-.02,-.12)),(56.5,(.635,.455,.60,-.05,-.03,-.34))],'panzer',q,hand=.55,s=151.)
    a=.24*(1-ss(54.6,56.45,t)); k=cam(z,K,t); F.hinten(hell=.85); F(vor=.25,hell=.88,klar=.86,ton=(1.04,1.,.92),blatt=.003,rad=RADD,rph=a/.0185,krw=.2,eb={'panzer':dict(je=schub(F,.66,.5,'panzer',a)),'links':dict(hell=.72),'rechts':dict(hell=.80)}); return dict(fok=ab(F,k,.66,.45,'panzer'),blende=7,maxc=13,grenze=240)
def rauch(z,t):
    """Tiger bricht durch den Rauch"""
    F=Foto('rauch'); q=F.q(.45,.5,'panzer'); s=t-56.32; K=weg(F,[(56.2,(.315,.475,1.30,-.12,-.04,.06)),(56.8,(.345,.48,1.22,-.03,-.05,.0)),(57.5,(.395,.49,1.10,.08,-.05,.0))],'panzer',q,hand=1.6,s=161.,f=3.2,stoss=[(56.32,.8)])
    k=cam(z,K,t); F.hinten(hell=.85); F(hell=.86,klar=.70,ton=(1.02,1.,.97),fl=t/1.3,eb={'panzer':dict(je=schub(F,.45,.6,'panzer',.05-.06*s,.004*math.sin(t*31),-.20+.42*s))}); return dict(fok=ab(F,k,.3,.4,'panzer'),blende=6,maxc=12)
TF=57.62
def feuert(z,t):
    """Tiger schießt"""
    F=Foto('feuer'); q=F.q(.4,.45,'panzer'); s=t-TF; K=weg(F,[(57.25,(.345,.475,1.16,.06,-.06,.05)),(57.6,(.335,.47,1.10,.04,-.07,.0)),(58.6,(.325,.455,1.00,-.04,-.08,-.05))],'panzer',q,hand=.5,s=171.,stoss=[(TF,4.2)])
    P=F.ort(.175,.355,'panzer'); b=puls(t,TF,.06); k=cam(z,K,t,[pnl(P+[-.05,.05,.15],.9,(6.*b,4.*b,1.9*b))]); r=puls(t,TF,.16); F.hinten(hell=.85); F(hell=.84,klar=.84,ton=(1.02,1.,.95),fl=t/1.6,eb={'panzer':dict(je=schub(F,.5,.6,'panzer',.012*r,-.004*r,-.09*r)),'hg':dict(hell=.78)}); return dict(fok=ab(F,k,.35,.42,'panzer'),blende=6,maxc=12,grenze=260),P,s
def brand(z,t):
    """Infanterie vor dem brennenden Haus"""
    F=Foto('brand'); q=F.q(.5,.55,'s2'); K=weg(F,[(58.3,(.36,.50,.80,-.34,.02,.12)),(59.0,(.45,.495,.76,-.14,.01,.0)),(60.0,(.58,.47,.70,.16,-.01,-.16))],'s2',q,hand=.9,s=181.,f=1.8,stoss=[(58.45,.8)])
    k=cam(z,K,t); F.hinten(hell=.8); F(hell=.80,klar=.66,ton=(1.03,1.,.93),blatt=.003,fl=t/3.2); return dict(fok=ab(F,k,.5,.6,'s2'),blende=7,maxc=13)
def gegen(z,t):
    """Danach: Rauch über dem Feld, die Kamera steigt"""
    F=Foto('gegen'); q=F.q(.4,.65,'hg'); K=weg(F,[(59.7,(.42,.60,.62,-.06,-.02,.0)),(61.2,(.43,.50,.90,.02,.10,.14))],'hg',q,hand=.3,s=191.)
    k=cam(z,K,t); F.hinten(hell=.85); F(hell=.84,klar=.82,ton=(1.03,1.,.92),blatt=.0035,fl=t/5.); return dict(fok=ab(F,k,.45,.6,'hg'),blende=5,maxc=10)
def wracks(z,t):
    """Soldaten blicken auf die Wracks; die Zahlen stehen auf der Straße im Rauch"""
    F=Foto('wracks'); q=F.q(.5,.45,'hg'); K=weg(F,[(60.4,(.50,.385,.72,-.16,.06,.10)),(62.2,(.49,.425,.78,-.07,.02,.04)),(64.8,(.475,.42,.75,.02,.01,-.06)),(67.0,(.465,.405,.68,.12,.0,-.24))],'hg',q,hand=.35,s=201.)
    k=cam(z,K,t); F.hinten(hell=.7); a=ss(63.42,64.2,t); g=mix(1.,.86,a); d=mix(1.,.52,ss(61.25,62.15,t)); F(hell=.84*g*d,klar=mix(.52,.40,a),ton=(1.06,1.,.88),blatt=.0025,fl=t/6.,nur=('hg',)); qz=.30; e1=ss(61.60,61.95,t)*(1-ss(65.35,65.75,t)); e2=ss(65.72,66.05,t)*(1-ss(66.62,66.80,t)*0); ctx.disable(mgl.DEPTH_TEST)
    zahl('22',F,k,.47,.285,qz,.135,e1,hell=.98,dy=-.02*(1-e1)); zahl(WORT[0],F,k,.47,.372,qz,.036,e1*ss(61.9,62.3,t),hell=.98,sperr=10); zahl('13',F,k,.47,.285,qz,.135,e2,hell=.98); zahl(WORT[1],F,k,.47,.372,qz,WORT[2],e2,hell=.98,sperr=8)
    ctx.enable(mgl.DEPTH_TEST); F(hell=.84*g*mix(1.,d,.45),klar=mix(.84,.62,a),blatt=.0025,ohne=('hg',)); return dict(fok=mix(ab(F,k,.55,.6,'vorn'),1/qz-k.p[2]*0,ss(61.3,61.7,t)),blende=5,maxc=9)
def rohr(z,t):
    """Zum ersten Mal im Gefecht: Blick der jungen Soldaten auf einen Tiger; Kranfahrt von der Bugplatte zur Mündung, am Ende ins Dunkel des Rohrs"""
    F=Foto('rohr'); q=F.q(.42,.25,'rohr'); K=weg(F,[(66.6,(.70,.80,.34,.10,.02,.05)),(67.6,(.655,.765,.40,.05,.0,.02)),(68.8,(.52,.63,.66,.0,-.02,.0)),(69.9,(.430,.515,.92,-.02,-.05,.0)),(71.5,(.426,.485,.84,.03,-.08,-.08)),(72.02,(.422,.24,.42,.03,-.05,-.10)),(72.33,(.421,.050,.055,.0,.0,-.12))],'rohr',q,hand=.6,s=216.,f=2.6)
    k=cam(z,K,t); F.hinten(hell=.85); F(hell=.84,klar=.66,ton=(1.02,1.,.95),fl=t/2.4); return dict(fok=mix(mix(ab(F,k,.70,.80,'panzer'),ab(F,k,.30,.50,'panzer'),ss(68.0,69.5,t)),ab(F,k,.42,.1,'rohr'),ss(71.4,72.0,t)),blende=7,maxc=13,grenze=260)
def karte(z,t):
    """Carius nah: ruhiger Schub, bei 'selbst' geht das Licht zurück"""
    F=Foto('karte'); q=F.q(.55,.5,'mann'); K=weg(F,[(72.1,(.53,.47,1.0,-.07,.0,.08)),(74.6,(.555,.52,.78,.0,-.01,-.03)),(75.7,(.565,.54,.70,.03,-.01,-.07))],'mann',q,hand=.3,s=221.); d=mix(1.,.50,ss(74.62,75.3,t))
    k=cam(z,K,t,[rl((.8,-.35,-.5),(.10*(2-d),.11*(2-d),.13*(2-d)))]); F.hinten(hell=.6*d); F(hell=.84*d,klar=mix(.86,.55,ss(74.6,75.3,t)),eb={'hg':dict(hell=.70*d*d),'rueck':dict(hell=.72*d*d),'rechts':dict(hell=.70*d*d)}); return dict(fok=ab(F,k,.55,.52,'mann'),blende=9,maxc=15)
T6=[80.70,80.93,81.17,81.40,81.66,81.92]
RADB=[('krad',.900,.857,.106,.118),('krad',.100,.893,.096,.106)]
def fahrt(z,t):
    """Beiwagengespann in voller Fahrt: vom drehenden Vorderrad hinauf zu den Schattenrissen vor dem brennenden Dorf"""
    F=Foto('beiwagen'); q=F.q(.49,.46,'krad'); s=t-75.52; g=mix(.52,1.,ss(75.75,76.5,t))
    K=weg(F,[(75.3,(.820,.775,.40,-.09,.0,.0,.06)),(75.85,(.800,.750,.44,-.04,.0,.0,.035)),(77.0,(.690,.585,.74,-.02,-.03,.02,.0)),(79.3,(.680,.570,.78,.04,-.05,.03,-.015))],'krad',q,hand=1.0,s=231.,f=2.6)
    je=(0,.0045*math.sin(t*47)+.003*math.sin(t*71),0); D=.16-.115*s; k=cam(z,K,t,[rl((-.35,.25,1.),(.9*g,.72*g,.46*g))]); F.hinten(hell=.9,klar=.5,ton=(1.10,1.,.80))
    F(fl=t/5.,rad=RADB,rph=-t*21.,krw=.95,vor=0,eb={'hg':dict(je=(D,0,0),hell=mix(.62,1.05,g),klar=mix(.6,.42,g),ton=(1.16,1.,.70),fern=(1.1,6.,.70*g+.15,.86)),'krad':dict(je=je,hell=.80,klar=.7,ton=(1.05,1.,.88),sil=.86*g,silf=(.016,.012,.008)),'gabel':dict(je=je,hell=.80,klar=.7,ton=(1.05,1.,.88),sil=.86*g,silf=(.016,.012,.008))})
    teilchen(360,(3.4,2.4,2.6),mitte=tuple(k.p+k.w*2.6),vel=(-1.5,.10,.2),gr=.0032,streu=.8,farbe=(1.,.90,.70),hell=.55,basis=.4,fok=1.9,blende=5,maxc=8,wirbel=.25,saat=8,nah=1.3)   # nur ferner Staub: nahe Teilchen wurden zu Balken
    return dict(fok=float(np.linalg.norm(F.ort(.49,.46,'krad')-k.p))*mix(.72,.90,g),blende=mix(8,22,g),maxc=mix(15,30,g),grenze=240)
MB=[(.452,.408),(.585,.40),(.375,.43),(.525,.385),(.640,.415),(.435,.41)]
def ruinen(z,t):
    """Der Hinterhalt: Blick des Fahrers in das leere, verbrannte Dorf. Die Zeit dehnt sich, sechs Blitze, die Kamera stürzt in den Schutt"""
    F=Foto('truemmer'); q=F.q(.47,.55,'hg'); n=sum(t>=x for x in T6); r=1-ss(78.95,79.7,t); f=ss(81.95,82.95,t)
    K=weg(F,[(78.4,(.520,.500,.96,-.10,.04,.26,.03)),(79.1,(.500,.490,.92,-.04,.03,.06,.015)),(80.70,(.490,.480,.82,.0,.02,-.10,.0)),(81.92,(.478,.475,.76,.03,.01,-.20,-.02)),(82.55,(.50,.63,.66,.03,-.10,-.22,.32)),(83.1,(.53,.80,.56,.02,-.24,-.20,.62)),(83.6,(.535,.82,.55,.02,-.25,-.20,.66))],'hg',q,hand=.45+1.4*r,s=235.,f=1.1+1.9*r,stoss=[(x,1.7) for x in T6]+[(82.95,3.)])
    L=[]; B=[]
    for (x,y),x0 in zip(MB,T6):
        a=t-x0; P=F.ort(x,y,'hg')*.985
        if 0<=a<.32: B.append((P,a)); L.append(pnl(P+[0,.04,.10],.55,tuple(5.*math.exp(-a*22)*c for c in (1.,.80,.56))))
    h=ss(78.9,80.3,t); d=(1.-.06*n)*(1-.9*ss(82.4,83.25,t)); k=cam(z,K,t,L); T=(mix(1.08,.98,h),1.,mix(.84,1.02,h)); e=dict(hell=mix(.86,.62,h)*d,klar=mix(.80,.44,h),ton=T,fern=(1.6,9.,.50,mix(.60,.34,h)*d)); F.hinten(hell=.6*d,klar=.4,ton=T); F(eb={x:e for x in F.namen},gam=mix(1.,1.10,h))
    teilchen(260,(3.4,2.4,3.4),mitte=tuple(k.p+k.w*1.8),vel=(.10,-.05,.05),gr=.0032,streu=.8,farbe=(1.,.97,.92),hell=1.02*d,basis=.4,fok=2.2,blende=6,maxc=8,wirbel=.2,saat=12,nah=1.1)   # heller, ferner Staub: dunkle nahe Teilchen sahen am Himmel wie Schmutzflecken aus
    return dict(fok=mix(ab(F,k,.45,.42,'hg'),ab(F,k,.52,.86,'eimer'),f),blende=mix(7,10,f),maxc=mix(11,18,f),grenze=240),B,k
def osten(z,t):
    """Aus dem Dunst rollt der Tiger frontal heran"""
    F=Foto('osten'); q=F.q(.28,.55,'panzer'); s=t-83.46; w=.35+.25*s; K=weg(F,[(83.2,(.36,.53,.70,.12,-.16,-.05)),(85.2,(.32,.545,.60,.04,-.20,-.25)),(86.8,(.295,.55,.52,-.02,-.22,-.45))],'panzer',q,hand=.5+.9*s/3.2,s=251.,f=3.4)
    k=cam(z,K,t); h=1-ss(83.46,85.6,t); F.hinten(hell=.7); F(vor=.4,hell=.80,klar=.55,ton=(.96,1.,1.05),blatt=.002,fern=(1.2,6.5,.88*h+.10,.17),eb={'panzer':dict(je=schub(F,.28,.6,'panzer',.0,.0015*math.sin(t*41),-.55+.34*s))}); return dict(fok=ab(F,k,.29,.55,'panzer'),blende=7,maxc=12,grenze=220)
def bild3(t):
    z=A; i=round(t*FPS); g={}
    if t<48.35: linse(z,**glas(z,t)); g=dict(belicht=mix(3.2,1.,aus(lin(46.25,46.75,t),2.4)),glanz=mix(.30,.07,ss(46.25,46.8,t)))
    elif t<51.24:
        linse(z,**is2(z,t)); w=wack(t,5.,1.4)*.010; fernglas(z,.5+w[0],.52+w[1],.300,ab=.105,weich=.022,deck=1.)
    elif t<53.07:
        linse(z,**reihe(z,t))
        if t<51.74: w=wack(t,5.,1.4)*.010; fernglas(z,.5+w[0],.52+w[1],.300+1.4*ein(lin(51.32,51.72,t),2.),ab=.105,weich=.022,deck=1.)
        if t>=52.80: linse(B_,**zwei(B_,t)); mische(z,B_,ss(52.80,53.07,t))
    elif t<55.03: linse(z,**zwei(z,t))
    elif t<56.32:
        linse(z,**dorf(z,t))
        if t<55.20: linse(B_,**zwei(B_,t)); mische(z,B_,1-ss(55.03,55.20,t))
    elif t<57.35: linse(z,**rauch(z,t)); g=dict(belicht=1.+.8*puls(t,56.32,.06))
    elif t<58.45:
        o,P,s=feuert(z,t); linse(z,**o)
        if 0<=s<.95: ueber(z); [feuer(P+[-.16-.20*s+.1*j,.05+.16*s+.03*j,.05],.20+.42*s**.6,.55+s*.8+j*.3,hell=.62*ss(.02,.16,s)*(1-ss(.35,.95,s)),saat=21.+j*5,n=2,f0=(.95,.93,.90),f1=(.55,.53,.52)) for j in (0,1)]
        if 0<=s<.34: feuer(P,.27,s*1.2+.03,hell=20*math.exp(-s*15),saat=3.); feuer(P+[-.20,.03,.05],.24,s*1.2+.02,hell=17*math.exp(-s*16),saat=9.); feuer(P+[.06,.0,.05],.15,s*1.3+.02,hell=12*math.exp(-s*18),saat=15.)
        g=dict(belicht=1.+.55*puls(t,TF,.06),stoss=(.30,.60,max(0,s)*2.2,.024*(1-ss(0,.4,s)) if s>0 else 0.))
    elif t<59.86: linse(z,**brand(z,t))
    elif t<60.71:
        linse(z,**gegen(z,t))
        if t>=60.38: linse(B_,**wracks(B_,t)); rauchwisch(z,B_,ss(60.38,61.0,t),farbe=(.16,.155,.16),korn=2.,zug=(.7,.4),mitte=(.45,.55))
    elif t<66.80:
        if t<61.0: linse(z,**gegen(z,t)); linse(B_,**wracks(B_,t)); rauchwisch(z,B_,ss(60.38,61.0,t),farbe=(.16,.155,.16),korn=2.,zug=(.7,.4),mitte=(.45,.55))
        else: linse(z,**wracks(z,t))
    elif t<72.31:
        linse(z,**rohr(z,t))
        if t<67.12: linse(B_,**wracks(B_,t)); mische(z,B_,1-ss(66.72,67.12,t)) if 0 else rauchwisch(z,B_,1-ss(66.62,67.12,t),farbe=(.40,.38,.35),korn=2.4,zug=(-.5,.3),mitte=(.3,.6))
    elif t<75.52: linse(z,**karte(z,t)); g=dict(vig=mix(.45,.9,ss(74.6,75.4,t)),schwarz=1-ss(72.29,72.75,t))
    elif t<78.72: linse(z,**fahrt(z,t)); g=dict(vig=.55,glanz=.12,belicht=1.05)
    elif t<83.46:
        o,B,k=ruinen(z,t); linse(z,**o); n=sum(t>=x for x in T6)
        if B:
            ueber(z)
            for P,a in B: feuer(P,.17,a*1.2+.03,hell=30*math.exp(-a*15),saat=3.+P[0]*5,n=3)
        if t<79.14: linse(B_,**fahrt(B_,t)); rauchwisch(z,B_,1-ss(78.72,79.14,t),farbe=(.46,.40,.32),korn=2.2,zug=(-1.6,.2),mitte=(.35,.5))
        h=ss(79.,80.2,t); g=dict(belicht=1.+.40*ruck(t,T6,1.,.035),vig=mix(.5,.62,h),korn=mix(.07,.10,h),satt_=mix(.96,.66,h),schwarz=ss(82.75,83.35,t),stoss=(.5,.5,(t-max([x for x in T6 if x<=t] or [80.7]))*2.6,.010 if 80.7<=t<82.2 else 0.))
    else: linse(z,**osten(z,t)); g=dict(schwarz=1-ss(83.40,84.3,t),vig=.7)
    return ausgabe(z,i,(),**g)
