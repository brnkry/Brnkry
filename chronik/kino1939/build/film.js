// Standbilder zur Auswahl: jede ganze Sekunde ist ein Bild (1..7). Der 30-s-Schnitt kommt nach der Freigabe.
const D=Math.PI/180;
export function pose(t,X){const {cam,U,V3,V2,ORT,title,fin:F,glo:G}=X,k=Math.round(t);const P=n=>new V3(ORT[n][0],0,ORT[n][1]);
 const look=(p,q,fov,roll=0)=>{cam.position.copy(p);cam.up.set(Math.sin(roll),Math.cos(roll),0);cam.lookAt(q);cam.fov=fov;cam.rotateZ(0)};
 const sun=(az,el)=>U.sun.value.set(Math.sin(az*D)*Math.cos(el*D),Math.sin(el*D),-Math.cos(az*D)*Math.cos(el*D));
 const v=(...a)=>new V3(...a),set=(u,...a)=>u.value.set(...a);
 U.t.value=t*3+5;F.ex.value=1;F.flash.value=0;F.fade.value=1;title.material.uniforms.f.value=0;U.smoke.value=1;U.fire.value=1;U.split.value=0;U.line.value=0;U.lights.value=1;U.border.value=.6;set(U.clr,0,0,0,0);U.haze.value=1;U.cloudS.value=1;
 // Licht: Morgendaemmerung
 const dawn=()=>{sun(82,5);set(U.sunC,1.9,1.12,.74);set(U.skyC,.13,.20,.36);set(U.hor,.21,.135,.135);set(U.zen,.010,.036,.11)};
 const nacht=()=>{sun(150,24);set(U.sunC,.30,.42,.62);set(U.skyC,.036,.058,.108);set(U.hor,.020,.030,.055);set(U.zen,.002,.004,.012)};
 const ll=(lo,la,r)=>v(r*Math.cos(la*D)*Math.sin(lo*D),r*Math.sin(la*D),r*Math.cos(la*D)*Math.cos(lo*D));
 G.sun.value.copy(ll(123.7,8.4,1));G.cloudR.value=0;G.lit.value=1;   // Sonnenstand 1.9.1939, 4.45 Uhr MEZ
 if(k==1){const p=ll(4,40,2.15);cam.position.copy(p);cam.up.set(.22,1,.1);cam.lookAt(ll(-20,40,.45));cam.fov=38;F.ex.value=1.15;return 'globus'}
 if(k==2){const p=ll(-5,51.5,1.052),up=p.clone().normalize(),s=G.sun.value,h=s.clone().addScaledVector(up,-s.dot(up)).normalize();const r=new V3().crossVectors(h,up);h.addScaledVector(r,.12).normalize();cam.position.copy(p);cam.up.copy(up);cam.lookAt(p.clone().addScaledVector(h,Math.cos(23*D)).addScaledVector(up,-Math.sin(23*D)));cam.fov=43;F.ex.value=1.15;return 'globus'}
 if(k==3){dawn();U.day.value=-3;U.cloudH.value=.8;U.cloudA.value=.95;look(v(-6.8,2.1,1.6),v(2.6,.0,.2),38);U.clr.value.set(-1.6,.6,4.6,0)}
 if(k==4){nacht();U.day.value=2.6;U.cloudH.value=1.5;U.cloudA.value=.55;const c=P('Tschenstochau');look(v(c.x-2.9,1.45,c.z+2.6),v(c.x+.35,.02,c.z-1.15),41);F.ex.value=1.3;U.clr.value.set(c.x,c.z,6,0)}
 if(k==5){nacht();U.day.value=17.2;U.cloudA.value=.25;U.cloudH.value=1.3;const w=P('Warschau');look(v(w.x-1.6,.95,w.z+2.1),v(w.x-.15,.02,w.z-.1),40);F.ex.value=1.5;U.border.value=.4;U.lights.value=.12}
 if(k==6){nacht();U.day.value=17.45;U.cloudA.value=.7;U.cloudH.value=1.2;look(v(1.2,5.2,9.6),v(1.7,0,.5),38);F.ex.value=1.35;U.clr.value.set(1.6,1.2,9.5,0)}
 if(k==7){dawn();sun(62,6);set(U.sunC,1.7,1.05,.80);set(U.hor,.13,.125,.155);set(U.zen,.006,.018,.055);U.day.value=30;U.fire.value=0;U.smoke.value=0;U.lights.value=0;U.split.value=1;U.line.value=1;U.cloudA.value=.85;U.cloudH.value=.8;look(v(1.8,4.0,10.4),v(1.8,.95,-3),42);U.clr.value.set(1.8,1.0,8.2,0);title.position.set(1.8,2.2,-14);title.scale.setScalar(7.6);title.material.uniforms.f.value=1}
 return 'karte'}
