// Story (1080x1920, 18.8 s) ve topluluk görseli (1080x1080): node story.mjs KATMAN(W2.png) FONT_DIR OUT story FROM TO | post | bild
import {createRequire} from 'module'; import fs from 'fs';
const {chromium} = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [IMG, F, O, mod, A, B] = process.argv.slice(2), FPS = 30, b64 = p => fs.readFileSync(p).toString('base64');
const st = `<style>@font-face{font-family:Sa;font-weight:800;src:url(data:font/woff2;base64,${b64(`${F}/saira-condensed-latin-800-normal.woff2`)})}@font-face{font-family:Sa;font-weight:700;src:url(data:font/woff2;base64,${b64(`${F}/saira-condensed-latin-700-normal.woff2`)})}
*{margin:0;box-sizing:border-box}body{background:#0b0c0e;overflow:hidden;font-family:Sa;font-weight:800;color:#fff}.a{position:absolute}.c{left:0;width:1080px;text-align:center;white-space:nowrap}.g{text-shadow:0 5px 16px rgba(0,0,0,.85)}.r{background:#e0140b;border:7px solid #08090b;padding:0 34px 8px;display:inline-block}</style>`;
const src = `data:image/png;base64,${b64(IMG)}`;
const ok = (s, c1, c2, e, k) => { const an = Math.atan2(e[1] - c2[1], e[0] - c2[0]), u = 74, q = [e[0] - u * .8 * Math.cos(an), e[1] - u * .8 * Math.sin(an)], h = d => [e[0] - u * Math.cos(an - d * .56), e[1] - u * Math.sin(an - d * .56)];
  const g = (r, x) => `<path pathLength="1" stroke-dasharray="${k} 2" d="M${s} C${c1} ${c2} ${q}" fill="none" stroke="${r}" stroke-width="${26 + x}"/>` + (k > .97 ? `<polygon points="${h(-1)} ${e} ${h(1)}" fill="${r}" stroke="${r}" stroke-width="${6 + x}" stroke-linejoin="round"/>` : ''); return k > .01 ? g('#08090b', 14) + g('#e0140b', 0) : ''; };
const V = mod === 'post' ? [1080, 1080] : [1080, 1920];
const b = await chromium.launch(), p = await b.newPage({viewport: {width: V[0], height: V[1]}});
if (mod === 'post') {
  await p.setContent(st + `<img class=a src="${src}" style="left:-1480px;top:-60px;width:2560px;filter:blur(22px) brightness(.85)"><img class=a src="${src}" style="width:1792px;left:-92px;top:200px;-webkit-mask-image:linear-gradient(transparent,#000 90px)">
  <div class="a c g" style="top:22px;font-size:130px;line-height:130px">WAS BEDEUTEN</div><svg class=a width=1080 height=1080>${ok([900, 270], [1000, 560], [1010, 730], [806, 896], 1)}</svg><div class="a c" style="top:152px;font-size:118px;line-height:124px"><span class=r>DIESE STREIFEN?</span></div>`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300); await p.screenshot({path: `${O}/YouTube_Post_Kragen_DE.jpg`, type: 'jpeg', quality: 90});
} else {
  await p.setContent(st + `<img class=a src="${src}" style="left:-2350px;top:-60px;width:3600px;filter:blur(34px) brightness(.72)"><div class=a id=z style="left:0;top:560px;width:1080px;height:1010px;overflow:hidden;-webkit-mask-image:linear-gradient(transparent,#000 110px,#000 860px,transparent)"><img id=i class=a src="${src}" style="transform-origin:700px 640px;width:1792px;left:-120px;top:0"></div>
  <div class="a c g" id=t1 style="top:262px;font-size:128px;line-height:128px">WAS BEDEUTEN</div><svg class=a id=sv width=1080 height=1920></svg><div class="a c" id=t2 style="top:398px;font-size:122px;line-height:128px"><span class=r>DIESE STREIFEN?</span></div>
  <div class="a c g" id=s style="top:1520px;font-size:58px;line-height:70px;font-weight:700"></div>
  <div class=a id=k style="inset:0;background:rgba(6,7,9,.86);opacity:0"><div class="a c" style="top:560px;font-size:50px;letter-spacing:.08em;color:#9fd0ff">NEUE DOKU · 9 MINUTEN</div><div class="a c" style="top:640px;font-size:136px;line-height:132px">ZWEI STREIFEN<br>AM KRAGEN</div><div class="a c" style="top:1010px;font-size:92px"><span class=r>JETZT AUF YOUTUBE</span></div><div class="a c" style="top:1190px;font-size:104px">LINK IN BIO</div><svg class=a id=up width=1080 height=520></svg></div>`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300);
  await p.exposeFunction('okf', (k) => ok([905, 520], [1010, 800], [1010, 1130], [782, 1306], k));
  const sub = [[0, 'Fast jeder Soldat des deutschen<br>Heeres trug am Kragen'], [2.9, 'zwei schmale Streifen,'], [4.75, 'die weder seinen Dienstgrad<br>noch seine Tapferkeit zeigten'], [7.6, 'und deren Muster älter war<br>als das Deutsche Reich.'], [11.2, 'Auf alten Fotos werden sie<br>trotzdem oft für ein'], [13.4, 'Rangabzeichen gehalten.']];
  const at = async t => { const e = u => { u = Math.max(0, Math.min(1, u)); return u * u * (3 - 2 * u); }, sb = sub.filter(q => q[0] <= t).pop()[1];
    await p.evaluate(async ([t, z, a1, a2, k, s, c, y]) => { const $ = i => document.getElementById(i); $('i').style.transform = `scale(${z})`; $('t1').style.opacity = a1; $('t1').style.transform = `translateY(${(1 - a1) * 40}px)`; $('t2').style.opacity = a2; $('t2').style.transform = `scale(${1.25 - .25 * a2})`; $('sv').innerHTML = await okf(k); $('s').innerHTML = t < 14.95 ? s : ''; $('k').style.opacity = c; for (const q of ['t1', 't2', 'sv']) if (c > 0) $(q).style.opacity = 1 - c;
      $('up').innerHTML = `<g transform="translate(540 ${300 + y})"><polygon points="0,-60 -60,8 60,8" fill="#e0140b"/><rect x="-19" y="4" width="38" height="110" fill="#e0140b"/></g>`; }, [t, 1 + .010 * Math.min(t, 15), e((t + .25) / .4), e((t - .35) / .3), e((t - 1.5) / .9), sb, e((t - 15) / .35), 14 * Math.sin((t - 15) * 6)]); };
  if (mod === 'bild') { await at(3.4); await p.evaluate(() => { document.getElementById('s').innerHTML = 'HIER KLICKEN'; const d = document.createElement('div'); d.className = 'a'; d.style = 'left:240px;top:1600px;width:600px;height:130px;border:6px dashed #fff;border-radius:22px'; document.body.append(d); }); await p.screenshot({path: `${O}/Kragen_Story_Bild.jpg`, type: 'jpeg', quality: 90}); }
  else for (let n = +A; n < +B; n++) { await at(n / FPS); await p.screenshot({path: `${O}/${String(n).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 92}); }
}
await b.close();
