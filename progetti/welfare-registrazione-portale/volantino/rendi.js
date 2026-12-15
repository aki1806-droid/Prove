// volantino.html -> Volantino_welfare_registrazione.pdf e .png (A4)
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 2.5 });
  await pg.goto('file://' + path.join(__dirname, 'volantino.html')); await pg.waitForTimeout(600);
  await pg.pdf({ path: path.join(__dirname, 'Volantino_welfare_registrazione.pdf'), format: 'A4', printBackground: true });
  await pg.screenshot({ path: path.join(__dirname, 'Volantino_welfare_registrazione.png') });
  await b.close();
})();
