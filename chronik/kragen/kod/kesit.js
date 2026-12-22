// Gerçek film kesitleri: SH listesine araya girer, aynı masa / ışık / geçiş / yazı katmanını kullanır
import {T,ss,io,lerp,up,PO,flat,card} from './motor3d.js';
import {hand,lamp,mkS,desk} from './ortak.js';
const CL=[],IM={};
const ix=(c,n)=>Math.max(0,Math.min(c.n-1,Math.round((n-c.n0)*25)+6));
// a,b: sahne zamanı. o.n0: film zamanı (Teil 1), o.f: kare sayısı, o.k: [h0,h1,u,v] kamera (odak u,v), o.ov, o.g: parlaklık
export function kesit(SH,a,b,nm,o={}){
 const x=new T.Texture();x.colorSpace=T.NoColorSpace;x.generateMipmaps=true;x.minFilter=T.LinearMipmapLinearFilter;x.anisotropy=4;
 const u={tI:{value:x},uG:{value:o.g||1}},s=mkS();desk(s);
 const A=card(16/9,1,flat(`uniform sampler2D tI;uniform float uG;void main(){float g=texture2D(tI,vUv).r;gl_FragColor=vec4(vec3(.95,1.,1.055)*g*uG*lit(vP,vec3(0,0,1)),1.);}`,u),.006);s.add(A);
 const c={a:o.n0??a,b:(o.n0??a)+b-a,n0:o.n0??a,n:o.f,nm};CL.push(c);let last='';
 const [h0,h1,cu,cv]=o.k||[.955,.875,.5,.5],q={a,b,s,cam(t){const k=ss(a-.2,b+.2,t)*.5+up(t,a-.2,b-a+.4)*.5,h=lerp(h0,h1,k),mx=(1-h)*.5*16/9*.96,my=(1-h)*.5*.96,w=ss(0,1,k);const cl=(v,m)=>Math.max(-m,Math.min(m,v));return hand([cl((cu-.5)*16/9*w,mx),cl((.5-cv)*w,my),.007,h,0,0,0],t,.5)},
  up(t){const i=ix(c,PO.t.value),key=nm+'/'+String(i).padStart(3,'0');if(key!=last&&IM[key]){x.image=IM[key];x.needsUpdate=true;last=key}lamp((cu-.5)*.5,(.5-cv)*.3,1.75,.80,.14);PO.shaft.value=.35;PO.bloom.value=.35;if(o.up)o.up(t)},ov:o.ov||(()=>{})};
 for(const p of SH.slice()){if(p.b<=a+1e-4||p.a>=b-1e-4)continue;if(p.a>=a-1e-4&&p.b<=b+1e-4)SH.splice(SH.indexOf(p),1);else if(p.a<a-1e-4&&p.b>b+1e-4){SH.push({...p,a:b});p.b=a}else if(p.a<a-1e-4)p.b=a;else p.a=b}
 SH.push(q);SH.sort((m,n)=>m.a-n.a);return q}
export async function pre(n){for(const c of CL){if(n<c.a-.4||n>c.b+.4)continue;const k=c.nm+'/'+String(ix(c,n)).padStart(3,'0');if(!IM[k]){const im=new Image();im.src='/a/clip/'+k+'.jpg';await im.decode();IM[k]=im;const z=Object.keys(IM);if(z.length>6)delete IM[z[0]]}}}
