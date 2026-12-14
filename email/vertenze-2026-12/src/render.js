// Rende ogni .sec di una pagina in un JPG a doppia densità.  node render.js <pagina.html> <cartella> [prefisso]
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const [page_, out, pre = ''] = process.argv.slice(2);
  const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 2 });
  await p.goto('file://' + path.resolve(page_)); await p.evaluate(() => document.fonts.ready);
  for (const s of await p.$$('.sec')) { const id = await s.getAttribute('id'); await s.screenshot({ path: path.join(out, pre + id + '.jpg'), type: 'jpeg', quality: 88 }); }
  await p.screenshot({ path: path.join(out, pre + 'tutto.png'), fullPage: true }); await b.close();
})();
