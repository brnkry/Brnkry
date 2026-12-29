// Panzer II als 3D-Modell im dunklen Studio (vereinfacht nach Massen 4,81 x 2,22 x 1,99 m). frame(t) mit Filmzeit in Sekunden
import * as T from 'three';
import {RoomEnvironment} from '/node_modules/three/examples/jsm/environments/RoomEnvironment.js';
import {RoundedBoxGeometry} from '/node_modules/three/examples/jsm/geometries/RoundedBoxGeometry.js';
const W=1920,H=1080,cv=document.getElementById('o'),R=new T.WebGLRenderer({canvas:cv,antialias:true,preserveDrawingBuffer:true});
R.setSize(W,H,false);R.shadowMap.enabled=true;R.shadowMap.type=T.PCFSoftShadowMap;R.toneMapping=T.ACESFilmicToneMapping;R.toneMappingExposure=1.0;
const S=new T.Scene();S.background=new T.Color(0x0b1016);S.fog=new T.Fog(0x0b1016,9,24);
const pm=new T.PMREMGenerator(R);S.environment=pm.fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.22;
const cam=new T.PerspectiveCamera(30,W/H,.1,60);
let sd=7;const rnd=()=>{sd=(sd*16807)%2147483647;return sd/2147483647};
// ---------- Stoffe
function lack(n,grund,var_,kr){const c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d');g.fillStyle=`rgb(${grund})`;g.fillRect(0,0,n,n);
 for(let i=0;i<520;i++){const x=rnd()*n,y=rnd()*n,r=20+rnd()*150,q=g.createRadialGradient(x,y,0,x,y,r),d=rnd()<.5?0:255;q.addColorStop(0,`rgba(${d},${d},${d},${var_*rnd()})`);q.addColorStop(1,`rgba(${d},${d},${d},0)`);g.fillStyle=q;for(const[ox,oy]of[[0,0],[n,0],[-n,0],[0,n],[0,-n]]){g.setTransform(1,0,0,1,ox,oy);g.fillRect(x-r,y-r,2*r,2*r)}g.setTransform(1,0,0,1,0,0)}
 for(let i=0;i<kr;i++){g.strokeStyle=`rgba(${rnd()<.6?'165,170,175':'20,20,22'},${.05+rnd()*.22})`;g.lineWidth=.5+rnd()*1.1;const x=rnd()*n,y=rnd()*n,a=rnd()*.8-.4,l=10+rnd()*90;g.beginPath();g.moveTo(x,y);g.lineTo(x+l*Math.cos(a),y+l*Math.sin(a));g.stroke()}
 const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;t.colorSpace=T.SRGBColorSpace;t.anisotropy=8;return t}
function korn(n){const c=document.createElement('canvas');c.width=c.height=n;const g=c.getContext('2d'),d=g.createImageData(n,n);for(let i=0;i<n*n;i++){const v=128+(rnd()-.5)*90;d.data.set([v,v,v,255],i*4)}g.putImageData(d,0,0);const t=new T.CanvasTexture(c);t.wrapS=t.wrapT=T.RepeatWrapping;return t}
const bump=korn(512),tx=lack(1024,'60,64,68',.028,300),tx2=lack(512,'38,38,39',.06,200);
// Welt-UV: jede Flaeche bekommt gleich grosses Korn
function wuv(g,q=1.1){g=g.index?g.toNonIndexed():g;g.computeVertexNormals();const p=g.attributes.position,n=g.attributes.normal,u=new Float32Array(p.count*2);for(let i=0;i<p.count;i++){const a=[Math.abs(n.getX(i)),Math.abs(n.getY(i)),Math.abs(n.getZ(i))],m=a.indexOf(Math.max(...a));u[2*i]=q*(m==0?p.getZ(i):p.getX(i));u[2*i+1]=q*(m==1?p.getZ(i):p.getY(i))}g.setAttribute('uv',new T.BufferAttribute(u,2));return g}
const st=new T.MeshStandardMaterial({map:tx,roughness:.58,metalness:.25,bumpMap:bump,bumpScale:.35}),dk=new T.MeshStandardMaterial({map:tx2,roughness:.62,metalness:.55,bumpMap:bump,bumpScale:.5}),gum=new T.MeshStandardMaterial({color:0x17181a,roughness:.9}),holz=new T.MeshStandardMaterial({color:0x5b4632,roughness:.8}),glas=new T.MeshStandardMaterial({color:0x11161b,roughness:.15,metalness:.3}),schw=new T.MeshStandardMaterial({color:0x050607,roughness:.95});
const P=new T.Group();S.add(P);
const add=(g,m,x=0,y=0,z=0,rx=0,ry=0,rz=0,pa=P)=>{const o=new T.Mesh(g,m);o.position.set(x,y,z);o.rotation.set(rx,ry,rz);o.castShadow=o.receiveShadow=true;pa.add(o);return o};
const box=(w,h,d,r=.012)=>wuv(new RoundedBoxGeometry(w,h,d,2,Math.min(r,w/2.1,h/2.1,d/2.1)));
function prof(pts,d,bev=.012){const s=new T.Shape(pts.map(p=>new T.Vector2(...p)));const g=new T.ExtrudeGeometry(s,{depth:d-2*bev,bevelEnabled:true,bevelThickness:bev,bevelSize:bev,bevelSegments:2,curveSegments:8});g.translate(0,0,-(d-2*bev)/2);return wuv(g)}
const zyl=(r,h,n=36,r2=r)=>new T.CylinderGeometry(r,r2,h,n);
// Niete
const bolz=[];const niet=(x,y,z,n=[0,1,0])=>bolz.push([x,y,z,...n]);
const reihe=(a,b,k,n)=>{for(let i=0;i<k;i++){const q=k==1?.5:i/(k-1);niet(a[0]+(b[0]-a[0])*q,a[1]+(b[1]-a[1])*q,a[2]+(b[2]-a[2])*q,n)}};
// ---------- Wanne und Aufbau
add(prof([[-2.12,.62],[-2.02,.40],[1.55,.34],[2.18,.62],[2.12,.86],[1.25,1.02],[-2.12,1.02]],1.30),st);
add(prof([[-2.22,.99],[-2.20,1.30],[-.78,1.42],[1.12,1.42],[1.24,1.02],[1.24,.99]],1.86),st);              // Aufbau
add(box(1.02,.03,1.22),st,1.72,.955,0,0,0,-.165);                                                          // Bugplatte oben
for(const z of[-.36,.36]){add(box(.42,.035,.36),st,1.62,1.0,z,0,0,-.165);reihe([1.46,1.05,z-.14],[1.46,1.05,z+.14],4,[.16,1,0])}
// Fahrersehklappe, Kugelblende
add(box(.05,.17,.40),st,1.21,1.24,-.38,0,0,.29);add(box(.03,.025,.26,.004),schw,1.238,1.255,-.38,0,0,.29);add(box(.05,.13,.28),st,1.21,1.24,.42,0,0,.29);add(box(.03,.02,.18,.004),schw,1.238,1.25,.42,0,0,.29);
for(const s of[-1,1]){add(box(.30,.11,.035),st,.72,1.27,s*.94);add(box(.18,.016,.02,.003),schw,.72,1.285,s*.957);reihe([-2.1,1.06,s*.945],[1.1,1.06,s*.945],19,[0,0,s]);reihe([-.68,1.36,s*.945],[1.05,1.36,s*.945],10,[0,0,s])}
reihe([1.262,1.06,-.86],[1.262,1.06,.86],13,[1,.28,0]);
// Kettenabdeckungen
for(const s of[-1,1]){const z=s*.93;add(box(3.9,.022,.36,.006),st,-.22,.985,z);add(box(.52,.022,.36,.006),st,1.95,.93,z,0,0,-.22);add(box(.35,.022,.36,.006),st,-2.32,.95,z,0,0,.25);for(let i=0;i<7;i++)add(box(.02,.05,.30,.004),st,-2+.62*i,.96,z)}
// Motordeck: Gitter rechts, Klappen links, Auspuff hinten
const deck=new T.Group();deck.position.set(-1.49,1.37,0);deck.rotation.z=.0844;P.add(deck);
add(box(1.12,.03,.70),st,0,.012,-.46,0,0,0,deck);add(box(.02,.012,.70,.003),schw,.0,.03,-.46,0,0,0,deck);
for(const x of[-.42,-.16,.16,.42])for(const z of[-.74,-.18])add(box(.10,.02,.035,.006),dk,x,.034,z,0,0,0,deck);
add(box(1.04,.02,.78),schw,0,.004,.44,0,0,0,deck);for(let i=0;i<22;i++)add(box(.018,.035,.76,.004),st,-.50+i*.0476,.022,.44,.0,0,.5,deck);for(const z of[.05,.44,.83])add(box(1.08,.04,.03,.006),st,0,.026,z,0,0,0,deck);for(const x of[-.53,.53])add(box(.03,.04,.80,.006),st,x,.026,.44,0,0,0,deck);
add(zyl(.105,1.10),dk,-2.33,1.12,.12,Math.PI/2);for(const z of[-.36,.0,.36,.6])add(zyl(.112,.03),dk,-2.33,1.12,z,Math.PI/2);add(zyl(.035,.3),dk,-2.35,1.0,-.52,0,0,.5);
add(box(.03,.30,1.10),st,-2.215,1.15,0);reihe([-2.235,1.26,-.86],[-2.235,1.26,.86],12,[-1,0,0]);
// Werkzeug, Scheinwerfer, Antenne
add(zyl(.016,1.0,12),holz,-.35,1.02,-1.03,0,0,Math.PI/2);add(box(.24,.02,.17),dk,.27,1.02,-1.03);add(zyl(.014,.9,12),holz,-1.35,1.02,1.03,0,0,Math.PI/2);add(box(.09,.05,.16),dk,-.88,1.02,1.03);add(box(.42,.17,.24),st,-1.35,1.09,-1.0);add(box(.30,.13,.22),st,.55,1.07,1.0);
for(const s of[-1,1]){add(zyl(.075,.10),st,1.98,1.07,s*.86,0,0,Math.PI/2);add(zyl(.062,.012),glas,2.037,1.07,s*.86,0,0,Math.PI/2);add(zyl(.012,.12,10),dk,1.96,.99,s*.86)}
add(zyl(.008,1.35,8,.013),dk,-.62,1.5,-.90,0,0,1.32);
{const p=[];for(let i=0;i<=40;i++){const q=i/40;p.push(new T.Vector3(-1.95+2.6*q,1.025+.012*Math.sin(q*22),.80+.03*Math.sin(q*9)))}add(new T.TubeGeometry(new T.CatmullRomCurve3(p),120,.014,8),dk)}
// ---------- Turm
const tu=new T.Group();tu.position.set(.18,1.425,-.06);P.add(tu);
const un=[[.86,-.43],[.86,.43],[.42,.74],[-.48,.74],[-.86,.42],[-.86,-.42],[-.48,-.74],[.42,-.74]],ob=un.map(([x,z],i)=>[x*(x>0?.80:.84),z*.76]),hT=.44;
function frustum(a,b,h){const v=[];const n=a.length,q=(p,y)=>[p[0],y,p[1]];for(let i=0;i<n;i++){const j=(i+1)%n;v.push(...q(a[i],0),...q(b[i],h),...q(a[j],0),...q(a[j],0),...q(b[i],h),...q(b[j],h))}for(let i=1;i<n-1;i++)v.push(...q(b[0],h),...q(b[i+1],h),...q(b[i],h));const g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(new Float32Array(v),3));return wuv(g)}
const tm=st.clone();tm.side=T.DoubleSide;add(frustum(un,ob,hT),tm,0,0,0,0,0,0,tu);add(zyl(.80,.05,60),dk,0,-.015,0,0,0,0,tu);
for(let i=0;i<8;i++){const j=i,a=new T.Vector3(un[j][0],0,un[j][1]),b=new T.Vector3(ob[j][0],hT,ob[j][1]),m=a.clone().add(b).multiplyScalar(.5),l=a.distanceTo(b);const o=add(zyl(.010,l,10),st,m.x,m.y,m.z,0,0,0,tu);o.quaternion.setFromUnitVectors(new T.Vector3(0,1,0),b.clone().sub(a).normalize())}
add(zyl(.30,.05,48),st,-.18,hT+.02,.0,0,0,0,tu);add(zyl(.27,.03,48),st,-.18,hT+.055,.0,0,0,0,tu);add(box(.02,.02,.54,.004),schw,-.18,hT+.072,0,0,0,0,tu);for(let i=0;i<8;i++){const a=i*Math.PI/4;add(box(.09,.05,.12),st,-.18+.33*Math.cos(a),hT+.03,.33*Math.sin(a),0,-a,0,tu)}
add(box(.22,.02,.16),st,.42,hT+.008,-.24,0,0,0,tu);reihe2([.62,hT+.004,-.28],[.62,hT+.004,.28],7,[0,1,0]);
function reihe2(a,b,k,n){for(let i=0;i<k;i++){const q=i/(k-1);niet(a[0]+(b[0]-a[0])*q+.18,a[1]+(b[1]-a[1])*q+1.425,a[2]+(b[2]-a[2])*q-.06,n)}}
// Blende, 2-cm-Kanone, MG
{const g=zyl(.19,.70,40);const o=add(wuv(g),st,.80,.215,0,Math.PI/2,0,0,tu);o.scale.set(1.0,1,.95);for(const z of[-.36,.36])add(zyl(.205,.03,40),st,.80,.215,z,Math.PI/2,0,0,tu);
 add(zyl(.050,.20,24),dk,1.04,.225,.10,0,0,-Math.PI/2,tu);add(zyl(.026,.62,24),dk,1.36,.225,.10,0,0,-Math.PI/2,tu);add(zyl(.034,.10,24),dk,1.69,.225,.10,0,0,-Math.PI/2,tu);add(zyl(.018,.004,20),schw,1.742,.225,.10,0,0,-Math.PI/2,tu);
 add(zyl(.020,.34,20),dk,1.12,.225,-.17,0,0,-Math.PI/2,tu);add(box(.02,.05,.10,.004),schw,.985,.27,.23,0,0,0,tu)}
// ---------- Laufwerk
function rad(r,b,sp){const g=new T.Group();const q=(ge,m,z=0)=>{const o=new T.Mesh(ge,m);o.rotation.x=Math.PI/2;o.position.z=z;o.castShadow=o.receiveShadow=true;g.add(o);return o};
 const s=[[.0,b*.30],[r*.30,b*.30],[r*.36,b*.16],[r*.70,b*.12],[r*.80,b*.42],[r*.86,b*.42]].map(p=>new T.Vector2(...p));for(const d of[1,-1]){const o=q(new T.LatheGeometry(s,44),st);o.scale.y=d;o.material=tm}
 const t=new T.Mesh(new T.TorusGeometry(r*.93,r*.07,14,52),gum);t.scale.z=b/(r*.14);t.castShadow=t.receiveShadow=true;g.add(t);
 for(let i=0;i<sp;i++){const a=i/sp*Math.PI*2;for(const d of[1,-1]){const o=q(zyl(r*.055,.02,10),dk,d*b*.32);o.position.x=r*.21*Math.cos(a);o.position.y=r*.21*Math.sin(a);const l=q(zyl(r*.10,.012,18),schw,d*(b*.145));l.position.x=r*.54*Math.cos(a);l.position.y=r*.54*Math.sin(a)}}q(zyl(r*.12,b*.86,20),st);return g}
const RAD=[];
for(const s of[-1,1]){const z=s*.90;for(let i=0;i<5;i++){const w=rad(.275,.13,8);w.position.set(-1.28+i*.60,.325,z);P.add(w);RAD.push(w);const f=add(box(.40,.05,.05),dk,-1.16+i*.60,.43,s*.74,0,0,.5)}
 for(let i=0;i<4;i++){const w=rad(.105,.12,5);w.position.set(-1.35+i*.72,.835,z);P.add(w)}
 for(const[x,y,r,k]of[[1.80,.62,.29,1],[-1.88,.56,.27,0]]){const w=rad(r,.14,9);w.position.set(x,y,z);P.add(w);if(k)for(let i=0;i<22;i++){const a=i/22*Math.PI*2;for(const d of[-.055,.055]){const o=new T.Mesh(box(.05,.035,.022,.004),dk);o.position.set((r+.012)*Math.cos(a),(r+.012)*Math.sin(a),d);o.rotation.z=a;w.add(o)}}}}
// Kette: Weg um die Raeder
{const p=[];const bo=(cx,cy,r,a,b,n=14)=>{for(let i=0;i<=n;i++){const q=a+(b-a)*i/n;p.push([cx+r*Math.cos(q),cy+r*Math.sin(q)])}};
 for(let i=0;i<=20;i++)p.push([-1.36+2.56*i/20,.032]);bo(1.80,.62,.325,-1.02,1.62);for(let i=1;i<40;i++){const q=i/40,x=1.78-3.66*q;p.push([x,.955-.014*Math.sin(q*Math.PI*5)**2-(q<.06?0:q>.94?.03:0)-.0])}bo(-1.88,.56,.30,1.62,4.05);
 const c=new T.CatmullRomCurve3(p.map(q=>new T.Vector3(q[0],q[1],0)),true,'catmullrom',.2),n=106,g1=box(.082,.030,.30,.006),g2=box(.022,.062,.27,.006),g3=box(.03,.07,.03,.006);
 for(const s of[-1,1])for(const[g,dy]of[[g1,0],[g2,-.018],[g3,.045]]){const im=new T.InstancedMesh(g,dk,n),o=new T.Object3D();for(let i=0;i<n;i++){const u=i/n,q=c.getPointAt(u),d=c.getTangentAt(u),a=Math.atan2(d.y,d.x);o.position.set(q.x-Math.sin(a)*dy,q.y+Math.cos(a)*dy,s*.90);o.rotation.set(0,0,a);o.updateMatrix();im.setMatrixAt(i,o.matrix)}im.castShadow=im.receiveShadow=true;P.add(im)}}
{const im=new T.InstancedMesh(new T.SphereGeometry(.015,10,6,0,6.3,0,1.6),st,bolz.length),o=new T.Object3D(),u=new T.Vector3(0,1,0);bolz.forEach((b,i)=>{o.position.set(b[0],b[1],b[2]);o.quaternion.setFromUnitVectors(u,new T.Vector3(b[3],b[4],b[5]).normalize());o.updateMatrix();im.setMatrixAt(i,o.matrix)});im.castShadow=true;P.add(im)}
// ---------- Zeichen: Farbe liegt als duenne Schicht auf dem Stahl
function zeichen(w,h){const c=document.createElement('canvas');c.width=1024;c.height=Math.round(1024*h/w);const t=new T.CanvasTexture(c);t.colorSpace=T.SRGBColorSpace;t.anisotropy=16;const m=new T.MeshStandardMaterial({map:t,transparent:true,roughness:.66,metalness:.02,bumpMap:bump,bumpScale:.3,polygonOffset:true,polygonOffsetFactor:-2,polygonOffsetUnits:-2,emissive:0xffffff,emissiveMap:t,emissiveIntensity:0});const o=new T.Mesh(new T.PlaneGeometry(w,h),m);o.receiveShadow=true;o.userData={c,t,m,k:''};return o}
function mal(o,art,k){const key=art+k.toFixed(3);if(o.userData.k==key)return;o.userData.k=key;const{c,t}=o.userData,g=c.getContext('2d'),w=c.width,h=c.height;g.clearRect(0,0,w,h);if(k<=0){t.needsUpdate=true;return}
 g.save();const st_=26,z=h/st_;g.beginPath();for(let i=0;i<st_;i++){const q=Math.min(1,Math.max(0,k*st_*1.0-i*.0)),e=Math.min(1,Math.max(0,(k*(st_+5)-i)/5));if(e>0){if(i%2)g.rect(w*(1-e),i*z-1,w*e,z+2);else g.rect(0,i*z-1,w*e,z+2)}}g.clip();
 const kr=(l,b)=>{g.fillRect(w/2-l,h/2-b,2*l,2*b);g.fillRect(w/2-b,h/2-l,2*b,2*l)};
 if(art=='weiss'){g.fillStyle='#e6e6e2';kr(w*.47,w*.125)}
 if(art=='balken'){g.fillStyle='#e6e6e2';for(const[a,b]of[[1,1],[1,-1],[-1,1],[-1,-1]]){const L=w*.47,B=w*.15,d=w*.05;g.fillRect(a>0?w/2+B:w/2-L,b>0?h/2+B:h/2-B-d,L-B,d);g.fillRect(a>0?w/2+B:w/2-B-d,b>0?h/2+B:h/2-L,d,L-B)}g.fillStyle='#0c0d0e';kr(w*.47,w*.148)}
 if(art=='feld'){g.fillStyle='#e6e6e2';g.fillRect(w*.02,h*.04,w*.96,h*.92)}
 g.globalCompositeOperation='destination-out';let q=11;const r=()=>{q=(q*16807)%2147483647;return q/2147483647};for(let i=0;i<150;i++){g.fillStyle=`rgba(0,0,0,${.25+r()*.6})`;const x=r()*w,y=r()*h;g.fillRect(x,y,1+r()*7,1+r()*3)}g.restore();t.needsUpdate=true}
function schlamm(o,k){const key='s'+k.toFixed(3);if(o.userData.k==key)return;mal(o,'weiss',1);o.userData.k=key;const g=o.userData.c.getContext('2d'),w=o.userData.c.width;let q=5;const r=()=>{q=(q*16807)%2147483647;return q/2147483647};
 for(let i=0;i<150;i++){const a=r()*6.283,d=Math.sqrt(r())*w*.40,x=w/2+d*Math.cos(a),y=w/2+d*Math.sin(a),e=Math.min(1,Math.max(0,(k*165-i)/15)),R_=w*(.03+.075*r())*(.6+.4*e),h=30+r()*16;if(e<=0)continue;g.fillStyle=`rgba(${h+22|0},${h+13|0},${h|0},${.93*e})`;g.beginPath();for(let j=0;j<=18;j++){const b=j/18*6.283,s=R_*(.82+.3*Math.sin(b*3+i)*.5+.22*Math.sin(b*7+i*2.1)*.5);j?g.lineTo(x+s*Math.cos(b),y+s*Math.sin(b)):g.moveTo(x+s*Math.cos(b),y+s*Math.sin(b))}g.fill()}o.userData.t.needsUpdate=true}
function auf(o,a,b,c,u=.5,v=.5){// Mitte und Lage aus drei Eckpunkten der Flaeche: a unten links, b unten rechts, c oben links (von aussen gesehen)
 const A=new T.Vector3(...a),ex=new T.Vector3(...b).sub(A),ey=new T.Vector3(...c).sub(A),X=ex.clone().normalize(),N=X.clone().cross(ey).normalize(),Y=N.clone().cross(X);o.position.copy(A).add(ex.multiplyScalar(u)).add(ey.multiplyScalar(v)).add(N.clone().multiplyScalar(.005));o.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(X,Y,N));return o}
const f3=(p,y)=>[p[0],y,p[1]];
const kL=zeichen(.40,.40),kR=zeichen(.40,.40),kH=zeichen(.36,.36),kV=zeichen(.34,.34),feld=zeichen(.36,1.30);
tu.add(auf(kR,f3(un[3],0),f3(un[2],0),f3(ob[3],hT),.5,.5));
tu.add(auf(kL,f3(un[7],0),f3(un[6],0),f3(ob[7],hT),.5,.5));tu.add(auf(kH,f3(un[5],0),f3(un[4],0),f3(ob[5],hT),.5,.5));
P.add(auf(kV,[1.262,1.0,.22],[1.262,1.0,-.22],[1.135,1.43,.22],.55,.52));kV.position.x+=.008;
kR.rotation.z+=0;
feld.rotation.set(-Math.PI/2,0,0);feld.position.set(-.30,.052,-.06);deck.add(feld);
// ---------- Studio
const bo=new T.Mesh(new T.PlaneGeometry(60,60),new T.MeshStandardMaterial({color:0x1a222b,roughness:.82,metalness:.1,bumpMap:(()=>{const b=bump.clone();b.repeat.set(26,26);b.needsUpdate=true;return b})(),bumpScale:.5}));bo.rotation.x=-Math.PI/2;bo.receiveShadow=true;S.add(bo);
const key=new T.SpotLight(0xfff1df,190,30,.52,.75,2);key.position.set(4.5,6.5,5);key.castShadow=true;key.shadow.mapSize.set(2048,2048);key.shadow.bias=-.0004;key.shadow.normalBias=.012;key.shadow.radius=5;key.shadow.camera.near=2;key.shadow.camera.far=18;S.add(key,key.target);
const rim=new T.SpotLight(0x9fc4ff,170,30,.7,.8,2);rim.position.set(-6,4.2,-5.5);S.add(rim,rim.target);const fil=new T.DirectionalLight(0xbfd2ea,.38);fil.position.set(2,3,8);S.add(fil);key.target.position.set(0,.8,0);rim.target.position.set(0,.9,0);
// ---------- Fahrten
const kl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),s5=(t,a,b)=>{const x=kl((t-a)/(b-a));return x*x*x*(x*(6*x-15)+10)},mix=(a,b,k)=>a+(b-a)*k;
function weg(t,K){const n=K[0].length-1,o=[];for(let c=1;c<=n;c++){const x=K.map(k=>k[0]),y=K.map(k=>k[c]),m=x.length,h=[],d=[],g=[];for(let i=0;i<m-1;i++){h[i]=x[i+1]-x[i];d[i]=(y[i+1]-y[i])/h[i]}g[0]=d[0];g[m-1]=d[m-2];for(let i=1;i<m-1;i++)g[i]=d[i-1]*d[i]<=0?0:2/(1/d[i-1]+1/d[i]);const T_=kl(t,x[0],x[m-1]);let i=0;while(i<m-2&&T_>x[i+1])i++;const q=(T_-x[i])/h[i],q2=q*q,q3=q2*q;o.push(y[i]*(2*q3-3*q2+1)+h[i]*g[i]*(q3-2*q2+q)+y[i+1]*(3*q2-2*q3)+h[i]*g[i+1]*(q3-q2))}return o}
// Kamera: Winkel (Grad, 0 = von vorn, 90 = rechte Seite), Hoehe (Grad), Abstand, Ziel x,y,z, Brennweite (Grad)
function kam(a,h,d,x,y,z,f){a*=Math.PI/180;h*=Math.PI/180;cam.fov=f;cam.updateProjectionMatrix();cam.position.set(x+d*Math.cos(h)*Math.cos(a),y+d*Math.sin(h),z+d*Math.cos(h)*Math.sin(a));cam.up.set(0,1,0);if(h>1.35){}cam.lookAt(x,y,z)}
const alle=(art,k)=>{for(const o of[kL,kR,kH,kV])mal(o,art,typeof k=='number'?k:k[[kL,kR,kH,kV].indexOf(o)])};
const licht=(a,b,c,d=1)=>{key.position.set(a,b,c);key.intensity=190*d};
const nebel=(c,n,w,h=c)=>{S.fog.color.set(c);S.fog.near=n;S.fog.far=w;S.background.set(h);bo.material.color.set(c==0x0b1016?0x1a222b:c)};
export function frame(t){alle('weiss',0);mal(feld,'feld',0);for(const o of[kL,kR,kH,kV,feld]){o.userData.m.emissiveIntensity=0;o.userData.m.color.set(0xffffff)}R.toneMappingExposure=1.18;nebel(0x0b1016,9,24);S.environmentIntensity=.22;fil.intensity=.38;rim.position.set(-6,4.2,-5.5);rim.intensity=170;
 if(t<40){// wo der Gegner hinsah; danach wird das Kreuz stumpf vor Schlamm
  kam(...weg(t,[[30.8,-20,4,5.6,.7,1.15,0,28],[33.2,-5,5,4.0,.9,1.24,0,28],[36.6,9,6,3.1,1.0,1.26,.02,28]]));const q=s5(t,34.5,36.2);alle('weiss',[1,1,1,0]);schlamm(kV,q);kV.userData.m.emissiveIntensity=.35*s5(t,31.9,33.0)*(1-q);licht(5.2,4.8,-3.4)}
 else if(t<59.55){// Befehl Juli 1939: das Kreuz kommt auf alle Panzer
  kam(...weg(t,[[51.8,16,13,6.5,.25,.95,.1,30],[55.4,34,12,4.9,.35,1.1,.1,30],[57.6,72,11,3.6,.25,1.4,.3,30],[60.2,92,8,2.7,.18,1.6,.45,30]]));licht(4.5-1.2*(t-52)*.2,6.2,5.4);const k=q=>s5(t,q,q+.9);alle('weiss',[0,k(56.9),k(56.9),k(55.2)]);for(const o of[kR,kV])o.userData.m.emissiveIntensity=.22*s5(t,57.6,58.4)}
 else if(t<64.55){// Staub und Rauch: erst der Umriss, dann das Kreuz
  const q=s5(t,60.4,63.6);nebel(0x5b5a57,mix(-3.2,1.2,q),mix(8.9,13,q));S.environmentIntensity=.12;kam(...weg(t,[[59.3,58,5,8.0,0,1.05,0,30],[64.8,70,6,5.2,.12,1.3,.1,30]]));alle('weiss',1);licht(-3.5,6.0,-4.5,1.1);fil.intensity=.55+.4*q;kR.userData.m.emissiveIntensity=.55*s5(t,62.1,63.2)}
 else if(t<71){// Fahrzeug ohne Kreuz
  kam(...weg(t,[[64.3,112,12,4.0,.15,1.45,.2,30],[67,82,11,4.8,.1,1.2,.1,30],[70.4,48,9,6.1,.1,1.0,0,30]]));const q=1-s5(t,65.5,66.4);alle('weiss',q);licht(4.6,5.6,4.6,mix(1,.45,s5(t,67.4,69)));rim.intensity=170*mix(1,1.7,s5(t,67.4,69))}
 else if(t<84){// Zeichen fuer die Flieger
  kam(...weg(t,[[77.0,62,42,8.8,-.1,1.0,0,30],[80.4,100,62,6.4,-.95,1.2,-.05,30],[83.6,112,60,5.0,-1.25,1.3,-.05,30]]));alle('weiss',1);licht(4,8,3.5,1.15);mal(feld,'feld',s5(t,80.7,81.7));feld.userData.m.emissiveIntensity=.22*s5(t,81.4,82)}
 else if(t<152){// vorn verboten
  kam(...weg(t,[[143.4,24,13,5.4,.7,1.05,0,28],[146.2,9,11,3.7,.95,1.22,0,28],[150,-8,9,4.2,.8,1.15,0,28]]));alle('weiss',[1,1,1,1-s5(t,146.1,147.1)]);kV.userData.m.emissiveIntensity=.3*s5(t,144.6,145.3)*(1-s5(t,146.1,146.8));licht(5.6,4.6,3.6,mix(1,.8,s5(t,147,148.6)))}
 else if(t<178){// von der Seite nach oben: das Kreuz verschwindet aus dem Blick
  kam(...weg(t,[[160.5,90,6,3.9,.18,1.55,.2,30],[162.2,91,12,4.9,.1,1.4,.1,30],[165.2,96,66,7.0,-.05,1.2,0,30],[166.8,100,80,7.0,-.3,1.2,0,30],[169.6,108,66,5.0,-1.1,1.3,-.05,30],[175.4,122,54,3.9,-1.35,1.32,-.05,30]]));alle('balken',[1,1,1,0]);licht(3.5,8,4.2,1.1);kR.userData.m.emissiveIntensity=.12*(1-s5(t,162,163));mal(feld,'feld',s5(t,168.9,170.0));feld.userData.m.emissiveIntensity=.22*s5(t,169.9,170.5)}
 else if(t<200){// Blick des Fliegers: Rauch, von oben ist das Kreuz kaum zu sehen
  nebel(0x3f4246,5,17);kam(...weg(t,[[185.6,58,72,10.5,.2,.9,0,30],[190.9,84,80,7.4,-.1,1.0,0,30]]));alle('balken',[1,1,1,0]);licht(-4.5,7.5,3.0,.9);fil.intensity=.6}
 else{// Schluss: ruhig um den Panzer, Abendlicht
  kam(...weg(t,[[292.8,76,7,3.6,.15,1.5,.2,30],[300.4,38,9,6.6,.1,1.02,0,30]]));alle('balken',[1,1,1,0]);licht(5.2,3.4,4.2,1.0);key.color.set(0xffe2bd);rim.intensity=230}
 if(t<290)key.color.set(0xfff1df);
 R.render(S,cam)}
