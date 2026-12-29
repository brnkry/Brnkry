"""Szenen 9 bis 11: Fernglas (46,3), acht Tiger (50,8 bis 56,3), Dorf (56,3 bis 60,7)"""
from motor import *; from umwelt import *; from tiger import *; from wald3d import *; from requisite import *; from mensch import *
K9=6.2
def cam9(t):
    p=bahn([(46.2,(-.9,-.25,-.9)),(48.6,(-.35,-.18,-1.1)),(51.2,(.35,-.12,-1.3))],t); q=bahn([(46.2,(-1.55,.30,-6)),(48.4,(-.60,.34,-6)),(50.8,(.72,.18,-6))],t); w=wack(t*1.3,9)*.045; return Kam(p+w*.3,q+w,fov=36,roll=.012*math.sin(t*1.1),n=.02)
def szene9(t,z):
    k=cam9(t); kamera(k,t,[((.45,-.62,-.62,1),(1.9,1.65,1.1,1)),((-2.,1.5,-3.,3),(.6,.62,.5,0))],cam9(t-1/70)); start(z); K=Kulisse('is2'); M=Mat((0,0,0),K9); hinten(K,M,basis=.6,dunkel=.4,om=(.3,.6),oben=(.05,.08,.05),unten=(.05,.06,.035)); K(M,basis=.52,ton=(1.,1.,.93),rand=(.03,.03,.05,.05),blatt=.004)
    nebel(z,dichte=.022,korn=.3,wolke=.5,farbe=(.06,.07,.06),weit=60.,name='std',n=20,phase=.5); fo=bahn([(46.2,1.6),(47.2,2.2),(48.0,7.8),(51,7.8)],t); linse(z,fok=fo,blende=15,maxc=26,grenze=60); R=.44*ss(46.18,47.35,t)**2.6+.012
    rohr(z,R,mi=(.5+.006*math.sin(t*1.7),.53+.005*math.sin(t*2.3)),weg=-t*26*(1-ss(46.9,47.5,t)),licht=(1.,.97,.80),hell=1.5*(1-ss(46.8,47.6,t))+.05,zug=1-ss(46.9,47.4,t),strich=ss(47.3,47.8,t)*.9,drall=.22)
    d=ss(47.7,48.1,t)*(1-ss(50.2,50.5,t)); return dict(belicht=1.15+1.6*(1-ss(46.3,47.4,t)),strich=.06,glanz=.10,kontrast=.45,satt_=.85,schatten=(.95,1.02,1.02),lichter=(1.04,1.01,.93),vig=.15,schriften=[(schrift('Lettland, Juli 1944',130),.5,.62,.60,d,3*(1-ss(47.7,48.2,t)))])
# ---- acht Tiger ----
SR=(.80,-.40,-.42); SRc=(3.4,2.5,1.45,1)
ORT=[(-3.7,0.),(3.7,.8),(-3.8,10.2),(3.6,11.),(-3.6,20.6),(3.8,21.2),(-3.7,31.),(3.7,31.6)]
_w=None
def welt():
    global _w
    if _w is None: _w=Wald(streuen(150,(-34,34,-118,52),frei=lambda x,z:abs(x)<(12.5 if z>-26 else 15.5),saat=6,h=(9,15),fichte=.45),blaetter=120,saat=3)
    return _w
def weg1(t): return bahn([(52.9,0),(53.6,.5),(54.6,4.6),(55.6,12.),(56.6,21.)],t)
def weg2(t): return bahn([(53.5,0),(54.2,.5),(55.2,4.2),(56.6,13.)],t)
def lage(i,t):
    x,z=ORT[i]; 
    if i>1: return x,z,0.,0.
    s=weg1(t) if i==0 else weg2(t); g=ss(1.,15.,s); xx=x*(1-g*(1. if i==0 else .75)); a=-(x)*(1 if i==0 else .75)*((ss(1.,15.,s+.2)-ss(1.,15.,s-.2))/.4); return xx,z-s,math.atan2(-a,1.) if False else -a,s
def cam10(t):
    x,z,ry,s=lage(0,t); kup=np.array([ORT[0][0]-.50,3.05,ORT[0][1]+.32]); v=ss(53.9,55.6,t)
    p=bahn([(50.5,kup),(51.15,kup+(0,.12,0)),(52.0,(-1.6,30.,6.)),(52.9,(0.,49.,14.5)),(53.8,(.2,46.,13.))],t); q=bahn([(50.5,kup+(.35,-.35,-9)),(51.1,kup+(.3,-1.0,-8.5)),(51.75,(-1.4,0.,5.0)),(52.9,(0.,0.,13.9)),(53.8,(.0,0.,11.))],t)
    if v>0: h=np.array([x+2.0,2.35,z+9.2]); hq=np.array([x+.1,2.1,z-8.]); o=mix(np.array(p),h,v); o[1]+=math.sin(v*math.pi)*1.5; p=o; q=mix(np.array(q),hq,ss(53.8,55.0,t))
    w=wack(t,10)*.03; r=bahn([(50.5,0),(51.5,.05),(52.6,.10),(53.8,.02),(55,0),(56.5,-.01)],t); return Kam(np.array(p)+w,np.array(q)+w,fov=bahn([(50.5,58),(52.4,48),(53.8,46),(55.4,50),(56.4,46)],t),roll=r,n=.05,f=900)
DOERF=[(-9.,-44,.1,1),(9.4,-41,-.08,0),(-9.6,-60,.0,0),(9.2,-58,.12,1),(-9.2,-77,.05,0),(9.8,-75,-.05,1),(-9.4,-95,0,0),(9.4,-93,.1,0)]
def szene10(t,z):
    k=cam10(t); fern=ss(52.8,51.4,t); kamera(k,t,[((*SR,1),SRc)],cam10(t-1/70)); hoch=k.p[1]>8
    def werfer(sch):
        for i in range(8):
            x,zz,ry,s=lage(i,t); tiger(Mat((x,.0,zz),ry=ry),weg=s,turmw=(.03*math.sin(t*.9+i*2)+(.10*((i*5)%3-1) if i>1 else 0)),nummer=('217','213')[i] if i<2 else None,sch=sch,mann=(2 if i==0 and not (t<51.4) else 1) if not (i==0 and t<51.5) else 0,lack=(.155,.125,.072),basis=.42)
        if not hoch or not sch:
            for (x,zz,a,q) in DOERF: haus(Mat((x,-.05,zz),ry=a+q*math.pi/2),sch=sch,basis=.42)
    mi=(0,0,14) if hoch else (0,0,k.p[2]-14.); schattenkarte(SR,mi,34. if hoch else 22.,werfer,weich=1.8); start(z,(.60,.56,.46)); GH=(SCHATT,{})
    HIM(oben=(.24,.31,.42),unten=(.82,.70,.50),sonne=(3.,2.,1.),sr=SR)
    boden(0,art=0,amp=.16,sk=.35,f1=(.060,.066,.026),f2=(.115,.098,.046),f3=(.125,.098,.066),basis=.42,weg=(0,1.49,.07,0),spiegel=3.7 if hoch or t<53.9 else 0.,sch=GH,feld=(.0,150.,1.1,1.5),pol=1.); werfer(False); welt()(basis=.38,sch=GH,nah=1.)
    if not hoch: x0=k.p[0]; gras(5200,(x0-7,x0+7,k.p[2]-15,k.p[2]-.5),hoch=.32,breit=.006,boden=-.02,basis=.32,frei=0.,spitze=(.10,.11,.045),durch=(.34,.30,.10))
    S=[(lage(i,t)[0],lage(i,t)[1]+3.6,(weg1 if i==0 else weg2)(t)) for i in (0,1)]
    nebel(z,dichte=.0050 if hoch else .0085,hoehe=.5,abfall=.10,korn=.10,wolke=.7,farbe=(.17,.15,.12),weit=160.,name='acht',n=26,phase=.8,oben=9.,wind=(.35,.0,.1),glsl_u=SCHATT+'uniform vec3 s1,s2;',s1=S[0],s2=S[1],
      glsl_d='''float puff(vec3 p,vec3 s){ if(s.z<.05) return 0.; vec3 q=p-vec3(s.x,.0,s.y); float l=clamp(q.z,0.,s.z*1.1+.5); float R=1.5+l*.22; float n=fbm3(vec3(p.x*.55,p.y*.6-t*.45,p.z*.55-t*.2)); float a=smoothstep(R,R*.2,length(vec2(q.x*.8,max(0.,p.y-.2)*1.15))+(n-.5)*2.6)*smoothstep(-1.2,.6,q.z)*smoothstep(s.z*1.1+3.,s.z*.6,q.z); return a*smoothstep(.30,.62,n)*.42*min(1.,s.z*1.2); }
float dichte(vec3 p){ float h=exp(-max(0.,p.y-nb.y)*nb.z); return nb.x*h*mix(1.,smoothstep(.25,.85,fbm3(p*nb.w+wind*t))*2.,nbk)+puff(p,s1)+puff(p,s2);}''',
      glsl_s='''vec3 streuung(vec3 p,vec3 rd){ float c=max(0.,dot(rd,-normalize(lp[0].xyz))); return nbf+lc[0].rgb*schatt1(p)*(.075+phase*(.10*pow(c,3.)+.35*pow(c,14.))); }''')
    fo=bahn([(50.5,3.),(51.3,12),(52,34),(53.9,46),(55.0,9.5),(56.5,9.)],t); linse(z,fok=fo,blende=5 if hoch else 8,maxc=15,grenze=110)
    if not hoch: teilchen(500,(9,5,12),vel=(.4,.12,.2),gr=.010,farbe=(1.,.85,.6),hell=1.5,basis=.3,fok=fo,blende=7,maxc=12,wirbel=.2,saat=31,nah=.6)
    return dict(belicht=1.02,strich=.16,glanz=.13,kontrast=.5,satt_=.86,schatten=(.94,1.,1.07),lichter=(1.06,1.,.90),vig=.55)
HIM=Voll('himmel10','uniform vec3 oben,unten,sonne; uniform vec3 sr; void main(){ vec3 rd=strahl(); float h=rd.y; vec3 c=mix(unten,oben,smoothstep(-.02,.45,h)); float w=fbm(vec2(rd.x/max(.06,h)*.6,rd.z/max(.06,h)*1.5)+t*.02); c=mix(c,unten*1.15,smoothstep(.50,.78,w)*smoothstep(.02,.22,h)*.7); float s=max(0.,dot(rd,-normalize(sr))); c+=sonne*(pow(s,900.)*22.+pow(s,40.)*.6+pow(s,6.)*.28); o0=vec4(c,1); o1=vec4(850.,0,0,1); gl_FragDepth=.99999; }')
_KR=Voll('kreis','uniform sampler2D tb; uniform float R; uniform vec2 mi; void main(){ vec2 q=(uv-mi)*vec2(1.,res.y/res.x); float r=length(q); float a=smoothstep(R+.075,R+.06,r); if(a<.003)discard; vec3 c=texture(tb,uv).rgb*smoothstep(R,R-.012,r); o0=vec4(c,a);}',False)
def s9(t):
    if t<50.55: return film(A,int(t*FPS),**szene9(t,A))
    if t<51.15:
        f=szene10(t,A); g=szene9(t,B_); e=ss(50.55,51.12,t)**1.5; ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA; A.f2.use(); _KR([('tb',B_.c2)],R=.44+.10*e,mi=(.5,.53-1.05*e)); ctx.disable(mgl.BLEND); return film(A,int(t*FPS),**f)
    return film(A,int(t*FPS),**szene10(t,A))
