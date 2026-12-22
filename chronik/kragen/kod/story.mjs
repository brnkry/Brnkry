// Story (1080x1920, 18.8 s) ve topluluk görseli (1080x1080): node story.mjs KATMAN_KLASORU(kapak4.py KATMAN çıktısı) FONT_DIR OUT story FROM TO | post | bild
import {createRequire} from 'module'; import fs from 'fs';
const {chromium} = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [IMG, F, O, mod, A, B] = process.argv.slice(2), FPS = 30, b64 = p => fs.readFileSync(p).toString('base64');
const st = `<style>@font-face{font-family:Sa;font-weight:800;src:url(data:font/woff2;base64,${b64(`${F}/saira-condensed-latin-800-normal.woff2`)})}@font-face{font-family:Sa;font-weight:700;src:url(data:font/woff2;base64,${b64(`${F}/saira-condensed-latin-700-normal.woff2`)})}
*{margin:0;box-sizing:border-box}body{background:#0b0c0e;overflow:hidden;font-family:Sa;font-weight:800;color:#fff}.a{position:absolute}.c{left:0;width:1080px;text-align:center;white-space:nowrap}.g{text-shadow:0 5px 16px rgba(0,0,0,.85)}.r{background:#e0140b;border:7px solid #08090b;padding:0 34px 8px;display:inline-block}</style>`;
const src = `data:image/jpeg;base64,${b64(`${IMG}/sahne.jpg`)}`, T1 = `data:image/png;base64,${b64(`${IMG}/t1.png`)}`, T2 = `data:image/png;base64,${b64(`${IMG}/t2.png`)}`;
// ok: kağıttan çıkan, kalınlaşan darbe (kapaktaki gibi)
const ok = (s, c, e, k, w) => { if (k < .02) return ''; const B = t => [0, 1].map(j => (1 - t) ** 2 * s[j] + 2 * t * (1 - t) * c[j] + t * t * e[j]), D = t => { const d = [0, 1].map(j => 2 * (1 - t) * (c[j] - s[j]) + 2 * t * (e[j] - c[j])), n = Math.hypot(...d); return d.map(x => x / n); };
  const L = [], R = [], m = .90 * k; for (let i = 0; i <= 60; i++) { const t = m * i / 60, q = B(t), d = D(t), g = w * (.55 + .45 * t); L.push([q[0] - d[1] * g, q[1] + d[0] * g]); R.unshift([q[0] + d[1] * g, q[1] - d[0] * g]); }
  const q = B(m), d = D(Math.min(1, m + .05)), h = w * 2.6, l = Math.hypot(e[0] - B(.9)[0], e[1] - B(.9)[1]), uc = [q[0] + d[0] * l, q[1] + d[1] * l], bs = x => [q[0] - d[0] * w * .7 - d[1] * h * x, q[1] - d[1] * w * .7 + d[0] * h * x], P = `<polygon points="${L.concat(R).map(v => v.join()).join(' ')}"/><polygon points="${[uc, bs(1), q, bs(-1)].map(v => v.join()).join(' ')}"/>`;
  return `<g fill="#050506" stroke="#050506" stroke-width="16" stroke-linejoin="round">${P}</g><g fill="url(#kz)" stroke="none">${P}</g>`; };
const GR = '<defs><linearGradient id="kz" gradientUnits="userSpaceOnUse" x1="0" y1="300" x2="0" y2="1300"><stop offset="0" stop-color="#a30a08"/><stop offset="1" stop-color="#d40d09"/></linearGradient></defs>';
const V = mod === 'post' ? [1080, 1080] : [1080, 1920];
const b = await chromium.launch(), p = await b.newPage({viewport: {width: V[0], height: V[1]}});
if (mod === 'post') {
  await p.setContent(st + `<img class=a src="${src}" style="width:1920px;left:-420px;top:0"><svg class=a width=1080 height=1080>${GR}${ok([930, 235], [960, 800], [552, 866], 1, 26)}</svg><img class=a src="${T1}" style="width:620px;left:478px;top:8px"><img class=a src="${T2}" style="width:620px;left:478px;top:8px">`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300); await p.screenshot({path: `${O}/YouTube_Post_Kragen_DE.jpg`, type: 'jpeg', quality: 90});
} else {
  await p.setContent(st + `<img class=a src="${src}" style="left:-2500px;top:-120px;width:4000px;filter:blur(30px) brightness(.55)"><div class=a id=z style="left:0;top:600px;width:1080px;height:1036px;overflow:hidden;-webkit-mask-image:linear-gradient(transparent,#000 130px,#000 850px,transparent)"><img id=i class=a src="${src}" style="transform-origin:730px 800px;width:1851px;left:-223px;top:0"></div>
  <svg class=a id=sv width=1080 height=1920></svg><img class=a id=t1 src="${T1}" style="width:1060px;left:18px;top:165px"><img class=a id=t2 src="${T2}" style="width:1060px;left:18px;top:165px">
  <div class="a c g" id=s style="top:1560px;font-size:58px;line-height:70px;font-weight:700"></div>
  <div class=a id=k style="inset:0;background:rgba(6,7,9,.86);opacity:0"><div class="a c" style="top:560px;font-size:50px;letter-spacing:.08em;color:#9fd0ff">NEUE DOKU · 9 MINUTEN</div><div class="a c" style="top:640px;font-size:136px;line-height:132px">ZWEI STREIFEN<br>AM KRAGEN</div><div class="a c" style="top:1010px;font-size:92px"><span class=r>JETZT AUF YOUTUBE</span></div><div class="a c" style="top:1190px;font-size:104px">LINK IN BIO</div><svg class=a id=up width=1080 height=520></svg></div>`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.exposeFunction('okf', (k) => GR + ok([890, 600], [1000, 1360], [716, 1432], k, 27));
  const sub = [[0, 'Fast jeder Soldat des deutschen<br>Heeres trug am Kragen'], [2.9, 'zwei schmale Streifen,'], [4.75, 'die weder seinen Dienstgrad<br>noch seine Tapferkeit zeigten'], [7.6, 'und deren Muster älter war<br>als das Deutsche Reich.'], [11.2, 'Auf alten Fotos werden sie<br>trotzdem oft für ein'], [13.4, 'Rangabzeichen gehalten.']];
  const at = async t => { const e = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); }, sb = sub.filter(q => q[0] <= t).pop()[1];
    await p.evaluate(async ([t, z, a1, a2, k, s, c, y]) => { const $ = i => document.getElementById(i); $('i').style.transform = `scale(${z})`; $('t1').style.opacity = a1; $('t1').style.transform = `translateY(${(1 - a1) * 40}px)`; $('t2').style.opacity = a2; $('t2').style.transform = `scale(${1.25 - .25 * a2})`; $('sv').innerHTML = await okf(k); $('s').innerHTML = t < 14.95 ? s : ''; $('k').style.opacity = c; for (const q of ['t1', 't2', 'sv']) if (c > 0) $(q).style.opacity = 1 - c;
      $('up').innerHTML = `<g transform="translate(540 ${300 + y})"><polygon points="0,-60 -60,8 60,8" fill="#e0140b"/><rect x="-19" y="4" width="38" height="110" fill="#e0140b"/></g>`; }, [t, 1 + .010 * Math.min(t, 15), e((t + .25) / .4), e((t - .35) / .3), e((t - 1.5) / .9), sb, e((t - 15) / .35), 14 * Math.sin((t - 15) * 6)]); };
  if (mod === 'bild') { await at(3.4); await p.evaluate(() => { document.getElementById('s').innerHTML = 'HIER KLICKEN'; const d = document.createElement('div'); d.className = 'a'; d.style = 'left:240px;top:1655px;width:600px;height:130px;border:6px dashed #fff;border-radius:22px'; document.body.append(d); }); await p.screenshot({path: `${O}/Kragen_Story_Bild.jpg`, type: 'jpeg', quality: 90}); }
  else for (let n = +A; n < +B; n++) { await at(n / FPS); await p.screenshot({path: `${O}/${String(n).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92}); }
}
await b.close();
