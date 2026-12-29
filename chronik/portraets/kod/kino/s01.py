"""Szene 1: Die Kugel (0 bis 9,5 s). Einheiten: cm. Flugbahn = -z"""
from motor import *; from requisite import *; from umwelt import rohr
HI=Voll('himmel1','''uniform float weg; void main(){ vec3 rd=strahl(); float h=rd.y; vec3 c=mix(vec3(.10,.14,.19),vec3(.018,.032,.062),smoothstep(-.02,.55,h)); float a=atan(rd.x,rd.z); float w=0.,g=1.; for(int i=0;i<3;i++){float b=float(i); float s=vn(vec3(a*(9.+b*7.),b*5.,1.))*.16+vn(vec3(a*(31.+b*11.),b,4.))*.08; w=smoothstep(s+.02+.03*b,s-.02+.03*b-.03,h); c=mix(c,mix(vec3(.050,.068,.088),vec3(.008,.012,.018),b*.5),w*.9);} c=mix(c,vec3(.006,.008,.011),smoothstep(-.03,-.22,h)); o0=vec4(c,1); o1=vec4(3000.,0,0,1); gl_FragDepth=.99999; }''')
ZG=-262. # Gesicht
def flug(t): return bahn([(0,-1.6),(.25,-9),(.7,-17),(2.4,-34),(4.6,-58),(6.2,-120),(7.4,-186),(8.7,-196),(9.05,-196.5)],t)
def cam(t):
    z=flug(t); a=math.radians(bahn([(0,168),(1.2,154),(2.6,112),(4.0,52),(5.0,17),(6.2,8),(7.4,10),(9.,12)],t)); e=math.radians(bahn([(0,6),(1.5,10),(3.2,3),(5,9),(7.4,5),(9,3)],t)); r=bahn([(0,7.6),(.6,6.2),(2.4,4.7),(3.8,4.9),(5.0,8.0),(6.3,12),(7.4,19),(9,21)],t)
    o=np.array([math.sin(a)*math.cos(e),math.sin(e),math.cos(a)*math.cos(e)])*r; p=np.array([0,0,z])+o; blick=bahn([(0,0),(3.6,0),(5.0,.50),(6.4,.92),(9,.95)],t); vor=np.array([0,0,z-.1]); ges=np.array([1.5,2.5,ZG]); q=mix(vor-p,(ges-p)/np.linalg.norm(ges-p)*r,blick); w=wack(t,1)*.035*min(1,t+.4)
    rz=235*max(0,t-8.9)**2.2/.56**2.2; p=p+np.array([-p[0]*ss(8.9,9.4,t),-p[1]*ss(8.9,9.4,t),rz]); return Kam(p,p+q+w,fov=bahn([(0,44),(3,40),(5,38),(7.4,34),(9,33)],t),roll=math.radians(bahn([(0,-7),(2.5,3),(5,0),(9,1.2)],t)),n=.05)
def szene(t,z):
    k=cam(t); f=flug(t); bl=math.exp(-t*2.6); L=[((0,.3,1.0,14),(8*bl+1.5*math.exp(-t*.5),3.3*bl+.50*math.exp(-t*.5),.8*bl+.10*math.exp(-t*.5),0)),((-.55,-.62,-.55,1),(.34,.46,.70,1)),((40,60,ZG+95,80),(2.3,1.42,.80,0)),((-70,20,ZG+30,60),(.5,.8,1.35,0))]
    kamera(k,t,L,cam(t-1/70)); start(z); HI(weg=0.)
    K=Kulisse('turm'); s=142.; K(Mat((-3.5,-10.5,ZG+1.27*s),s),basis=.05,ton=(.62,.86,1.25),rand=(.12,.12,.05,.02),gam=1.12,klar=.8)
    geschoss((0,0,f+(420*max(0,t-8.9)**2.0/.56**2)),dreh=t*5.2+3*math.exp(-t*3),umg={**DU,'eg':(9*bl+.9*math.exp(-t*.6),3.9*bl+.42*math.exp(-t*.6),1.1*bl+.16*math.exp(-t*.6))},welle=.30*ss(.1,.5,t))
    if t<2.2: feuer((0,0,.2),5.2*(1+t*.8),.05+t*.55,hell=5.5*math.exp(-t*3.0),saat=3.); feuer((.2,.1,-1.5),2.4,.10+t*.7,hell=3.2*math.exp(-t*3.6),saat=8.)
    nebel(z,dichte=.0016,wolke=.75,korn=.035,farbe=(.020,.028,.042),weit=330.,wind=(.05,.02,.10),name='n1',n=22,glsl_u='uniform float al1;',al1=float(t),glsl_d='''float dichte(vec3 p){ float d=nb.x*mix(1.,smoothstep(.3,.8,fbm3(p*nb.w+wind*t))*2.,nbk); float l=length(p.xy),z=-p.z; if(z<70.&&z>-6.){ float R=1.2+z*.34+al1*1.3; float n=fbm3(vec3(p.xy*.42,p.z*.30+al1*.7)+vec3(0,0,al1*.5)); d+=.07*smoothstep(R,R*.2,l+(n-.5)*R*1.6)*smoothstep(.36,.75,n)*exp(-z*.045)*smoothstep(0.,.25,al1)*exp(-al1*.28);} return d; }''')
    fo=bahn([(0,6.5),(3.6,4.7),(4.9,7.5),(5.9,90),(6.6,130),(7.4,72),(9,62)],t); ap=bahn([(0,30),(4,34),(6,30),(9,24)],t); linse(z,fok=fo,blende=ap,maxc=44,grenze=90)
    teilchen(900,(46,46,60),vel=(.6,.5,1.5),gr=.035,streu=.8,farbe=(.8,.9,1.),hell=1.3,basis=.35,fok=fo,blende=ap,wirbel=.3,saat=1,nah=1.2)
    if t<4: teilchen(260,(26,26,50),mitte=(0,0,-22),vel=(0,-.5,-9),gr=.05,streu=.9,farbe=(1.,.42,.10),hell=26*math.exp(-t*1.1),art=3,fok=fo,blende=ap,wirbel=.5,saat=2,nah=1.)
    if t>8.9: rohr(z,.014+1.2*(1-ss(8.92,9.46,t))**2.4,weg=(t-8.9)**2*60,licht=(.55,.72,1.),hell=1.1,zug=1.,drall=.22)
    tx=schrift("Otto Carius",150); d=ss(7.35,7.9,t)*(1-ss(8.75,8.95,t)); return dict(belicht=1.25,strich=.35,glanz=.16,schriften=[(tx,.5,.615,.62,d,3*(1-ss(7.35,8.0,t)))])
def s1(t): return film(A,int(t*FPS),**szene(t,A))
