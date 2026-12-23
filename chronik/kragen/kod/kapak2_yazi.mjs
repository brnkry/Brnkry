// Kapak yazıları (filmin dili: Saira Condensed, buz mavisi, ince çizgi, bant yok): node kapak2_yazi.mjs KATMAN FONT_DIR OUT
import {createRequire} from 'module'; import fs from 'fs';
const {chromium} = createRequire('/opt/node22/lib/node_modules/')('playwright');
const [L, F, O, only] = process.argv.slice(2); const b64 = p => fs.readFileSync(p).toString('base64');
const ff = w => `@font-face{font-family:Sa;font-weight:${w};src:url(data:font/woff2;base64,${b64(`${F}/saira-condensed-latin-${w}-normal.woff2`)})}`;
// x,y = satırın sol (veya sağ) kenarı; k: w beyaz, b buz mavisi
const T = (x, y, rows, al = 'left') => `<div class="t" style="${al === 'right' ? `right:${1280 - x}px` : al === 'center' ? `left:${x - 640}px;width:1280px` : `left:${x}px`};top:${y}px;text-align:${al}">${rows.map(([s, z, k, w = 800]) => `<div class="${k}" style="font-size:${z}px;font-weight:${w};line-height:${(z * .86).toFixed(0)}px">${s}</div>`).join('')}</div>`;
const nokta = (x, y, r = 9) => `<circle cx="${x}" cy="${y}" r="${r}" fill="none" stroke="#bfe0ff" stroke-width="4"/><circle cx="${x}" cy="${y}" r="${r * .38}" fill="#fff"/>`;
const cizgi = (...p) => `<polyline points="${p.map(q => q.join(',')).join(' ')}" fill="none" stroke="#bfe0ff" stroke-width="4"/>`;
const no = (n, x, y) => `<circle cx="${x}" cy="${y}" r="34" fill="#0b1420" stroke="#bfe0ff" stroke-width="5"/><text x="${x}" y="${y + 19}" text-anchor="middle" font-family="Sa" font-weight="800" font-size="54" fill="#fff">${n}</text>`;
// kavisli, ucu dolgun ok (beyaz)
const ok = (a, c, e, w = 13, h = 50) => { const an = Math.atan2(e[1] - c[1], e[0] - c[0]), q = [e[0] - h * .8 * Math.cos(an), e[1] - h * .8 * Math.sin(an)], hd = d => [e[0] - h * Math.cos(an - d * .55), e[1] - h * Math.sin(an - d * .55)];
  return `<path d="M${a} Q${c} ${q}" fill="none" stroke="#fff" stroke-width="${w}" stroke-linecap="round"/><polygon points="${hd(-1)} ${e} ${hd(1)}" fill="#fff" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>`; };
const OK = process.env.OK || '#9fd0ff';
// büyük ok: soru işaretinden apoletin çevresinden yakaya, koyu konturlu
const okB = (a, c1, c2, e, renk, kon = '#0b0d10', w = 21, h = 66) => { const an = Math.atan2(e[1] - c2[1], e[0] - c2[0]), q = [e[0] - h * .8 * Math.cos(an), e[1] - h * .8 * Math.sin(an)], hd = d => [e[0] - h * Math.cos(an - d * .56), e[1] - h * Math.sin(an - d * .56)];
  const g = (r, k) => `<path d="M${a} C${c1} ${c2} ${q}" fill="none" stroke="${r}" stroke-width="${w + k}" stroke-linecap="round"/><polygon points="${hd(-1)} ${e} ${hd(1)}" fill="${r}" stroke="${r}" stroke-width="${6 + k}" stroke-linejoin="round"/>`;
  return g(kon, kon === '#fff' ? 11 : 13) + g(renk, 0); };
// kırmızı kutu + içinden çıkan ok: tek parça, ortak siyah kenar
const kutuOk = (x, y, w, h, c1, c2, e, renk = '#e0140b', kal = 26, u = 74, o = .74) => { const a = [x + w * o, y + h - 20], an = Math.atan2(e[1] - c2[1], e[0] - c2[0]), q = [e[0] - u * .8 * Math.cos(an), e[1] - u * .8 * Math.sin(an)], hd = d => [e[0] - u * Math.cos(an - d * .56), e[1] - u * Math.sin(an - d * .56)];
  const g = (r, k) => `<rect x="${x - k / 2}" y="${y - k / 2}" width="${w + k}" height="${h + k}" fill="${r}"/><path d="M${a} C${c1} ${c2} ${q}" fill="none" stroke="${r}" stroke-width="${kal + k}"/><polygon points="${hd(-1)} ${e} ${hd(1)}" fill="${r}" stroke="${r}" stroke-width="${6 + k}" stroke-linejoin="round"/>`;
  return g('#08090b', 14) + g(renk, 0); };
const V = {
  W1: [T(700, 34, [['WAS', 176, 'w'], ['BEDEUTET', 138, 'w'], ['DAS?', 210, 'b']]), okB([985, 496], [1030, 690], [830, 745], [652, 628], OK)],
  W2: [T(700, 74, [['WAS BEDEUTEN', 92, 'w'], ['DIESE', 176, 'w'], ['STREIFEN?', 134, 'b']]), okB([985, 440], [1040, 690], [830, 745], [652, 628], OK)],
  // renk denemeleri: r kırmızı, rw kırmızı + beyaz kontur, rk kırmızı kutuda beyaz, g sarı
  R1: [T(700, 34, [['WAS', 176, 'w'], ['BEDEUTET', 138, 'w'], ['DAS?', 210, 'r']]), okB([985, 496], [1030, 690], [830, 745], [652, 628], '#ff2a1f'), 'W1'],
  R2: [T(700, 34, [['WAS', 176, 'w'], ['BEDEUTET', 138, 'w'], ['DAS?', 210, 'rw']]), okB([985, 500], [1030, 690], [830, 745], [652, 628], '#f0160c', '#fff'), 'W1'],
  R3: [T(700, 30, [['WAS', 170, 'w'], ['BEDEUTET', 138, 'w'], ['DAS?', 196, 'rk']]), okB([985, 520], [1030, 690], [830, 745], [652, 628], '#f0160c', '#fff'), 'W1'],
  R4: [T(700, 34, [['WAS', 176, 'w'], ['BEDEUTET', 138, 'w'], ['DAS?', 210, 'g']]), okB([985, 496], [1030, 690], [830, 745], [652, 628], '#f0160c', '#fff'), 'W1'],
  R5: [T(700, 34, [['WAS', 176, 'r'], ['BEDEUTET', 138, 'r'], ['DAS?', 210, 'r']]), okB([985, 496], [1030, 690], [830, 745], [652, 628], '#ff2a1f'), 'W1'],
  F: [T(700, 30, [['WAS', 170, 'w'], ['BEDEUTET', 138, 'w']]) + T(700, 295, [['DAS?', 196, 'rs']]), kutuOk(700, 306, 407, 184, [1030, 690], [830, 745], [652, 628]), 'W2'],   // Boran'ın seçtiği
  F2: [T(700, 58, [['WAS BEDEUTEN', 94, 'w'], ['DIESE', 182, 'w']]) + T(700, 311, [['STREIFEN?', 134, 'rs']]), kutuOk(700, 314, 533, 146, [1030, 690], [830, 745], [652, 628], '#e0140b', 26, 74, .545), 'W2'],
  N1: [T(44, 118, [['GLEICHE', 124, 'w'], ['STREIFEN', 116, 'w']]) + T(1240, 118, [['ANDERER', 104, 'b'], ['RANG', 160, 'b']], 'right'), ''],
  N2: [T(745, 92, [['KEIN', 250, 'w'], ['RANG', 228, 'b']]), cizgi([840, 520], [722, 520], [632, 572]) + nokta(624, 577, 11)],
  N3: [T(846, 200, [['WER', 228, 'w'], ['BEFIEHLT?', 103, 'b']]), ''],
  N4: [T(770, 70, [['WELCHER', 135, 'w'], ['RANG?', 200, 'b']]), cizgi([700, 480], [655, 560]) + no(1, 716, 452) + cizgi([905, 505], [870, 580]) + no(2, 920, 474)],
};
const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1280, height: 720}, deviceScaleFactor: 2});
for (const k of (only || Object.keys(V).join(',')).split(',')) {
  await p.setContent(`<style>${ff(700)}${ff(800)}*{margin:0}body{width:1280px;height:720px;overflow:hidden;background:#000}img,svg{position:absolute;inset:0;width:1280px;height:720px}
  .t{position:absolute;font-family:Sa;white-space:nowrap;letter-spacing:-.005em;filter:drop-shadow(0 4px 10px rgba(0,0,0,.75)) drop-shadow(0 0 30px rgba(0,0,0,.5))}.w{color:#fff}.b{color:#9fd0ff}.r{color:#ff2a1f}.rw{color:#f0160c;-webkit-text-stroke:16px #fff;paint-order:stroke fill;padding-left:4px}.rk{color:#fff;background:#e0140b;display:inline-block;padding:8px 26px 12px 18px;margin-top:10px}.t:has(.rs){filter:none}.rs{color:#fff;padding:8px 26px 12px 18px;margin-top:10px}.g{color:#ffd21f}svg{filter:drop-shadow(0 3px 6px rgba(0,0,0,.7))}</style>
  <img src="data:image/png;base64,${b64(`${L}/${V[k][2] || k}.png`)}"><svg viewBox="0 0 1280 720">${V[k][1]}</svg>${V[k][0]}`);
  await p.evaluate(() => document.fonts.ready); await p.waitForTimeout(150); await p.screenshot({path: `${O}/Kragen_${k}.jpg`, type: 'jpeg', quality: 88});
}
await b.close();
