// แปลง SVG เป็น PNG: node tools/render.js a.svg [b.svg ...]
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const b = await chromium.launch();
  for (const f of process.argv.slice(2)) {
    const svg = fs.readFileSync(f, 'utf8');
    const w = +svg.match(/width=["'](\d+)["']/)[1], h = +svg.match(/height=["'](\d+)["']/)[1];
    const p = await b.newPage({ viewport: { width: w, height: h } });
    await p.setContent(`<html><body style="margin:0">${svg}</body></html>`);
    await p.screenshot({ path: f.replace(/\.svg$/, '.png') });
    await p.close();
  }
  await b.close();
})();
