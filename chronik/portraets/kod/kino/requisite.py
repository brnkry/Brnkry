"""Requisiten: Geschoss, Stosswelle, Mündungsfeuer, Lauf mit Zügen"""
from motor import *
L_,R_=1.42,.385
def _profil():
    P=[(0,0.001),(0,.20),(.0,.30),(.012,.345),(.05,.378),(.10,.385),(.165,.385),(.185,.366),(.205,.366),(.225,.385)]+[(z,.386) for z in np.linspace(.26,.62,14)]
    return P+[(.62+.80*s,.386*max(0.,1-s**2.15)**.56) for s in np.linspace(.03,.999,70)]+[(1.42,.0005)]
UMG='''uniform vec3 eo,eh,eu,eg; uniform vec3 egd; uniform float egs;
vec3 umg(vec3 d,float r){ float h=d.y; vec3 c=mix(eh,eo,smoothstep(0.,.75+r,h)); c=mix(c,eu,smoothstep(.06+r*.3,-.10-r*.4,h)); float w=vn(vec3(atan(d.x,d.z)*7.,h*2.,3.))*.5+vn(vec3(atan(d.x,d.z)*23.,h*3.,9.))*.3; c*=mix(1.,smoothstep(-.05,.10+r*.2,h-w*.22+.06),.75); c+=eg*pow(max(0.,dot(d,normalize(egd))),egs*(1.-.8*r)); return c; }
'''
_FG=UMG+'''uniform sampler2D th; uniform float hang,russ;
void main(){ vec3 V=normalize(ro-wp); float a=atan(op.y,op.x),z=op.z; vec3 n=normalize(N); vec3 T=normalize(mat3(M)*vec3(-sin(a),cos(a),0.)),B=normalize(cross(n,T)); float zyl=smoothstep(.10,.2,z)*smoothstep(.80,.60,z);
 float h=a*4.+z*1.35; float k=cos(h); float feld=smoothstep(-.12,.12,k); float kante=exp(-k*k*60.); float s=vn(vec3((a+z*.34)*70.,z*2.2,1.))*.6+vn(vec3((a+z*.34)*190.,z*4.,5.))*.4; float g=vn(vec3(a*9.,z*9.,2.));
 n=normalize(n+T*(sign(sin(h))*kante*.42*zyl+(s-.5)*.30*zyl*(1.-feld*.5))+B*((s-.5)*.05+(g-.5)*.05)+T*(vn(vec3(a*40.,z*30.,8.))-.5)*.05);
 float f=pow(1.-max(0.,dot(n,V)),5.); vec3 F0=mix(vec3(.93,.50,.29),vec3(.62,.30,.16),smoothstep(.35,.8,g)*.6); F0=mix(F0,vec3(.98,.62,.40),kante*zyl*.6); F0*=1.-.55*russ*smoothstep(.5,.0,z)*(.5+.8*g); vec3 F=F0+(1.-F0)*f; float r=mix(.10,.34,smoothstep(.3,.8,s)*zyl+.25*g); vec3 R=reflect(-V,n);
 vec3 c=umg(R,r)*F+F0*umg(n,1.)*.10; for(int i=0;i<nl;i++){vec3 d;float q=1.;if(lc[i].w>.5)d=-normalize(lp[i].xyz);else{d=lp[i].xyz-wp;float e=dot(d,d),A=lp[i].w*lp[i].w;q=A/(e+.03*A);d/=sqrt(e);} vec3 hv=normalize(d+V);float nh=max(0.,dot(n,hv)),al=max(.02,r*r*1.4),D=al*al/(PI*pow(nh*nh*(al*al-1.)+1.,2.)); c+=lc[i].rgb*q*max(0.,dot(n,d))*(F*D*.25+F0*.05);} 
 c*=mix(1.,.35,smoothstep(.03,.0,abs(z-.195)-.012)); float blei=smoothstep(.315,.30,length(op.xy))*step(z,.02); c=mix(c,vec3(.10,.105,.115)*(umg(n,1.)*.9+.35*licht(wp,n,.1))*(.6+.8*vn(vec3(op.xy*26.,1.))),blei); o0=vec4(c,1); o1=vec4(dd*hang,0,0,1); }'''
_v,_i=drehkoerper(_profil()); GES=Netz('geschoss',_v,_i,_FG)
_st=[(0.0,.002)]+[(-x,math.sqrt((x*.80)**2+2*x*.34)) for x in np.linspace(.004,1,60)**2*9]; _sv,_si=drehkoerper(_st,120)
STOSS=Netz('stosswelle',_sv,_si,'uniform float deck,hang; uniform vec3 farbe; void main(){vec3 V=normalize(ro-wp);float f=1.-abs(dot(normalize(N),V));float a=pow(f,14.)*deck*smoothstep(-9.,-1.,op.z)*(.75+.5*vn(vec3(op.xy*5.,op.z*2.+t)));if(a<.002)discard;o0=vec4(farbe,a);o1=vec4(0);}')
_wk=[(-x,.10+.05*x+.02*math.sin(x*5)) for x in np.linspace(0,9,70)]; _wv,_wi=drehkoerper(_wk,60)
SOG=Netz('sog',_wv,_wi,'uniform float deck; uniform vec3 farbe; void main(){vec3 V=normalize(ro-wp);float f=abs(dot(normalize(N),V));float n=fbm3(vec3(op.xy*7.,op.z*2.6+t*9.));float a=smoothstep(.42,.85,n)*f*deck*smoothstep(-9.,-.4,op.z);if(a<.003)discard;o0=vec4(farbe,a);o1=vec4(0);}')
DU=dict(eo=(.16,.24,.38),eh=(.42,.50,.58),eu=(.015,.02,.03),eg=(2.6,1.2,.45),egd=(0,.05,1),egs=5.)
def geschoss(pos,dreh=0.,richt=-1,gr=1.,umg=DU,welle=.35,hang=-1.,russ=.6,neig=(0,0)):
    """Geschoss mit Spitze Richtung richt*z; hang=-1: fliegt mit der Kamera (keine Wischspur)"""
    G=Mat(pos,gr,ry=math.pi if richt<0 else 0)@Mat(rx=neig[0],ry=neig[1]); M=G@Mat((0,0,-L_/2),rz=dreh); GES(M,hang=hang,russ=russ,**umg)
    if welle>0: ctx.blend_func=BL_ALPHA; ctx.fbo.depth_mask=False; S=G@Mat((0,0,L_/2+.10)); STOSS(S,deck=welle,farbe=(.75,.86,1.),hang=hang); STOSS(G@Mat((0,0,-L_/2+.05),(.8,.8,1)),deck=welle*.6,farbe=(.75,.86,1.),hang=hang); SOG(G@Mat((0,0,-L_/2)),deck=welle*.75,farbe=(.62,.70,.80)); ctx.fbo.depth_mask=True
FEUER=Netz('feuer',*QUAD,'''uniform float alter,saat; uniform vec3 f0,f1; uniform float hell; void main(){ vec2 q=op.xy; float r=length(q),a=atan(q.y,q.x); float z=pow(vn(vec3(a*2.2+saat,saat,alter*2.)),2.2)*1.3+.16*vn(vec3(a*9.,saat+3.,alter*3.)); float R=mix(.18,1.,1.-exp(-alter*7.))*(.25+z); float k=smoothstep(R,R*.12,r+.10*(fbm(q*6.+saat+alter*1.5)-.5)); float kern=exp(-r*r*mix(60.,18.,min(1.,alter*3.))); float fl=smoothstep(.25,.8,fbm(vec2(a*3.+saat,r*7.-alter*6.))); vec3 c=(mix(f1,f0,k*k)*k*k*(.12+1.5*fl)+f0*kern*1.6)*hell; o0=vec4(c*smoothstep(1.,.7,r),0.); o1=vec4(0); }''')
def feuer(pos,gr,alter,hell=20.,saat=1.,n=3,f0=(1.,.80,.50),f1=(1.,.34,.07)):
    k=Z['_k']; ctx.blend_func=BL_ADD; ctx.fbo.depth_mask=False
    for i in range(n): M=np.eye(4); c,s=math.cos(i*1.3+saat),math.sin(i*1.3+saat); g=gr*(1+.35*i); M[:3,0]=(k.r*c+k.u*s)*g; M[:3,1]=(k.u*c-k.r*s)*g; M[:3,2]=-k.w; M[:3,3]=pos; FEUER(M,alter=alter,saat=saat+i*7.7,hell=hell/(1+i*.6),f0=f0,f1=f1)
    ctx.blend_func=BL_ALPHA; ctx.fbo.depth_mask=True
# Blick durch den gezogenen Lauf (Innenraum eines Zylinders um die z-Achse)
LAUF=Voll('lauf','''uniform float rad,drall,zug,z0,z1; uniform vec3 hinten,vorn; uniform float zahl; void main(){ vec3 rd=strahl(); vec2 a=rd.xy,b=ro.xy; float A=dot(a,a),B=dot(a,b),C=dot(b,b)-rad*rad; float d=(-B+sqrt(max(0.,B*B-A*C)))/max(A,1e-7); vec3 p=ro+rd*d; float ende=rd.z<0.?(z1-ro.z)/min(rd.z,-1e-5):(z0-ro.z)/max(rd.z,1e-5);
 if(d>ende){ discard; } float w=atan(p.y,p.x); float h=w*zahl+p.z*drall*zahl; float k=sin(h); float nut=smoothstep(-.10,.10,k),kante=exp(-k*k*90.); float n=vn(vec3((w+p.z*drall)*46.,p.z*.9,2.))*.6+vn(vec3((w+p.z*drall)*140.,p.z*2.,7.))*.4; vec3 N=vec3(-cos(w),-sin(w),0.),T=vec3(-sin(w),cos(w),0.); N=normalize(N+T*(sign(cos(h))*kante*.9+(n-.5)*.35)); vec3 R=reflect(rd,N); float dv=abs(z1-p.z),dh=abs(z0-p.z);
 vec3 c=vorn*pow(max(0.,-R.z),2.5)*(1./(1.+dv*dv*.0016/rad/rad))*(.35+.65*nut)+hinten*pow(max(0.,R.z),3.)/(1.+dh*dh*.003/rad/rad); c+=vorn*kante*.35/(1.+dv*.10/rad); c*=mix(vec3(.62,.66,.72),vec3(1.),n)*(.5+.7*n); o0=vec4(c,1.); tief(d,rd,1.); }''')
