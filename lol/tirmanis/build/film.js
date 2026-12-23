// The 30 s cut: camera, light, breaks and words as pure functions of time.
export const CUT={shatter:6.9,dive:8.2,impact:13.2,ground:14.5,climb:19.3,wide:25.7,end:29.6};
const NAMES=10;let D=null;
export function pose(t,X){X.TITLE.f.value=0;const {cam,U,ST,EM,spk,ash,fin,pathAt,hAt,cl,ss,sm,mix,V3}=X,C=CUT,F=fin.uniforms;let sub=1;
 const v=(x,y,z)=>new V3(x,y,z), look=(p,q,roll=0,fov=35)=>{cam.position.copy(p);cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.lookAt(q);cam.fov=fov};
 const shake=(a,f=9)=>{cam.position.x+=a*(Math.sin(t*f*2.1)+Math.sin(t*f*3.7+1))*.5;cam.position.y+=a*(Math.sin(t*f*2.6+2)+Math.sin(t*f*4.3))*.5;cam.rotateZ(a*.35*Math.sin(t*f*1.9))};
 U.t.value=t;U.prog.value=0;U.shock.value=0;U.mist.value=.5;U.beam.value=0;U.key.value=1;U.amb.value=1;F.ex.value=1;F.flash.value=0;F.fade.value=1;F.rad.value=0;F.ca.value=.006;F.ctr.value.set(.5,.5);F.blm.value=1;ash.amt.value=.8;ash.warm.value=0;ash.wind.value.set(.5,-.35,.1);
 for(let k=0;k<10;k++){U.lit.value[k]=0;const e=EM[k];e.u.brk.value=9;e.u.crack.value=0;e.u.glow.value=1;e.u.rust.value=0;e.u.sheen.value=-9;e.g.rotation.set(0,0,0);e.g.scale.setScalar(ST[k].s);e.g.position.copy(ST[k].p);spk[k].st.value=-1}
 const T=EM[9],S=ST[9].p;
 if(t<C.dive){ // ---- the summit
  U.cloudH.value=13.9;U.cloudA.value=1;T.u.brk.value=-1;T.g.position.y+=.05*Math.sin(t*1.1);T.g.rotation.y=.16*Math.sin(t*.55-.5);
  U.lit.value[9]=mix(.12,.8,ss(.6,3.2,t));T.u.glow.value=mix(.15,1.05,ss(.5,3,t));T.u.sheen.value=mix(-.3,1.9,ss(1.2,2.9,t));
  if(t<4.3){const a=sm(-1.6,4.9,t);look(S.clone().add(v(mix(.62,-1.7,a),mix(-.02,.30,a),mix(1.55,6.6,a))),S.clone().add(v(mix(.12,0,a),mix(.02,-.25,a),0)),mix(.05,-.015,a),mix(30,36,a));F.fade.value=ss(0,1.3,t)}
  else{const a=(t-4.3)/(C.shatter-4.3),b=cl(a);look(S.clone().add(v(mix(2.5,1.75,b),mix(-1.0,-.72,b),mix(4.4,3.3,b))),S.clone().add(v(.02,.02,0)),mix(-.05,-.10,b),36);
   const cr=.30*ss(4.62,4.72,t)+.32*ss(5.42,5.52,t)+.38*ss(6.12,6.24,t);T.u.crack.value=cr;
   const hit=Math.max(...[4.62,5.42,6.12].map(q=>t>=q?Math.exp(-(t-q)*7):0));shake(.05*hit+.018*cr,11);F.flash.value=.008*hit;U.lit.value[9]=.8+.5*cr+hit*.8;T.u.glow.value=1.0-cr*.25-ss(6.45,6.85,t)*1.1;U.lit.value[9]*=1-.8*ss(6.45,6.85,t);
   if(t>=C.shatter){const s=t-C.shatter,q=s*.42+.55*Math.max(0,s-.75)**2;T.u.brk.value=q*1.05;T.u.vel.value.set(.35,-.1,1.2);T.u.crack.value=1;spk[9].st.value=s*.75;U.lit.value[9]=4*Math.exp(-s*3.2)+.25;F.flash.value=3.2*Math.exp(-s*15);shake(.10*Math.exp(-s*3),12);F.ca.value=.006+.05*Math.exp(-s*4);
    const p=ss(.55,1.3,s);cam.position.lerp(S.clone().add(v(.9,1.6,3.2)),p*.6);cam.lookAt(S.clone().lerp(ST[8].p,p*.55))}}
 }else if(t<C.impact){ // ---- the fall
  const a=(t-C.dive)/(C.impact-C.dive),q=x=>1-.955*Math.pow(cl(x),1.42),u=q(a),dt=.012,off=mix(2.1,1.15,ss(0,.4,a));
  const at=x=>{const p=pathAt(x);p.lerp(pathAt(x+.03),.5);return p};
  const p=at(u+.035).add(v(.45*Math.sin(a*9),mix(1.9,.85,ss(0,.7,a)),off));p.y=Math.max(p.y,hAt(p.x,p.z)+.42,hAt(p.x,p.z+.5)+.2);const l=at(u-.085).add(v(0,.45,0));if(a>.86)l.lerp(ST[0].g.clone().add(v(.1,-.2,1.2)),ss(.86,1,a));
  look(p,l,.20*Math.sin(a*8.5+.6),mix(40,62,ss(0,.8,a)));shake(mix(.004,.035,a),13);sub=a>.12?10:6;F.rad.value=mix(.02,.17,ss(.1,.9,a));F.ca.value=mix(.008,.03,a);
  U.cloudH.value=mix(13.9,9.5,ss(0,.35,a));U.cloudA.value=mix(1,.35,ss(.1,.5,a));U.mist.value=.6;ash.amt.value=.5;
  for(let k=8;k>=1;k--){const e=EM[k];// time the camera gets there
   let tk=0;for(let x=0;x<=1;x+=.004)if(q(x)+.02<=ST[k].u+.055){tk=x;break}const tb=C.dive+tk*(C.impact-C.dive),s=t-tb;e.g.lookAt(p.x,e.g.position.y,p.z);
   if(s<0){e.u.brk.value=-1;e.u.crack.value=ss(-.35,0,s);U.lit.value[k]=.8;e.u.glow.value=1.1}else{e.u.brk.value=s*1.6;e.u.crack.value=1;e.u.vel.value.set((k%2?1:-1)*.8,.3,1.6);spk[k].st.value=s*1.2;U.lit.value[k]=5*Math.exp(-s*5);F.flash.value+=.05*Math.exp(-s*16)}}
  const z=t-C.dive;T.u.brk.value=z<.7?1.75+z*1.6:9;T.u.crack.value=1;T.u.vel.value.set(.35,-.1,1.2);spk[9].st.value=1.2+z;U.lit.value[0]=.5;
  F.flash.value+=3.4*Math.pow(ss(.955,1,a),3);F.ex.value=1+.25*a;
 }else{
  U.cloudH.value=10.8;U.cloudA.value=.42;const I=EM[0],P=ST[0].p,s=t-C.impact;I.u.brk.value=-1;const lie=1-sm(BEATS[0]-.05,BEATS[0]+1.1,t),G=ST[0].g,gy=hAt(P.x,P.z);I.g.rotation.set(-.42*lie,.30*lie+.12,.30*lie);I.g.position.set(P.x,mix(P.y,gy+.27,lie),P.z);I.u.rust.value=1;I.u.glow.value=.6;U.shock.value=s*1.35;ash.warm.value=1;ash.wind.value.set(.35,-.22,.15);ash.amt.value=1.1;
  if(t<C.ground){F.fade.value=0;F.flash.value=0;look(P.clone().add(v(0,.2,4)),P)}
  else if(t<C.climb){ // ---- everyone in the dust
   const a=(t-C.ground)/(C.climb-C.ground),b=ss(-.25,1.15,a);const cx=P.x+mix(-1.15,-.62,b),cz=P.z+mix(2.75,1.95,b);look(v(cx,hAt(cx,cz)+mix(.20,.24,b),cz),v(P.x+mix(.30,.16,b),gy+mix(.74,.62,b),P.z),.02,40);
   F.fade.value=ss(C.ground,C.ground+1.1,t);U.key.value=.62;U.amb.value=.42;U.mist.value=.16;U.lit.value[0]=.95+.28*Math.sin(t*5.1)*Math.sin(t*3.3);I.u.sheen.value=mix(-.4,1.9,ss(16.2,18.4,t));F.ex.value=1.2;
  }else{ // ---- the trail lights up, rank by rank
   const w=t>=C.wide,h=BEATS.map(b=>t-b);let pr=0;for(let k=0;k<9;k++)pr=mix(pr,ST[k+1].u,sm(BEATS[k]+.03,BEATS[k+1],t));U.prog.value=t<BEATS[0]?0:Math.max(.02,pr);if(t>BEATS[9]+.02)U.prog.value=1.05;
   I.u.rust.value=1-.75*ss(0,.8,h[0]);I.u.glow.value=.25+1.0*ss(0,.5,h[0]);
   for(let k=0;k<10;k++){const e=EM[k],x=h[k];if(x<0){if(k)e.u.brk.value=9;else U.lit.value[0]=.95+.28*Math.sin(t*5.1)*Math.sin(t*3.3);continue}
    e.u.brk.value=-1;const z=1+(k?1.0:.25)*Math.exp(-x*7)*Math.cos(x*13),grow=k?ss(0,.10,x):1;const far=k?mix(1.55,1.9,k/9):1;e.g.scale.setScalar(ST[k].s*z*grow*far);e.g.position.y+=(far-1)*ST[k].s*.42;if(k)e.g.rotation.y=2.4*Math.exp(-x*4.2)+.10*Math.sin(t*.9+k);
    U.lit.value[k]=(k==9?1.5:.85)+4.5*Math.exp(-x*5);e.u.glow.value=1.1+1.6*Math.exp(-x*4);spk[k].st.value=x*.85;F.flash.value+=(k==9?.022:.005)*Math.exp(-x*9)}
   U.beam.value=ss(BEATS[9],BEATS[9]+.55,t);const cc=ss(19.3,20.6,t);U.key.value=mix(.62,.85,cc);U.amb.value=mix(.42,.8,cc);U.mist.value=mix(.16,.32,cc);F.ex.value=1.15;
   if(!w){const a=(t-C.climb)/(C.wide-C.climb),b=sm(-.02,1.02,a);const cx=P.x+mix(-.62,1.5,b),cz=P.z+mix(1.95,8.1,b);look(v(cx,hAt(cx,cz)+mix(.24,2.9,b),cz),v(mix(P.x+.16,-1.5,b),mix(gy+.62,7.4,Math.pow(b,1.1)),mix(P.z,3,b)),.02*(1-b),mix(40,62,b));shake(.012*Math.max(...h.map(x=>x>=0?Math.exp(-x*6):0)),10);U.cloudA.value=.3}
   else{const a=(t-C.wide)/(30-C.wide);const c0=v(mix(10.8,8.6,a),mix(8.8,9.8,a),mix(25.5,24.2,a));look(c0,v(-.9,mix(11.4,11.9,a),1.0),0,39);U.cloudA.value=.6;U.cloudH.value=6.4;X.TITLE.f.value=t<26.6?0:1;const td=new V3().subVectors(c0,v(-.9,12,1)).setY(0).normalize();X.title.position.set(-.35,14.05,-1.1).addScaledVector(td,-5);X.title.rotation.y=Math.atan2(td.x,td.z);X.title.scale.setScalar(7.2);for(let k=0;k<10;k++)EM[k].g.rotation.y+=Math.atan2(c0.x-ST[k].p.x,c0.z-ST[k].p.z)*.8;ash.amt.value=.35;const y=t-C.wide;F.flash.value+=.03*Math.exp(-y*4);F.fade.value=1-ss(C.end-.25,C.end,t)}
  }}
 return {sub}}
export const BEATS=[19.95,20.62,21.24,21.82,22.36,22.86,23.32,23.74,24.12,25.70];
// words: [from, to, text, class]
export const WORDS=[];   // no captions: picture and sound tell it
