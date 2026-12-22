// Ortak yardımcılar (teil1_3d.js'ten): kamera, yazı, etiket, toz, yıl sayacı
import {T,W,H,cl,ss,lerp,io,eo,up,K,gl,L,F,PO,page,bx,flat,deskM,draw,M,TEX} from './motor3d.js';
const out=document.getElementById('o');out.width=W;out.height=H;const X=out.getContext('2d');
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
function dust(t,a=1){X.save();X.globalCompositeOperation='lighter';for(let i=0;i<46;i++){const r=(i*73.13)%1,s=.6+((i*37.7)%10)/10*2.2,q=((i*127.1)%97)/97,x=((q*W*1.2+t*(8+s*9)+60*Math.sin(t*.3+i))%(W*1.2))-W*.1,y=(((i*311.7)%89)/89*H*1.2+t*(-5-s*4)+40*Math.sin(t*.23+i*2)+H*24)%(H*1.2)-H*.1;const rr=s*(i%9==0?7:2.1),al=(i%9==0?.05:.16)*(.6+.4*Math.sin(t*.9+i*1.7))*a*Math.exp(-x/W*1.1);const g=X.createRadialGradient(x,y,0,x,y,rr*1.6);g.addColorStop(0,`rgba(200,218,240,${al})`);g.addColorStop(1,'rgba(200,218,240,0)');X.fillStyle=g;X.fillRect(x-rr*2,y-rr*2,rr*4,rr*4)}X.restore()}
// yıl sayacı + kademeli zaman cetveli: tik.json'daki karede yıl atlar, aynı karede ses tıklar
export const kademe=q=>{const f=Math.round(PO.t.value*25);let j=0;while(j<q.length-1&&f>=q[j+1][0])j++;const y=q[j][1],hit=j>0&&f==q[j][0];return{y,yr:hit?y+.38*(q[j-1][1]-y):y,hit}};
function years(yr,t,a,marks,spd,yS=yr,dy=0){X.save();X.globalAlpha=a;const cy=H-150,px=17;const g=X.createLinearGradient(0,H-330,0,H);g.addColorStop(0,'rgba(2,4,8,0)');g.addColorStop(1,'rgba(2,4,8,.78)');X.fillStyle=g;X.fillRect(0,H-330,W,330);
 X.strokeStyle='rgba(205,220,240,.75)';for(let y=Math.floor(yr-62);y<yr+62;y++){const x=W/2+(y-yr)*px,k=Math.exp(-(((x-W/2)/620)**2));X.globalAlpha=a*k;X.lineWidth=y%10==0?2.4:1.3;X.beginPath();X.moveTo(x,cy+34);X.lineTo(x,cy+(y%10==0?62:47));X.stroke();if(y%10==0)T2(String(y),x,cy+88,{sz:24,wt:500,sp:.06,al:'c',a:a*k*.8,col:'#C4D4E4'})}
 for(const[y,s]of marks){const x=W/2+(y-yr)*px,k=Math.exp(-(((x-W/2)/620)**2));if(k<.02)continue;X.globalAlpha=a*k;X.strokeStyle='#80A2CC';X.lineWidth=4;X.beginPath();X.moveTo(x,cy-44);X.lineTo(x,cy+64);X.stroke();T2(s,x+18,cy-22,{sz:40,wt:700,sp:.08,a:a*k,col:'#BCD4F4'})}
 X.restore();X.save();X.globalAlpha=a;X.fillStyle='#EEF3FA';X.beginPath();X.moveTo(W/2,cy+28);X.lineTo(W/2-9,cy+14);X.lineTo(W/2+9,cy+14);X.fill();X.restore();
 const s=String(Math.round(yS));const q=txt('0',190,700,0),wd=q.w+6;for(let i=0;i<4;i++){const n=Math.min(6,1+Math.floor(spd*(i==3?.12:i==2?.02:0)));for(let j=0;j<n;j++)T2(s[i],W/2+(i-1.5)*wd,cy-172+dy+(j-(n-1)/2)*13,{sz:190,wt:700,sp:0,al:'c',a:a/Math.pow(n,.72)})}}
const foot=(a,h=420,k=.72)=>{const g=X.createLinearGradient(0,H-h,0,H);g.addColorStop(0,'rgba(2,4,8,0)');g.addColorStop(1,`rgba(2,4,8,${k})`);X.save();X.globalAlpha=a;X.fillStyle=g;X.fillRect(0,H-h,W,h);X.restore()};
export{out,X,V,FOV,setCam,hand,lamp,mkS,desk,txt,T2,P2,tag,dust,years,foot};
