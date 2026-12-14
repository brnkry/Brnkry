// SVG-Flaggen -> PNG (Chromium), Breite 2400
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
(async () => {
  const [src, dst] = process.argv.slice(2); fs.mkdirSync(dst, { recursive: true });
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 2600, height: 2600 } });
  for (const f of fs.readdirSync(src).filter(f => f.endsWith('.svg'))) {
    const svg = fs.readFileSync(path.join(src, f));
    if (svg.slice(0, 200).toString().includes('<!DOCTYPE html')) { console.log('skip', f); continue; }
    const url = 'data:image/svg+xml;base64,' + svg.toString('base64');
    await p.setContent(`<html><body style="margin:0;background:#000"><img id=i src="${url}" style="width:2400px;height:auto;display:block"></body></html>`);
    await p.waitForFunction(() => document.getElementById('i').complete);
    const el = await p.$('#i');
    await el.screenshot({ path: path.join(dst, f.replace('.svg', '.png')) });
    console.log('ok', f);
  }
  await b.close();
})();
