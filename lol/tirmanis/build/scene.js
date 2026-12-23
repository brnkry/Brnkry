import * as THREE from 'three';
const W=1920,H=804,V3=THREE.Vector3,V2=THREE.Vector2;
const cl=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)), ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)}, sm=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*x*(x*(6*x-15)+10)}, mix=(a,b,t)=>a+(b-a)*t;
const rnd=(s=>()=>(s=(s*16807)%2147483647)/2147483647)(77);
const R=new THREE.WebGLRenderer({canvas:document.getElementById('c'),antialias:false,preserveDrawingBuffer:true});
R.setSize(W,H,false);R.autoClear=true;R.outputColorSpace=THREE.LinearSRGBColorSpace;R.toneMapping=THREE.NoToneMapping;
const cam=new THREE.PerspectiveCamera(35,W/H,.05,140), scene=new THREE.Scene();
const bin=async(u,T)=>new T(await (await fetch(u)).arrayBuffer());
const N=1024,SZ=40, hb=await bin('h.bin',Float32Array), route=await (await fetch('route.json')).json();
const dt=(d,f,t,flt=THREE.LinearFilter)=>{const x=new THREE.DataTexture(d,N,N,f,t);x.minFilter=x.magFilter=flt;x.needsUpdate=true;return x};
const sTex=dt(await bin('s.bin',Uint8Array),THREE.RGBAFormat,THREE.UnsignedByteType), pTex=dt(await bin('p.bin',Uint8Array),THREE.RGBAFormat,THREE.UnsignedByteType);
const n3=new THREE.Data3DTexture(await bin('n3.bin',Uint8Array),64,64,64);n3.format=THREE.RGFormat;n3.minFilter=n3.magFilter=THREE.LinearFilter;n3.wrapS=n3.wrapT=n3.wrapR=THREE.RepeatWrapping;n3.unpackAlignment=1;n3.needsUpdate=true;
const hAt=(x,z)=>{const u=cl((x/SZ+.5)*N,0,N-2),v=cl((z/SZ+.5)*N,0,N-2),i=u|0,j=v|0,a=u-i,b=v-j;return (hb[j*N+i]*(1-a)+hb[j*N+i+1]*a)*(1-b)+(hb[(j+1)*N+i]*(1-a)+hb[(j+1)*N+i+1]*a)*b};
// normals from the full height field
const nd=new Uint8Array(N*N*4);for(let j=0;j<N;j++)for(let i=0;i<N;i++){const a=hb[j*N+Math.max(i-1,0)],b=hb[j*N+Math.min(i+1,N-1)],c=hb[Math.max(j-1,0)*N+i],d=hb[Math.min(j+1,N-1)*N+i],k=N/SZ/2;let x=(a-b)*k,z=(c-d)*k,l=1/Math.hypot(x,1,z),o=(j*N+i)*4;nd[o]=(x*l*.5+.5)*255;nd[o+1]=l*255;nd[o+2]=(z*l*.5+.5)*255;nd[o+3]=255}
const nTex=dt(nd,THREE.RGBAFormat,THREE.UnsignedByteType);
// ---- rank stations
const COL=[[.55,.30,.20],[1.0,.45,.20],[.60,.72,1.0],[1.0,.66,.18],[.12,.85,1.0],[.10,1.0,.42],[.28,.42,1.0],[.80,.25,1.0],[1.0,.16,.07],[.45,.80,1.0]].map(c=>new V3(...c));
const PATH=route.path.map(p=>new V3(...p)), M=PATH.length;
const pathAt=u=>{const x=cl(u)*(M-1),i=Math.min(x|0,M-2);return PATH[i].clone().lerp(PATH[i+1],x-i)};
const ST=route.st.map((i,k)=>{const p=PATH[i].clone();const s=[1.25,.95,1.0,1.05,1.12,1.2,1.3,1.45,1.6,2.3][k];return {u:i/(M-1),g:p,s,p:p.clone().add(new V3(0,s*.52+.12,k==9?0:.1))}});
const U={t:{value:0},lit:{value:new Float32Array(10)},sp:{value:ST.map(s=>s.p)},sc:{value:COL},prog:{value:0},sun:{value:new V3(-.80,.53,.28).normalize()},cloudH:{value:8},cloudA:{value:1},mist:{value:0},shock:{value:0},flash:{value:0},amb:{value:1},key:{value:1},beam:{value:0}};
const GL=`uniform float t,prog,cloudH,cloudA,mist,shock,amb,key,beam;uniform float lit[10];uniform vec3 sp[10];uniform vec3 sc[10];uniform vec3 sun;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=p*2.03+17.;a*=.5;}return s;}
vec3 ramp(float u){float x=clamp(u,0.,1.)*9.;int i=int(min(x,8.));return mix(sc[i],sc[i+1],smoothstep(0.,1.,x-float(i)));}`;
const uni=o=>Object.assign({},U,o||{});
// ---- terrain
{const g=new THREE.BufferGeometry(),K=N,pos=new Float32Array(K*K*3),ix=new Uint32Array((K-1)*(K-1)*6);let o=0;
 for(let j=0;j<K;j++)for(let i=0;i<K;i++){pos[o++]=(i/N-.5)*SZ;pos[o++]=hb[j*N+i];pos[o++]=(j/N-.5)*SZ}o=0;
 for(let j=0;j<K-1;j++)for(let i=0;i<K-1;i++){const a=j*K+i;ix[o++]=a;ix[o++]=a+K;ix[o++]=a+1;ix[o++]=a+1;ix[o++]=a+K;ix[o++]=a+K+1}
 g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setIndex(new THREE.BufferAttribute(ix,1));
 const m=new THREE.ShaderMaterial({uniforms:uni({nT:{value:nTex},sT:{value:sTex},pT:{value:pTex}}),vertexShader:`varying vec3 w;void main(){w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
 fragmentShader:GL+`uniform sampler2D nT,sT,pT;varying vec3 w;
 void main(){vec2 uv=w.xz/40.+.5;vec4 s=texture2D(sT,uv);vec3 n0=texture2D(nT,uv).xyz;vec3 n=normalize(vec3(n0.x*2.-1.,n0.y,n0.z*2.-1.));
  float dc=distance(w,cameraPosition),det=smoothstep(16.,2.,dc);
  vec2 q=abs(n.x)>abs(n.z)?w.zy:w.xy;q=mix(q,w.xz,smoothstep(.6,.85,n.y));
  float a=fb(q*5.),b=fb(q*vec2(9.,21.)+a*2.),e=.03;
  vec3 bump=vec3(fb((q+vec2(e,0))*13.)-fb((q-vec2(e,0))*13.),0.,fb((q+vec2(0,e))*13.)-fb((q-vec2(0,e))*13.));
  n=normalize(n+bump*(1.1*det+.25)*vec3(1.,0.,1.));
  vec3 rock=mix(vec3(.040,.044,.055),vec3(.125,.120,.122),b*.85+a*.35);rock*=.75+.5*vn(vec2(w.y*7.+a*3.,1.));
  float sn=smoothstep(.50,.72,n0.y+.22*(a-.5)+.02*(w.y-6.)-.10*s.b)*smoothstep(1.2,4.5,w.y+a*2.);
  vec3 al=mix(rock,vec3(.62,.68,.78),sn);
  float valley=smoothstep(1.4,.2,w.y);al=mix(al,vec3(.050,.046,.045)*(.6+.9*a),valley*.85);
  float nl=max(dot(n,sun),0.),sh=smoothstep(.15,.95,s.r);
  vec3 V=normalize(cameraPosition-w);
  vec3 c=al*nl*sh*vec3(.46,.58,.86)*key;
  c+=al*(.10+.20*n.y)*s.g*s.g*vec3(.050,.080,.150)*amb;
  c+=al*pow(1.-max(dot(n,V),0.),3.)*vec3(.055,.095,.18)*s.g*amb;
  c+=sn*pow(max(dot(reflect(-sun,n),V),0.),24.)*sh*vec3(.8,.95,1.2)*key*.14;
  for(int i=0;i<10;i++){vec3 d=sp[i]-w;float r2=dot(d,d);c+=al*sc[i]*lit[i]*(.35+.65*max(dot(n,normalize(d)),0.))*2.6/(.25+r2*(i==9?.35:1.1));}
  vec4 p=texture2D(pT,uv);float on=smoothstep(prog,prog-.035,p.g)*step(.001,prog);float head=exp(-abs(p.g-prog)*70.)*step(.001,prog)*step(prog,.999);
  vec3 pc=ramp(p.g);c+=(al*2.4+.012)*pc*p.r*p.r*(on*1.5+head*5.);c+=mix(pc,vec3(1.),.35)*pow(p.r,9.)*(on*2.6+head*12.);
  gl_FragColor=vec4(c,1.);}`});
 const me=new THREE.Mesh(g,m);me.frustumCulled=false;scene.add(me)}
// ---- sky
{const m=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:uni(),vertexShader:`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}`,
 fragmentShader:GL+`varying vec3 d;void main(){vec3 v=normalize(d);float y=v.y;
  vec3 c=mix(vec3(.0085,.0165,.036),vec3(.0010,.0018,.0055),smoothstep(-.05,.55,y));
  vec3 md=normalize(vec3(.34,.30,-1.));float m=max(dot(v,md),0.);
  c+=vec3(.16,.26,.46)*pow(m,14.)*.085+vec3(.5,.7,1.)*pow(m,120.)*.16;
  vec2 q=v.xz/(abs(y)+.16);float f=fb(q*1.3+t*.012),g=fb(q*3.1-t*.02+f*2.);
  float cd=smoothstep(.42,.80,f*.65+g*.45)*smoothstep(-.02,.22,y);
  vec2 sq=v.xy/abs(v.z)*170.;vec2 id=floor(sq);float r=h1(id);vec2 o=fract(sq)-.5-(vec2(h1(id+7.),h1(id+3.))-.5)*.6;
  c+=step(.972,r)*exp(-dot(o,o)*70.)*(r-.97)*20.*(.6+.4*sin(t*3.+r*900.))*smoothstep(.02,.35,y)*(1.-cd)*vec3(.8,.9,1.2);
  float disc=smoothstep(.99895,.99925,m);c+=disc*vec3(1.5,1.65,1.9)*(.65+.5*fb(v.xy*70.));
  c=mix(c,vec3(.0050,.0085,.0170)+vec3(.30,.42,.62)*pow(m,18.)*.30+sc[9]*lit[9]*.010,cd*.8);
  gl_FragColor=vec4(c,1.);}`});
 const me=new THREE.Mesh(new THREE.SphereGeometry(1,48,24),m);me.frustumCulled=false;me.renderOrder=-5;scene.add(me)}
// ---- emblems: every one is a set of extruded shards, whole until it breaks
function clip(poly,a,b,c){const o=[];for(let i=0;i<poly.length;i++){const p=poly[i],q=poly[(i+1)%poly.length],dp=a*p[0]+b*p[1]-c,dq=a*q[0]+b*q[1]-c;if(dp<=0)o.push(p);if(dp*dq<0){const s=dp/(dp-dq);o.push([p[0]+(q[0]-p[0])*s,p[1]+(q[1]-p[1])*s])}}return o}
function shards(n){const S=[];for(let i=0;i<n;i++){const r=Math.pow(rnd(),.8)*.62,a=rnd()*6.283;S.push([cl(.5+r*Math.cos(a),.02,.98),cl(.5+r*Math.sin(a),.02,.98)])}
 const P=[],UV=[],C=[],D=[],E=[],SD=[],T=.017;
 S.forEach((s,k)=>{let poly=[[0,0],[1,0],[1,1],[0,1]];S.forEach((q,j)=>{if(j==k)return;const a=q[0]-s[0],b=q[1]-s[1];poly=clip(poly,a,b,(q[0]**2+q[1]**2-s[0]**2-s[1]**2)/2)});if(poly.length<3)return;
  const cx=poly.reduce((a,p)=>a+p[0],0)/poly.length,cy=poly.reduce((a,p)=>a+p[1],0)/poly.length,rr=[rnd(),rnd(),rnd()];
  const v=(x,y,z,e,sd)=>{P.push(x-.5,y-.5,z);UV.push(x,y);C.push(cx-.5,cy-.5,0);D.push(...rr);E.push(e);SD.push(sd)};
  for(let i=0;i<poly.length;i++){const a=poly[i],b=poly[(i+1)%poly.length];
   v(cx,cy,T,0,0);v(a[0],a[1],T,1,0);v(b[0],b[1],T,1,0); v(cx,cy,-T,0,1);v(b[0],b[1],-T,1,1);v(a[0],a[1],-T,1,1);
   v(a[0],a[1],T,1,2);v(a[0],a[1],-T,1,2);v(b[0],b[1],-T,1,2);v(a[0],a[1],T,1,2);v(b[0],b[1],-T,1,2);v(b[0],b[1],T,1,2)}});
 const g=new THREE.BufferGeometry(),A=(n,a,k)=>g.setAttribute(n,new THREE.BufferAttribute(new Float32Array(a),k));A('position',P,3);A('uv',UV,2);A('ctr',C,3);A('rr',D,3);A('ed',E,1);A('sd',SD,1);return g}
const tl=new THREE.TextureLoader(),EM=[];
for(let k=0;k<10;k++){const tx=await tl.loadAsync(`emb/${k}.png`);tx.anisotropy=8;tx.premultiplyAlpha=false;
 const o={tx:{value:tx},brk:{value:-1},crack:{value:0},glow:{value:1},col:{value:COL[k]},rust:{value:0},vel:{value:new V3(0,0,1)},sheen:{value:0},ly:{value:0}};
 const grp=new THREE.Group();grp.position.copy(ST[k].p);grp.scale.setScalar(ST[k].s);
 const fs=GL+`uniform sampler2D tx;uniform float brk,crack,glow,rust,sheen;uniform vec3 col;varying vec2 u;varying vec3 wp,wn,wx,wy;varying float e,sdv,ly;varying vec3 r;
  float lum(vec2 p){vec4 c=texture2D(tx,p);return dot(c.rgb,vec3(.3,.6,.1))*c.a;}
  vec3 env(vec3 d){float b=smoothstep(.0,.9,d.y);vec3 c=mix(vec3(.010,.015,.030),vec3(.20,.28,.46),b*b);c+=vec3(2.4,2.7,3.2)*pow(max(dot(d,sun),0.),26.);c+=vec3(.62,.78,1.1)*smoothstep(.06,.0,abs(d.y-.18-.25*d.x));return c;}
  void main(){vec4 c=texture2D(tx,u);float al=c.a;if(al<.62||(brk>0.&&distance(wp,cameraPosition)<.75))discard;vec3 V=normalize(cameraPosition-wp);vec3 b=pow(c.rgb,vec3(2.2));
   float s=1.3/768.;vec2 g=vec2(lum(u-vec2(s,0))-lum(u+vec2(s,0)),lum(u-vec2(0,s))-lum(u+vec2(0,s)));
   float s2=5./768.;g+=.6*vec2(lum(u-vec2(s2,0))-lum(u+vec2(s2,0)),lum(u-vec2(0,s2))-lum(u+vec2(0,s2)));
   float bev=0.;vec2 ga=vec2(texture2D(tx,u-vec2(s2*1.4,0)).a-texture2D(tx,u+vec2(s2*1.4,0)).a,texture2D(tx,u-vec2(0,s2*1.4)).a-texture2D(tx,u+vec2(0,s2*1.4)).a);
   vec3 n=normalize(wn+(wx*(g.x*3.2-ga.x*1.1)+wy*(g.y*3.2-ga.y*1.1)));if(!gl_FrontFacing&&sdv>1.5)n=-n;
   float mx=max(b.r,max(b.g,b.b)),mn=min(b.r,min(b.g,b.b)),sat=(mx-mn)/(mx+.02);
   float ru=fb(u*14.)*.6+fb(u*47.)*.4;vec3 base=mix(b,mix(b*.7,vec3(.105,.046,.024)*(.45+ru*1.1),smoothstep(.30,.80,ru)*.85),rust);
   float gls=mix(1.,1.-smoothstep(.28,.74,ru)*.85,rust);
   vec3 R=reflect(-V,n);float fr=.22+.78*pow(1.-max(dot(n,V),0.),4.);
   vec3 o=base*(.09+.95*max(dot(n,sun),0.)*vec3(.95,1.05,1.25)*key)+env(R)*mix(vec3(mx),b,.6)*(.55*gls+fr*.35)*1.1;
   for(int i=0;i<10;i++){vec3 d=sp[i]-wp;o+=base*sc[i]*lit[i]*.5/(.6+dot(d,d));}
   float em=smoothstep(.30,.95,mx)*(.35+sat);o+=b*em*glow*3.4*(1.-rust*.8);
   float sw=exp(-pow((u.x*.8+u.y*.6-sheen)*9.,2.));o+=(b*3.+.12)*sw*1.6;
   if(sdv>.5){o=mix(b*.20,col*.05,.5)*(.25+1.2*max(dot(wn,sun),0.));o+=env(reflect(-V,wn))*.16;{float core=exp(-pow(ly/.0055,2.));o+=col*(crack*.25+(brk>=0.?1.5*exp(-brk*1.1):0.))*(step(1.5,sdv)*(core*1.6+.05)+.03);}}
   float l=smoothstep(.93-.03*r.x,1.,e)*(1.-step(.5,sdv));float w=smoothstep(r.y*.75,r.y*.75+.18,crack);
   o+=mix(col,vec3(1.),.35)*l*w*5.*(brk<0.?1.:exp(-brk*1.2));
   gl_FragColor=vec4(o,1.);}`;
 const vs=`attribute vec3 ctr,rr;attribute float ed,sd;uniform float brk,crack;uniform vec3 vel;varying vec2 u;varying vec3 wp,wn,wx,wy;varying float e,sdv,ly;varying vec3 r;
  mat3 rot(vec3 a,float x){float c=cos(x),s=sin(x),k=1.-c;return mat3(k*a.x*a.x+c,k*a.x*a.y+s*a.z,k*a.x*a.z-s*a.y,k*a.x*a.y-s*a.z,k*a.y*a.y+c,k*a.y*a.z+s*a.x,k*a.x*a.z+s*a.y,k*a.y*a.z-s*a.x,k*a.z*a.z+c);}
  void main(){u=uv;e=ed;sdv=sd;r=rr;ly=position.z;vec3 p=position;mat3 m=mat3(1.);
   if(brk>=0.){vec3 ax=normalize(rr*2.-1.+.01);m=rot(ax,brk*(1.2+rr.y*4.5));float d=length(ctr.xy);
    vec3 v=vec3(ctr.xy*(1.5+rr.x*2.2),(rr.z-.35)*1.5)+vel*(.35+rr.y*.9);
    p=ctr+m*(p-ctr)*(1.-.12*rr.x)+v*(1.-exp(-brk*1.5))/1.5*1.4+vec3(0.,-.32,0.)*brk*brk;}
   else{p=ctr+(p-ctr)*(1.-.012*crack)+vec3(ctr.xy*.05,(rr.z-.5)*.05)*crack*crack;}
   vec3 fn=sd<.5?vec3(0,0,1):sd<1.5?vec3(0,0,-1):normalize(vec3(position.xy-ctr.xy,0.));
   mat3 mm=mat3(modelMatrix);wn=normalize(mm*m*fn);wx=normalize(mm*m*vec3(1,0,0));wy=normalize(mm*m*vec3(0,1,0));
   vec4 q=modelMatrix*vec4(p,1.);wp=q.xyz;gl_Position=projectionMatrix*viewMatrix*q;}`;
 const me=new THREE.Mesh(shards(k==9?90:42),new THREE.ShaderMaterial({uniforms:uni(o),vertexShader:vs,fragmentShader:fs,side:THREE.DoubleSide}));me.frustumCulled=false;grp.add(me);
 // body between the faces: stacked slices give the emblem real thickness while whole
 const sl=new THREE.InstancedMesh(new THREE.PlaneGeometry(1,1),new THREE.ShaderMaterial({uniforms:uni(o),side:THREE.DoubleSide,vertexShader:`varying vec2 u;varying float z;void main(){u=uv;vec4 p=instanceMatrix*vec4(position,1.);z=p.z;gl_Position=projectionMatrix*modelViewMatrix*p;}`,
  fragmentShader:`uniform sampler2D tx;uniform vec3 col;uniform float rust;varying vec2 u;varying float z;void main(){vec4 c=texture2D(tx,u);if(c.a<.62)discard;vec3 b=pow(c.rgb,vec3(2.2));gl_FragColor=vec4(mix(b*.5+col*.03,vec3(.05,.022,.012),rust)*(.5+.5*smoothstep(-.017,.017,z)),1.);}`}),12);
 for(let i=0;i<12;i++)sl.setMatrixAt(i,new THREE.Matrix4().makeTranslation(0,0,-.0165+i*.0029));sl.frustumCulled=false;grp.add(sl);
 // soft outer glow taken from the picture's own halo
 const ha=new THREE.Mesh(new THREE.PlaneGeometry(3.4,3.4),new THREE.ShaderMaterial({uniforms:uni(o),transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position.xy,-.06,1.);}`,
  fragmentShader:`uniform vec3 col;uniform float glow,brk;varying vec2 u;void main(){float d=length(u-.5)*2.;float g=pow(max(1.-d,0.),2.6);gl_FragColor=vec4(col*g*glow*.10*(brk<0.?1.:exp(-brk*2.)),1.);}`}));ha.renderOrder=4;grp.add(ha);
 scene.add(grp);EM.push({g:grp,u:o,sl,ha,me})}
// ---- light beam at the summit
const beam=new THREE.Mesh(new THREE.PlaneGeometry(1,30).translate(0,15,0),new THREE.ShaderMaterial({uniforms:uni(),transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
 fragmentShader:GL+`varying vec2 u;void main(){float x=abs(u.x-.5)*2.;float a=exp(-x*x*90.)*2.6+exp(-x*x*9.)*.34*(.7+.5*fb(vec2(u.x*9.,u.y*14.-t*1.6)));a*=smoothstep(1.,.75,x)*pow(1.-u.y,1.3)*smoothstep(0.,beam,1.-step(beam,u.y));gl_FragColor=vec4(mix(sc[9],vec3(1.),.25)*a*beam,1.);}`}));
beam.position.copy(ST[9].p);beam.scale.set(2.6,1,1);beam.frustumCulled=false;scene.add(beam);
// ---- the only words in the film: the title, standing in the sky behind the mountain (the peak covers it)
const TITLE={f:{value:0}};let title;
{const FONTS={a:["900 540px Arc","125%",-6],b:["900 640px Big","100%",0],c:["800 330px Unb","100%",-8]};const F=FONTS[new URLSearchParams(location.search).get('font')||'a'];
 const c=document.createElement('canvas');c.width=4096;c.height=700;const x=c.getContext('2d');await document.fonts.load(F[0],'TIRMANIŞ');x.font=F[0];if('letterSpacing' in x)x.letterSpacing=F[2]+'px';x.textBaseline='alphabetic';x.fillStyle='#fff';const gap={a:430,b:400,c:430}[new URLSearchParams(location.search).get('font')||'a'];x.textAlign='right';x.fillText('TIRM',2048-gap/2,540);x.textAlign='left';x.fillText('NIŞ',2048+gap/2,540);x.textAlign='center';x.fillText('A',2048,540);
 const tx=new THREE.CanvasTexture(c);tx.anisotropy=8;tx.generateMipmaps=true;
 title=new THREE.Mesh(new THREE.PlaneGeometry(4096/700,1),new THREE.ShaderMaterial({uniforms:uni({tx:{value:tx},f:TITLE.f}),transparent:true,depthWrite:false,vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:GL+`uniform sampler2D tx;uniform float f;varying vec2 u;void main(){float a=texture2D(tx,u).a;vec3 c=mix(vec3(.30,.36,.46),vec3(1.05,1.08,1.12),smoothstep(.15,.85,u.y));c+=vec3(.35,.6,.85)*exp(-pow((u.x-.5)*5.,2.))*.35*lit[9];gl_FragColor=vec4(c,a*f);}`}));title.renderOrder=3;title.frustumCulled=false;scene.add(title)}
// ---- particles: ash / snow around the camera, sparks thrown by each break
const pts=(n,vs,fs,u,attrs)=>{const g=new THREE.BufferGeometry();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));for(const k in attrs)g.setAttribute(k,new THREE.BufferAttribute(attrs[k][0],attrs[k][1]));
 const m=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:uni(u),transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:GL+vs,fragmentShader:GL+fs}));m.frustumCulled=false;m.renderOrder=6;scene.add(m);return m};
const fr=(n,k)=>{const a=new Float32Array(n*k);for(let i=0;i<a.length;i++)a[i]=rnd();return a};
const ash={amt:{value:1},wind:{value:new V3(.5,-.35,.1)},warm:{value:0}};
pts(2600,`attribute vec3 r;attribute float q;uniform vec3 wind;varying float a,wq;void main(){vec3 B=vec3(7.,4.,7.);vec3 p=r*B+wind*t*(.5+q)+vec3(sin(t*.9+q*40.),sin(t*.7+q*70.),cos(t*.8+q*50.))*.12;p=mod(p-cameraPosition,B)-B*.5;vec4 v=viewMatrix*vec4(p+cameraPosition,1.);gl_Position=projectionMatrix*v;float d=-v.z;a=smoothstep(.12,.5,d)*smoothstep(3.6,1.5,d);wq=q;gl_PointSize=min((3.+7.*q*q)*1.5/max(d,.12),46.);}`,
 `uniform float amt,warm;varying float a,wq;void main(){float d=length(gl_PointCoord-.5)*2.;float f=exp(-d*d*4.)*step(d,1.);float em=step(.80,wq)*warm;gl_FragColor=vec4(mix(vec3(.30,.40,.58)*.13,vec3(2.6,.75,.16),em)*f*a*amt,1.);}`,ash,{r:[fr(2600,3),3],q:[fr(2600,1),1]});
const SP=1400,spk=[];for(let k=0;k<10;k++){const u={st:{value:-1},o:{value:ST[k].p},c:{value:COL[k]},sz:{value:ST[k].s}};
 spk.push(u);const m=pts(SP,`attribute vec4 r;uniform float st,sz;uniform vec3 o;varying float a;void main(){float s=max(st,0.);float th=r.x*6.283,z=r.y*2.-1.;vec3 d=vec3(sqrt(1.-z*z)*cos(th),z,sqrt(1.-z*z)*sin(th));float v=.4+pow(r.z,3.)*5.5;vec3 p=o+(d*.18+d*v*(1.-exp(-s*1.9))/1.9)*sz+vec3(0.,-.55*s*s*(.3+r.w),0.);vec4 q=viewMatrix*vec4(p,1.);gl_Position=projectionMatrix*q;a=step(0.,st)*exp(-s*(.7+r.w*1.6))*smoothstep(.05,.3,-q.z);gl_PointSize=clamp((1.+3.*r.w)*4.2/max(-q.z,.1),1.4,26.);}`,
 `uniform vec3 c;varying float a;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(mix(c,vec3(1.),.35)*exp(-d*d*4.)*a*5.,1.);}`,u,{r:[fr(SP,4),4]});u.m=m}
// ---- targets and post
const rt=(w,h,d)=>{const r=new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:!!d});if(d){r.samples=4;r.depthTexture=new THREE.DepthTexture(w,h,THREE.FloatType)}return r};
const A=rt(W,H,true),VW=W>>2,VH=H>>2,Vo=rt(VW,VH),Vb=rt(VW,VH),HDR=rt(W,H),ACC=[rt(W,H),rt(W,H)];const BL=[];for(let i=1;i<=6;i++)BL.push([rt(W>>i,H>>i),rt(W>>i,H>>i)]);
const qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),qm=new THREE.Mesh(new THREE.PlaneGeometry(2,2));qm.frustumCulled=false;qs.add(qm);
const pass=(f,u)=>new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:f});
const run=(m,to)=>{qm.material=m;R.setRenderTarget(to);R.render(qs,qc)};
const vol=pass(GL+`precision highp sampler3D;varying vec2 u;uniform sampler2D dT;uniform sampler3D n3;uniform mat4 iv;uniform vec3 cp;uniform float seed;uniform vec3 imp;
 float dens(vec3 p){float n=texture(n3,p*.055+vec3(t*.004,0.,t*.002)).r,m=texture(n3,p*.19+vec3(-t*.008,t*.004,0.)).g;float f=n*.72+m*.38;
  float lay=smoothstep(2.0,.0,abs(p.y-cloudH+.9)-.2*(f-.5));float r=length(p.xz-vec2(-.35,-1.));
  float d=max(0.,f*1.25-.52-(1.-lay)*1.1)*3.0*cloudA*smoothstep(1.2,3.4,r+(p.y<cloudH-1.?2.:0.));
  float g=hgt(p);d+=mist*exp(-max(p.y-.15,0.)*1.5)*(.10+max(0.,f-.42)*1.5);
  if(shock>0.){float R=(1.-exp(-shock*1.1))*7.5;float q=length(p.xz-imp.xz);float w=.5+R*.13;d+=exp(-pow((q-R)/w,2.))*exp(-p.y/(.25+R*.16))*(.35+1.5*f*f)*1.9*exp(-shock*.32);}
  return d;}
 void main(){float z=texture2D(dT,u).r;vec4 h=iv*vec4(u*2.-1.,z*2.-1.,1.);vec3 e=h.xyz/h.w,rd=e-cp;float L=length(rd);rd/=L;L=min(L,46.);
  float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+seed);vec3 col=vec3(0.);float T=1.;const int S=44;float mu=dot(rd,normalize(vec3(.34,.30,-1.)));
  float a=.08;for(int i=0;i<S;i++){float f0=float(i)/float(S),f1=(float(i)+1.)/float(S);float t0=L*pow(f0,1.7),t1=L*pow(f1,1.7),dtt=t1-t0;vec3 p=cp+rd*(t0+dtt*j);
   float d=dens(p);float hz=.0075*exp(-p.y*.16)*amb;
   vec3 s=vec3(0.);if(d>.002){float up=dens(p+sun*.55);float sh=exp(-up*1.5-d*.25);s=vec3(.0060,.0105,.0230)*amb+vec3(.36,.50,.80)*sh*sh*key*(.16+.75*pow(max(mu,0.),6.));if(shock>0.)s=mix(s,vec3(.050,.034,.026)*(.3+sh),.75*exp(-shock*.12));}
   vec3 g=vec3(0.);for(int k=0;k<10;k++){if(lit[k]<.02)continue;vec3 q=sp[k]-p;g+=sc[k]*lit[k]*(k==9?.60:.30)/(.10+dot(q,q)*2.2);}
   float ex=(d+hz)*dtt;col+=T*(s*(1.-exp(-d*dtt))+(vec3(.010,.018,.038)*amb+vec3(.10,.15,.26)*pow(max(mu,0.),8.)*key)*hz*dtt*3.2+g*(.035+d*.8)*dtt);T*=exp(-ex*1.05);if(T<.01)break;}
  gl_FragColor=vec4(col,T);}`.replace('float g=hgt(p);',''),uni({dT:{value:A.depthTexture},n3:{value:n3},iv:{value:new THREE.Matrix4()},cp:{value:new V3()},seed:{value:0},imp:{value:ST[0].g}}));
const vbl=pass(`varying vec2 u;uniform sampler2D a;uniform vec2 px;void main(){vec4 s=vec4(0.);float w=0.;for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){float k=exp(-float(x*x+y*y)*.35);s+=texture2D(a,u+vec2(x,y)*px)*k;w+=k;}gl_FragColor=s/w;}`,{a:{value:Vo.texture},px:{value:new V2(1/VW,1/VH)}});
const cmb=pass(`varying vec2 u;uniform sampler2D a,v;void main(){vec4 f=texture2D(v,u);gl_FragColor=vec4(texture2D(a,u).rgb*f.a+f.rgb,1.);}`,{a:{value:A.texture},v:{value:Vb.texture}});
const acc=pass(`varying vec2 u;uniform sampler2D a,b;uniform float k;void main(){gl_FragColor=vec4(texture2D(b,u).rgb+min(texture2D(a,u).rgb,vec3(60.))*k,1.);}`,{a:{value:HDR.texture},b:{value:null},k:{value:1}});
const dwn=pass(`varying vec2 u;uniform sampler2D a;uniform vec2 px;uniform float th;void main(){vec3 s=vec3(0.);for(int y=0;y<4;y++)for(int x=0;x<4;x++){s+=min(texture2D(a,u+(vec2(x,y)-1.5)*px).rgb,vec3(24.));}s/=16.;float l=max(s.r,max(s.g,s.b));gl_FragColor=vec4(s*(th>0.?smoothstep(th*.5,th*2.2,l):1.),1.);}`,{a:{value:null},px:{value:new V2()},th:{value:0}});
const gau=pass(`varying vec2 u;uniform sampler2D a;uniform vec2 d;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float k=exp(-float(i*i)/14.);s+=texture2D(a,u+d*float(i)).rgb*k;w+=k;}gl_FragColor=vec4(s/w,1.);}`,{a:{value:null},d:{value:new V2()}});
const fin=pass(GL+`varying vec2 u;uniform sampler2D a,b0,b1,b2,b3,b4,b5;uniform float ex,flash,fade,ca,rad,grain,blm;uniform vec2 ctr;
 vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
 vec3 S(vec2 p){vec2 d=(p-.5);float r=dot(d,d);return vec3(texture2D(a,p+d*r*ca).r,texture2D(a,p).g,texture2D(a,p-d*r*ca).b);}
 void main(){vec3 c;if(rad>.001){c=vec3(0.);float j=h1(u*917.+t);for(int i=0;i<12;i++){float k=(float(i)+j)/12.;c+=S(ctr+(u-ctr)*(1.-rad*k*smoothstep(.05,.6,length((u-ctr)*vec2(2.39,1.)))));}c/=12.;}else c=S(u);
  vec3 b=texture2D(b0,u).rgb*.55+texture2D(b1,u).rgb*.6+texture2D(b2,u).rgb*.65+texture2D(b3,u).rgb*.6+texture2D(b4,u).rgb*.55+texture2D(b5,u).rgb*.5;c+=b*.105*blm;
  vec3 st=vec3(0.);for(int i=-8;i<=8;i++){st+=texture2D(b3,vec2(u.x+float(i)*.028,u.y)).rgb*exp(-float(i*i)*.035);}c+=st*vec3(.35,.6,1.)*.010*blm;
  c*=ex;c+=flash*vec3(.9,1.,1.2);
  float l=dot(c,vec3(.25,.6,.15));c=mix(vec3(l),c,1.10);c=aces(c*1.08);
  c=mix(c,c*vec3(.90,1.0,1.12),(1.-smoothstep(0.,.45,l))*.55);c=mix(c,c*vec3(1.05,1.0,.94),smoothstep(.45,1.,l)*.6);
  vec2 v=(u-.5)*vec2(1.15,1.);c*=1.-smoothstep(.22,.95,dot(v,v)*2.1)*.75*(1.-min(flash*.6,1.));
  c=pow(max(c,0.),vec3(1./2.2));float g=h1(gl_FragCoord.xy*.731+fract(t)*91.)+h1(gl_FragCoord.xy*.913+fract(t*1.7)*37.)-1.;c+=g*grain*(1.-.6*l);
  gl_FragColor=vec4(c*fade,1.);}`,uni({a:{value:null},b0:{value:BL[0][0].texture},b1:{value:BL[1][0].texture},b2:{value:BL[2][0].texture},b3:{value:BL[3][0].texture},b4:{value:BL[4][0].texture},b5:{value:BL[5][0].texture},ex:{value:1},flash:{value:0},fade:{value:1},ca:{value:.006},rad:{value:0},grain:{value:.028},blm:{value:1},ctr:{value:new V2(.5,.5)}}));
const X={title,TITLE,THREE,cam,U,ST,EM,spk,beam,ash,fin,pathAt,hAt,cl,ss,sm,mix,COL,V3};
const {pose}=await import('./film.js');
window.DUR=30;
window.seek=(t,sub=0)=>{const n=sub||pose(t,X).sub||1;let k=0;
 R.setRenderTarget(ACC[0]);R.setClearColor(0,1);R.clear();
 for(let i=0;i<n;i++){pose(t+(n>1?(i/n-.5)*.6/24:0),X);cam.updateProjectionMatrix();cam.updateMatrixWorld();
  beam.rotation.y=Math.atan2(cam.position.x-beam.position.x,cam.position.z-beam.position.z);
  EM.forEach(e=>{e.sl.visible=e.u.brk.value<0&&e.u.crack.value<.02;e.g.visible=e.u.brk.value<6;e.ha.quaternion.copy(e.g.quaternion).invert().multiply(cam.quaternion)});spk.forEach(s=>s.m.visible=s.st.value>=0&&s.st.value<5);
  R.setRenderTarget(A);R.render(scene,cam);
  vol.uniforms.iv.value.multiplyMatrices(cam.matrixWorld,cam.projectionMatrixInverse);vol.uniforms.cp.value.copy(cam.position);vol.uniforms.seed.value=(Math.round(t*24)*.618+i*.37)%1;
  run(vol,Vo);run(vbl,Vb);run(cmb,HDR);acc.uniforms.b.value=ACC[k].texture;acc.uniforms.k.value=1/n;run(acc,ACC[1-k]);k=1-k;if(n>2)R.readRenderTargetPixels(BL[5][0],0,0,1,1,new Uint16Array(4))}   // finish each sub-frame, so work never piles up
 let src=ACC[k],w=W,h=H;fin.uniforms.a.value=src.texture;
 BL.forEach((b,i)=>{dwn.uniforms.a.value=src.texture;dwn.uniforms.px.value.set(1/w,1/h);dwn.uniforms.th.value=i?0:.75;run(dwn,b[0]);w=b[0].width;h=b[0].height;gau.uniforms.a.value=b[0].texture;gau.uniforms.d.value.set(1/w,0);run(gau,b[1]);gau.uniforms.a.value=b[1].texture;gau.uniforms.d.value.set(0,1/h);run(gau,b[0]);src=b[0]});
 run(fin,null)};
window.READY=true;
