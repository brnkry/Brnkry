// Ortak yardımcılar (teil1_3d.js'ten): kamera, yazı, etiket, toz, yıl sayacı
import {T,W,H,cl,ss,lerp,io,eo,up,K,gl,L,F,PO,page,bx,flat,deskM,draw,card,M,TEX} from './motor3d.js';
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
// --- Kısım 3'ten itibaren ortak: kontur, büyük sözcük, alt yazı, fotoğraf kartı, arma parçası, sahne akışı
// projeksiyonla çizilen kontur (p = çizilme oranı)
function path(c,q,p,a,lw=2.6,dash){if(p<=0||a<=0)return;q=q.map(v=>P2(v,c));q.push(q[0]);let D=0;for(let i=1;i<q.length;i++)D+=Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]);X.save();X.globalAlpha=a;X.lineJoin=X.lineCap='round';X.strokeStyle='rgba(222,234,250,.95)';X.lineWidth=lw;X.shadowColor='rgba(128,170,230,.95)';X.shadowBlur=20;
 if(dash){X.setLineDash([16,14]);X.globalAlpha=a*p}else X.setLineDash([D*p,D*2]);X.beginPath();q.forEach((v,i)=>X[i?'lineTo':'moveTo'](...v));X.stroke();X.restore()}
// alttaki büyük sözcük: tek satır, ince çizgi
function wort(s,t,a,b,o={}){const al=1-ss(b-.35,b,t),sz=o.sz||92;if(t<a-.25||al<=0)return;foot(al*ss(a-.25,a+.2,t),440,.82);if(t<a)return;const q=T2(s,W/2,H-150,{sz,wt:700,sp:.12,al:'c',p:up(t,a,o.d||.55),a:al,col:o.col}),k=io(up(t,a+.35,.55));X.save();X.globalAlpha=al*.9;X.fillStyle='#A9C4E6';const w=(q.w+10)*k;X.fillRect(W/2-w/2,H-150+sz*.62,w,3);X.restore()}
const cap=(s,t,a,b,d=.8)=>{const al=1-ss(b-.4,b,t);if(t<a-.2||al<=0)return;foot(al*ss(a-.2,a+.3,t),300,.6);if(t<a)return;T2(s,120,H-120,{sz:44,wt:700,sp:.1,p:up(t,a,d),a:al});X.save();X.fillStyle='#80A2CC';X.globalAlpha=al;X.fillRect(120,H-168,120*io(up(t,a,.6)),4);X.restore()};
const foto=(nm,w,z=1.0)=>{const s=mkS();desk(s);const p=page(nm),h=w/p.asp,A=card(w,h,p,.006);s.add(A);return{s,p,P:(u,v)=>{const q=A.pt(u,v);return[q.x,q.y,q.z]}}};

const blank1=new T.DataTexture(new Uint8Array([0,0,0,255]),1,1);blank1.needsUpdate=true;
// arma/kumaş parçası. o.e=[sol üst, sağ üst, sol alt, sağ alt] ve o.y=[üst, alt] doku pikseli; verilmezse kenar yumuşak söner. Merkez = parçanın merkezi.
function plk(nm,o={}){const m0=M[nm]||M[nm.replace(/0$/,'')],w=m0.w,h=m0.h,e=o.e,y=o.y||[0,h],cx=e?(Math.min(e[0],e[2])+Math.max(e[1],e[3]))/2:w/2,cy=(y[0]+y[1])/2;
 const u={tA:{value:TEX[nm]},tN:{value:TEX[nm+'_n']},tM:{value:TEX[nm+'_m']||blank1},uLp:{value:new T.Vector3(0,0,.5)},uI:{value:1},uO:{value:1},uS:{value:o.s??1},uR:{value:o.r||0},uC:{value:new T.Vector2(1,1)},uW:{value:new T.Vector3(1,1,1)},uV:{value:2},uE:{value:new T.Vector4(...(e||[0,w,0,w]))},uY:{value:new T.Vector2(...y)},uZ:{value:new T.Vector3(w,h,e?1:0)}};
 const g=new T.PlaneGeometry(w/1000,h/1000);g.translate((w/2-cx)/1000,(cy-h/2)/1000,0);
 const m=new T.Mesh(g,new T.ShaderMaterial({transparent:true,depthTest:false,depthWrite:false,vertexShader:`varying vec2 vUv;varying vec3 vP;varying float vD;void main(){vUv=uv;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vec4 e=viewMatrix*w;vD=-e.z;gl_Position=projectionMatrix*e;}`,
  fragmentShader:`uniform sampler2D tA,tN,tM;uniform vec3 uLp,uW,uZ;uniform vec2 uC,uY;uniform vec4 uE;uniform float uI,uO,uS,uR,uV,uFd,uDof;varying vec2 vUv;varying vec3 vP;varying float vD;void main(){float bl=clamp((abs(vD-uFd)-.03)*uDof,0.,1.)*4.5;vec3 a=pow(texture2D(tA,vUv,bl).rgb,vec3(2.2));float k=texture2D(tM,vUv,bl).r;vec3 n=texture2D(tN,vUv,bl).rgb*2.-1.;
   vec2 q=vec2(vUv.x,1.-vUv.y)*uZ.xy;float yy=(q.y-uY.x)/(uY.y-uY.x),l=mix(uE.x,uE.z,yy),r=mix(uE.y,uE.w,yy);n.x+=uR*((q.x-l)/(r-l)*2.-1.);n=normalize(n);float me=smoothstep(.10,.24,a.g)*(1.-k);
   float y=dot(a,vec3(.42,.50,.08));vec3 cl=mix(vec3(y)*vec3(.97,1.,1.05),a,uC.y),mt=mix(vec3(y)*vec3(.97,1.,1.05)*1.15,a,uC.x)*uS;a=mix(cl,mt,me);a=mix(a,uW*y*1.55,k);
   vec3 Lv=uLp-vP;float d=length(Lv);Lv/=d;vec3 Vv=normalize(cameraPosition-vP),Hh=normalize(Lv+Vv);float df=max(dot(n,Lv),0.),sp=pow(max(dot(n,Hh),0.),mix(9.,30.,me))*mix(.012,.75*uS,me),at=1./(1.+d*d*4.);
   vec2 px=max(fwidth(q),.5);float e=uZ.z>.5?smoothstep(-px.x,px.x,q.x-l)*smoothstep(-px.x,px.x,r-q.x)*smoothstep(-px.y,px.y,q.y-uY.x)*smoothstep(-px.y,px.y,uY.y-q.y):smoothstep(0.,.05,vUv.x)*smoothstep(1.,.95,vUv.x)*smoothstep(0.,.06,vUv.y)*smoothstep(1.,.94,vUv.y);
   vec3 sc=mix(vec3(.93,.97,1.),mix(vec3(.93,.97,1.),vec3(1.,.80,.42),step(0.,a.r-a.b*1.8)*uC.x),me);vec3 c=a*(.06+df*2.5*at)+sc*sp*at*1.2;c*=uI;c=c/(1.+c*.35);e*=texture2D(tA,vUv,bl).a*(1.-smoothstep(uV-.02,uV,texture2D(tM,vUv,bl).g));gl_FragColor=vec4(pow(c,vec3(1./2.2)),e*uO);}`,uniforms:{...u,...F}}));
 m.u=u;m.frustumCulled=false;m.px=(x,y2)=>m.localToWorld(V((x-cx)/1000,(cy-y2)/1000,.004));m.lit=(x,y2,z,i)=>{u.uLp.value.set(m.position.x+x,m.position.y+y2,m.position.z+z);u.uI.value=i};return m}
// sahne listesi -> film. dal = içeri dalışlı kesmeler; kap(t) = bölüm etiketi
function film(SH,dal,kap){for(const p of dal){const o=SH.find(q=>Math.abs(q.b-p)<.001),n=SH.find(q=>Math.abs(q.a-p)<.001),zc=(q,f)=>{const g=q.cam,u=q.up;q.cam=t=>{const k=g(t).slice();k[3]*=f(t)[0];return k};q.up=t=>{u(t);PO.soft.value=Math.max(PO.soft.value,f(t)[1])}};
  zc(o,t=>{const x=up(t,p-.6,.72);return[1-.60*x*x*x,1.5*x*x*x]});zc(n,t=>{const x=1-up(t,p-.21,.95);return[1+.75*x*x*x,1.4*x*x*x*x]})}
 const cam=new T.PerspectiveCamera(FOV,W/H,.02,60),cp=cam.clone(),tmp=document.createElement('canvas');tmp.width=W;tmp.height=H;const TX2=tmp.getContext('2d'),DW=.21;
 const shot=(s,t)=>{X.globalAlpha=1;X.setTransform(1,0,0,1,0,0);PO.t.value=t;PO.fade.value=1;PO.bloom.value=.55;PO.soft.value=0;PO.fl.value=0;const k=s.cam(t);setCam(cam,k);F.uFd.value=cam.dd;F.uDof.value=s.dof?s.dof[0]*Math.min(3,1/cam.dd)*1.6:0;s.up(t);
  setCam(cp,s.cam(t-.02));const v=V(k[0],k[1],k[2]).project(cp);let wx=v.x*.3,wy=v.y*.3;if(Math.hypot(wx,wy)<.0022)wx=wy=0;PO.wh.value.set(wx,wy);draw(s.s,cam);X.drawImage(gl,0,0);if(PO.fade.value>0)dust(t,PO.fade.value);s.ov(t,cam);if(PO.fade.value<1){X.globalAlpha=1-PO.fade.value;X.fillStyle='#000';X.fillRect(0,0,W,H);X.globalAlpha=1}};
 return t=>{const i=SH.findIndex(q=>t>=q.a&&t<q.b);X.globalAlpha=1;X.setTransform(1,0,0,1,0,0);if(i<0){X.fillStyle='#000';X.fillRect(0,0,W,H);return}
  const s=SH[i],p=SH[i-1],n=SH[i+1];let o=null,k=0;if(p&&t-s.a<DW){o=p;k=ss(-DW,DW,t-s.a)}else if(n&&s.b-t<DW){o=n;k=ss(-DW,DW,s.b-t)}
  if(!o)shot(s,t);else{shot(o,t);TX2.drawImage(out,0,0);shot(s,t);X.globalAlpha=1-k;X.drawImage(tmp,0,0);X.globalAlpha=1}kap(t)}}
// bölüm etiketi: 0,3 - 4,9 s
const kapitel=(n,s)=>t=>{const a=1-ss(4.5,4.9,t),x=120;if(a<=0)return;const g=X.createRadialGradient(150,120,0,150,120,760);g.addColorStop(0,'rgba(3,5,9,.86)');g.addColorStop(.45,'rgba(3,5,9,.62)');g.addColorStop(1,'rgba(3,5,9,0)');X.save();X.globalAlpha=a*ss(.3,.7,t);X.fillStyle=g;X.fillRect(0,0,1000,900);X.restore();T2(String(n),x,150,{sz:120,wt:700,sp:0,p:up(t,.5,.4),a,col:'#A9C4E6'});X.save();X.globalAlpha=a;X.fillStyle='#A9C4E6';X.fillRect(x+86,104,3,92*io(up(t,.55,.5)));X.restore();T2('KAPITEL',x+112,120,{sz:28,wt:600,sp:.3,p:up(t,.7,.5),a,col:'#C4D4E4'});T2(s,x+112,170,{sz:62,wt:700,sp:.07,p:up(t,.8,.7),a})};
export{out,X,V,FOV,setCam,hand,lamp,mkS,desk,txt,T2,P2,tag,dust,years,foot,path,wort,cap,foto,plk,film,kapitel};
