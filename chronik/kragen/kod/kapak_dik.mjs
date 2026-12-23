// 9:16 Cover (1080x1920): node kapak_dik.mjs SAHNE.jpg(3413x1920) KAT(t1.png,t2.png) OUT.jpg [LINKS]
// Szene: kapak4.py mit W,H=3413,1920 (Feuerkoordinaten x4/3), Maßstab 1.40 392 -266
import {createRequire} from 'module'; import fs from 'fs';
const {chromium} = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [SC, K, O, X = '890'] = process.argv.slice(2), d = (p, m) => `data:image/${m};base64,${fs.readFileSync(p).toString('base64')}`;
const s = [905, 640], c = [1035, 1500], e = [778, 1612], w = 30, k = 1;
const B = t => [0, 1].map(j => (1 - t) ** 2 * s[j] + 2 * t * (1 - t) * c[j] + t * t * e[j]), D = t => { const v = [0, 1].map(j => 2 * (1 - t) * (c[j] - s[j]) + 2 * t * (e[j] - c[j])), n = Math.hypot(...v); return v.map(x => x / n); };
const L = [], R = [], m = .88; for (let i = 0; i <= 60; i++) { const t = m * i / 60, q = B(t), v = D(t), g = w * (.6 + .4 * t); L.push([q[0] - v[1] * g, q[1] + v[0] * g]); R.unshift([q[0] + v[1] * g, q[1] - v[0] * g]); }
const q = B(m), v = [0, 1].map(j => (e[j] - B(m)[j]) / Math.hypot(e[0] - B(m)[0], e[1] - B(m)[1])), h = w * 2.6, bs = x => [q[0] - v[0] * w * .9 - v[1] * h * x, q[1] - v[1] * w * .9 + v[0] * h * x];
const P = `<polygon points="${L.concat(R).join(' ')}"/><polygon points="${[e, bs(1), q, bs(-1)].join(' ')}"/>`;
const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1080, height: 1920}});
await p.setContent(`<style>*{margin:0}body{background:#000;overflow:hidden}.a{position:absolute}</style><img class=a src="${d(SC, 'jpeg')}" style="left:-${X}px;top:0;height:1920px"><svg class=a width=1080 height=1920 style="filter:drop-shadow(0 8px 14px rgba(0,0,0,.6))"><defs><linearGradient id=z gradientUnits="userSpaceOnUse" x1=0 y1=640 x2=0 y2=1500><stop offset=0 stop-color="#a30a08"/><stop offset=1 stop-color="#e00d09"/></linearGradient></defs><g fill="#050506" stroke="#050506" stroke-width=16 stroke-linejoin=round>${P}</g><g fill="url(#z)">${P}</g></svg><img class=a src="${d(`${K}/t1.png`, 'png')}" style="width:1060px;left:18px;top:215px"><img class=a src="${d(`${K}/t2.png`, 'png')}" style="width:1060px;left:18px;top:215px">`);
await p.waitForTimeout(400); await p.screenshot({path: O, type: 'jpeg', quality: 93}); await b.close();
