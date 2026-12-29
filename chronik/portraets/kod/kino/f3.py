"""Teil 3 (46,25 bis 86,69 s): Fernglas -> sowjetische Panzer -> acht Tiger -> zwei -> ins Dorf -> Gefecht -> 22 / 13 -> die Neuen -> Motorrad -> Hinterhalt -> sechs Kugeln -> die Tiger kommen"""
from hilf import *
def glas(z,t):
    """Kommandant hebt das Fernglas; die Kamera schiebt an seine Augen heran"""
    F=Foto('glas'); q=F.q(.36,.30,'mann'); K=weg(F,[(46.1,(.40,.46,1.02,-.16,.05,.16)),(46.6,(.41,.45,.96,-.12,.04,.08)),(47.6,(.49,.37,.66,-.02,.0,-.10)),(48.5,(.53,.345,.46,.05,-.02,-.20))],'mann',q,hand=.45,s=111.)
    k=cam(z,K,t); F.hinten(hell=.85); F(hell=.84,klar=.86,ton=(1.03,1.,.94),blatt=.0022,eb={'hg':dict(hell=.86),'kuppel':dict(hell=.74)}); return dict(fok=ab(F,k,.42,.30,'mann'),blende=9,maxc=15,grenze=240)
def is2(z,t):
    """Blick durchs Glas: am Rohr entlang bis zur Besatzung"""
    F=Foto('is2'); q=F.q(.5,.5,'panzer'); K=weg(F,[(48.2,(-.10,.40,.62,.0,.0,.0)),(48.55,(.10,.385,.62,.0,.0,.0)),(49.4,(.30,.39,.66,.03,.0,-.05)),(50.3,(.52,.43,.70,.06,.0,-.08)),(51.3,(.60,.45,.74,.08,.0,-.10))],'panzer',q,hand=1.3,s=121.,f=1.5)
    k=cam(z,K,t); F.hinten(hell=.7); F(hell=.82,klar=.72,ton=(1.,1.,.96),blatt=.0045); f=ab(F,k,.45,.45,'panzer'); return dict(fok=f*mix(mix(.38,1.12,ss(48.35,48.75,t)),1.,ss(48.75,49.0,t)),blende=16,maxc=24)
def reihe(z,t):
    """Tiger ziehen über das Feld, die Kamera fährt dicht über dem Boden mit"""
    F=Foto('reihe'); q=F.q(.5,.52,'t4'); s=t-51.24; K=weg(F,[(51.1,(.90,.47,.58,.10,-.05,.10)),(52.2,(.70,.465,.62,.0,-.05,.0)),(53.3,(.47,.45,.70,-.14,-.03,-.08))],'t4',q,hand=.6,s=131.)
    k=cam(z,K,t); d=ss(52.55,53.05,t); to=(mix(1.03,1.55,d),mix(1.,.72,d),mix(.93,.38,d)); F.hinten(hell=.85,ton=to); v={'t6':-.050,'t5':-.047,'t4':-.044,'t3':-.030,'t2':-.022,'t1':-.015}
    F(hell=mix(.84,.74,d),klar=mix(.86,.8,d),ton=to,fl=t/14.,eb={n:dict(je=schub(F,x,y,n,v[n]*s),sil=.75*d,silf=(.012,.006,.003)) for n,x,y in [('t6',.97,.54),('t5',.81,.51),('t4',.5,.51),('t3',.285,.505),('t2',.125,.497),('t1',.03,.495)]})
    return dict(fok=ab(F,k,.6,.5,'hg'),blende=5,maxc=10)
def zwei(z,t):
    """Zwei Tiger vor dem Feuer: der hintere rollt, das Rohr des vorderen schiebt sich davor"""
    F=Foto('zwei'); q=F.q(.24,.70,'hinten'); s=t-53.07; K=weg(F,[(52.9,(.235,.615,.70,-.08,.02,.0)),(54.2,(.265,.600,.82,.0,.0,.0)),(54.62,(.33,.610,.74,.03,.0,-.02)),(55.03,(.62,.70,.34,.05,.0,-.06)),(55.3,(.70,.74,.24,.05,.0,-.08))],'hinten',q,hand=.45,s=141.)
    f=1+.06*math.sin(t*17)+.05*math.sin(t*29+1)+.05*math.sin(t*7.3); k=cam(z,K,t); F.hinten(hell=.75*f); a=.34*(1-aus(lin(53.0,54.75,t),1.6)); F(hell=.92*f,klar=.95,fl=t/2.6,eb={'vorn':dict(je=schub(F,.24,.525,'vorn',a),hell=.80),'hinten':dict(je=schub(F,.24,.7,'hinten',.030-.022*s),hell=.86*f)}); return dict(fok=mix(ab(F,k,.24,.7,'hinten'),ab(F,k,.35,.53,'vorn'),ss(53.9,54.3,t)),blende=8,maxc=13)
RADD=[('panzer',x,y,.0185,.041) for x,y in [(.633,.582),(.678,.588),(.728,.585)]]
def dorf(z,t):
    """Zwischen den Scheunen: der Tiger rollt hinter der rechten hervor"""
    F=Foto('dorf'); q=F.q(.66,.45,'panzer'); K=weg(F,[(54.9,(.36,.50,.50,.12,.0,-.10)),(55.2,(.47,.49,.64,.07,-.01,-.08)),(55.8,(.625,.465,.70,.0,-.02,-.12)),(56.5,(.635,.455,.60,-.05,-.03,-.34))],'panzer',q,hand=.55,s=151.)
    a=.24*(1-ss(54.6,56.45,t)); k=cam(z,K,t); F.hinten(hell=.85); F(hell=.88,klar=.86,ton=(1.04,1.,.92),blatt=.003,rad=RADD,rph=a/.0185,krw=.2,eb={'panzer':dict(je=schub(F,.66,.5,'panzer',a)),'links':dict(hell=.72),'rechts':dict(hell=.80)}); return dict(fok=ab(F,k,.66,.45,'panzer'),blende=7,maxc=13,grenze=240)
def rauch(z,t):
    """Tiger bricht durch den Rauch"""
    F=Foto('rauch'); q=F.q(.45,.5,'panzer'); s=t-56.32; K=weg(F,[(56.2,(.22,.44,.78,-.10,-.04,.06)),(56.8,(.34,.48,.86,-.03,-.05,.0)),(57.5,(.50,.52,.92,.06,-.05,.0))],'panzer',q,hand=1.6,s=161.,f=3.2,stoss=[(56.32,.8)])
    k=cam(z,K,t); F.hinten(hell=.85); F(hell=.86,klar=.70,ton=(1.02,1.,.97),fl=t/1.3,eb={'panzer':dict(je=schub(F,.45,.6,'panzer',.05-.06*s,.004*math.sin(t*31),-.20+.42*s))}); return dict(fok=ab(F,k,.3,.4,'panzer'),blende=6,maxc=12)
TF=57.62
def feuert(z,t):
    """Tiger schießt"""
    F=Foto('feuer'); q=F.q(.4,.45,'panzer'); s=t-TF; K=weg(F,[(57.25,(.40,.47,.90,.06,-.06,.05)),(57.6,(.375,.46,.84,.04,-.07,.0)),(58.6,(.36,.45,.80,-.04,-.08,-.05))],'panzer',q,hand=.5,s=171.,stoss=[(TF,4.2)])
    P=F.ort(.175,.355,'panzer'); b=puls(t,TF,.06); k=cam(z,K,t,[pnl(P+[-.05,.05,.15],.9,(13*b,8.6*b,4.2*b))]); r=puls(t,TF,.16); F.hinten(hell=.85); F(hell=.84,klar=.84,ton=(1.02,1.,.95),fl=t/1.6,eb={'panzer':dict(je=schub(F,.5,.6,'panzer',.012*r,-.004*r,-.09*r)),'hg':dict(hell=.78)}); return dict(fok=ab(F,k,.35,.42,'panzer'),blende=6,maxc=12,grenze=260),P,s
def brand(z,t):
    """Infanterie vor dem brennenden Haus"""
    F=Foto('brand'); q=F.q(.5,.55,'s2'); K=weg(F,[(58.3,(.36,.50,.80,-.34,.02,.12)),(59.0,(.45,.495,.76,-.14,.01,.0)),(60.0,(.58,.47,.70,.16,-.01,-.16))],'s2',q,hand=.9,s=181.,f=1.8,stoss=[(58.45,.8)])
    k=cam(z,K,t); F.hinten(hell=.8); F(hell=.80,klar=.80,ton=(1.02,1.,.95),blatt=.003,fl=t/3.2); return dict(fok=ab(F,k,.5,.6,'s2'),blende=7,maxc=13)
def gegen(z,t):
    """Danach: Rauch über dem Feld, die Kamera steigt"""
    F=Foto('gegen'); q=F.q(.4,.65,'hg'); K=weg(F,[(59.7,(.42,.60,.62,-.06,-.02,.0)),(61.2,(.43,.50,.90,.02,.10,.14))],'hg',q,hand=.3,s=191.)
    k=cam(z,K,t); F.hinten(hell=.85); F(hell=.84,klar=.82,ton=(1.03,1.,.92),blatt=.0035,fl=t/5.); return dict(fok=ab(F,k,.45,.6,'hg'),blende=5,maxc=10)
def wracks(z,t):
    """Soldaten blicken auf die Wracks; die Zahlen stehen auf der Straße im Rauch"""
    F=Foto('wracks'); q=F.q(.5,.45,'hg'); K=weg(F,[(60.4,(.50,.30,.80,-.16,.10,.10)),(62.2,(.49,.385,.90,-.07,.03,.04)),(64.8,(.475,.375,.86,.02,.02,-.06)),(67.0,(.465,.35,.76,.12,.0,-.26))],'hg',q,hand=.35,s=201.)
    k=cam(z,K,t); F.hinten(hell=.7); a=ss(63.42,64.2,t); g=mix(1.,.86,a); F(hell=.84*g,klar=mix(.84,.62,a),ton=(1.,1.,.98),blatt=.0025,fl=t/6.,nur=('hg',)); qz=.30; e1=ss(61.60,61.95,t)*(1-ss(65.35,65.75,t)); e2=ss(65.72,66.05,t)*(1-ss(66.62,66.80,t)*0); ctx.disable(mgl.DEPTH_TEST)
    zahl('22',F,k,.47,.285,qz,.135,e1,hell=.98,dy=-.02*(1-e1)); zahl('gemeldet',F,k,.47,.372,qz,.036,e1*ss(61.9,62.3,t),hell=.90,sperr=10); zahl('13',F,k,.47,.285,qz,.135,e2,hell=.98); zahl('laut Historiker',F,k,.47,.372,qz,.036,e2,hell=.90,sperr=8)
    ctx.enable(mgl.DEPTH_TEST); F(hell=.84*g,klar=mix(.84,.62,a),blatt=.0025,ohne=('hg',)); return dict(fok=mix(ab(F,k,.55,.6,'vorn'),1/qz-k.p[2]*0,ss(61.3,61.7,t)),blende=5,maxc=9)
def is1(z,t):
    """Junge sowjetische Soldaten: vom Jungen am Panzer zum Fahrer und am Rohr entlang"""
    F=Foto('is1'); q=F.q(.70,.45,'fahrer'); K=weg(F,[(66.6,(.225,.47,.60,-.22,.02,.16)),(68.3,(.235,.44,.52,-.10,.0,.0)),(69.8,(.60,.45,.60,.02,.0,-.02)),(70.6,(.685,.42,.56,.10,-.01,-.06)),(71.5,(.80,.30,.54,.16,-.02,-.12)),(72.5,(.94,.16,.46,.20,-.02,-.22))],'fahrer',q,hand=.4,s=211.)
    k=cam(z,K,t); F.hinten(hell=.75); F(hell=.82,klar=.74,ton=(1.02,1.,.95),blatt=.003); return dict(fok=mix(mix(ab(F,k,.21,.42,'junge'),ab(F,k,.70,.42,'fahrer'),ss(69.0,69.7,t)),ab(F,k,.85,.16,'panzer'),ss(71.0,71.6,t)),blende=7,maxc=12,grenze=220)
def karte(z,t):
    """Carius nah: ruhiger Schub, bei 'selbst' geht das Licht zurück"""
    F=Foto('karte'); q=F.q(.55,.5,'mann'); K=weg(F,[(72.1,(.53,.47,1.0,-.07,.0,.08)),(74.6,(.555,.52,.78,.0,-.01,-.03)),(75.7,(.565,.54,.70,.03,-.01,-.07))],'mann',q,hand=.3,s=221.); d=mix(1.,.50,ss(74.62,75.3,t))
    k=cam(z,K,t,[rl((.8,-.35,-.5),(.10*(2-d),.11*(2-d),.13*(2-d)))]); F.hinten(hell=.6*d); F(hell=.84*d,klar=mix(.86,.55,ss(74.6,75.3,t)),eb={'hg':dict(hell=.70*d*d),'rueck':dict(hell=.72*d*d),'rechts':dict(hell=.70*d*d)}); return dict(fok=ab(F,k,.55,.52,'mann'),blende=9,maxc=15)
def krad(z,t):
    """Der Kradfahrer löst sich von der Kolonne; am Wort Hinterhalt bleibt fast die Zeit stehen"""
    F=Foto('krad'); q=F.q(.19,.4,'fahrer'); u=min(t,78.7)+(1-math.exp(-max(0,t-78.7)*2.2))/2.2; w=(u-75.52)/3.6; D=.95*(1-aus(w,1.25)); r=1-ss(78.7,79.3,t)
    K=weg(F,[(75.3,(.205,.40,.92,.10,-.03,.04)),(77.4,(.20,.36,.86,-.02,-.02,.0)),(79.06,(.195,.27,.66,-.05,-.01,-.03)),(80.8,(.19,.20,.44,-.06,.0,-.07))],'fahrer',q,hand=.9*r+.15,s=231.,f=2.); je=np.array([0,.010*math.sin(t*23)*r+.006*math.sin(t*37)*r,-D])
    def G(t): k=K(t); o=np.array([0,0,-D]); return Kam(k.p+o,k.z+o,k.fov,math.atan2(k.r[1],k.u[1])*0)
    h=ss(79.0,79.7,t); k=cam(z,G,t); F.hinten(hell=.8); F(hell=.80*mix(1,.72,h),klar=mix(.84,.22,h),ton=(1.02,1.,.95),blatt=.002,eb={'fahrer':dict(je=tuple(je),hell=.88*mix(1,.85,h)),'wagen':dict(hell=.74)}); return dict(fok=float(np.linalg.norm(F.ort(.19,.2,'fahrer')+je-k.p)),blende=mix(7,12,h),maxc=mix(12,18,h),grenze=240)
T6=[80.70,80.93,81.17,81.40,81.66,81.92]
def cfeld(z,t):
    """Sechs Treffer: jeder Schlag wirft die Kamera, das Licht fällt"""
    F=Foto('cfeld'); q=F.q(.57,.45,'carius'); n=sum(t>=x for x in T6); S=[(.555,.50,.86,-.05,.0,.05,.0),(.570,.47,.72,.02,.0,.02,.05),(.545,.50,.62,-.02,.0,.0,-.06),(.575,.45,.54,.03,.0,-.02,.07),(.550,.49,.48,-.02,.0,-.03,-.09),(.565,.44,.42,.02,.0,-.04,.12)]
    v=np.array(S[max(0,n-1)]); s=t-T6[max(0,n-1)]; f=ss(82.0,83.4,t); v=v+np.array([.004*s,.0+.10*f,-.03*min(s,.3),0,-.10*f,0,.16*f]); K=lambda x:F.blick(v[0],v[1],v[2],(v[3],v[4],v[5]),'carius',v[6],q)
    B=weg(F,[(80,tuple(v)),(84,tuple(v))],'carius',q,hand=.5,s=241.,f=1.6,stoss=[(x,2.6) for x in T6]); d=max(.0,1.-.105*n)*(1-.90*ss(82.0,83.3,t)); b=ruck(t,T6,1.,.035); k=cam(z,B,t,[rl((.5,-.2,-.8),(2.6*b,2.5*b,2.3*b))]); F.hinten(hell=.6*d); F(hell=.84*d,klar=.55*(1-.09*n),eb={'hg':dict(hell=.66*d)}); return dict(fok=ab(F,k,.57,.42,'carius')*mix(1,.6,f),blende=mix(8,16,f),maxc=mix(13,24,f),grenze=280)
def osten(z,t):
    """Aus dem Dunst rollt der Tiger frontal heran"""
    F=Foto('osten'); q=F.q(.28,.55,'panzer'); s=t-83.46; w=.35+.25*s; K=weg(F,[(83.2,(.36,.53,.70,.12,-.16,-.05)),(85.2,(.32,.545,.60,.04,-.20,-.25)),(86.8,(.295,.55,.52,-.02,-.22,-.45))],'panzer',q,hand=.5+.9*s/3.2,s=251.,f=3.4)
    k=cam(z,K,t); h=1-ss(83.46,85.6,t); F.hinten(hell=.7); F(hell=.80,klar=.55,ton=(.96,1.,1.05),blatt=.002,fern=(1.2,6.5,.88*h+.10,.17),eb={'panzer':dict(je=schub(F,.28,.6,'panzer',.0,.0015*math.sin(t*41),-.55+.34*s))}); return dict(fok=ab(F,k,.29,.55,'panzer'),blende=7,maxc=12,grenze=220)
def bild3(t):
    z=A; i=round(t*FPS); g={}
    if t<48.35: linse(z,**glas(z,t)); g=dict(belicht=mix(3.2,1.,aus(lin(46.25,46.75,t),2.4)),glanz=mix(.30,.07,ss(46.25,46.8,t)))
    elif t<51.24:
        linse(z,**is2(z,t)); r=.37+1.4*ein(lin(50.98,51.24,t),2.); w=wack(t,5.,1.4)*.010; fernglas(z,.5+w[0],.5+w[1],r,ab=.19,weich=.022,deck=.96)
    elif t<53.07:
        linse(z,**reihe(z,t))
        if t>=52.80: linse(B_,**zwei(B_,t)); mische(z,B_,ss(52.80,53.07,t))
    elif t<55.03: linse(z,**zwei(z,t))
    elif t<56.32:
        linse(z,**dorf(z,t))
        if t<55.20: linse(B_,**zwei(B_,t)); mische(z,B_,1-ss(55.03,55.20,t))
    elif t<57.35: linse(z,**rauch(z,t)); g=dict(belicht=1.+.8*puls(t,56.32,.06))
    elif t<58.45:
        o,P,s=feuert(z,t); linse(z,**o)
        if 0<=s<.20: ueber(z); feuer(P,.50,s*1.2+.03,hell=34*math.exp(-s*15),saat=3.); feuer(P+[-.30,.02,.05],.42,s*1.2+.02,hell=30*math.exp(-s*16),saat=9.); feuer(P+[.10,.0,.05],.26,s*1.3+.02,hell=22*math.exp(-s*18),saat=15.)
        g=dict(belicht=1.+1.5*puls(t,TF,.07),stoss=(.30,.60,max(0,s)*2.2,.024*(1-ss(0,.4,s)) if s>0 else 0.))
    elif t<59.86: linse(z,**brand(z,t))
    elif t<60.71:
        linse(z,**gegen(z,t))
        if t>=60.38: linse(B_,**wracks(B_,t)); rauchwisch(z,B_,ss(60.38,61.0,t),farbe=(.16,.155,.16),korn=2.,zug=(.7,.4),mitte=(.45,.55))
    elif t<66.80:
        if t<61.0: linse(z,**gegen(z,t)); linse(B_,**wracks(B_,t)); rauchwisch(z,B_,ss(60.38,61.0,t),farbe=(.16,.155,.16),korn=2.,zug=(.7,.4),mitte=(.45,.55))
        else: linse(z,**wracks(z,t))
    elif t<72.31: linse(z,**is1(z,t))
    elif t<75.52: linse(z,**karte(z,t)); g=dict(vig=mix(.45,.9,ss(74.6,75.4,t)))
    elif t<80.70: linse(z,**krad(z,t)); g=dict(vig=mix(.45,.95,ss(79.,79.8,t)),korn=mix(.07,.10,ss(79.,79.8,t)))
    elif t<83.46: linse(z,**cfeld(z,t)); g=dict(belicht=1.+1.1*ruck(t,T6,1.,.030),vig=mix(.6,1.1,ss(80.7,82.5,t)),stoss=(.5,.5,(t-max([x for x in T6 if x<=t] or [80.7]))*2.6,.012 if t<82.2 else 0.))
    else: linse(z,**osten(z,t)); g=dict(schwarz=1-ss(83.40,84.3,t),vig=.7)
    return ausgabe(z,i,(),**g)
