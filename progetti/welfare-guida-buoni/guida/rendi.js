// guida.html -> Guida_buoni_welfare_2026.pdf + anteprime PNG delle pagine; segnala le pagine che traboccano
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 1.5 });
  await pg.goto('file://' + path.join(__dirname, 'guida.html')); await pg.waitForTimeout(800);
  const over = await pg.evaluate(() => [...document.querySelectorAll('.pag')].map((p, i) => {
    const c = p.querySelector('.corpo') || p.querySelector('.in'); if (!c) return null;
    const pp = p.querySelector('.pp'); const lim = pp ? pp.getBoundingClientRect().top : p.getBoundingClientRect().bottom;
    const last = [...c.children].pop().getBoundingClientRect().bottom;
    return { pag: i + 1, margine_px: Math.round(lim - last) };
  }));
  console.log(JSON.stringify(over));
  await pg.pdf({ path: path.join(__dirname, 'Guida_buoni_welfare_2026.pdf'), format: 'A4', printBackground: true });
  const pags = await pg.$$('.pag');
  for (let i = 0; i < pags.length; i++) await pags[i].screenshot({ path: path.join(__dirname, '..', 'lavoro', `pag${i + 1}.png`) });
  await b.close();
})();
