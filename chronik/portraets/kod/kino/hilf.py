"""Gemeinsame Helfer der Foto-Szenen: Kamerafahrten, Blitze, Rauch, Übergänge, Schrift im Raum"""
from foto import *; from umwelt import rauchwand,rohr; from requisite import feuer
VS=1/48
def cam(z,K,t,lichter=(),farbe=(0,0,0)): k=K(t); kamera(k,t,lichter,K(t-VS)); start(z,farbe); return k
def weg(F,K,e='hg',q=None,hand=.0,s=0.,f=1.,stoss=()):
    """K=[(t,(x,y,b,dx,dy,dz,roll)),...] -> Kamera als Funktion der Zeit; stoss=[(t0,stärke),...] Erschütterungen"""
    def k(t):
        v=np.atleast_1d(bahn(K,t)); d=np.zeros(7); d[:len(v)]=v; w=wack(t,s,f)*hand
        for t0,a in stoss:
            if t>=t0: n=math.exp(-(t-t0)*7.5)*a; w=w+np.array([math.sin((t-t0)*71),math.sin((t-t0)*83+1),math.sin((t-t0)*59+2)])*n
        return F.blick(d[0]+w[0]*.010,d[1]+w[1]*.010,d[2],(d[3]+w[2]*.008,d[4]+w[0]*.008,d[5]),e,d[6]+w[1]*.007,q)
    return k
def puls(t,t0,ab=.10,an=.0): return 0. if t<t0-an else (ss(t0-an,t0,t) if t<t0 else math.exp(-(t-t0)/ab))
def pnl(p,R,f): return (np.array([*p,R]),np.array([*f,0.]))      # Punktlicht
def rl(d,f): return (np.array([*d,0.]),np.array([*f,1.]))         # Richtungslicht (Strahlrichtung)
NR=[None]   # laufende Bildnummer (ablauf.py), damit Korn und Bildstand gleichmäßig laufen
def ausgabe(z,i,schriften=(),**k): return film(z,i if NR[0] is None else NR[0],schriften,**{**dict(scharf=1.1,kontrast=.40,satt_=.96,vig=.45,korn=.070,glanz=.07,strich=.0,ca=.0011,halo=.03,schatten=(.97,1.,1.04),lichter=(1.02,1.,.965)),**k})
def tafel_ecken(F,E,seiten,e='hg',q=None):
    """Rechteck im Foto (4 Ecken lo,ro,ru,lu in 0..1, Seitenverhältnis b/h) -> echte Raumlage (PnP), auf Tiefe der Ebene skaliert"""
    f=F.W2/(2*F.ax); U=np.array([F.uv(x,y) for x,y in E])*[F.W2,F.H2]-[F.W2/2,F.H2/2]; O=np.float64([[-seiten/2,.5,0],[seiten/2,.5,0],[seiten/2,-.5,0],[-seiten/2,-.5,0]]); ok,r,v=cv2.solvePnP(O,np.float64(U)*[1,1],np.float64([[f,0,0],[0,f,0],[0,0,1]]),None,flags=cv2.SOLVEPNP_IPPE); R,_=cv2.Rodrigues(r); P=(R@O.T).T+v.ravel(); P=P*[1,-1,-1]; m=np.mean([[x for x in p] for p in E],0); s=(1/(q or F.q(*m,e)))/abs(P[:,2].mean()); return P*s
def vor_tafel(P,fov,fuell=1.,ab=0.):
    """Kamera genau vor dem Viereck: es füllt die Bildhöhe (fuell=1)"""
    c=P.mean(0); h=P[0]-P[3]; b=P[1]-P[0]; n=np.cross(b,h); n/=np.linalg.norm(n); n=n if n[2]>0 else -n; H_=np.linalg.norm(h); d=H_/2/math.tan(math.radians(fov)/2)/fuell; u=h/H_; return c+n*(d+ab),c,u
def roll_zu(p,c,u):
    """Rollwinkel, damit die Bildsenkrechte u folgt"""
    w=(c-p)/np.linalg.norm(c-p); r=np.cross(w,[0,1,0]); r/=np.linalg.norm(r); o=np.cross(r,w); return math.atan2(-float(u@r),float(u@o))
def lerp(a,b,k): return np.asarray(a,float)*(1-k)+np.asarray(b,float)*k

def schirm(k,P):
    """Raumpunkt -> Bildanteile (x von links, y von unten) der Kamera k"""
    d=np.asarray(P,float)-k.p; z=max(1e-4,float(d@k.w)); f=math.tan(math.radians(k.fov)/2); return .5+.5*float(d@k.r)/z/(f*W/H),.5+.5*float(d@k.u)/z/f
def ab(F,k,x,y,e): return float(np.linalg.norm(F.ort(x,y,e)-k.p))   # Entfernung eines Fotopunkts (für den Fokus)
def zahl(txt,F,K,x,y,q,hoch,deck,hell=.95,sperr=6,px=300,dy=0.):
    """Zahl steht im Foto auf Tiefe 1/q, schaut zur Kamera; hoch = Höhe in Fotohöhen"""
    if deck<=.003: return
    s=schrift(txt,px,sperr); o=F.ort(x,y,q=q); c=K; h_=hoch*F.av*2/q; b=h_*s.extra; M=np.eye(4); n=c.p-o; n=np.array([n[0],0,n[2]]); n/=np.linalg.norm(n); r=np.cross([0,1,0],n); M[:3,0]=r*b; M[:3,1]=np.array([0,1.,0])*h_; M[:3,2]=n; M[:3,3]=o+np.array([0,dy,0]); schild(s,M,hell=hell,deck=deck)
def schub(F,x,y,e,dx,dy=0.,vor=0.):
    """Verschiebung einer Ebene: dx,dy in Fotoanteilen auf der Tiefe des Punkts, vor = Strecke zur Kamera hin"""
    q=F.q(x,y,e); a=F.ort(x,y,q=q); return tuple(F.ort(x+dx,y+dy,q=q)-a-a/np.linalg.norm(a)*vor)
def ruck(t,T,a=1.,ab=.12): return sum(a*puls(t,x,ab) for x in T)
_STR=Voll('streif','uniform vec2 pa,pb; uniform float wa,wb,st,asp; void main(){ vec2 p=vec2(uv.x*asp,uv.y),a=vec2(pa.x*asp,pa.y),b=vec2(pb.x*asp,pb.y); vec2 d=b-a; float l=max(dot(d,d),1e-8); float k=clamp(dot(p-a,d)/l,0.,1.); float r=length(p-a-d*k); float w=mix(wa,wb,k); float c=exp(-pow(r/w,2.)),h=exp(-r/(w*5.5))*.16; float f=(.12+.88*k*k); o0=vec4(vec3(1.,.87,.66)*(c*5.5+h)*f*st,(c+h)*f*st); }',False)
def streif(z,m,e,s,st=1.):
    """Leuchtspur: Schuss kommt von der Mündung m (Bildanteile) auf die Kamera zu und geht bei e am Bild vorbei; s=0..1"""
    m=np.array(m,float); e=np.array(e,float); b=m+(e-m)*s**2.3; a=m+(e-m)*max(0.,s-.34)**2.3; w=lambda x:.0009+.0125*x**2.3
    ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ADD; z.f2.use(); _STR(pa=tuple(a),pb=tuple(b),wa=w(max(0.,s-.34)),wb=w(s),st=float(st),asp=W/H); ctx.blend_func=BL_ALPHA; ctx.disable(mgl.BLEND)
_QUA=Voll('qualm','uniform vec2 m; uniform float al,st,asp; void main(){ vec2 p=vec2((uv.x-m.x)*asp,uv.y-m.y+.014); float h=p.y; if(h<-.03||h>.6){ discard; } float q=max(h,0.),H=.09+.36*(1.-exp(-al*1.1)); float x=(fbm(vec2(q*6.5-al*.55,al*.16+3.))-.5)*.30*smoothstep(0.,.20,q)+.16*q*q/.25; float w=.0055+.125*q; float d=exp(-pow((p.x-x)/w,2.)); float f=fbm(vec3((p.x-x)*16./(.25+q*3.),q*9.-al*1.15,al*.3)); d*=smoothstep(.12,.70,f)*1.6*smoothstep(-.002,.012,h)*(1.-smoothstep(H*.45,H,q))*exp(-q*2.4); vec2 c=p-vec2(.012+.02*al,.055+.085*al); float R=.052+.075*al; float g=exp(-dot(c,c)/(R*R))*smoothstep(.30,.72,fbm(vec3(p*15.-vec2(0.,al*.5),al*.45+9.)))*1.5*exp(-al*1.15)*smoothstep(-.029,.004,h); o0=vec4(vec3(.36,.342,.315),clamp((d+g*(1.-d))*st,0.,.8)); }',False)
def qualm(z,m,alter,st=1.):
    """dünner Rauchfaden steigt von der Mündung m (Bildanteile, y von unten) auf"""
    if st<=.003: return
    ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA; z.f2.use(); _QUA(m=tuple(float(x) for x in m),al=float(alter),st=float(st),asp=W/H); ctx.disable(mgl.BLEND)
