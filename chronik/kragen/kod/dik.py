#!/usr/bin/env python3
# 9:16 sürümü: python3 dik.py KOD CIKTI -> 16:9 sahne kodunu 1080x1920'ye uyarlar (kaynak dosyalar değişmez).
# Sahne başına kamera: dik_kamera.json {"teilN": [[başlangıç, [[t, zoom, dx, dy], ...]], ...]}
import re,sys,os,glob,shutil
K,O=sys.argv[1:3];os.makedirs(O,exist_ok=True)
def rep(s,a,b,n=1,f=''):
    assert s.count(a)>=n,(f,a[:80]);return s.replace(a,b)
sys.path.insert(0,K);sys.dont_write_bytecode=True
from dik_ek import EK,ozel
HBV=1500
T2OLD="function T2(s,x,y,o={}){const q=txt("
T2NEW="""function T2(s,x,y,o={}){{const z=o.sz||30,g=X.getTransform(),fr=Math.abs(g.e)<30,q0=txt(s,z,o.wt||600,o.sp??.12,o.col),mx=o.al=='c'||!fr?W-90:o.al=='r'?W-90:Math.max(420,W-50-x);
 if(!o.nf&&q0.w>mx){const k=mx/q0.w,ws=s.split(' ');if(k>=.72||ws.length<2)return T2(s,x,y,{...o,sz:Math.floor(z*k),nf:1});let b=null;for(let i=1;i<ws.length;i++){const l=[ws.slice(0,i).join(' '),ws.slice(i).join(' ')],m=Math.max(...l.map(v=>txt(v,z,o.wt||600,o.sp??.12,o.col).w));if(!b||m<b.m)b={l,m}}
  const z2=Math.floor(z*Math.min(1,mx/b.m)),n={...o,sz:z2,nf:1};const A=T2(b.l[0],x,y-z2*1.16,n),B=T2(b.l[1],x,y,n);return{...B,w:Math.max(A.w,B.w)}}
 if(fr&&!o.nc){const l=x-(o.al=='c'?q0.w/2:o.al=='r'?q0.w:0);if(l<45)x+=45-l;else if(l+q0.w>W-45)x-=l+q0.w-W+45}}
 const q=txt("""
FOOT="const foot=(a,h=420,k=.72)=>{const y0=YB-h,g=X.createLinearGradient(0,y0,0,H),e=h/(H-y0);g.addColorStop(0,'rgba(2,4,8,0)');g.addColorStop(e*.75,`rgba(2,4,8,${k*.8})`);g.addColorStop(1,`rgba(2,4,8,${Math.min(.96,k+.08)})`);X.save();X.globalAlpha=a;X.fillStyle=g;X.fillRect(0,y0,W,H-y0);X.restore()};"
DIK="""
// 9:16: sahne kamerasını dikey kadraja taşır
const DK=(await (await fetch('/kod/dik_kamera.json')).json())[NM]||[];
const alt=()=>{const g=X.createLinearGradient(0,H*.84,0,H*.96);g.addColorStop(0,'rgba(3,5,8,0)');g.addColorStop(1,'rgba(3,5,8,.97)');X.save();X.fillStyle=g;X.fillRect(0,H*.84,W,H*.16);X.restore()};
// kayıt: [başlangıç, anahtarlar, {box, cap, abs}]  bağıl anahtar: [t, zoom, dx, dy, yatırma]  mutlak: [t, x, y, yükseklik]
export function dik(SH){console.log('SHL '+SH.map(s=>s.a.toFixed(2)+(s.kz?'k':s.s.box?'f':'')).join(' '));for(const s of SH){if(s.dk)continue;s.dk=1;const e=DK.filter(d=>Math.abs(d[0]-s.a)<.06)[0]||[],o=e[2]||{};if(!e[1]&&s.kz)continue;const q=e[1]||[[0,1.75,0,0]],bx=o.box||(o.abs?null:s.s.box),g=s.cam;
 if(o.duo){const v=s.ov;s.ov=(t,c)=>{alt();v(t,c)}}
 s.cam=t=>{const k=g(t).slice(),v=q.length>1?K(t,q):q[0].slice(1),h=k[3],rl=v[3]||0;
  if(o.abs){k[0]=v[0]+sh(t,.9,1)*v[2]*.003;k[1]=v[1]+sh(t,.8,3)*v[2]*.003;k[3]=v[2];k[4]*=.7;k[5]*=.6;return k}
  k[3]=h*v[0];k[0]+=(v[1]||0)*h;k[1]+=(v[2]||0)*h;k[6]=(k[6]||0)+rl;
  const c=(x,a,b)=>a>b?(a+b)/2:Math.max(a,Math.min(b,x));
  if(rl){const b=bx||[-1.2,1.2,-.6,.6],R=(b[3]-b[2])*.92*16/9;k[3]=Math.min(k[3],o.cap||Math.min(R,(b[1]-b[0])*.9));const hx=k[3]*.5*1.04,hy=k[3]*.5*9/16;if(!o.free){k[0]=c(k[0],b[0]+hx,b[1]-hx);k[1]=c(k[1],b[2]+hy,b[3]-hy)}k[4]*=.45;k[5]*=.45}
  else if(bx){k[3]=Math.min(k[3],(bx[3]-bx[2])*.90,(bx[1]-bx[0])*.92*16/9);const hx=k[3]*.5*9/16*1.04,hy=k[3]*.5*1.07;k[0]=c(k[0],bx[0]+hx,bx[1]-hx);k[1]=c(k[1],bx[2]+hy,bx[3]-hy);k[4]*=.5;k[5]*=.35}
  else if(o.cap)k[3]=Math.min(k[3],o.cap);return k}}}
"""
for f in glob.glob(K+'/*.js'):
    n=os.path.basename(f);s=open(f,encoding='utf8').read()
    if n=='motor3d.js':
        s=rep(s,'W=1920,H=1080','W=1080,H=1920')
        s=s.replace('(480,270,','(270,480,');s=rep(s,'vec2(2./1920.,2./1080.)','vec2(2./1080.,2./1920.)')
        s=rep(s,'set(1/480,0)','set(1/270,0)');s=rep(s,'set(0,1/270)','set(0,1/480)')
        s=rep(s,'vec2(1280.,720.)','vec2(720.,1280.)');s=rep(s,'cos(a)*r*.5625,sin(a)*r','cos(a)*r,sin(a)*r*.5625')
        s=rep(s,'(v-.5)*vec2(1.12,1.)','(v-.5)*vec2(1.,1.06)')
    elif n=='kesit.js':
        s=rep(s,'mx=(1-h)*.5*16/9*.96','mx=(16/9-h*9/16)*.5*.97')
        s=rep(s,"hand([cl((cu-.5)*16/9*w,mx)","hand([cl(((o.dx?lerp(o.dx[0],o.dx[1],w):cu)-.5)*16/9,mx)")
        s=rep(s,'q={a,b,s,cam','q={a,b,s,kz:1,cam')
        s=rep(s,'const CL=[]',"const KX=(await (await fetch('/kod/dik_kamera.json')).json()).kesit||{};\nconst CL=[]")
        s=rep(s,'export function kesit(SH,a,b,nm,o={}){','export function kesit(SH,a,b,nm,o={}){if(KX[nm])o={...o,...KX[nm]};')
    elif n=='ortak.js' or re.match(r'teil\d_3d',n):
        s=s.replace('const foot=(a,h=420,k=.72)','const footX=(a,h=420,k=.72)')
        s=re.sub(r"const footX=.*?X\.restore\(\)\};",lambda m:FOOT,s,flags=re.S)
        s=s.replace("X.createLinearGradient(0,H-330,0,H)","X.createLinearGradient(0,YB-330,0,H)").replace("X.fillRect(0,H-330,W,330)","X.fillRect(0,YB-330,W,H-YB+330)")
        s=s.replace("X.createLinearGradient(0,H-420,0,H)","X.createLinearGradient(0,YB-420,0,H)").replace("X.fillRect(0,H-420,W,420)","X.fillRect(0,YB-420,W,H-YB+420)")
        s=re.sub(r'(?<![\w.])H-(\d)',r'YB-\1',s)
        if T2OLD in s:s=s.replace(T2OLD,T2NEW)
        s=re.sub(r"(h=w/p\.asp,A=card\(w,h,p,\.006\);s\.add\(A\);)",r"\1s.box=[-w/2,w/2,-h/2,h/2];",s).replace("s.add(A);return{s,A,p}})();","s.add(A);s.box=[-.785,.785,-.5,.5];return{s,A,p}})();")
        s=s.replace("const lamp=(x,y,r,p,amb=.16)=>{","const lamp=(x,y,r,p,amb=.16)=>{if(p<.8){p=Math.min(1.25,p*1.95);amb=Math.max(amb,.28);r*=1.15}")
        # dalış geçişi: resim ve filmde kadraj kenardan taşmasın
        s=s.replace("k[3]*=f(t)[0];return k}","k[3]*=f(t)[0];const b=q.kz?[-8/9,8/9,-.5,.5]:q.s.box;if(b&&!(Math.abs(k[6]||0)>45)&&!q.bk){k[3]=Math.min(k[3],(b[3]-b[2])*.955,Math.max((b[1]-b[0])*.955*16/9,.1));const hy=k[3]*.52,hx=k[3]*.5*9/16*1.02,c=(x,a,b)=>a>b?(a+b)/2:Math.max(a,Math.min(b,x));k[0]=c(k[0],b[0]+hx,b[1]-hx);k[1]=c(k[1],b[2]+hy,b[3]-hy)}return k}")
        # etiketler: kısa çizgi, yazı kadrajda kalır
        s=s.replace("const[x,y]=P2(v,c),al=1-ss(b-.25,b,t),x1=x+dx,y1=y+dy,q=txt(s,o.sz||44,700,.1),sg=dx<0?-1:1,",
          "const[x,y]=P2(v,c),al=1-ss(b-.25,b,t),q=txt(s,o.sz||44,700,.1);let sg=dx<0?-1:1;dx*=.6;let x1=x+dx;if(sg>0)x1=Math.min(x1,W-75-q.w);else x1=Math.max(x1,75+q.w);dx=x1-x;const y1=y+dy,")
        s=s.replace("x1=x+dx,y1=y+dy,g=dx<0?-1:1,L1=Math.hypot(dx,dy)","g=dx<0?-1:1,x1=g>0?Math.min(x+dx*.6,W-60-L2):Math.max(Math.min(x+dx*.6,W-55),60+L2),y1=y+dy,L1=(dx=x1-x,Math.hypot(dx,dy))")
        # bölüm etiketi arayüzün altına iner
        i="const top='const YB=%d;\\n';"
        hb='const YB=%d;\n'%HBV
        if n=='ortak.js':
            s=rep(s,"const kapitel=(n,s)=>t=>{const a=1-ss(4.5,4.9,t),x=120;if(a<=0)return;","const kapitel=(n,s)=>t=>{const a=1-ss(4.5,4.9,t),x=70;if(a<=0)return;X.save();X.translate(0,190);")
            s=rep(s,"T2(s,x+112,170,{sz:62,wt:700,sp:.07,p:up(t,.8,.7),a})};","T2(s,x+112,170,{sz:62,wt:700,sp:.07,p:up(t,.8,.7),a});X.restore()};")
            s=rep(s,"X.fillRect(0,0,1000,900);X.restore();T2(String(n)","X.fillRect(0,-190,W,1000);X.restore();T2(String(n)")
            s=rep(s,"function film(SH,dal,kap){","function film(SH,dal,kap){dik(SH);")
            s=re.sub(r"(from './motor3d.js';\n)",lambda m:m[1]+hb+"const NM=window.TEILN;"+DIK,s,count=1)
        else:
            j=s.index('./motor3d.js');j=s.index('\n',j)+1
            s=s[:j]+hb+s[j:]
            if n[:5]in('teil1','teil2'):
                if n[:5]=='teil1':s=s[:j]+"import {dik} from './ortak.js';\n"+s[j:]
                else:s=rep(s,"foot,kademe}=await","foot,kademe,dik}=await")
                m=re.search(r"\nfor\(const p of\[(2\.95|10\.82),",s);s=s[:m.start()]+"\ndik(SH);"+s[m.start():]
            if n[:5]=='teil2':
                s=rep(s,"x=120;if(a<=0)return;const g=X.createRadial","x=70;if(a<=0)return;X.save();X.translate(0,190);const g=X.createRadial")
                s=rep(s,"T2('DIE GARDE',x+112,170,{sz:62,wt:700,sp:.07,p:up(t,.8,.7),a})}","T2('DIE GARDE',x+112,170,{sz:62,wt:700,sp:.07,p:up(t,.8,.7),a});X.restore()}")
                s=rep(s,"X.fillRect(0,0,1000,900)","X.fillRect(0,-190,W,1000)")
            if n[:5]=='teil1':
                s=rep(s,"ov(t){const a=1-ss(36.1,36.5,t),x=120;","ov(t){const a=1-ss(36.1,36.5,t),x=70;X.save();X.translate(0,190);")
                s=rep(s,"T2('ZWEI BÜCHER',x+112,170,{sz:62,wt:700,sp:.07,p:up(t,33.3,.7),a})}","T2('ZWEI BÜCHER',x+112,170,{sz:62,wt:700,sp:.07,p:up(t,33.3,.7),a});X.restore()}")
                s=rep(s,"X.fillRect(0,0,1000,900)","X.fillRect(0,-190,W,1000)")
        if n=='ortak.js':s=rep(s,'export{out,','export{dik,out,') if False else s
    for a,b,c in EK:
        if a==n:s=rep(s,b,c,1,n)
    s=ozel(n,s)
    open(f'{O}/{n}','w',encoding='utf8').write(s)
r=open(K+'/render3d.mjs',encoding='utf8').read()
r=rep(r,'<script type=module>import(',"<script>window.TEILN='${(process.env.TEIL||'teil1_3d').slice(0,5)}'</script><script type=module>import(")
open(O+'/render3d.mjs','w',encoding='utf8').write(r)
shutil.copy(K+'/dik_kamera.json',O)
