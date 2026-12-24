// September 1939: Globus + Relief-Karte. Daten aus bake.py / bake_globus.py unter /data/. Aufbau (Post, Volumen) nach lol/tirmanis.
import * as THREE from 'three';
const W=1920,H=804,V3=THREE.Vector3,V2=THREE.Vector2,V4=THREE.Vector4;
const R=new THREE.WebGLRenderer({canvas:document.getElementById('c'),antialias:false,preserveDrawingBuffer:true});
R.setSize(W,H,false);R.outputColorSpace=THREE.LinearSRGBColorSpace;R.toneMapping=THREE.NoToneMapping;
const cam=new THREE.PerspectiveCamera(35,W/H,.02,120),scene=new THREE.Scene();
const bin=async(u,T)=>new T(await (await fetch('data/'+u+'.bin')).arrayBuffer());
const tex=(d,w,h,f,ty,mip=true)=>{const x=new THREE.DataTexture(d,w,h,f,ty);x.magFilter=THREE.LinearFilter;x.minFilter=mip?THREE.LinearMipmapLinearFilter:THREE.LinearFilter;x.generateMipmaps=mip;x.anisotropy=mip?8:1;x.unpackAlignment=1;x.needsUpdate=true;return x};
const N=4096,G=1024,SZ=40,U8=THREE.UnsignedByteType,EX=9/50000;      // Hoehe 9-fach
const [hb,nb,mb,bb,ab,tb,geb,gcb,glb]=await Promise.all([bin('h',Float32Array),bin('n',Uint8Array),bin('m',Uint8Array),bin('b',Uint8Array),bin('a',Uint8Array),bin('t',Float32Array),bin('ge',Uint8Array),bin('gc',Uint8Array),bin('gl',Uint8Array)]);
const [da,dl,dn]=await Promise.all([bin('d_a',Uint8Array),bin('d_l',Uint8Array),bin('d_n',Uint8Array)]);
const ORT=await (await fetch('data/ort.json')).json();
const U={dA:{value:tex(da,8192,8192,THREE.RGBAFormat,U8)},dL:{value:tex(dl,8192,8192,THREE.RGBAFormat,U8)},dN:{value:tex(dn,4096,4096,THREE.RGBAFormat,U8)},shell:{value:0},lineP:{value:9},boom:{value:0},burn:{value:new V4(0,0,0,0)},t:{value:0},day:{value:0},nT:{value:tex(nb,N,N,THREE.RGBAFormat,U8)},mT:{value:tex(mb,N,N,THREE.RGBAFormat,U8)},bT:{value:tex(bb,N,N,THREE.RGFormat,U8)},aT:{value:tex(ab,N,N,THREE.RGBAFormat,U8)},tT:{value:tex(tb,G,G,THREE.RGBAFormat,THREE.FloatType,false)},
 sun:{value:new V3()},sunC:{value:new V3()},skyC:{value:new V3()},hor:{value:new V3()},zen:{value:new V3()},lights:{value:1},border:{value:1},line:{value:0},cloudH:{value:1.2},cloudA:{value:1},cloudS:{value:1},haze:{value:1},smoke:{value:1},fire:{value:1},split:{value:0},clr:{value:new V4(0,0,0,0)},warm:{value:1}};
const uni=o=>Object.assign({},U,o||{});
const GL=`uniform float t,day,lights,border,line,cloudH,cloudA,cloudS,haze,smoke,fire,split,warm;uniform vec3 sun,sunC,skyC,hor,zen;uniform vec4 clr;uniform float shell,lineP,boom;uniform vec4 burn;uniform sampler2D nT,mT,bT,aT,tT,dA,dL,dN;
float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h1(i),h1(i+vec2(1,0)),f.x),mix(h1(i+vec2(0,1)),h1(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float s=0.,a=.5;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(.8,.6,-.6,.8)*p*2.03+17.;a*=.5;}return s;}
// Artilleriefeuer: kurze Blitze in Zellen nahe der Front
float shl(vec2 p,float f,float k){if(shell<.01)return 0.;float s=0.;for(int L=0;L<2;L++){float cs=L==0?.30:.19;vec2 g=p/cs+float(L)*7.3,id=floor(g);for(int j=0;j<=1;j++)for(int i=0;i<=1;i++){vec2 c=id+vec2(i,j)-step(fract(g),vec2(.5));float h=h1(c*1.37+2.1),tt=t*(1.1+h)+h*17.,n=floor(tt),r=h1(c+n*3.17);if(r<.72)continue;vec2 o=c+.5+(vec2(h1(c+n),h1(c-n))-.5)*.7;float d=length(p-(o-float(L)*7.3)*cs);float a=fract(tt)/(1.1+h);s+=exp(-a*13.)*(exp(-d*d*k*5.)+.10*exp(-d*d*k*.32))*(.3+r*r);}}return s*shell*exp(-abs(f+.04)*4.5);}
vec3 skyF(vec3 d){float y=max(d.y,0.);float s=max(dot(d,sun),0.);vec3 c=mix(hor,zen,1.-exp(-y*9.));c+=sunC*(pow(s,6.)*.05*exp(-y*4.)+pow(s,40.)*.16+pow(s,900.)*2.2);return c;}
// Abstand zur Frontlinie in Einheiten (1 = 50 km), >0 = schon erreicht; x Deutschland, y Sowjetunion, z Polen-Maske, w Westseite
vec4 fr(vec2 p){vec2 uv=p/40.+.5;vec4 T=texture2D(tT,uv);float e=2.5/1024.;vec4 a=texture2D(tT,uv+vec2(e,0)),b=texture2D(tT,uv-vec2(e,0)),c=texture2D(tT,uv+vec2(0,e)),d=texture2D(tT,uv-vec2(0,e));
 vec2 g=vec2(length(vec2(a.x-b.x,c.x-d.x)),length(vec2(a.y-b.y,c.y-d.y)))/(2.*e*40.);return vec4(clamp((day-T.xy)/max(g,vec2(1.1)),-3.,3.),T.z,T.w);}`;
{const g=new THREE.BufferGeometry(),pos=new Float32Array(G*G*3),ix=new Uint32Array((G-1)*(G-1)*6);let o=0;
 for(let j=0;j<G;j++)for(let i=0;i<G;i++){const x=((i+.5)/G-.5)*SZ,z=((j+.5)/G-.5)*SZ;pos[o++]=x;pos[o++]=hb[j*G+i]*EX-(x*x+z*z)*.0022;pos[o++]=z}o=0;   // leichte Erdkruemmung
 for(let j=0;j<G-1;j++)for(let i=0;i<G-1;i++){const a=j*G+i;ix[o++]=a;ix[o++]=a+G;ix[o++]=a+1;ix[o++]=a+1;ix[o++]=a+G;ix[o++]=a+G+1}
 g.setAttribute('position',new THREE.BufferAttribute(pos,3));g.setIndex(new THREE.BufferAttribute(ix,1));
 const m=new THREE.ShaderMaterial({uniforms:uni(),vertexShader:`varying vec3 w;void main(){w=position;gl_Position=projectionMatrix*viewMatrix*vec4(position,1.);}`,
 fragmentShader:GL+`varying vec3 w;void main(){vec2 uv=w.xz/40.+.5;vec4 nn=texture2D(nT,uv),m=texture2D(mT,uv);vec2 bo=texture2D(bT,uv).rg;vec3 al=pow(texture2D(aT,uv).rgb,vec3(2.2));
  vec2 du=(w.xz-vec2(2.6,0.))/20.+.5;vec4 dc4=texture2D(dA,du);vec4 dl4=texture2D(dL,du),dn4=texture2D(dN,du);vec2 de=min(du,1.-du);float inD=smoothstep(.0,.035,min(de.x,de.y));float dD=dc4.a*inD;al=mix(al,pow(dc4.rgb,vec3(2.2)),dD);m.r=mix(m.r,dl4.r,inD);m.g=mix(m.g,dl4.g,inD);m.a=mix(m.a,dl4.b,inD);bo.g=mix(bo.g,dl4.a,inD);
  vec3 V=cameraPosition-w;float dc=length(V);V/=dc;float det=smoothstep(14.,2.,dc);
  nn=mix(nn,dn4,inD);vec2 nx=nn.xy*2.-1.;vec2 q=w.xz;float f1=fb(q*9.),f2=fb(q*26.+f1*2.);nx+=(vec2(vn(q*70.),vn(q*70.+31.))-.5)*.20*det;
  vec3 n=normalize(vec3(nx.x*1.25,sqrt(max(.05,1.-dot(nx,nx))),nx.y*1.25));
  float wat=smoothstep(.35,.65,m.b);float lum=dot(al,vec3(.3,.55,.15));al=mix(vec3(lum)*vec3(1.02,1.,1.),al,.34)*1.35;al*=mix(.62+.75*f2*.9,.86+.3*f2,dD);al=mix(al,(al-.035)*1.45+.035,dD*.75);al=max(al,0.);
  float nl=max(dot(n,sun),0.),sh=mix(nn.a,1.,.12),ao=nn.b;
  vec3 c=al*sunC*nl*sh*2.6+al*skyC*1.6*(.35+1.1*ao*ao)*(.55+.45*n.y);
  // Wasser
  vec3 wn=normalize(vec3((vn(q*55.+t*.4)-.5)*.10,1.,(vn(q*55.+9.-t*.3)-.5)*.10)),rf=reflect(-V,wn);rf.y=abs(rf.y);float F=.03+.97*pow(1.-max(dot(wn,V),0.),5.);
  vec3 wc=vec3(.006,.009,.011)*(skyC*5.+sunC*.12)+mix(vec3(dot(skyF(normalize(rf+vec3(0.,.05,0.))),vec3(.33))),skyF(normalize(rf+vec3(0.,.05,0.))),.55)*F*.6+sunC*pow(max(dot(rf,sun),0.),70.)*.55;c=mix(c,wc,wat);
  float rv=m.g*smoothstep(.02,.3,m.g)*(1.-wat);vec3 rc=vec3(.008,.011,.013)*skyC*8.+skyF(normalize(vec3(rf.x,max(rf.y,.05),rf.z)))*(.12+F*.6);c=mix(c,rc,rv*.72);
  // Fronten
  vec4 f=fr(q+vec2(f1-.5,f2-.5)*.16);vec2 fx=f.xy;float P=smoothstep(.35,.65,f.z);float dw=max(fx.x*step(0.,1.),-3.);
  float isS=step(17.,day)*smoothstep(-.02,.02,fx.y);float g=smoothstep(-.02,.05,fx.x);float occ=max(g,isS)*P;
  float cr=fb(q*60.),cr2=vn(q*140.+t*.6);
  vec3 ash=mix(vec3(lum)*.42,vec3(.012,.012,.014),.45+.4*f1);c=mix(c,c*mix(.42,.7,f2)*vec3(.92,.96,1.06),occ*.8*(1.-split));
  float edge=max(exp(-abs(fx.x)*34.)*smoothstep(-.10,.0,fx.x),0.);float tail=exp(-max(fx.x,0.)*5.5)*step(0.,fx.x);
  float eS=exp(-abs(fx.y)*34.)*smoothstep(-.10,.0,fx.y)*step(17.,day),tS=exp(-max(fx.y,0.)*5.5)*step(0.,fx.y)*step(17.,day);
  float notS=1.-isS*smoothstep(.0,.1,fx.y-.02)*step(17.,day);
  vec3 fc=mix(vec3(1.,.10,.012),vec3(1.,.42,.12),smoothstep(.35,.95,cr2*edge*1.6)),sc=vec3(.95,.018,.022);
  float brk=smoothstep(.36,.66,fb(q*7.+3.)+edge*.12);float spots=smoothstep(.60,.80,cr)*(.4+.6*cr2);
  c+=fire*P*(1.-wat)*notS*(fc*(edge*(1.3+7.*spots)*mix(.35,1.,brk)+tail*spots*1.6*mix(.25,1.,brk))+vec3(1.,.17,.03)*exp(-abs(fx.x)*8.)*(al+.012)*1.15);
  c+=fire*P*(1.-wat)*(1.-g*step(fx.x,3.)*step(day,17.))*(sc*(eS*(1.6+6.*spots)+tS*spots*1.2)+sc*exp(-abs(fx.y)*5.)*step(17.,day)*(al+.012)*2.);
  // Lichter: vor der Front erloschen
  float on=lights*(1.-max(g,isS)*P)*(1.-.0*P);float lg=m.r;c+=on*(vec3(1.,.60,.27)*lg*lg*2.6+vec3(1.,.86,.66)*pow(lg,6.)*4.5)*(1.-wat)*(.7+.3*vn(q*300.+t*2.));
  if(burn.z>0.){vec2 bd=q-burn.xy;float bg=exp(-dot(bd,bd)*22.);float fl=.55+.45*vn(q*46.+vec2(0.,t*1.3));c+=burn.z*bg*vec3(1.,.24,.045)*(pow(m.r,1.6)*4.5*fl*fl+.035)*(1.-wat);}
  // Grenzen
  float pb=m.a;c+=vec3(.55,.78,1.)*border*(pow(pb,mix(6.,2.6,smoothstep(2.,9.,dc)))*.8+pb*.09+bo.r*bo.r*.10)*(1.-wat);
  // Teilung
  c=mix(c,c*mix(vec3(1.25,.50,.46),vec3(.62,.86,1.25),f.w)+al*mix(sc*.40,vec3(.10,.22,.42),f.w)*1.1,split*P*(1.-wat));
  float lp=smoothstep(lineP,lineP-.35,w.z),lh=exp(-abs(w.z-lineP)*5.)*step(-4.9,lineP)*step(lineP,4.5);c+=line*vec3(1.,.95,.90)*(pow(bo.g,3.)*4.4+bo.g*.5)*P*(lp+lh*3.)+line*lh*bo.g*vec3(6.);
  c+=vec3(1.,.58,.26)*shl(q,min(fx.x,3.),900.)*P*(1.-isS)*(lum*9.+.16)*4.6;c+=boom*vec3(1.,.40,.12)*exp(-abs(fx.x)*3.2)*(al*9.+.05)*P;
  gl_FragColor=vec4(c,1.);}`});const me=new THREE.Mesh(g,m);me.frustumCulled=false;scene.add(me);window.hAt=(x,z)=>{const i=Math.max(0,Math.min(G-1,((x/SZ+.5)*G)|0)),j=Math.max(0,Math.min(G-1,((z/SZ+.5)*G)|0));return hb[j*G+i]*EX-(x*x+z*z)*.0022}}
{const m=new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,uniforms:uni(),vertexShader:`varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*vec4(mat3(viewMatrix)*position,1.);gl_Position=p.xyww;}`,
 fragmentShader:GL+`varying vec3 d;void main(){vec3 v=normalize(d);vec3 c=skyF(v);vec2 q=v.xz/(abs(v.y)+.10);float f=fb(q*vec2(.5,1.3)+t*.003),g=fb(q*vec2(1.4,4.)+f*2.);float ci=smoothstep(.45,.85,f*.6+g*.45)*smoothstep(.0,.12,v.y);
  c+=ci*(hor*.55+sunC*.07*pow(max(dot(v,sun),0.),3.));vec2 sq=v.xy/max(abs(v.z),.2)*190.;vec2 id=floor(sq);float r=h1(id);vec2 o=fract(sq)-.5;c+=step(.984,r)*exp(-dot(o,o)*40.)*.5*smoothstep(.12,.5,v.y)*(1.-ci)*vec3(.8,.9,1.1);gl_FragColor=vec4(c,1.);}`});
 const me=new THREE.Mesh(new THREE.SphereGeometry(1,48,24),m);me.frustumCulled=false;me.renderOrder=-5;scene.add(me)}
const ash={amt:{value:0},wind:{value:new V3(.10,.03,-.05)}};{const n=1500,g=new THREE.BufferGeometry(),r=new Float32Array(n*3),q=new Float32Array(n);let s=91;const rr=()=>(s=(s*16807)%2147483647)/2147483647;for(let i=0;i<n*3;i++)r[i]=rr();for(let i=0;i<n;i++)q[i]=rr();g.setAttribute('position',new THREE.BufferAttribute(new Float32Array(n*3),3));g.setAttribute('r',new THREE.BufferAttribute(r,3));g.setAttribute('q',new THREE.BufferAttribute(q,1));
 const m=new THREE.Points(g,new THREE.ShaderMaterial({uniforms:uni(ash),transparent:true,depthWrite:false,blending:THREE.AdditiveBlending,vertexShader:`uniform float t;uniform vec3 wind;attribute vec3 r;attribute float q;varying float a,k;void main(){vec3 B=vec3(1.8,1.1,1.8);vec3 p=r*B+wind*t*(.5+q)+vec3(sin(t*.9+q*40.),sin(t*.7+q*70.),cos(t*.8+q*50.))*.03;p=mod(p-cameraPosition,B)-B*.5;vec4 v=viewMatrix*vec4(p+cameraPosition,1.);gl_Position=projectionMatrix*v;float d=-v.z;a=smoothstep(.05,.2,d)*smoothstep(.9,.45,d);k=q;gl_PointSize=min((1.+2.6*q*q)*.55/max(d,.05),16.);}`,fragmentShader:`uniform float amt;varying float a,k;void main(){float d=length(gl_PointCoord-.5)*2.;gl_FragColor=vec4(mix(vec3(.10,.13,.18)*.35,vec3(2.4,.62,.12),step(.72,k))*exp(-d*d*4.)*step(d,1.)*a*amt,1.);}`}));m.frustumCulled=false;m.renderOrder=6;scene.add(m)}
// ---- Titel im Himmel
let title;{await document.fonts.load("900 400px Arc",'SEPTEMBER');const c=document.createElement('canvas');c.width=4096;c.height=700;const x=c.getContext('2d');x.textAlign='center';x.fillStyle='#fff';x.font='900 405px Arc';x.letterSpacing='-4px';x.fillText('SEPTEMBER 1939',2048,520);
 const tx=new THREE.CanvasTexture(c);tx.anisotropy=8;title=new THREE.Mesh(new THREE.PlaneGeometry(4.096,.7),new THREE.ShaderMaterial({uniforms:uni({tx:{value:tx},f:{value:0}}),transparent:true,depthWrite:false,vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`,
  fragmentShader:`uniform sampler2D tx;uniform float f;varying vec2 u;void main(){float a=texture2D(tx,u).a;gl_FragColor=vec4(mix(vec3(.30,.33,.40),vec3(1.25,1.22,1.2),smoothstep(.12,.72,u.y)),a*f);}`}));title.frustumCulled=false;title.renderOrder=3;scene.add(title)}
// ---- Post
const rt=(w,h,d)=>{const r=new THREE.WebGLRenderTarget(w,h,{type:THREE.HalfFloatType,minFilter:THREE.LinearFilter,magFilter:THREE.LinearFilter,depthBuffer:!!d});if(d){r.samples=4;r.depthTexture=new THREE.DepthTexture(w,h,THREE.FloatType)}return r};
const A=rt(W,H,true),VW=W/3|0,VH=H/3|0,Vo=rt(VW,VH),Vb=rt(VW,VH),HDR=rt(W,H),BL=[];for(let i=1;i<=6;i++)BL.push([rt(W>>i,H>>i),rt(W>>i,H>>i)]);
const qs=new THREE.Scene(),qc=new THREE.OrthographicCamera(-1,1,1,-1,0,1),qm=new THREE.Mesh(new THREE.PlaneGeometry(2,2));qm.frustumCulled=false;qs.add(qm);
const pass=(f,u)=>new THREE.ShaderMaterial({uniforms:u,depthTest:false,depthWrite:false,vertexShader:`varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}`,fragmentShader:f});
const run=(m,to)=>{qm.material=m;R.setRenderTarget(to);R.render(qs,qc)};
// 3D-Rauschen (kachelbar)
const n3=(()=>{const n=64,d=new Uint8Array(n*n*n*2);let s=7;const rr=()=>(s=(s*16807)%2147483647)/2147483647;const L=[4,8,16,32].map(k=>{const a=new Float32Array(k*k*k);for(let i=0;i<a.length;i++)a[i]=rr();return [k,a]});
 const sm=x=>x*x*(3-2*x),v=(k,a,x,y,z)=>{x*=k/n;y*=k/n;z*=k/n;const i=x|0,j=y|0,l=z|0,f=sm(x-i),g=sm(y-j),h=sm(z-l),q=(p,q,r)=>a[((l+r)%k*k+(j+q)%k)*k+(i+p)%k],m=(a,b,t)=>a+(b-a)*t;return m(m(m(q(0,0,0),q(1,0,0),f),m(q(0,1,0),q(1,1,0),f),g),m(m(q(0,0,1),q(1,0,1),f),m(q(0,1,1),q(1,1,1),f),g),h)};
 let o=0;for(let z=0;z<n;z++)for(let y=0;y<n;y++)for(let x=0;x<n;x++){const a=L.map(([k,w])=>v(k,w,x,y,z));d[o++]=255*(a[0]*.5+a[1]*.27+a[2]*.15+a[3]*.08);d[o++]=255*(a[1]*.45+a[2]*.33+a[3]*.22)}
 const t=new THREE.Data3DTexture(d,n,n,n);t.format=THREE.RGFormat;t.minFilter=t.magFilter=THREE.LinearFilter;t.wrapS=t.wrapT=t.wrapR=THREE.RepeatWrapping;t.unpackAlignment=1;t.needsUpdate=true;return t})();
const vol=pass(GL+`precision highp sampler3D;varying vec2 u;uniform sampler2D dT;uniform sampler3D n3;uniform mat4 iv;uniform vec3 cp;uniform float seed;
 float gy(vec2 p){return -dot(p,p)*.0022;}
 float cl(vec3 p,float y){float th=.55*cloudS;float k=(y-cloudH)/th;if(k<-1.||k>1.||cloudA<.01)return 0.;float cov=texture(n3,vec3(p.xz*.021+.13,.3+t*.0006)).r*.62+texture(n3,vec3(p.xz*.06,.7)).r*.42;
  float a=texture(n3,p*vec3(.13,.2,.13)/cloudS+vec3(t*.002,0.,0.)).r,b=texture(n3,p*vec3(.52,.7,.52)/cloudS-vec3(t*.003,0.,0.)).g,c=texture(n3,p*vec3(1.9,2.2,1.9)/cloudS).g;
  float d=(cov-.50)*2.1+(a-.5)*1.5+(b-.5)*.75+(c-.5)*.30-k*k*(k<0.?1.6:.75)+.05;if(clr.z>0.){float hr=length((p.xz-clr.xy)*vec2(.85,1.))+(texture(n3,vec3(p.xz*.045,.15)).r-.5)*clr.z*2.6+(texture(n3,vec3(p.xz*.13,.55)).g-.5)*clr.z*1.1;d-=1.35*(1.-smoothstep(clr.z*.25,clr.z*1.15,hr));};return clamp(d*2.2,0.,1.)*cloudA;}
 vec2 sm(vec3 p,float y,out vec3 em){em=vec3(0.);if(smoke<.01||y>1.1||y<-.05)return vec2(0.);vec3 w0=vec3(texture(n3,p*vec3(.5,.9,.5)-vec3(t*.01)).rg-.5,0.);vec3 q=p-vec3(y*1.1,0.,-y*.4)+vec3(w0.x,0.,w0.y)*(.15+y*1.6);vec4 f=fr(q.xz);if(f.z<.05)return vec2(0.);
  float a=texture(n3,vec3(q.x*.42-t*.006,p.y*1.1-t*.02,q.z*.42)).r,b=texture(n3,vec3(q.x*1.5-t*.012,p.y*2.6-t*.05,q.z*1.5)).g;
  float pl=smoothstep(.50,.70,texture(n3,vec3(q.xz*.85,.2)).g)*1.4+.18;     // einzelne Rauchsaeulen
  float wd=.10+y*.50;float on17=step(17.,day);float nS=1.-on17*smoothstep(0.,.1,f.y);float e=exp(-pow((f.x-.10-y*.12)/wd,2.))*nS;float s=on17*exp(-pow((f.y-.10-y*.12)/wd,2.))*(1.-smoothstep(0.,.2,f.x)*.7);
  float den=max(0.,(a*.75+b*.65)-.56)*6.5*pl*exp(-y*2.6);em=(vec3(1.,.17,.03)*e+vec3(1.,.03,.03)*s)*exp(-y*13.)*(.3+1.4*a*b*pl);return vec2((e+s)*den*f.z*smoke,1.);}
 float col0(vec3 p,float y,out float gl0){gl0=0.;if(burn.z<=0.||y>1.5||y<-.05)return 0.;vec2 c=p.xz-burn.xy-vec2(y*y*.42+y*.10,-y*.16);float r=.10+y*.27;vec2 nn=vec2(texture(n3,vec3(p.x*1.1,p.y*1.3-t*.045,p.z*1.1)).r,texture(n3,vec3(p.x*3.4,p.y*3.1-t*.12,p.z*3.4)).g);float d=length(c)/r+(nn.x-.5)*1.9+(nn.y-.5)*1.1;gl0=exp(-y*6.5);return (1.-smoothstep(.25,1.,d))*burn.z*1.5*exp(-y*.55)*(.35+nn.y)*(1.-smoothstep(.9,1.5,y));}
 void main(){float z=texture2D(dT,u).r;vec4 h=iv*vec4(u*2.-1.,z*2.-1.,1.);vec3 e=h.xyz/h.w,rd=e-cp;float L=length(rd);rd/=L;float far=L;L=min(L,60.);
  float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))+seed);vec3 col=vec3(0.);float T=1.;float mu=dot(rd,sun);float ph=.35+1.5*pow(max(mu,0.),5.)+.18*pow(max(-mu,0.),2.);
  const int S=96;vec3 hc=skyF(normalize(vec3(rd.x,.015,rd.z)));
  for(int i=0;i<S;i++){float f0=float(i)/float(S),f1=(float(i)+1.)/float(S);float t0=L*pow(f0,1.55),t1=L*pow(f1,1.55),dt=t1-t0;vec3 p=cp+rd*(t0+dt*j);float y=p.y-gy(p.xz);
   float hz=.011*haze*exp(-max(y,0.)*1.1);float d=cl(p,y);vec3 em;vec2 s=sm(p,y,em);vec3 c=vec3(0.);float bg0;float bk=col0(p,y,bg0);
   if(d>.004){float l1=cl(p+sun*.16,y+sun.y*.16),l2=cl(p+sun*.42,y+sun.y*.42);float sh=exp(-(l1*1.5+l2*1.7));float k=clamp((y-cloudH)/(.55*cloudS)*.5+.5,0.,1.);vec4 f=fr(p.xz);float under=(1.-k)*fire*f.z*(exp(-abs(f.x)*2.2)*(1.-step(17.,day)*step(0.,f.y))+step(17.,day)*exp(-abs(f.y)*2.2));
     c+=d*3.6*(sunC*sh*ph*.42+skyC*(.32+.9*k)+vec3(1.,.15,.035)*under*.10);}
   c+=s.x*3.2*(skyC*.42+sunC*.10*ph+em*1.7)+em*fire*.034*step(.01,s.y);if(shell>.01&&y<.55){vec4 ff=fr(p.xz);c+=vec3(1.,.55,.24)*shl(p.xz,min(ff.x,3.),420.)*exp(-y*9.)*(.05+s.x*2.6)*ff.z*1.1;}
   c+=bk*3.2*(skyC*.30+sunC*.12*ph+vec3(1.,.20,.04)*bg0*.42);float sg=d*3.6+(s.x+bk)*3.2;float ext=(sg+hz)*dt;c+=hz*hc*1.0;col+=T*c*(1.-exp(-ext))/max(sg+hz,1e-4);T*=exp(-ext);if(T<.01)break;}
  gl_FragColor=vec4(col,T);}`,uni({dT:{value:A.depthTexture},n3:{value:n3},iv:{value:new THREE.Matrix4()},cp:{value:new V3()},seed:{value:0}}));
const vbl=pass(`varying vec2 u;uniform sampler2D a;uniform vec2 px;void main(){vec4 s=vec4(0.);float w=0.;for(int y=-2;y<=2;y++)for(int x=-2;x<=2;x++){float k=exp(-float(x*x+y*y)*.42);s+=texture2D(a,u+vec2(x,y)*px)*k;w+=k;}gl_FragColor=s/w;}`,{a:{value:Vo.texture},px:{value:new V2(1/VW,1/VH)}});
const cmb=pass(`varying vec2 u;uniform sampler2D a,v;void main(){vec4 f=texture2D(v,u);gl_FragColor=vec4(min(texture2D(a,u).rgb,vec3(40.))*f.a+f.rgb,1.);}`,{a:{value:A.texture},v:{value:Vb.texture}});
const HD2=rt(W,H),HD3=rt(W,H);const mixp=pass(`varying vec2 u;uniform sampler2D a,b;uniform float k;void main(){gl_FragColor=vec4(mix(texture2D(a,u).rgb,texture2D(b,u).rgb,k),1.);}`,{a:{value:null},b:{value:null},k:{value:0}});
const mbl=pass(`varying vec2 u;uniform sampler2D a,dT;uniform mat4 iv,pv;uniform float am,maxd;void main(){float z=texture2D(dT,u).r;vec4 h=iv*vec4(u*2.-1.,min(z,maxd)*2.-1.,1.);vec4 q=pv*vec4(h.xyz/h.w,1.);vec2 v=(u-(q.xy/q.w*.5+.5))*am;float l=length(v);if(l>.05)v*=.05/l;vec3 s=vec3(0.);float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));for(int i=0;i<12;i++)s+=min(texture2D(a,u+v*((float(i)+j)/12.-.5)).rgb,vec3(60.));gl_FragColor=vec4(s/12.,1.);}`,{a:{value:null},dT:{value:A.depthTexture},iv:{value:new THREE.Matrix4()},pv:{value:new THREE.Matrix4()},am:{value:.5},maxd:{value:1}});
const dwn=pass(`varying vec2 u;uniform sampler2D a;uniform vec2 px;uniform float th;void main(){vec3 s=vec3(0.);for(int y=0;y<4;y++)for(int x=0;x<4;x++)s+=min(texture2D(a,u+(vec2(x,y)-1.5)*px).rgb,vec3(20.));s/=16.;float l=max(s.r,max(s.g,s.b));gl_FragColor=vec4(s*(th>0.?smoothstep(th*.5,th*2.2,l):1.),1.);}`,{a:{value:null},px:{value:new V2()},th:{value:0}});
const gau=pass(`varying vec2 u;uniform sampler2D a;uniform vec2 d;void main(){vec3 s=vec3(0.);float w=0.;for(int i=-6;i<=6;i++){float k=exp(-float(i*i)/14.);s+=texture2D(a,u+d*float(i)).rgb*k;w+=k;}gl_FragColor=vec4(s/w,1.);}`,{a:{value:null},d:{value:new V2()}});
const fin=pass(GL+`varying vec2 u;uniform sampler2D a,b0,b1,b2,b3,b4,b5;uniform float ex,flash,fade,ca,grain,blm;
 vec3 aces(vec3 x){return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.);}
 void main(){vec2 d=u-.5;float r=dot(d,d);vec3 c=vec3(texture2D(a,u+d*r*ca).r,texture2D(a,u).g,texture2D(a,u-d*r*ca).b);
  vec3 b=texture2D(b0,u).rgb*.5+texture2D(b1,u).rgb*.6+texture2D(b2,u).rgb*.65+texture2D(b3,u).rgb*.6+texture2D(b4,u).rgb*.55+texture2D(b5,u).rgb*.5;c+=b*.11*blm;c*=ex;c+=flash;
  c=min(c,vec3(30.));float l=dot(c,vec3(.25,.6,.15));c=mix(vec3(l),c,1.06);c=aces(c*1.08);l=min(l,1.);c=mix(c,c*vec3(.90,1.0,1.10),(1.-smoothstep(0.,.45,l))*.5);
  vec2 v=(u-.5)*vec2(1.15,1.);c*=1.-smoothstep(.22,.95,dot(v,v)*2.1)*.7;c=pow(max(c,0.),vec3(1./2.2));float g=h1(gl_FragCoord.xy*.731+fract(t)*91.)+h1(gl_FragCoord.xy*.913+fract(t*1.7)*37.)-1.;c+=g*grain*(1.-.6*l);gl_FragColor=vec4(c*fade,1.);}`,
 uni({a:{value:HDR.texture},b0:{value:BL[0][0].texture},b1:{value:BL[1][0].texture},b2:{value:BL[2][0].texture},b3:{value:BL[3][0].texture},b4:{value:BL[4][0].texture},b5:{value:BL[5][0].texture},ex:{value:1},flash:{value:0},fade:{value:1},ca:{value:.003},grain:{value:.026},blm:{value:1}}));
// ---- Globus: Strahl gegen Kugel, echte Streuung in der Lufthuelle
const wrap=x=>{x.wrapS=THREE.RepeatWrapping;return x};
const glo=pass(`varying vec2 u;uniform sampler2D eT,cT,lT;uniform vec3 cp,sun;uniform mat3 cb;uniform vec2 fv;uniform float lit,cloudR,t;
 const float RA=1.0125;vec2 sph(vec3 o,vec3 d,float r){float b=dot(o,d),c=dot(o,o)-r*r,h=b*b-c;if(h<0.)return vec2(1e9,-1e9);h=sqrt(h);return vec2(-b-h,-b+h);}
 float h1(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
 vec2 ll(vec3 p){return vec2(atan(p.x,p.z)/6.2831853+.5,.5-asin(clamp(p.y,-1.,1.))/3.14159265);}
 vec4 tx(sampler2D s,vec2 q,float lod){return textureLod(s,q,lod);}
 const vec3 BR=vec3(5.8,13.5,33.1)*6.0;const float BM=30.;const float HR=.0022,HM=.0007;
 vec2 od(vec3 p,vec3 d){vec2 e=sph(p,d,RA);float L=e.y/6.;vec2 s=vec2(0.);for(int i=0;i<6;i++){float h=max(length(p+d*L*(float(i)+.5))-1.,0.);s+=vec2(exp(-h/HR),exp(-h/HM));}return s*L;}
 vec3 trans(vec3 p){float b=dot(p,sun);if(b<0.&&dot(p,p)-b*b<.9985)return vec3(0.);vec2 o=od(p,sun);float g=b<0.?smoothstep(.9985,1.0004,dot(p,p)-b*b):1.;return exp(-(BR*o.x+BM*o.y))*g;}
 void main(){vec2 s=(u*2.-1.)*fv;vec3 rd=normalize(cb*vec3(s,-1.));vec2 g=sph(cp,rd,1.),at=sph(cp,rd,RA);vec3 col=vec3(0.);float ss=dot(rd,sun);
  float mw=fract(1.);vec3 aa=abs(rd);vec2 st=(aa.x>aa.y&&aa.x>aa.z?rd.yz/aa.x:aa.y>aa.z?rd.xz/aa.y:rd.xy/aa.z)*260.;vec2 id=floor(st);float r=h1(id);vec2 o=fract(st)-.5;
  bool hit=g.x>0.&&g.x<1e8;if(!hit){col+=step(.985,r)*exp(-dot(o,o)*45.)*pow(fract(r*71.),3.)*1.1*mix(vec3(1.,.85,.7),vec3(.75,.88,1.),fract(r*313.));}
  float sd=smoothstep(.99990,.99996,ss);vec3 disc=vec3(60.,54.,46.)*sd;
  float t0=max(at.x,0.),t1=hit?g.x:at.y;
  if(hit){vec3 p=cp+rd*g.x;vec2 q=ll(p);float px=g.x*fv.y*2./804./max(.08,dot(p,-rd))*1303.;float lod=max(0.,log2(px));lod=min(lod,5.);vec4 e=tx(eT,q,lod*.8),c=tx(cT,q+vec2(cloudR,0.),lod*.8);
   vec3 E=normalize(vec3(p.z,0.,-p.x)),No=cross(p,E);vec3 n=normalize(p+(-E*(c.g*2.-1.)+No*(c.b*2.-1.))*.9);
   vec3 al=pow(e.rgb,vec3(2.2));float sea=1.-smoothstep(.3,.7,tx(cT,q,0.).a);float nl=dot(p,sun);vec3 T=trans(p*1.0005);
   vec3 amb=vec3(.10,.17,.32)*smoothstep(-.16,.12,nl)*.35;vec3 cc=al*(T*max(dot(n,sun),0.)*3.2*smoothstep(-.03,.05,nl+.02)+amb+vec3(.010,.015,.027));
   vec3 hv=normalize(sun-rd);cc+=sea*T*pow(max(dot(p,hv),0.),180.)*1.6;
   vec2 dq=vec2(dot(sun,E),-dot(sun,No)*2.)*.0022;float cs=tx(cT,q+dq,lod).r;cc*=1.-.45*cs*smoothstep(-.05,.1,nl);
   float nt=smoothstep(.06,-.10,nl);vec2 lq=vec2((q.x*360.-180.+12.)/44.,(62.-(90.-q.y*180.))/26.);float in0=step(0.,lq.x)*step(lq.x,1.)*step(0.,lq.y)*step(lq.y,1.);float ll0=mix(e.a,tx(lT,lq,max(0.,log2(g.x*fv.y*2./804./max(.05,dot(p,-rd))*10700.)*.72)).r,in0);cc+=lit*nt*(vec3(1.,.54,.22)*ll0*.75+vec3(1.,.80,.55)*pow(ll0,3.)*2.2)*(1.-.8*c.r);
   float ca=c.r;float cg=tx(cT,q+dq*1.5,lod).r-c.r;vec3 Tc=trans(p*1.0016);vec3 cl=vec3(.95)*(Tc*(max(nl,0.)+.05+.14*smoothstep(-.03,.03,nl))*3.4*clamp(1.-cg*1.1,.35,1.6)+amb*1.5+vec3(.012,.0165,.027)*(.6+.8*clamp(1.-cg*1.6,.2,1.6)));
   col=mix(cc,cl,clamp(ca*.96,0.,1.));}
  if(at.x<1e8&&at.y>0.){float dt=(t1-t0)/20.;vec3 acR=vec3(0.),acM=vec3(0.);vec2 oo=vec2(0.);float jit=h1(gl_FragCoord.xy*.37);
   for(int i=0;i<20;i++){vec3 p=cp+rd*(t0+dt*(float(i)+jit));float h=max(length(p)-1.,0.);vec2 d=vec2(exp(-h/HR),exp(-h/HM))*dt;oo+=d;vec3 T=trans(p)*exp(-(BR*oo.x+BM*oo.y));acR+=T*d.x;acM+=T*d.y;}
   float pr=.0597*(1.+ss*ss),gm=.78,pm=.1193*(1.-gm*gm)*(1.+ss*ss)/((2.+gm*gm)*pow(1.+gm*gm-2.*gm*ss,1.5));vec3 tr=exp(-(BR*oo.x+BM*oo.y));col=col*tr+(acR*BR*pr+acM*BM*pm)*9.;disc*=tr;}
  if(!hit)col+=disc;gl_FragColor=vec4(col,1.);}`,{eT:{value:wrap(tex(geb,8192,4096,THREE.RGBAFormat,U8))},cT:{value:wrap(tex(gcb,8192,4096,THREE.RGBAFormat,U8))},lT:{value:tex(glb,8192,4096,THREE.RedFormat,U8)},cp:{value:new V3()},sun:{value:new V3()},cb:{value:new THREE.Matrix3()},fv:{value:new V2()},lit:{value:1},cloudR:{value:0},t:U.t});
const X={THREE,V3,V2,cam,U,ORT,title,ash,fin:fin.uniforms,glo:glo.uniforms,hAt:window.hAt};
const {pose}=await import('./film.js');
const post=()=>{let src=HDR,w=W,h=H;BL.forEach((b,i)=>{dwn.uniforms.a.value=src.texture;dwn.uniforms.px.value.set(1/w,1/h);dwn.uniforms.th.value=i?0:.8;run(dwn,b[0]);w=b[0].width;h=b[0].height;gau.uniforms.a.value=b[0].texture;gau.uniforms.d.value.set(1/w,0);run(gau,b[1]);gau.uniforms.a.value=b[1].texture;gau.uniforms.d.value.set(0,1/h);run(gau,b[0]);src=b[0]});run(fin,null)};
const pvm=new THREE.Matrix4();
window.seek=t=>{let mode=pose(t-1/24,X);cam.updateProjectionMatrix();cam.updateMatrixWorld();if(mode.k<1)cam.matrixWorldInverse.copy(cam.matrixWorld).invert();pvm.multiplyMatrices(cam.projectionMatrix,cam.matrixWorldInverse);const cut=mode.cut;mode=pose(t,X);const k=mode.k;   // k: 0 = Globus, 1 = Karte
 cam.updateProjectionMatrix();cam.updateMatrixWorld();let src=null;
 if(k>0){R.setRenderTarget(A);R.clear();R.render(scene,cam);const iv=vol.uniforms.iv.value.multiplyMatrices(cam.matrixWorld,cam.projectionMatrixInverse);vol.uniforms.cp.value.copy(cam.position);vol.uniforms.seed.value=(Math.round(t*24)*.618)%1;run(vol,Vo);run(vbl,Vb);cmb.uniforms.a.value=A.texture;run(cmb,HD2);
  mbl.uniforms.a.value=HD2.texture;mbl.uniforms.iv.value.copy(iv);mbl.uniforms.pv.value.copy(pvm);mbl.uniforms.am.value=mode.cut!=cut?0:.5;run(mbl,HDR);src=HDR}
 if(k<1){mode.globus();const g=glo.uniforms;cam.updateProjectionMatrix();cam.updateMatrixWorld();g.cp.value.copy(cam.position);g.cb.value.setFromMatrix4(cam.matrixWorld);const f=Math.tan(cam.fov*Math.PI/360);g.fv.value.set(f*W/H,f);
  if(k>0){run(glo,HD2);mixp.uniforms.a.value=HD2.texture;mixp.uniforms.b.value=HDR.texture;mixp.uniforms.k.value=k;run(mixp,HD3);qm.material=null;const cp=mixp;cp.uniforms.a.value=HD3.texture;cp.uniforms.b.value=HD3.texture;run(cp,HDR)}else run(glo,HDR)}
 post()};
window.READY=true;
