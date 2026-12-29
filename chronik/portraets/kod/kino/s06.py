"""Szenen 6 bis 8: Granate (32,7), im Panzer (35,5), Wrack und Asche (38,6), Schneesturm und Tiger (41 bis 46,3)"""
from motor import *; from umwelt import *; from requisite import *
AUF=35.45 # Einschlag
_gv2,_gi2=drehkoerper([(0,.001),(0,.019),(.004,.0215),(.016,.0225),(.020,.0238),(.030,.0238),(.034,.0225)]+[(z,.0225) for z in np.linspace(.04,.085,6)]+[(.085+.075*s,.0225*(1-s**1.9)**.75) for s in np.linspace(.05,.999,30)],96)
GRANATE=Netz('granate',_gv2,_gi2,UMG+'''uniform float glut; void main(){ vec3 V=normalize(ro-wp),n=normalize(N); float a=atan(op.y,op.x); float s=vn(vec3(a*30.,op.z*90.,1.)); vec3 T=normalize(mat3(M)*vec3(-sin(a),cos(a),0.)); n=normalize(n+T*(s-.5)*.25); float band=smoothstep(.018,.021,op.z)*smoothstep(.032,.029,op.z); vec3 F0=mix(vec3(.30,.30,.32),vec3(.85,.48,.28),band); vec3 R=reflect(-V,n); float f=pow(1.-max(0.,dot(n,V)),5.); vec3 c=umg(R,.25)*(F0+(1.-F0)*f)*(.6+.5*s)+F0*licht(wp,n,.1)*.35; float h=smoothstep(.02,-.002,op.z); c+=vec3(26.,9.,1.8)*h*glut; c+=vec3(3.,.7,.1)*smoothstep(.07,.0,op.z)*glut*.25; o0=vec4(c,1); o1=vec4(-dd,0,0,1); }''')
K6=4.8
def ziel6(): return Kulisse('haus38').ort(.497,.485,.70)*K6
def flug6(t): # Weg der Granate: 0 an der Kamera, 1 am Panzer
    return lin(34.05,AUF,t)**1.5
def cam6(t):
    Zp=ziel6(); a=bahn([(32.6,(-.30,-.55,-1.1)),(34.3,(.10,-.42,-1.7))],t); e=ss(34.35,AUF+.05,t)**1.4; p=a*(1-e)+(Zp+np.array([.16,.10,1.15]))*e; q=bahn([(32.6,(.05,.35,-6)),(34.3,(.12,.22,-6))],t)*(1-e)+(Zp+np.array([0,0,0]))*e; r=.010*e; w=wack(t,6)*.02+np.array([math.sin(t*88),math.sin(t*97+1),0])*r; return Kam(p+w,q+w,fov=bahn([(32.6,46),(34.3,44),(35.4,36)],t),roll=.01*math.sin(t)+.05*e,n=.02)
def szene6(t,z):
    Zp=ziel6(); f=flug6(t); st=np.array([.42,-.30,.6]); g=st*(1-f)+Zp*f+np.array([0,.10*math.sin(math.pi*f),0]); k=cam6(t); an=t>=34.05
    L=[((-.70,-.32,-.45,1),(1.25,1.0,.80,1)),((3.5,3.2,-14.,7),(1.3,1.0,.72,0))]+([((*(g+np.array([0,.03,.12])),1.1),(4.2,1.7,.5,0))] if an else [])
    kamera(k,t,L,cam6(t-1/70)); start(z); K=Kulisse('haus38'); M=Mat((0,0,0),K6); hinten(K,M,basis=.34,ton=(.86,.93,1.1),dunkel=.4,om=(0,.8),unten=(.010,.012,.011)); K(M,basis=.27,ton=(.86,.94,1.12),rand=(.04,.04,.06,.04),blatt=.002)
    gras(4200,(-5,5,-4.6,-1.6),hoch=.30,breit=.005,boden=-2.05,spitze=(.07,.085,.045),durch=(.30,.26,.12),basis=.25)
    if an:
        d=(Zp-st)/np.linalg.norm(Zp-st); ry=math.atan2(-d[0],-d[2]); GRANATE(Mat(g,1.25,ry=ry+math.pi,rx=math.asin(d[1]))@Mat(rz=t*9),glut=1.,eo=(.35,.42,.55),eh=(.75,.70,.62),eu=(.03,.03,.03),eg=(1.8,1.2,.7),egd=(.6,.3,-.7),egs=6.)
        feuer(g-d*.05,.085,.5+.3*math.sin(t*40),hell=5.,saat=float(int(t*30)%7),n=2)
    nebel(z,dichte=.040,hoehe=-1.4,abfall=.55,korn=.30,wolke=.7,farbe=(.040,.050,.062),weit=80.,wind=(.10,.01,.03),name='std',n=20)
    fo=bahn([(32.6,5.5),(34.2,5.2),(34.6,1.4),(35.4,1.1)],t); linse(z,fok=fo,blende=bahn([(32.6,8),(34.3,11),(35.4,16)],t),maxc=28,grenze=130)
    teilchen(360,(8,5,9),vel=(.15,-.04,.08),gr=.006,farbe=(1.,.95,.85),hell=1.3,basis=.2,fok=fo,blende=9,maxc=18,wirbel=.1,saat=9,nah=.4); d=ss(33.15,33.5,t)*(1-ss(34.3,34.6,t))
    return dict(belicht=1.22,strich=.22,glanz=.14,kontrast=.48,satt_=.82,schatten=(.93,1.,1.08),lichter=(1.06,1.,.92),vig=.6,schwarz=1-ss(32.70,33.05,t),weiss=ss(AUF-.03,AUF+.02,t),weissf=(6,4.6,3.),schriften=[(schrift('Juli 1941',150),.5,.615,.42,d,3*(1-ss(33.15,33.6,t)))])
# ---- im Inneren ----
LOCHU='''uniform float offen,heiss; uniform vec3 aussen; const vec3 LS=normalize(vec3(.16,.34,-1.));
float lr(float a){ return offen*(.050*(1.+.34*(vn(vec3(a*1.7+2.,3.,1.))-.5)+.22*(vn(vec3(a*5.1,7.,2.))-.5)+.10*(vn(vec3(a*15.,1.,2.))-.5))); }
float durch(vec3 p){ float k=-p.z/LS.z; vec2 q=(p+LS*k).xy; float a=atan(q.y,q.x+1e-5); float w=.002+.010*k; return smoothstep(w,-w,length(q)-lr(a)); }
'''
PLATTE=Voll('platte',LOCHU+'''float karte(vec3 p){ float l=length(p.xy),a=atan(p.y,p.x+1e-5); float r=lr(a); float e=l-r; float za=.35+.65*vn(vec3(a*3.3,2.,5.)); float off=.026*za*exp(-max(e,0.)/.014); r+=.020*smoothstep(-.012,.014,p.z)*offen; float d=max(abs(p.z-off)-.0115,(r-l)); return d*.62; }
void main(){ vec3 rd=strahl(); if(ro.z<.0) discard; float d=0.; bool f=false; vec3 p; for(int i=0;i<70;i++){ p=ro+rd*d; float q=karte(p); if(q<.0003){f=true;break;} d+=q; if(d>4.||p.z<-.06)break; } if(!f) discard; vec2 w=vec2(.0006,-.0006); vec3 n=normalize(w.xyy*karte(p+w.xyy)+w.yyx*karte(p+w.yyx)+w.yxy*karte(p+w.yxy)+w.xxx*karte(p+w.xxx)); float l=length(p.xy),a=atan(p.y,p.x+1e-5),e=l-lr(a);
 float m=fbm(p.xy*26.); float s=vn(vec3(p.xy*vec2(210.,30.),1.))*.5+vn(vec3(p.xy*vec2(30.,190.),4.))*.5; n=normalize(n+vec3(m-.5,s-.5,0.)*.35); vec3 lack=vec3(.30,.285,.235)*(.45+.75*m); float ab=smoothstep(.050,.012,e+(m-.5)*.045); vec3 stahl=vec3(.13,.13,.14)*(.6+.8*s); vec3 al=mix(lack,stahl,ab); al*=1.-.65*smoothstep(.17,.02,e)*(1.-ab)*vn(vec3(a*7.,l*20.,3.));
 for(int i=0;i<2;i++){ vec2 g=p.xy-vec2(i==0?.27:-.27,0.); float y=mod(g.y+.1,.2)-.1; float r=length(vec2(g.x,y)); al=mix(al,al*1.25,smoothstep(.020,.018,r)); n=normalize(n+vec3(vec2(g.x,y)*smoothstep(.023,.012,r)*30.,0.)); al*=1.-.6*smoothstep(.004,.0,abs(r-.021)); }
 vec3 c=al*(licht(p,n,.1)+vec3(.010,.012,.016)); float g=exp(-max(e,0.)/.010)*heiss; vec3 gl=vec3(9.,2.6,.45)*g*g+vec3(1.6,.22,.03)*exp(-max(e,0.)/.030)*heiss; c+=gl*(.55+.8*vn(vec3(a*9.,l*60.,t*.6))); c+=aussen*.55*pow(max(0.,dot(n,LS)),2.)*step(e,.012); o0=vec4(c,1); tief(d,rd,1.); }''')
_ov=np.random.default_rng(3); _pts=np.float32([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1],[.2,1.3,-.3],[-.4,-.2,-1.2]]); 
def _brocken():
    from itertools import combinations
    V=[]
    for a,b,c in combinations(range(6),3):
        n=np.cross(_pts[b]-_pts[a],_pts[c]-_pts[a]); s=(_pts-_pts[a])@n
        if (s>1e-4).any() and (s<-1e-4).any(): continue
        n=n/np.linalg.norm(n)*(1 if s.min()<-1e-4 else -1)
        for q in (a,b,c): V+=[*_pts[q],*n]
    return np.float32(V)
_bv=_brocken(); _bn=len(_bv)//6
_sp=prog('splitter',LIB+'''in vec3 pos,nor; uniform float weg,gr2,saat; out vec3 wp,N; out float dd,he; void main(){ float id=float(gl_InstanceID)+saat; vec3 h=vec3(h11(id*1.7),h11(id*3.1+4.),h11(id*5.3+8.)); vec3 v=normalize(vec3((h.xy-.5)*1.5,.55+h.z))*(.25+.95*h11(id*7.7)); float a=id+weg*(6.+22.*h.x); vec3 x=normalize(h-.5); float c=cos(a),s=sin(a); mat3 R=mat3(c)+(1.-c)*outerProduct(x,x)+s*mat3(0,x.z,-x.y,-x.z,0,x.x,x.y,-x.x,0); vec3 g=vec3(.5+h.x,.4+.5*h.y,.25+.4*h.z)*gr2*(.35+1.5*h11(id*9.1)*h11(id*9.1)); vec3 p=R*(pos*g)+v*weg; N=R*normalize(nor/g); wp=p; dd=length(p-ro); he=h11(id*11.3); gl_Position=VP*vec4(p,1.); }''',LIB+'''in vec3 wp,N; in float dd,he; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform float heiss; void main(){ vec3 n=normalize(N); float s=vn(wp*160.); vec3 V=normalize(ro-wp); vec3 c=vec3(.16,.16,.17)*(.4+.9*s)*(licht(wp,n,.1)+.02)+vec3(.30)*pow(1.-max(0.,dot(n,V)),4.)*.25; c+=vec3(8.,2.,.3)*heiss*smoothstep(.55,1.,he)*(.4+s); o0=vec4(c,1); o1=vec4(dd,0,0,1); }''')
_sv2=ctx.vertex_array(_sp,[(ctx.buffer(_bv.tobytes()),'3f 3f','pos','nor')])
def splitter(n,weg,gr=.012,heiss=1.,saat=0.): setz(_sp,weg=weg,gr2=gr,heiss=heiss,saat=float(saat)); _sv2.render(instances=n)
def cam7(t):
    u=t-AUF; s=math.exp(-u*3.2)*.045; p=bahn([(35.4,(.015,-.03,.40)),(35.9,(.03,-.045,.62)),(37.6,(-.02,-.03,.50)),(38.5,(-.004,-.004,.155)),(39.0,(0,0,-.10)),(40.3,(.02,.10,-.45)),(41.6,(-.05,.30,-.60)),(43.,(-.12,.45,-.5))],t); q=bahn([(35.4,(0,0,-1)),(38.4,(0,.02,-1.)),(39.,(-.02,.02,-1.6)),(40.3,(-.06,.12,-2.6)),(43.,(-.2,.62,-3))],t); w=wack(t,7)*.006+np.array([math.sin(t*61),math.sin(t*73+1),0])*s; return Kam(p+w,q+w*2,fov=bahn([(35.4,50),(38.5,54),(39.4,52),(43,50)],t),roll=.30*math.exp(-u*2.2)*math.sin(u*9)+.015*math.sin(t),n=.004)
K7=1.55; YW=-.60
def szene7(t,z):
    u=t-AUF; k=cam7(t); hs=math.exp(-u*.75); auss=bahn([(35.4,3.2),(37.5,2.6),(38.6,2.2),(39.2,1.4)],t); of=min(1.,ss(0,.06,u)*1.0+0)*1.0; kal=ss(40.2,42.,t)
    L=[((.0,.0,.05,.11),(.9*auss*.5+2.2*hs,.8*auss*.5+.75*hs,.62*auss*.5+.16*hs,0)),((.45,-.5,.7,.7),(.05,.06,.08,0)),((-.35,-.45,-.82,1),(1.0*(1-.6*kal),.86*(1-.45*kal),.66*(1-.15*kal),1))]
    kamera(k,t,L,cam7(t-1/70)); start(z); K=Kulisse('wrack'); M=Mat((0,0,.02),K7); b=bahn([(35.4,2.6),(38.4,1.7),(39.3,.62),(41.8,.40)],t); to=np.array([1.,.93,.82])*(1-kal)+np.array([.66,.82,1.12])*kal; hinten(K,M,basis=b*.9,ton=tuple(to),dunkel=.75,om=(0,.6),unten=(.02,.02,.022)); K(M,basis=b,ton=tuple(to),rand=(.04,.04,.30,.08),klar=1-.6*kal); bf=anschluss(K,M,art=1,amp=.07,sk=2.6,basis=b*.8,ton=tuple(to),hell=.9,feld=(.05,14.,1.2,.6)) if k.p[2]<.10 else None; steine(900,(-1.6,1.6,-2.6,-.4),bf[1]-.01,gr=.0075,farbe=tuple(np.array([.07,.055,.042])*to),basis=b) if bf is not None else None
    if k.p[2]>.0: PLATTE(offen=1.,heiss=hs*1.25+.05,aussen=(auss,auss*.92,auss*.8))
    if u<2.6: splitter(46,.95*(1-math.exp(-u*5.5))+.10*u,gr=.0125,heiss=math.exp(-u*1.2),saat=2)
    if k.p[2]>-.02: nebel(z,dichte=.55+2.2*math.exp(-u*1.4),korn=7.,wolke=.8,farbe=(.0015,.002,.003),weit=1.6,wind=(.25,.5,.35),name='loch',n=30,glsl_u=LOCHU,offen=1.,aussen=(auss*1.25,auss*1.08,auss*.85),glsl_d='float dichte(vec3 p){ if(p.z<0.) return 0.; return nb.x*mix(1.,smoothstep(.25,.8,fbm3(p*nb.w+wind*t))*2.1,nbk);}',glsl_s='vec3 streuung(vec3 p,vec3 rd){ return nbf+aussen*durch(p)*(.10+.55*pow(max(0.,dot(rd,LS)),4.))+lc[0].rgb*.0016/(.004+dot(p,p)); }')
    else: nebel(z,dichte=.10+.9*ss(40.6,42.6,t),korn=1.3,wolke=.65,farbe=tuple(mix(np.array([.10,.085,.065]),np.array([.26,.33,.44]),kal)),weit=30.,wind=(.5+1.6*kal,-.05,.2),name='std',n=20)
    fo=bahn([(35.4,.5),(37.8,.46),(38.5,.4),(39.1,2.2),(43,2.6)],t); linse(z,fok=fo,blende=bahn([(35.4,16),(38.3,18),(39.2,7),(43,7)],t),maxc=30,grenze=90)
    if u<4: teilchen(420,(.7,.7,1.3),mitte=(0,0,.62),vel=(.0,-.05-.02*u,.35*math.exp(-u*1.5)),gr=.0016,streu=.8,farbe=(1.,.50,.14),hell=34*math.exp(-u*1.25),art=3,fok=fo,blende=14,maxc=20,wirbel=.03,saat=11,nah=.05)
    if t>38.7: a=ss(38.8,39.6,t); f=(1.,1.,1.) if kal>.99 else tuple(np.array([.16,.15,.14])*(1-kal)+np.array([1.,1.,1.])*kal); vw=(-.10-2.4*kal,-.20-.35*kal,.08+.3*kal); teilchen(int(700+1500*kal),(3.2,3.2,3.6),vel=vw,gr=.0062,streu=.7,farbe=f,hell=1.5,basis=.35+.5*kal,art=2 if kal<.5 else 1,dichte=a,fok=fo,blende=9,maxc=22,wirbel=.09*(1-.6*kal),saat=12,nah=.12)
    return dict(belicht=1.15,strich=.26,glanz=.15,kontrast=.5,satt_=.85-.2*kal,schatten=tuple(mix(np.array([.97,1.,1.04]),np.array([.90,1.,1.14]),kal)),lichter=tuple(mix(np.array([1.05,1.,.90]),np.array([.97,1.,1.05]),kal)),vig=.6,weiss=max(1-ss(.0,.30,u),ss(42.2,43.0,t)*.0),weissf=(5,3.8,2.4))
# ---- Schneesturm, Tiger ----
K8=4.6
def muendung(): return Kulisse('winter5').ort(.921,.281,.93)*K8
def cam8(t):
    m=muendung(); e=ss(44.7,46.28,t)**1.7; p=bahn([(41.4,(.45,-.95,-.2)),(43.4,(.70,-.75,-1.0)),(45.2,(1.05,-.10,-1.5)),(46.5,(1.4,.2,-1.7))],t); q=bahn([(41.4,(.85,.10,-6)),(43.4,(1.05,.35,-6)),(45.2,(1.35,.55,-6)),(46.5,(1.5,.6,-6))],t); p=p*(1-e)+(m+np.array([.02,.0,.10]))*e; q=q*(1-e)+(m+np.array([-.05,.0,-1.]))*e; w=wack(t,8)*.03*(1-e); return Kam(p+w,q+w*2,fov=bahn([(41.4,50),(45,46),(46.3,40)],t),roll=.02*math.sin(t*.8)*(1-e),n=.01)
def szene8(t,z):
    k=cam8(t); st=bahn([(41.4,2.6),(42.4,1.0),(43.6,.34),(45,.20),(46.4,.16)],t); kamera(k,t,[((-.55,-.30,-.70,1),(.55,.66,.85,1)),((2.2,1.4,-1.2,2.4),(.55,.66,.85,0))],cam8(t-1/70)); start(z); K=Kulisse('winter5'); M=Mat((0,0,0),K8); hinten(K,M,basis=.42,ton=(.66,.82,1.1),dunkel=.8,om=(.6,.7),oben=(.10,.14,.20),unten=(.12,.15,.20)); K(M,basis=.27,ton=(.68,.84,1.12),rand=(.04,.04,.08,.12),gam=1.18,klar=.6); anschluss(K,M,art=2,amp=.25,sk=.7,basis=.27,ton=(.68,.84,1.12),hell=1.25,feld=(.1,30.,1.2,1.5))
    nebel(z,dichte=st,korn=.45,wolke=.8,farbe=(.20,.262,.36),weit=26.,wind=(2.2,.05,.4),name='std',n=22,phase=.6); fo=bahn([(41.4,4.),(44.5,4.2),(45.6,2.2),(46.3,.3)],t); linse(z,fok=fo,blende=8,maxc=24,grenze=120)
    for n,g,s,bx in ((2600,.0062,13,(6.5,6,7)),(2600,.0085,14,(9,8,12)),(420,.010,15,(5,5,5))): teilchen(n,bx,vel=(-3.0,-.95,.7),gr=g,streu=.7,versch=1/110,farbe=(.92,.97,1.),hell=1.35,basis=.75,art=1,fok=fo,blende=6,maxc=9,wirbel=.12,saat=s,nah=.7,dichte=.9*(1-.8*ss(45.6,46.25,t)))
    return dict(belicht=1.12,strich=.05,glanz=.12,kontrast=.5,satt_=.72,schatten=(.90,1.,1.14),lichter=(.97,1.,1.05),vig=.6,schwarz=ss(46.0,46.28,t))
def s6(t):
    if 41.4<t<43.0:
        f=szene7(t,A); g=szene8(t,B_); q=ss(41.6,42.8,t); mische(A,B_,q); f={k:(v if isinstance(v,(list,)) else mix(np.array(v,float),np.array(g.get(k,v),float),q)) for k,v in f.items()}; f={k:(tuple(v) if isinstance(v,np.ndarray) and v.ndim else float(v) if not isinstance(v,list) else v) for k,v in f.items()}; return film(A,int(t*FPS),**f)
    return film(A,int(t*FPS),**(szene6 if t<AUF else szene7 if t<=41.4 else szene8)(t,A))
