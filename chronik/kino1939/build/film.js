// Der 30-s-Schnitt: Kamera, Licht, Kriegstage als reine Funktionen der Zeit. Schnitte auf dem Takt der Musik (3.333 s).
export const CUT={feuer:11.667,vor:15,warschau:18.333,ost:21.667,linie:25,titel:26.667,ende:29.95};
const D=Math.PI/180,C=CUT,LO=19.6,LA=52;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)},sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*x*(x*(6*x-15)+10)},mix=(a,b,t)=>a+(b-a)*t;
// weiche Kurve durch Stuetzpunkte [t, ...werte]
const spl=(K,t)=>{t=cl(t,K[0][0],K[K.length-1][0]);let i=0;while(i<K.length-2&&t>K[i+1][0])i++;const a=K[i],b=K[i+1],h=b[0]-a[0],s=(t-a[0])/h,p=K[i-1],n=K[i+2];
 return a.slice(1).map((v,k)=>{k++;const d=(b[k]-a[k])/h,lim=(x,y)=>x*y<=0?0:2*x*y/(x+y),ma=p?lim((a[k]-p[k])/(a[0]-p[0]),d):d*.6,mb=n?lim(d,(n[k]-b[k])/(n[0]-b[0])):d*.4;const s2=s*s,s3=s2*s;return v*(2*s3-3*s2+1)+ma*h*(s3-2*s2+s)+b[k]*(3*s2-2*s3)+mb*h*(s3-s2)})};
// eine einzige Fahrt aus dem All bis nach Polen: Zeit, Laenge, Breite, Hoehe km, Kurs, Neigung, fov
const FAHRT=[[0,-17,50.8,345,73,-17.5,40],[3.2,-8,51.4,335,76,-18.5,41],[5.2,2.5,51.9,300,80,-29,43],[6.9,11.2,51.9,235,82,-38,43],[8.6,13.9,51.45,148,81,-25,41],[10,14.7,51.3,112,80,-15,39],[12.2,15.7,51.3,92,79,-12,38]];
const fwd=(lo,la)=>{const l=(lo-LO)*D,p=la*D,q=LA*D,c=Math.acos(Math.sin(q)*Math.sin(p)+Math.cos(q)*Math.cos(p)*Math.cos(l)),k=c<1e-9?1:c/Math.sin(c),r=6371/50;return [r*k*Math.cos(p)*Math.sin(l),-r*k*(Math.cos(q)*Math.sin(p)-Math.sin(q)*Math.cos(p)*Math.cos(l))]};
const LICHT={  // Sonne az, el, Farbe, Himmelslicht, Horizont, Zenit
 vor:[80,1.5,.55,.30,.24,.040,.062,.115,.060,.055,.085,.004,.010,.030],
 dawn:[82,7,1.95,1.30,.98,.14,.20,.34,.21,.135,.135,.010,.036,.11],
 nacht:[150,24,.30,.42,.62,.036,.058,.108,.020,.030,.055,.002,.004,.012],
 kalt:[62,6,1.7,1.05,.80,.13,.20,.36,.13,.125,.155,.006,.018,.055]};
export function pose(t,X){const {cam,U,V3,ORT,title,ash,fin:F,glo:G}=X;const v=(...a)=>new V3(...a),P=n=>ORT[n],set=(u,...a)=>u.value.set(...a);
 const licht=(a,b,k)=>{const L=LICHT[a].map((x,i)=>mix(x,LICHT[b][i],k)),z=L[0]*D,e=L[1]*D;U.sun.value.set(Math.sin(z)*Math.cos(e),Math.sin(e),-Math.cos(z)*Math.cos(e));set(U.sunC,L[2],L[3],L[4]);set(U.skyC,L[5],L[6],L[7]);set(U.hor,L[8],L[9],L[10]);set(U.zen,L[11],L[12],L[13])};
 const look=(p,q,fov,roll=0)=>{cam.position.copy(p);cam.up.set(0,1,0);cam.lookAt(q);cam.rotateZ(roll);cam.fov=fov};
 const beb=(a,f=9)=>{cam.rotateX(a*.010*(Math.sin(t*f*2.1)+Math.sin(t*f*3.7+1)));cam.rotateY(a*.007*(Math.sin(t*f*2.6+2)+Math.sin(t*f*4.3)));cam.rotateZ(a*.006*Math.sin(t*f*1.9))};
 const hand=()=>beb(.10,.55);const clr=(x,z,r)=>set(U.clr,x,z,r,0);
 U.t.value=t+4;F.ex.value=1;F.flash.value=0;F.fade.value=1;title.material.uniforms.f.value=0;U.smoke.value=1;U.fire.value=1;U.split.value=0;U.line.value=0;U.lineP.value=-5;U.lights.value=1;U.border.value=.6;U.haze.value=1;U.cloudS.value=1;U.shell.value=0;U.boom.value=0;set(U.burn,0,0,0,0);ash.amt.value=0;clr(0,0,0);
 const hit=(b,k=7)=>t>=b?Math.exp(-(t-b)*k):0;
 if(t<C.feuer){ // ---- aus dem All nach Polen
  const [lo,la,al,h,n,fov]=spl(FAHRT,t),[x,z]=fwd(lo,la),y=al/50;U.day.value=-3;
  const globus=()=>{const c=r=>v(r*Math.cos(la*D)*Math.sin(lo*D),r*Math.sin(la*D),r*Math.cos(la*D)*Math.cos(lo*D));const p=c(1+al/6371),up=p.clone().normalize(),E=v(Math.cos(lo*D),0,-Math.sin(lo*D)),No=v().crossVectors(up,E);const d=E.multiplyScalar(Math.sin(h*D)).addScaledVector(No,Math.cos(h*D)).multiplyScalar(Math.cos(n*D)).addScaledVector(up,Math.sin(n*D));cam.position.copy(p);cam.up.copy(up);cam.lookAt(p.clone().add(d));cam.fov=fov;hand();
   const s=(lon,lat)=>v(Math.cos(lat*D)*Math.sin(lon*D),Math.sin(lat*D),Math.cos(lat*D)*Math.cos(lon*D));G.sun.value.copy(s(123.7,8.4));G.lit.value=1;G.cloudR.value=0};
  look(v(x,y-(x*x+z*z)*.0022*ss(9,6,t),z),v(x+Math.sin(h*D)*Math.cos(n*D),y-(x*x+z*z)*.0022*ss(9,6,t)+Math.sin(n*D),z-Math.cos(h*D)*Math.cos(n*D)),fov);hand();
  licht('vor','dawn',sm(5.6,9.2,t));U.cloudH.value=.8;U.cloudA.value=.95;U.border.value=.5*ss(8.2,10,t);const o=sm(6.4,10.2,t);clr(mix(-3.6,-1.2,o),.6,mix(1.6,5.4,o));
  F.fade.value=ss(0,1.5,t);F.ex.value=mix(1.2,1.0,ss(5,6.5,t))*(1-.35*ss(11.2,11.66,t));
  return {k:sm(5.5,6.7,t),cut:0,globus}}
 if(t<C.vor){ // ---- 1. September: die Grenze brennt
  const a=(t-C.feuer)/(C.vor-C.feuer),s=t-C.feuer,c=P('Tschenstochau');U.day.value=1.02+.35*ss(0,.5,s)+2.1*Math.pow(a,1.25);licht('nacht','nacht',0);U.cloudH.value=1.5;U.cloudA.value=.55;clr(c[0],c[1],6);U.shell.value=1.1*ss(.05,.4,s);U.boom.value=3.2*Math.exp(-s*3.2);U.fire.value=1+2.2*Math.exp(-s*3);
  look(v(c[0]+mix(-3.7,-2.35,a),mix(1.55,1.18,a),c[1]+mix(2.15,2.35,a)),v(c[0]+mix(-.9,.75,a),.02,c[1]+mix(-.75,-1.0,a)),41,.02);beb(1.6*Math.exp(-s*2.6)+.12,8);F.ex.value=1.38;F.flash.value=.55*Math.exp(-s*20);ash.amt.value=.9*ss(.2,1,s);U.border.value=.6;return {k:1,cut:1}}
 if(t<C.warschau){ // ---- der Vormarsch
  const a=(t-C.vor)/(C.warschau-C.vor),b=sm(-.12,1.1,a);U.day.value=mix(3.3,9.6,Math.pow(a,1.05));licht('nacht','nacht',0);U.cloudH.value=1.75;U.cloudA.value=.5;clr(1,0,7);U.shell.value=1.1;look(v(mix(-3.6,-.35,b),mix(2.15,1.25,b),mix(3.4,1.75,b)),v(mix(.1,2.6,b),0,mix(-.1,-1.15,b)),41,-.02);beb(.14+.5*hit(C.vor,5),7);F.ex.value=1.4;U.lights.value=1;U.border.value=.4;ash.amt.value=.9;F.flash.value=.06*hit(C.vor,10);return {k:1,cut:2}}
 if(t<C.ost){ // ---- Warschau eingeschlossen
  const a=(t-C.warschau)/(C.ost-C.warschau),w=P('Warschau'),g=mix(2.35,.55,a);U.day.value=mix(14.6,16.98,Math.pow(a,.8));licht('nacht','nacht',0);U.cloudA.value=.25;U.cloudH.value=1.3;U.shell.value=1.5;U.fire.value=1.05;U.lights.value=.05;set(U.burn,w[0],w[1],1,0);U.border.value=.35;const r=mix(1.75,1.35,a);
  look(v(w[0]-r*Math.sin(g),mix(.88,.62,a),w[1]+r*Math.cos(g)),v(w[0]-.12,.05,w[1]+.02),40,.02);beb(.2+.4*hit(C.warschau,5),8);F.ex.value=1.5;ash.amt.value=1.4;F.flash.value=.05*hit(C.warschau,10);return {k:1,cut:3}}
 // ---- 17. September: die zweite Front, dann die Teilung und der Titel (eine Einstellung)
 const s=t-C.ost,a=cl(s/(C.linie-C.ost)),e=sm(C.linie-.7,C.linie+2.4,t),q=sm(C.linie-.2,C.linie+1.7,t);
 U.day.value=t<C.linie-.35?mix(17.02,26.5,Math.pow(cl(s/(C.linie-.35-C.ost)),1.15)):mix(26.5,30,ss(C.linie-.35,C.linie+.4,t));
 licht('nacht','kalt',q);const fd=1-ss(C.linie-.5,C.linie+.5,t);U.fire.value=1.1*fd;U.smoke.value=fd;U.shell.value=.9*fd;U.lights.value=1-ss(C.linie-.6,C.linie+.2,t);U.cloudA.value=mix(.7,.85,e);U.cloudH.value=mix(1.2,.8,e);U.border.value=.55;
 {const w=P('Warschau');set(U.burn,w[0],w[1],.8*fd,0)}clr(mix(2.6,1.8,e),mix(2.6,2.0,e),mix(13,10.6,e));U.split.value=sm(C.linie+.1,C.linie+1.5,t);U.line.value=ss(C.linie-.02,C.linie+.02,t);U.lineP.value=mix(-5.2,4.9,ss(C.linie-.1,C.linie+1.15,t));
 const dr=(t-C.linie)*.05;look(v(mix(mix(2.6,1.75,a),1.8,e),mix(mix(3.7,5.0,sm(-.1,1.1,a)),4.0,e)+dr*.4*e,mix(mix(7.6,9.3,sm(-.1,1.1,a)),10.4,e)+dr*e),v(1.8,mix(0,.95,e),mix(.35,-3,e)),mix(38,42,e),0);hand();beb(.6*hit(C.linie,4)+.4*hit(C.ost,5),8);
 F.ex.value=mix(1.4,1,q);F.flash.value=.05*hit(C.ost,10)+.10*hit(C.linie,7);title.position.set(1.8,2.2,-14);title.scale.setScalar(7.6);title.material.uniforms.f.value=ss(C.titel-.05,C.titel+.35,t);F.fade.value=1-ss(29.1,C.ende,t);
 return {k:1,cut:4}}
