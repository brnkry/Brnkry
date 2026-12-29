"""Teil 4 (86,69 bis 126,82 s): zwei laufen -> der Offizier, drei Schüsse -> Himmel -> seine Männer -> 150 / 100 -> Tiger-Apotheke -> Otto Carius, 1922 und 2015"""
from hilf import *
from f3 import *
def angriff(z,t):
    """Kamera läuft neben den beiden her; Gras und Himmel ziehen vorbei"""
    F=Foto('angriff'); q=F.q(.55,.45,'zweiter'); s=t-86.69; X=1.05*s; g=lambda p,f:.010*abs(math.sin(t*f+p))
    K=weg(F,[(86.5,(.62,.50,.86,-.10,.0,.12)),(87.9,(.545,.47,.80,-.02,.0,.0)),(89.7,(.44,.45,.84,.10,.0,-.05))],'zweiter',q,hand=1.3,s=301.,f=3.)
    def G(t): k=K(t); o=np.array([1.05*(t-86.69),0,0]); return Kam(k.p+o,k.z+o,k.fov,.02*math.sin(t*9))
    k=cam(z,G,t); F.hinten(hell=.8); F(hell=.86,klar=.70,ton=(.98,1.,1.02),eb={'zweiter':dict(je=(X+.02*s,g(0,8.2),0)),'vorn':dict(je=(X-.03*s,g(1.4,8.0),0),hell=.80)}); return dict(fok=float(np.linalg.norm(F.ort(.6,.4,'zweiter')+[X,0,0]-k.p)),blende=6,maxc=11,grenze=280)
S3=[93.17,93.62,94.08]
def dritte(z,t):
    """Der Offizier als Schattenriss im Gegenlicht: Pistole, drei Schüsse, danach dehnt sich die Zeit"""
    F=Foto('kombat'); q=F.q(.36,.26,'mann'); P=F.ort(.223,.030,'mann'); K=weg(F,[(89.3,(.46,.44,1.0,.34,-.18,.24)),(91.2,(.42,.38,.94,.22,-.20,.08)),(92.36,(.33,.24,.74,.12,-.18,-.06)),(93.1,(.285,.185,.60,.08,-.17,-.12)),(94.6,(.275,.175,.56,.05,-.17,-.14)),(96.6,(.245,.110,.36,.02,-.16,-.26))],'mann',q,hand=.45,s=311.,stoss=[(x,1.5) for x in S3])
    b=ruck(t,S3,1.,.045); k=cam(z,K,t,[pnl(P+[0,.03,.05],.55,(7*b,4.9*b,2.5*b)),rl((.25,-.55,1.),(.35,.33,.30))]); d=mix(1.,.62,ss(94.4,96.3,t)); F.hinten(hell=.7*d,klar=.3); r=ruck(t,S3,1.,.07); je=(-.012*r,-.014*r,0)
    F(hell=.80*d,klar=.30,gam=.92,ton=(1.06,1.,.90),fl=t/(6. if t<94.6 else 9.),eb={'mann':dict(je=je,hell=.34,sil=.80,silf=(.005,.0055,.0065),licht=.55)}); return dict(fok=ab(F,k,.30,.15,'mann'),blende=7,maxc=13,grenze=260),P,k
def himmel(z,t):
    """Blick eines Liegenden: nur Wolken, langsam drehend"""
    F=Foto('seite'); q=F.q(.4,.12,'hg'); K=weg(F,[(96.4,(.42,.17,.30,.0,.0,.0,-.10)),(99.4,(.50,.15,.34,.0,.0,.0,.12))],'hg',q,hand=.8,s=321.)
    k=cam(z,K,t); F.hinten(hell=.9); F(hell=.90,klar=.62,ton=(.98,1.,1.03),fl=t/7.,ohne=('panzer',)); f=ab(F,k,.45,.15,'hg'); return dict(fok=f*mix(.25,1.,ss(97.2,98.4,t))*mix(1,.4,ss(98.6,99.3,t)),blende=14,maxc=26)
def besatz(z,t):
    """Seine Männer: am Rohr entlang hinunter zu den Gesichtern"""
    F=Foto('besatz'); q=F.q(.32,.5,'m3'); K=weg(F,[(99.0,(.17,.12,.62,-.16,.06,.10)),(99.6,(.20,.20,.62,-.12,.03,.04)),(100.5,(.30,.50,.66,-.03,-.01,-.02)),(101.9,(.45,.50,.68,.12,-.01,-.05))],'m3',q,hand=.5,s=331.)
    k=cam(z,K,t); F.hinten(hell=.7); F(hell=.84,klar=.70,ton=(1.03,1.,.93),blatt=.002); return dict(fok=ab(F,k,.32,.45,'m3'),blende=7,maxc=12,grenze=220)
def arzt(z,t):
    """Verwundeter beim Sanitäter"""
    F=Foto('arzt'); q=F.q(.35,.38,'arzt'); fl=1+.05*math.sin(t*11)+.04*math.sin(t*19+1); K=weg(F,[(101.3,(.62,.42,.74,.16,-.02,.10)),(103.4,(.46,.46,.66,-.04,-.01,-.06))],'arzt',q,hand=.4,s=341.)
    k=cam(z,K,t,[pnl(F.ort(.65,.12,'hg')+[0,0,.3],.4,(.5*fl,.30*fl,.12*fl))]); F.hinten(hell=.6); F(hell=.80*fl,klar=.86,eb={'patient':dict(hell=.70),'hg':dict(hell=.76*fl)}); return dict(fok=ab(F,k,.38,.40,'arzt'),blende=8,maxc=13)
RADH=[('panzer',x,y,.029,.031) for x,y in [(.485,.63),(.58,.645),(.67,.655),(.745,.665)]]
def hoehe(z,t):
    """Tiger auf der Höhe, tiefe Kamera, Wolkenzug; die Zahl steht hinter dem Panzer am Himmel"""
    F=Foto('hoehe'); q=F.q(.5,.5,'panzer'); s=t-103.2; K=weg(F,[(103.0,(.36,.56,.70,-.26,-.18,.10)),(105.0,(.46,.50,.82,-.06,-.16,.05)),(107.0,(.52,.47,.90,.12,-.14,.05))],'panzer',q,hand=.35,s=351.); a=-.050*(1-aus(lin(103.0,107.0,t),1.3)); k=cam(z,K,t); F.hinten(hell=.85); F(hell=.88,klar=.80,ton=(1.02,1.,.96),fl=t/6.,nur=('hg',)); d=ss(103.45,103.85,t)
    ctx.disable(mgl.DEPTH_TEST); zahl('150',F,k,.50,.185,.12,.190,d,hell=1.0,dy=-.12*(1-aus(lin(103.45,104.4,t)))); ctx.enable(mgl.DEPTH_TEST)
    F(hell=.86,klar=.84,ton=(1.02,1.,.96),rad=RADH,rph=(a+.05)/.029,krw=.15,eb={'panzer':dict(je=schub(F,.5,.6,'panzer',a))},ohne=('hg',)); return dict(fok=ab(F,k,.55,.5,'panzer'),blende=4,maxc=8)
def t217(z,t):
    """Tiger 217: die Zahl hundert, das Bild wird leiser"""
    F=Foto('t217'); q=F.q(.40,.35,'panzer'); K=weg(F,[(106.7,(.44,.38,.88,.16,-.05,.08)),(109.4,(.40,.42,.80,.0,-.04,.0)),(111.3,(.300,.56,.52,-.10,-.02,-.14))],'panzer',q,hand=.3,s=361.); k=cam(z,K,t); e=ss(109.8,110.9,t); F.hinten(hell=.85); F(hell=.86,klar=mix(.80,.50,e),ton=(1.02,1.,.95),nur=('hg',)); d=(1-ss(109.9,110.4,t))
    ctx.disable(mgl.DEPTH_TEST); zahl('150',F,k,.44,.055,.12,.190,d*(1-ss(108.45,108.75,t)),hell=1.0); zahl('100',F,k,.44,.055,.12,.190,d*ss(108.61,108.95,t),hell=1.0); ctx.enable(mgl.DEPTH_TEST)
    F(hell=.86,klar=mix(.80,.50,e),ton=(1.02,1.,.95),blatt=.002,ohne=('hg',)); return dict(fok=ab(F,k,.35,.5,'panzer'),blende=5,maxc=9)
def apotheke(z,t):
    """Apothekenregal: dicht an den Gläsern entlang, dann zurück bis zur ganzen Wand"""
    F=Foto('apotheke'); q=F.q(.45,.25,'glas'); K=weg(F,[(110.9,(.30,.60,.20,-.10,.0,-.10)),(112.6,(.40,.365,.24,-.04,.0,-.08)),(114.8,(.49,.215,.30,.03,.0,-.05)),(117.0,(.465,.27,.52,.05,.0,.0)),(118.9,(.465,.48,.92,.0,.02,.06)),(120.6,(.465,.56,.80,-.02,.0,.0)),(121.4,(.462,.80,.34,.0,-.02,-.14))],'glas',q,hand=.35,s=371.); p=.16*math.sin(t*.7); k=cam(z,K,t,[pnl(F.ort(.47,.16,'glas')+[p,.05,.25],.35,(.22,.17,.09))]); F.hinten(hell=.6); F(hell=.82,klar=.82,ton=(1.03,1.,.92)); d=ss(117.87,118.4,t)*(1-ss(120.5,120.9,t))
    if d>0: zahl('TIGER-APOTHEKE',F,k,.465,.665,F.q(.465,.66,'hg')*1.02,.062,d,hell=.95,sperr=8,px=200)
    return dict(fok=ab(F,k,.45 if t<116 else .465,.30,'glas'),blende=mix(12,5,ss(115.5,118,t)),maxc=mix(18,9,ss(115.5,118,t)))
def c91(z,t):
    """Otto Carius mit 91 Jahren: ruhiger letzter Blick"""
    F=Foto('c91'); q=F.q(.49,.42,'mann'); K=weg(F,[(121.0,(.64,.36,.74,.14,.0,.05)),(122.6,(.545,.42,.80,.05,.0,.0)),(127.0,(.505,.44,.70,-.04,.0,-.05))],'mann',q,hand=.3,s=381.); k=cam(z,K,t); F.hinten(hell=.8); F(hell=.84,klar=.86,ton=(1.02,1.,.97),nur=('hg','vorhang')); F(hell=.84,klar=.88,ton=(1.01,1.,.98),nur=('mann',)); return dict(fok=ab(F,k,.49,.42,'mann'),blende=8,maxc=14)
def bild4(t):
    z=A; i=round(t*FPS); g={}; T=[]
    if t<89.58:
        linse(z,**angriff(z,t))
        if t>=89.20: o,P,k=dritte(B_,t); linse(B_,**o); rauchwisch(z,B_,ss(89.20,89.95,t),farbe=(.40,.38,.34),korn=1.8,zug=(.9,.2),mitte=(.5,.5),art=3)
    elif t<96.55:
        if t<89.95: linse(z,**angriff(z,t)); o,P,k=dritte(B_,t); linse(B_,**o); rauchwisch(z,B_,ss(89.20,89.95,t),farbe=(.40,.38,.34),korn=1.8,zug=(.9,.2),mitte=(.5,.5),art=3)
        else:
            o,P,k=dritte(z,t); linse(z,**o)
            for n,x in enumerate(S3):
                s=t-x
                if 0<=s<.16: ueber(z); feuer(P,.105,s*1.6+.03,hell=26*math.exp(-s*20),saat=3.+n*4); feuer(P+[0,.05,0],.06,s*1.6+.02,hell=22*math.exp(-s*22),saat=8.+n*3)
            for x,yy,ri in [(94.74,.62,1),(95.42,.43,-1)]:
                s=(t-x)/.11
                if 0<=s<=1: streif(z,yy,s,ri)
        g=dict(belicht=1.05+.7*ruck(t,S3,1.,.05)+.25*(puls(t,94.74,.05)+puls(t,95.42,.05)),weiss=ein(lin(96.49,96.55,t),1.2),vig=.75,korn=.09)
    elif t<99.27: linse(z,**himmel(z,t)); g=dict(weiss=(1-aus(lin(96.55,97.5,t),2.2))*.96,vig=mix(.5,1.2,ss(98.3,99.2,t)),belicht=mix(1.05,.55,ss(98.5,99.25,t)))
    elif t<101.35: linse(z,**besatz(z,t))
    elif t<103.20: linse(z,**arzt(z,t))
    elif t<106.87: linse(z,**hoehe(z,t))
    elif t<111.21:
        linse(z,**t217(z,t))
        if t>=110.85: linse(B_,**apotheke(B_,t)); mische(z,B_,ss(110.85,111.45,t))
    elif t<121.26:
        linse(z,**apotheke(z,t))
        if t<111.45: linse(B_,**t217(B_,t)); mische(z,B_,1-ss(110.85,111.45,t))
        if t>=120.95: linse(B_,**c91(B_,t)); mische(z,B_,ss(120.95,121.6,t))
    else:
        linse(z,**c91(z,t))
        if t<121.6: linse(B_,**apotheke(B_,t)); mische(z,B_,1-ss(120.95,121.6,t))
        d=ss(122.9,123.5,t); e=ss(123.53,124.1,t); T=[(schrift('1922',150,10),.285,.585,.20,d,0.),(schrift('2015',150,10),.715,.585,.20,e,0.)]
    return ausgabe(z,i,T,**g)
_STR=Voll('streif','uniform float y0,s,ri; void main(){ vec2 q=uv; q.y-=y0+(q.x-.5)*.05; float x=ri>0.?uv.x:1.-uv.x; float k=s*1.7; float l=smoothstep(k-.75,k,x)*(1.-smoothstep(k,k+.03,x)); float b=exp(-pow(abs(q.y)*(180.+220.*x),1.3)); float h=exp(-pow(abs(q.y)*26.,1.2))*.10; o0=vec4(vec3(1.,.86,.62)*(b*5.+h)*l,(b+h)*l); }',False)
def streif(z,y,s,ri=1):
    """Leuchtspur eines vorbeigehenden Schusses"""
    ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ADD; z.f2.use(); _STR(y0=y,s=float(s),ri=float(ri)); ctx.blend_func=BL_ALPHA; ctx.disable(mgl.BLEND)
