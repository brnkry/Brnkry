// Kragen Teil 3 "Ein Zeichen für alle". S(a) = ses zamanı -> sahne zamanı (nefes payları ses3_3d.py ile aynı: ofs3.json)
window.KTEX=['desk','rw28b','kram','krc','tab','pow','r79','hb20','pg','pg_n','pn','pn_n','la','la_n','wf','wf_n','wf_m','sk','sk_n','sk_m','sk0','sk0_n','sk0_m'];
const {T,W,H,cl,ss,lerp,io,eo,up,K,L,F,PO,page,bx,flat,book,shadow,M,TEX}=await import('./motor3d.js');
const {X,V,hand,lamp,mkS,desk,txt,T2,P2,tag,years,foot,kademe,path,wort,cap,foto,plk,film,kapitel}=await import('./ortak.js');
const js=async f=>await (await fetch('/a/'+f)).json(),OF=await js('ofs3.json'),TIK=await js('tik3.json');
export const END=89.0,TOTAL=END;
const S=a=>{let o=OF[0][1];for(const[x,y]of OF)if(a>=x-.001)o=y;return a+o},k3=(t,q)=>{q.free=1;return K(t,q)},SH=[],nw=(a,b,o)=>{o.a=a;o.b=b;SH.push(o)};
const po=(s,b,so)=>{PO.shaft.value=s;PO.bloom.value=b;PO.soft.value=so||0};
const ROT=[.46,.012,.010],ROSA=[.80,.20,.31],WEI=[1,1,1],SCH=[.018,.018,.02],mixc=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k));
const RC={e:[300,2090,300,2090],y:[120,1080]},LC={e:[395,2150,285,2040],y:[150,1050]};
const put=(s,nm,o,x,y=0,sh=1)=>{const m=plk(nm,o);m.position.set(x,y,.012);m.renderOrder=2;if(sh){const q=shadow(1.79,.96,.07,.85);q.material.depthTest=false;q.position.set(x+.02,y-.03,.004);s.add(q);m.sh=q}s.add(m);return m};
const B=[0,7.35,15.4,20.6,27.6,34.25,39.15,43.6,48.82,56.05,60.88,64.45,67.18,72.78].map((a,i)=>i?S(a)-.12:0);B.push(END);
// 1 Yenilgiden sonra: 100.000 kişilik ordu
const RW=foto('rw28b',1.6);
nw(B[0],B[1],{s:RW.s,cam:t=>hand(k3(t,[[0,...RW.P(.52,.30),.44,10,26,.8],[3.0,...RW.P(.42,.44),.62,4,20,.2],[6.0,...RW.P(.38,.56),.80,0,18,0],[9.2,...RW.P(.42,.54),.94,-5,20,-.5]]),t),dof:[.8],up(t){lamp(-.05,.05,1.05,1.2);po(.7,.45);PO.fade.value=ss(0,.5,t)},
 ov(t){const a=1-ss(S(6.0),S(6.35),t);if(t>S(3.6)&&a>0){foot(a*ss(S(3.6),S(4.1),t),520,.88);T2('100.000 MANN',W/2,H-190,{sz:150,wt:700,sp:.05,al:'c',p:up(t,S(4.25),.7),a})}cap('REICHSWEHR, 1928',t,S(6.45),B[1]+.15,.45)}});
// 2 Dört eyalet ordusunun kumaşı tek kumaş olur, 1921
const S2=(()=>{const s=mkS();desk(s);const a=[0,1,2,3].map(i=>{const m=plk('pn',{e:[150+i*290,1050+i*290,150+i*290,1050+i*290],y:[80,1120]});m.renderOrder=2;const q=shadow(.9,1.04,.07,.85);s.add(q,m);m.sh=q;return m}),g=plk('pn',{e:[150,2250,150,2250],y:[80,1120]});g.scale.set(3.6/2.1,1,1);g.position.set(0,0,.016);g.renderOrder=3;s.add(g);return{s,a,g}})();
nw(B[1],B[2],{s:S2.s,cam:t=>hand(k3(t,[[S(7.4),-.08,-.08,0,2.45,-9,30,-.6],[S(9.1),-.05,-.12,0,2.55,-3,24,-.2],[S(11.1),.02,-.18,0,2.45,2,22,.1],[S(15.8),.1,-.22,0,2.2,7,26,.6]]),t),up(t){const k=io(up(t,S(9.3),1.2)),f=[3.2,1.9,2.6,1.4];lamp(0,.1,2.0,1.0);po(.5,.4);
  S2.a.forEach((m,i)=>{const x=(i-1.5)*lerp(1.12,.9,k),y=lerp([.05,-.04,.03,-.05][i],0,k);m.position.set(x,y,.012);m.rotation.z=lerp([.03,-.025,.02,-.035][i],0,k);m.sh.position.set(x+.02,y-.03,.004);m.lit(-.2-x*.5,.5,.8,lerp(f[i],2.6,k)*ss(S(7.4)+i*.12,S(7.9)+i*.12,t))});S2.g.u.uO.value=ss(S(10.4),S(10.8),t);S2.g.lit(-.2,.5,1.0,3.4)},
 ov(t,c){['PREUSSEN','BAYERN','SACHSEN','WÜRTTEMBERG'].forEach((n,i)=>{const p=P2(S2.a[i].position.clone().add(V(0,-.36,.01)),c);T2(n,p[0],p[1],{sz:44,wt:700,sp:.1,al:'c',p:up(t,S(7.5)+i*.16,.35),a:1-ss(S(9.35),S(9.7),t)})});
  const q=kademe(TIK[0]),a=ss(S(11.55),S(11.85),t)*(1-ss(B[2]-.35,B[2],t));wort('EIN HEER, EINE UNIFORM',t,S(9.75),S(11.75),{sz:80,d:.55});if(a>0){years(q.yr,t,a,[[1921,'']],0,q.y,q.hit?16:0);T2('ENDGÜLTIG FESTGELEGT',W/2,H-470,{sz:52,wt:700,sp:.16,al:'c',p:up(t,S(13.85),.6),a,col:'#C4D4E4'})}}});
// 3 + 5 Muhafız yakası bütün orduya yayılır
const G3=(()=>{const s=mkS(),d=desk(s);d.scale.setScalar(2);const a=[];for(let j=-4;j<=4;j++)for(let i=-4;i<=4;i++){if(!i&&!j)continue;const m=put(s,'wf',{...RC,s:.62},i*2.02,j*1.2);m.u.uC.value.set(0,0);m.r=Math.hypot(i*2.02,j*1.2);a.push(m)}const c=put(s,'pg',RC,0);return{s,a,c}})();
const g3=(t,t0,v,mx)=>{for(const m of G3.a){const k=ss(0,.45,t-t0-m.r/v);m.lit(-.35,.45,.75,(m.r<mx?1.45:0)*k+.07);m.visible=m.sh.visible=m.r<14}};
nw(B[2],B[3],{s:G3.s,cam:t=>hand(k3(t,[[S(15.3),-.45,.10,0,.62,-28,48,-2],[S(17.6),-.10,.02,0,1.05,-8,30,-.5],[S(19.3),.0,-.02,0,1.6,-2,24,0],[S(21),.05,-.05,0,3.7,3,22,.3]]),t,.6),up(t){lamp(0,0,3,.5);po(.3,.45);G3.c.u.uC.value.set(1,1);G3.c.lit(lerp(-.9,.5,up(t,S(15.3),5.5)),.5,.6,1.6);g3(t,S(19.42),4.2,3.5)},ov(t){wort('DAS VORRECHT DER GARDE',t,S(17.95),S(19.62),{sz:80,d:.6});wort('FÜR ALLE',t,S(19.62),B[3],{sz:96,d:.4})}});
// 4 Erden albaya, general ayrı
const S4=(()=>{const s=mkS(),d=desk(s);d.scale.setScalar(2);const a=[0,1,2,3].map(i=>{const m=put(s,'wf',{...RC,s:.60+.10*i},i*1.95);m.u.uC.value.set(0,0);return m});const g=plk('la',LC);g.position.set(8.0,0,.012);g.renderOrder=2;const q=shadow(1.75,.9,.08,.85);q.position.set(8.0,-.03,.004);s.add(q,g);return{s,a,g}})();
nw(B[3],B[4],{s:S4.s,cam:t=>hand(k3(t,[[S(20.4),-.1,-.12,0,1.5,-14,34,-1],[S(21.0),.35,-.14,0,1.75,-8,28,-.4],[S(22.65),5.2,-.14,0,1.95,4,26,.3],[S(24.9),5.75,-.12,0,1.60,2,24,.1],[S(26.0),7.9,-.10,0,1.55,-3,24,-.2],[S(27.9),8.1,-.10,0,1.28,4,28,.4]]),t,.5),up(t){lamp(lerp(.3,7.8,ss(S(21),S(26),t)),0,2.4,.7);po(.3,.45);for(const m of S4.a)m.lit(-.3,.45,.7,1.45);S4.g.lit(lerp(-.8,.5,up(t,S(25),3)),.5,.6,1.7)},
 ov(t,c){const f=(m,n,a,b,y=1190,x=1195)=>{const q=P2(m.px(x,y),c);T2(n,q[0],q[1],{sz:72,wt:700,sp:.12,al:'c',p:up(t,a,.4),a:1-ss(b-.3,b,t)})};f(S4.a[0],'REKRUT',S(20.8),S(22.2));f(S4.a[3],'OBERST',S(21.85),S(25.6));f(S4.g,'GENERAL',S(25.7),B[4],1190,1160)}});
nw(B[4],B[5],{s:G3.s,cam:t=>hand(k3(t,[[S(27.4),.1,-.02,0,1.35,6,26,.5],[S(28.8),.0,.02,0,1.8,2,30,.2],[S(30.7),.2,.5,0,5.2,-7,46,-.6],[S(31.7),.9,.4,0,4.4,-8,42,-.5],[S(32.9),2.02,-.06,0,1.75,-3,26,-.2],[S(34.6),2.06,-.10,0,1.5,2,24,.1]]),t,.6),up(t){lamp(0,0,4,.5);po(.3,.45);const k=ss(S(29.2),S(30.3),t);G3.c.u.uC.value.set(1,1-k);G3.c.lit(-.35,.45,.7,1.8);g3(t,S(28.95),5.4,99)},
 ov(t){wort('ZEICHEN DER ELITE',t,S(27.85),S(29.4),{sz:80,d:.5});wort('ZEICHEN DER GANZEN ARMEE',t,S(29.45),S(31.7),{sz:80,d:.6});wort('KEIN DIENSTGRAD',t,S(32.9),B[5],{sz:96,d:.5})}});
// 6 Çok dikkatli bakmak: portreden yakaya, yalnızca yaka ve apolet renklenir
const KR=foto('kram',1.15),KC={uT:{value:TEX.krc},uA:{value:0}};{const m=new T.Mesh(new T.PlaneGeometry(1.15,1.15/KR.p.asp),flat(`uniform sampler2D uT;uniform float uA,uFd,uDof;void main(){float bl=clamp((abs(vD-uFd)-.05)*uDof,0.,1.)*4.;vec4 s=texture2D(uT,vUv,bl);float y=dot(s.rgb,vec3(.3,.59,.11));gl_FragColor=vec4(max(mix(vec3(y),s.rgb,1.12),0.)*.90*lit(vP,vN),s.a*uA);}`,KC,{transparent:true}));m.position.z=.0078;m.renderOrder=2;KR.s.add(m)}
const kp=(x,y)=>KR.P((x-132)/1194,(y-424)/1772);
nw(B[5],B[6],{s:KR.s,cam:t=>hand(k3(t,[[S(34),...kp(700,1000),1.05,-8,22,-.6],[S(35.9),...kp(740,1180),.86,-3,18,-.2],[S(37.6),...kp(830,1450),.42,2,16,.2],[S(39.5),...kp(815,1475),.22,5,18,.5]]),t),dof:[.8],up(t){const k=ss(S(36),S(38),t);KC.uA.value=ss(S(34.9),S(36.1),t);lamp(lerp(0,.10,k),lerp(.1,-.12,k),lerp(1.1,.6,k),lerp(1.15,1.15,k));po(.6,.4)},ov(){}});
// 7 Ortadaki ince renk
const S7=(()=>{const s=mkS(),m=plk('wf',{s:.62});s.add(m);return{s,m}})();
nw(B[6],B[7],{s:S7.s,cam:t=>hand(k3(t,[[S(39),-.60,.19,0,.62,-24,44,-1.6],[S(41),-.42,.20,0,.46,-10,38,-.6],[S(42.6),-.28,.17,0,.52,0,30,0],[S(44),-.18,.06,0,.80,5,26,.4]]),t,.6),dof:[1.6],up(t){const k=ss(S(41.0),S(41.9),t);S7.m.u.uW.value.set(...mixc([.30,.31,.32],ROT,k));S7.m.lit(lerp(-1,.3,up(t,S(39),4.8)),.5,.50,1.05+.3*ss(S(41),S(41.6),t)*(1-ss(S(41.7),S(42.5),t)));po(.25,.45)},ov(t,c){wort('WAFFENFARBE',t,S(42.6),B[7],{sz:96,d:.5})}});
// 8 Reibert s. 79
const RB=(()=>{const s=mkS();desk(s);const p=page('r79'),b=book(.70,1.1,.05,.06,page(null),p);s.add(b);return{s,p,P:(u,v)=>{const q=b.pt(1,u,v);return[q.x,q.y,q.z]}}})();
const RL=bx('r79',392,1476,499,547);
nw(B[7],B[8],{s:RB.s,cam:t=>hand(k3(t,[[S(43.4),...RB.P(.46,.30),.80,-18,38,-1.6],[S(45),...RB.P(.48,.175),.42,-7,30,-.5],[S(46.8),...RB.P(.46,.165),.29,0,26,0],[S(49.1),...RB.P(.52,.165),.27,5,28,.5]]),t),dof:[1.2],up(t){lamp(.34,.36,.55,.95);RB.p.hl(t,[[RL,S(45.4),2.9]],null);po(.7,.45)},ov(){}});
// 9 Dört renk
const S9=(()=>{const s=mkS(),d=desk(s);d.scale.setScalar(2);return{s,a:[WEI,ROT,SCH,ROSA].map((c,i)=>{const m=put(s,'wf',{...RC,s:.62},i*2.05);m.c=c;return m})}})();
const F9=[['WEISS','INFANTERIE',49.0],['HOCHROT','ARTILLERIE',50.85],['SCHWARZ','PIONIERE',52.5],['ROSA','PANZERTRUPPE',54.0]];
nw(B[8],B[9],{s:S9.s,cam:t=>{const q=[];F9.forEach(([,,a],i)=>{q.push([S(a)+(i?.12:-.5),i*2.05-.22,.02,0,1.16,-7+i*2,32,-.5],[S(a)+[1.45,1.3,1.15,.9][i],i*2.05-.02,.0,0,1.06,-1+i*2,28,.1])});q.push([S(56.4),4.4,-.1,0,3.1,2,24,.1]);return hand(k3(t,q),t,.5)},up(t){const i=F9.findLastIndex(f=>t>=S(f[2])-.4);lamp(Math.max(0,i)*2.05,0,2.2,.7);po(.25,.45);S9.a.forEach((m,j)=>{const k=ss(S(F9[j][2])-.02,S(F9[j][2])+.4,t);m.u.uW.value.set(...mixc([.30,.31,.32],m.c,k));m.lit(-.35+.5*up(t,S(F9[j][2])-.4,2),.45,.62,1.35)})},
 ov(t){F9.forEach(([c,w,a],j)=>{const b=j<3?S(F9[j+1][2])-.26:B[9],al=1-ss(b-.2,b,t);if(t<S(a)-.1||al<=0)return;foot(al*ss(S(a)-.1,S(a)+.1,t),440,.84);const g=txt(w,60,700,.12);T2(c,W/2,H-196,{sz:120,wt:700,sp:.1,al:'c',p:up(t,S(a)+.02,.4),a:al});T2(w,W/2,H-92,{sz:60,wt:700,sp:.2,al:'c',p:up(t,S(a)+[.6,.45,.35,.7][j],.4),a:al,col:'#C4D4E4'})})}});
// 10 + 12 Omuz apoleti
const SK=(()=>{const s=mkS(),a=plk('sk'),b=plk('sk0');a.renderOrder=1;b.renderOrder=1;s.add(a,b);const q=shadow(.76,.44,.05,.9);q.renderOrder=2;const l=plk('pn',{e:[300,1060,300,1060],y:[300,740],r:.42});l.renderOrder=3;s.add(q,l);return{s,a,b,q,l}})();
nw(B[9],B[10],{s:SK.s,cam:t=>hand(k3(t,[[S(55.9),-.20,.62,0,.66,-20,46,-1.6],[S(57.6),-.02,.42,0,.98,-6,32,-.3],[S(59.2),.0,.05,0,1.12,2,26,0],[S(61.2),.02,-.12,0,.86,7,28,.5]]),t,.6),dof:[1.4],up(t){SK.b.visible=SK.q.visible=SK.l.visible=false;const k=ss(S(56.5),S(57.4),t);SK.a.u.uW.value.set(...mixc([.30,.31,.32],WEI,k));SK.a.lit(lerp(-.7,.6,up(t,S(56),5)),.55,.6,1.7);po(.25,.45)},
 ov(t,c){tag(c,SK.a.px(1090,1180),230,-120,'NUMMER DES REGIMENTS',t,S(59.4),B[10],{sz:56});tag(c,SK.a.px(490,720),-190,-90,'WAFFENFARBE',t,S(57.0),S(59.0),{sz:56})}});
// 11a Esir kaydı, 11b cephe kesimi
const PW=foto('pow',1.5),TB=foto('tab',1.4),BG=S(62.82);
nw(B[10],BG,{s:PW.s,cam:t=>hand(k3(t,[[S(60.6),...PW.P(.38,.42),.66,-8,22,-.6],[S(61.8),...PW.P(.50,.45),.72,-3,18,-.1],[S(63.2),...PW.P(.60,.44),.60,3,20,.3]]),t),dof:[.8],up(t){lamp(.05,.05,1.1,1.1);po(.7,.45)},ov(){}});
nw(BG,B[11],{s:TB.s,cam:t=>hand(k3(t,[[S(62.6),...TB.P(.58,.40),.80,-6,22,-.5],[S(63.4),...TB.P(.70,.34),.58,-1,18,0],[S(64.8),...TB.P(.80,.29),.36,4,20,.5]]),t),dof:[.8],up(t){lamp(.30,.22,.8,1.15);po(.6,.45)},ov(){}});
const fy=x=>.10*Math.sin(x*2.3+.4)+.045*Math.sin(x*6.1+1.),MP=(()=>{const s=mkS(),u={uP:{value:0},uK:{value:0}};s.add(new T.Mesh(new T.PlaneGeometry(6,4),flat(`uniform float uP,uK;float hh(vec2 p){return fb(p*1.5+4.)*.75+fb(p*4.+1.)*.25;}void main(){vec2 p=vP.xy;float e=.012,h=hh(p);vec3 n=normalize(vec3(h-hh(p+vec2(e,0.)),h-hh(p+vec2(0.,e)),e*1.3));float l=lit(vP,n);float f=.10*sin(p.x*2.3+.4)+.045*sin(p.x*6.1+1.),d=p.y-f;
 float g=.20+.10*h-.05*smoothstep(-.02,.02,d);float q=h*22.,w=fwidth(q);float ct=1.-smoothstep(w*.5,w*1.4,abs(fract(q)-.5)*1.);vec3 c=vec3(g)*vec3(.92,.98,1.08);c+=ct*.085;float sx=p.x/.52+.5,in0=step(floor(sx),.5)*step(-.5,floor(sx));float sw=1.-smoothstep(0.,.006,abs(fract(sx+.5)-.5)*.52);
 float on=smoothstep(0.,.02,uP*3.6-1.8-p.x);c+=sw*step(0.,d)*step(d,.42)*.22*on;c+=vec3(.35,.60,1.)*in0*step(0.,d)*(1.-smoothstep(.0,.46,d))*uK*.55;c*=l;
 float ln=1.-smoothstep(.006,.010,abs(d));c=mix(c,vec3(.80,.90,1.),ln*on);c+=vec3(.25,.45,.85)*exp(-abs(d)*26.)*on*.34;gl_FragColor=vec4(c,1.);}`,u)));return{s,u}})();
nw(B[11],B[12],{s:MP.s,cam:t=>hand(k3(t,[[S(64.2),-.35,.05,0,1.75,-16,48,-1],[S(65.7),-.05,.12,0,1.45,-5,42,-.3],[S(67.5),.02,.16,0,1.12,3,38,.3]]),t,.6),dof:[.5],up(t){lamp(0,.15,1.3,1.35);po(.5,.5);MP.u.uP.value=io(up(t,S(64.35),1.1));MP.u.uK.value=ss(S(65.5),S(66.0),t)},
 ov(t,c){const k=up(t,S(65.45),.35);for(let i=-2;i<=2;i++){const q=P2(V(i*.52,fy(i*.52)+.21,.01),c);T2('?',q[0],q[1],{sz:80,wt:700,sp:0,al:'c',p:up(t,S(64.75)+Math.abs(i)*.08,.3),a:i?.75:1-k,col:'#C4D4E4'});if(!i)T2('REGIMENT 75',q[0],q[1],{sz:62,wt:700,sp:.08,al:'c',p:up(t,S(65.5),.45),a:1})}T2('SCHEMATISCHE DARSTELLUNG',120,H-90,{sz:28,wt:600,sp:.14,a:.75,p:up(t,S(64.7),.6),col:'#C4D4E4'})}});
nw(B[12],B[13],{s:SK.s,cam:t=>hand(k3(t,[[S(67),-.05,-.10,0,1.0,10,30,.6],[S(69),.0,-.14,0,.94,3,28,.1],[S(71),.0,-.10,0,1.08,-3,26,-.2],[S(73),-.02,-.06,0,1.16,-8,28,-.5]]),t,.6),up(t){SK.q.visible=SK.l.visible=true;const a=io(up(t,S(68.75),.75)),b=io(up(t,S(71.2),.9)),y=lerp(-1.05,-.175,a)-b*.95;SK.l.position.set(0,y,.03);SK.q.position.set(.012,y-.02,.014);const g=t>S(70.4);SK.a.visible=!g;SK.b.visible=g;
  for(const m of[SK.a,SK.b]){m.u.uW.value.set(1,1,1);m.lit(-.35,.55,.6,1.7)}SK.l.lit(-.35,.6+.35,.62,2.3);po(.25,.45)},
 ov(t){wort('SEIT KRIEGSBEGINN VERDECKT',t,S(67.6),S(70.05),{sz:80,d:.5});const a=1-ss(B[13]-.35,B[13],t);if(t>S(70.0)){foot(a*ss(S(70),S(70.3),t),480,.86);T2('AB 1940',W/2,H-170,{sz:150,wt:700,sp:.04,al:'c',p:up(t,S(70.2),.45),a})}}});
// 13 El kitabı s. 20
const HB=(()=>{const s=mkS();desk(s);const p=page('hb20'),b=book(.684,1.1,.06,.05,p,page(null));s.add(b);return{s,b,p,P:(u,v)=>{const q=b.pt(-1,u,v);return[q.x,q.y,q.z]}}})();
nw(B[13],END,{s:HB.s,cam:t=>hand(k3(t,[[S(72.6),...HB.P(.62,.20),.34,18,36,1.4],[S(75),...HB.P(.52,.34),.44,8,28,.6],[S(77.6),...HB.P(.48,.52),.86,0,22,0],[S(79.4),...HB.P(.36,.60),.56,-4,22,-.3],[S(82.6),...HB.P(.25,.618),.27,-8,24,-.6]]),t),dof:[1.0],up(t){lamp(-.36,.02,.75,.98);HB.p.hl(t,[[bx('hb20',188,452,1296,1450),S(79.0),1.0]],null);po(.7,.45);PO.fade.value=1-ss(END-1.15,END-.1,t)},
 ov(t,c){const a=1-ss(S(78.3),S(78.7),t);if(t>S(75.9)&&a>0){foot(a*ss(S(75.9),S(76.2),t),460,.84);T2('1943',W/2,H-160,{sz:150,wt:700,sp:.04,al:'c',p:up(t,S(76.05),.5),a})}}});
export const frame=film(SH,[B[1],B[2],B[3],B[5],B[6],B[7],B[8],B[9],B[10],BG,B[11],B[12],B[13]],kapitel(3,'EIN ZEICHEN FÜR ALLE'));
window.SHB=B;
