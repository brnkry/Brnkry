// Kragen Teil 1 (v3): sahneler. Zaman = yeni ses zamanı (başlık arası 3,6 s eklendi).
import {T,W,H,cl,ss,lerp,io,eo,up,K,gl,L,F,PO,page,bx,fr,flat,deskM,leaf,book,hard,card,shadow,man,litze,pencil,draw,M,TEX,prof} from './motor3d.js';
export const END=105.3;
const out=document.getElementById('o');out.width=W;out.height=H;const X=out.getContext('2d');
const lj=await Promise.all([3,10,28].map(async i=>(await fetch(`/img/hbl${i}.json`)).json()));
const jl=(k,j,l,a=0,b=99)=>{const w=lj[j][l].slice(a,b);return fr(k,Math.min(...w.map(q=>q[0])),Math.max(...w.map(q=>q[2])),Math.min(...w.map(q=>q[1])),Math.max(...w.map(q=>q[3])),7)};
const FOV=30,TN=2*Math.tan(FOV/2*Math.PI/180);
const V=(x,y,z=0)=>new T.Vector3(x,y,z);
// kamera: hedef, görünen yükseklik, yön (derece), eğim (0 = tepeden), yatıklık
function setCam(c,k){const[x,y,z,h,az,el,ro]=k,d=h/TN;if(k[7]){const q=az*Math.PI/180;c.position.set(x+d*Math.sin(q),y-d*.05,z+d*Math.cos(q));c.up.set(0,1,0);c.lookAt(x,y,z);c.rotateZ((ro||0)*Math.PI/180);c.updateMatrixWorld();c.dd=d;return}const a=az*Math.PI/180,e=el*Math.PI/180;c.position.set(x+d*Math.sin(e)*Math.sin(a),y-d*Math.sin(e)*Math.cos(a),z+d*Math.cos(e));
 c.up.set(-Math.sin(a)*Math.cos(e),Math.cos(a)*Math.cos(e),Math.sin(e));c.lookAt(x,y,z);c.rotateZ((ro||0)*Math.PI/180);c.updateMatrixWorld();c.dd=d}
const sh=(t,f,s)=>Math.sin(t*f+s)*.6+Math.sin(t*f*1.73+s*2.1)*.4;
const hand=(k,t,a=1)=>{const h=k[3]*a;k=k.slice();k[0]+=sh(t,.9,1)*h*.0035;k[1]+=sh(t,.8,3)*h*.0035;k[6]=(k[6]||0)+sh(t,.6,5)*.12*a;return k};
const lamp=(x,y,r,p,amb=.16)=>{L.uL.value.set(x,y,r,p);L.uAmb.value=amb;L.uSw.value.set(0,1,0,0)};
const mkS=()=>{const s=new T.Scene();return s};
const desk=(s,z=0)=>{const d=new T.Mesh(new T.PlaneGeometry(14,14),deskM());d.position.z=z;s.add(d);return d};
// --- yazı (önceden çizilir, alt piksel yerleşir)
const TC={};
function txt(s,sz,wt=600,sp=.12,col='#EEF3FA'){const k=[s,sz,wt,sp,col].join('|');if(TC[k])return TC[k];const c=document.createElement('canvas'),x=c.getContext('2d'),f=`${wt} ${sz*2}px Saira`;x.font=f;x.letterSpacing=sz*2*sp+'px';const w=x.measureText(s).width;c.width=Math.ceil(w+40);c.height=Math.ceil(sz*2*1.5);x.font=f;x.letterSpacing=sz*2*sp+'px';x.textBaseline='middle';x.fillStyle=col;x.fillText(s,20,c.height/2);return TC[k]={c,w:w/2-sz*sp,h:c.height/2,sz}}
function T2(s,x,y,o={}){const q=txt(s,o.sz||30,o.wt||600,o.sp??.12,o.col);const p=o.p??1;if(p<=0||(o.a??1)<=0)return q;const x0=x-(o.al=='c'?q.w/2:o.al=='r'?q.w:0)-10,w=(q.w+20+(o.sz||30)*.2)*cl(p);X.save();X.globalAlpha=(o.a??1)*cl(p*2.2);if(o.sha!==0){X.shadowColor='rgba(0,0,0,.75)';X.shadowBlur=(o.sz||30)*.55}
 const e=eo(p);X.drawImage(q.c,0,0,Math.min(q.c.width,w*2),q.c.height,x0+(o.dx||0)*(1-e),y-q.h/2,Math.min(q.c.width/2,w),q.h);X.restore();return q}
const P2=(v,c)=>{const p=v.clone().project(c);return[(p.x*.5+.5)*W,(.5-p.y*.5)*H]};
// nesneye bağlı ince çizgili etiket
function tag(c,v,dx,dy,s,t,a,b,o={}){const p=io(up(t,a,.55))*(1-ss(b-.25,b,t));if(p<=0)return;const[x,y]=P2(v,c),al=1-ss(b-.25,b,t),x1=x+dx,y1=y+dy,q=txt(s,o.sz||44,700,.1),sg=dx<0?-1:1,x2=x1+sg*(q.w+26);
 X.save();X.globalAlpha=al;X.strokeStyle='rgba(196,214,236,.95)';X.lineWidth=2;X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=8;X.beginPath();X.arc(x,y,7,0,7);X.stroke();const L1=Math.hypot(dx,dy),L2=Math.abs(x2-x1),d=p*(L1+L2);X.beginPath();const u=dx/L1,v2=dy/L1;X.moveTo(x+u*8,y+v2*8);const k=Math.min(1,d/L1);X.lineTo(x+dx*k,y+dy*k);if(d>L1)X.lineTo(x1+sg*(d-L1),y1);X.stroke();X.restore();
 T2(s,sg>0?x1+12:x1-12-q.w,y1-(o.sz||44)*.62,{sz:o.sz||44,wt:700,sp:.1,p:up(t,a+.12,.32),a:al})}
const kp=a=>a.map(([x,y])=>[x/1.3846+150,y/1.3846+1330]);
const OUT={ly:[[994,1424],[1000,1428],[979,1529],[966,1529]],lz:[[1004,1434],[1015,1439],[995,1557],[982,1549]],
 kr:kp([[1176,0],[1205,15],[1230,90],[1226,250],[1197,440],[1180,450],[1108,325]]),kl:kp([[552,58],[534,130],[514,250],[498,400],[498,428],[520,415],[560,330],[590,285]]),
 sr:kp([[1328,75],[1350,48],[1570,62],[1690,160],[1732,210],[1735,292],[1700,292],[1590,235],[1400,175],[1340,130],[1328,75]]),sl:kp([[70,330],[82,250],[180,150],[345,120],[385,72],[408,74],[408,130],[372,210],[230,265],[95,352],[70,330]]),
 ar:[[1396,1556],[1445,1640],[1482,1740],[1508,1860],[1528,1990]],al:[[208,1600],[172,1700],[146,1830],[128,1990]]};
OUT.gv=[[1314,1845],[1327,1850],[1382,1962],[1437,1826],[1450,1828],[1387,2000],[1377,2000],[1312,1868],[1314,1845]];OUT.gl=[[692,1150],[750,1242],[712,1290],[706,1280],[680,1196],[692,1150]];OUT.gr=[[994,1143],[1025,1186],[983,1287],[934,1250],[994,1143]];
function trace(c,k,p,a,cl0,lw=2.2,ob=MAN.m){if(p<=0||a<=0)return;const q=OUT[k].map(v=>P2(ob.px(...v),c));if(cl0)q.push(q[0]);const d=[0];for(let i=1;i<q.length;i++)d.push(d[i-1]+Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]));const D=d[d.length-1];
 X.save();X.globalAlpha=a;X.lineJoin=X.lineCap='round';X.strokeStyle='rgba(222,234,250,.95)';X.lineWidth=lw;X.shadowColor='rgba(128,170,230,.95)';X.shadowBlur=20;X.setLineDash([D*p,D*2]);X.beginPath();if(k[0]=='a'){X.moveTo(...q[0]);for(let i=1;i<q.length-1;i++)X.quadraticCurveTo(...q[i],(q[i][0]+q[i+1][0])/2,(q[i][1]+q[i+1][1])/2)}else q.forEach((v,i)=>X[i?'lineTo':'moveTo'](...v));X.stroke();X.restore()}
function num(c,n,s,v,dx,dy,t,t0,a,ob=MAN.m,L2=235){const p=io(up(t,t0,.7));if(p<=0)return;const[x,y]=P2(ob.px(...v),c),x1=x+dx,y1=y+dy,g=dx<0?-1:1,L1=Math.hypot(dx,dy),d=p*(L1+L2),k=Math.min(1,d/L1);
 X.save();X.globalAlpha=a*.9;X.strokeStyle='#C4D4E4';X.lineWidth=2;X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=8;X.beginPath();X.moveTo(x,y);X.lineTo(x+dx*k,y+dy*k);if(d>L1)X.lineTo(x1+g*(d-L1),y1);X.stroke();X.restore();
 const X0=g>0?x1+14:x1-L2;T2(String(n),X0,y1-62,{sz:104,wt:700,sp:0,p:up(t,t0+.25,.5),a});T2(s,X0+70,y1-34,{sz:40,wt:700,sp:.12,p:up(t,t0+.35,.55),a,col:'#C4D4E4'})}
function dust(t,a=1){X.save();X.globalCompositeOperation='lighter';for(let i=0;i<46;i++){const r=(i*73.13)%1,s=.6+((i*37.7)%10)/10*2.2,q=((i*127.1)%97)/97,x=((q*W*1.2+t*(8+s*9)+60*Math.sin(t*.3+i))%(W*1.2))-W*.1,y=(((i*311.7)%89)/89*H*1.2+t*(-5-s*4)+40*Math.sin(t*.23+i*2)+H*24)%(H*1.2)-H*.1;const rr=s*(i%9==0?7:2.1),al=(i%9==0?.05:.16)*(.6+.4*Math.sin(t*.9+i*1.7))*a*Math.exp(-x/W*1.1);const g=X.createRadialGradient(x,y,0,x,y,rr*1.6);g.addColorStop(0,`rgba(200,218,240,${al})`);g.addColorStop(1,'rgba(200,218,240,0)');X.fillStyle=g;X.fillRect(x-rr*2,y-rr*2,rr*4,rr*4)}X.restore()}
// yıl sayacı + kademeli zaman cetveli: tik.json'daki karede yıl atlar, aynı karede ses tıklar
const TIK=await (await fetch('/a/tik.json')).json();
const kademe=i=>{const f=Math.round(PO.t.value*25),q=TIK[i];let j=0;while(j<q.length-1&&f>=q[j+1][0])j++;const y=q[j][1],hit=j>0&&f==q[j][0];return{y,yr:hit?y+.38*(q[j-1][1]-y):y,hit}};
function years(yr,t,a,marks,spd,yS=yr,dy=0){X.save();X.globalAlpha=a;const cy=H-150,px=17;const g=X.createLinearGradient(0,H-330,0,H);g.addColorStop(0,'rgba(2,4,8,0)');g.addColorStop(1,'rgba(2,4,8,.78)');X.fillStyle=g;X.fillRect(0,H-330,W,330);
 X.strokeStyle='rgba(205,220,240,.75)';for(let y=Math.floor(yr-62);y<yr+62;y++){const x=W/2+(y-yr)*px,k=Math.exp(-(((x-W/2)/620)**2));X.globalAlpha=a*k;X.lineWidth=y%10==0?2.4:1.3;X.beginPath();X.moveTo(x,cy+34);X.lineTo(x,cy+(y%10==0?62:47));X.stroke();if(y%10==0)T2(String(y),x,cy+88,{sz:24,wt:500,sp:.06,al:'c',a:a*k*.8,col:'#C4D4E4'})}
 for(const[y,s]of marks){const x=W/2+(y-yr)*px,k=Math.exp(-(((x-W/2)/620)**2));if(k<.02)continue;X.globalAlpha=a*k;X.strokeStyle='#80A2CC';X.lineWidth=4;X.beginPath();X.moveTo(x,cy-44);X.lineTo(x,cy+64);X.stroke();T2(s,x+18,cy-22,{sz:40,wt:700,sp:.08,a:a*k,col:'#BCD4F4'})}
 X.restore();X.save();X.globalAlpha=a;X.fillStyle='#EEF3FA';X.beginPath();X.moveTo(W/2,cy+28);X.lineTo(W/2-9,cy+14);X.lineTo(W/2+9,cy+14);X.fill();X.restore();
 const s=String(Math.round(yS));const q=txt('0',190,700,0),wd=q.w+6;for(let i=0;i<4;i++){const n=Math.min(6,1+Math.floor(spd*(i==3?.12:i==2?.02:0)));for(let j=0;j<n;j++)T2(s[i],W/2+(i-1.5)*wd,cy-172+dy+(j-(n-1)/2)*13,{sz:190,wt:700,sp:0,al:'c',a:a/Math.pow(n,.72)})}}

// ===== SAHNELER =====
const fr2=k=>{k.free=1;return k};
const SH=[],OLD=[];const add=(a,b,mk)=>{const o=mk();o.a=a;o.b=b;OLD.push(o);return o};
const nw=(a,b,o)=>{o.a=a;o.b=b;SH.push(o);return o};
// eski sahneyi yeni zamana bağla: pt = [[yeni, eski],...] (yumuşak eğri)
const re=(a,b,i,pt,x={})=>{const o=OLD[i],m=t=>K(t,fr2(pt.map(q=>q.slice())))[0];return nw(a,b,{s:o.s,dof:o.dof,cam:t=>o.cam(m(t)),up(t){o.up(m(t))},ov(t,c){if(!x.noov)o.ov(m(t),c)}})};
const mcam=k=>{let[x,y,h,ox,ro]=k;ox*=.32;ro*=.5;const z=h/1000;return[(x-876)/1000,(1168-y)/1000,.06,z,ox||0,0,ro||0,1]};
const MAN=(()=>{const s=mkS(),m=man();s.add(m);return{s,m}})();
const manLook=(sx,sy,r,p)=>MAN.m.u.uS.value.set((sx-876)/1000,(1168-sy)/1000,r,p);
const pulse=(t,a)=>ss(a,a+.18,t)*(1-ss(a+.25,a+1.1,t));
// 1 Kanca: yüz -> yaka -> omuz -> kurdele
add(0,7.92,()=>({s:MAN.s,cam:t=>hand(mcam(K(t,fr2([[0,800,1080,640,-24,-1.2],[1.1,830,1170,700,-14,-.8],[2.55,985,1470,470,6,.6],[4.30,1010,1487,400,14,1.0],[5.05,1240,1452,410,8,-.3],[6.12,1262,1455,388,4,-.4],[6.86,795,1878,350,-8,.6],[7.95,780,1882,285,-16,1.4]]))),t,.8),
 up(t){MAN.m.u.uC.value.set(up(t,2.75,.8)*(1-ss(4.55,5.2,t)),up(t,4.95,.7)*(1-ss(6.2,6.7,t)),up(t,6.3,.8));MAN.m.u.uG.value.set(pulse(t,2.95),pulse(t,5.15),pulse(t,6.5));const l=K(t,[[0,800,1060,.62],[2.6,1000,1480,.36],[4.4,1012,1488,.34],[5.1,1255,1455,.34],[6.1,1255,1455,.34],[6.8,780,1882,.29]]);manLook(l[0],l[1],l[2],.8+.25*ss(0,.4,t));PO.shaft.value=.35;PO.bloom.value=.5},
 ov(t,c){const zs=1-ss(4.45,4.72,t);trace(c,'ly',io(up(t,2.95,.7)),zs,1);trace(c,'lz',io(up(t,3.25,.7)),zs,1);{const g=X.createLinearGradient(0,H-420,0,H);g.addColorStop(0,'rgba(2,4,8,0)');g.addColorStop(1,'rgba(2,4,8,.72)');X.save();X.globalAlpha=zs*ss(3.2,3.6,t);X.fillStyle=g;X.fillRect(0,H-420,W,420);X.restore()}tag(c,MAN.m.px(990,1553),190,250,'ZWEI STREIFEN',t,3.35,4.72,{sz:64});tag(c,MAN.m.px(1335,1440),120,-190,'DIENSTGRAD',t,4.85,6.4,{sz:60});tag(c,MAN.m.px(790,1868),230,-120,'TAPFERKEIT',t,6.62,7.95,{sz:60})}}));
// 2 Dokuma şerit, yıllar geriye
const LI=(()=>{const s=mkS(),m=litze();s.add(m);return{s,m}})();
add(7.92,10.78,()=>({s:LI.s,cam:t=>hand(K(t,fr2([[7.9,-.62,.10,0,.62,-30,52,-3],[10.8,.18,.02,0,.52,-16,58,1.5]])),t,.6),dof:[1.9],up(t){const k=up(t,7.9,2.9);LI.m.u.uLp.value.set(lerp(-1.3,.9,k),.62,.34);LI.m.u.uI.value=1.0*ss(7.9,8.2,t);PO.shaft.value=.25},
 ov(t){const q=kademe(0);years(q.yr,t,ss(7.95,8.2,t),[[1871,'1871  DEUTSCHES REICH']],0,q.y,q.hit?-16:0)}}));
// 3 wer ein Mann war
add(10.78,15.22,()=>({s:MAN.s,cam:t=>hand(mcam(K(t,fr2([[10.75,905,1500,900,18,.6],[12.3,960,1440,820,8,.2],[14.0,900,1230,700,-6,-.4],[15.3,850,1100,520,-14,-.8]]))),t,.8),
 up(t){const o=1-ss(14.0,14.9,t);MAN.m.u.uC.value.set(up(t,11.9,.8)*o,up(t,12.7,.8)*o,up(t,13.2,.8)*o);MAN.m.u.uG.value.set(pulse(t,12.0),pulse(t,12.8),pulse(t,13.3));const l=K(t,[[10.8,900,1500,.8],[13.6,900,1400,.75],[15,800,1070,.5]]);manLook(...l,1.02);PO.shaft.value=.5;PO.bloom.value=.45},
 ov(t){const a=1-ss(14.35,14.75,t),r=[['TRUPPE',11.95,250],['WAFFE',12.55,205],['RANG',13.15,290]];r.forEach(([s,t0,w],i)=>{const y=400+i*104,x=1330;T2(s,x,y,{sz:46,wt:700,sp:.14,p:up(t,t0,.45),a});const k=io(up(t,t0+.12,.5));X.save();X.globalAlpha=a;X.fillStyle='#0A0D12';X.shadowColor='rgba(0,0,0,.5)';X.shadowBlur=12;X.fillRect(x+205,y-24,w*k,46);X.fillStyle='rgba(128,162,204,.9)';if(k>0&&k<1)X.fillRect(x+205+w*k,y-26,4,50);X.globalAlpha=a*.35*k;X.fillStyle='#80A2CC';X.fillRect(x,y+40,455*k,1.5);X.restore()})}}));
// 4 Reibert: talim sayfasından künyeye dönen sayfalar
add(15.22,19.62,()=>{const s=mkS();desk(s);const w=.645,h=1;const pr=page('drill'),pl=page('ehr'),b=book(w,h,.07,.05,pl,pr);s.add(b);const r38=page('r38');const blk=page(null);
 const lv=[[page('gew'),page('ehr')],[page('ehr'),page('drill')],[r38,page(null)]].map(([f,k])=>{const l=leaf(w,h,f,k);b.add(l);return l});
 return{s,cam:t=>hand(K(t,fr2([[15.2,.30,.23,.05,.50,-22,40,-2],[16.7,.36,.20,.05,.56,-12,36,-1],[17.7,.18,.06,.05,1.12,2,30,0],[18.6,.33,.40,.06,.52,8,26,.8],[19.7,.335,.415,.06,.36,12,24,1.2]])),t),dof:[1.5],
 up(t){lamp(lerp(.1,.35,up(t,15.2,4))-.2*pulse(t,16.8),.25,.8,lerp(.70,.92,ss(17.2,18.4,t)),lerp(.30,.16,ss(17.8,18.5,t)));b.L.material=t<17.0?pl:blk;lv.forEach((l,i)=>{const t0=16.45+i*.42,p=io(up(t,t0,.95));l.visible=t>t0;const th=Math.PI*(1-p);l.bend(th,.55,.002*(i+1),p>.5?b.pr:b.pl)});r38.hl(t,[[bx('r38',376,592,60,118,5),18.55,.6]],[18.35,.7]);PO.shaft.value=.8;PO.bloom.value=.5},ov(){}}});
// 5 Amerikan el kitabı ışığa kayar
add(19.62,25.42,()=>{const s=mkS();desk(s);const cv=page('hbc'),b=hard(.72,1.12,.075,page('hbt'),cv);s.add(b);
 return{s,cam:t=>hand(K(t,fr2([[19.6,.12,-.12,.05,1.15,26,50,3],[21.3,.02,-.30,.08,.62,12,40,1],[22.6,0,-.36,.08,.46,4,34,.2],[23.6,0,.12,.08,.86,-8,36,-.8],[25.5,0,.20,.08,.76,-15,40,-1.4]])),t),dof:[1.2],
 up(t){const p=eo(up(t,19.55,1.25));b.position.set(lerp(1.5,0,p),lerp(-.5,0,p),0);b.rotation.z=lerp(-.7,-.015,p);lamp(-.05,lerp(-.15,.15,up(t,22,2)),.72,1.25);cv.hl(t,[[bx('hbc',820,1360,2745,3010,20),21.5,.75]],[21.4,.5,22.9]);PO.shaft.value=.9},
 ov(t){T2('HANDBUCH DES US-NACHRICHTENDIENSTES',120,H-120,{sz:44,wt:700,sp:.1,p:up(t,23.45,.9),a:1-ss(25.1,25.4,t)});X.save();X.fillStyle='#80A2CC';X.fillRect(120,H-168,120*io(up(t,23.4,.6))*(1-ss(25.1,25.4,t)),4);X.restore()}}});
// 6 Bu adamın yakası: 1, 2, 3
add(25.42,29.05,()=>({raw:1,s:MAN.s,cam:t=>hand(mcam(K(t,fr2([[25.4,850,1330,1010,16,.4],[27.2,1000,1500,960,4,0],[30.1,1040,1560,900,-8,-.3]]))),t,.7),
 up(t){MAN.m.u.uC.value.set(up(t,27.25,.6),up(t,27.85,.6),0);MAN.m.u.uG.value.set(pulse(t,27.3),pulse(t,27.9),0);manLook(880,lerp(1200,1560,ss(25.6,27.4,t)),.75,1.02);PO.shaft.value=.5;PO.bloom.value=.5;PO.fade.value=1-ss(29.72,30.02,t)},
 ov(t,c){const f=[27.25,27.85,28.35],e=(i)=>i<2?1-.45*ss(f[i+1],f[i+1]+.4,t):1;
 trace(c,'kr',io(up(t,f[0],.8)),e(0));trace(c,'kl',io(up(t,f[0],.8)),e(0));trace(c,'sr',io(up(t,f[1],.8)),e(1));trace(c,'sl',io(up(t,f[1],.8)),e(1));trace(c,'ar',io(up(t,f[2],.8)),1);trace(c,'al',io(up(t,f[2],.8)),1);
 num(c,1,'KRAGEN',[1032,1360],120,-120,t,f[0],1);num(c,2,'SCHULTER',[1400,1500],130,-70,t,f[1],1);num(c,3,'ÄRMEL',[1500,1820],90,60,t,f[2],1)}}));
// 7 Başlık
add(29.05,32.78,()=>({s:LI.s,cam:t=>hand(K(t,fr2([[29,.30,.03,0,.95,-10,34,-1.5],[32.8,.12,.0,0,.80,6,28,1]])),t,.4),dof:[.9],up(t){const k=up(t,29.0,3.7);LI.m.u.uLp.value.set(lerp(-1.7,1.6,k),.5,.30);LI.m.u.uI.value=.62*ss(28.75,29.25,t);LI.m.u.uB.value=1.6;PO.shaft.value=.2;PO.bloom.value=.7},
 ov(t){const a=ss(29.35,29.9,t),k=up(t,29.3,3.6);X.save();X.globalAlpha=.42*a;X.fillStyle='#020408';X.fillRect(0,0,W,H);X.restore();const z=1+.035*k;X.save();X.translate(W/2,H/2);X.scale(z,z);const q1='DIE ZWEI STREIFEN',q2='AM KRAGEN',w=1130*io(up(t,29.35,1.1));X.save();X.globalAlpha=a;X.fillStyle='#A9C4E6';X.shadowColor='rgba(128,170,230,.8)';X.shadowBlur=22;X.fillRect(-w/2,-196,w,5);X.fillRect(-w/2,-180,w,5);X.fillRect(-w/2,168,w,5);X.fillRect(-w/2,184,w,5);X.restore();
  T2(q1,0,-72,{sz:146,wt:700,sp:.05,al:'c',p:up(t,29.55,.9),a:1});T2(q2,0,78,{sz:146,wt:700,sp:.05,al:'c',p:up(t,29.95,.9),a:1});X.restore()}}));
// 8 Künye: Berlin, Mittler & Sohn, başlık, Reibert
add(32.78,42.92,()=>{const s=mkS();desk(s);const w=.63,h=1;const p=page('r41'),b=book(w,h,.012,.09,page(null),p);s.add(b);const P=(u,v)=>{const q=b.pt(1,u,v);return[q.x,q.y,q.z]};const Y=(1117-26)/1274;
 const i1=P(.86,Y),i2=P(.42,Y),i3=P(.5,.80),t1=P(.47,.155),t2=P(.48,.19),r=P(.475,.055);
 return{s,cam:t=>hand(K(t,fr2([[32.7,...i3,.62,-26,48,-2.5],[34.0,...i1,.24,-14,38,-1.2],[35.1,...i1,.225,-10,36,-.8],[36.0,...P(.47,Y),.355,4,33,.5],[36.9,...P(.45,.78),.38,8,31,.6],[37.7,...t1,.44,6,30,.4],[39.4,...t2,.40,0,28,0],[41.3,...P(.48,.10),.36,-8,28,-.6],[43,...r,.22,-14,30,-1.2]])),t),dof:[1.8],
 up(t){const c=K(t,[[32.8,.4,-.3],[36.5,.35,-.35],[38,.32,.3],[43,.32,.42]]);lamp(c[0],c[1],.5,0.86);p.hl(t,[[bx('r41',552,722,1098,1136,4),34.15,.7],[bx('r41',95,542,1098,1136,4),35.05,1.5],[bx('r41',85,722,148,222,4),37.45,1.25],[bx('r41',288,517,243,298,4),38.85,.55],[bx('r41',294,518,70,112,4),41.6,.9]],[33.7,.8]);PO.shaft.value=.8},
 ov(t){const a=1-ss(36.1,36.5,t),x=120;{const g=X.createRadialGradient(150,120,0,150,120,760);g.addColorStop(0,'rgba(3,5,9,.86)');g.addColorStop(.45,'rgba(3,5,9,.62)');g.addColorStop(1,'rgba(3,5,9,0)');X.save();X.globalAlpha=a*ss(32.8,33.1,t);X.fillStyle=g;X.fillRect(0,0,1000,900);X.restore()}T2('1',x,150,{sz:120,wt:700,sp:0,p:up(t,33.0,.4),a,col:'#A9C4E6'});X.save();X.globalAlpha=a;X.fillStyle='#A9C4E6';X.fillRect(x+86,104,3,92*io(up(t,33.05,.5)));X.restore();T2('KAPITEL',x+112,120,{sz:28,wt:600,sp:.3,p:up(t,33.2,.5),a,col:'#C4D4E4'});T2('ZWEI BÜCHER',x+112,170,{sz:62,wt:700,sp:.07,p:up(t,33.3,.7),a})}}});
// 9 Her sınıfa kendi baskısı
add(42.92,48.52,()=>{const s=mkS();desk(s);const a=page('r38'),b=page('r41'),A=card(.645,1,a,.03),B=card(.63,1,b,.03);s.add(A,B);
 return{s,cam:t=>hand(K(t,fr2([[42.9,.05,-.05,0,1.75,-12,38,-2],[44.9,0,.02,0,1.22,-4,34,-.6],[46.10,-.40,.20,.03,.42,-6,30,.5],[46.85,-.385,.20,.03,.40,-3,29,.5],[47.85,.41,.215,.03,.42,4,30,-.4],[48.6,.44,.215,.03,.35,9,30,-1]])),t),dof:[1.2],
 up(t){const f=(o,t0,x,y,r,sx,sy)=>{const p=eo(up(t,t0,.95));o.position.set(lerp(x+sx,x,p),lerp(y+sy,y,p),lerp(.35,0,p));o.rotation.z=lerp(r+sx*.5,r,p)};f(A,43.0,-.40,0,.045,-1.6,-.5);f(B,43.75,.40,0,-.035,1.6,.4);
  const c=K(t,[[43,0,0,1.15],[45.5,0,.1,1.05],[46.2,-.4,.2,.55],[46.85,-.4,.2,.55],[47.8,.42,.2,.55]]);lamp(c[0],c[1],c[2],lerp(1.3,.86,ss(45.3,46.3,t)));const k=bx('r38',290,664,318,372,4);a.hl(t,[[k,46.1,.95]],[45.7,.6]);b.hl(t,[[bx('r41',158,655,340,397,4),47.45,.9]],[47.0,.6]);PO.shaft.value=.7},ov(){}}});
// 10 Selamdan tüfeğe
add(48.52,53.3,()=>{const s=mkS();desk(s);const w=.63,h=1;const e=page('ehr'),g=page('gew'),b=book(w,h,.05,.06,page('drill'),g);s.add(b);
 const lv=[[page('drill'),page('ehr')],[page('gew'),page('drill')],[e,page('drill')]].map(([f,k])=>{const l=leaf(w,h,f,k);b.add(l);return l});const P=(u,v)=>{const q=b.pt(1,u,v);return[q.x,q.y,q.z]};
 return{s,cam:t=>hand(K(t,fr2([[48.5,-.05,.12,.05,1.0,24,46,2.5],[49.9,.12,.0,.05,.92,12,38,1],[51.2,...P(.5,.70),.40,4,32,.4],[51.75,...P(.5,.69),.39,0,31,.2],[52.75,...P(.5,.28),.46,-6,31,-.5],[53.4,...P(.5,.29),.42,-9,32,-.8]])),t),dof:[1.5],
 up(t){lv.forEach((l,i)=>{const t0=[48.62,49.35,51.80][i],p=io(up(t,t0,[1.1,1.1,.85][i]));l.bend(Math.PI*p,-.6,.002*(4-i),p>.5?b.pl:b.pr);l.children[0].material.uniforms.uShade.value=1;l.visible=true});lv[1].visible=t>48.7;lv[2].visible=true;
  const c=K(t,[[48.5,.0,.1,.85],[51,.32,-.2,.55],[52,.32,-.2,.55],[52.6,.32,.2,.6]]);lamp(c[0],c[1],c[2],0.9,lerp(.36,.16,ss(50.2,51,t)));e.hl(t,[[[.327,.709,.690,.7285],51.2,.6]],[50.9,.5,51.85]);g.hl(t,[[bx('gew',510,808,420,466,4),52.35,.55]],[52.2,.5]);PO.shaft.value=.8},ov(){}}});
// 11 Handbook: kapak açılır, tarih ve başlık
add(53.3,61.05,()=>{const s=mkS();desk(s);const p=page('hbt'),cv=page('hbc'),b=hard(.70,1.12,.075,p,cv);s.add(b);const P=(u,v)=>{const q=b.pt(u,v);return[q.x,q.y,q.z]};
 p.tr(0,'(Kriegsministerium, Washington,\n9. April 1943)',.40,.072,.62);p.tr(1,'(Handbuch zur Identifizierung\ndes deutschen Heeres)',.5,.315,.80);const q=k=>bx('hbt',...k,5);const h1=q([728,1172,318,377]),h2=q([742,1252,372,420]),h3=q([180,1205,472,528]);
 return{s,cam:t=>hand(K(t,fr2([[53.2,-.12,.0,.08,1.45,18,48,2],[54.7,.06,.16,.08,.92,10,40,1],[55.9,...P(.56,.135),.42,6,31,.7],[57.1,...P(.55,.140),.38,1,29,.2],[58.1,...P(.5,.24),.40,-3,28,-.2],[61.1,...P(.5,.265),.35,-9,29,-.9]])),t),dof:[1.2],
 up(t){b.cv.bend(Math.PI*.985*io(up(t,53.42,1.35)),-.10,.002);lamp(lerp(-.1,.05,up(t,53,3)),.22,.72,0.88,lerp(.36,.16,ss(54.6,55.4,t)));p.hl(t,[[h1,55.0,.6],[h2,55.75,1.15],[h3,57.65,2.3]],[55.0,.7]);p.trp(t,56.35,58.55,57.75);PO.shaft.value=.8},ov(){}}});
// 12 Önsöz: Camp Ritchie
add(61.05,65.32,()=>{const s=mkS();desk(s);const p=page('hbf'),b=book(.68,1.1,.03,.07,page(null),p);s.add(b);const P=(u,v)=>{const q=b.pt(1,u,v);return[q.x,q.y,q.z]};p.tr(0,'(Dieses Handbuch wurde im Military\nIntelligence Training Center, Camp Ritchie,\nMaryland, erstellt.)',.49,.302,.84);
 return{s,cam:t=>hand(K(t,fr2([[61,...P(.62,.225),.46,16,40,1.6],[62.6,...P(.50,.245),.40,6,33,.6],[65.4,...P(.48,.255),.385,-7,31,-.7]])),t),dof:[1.4],
 up(t){lamp(.33,.28,.55,0.86);p.hl(t,[[jl('hbf',0,1,6,8),61.3,.95],[jl('hbf',0,2,0,2),62.3,.65],[jl('hbf',0,2,2,5),63.2,1.05]],[61.05,.45]);p.trp(t,61.95);PO.shaft.value=.8},ov(){}}});
// 13 Ordu haritası, kurşun kalem rota
add(65.32,68.25,()=>{const s=mkS();desk(s,-.012);const mm=flat(`uniform sampler2D tP;uniform float uFd,uDof;void main(){vec4 q=texture2D(tP,vUv);float g=mix(q.r,q.g,clamp((abs(vD-uFd)-.10)*uDof,0.,1.));float f=.93+.07*smoothstep(0.,.02,abs(fract(vUv.x*4.)-.5))*1.;float fo=.5-abs(fract(vUv.x*3.+.5)-.5);g*=1.-.10*exp(-fo*fo*9000.);g*=.96+.08*fb(vUv*vec2(420.,240.));gl_FragColor=vec4(vec3(.99,1.,1.)*g*lit(vP,vec3(0,0,1)),1.);}`,{tP:{value:TEX.map}});
 const m=new T.Mesh(new T.PlaneGeometry(3.84,2.16),mm);s.add(m);const sd=shadow(3.84,2.16,.08,.9);sd.position.z=-.008;s.add(sd);const c=document.createElement('canvas');c.width=1800;c.height=1500;const x=c.getContext('2d'),tx=new T.CanvasTexture(c);tx.generateMipmaps=true;tx.minFilter=T.LinearMipmapLinearFilter;tx.anisotropy=8;tx.premultiplyAlpha=false;
 const O=[1400,620],SC=2;const w2=(px,py)=>[(px-1920)/1000,(1080-py)/1000];const ink=new T.Mesh(new T.PlaneGeometry(.9,.75),flat(`uniform sampler2D tI;void main(){vec4 q=texture2D(tI,vUv);float g=.72+.45*vn(vUv*vec2(900.,750.));gl_FragColor=vec4(q.rgb*lit(vP,vec3(0,0,1))*1.05,clamp(q.a*g,0.,1.));}`,{tI:{value:tx}},{transparent:true,depthWrite:false}));const[cx,cy]=w2(O[0]+450,O[1]+375);ink.position.set(cx,cy,.001);ink.renderOrder=3;s.add(ink);
 const RI=[1658.7,804.3],WA=[1898.7,1355.7],E=[RI[0]+34,RI[1]+9],B=[E[0]-75,E[1]+215],Q=u=>[0,1].map(i=>(1-u)**2*WA[i]+2*u*(1-u)*B[i]+u*u*E[i]),RG=a=>[RI[0]+Math.cos(a)*35.5,RI[1]+Math.sin(a)*32],A0=.285;const pen=pencil();s.add(pen);
 const C=(px,py)=>[(px-O[0])*SC,(py-O[1])*SC];
 return{s,cam:t=>hand(K(t,fr2([[65.3,.0,-.02,0,1.30,-20,44,-2],[66.6,-.14,-.01,0,.90,-8,36,-.6],[68.3,-.17,.03,0,.80,2,33,.4]])),t),dof:[.9],
 up(t){x.clearRect(0,0,c.width,c.height);x.lineCap='round';x.lineJoin='round';const col='rgb(16,50,130)';x.strokeStyle=col;x.fillStyle=col;const[wx,wy]=C(...WA),[rx,ry]=C(...RI);x.beginPath();x.arc(wx,wy,13,0,7);x.fill();
  const m=io(up(t,65.75,2.0)),kk=.70,k=Math.min(1,m/kk),r=cl((m-kk)/(1-kk));
  x.lineWidth=12;x.beginPath();for(let i=0;i<=80*k;i++){const[a,b]=C(...Q(i/80));x[i?'lineTo':'moveTo'](a,b)}if(k>0&&k<1)x.lineTo(...C(...Q(k)));if(r>0)for(let i=0;i<=70*r;i++)x.lineTo(...C(...RG(A0-i/70*6.4)));x.stroke();
  const T3=(s,a,b,sz,p,al='left')=>{if(p<=0)return;x.save();x.globalAlpha=p;x.font=`700 ${sz}px Saira`;x.letterSpacing='4px';x.textAlign=al;x.fillText(s,a,b);x.restore()};T3('CAMP RITCHIE',rx+96,ry-34,104,up(t,67.15,.5));T3('WASHINGTON',wx+36,wy+34,92,up(t,65.6,.5));T3('ca. 100 km',(wx+rx)/2-170,(wy+ry)/2+90,98,up(t,66.9,.5),'right');T3('entstanden',rx+98,ry+82,84,up(t,67.4,.4));T3('erschienen',wx+40,wy-62,84,up(t,65.95,.4));tx.needsUpdate=true;
  const tp=r>0?RG(A0-6.4*r):Q(k),lift=(1-io(up(t,65.05,.72)))*.45+io(up(t,67.68,.75))*.5;const[a,b]=w2(...tp);pen.position.set(a+lift*1.7,b-lift*.9,.003+lift*.5);pen.rotation.set(.62,0,-.75);lamp(-.15,.05,.95,.98);PO.shaft.value=.8},ov(){}}});
// 14 Düşmanı neyinden tanırsın: levha
add(68.25,70.62,()=>{const s=mkS();desk(s);const p=page('hbp'),b=book(.68,1.1,.05,.06,page('hbt'),p);s.add(b);const P=(u,v)=>{const q=b.pt(1,u,v);return[q.x,q.y,q.z]};p.tr(0,'(Unteroffiziere)',.5,.028,.36);const vs=[.137,.223,.302,.377,.455,.545,.636,.728].map(v=>v);
 return{s,cam:t=>hand(K(t,fr2([[68.2,...P(.55,.16),.52,14,38,1.6],[70.7,...P(.52,.34),.56,-8,33,-.8]])),t),dof:[1.0],up(t){lamp(.36,lerp(.35,.15,up(t,68.3,2.2)),.55,0.86);const a=[[jl('hbp',2,3),68.3,.45]];vs.slice(0,4).forEach((v,i)=>a.push([[.398,v-.034,.598,v+.032],68.85+i*.2,.32]));p.hl(t,a,[68.25,.4]);p.ex=[.385,.09,.90,.60];p.trp(t,68.5);PO.shaft.value=.7},ov(){}}});
// 15 İki kitap karşı karşıya
add(70.62,75.72,()=>{const s=mkS();desk(s);const a=page('r41'),A=card(.655,1.04,a,.06),B=hard(.67,1.04,.06,page('hbt'),page('hbc'));s.add(A,B);
 return{s,cam:t=>hand(K(t,fr2([[70.6,0,-.05,0,1.95,-10,30,-1.4],[73.6,0,-.07,0,1.50,2,24,0],[74.9,0,-.03,.03,1.42,5,22,.5],[75.8,0,-.03,.03,1.36,6,22,.6]])),t),dof:[.5],
 up(t){const i=eo(up(t,70.55,1.0)),o=io(up(t,71.6,1.5)),j=io(up(t,74.35,1.0));const x=lerp(.52,.68,o)-j*.325;A.position.x=-x-lerp(1.4,0,i);B.position.x=x+lerp(1.4,0,i);A.rotation.z=lerp(.05,.0,j)+(1-i)*.5;B.rotation.z=lerp(-.05,.0,j)-(1-i)*.5;lamp(0,.05,lerp(1.25,1.1,j),1.4);L.uSw.value.set(lerp(-1.6,1.6,up(t,74.9,.8)),.12,0,.25*Math.sin(Math.PI*up(t,74.9,.8)));PO.shaft.value=.8;this.A=A;this.B=B},
 ov(t,c){const a=1-ss(74.2,74.6,t);const f=(o,s1,s2,t0,k)=>{const q=P2(o.position.clone().add(V(0,-.60,.0)),c);T2(s1,q[0],q[1]+16,{sz:26,wt:600,sp:.22,al:'c',p:up(t,t0-.7,.5),a,col:'#C4D4E4'});T2(s2,q[0],q[1]+62,{sz:56,wt:700,sp:.08,al:'c',p:up(t,t0,.6),a})};f(this.A,'BERLIN 1941','AUSBILDUNG',71.95);f(this.B,'WASHINGTON 1943','FEINDERKENNUNG',72.45)}}});
// 16 İkisi de önce iki şeridi anlatır
add(75.72,78.85,()=>{const s=mkS();desk(s);const p=page('hb4'),b=book(.68,1.1,.03,.07,page('hbt'),p);s.add(b);const P=(u,v)=>{const q=b.pt(1,u,v);return[q.x,q.y,q.z]};const l=lj[1][34],e=l[5].slice();e[2]-=(e[2]-e[0])*.31;const cp=fr('hb4',l[3][0],e[2],l[3][1],l[3][3],7),tw=jl('hb4',1,37,1,4);p.tr(0,'(Zwei waagerechte Streifen)',.50,.806,.74);
 return{s,cam:t=>hand(K(t,fr2([[75.7,...P(.62,.69),.42,-14,40,-1.6],[77.2,...P(.56,.72),.33,-4,33,-.3],[78.9,...P(.50,.765),.345,6,31,.9]])),t),dof:[1.6],up(t){lamp(.34,-.25,.5,0.86);p.hl(t,[[cp,75.95,1.0],[tw,77.35,.85]],[75.75,.45]);p.trp(t,77.75);PO.shaft.value=.8},ov(){}}});
// 17 1943 -> 1814
add(78.85,81.5,()=>({s:LI.s,cam:t=>hand(K(t,fr2([[78.8,.35,.02,0,.85,20,40,2],[81.5,-.62,.06,0,.40,-10,54,-1.5]])),t,.5),dof:[1.9],up(t){const k=up(t,78.8,2.7);LI.m.u.uLp.value.set(lerp(1.4,-.75,k),.55,.32);LI.m.u.uI.value=1.05;LI.m.u.uB.value=0;PO.shaft.value=.25;PO.bloom.value=.6},
 ov(t){const q=kademe(1);years(q.yr,t,ss(78.85,79.05,t),[[1871,'1871  DEUTSCHES REICH']],0,q.y,q.hit?-16:0)}}));

// ===== YENİ SAHNELER (v5) =====
const DUO=(()=>{const s=mkS(),f=man(),g=man('gf',-.02,.34);f.position.x=.66;g.position.set(-.67,-.10,.02);g.scale.setScalar(1.04);g.children[0].visible=false;f.children[0].position.x=-.66;s.add(f,g);s.updateMatrixWorld(true);return{s,f,g}})();
const duoLook=(x,y,r,p)=>{DUO.f.u.uS.value.set(x,y,r,p);DUO.g.u.uS.value.set(x,y,r,p)};
const foot=(a,h=420,k=.72)=>{const g=X.createLinearGradient(0,H-h,0,H);g.addColorStop(0,'rgba(2,4,8,0)');g.addColorStop(1,`rgba(2,4,8,${k})`);X.save();X.globalAlpha=a;X.fillStyle=g;X.fillRect(0,H-h,W,h);X.restore()};
const gard=(()=>{const s=mkS();desk(s);const p=page('garde'),A=card(1.57,1.0,p,.006);s.add(A);return{s,A,p}})();
// ses eksenleri: giriş N (jon v5), kitap bölümü O (v4 sesi; satırları okuyarak vurgular), v3 = O+3.6
const sf=(a,b,i,d,x={})=>{const o=OLD[i];return nw(a,b,{s:o.s,dof:o.dof,cam:t=>o.cam(t-d),up(t){o.up(t-d)},ov(t,c){o.ov(t-d,c)},...x})};
re(0,8.0,0,[[0,0],[3.02,2.92],[5.4,5.32],[6.62,6.6],[8.0,7.92]]);
re(8.0,10.82,1,[[8.0,7.92],[10.82,10.78]]);
const gC=(x,y,h)=>[-.67+1.04*(x-876)/1000,-.10+1.04*(1168-y)/1000,.06,h*1.04/1000],fC=(x,y,h)=>[.66+(x-876)/1000,(1168-y)/1000,.06,h/1000];
// tek sürekli çekim: Gefreiter'in yakası -> ikisi birden -> 1, 2, 3 -> Feldwebel'in yüzü
nw(10.82,27.42,{s:DUO.s,cam:t=>hand(K(t,fr2([[10.8,...gC(868,880,1000),-5,0,-.4,1],[13.2,...gC(858,1120,640),0,0,0,1],[14.7,...gC(856,1130,600),1.5,0,.2,1],[17.4,.10,-.19,.06,1.74,-1,0,0,1],[20.9,.16,-.21,.06,1.72,1,0,0,1],[22.9,.17,-.215,.06,1.66,1.5,0,.1,1],[25.2,...fC(872,1150,760),-2,0,-.2,1],[27.6,...fC(850,1090,600),-4,0,-.4,1]])),t,.6),
 up(t){const f=DUO.f.u,g=DUO.g.u,e=1-ss(23.0,23.8,t);g.uC.value.set(0,up(t,19.95,.6)*e,up(t,12.3,1.0)*(1-ss(15.2,16.2,t)));g.uG.value.set(0,pulse(t,20.05),pulse(t,12.7));f.uC.value.set(up(t,18.15,.7),up(t,19.2,.7),0);f.uG.value.set(pulse(t,18.25)+.7*pulse(t,24.2),pulse(t,19.3)+.7*pulse(t,24.4),0);
  const l=K(t,[[10.8,-.68,.15,.85],[14.6,-.68,-.05,.62],[16.8,0,-.15,1.45],[23,0,-.15,1.45],[25.2,.63,.0,.62],[27.5,.63,.08,.55]]);duoLook(l[0],l[1],l[2],1.0);PO.shaft.value=.45;PO.bloom.value=.5},
 ov(t,c){const f=DUO.f,g=DUO.g,z=1-ss(22.9,23.3,t),e=b=>z*(1-.4*ss(b,b+.4,t));
  {const a=1-ss(14.95,15.3,t);foot(a*ss(13.0,13.5,t),460,.8);const q=T2('RANGABZEICHEN',W/2,H-150,{sz:92,wt:700,sp:.12,al:'c',p:up(t,13.35,.6),a}),k=io(up(t,14.1,.45));if(k>0&&a>0){X.save();X.globalAlpha=a;X.strokeStyle='#A9C4E6';X.lineWidth=7;X.lineCap='round';X.shadowColor='rgba(0,0,0,.6)';X.shadowBlur=10;const w=q.w+50;X.beginPath();X.moveTo(W/2-w/2,H-146);X.lineTo(W/2-w/2+w*k,H-152);X.stroke();X.restore()}}
  trace(c,'kr',io(up(t,18.15,.8)),e(19.2),1,2.2,f);trace(c,'kl',io(up(t,18.15,.8)),e(19.2),1,2.2,f);trace(c,'sr',io(up(t,19.2,.7)),e(19.95),0,2.2,f);trace(c,'sl',io(up(t,19.2,.7)),e(19.95),0,2.2,f);trace(c,'gv',io(up(t,19.95,.6)),z,0,2.6,g);
  num(c,1,'KRAGEN',[1032,1352],70,-215,t,18.15,z,f);num(c,2,'SCHULTER',[1400,1430],38,-110,t,19.2,z,f);num(c,3,'ÄRMEL',[1345,1905],-70,-40,t,19.95,z,g)}});
// iki kitap: talim sayfaları çevrilir, sonra el kitabı ışığa kayar (v4)
sf(27.42,31.84,3,12.22);sf(31.84,37.64,4,12.22);
// aynı iki şerit, farklı rütbe
nw(37.64,46.96,{s:DUO.s,cam:t=>hand(K(t,fr2([[37.6,-.02,-.12,.06,1.44,4,0,.3,1],[40.4,.0,-.13,.06,1.24,1,0,0,1],[43.2,.0,-.15,.06,1.36,-1.5,0,0,1],[47.0,.0,-.06,.06,1.16,-4,0,-.3,1]])),t,.6),
 up(t){const f=DUO.f.u,g=DUO.g.u;f.uC.value.set(up(t,39.05,.8),up(t,41.3,.8),0);f.uG.value.set(pulse(t,39.25),pulse(t,41.5),0);g.uC.value.set(0,up(t,41.3,.8),up(t,39.05,.8));g.uG.value.set(0,pulse(t,41.5),pulse(t,39.25));duoLook(0,-.12,1.35,1.0);PO.shaft.value=.45;PO.bloom.value=.5},
 ov(t,c){const a=1-ss(40.95,41.3,t),p=io(up(t,39.15,.8)),A=P2(DUO.g.px(1012,1165),c),B=P2(DUO.f.px(558,1395),c),q=io(up(t,39.1,.7));trace(c,'gl',q,a,0,2.2,DUO.g);trace(c,'gr',q,a,0,2.2,DUO.g);trace(c,'ly',q,a,1,2.2,DUO.f);trace(c,'lz',q,a,1,2.2,DUO.f);
  if(p>0&&a>0){X.save();X.globalAlpha=a*.9;X.strokeStyle='#C4D4E4';X.lineWidth=2;X.shadowColor='rgba(0,0,0,.7)';X.shadowBlur=8;const y=300,hw=205*p;X.beginPath();X.moveTo(W/2-hw,y);X.lineTo(W/2+hw,y);X.stroke();const k=io(up(t,39.45,.6));for(const[q,s]of[[A,-1],[B,1]]){X.beginPath();X.moveTo(W/2+s*205,y);X.lineTo(lerp(W/2+s*205,q[0],k),lerp(y,q[1],k));if(k>0)X.stroke()}X.restore();T2('2 STREIFEN',W/2,y-44,{sz:72,wt:700,sp:.1,al:'c',p:up(t,39.3,.4),a})}
  const b=1-ss(46.3,46.7,t);foot(b*ss(41.1,41.5,t),420,.88);for(const v of[DUO.g.px(870,1168),DUO.f.px(876,1168)]){const x=P2(v,c)[0],q=txt('DIENSTGRAD',62,700,.12),l=x-(q.w+70)/2;T2('DIENSTGRAD',l,H-112,{sz:62,wt:700,sp:.12,p:up(t,41.35,.35),a:b});T2('?',l+q.w+28,H-114,{sz:96,wt:700,sp:0,p:up(t,41.75,.3),a:b,col:'#A9C4E6'})}}});
// başlık, sonra kitap bölümü olduğu gibi v4
sf(46.96,50.02,6,17.91);
{const b=[32.78,42.92,48.52,53.3,61.05],d=17.11;for(let i=0;i<4;i++)sf(i?b[i]+d:50.02,b[i+1]+d,7+i,d)}
// "in Camp Ritchie, Maryland": önsöz satırı, hemen ardından harita; harita cümle bitmeden ve nefeste tamamlanır
sf(78.16,81.45,11,17.11);sf(81.45,84.95,12,16.13);
// "Es sollte amerikanischen Soldaten zeigen, woran man ...": açık kitaptan levhaya dalış
{const o=OLD[13],m=t=>Math.max(68.2,t-19.11);nw(84.95,89.73,{s:o.s,dof:[.6],cam:t=>{const k=hand(o.cam(m(t)),t,.5),x=1-io(up(t,84.7,2.75));k[3]*=1+1.35*x;k[0]-=.30*x;k[1]-=.22*x;return k},up(t){o.up(m(t));const x=1-ss(85.5,87.4,t);L.uL.value.z+=.75*x;L.uL.value.x-=.3*x;L.uL.value.y-=.2*x},ov(){}})}
sf(89.73,95.1,14,19.11);
re(95.1,98.0,15,[[95.0,75.7],[95.7,77.0],[96.5,78.0],[98.1,78.95]]);
re(98.0,100.12,16,[[98,78.85],[100.2,81.4]]);
nw(100.12,105.3,{s:gard.s,cam:t=>hand(K(t,fr2([[100.1,.12,-.02,0,1.18,-14,30,-1.6],[102.3,-.10,.0,0,.92,-4,22,-.4],[105.4,-.30,.02,0,.66,4,18,.5]])),t),dof:[.9],up(t){lamp(-.15,.05,1.0,1.15);PO.shaft.value=.8;PO.bloom.value=.5;PO.fade.value=1-ss(104.2,105.2,t)},ov(t){T2('PREUSSISCHE GARDE, BERLIN',120,H-120,{sz:44,wt:700,sp:.1,p:up(t,101.3,.8),a:1-ss(104.0,104.7,t)})}});
const {kesit,pre}=await import('./kesit.js');export {pre};
// 1944: ABD askerleri bir Alman esirin başında
kesit(SH,84.95,87.75,'us',{n0:85.85,f:105,k:[.96,.86,.36,.5],g:1.12});
// sinematik geçiş: çıkan sahne içeri dalar, giren sahne geriden gelip yerine oturur
for(const p of[10.82,27.42,37.64,46.96,50.02,81.45,84.95,100.12]){const o=SH.find(q=>q.b==p),n=SH.find(q=>q.a==p),zc=(q,f)=>{const g=q.cam,u=q.up;q.cam=t=>{const k=g(t).slice();k[3]*=f(t)[0];return k};q.up=t=>{u(t);PO.soft.value=Math.max(PO.soft.value,f(t)[1])}};
 zc(o,t=>{const x=up(t,p-.6,.72);return[1-.66*x*x*x,1.5*x*x*x]});zc(n,t=>{const x=1-up(t,p-.21,.95);return[1+.85*x*x*x,1.4*x*x*x*x]})}
// zaman: cümle araları uzar, hareket oraya yayılır (zaman.json)
const INS=await (await fetch('/a/zaman.json')).json();
const cum=t=>INS.reduce((q,[p,a,w])=>q+a*ss(p-w,p+w,t),0),inv=n=>{let a=0,b=n+3;for(let i=0;i<40;i++){const m=(a+b)/2;m+cum(m)<n?a=m:b=m}return(a+b)/2};
export const TOTAL=END+INS.reduce((q,i)=>q+i[1],0);
const cam=new T.PerspectiveCamera(FOV,W/H,.02,60),cp=cam.clone(),tmp=document.createElement('canvas');tmp.width=W;tmp.height=H;const TX2=tmp.getContext('2d');
const HARD=[],DW=.21;
function shot(s,tn){const off=s.raw?INS.filter(i=>i[0]<s.a+.2).reduce((q,i)=>q+i[1],0):0,f=n=>s.raw?n-off:inv(n),t=f(tn);
 X.globalAlpha=1;X.setTransform(1,0,0,1,0,0);PO.t.value=tn;PO.fade.value=1;PO.bloom.value=.55;PO.soft.value=0;LI.m.u.uB.value=0;PO.fl.value=0;
 const k=s.cam(t);setCam(cam,k);F.uFd.value=cam.dd;F.uDof.value=s.dof?s.dof[0]*Math.min(3,1/cam.dd)*1.6:0;s.up(t);
 setCam(cp,s.cam(f(tn-.02)));const v=V(k[0],k[1],k[2]).project(cp);let wx=v.x*.3,wy=v.y*.3;if(Math.hypot(wx,wy)<.0022)wx=wy=0;PO.wh.value.set(wx,wy);
 draw(s.s,cam);X.drawImage(gl,0,0);if(PO.fade.value>0)dust(tn,PO.fade.value);s.ov(t,cam);if(PO.fade.value<1){X.globalAlpha=1-PO.fade.value;X.fillStyle='#000';X.fillRect(0,0,W,H);X.globalAlpha=1}}
export function frame(tn){const t=inv(tn),i=SH.findIndex(q=>t>=q.a&&t<q.b);X.globalAlpha=1;X.setTransform(1,0,0,1,0,0);if(i<0){X.fillStyle='#000';X.fillRect(0,0,W,H);return}
 const s=SH[i],p=SH[i-1],n=SH[i+1];let o=null,k=0;if(p&&!HARD.includes(s.a)&&t-s.a<DW){o=p;k=ss(-DW,DW,t-s.a)}else if(n&&!HARD.includes(s.b)&&s.b-t<DW){o=n;k=ss(-DW,DW,s.b-t)}
 if(!o)return shot(s,tn);shot(o,tn);TX2.drawImage(out,0,0);shot(s,tn);X.globalAlpha=1-k;X.drawImage(tmp,0,0);X.globalAlpha=1}
