// Kragen 3D motoru: arşiv masası, kitaplar, kâğıda işlenen fosfor ve çeviri, renklenen armalar.
import * as T from 'three';
T.ColorManagement.enabled=false;
export {T};
export const W=1920,H=1080;
export const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)), ss=(a,b,x)=>{x=cl((x-a)/(b-a));return x*x*(3-2*x)}, lerp=(a,b,k)=>a+(b-a)*k;
export const io=x=>{x=cl(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}, eo=x=>1-Math.pow(1-cl(x),4), up=(t,a,d)=>cl((t-a)/d);
// anahtar kareler arası yumuşak eğri (durmadan akan kamera)
export function K(t,k){const n=k.length;const ex=(a,b,o)=>o.slice(1).map((v,j)=>v+(b[j+1]-a[j+1])/(b[0]-a[0])*cl(t-o[0],-.6,.6)*(k.free?1:0));if(t<=k[0][0])return ex(k[0],k[1],k[0]);if(t>=k[n-1][0])return ex(k[n-2],k[n-1],k[n-1]);
 let i=0;while(t>k[i+1][0])i++;const a=k[i],b=k[i+1],p=k[i-1],q=k[i+2],h=b[0]-a[0],x=(t-a[0])/h,r=[];
 for(let j=1;j<a.length;j++){let d=(b[j]-a[j])/h,m0=p?((a[j]-p[j])/(a[0]-p[0])+d)/2:0,m1=q?((q[j]-b[j])/(q[0]-b[0])+d)/2:0;
  if(p&&(a[j]-p[j])*d<=0)m0=0;if(q&&(q[j]-b[j])*d<=0)m1=0;const L=3*Math.abs(d);m0=cl(m0,-L,L);m1=cl(m1,-L,L);
  r.push((2*x**3-3*x*x+1)*a[j]+(x**3-2*x*x+x)*h*m0+(-2*x**3+3*x*x)*b[j]+(x**3-x*x)*h*m1)}return r}
export const gl=document.createElement('canvas');gl.width=W;gl.height=H;
export const R=new T.WebGLRenderer({canvas:gl,preserveDrawingBuffer:true,antialias:false});
R.setSize(W,H,false);R.outputColorSpace=T.LinearSRGBColorSpace;R.autoClear=true;R.setClearColor(0x050607,1);
export const M=await (await fetch('/a/meta.json')).json();
const TX={};
async function tex(n){const im=new Image();im.src='/a/'+n+'.png';await im.decode();const t=new T.Texture(im);t.colorSpace=T.NoColorSpace;t.generateMipmaps=true;t.minFilter=T.LinearMipmapLinearFilter;t.anisotropy=8;t.premultiplyAlpha=false;t.needsUpdate=true;TX[n]=t}
await Promise.all((window.KTEX||['r38','r41','drill','gew','ehr','hbc','hbt','hbf','hb4','hbp','map','man','man_bg','man_mask','gf','gf_bg','gf_mask','garde','litze','litze_n','desk']).map(tex));
TX.desk.wrapS=TX.desk.wrapT=T.MirroredRepeatWrapping;
export const TEX=TX;
for(const w of[500,600,700]){const f=new FontFace('Saira',`url(/fonts/saira-condensed-latin-${w}-normal.woff)`,{weight:w});await f.load();document.fonts.add(f)}
const N=`float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return vn(p)*.5+vn(p*2.1+7.)*.3+vn(p*4.3+3.)*.2;}`;
// ortak ışık: masa lambası (merkez xy, yarıçap, güç) + kayan ince ışık
export const L={uL:{value:new T.Vector4(0,0,1,1)},uAmb:{value:.16},uSw:{value:new T.Vector4(0,0,0,0)},uLdir:{value:new T.Vector3(-.5,.6,.75)}};
const LG=`uniform vec4 uL,uSw;uniform float uAmb;uniform vec3 uLdir;
float lit(vec3 p,vec3 n){float d=length((p.xy-uL.xy)*vec2(1.,1.12))/uL.z;float s=exp(-d*d*1.1);float nd=clamp(dot(normalize(n),normalize(uLdir)),0.,1.);
 return uAmb*(.6+.4*n.z)+uL.w*s*(.25+.95*nd)+uSw.w*exp(-pow((p.x*.8+p.y*.45-uSw.x)/uSw.y,2.));}`;
const VS=`varying vec2 vUv;varying vec3 vP,vN;varying float vD;void main(){vUv=uv;vec4 w=modelMatrix*vec4(position,1.);vP=w.xyz;vN=normalize(mat3(modelMatrix)*normal);vec4 e=viewMatrix*w;vD=-e.z;gl_Position=projectionMatrix*e;}`;
const MH=6;
const blank=new T.DataTexture(new Uint8Array([0,0,0,255]),1,1);blank.needsUpdate=true;
export const F={uFd:{value:1},uDof:{value:0}};
const PFS=N+LG+`uniform sampler2D tP,tT0,tT1;uniform vec4 uH[${MH}],uHs[${MH}],uF[6],uR0,uR1;uniform float uFoc,uFd,uDof,uPlain,uMir,uShade,uRag;uniform vec2 uTp,uTa;uniform float uFa[6];uniform float uAsp;
varying vec2 vUv;varying vec3 vP,vN;varying float vD;
float sb(vec2 p,vec4 r,vec2 e){vec2 a=smoothstep(r.xy-e,r.xy+e*.15,p)*(1.-smoothstep(r.zw-e*.15,r.zw+e,p));return a.x*a.y;}
void tr(sampler2D s,vec4 r,float p,float al,vec2 u,inout vec3 c){if(p<=0.)return;vec2 q=(u-r.xy)/(r.zw-r.xy);if(q.x<0.||q.x>1.||q.y<0.||q.y>1.)return;
 vec4 t=texture2D(s,vec2(q.x,1.-q.y));float w=smoothstep(0.,.14,p*1.16-q.x+ (vn(u*90.)-.5)*.05);w*=al;float halo=t.g*w;c=mix(c,vec3(.86,.885,.92)*max(c.r*1.12,.62),halo*.72);
 vec3 ink=vec3(.035,.135,.36);c=mix(c,ink*(.9+.2*vn(u*700.)),t.r*w*.97);}
void main(){vec2 u=vec2(vUv.x,1.-vUv.y);if(uMir>.5)u.x=1.-u.x;vec3 n=normalize(vN);if(!gl_FrontFacing)n=-n;
 float f=0.;for(int i=0;i<6;i++)f=max(f,uFa[i]*sb(u,uF[i],vec2(.022,.0065)));
 float bl=max(uFoc*(1.-f),clamp((abs(vD-uFd)-.05)*uDof,0.,1.)*(1.-.0*f));
 vec3 s=texture2D(tP,vec2(u.x,1.-u.y)).rgb;float g=bl<.5?mix(s.r,s.g,bl*2.):mix(s.g,s.b,bl*2.-1.);
 if(uPlain>.5)g=.74;
 g*=.965+.07*fb(u*vec2(uAsp,1.)*260.)*(1.-bl*.6)-.05*smoothstep(.35,.75,fb(u*vec2(uAsp,1.)*5.));
 vec3 c=vec3(g)*vec3(.985,.995,1.);float em=0.;
 for(int i=0;i<${MH};i++){vec4 r=uH[i];vec4 h=uHs[i];if(h.y<=0.||h.x<=0.)continue;float hh=r.w-r.y;
  float yy=(u.y-r.y)/hh;float ax=u.x*uAsp;
  float eT=(vn(vec2(ax*55.,r.y*90.))-.5)*.07+(vn(vec2(ax*7.,r.y*31.))-.5)*.05, eB=(vn(vec2(ax*48.,r.y*70.+9.))-.5)*.07+(vn(vec2(ax*6.,r.y*37.+4.))-.5)*.05;
  float m=smoothstep(-.03,.03,yy-eT)*(1.-smoothstep(.97,1.03,yy-eB));if(yy<-.4||yy>1.4)m=0.;
  float x0=r.x+(yy-.5)*-.004,ld=mix(x0,r.z,h.x)+(vn(vec2(yy*7.,r.x*40.))-.5)*.006+(.5-yy)*.007;
  float aa=.0012;m*=smoothstep(x0-aa,x0+aa,u.x)*(1.-smoothstep(ld-aa,ld+aa,u.x));
  float st=.86+.20*vn(vec2(ax*14.,yy*16.))+.10*vn(vec2(ax*160.,yy*30.));float ed=smoothstep(.16,.0,min(yy,1.-yy))*.16+smoothstep(.012,0.,abs(u.x-x0))*.18;
  float wet=exp(-pow((ld-u.x)/.035,2.))*(1.-smoothstep(.97,1.,h.x)+h.z);
  vec3 ice=mix(vec3(.50,.715,1.),vec3(.40,.62,.98),clamp(ed*2.,0.,1.));
  float k=m*h.y;c=mix(c,c*ice*st*1.12,k*.93);
  float gl=exp(-pow((u.x-h.w)/.05,2.))*k;em+=k*(.10*g+wet*.30*g)+gl*.30*g;}
 tr(tT0,uR0,uTp.x,uTa.x,u,c);tr(tT1,uR1,uTp.y,uTa.y,u,c);
 float l=lit(vP,n)*uShade;vec3 o=c*l+vec3(.36,.62,1.)*em*(.35+.65*l);
 gl_FragColor=vec4(o,1.);}`;
export function page(name){const u={tP:{value:TX[name]||blank},tT0:{value:blank},tT1:{value:blank},uR0:{value:new T.Vector4()},uR1:{value:new T.Vector4()},uTp:{value:new T.Vector2()},uTa:{value:new T.Vector2(1,1)},uFa:{value:[0,0,0,0,0,0]},
  uH:{value:Array.from({length:MH},()=>new T.Vector4())},uHs:{value:Array.from({length:MH},()=>new T.Vector4())},uF:{value:Array.from({length:6},()=>new T.Vector4(-9,-9,-8,-8))},
  uFoc:{value:0},uPlain:{value:name?0:1},uMir:{value:0},uShade:{value:1},uRag:{value:0},uAsp:{value:name?M[name].w/M[name].h:.63},...L,...F};
 const m=new T.ShaderMaterial({vertexShader:VS,fragmentShader:PFS,uniforms:u,side:T.DoubleSide});m.nm=name;m.asp=u.uAsp.value;
 // hl: [[rect,t0,süre],...]; focus: [t0,süre,(t1)]
 m.hl=(t,a,fo)=>{for(let i=0;i<MH;i++){const h=a[i];if(!h){u.uHs.value[i].set(0,0,0,0);continue}const p=io(up(t,h[1],h[2]))*.55+up(t,h[1],h[2])*.45;u.uH.value[i].set(...h[0]);
   const g=up(t,h[1]+h[2]+.25,1.3);u.uHs.value[i].set(p,h[3]??1,0,g>0&&g<1?lerp(h[0][0]-.15,h[0][2]+.15,g):-5)}
  for(let i=0;i<6;i++){const h=a[i]||(m.ex&&i==a.length?[m.ex,-9]:null);u.uF.value[i].set(...(h?h[0]:[-9,-9,-8,-8]));u.uFa.value[i]=h?ss(h[1]-.45,h[1]-.05,t):0}
  u.uFoc.value=fo?ss(fo[0],fo[0]+fo[1],t)*(fo[2]?1-ss(fo[2],fo[2]+.5,t):1):0};
 // çeviri kâğıdın kendi koordinatına basılır; kamera ne yaparsa yapsın kaymaz
 m.tr=(i,txt,cu,cv,wu)=>{const ls=txt.split('\n'),fs=150,c=document.createElement('canvas'),x=c.getContext('2d');x.font=`700 ${fs}px Saira`;const w=Math.max(...ls.map(l=>x.measureText(l).width));
  c.width=Math.ceil(w+260);c.height=Math.ceil(ls.length*fs*1.06+220);const dr=(col,b)=>{x.font=`700 ${fs}px Saira`;x.textAlign='center';x.textBaseline='middle';x.fillStyle=col;x.filter=b?`blur(${b}px)`:'none';ls.forEach((l,j)=>x.fillText(l,c.width/2,110+fs*1.06*(j+.5)))};
  x.fillStyle='#000';x.fillRect(0,0,c.width,c.height);x.globalCompositeOperation='lighter';for(let k=0;k<4;k++)dr('#0f0',34);x.globalCompositeOperation='lighter';dr('#f00',0);
  const t=new T.CanvasTexture(c);t.colorSpace=T.NoColorSpace;t.anisotropy=8;t.minFilter=T.LinearMipmapLinearFilter;u['tT'+i].value=t;const hv=wu*m.asp*c.height/c.width;u['uR'+i].value.set(cu-wu/2,cv-hv/2,cu+wu/2,cv+hv/2)};
 m.trp=(t,a,b,a2)=>{u.uTa.value.x=a2==null?1:1-ss(a2,a2+.4,t);u.uTp.value.set(a==null?0:up(t,a,.8),b==null?0:up(t,b,.8))};
 return m}
// kaynak piksel kutusu -> kırpılmış sayfa oranı
export const bx=(k,x0,x1,y0,y1,p=0)=>{const c=M[k].crop,w=c[2]-c[0],h=c[3]-c[1];return[(x0-p-c[0])/w,(y0-p*.6-c[1])/h,(x1+p-c[0])/w,(y1+p*.6-c[1])/h]};
export const fr=(k,x0,x1,y0,y1,p=5)=>{const s=M[k].src;return bx(k,x0*s[0],x1*s[0],y0*s[1],y1*s[1],p)};
export const flat=(fs,un={},o={})=>new T.ShaderMaterial({vertexShader:VS,fragmentShader:N+LG+'varying vec2 vUv;varying vec3 vP,vN;varying float vD;'+fs,uniforms:{...L,...F,...un},side:T.DoubleSide,...o});
export const deskM=()=>flat(`uniform sampler2D tD;uniform float uFd,uDof;void main(){vec2 p=vP.xy*.36;float g=texture2D(tD,p+.3).r;float b=texture2D(tD,p+.3,5.).r;g=mix(g,b,clamp((abs(vD-uFd)-.05)*uDof,0.,1.));float l=lit(vP,vec3(0,0,1));gl_FragColor=vec4(vec3(.93,.98,1.05)*g*l*1.25,1.);}`,{tD:{value:TX.desk}});
const edgeM=()=>flat(`uniform vec3 uCol;uniform float uS;void main(){float s=.62+.5*vn(vec2(vP.z*1500.,vP.x*2.+vP.y*2.))*uS+.12*vn(vec2(vP.z*420.,(vP.x+vP.y)*6.));gl_FragColor=vec4(uCol*s*lit(vP,vN),1.);}`,{uCol:{value:new T.Color(.62,.63,.64)},uS:{value:1}});
const clothM=(v=.09)=>flat(`uniform float uV;void main(){float g=uV*(.75+.5*fb(vP.xy*240.));gl_FragColor=vec4(vec3(.95,1.,1.06)*g*lit(vP,vN)*1.3,1.);}`,{uV:{value:v}});
export function shadow(w,h,so=.09,al=.8){const m=new T.Mesh(new T.PlaneGeometry(w+so*4,h+so*4),new T.ShaderMaterial({transparent:true,depthWrite:false,vertexShader:VS,fragmentShader:`varying vec2 vUv;uniform vec4 q;uniform float al;void main(){vec2 p=abs((vUv-.5)*(q.xy+q.z*4.))-q.xy*.5+q.z*.3;float d=length(max(p,0.));gl_FragColor=vec4(0.,0.,0.,al*exp(-d*d/(q.z*q.z)*2.2));}`,uniforms:{q:{value:new T.Vector4(w,h,so,0)},al:{value:al}}}));m.position.z=.002;m.renderOrder=1;return m}
const box=(w,h,d,m)=>new T.Mesh(new T.BoxGeometry(w,h,d),m);
// kıvrık sayfa: açı 0 sağda düz, PI solda düz
const NS=40;
export function leaf(w,h,front,back){const g=new T.PlaneGeometry(w,h,NS,1),o=new T.Group(),a=new T.Mesh(g,front);o.add(a);front.side=T.FrontSide;if(back){back.side=T.BackSide;back.uniforms.uMir.value=1;o.add(new T.Mesh(g,back))}
 o.bend=(th,curl,z0=0,prof)=>{const p=g.attributes.position,u=g.attributes.uv;let x=0,z=z0,ds=w/NS;const X=[],Z=[];for(let i=0;i<=NS;i++){X.push(x);Z.push(z);const s=(i+.5)/NS,ph=th+curl*Math.sin(th)*(s-.35)*2.;x+=ds*Math.cos(ph);z+=ds*Math.sin(ph)}
  for(let i=0;i<=NS;i++){let zz=Z[i];if(prof){const s=i/NS,q=Math.abs(Math.cos(th));zz=Z[i]+prof(s)*q}for(let j=0;j<2;j++){const k=j*(NS+1)+i;p.setXYZ(k,X[i],(j?-.5:.5)*h,zz)}}p.needsUpdate=true;g.computeVertexNormals();g.boundingSphere=null};
 o.traverse(m=>m.frustumCulled=false);o.bend(0,0);return o}
export const prof=(T0)=>s=>T0*(1-Math.exp(-s*9))*(1-.16*s*s)+.012;
// açık kitap; sayfalar kavisli
export function book(w,h,Tl,Tr,left,right){const g=new T.Group();const mk=(m,TT,sg)=>{const gm=new T.PlaneGeometry(w,h,NS,1),p=gm.attributes.position,f=prof(TT);for(let k=0;k<p.count;k++){const i=k%(NS+1),s=sg>0?i/NS:1-i/NS;p.setXYZ(k,sg*s*w,p.getY(k),f(s))}gm.computeVertexNormals();const q=new T.Mesh(gm,m);g.add(q);
   for(const y of[-h/2,h/2]){const v=[],id=[];for(let i=0;i<=NS;i++){const s=i/NS;v.push(sg*s*w,y,f(s),sg*s*w,y,0);if(i<NS){const a=i*2;id.push(a,a+1,a+2,a+1,a+3,a+2)}}const e=new T.BufferGeometry();e.setAttribute('position',new T.Float32BufferAttribute(v,3));e.setAttribute('uv',new T.Float32BufferAttribute(new Array(v.length/3*2).fill(0),2));e.setAttribute('normal',new T.Float32BufferAttribute(v.map((_,i)=>i%3==1?Math.sign(y):0),3));e.setIndex(id);g.add(new T.Mesh(e,edgeM()))}
   const o=box(.001,h,f(1),edgeM());o.position.set(sg*w,0,f(1)/2);g.add(o);return q};
 g.R=mk(right,Tr,1);g.L=mk(left,Tl,-1);const c=box(w*2+.05,h+.05,.014,clothM());c.position.z=-.007;g.add(c);g.add(shadow(w*2+.05,h+.05,.1,.9));g.children[g.children.length-1].position.set(.03,-.04,-.0125);g.w=w;g.h=h;g.pr=prof(Tr);g.pl=prof(Tl);
 g.pt=(sd,u,v)=>{const s=sd>0?u:1-u;return new T.Vector3(sd*s*w,(.5-v)*h,(sd>0?g.pr:g.pl)(s))};g.position.z=.014;return g}
// kapalı ciltli kitap; kapağı menteşeden açılır
export function hard(w,h,Tk,top,cover){const g=new T.Group();const b=box(w-.012,h-.02,Tk,edgeM());b.position.set(-.004,0,Tk/2+.006);g.add(b);const bk=box(w,h,.008,clothM(.12));bk.position.z=.004;g.add(bk);
 const pl=new T.Mesh(new T.PlaneGeometry(w-.012,h-.02),top);pl.position.set(-.004,0,Tk+.0068);g.add(pl);const inn=page(null);const cv=leaf(w,h,cover,inn);cv.position.set(-w/2,0,Tk+.0085);g.add(cv);g.cv=cv;g.add(shadow(w,h,.09,.9));g.children[g.children.length-1].position.set(.025,-.035,.001);g.Tk=Tk;g.pg=pl;g.pt=(u,v)=>new T.Vector3((u-.5)*(w-.012)-.004,(.5-v)*(h-.02),Tk+.007);return g}
export function card(w,h,m,Tk=.004){const g=new T.Group();const b=box(w,h,Tk,edgeM());b.position.z=Tk/2;g.add(b);const p=new T.Mesh(new T.PlaneGeometry(w,h),m);p.position.z=Tk+.0006;g.add(p);const s=shadow(w,h,.05,.85);s.position.set(.012,-.018,.001);g.add(s);g.sh=s;g.pt=(u,v)=>new T.Vector3((u-.5)*w,(.5-v)*h,Tk+.001);return g}
// adam: siyah beyaz, yalnızca armalar renklenir
export function man(nm='man',hx=-.08,hy=.20){const g=new T.Group(),w=1.752,h=2.336;const u={tM:{value:TX[nm]},tK:{value:TX[nm+'_mask']},tB:{value:TX[nm+'_bg']},uC:{value:new T.Vector3()},uG:{value:new T.Vector3()},uS:{value:new T.Vector4(0,0,1,1)},uDim:{value:0}};
 const light=`float sp(vec2 p){float d=length((p-uS.xy)*vec2(1.,.9))/uS.z;return mix(.20,1.,exp(-d*d));}`;
 const b=new T.Mesh(new T.PlaneGeometry(w*3,h*1.75),flat(`uniform sampler2D tB;uniform vec4 uS;void main(){vec2 q=(vUv-.5)*vec2(1.7,1.36)+.5;q.x=1.-abs(1.-abs(q.x));q.x=clamp(q.x,.002,.998);q.y=clamp(q.y,.002,.998);float g=texture2D(tB,q,2.).r;g=pow(g,1.35)*.60*(.62+.38*smoothstep(1.,.2,vUv.y));g*=.78+.35*fb(vUv*vec2(3.,2.2));gl_FragColor=vec4(vec3(.96,1.,1.05)*g*uS.w,1.);}`,u));b.position.set(0,0,-.42);g.add(b);
 const gm=new T.PlaneGeometry(w,h,60,80),p=gm.attributes.position;for(let i=0;i<p.count;i++){const X=p.getX(i),Y=p.getY(i);const hd=Math.exp(-(((X-hx)/.30)**2)-(((Y-hy)/.42)**2)),bd=Math.exp(-((X/.75)**4))*ss(.0,-.4,Y);p.setZ(i,.035*hd+.03*bd)}
 const q=new T.Mesh(gm,flat(`uniform sampler2D tM,tK;uniform vec3 uC,uG;uniform vec4 uS;${light}void main(){vec4 s=texture2D(tM,vUv);vec4 d=texture2D(tM,vUv,2.2);vec3 k=texture2D(tK,vUv).rgb;float g=dot(s.rgb,vec3(.299,.587,.114));g+=(g-dot(d.rgb,vec3(.299,.587,.114)))*.55;g=clamp((g-.045)/.86,0.,1.);g=pow(g,1.12);
  vec3 b=vec3(.97,1.,1.03)*g*sp(vP.xy);vec3 c=s.rgb+(s.rgb-d.rgb)*.5;float y=dot(c,vec3(.3,.59,.11));c=max(mix(vec3(y),c,1.42),0.)*1.12;float n=fb(vUv*vec2(26.,34.));
  vec3 a=smoothstep(0.,.35,uC*1.4-n*.4)*k;float A=max(a.r,max(a.g,a.b));float gg=dot(k*uG,vec3(1.));b=mix(b,c*(.55+.45*sp(vP.xy)),A);b+=c*gg*.20;
  float al=mix(s.a,texture2D(tM,vUv,2.).a,.6);al=smoothstep(.12,.95,al);b=mix(b+vec3(.05,.055,.06)*(1.-al)*2.,b,al);gl_FragColor=vec4(b*uS.w,al);}`,u,{transparent:true,depthWrite:false}));q.position.z=0;q.renderOrder=nm=='man'?3:2;g.add(q);g.u=u;g.px=(x,y)=>{const X=(x-876)/1000,Y=(1168-y)/1000;const hd=Math.exp(-(((X-hx)/.30)**2)-(((Y-hy)/.42)**2)),bd=Math.exp(-((X/.75)**4))*ss(.0,-.4,Y);return g.localToWorld(new T.Vector3(X,Y,.035*hd+.03*bd))};return g}
// dokuma şeritler, ışık yalayarak geçer
export function litze(){const u={tA:{value:TX.litze},tN:{value:TX.litze_n},uLp:{value:new T.Vector3(0,0,.5)},uI:{value:1},uB:{value:0}};
 const m=new T.Mesh(new T.PlaneGeometry(2.4,1.2),new T.ShaderMaterial({vertexShader:VS,fragmentShader:N+`uniform sampler2D tA,tN;uniform vec3 uLp;uniform float uI,uB,uFd,uDof;varying vec2 vUv;varying vec3 vP,vN;varying float vD;void main(){float bl=clamp((abs(vD-uFd)-.03)*uDof,0.,1.)*4.5+uB;vec3 a=pow(texture2D(tA,vUv,bl).rgb,vec3(2.2));vec3 n=normalize(texture2D(tN,vUv,bl).rgb*2.-1.);
  vec3 Lv=uLp-vP;float d=length(Lv);Lv/=d;vec3 V=normalize(cameraPosition-vP);vec3 Hh=normalize(Lv+V);float df=max(dot(n,Lv),0.);float me=smoothstep(.10,.25,a.r);float sp=pow(max(dot(n,Hh),0.),mix(9.,34.,me))*mix(.02,1.15,me);
  float at=1./(1.+d*d*5.);float e=smoothstep(0.,.06,vUv.x)*smoothstep(1.,.9,vUv.x)*smoothstep(0.,.1,vUv.y)*smoothstep(1.,.9,vUv.y);
  vec3 c=a*(.05+df*2.6*at)*vec3(1.,.985,.96)+vec3(.93,.97,1.)*sp*at*1.5;c=c*uI*e;c=c/(1.+c*.35);gl_FragColor=vec4(pow(c,vec3(1./2.2)),1.);}`,uniforms:{...u,...F}}));const g=new T.Group();g.add(m);g.u=u;return g}
export function pencil(){const g=new T.Group(),m=flat(`void main(){float a=.5+.5*vn(vec2(vUv.x*6.,1.));gl_FragColor=vec4(vec3(.10,.19,.34)*a*min(lit(vP,vN),1.)*2.2+pow(max(vN.z*.9+vN.y*.3,0.),24.)*.05,1.);}`),wd=flat(`void main(){gl_FragColor=vec4(mix(vec3(.08,.15,.32),vec3(.62,.60,.57),step(.0,vUv.y*-1.+.72))*lit(vP,vN),1.);}`);
 const c=new T.Mesh(new T.CylinderGeometry(.02,.02,1.1,6),m);c.position.y=.63;g.add(c);const k=new T.Mesh(new T.CylinderGeometry(.02,.0015,.08,18),wd);k.position.y=.04;g.add(k);return g}
// --- son işlem
const rt=new T.WebGLRenderTarget(W,H,{samples:4,type:T.HalfFloatType}),b0=new T.WebGLRenderTarget(480,270,{type:T.HalfFloatType}),b1=new T.WebGLRenderTarget(480,270,{type:T.HalfFloatType});
const qs=new T.Scene(),qc=new T.OrthographicCamera(-1,1,1,-1,0,1),qm=new T.Mesh(new T.PlaneGeometry(2,2));qs.add(qm);
const QV='varying vec2 v;void main(){v=uv;gl_Position=vec4(position.xy,0.,1.);}';
const mk=(f,u)=>new T.ShaderMaterial({vertexShader:QV,fragmentShader:'varying vec2 v;'+f,uniforms:u,depthTest:false});
const br=mk('uniform sampler2D t;void main(){vec3 c=vec3(0.);for(int i=0;i<4;i++)c+=texture2D(t,v+vec2(float(i/2)-.5,mod(float(i),2.)-.5)*vec2(2./1920.,2./1080.)*1.).rgb*.25;float l=max(c.r,max(c.g,c.b));gl_FragColor=vec4(c*smoothstep(.62,1.05,l),1.);}',{t:{value:rt.texture}});
const bb=mk('uniform sampler2D t;uniform vec2 d;void main(){vec3 c=vec3(0.);float s=0.;for(int i=-9;i<=9;i++){float w=exp(-float(i*i)/32.);c+=texture2D(t,v+d*float(i)).rgb*w;s+=w;}gl_FragColor=vec4(c/s,1.);}',{t:{value:null},d:{value:new T.Vector2()}});
export const PO={t:{value:0},wh:{value:new T.Vector2()},fl:{value:0},fade:{value:1},shaft:{value:.5},vig:{value:1},bloom:{value:.55},soft:{value:0}};
const fin=mk(N+`uniform sampler2D tS,tB;uniform float t,fl,fade,shaft,vig,bloom,soft;uniform vec2 wh;
void main(){vec2 p=v+vec2(sin(t*2.3)*.0004,sin(t*3.1+1.)*.0005);vec3 c=vec3(0.);float W2=dot(wh,wh);
 if(W2>1e-7){for(int i=0;i<18;i++){float k=(float(i)+h21(v*900.)*.8)/18.-.5;c+=texture2D(tS,clamp(p+wh*k,.001,.999)).rgb/18.;}}
 else if(soft>.0){for(int i=0;i<20;i++){float a=float(i)*2.39996,r=sqrt(float(i)+.5)/4.5*soft*.012;c+=texture2D(tS,p+vec2(cos(a)*r*.5625,sin(a)*r)).rgb/20.;}}
 else{vec2 o=(v-.5)*dot(v-.5,v-.5)*.0022;c=vec3(texture2D(tS,p+o).r,texture2D(tS,p).g,texture2D(tS,p-o).b);float gy=dot(c,vec3(.33));vec3 q=texture2D(tS,p).rgb;float st=max(q.r,max(q.g,q.b))-min(q.r,min(q.g,q.b));c=mix(q,c,.35);}
 c+=texture2D(tB,p).rgb*bloom;
 vec2 a=v-vec2(-.05,1.12);float an=atan(a.y,a.x);float sh=exp(-pow((an+.62)/.20,2.))*exp(-length(a)*1.1)*(.7+.5*fb(vec2(an*9.,t*.07)+v*1.5));c+=vec3(.62,.72,.86)*sh*.20*shaft;
 vec2 q=(v-.5)*vec2(1.12,1.);c*=1.-vig*smoothstep(.30,.86,length(q))*.72;
 c*=1.+.018*(vn(vec2(t*9.,1.))-.5)*2.;c+=fl*vec3(.86,.94,1.);
 c=mix(c,.70+.30*(1.-exp(-(c-.70)/.30)),step(.70,c));
 float g=h21(floor(v*vec2(1280.,720.))+fract(t*7.13)*vec2(91.,57.))-.5;float l=dot(c,vec3(.33));c+=g*.030*(1.-l*.6);c=max(c,0.)*.985+vec3(.010,.012,.015);
 gl_FragColor=vec4(c*fade,1.);}`,{tS:{value:rt.texture},tB:{value:b0.texture},...PO});
export function draw(sc,cam){R.setRenderTarget(rt);R.clear();R.render(sc,cam);const q=(m,o)=>{qm.material=m;R.setRenderTarget(o);R.render(qs,qc)};q(br,b0);bb.uniforms.t.value=b0.texture;bb.uniforms.d.value.set(1/480,0);q(bb,b1);bb.uniforms.t.value=b1.texture;bb.uniforms.d.value.set(0,1/270);q(bb,b0);q(fin,null)}
