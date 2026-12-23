// Ruhige 16:9 Cover ohne Feuer: node kapak5.mjs mann.png litze.png hb.png anton.woff OUTDIR   (mann.png aus kapak4_kalt.py)
import {createRequire} from 'module'; import fs from 'fs';
const {chromium} = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [M, L, H, F, O] = process.argv.slice(2), d = (p, m = 'image/png') => `data:${m};base64,${fs.readFileSync(p).toString('base64')}`;
const css = `<style>@font-face{font-family:A;src:url(${d(F, 'font/woff')})}*{margin:0;box-sizing:border-box}body{width:2560px;height:1440px;overflow:hidden;font-family:A;position:relative}.a{position:absolute}.t{line-height:1;white-space:nowrap}</style>`;
const mann = (f = '') => `<img class=a src="${d(M)}" style="left:0;top:0;${f}">`;
const lupe = `<div class=a style="inset:0;background:radial-gradient(circle at 36% 40%,#56616b 0,#2c343b 34%,#12161a 72%,#090b0d 100%)"></div>${mann('filter:drop-shadow(0 0 60px rgba(0,0,0,.55))')}
<svg class=a width=2560 height=1440><g stroke-linecap=round fill=none><g stroke="#0a0a0b" stroke-width=26><circle cx=1124 cy=1178 r=128 /><path d="M1155 1054 L1905 640 M1165 1299 L1890 1384"/></g><g stroke="#e3120b" stroke-width=14><circle cx=1124 cy=1178 r=128 /><path d="M1155 1054 L1905 640 M1165 1299 L1890 1384"/></g></g></svg>
<div class=a style="left:1610px;top:610px;width:790px;height:790px;border-radius:50%;border:18px solid #e3120b;box-shadow:0 0 0 8px #0a0a0b,0 24px 60px rgba(0,0,0,.8);overflow:hidden;background:#111"><img class=a src="${d(L)}" style="width:1960px;left:-62px;top:-135px;filter:brightness(1.35) contrast(1.08)"></div>
<div class="a t" style="left:1420px;top:66px;font-size:196px;color:#fff;text-shadow:0 8px 22px #000">WAS BEDEUTET</div><div class="a t" style="left:1420px;top:300px;font-size:270px;color:#fff;background:#d10f09;padding:0 44px 12px;box-shadow:0 12px 34px rgba(0,0,0,.6)">DAS?</div>`;
const buch = `<div class=a style="inset:0;background:#cdb491"></div><img class=a src="${d(H)}" style="left:1450px;top:640px;width:1080px;opacity:.82"><div class=a style="inset:0;background:radial-gradient(ellipse at 52% 45%,rgba(255,244,220,.28) 0,rgba(90,62,30,0) 45%,rgba(50,30,10,.55) 100%)"></div><div class=a style="left:0;top:0;width:2560px;height:640px;background:linear-gradient(#d9c39f00 70%,transparent)"></div>
${mann('filter:drop-shadow(26px 14px 34px rgba(30,16,4,.75))')}
<svg class=a width=2560 height=1440><path d="M1010 1085 C1080 985 1235 1000 1268 1110 C1300 1235 1190 1345 1080 1330 C965 1312 945 1180 1022 1072" fill=none stroke="#d10f09" stroke-width=22 stroke-linecap=round /></svg>
<div class="a t" style="left:1420px;top:62px;font-size:196px;color:#17120c">WAS BEDEUTET</div><div class="a t" style="left:1420px;top:300px;font-size:270px;color:#fff;background:#c90f09;padding:0 44px 12px;box-shadow:0 12px 26px rgba(40,20,0,.45)">DAS?</div>`;
const b = await chromium.launch(), p = await b.newPage({viewport: {width: 2560, height: 1440}});
for (const [n, h] of [['Lupe', lupe], ['Handbuch', buch]]) { await p.setContent(css + h); await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(300); await p.screenshot({path: `${O}/Kragen_${n}.jpg`, type: 'jpeg', quality: 92}); }
await b.close();
