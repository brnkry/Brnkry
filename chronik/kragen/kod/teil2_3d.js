// Kragen Teil 2 "Die Garde". Sahne zamanı = render zamanı (nefesler ses2_3d.py yerleşiminde).
window.KTEX=['desk','garde','kaiser','hind','rw28','hb26','pg','pg_n','pn','pn_n','la','la_n'];
const {T,W,H,cl,ss,lerp,io,eo,up,K,gl,L,F,PO,page,bx,flat,book,card,draw,M,TEX}=await import('./motor3d.js');
const {out,X,V,FOV,setCam,hand,lamp,mkS,desk,txt,T2,P2,tag,dust,years,foot,kademe}=await import('./ortak.js');
export const END=86.4;const TIK=await (await fetch('/a/tik2.json')).json();
const fr2=k=>{k.free=1;return k},SH=[],nw=(a,b,o)=>{o.a=a;o.b=b;SH.push(o);return o};
const pulse=(t,a)=>ss(a,a+.18,t)*(1-ss(a+.25,a+1.1,t));
// arma dokusu: ışık yalar; uC.x metal/işleme rengi, uC.y kumaş rengi (0 = siyah beyaz)
function patch(nm){const u={tA:{value:TEX[nm]},tN:{value:TEX[nm+'_n']},uLp:{value:new T.Vector3(0,0,.5)},uI:{value:1},uB:{value:0},uC:{value:new T.Vector2(1,1)}};
 const m=new T.Mesh(new T.PlaneGeometry(2.4,1.2),new T.ShaderMaterial({transparent:true,vertexShader:`varying vec2 vUv;varying vec3 vP;varying float vD;void main(){vUv=uv;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vec4 e=viewMatrix*w;vD=-e.z;gl_Position=projectionMatrix*e;}`,
  fragmentShader:`uniform sampler2D tA,tN;uniform vec3 uLp;uniform vec2 uC;uniform float uI,uB,uFd,uDof;varying vec2 vUv;varying vec3 vP;varying float vD;void main(){float bl=clamp((abs(vD-uFd)-.03)*uDof,0.,1.)*4.5+uB;vec3 a=pow(texture2D(tA,vUv,bl).rgb,vec3(2.2));vec3 n=normalize(texture2D(tN,vUv,bl).rgb*2.-1.);float me=smoothstep(.10,.24,a.g);
   float y=dot(a,vec3(.42,.50,.08));a=mix(mix(vec3(y)*vec3(.97,1.,1.05),a,uC.y),mix(vec3(y)*vec3(.97,1.,1.05)*1.15,a,uC.x),me);
   vec3 Lv=uLp-vP;float d=length(Lv);Lv/=d;vec3 Vv=normalize(cameraPosition-vP),Hh=normalize(Lv+Vv);float df=max(dot(n,Lv),0.),sp=pow(max(dot(n,Hh),0.),mix(9.,30.,me))*mix(.015,.75,me),at=1./(1.+d*d*4.);
   float e=smoothstep(0.,.05,vUv.x)*smoothstep(1.,.95,vUv.x)*smoothstep(0.,.09,vUv.y)*smoothstep(1.,.91,vUv.y);
   vec3 sc=mix(vec3(.93,.97,1.),mix(vec3(.93,.97,1.),vec3(1.,.80,.42),step(.0,a.r-a.b*1.8)*uC.x),me);
   vec3 c=a*(.06+df*2.5*at)+sc*sp*at*1.2;c=c*uI;c=c/(1.+c*.35);gl_FragColor=vec4(pow(c,vec3(1./2.2)),e);}`,uniforms:{...u,...F}}));m.u=u;return m}
const px=(x,y,o)=>V((x-1200)/1000*(o?o.scale.x:1)+(o?o.position.x:0),(600-y)/1000*(o?o.scale.y:1)+(o?o.position.y:0),.004);
const litP=(m,x,y,z,i,b=0)=>{m.u.uLp.value.set(x,y,z);m.u.uI.value=i;m.u.uB.value=b};
// projeksiyonla çizilen kontur (p = çizilme oranı)
function path(c,q,p,a,lw=2.6,dash){if(p<=0||a<=0)return;q=q.map(v=>P2(v,c));q.push(q[0]);let D=0;for(let i=1;i<q.length;i++)D+=Math.hypot(q[i][0]-q[i-1][0],q[i][1]-q[i-1][1]);X.save();X.globalAlpha=a;X.lineJoin=X.lineCap='round';X.strokeStyle='rgba(222,234,250,.95)';X.lineWidth=lw;X.shadowColor='rgba(128,170,230,.95)';X.shadowBlur=20;
 if(dash){X.setLineDash([16,14]);X.globalAlpha=a*p}else X.setLineDash([D*p,D*2]);X.beginPath();q.forEach((v,i)=>X[i?'lineTo':'moveTo'](...v));X.stroke();X.restore()}
const rr=(x0,x1,y0,y1,o,r=46)=>{const q=[];for(const[cx,cy,a]of[[x0+r,y0+r,Math.PI],[x1-r,y0+r,-Math.PI/2],[x1-r,y1-r,0],[x0+r,y1-r,Math.PI/2]])for(let i=0;i<=6;i++)q.push(px(cx+r*Math.cos(a+i/6*Math.PI/2),cy+r*Math.sin(a+i/6*Math.PI/2),o));return q};
// alttaki büyük sözcük: tek satır, ince çizgi
function wort(s,t,a,b,o={}){const al=1-ss(b-.35,b,t),sz=o.sz||92;if(t<a-.25||al<=0)return;foot(al*ss(a-.25,a+.2,t),440,.82);if(t<a)return;const q=T2(s,W/2,H-150,{sz,wt:700,sp:.12,al:'c',p:up(t,a,o.d||.55),a:al,col:o.col}),k=io(up(t,a+.35,.55));X.save();X.globalAlpha=al*.9;X.fillStyle='#A9C4E6';const w=(q.w+10)*k;X.fillRect(W/2-w/2,H-150+sz*.62,w,3);X.restore()}
const cap=(s,t,a,b)=>{const al=1-ss(b-.4,b,t);if(t<a-.2||al<=0)return;foot(al*ss(a-.2,a+.3,t),300,.6);if(t<a)return;T2(s,120,H-120,{sz:44,wt:700,sp:.1,p:up(t,a,.8),a:al});X.save();X.fillStyle='#80A2CC';X.globalAlpha=al;X.fillRect(120,H-168,120*io(up(t,a,.6)),4);X.restore()};
const foto=(nm,w,z=1.0)=>{const s=mkS();desk(s);const p=page(nm),h=w/p.asp,A=card(w,h,p,.006);s.add(A);return{s,p,P:(u,v)=>{const q=A.pt(u,v);return[q.x,q.y,q.z]}}};
const GA=foto('garde',1.57),KA=foto('kaiser',1.9),HI=foto('hind',1.2),RW=foto('rw28',1.6);

// 1 Bu askerler Garde: sıraların önünden kayan kamera
nw(0,2.95,{s:GA.s,cam:t=>hand(K(t,fr2([[0,...GA.P(.80,.50),.50,12,24,1],[1.6,...GA.P(.66,.49),.52,5,20,.3],[3.1,...GA.P(.47,.47),.47,-3,17,-.4]])),t),dof:[.9],up(t){lamp(.1,.05,1.0,1.15);PO.shaft.value=.7;PO.bloom.value=.5;PO.fade.value=ss(0,.55,t)},ov(){}});
// 2 Litze -> Doppellitze -> Kragenspiegel, tek çekim
const S2=(()=>{const s=mkS(),m=patch('pg');s.add(m);return{s,m}})();
nw(2.95,13.35,{s:S2.s,cam:t=>hand(K(t,fr2([[2.9,-.62,.02,0,.46,-34,54,-3],[4.6,-.42,.17,0,.60,-16,40,-1.2],[6.4,-.30,.12,0,.82,-6,30,-.4],[8.6,-.10,.0,0,1.05,0,24,0],[10.4,-.02,-.04,0,1.22,3,20,.2],[12.0,.0,-.07,0,1.42,2,16,.2],[13.5,.02,-.07,0,1.36,-2,18,-.2]])),t,.6),dof:[1.5],
 up(t){const k=up(t,2.9,10.4);litP(S2.m,lerp(-1.1,.8,io(k)),.55,.50,1.25);PO.shaft.value=.25;PO.bloom.value=.45},
 ov(t,c){const a=1-ss(10.2,10.6,t);tag(c,px(820,330),150,-150,'LITZE',t,5.15,7.0,{sz:64});for(const[y0,t0]of[[392,6.75],[808,7.15]])path(c,rr(422,2092,y0-156,y0+156),io(up(t,t0,.9)),a*(1-.55*ss(8.9,9.4,t)));
  wort('DOPPELLITZE',t,9.02,10.65);const b=1-ss(12.95,13.3,t);path(c,rr(296,2094,116,1084,null,8),io(up(t,10.75,1.1)),b,3.2);wort('KRAGENSPIEGEL',t,11.98,13.32)}});
// 3 1814
nw(13.35,17.95,{s:S2.s,cam:t=>hand(K(t,fr2([[13.3,.62,.22,0,.40,26,56,2.2],[15.6,.10,.18,0,.46,8,50,.4],[18.1,-.50,.10,0,.58,-14,44,-1.4]])),t,.5),dof:[1.9],up(t){const k=up(t,13.3,4.7);litP(S2.m,lerp(.9,-.9,k),.60,.34,1.25);PO.shaft.value=.25;PO.bloom.value=.5},
 ov(t){const a=1-ss(17.55,17.9,t);foot(a*ss(14.2,14.7,t),560,.86);T2('1814',W/2,H-300,{sz:210,wt:700,sp:.02,al:'c',p:up(t,14.6,.5),a});T2('EIN VORRECHT',W/2,H-140,{sz:60,wt:700,sp:.22,al:'c',p:up(t,16.95,.5),a,col:'#C4D4E4'})}});
// 4 Muhafız yakası yanında hat alayının boş yakası
const S4=(()=>{const s=mkS(),a=patch('pg'),b=patch('pn');a.scale.setScalar(.78);b.scale.setScalar(.78);a.position.x=-.90;b.position.x=.90;s.add(a,b);return{s,a,b}})();
nw(17.95,22.45,{s:S4.s,cam:t=>hand(K(t,fr2([[17.9,-.92,-.02,0,1.05,-8,26,-.6],[18.9,-.60,-.05,0,1.35,-3,20,-.2],[20.2,-.02,-.08,0,2.08,0,10,0],[22.6,.0,-.08,0,2.0,1,10,.1]])),t,.5),
 up(t){litP(S4.a,-.8,.5,.62,1.35-.35*ss(20,21,t));litP(S4.b,lerp(.0,1.3,up(t,19,3)),.5,.62,1.5);PO.shaft.value=.25;PO.bloom.value=.45},
 ov(t,c){const f=(m,s,t0,col)=>{const q=P2(px(1200,1290,m),c);T2(s,q[0],q[1],{sz:66,wt:700,sp:.12,al:'c',p:up(t,t0,.5),a:1-ss(22.1,22.4,t),col})};f(S4.a,'GARDE',18.2);f(S4.b,'LINIENREGIMENT',19.95);path(c,rr(300,2090,120,1080,S4.b,8),ss(21.1,21.5,t),.75*(1-ss(22.1,22.4,t)),2.4,1)}});
// 5 Bis 1918: kimler taşıyordu
nw(22.45,33.1,{s:KA.s,cam:t=>hand(K(t,fr2([[22.4,...KA.P(.70,.50),.62,12,30,1],[25.2,...KA.P(.52,.55),.86,4,24,.3],[29,...KA.P(.44,.56),.84,-1,20,0],[33.2,...KA.P(.36,.57),.72,-6,20,-.6]])),t),dof:[.8],up(t){lamp(-.05,.05,1.2,1.12);PO.shaft.value=.7;PO.bloom.value=.45},
 ov(t){const a=1-ss(32.65,33.0,t);foot(a*ss(22.9,23.5,t),520,.9);T2('BIS 1918',120,H-262,{sz:96,wt:700,sp:.06,p:up(t,23.05,.5),a});let x=120;const it=[['GARDE',27.55],['GENERALE',28.45],['HOHE STÄBE',29.55],['AUSGEWÄHLTE REGIMENTER',30.80]];
  for(const[s,t0]of it){const q=txt(s,50,700,.1),p=up(t,t0,.5);X.save();X.globalAlpha=a*io(p);X.fillStyle='#80A2CC';X.fillRect(x,H-184,(q.w)*io(p),4);X.restore();T2(s,x,H-140,{sz:50,wt:700,sp:.1,p,a});x+=q.w+78}}});
// 6 Elite
nw(33.1,37.25,{s:GA.s,cam:t=>hand(K(t,fr2([[33.0,...GA.P(.36,.50),.80,8,24,.6],[35.2,...GA.P(.27,.45),.58,1,20,0],[37.4,...GA.P(.215,.41),.42,-5,18,-.6]])),t),dof:[.9],up(t){lamp(-.35,.05,.8,1.15);PO.shaft.value=.8;PO.bloom.value=.5},ov(){}});
// 7 Amerikan el kitabı s. 26: General officers -> yaka çizimi
const HB=(()=>{const s=mkS();desk(s);const p=page('hb26'),b=book(.684,1.1,.05,.06,page(null),p);s.add(b);p.tr(0,'(Generale)',.845,.4415,.26);return{s,p,b,P:(u,v)=>{const q=b.pt(1,u,v);return[q.x,q.y,q.z]}}})();
nw(37.25,44.3,{s:HB.s,cam:t=>hand(K(t,fr2([[37.2,...HB.P(.45,.40),.95,-20,40,-2],[38.9,...HB.P(.56,.455),.44,-8,32,-.8],[40.2,...HB.P(.56,.47),.36,-4,30,-.3],[41.6,...HB.P(.53,.495),.20,2,30,.3],[44.5,...HB.P(.525,.496),.165,7,30,.8]])),t),dof:[1.3],up(t){lamp(.36,.05,.55,.90);HB.p.hl(t,[[[.375,.4305,.700,.4525],37.75,.85]],null);HB.p.trp(t,38.5);PO.shaft.value=.7;PO.bloom.value=.45},ov(){}});
// 8-11 Larisch işlemesi: siyah beyaz, sonra altın ve parlak kırmızı
const LA=(()=>{const s=mkS(),m=patch('la');s.add(m);return{s,m}})();
nw(44.3,55.2,{s:LA.s,cam:t=>hand(K(t,fr2([[44.2,-.66,.06,0,.42,-30,54,-2.4],[47.0,-.30,.05,0,.56,-14,44,-1],[49.2,-.08,.04,0,.66,-2,34,0],[51.6,.06,.03,0,.74,5,30,.4],[55.4,.34,-.02,0,.66,16,36,1.6]])),t,.6),dof:[1.7],
 up(t){litP(LA.m,lerp(-1.1,1.0,up(t,44.2,11.2)),.55,.42,1.5);LA.m.u.uC.value.set(0,0);PO.shaft.value=.25;PO.bloom.value=.4},ov(t,c){wort('18. JAHRHUNDERT',t,45.75,48.1);tag(c,px(1050,600),150,-395,'KNOPFLOCH',t,48.45,51.2,{sz:60});wort('GENERALLEUTNANT VON LARISCH',t,52.55,55.1,{sz:76,d:.8})}});
nw(55.2,59.8,{s:LA.s,cam:t=>hand(K(t,fr2([[55.1,.45,.0,0,1.0,20,38,1.5],[60,.05,.05,0,1.12,4,30,.2]])),t,.4),up(t){litP(LA.m,lerp(1.0,-.4,up(t,55.2,4.6)),.55,.5,.50,2.2);LA.m.u.uC.value.set(0,0);PO.shaft.value=.25;PO.bloom.value=.3},
 ov(t){const q=kademe(TIK[0]),a=ss(55.25,55.5,t)*(1-ss(59.4,59.75,t));years(q.yr,t,a,[[1806,'1806  ENDE DES REGIMENTS']],0,q.y,q.hit?16:0);T2('MÄRZ',W/2,H-475,{sz:64,wt:700,sp:.3,al:'c',p:up(t,56.5,.35),a,col:'#C4D4E4'});
  const p=io(up(t,57.0,.8));if(p>0){const y=H-330,x0=430,x1=W/2-250;T2('1806',120,y,{sz:110,wt:700,sp:0,p:up(t,57.0,.35),a,col:'#A9C4E6'});T2('ENDE DES REGIMENTS',120,y+84,{sz:34,wt:700,sp:.1,p:up(t,57.9,.5),a,col:'#C4D4E4'});X.save();X.globalAlpha=a;X.strokeStyle='#A9C4E6';X.lineWidth=4;X.beginPath();X.moveTo(x0-60,y);X.lineTo(lerp(x0-60,x1,p),y);X.stroke();X.restore();T2('94 JAHRE',(x0-60+x1)/2,y-38,{sz:44,wt:700,sp:.08,al:'c',p:up(t,57.35,.4),a})}}});
nw(59.8,66.4,{s:LA.s,cam:t=>hand(K(t,fr2([[59.7,-.05,.04,0,1.50,-16,34,-1.2],[62.4,.0,-.04,0,1.40,-5,24,-.3],[64.4,.02,-.02,0,1.22,2,20,.1],[66.6,.03,.0,0,1.10,7,22,.5]])),t,.5),up(t){litP(LA.m,lerp(-.8,.6,up(t,60,6)),.5,.60,1.5+.5*pulse(t,64.3));LA.m.u.uC.value.set(up(t,64.25,.45),up(t,64.95,.6));PO.shaft.value=.3;PO.bloom.value=.5},
 ov(t){wort('KRAGENABZEICHEN DER GENERALE',t,62.5,64.2,{sz:76,d:.5})}});
nw(66.4,69.35,{s:LA.s,cam:t=>hand(K(t,fr2([[66.3,-.42,.06,0,.62,-22,48,-1.6],[69.5,.10,-.06,0,.78,-4,40,-.2]])),t,.5),dof:[1.5],up(t){litP(LA.m,lerp(-.9,.6,up(t,66.4,3)),.55,.42,1.4);LA.m.u.uC.value.set(1,1);PO.shaft.value=.25;PO.bloom.value=.5},
 ov(t){const q=kademe(TIK[1]),h=ss(68.40,68.52,t),a=ss(66.4,66.6,t)*(1-ss(69.05,69.33,t));years(q.yr,t,a*(1-h),[[1955,'1955  BUNDESWEHR']],0,q.y,q.hit?16:0);if(h>0){foot(a*h,330,.78);T2('HEUTE',W/2,H-322,{sz:190,wt:700,sp:.02,al:'c',a:a*h})}}});
// 12 Hindenburg: orijinal siyah beyaz fotoğraf, iki şerit
const hp=(x,y)=>V(...HI.P(x/2458,y/2400)),HA=[[1455,809],[1480,811],[1428,872],[1413,892],[1413,853]].map(v=>hp(...v)),HB2=[[1517,786],[1527,795],[1525,819],[1502,838],[1411,948],[1407,905],[1417,890],[1434,872]].map(v=>hp(...v));
nw(69.35,78.55,{s:HI.s,cam:t=>hand(K(t,fr2([[69.2,...HI.P(.50,.50),1.06,10,24,.8],[71.6,...HI.P(.53,.40),.80,4,20,.3],[73.7,...HI.P(.585,.365),.26,0,16,0],[76.0,...HI.P(.59,.365),.205,-3,16,-.2],[78.7,...HI.P(.59,.36),.225,-6,18,-.6]])),t),dof:[.8],up(t){const k=ss(72,73.6,t);lamp(lerp(.0,.10,k),lerp(.05,.16,k),lerp(.95,.5,k),lerp(1.15,.95,k));PO.shaft.value=.6;PO.bloom.value=.4},
 ov(t,c){cap('PAUL VON HINDENBURG',t,70.2,72.6);const a=1-ss(78.1,78.45,t);path(c,HA,io(up(t,73.6,.6)),a,3);path(c,HB2,io(up(t,73.95,.7)),a,3);wort('LITZEN DER GARDE',t,75.05,78.4)}});
// 13 Reichswehr 1928
nw(78.55,86.4,{s:RW.s,cam:t=>hand(K(t,fr2([[78.4,...RW.P(.50,.50),1.0,-8,28,-.8],[81.0,...RW.P(.68,.56),.60,-2,22,-.2],[83.6,...RW.P(.78,.58),.44,3,20,.3],[86.6,...RW.P(.82,.585),.37,7,20,.8]])),t),dof:[.8],up(t){lamp(.25,-.05,1.0,1.2);PO.shaft.value=.7;PO.bloom.value=.45;PO.fade.value=1-ss(85.2,86.3,t)},ov(t){cap('SOLDATEN DER REICHSWEHR, 1928',t,80.95,85.3)}});
const {kesit,pre}=await import('./kesit.js');export {pre};
const kaOv=SH.find(q=>q.a==22.45).ov,laOv=SH.find(q=>q.a==59.8).ov;
// Riga, Eylül 1917: generaller, Kaiser Wilhelm II.
kesit(SH,28.3,33.1,'rigag',{f:135,k:[.96,.84,.62,.55],ov:kaOv});
kesit(SH,59.8,62.4,'rigak',{f:110,k:[.96,.88,.5,.55],ov(t,c){cap('KAISER WILHELM II. IN RIGA, 1917',t,60.05,62.45)}});
// geçişler: çıkan sahne içeri dalar, giren geriden oturur (Kısım 1 ile aynı)
for(const p of[2.95,17.95,22.45,28.3,33.1,37.25,44.3,59.8,69.35,78.55]){const o=SH.find(q=>q.b==p),n=SH.find(q=>q.a==p),zc=(q,f)=>{const g=q.cam,u=q.up;q.cam=t=>{const k=g(t).slice();k[3]*=f(t)[0];return k};q.up=t=>{u(t);PO.soft.value=Math.max(PO.soft.value,f(t)[1])}};
 zc(o,t=>{const x=up(t,p-.6,.72);return[1-.60*x*x*x,1.5*x*x*x]});zc(n,t=>{const x=1-up(t,p-.21,.95);return[1+.75*x*x*x,1.4*x*x*x*x]})}
// bölüm etiketi
function kap(t){const a=1-ss(4.5,4.9,t),x=120;if(a<=0)return;const g=X.createRadialGradient(150,120,0,150,120,760);g.addColorStop(0,'rgba(3,5,9,.86)');g.addColorStop(.45,'rgba(3,5,9,.62)');g.addColorStop(1,'rgba(3,5,9,0)');X.save();X.globalAlpha=a*ss(.3,.7,t);X.fillStyle=g;X.fillRect(0,0,1000,900);X.restore();T2('2',x,150,{sz:120,wt:700,sp:0,p:up(t,.5,.4),a,col:'#A9C4E6'});X.save();X.globalAlpha=a;X.fillStyle='#A9C4E6';X.fillRect(x+86,104,3,92*io(up(t,.55,.5)));X.restore();T2('KAPITEL',x+112,120,{sz:28,wt:600,sp:.3,p:up(t,.7,.5),a,col:'#C4D4E4'});T2('DIE GARDE',x+112,170,{sz:62,wt:700,sp:.07,p:up(t,.8,.7),a})}
export const TOTAL=END;
const cam=new T.PerspectiveCamera(FOV,W/H,.02,60),cp=cam.clone(),tmp=document.createElement('canvas');tmp.width=W;tmp.height=H;const TX2=tmp.getContext('2d'),DW=.21;
function shot(s,t){X.globalAlpha=1;X.setTransform(1,0,0,1,0,0);PO.t.value=t;PO.fade.value=1;PO.bloom.value=.55;PO.soft.value=0;PO.fl.value=0;const k=s.cam(t);setCam(cam,k);F.uFd.value=cam.dd;F.uDof.value=s.dof?s.dof[0]*Math.min(3,1/cam.dd)*1.6:0;s.up(t);
 setCam(cp,s.cam(t-.02));const v=V(k[0],k[1],k[2]).project(cp);let wx=v.x*.3,wy=v.y*.3;if(Math.hypot(wx,wy)<.0022)wx=wy=0;PO.wh.value.set(wx,wy);draw(s.s,cam);X.drawImage(gl,0,0);if(PO.fade.value>0)dust(t,PO.fade.value);s.ov(t,cam);if(PO.fade.value<1){X.globalAlpha=1-PO.fade.value;X.fillStyle='#000';X.fillRect(0,0,W,H);X.globalAlpha=1}}
export function frame(t){const i=SH.findIndex(q=>t>=q.a&&t<q.b);X.globalAlpha=1;X.setTransform(1,0,0,1,0,0);if(i<0){X.fillStyle='#000';X.fillRect(0,0,W,H);return}
 const s=SH[i],p=SH[i-1],n=SH[i+1];let o=null,k=0;if(p&&t-s.a<DW){o=p;k=ss(-DW,DW,t-s.a)}else if(n&&s.b-t<DW){o=n;k=ss(-DW,DW,s.b-t)}
 if(!o)shot(s,t);else{shot(o,t);TX2.drawImage(out,0,0);shot(s,t);X.globalAlpha=1-k;X.drawImage(tmp,0,0);X.globalAlpha=1}kap(t)}
