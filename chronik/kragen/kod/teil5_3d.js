// Kragen Teil 5 "Drei Blicke". S(a) = ses zamanı -> sahne zamanı (nefes payları ses5_3d.py ile aynı: ofs5.json)
window.KTEX=['desk','kt0','kt0_n','kt0_m','kt','kt_n','kt_m','s0','s0_n','s0_m','su','su_n','su_m','sc','sc_n','sc_m','ss','ss_n','sg','sg_n','a1','a1_n','a2','a2_n','a3','a3_n','co0','co0_n','co0_m','co','co_n','co_m','oc','oc_n','oc_m','ol','ol_n','ol_m','oz','oz_n','oz_m','la','la_n','wn','of','hb22','hbt'];
const {T,W,H,cl,ss,lerp,io,eo,up,K,L,F,PO,page,bx,flat,book,shadow,M,TEX}=await import('./motor3d.js');
const {X,V,hand,lamp,mkS,desk,txt,T2,P2,tag,foot,wort,cap,foto,plk,film,kapitel}=await import('./ortak.js');
const OF=await (await fetch('/a/ofs5.json')).json();
export const END=76.8,TOTAL=END;
const S=a=>{let o=OF[0][1];for(const[x,y]of OF)if(a>=x-.001)o=y;return a+o},k3=(t,q)=>{q.free=1;return K(t,q)},SH=[],nw=(a,b,o)=>{o.a=a;o.b=b;SH.push(o)};
const po=(s,b,so)=>{PO.shaft.value=s;PO.bloom.value=b;PO.soft.value=so||0};
const SC={e:[330,1270,330,1270],y:[40,1900],s:.8},AC={e:[180,1320,180,1320],y:[170,1330],s:.8};
// kumaş parçası + gölge; üst üste katmanlar aynı yerde
const stk=(s,ns,o,x,y=0)=>{const w=(o.e[1]-o.e[0])/1000,h=(o.y[1]-o.y[0])/1000,q=shadow(w,h,.09,.9);q.material.depthTest=false;q.position.set(x+.02,y-.03,.004);s.add(q);return ns.map((n,i)=>{const m=plk(n,{...o});m.position.set(x,y,.012);m.renderOrder=2+i;s.add(m);return m})};
const star=(s,nm,m,x,y,k=.42)=>{const p=plk(nm,{s:.9}),v=new T.Vector3((x-800)/1000,(970-y)/1000,.004).add(m.position);p.position.copy(v);p.u.uE.value.set(0,420,0,420);p.u.uY.value.set(0,420);p.u.uZ.value.z=1;p.k=k;p.renderOrder=8;p.at=(t,a,i=1.5)=>{const e=eo(up(t,a,.45));p.scale.setScalar(k*lerp(1.7,1,e));p.u.uO.value=ss(a,a+.18,t);p.lit(-.25,.4,.5,i)};s.add(p);return p};
// "n | WORT": hangi bakış
const blick=(n,s,t,a,b)=>{const al=1-ss(b-.35,b,t);if(t<a-.25||al<=0)return;foot(al*ss(a-.25,a+.2,t),440,.84);if(t<a)return;const q=txt(s,96,700,.12),w=q.w+130,x=W/2-w/2;T2(n,x,H-150,{sz:170,wt:700,sp:0,p:up(t,a,.35),a:al,col:'#A9C4E6'});X.save();X.globalAlpha=al;X.fillStyle='#A9C4E6';X.fillRect(x+104,H-212,3,124*io(up(t,a+.1,.45)));X.restore();T2(s,x+134,H-146,{sz:96,wt:700,sp:.12,p:up(t,a+.2,.55),a:al})};
const B=[0,11.06,15.61,27.71,33.03,39.56,44.51,51.56,53.78,57.41,64.28].map((a,i)=>i?S(a)-.12:0);B.push(END);
// 1 Kragenrand: Tresse kenar boyunca açılır
const S1=(()=>{const s=mkS(),a=['kt0','kt'].map((n,i)=>{const m=plk(n,{s:.75});m.renderOrder=i+1;s.add(m);return m});return{s,a}})();
nw(B[0],B[1],{s:S1.s,cam:t=>hand(k3(t,[[0,-.36,.36,0,.70,-20,42,-1.4],[S(2.4),-.45,.30,0,.88,-12,36,-.8],[S(4.0),-.62,-.18,0,.90,-7,32,-.4],[S(5.9),-.18,-.18,0,1.15,-2,28,0],[S(8.0),.0,-.02,0,1.42,2,24,.2],[S(11.3),.04,.0,0,1.34,5,24,.5]]),t,.6),dof:[1.0],up(t){po(.3,.45);PO.fade.value=ss(0,.5,t);S1.a[1].u.uV.value=1.03*io(up(t,S(2.75),3.0));S1.a.forEach(m=>m.lit(lerp(-1.1,.4,up(t,S(1),9)),.55,.75,2.0))},
 ov(t){blick('1','KRAGENRAND',t,S(1.32),S(3.6));wort('DIE TRESSE',t,S(5.78),S(7.55),{d:.45});wort('UNTEROFFIZIERE',t,S(7.8),B[1]+.1,{d:.6})}});
// 2 El kitabı s. 22: apoletler
const HB=(()=>{const s=mkS();desk(s);const p=page('hb22'),b=book(.68,1.1,.04,.07,page('hbt'),p);s.add(b);return{s,p,P:(u,v)=>{const q=b.pt(1,u,v);return[q.x,q.y,q.z]}}})();
nw(B[1],B[2],{s:HB.s,cam:t=>hand(k3(t,[[S(10.8),...HB.P(.50,.22),.80,-14,34,-1.2],[S(12.6),...HB.P(.62,.30),.52,-6,28,-.4],[S(16),...HB.P(.66,.50),.40,4,26,.4]]),t),dof:[1.0],up(t){lamp(.42,lerp(.30,.02,up(t,S(11),4.6)),.52,.95);po(.7,.45)},ov(t){blick('2','SCHULTERKLAPPE',t,S(12.3),B[2]+.1)}});
// 3 Beş rütbe: solda liste birikir
const S3=(()=>{const s=mkS(),d=desk(s);d.scale.setScalar(1.6);const a=stk(s,['s0','su','sc'],SC,0);const st=[star(s,'ss',a[0],800,1470),star(s,'ss',a[0],800,860),star(s,'ss',a[0],878,1470)];return{s,a,st}})();
const R3=[['UNTEROFFIZIER','UNTEN OFFEN',17.36],['UNTERFELDWEBEL','RINGSUM GESCHLOSSEN',20.24],['FELDWEBEL','EIN STERN',22.82],['OBERFELDWEBEL','ZWEI STERNE',24.6],['STABSFELDWEBEL','DREI STERNE',26.24]];
nw(B[2],B[3],{s:S3.s,cam:t=>hand(k3(t,[[S(15.4),-.30,-.55,0,1.05,-14,34,-.8],[S(17.0),-.62,-.32,0,1.55,-7,28,-.4],[S(18.7),-.55,-.42,0,1.35,-3,28,-.1],[S(20.6),-.62,-.36,0,1.48,0,26,0],[S(23.0),-.68,-.24,0,1.62,2,24,.1],[S(24.6),-.76,-.06,0,1.86,3,22,.2],[S(28),-.80,-.04,0,1.92,5,22,.4]]),t,.6),dof:[.6],up(t){lamp(-.5,-.1,1.8,.55);po(.3,.45);const[a,b,c]=S3.a;b.u.uV.value=1.03*io(up(t,S(15.75),1.3));c.u.uV.value=1.03*io(up(t,S(18.8),.75));for(const m of S3.a)m.lit(lerp(-.7,.5,up(t,S(15.6),12)),.45,.85,2.0);
  S3.st[0].at(t,S(21.76));S3.st[1].at(t,S(24.08));S3.st[2].at(t,S(25.95));const k=io(up(t,S(25.75),.5));S3.st[0].position.x=lerp(0,-.078,k);const e=up(t,S(26.0),.4);S3.st[2].position.x=lerp(.16,.078,eo(e))},
 ov(t){const a=ss(S(17.0),S(17.4),t)*(1-ss(B[3]-.3,B[3],t));if(a<=0)return;X.save();X.globalAlpha=a;const g=X.createLinearGradient(0,0,1150,0);g.addColorStop(0,'rgba(2,4,8,.86)');g.addColorStop(.6,'rgba(2,4,8,.6)');g.addColorStop(1,'rgba(2,4,8,0)');X.fillStyle=g;X.fillRect(0,0,1150,H);X.restore();
  const j=R3.findLastIndex(r=>t>=S(r[2])-.02);R3.forEach(([n,d,a0],i)=>{const p=up(t,S(a0),.5);if(p<=0)return;const y=250+i*150,on=i==j?1:lerp(1,.52,ss(S(R3[i+1][2]),S(R3[i+1][2])+.3,t));X.save();X.globalAlpha=a*on;X.fillStyle='#A9C4E6';X.fillRect(120,y-46,4,104*io(p));X.restore();T2(n,146,y-10,{sz:72,wt:700,sp:.08,p,a:a*on});T2(d,148,y+44,{sz:34,wt:600,sp:.18,p:up(t,S(a0)+.2,.45),a:a*on,col:'#C4D4E4'})})}});
// 4 Gerçek fotoğraf: sol üst kolda iki Winkel
const WN=foto('wn',1.6);
nw(B[3],B[4],{s:WN.s,cam:t=>hand(k3(t,[[S(27.4),...WN.P(.60,.38),1.0,-8,20,-.6],[S(29.4),...WN.P(.68,.36),.80,-3,17,-.2],[S(31.4),...WN.P(.78,.33),.50,1,16,.1],[S(33.3),...WN.P(.815,.335),.30,5,17,.4]]),t),dof:[.8],up(t){const k=ss(S(29.5),S(32),t);lamp(lerp(.12,.50,k),lerp(.12,.20,k),lerp(1.2,.7,k),1.15);po(.6,.4)},ov(t){blick('3','ÄRMEL',t,S(28.7),S(31.3));cap('LINKER OBERARM',t,S(31.5),B[4]+.1,.5)}});
// 5 Oberschütze, Gefreiter, Obergefreiter
const S5=(()=>{const s=mkS(),d=desk(s);d.scale.setScalar(1.6);const a=['a1','a2','a3'].map((n,i)=>stk(s,[n],AC,i*1.5)[0]);const st=star(s,'ss',a[0],800,970,.78);return{s,a,st}})(),R5=[['OBERSCHÜTZE','EIN STERN',34.3],['GEFREITER','EIN WINKEL',36.05],['OBERGEFREITER','ZWEI WINKEL',38.15]];
nw(B[4],B[5],{s:S5.s,cam:t=>hand(k3(t,[[S(32.8),-.10,-.10,0,1.25,-12,34,-.7],[S(35.4),.0,-.16,0,1.42,-4,27,-.1],[S(36.35),1.46,-.16,0,1.42,-2,26,0],[S(37.5),1.52,-.16,0,1.38,1,26,.1],[S(38.35),2.98,-.16,0,1.42,2,26,.1],[S(39.9),3.02,-.16,0,1.36,5,27,.4]]),t,.6),dof:[.5],up(t){lamp(1.5,0,3.2,.55);po(.3,.45);S5.st.at(t,S(33.65));S5.a.forEach(m=>m.lit(-.45,.5,.8,1.9))},
 ov(t){R5.forEach(([n,d,a0],i)=>{const b=i<2?S([35.8,37.8][i]):B[5]+.1,al=1-ss(b-.25,b,t);if(t<S(a0)-.2||al<=0)return;foot(al*ss(S(a0)-.2,S(a0)+.1,t),440,.86);T2(n,W/2,H-176,{sz:104,wt:700,sp:.1,al:'c',p:up(t,S(a0),.45),a:al});T2(d,W/2,H-84,{sz:46,wt:700,sp:.2,al:'c',p:up(t,S(a0)+.2,.4),a:al,col:'#C4D4E4'})})}});
// 6 Merkt euch: ein Winkel, ein Stern
const S6=(()=>{const s=mkS(),d=desk(s);d.scale.setScalar(1.6);const a=stk(s,['a2'],AC,-.85)[0],b=stk(s,['sc'],{...SC,y:[760,1900]},.85)[0];const st=star(s,'ss',b,800,970+360-190);return{s,a,b,st}})();
nw(B[5],B[6],{s:S6.s,cam:t=>hand(k3(t,[[S(39.3),-.35,-.10,0,1.75,-7,28,-.5],[S(41.2),-.08,-.15,0,1.98,-2,24,-.1],[S(45),.02,-.17,0,1.86,4,23,.3]]),t,.6),up(t){lamp(0,0,2.4,.55);po(.3,.45);const k=ss(S(40.2),S(40.6),t),q=ss(S(41.25),S(41.65),t);S6.a.lit(-.4,.45,.8,.5+1.6*k);S6.b.lit(-.4,.45,.8,.5+1.6*q);S6.st.at(t,-9,.7+1.4*q)},
 ov(t,c){const f=(m,n,a)=>{const p=P2(m.position.clone().add(V(0,-.60,0)),c);T2(n,p[0],p[1]+62,{sz:72,wt:700,sp:.12,al:'c',p:up(t,a,.45),a:1-ss(B[6]-.1,B[6]+.1,t)})};foot(ss(S(40),S(40.4),t),380,.7);f(S6.a,'EIN WINKEL',S(40.3));f(S6.b,'EIN STERN',S(41.4))}});
// 7 Der Spieß
const S7=(()=>{const s=mkS();desk(s);const o={e:[266,1434,314,1386],y:[60,1640],r:1.0,s:.8};return{s,a:stk(s,['co0','co'],o,0)}})();
nw(B[6],B[7],{s:S7.s,cam:t=>hand(k3(t,[[S(44.2),-.20,.28,0,1.0,-16,34,-1],[S(46.4),-.04,.12,0,1.25,-6,28,-.3],[S(49),.0,.02,0,1.5,0,25,0],[S(52),.03,-.02,0,1.42,5,25,.4]]),t,.6),dof:[.8],up(t){lamp(-.1,.1,1.5,.75);po(.3,.45);S7.a[1].u.uV.value=1.03*io(up(t,S(44.8),1.7));S7.a.forEach(m=>m.lit(lerp(-.8,-.1,up(t,S(44.4),7)),.35,.95,2.3))},
 ov(t){wort('NUR EINER IN DER KOMPANIE',t,S(46.95),S(48.62),{sz:80,d:.55});wort('HAUPTFELDWEBEL',t,S(48.72),S(50.7),{d:.5});wort('„DER SPIESS“',t,S(50.8),B[7]+.1,{d:.4})}});
// 8 Offiziere: 1944 esirleri, sonra işlenmiş şerit
const OG=foto('of',1.9);
nw(B[7],B[8],{s:OG.s,cam:t=>hand(k3(t,[[S(51.3),...OG.P(.46,.36),.80,-6,18,-.5],[S(52.8),...OG.P(.66,.33),.58,-1,16,0],[S(54.1),...OG.P(.79,.30),.40,3,16,.3]]),t),dof:[.8],up(t){const k=ss(S(51.5),S(53.5),t);lamp(lerp(-.05,.5,k),.15,1.0,1.15);po(.6,.4)},ov(t){cap('GEFANGENE OFFIZIERE, 1944',t,S(51.7),B[8]+.1,.5)}});
const S9=(()=>{const s=mkS(),m=plk('oc',{s:.8});s.add(m);return{s,m}})();
nw(B[8],B[9],{s:S9.s,cam:t=>hand(k3(t,[[S(53.5),-.66,.26,0,.44,-22,44,-1.4],[S(55.6),-.36,.18,0,.62,-9,36,-.5],[S(57.8),-.10,.04,0,.95,2,28,.2]]),t,.6),dof:[1.5],up(t){po(.25,.45);S9.m.u.uW.value.set(1,1,1);S9.m.lit(lerp(-1,.3,up(t,S(53.6),4.2)),.52,.55,1.45)},ov(t){wort('IN SILBER GESTICKT',t,S(56.1),B[9]+.1,{sz:88,d:.5})}});
// 9 Silbergeflecht: glatt und geflochten
const S10=(()=>{const s=mkS(),d=desk(s);d.scale.setScalar(2);const a=[0,1,2,3,4,5].map(i=>{const m=stk(s,[i<3?'ol':'oz'],{...SC,s:.72},i*1.12+(i>2?.5:0))[0];m.u.uW.value.set(1,1,1);return m}),st=[[1,1470],[2,1470],[2,900],[4,1470],[5,1470],[5,960]].map(([i,y])=>star(s,'sg',a[i],800,y));return{s,a,st}})();
const N10=['LEUTNANT','OBERLEUTNANT','HAUPTMANN','MAJOR','OBERSTLEUTNANT','OBERST'],T10=[60.0,60.25,60.6,62.6,62.8,63.1];
nw(B[9],B[10],{s:S10.s,cam:t=>hand(k3(t,[[S(57.1),-.12,.45,0,.75,-16,40,-1],[S(58.8),.10,.22,0,1.25,-7,32,-.3],[S(60.3),1.10,-.14,0,2.30,-2,22,0],[S(61.5),1.14,-.14,0,2.28,0,22,0],[S(63.05),4.92,-.14,0,2.30,2,22,.1],[S(64.7),4.98,-.14,0,2.22,4,22,.3]]),t,.6),up(t){lamp(lerp(1.1,5,ss(S(61.5),S(63.05),t)),0,2.8,.6);po(.3,.45);S10.a.forEach(m=>m.lit(-.4+.25*Math.sin(t*.7),.5,.85,1.35));S10.st.forEach(p=>p.at(t,-9,1.7))},
 ov(t,c){const a=1-ss(B[10]-.1,B[10]+.1,t);wort('SILBERGEFLECHT',t,S(58.6),S(59.95),{sz:92,d:.45});foot(ss(S(59.9),S(60.2),t)*a,300,.6);S10.a.forEach((m,i)=>{const p=P2(m.position.clone().add(V(0,-1.0,0)),c);T2(N10[i],p[0],p[1]+20,{sz:50,wt:700,sp:.08,al:'c',p:up(t,S(T10[i]),.35),a})})}});
// 10 Generale: Larisch
const S11=(()=>{const s=mkS(),m=plk('la');s.add(m);return{s,m}})();
nw(B[10],END,{s:S11.s,cam:t=>hand(k3(t,[[S(64),-.55,.16,0,.62,-22,42,-1.4],[S(66.2),-.25,.06,0,.95,-9,32,-.5],[S(68.4),.0,-.06,0,1.24,0,25,0],[END,.04,-.06,0,1.14,5,24,.4]]),t,.6),dof:[1.2],up(t){po(.3,.5);S11.m.lit(lerp(-1,.6,up(t,S(64.2),7)),.5,.6,1.7);PO.fade.value=1-ss(END-1.0,END-.05,t)},ov(t){wort('GENERALE',t,S(64.58),S(66.5),{d:.45});wort('REGIMENT VON LARISCH',t,S(67.7),END-.4,{sz:88,d:.6})}});
const {kesit,pre}=await import('./kesit.js');export {pre};
// 200.000. esir (Feldwebel), Belçika, Kasım 1944: Tresse yakada; Beaugency 1944: subaylar
const S1ov=SH.find(q=>q.a==0).ov;
kesit(SH,7.35,B[1],'tr',{f:130,k:[.96,.80,.62,.72],ov:S1ov});
kesit(SH,B[8],60.35,'of',{f:85,k:[.96,.80,.70,.45]});
export const frame=film(SH,[7.35,B[1],B[2],B[4],B[6],B[8],B[9],B[10]],kapitel(5,'DREI BLICKE'));
window.SHB=B;
