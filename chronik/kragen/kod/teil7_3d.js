// Kragen Teil 7 "Zwei Fotos" + Schluss. S(a) = ses -> sahne zamanı (ofs7.json)
window.KTEX=['desk','nv','nv_n','nv_m','bk','bk_n','bk_m','man','man_bg','man_mask','gf','gf_bg','gf_mask','litze','litze_n','bra','bw','krp','r41'];
const {T,W,H,cl,ss,lerp,io,eo,up,K,L,F,PO,page,bx,flat,book,card,man,litze,shadow,M,TEX}=await import('./motor3d.js');
const {X,V,hand,lamp,mkS,desk,txt,T2,P2,tag,foot,wort,cap,foto,plk,film,kapitel}=await import('./ortak.js');
const OF=await (await fetch('/a/ofs7.json')).json();
export const END=76.0,TOTAL=END;
const S=a=>{let o=OF[0][1];for(const[x,y]of OF)if(a>=x-.001)o=y;return a+o},k3=(t,q)=>{q.free=1;return K(t,q)},SH=[],nw=(a,b,o)=>{o.a=a;o.b=b;SH.push(o)};
const po=(s,b,so)=>{PO.shaft.value=s;PO.bloom.value=b;PO.soft.value=so||0};
const LI={e:[180,2210,180,2210],y:[20,1180],s:.8};
// kumaş parçası + gölge; üst üste katmanlar aynı yerde
const stk=(s,ns,o,x,y=0)=>{const w=(o.e[1]-o.e[0])/1000,h=(o.y[1]-o.y[0])/1000,q=shadow(w,h,.09,.9);q.material.depthTest=false;q.position.set(x+.02,y-.03,.004);s.add(q);return ns.map((n,i)=>{const m=plk(n,{...o});m.position.set(x,y,.012);m.renderOrder=2+i;s.add(m);return m})};
const star=(s,nm,m,x,y,k=.42)=>{const p=plk(nm,{s:.9}),v=new T.Vector3((x-800)/1000,(970-y)/1000,.004).add(m.position);p.position.copy(v);p.u.uE.value.set(0,420,0,420);p.u.uY.value.set(0,420);p.u.uZ.value.z=1;p.k=k;p.renderOrder=8;p.at=(t,a,i=1.5)=>{const e=eo(up(t,a,.45));p.scale.setScalar(k*lerp(1.7,1,e));p.u.uO.value=ss(a,a+.18,t);p.lit(-.25,.4,.5,i)};s.add(p);return p};
const kp=a=>a.map(([x,y])=>[x/1.3846+150,y/1.3846+1330]);
const OUT={ly:[[994,1424],[1000,1428],[979,1529],[966,1529]],lz:[[1004,1434],[1015,1439],[995,1557],[982,1549]],
 kr:kp([[1176,0],[1205,15],[1230,90],[1226,250],[1197,440],[1180,450],[1108,325]]),kl:kp([[552,58],[534,130],[514,250],[498,400],[498,428],[520,415],[560,330],[590,285]]),
 sr:kp([[1328,75],[1350,48],[1570,62],[1690,160],[1732,210],[1735,292],[1700,292],[1590,235],[1400,175],[1340,130],[1328,75]]),sl:kp([[70,330],[82,250],[180,150],[345,120],[385,72],[408,74],[408,130],[372,210],[230,265],[95,352],[70,330]]),
 ar:[[1396,1556],[1445,1640],[1482,1740],[1508,1860],[1528,1990]],al:[[208,1600],[172,1700],[146,1830],[128,1990]]};
OUT.gv=[[1314,1845],[1327,1850],[1382,1962],[1437,1826],[1450,1828],[1387,2000],[1377,2000],[1312,1868],[1314,1845]];OUT.gl=[[692,1150],[750,1242],[712,1290],[706,1280],[680,1196],[692,1150]];OUT.gr=[[994,1143],[1025,1186],[983,1287],[934,1250],[994,1143]];
function trace(c,k,p,a,cl0,lw=2.2,ob){if(p<=0||a<=0)return;const q=OUT[k].map(v=>P2(ob.px(...v),c));if(cl0)q.push(q[0]);const d=[0];for(let i=1;i<q.length;i++)d.push(d[i-1]+Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]));const D=d[d.length-1];
 X.save();X.globalAlpha=a;X.lineJoin=X.lineCap='round';X.strokeStyle='rgba(222,234,250,.95)';X.lineWidth=lw;X.shadowColor='rgba(128,170,230,.95)';X.shadowBlur=20;X.setLineDash([D*p,D*2]);X.beginPath();if(k[0]=='a'){X.moveTo(...q[0]);for(let i=1;i<q.length-1;i++)X.quadraticCurveTo(...q[i],(q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2)}else q.forEach((v,i)=>X[i?'lineTo':'moveTo'](...v));X.stroke();X.restore()}
function num(c,n,s,v,dx,dy,t,t0,a,ob,L2=235){const p=io(up(t,t0,.7));if(p<=0)return;const[x,y]=P2(ob.px(...v),c),x1=x+dx,y1=y+dy,g=dx<0?-1:1,L1=Math.hypot(dx,dy),d=p*(L1+L2),k=Math.min(1,d/L1);
 X.save();X.globalAlpha=a*.9;X.strokeStyle='#C4D4E4';X.lineWidth=2;X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=8;X.beginPath();X.moveTo(x,y);X.lineTo(x+dx*k,y+dy*k);if(d>L1)X.lineTo(x1+g*(d-L1),y1);X.stroke();X.restore();
 const X0=g>0?x1+14:x1-L2;T2(String(n),X0,y1-62,{sz:104,wt:700,sp:0,p:up(t,t0+.25,.5),a});T2(s,X0+70,y1-34,{sz:40,wt:700,sp:.12,p:up(t,t0+.35,.55),a,col:'#C4D4E4'})}

const pulse=(t,a)=>ss(a,a+.18,t)*(1-ss(a+.25,a+1.1,t));
const DUO=(()=>{const s=mkS(),f=man(),g=man('gf',-.02,.34);f.position.x=.66;g.position.set(-.67,-.10,.02);g.scale.setScalar(1.04);g.children[0].visible=false;f.children[0].position.x=-.66;s.add(f,g);s.updateMatrixWorld(true);return{s,f,g}})();
const look=(x,y,r,p)=>{DUO.f.u.uS.value.set(x,y,r,p);DUO.g.u.uS.value.set(x,y,r,p)};
const gC=(x,y,h)=>[-.67+1.04*(x-876)/1000,-.10+1.04*(1168-y)/1000,.06,h*1.04/1000],fC=(x,y,h)=>[.66+(x-876)/1000,(1168-y)/1000,.06,h/1000];
const B=[0,13.0,25.9,33.5,36.98,39.62,44.6,46.85,49.38,58.0,61.0].map((a,i)=>i?S(a)-.1:0);B.push(END);
// kimlik kartı: fotoğraftan okunan üç bakış, sonuç altta
function karte(t,x,ti,rows,res,tr,a,b){const al=ss(a,a+.35,t)*(1-ss(b-.3,b,t));if(al<=0)return;const w=640,r=x>W/2;X.save();X.globalAlpha=al;const g=r?X.createLinearGradient(x-330,0,x+60,0):X.createLinearGradient(x+w+330,0,x+w-60,0);g.addColorStop(0,'rgba(2,4,8,0)');g.addColorStop(1,'rgba(2,4,8,.88)');X.fillStyle=g;r?X.fillRect(x-330,0,W-x+330,H):X.fillRect(0,0,x+w+330,H);X.restore();
 T2(ti,x,236,{sz:40,wt:600,sp:.26,p:up(t,a+.1,.5),a:al,col:'#A9C4E6'});rows.forEach(([n,k,v,t0,q],i)=>{const y=350+q*150,p=up(t,t0,.45);if(p<=0)return;T2(n,x,y+14,{sz:116,wt:700,sp:0,p,a:al,col:'#A9C4E6'});X.save();X.globalAlpha=al;X.fillStyle='rgba(169,196,230,.8)';X.fillRect(x+76,y-34,3,94*io(p));X.restore();T2(k,x+100,y-14,{sz:32,wt:600,sp:.18,p:up(t,t0+.1,.4),a:al,col:'#C4D4E4'});T2(v,x+100,y+34,{sz:54,wt:700,sp:.06,p:up(t,t0+.2,.45),a:al})});
 const k=io(up(t,tr-.15,.5));X.save();X.globalAlpha=al;X.fillStyle='#A9C4E6';X.fillRect(x,798,w*k,3);X.restore();T2(res,x,866,{sz:112,wt:700,sp:.05,p:up(t,tr,.5),a:al})}
// 1 Gefreiter: tek sürekli çekim
nw(B[0],B[1],{s:DUO.s,cam:t=>hand(k3(t,[[0,.02,-.16,.06,1.9,4,0,.3,1],[S(1.6),-.02,-.17,.06,1.62,1,0,.1,1],[S(3.6),...gC(1010,1235,520),-3,0,-.2,1],[S(4.7),...gC(1030,1240,480),-1,0,0,1],[S(5.8),...gC(1360,1250,440),2,0,.1,1],[S(7.0),...gC(1270,1270,520),2,0,.1,1],[S(8.7),...gC(1330,1560,900),0,0,0,1],[S(10.4),...gC(1490,1885,470),-2,0,-.2,1],[S(11.4),...gC(1480,1860,520),-2,0,-.1,1],[S(13.2),...gC(1210,1290,1050),1,0,.2,1]]),t,.6),
 up(t){const g=DUO.g.u;PO.fade.value=ss(0,.5,t);g.uC.value.set(up(t,S(5.1),.6),up(t,S(10.3),.6),up(t,S(3.3),.6));g.uG.value.set(pulse(t,S(5.2)),pulse(t,S(10.4)),pulse(t,S(3.4)));DUO.f.u.uC.value.set(0,0,0);const l=K(t,[[0,0,-.1,1.4],[S(1.8),-.3,-.1,1.1],[S(3.6),-.62,-.15,.6],[S(5.8),-.35,-.18,.55],[S(8.6),-.4,-.4,.8],[S(10.4),-.15,-.85,.55],[S(13),-.6,-.1,.8]]);look(l[0],l[1],l[2],1.0);po(.45,.5)},
 ov(t,c){const e=1-ss(S(8.0),S(8.4),t);trace(c,'gl',io(up(t,S(3.4),.7)),1-ss(S(4.7),S(5.1),t),0,2.2,DUO.g);trace(c,'gr',io(up(t,S(3.4),.7)),1-ss(S(4.7),S(5.1),t),0,2.2,DUO.g);trace(c,'gv',io(up(t,S(10.35),.7)),1-ss(S(11.4),S(11.9),t),0,2.6,DUO.g);
  karte(t,1210,'FOTO 1',[['1','KRAGENRAND','KEINE TRESSE',S(3.9),0],['2','SCHULTER','KEINE TRESSE',S(5.5),1],['3','LINKER ÄRMEL','EIN WINKEL',S(10.4),2]],'GEFREITER',S(11.55),S(2.55),B[1]+.1);wort('MANNSCHAFTEN',t,S(7.55),S(9.7),{sz:64,d:.45})}});
// 2 Feldwebel
nw(B[1],B[2],{s:DUO.s,cam:t=>hand(k3(t,[[S(12.6),...fC(640,1230,1050),-4,0,-.3,1],[S(14.4),...fC(790,1470,560),2,0,.1,1],[S(16.0),...fC(800,1480,500),1,0,0,1],[S(17.6),...fC(1090,1460,460),-2,0,-.1,1],[S(19.7),...fC(1150,1465,380),-3,0,-.1,1],[S(20.7),...fC(840,1330,800),-1,0,0,1],[S(22.6),...fC(1160,1760,820),1,0,.1,1],[S(24.0),...fC(1140,1740,840),1,0,.1,1],[S(26.3),...fC(700,1380,1150),-2,0,-.2,1]]),t,.6),
 up(t){const f=DUO.f.u;f.uC.value.set(up(t,S(14.0),.7),up(t,S(16.6),.6),0);f.uG.value.set(pulse(t,S(14.2)),pulse(t,S(16.8))+.8*pulse(t,S(19.5)),0);DUO.g.u.uC.value.set(0,0,0);const l=K(t,[[S(12.7),.5,.0,.8],[S(14.4),.72,-.32,.6],[S(17.8),1.0,-.3,.55],[S(20.7),.6,-.1,.7],[S(22.6),1.05,-.6,.7],[S(26),.6,-.1,.9]]);look(l[0],l[1],l[2],1.0);po(.45,.5)},
 ov(t,c){const d=1-ss(S(15.7),S(16.1),t),q=1-ss(S(20.0),S(20.4),t);trace(c,'kr',io(up(t,S(14.2),1.0)),d,1,2.2,DUO.f);trace(c,'kl',io(up(t,S(14.2),1.0)),d,1,2.2,DUO.f);trace(c,'sr',io(up(t,S(16.9),1.0)),q,0,2.2,DUO.f);
  karte(t,110,'FOTO 2',[['1','KRAGENRAND','TRESSE',S(14.45),0],['2','SCHULTER','GESCHLOSSEN, EIN STERN',S(17.4),1],['3','LINKER ÄRMEL','LEER',S(22.35),2]],'FELDWEBEL',S(20.6),S(12.9),B[2]+.1)}});
// 3 Gleiche Streifen
nw(B[2],B[3],{s:DUO.s,cam:t=>hand(k3(t,[[S(25.6),.02,-.10,.06,1.60,4,0,.3,1],[S(28.0),.0,-.13,.06,1.26,1,0,0,1],[S(31),.0,-.14,.06,1.34,-1.5,0,0,1],[S(34),.0,-.08,.06,1.22,-4,0,-.3,1]]),t,.6),up(t){const f=DUO.f.u,g=DUO.g.u;f.uC.value.set(up(t,S(26.1),.7),up(t,S(26.1),.7),0);g.uC.value.set(0,up(t,S(26.1),.7),up(t,S(26.1),.7));f.uG.value.set(pulse(t,S(26.5)),0,0);g.uG.value.set(0,0,pulse(t,S(26.5)));look(0,-.12,1.35,1.0);po(.45,.5)},
 ov(t,c){const a=1-ss(S(31.6),S(32.1),t),q=io(up(t,S(26.4),.8)),e=B[3]+.1;for(const[k,o,m]of[['gl',0,DUO.g],['gr',0,DUO.g],['ly',1,DUO.f],['lz',1,DUO.f]])trace(c,k,q,1-ss(e-.3,e,t),o,2.2,m);foot(ss(S(27.4),S(27.8),t)*(1-ss(e-.2,e,t)),420,.88);for(const[m,s]of[[DUO.g,'GEFREITER'],[DUO.f,'FELDWEBEL']]){const x=P2(m.px(870,1168),c)[0];T2(s,x,H-118,{sz:58,wt:700,sp:.12,al:'c',p:up(t,S(27.5),.45),a})}wort('SOLDATEN DES HEERES',t,S(32.2),e,{sz:92,d:.45})}});
// 4 Nach 1945: Licht geht aus
const LZ=(()=>{const s=mkS(),m=litze();s.add(m);return{s,m}})();
nw(B[3],B[4],{s:LZ.s,cam:t=>hand(k3(t,[[S(33.2),-.30,.05,0,.62,-18,44,-1.4],[S(37.2),.05,.0,0,.95,4,34,.4]]),t,.5),dof:[1.6],up(t){const k=up(t,S(33.3),3.6);LZ.m.u.uLp.value.set(lerp(-.8,.6,k),.55,.35);LZ.m.u.uI.value=lerp(1.0,.10,ss(S(35.0),S(36.7),t));po(.25,.5)},ov(t){wort('NACH 1945',t,39.8,B[4]+.1,{sz:120,d:.5})}});
// 5 Zwei deutsche Armeen
const BT=foto('bra',1.9);
nw(B[4],B[5],{s:BT.s,cam:t=>hand(k3(t,[[S(36.7),...BT.P(.28,.36),.62,-6,18,-.5],[S(40),...BT.P(.48,.50),1.05,3,16,.3]]),t),dof:[.8],up(t){lamp(-.2,.1,1.3,1.05);po(.6,.4)},ov(t){cap('BRANDENBURGER TOR, BERLIN 1961',t,S(37.15),45.25,.6)}});
const S6=(()=>{const s=mkS(),d=desk(s);d.scale.setScalar(2);const a=[stk(s,['nv'],LI,0)[0],stk(s,['bk'],LI,2.5)[0]];a[1].u.uW.value.set(.80,.84,.82);a[0].u.uW.value.set(.95,.95,.95);return{s,a}})();
const unt=(s,d,t,a,b)=>{const al=1-ss(b-.3,b,t);if(t<a-.2||al<=0)return;foot(al*ss(a-.2,a+.1,t),440,.86);T2(s,W/2,H-176,{sz:96,wt:700,sp:.1,al:'c',p:up(t,a,.5),a:al});T2(d,W/2,H-88,{sz:44,wt:700,sp:.18,al:'c',p:up(t,a+.25,.4),a:al,col:'#C4D4E4'})};
nw(B[5],B[6],{s:S6.s,cam:t=>hand(k3(t,[[S(39.4),-.40,.12,0,1.05,-14,36,-1],[S(41.3),.0,-.14,0,1.75,-3,27,-.1],[S(41.9),.1,-.14,0,1.75,-2,26,0],[S(42.9),2.45,-.14,0,1.72,2,26,.1],[S(45),2.52,-.14,0,1.60,5,27,.4]]),t,.6),dof:[.7],up(t){lamp(1.2,0,2.8,.55);po(.3,.45);S6.a.forEach(m=>m.lit(lerp(-.7,.3,up(t,S(39.6),5)),.5,.85,1.8))},ov(t){unt('NATIONALE VOLKSARMEE','DDR, STEINGRAUER GRUND',t,45.2,S(42.15));unt('BUNDESWEHR','SEIT DEN FÜNFZIGER JAHREN',t,S(42.5),B[6]+.1)}});
// 6 Auch der Reibert
const RB=(()=>{const s=mkS();desk(s);const p=page('r41'),A=card(.63,1,p,.05);s.add(A);return{s,p,P:(u,v)=>{const q=A.pt(u,v);return[q.x,q.y,q.z]}}})();
nw(B[6],B[7],{s:RB.s,cam:t=>hand(k3(t,[[S(44.3),...RB.P(.50,.34),.86,12,34,1.1],[S(45.6),...RB.P(.48,.15),.48,3,29,.3],[S(47.2),...RB.P(.48,.13),.42,-4,28,-.3]]),t),dof:[1.2],up(t){lamp(.0,.32,.7,.95);po(.7,.4);RB.p.hl(t,[[bx('r41',294,518,70,112,4),S(44.95),.6]],[S(44.8),.4])},ov(){}});
const BW=foto('bw',1.8);
nw(B[7],B[8],{s:BW.s,cam:t=>hand(k3(t,[[S(46.5),...BW.P(.42,.44),.98,-6,18,-.4],[S(49.7),...BW.P(.40,.50),.76,3,16,.3]]),t),dof:[.8],up(t){lamp(-.1,.05,1.2,1.1);po(.6,.4)},ov(t){cap('SOLDATEN DER BUNDESWEHR, 2004',t,S(47.1),B[8]+.1,.6)}});
// 7 Bis heute, Muster von 1814
const S9=(()=>{const s=mkS(),m=plk('bk',{s:.8});m.u.uW.value.set(.80,.84,.82);s.add(m);return{s,m}})();
nw(B[8],B[9],{s:S9.s,cam:t=>hand(k3(t,[[S(49.1),-.55,.24,0,.52,-22,44,-1.5],[S(51.6),-.30,.16,0,.74,-9,36,-.5],[S(54.2),.10,.02,0,1.05,2,28,.1],[S(56.2),-.1,.0,0,.95,5,30,.3],[S(58.3),-.30,.05,0,.74,9,34,.6]]),t,.6),dof:[1.2],up(t){po(.28,.5);S9.m.lit(K(t,[[S(49.3),-1],[S(53),.1],[S(58),-.5]])[0],.5,.62,1.8)},
 ov(t){wort('BIS HEUTE',t,S(51.25),S(53.6),{sz:110,d:.45});const a=ss(S(56.3),S(56.5),t)*(1-ss(B[9]-.1,B[9]+.1,t));foot(a,560,.88);T2('1814',W/2,H-240,{sz:190,wt:700,sp:.04,al:'c',p:up(t,S(56.4),.5),a});T2('PREUSSISCHE GARDE',W/2,H-108,{sz:50,wt:700,sp:.2,al:'c',p:up(t,S(56.7),.45),a,col:'#C4D4E4'})}});
// 8 Das Foto zu Hause
const KP=foto('krp',.62);
nw(B[9],B[10],{s:KP.s,cam:t=>hand(k3(t,[[S(57.7),.15,-.10,0,1.45,18,38,2],[S(59.5),.05,.02,0,1.12,8,30,.8],[S(61.4),.0,.10,0,.90,2,26,.2]]),t),dof:[1.0],up(t){lamp(-.02,.12,.8,1.05);po(.8,.45)},ov(){}});
// 9 Schluss: beide Männer, alle Abzeichen farbig
nw(B[10],END,{s:DUO.s,cam:t=>hand(k3(t,[[S(60.7),.02,-.12,.06,1.42,-4,0,-.3,1],[S(62.6),.22,-.19,.06,1.74,0,0,0,1],[S(67),.22,-.19,.06,1.76,1.5,0,.1,1],[END,.14,-.15,.06,1.56,3,0,.2,1]]),t,.6),up(t){const f=DUO.f.u,g=DUO.g.u;f.uC.value.set(up(t,S(61.0),.8),up(t,S(61.0),.8),0);g.uC.value.set(up(t,S(61.0),.8),up(t,S(61.0),.8),up(t,S(61.0),.8));f.uG.value.set(pulse(t,S(62.55)),pulse(t,S(63.5)),0);g.uG.value.set(0,pulse(t,S(64.35)),pulse(t,S(62.55)));look(0,-.15,1.45,1.0);po(.45,.5);PO.fade.value=1-ss(END-1.6,END-.05,t)},
 ov(t,c){const z=1-ss(END-1.7,END-1.1,t),f=DUO.f,g=DUO.g;trace(c,'kr',io(up(t,S(62.5),.7)),z,1,2.2,f);trace(c,'kl',io(up(t,S(62.5),.7)),z,1,2.2,f);trace(c,'sr',io(up(t,S(63.45),.7)),z,0,2.2,f);trace(c,'sl',io(up(t,S(63.45),.7)),z,0,2.2,f);trace(c,'gv',io(up(t,S(64.3),.6)),z,0,2.6,g);num(c,1,'KRAGEN',[1032,1352],70,-215,t,S(62.5),z,f);num(c,2,'SCHULTER',[1400,1430],14,-110,t,S(63.45),z,f);num(c,3,'ÄRMEL',[1345,1905],-70,-40,t,S(64.3),z,g)}});
const {kesit,pre}=await import('./kesit.js');export {pre};
kesit(SH,B[3],39.6,'ka',{f:90,k:[.96,.84,.35,.6],g:1.1,ov(t){cap('KRIEGSENDE, MAI 1945',t,B[3]+.25,39.65,.5)}});
const btOv=SH.find(q=>q.a==B[4]).ov;
// aynı yer, 1961: DDR keşif aracı (NAID 6003295), foto
kesit(SH,43.0,45.15,'btr',{f:1,k:[.90,.80,.62,.42],ov:btOv});
export const frame=film(SH,[B[1],B[2],B[3],B[4],45.15,B[6],B[8],B[9],B[10]],kapitel(7,'ZWEI FOTOS'));
window.SHB=B;
