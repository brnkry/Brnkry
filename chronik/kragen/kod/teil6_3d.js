// Kragen Teil 6 "Ausnahmen" (Luftwaffe, Waffen-SS, Tarnkleidung, Camp Ritchie). S(a) = ses -> sahne zamanı (ofs6.json)
window.KTEX=['desk','map','kt','kt_n','kt_m','sc','sc_n','sc_m','a2','a2_n','a3','a3_n','la','la_n','oz','oz_n','oz_m','ss','ss_n','lw','lw_n','mv','mv_n','pn','pn_n','wf','wf_n','wf_m','tb1','tb1_n','tb2','tb2_n','tb3','tb3_n','ard','pal','pst','gap','mk','mk_n','rn','rn_n'];
const {T,W,H,cl,ss,lerp,io,eo,up,K,L,F,PO,page,bx,flat,book,shadow,M,TEX}=await import('./motor3d.js');
const {X,V,hand,lamp,mkS,desk,txt,T2,P2,tag,foot,wort,cap,foto,plk,film,kapitel}=await import('./ortak.js');
const OF=await (await fetch('/a/ofs6.json')).json();
export const END=59.2,TOTAL=END;
const S=a=>{let o=OF[0][1];for(const[x,y]of OF)if(a>=x-.001)o=y;return a+o},k3=(t,q)=>{q.free=1;return K(t,q)},SH=[],nw=(a,b,o)=>{o.a=a;o.b=b;SH.push(o)};
const po=(s,b,so)=>{PO.shaft.value=s;PO.bloom.value=b;PO.soft.value=so||0};
const SC={e:[330,1270,330,1270],y:[40,1900],s:.8},AC={e:[180,1320,180,1320],y:[170,1330],s:.8},LW={e:[20,1480,20,1480],y:[60,1040],s:.95},LI={e:[180,2210,180,2210],y:[20,1180],s:.8},TB={e:[130,1370,130,1370],y:[380,1120],s:.7};
// kumaş parçası + gölge; üst üste katmanlar aynı yerde
const stk=(s,ns,o,x,y=0)=>{const w=(o.e[1]-o.e[0])/1000,h=(o.y[1]-o.y[0])/1000,q=shadow(w,h,.09,.9);q.material.depthTest=false;q.position.set(x+.02,y-.03,.004);s.add(q);return ns.map((n,i)=>{const m=plk(n,{...o});m.position.set(x,y,.012);m.renderOrder=2+i;s.add(m);return m})};
const star=(s,nm,m,x,y,k=.42)=>{const p=plk(nm,{s:.9}),v=new T.Vector3((x-800)/1000,(970-y)/1000,.004).add(m.position);p.position.copy(v);p.u.uE.value.set(0,420,0,420);p.u.uY.value.set(0,420);p.u.uZ.value.z=1;p.k=k;p.renderOrder=8;p.at=(t,a,i=1.5)=>{const e=eo(up(t,a,.45));p.scale.setScalar(k*lerp(1.7,1,e));p.u.uO.value=ss(a,a+.18,t);p.lit(-.25,.4,.5,i)};s.add(p);return p};

const lab=(m,c,s,t,a,b,dy,sz=50,sub)=>{const p=P2(m.position.clone().add(V(0,dy,0)),c),al=1-ss(b-.25,b,t);T2(s,p[0],p[1]+sz*.7,{sz,wt:700,sp:.1,al:'c',p:up(t,a,.45),a:al});if(sub)T2(sub,p[0],p[1]+sz*1.65,{sz:sz*.56,wt:600,sp:.16,al:'c',p:up(t,a+.2,.4),a:al,col:'#C4D4E4'})};
const big=s=>{const d=desk(s);d.scale.setScalar(2);return s};
// n Schwingen, ortalı sıra
const wing=(s,m,n)=>Array.from({length:n},(_,i)=>{const p=star(s,'mv',m,0,0,.56);p.position.set(m.position.x+(i-(n-1)/2)*.262,m.position.y,m.position.z+.004);p.u.uE.value.set(0,460,0,460);p.u.uY.value.set(0,240);return p});
const B=[0,3.02,11.45,15.92,19.52,21.2,27.75,31.72,34.05,40.05,43.95,47.46,49.95].map((a,i)=>i?S(a)-.1:0);B.push(END);
// 1 Yalnızca Heer
const S1=(()=>{const s=mkS(),m=plk('kt',{s:.8});s.add(m);return{s,m}})();
nw(B[0],B[1],{s:S1.s,cam:t=>hand(k3(t,[[0,.05,.10,0,.80,16,38,1.2],[S(1.6),.0,.02,0,1.15,6,30,.4],[S(3.4),-.04,-.02,0,1.40,-2,26,0]]),t,.6),dof:[1.0],up(t){po(.3,.45);PO.fade.value=ss(0,.5,t);S1.m.lit(lerp(.9,-.3,up(t,0,3.5)),.5,.75,1.9)},ov(t){wort('NUR FÜR DAS HEER',t,S(1.5),B[1]+.1,{d:.5})}});
// 2 Luftwaffe: Schwingen zählen
const R2=[['FLIEGER',7.75],['GEFREITER',8.3],['OBERGEFREITER',8.85],['HAUPTGEFREITER',9.4]];
const S2=(()=>{const s=big(mkS()),a=R2.map((_,i)=>stk(s,['lw'],LW,i*1.62)[0]);return{s,a,w:a.map((m,i)=>wing(s,m,i+1))}})();
nw(B[1],B[2],{s:S2.s,cam:t=>hand(k3(t,[[S(2.9),-.28,.12,0,.70,-20,42,-1.2],[S(5.2),-.06,.02,0,.95,-8,34,-.4],[S(7.0),.0,-.05,0,1.30,-2,28,0],[S(7.7),.35,-.08,0,1.75,0,25,0],[S(9.4),2.43,-.14,0,4.05,1,20,.1],[S(11.7),2.43,-.14,0,3.9,2,20,.2]]),t,.6),dof:[.7],up(t){lamp(lerp(0,2.4,ss(S(7.6),S(9.8),t)),0,lerp(1.6,3.4,ss(S(7.6),S(9.8),t)),.6);po(.3,.45);S2.a.forEach(m=>m.lit(lerp(-.7,-.2,up(t,S(3),8)),.45,.85,1.75));
  S2.w.forEach((q,i)=>q.forEach((p,j)=>p.at(t,i?S(8.05+(i-1)*.55+j*.13):S(7.35),1.5)))},
 ov(t,c){wort('LUFTWAFFE',t,S(3.5),S(6.2),{d:.45});foot(ss(S(7.5),S(7.9),t)*(1-ss(B[2]-.1,B[2]+.1,t)),380,.7);R2.forEach(([n,a],i)=>lab(S2.a[i],c,n,t,S(a),B[2]+.1,-.52,40,(i+1)+(i?' SCHWINGEN':' SCHWINGE')))}});
// 3 Waffen-SS: eigene Organisation (Matrosenkragen, Runen-Kragenspiegel)
const S3=(()=>{const s=big(mkS()),X0=[0,2.2,4.4,6.9],a=[['wf',LI],['lw',{...LW,s:.9}],['mk',LI],['rn',LI]].map(([n,o],i)=>stk(s,[n],o,X0[i])[0]);const w=wing(s,a[1],2);const g=s.children.filter(q=>q.position.x>6.5);return{s,a,w,g,x0:g.map(q=>q.position.x)}})();
nw(B[2],B[3],{s:S3.s,cam:t=>hand(k3(t,[[S(11.3),5.2,-.05,0,3.2,-8,30,-.6],[S(12.9),3.72,.0,0,5.9,-1,20,0],[S(16.2),3.72,.0,0,5.65,2,20,.2]]),t,.5),up(t){lamp(3.4,0,5.2,.6);po(.3,.45);const d=.42*io(up(t,S(12.4),1.2));S3.g.forEach((q,i)=>q.position.x=S3.x0[i]+d);S3.a.forEach((m,i)=>m.lit(-.4,.5,.9,[1.7,1.5,1.75,1.9][i]));S3.w.forEach(p=>p.at(t,-9,1.4))},
 ov(t,c){const e=B[3]+.1,al=1-ss(e-.25,e,t);['HEER','LUFTWAFFE','KRIEGSMARINE'].forEach((n,i)=>lab(S3.a[i],c,n,t,S(12.7+i*.15),e,-.62,38));lab(S3.a[3],c,'WAFFEN-SS',t,S(11.75),e,-.62,50,'EIGENE KRAGENSPIEGEL');
  const L0=P2(S3.a[0].position.clone().add(V(-1.0,.72,0)),c),R0=P2(S3.a[2].position.clone().add(V(1.0,.72,0)),c),k=io(up(t,S(12.9),.7));if(k>0){X.save();X.globalAlpha=al;X.strokeStyle='#A9C4E6';X.lineWidth=3;X.beginPath();X.moveTo(L0[0],L0[1]+16);X.lineTo(L0[0],L0[1]);X.lineTo(lerp(L0[0],R0[0],k),lerp(L0[1],R0[1],k));if(k>=1)X.lineTo(R0[0],R0[1]+16);X.stroke();X.restore();T2('WEHRMACHT',(L0[0]+R0[0])/2,(L0[1]+R0[1])/2-46,{sz:58,wt:700,sp:.14,al:'c',p:up(t,S(13.2),.45),a:al})}}});
// 4 An der Front: Kragen verdeckt
const AR=foto('ard',1.2),PL=foto('pal',1.7);
nw(B[3],B[4],{s:AR.s,cam:t=>hand(k3(t,[[S(15.7),...AR.P(.45,.36),.98,-6,18,-.5],[S(17.6),...AR.P(.36,.26),.72,-2,16,-.1],[S(19.9),...AR.P(.30,.20),.46,3,16,.3]]),t),dof:[.8],up(t){lamp(-.12,.32,.95,1.0);po(.5,.4)},ov(t){cap('KRAGEN NICHT ZU SEHEN',t,S(17.4),B[4]+.1,.55)}});
nw(B[4],B[5],{s:PL.s,cam:t=>hand(k3(t,[[S(19.3),...PL.P(.66,.36),.78,-5,18,-.4],[S(21.6),...PL.P(.80,.34),.50,2,16,.2]]),t),dof:[.8],up(t){lamp(.42,.2,.9,1.25);po(.5,.4)},ov(){}});
// 5 Ab 1942: grüne Balken
const R5=[['UNTEROFFIZIER','EIN BALKEN',25.4],['UNTERFELDWEBEL','ZWEI BALKEN',25.75],['FELDWEBEL','DREI BALKEN',26.1]];
const S5=(()=>{const s=big(mkS());return{s,a:[1,2,3].map((n,i)=>stk(s,['tb'+n],TB,i*1.4)[0])}})();
nw(B[5],B[6],{s:S5.s,cam:t=>hand(k3(t,[[S(21.0),-.25,.10,0,.62,-20,42,-1.2],[S(23.4),.0,.0,0,.92,-8,34,-.4],[S(24.4),.35,-.04,0,1.3,-3,28,0],[S(25.5),1.4,-.10,0,2.5,1,24,.1],[S(28.0),1.4,-.10,0,2.32,4,24,.3]]),t,.6),dof:[.9],up(t){lamp(lerp(0,1.4,ss(S(24),S(25.8),t)),0,2.4,.6);po(.3,.45);S5.a.forEach(m=>m.lit(lerp(-.7,0,up(t,S(21.2),6.5)),.45,.8,2.1))},
 ov(t,c){wort('AB 1942',t,S(21.6),S(24.3),{sz:120,d:.5});foot(ss(S(25.5),S(25.9),t)*(1-ss(B[6]-.1,B[6]+.1,t)),380,.7);R5.forEach(([n,d,a],i)=>lab(S5.a[i],c,n,t,S(a),B[6]+.1,-.40,44,d))}});
// 6 Alles auf einmal
const S6=(()=>{const s=big(mkS()),I=[['wf',LI,0,.0,.05],['sc',SC,1.75,-.2,-.12],['a3',AC,3.05,.45,.10],['lw',LW,-1.75,.35,-.08],['tb3',TB,3.1,-.75,-.06],['la',{...LI,s:.9},-.1,1.25,-.05],['oz',{...SC,s:.7},-1.7,-1.35,.14],['a2',AC,.05,-1.3,-.09],['kt',{e:[100,2300,100,2300],y:[60,1440],s:.8},4.9,.1,.07],['tb1',TB,1.6,1.35,.08],['lw',LW,3.3,1.75,-.07],['a3',AC,-3.2,-.35,.05]];
 const a=I.map(([n,o,x,y,r])=>{const m=stk(s,[n],o,x,y)[0];m.rotation.z=r;s.children.at(-2).rotation.z=r;return m});const w=[...wing(s,a[3],3),...wing(s,a[10],2)];w.forEach((p,i)=>{const m=i<3?a[3]:a[10],d=p.position.x-m.position.x;p.position.x=m.position.x+d*Math.cos(m.rotation.z);p.position.y=m.position.y+d*Math.sin(m.rotation.z);p.rotation.z=m.rotation.z});return{s,a,w}})();
nw(B[6],B[7],{s:S6.s,cam:t=>hand(k3(t,[[S(27.5),.1,.02,0,1.25,-14,34,-1],[S(29.4),.45,.10,0,2.9,-5,28,-.3],[S(32),.65,.10,0,3.9,3,26,.3]]),t,.6),dof:[.5],up(t){lamp(.6,.1,4.2,.55);po(.3,.45);S6.a.forEach(m=>m.lit(-.4+.3*Math.sin(t*.8),.5,.9,1.75));S6.w.forEach(p=>p.at(t,-9,1.5))},ov(){}});
// 7 Wieder in Camp Ritchie
const S7=(()=>{const s=mkS();desk(s,-.012);const mm=flat(`uniform sampler2D tP;uniform float uFd,uDof;void main(){vec4 q=texture2D(tP,vUv);float g=mix(q.r,q.g,clamp((abs(vD-uFd)-.10)*uDof,0.,1.));g*=.96+.08*fb(vUv*vec2(420.,240.));gl_FragColor=vec4(vec3(.99,1.,1.)*g*lit(vP,vec3(0,0,1)),1.);}`,{tP:{value:TEX.map}});const m=new T.Mesh(new T.PlaneGeometry(3.84,2.16),mm);s.add(m);const sd=shadow(3.84,2.16,.08,.9);sd.position.z=-.008;s.add(sd);
 const c=document.createElement('canvas');c.width=1800;c.height=1000;const x=c.getContext('2d'),tx=new T.CanvasTexture(c);tx.minFilter=T.LinearMipmapLinearFilter;tx.anisotropy=8;tx.premultiplyAlpha=false;const q=new T.Mesh(new T.PlaneGeometry(.6,1/3),flat(`uniform sampler2D tI;void main(){vec4 q=texture2D(tI,vUv);float g=.72+.45*vn(vUv*vec2(900.,500.));gl_FragColor=vec4(q.rgb*lit(vP,vec3(0,0,1))*1.05,clamp(q.a*g,0.,1.));}`,{tI:{value:tx}},{transparent:true,depthWrite:false}));q.position.set(-.261+.1,.2757,.001);q.renderOrder=3;s.add(q);return{s,x,tx}})();
nw(B[7],B[8],{s:S7.s,cam:t=>hand(k3(t,[[S(31.4),-.05,.20,0,1.15,-14,42,-1],[S(33.0),-.17,.262,0,.74,-4,34,-.2],[S(34.4),-.17,.268,0,.70,1,32,.1]]),t),dof:[.9],up(t){lamp(-.18,.25,.75,1.05);po(.6,.4);const x=S7.x,k=io(up(t,S(32.3),.8));x.clearRect(0,0,1800,1000);x.lineCap='round';x.strokeStyle=x.fillStyle='rgb(16,50,130)';x.lineWidth=17;x.beginPath();for(let i=0;i<=70*k;i++){const a=.3-i/70*6.45;x[i?'lineTo':'moveTo'](600+Math.cos(a)*112,500+Math.sin(a)*100)}if(k>0)x.stroke();x.font='700 150px Saira';x.letterSpacing='6px';x.globalAlpha=up(t,S(32.95),.45);x.fillText('CAMP RITCHIE',735,640);x.globalAlpha=1;S7.tx.needsUpdate=true},ov(){}});
// 8 20.000 und 2.000: 1 figür = 100 asker
const S8=(()=>{const s=mkS();desk(s);return{s}})(),SEL=new Set([7,19,31,38,46,58,63,77,84,92,101,113,118,129,140,147,156,168,179,193]);
nw(B[8],B[10],{s:S8.s,cam:t=>hand(k3(t,[[S(34),0,0,0,2.2,-8,26,-.4],[S(44.2),.2,.1,0,1.7,4,22,.3]]),t,.6),up(t){lamp(.2,.1,1.6,.42);po(.5,.4)},
 ov(t){const e=1-ss(B[10]-.1,B[10]+.1,t),k=ss(S(40.35),S(41.1),t),z=1+.02*up(t,S(34),10);X.save();X.translate(W/2,H/2);X.scale(z,z);X.translate(-W/2,-H/2);
  for(let i=0;i<200;i++){const c=i%20,r=i/20|0,p=eo(up(t,S(34.05)+c*.055+r*.09,.5));if(p<=0)continue;const x=800+c*51,y=196+r*66,h=SEL.has(i);X.globalAlpha=e*p*(h?lerp(.78,1,k):lerp(.78,.20,k));X.fillStyle=h&&k>0?`rgb(${lerp(214,150,k)|0},${lerp(224,200,k)|0},${lerp(236,255,k)|0})`:'#D6E0EC';if(h&&k>0){X.shadowColor='rgba(120,175,250,.9)';X.shadowBlur=18*k}else X.shadowBlur=0;X.beginPath();X.arc(x,y-13,8,0,7);X.fill();X.beginPath();X.roundRect(x-14,y-1,28,31,[13,13,3,3]);X.fill()}X.restore();
  const a1=e*(1-ss(S(40.05),S(40.35),t)),a2=e;T2('20.000',120,400,{sz:190,wt:700,sp:.02,p:up(t,S(34.12),.5),a:a1});T2('AUSGEBILDETE SOLDATEN',126,540,{sz:46,wt:700,sp:.1,p:up(t,S(36.0),.6),a:a1,col:'#C4D4E4'});T2('FÜR DEN NACHRICHTENDIENST',126,604,{sz:46,wt:700,sp:.1,p:up(t,S(38.0),.6),a:a1,col:'#C4D4E4'});
  T2('2.000',120,400,{sz:190,wt:700,sp:.02,p:up(t,S(40.5),.5),a:a2,col:'#A9C4E6'});T2('JÜDISCHE FLÜCHTLINGE',126,540,{sz:46,wt:700,sp:.1,p:up(t,S(41.7),.5),a:a2});T2('AUS DEUTSCHLAND',126,604,{sz:46,wt:700,sp:.1,p:up(t,S(42.8),.45),a:a2});
  T2('EINE FIGUR = 100 SOLDATEN, GERUNDET',126,870,{sz:30,wt:600,sp:.12,p:up(t,S(35.6),.6),a:e*.8,col:'#C4D4E4'})}});
B.splice(9,1);
// 9 Gefangene zeigen ihren Dienstgrad
const PS=foto('pst',1.5);
nw(B[9],B[10],{s:PS.s,cam:t=>hand(k3(t,[[S(43.7),...PS.P(.55,.24),1.02,-7,20,-.5],[S(45.6),...PS.P(.48,.42),.88,-2,18,0],[S(47.8),...PS.P(.36,.62),.60,3,18,.3]]),t),dof:[.8],up(t){lamp(0,lerp(.35,-.05,up(t,S(44.4),3)),1.1,1.15);po(.6,.4)},ov(t){cap('UNIFORMEN LESEN',t,49.15,B[10]+.1,.35)}});
// 10 Litze für Litze, Stern für Stern: US-Lehrtafel
const GA=foto('gap',1.6);
const BX=S(48.72);
nw(B[10],BX,{s:GA.s,cam:t=>hand(k3(t,[[S(47.2),...GA.P(.72,.815),.46,-7,18,-.4],[S(49.0),...GA.P(.54,.812),.42,-2,16,0]]),t),dof:[.35],up(t){lamp(.15,-.65,.6,1.25);po(.6,.4)},ov(){}});
nw(BX,B[11],{s:GA.s,cam:t=>hand(k3(t,[[S(48.5),...GA.P(.76,.37),.50,-3,16,-.2],[S(50.2),...GA.P(.79,.32),.43,3,16,.2]]),t),dof:[.35],up(t){lamp(.48,.35,.6,1.25);po(.6,.4)},ov(){}});
nw(B[11],END,{s:GA.s,cam:t=>hand(k3(t,[[S(49.7),...GA.P(.90,.66),.70,8,24,.6],[S(51.6),...GA.P(.78,.60),1.15,2,20,.2],[END,...GA.P(.55,.50),1.9,-3,18,-.2]]),t),dof:[.7],up(t){const k=ss(S(50),S(53.5),t);lamp(lerp(.62,.1,k),lerp(-.3,0,k),lerp(.8,1.7,k),1.1);po(.6,.4);PO.fade.value=1-ss(END-1.1,END-.05,t)},ov(t){cap('LEHRTAFEL DER US-ARMY',t,S(51.2),END-.7,.6)}});
const {kesit,pre}=await import('./kesit.js');export {pre};
// Fünfte US-Armee, Italien, Mart/Nisan 1945: sorgu merkezi
kesit(SH,39.2,42.3,'vz',{f:110,k:[.96,.86,.45,.45],ov(t){cap('US-VERHÖRZENTRUM, ITALIEN 1945',t,39.5,42.35,.6)}});
kesit(SH,B[9],48.95,'vh',{f:85,k:[.96,.87,.6,.5],ov(t){cap('VERHÖR, ITALIEN 1945',t,47.2,49.0,.4)}});
export const frame=film(SH,[B[1],B[2],B[3],B[5],B[6],B[7],B[8],39.2,B[9],B[10]],kapitel(6,'AUSNAHMEN'));
window.SHB=B;
