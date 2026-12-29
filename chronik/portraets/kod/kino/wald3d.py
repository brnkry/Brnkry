"""3D-Wald: Stämme, Kronen aus Blattkarten, Fichten; alles instanziert. Meter"""
from motor import *; from tiger import SCHATT
from umwelt import KEINSCH
_TVx='''
in vec3 pos,nor; in vec2 tx; in vec4 ba,bb; uniform float b_y; out vec3 wp,N; out vec2 u; out float dd; flat out vec4 art; void main(){ float a=ba.w; mat2 r=mat2(cos(a),-sin(a),sin(a),cos(a)); vec3 p=pos; float H_=bb.y; p.xy*=1.; vec3 q=vec3(p.x*bb.x,p.z*H_,p.y*bb.x); q.xz*=1.+.55*exp(-p.z*H_*2.6); q.x+=sin(p.z*3.+a*5.)*.10*bb.x*H_*.12+bb.z*p.z*H_; q.z+=bb.w*p.z*H_; q.xz=r*q.xz; wp=q+vec3(ba.x,b_y+ba.y,ba.z); vec3 n=vec3(nor.x,0.,nor.y); n.xz=r*n.xz; N=n; u=vec2(tx.x*6.2832+a,p.z*H_); dd=length(wp-ro); art=vec4(h11(a*91.),bb.x,ba.w,fract(a*7.)); gl_Position=VP*vec4(wp,1.); }'''
_TFx='''
in vec3 wp,N; in vec2 u; in float dd; flat in vec4 art; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform float basis,birke,schwarz; %s
void main(){ vec3 n=normalize(N); float v=u.x; vec2 c=vec2(cos(v),sin(v)); vec3 al; if(art.x<birke){ float r=smoothstep(.60,.72,vn(vec3(c*2.6,wp.y*14.))*.7+.3*vn(vec3(c*9.,wp.y*30.))); float g=smoothstep(.58,.75,vn(vec3(c*1.6,wp.y*2.1+art.z*9.))); al=mix(vec3(.50,.47,.41)*(.65+.5*vn(vec3(c*22.,wp.y*60.))),vec3(.035,.030,.027),max(r*.9,g)); } else { float r=vn(vec3(c*7.,wp.y*3.4+vn(vec3(c*2.,wp.y))*2.)); float r2=vn(vec3(c*19.,wp.y*9.)); al=mix(vec3(.16,.115,.085),vec3(.24,.13,.075),smoothstep(3.,9.,wp.y))*(.25+.9*r+.35*r2); n=normalize(n+vec3(-c.y,0,c.x)*(r-.5)*1.4+vec3(0,r2-.5,0)*.5); }
 al*=mix(vec3(1),vec3(.75,.95,.55),smoothstep(1.2,.0,wp.y)*.7); float s=schatt(wp+n*.03); vec3 L=vec3(0); for(int i=0;i<nl;i++){ vec3 d;float a=1.;if(lc[i].w>.5)d=-normalize(lp[i].xyz);else{d=lp[i].xyz-wp;float r=dot(d,d),R=lp[i].w*lp[i].w;a=R/(r+.03*R);d/=sqrt(r);} L+=lc[i].rgb*a*(i==0?s:1.)*max(0.,(dot(n,d)+.12)/1.12); } o0=vec4(al*(basis*(.6+.4*n.y)+L)*(1.-schwarz),1); o1=vec4(dd,0,0,1); }'''
_LVx='''
in vec2 q; in vec4 ba,bb; uniform float gr,wind_; uniform float b_y; out vec2 k; out vec3 wp,mi; out float dd; flat out vec4 h; void main(){ vec3 c=ba.xyz+vec3(0,b_y,0); float id=ba.w; h=vec4(h11(id*1.3),h11(id*2.9+1.),h11(id*4.7+2.),bb.w); c.x+=sin(t*1.1+c.y*.6+id)*.05*wind_*(1.+.25*c.y); c.y+=sin(t*1.7+id*2.)*.03*wind_; float a=h.x*6.28+sin(t*2.1+id)*.10*wind_; vec3 z=normalize(ro-c); vec3 r=normalize(cross(vec3(0,1,0),z)+vec3(1e-4)),o=cross(z,r); r=normalize(r+z*(h.y-.5)*1.3); o=normalize(o+z*(h.z-.5)*1.3); vec2 e=mat2(cos(a),-sin(a),sin(a),cos(a))*q; float g=gr*(.6+.8*h.z)*bb.w; vec3 p=c+(r*e.x+o*e.y)*g; k=q; wp=p; mi=normalize(c-vec3(bb.x,bb.y,bb.z)+vec3(0,.3,0)); dd=length(p-ro); gl_Position=VP*vec4(p,1.); }'''
_LFx='''
in vec2 k; in vec3 wp,mi; in float dd; flat in vec4 h; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform vec3 blatt1,blatt2; uniform float basis,durch,nadel,schwarz,nah_; %s
void main(){ float d=1.; float hell=1.; if(nadel<.5){ vec2 g=k*2.6; vec2 i=floor(g),f=fract(g)-.5; for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 o=vec2(x,y); vec2 c=i+o; float r=h21(c+h.xy*57.); float r2=h21(c+h.yz*31.+9.); vec2 p=f-o-(vec2(r,r2)-.5)*.7; if(length((c+.5)/2.6)>.86) continue; float a=r*6.28; p=mat2(cos(a),-sin(a),sin(a),cos(a))*p; p*=vec2(1.,1.9); float e=length(p)-.40*(.6+.6*r2); if(e<d){ d=e; hell=.55+.8*r2-.35*smoothstep(.06,.0,abs(p.y)); } } } else { vec2 g=k; float a=abs(g.x); float w=(1.-(g.y*.5+.5))*.72+.05; float s=abs(fract(g.y*3.2+a*1.2)-.5); d=max(a-w,s*.9-.30-.12*h.x+a*.18); d+=(vn(vec2(g.x*22.,g.y*30.)+h.xy*9.)-.42)*.24; hell=.55+.7*vn(g*7.+h.xy*30.); }
 if(d>0.||dd<nah_*(.75+.5*h.x)) discard; vec3 al=mix(blatt1,blatt2,h.y)*hell; vec3 V=normalize(ro-wp); vec3 n=normalize(mi*.8+V*.35); float s=schatt(wp); vec3 L=vec3(0); for(int i=0;i<nl;i++){ vec3 e;float a=1.;if(lc[i].w>.5)e=-normalize(lp[i].xyz);else{e=lp[i].xyz-wp;float r=dot(e,e),R=lp[i].w*lp[i].w;a=R/(r+.03*R);e/=sqrt(r);} float q=a*(i==0?s:1.); L+=lc[i].rgb*q*(max(0.,(dot(n,e)+.25)/1.25)*.7+durch*pow(max(0.,dot(-V,e)),3.)*vec3(1.1,1.2,.45)); } o0=vec4(al*(basis*(.55+.45*n.y)+L)*(1.-schwarz),1); o1=vec4(dd,0,0,1); }'''
class Wald:
    """orte: [(x,z,r,h,art)] art 0 Kiefer/Birke mit Laubkrone, 1 Fichte"""
    def __init__(s,orte,blaetter=90,saat=1,krone=(.55,.42),gross=.55):
        g=np.random.default_rng(saat); O=np.array(orte,float); n=len(O); a=g.random(n)*6.28; I=np.zeros((n,8),'f4'); I[:,0]=O[:,0]; I[:,2]=O[:,1]; I[:,3]=a; I[:,4]=O[:,2]; I[:,5]=O[:,3]; I[:,6:8]=(g.random((n,2))-.5)*.05; s.n=n; s.O=O
        pr=[(z,1-.62*z) for z in np.linspace(0,1,14)]; v,i=drehkoerper(pr,14); L=[]; F=[]
        for k,(x,z,r,h,art) in enumerate(O):
            lx,lz=(I[k,6:8]*h); c_,s_=math.cos(a[k]),math.sin(a[k]); lx,lz=c_*lx-s_*lz,s_*lx+c_*lz
            if art<.5:
                m=int(blaetter); d=g.normal(size=(m,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); q=g.random(m)**.38; R=np.array([h*.17,h*krone[1]*.5,h*.17]); P=d*q[:,None]*R+np.array([x+lx*.8,h*(1-krone[1]*.42),z+lz*.8]); cl=g.random((7,3))-.5; P+=(cl[g.integers(0,7,m)]*np.array([h*.16,h*.10,h*.16])); L.append(np.hstack([P,g.random((m,1))*900,np.tile([x+lx*.8,h*(1-krone[1]*.5),z+lz*.8],(m,1)),np.full((m,1),gross*(.7+h*.025))]))
            else:
                m=int(blaetter*1.5); y=g.random(m)**.85; w=g.random(m)*6.28; rr=(1-y)*h*.20+.12; q=.35+.65*g.random(m)**.5; P=np.stack([x+np.cos(w)*rr*q,h*(.10+.90*y),z+np.sin(w)*rr*q],1); F.append(np.hstack([P,g.random((m,1))*900,np.stack([np.full(m,x),P[:,1]-.4,np.full(m,z)],1),((1-y)*.8+.35)[:,None]*np.full((m,1),.92)]))
        s.vb=(ctx.buffer(v.tobytes()),ctx.buffer(i.astype('u4').tobytes()),ctx.buffer(I.tobytes())); s.L=np.vstack(L).astype('f4') if L else None; s.F=np.vstack(F).astype('f4') if F else None; s.lb=ctx.buffer(s.L.tobytes()) if L else None; s.fb=ctx.buffer(s.F.tobytes()) if F else None; s.q=ctx.buffer(np.float32([-1,-1,1,-1,-1,1,1,1]).tobytes()); s.c={}
    def __call__(s,y=0.,basis=.3,birke=.35,wind=1.,blatt1=(.045,.075,.020),blatt2=(.10,.13,.035),nadel1=(.020,.040,.020),nadel2=(.040,.065,.028),durch=1.,sch=None,schwarz=0.,laub=True,nah=2.2):
        nm='_s' if sch else ''
        if nm not in s.c:
            S=sch[0] if sch else KEINSCH; p=prog('baum'+nm,LIB+_TVx,LIB+_TFx%S); q=prog('laub'+nm,LIB+_LVx,LIB+_LFx%S); s.c[nm]=(p,q,ctx.vertex_array(p,[(s.vb[0],'3f 3f 2f','pos','nor','tx'),(s.vb[2],'4f 4f/i','ba','bb')],index_buffer=s.vb[1],index_element_size=4),[ctx.vertex_array(q,[(s.q,'2f','q'),(b,'4f 4f/i','ba','bb')]) if b else None for b in (s.lb,s.fb)])
        p,q,v,l=s.c[nm]; k=sch[1] if sch else {}; setz(p,b_y=y,basis=basis,birke=birke,schwarz=schwarz,**k); v.render(instances=s.n)
        if not laub: return
        for j,vv in enumerate(l):
            if vv: setz(q,b_y=y,basis=basis,gr=1.,wind_=wind,blatt1=nadel1 if j else blatt1,blatt2=nadel2 if j else blatt2,durch=durch*(.45 if j else 1.),nadel=float(j),schwarz=schwarz,nah_=nah*(2.2 if j else 1.),**k); vv.render(mgl.TRIANGLE_STRIP,vertices=4,instances=len(s.F if j else s.L))
def streuen(n,feld,frei=None,saat=1,r=(.10,.24),h=(11,19),fichte=.3,abstand=1.3):
    """zufällige Baumorte in feld=(x0,x1,z0,z1); frei(x,z)->True hält Platz frei"""
    g=np.random.default_rng(saat); O=[]
    for _ in range(n*30):
        if len(O)>=n: break
        x=g.uniform(feld[0],feld[1]); z=g.uniform(feld[2],feld[3])
        if frei and frei(x,z): continue
        if any((x-a[0])**2+(z-a[1])**2<abstand**2 for a in O[-400:]): continue
        u=g.random(); O.append((x,z,r[0]+(r[1]-r[0])*u,h[0]+(h[1]-h[0])*(.4*u+.6*g.random()),float(g.random()<fichte)))
    return O
