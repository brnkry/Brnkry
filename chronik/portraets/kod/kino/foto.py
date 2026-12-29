"""Echte Fotos als begehbare Räume: Ebenen aus bau.py, lebende Flächen (Rauch, Wolken, Gras), drehende Räder, laufende Ketten.
F=Foto('name'); F.blick(x,y,b,pos) -> Kamera; F(...) zeichnet; Fotopunkte immer 0..1 im Originalfoto."""
from motor import *
_BV='''
in vec2 g; uniform sampler2D tq; uniform mat4 M; uniform vec2 weit; uniform float vor; uniform vec4 feld; out vec2 u,k; out vec3 wp; out float dd;
void main(){ u=feld.xy+g*feld.zw; k=g; float q=textureLod(tq,g,0.).r; vec3 p=vec3((u.x*2.-1.)*weit.x,(1.-2.*u.y)*weit.y,-1.)/max(q,.012); vec4 w=M*vec4(p,1.); wp=w.xyz; gl_Position=VP*w; dd=length(wp-ro); if(vor>0.&&gl_Position.w>.05){ vec4 c=VP*vec4(mix(w.xyz,ro,vor),1.); gl_Position.z=c.z/c.w*gl_Position.w; } }'''
_BF='''
in vec2 u,k; in vec3 wp; in float dd; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform vec4 feld; uniform sampler2D tc,tn,tf; uniform mat4 M; uniform float basis,sil,deck,blatt,gam,klar,vorz,flt,kph,hatf,rph,rhell,heb; uniform vec3 ton,silf; uniform int nr; uniform vec4 rad[10]; uniform vec4 kreis; uniform float krw; uniform vec4 fern;
vec4 hol(vec2 v){ vec4 c=texture(tc,v);
 for(int i=0;i<nr;i++){ vec2 q=(v-rad[i].xy)/rad[i].zw; float r=length(q); if(r<1.){ vec3 s=vec3(0); float L=log2(max(8.,rad[i].z*float(textureSize(tc,0).x)*.55)); for(int k=0;k<4;k++){ float a=rph+krw*(float(k)-1.5)*.25; vec2 z=mat2(cos(a),sin(a),-sin(a),cos(a))*q; s+=texture(tc,rad[i].xy+z*rad[i].zw).rgb/(textureLod(tc,rad[i].xy+z*rad[i].zw,L).rgb+.02); } vec3 d=s*.25*(textureLod(tc,v,L).rgb+.02); c.rgb=mix(c.rgb,min(d,vec3(1.)),smoothstep(1.,.9,r)); } }
 if(hatf<.5) return c; vec4 F=texture(tf,v); if(F.a<.004) return c; F.rg/=feld.zw;
 if(F.b>.5){ vec4 a=texture(tc,v-F.rg*fract(kph)); return vec4(mix(c.rgb,a.rgb,F.a),c.a); }
 float a=fract(flt),b=fract(flt+.5),w=abs(2.*a-1.); vec4 A=texture(tc,v-F.rg*(a-.5)),B=texture(tc,v-F.rg*(b-.5)); vec4 m=mix(A,B,w); return vec4(mix(c.rgb,m.rgb,F.a),mix(c.a,m.a,F.a)); }
void main(){ vec2 v=k; vec4 n=texture(tn,v); if(blatt>0.) v+=(vec2(vn(vec3(u*vec2(46.,38.),t*1.4)),vn(vec3(u*vec2(46.,38.)+9.,t*1.2)))-.5)*blatt*n.a;
 vec4 c=hol(v); float a=c.a*deck; if(kreis.w>0.) a*=smoothstep(kreis.z,kreis.z+kreis.w,length((u-kreis.xy)*vec2(1.,1.))); if(a<.012) discard; vec3 alb=pow(c.rgb,vec3(2.2*gam)); float y=dot(alb,vec3(.3,.59,.11)); alb=mix(vec3(y),alb,klar)+heb; vec3 N=normalize(mat3(M)*(n.xyz*2.-1.)); vec3 f=alb*(basis*ton+licht(wp,N,.22)*rhell); f=mix(f,silf,sil); if(fern.z>0.) f=mix(f,vec3(fern.w),fern.z*smoothstep(fern.x,fern.y,dd)); o0=vec4(f,a); o1=vec4(dd*vorz,0,0,a);}'''
_HF='''uniform sampler2D tc; uniform mat4 Mi; uniform vec2 weit; uniform vec4 feld; uniform float basis,klar,gam,lod; uniform vec3 ton; void main(){ vec3 rd=strahl(); vec3 d=(Mi*vec4(rd,0.)).xyz; float z=max(-d.z,1e-3); vec2 u=vec2(d.x/z/weit.x*.5+.5,.5-.5*d.y/z/weit.y); u=(u-feld.xy)/feld.zw; u=1.-abs(1.-mod(u,2.)); vec3 c=pow(textureLod(tc,u,lod).rgb,vec3(2.2*gam)); float y=dot(c,vec3(.3,.59,.11)); c=mix(vec3(y),c,klar)*ton*basis; o0=vec4(c,1); o1=vec4(120.,0,0,1); gl_FragDepth=.99996; }'''
class Foto:
    L={}
    def __new__(c,n):
        if n in c.L: s=c.L.pop(n); c.L[n]=s; return s
        s=object.__new__(c); a=np.load(f'{VOR}/{n}.npz',allow_pickle=False); s.name=n; s.w,s.h,s.Lx,s.O,s.W2,s.H2=[float(v) for v in a['masse']]; s.fov=float(a['fov']); s.namen=[str(x) for x in a['namen']]; s.E=[]; s.Q=[]; s.F={}
        for k,nm in enumerate(s.namen):
            q=a[f'q{k}'].astype('f4'); f=a[f'feld{k}'] if f'feld{k}' in a else (0,0,1,1); s.E.append((textur(a[f'c{k}']),textur(q,False),textur(a[f'n{k}'],False),tuple(float(x) for x in f))); s.Q.append((q,f)); 
            if f'f{k}' in a: s.F[k]=textur(a[f'f{k}'].astype('f4'),False)
        s.ax=math.tan(math.radians(s.fov)/2); s.ay=s.ax*s.H2/s.W2; s.av=s.ay*s.h/s.H2; s.p=prog('foto',LIB+_BV,LIB+_BF); vb,ib=gitter(200,150); s.v=ctx.vertex_array(s.p,[(vb,'2f','g')],index_buffer=ib,index_element_size=4); c.L[n]=s
        while len(c.L)>4: c.L.pop(next(iter(c.L)))
        return s
    def uv(s,x,y): return (x*s.w+s.Lx)/s.W2,(y*s.h+s.O)/s.H2
    def q(s,x,y,e='hg'):
        k=s.namen.index(e) if isinstance(e,str) else e; u,v=s.uv(x,y); Q,g=s.Q[k]; u,v=(u-g[0])/g[2],(v-g[1])/g[3]; return float(Q[int(clamp(v,0,.999)*Q.shape[0]),int(clamp(u,0,.999)*Q.shape[1])])
    def ort(s,x,y,e='hg',q=None):
        """Fotopunkt -> Raumpunkt (q: Kehrtiefe erzwingen)"""
        u,v=s.uv(x,y); return np.array([(u*2-1)*s.ax,(1-2*v)*s.ay,-1.])/(q or s.q(x,y,e))
    def blick(s,x,y,b=1.,pos=(0,0,0),e='hg',roll=0.,q=None,fov=None):
        """Kamera: Fotopunkt (x,y) in Bildmitte, b = sichtbarer Anteil der Fotohöhe (vom Aufnahmepunkt aus), pos = Kameraversatz"""
        f=fov or 2*math.degrees(math.atan(b*s.av)); return Kam(pos,s.ort(x,y,e,q),f,roll)
    def hinten(s,M=None,hell=1.,ton=(1,1,1),klar=1.,gam=1.,lod=2.5):
        global _hin
        if '_hin' not in globals(): _hin=Voll('foto_hinten',_HF)
        ctx.disable(mgl.BLEND); R=np.eye(4); q=(np.eye(4) if M is None else M)[:3,:3]; R[:3,:3]=np.linalg.inv(q/np.linalg.norm(q[:,0])); _hin([('tc',s.E[0][0])],Mi=R,weit=(s.ax,s.ay),feld=s.E[0][3],basis=hell,ton=ton,klar=klar,gam=gam,lod=lod); ctx.enable(mgl.BLEND)
    def __call__(s,M=None,hell=1.,ton=(1,1,1),klar=1.,gam=1.,blatt=0.,fl=0.,kph=0.,rad=(),rph=0.,krw=0.,eb={},nur=None,ohne=(),deck=1.,sil=0.,silf=(0,0,0),licht=1.,vorz=1.,heb=0.,vor=.05,kreis=(0,0,0,0),fern=(0,1,0,0)):
        """eb: je Ebene {'name':dict(je=(x,y,z)|M=4x4, hell=, ton=, klar=, sil=, silf=, deck=, rph=, kph=, gam=, licht=)}"""
        M0=np.eye(4) if M is None else np.array(M,float); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA
        for k,(c,q,n,f) in enumerate(s.E):
            nm=s.namen[k]
            if (nur is not None and nm not in nur) or nm in ohne: continue
            d=dict(hell=hell,ton=ton,klar=klar,gam=gam,sil=sil,silf=silf,deck=deck,rph=rph,kph=kph,licht=licht,heb=heb,blatt=blatt,fl=fl); d.update(eb.get(nm,{})); N=M0
            if 'M' in d: N=M0@d['M']
            if 'je' in d: N=np.array(N); N[:3,3]+=d['je']
            c.use(0); q.use(1); n.use(2); R=[((s.uv(x,y)[0]-f[0])/f[2],(s.uv(x,y)[1]-f[1])/f[3],rx*s.w/s.W2/f[2],ry*s.h/s.H2/f[3]) for e,x,y,rx,ry in rad if e==nm]; F=s.F.get(k)
            if F: F.use(3)
            setz(s.p,M=N,weit=(s.ax,s.ay),feld=f,vor=vor*min(1,k)+.004*k if vor else 0.,tc=0,tq=1,tn=2,tf=3 if F else 2,hatf=1. if F else 0.,basis=d['hell'],ton=d['ton'],klar=d['klar'],gam=d['gam'],sil=d['sil'],silf=d['silf'],deck=d['deck'],blatt=d['blatt'],flt=d['fl'],kph=d['kph'],rph=d['rph'],krw=krw,nr=len(R),rhell=d['licht'],vorz=vorz,heb=d['heb'],kreis=kreis,fern=d.get('fern',fern),**({'rad':R} if R else {}))
            s.v.render()
# ---------- Tafeln und Übergänge ----------
_TAV='''
in vec2 g; uniform vec3 e0,e1,e2,e3; uniform float vor; out vec2 u; out float dd; void main(){ u=g; vec3 p=mix(mix(e0,e1,g.x),mix(e3,e2,g.x),g.y); gl_Position=VP*vec4(p,1.); dd=length(p-ro); if(vor>0.&&gl_Position.w>.05){ vec4 c=VP*vec4(mix(p,ro,vor),1.); gl_Position.z=c.z/c.w*gl_Position.w; } }'''
_TAF='''
in vec2 u; in float dd; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform sampler2D tb; uniform vec4 aus; uniform float deck,hell,lin_,saum; void main(){ vec2 v=aus.xy+u*aus.zw; vec4 c=texture(tb,vec2(v.x,lin_>.5?1.-v.y:v.y)); vec2 e=min(u,1.-u); float a=deck*(saum>0.?smoothstep(0.,saum,min(e.x,e.y)):1.)*(lin_>.5?1.:c.a); o0=vec4((lin_>.5?c.rgb:pow(c.rgb,vec3(2.2)))*hell,a); o1=vec4(dd,0,0,a);}'''
def tafel(tx,P,deck=1.,hell=1.,aus=(0,0,1,1),lin_=True,saum=0.,vor=0.):
    """Bild (z.B. eine andere, laufende Szene) auf ein Viereck im Raum legen; P = 4 Ecken: lo, ro, ru, lu"""
    p=prog('tafel',LIB+_TAV,LIB+_TAF); vb,ib=gitter(8,8); v=ctx.vertex_array(p,[(vb,'2f','g')],index_buffer=ib,index_element_size=4); tx.use(0); setz(p,tb=0,e0=tuple(P[0]),e1=tuple(P[1]),e2=tuple(P[2]),e3=tuple(P[3]),deck=deck,hell=hell,aus=aus,lin_=1. if lin_ else 0.,saum=saum,vor=vor); v.render()
_RW=Voll('rauchwisch','''uniform sampler2D tb; uniform float pk,korn; uniform vec2 zug,mitte; uniform vec3 rf; uniform float art; void main(){ vec2 q=(uv-.5)*vec2(res.x/res.y,1.); float n=fbm(vec3(q*korn+zug*t,t*.5))*.62+fbm(vec3(q*korn*2.7+zug*t*1.7,t*.8+7.))*.38; float g=art<.5?length(q-(mitte-.5)*vec2(res.x/res.y,1.))*.9:art<1.5?uv.y:art<2.5?uv.x:1.-uv.x; float s=pk*2.15-.45; float m=smoothstep(s-.42,s-.12,g*.62+n*.62); float r=1.-smoothstep(s+.10,s+.40,g*.62+n*.62); vec3 B=texture(tb,uv).rgb; float a=max(r,1.-m); vec3 c=mix(rf*(.55+.9*n),B,1.-m); o0=vec4(c,a*step(.0001,pk)); }''',False)
def rauchwisch(z,y,p,farbe=(.32,.30,.28),korn=2.2,zug=(.12,.05),mitte=(.5,.5),art=0):
    """Szene y erscheint durch ziehenden Rauch (p 0..1); art 0 von der Mitte, 1 von unten, 2 von links, 3 von rechts"""
    ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA; z.f2.use(); _RW([('tb',y.c2)],pk=p,rf=farbe,korn=korn,zug=zug,mitte=mitte,art=float(art)); ctx.disable(mgl.BLEND)
_KW=Voll('kante','uniform sampler2D tb; uniform vec4 l; uniform float weich; void main(){ float d=dot(uv-l.xy,l.zw); o0=vec4(texture(tb,uv).rgb,smoothstep(-weich,weich,d)); }',False)
def kante(z,y,x0,y0,nx,ny,weich=.01):
    """Szene y auf der Seite der Linie durch (x0,y0) mit Normale (nx,ny); Bildanteile, y von unten"""
    ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA; z.f2.use(); _KW([('tb',y.c2)],l=(x0,y0,nx,ny),weich=weich); ctx.disable(mgl.BLEND)
_IR=Voll('iris','uniform sampler2D tb; uniform vec4 k; uniform float weich,dunkel,zack,skl,hell; void main(){ vec2 q=(uv-k.xy)*vec2(res.x/res.y,1.); float r=length(q*vec2(1.,k.w)); if(zack>0.){ float w=atan(q.y,q.x); r*=1.+zack*((vn(vec2(cos(w),sin(w))*2.3+5.)-.5)*1.1+(vn(vec2(cos(w),sin(w))*7.+9.)-.5)*.5); } float a=1.-smoothstep(k.z-weich,k.z,r); vec3 c=texture(tb,(uv-k.xy)/skl+.5+(k.xy-.5)*step(.999,skl)).rgb*hell*(1.-dunkel*smoothstep(k.z*.55,k.z,r)); o0=vec4(c,a); }',False)
def iris(z,y,x,yy,r,weich=.02,dunkel=.6,quet=1.,zack=0.,sk=1.,hell=1.):
    """Szene y in einer (gezackten) Öffnung um (x,yy); r in Bildhöhen; sk<1: die Szene liegt kleiner hinter dem Loch"""
    ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA; z.f2.use(); _IR([('tb',y.c2)],k=(x,yy,r,quet),weich=weich,dunkel=dunkel,zack=zack,skl=sk,hell=hell); ctx.disable(mgl.BLEND)
_GL=Voll('fernglas','uniform vec4 k; uniform float ab,weich; void main(){ vec2 q=(uv-k.xy)*vec2(res.x/res.y,1.); float d=min(length(q-vec2(ab,0)),length(q+vec2(ab,0)))-k.z; float a=smoothstep(-weich,weich*.4,d); float s=smoothstep(-k.z*.55,0.,d); o0=vec4(vec3(.004),max(a,s*.62)*k.w); }',False)
def fernglas(z,x,y,r,ab=.12,weich=.02,deck=1.):
    """Blick durchs Fernglas: zwei verschmolzene Kreise"""
    ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA; z.f2.use(); _GL(k=(x,y,r,deck),ab=ab,weich=weich); ctx.disable(mgl.BLEND)
def fertig(z,**k): linse(z,**k); return z
def ueber(z):
    """nach linse(): weitere Dinge ohne Tiefentest über die fertige Szene zeichnen"""
    z.f2.use(); ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA
