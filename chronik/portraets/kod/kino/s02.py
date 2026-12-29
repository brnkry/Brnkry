"""Szene 2: Die Tür (9,5 bis 18,6 s). Meter. Türwand z=0, wir stehen bei z>0"""
from motor import *; from requisite import *; from mensch import *; from umwelt import rohr
TUER='''uniform float th,sonne; uniform vec3 fig; uniform float figk; const float B=1.12,HO=3.35; const vec3 SL=normalize(vec3(.10,.40,-1.)); // zum Licht
float seg(vec2 p,vec2 a,vec2 b,float r){vec2 q=p-a,c=b-a;return length(q-c*clamp(dot(q,c)/dot(c,c),0.,1.))-r;}
float figur(vec2 p){ p-=fig.xy; float d=seg(p,vec2(0,1.05),vec2(0,1.30),.155); d=min(d,length((p-vec2(0,1.63+figk))*vec2(1.25,1.))-.11); d=min(d,seg(p,vec2(-.17,1.40),vec2(-.235,.86),.05)); d=min(d,seg(p,vec2(.17,1.40),vec2(.235,.86),.05)); d=min(d,seg(p,vec2(-.09,.95),vec2(-.10,.05),.072)); d=min(d,seg(p,vec2(.09,.95),vec2(.10,.05),.072)); return d; }
float spalt(){return B*(1.-cos(th))+.004*step(.0005,th)+.012*step(.01,th);}
float sicht(vec3 p){ float k=-p.z/SL.z; vec3 q=p+SL*k; float w=.010+.018*k; float g=spalt(); float s=smoothstep(-w,w,g-abs(q.x))*smoothstep(-w,w,HO-q.y)*smoothstep(-w,w,q.y+.02); if(p.z>fig.z){ float e=(fig.z-p.z)/SL.z; vec3 f=p+SL*e; float u=.012+.020*e; s*=smoothstep(-u,u,figur(f.xy)); } return s; }
'''
HALLE=Voll('halle',TUER+'''uniform float marsch; uniform vec3 lichtf; const float X=2.75,Y=5.2;
float diele(vec2 p){ float r=floor(p.x/.17); float o=h11(r)*3.; float e=min(abs(fract(p.x/.17)-.5),.5); float f=abs(fract((p.y+o)/1.9)-.5); return smoothstep(.5,.47,e)*smoothstep(.5,.494,f)*(.72+.4*h21(vec2(r,floor((p.y+o)/1.9)))); }
vec3 draussen(vec3 p,vec3 rd){ vec3 q=p+rd*(-4.5-p.z)/rd.z; vec3 c=lichtf*mix(1.05,.55,smoothstep(0.,3.6,q.y)); float x=q.x+marsch*1.25; float i=floor(x/.92),u=(fract(x/.92)-.5)*.92; float ph=marsch*1.25/.72*3.14159+i*3.14159; float s=sin(ph); vec2 w=vec2(u,q.y-.03*abs(cos(ph))); float d=length((w-vec2(0,1.66))*vec2(1.,1.15))-.125; d=min(d,seg(w,vec2(-.02,1.42),vec2(0,.95),.15)); d=min(d,seg(w,vec2(0,.92),vec2(.25*s,.06),.075)); d=min(d,seg(w,vec2(0,.92),vec2(-.25*s,.06),.075)); d=min(d,seg(w,vec2(-.10,1.0),vec2(-.16,1.98),.018)); d=min(d,seg(w,vec2(.02,1.4),vec2(.05-.16*s,.95),.05)); return c*mix(.045,.62,smoothstep(-.03,.09,d)); }
void main(){ vec3 rd=strahl(); vec3 iv=1./rd; float tx=((rd.x>0.?X:-X)-ro.x)*iv.x,ty=((rd.y>0.?Y:0.)-ro.y)*iv.y,tz=(rd.z<0.)?(0.-ro.z)*iv.z:1e9; if(tz<0.){ o0=vec4(draussen(ro,rd)*sonne,1); o1=vec4(200.,0,0,1); gl_FragDepth=.9999; return; }
 float d=min(tx,min(ty,tz)); vec3 p=ro+rd*d,n; vec3 al; float gl=0.; vec3 c=vec3(0); vec3 sonn=lichtf*sonne; float g=spalt(); float off=clamp(g/B,0.,1.);
 if(d==tz&&abs(p.x)<B&&p.y<HO){ // Türöffnung: Flügel oder draussen
   float s=sign(p.x); vec2 h=vec2(s*B,0.),a=vec2(-s*cos(th),-sin(th)); vec2 o=vec2(ro.x,ro.z)-h; vec2 r=vec2(rd.x,rd.z); float de=r.x*a.y-r.y*a.x; float k=(a.x*o.y-a.y*o.x)/de; vec2 z=o+r*k; float l=dot(z,a); vec3 q=ro+rd*k; 
   if(k>0.&&l>0.&&l<B){ q.y=clamp(q.y,0.004,HO-.004); vec2 e=vec2(l/B,q.y/HO); vec2 f=vec2(abs(e.x-.5),0); float pan=1.; float y=fract(e.y*3.02+.0),x=e.x; vec2 b=min(vec2(x,y),1.-vec2(x,y))*vec2(B,HO/3.); float ra=min(b.x,b.y); pan=smoothstep(.13,.145,ra); float ka=smoothstep(.03,.0,abs(ra-.14)); float mz=vn(vec3(q.xy*vec2(38.,2.4),1.))*.6+vn(vec3(q.xy*vec2(120.,5.),4.))*.4; al=vec3(.105,.070,.045)*(.55+.8*mz)*(1.-.25*pan); vec3 nn=normalize(vec3(-a.y*s*-1.,0.,a.x*s*-1.)); c=al*(vec3(.05,.065,.09)*.9+.10*sonn*off)+al*ka*.12*(.2+off); float kl=smoothstep(.030,.022,length(vec2(l-(B-.09),q.y-1.12))); c=mix(c,vec3(.25,.20,.12)*(.12+off*.6),kl); float sl=smoothstep(.028,.0,B-l)*step(.004,th); c+=sonn*sl*.16; float rt=smoothstep(.016,.006,q.y)*step(th,.02)+smoothstep(.010,.0,B-l)*step(th,.02); c+=lichtf*rt*.55*sonne*(.35+.65*step(th,.6)); o0=vec4(c,1); tief(k,rd,1.); return; }
   o0=vec4(draussen(ro,rd)*sonne,1); o1=vec4(60.,0,0,1); gl_FragDepth=.9995; return; }
 float ao=1.;
 if(d==ty&&rd.y<0.){ n=vec3(0,1,0); float di=diele(p.xz); float k=vn(vec3(p.xz*vec2(60.,3.),2.))*.5+vn(vec3(p.xz*vec2(9.,1.2),5.))*.5; al=vec3(.150,.105,.072)*di*(.5+.7*k); gl=.55*(.5+.6*k)*(.35+.65*di); ao=smoothstep(0.,.5,X-abs(p.x)); }
 else if(d==ty){ n=vec3(0,-1,0); al=vec3(.16,.155,.145)*.6; }
 else { n=(d==tx)?vec3(-sign(rd.x),0,0):vec3(0,0,1); vec2 w=(d==tx)?p.zy:p.xy; float f=fbm(w*1.7)*.6+fbm(w*7.)*.4; float un=smoothstep(1.62,1.60,p.y); al=mix(vec3(.30,.285,.25),vec3(.105,.125,.105),un)*(.55+.75*f); al*=1.-.6*smoothstep(.022,.0,abs(p.y-1.61)); al*=1.-.75*smoothstep(.17,.155,p.y)*0.6; ao=smoothstep(-.1,1.1,p.y)*.6+.4; if(d==tz){ float r=max(abs(p.x)-B,p.y-HO); float ra=smoothstep(.20,.19,r); al=mix(al,vec3(.10,.068,.045)*(.7+.5*f),ra); al*=1.+1.6*smoothstep(.015,.0,abs(r-.185))-.6*smoothstep(.02,.0,abs(r-.11)); } }
 float v=sicht(p); c=al*sonn*v*max(0.,dot(n,SL))*1.5; // direkt
 vec3 q=vec3(clamp(p.x,-g,g)*.7,1.5,.05); vec3 e=q-p; float r2=dot(e,e); c+=al*sonn*off*2.6*max(0.,dot(n,normalize(e))*.8+.2)*max(.0,abs(e.z)/sqrt(r2)+.12)/(1.+r2*.55); // Öffnung als Fläche
 vec3 bo=vec3(fig.x*.3,0.,2.6); vec3 u=bo-p; c+=al*sonn*min(1.,off*2.)*.55*(max(0.,dot(n,normalize(u)))+.15)/(1.+dot(u,u)*.5); c+=al*vec3(.05,.07,.10)*.75;
 if(gl>0.){ vec3 r=vec3(rd.x,-rd.y,rd.z); r.x+=(vn(vec3(p.xz*vec2(30.,2.),3.))-.5)*.05; float k=-p.z/r.z; vec3 h=p+r*k; float w=.03+.10*k; float s=smoothstep(-w,w,max(g,.006)-abs(h.x))*smoothstep(HO+w,HO-w,h.y); s*=mix(1.,min(1.,g/(w*.6)+.12),1.); if(p.z>fig.z){float z=(fig.z-p.z)/r.z;vec3 f=p+r*z;s*=smoothstep(-.02,.05,figur(f.xy));} float fr=.05+.6*pow(1.-max(0.,-rd.y),4.); c+=sonn*s*fr*gl; }
 c*=ao; o0=vec4(c,1); tief(d,rd,1.); }''')
OFF=[(9.5,52),(13.35,50),(13.62,0),(14.35,0),(15.0,42),(15.25,41),(15.46,0),(17.5,0),(17.75,6),(18.7,84),(19.2,88)]
def winkel(t):
    for (a,x),(b,y) in zip(OFF,OFF[1:]):
        if a<=t<=b: k=(t-a)/(b-a); k=k**2.6 if y==0 and x>0 else k*k*(3-2*k); return math.radians(mix(x,y,k))
    return math.radians(OFF[0][1] if t<OFF[0][0] else OFF[-1][1])
def figurz(t): return 3.3-max(0,t-17.95)*1.05-.25*max(0,t-17.95)**2
def cam(t):
    z=bahn([(9.2,17.5),(10.4,12.4),(13.3,9.6),(15.4,8.4),(17.5,7.3),(18.3,6.2),(18.9,4.2),(19.3,2.6)],t); s=sum(math.exp(-(t-a)*7)*math.sin((t-a)*46) for a in (13.62,15.46) if t>a)*.018; w=wack(t,2)*.03
    return Kam((bahn([(9.4,.35),(13,.22),(15.4,.10),(17.5,-.06),(18.9,-.02)],t)+w[0],bahn([(9.4,1.25),(13,.95),(17.5,.62),(18.9,1.15)],t)+w[1]+s,z),(0,bahn([(9.4,1.85),(13,1.75),(17.5,1.55),(18.9,1.45)],t)+s*2+w[2]*.6,0),fov=bahn([(9.4,50),(17.5,46),(18.9,52)],t),roll=.012*math.sin(t*.7)+s*.4,n=.05)
def szene(t,z):
    th=winkel(t); so=bahn([(9.3,5.2),(17.6,5.2),(18.2,8.),(18.9,22.),(19.3,40.)],t); lf=np.array([1.,.93,.80]) if t>17 else np.array([.80,.92,1.]); g=1.12*(1-math.cos(th)); of=clamp(g/1.12); k=cam(t)
    kamera(k,t,[((0,1.7,.1,2.2),(*(lf*so*of*1.6),0)),((-.10,-.40,1.,1),(*(lf*so*min(1,of*3.2)*.9),1))],cam(t-1/70)); start(z); fz=figurz(t); gehen=max(0,t-17.95); kopf=bahn([(9,.0),(13.6,.05),(14.3,.12),(15.5,.15),(16.4,.50),(17.4,.48),(17.95,.02)],t)
    U=dict(th=th,sonne=so,fig=(0.,0.,fz),figk=-.05*ss(15.6,16.4,t)*(1-ss(17.5,18,t))); HALLE(lichtf=tuple(lf),marsch=t,**U)
    J=gang(gehen*1.9,.9*ss(0,.5,gehen),h=1.72,kopf=kopf,schulter=.150) if gehen>0 else haltung(1.72,.150,kopf=kopf,arme=(.02+.01*math.sin(t*1.3),.03),ell=(.16,.20),ab=(.10,.10),beug=.02+.008*math.sin(t*1.6)); mensch(J,(0,0,fz),hut=0,stoff=(.075,.066,.058),dick=.86,mantel=.24,basis=.015)
    nebel(z,dichte=.085,wolke=.55,korn=1.1,farbe=(.004,.006,.009),weit=20.,wind=(.03,.05,.10),name='halle',n=26,glsl_u=TUER+'uniform vec3 lichtf;',lichtf=tuple(lf),glsl_d='float dichte(vec3 p){if(p.z<0.)return 0.;return nb.x*mix(1.,smoothstep(.25,.8,fbm3(p*nb.w+wind*t))*1.9,nbk);}',glsl_s='vec3 streuung(vec3 p,vec3 rd){return nbf+lichtf*sonne*(sicht(p)*(.17+.55*pow(max(0.,dot(rd,SL)),5.))+.05*clamp(spalt()/B,0.,1.)*3./(1.+dot(p,p)*.12));}',**U)
    linse(z,fok=max(1.,k.p[2]-fz),blende=9,maxc=16,grenze=70); s=sum(math.exp(-(t-a)*1.3)*ss(a,a+.08,t) for a in (13.62,15.46))
    teilchen(700,(5.2,4.4,9),mitte=(0,2.,4.5),vel=(.03,.03+.0*s,.06),gr=.007,streu=.7,farbe=(1.,.97,.9),hell=.9*(of+.05)+.4*s,basis=.03,fok=5,blende=6,maxc=9,wirbel=.05,saat=3,nah=.4)
    if t<10.2: px=k.proj((0,1.7,0)); e=ss(9.46,10.2,t)**2.2; rohr(z,.014+1.5*e,mi=(mix(.5,px[0],ss(9.46,9.7,t)),mix(.5,px[1],ss(9.46,9.7,t))),weg=(t-9.46)*9,licht=(.55,.72,1.),hell=1.1*(1-ss(9.5,10.1,t)),zug=1.,drall=.22)
    return dict(belicht=1.05,strich=.22,glanz=.13,kontrast=.5,schatten=(.95,1.,1.07),lichter=(1.02,1.,.97),vig=.5)
def s2(t): z=A; return film(z,int(t*FPS),**szene(t,z))
