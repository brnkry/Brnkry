// node render.js OUT t1,t2,...      stills      |  node render.js OUT all N I   every N-th frame starting at I (24 fps)
const {chromium}=require('playwright'),http=require('http'),fs=require('fs'),path=require('path');
(async()=>{const [out,what,n,i0]=process.argv.slice(2);fs.mkdirSync(out,{recursive:true});
const mt={'.js':'text/javascript','.html':'text/html','.json':'application/json','.png':'image/png','.woff2':'font/woff2'};
const srv=http.createServer((q,r)=>{const u=decodeURIComponent(q.url.split('?')[0]),f=u.startsWith('/data/')?path.join(process.env.DATA,u.slice(6)):path.join(__dirname,u);fs.readFile(f,(e,d)=>{if(e){r.writeHead(404);return r.end()}r.writeHead(200,{'content-type':mt[path.extname(f)]||'application/octet-stream'});r.end(d)})});await new Promise(k=>srv.listen(0,'127.0.0.1',k));
const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});const p=await b.newPage({viewport:{width:1920,height:1080}});p.setDefaultTimeout(0);
p.on('console',m=>{if(m.type()=='error'||m.type()=='warning')console.log(m.text().slice(0,1500))});p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto(`http://127.0.0.1:${srv.address().port}/index.html${process.env.FONT?'?font='+process.env.FONT:''}`);await p.waitForFunction('window.READY',null,{timeout:180000});
const T=what=='all'?Array.from({length:720},(_,i)=>i).filter(i=>i%n==i0).map(i=>[i/24,String(i).padStart(4,'0')]):what.split(',').map(t=>[+t,t]);
for(const [t,nm] of T){const f=path.join(out,nm+'.jpg');if(what=='all'&&fs.existsSync(f))continue;const s=Date.now();await p.evaluate(t=>{seek(t)},t);await p.screenshot({path:f+'.tmp',type:'jpeg',quality:96,timeout:0});fs.renameSync(f+'.tmp',f);if(what!='all')console.log(nm,Date.now()-s,'ms')}
await b.close();srv.close()})();
