const { chromium } = require('playwright'); const path = require('path');
(async () => { const [h, out, v] = process.argv.slice(2); const b = await chromium.launch(); const pg = await b.newPage({ viewport: { width: 794, height: 1123 }, deviceScaleFactor: 1.4 });
  await pg.goto('file://' + h); await pg.evaluate(() => document.fonts.ready); await pg.waitForTimeout(400);
  await pg.evaluate(() => { for (const p of document.querySelectorAll('.pag')) { const c = p.querySelector('.corpo'); if (!c) continue; const lim = p.querySelector('footer').getBoundingClientRect().top - 26;
    let z = 1; const giu = () => c.getBoundingClientRect().bottom; while (z < 1.22) { c.style.zoom = z + .01; c.style.paddingInline = 14 / (z + .01) + 'mm'; if (giu() > lim) { c.style.zoom = z; c.style.paddingInline = 14 / z + 'mm'; break } z += .01 }
    const n = c.children.length - 1, resto = (lim - giu()) / z / n; c.style.gap = parseFloat(getComputedStyle(c).gap) + Math.min(Math.max(resto, 0), 15) + 'px'; } });
  console.log(v, 'margine sotto in px:', JSON.stringify(await pg.evaluate(() => [...document.querySelectorAll('.pag')].map((p, i) => { const c = p.querySelector('.corpo'); return c ? [i + 1, Math.round(p.querySelector('footer').getBoundingClientRect().top - c.getBoundingClientRect().bottom)] : null }).filter(Boolean))));
  await pg.pdf({ path: out, format: 'A4', printBackground: true, preferCSSPageSize: true });
  const s = await pg.$$('.pag'); for (let i = 0; i < s.length; i++) await s[i].screenshot({ path: path.join(__dirname, 'lavoro', `${v}_${String(i + 1).padStart(2, '0')}.png`) });
  await b.close(); })();
