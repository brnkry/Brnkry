// node render3d.mjs V3D KOD IMG  still 1.0,2.5 | seg A B out.mp4   (kare numaraları, 25 fps)
import {createRequire} from 'module';import http from 'http';import fs from 'fs';import path from 'path';import {spawn} from 'child_process';
const require=createRequire(import.meta.url);const {chromium}=require('playwright');
const[,,V,KOD,IMG,mode,a,b,o]=process.argv;
const html=`<body style="margin:0"><canvas id=o></canvas><script type=importmap>{"imports":{"three":"/node_modules/three/build/three.module.js"}}</script><script type=module>import('/kod/${process.env.TEIL||'teil1_3d'}.js').then(m=>{window.F=async(t,q)=>{if(m.pre)await m.pre(t);m.frame(t);return document.getElementById('o').toDataURL('image/jpeg',q).slice(23)};window.ok=1}).catch(e=>{console.log('HATA '+e.stack);window.ok=2})</script>`;
const sv=http.createServer((q,r)=>{const u=q.url.split('?')[0];if(u=='/'){r.setHeader('content-type','text/html;charset=utf-8');return r.end(html)}const f=u.startsWith('/kod/')?path.join(KOD,path.basename(u)):u.startsWith('/img/')?path.join(IMG,path.basename(u)):path.join(V,path.normalize(u));try{r.setHeader('content-type',/js$/.test(f)?'text/javascript;charset=utf-8':/json$/.test(f)?'application/json':/png$/.test(f)?'image/png':'application/octet-stream');r.end(fs.readFileSync(f))}catch{r.statusCode=404;r.end()}}).listen(0);
const br=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--force-color-profile=srgb']});const p=await br.newPage();
p.on('console',m=>{if(!/GPU stall|too many/.test(m.text()))console.log(m.text().slice(0,900))});p.on('pageerror',e=>console.log('PE',e.message));
await p.goto(`http://localhost:${sv.address().port}/`);await p.waitForFunction('window.ok',null,{timeout:90000});
const t0=Date.now();
if(mode=='still'){let n=0;for(const t of a.split(',')){fs.writeFileSync(`${b}/s_${(+t).toFixed(2).padStart(6,'0')}.jpg`,Buffer.from(await p.evaluate(`F(${t},.93)`),'base64'));n++}console.log('kare/s',(n/((Date.now()-t0)/1000)).toFixed(2))}
else{const ff=spawn('ffmpeg',['-v','error','-y','-f','image2pipe','-c:v','mjpeg','-r','25','-i','-','-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-preset','fast','-crf','17','-threads','1','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o],{stdio:['pipe','inherit','inherit']});
 for(let i=+a;i<+b;i++){const d=Buffer.from(await p.evaluate(`F(${i/25},.96)`),'base64');if(!ff.stdin.write(d))await new Promise(r=>ff.stdin.once('drain',r));if((i-a)%50==0)fs.writeFileSync(o+'.log',`${i-a}/${b-a} ${((Date.now()-t0)/1000).toFixed(0)}s`)}
 ff.stdin.end();await new Promise(r=>ff.on('close',r));fs.writeFileSync(o+'.log','BITTI')}
await br.close();sv.close();
