"""Teil 2 (21,6 bis 46,25 s): Vaters Rat -> Mündung -> durch den Lauf -> 38(t) -> Treffer -> Loch -> Wrack -> Wald -> im Tiger"""
from hilf import *
def hand(z,t):
    """Vom Offizier den Arm hinunter zum Handschlag und hinauf zum jungen Mann in Schwarz"""
    F=Foto('hand'); q=F.q(.60,.30,'paar'); K=weg(F,[(21.5,(.275,.50,.115,.0,.0,.0)),(21.66,(.285,.49,.14,.0,.0,.0)),(22.32,(.585,.35,.68,-.16,-.02,.0)),(23.4,(.578,.355,.66,-.11,-.02,-.03)),(25.0,(.512,.45,.97,.01,-.02,.05)),(25.9,(.506,.455,.94,.05,-.02,.02))],'paar',q,hand=.4,s=31.)
    k=cam(z,K,t); F.hinten(hell=.7); F(hell=.84,klar=.88,ton=(1.02,1.,.96),blatt=.0022,eb={'hg':dict(hell=.80,klar=.80)}); return dict(fok=ab(F,k,.60 if t<23.8 else .31,.27,'paar'),blende=7,maxc=12,grenze=240)
def winter(z,t):
    """Mündung des Tigers füllt das Bild, zurück bis die Besatzung zu sehen ist; dann hinein in den Lauf"""
    F=Foto('winter5'); q=F.q(.934,.2745,'rohr')
    K=weg(F,[(25.60,(.927,.287,.20,.05,.0,-.10)),(25.68,(.927,.287,.215,.05,.0,-.08)),(26.1,(.915,.30,.43,.04,.0,.0)),(27.3,(.785,.37,.76,-.05,-.03,.10)),(27.95,(.783,.37,.77,-.05,-.03,.11)),(28.55,(.915,.285,.36,.04,.0,-.05)),(28.98,(.9335,.2745,.090,.03,.0,-.12)),(29.12,(.9345,.2745,.022,.02,.0,-.14)),(29.5,(.935,.2745,.016,.02,.0,-.14))],'rohr',q,hand=.35,s=41.,stoss=[(25.68,1.)])
    k=cam(z,K,t); to=(.95,1.,1.08); F.hinten(hell=.62,ton=to); F(hell=.70,klar=.62,ton=to,gam=1.12,eb={'hg':dict(hell=.62),'rohr':dict(hell=.76)}); return dict(fok=float(np.linalg.norm(F.ort(.91,.29,'rohr')-k.p)),blende=8,maxc=14,grenze=260)
def schnee(t,n=620,fok=1.6): teilchen(n,(4.2,3.6,5.),vel=(-.42,-.50,.18),gr=.0075,streu=.7,farbe=(.95,.98,1.),hell=.85,basis=.8,art=1,wirbel=.12,fok=fok,blende=8,maxc=14,saat=5,nah=.25)
def mann8(z,t):
    """Kran vom Mann auf dem Turm hinunter zu den jungen Panzermännern"""
    F=Foto('mann8'); q=F.q(.44,.78,'l2'); K=weg(F,[(28.9,(.535,.20,.62,.02,.14,.40)),(29.6,(.535,.24,.60,.02,.12,.18)),(30.6,(.515,.42,.56,-.02,.03,.03)),(31.7,(.455,.74,.44,-.05,-.03,-.05)),(32.9,(.450,.765,.38,.03,-.03,-.12))],'panzer' if t<31 else 'l2',mix(F.q(.54,.2,'mann'),q,ss(30.2,31.5,t)),hand=.4,s=51.)
    k=cam(z,K,t); F.hinten(hell=.8); F(hell=.86,klar=.90,ton=(1.02,1.,.95),eb={'hg':dict(hell=.80,klar=.80)}); fm=float(np.linalg.norm(F.ort(.54,.18,'mann')-k.p)); fl=float(np.linalg.norm(F.ort(.44,.76,'l2')-k.p)); return dict(fok=mix(fm,fl,ss(30.9,31.6,t)),blende=9,maxc=15)

RAD38=[('panzer',x,y,rx,ry) for x,y,rx,ry in [(.500,.670,.058,.078),(.605,.670,.055,.074),(.710,.660,.052,.070),(.800,.650,.046,.064)]]
def haus(z,t):
    """38(t) rollt am Blockhaus an; bei 34,69 schlägt es ein"""
    F=Foto('haus38'); q=F.q(.55,.50,'panzer'); T=34.69; s=t-T; v=ss(32.6,33.4,t)*1.; w=.30*max(0,t-32.72)*(1-ss(T,T+.25,t)) if t<T else .30*(T-32.72); w=.16*(t-32.4)
    K=weg(F,[(32.6,(.62,.47,.78,.20,-.16,.10)),(33.6,(.54,.48,.73,.08,-.15,.02)),(34.65,(.475,.475,.66,-.06,-.14,-.08)),(35.4,(.465,.48,.67,-.10,-.13,-.04))],'panzer',q,hand=.6,s=61.,stoss=[(T,3.2)])
    P=F.ort(.375,.52,'panzer'); b=puls(t,T,.07); k=cam(z,K,t,[pnl(P+[0,.05,.10],.45,(11*b,7.5*b,3.8*b))]); d=mix(1.,.72,ss(T,T+.3,t)); F.hinten(hell=.7*d); je=(-.55*w,-.10*w*0,.55*w) if s<0 else (-.55*.16*(T-32.4)+.02*math.sin(s*60)*math.exp(-s*9),0,.55*.16*(T-32.4))
    F(vor=.25,hell=.84*d,klar=.88,ton=(1.,1.,.97),blatt=.0024,rad=RAD38,rph=-w*7.,krw=.25,eb={'panzer':dict(je=je,hell=1.02*d,gam=.93)}); return dict(fok=float(np.linalg.norm(F.ort(.45,.5,'panzer')+np.array(je)-k.p)),blende=7,maxc=12,grenze=220),P+np.array(je)*0,s
def loch(z,t):
    """Zwei Männer am Durchschuss; die Kamera fährt auf das Loch zu und hinein"""
    F=Foto('loch'); q=F.q(.785,.73,'hg'); K=weg(F,[(34.9,(.50,.42,.92,-.12,.03,.10)),(35.5,(.60,.52,.74,-.06,.02,.0)),(36.05,(.755,.690,.46,.02,.0,-.10)),(36.42,(.788,.726,.17,.03,.0,-.18)),(36.62,(.791,.728,.075,.03,.0,-.22)),(36.8,(.791,.728,.06,.03,.0,-.23))],'hg',q,hand=.35,s=71.)
    k=cam(z,K,t); F.hinten(hell=.6); F(hell=.80,klar=.72,ton=(1.,1.,.97)); fm=float(np.linalg.norm(F.ort(.35,.22,'m1')-k.p)); fl=float(np.linalg.norm(F.ort(.785,.70,'hg')-k.p)); return dict(fok=mix(fm,fl,ss(35.4,35.9,t)),blende=10,maxc=16,grenze=240)
def wrack(z,t):
    """Ausgebrannter 38(t), ruhige Seitenfahrt"""
    F=Foto('wrack'); q=F.q(.45,.55,'wrack'); K=weg(F,[(35.8,(.165,.385,.66,-.34,-.03,-.20)),(36.62,(.185,.40,.70,-.31,-.04,-.16)),(37.8,(.315,.47,.80,-.17,-.05,.0)),(40.4,(.455,.53,.66,.10,-.05,-.16))],'wrack',q,hand=.3,s=81.)
    k=cam(z,K,t); F.hinten(hell=.8); F(hell=.92,klar=.50,gam=.90,ton=(1.02,1.,.95),blatt=.001,eb={'hg':dict(hell=.80,gam=1.)}); return dict(fok=float(np.linalg.norm(F.ort(.45,.5,'wrack')-k.p)),blende=6,maxc=10)
def wald(z,t):
    """Hinter dem Soldaten her auf den Panzer zu; am Ende verdeckt der Birkenstamm das Bild"""
    F=Foto('wald'); q=F.q(.30,.52,'hg'); K=weg(F,[(40.1,(.235,.475,.80,-.11,-.02,.14)),(41.6,(.29,.49,.73,-.05,-.03,-.10)),(42.7,(.40,.48,.66,.0,-.03,-.62)),(43.15,(.462,.455,.50,.02,-.03,-1.12)),(43.6,(.492,.430,.22,.02,-.03,-1.50))],'hg',q,hand=.55,s=91.)
    k=cam(z,K,t); F.hinten(hell=.85); F(hell=.88,klar=.84,ton=(1.03,1.,.93),blatt=.0035,eb={'soldat':dict(je=(0,.004*abs(math.sin(t*5.2)),0))}); return dict(fok=float(np.linalg.norm(F.ort(.18,.55,'soldat')-k.p)) if t<41.6 else mix(float(np.linalg.norm(F.ort(.18,.55,'soldat')-k.p)),float(np.linalg.norm(F.ort(.55,.55,'panzer')-k.p)),ss(41.6,42.2,t)),blende=7,maxc=12,grenze=240)
def innen(z,t):
    """Im Tiger: grünes Restlicht, langsamer Schub"""
    F=Foto('innen'); q=F.q(.60,.40,'mann'); fl=1.+.05*math.sin(t*23.)+.05*math.sin(t*37.+1.)+.04*math.sin(t*5.1); K=weg(F,[(43.2,(.545,.50,.98,-.20,.05,.10)),(44.6,(.605,.43,.80,-.06,.02,.0)),(46.4,(.640,.385,.62,.08,.0,-.10))],'mann',q,hand=.6,s=101.,f=1.4)
    P=F.ort(.45,.17,'hg'); k=cam(z,K,t,[pnl(P+[0,0,.4],.35,(.10*fl,.34*fl,.30*fl))]); F.hinten(hell=.5); F(hell=.80*fl,klar=.80,eb={'mann':dict(hell=.86,klar=.64)}); return dict(fok=float(np.linalg.norm(F.ort(.62,.36,'mann')-k.p)),blende=8,maxc=14)
def bild2(t):
    z=A; i=round(t*FPS); g={}
    if t<25.68: linse(z,**hand(z,t))
    elif t<29.10: linse(z,**winter(z,t)); schnee(t); g=dict(belicht=1.+.35*puls(t,25.68,.08),schwarz=ss(28.98,29.09,t))
    elif t<32.72:
        linse(z,**mann8(z,t))
        if t<30.15: u=(t-29.08)/1.02; R=.020*math.exp(u*4.55); rohr(z,R,mi=(.5,.5),weg=-t*3.2,licht=(1.,.98,.92),hell=mix(.0,2.0,ss(29.08,29.22,t)),zug=1.,deck=1-ss(1.35,1.6,R)); g=dict(schwarz=1-ss(29.08,29.20,t))
    elif t<35.30:
        o,P,s=haus(z,t); linse(z,**o)
        if 0<=s<.18: ueber(z); feuer(P,.26,s*1.4+.03,hell=34*math.exp(-s*15),saat=5.); feuer(P+[.03,.05,0],.17,s*1.4+.02,hell=28*math.exp(-s*17),saat=11.)
        g=dict(belicht=1.+1.0*puls(t,34.69,.06),stoss=(.42,.52,max(0,s)*2.4,.022*(1-ss(0,.35,s)) if s>0 else 0.))
        if t>=34.76: linse(B_,**loch(B_,max(t,34.95))); rauchwisch(z,B_,ss(34.74,35.30,t),farbe=(.20,.18,.16),korn=2.,zug=(.5,.9),mitte=(.42,.48))
    elif t<36.62:
        linse(z,**loch(z,t))
        if t>=35.45:
            F=Foto('loch'); k=Z['_k']; x,y=schirm(k,F.ort(.791,.728,'hg')); a=schirm(k,F.ort(.827,.728,'hg'))[0]; r=abs(a-x)*W/H; e=ss(36.38,36.62,t); linse(B_,**wrack(B_,t)); iris(z,B_,mix(x,.5,e),mix(y,.5,e),r*(1+1.6*e),weich=.010+.03*e,dunkel=.80*(1-e),quet=mix(1.38,.6,e),zack=.30*(1-e),sk=min(1.,mix(r/.24+.10,1.,ss(36.42,36.60,t))),hell=ss(35.45,35.72,t))
    elif t<40.27: linse(z,**wrack(z,t))
    elif t<43.55:
        linse(z,**wald(z,t))
        if t>43.12: linse(B_,**innen(B_,t)); mische(z,B_,ss(43.12,43.50,t)) # dunkler Turm -> Lampenlicht im Inneren
    else: linse(z,**innen(z,t)); e=ss(45.85,46.25,t)**2; g=dict(belicht=1.+3.2*e,weiss=.55*e,weissf=(1.,.97,.90))
    return ausgabe(z,i,(),**g)

def probe_loch(t): linse(A,**loch(A,t)); return ausgabe(A,round(t*FPS))
