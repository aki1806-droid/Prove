// Schede animate del video «La CISL FP c'è» (16:9): node render.js <cartella> <scheda> <durata> <sfondo.jpg> [solo_t...]
const { chromium } = require('playwright'); const fs = require('fs');
const [D, S, DUR, BG, ...SOLO] = process.argv.slice(2); const FPS = 25;
const b64 = f => 'data:image/' + (f.endsWith('png') ? 'png' : 'jpeg') + ';base64,' + fs.readFileSync(f).toString('base64');
const h = fs.readFileSync(`${__dirname}/schede.html`, 'utf8').replace('__BG__', b64(`${D}/${BG}`)).replace('__LOGO__', b64(`${D}/logo_cisl_fp_pdro.png`));
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.setContent(h, { waitUntil: 'networkidle' }); await p.evaluate(() => document.fonts.ready); await p.evaluate(s => setup(s), S);
  const out = `${D}/fotogrammi_${S}`; fs.mkdirSync(out, { recursive: true });
  const tt = SOLO.length ? SOLO.map(Number) : Array.from({ length: Math.round(+DUR * FPS) }, (_, k) => k / FPS);
  for (let k = 0; k < tt.length; k++) {
    await p.evaluate(([s, t, d]) => render(s, t, d), [S, tt[k], +DUR]);
    await p.screenshot({ path: SOLO.length ? `${out}/prova_${tt[k]}.jpg` : `${out}/f${String(k).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92 });
  }
  await b.close(); console.log(S, tt.length);
})();
