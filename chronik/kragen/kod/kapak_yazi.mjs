// Kapak yazıları: node kapak_yazi.mjs KATMAN_DIR FONT_DIR OUT_DIR [adlar]
import {createRequire} from 'module'; import fs from 'fs';
const {chromium} = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [L, F, O, only] = process.argv.slice(2);
const b64 = (p) => fs.readFileSync(p).toString('base64');
const font = b64(`${F}/anton-latin-400-normal.woff2`);
// gövdesi sivri başlayan, ucu geniş eğri ok: a -> c -> b
function ok(a, c, b, w = 26, h = 62, col = '#e5141c') {
  const P = t => [(1-t)**2*a[0]+2*(1-t)*t*c[0]+t*t*b[0], (1-t)**2*a[1]+2*(1-t)*t*c[1]+t*t*b[1]];
  const e = P(1), q = P(.86), an = Math.atan2(e[1]-q[1], e[0]-q[0]); const l = [], r = []; let T = 1; while (Math.hypot(P(T)[0]-e[0], P(T)[1]-e[1]) < h*Math.cos(.62)*.80) T -= .004;
  for (let i = 0; i <= 30; i++) { const t = T*i/30, p = P(t), n = P(t+.01), d = Math.atan2(n[1]-p[1], n[0]-p[0]), k = w*(.28+.72*i/30)/2; l.push([p[0]-Math.sin(d)*k, p[1]+Math.cos(d)*k]); r.unshift([p[0]+Math.sin(d)*k, p[1]-Math.cos(d)*k]); }
  const hd = (s) => [e[0]-h*Math.cos(an-s*.62), e[1]-h*Math.sin(an-s*.62)];
  const f = a => a.map(p => p.map(v => v.toFixed(1)).join(',')).join(' '), A = f([...l, ...r]), B = f([hd(-1), e, hd(1)]);
  return `<g filter="url(#g)"><g fill="#fff" stroke="#fff" stroke-width="7" stroke-linejoin="round"><polygon points="${A}"/><polygon points="${B}"/></g><g fill="${col}"><polygon points="${A}"/><polygon points="${B}"/></g></g>`;
}
const T = (x, y, rot, rows) => `<div class="t" style="left:${x}px;top:${y}px;transform:rotate(${rot}deg)">${rows.map(([s, z, k, dx = 0]) => `<div><span class="${k}" style="font-size:${z}px;margin-left:${dx}px">${s}</span></div>`).join('')}</div>`;
const V = {
  A: [T(748, 58, 2.5, [['KEIN', 150, 'w'], ['DIENSTGRAD', 104, 'r']]), ok([890, 385], [840, 560], [630, 580], 34, 78)],
  A2: [T(738, 58, 2.5, [['WARUM', 128, 'w'], ['2 STREIFEN?', 104, 'r']]), ok([890, 370], [840, 560], [630, 580], 34, 78), 'A'],
  B: [T(478, 34, -2, [['WER', 128, 'w', 58], ['BEFIEHLT?', 86, 'r']]), ok([608, 300], [590, 540], [384, 596], 26, 62) + ok([682, 300], [690, 520], [850, 596], 26, 62)],
  C: [T(752, 60, 2.5, [['WAS', 150, 'w'], ['WAR ER?', 138, 'r']]), ok([815, 395], [700, 420], [634, 545], 30, 70)],
};
const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1280, height: 720}, deviceScaleFactor: 2});
for (const k of (only || Object.keys(V).join(',')).split(',')) {
  const src = V[k][2] || k[0];
  await p.setContent(`<style>@font-face{font-family:An;src:url(data:font/woff2;base64,${font})}*{margin:0}body{width:1280px;height:720px;overflow:hidden;background:#000}
  img,svg{position:absolute;inset:0;width:1280px;height:720px}.t{position:absolute;font-family:An;line-height:1;transform-origin:0 0;filter:drop-shadow(0 8px 14px rgba(0,0,0,.65))}
  .t div{margin-bottom:-6px}.t span{display:inline-block;padding:.07em .16em .1em;letter-spacing:.005em;white-space:nowrap}.w{background:#f3f5f8;color:#0b0f15}.r{background:#d3121b;color:#fff}</style>
  <img src="data:image/png;base64,${b64(`${L}/${src}.png`)}"><svg viewBox="0 0 1280 720"><defs><filter id="g" x="-30%" y="-30%" width="160%" height="160%"><feDropShadow dx="0" dy="6" stdDeviation="8" flood-opacity=".6"/></filter></defs>${V[k][1]}</svg>${V[k][0]}`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150);
  await p.screenshot({path: `${O}/Kragen_${k}.jpg`, type: 'jpeg', quality: 88});
}
await b.close();
