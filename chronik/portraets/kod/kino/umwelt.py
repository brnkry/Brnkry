"""Umgebung: Bildrand weiterführen, Gras, Baumstamm, Rauchwand, Waldlicht"""
from motor import *
_HI=Voll('hinten','''uniform sampler2D tc; uniform mat4 Mi; uniform vec2 weit; uniform float dunkel,basis,tiefe; uniform vec3 ton,oben,unten; uniform vec2 om; void main(){ vec3 rd=strahl(); vec3 d=(Mi*vec4(rd,0.)).xyz; float z=max(-d.z,1e-3); vec2 u=vec2(d.x/z/weit.x*.5+.5,.5-.5*d.y/z/weit.y); vec2 k=clamp(u,.035,.965); float a=length((u-k)*vec2(1.6,1.)); vec2 n=(vec2(fbm(u*5.),fbm(u*5.+9.))-.5)*min(a*1.4,.30); vec3 c=pow(textureLod(tc,clamp(k+n,.03,.97),4.6+min(3.,a*12.)).rgb,vec3(2.2))*ton*basis; c*=mix(1.,dunkel,smoothstep(0.,.55,a)); c=mix(c,oben,om.x*smoothstep(.02,.45,-u.y+.03)); c=mix(c,unten,om.y*smoothstep(.0,.40,u.y-.97)); o0=vec4(c,1); o1=vec4(tiefe,0,0,1); gl_FragDepth=.99995; }''')
def hinten(K,M,basis=1.,ton=(1,1,1),dunkel=.35,oben=(0,0,0),unten=(0,0,0),om=(0,0),tiefe=300.):
    ax=math.tan(math.radians(K.fov)/2); R=np.eye(4); q=M[:3,:3]; R[:3,:3]=np.linalg.inv(q/np.linalg.norm(q[:,0])); _HI([('tc',K.E[0][0])],Mi=R,weit=(ax,ax*K.h/K.w),basis=basis,ton=ton,dunkel=dunkel,oben=oben,unten=unten,om=om,tiefe=tiefe)
_GV='''
in vec2 b; uniform vec4 feld; uniform float hoch,breit,boden,wind_,saat,frei; out float y_; out vec3 wp; out vec3 h_; out float dd;
void main(){ float id=float(gl_InstanceID)+saat*977.; vec3 h=vec3(h11(id*1.3+.1),h11(id*2.7+3.),h11(id*4.1+9.)); vec3 r=vec3(mix(feld.x,feld.y,h.x),boden,mix(feld.z,feld.w,h.y)); if(abs(r.x-ro.x)<frei) r.x+=sign(r.x-ro.x)*frei; float L=hoch*(.45+.9*h.z*h.z); float a=6.2832*h11(id*6.1); float k=.25+.65*h11(id*8.3); float y=b.y; float w=(sin(t*1.6+r.x*1.7+r.z*.9)+.6*sin(t*3.9+id))*.09*wind_; vec3 p=r+vec3(cos(a),0.,sin(a))*L*k*y*y; p.x+=w*L*y*y*2.; p.y+=L*y*(1.-.22*k*y); vec3 s=normalize(cross(vec3(0,1,0),p-ro)); p+=s*b.x*breit*(.55+.9*h11(id*3.9))*(1.-pow(y,1.6)); y_=y; wp=p; h_=h; dd=length(p-ro); gl_Position=VP*vec4(p,1.); }'''
_GF='''
in float y_; in vec3 wp,h_; in float dd; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform vec3 fuss,spitze,durch; uniform float basis; void main(){ vec3 a=mix(fuss,spitze,y_*y_)*(.6+.8*h_.x); vec3 V=normalize(wp-ro); vec3 L=licht(wp,vec3(0,1,0),.6)*.6; vec3 g=vec3(0); for(int i=0;i<nl;i++){vec3 d=lc[i].w>.5?-normalize(lp[i].xyz):normalize(lp[i].xyz-wp); float at=1.; if(lc[i].w<.5){vec3 e=lp[i].xyz-wp;float r=dot(e,e),R=lp[i].w*lp[i].w;at=R/(r+.05*R);} g+=lc[i].rgb*min(at,4.)*pow(max(0.,dot(V,d)),5.);} vec3 c=a*(basis+L)+durch*g*(.25+.75*y_); o0=vec4(c,1); o1=vec4(dd,0,0,1); }'''
_gv=None
def gras(n,feld,hoch=.5,breit=.006,boden=0.,wind=1.,fuss=(.02,.03,.012),spitze=(.10,.13,.05),durch=(.35,.42,.14),basis=.4,saat=0.,frei=0.):
    global _gv
    p=prog('gras',LIB+_GV,LIB+_GF)
    if _gv is None: s=6; _gv=ctx.vertex_array(p,[(ctx.buffer(np.float32([[x,k/s] for k in range(s+1) for x in (-1,1)]).tobytes()),'2f','b')])
    setz(p,feld=feld,hoch=hoch,breit=breit,boden=boden,wind_=wind,fuss=fuss,spitze=spitze,durch=durch,basis=basis,saat=float(saat),frei=frei); _gv.render(mgl.TRIANGLE_STRIP,instances=n)
_STAMM=Voll('stamm','''uniform vec3 fuss; uniform float rad,art,basis,schraeg,lk; void main(){ vec3 rd=strahl(); vec2 o=ro.xz-fuss.xz-vec2(schraeg*(ro.y),0.),d=rd.xz-vec2(schraeg*rd.y,0.); float a=dot(d,d),b=dot(o,d),c=dot(o,o)-rad*rad,h=b*b-a*c; float w=rad*rad*.02; if(h<0.) discard; float k=(-b-sqrt(h))/a; if(k<.0) k=0.02; vec3 p=ro+rd*k; vec2 e=(o+d*k)/rad; vec3 n=vec3(e.x,0.,e.y); float v=atan(e.y,e.x); float f=vn(vec3(v*3.,p.y*2.2,1.)); vec3 al; if(art<.5){ float r=smoothstep(.60,.74,vn(vec3(v*2.2,p.y*13.,4.))*.7+.3*f); float g=smoothstep(.62,.8,vn(vec3(v*1.3+3.,p.y*2.1,7.))); al=mix(vec3(.62,.58,.50)*(.7+.5*vn(vec3(v*22.,p.y*60.,2.))),vec3(.05,.045,.04),max(r*.9,g)); } else { float r=vn(vec3(v*11.,p.y*3.2+f*2.,4.)); al=vec3(.17,.125,.09)*(.35+1.1*r); n=normalize(n+vec3(cos(v+1.57),0,sin(v+1.57))*(r-.5)*1.2); } vec3 V=-rd; vec3 L=licht(p,n,.15)*lk+vec3(1.,.97,.88)*(1.-lk)*(.10+.75*pow(sat(dot(n,normalize(-kw*.35-kr*.8))),1.4)); o0=vec4(al*(basis+L),smoothstep(0.,w*4.,h)); tief(max(k,.03),rd,1.); }''')
def stamm(x,z,rad=.16,art=0,basis=.25,schraeg=0.,lk=1.): _STAMM(lk=lk,fuss=(x,0,z),rad=rad,art=float(art),basis=basis,schraeg=schraeg)
_RW=Voll('rauchwand','''uniform float deckung,zeit; uniform vec3 hell_,dunkel_; uniform vec2 quelle; uniform float fein; void main(){ vec2 a=vec2(res.x/res.y,1.); vec2 q=(uv-quelle)*a*3.2; vec2 w=vec2(fbm(vec3(q*.9,zeit*.35)),fbm(vec3(q*.9+7.,zeit*.35+3.)))-.5; float r=length(q+w*1.3); float n=fbm(vec3(q*1.25*fein+w*2.4-vec2(0.,zeit*.55),zeit*.25)); float m=fbm(vec3(q*3.7*fein+w*3.-vec2(0.,zeit*.9),zeit*.4+5.)); float R=deckung*7.; float d=smoothstep(R,R-2.8,r+(n-.5)*3.4); d*=smoothstep(.12,.42,n+deckung*.55+(m-.5)*.25); d=mix(d,1.,smoothstep(.86,1.,deckung)); float l=smoothstep(.30,.78,n*.65+m*.35+.10*w.y+(uv.y-.5)*.25); o0=vec4(mix(dunkel_,hell_,l),sat(d)); }''',False)
def rauchwand(z,k,t,hell=(.30,.27,.24),dunkel=(.035,.032,.032),quelle=(.5,.4),fein=1.):
    """nach linse(): Rauch quillt ins Bild, k 0..1 (1 = alles zu)"""
    if k<=0: return
    ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA; z.f2.use(); _RW(deckung=k,zeit=t,hell_=hell,dunkel_=dunkel,quelle=quelle,fein=fein); ctx.disable(mgl.BLEND)
WALD_S='''float strahlen(vec3 p){ vec3 L=normalize(lp[0].xyz); vec2 q=p.xz-L.xz/L.y*p.y; float c=vn(vec3(q*sfr,1.+t*.05))*.6+vn(vec3(q*sfr*2.9,3.+t*.08))*.4; return smoothstep(.44,.66,c); }
vec3 streuung(vec3 p,vec3 rd){ vec3 s=nbf; float c=max(0.,dot(rd,-normalize(lp[0].xyz))); s+=lc[0].rgb*(.05+phase*(.35*pow(c,3.)+.65*pow(c,16.)))*(.12+.88*strahlen(p)); for(int i=1;i<nl;i++){ if(lc[i].w>.5) continue; vec3 d=lp[i].xyz-p;float r=dot(d,d),R=lp[i].w*lp[i].w;s+=lc[i].rgb*R/(r+.02*R)*.10; } return s; }'''
# ---------- Boden als echtes Gelände ----------
BODEN_H='''uniform float b_y,b_amp,b_sk; uniform int b_art; uniform vec4 b_weg; // b_weg: Mitte x, halbe Breite, Tiefe der Spuren, Drehung
uniform float b_sp; float weg_(vec2 x){ if(b_sp>0.) return abs(x.x)-b_sp; float c=cos(b_weg.w),s=sin(b_weg.w); return (c*x.x+s*x.y)-b_weg.x; }
float hoehe(vec2 x){ float h=(fbm3(vec3(x*b_sk,1.))-.5)*b_amp+(vn(vec3(x*b_sk*5.3,2.))-.5)*b_amp*.22; if(b_weg.z>0.){ float w=weg_(x); float q=abs(abs(w)-b_weg.y); float n=vn(vec3(x*1.3,5.)); h-=b_weg.z*smoothstep(.34,.16,q)*(.7+.6*n); h+=b_weg.z*.55*smoothstep(.20,.0,abs(q-.40))*(.3+1.1*vn(vec3(x*4.3,9.))); } return h; }
float fein(vec2 x){ float h=hoehe(x); h+=b_art==1?(vn(vec3(x*17.,3.))*.030+vn(vec3(x*51.,4.))*.012):b_art==2?(vn(vec3(x*9.,3.))*.018+vn(vec3(x*40.,4.))*.004):(vn(vec3(x*14.,3.))*.035+vn(vec3(x*61.,4.))*.014); return h; }
'''
_BV='\nin vec2 g; out vec3 wp; out float dd; uniform vec4 b_feld; uniform float b_pol; void main(){ vec2 f=normalize(kw.xz+1e-5),r=vec2(-f.y,f.x); float d=mix(b_feld.x,b_feld.y,pow(g.y,2.6)); vec2 x=ro.xz+f*d+r*(g.x*2.-1.)*(d*b_feld.z+b_feld.w); if(b_pol>.5){ float a=g.x*6.28318,rr=mix(b_feld.x,b_feld.y,pow(g.y,2.2)); x=ro.xz+vec2(cos(a),sin(a))*rr; } wp=vec3(x.x,b_y+hoehe(x),x.y); dd=length(wp-ro); gl_Position=VP*vec4(wp,1.); }'
_BF='''
in vec3 wp; in float dd; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform vec3 b_f1,b_f2,b_f3; uniform float b_basis,b_nass; %s
void main(){ vec2 x=wp.xz; float e=.004+dd*.0022; float h=fein(x); vec3 n=normalize(vec3(h-fein(x+vec2(e,0)),e,h-fein(x+vec2(0,e)))); float m=fbm(vec3(x*.9,1.)),k=vn(vec3(x*23.,2.)),l=vn(vec3(x*83.,6.)); vec3 al=mix(b_f1,b_f2,smoothstep(.35,.65,m))*(.55+.55*k+.35*l); float tief=0.; if(b_weg.z>0.){ float w=weg_(x); tief=smoothstep(.40,.14,abs(abs(w)-b_weg.y)); al=mix(al,b_f3*(.5+.7*k),max(tief,.75*smoothstep(b_weg.y+.75,b_weg.y+.25,abs(w)+(m-.5)*.8))); } 
 vec3 V=normalize(ro-wp); float s=schatt(wp+n*.02); vec3 L=vec3(0); float gl=0.; for(int i=0;i<nl;i++){ vec3 d;float a=1.;if(lc[i].w>.5)d=-normalize(lp[i].xyz);else{d=lp[i].xyz-wp;float r=dot(d,d),R=lp[i].w*lp[i].w;a=R/(r+.03*R);d/=sqrt(r);} float q=(i==0?s:1.)*a; L+=lc[i].rgb*q*max(0.,(dot(n,d)+.08)/1.08); vec3 hv=normalize(d+V); L+=0.*hv; float sp=pow(max(0.,dot(n,hv)),mix(18.,140.,b_nass))*(.04+b_nass*.9)*(.2+pow(1.-max(0.,dot(V,hv)),4.)*3.); gl+=dot(lc[i].rgb,vec3(.33))*q*sp*mix(.35,1.,tief); }
 vec3 c=al*(b_basis*(.6+.4*n.y)+L)+gl*vec3(1.,.95,.88)*.6; o0=vec4(c,1); o1=vec4(dd,0,0,1); }'''
KEINSCH='float schatt(vec3 p){return 1.;}'
_bva={}
def boden(y=0.,art=0,amp=.25,sk=.35,f1=(.06,.075,.03),f2=(.10,.095,.045),f3=(.12,.095,.07),basis=.3,nass=.0,feld=(.15,90.,1.1,1.5),weg=(0,0,0,0),sch=None,pol=0.,spiegel=0.,**k):
    """art 0 Wiese, 1 Erde/Schlamm, 2 Schnee; weg=(Mitte, halbe Spurweite, Tiefe, Drehung); sch=(GLSL, dict) für Schattenkarte"""
    nm='boden'+('_s' if sch else ''); p=prog(nm,LIB+BODEN_H+_BV,LIB+BODEN_H+_BF%(sch[0] if sch else KEINSCH))
    if nm not in _bva: vb,ib=gitter(260,240); _bva[nm]=ctx.vertex_array(p,[(vb,'2f','g')],index_buffer=ib,index_element_size=4)
    setz(p,b_y=y,b_amp=amp,b_sk=sk,b_art=art,b_weg=weg,b_feld=feld,b_f1=f1,b_f2=f2,b_f3=f3,b_basis=basis,b_nass=nass,b_pol=pol,b_sp=spiegel,**(sch[1] if sch else {}),**k); _bva[nm].render()
# ---------- Rohr: Blick aus einem gezogenen Lauf oder einer Optik (Bildschirmraum) ----------
_RO=Voll('rohr','''uniform float R,weg,zahl,drall,zug,deck,strichk,hell; uniform vec2 mi; uniform vec3 lf; void main(){ vec2 q=(uv-mi)*vec2(1.,res.y/res.x); float r=length(q); float px=1./res.x; float a=atan(q.y,q.x);
 if(r<R){ float v=smoothstep(R*.80,R,r); float d=.0; vec3 c=vec3(0); d=v*v*.55; float ln=smoothstep(R,R-2.5*px,r); if(strichk>0.){ float w=1.1*px; float s=0.; float hx=q.x/R,hy=q.y/R; s=max(s,smoothstep(w,0.,abs(q.y))*step(abs(hx),.62)*step(.035,abs(hx))); s=max(s,smoothstep(w,0.,abs(q.x))*step(-.34,hy)*step(hy,-.035)); s=max(s,smoothstep(w,0.,abs(q.x))*step(hy,.16)*step(.035,hy)); for(int i=1;i<=6;i++){ float x=float(i)*.10; float l=(i%2==0)?.052:.030; s=max(s,smoothstep(w,0.,abs(abs(q.x)-x*R))*step(0.,hy)*step(hy,l)); if(i<=3) s=max(s,smoothstep(w,0.,abs(q.y+x*R))*step(abs(hx),l)); } d=max(d,s*.82*strichk); } o0=vec4(c,d*deck); if(ln<1.) o0=vec4(mix(lf*.0,vec3(0),ln),max(o0.a,(1.-ln)*deck)); return; }
 float x=(1./R-1./r); float ph=a*zahl+(1./r)*drall*zahl*2.+weg; float k=sin(ph); float nut=smoothstep(-.12,.12,k),kante=exp(-k*k*70.); float n=vn(vec3((a+(1./r)*drall)*38.,(1./r)*3.+weg*.6,2.))*.6+vn(vec3((a+(1./r)*drall)*120.,(1./r)*6.+weg*.9,7.))*.4; float br=exp(-x*2.6)*(1.6)+exp(-x*.75)*.34; vec3 c=lf*hell*br*mix(.35+.6*n,(.28+.75*nut+1.3*kante)*(.45+.8*n),zug); float ring=smoothstep(5.*px,0.,abs(r-R-3.*px)); c+=lf*hell*ring*.5; o0=vec4(c,deck); }''',False)
def rohr(z,R,mi=(.5,.5),weg=0.,licht=(1,1,1),hell=1.,zug=1.,strich=0.,deck=1.,zahl=6.,drall=.30):
    """nach linse(): R = Halbmesser der Öffnung in Bildbreiten; zug 1 = gezogener Lauf, 0 = glatte Optik; strich = Strichplatte"""
    if deck<=0 or R>1.6: return
    ctx.disable(mgl.DEPTH_TEST); ctx.enable(mgl.BLEND); ctx.blend_func=BL_ALPHA; z.f2.use(); _RO(R=max(R,.004),mi=mi,weg=weg,lf=licht,hell=hell,zug=zug,strichk=strich,deck=deck,zahl=zahl,drall=drall); ctx.disable(mgl.BLEND)
def anschluss(K,M,art=1,amp=.12,sk=1.2,basis=.4,ton=(1,1,1),hell=1.,ab=.02,**k):
    """3D-Boden, der am unteren Fotorand weiterläuft, in dessen Farben"""
    p=K.fuss(M); f1=tuple(c*g*hell for c,g in zip(K.rand[1:4],ton)); f2=tuple(c*g*hell for c,g in zip(K.rand[4:7],ton)); boden(p[1]-ab,art=art,amp=amp,sk=sk,f1=f1,f2=f2,basis=basis,**k); return p
_SV='''
in vec3 pos,nor; uniform vec4 feld; uniform float gr2,saat,b_y; out vec3 wp,N; out float dd,he; void main(){ float id=float(gl_InstanceID)+saat*311.; vec3 h=vec3(h11(id*1.7),h11(id*3.1+4.),h11(id*5.3+8.)); float a=id*2.4; vec3 x=normalize(h-.5); float c=cos(a),s=sin(a); mat3 R=mat3(c)+(1.-c)*outerProduct(x,x)+s*mat3(0,x.z,-x.y,-x.z,0,x.x,x.y,-x.x,0); vec3 g=vec3(.6+h.x,.4+.5*h.y,.5+.5*h.z)*gr2*(.25+1.7*pow(h11(id*9.1),4.)); vec3 q=vec3(mix(feld.x,feld.y,h11(id*2.9+1.)),b_y,mix(feld.z,feld.w,h11(id*4.7+2.))); vec3 p=R*(pos*g)+q; N=R*normalize(nor/g); wp=p; dd=length(p-ro); he=h11(id*11.3); gl_Position=VP*vec4(p,1.); }'''
_SF='''
in vec3 wp,N; in float dd,he; layout(location=0) out vec4 o0; layout(location=1) out vec4 o1; uniform vec3 stein; uniform float basis; void main(){ vec3 n=normalize(N+(vec3(vn(wp*60.),vn(wp*60.+7.),vn(wp*60.+13.))-.5)*.7); vec3 c=stein*(.45+.8*he)*(.6+.7*vn(wp*37.))*(basis*(.5+.5*n.y)+licht(wp,n,.05)); o0=vec4(c,1); o1=vec4(dd,0,0,1); }'''
_stv=None
def brocken_netz():
    from itertools import combinations
    P=np.float32([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1],[.2,1.3,-.3],[-.4,-.2,-1.2],[.9,-.6,.8]]); V=[]
    for a,b,c in combinations(range(len(P)),3):
        n=np.cross(P[b]-P[a],P[c]-P[a]); s=(P-P[a])@n
        if (s>1e-4).any() and (s<-1e-4).any(): continue
        n=n/np.linalg.norm(n)*(1 if s.min()<-1e-4 else -1)
        for q in (a,b,c): V+=[*P[q],*n]
    return np.float32(V)
def steine(n,feld,y,gr=.03,farbe=(.12,.10,.08),basis=.3,saat=1.):
    global _stv
    p=prog('steine',LIB+_SV,LIB+_SF)
    if _stv is None: _stv=ctx.vertex_array(p,[(ctx.buffer(brocken_netz().tobytes()),'3f 3f','pos','nor')])
    setz(p,feld=feld,b_y=y,gr2=gr,stein=farbe,basis=basis,saat=float(saat)); _stv.render(instances=n)
