// Fogli firme dell'assemblea: 5 fogli A4, 40 righe l'uno, numerazione continua 1-200.
//   NODE_PATH=$(npm root -g) node genera.mjs
import { createRequire } from "module";
const { chromium } = createRequire(import.meta.url)("playwright");
const FOGLI = 5, RIGHE = 40;
let pagine = "";
for (let f = 0; f < FOGLI; f++) {
  let r = "";
  for (let i = 1; i <= RIGHE; i++) r += `<tr><td class="n">${f * RIGHE + i}</td><td></td><td></td><td></td><td></td></tr>`;
  pagine += `<section><header><h1>ASSEMBLEA GENERALE DEL COMPARTO</h1><h2>7 DICEMBRE 2026</h2><span>Foglio ${f + 1} di ${FOGLI}</span></header>
  <table><thead><tr><th class="n">N.</th><th>NOME</th><th>COGNOME</th><th class="m">N. MATRICOLA</th><th class="f">FIRMA</th></tr></thead><tbody>${r}</tbody></table></section>`;
}
const html = `<!doctype html><meta charset="utf-8"><style>
@page{size:A4;margin:9mm 10mm}
*{box-sizing:border-box}body{margin:0;font-family:Arial,Helvetica,sans-serif;color:#000}
section{height:279mm;page-break-after:always;display:flex;flex-direction:column}
section:last-child{page-break-after:auto}
header{position:relative;text-align:center;height:17mm}
h1{margin:0;font-size:17pt;letter-spacing:.5px}h2{margin:1mm 0 0;font-size:13pt}
header span{position:absolute;right:0;top:0;font-size:8pt}
table{width:100%;border-collapse:collapse;table-layout:fixed}
th,td{border:.35mm solid #000;height:6.35mm;padding:0 1.5mm;font-size:9pt}
th{height:7mm;background:#e6e6e6;font-size:9pt}
.n{width:11mm;text-align:center}.m{width:30mm}.f{width:52mm}
</style>${pagine}`;
const b = await chromium.launch(); const p = await b.newPage();
await p.setContent(html);
await p.pdf({ path: "fogli-firme-assemblea-7-dicembre-2026.pdf", format: "A4", printBackground: true, preferCSSPageSize: true });
await b.close();
