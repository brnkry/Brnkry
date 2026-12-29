"""KINO-Motor: Fotos als 3D-Kulissen, echtes Licht, Nebelstrahlen, Schärfentiefe, Bewegungsunschärfe, Filmlook.
OpenGL 4.5 (llvmpipe) über moderngl; DISPLAY muss auf einen Xvfb zeigen. SKAL=.5 rendert die Vorschau halb so groß."""
import os,sys,math,numpy as np,cv2
sys.path.insert(0,os.environ.get('KINO_PY','/tmp/claude-0/s/732440802147/scratchpad/py313')); import moderngl as mgl
W,H,FPS=1080,1920,30; SK=float(os.environ.get('SKAL','1')); BW,BH=int(W*SK)//4*4,int(H*SK)//4*4
VOR=os.environ.get('KINO_VOR','/dev/shm/kino'); ctx=mgl.create_standalone_context(); ctx.gc_mode='auto'
clamp=lambda x,a=0.,b=1.:min(max(x,a),b); mix=lambda a,b,k:a+(b-a)*k
def ss(a,b,x): q=clamp((x-a)/(b-a) if b!=a else float(x>=a)); return q*q*(3-2*q)
def lin(a,b,x): return clamp((x-a)/(b-a))
def ein(x,p=2.2): return clamp(x)**p
def aus(x,p=2.2): return 1-(1-clamp(x))**p
def bahn(K,t):
    """weiche Kamerabahn (Catmull-Rom über Zeitmarken): K=[(t,wert|vektor),...]"""
    T=[k[0] for k in K]; V=[np.atleast_1d(np.array(k[1],float)) for k in K]
    if t<=T[0]: r=V[0]
    elif t>=T[-1]: r=V[-1]
    else:
        i=max(j for j in range(len(T)) if T[j]<=t); h=T[i+1]-T[i]; s=(t-T[i])/h
        m=lambda j:(V[j+1]-V[j-1])/(T[j+1]-T[j-1]) if 0<j<len(T)-1 else np.zeros_like(V[0])
        a,b,c,d=V[i],V[i+1],m(i)*h,m(i+1)*h; r=(2*s**3-3*s*s+1)*a+(s**3-2*s*s+s)*c+(-2*s**3+3*s*s)*b+(s**3-s*s)*d
    return float(r[0]) if len(r)==1 else r
def wack(t,s=0,f=1.):
    """ruhige Handkamera, -1..1 in drei Achsen"""
    g=lambda p:math.sin(t*1.13*f+p)*.5+math.sin(t*2.31*f+p*2.1)*.27+math.sin(t*4.7*f+p*3.7)*.13+math.sin(t*9.1*f+p*1.3)*.05
    return np.array([g(s+.3),g(s+2.1),g(s+4.4)])
class Kam:
    def __init__(s,pos,ziel,fov=52,roll=0,n=.02,f=4000):
        s.p=np.array(pos,float); s.z=np.array(ziel,float); s.fov=fov; w=s.z-s.p; w/=np.linalg.norm(w)+1e-9; u=np.array([0,1.,0]) if abs(w[1])<.995 else np.array([0,0,-1.]); r=np.cross(w,u); r/=np.linalg.norm(r); u=np.cross(r,w)
        c,q=math.cos(roll),math.sin(roll); r,u=r*c+u*q,u*c-r*q; s.r,s.u,s.w=r,u,w; V=np.eye(4); V[0,:3],V[1,:3],V[2,:3]=r,u,-w; V[:3,3]=-V[:3,:3]@s.p
        e=1/math.tan(math.radians(fov)/2); P=np.zeros((4,4)); P[0,0]=e*H/W; P[1,1]=e; P[2,2]=(f+n)/(n-f); P[2,3]=2*f*n/(n-f); P[3,2]=-1; s.VP=P@V; s.e=e
    def proj(s,p):
        c=s.VP@np.array([*p,1.]); return c[0]/c[3]*.5+.5,c[1]/c[3]*.5+.5,c[3]
def Mat(pos=(0,0,0),s=1.,ry=0,rx=0,rz=0):
    cy,sy,cx,sx,cz,sz=math.cos(ry),math.sin(ry),math.cos(rx),math.sin(rx),math.cos(rz),math.sin(rz)
    R=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]])@np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); M=np.eye(4); M[:3,:3]=R*np.array(s); M[:3,3]=pos; return M
LIB='''#version 430
#define PI 3.14159265
uniform float t; uniform vec3 ro; uniform mat4 VP; uniform vec2 res; uniform vec3 kr,ku,kw; uniform float ke; uniform float sk;
float h11(float p){p=fract(p*.1031);p*=p+33.33;p*=p+p;return fract(p);}
float h21(vec2 p){vec3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec3 x){vec3 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+1.),f.x),f.y),f.z);}
float vn(vec2 x){vec2 i=floor(x),f=fract(x);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y);}
float fbm(vec3 p){float a=.5,s=0.;for(int i=0;i<4;i++){s+=a*vn(p);p=p*2.03+vec3(3.1,1.7,5.3);a*=.5;}return s/.9375;}
float fbm3(vec3 p){float a=.55,s=0.;for(int i=0;i<3;i++){s+=a*vn(p);p=p*2.1+vec3(3.1,1.7,5.3);a*=.5;}return s/.9625;}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p+vec2(3.1,1.7);a*=.5;}return s/.96875;}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float sat(float x){return clamp(x,0.,1.);} vec3 sat(vec3 x){return clamp(x,0.,1.);}
uniform int nl; uniform vec4 lp[8]; uniform vec4 lc[8]; // lp: Ort+Reichweite, lc: Farbe+Art (0 Punkt, 1 Richtung)
vec3 licht(vec3 P,vec3 N,float w){vec3 s=vec3(0);for(int i=0;i<nl;i++){vec3 d;float a=1.;if(lc[i].w>.5)d=-normalize(lp[i].xyz);else{d=lp[i].xyz-P;float r=dot(d,d),R=lp[i].w*lp[i].w;a=R/(r+.03*R);d/=sqrt(r);}s+=lc[i].rgb*a*max(0.,(dot(N,d)+w)/(1.+w));}return s;}
'''
VOLL='#version 430\nin vec2 p; out vec2 uv; void main(){uv=p*.5+.5;gl_Position=vec4(p,0,1);}'
STRAHL='\nin vec2 uv; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1;\nvec3 strahl(){vec2 q=(uv*2.-1.)*vec2(res.x/res.y,1.)/ke;return normalize(kw+kr*q.x+ku*q.y);}\nvoid tief(float d,vec3 rd,float a){o1=vec4(d,0,0,a);vec4 c=VP*vec4(ro+rd*min(d,3900.),1.);gl_FragDepth=clamp(.5*c.z/c.w+.5,0.,1.);}\n'
_dreieck=ctx.buffer(np.float32([-1,-1,3,-1,-1,3]).tobytes()); _P={}
def prog(name,vs,fs,gs=None):
    if name not in _P:
        try: _P[name]=ctx.program(vertex_shader=vs,fragment_shader=fs)
        except Exception as e: sys.stderr.write(f'GLSL {name}: {e}\n'); raise
    return _P[name]
Z={} # laufende Uniforms (Kamera, Zeit, Licht)
def setz(p,**k):
    for n,v in {**Z,**k}.items():
        if n not in p: continue
        u=p[n]
        if isinstance(v,np.ndarray) and v.shape==(4,4): u.write(v.T.astype('f4').tobytes())
        elif isinstance(v,(list,np.ndarray)) and np.ndim(v)==2: a=np.zeros((u.array_length,u.dimension),'f4'); b=np.asarray(v,'f4')[:u.array_length]; a[:len(b),:b.shape[1]]=b; u.write(a.tobytes())
        elif isinstance(v,(tuple,list,np.ndarray)): u.value=tuple(float(x) for x in v)
        else: u.value=v
class Voll:
    """Vollbild-Durchgang; fs nutzt uv, strahl(), tief()"""
    def __init__(s,name,fs,strahl=True): s.p=prog(name,VOLL,LIB+(STRAHL if strahl else '\nin vec2 uv; layout(location=0) out vec4 o0;\n')+fs); s.v=ctx.vertex_array(s.p,[(_dreieck,'2f','p')])
    def __call__(s,tex=(),**k):
        for i,(n,x) in enumerate(tex): x.use(i); k[n]=i
        setz(s.p,**k); s.v.render(vertices=3)
def tex(w,h,c=4,d='f2',f=True): x=ctx.texture((w,h),c,dtype=d); x.repeat_x=x.repeat_y=False; x.filter=(mgl.LINEAR,mgl.LINEAR) if f else (mgl.NEAREST,mgl.NEAREST); return x
class Ziel: # Szenenpuffer: Farbe, Entfernung (negativ = haengt an der Kamera, keine Bewegungsunschaerfe), z
    def __init__(s): s.c,s.d,s.z=tex(BW,BH),tex(BW,BH,1,'f4',False),ctx.depth_texture((BW,BH)); s.c2=tex(BW,BH); s.fb=ctx.framebuffer([s.c,s.d],s.z); s.f1=ctx.framebuffer([s.c],s.z); s.f2=ctx.framebuffer([s.c2]); s.fz=ctx.framebuffer([s.c2],s.z)
A,B_=Ziel(),Ziel(); hw,hh=BW//2,BH//2; _h=[tex(hw,hh) for _ in range(3)]; _hf=[ctx.framebuffer([x]) for x in _h]
_b=[tex(max(4,BW>>k),max(4,BH>>k)) for k in range(1,7)]; _bf=[ctx.framebuffer([x]) for x in _b]; _b2=[tex(max(4,BW>>k),max(4,BH>>k)) for k in range(1,7)]; _b2f=[ctx.framebuffer([x]) for x in _b2]; _st=[tex(BW>>3,BH>>3) for _ in range(2)]; _sf=[ctx.framebuffer([x]) for x in _st]
_aus=tex(BW,BH,4,'f1'); _af=ctx.framebuffer([_aus]); _ld=tex(BW,BH,4,'f1'); _lf=ctx.framebuffer([_ld])
BL_ALPHA=(mgl.SRC_ALPHA,mgl.ONE_MINUS_SRC_ALPHA); BL_PRE=(mgl.ONE,mgl.ONE_MINUS_SRC_ALPHA); BL_ADD=(mgl.ONE,mgl.ONE)
def kamera(k,t,lichter=(),k0=None):
    """k0: Kamera beim Öffnen des Verschlusses (Bewegungsunschärfe)"""
    L=np.zeros((8,4),'f4'); C=np.zeros((8,4),'f4')
    for i,l in enumerate(lichter[:8]): L[i]=l[0]; C[i]=l[1]
    Z.clear(); Z.update(t=float(t),ro=k.p,VP=k.VP,VP0=(k0 or k).VP,res=(BW,BH),kr=k.r,ku=k.u,kw=k.w,ke=k.e,sk=SK,nl=len(lichter[:8]),lp=L,lc=C); Z['_k']=k
def start(z,farbe=(0,0,0)):
    z.fb.use(); ctx.disable(mgl.BLEND|mgl.CULL_FACE); ctx.enable(mgl.DEPTH_TEST); ctx.depth_func='<='; z.c.write(np.zeros(1).tobytes()) if False else None; z.fb.clear(0,0,0,0,1.); 
    _grund(farbe=farbe); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA
_grund=Voll('grund','uniform vec3 farbe; void main(){o0=vec4(farbe,1);o1=vec4(3900.,0,0,1);gl_FragDepth=1.;}')
# ---------- Foto-Kulissen ----------
_EV='''
in vec2 g; uniform sampler2D tq; uniform mat4 M; uniform vec2 weit; uniform float tief_,flach; out vec2 u; out vec3 wp; out float dd;
void main(){u=g; float q=textureLod(tq,g,0.).r; q=mix(q,1.,flach); vec3 p=vec3((g.x*2.-1.)*weit.x,(1.-2.*g.y)*weit.y,-1.)*pow(1./max(q,.02),tief_); if(flach>.5)p.z=0.; vec4 w=M*vec4(p,1.); wp=w.xyz; gl_Position=VP*w; dd=length(wp-ro);}'''
_EF='''
in vec2 u; in vec3 wp; in float dd; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform sampler2D tc,tn; uniform mat4 M; uniform vec4 rand; uniform float basis,sil,deck,blatt,gam,klar,vorz; uniform vec3 ton,silf; uniform vec4 saum;
void main(){ vec2 v=u; vec4 n=texture(tn,v); if(blatt>0.) v+=(vec2(vn(vec3(u*vec2(46.,38.),t*1.4)),vn(vec3(u*vec2(46.,38.)+9.,t*1.2)))-.5)*blatt*n.a;
 vec4 c=texture(tc,v); float a=c.a*deck*smoothstep(0.,rand.x+1e-5,u.x)*smoothstep(0.,rand.y+1e-5,1.-u.x)*smoothstep(0.,rand.z+1e-5,u.y)*smoothstep(0.,rand.w+1e-5,1.-u.y);
 if(saum.w>0.){float r=fbm(vec3(u*7.,t*.12)); a*=smoothstep(0.,.25,1.-length((u-saum.xy)/saum.zw)+(r-.5)*.5);}
 if(a<.015) discard; vec3 alb=pow(c.rgb,vec3(2.2*gam)); float y=dot(alb,vec3(.3,.59,.11)); alb=mix(vec3(y),alb,klar); vec3 N=normalize(mat3(M)*(n.xyz*2.-1.)); vec3 f=alb*(basis*ton+licht(wp,N,.22)); f=mix(f,silf,sil); o0=vec4(f,a); o1=vec4(dd*vorz,0,0,a);}'''
_gitter={}
def gitter(nx,ny):
    if (nx,ny) not in _gitter:
        x,y=np.meshgrid(np.linspace(0,1,nx+1),np.linspace(0,1,ny+1)); v=np.dstack([x,y]).astype('f4'); i=np.arange((nx+1)*(ny+1)).reshape(ny+1,nx+1); a,b,c,d=i[:-1,:-1],i[:-1,1:],i[1:,:-1],i[1:,1:]
        _gitter[nx,ny]=(ctx.buffer(v.tobytes()),ctx.buffer(np.dstack([a,c,b,b,c,d]).astype('u4').tobytes()))
    return _gitter[nx,ny]
def textur(a,mip=True,wieder=False):
    a=np.ascontiguousarray(a); x=ctx.texture((a.shape[1],a.shape[0]),1 if a.ndim==2 else a.shape[2],a.tobytes(),dtype='f1' if a.dtype==np.uint8 else 'f4',alignment=1); x.repeat_x=x.repeat_y=wieder
    if mip: x.build_mipmaps(); x.filter=(mgl.LINEAR_MIPMAP_LINEAR,mgl.LINEAR); x.anisotropy=4.
    else: x.filter=(mgl.LINEAR,mgl.LINEAR)
    return x
_T={}
def bild(n):
    """rohe Textur aus dem Vorrat (png/npy)"""
    if n not in _T:
        i=cv2.imread(f'{VOR}/{n}.png',-1); i=cv2.cvtColor(i,cv2.COLOR_BGRA2RGBA if i.ndim==3 and i.shape[2]==4 else cv2.COLOR_BGR2RGB if i.ndim==3 else cv2.COLOR_GRAY2RGB); _T[n]=textur(i)
    return _T[n]
class Kulisse:
    """Foto in Tiefenebenen (vorrat.py). fov = waagerechter Öffnungswinkel des Fotos in Grad"""
    L={}
    def __new__(c,n,fov=48):
        if n in c.L: return c.L[n]
        s=object.__new__(c); a=np.load(f'{VOR}/{n}.npz'); s.E=[]; k=0
        while f'c{k}' in a: s.E.append((textur(a[f'c{k}']),textur(a[f'q{k}'].astype('f4'),False),textur(a[f'n{k}'],False))); k+=1
        s.V=(textur(a['cv']),textur(a['qv'].astype('f4'),False),textur(a['nv'],False)) if 'cv' in a else None; s.rand=[float(x) for x in a['rand']] if 'rand' in a else None; s.w,s.h=a['c0'].shape[1],a['c0'].shape[0]; s.fov=fov; vb,ib=gitter(220,max(20,int(220*s.h/s.w))); s.p=prog('ebene',LIB+_EV,LIB+_EF); s.v=ctx.vertex_array(s.p,[(vb,'2f','g')],index_buffer=ib,index_element_size=4); c.L[n]=s
        while len(c.L)>5: c.L.pop(next(iter(c.L)))
        return s
    def __call__(s,M=None,basis=1.,ton=(1,1,1),rand=(0,0,0,0),sil=0.,silf=(0,0,0),deck=1.,blatt=0.,tief=1.,flach=0.,gam=1.,klar=1.,saum=(0,0,0,0),nur=None,vorz=1.,je=None):
        ax=math.tan(math.radians(s.fov)/2); setz(s.p,M=np.eye(4) if M is None else M,basis=basis,ton=ton,rand=rand,sil=sil,silf=silf,deck=deck,blatt=blatt,tief_=tief,flach=flach,weit=(ax,ax*s.h/s.w),gam=gam,klar=klar,saum=saum,vorz=vorz,tc=0,tq=1,tn=2)
        for k,(c,q,n) in enumerate(s.E):
            if nur is not None and k not in nur: continue
            c.use(0); q.use(1); n.use(2); setz(s.p,blatt=blatt if k<2 else 0.)
            if je is not None: N=np.array(np.eye(4) if M is None else M); N[:3,3]+=je(k); setz(s.p,M=N)
            s.v.render()
        if s.V and nur is None: s.V[0].use(0); s.V[1].use(1); s.V[2].use(2); N=(np.eye(4) if M is None else np.array(M)); N=N@np.diag([.994,.994,.994,1.]); setz(s.p,blatt=0.,M=N); s.v.render()
    def fuss(s,M,x=.5,y=.95):
        """Raumpunkt am unteren Bildrand (dort schliesst der 3D-Boden an)"""
        p=M@np.array([*s.ort(x,y,s.rand[0]),1.]); return p[:3]
    def ort(s,x,y,q):
        """Fotopunkt (0..1) mit Kehrtiefe q -> Raumpunkt der Kulisse"""
        ax=math.tan(math.radians(s.fov)/2); return np.array([(x*2-1)*ax,(1-2*y)*ax*s.h/s.w,-1.])/q
# ---------- Netze ----------
_NV='\nin vec3 pos; in vec3 nor; in vec2 tx; uniform mat4 M; out vec3 wp,N,op; out vec2 u; out float dd; void main(){op=pos;vec4 w=M*vec4(pos,1.);wp=w.xyz;N=normalize(mat3(M)*nor);u=tx;dd=length(wp-ro);gl_Position=VP*w;}'
_NF='\nin vec3 wp,N,op; in vec2 u; in float dd; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform mat4 M;\n'
class Netz:
    def __init__(s,name,v,i,fs): s.p=prog(name,LIB+_NV,LIB+_NF+fs); s.v=ctx.vertex_array(s.p,[(ctx.buffer(np.asarray(v,'f4').tobytes()),*_teil(s.p))],index_buffer=ctx.buffer(np.asarray(i,'u4').tobytes()),index_element_size=4)
    def __call__(s,M=None,tex=(),n=1,**k):
        for i,(m,x) in enumerate(tex): x.use(i); k[m]=i
        setz(s.p,M=np.eye(4) if M is None else M,**k); s.v.render(instances=n)
def _teil(p):
    L=[('pos',3),('nor',3),('tx',2)]; return ' '.join(f'{c}f' if n in p else f'{c*4}x' for n,c in L),*[n for n,c in L if n in p]
def drehkoerper(R,n=160):
    """R: [(z,r)...] Profil entlang z -> Netz mit Normalen"""
    R=np.array(R,float); a=np.linspace(0,2*np.pi,n+1); d=np.gradient(R,axis=0); nz,nr=-d[:,1],d[:,0]; l=np.hypot(nz,nr)+1e-9; nz/=l; nr/=l; m=len(R); V=np.zeros((m,n+1,8),'f4'); c,q=np.cos(a),np.sin(a)
    V[...,0]=R[:,1:2]*c; V[...,1]=R[:,1:2]*q; V[...,2]=R[:,:1]; V[...,3]=nr[:,None]*c; V[...,4]=nr[:,None]*q; V[...,5]=nz[:,None]; V[...,6]=a/2/np.pi; V[...,7]=np.linspace(0,1,m)[:,None]
    i=np.arange(m*(n+1)).reshape(m,n+1); a_,b,c_,e=i[:-1,:-1],i[:-1,1:],i[1:,:-1],i[1:,1:]; return V.reshape(-1,8),np.dstack([a_,b,c_,b,e,c_]).ravel()
QUAD=(np.float32([[-1,-1,0,0,0,1,0,1],[1,-1,0,0,0,1,1,1],[1,1,0,0,0,1,1,0],[-1,1,0,0,0,1,0,0]]),np.uint32([0,1,2,0,2,3]))
_schild=None
def schild(tx_,M,hell=1.,deck=1.,farbe=(1,1,1),vorz=1.):
    """Bild oder Schrift als Tafel im Raum (leuchtet selbst)"""
    global _schild
    if _schild is None: _schild=Netz('schild',*QUAD,'uniform sampler2D tb; uniform float hell,deck,vorz; uniform vec3 farbe; void main(){vec4 c=texture(tb,u);if(c.a*deck<.01)discard;o0=vec4(pow(c.rgb,vec3(2.2))*farbe*hell,c.a*deck);o1=vec4(dd*vorz,0,0,c.a*deck);}')
    _schild(M,[('tb',tx_)],hell=hell,deck=deck,farbe=farbe,vorz=vorz)
from PIL import Image,ImageDraw,ImageFont
SCHRIFT=os.environ.get('KINO_SCHRIFT','/mnt/skills/examples/canvas-design/canvas-fonts/BricolageGrotesque-Bold.ttf')
def schrift(txt,px=150,sperr=0,font=None):
    k=('S',txt,px,sperr,font)
    if k not in _T:
        f=ImageFont.truetype(font or SCHRIFT,px); br=[f.getlength(c) for c in txt]; w=int(sum(br)+sperr*(len(txt)-1))+px; im=Image.new('L',(w,int(px*1.7)),0); g=ImageDraw.Draw(im); x=px/2
        if sperr:
            for c,b in zip(txt,br): g.text((x,px*.3),c,255,font=f); x+=b+sperr
        else: g.text((x,px*.3),txt,255,font=f)
        a=np.array(im); _T[k]=textur(np.dstack([np.full_like(a,255)]*3+[a])); _T[k].extra=a.shape[1]/a.shape[0]
    return _T[k]
# ---------- Teilchen ----------
_TV='''
in vec2 q; uniform int art; uniform vec3 box,mitte,vel; uniform float gr,streu,versch,wirbel,fok,blende,maxc,saat,nah; uniform mat4 VP0; out vec2 k; out float al; out vec3 wp; flat out float id_; out float lang;
void main(){ float id=float(gl_InstanceID)+saat*1000.; id_=id; vec3 b=vec3(h11(id*1.17+.5),h11(id*2.31+7.),h11(id*3.77+3.)); vec3 w=vec3(sin(t*(.6+b.x)+id),sin(t*(.5+b.y)+id*1.7),cos(t*(.7+b.z)+id*2.3))*wirbel;
 vec3 p=(b-.5)*box+vel*t*(.6+.8*h11(id*5.1)); p=mod(p-mitte+box*.5,box)-box*.5+mitte; vec3 p0=p-vel*(.6+.8*h11(id*5.1))*versch; p+=w; p0+=w; wp=p; vec4 c=VP*vec4(p,1.),c0=VP0*vec4(p0,1.);
 float d=max(c.w,.001); float g=gr*(1.-streu+2.*streu*h11(id*7.7)); float px=g*ke*res.y*.5/d; float coc=min(maxc,abs(blende*(d-fok)/d))*sk; float r=max(px,.55*sk)+coc; al=min(1.,(px*px+.05)/(r*r))*smoothstep(nah,nah*2.5,d); al*=smoothstep(0.,.12,.5-abs((p.z-w.z-mitte.z)/box.z)); lang=1.;
 vec2 s=c.xy/d, s0=(c0.w>.01)?c0.xy/c0.w:s; vec2 v=(s-s0)*res*.5; float l=min(length(v),260.*sk); vec2 e=l>.5?v/max(length(v),1e-4):vec2(1,0); lang=1.+l*.5/r; al/=pow(lang,.8); k=q*vec2(lang,1.); vec2 o=e*q.x*(r+l*.5)+vec2(-e.y,e.x)*q.y*r; gl_Position=vec4((s+o/(res*.5))*d,c.z,d); if(c.w<.01)gl_Position=vec4(9,9,9,1);}'''
_TF='''
in vec2 k; in float al; in vec3 wp; flat in float id_; in float lang; layout(location=0) out vec4 o0; uniform int art; uniform vec3 farbe; uniform float hell,dichte_,basis;
void main(){ vec2 e=vec2(max(0.,abs(k.x)-lang+1.),k.y); float r=length(e); if(art==2) r*=1.+.5*(vn(vec3(k*1.6,id_))-.5); if(r>1.) discard; float m=art==3?exp(-r*r*5.)*1.6:art==1?exp(-r*r*2.6)*smoothstep(1.,.55,r)*1.15:smoothstep(1.,art==0?.0:.45,r); float lk=abs(k.x)/max(lang,1.); m*=mix(1.,1.-lk*lk*lk,min(1.,(lang-1.)*.6)); vec3 L=art==3?farbe*hell*(.4+1.2*h11(id_*3.3+floor(t*9.))):farbe*(basis+min(licht(wp,normalize(ro-wp),.8),vec3(2.5)))*hell; float a=al*m*dichte_; o0=art==3?vec4(L*a,0.):vec4(L*a,a);}'''
_tq=ctx.buffer(np.float32([-1,-1,1,-1,-1,1,1,1]).tobytes()); _tv=None
def teilchen(n,box,mitte=None,vel=(0,0,0),gr=.01,streu=.6,farbe=(1,1,1),hell=1.,basis=.3,art=0,versch=1/60,wirbel=.0,fok=5.,blende=20.,maxc=40.,dichte=1.,saat=1.,nah=.05):
    """art 0 Staub, 1 Schnee, 2 Asche, 3 Glut/Funken; folgt der Kamera, wenn mitte None"""
    global _tv
    p=prog('teil',LIB+_TV,LIB+_TF)
    if _tv is None: _tv=ctx.vertex_array(p,[(_tq,'2f','q')])
    k=Z['_k']; m=np.array(mitte if mitte is not None else k.p+k.w*box[2]*.45,float); ctx.enable(mgl.BLEND); ctx.blend_func=BL_PRE
    setz(p,box=box,mitte=m,vel=vel,gr=gr,streu=streu,farbe=farbe,hell=hell,basis=basis,art=art,versch=versch,wirbel=wirbel,fok=fok,blende=blende,maxc=maxc,dichte_=dichte,saat=float(saat),nah=nah); _tv.render(mgl.TRIANGLE_STRIP,vertices=4,instances=n); ctx.blend_func=BL_ALPHA
# ---------- Nebel mit Lichtstrahlen (Raymarch durch die Szene) ----------
_NB='''
uniform sampler2D td; uniform vec4 nb; uniform vec3 nbf,wind; uniform float nbk,nbw,phase,nbt; const int N=%d;
%s
void main(){ vec3 rd=strahl(); float D=abs(texture(td,uv).r); float E=min(D,nbw); float d0=(ro.y>nbt&&rd.y<-1e-3)?min(E,(ro.y-nbt)/-rd.y):0.; E-=d0; float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+t*7.13); float T=1.; vec3 S=vec3(0); float a=0.;
 for(int i=0;i<N;i++){ float x=(float(i)+j)/float(N); float d=d0+E*x*x*.75+E*x*.25; float dt=E/float(N)*(1.5*x+.25); vec3 p=ro+rd*d; float r=dichte(p); if(r>1e-4){ float e=exp(-r*dt); S+=T*(1.-e)*streuung(p,rd); T*=e; if(T<.01)break; } }
 o0=vec4(S,T); o1=vec4(0); gl_FragDepth=0.; }'''
_NBstd='''float dichte(vec3 p){float h=exp(-max(0.,p.y-nb.y)*nb.z); if(h<.004)return 0.; return nb.x*h*mix(1.,smoothstep(.25,.85,fbm3(p*nb.w+wind*t))*2.,nbk);}'''
_NSstd='''vec3 streuung(vec3 p,vec3 rd){vec3 s=nbf;for(int i=0;i<nl;i++){if(lc[i].w>.5){float c=max(0.,dot(rd,-normalize(lp[i].xyz)));s+=lc[i].rgb*(.08+phase*pow(c,6.));}else{vec3 d=lp[i].xyz-p;float r=dot(d,d),R=lp[i].w*lp[i].w;s+=lc[i].rgb*R/(r+.02*R)*.10;}}return s;}'''
_up=Voll('nb_auf','uniform sampler2D tb; uniform vec2 hp; void main(){vec4 s=vec4(0);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)s+=texture(tb,uv+vec2(x,y)*hp*.9)*(x==0?2.:1.)*(y==0?2.:1.);o0=s/16.;}',False)
def nebel(z,dichte=.05,hoehe=0.,abfall=0.,korn=.5,wolke=.6,farbe=(.1,.12,.15),wind=(.05,0,.02),weit=60.,phase=1.,n=20,name='std',glsl_d=None,glsl_s=None,oben=1e9,**k):
    f=_P.get('V'+name)
    if f is None: f=_P['V'+name]=Voll('nebel_'+name,_NB%(n,(k.pop('glsl_u','')+(glsl_d or _NBstd)+'\n'+(glsl_s or _NSstd))))
    k.pop('glsl_u',None); ctx.disable(mgl.BLEND|mgl.DEPTH_TEST); _hf[0].use(); f([('td',z.d)],nb=(dichte,hoehe,abfall,korn),nbf=farbe,nbk=wolke,nbw=weit,wind=wind,phase=phase,nbt=oben,**k)
    z.f1.use(); ctx.enable(mgl.BLEND); ctx.blend_func=(mgl.ONE,mgl.SRC_ALPHA); _up([('tb',_h[0])],hp=(1/hw,1/hh)); ctx.blend_func=BL_ALPHA; ctx.enable(mgl.DEPTH_TEST); z.fb.use()
# ---------- Nachbearbeitung ----------
_mb=Voll('bewegung','''uniform sampler2D tc,td; uniform mat4 VP0; uniform float grenze;
void main(){ float d=texture(td,uv).r; vec4 c=texture(tc,uv); if(d<0.){o0=c;return;} vec2 q=(uv*2.-1.)*vec2(res.x/res.y,1.)/ke; vec3 rd=normalize(kw+kr*q.x+ku*q.y); vec4 a=VP0*vec4(ro+rd*min(d,900.),1.); vec2 v=(a.w>.01)?(a.xy/a.w*.5+.5)-uv:vec2(0); float l=length(v*res); if(l<.7){o0=c;return;} v*=min(1.,grenze/l); float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))-.5; vec4 s=vec4(0); for(int i=0;i<12;i++){vec2 w=uv+v*((float(i)+.5+j)/12.-.5)*1.; s+=texture(tc,clamp(w,.001,.999));} o0=s/12.; }''',False)
_dv=Voll('dof_vor','''uniform sampler2D tc,td; uniform float fok,blende,maxc; void main(){ vec2 e=.5/res; float d=1e9; for(int i=0;i<4;i++) d=min(d,abs(texture(td,uv+vec2(i&1,i>>1)*e-e*.5).r)); float c=clamp(blende*(d-fok)/max(d,.001),-maxc,maxc); o0=vec4(min(texture(tc,uv).rgb,vec3(60.)),c*sk); }''',False)
_df=Voll('dof','''uniform sampler2D tb; uniform float maxr,oval; void main(){ vec4 c=texture(tb,uv); float c0=abs(c.a); vec3 s=c.rgb; float g=1.; float j=6.2831*fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))); for(int i=0;i<52;i++){ float r=sqrt((float(i)+.5)/52.)*maxr; float a=float(i)*2.39996+j; vec4 q=texture(tb,uv+vec2(cos(a)*oval,sin(a))*r/res); float k=abs(q.a); if(q.a>c.a) k=min(k,c0*1.6); float m=smoothstep(r-2.*sk,r+2.*sk,k); s+=mix(s/g,q.rgb,m); g+=1.; } o0=vec4(s/g,c0); }''',False)
_dg=Voll('dof_glatt','uniform sampler2D tb; uniform vec2 hp; void main(){vec4 c=texture(tb,uv);vec3 s=c.rgb*2.;float g=2.;for(int i=0;i<8;i++){float a=float(i)*.7854;vec4 q=texture(tb,uv+vec2(cos(a),sin(a))*hp*min(2.2,1.+c.a*.08));s+=q.rgb;g+=1.;}o0=vec4(s/g,c.a);}',False)
_dm=Voll('dof_misch','uniform sampler2D tc,tb; void main(){vec4 b=texture(tb,uv);o0=vec4(mix(texture(tc,uv).rgb,b.rgb,smoothstep(.6*sk,2.4*sk,b.a)),1.);}',False)
_bd=Voll('bl_ab','uniform sampler2D tb; uniform vec2 hp; uniform float grenze; void main(){vec3 s=vec3(0);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)s+=min(texture(tb,uv+vec2(x,y)*hp).rgb,vec3(30.))*(x==0?2.:1.)*(y==0?2.:1.);s/=16.;if(grenze>0.){float y=max(s.r,max(s.g,s.b));s*=smoothstep(grenze*.5,grenze*2.,y);}o0=vec4(s,1);}',False)
_bu=Voll('bl_auf','uniform sampler2D tb,ta; uniform vec2 hp; uniform float rad; void main(){vec3 s=vec3(0);for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)s+=texture(tb,uv+vec2(x,y)*hp).rgb*(x==0?2.:1.)*(y==0?2.:1.);o0=vec4(s/16.*rad+texture(ta,uv).rgb,1);}',False)
_sr=Voll('strich','uniform sampler2D tb; uniform float hp; void main(){vec3 s=vec3(0);float g=0.;for(int i=-14;i<=14;i++){float w=exp(-abs(float(i))*.16);s+=max(texture(tb,uv+vec2(float(i)*hp,0)).rgb-1.2,0.)*w;g+=w;}o0=vec4(s/g,1);}',False)
_fi=Voll('film','''uniform sampler2D tc,tb,ts; uniform float scharf,belicht,kontrast,satt_,vig,korn,glanz,strich,ca,weiss,schwarz,bild_,halo; uniform vec3 schatten,lichter,weissf; uniform vec4 stoss; uniform vec2 wackel;
vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
void main(){ vec2 u=uv+wackel; if(stoss.w>0.){vec2 e=(u-stoss.xy)*vec2(1.,res.y/res.x);float r=length(e);u-=normalize(e+1e-5)*vec2(1.,res.x/res.y)*stoss.w*exp(-pow((r-stoss.z)*14.,2.));} vec2 e=u-.5; float r2=dot(e*vec2(1.,1.25),e*vec2(1.,1.25)); vec2 k=e*ca*(.3+3.*r2);
 vec3 c=vec3(texture(tc,u+k).r,texture(tc,u).g,texture(tc,u-k).b); if(scharf>0.){ vec2 p=1.25*sk/res,p2=3.2*sk/res; vec3 m1=(texture(tc,u+vec2(p.x,0)).rgb+texture(tc,u-vec2(p.x,0)).rgb+texture(tc,u+vec2(0,p.y)).rgb+texture(tc,u-vec2(0,p.y)).rgb)*.25, m2=(texture(tc,u+p2*.7).rgb+texture(tc,u-p2*.7).rgb+texture(tc,u+p2*vec2(.7,-.7)).rgb+texture(tc,u+p2*vec2(-.7,.7)).rgb)*.25; vec3 d=(c-m1)*.7+(c-m2)*.55; d=vec3(dot(d,vec3(.3,.59,.11))); c=max(c+clamp(d*scharf,-.38*c,.42*c+.01),0.); } vec3 b=texture(tb,u).rgb; c+=b*glanz; float bl=dot(b,vec3(.33)); c+=vec3(1.,.28,.08)*max(0.,bl-.05)*halo; c+=texture(ts,u).rgb*strich*vec3(.75,.88,1.15); c*=belicht; c*=1.-vig*smoothstep(.12,.95,r2*2.1); c=mix(c,weissf,weiss); c=aces(c*.85); float y=dot(c,vec3(.3,.59,.11)); c=mix(vec3(y),c,satt_); c=mix(c,c*c*(3.-2.*c),kontrast); c=pow(c,vec3(1./2.2)); y=dot(c,vec3(.3,.59,.11)); c*=mix(schatten,lichter,smoothstep(0.,.85,y)); c=mix(c,vec3(0),schwarz);
 vec2 g=gl_FragCoord.xy/sk/1.5; vec3 n=vec3(vn(vec3(g,bild_*7.31)),vn(vec3(g+41.,bild_*7.31)),vn(vec3(g+97.,bild_*7.31)))-.5; float n0=dot(n,vec3(.34)); c+=(mix(vec3(n0),n,.35))*korn*(.35+1.3*sqrt(max(y,0.))*(1.-.75*y)); o0=vec4(c,1); }''',False)
_fx=Voll('fxaa','''uniform sampler2D tb; void main(){ vec2 e=1./res; vec3 m=texture(tb,uv).rgb; const vec3 L=vec3(.3,.59,.11); float a=dot(texture(tb,uv+vec2(-1,-1)*e).rgb,L),b=dot(texture(tb,uv+vec2(1,-1)*e).rgb,L),c=dot(texture(tb,uv+vec2(-1,1)*e).rgb,L),d=dot(texture(tb,uv+vec2(1,1)*e).rgb,L),y=dot(m,L); float lo=min(y,min(min(a,b),min(c,d))),hi=max(y,max(max(a,b),max(c,d))); if(hi-lo<.05){o0=vec4(m,1);return;} vec2 r=vec2(-((a+b)-(c+d)),((a+c)-(b+d))); float q=max((a+b+c+d)*.03125,.0078); r=clamp(r/(min(abs(r.x),abs(r.y))+q),-8.,8.)*e; vec3 A=.5*(texture(tb,uv-r*.1667).rgb+texture(tb,uv+r*.1667).rgb),B=A*.5+.25*(texture(tb,uv-r*.5).rgb+texture(tb,uv+r*.5).rgb); float yb=dot(B,L); o0=vec4((yb<lo||yb>hi)?A:B,1); }''',False)
def linse(z,fok=5.,blende=18.,maxc=38.,oval=.86,mblur=1.,grenze=150.):
    """Bewegungsunschärfe und Schärfentiefe; danach können Teilchen in z.fz gezeichnet werden"""
    ctx.disable(mgl.BLEND|mgl.DEPTH_TEST); z.f2.use()
    if mblur>0: _mb([('tc',z.c),('td',z.d)],grenze=grenze*SK)
    else: _kop([('tb',z.c)])
    if blende>0:
        _hf[0].use(); _dv([('tc',z.c2),('td',z.d)],fok=fok,blende=blende,maxc=maxc); _hf[1].use(); _df([('tb',_h[0])],maxr=maxc*SK,oval=oval); _hf[2].use(); _dg([('tb',_h[1])],hp=(1/hw,1/hh)); z.f1.use(); _dm([('tc',z.c2),('tb',_h[2])]); z.c,z.c2=z.c,z.c2
        z.f2.use(); _kop([('tb',z.c)])
    z.fz.use(); ctx.enable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.fbo_depth=False; z.fz.depth_mask=False
_kop=Voll('kopie','uniform sampler2D tb; void main(){o0=texture(tb,uv);}',False)
STD=dict(scharf=0.,belicht=1.,kontrast=.45,satt_=.92,vig=.55,korn=.085,glanz=.10,strich=.10,ca=.0016,weiss=0.,schwarz=0.,halo=.05,schatten=(.96,1.,1.06),lichter=(1.03,1.,.95),weissf=(1,1,1),stoss=(0,0,0,0))
def film(z,i,schriften=(),**k):
    """Glanz, Farbe, Korn -> uint8 RGB. schriften: [(textur,x,y,breite,deck)] in Bildanteilen, y von oben"""
    k={**STD,**k}; ctx.disable(mgl.BLEND|mgl.DEPTH_TEST); q=z.c2; w,h=BW,BH
    for n in range(6): _bf[n].use(); _bd([('tb',q)],hp=(1/w,1/h),grenze=.0 if n else .55); q=_b[n]; w,h=q.size
    q=_b[5]
    for n in range(4,-1,-1): _b2f[n].use(); _bu([('tb',q),('ta',_b[n])],hp=(1/q.size[0],1/q.size[1]),rad=.92); q=_b2[n]
    if k['strich']>0: _sf[0].use(); _sr([('tb',_b[2])],hp=1.2/(BW>>3)); _sf[1].use(); _sr2([('tb',_st[0])],hp=5./(BW>>3))
    x=wack(i/FPS*2.2,7)*.00045; _af.use(); _fi([('tc',z.c2),('tb',_b2[0]),('ts',_st[1])],bild_=float(i%997),wackel=(x[0],x[1]),**k); _lf.use(); _fx([('tb',_aus)])
    for (tx_,x,y,b,d,*r) in schriften:
        if d<=.003: continue
        ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA; a=tx_.extra; hq=b*W/H/a; _tp([('tb',tx_)],ort=(x-b/2,1-y-hq/2,b,hq),deck=d,unsch=r[0] if r else 0.); ctx.disable(mgl.BLEND)
    return np.frombuffer(_lf.read(components=3,alignment=1),'u1').reshape(BH,BW,3)[::-1]
_sr2=Voll('strich2','uniform sampler2D tb; uniform float hp; void main(){vec3 s=vec3(0);float g=0.;for(int i=-10;i<=10;i++){float w=exp(-abs(float(i))*.2);s+=texture(tb,uv+vec2(float(i)*hp,0)).rgb*w;g+=w;}o0=vec4(s/g,1);}',False)
_tp=Voll('text','''uniform sampler2D tb; uniform vec4 ort; uniform float deck,unsch; void main(){ vec2 q=(uv-ort.xy)/ort.zw; q.y=1.-q.y; vec2 px=1./vec2(textureSize(tb,0)); float a=0.,s=0.; float r=1.+unsch; for(int i=0;i<16;i++){float w=float(i)*2.39996,e=sqrt((float(i)+.5)/16.);vec2 o=vec2(cos(w),sin(w))*e; vec2 k=q+o*px*unsch*3.; if(all(greaterThan(k,vec2(0)))&&all(lessThan(k,vec2(1))))a+=texture(tb,k).a; k=q+o*px*(22.+unsch*4.)+px*vec2(0,-3); if(all(greaterThan(k,vec2(0)))&&all(lessThan(k,vec2(1))))s+=textureLod(tb,k,2.).a;} a/=16.; s/=16.; float d=max(a,s*.55)*deck; if(d<.004)discard; o0=vec4(vec3(.965)*a/max(max(a,s*.55),1e-3),d); }''',False)
def mische(z,y,k):
    """zwei fertige Szenen (nach linse) überblenden; k = Zahl oder GLSL-Maske über mischmaske()"""
    ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA; z.f2.use(); _mi([('tb',y.c2)],k=k); ctx.disable(mgl.BLEND)
_mi=Voll('misch','uniform sampler2D tb; uniform float k; void main(){o0=vec4(texture(tb,uv).rgb,k);}',False)
