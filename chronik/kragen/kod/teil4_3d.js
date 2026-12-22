// Kragen Teil 4 "Feldgrau auf Feldgrau". S(a) = ses zamanı -> sahne zamanı (nefes payları ses4_3d.py ile aynı: ofs4.json)
window.KTEX=['desk','gz','gz_n','gz_m','gk','gk_n','gk_m','gm','gm_n','gm_m','gf4','gf4_n','gf4_m','wf','wf_n','wf_m','sk0','sk0_n','sk0_m','pz','pzr','kn','war','p1','p2','p3','p4','p5','p6','p7','p8','po2','fb','fbc','hb4','hbt'];
const {T,W,H,cl,ss,lerp,io,eo,up,K,L,F,PO,page,bx,fr,flat,book,card,shadow,M,TEX}=await import('./motor3d.js');
const {X,V,hand,lamp,mkS,desk,txt,T2,P2,tag,years,foot,kademe,wort,cap,foto,plk,film,kapitel}=await import('./ortak.js');
const js=async f=>await (await fetch(f)).json(),OF=await js('/a/ofs4.json'),TIK=await js('/a/tik4.json'),LJ=await js('/img/hbl10.json');
export const END=73.2,TOTAL=END;
const S=a=>{let o=OF[0][1];for(const[x,y]of OF)if(a>=x-.001)o=y;return a+o},k3=(t,q)=>{q.free=1;return K(t,q)},SH=[],nw=(a,b,o)=>{o.a=a;o.b=b;SH.push(o)};
const po=(s,b,so)=>{PO.shaft.value=s;PO.bloom.value=b;PO.soft.value=so||0};
const ROT=[.46,.012,.010],ROSA=[.80,.20,.31],WEI=[1,1,1],SCH=[.018,.018,.02],GRUEN=[.10,.24,.20],MAUS=[.27,.275,.28],mixc=(a,b,k)=>a.map((v,i)=>lerp(v,b[i],k));
const RC={e:[300,2090,300,2090],y:[120,1080]};
const put=(s,nm,o,x,y=0)=>{const m=plk(nm,o);m.position.set(x,y,.012);m.renderOrder=2;const q=shadow(1.79,.96,.07,.85);q.material.depthTest=false;q.position.set(x+.02,y-.03,.004);s.add(q);m.sh=q;s.add(m);return m};
const B=[0,7.1,15.22,19.2,24.15,30.22,34.65,42.3,44.3,51.0,59.85,64.45].map((a,i)=>i?S(a)-.12:0);B.push(END);
// üst üste kumaşlar: renk geçişi soldan sağa yayılır
const stk=(...n)=>{const s=mkS(),a=n.map((k,i)=>{const m=plk(k,{s:i&&k!='gk'?.35:.62});m.renderOrder=i+1;s.add(m);return m});return{s,a}};
// 1 Yaka 1935'te koyu yeşil olur
const S1=stk('gz','gk');
nw(B[0],B[1],{s:S1.s,cam:t=>hand(k3(t,[[0,-.52,.12,0,.62,-22,42,-1.6],[2.2,-.30,.06,0,.78,-10,36,-.6],[S(4.6),-.16,.02,0,.92,-3,30,-.1],[S(7.4),.02,-.02,0,1.04,4,25,.4]]),t,.6),dof:[1.2],up(t){po(.3,.45);PO.fade.value=ss(0,.5,t);const k=ss(S(5.2),S(6.2),t);S1.a[1].u.uO.value=k;S1.a.forEach((m,i)=>{m.u.uW.value.set(...WEI);m.lit(lerp(-.9,.35,up(t,0,7.4)),.5,.58,i?1.5+.5*ss(S(5.3),S(6),t)*(1-ss(S(6.1),S(7),t)):1.15)})},
 ov(t){const q=kademe(TIK[0]),a=ss(.25,.5,t)*(1-ss(S(3.3),S(3.7),t));if(a>0)years(q.yr,t,a,[[1935,'']],0,q.y,q.hit?16:0);wort('DUNKELGRÜNER KRAGEN',t,S(5.2),B[1],{sz:88,d:.6})}});
// 2 Panzertruppe: yalnızca biye renklenir
const PZ=foto('pz',1.0),PC={uT:{value:TEX.pzr},uA:{value:0}},ovl=(R,w,u,fs,un)=>{const m=new T.Mesh(new T.PlaneGeometry(w,w/R.p.asp),flat(fs,un,{transparent:true}));m.position.z=.0078;m.renderOrder=2;R.s.add(m);return m};
ovl(PZ,1.0,0,`uniform sampler2D uT;uniform float uA,uFd,uDof;void main(){float bl=clamp((abs(vD-uFd)-.05)*uDof,0.,1.)*4.;vec4 s=texture2D(uT,vUv,bl);gl_FragColor=vec4(vec3(1.02,.40,.58)*(.35+s.r*.85)*lit(vP,vN),s.a*uA);}`,PC);
nw(B[1],B[2],{s:PZ.s,cam:t=>hand(k3(t,[[S(6.9),...PZ.P(.50,.33),1.02,-8,20,-.6],[S(9.6),...PZ.P(.50,.40),.84,-3,17,-.1],[S(11.8),...PZ.P(.50,.60),.60,2,16,.1],[S(14.2),...PZ.P(.70,.60),.26,5,18,.3],[S(15.5),...PZ.P(.735,.605),.18,8,19,.5]]),t),dof:[.8],up(t){PC.uA.value=ss(S(12.6),S(13.9),t);const k=ss(S(11),S(14),t);lamp(lerp(0,.18,k),lerp(.12,-.12,k),lerp(1.0,.5,k),1.15);po(.6,.4)},ov(t){cap('PANZERTRUPPE, 1941',t,S(7.6),S(11.6))}});
// 3 Leibhusar, Knötel um 1899
const KN=foto('kn',1.0),kp=(x,y)=>KN.P((x*1.6-30)/1132,(y*1.6-34)/1528);
KN.p.uniforms.uShade.value=1.05;
nw(B[2],B[3],{s:KN.s,cam:t=>hand(k3(t,[[S(15.0),...kp(582,155),.20,-10,22,-.6],[S(16.2),...kp(560,175),.26,-6,20,-.3],[S(17.7),...kp(385,560),1.27,0,14,0],[S(19.5),...kp(380,600),1.17,3,14,.2]]),t),dof:[.8],up(t){const k=ss(S(16.2),S(17.8),t);lamp(lerp(.24,.0,k),lerp(.42,.05,k),lerp(.6,1.1,k),1.0);const b=(x0,x1,y0,y1)=>[(x0*1.6-30)/1132,(y0*1.6-34)/1528,(x1*1.6-30)/1132,(y1*1.6-34)/1528];KN.p.hl(t,[[b(52,608,896,940),S(17.15),.9]],null);po(.7,.42)},ov(t){}});
// 4 Varşova 1939
const WA=foto('war',1.7);
nw(B[3],B[4],{s:WA.s,cam:t=>hand(k3(t,[[S(19.0),...WA.P(.50,.47),1.02,5,18,.4],[S(21.5),...WA.P(.48,.47),.95,1,15,.1],[S(24.6),...WA.P(.45,.47),.82,-3,14,-.3]]),t),dof:[.6],up(t){lamp(-.05,.02,1.05,1.1);po(.5,.4)},ov(t){cap('WARSCHAU, 1939',t,S(19.75),B[4]+.1,.6)}});
// 5 Millionen: Porträts auf dem Tisch
const WL=(()=>{const s=mkS();desk(s);const R=[-.05,.035,-.02,.045,.03,-.04,.05,-.025];const c=[1,3,4,2,5,7,6,8].map((n,i)=>{const p=page('p'+n),g=card(.80,1.045,p,.006);g.position.set((i%4-1.5)*.94+(i>3?.10:-.06),(i>3?-.60:.60)+[.03,-.03,.02,-.04][i%4],0);g.rotation.z=R[i];s.add(g);return g});return{s,c}})();
nw(B[4],B[5],{s:WL.s,cam:t=>hand(k3(t,[[S(23.9),-.52,.62,0,.72,-9,24,-.8],[S(25.6),-.30,.40,0,1.35,-5,24,-.4],[S(28.2),.0,-.34,0,2.2,0,22,0],[S(30.6),.05,-.42,0,2.4,3,22,.2]]),t),dof:[.5],up(t){const k=ss(S(24),S(27.5),t);lamp(lerp(-.5,0,k),lerp(.6,.05,k),lerp(.7,2.0,k),1.1);po(.5,.4)},
 ov(t){const a=1-ss(B[5]-.3,B[5],t);if(t>S(24.4)&&a>0){foot(a*ss(S(24.4),S(24.8),t),480,.95);T2('MEHR ALS',W/2,H-262,{sz:52,wt:700,sp:.16,al:'c',p:up(t,S(24.55),.4),a,col:'#C4D4E4'});T2('17 MILLIONEN',W/2,H-168,{sz:132,wt:700,sp:.05,al:'c',p:up(t,S(24.8),.7),a});T2('DIE MEISTEN IM HEER',W/2,H-66,{sz:50,wt:700,sp:.14,al:'c',p:up(t,S(28.85),.6),a,col:'#C4D4E4'})}}});
// 6 Alte Machart: Faden für Faden
const MK=(()=>{const s=mkS(),m=plk('wf',{s:.62});s.add(m);return{s,m}})();
nw(B[5],B[6],{s:MK.s,cam:t=>hand(k3(t,[[S(30),-.66,.30,0,.26,-20,46,-1.2],[S(32.2),-.38,.22,0,.32,-10,42,-.6],[S(34.9),-.02,.12,0,.46,-2,36,0]]),t,.6),dof:[1.8],up(t){MK.m.u.uW.value.set(...ROT);MK.m.lit(lerp(-.95,.1,up(t,S(30),5)),.52,.42,1.15);po(.2,.45)},
 ov(t){const a=1-ss(B[6]-.3,B[6],t);if(t<S(32.5)||a<=0)return;foot(a*ss(S(32.5),S(32.9),t),460,.86);T2('ZU LANGSAM',W/2-60,H-150,{sz:96,wt:700,sp:.1,al:'r',p:up(t,S(32.8),.45),a});T2('ZU TEUER',W/2+60,H-150,{sz:96,wt:700,sp:.1,p:up(t,S(33.86),.4),a})}});
// 7 Fabrik: gleiche Stücke auf dem Band, die Farben verschwinden
const FB=(()=>{const s=mkS(),d=desk(s);d.scale.setScalar(2);const C=[WEI,ROT,ROSA,SCH],a=[];for(let j=-1;j<=1;j++)for(let i=0;i<11;i++){const m=put(s,'wf',{...RC,s:.62},0);m.j=j;m.i=i;m.c=C[(i+j*2+4)%4];a.push(m)}return{s,a}})();
const T7=S(34.65)+.25,ST=1.0;
nw(B[6],B[7],{s:FB.s,cam:t=>hand(k3(t,[[S(34.4),-.2,.05,0,1.5,-12,40,-.8],[S(36.8),.0,.0,0,2.3,-6,36,-.4],[S(39.6),.1,.0,0,3.1,-1,34,0],[S(42.6),.0,.02,0,2.0,4,30,.4]]),t,.6),up(t){lamp(0,0,3.6,.5);po(.25,.45);const u=Math.max(0,(t-T7)/ST),n=Math.min(8,Math.floor(u)),q=n>=8?8:n+ss(0,.85,u-n);for(const m of FB.a){let x=(m.i*2.0+(m.j?-1:1)*q*.9+(m.j?1:0))%22;if(x<0)x+=22;x-=11;const y=m.j*1.14;m.position.x=x;m.position.y=y;m.sh.position.set(x+.02,y-.03,.004);m.u.uW.value.set(...mixc(m.c,GRUEN,ss(S(41.0)+Math.abs(x)*.05,S(41.55)+Math.abs(x)*.05,t)));m.lit(-.3-x*.35,.5,.95,1.75*Math.exp(-x*x*.035))}},
 ov(t){wort('AUS DER FABRIK',t,S(38.4),S(40.6),{sz:92,d:.6})}});
// 8 Die Farbe bleibt an der Schulter
const SK=(()=>{const s=mkS(),b=plk('sk0');s.add(b);return{s,b}})();
nw(B[7],B[8],{s:SK.s,cam:t=>hand(k3(t,[[S(42.1),-.24,.44,0,.56,-20,44,-1.4],[S(43.2),-.05,.30,0,.92,-7,32,-.3],[S(44.6),.0,.18,0,1.04,1,28,.1]]),t,.6),dof:[1.4],up(t){SK.b.u.uW.value.set(...mixc([.30,.31,.32],ROT,ss(S(42.4),S(43.0),t)));SK.b.lit(lerp(-.7,.4,up(t,S(42),3)),.6,.62,1.7);po(.25,.45)},ov(t,c){tag(c,SK.b.px(1105,900),110,-110,'WAFFENFARBE',t,S(42.75),B[8]+.1,{sz:60})}});
// 9 Einheitslitze, dann feldgrauer Kragen
const S9=stk('gk','gm','gf4');
nw(B[8],B[9],{s:S9.s,cam:t=>hand(k3(t,[[S(44),-.60,.22,0,.50,-22,42,-1.4],[S(46.6),-.34,.16,0,.64,-9,36,-.5],[S(48.6),-.16,.06,0,.84,-3,30,-.1],[S(51.4),.0,-.02,0,1.04,4,25,.4]]),t,.6),dof:[1.2],up(t){const a=ss(S(46.6),S(47.4),t),b=ss(S(49.5),S(50.4),t),[g,m,f]=S9.a;m.u.uO.value=a;f.u.uO.value=b;g.u.uW.value.set(...ROT);m.u.uW.value.set(...MAUS);f.u.uW.value.set(...MAUS);const x=lerp(-.95,.35,up(t,S(44),7));g.lit(x,.5,.58,1.5);m.lit(x,.5,.58,2.7);f.lit(x,.5,.58,2.6);po(.25,.45)},
 ov(t){wort('EINHEITSLITZE',t,S(47.3),S(49.35),{sz:92,d:.5});wort('FELDGRAUER KRAGEN',t,S(49.75),B[9]+.1,{sz:92,d:.5})}});
// 10 Handbuch S. 4
const HB=(()=>{const s=mkS();desk(s);const p=page('hb4'),b=book(.68,1.1,.03,.07,page('hbt'),p);s.add(b);return{s,p,P:(u,v)=>{const q=b.pt(1,u,v);return[q.x,q.y,q.z]}}})();
const wd=(l,a,b)=>{const w=LJ[l].slice(a,b);return fr('hb4',w[0][0],w[w.length-1][2],Math.min(...w.map(q=>q[1])),Math.max(...w.map(q=>q[3])),6)},Li=LJ.findIndex(l=>l.some(w=>w[4]=='rarely')),i0=LJ[Li-1].findIndex(w=>w[4]=='is');
HB.p.tr(0,'(Werden nicht mehr ausgegeben und\nsind an der Front kaum noch zu finden)',.50,.815,.90);
nw(B[9],B[10],{s:HB.s,cam:t=>hand(k3(t,[[S(50.8),...HB.P(.50,.62),.86,-14,34,-1.2],[S(53),...HB.P(.52,.84),.46,-6,30,-.5],[S(55),...HB.P(.53,.875),.41,-2,28,0],[S(60.2),...HB.P(.50,.872),.395,4,27,.5]]),t),dof:[1.2],up(t){lamp(.35,lerp(-.1,-.38,ss(S(51),S(53.5),t)),.58,.92);HB.p.hl(t,[[wd(Li-1,i0),S(54.9),1.7],[wd(Li,0,8),S(57.2),1.7]],[S(56.9),.5]);HB.p.trp(t,S(57.3));po(.7,.45)},ov(){}});
// 11 Grau auf Grau
const PO2=foto('po2',1.2);
nw(B[10],B[11],{s:PO2.s,cam:t=>hand(k3(t,[[S(59.6),...PO2.P(.50,.33),.98,-7,20,-.5],[S(61.4),...PO2.P(.50,.40),.78,-3,17,-.1],[S(63.2),...PO2.P(.56,.50),.40,2,16,.2],[S(64.8),...PO2.P(.565,.51),.33,4,17,.4]]),t),dof:[.8],up(t){const k=ss(S(61),S(63),t);lamp(lerp(0,.06,k),lerp(.15,.0,k),lerp(1.1,.6,k),1.15);po(.6,.4)},ov(t){wort('KEINE TRUPPENGATTUNG MEHR',t,S(62.6),B[11]+.1,{sz:80,d:.6})}});
// 12 Drei Stellen an einer echten Feldbluse
const BL=foto('fb',1.2),BC={uT:{value:TEX.fbc},uA:{value:0}},bp=(x,y)=>BL.P(x/1887,y/2600);
ovl(BL,1.2,0,`uniform sampler2D uT;uniform float uA,uFd,uDof;void main(){float bl=clamp((abs(vD-uFd)-.05)*uDof,0.,1.)*4.;vec4 s=texture2D(uT,vUv,bl);float y=dot(s.rgb,vec3(.3,.59,.11));gl_FragColor=vec4(max(mix(vec3(y),s.rgb*vec3(.94,1.,1.02),.95),0.)*.92*lit(vP,vN),s.a*uA);}`,BC);
nw(B[11],END,{s:BL.s,cam:t=>hand(k3(t,[[S(64.2),...bp(830,500),.52,-6,20,-.5],[S(65.6),...bp(900,640),.80,-2,17,-.1],[S(67.6),...bp(960,720),.92,2,16,.1],[END,...bp(960,730),.86,4,16,.3]]),t),dof:[.6],up(t){BC.uA.value=ss(S(64.7),S(65.7),t);lamp(0,.25,1.05,1.05);po(.5,.4);PO.fade.value=1-ss(END-1.0,END-.05,t)},
 ov(t,c){const v=(x,y)=>V(...bp(x,y)),e=END-.5;tag(c,v(640,560),-130,130,'KRAGENRAND',t,S(65.7),e,{sz:62});tag(c,v(1400,470),250,-120,'SCHULTER',t,S(66.05),e,{sz:62});tag(c,v(1565,1095),230,60,'ÄRMEL',t,S(66.4),e,{sz:62})}});
const {kesit,pre}=await import('./kesit.js');export {pre};
kesit(SH,B[3],22.85,'war',{f:95,k:[.96,.88,.5,.45],ov:SH.find(q=>q.a==B[3]).ov});
export const frame=film(SH,[B[1],B[3],B[4],B[6],B[7],B[8],B[9],B[10],B[11]],kapitel(4,'FELDGRAU AUF FELDGRAU'));
window.SHB=B;
