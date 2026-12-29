"""Szenen 3 bis 5: Wald (18,6), Panzer 38(t) von hinten (21,6), Freiwillige (27,9 bis 32,7). Meter"""
from motor import *; from umwelt import *
S3=5.4; PH=math.atan
SONNE=((.62,-.50,.60,1),(2.6,2.05,1.35,1))
def wisch(t,a=21.05,e=21.95): # Birkenstamm zieht dicht an der Kamera vorbei
    return mix(.60,-.60,lin(a,e,t)) if a<=t<=e else None
def cam3(t):
    a=max(0,t-18.6); p=bahn([(18.5,(-1.95,-.55,-2.6)),(19.4,(-1.75,-.45,-2.9)),(20.6,(-.75,-.15,-4.0)),(21.9,(.55,.05,-5.6))],t); q=bahn([(18.5,(-2.02,-.40,-6.)),(19.4,(-1.5,-.22,-7.)),(20.6,(.35,-.05,-12)),(21.9,(1.3,.25,-15))],t); w=wack(t,3)*.022; g=.018*abs(math.sin(math.pi*t*1.9))
    return Kam(p+w+(0,g,0),q+w*3,fov=bahn([(18.5,44),(20.6,47),(21.9,50)],t),roll=.01*math.sin(t*.9),n=.03)
def stamm_vorn(t,k):
    x=wisch(t)
    if x is None: return
    p=k.p+k.w*.46+k.r*x; stamm(p[0],p[2],rad=.185,art=0,basis=.10,schraeg=.03,lk=0.)
def szene3(t,z):
    k=cam3(t); kamera(k,t,[SONNE,((-3,3,-4,6),(.5,.6,.8,0))],cam3(t-1/70)); start(z); K=Kulisse('wald'); M=Mat((0,0,0),S3); hinten(K,M,basis=.50,ton=(.98,1.,.92),dunkel=.30,om=(0,.7),unten=(.012,.018,.008))
    geh=lambda n:np.array([.012*math.sin(t*6.0+n),.030*abs(math.sin(t*6.0+n*1.3)),0])*(n>=3); K(M,basis=.46,ton=(1.,1.,.92),rand=(.03,.03,.10,.05),blatt=.0045,je=geh)
    gras(5200,(-6,6,-7.5,-1.0),hoch=.42,breit=.0055,boden=-1.95,wind=1.2,spitze=(.09,.13,.045),durch=(.30,.36,.10),basis=.35,frei=.0); stamm_vorn(t,k)
    nebel(z,dichte=.030,hoehe=-1.,abfall=.10,korn=.35,wolke=.5,farbe=(.040,.050,.045),weit=70.,wind=(.12,.02,.05),name='wald',n=24,glsl_u='uniform float sfr;',sfr=.55,glsl_s=WALD_S,phase=1.5)
    linse(z,fok=bahn([(18.5,3.4),(19.6,4.6),(20.8,9.),(21.9,12)],t),blende=10,maxc=26,grenze=110)
    teilchen(520,(9,6,12),vel=(.10,-.05,.06),gr=.008,farbe=(1.,.96,.82),hell=1.6,basis=.25,fok=6,blende=10,maxc=20,wirbel=.12,saat=5,nah=.4)
    return dict(belicht=1.15,weiss=(1-ss(18.45,19.15,t))**1.3,weissf=(3.2,3.0,2.7),strich=.16,glanz=.14,kontrast=.45,satt_=.86,schatten=(.96,1.02,1.02),lichter=(1.05,1.01,.92),vig=.6)
def cam4(t):
    p=bahn([(21.0,(-2.0,.35,-2.6)),(22.4,(-1.55,.10,-2.5)),(24.6,(-.55,-.35,-2.2)),(26.6,(.10,-.80,-2.3)),(28.1,(.30,-.98,-2.7))],t); q=bahn([(21.0,(-2.9,.45,-9)),(22.4,(-1.7,.35,-8)),(24.6,(.45,.10,-7)),(26.6,(.75,-.05,-6.5)),(28.1,(.72,.0,-6.3))],t); r=.012*ss(24,26.5,t); w=wack(t,4)*.02+np.array([math.sin(t*71)*r*.5,math.sin(t*83+1)*r*.6,0]); return Kam(p+w,q+w*2,fov=bahn([(21,50),(24.6,47),(28,56)],t),roll=.008*math.sin(t),n=.03)
def rauch4(t): return ss(26.3,27.85,t)**1.4
def szene4(t,z):
    k=cam4(t); kamera(k,t,[((.55,-.55,.55,1),(2.5,2.0,1.3,1)),((2.6,-.6,-3.4,2.2),(.9,.95,1.1,0))],cam4(t-1/70)); start(z); K=Kulisse('marsch'); M=Mat((0,0,0),4.4); hinten(K,M,basis=.42,dunkel=.30,om=(0,.7),unten=(.012,.016,.009))
    sch=lambda n:(np.array([math.sin(t*67)*.0035,math.sin(t*79+2)*.005,0]) if n>=3 else np.array([.010*math.sin(t*6.0+n),.026*abs(math.sin(t*6.0+n)),0]) if n==2 else np.zeros(3)); K(M,basis=.40,ton=(1.,1.,.94),rand=(.03,.03,.08,.05),blatt=.0045,je=sch)
    gras(4200,(-5,5,-5.0,-.7),hoch=.34,breit=.005,boden=-1.75,wind=1.2,spitze=(.08,.11,.04),durch=(.28,.33,.10),basis=.3); stamm_vorn(t,k)
    nebel(z,dichte=.032,hoehe=-1.,abfall=.10,korn=.4,wolke=.55,farbe=(.036,.044,.042),weit=60.,wind=(.12,.02,.05),name='wald4',n=26,glsl_u='uniform float sfr,qu;',sfr=.6,qu=ss(23.0,26.0,t),glsl_s=WALD_S,phase=1.4,
      glsl_d='''float dichte(vec3 p){ float d=nb.x*mix(1.,smoothstep(.25,.85,fbm3(p*nb.w+wind*t))*2.,nbk); vec3 q=p-vec3(.10,-.75,-3.7); q.x+=q.y*.25; float h=max(0.,q.y+.15); float R=.16+h*.42; float n=fbm3(vec3(p.xz*1.7,p.y*1.4-t*1.5)); d+=qu*1.5*smoothstep(R,R*.15,length(q.xz)+(n-.5)*R*1.7)*smoothstep(.30,.62,n)*smoothstep(-.2,.1,q.y)*exp(-h*.55); return d; }''')
    linse(z,fok=bahn([(21,6.),(23,5.),(25,3.4),(28,3.)],t),blende=9,maxc=24,grenze=90)
    teilchen(520,(9,6,12),vel=(.12,-.04,.08),gr=.008,farbe=(1.,.96,.82),hell=1.5,basis=.25,fok=5,blende=10,maxc=20,wirbel=.12,saat=6,nah=.4); rauchwand(z,rauch4(t),t-26,quelle=(.50,.42)); return dict(belicht=1.15,strich=.14,glanz=.13,kontrast=.48,satt_=.84,schatten=(.95,1.02,1.03),lichter=(1.05,1.01,.92),vig=.62)
def cam5(t):
    e=ss(31.7,32.72,t)**1.5; sx,sy,sz=SCHL; p=bahn([(27.7,(-.16,-.62,-.55)),(29.2,(-.06,-.40,-.50)),(30.8,(.12,.06,-.25)),(31.9,(.02,.05,-.45))],t); q=bahn([(27.7,(.05,-.16,-3)),(29.2,(.02,.10,-3)),(30.8,(.02,.56,-3)),(31.9,(-.03,.15,-3))],t); s=np.array(SCHL); p=p*(1-e)+(s+np.array([0,0,.035]))*e; q=mix(q,s+np.array([0,0,-1.]),ss(31.4,32.3,t)); w=wack(t,5)*.012*(1-e); return Kam(p+w,q+w*2,fov=bahn([(27.7,40),(30.8,44),(32.7,40)],t),roll=.010*math.sin(t*.8),n=.005)
K5=2.9
def _schl(): K=Kulisse('mann8'); return K.ort(.476,.556,.62)*K5
SCHL=(0,0,0)
def szene5(t,z):
    global SCHL; K=Kulisse('mann8'); SCHL=tuple(_schl()); k=cam5(t); kamera(k,t,[((-.28,-.42,.86,1),(2.4,2.1,1.7,1)),((.9,1.9,-6.,3),(1.6,1.3,.9,0))],cam5(t-1/70)); start(z); M=Mat((0,0,0),K5); hinten(K,M,basis=.55,dunkel=.35,om=(.0,.8),unten=(.012,.010,.009)); K(M,basis=.40,ton=(1.,.98,.92),rand=(.03,.03,.08,.04),blatt=.002)
    nebel(z,dichte=.022,hoehe=5.,abfall=0.,korn=.5,wolke=.5,farbe=(.04,.042,.045),weit=30.,wind=(.15,.05,.05),name='wald5',n=22,glsl_u='uniform float sfr;',sfr=.8,glsl_s=WALD_S,phase=1.7); linse(z,fok=bahn([(27.7,1.9),(29.4,2.2),(31,3.0),(32.7,.6)],t),blende=9,maxc=22,grenze=110)
    teilchen(420,(5,4,6),vel=(.10,.05,.05),gr=.005,farbe=(1.,.96,.85),hell=1.5,basis=.25,fok=2.5,blende=9,maxc=18,wirbel=.08,saat=7,nah=.25); rauchwand(z,1-ss(27.85,29.0,t)**.8 if t<29 else 0,t-26,hell=(.62,.52,.40),dunkel=(.05,.042,.035),quelle=(.42,.44)); d=k.proj((.9,1.9,-6.))
    return dict(belicht=1.10,strich=.14,glanz=.15,kontrast=.45,satt_=.84,schatten=(.95,1.,1.06),lichter=(1.05,1.,.93),vig=.6,schwarz=ss(32.45,32.72,t))
def s3(t):
    f=szene3 if t<21.5 else szene4 if t<27.85 else szene5; return film(A,int(t*FPS),**f(t,A))
