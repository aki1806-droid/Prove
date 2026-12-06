// Grafiche animate di «Un anno al tavolo».
//   node scene2.mjs <parte-N.json> <cartella-uscita>
// Per ogni blocco scrive <uscita>/<id>/f0000.png ... : i fotogrammi dell'entrata (2,4 s a 25 fps).
// L'ultimo fotogramma viene poi tenuto da monta2.py per tutta la durata della voce, con uno zoom lento.
import { createRequire } from "module";
const { chromium } = createRequire(import.meta.url)("/opt/node-tools/node_modules/playwright");
import fs from "fs";
import path from "path";

const [, , FILE, OUT] = process.argv;
const fps = 25, durata = 2.4, N = Math.round(fps * durata);
const QUI = path.dirname(new URL(import.meta.url).pathname);
const SLIDE = path.resolve(QUI, "../../slide");
const blocchi = JSON.parse(fs.readFileSync(FILE, "utf8"));
const TOT_ACCORDI = 12;

const esc = s => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
const img = rel => "file://" + path.resolve(SLIDE, rel);
const b64 = f => fs.readFileSync(f).toString("base64");
const BITTER = b64(path.resolve(QUI, "../../../sanita-social-club/video-60s/assets/font/Bitter[wght].ttf"));
const LOGO = "data:image/png;base64," + b64(path.resolve(SLIDE, "logo-cisl-fp.png"));

const CSS = `
@font-face{font-family:Bitter;src:url(data:font/ttf;base64,${BITTER});font-weight:100 900}
*{box-sizing:border-box;margin:0;padding:0}
body{width:1920px;height:1080px;overflow:hidden;font-family:Inter,sans-serif;color:#fff;background:#04351C}
.fondo{position:absolute;inset:0;background:radial-gradient(110% 120% at 12% 8%,#0F8A49 0%,#07592E 38%,#04351C 72%,#022412 100%)}
.fondo:after{content:"";position:absolute;right:-260px;top:-260px;width:900px;height:900px;border-radius:50%;border:2px solid rgba(255,214,10,.16);box-shadow:0 0 0 120px rgba(255,214,10,.03),0 0 0 260px rgba(255,214,10,.02)}
.bg{position:absolute;inset:-40px;background-size:cover;background-position:center;filter:saturate(.85)}
.velo{position:absolute;inset:0;background:linear-gradient(100deg,rgba(2,36,18,.94) 0%,rgba(4,53,28,.86) 45%,rgba(4,53,28,.62) 100%)}
.carta{position:absolute;inset:0;background:radial-gradient(120% 120% at 20% 10%,#FBF7EC 0%,#F2EBDA 60%,#E8DFC8 100%)}
.wrap{position:absolute;inset:0;padding:130px 150px 215px 150px;display:flex;flex-direction:column;justify-content:center}
.kicker{font-weight:800;font-size:28px;letter-spacing:.3em;color:#FFD60A;text-transform:uppercase;margin-bottom:24px}
.tit{font-family:Bitter,serif;font-weight:800;font-size:92px;line-height:1.04;letter-spacing:-.01em}
.sotto{font-size:40px;font-weight:500;margin-top:30px;color:#CFE9D8;max-width:1400px;line-height:1.25}
.oro{color:#FFD60A}
.barra{width:170px;height:10px;border-radius:5px;background:#FFD60A;margin-top:36px}
.num{font-family:Bitter,serif;font-weight:800;font-size:220px;line-height:.98;letter-spacing:-.02em;color:#FFD60A;text-shadow:0 12px 50px rgba(0,0,0,.35)}
.num.piccolo{font-size:132px}
.etichetta{font-family:Bitter,serif;font-style:italic;font-size:54px;font-weight:600;margin-top:22px;max-width:1500px;line-height:1.15}
.nota{font-size:34px;margin-top:22px;color:#B9D3C3;max-width:1450px}
.testata{position:absolute;left:150px;right:150px;top:44px;display:flex;justify-content:space-between;align-items:center;font-size:22px;font-weight:800;letter-spacing:.2em;text-transform:uppercase;color:#B9D3C3}
.logo{height:64px;background:#fff;border-radius:12px;padding:6px 12px}
.pallini{display:flex;gap:11px;align-items:center}
.pallini i{width:17px;height:17px;border-radius:50%;border:2px solid currentColor;opacity:.55}
.pallini i.on{background:#FFD60A;border-color:#FFD60A;opacity:1}
.pallini i.ora{box-shadow:0 0 0 6px rgba(255,214,10,.28)}
.sub{position:absolute;left:0;right:0;bottom:0;height:150px;background:rgba(2,24,12,.94)}
.prog{position:absolute;left:0;bottom:150px;height:6px;background:#FFD60A}
/* copertina */
.cop .tit{font-size:190px;line-height:.98}
.cop .tit em{font-style:italic;color:#FFD60A}
.cop .sotto{font-size:36px;color:#E6F3EA}
.cop .firma{margin-top:22px;font-size:26px;font-weight:800;letter-spacing:.3em;color:#FFD60A}
/* capitolo */
.cap{flex-direction:row;align-items:center;gap:90px;justify-content:flex-start}
.cap .n{font-family:Bitter,serif;font-weight:800;font-size:620px;line-height:.8;color:#FFD60A;text-shadow:0 20px 70px rgba(0,0,0,.45)}
.cap .tit{font-size:124px}
/* accordo */
body.chiaro{color:#06381F}
.chiaro .testata{color:#6A6452}
.acc{flex-direction:row;align-items:center;gap:100px;justify-content:flex-start}
.foglio{flex:0 0 400px;background:#fff;border-radius:26px;box-shadow:0 30px 70px rgba(60,45,10,.28);overflow:hidden;text-align:center}
.foglio .m{background:#E2001A;color:#fff;font-weight:900;font-size:40px;letter-spacing:.2em;padding:26px 0}
.foglio .g{font-family:Bitter,serif;font-weight:800;font-size:250px;line-height:1.05;color:#06381F}
.foglio .a{font-weight:800;font-size:34px;letter-spacing:.3em;color:#6A6452;padding:0 0 34px}
.acc .kicker{color:#E2001A;margin-bottom:10px}
.acc .tipo{font-family:Bitter,serif;font-style:italic;font-size:36px;color:#6A6452;margin-bottom:22px}
.acc .tit{font-size:86px;color:#06381F}
.acc .sotto{color:#3A4A41;font-size:38px;max-width:1050px}
.pill{display:inline-flex;align-items:center;gap:14px;background:#00843D;color:#fff;font-weight:900;font-size:28px;letter-spacing:.08em;padding:12px 26px;border-radius:999px;margin-top:30px}
.chip{display:inline-block;background:#FFD60A;color:#06381F;font-weight:900;font-size:26px;letter-spacing:.18em;padding:10px 22px;border-radius:10px;margin-left:16px}
.timbro{position:absolute;right:170px;bottom:250px;border:9px solid #E2001A;color:#E2001A;font-weight:900;font-size:70px;letter-spacing:.14em;padding:14px 40px;border-radius:14px;transform-origin:center;background:rgba(255,255,255,.04)}
.timbro.alto{bottom:auto;top:170px}
.timbro.arancio{border-color:#E67E00;color:#E67E00}
body:not(.chiaro) .timbro{border-color:#FF4A5E;color:#FF4A5E;background:rgba(0,0,0,.25)}
body:not(.chiaro) .timbro.verde{border-color:#9BE15D;color:#9BE15D}
body:not(.chiaro) .timbro.arancio{border-color:#FFB23E;color:#FFB23E}
/* schede */
.schede{display:flex;gap:34px;margin-top:46px;flex-wrap:wrap}
.scheda{flex:1 1 0;min-width:380px;background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.16);border-radius:26px;padding:38px 40px;backdrop-filter:blur(6px)}
.schede.q .scheda{flex:1 1 44%}
.scheda .v{font-family:Bitter,serif;font-weight:800;font-size:104px;line-height:1;color:#FFD60A}
.scheda .v.t{font-size:64px}
.scheda .v.m{font-size:76px;white-space:nowrap;line-height:1.37}
.scheda .l{font-size:34px;font-weight:600;margin-top:18px;line-height:1.22;color:#E6F3EA}
/* elenco */
.voci{margin-top:40px;display:flex;flex-direction:column;gap:22px}
.voce{display:flex;align-items:center;gap:30px;font-size:46px;font-weight:700;background:rgba(255,255,255,.07);border:2px solid rgba(255,255,255,.13);border-radius:22px;padding:24px 34px}
.spunta{flex:0 0 62px;height:62px;border-radius:50%;background:#FFD60A;color:#06381F;display:flex;align-items:center;justify-content:center;font-size:36px;font-weight:900}
/* confronto */
.due{display:flex;gap:40px;margin-top:44px;align-items:stretch}
.lato{flex:1;border-radius:30px;padding:40px 46px;min-height:380px;display:flex;flex-direction:column;justify-content:center}
.lato.r{background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.18)}
.lato.v{background:#E2001A;box-shadow:0 26px 70px rgba(226,0,26,.35)}
.lato .et{font-size:28px;font-weight:800;letter-spacing:.2em;text-transform:uppercase;color:#FFD60A}
.lato .val{font-family:Bitter,serif;font-weight:800;font-size:128px;line-height:1;margin-top:18px}
.lato .val.t{font-size:78px;line-height:1.08}
.lato.r .val{color:#CFE9D8}
.lato.r.neg .val{text-decoration:line-through;text-decoration-color:rgba(255,74,94,.9);text-decoration-thickness:8px}
.lato .nt{font-size:34px;margin-top:20px;line-height:1.2}
.freccia{align-self:center;font-size:110px;color:#FFD60A;font-weight:900}
/* barre */
.barre{margin-top:40px;display:flex;flex-direction:column;gap:22px}
.riga{display:flex;align-items:center;gap:28px}
.riga .et{flex:0 0 520px;font-size:36px;font-weight:700;text-align:right}
.riga .tr{flex:1;height:66px;background:rgba(255,255,255,.08);border-radius:14px;position:relative}
.riga .pi{position:absolute;left:0;top:0;bottom:0;border-radius:14px;background:linear-gradient(90deg,#FFD60A,#FFE873)}
.riga .tx{position:absolute;top:50%;transform:translateY(-50%);font-size:38px;font-weight:900;white-space:nowrap;color:#FFD60A}
/* tabellone */
.tab{display:grid;grid-template-columns:repeat(6,1fr);gap:22px;margin-top:44px}
.cas{background:rgba(255,255,255,.08);border:2px solid rgba(255,214,10,.45);border-radius:20px;padding:24px 20px;min-height:190px}
.cas .d{font-weight:900;font-size:30px;letter-spacing:.14em;color:#FFD60A}
.cas .t{font-family:Bitter,serif;font-weight:700;font-size:32px;line-height:1.15;margin-top:14px}
.cas .ok{margin-top:14px;font-size:20px;font-weight:900;letter-spacing:.16em;color:#9BE15D}
/* frase e finale */
.virg{font-family:Georgia,serif;font-size:260px;line-height:.6;color:#FFD60A;height:120px}
.frase{font-family:Bitter,serif;font-weight:700;font-style:italic;font-size:88px;line-height:1.14;max-width:1560px}
.fonte{font-size:32px;margin-top:38px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;color:#FFD60A}
.fin{align-items:center;text-align:center}
.fin .a{font-family:Bitter,serif;font-weight:800;font-size:150px;line-height:1}
.fin .b{font-family:Bitter,serif;font-weight:800;font-style:italic;font-size:250px;line-height:1.05;color:#FFD60A;margin-top:10px}
.fin .sotto{margin:34px auto 0;font-size:38px}
.chi{align-items:center;text-align:center}
.chi .logone{height:210px;background:#fff;border-radius:30px;padding:22px 40px;box-shadow:0 30px 80px rgba(0,0,0,.4)}
.chi .frase{font-style:normal;font-size:112px;margin:56px auto 0}
.chi .azione{margin-top:40px;font-size:32px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:#FFD60A}
.an{opacity:0}
`;

function timbro(sc, alto) {
  if (!sc.timbro) return "";
  const col = sc.timbro === "BOZZA" ? "arancio" : (["PAGATO", "CONFERMATO", "VINTA"].includes(sc.timbro) ? "verde" : "");
  return `<div class="timbro ${alto ? "alto" : ""} ${col} an" data-a="timbro" data-d="1.15">${esc(sc.timbro)}</div>`;
}

function scenaHTML(b, i, tot) {
  const sc = b.scena, t = sc.tipo;
  const k = sc.kicker ? `<div class="kicker an" data-a="su" data-d="0">${esc(sc.kicker)}</div>` : "";
  let h = "", cl = "", chiaro = false, extra = "";
  if (t === "copertina") { cl = "cop"; const [a, bb] = sc.titolo.split("|");
    h = `<div class="tit an" data-a="su" data-d=".15">${esc(a)}<br><em>${esc(bb)}</em></div><div class="barra an" data-a="larga" data-d=".7" style="width:420px"></div><div class="sotto an" data-a="su" data-d=".95">${esc(sc.sotto)}</div><div class="firma an" data-a="su" data-d="1.2">${esc(sc.firma)}</div>`; }
  else if (t === "capitolo") { cl = "cap";
    h = `<div class="n an" data-a="zoom" data-d=".05">${esc(sc.n)}</div><div>${k}<div class="tit an" data-a="su" data-d=".35">${esc(sc.titolo)}</div><div class="barra an" data-a="larga" data-d=".7"></div><div class="sotto an" data-a="su" data-d=".9">${esc(sc.sotto)}</div></div>`; }
  else if (t === "accordo") { cl = "acc"; chiaro = true;
    h = `<div class="foglio an" data-a="foglio" data-d=".05"><div class="m">${esc(sc.mese)}</div><div class="g">${esc(sc.giorno)}</div><div class="a">${esc(sc.anno)}</div></div>
<div><div class="kicker an" data-a="su" data-d=".3">Firma ${sc.passo} di ${TOT_ACCORDI}${(sc.chip || []).map(c => `<span class="chip">${esc(c)}</span>`).join("")}</div><div class="tipo an" data-a="su" data-d=".4">${esc(sc.etichetta)}</div><div class="tit an" data-a="su" data-d=".5">${esc(sc.titolo)}</div><div class="sotto an" data-a="su" data-d=".75">${esc(sc.sotto)}</div><div class="pill an" data-a="su" data-d=".95">✓ CISL FP</div></div>`;
    extra = timbro(sc, false); }
  else if (t === "numero") { h = `${k}<div class="num ${sc.piccolo ? "piccolo" : ""} an" data-a="zoom" data-d=".12" ${/^[^\d]*[\d.]+(,\d+)? ?€?$/.test(sc.numero) ? `data-conta="${esc(sc.numero)}"` : ""}>${esc(sc.numero)}</div><div class="etichetta an" data-a="su" data-d=".55">${esc(sc.etichetta)}</div>${sc.nota ? `<div class="nota an" data-a="su" data-d=".8">${esc(sc.nota)}</div>` : ""}`;
    extra = timbro(sc, false); }
  else if (t === "schede") { const s = sc.schede || [];
    h = `${k}<div class="tit an" data-a="su" data-d=".08" style="font-size:80px">${esc(sc.titolo)}</div><div class="schede ${s.length === 4 ? "q" : ""}">${s.map((x, j) => `<div class="scheda an" data-a="su" data-d="${.35 + j * .22}"><div class="v ${/[a-zA-Z]{4,}/.test(x[0]) ? "t" : (x[0].length > 7 && s.length >= 3 ? "m" : "")}">${esc(x[0])}</div><div class="l">${esc(x[1])}</div></div>`).join("")}</div>`; }
  else if (t === "elenco") { h = `${k}<div class="tit an" data-a="su" data-d=".08" style="font-size:80px">${esc(sc.titolo)}</div><div class="voci">${(sc.voci || []).map((v, j) => `<div class="voce an" data-a="dx" data-d="${.35 + j * .2}"><div class="spunta">✓</div><div>${esc(v)}</div></div>`).join("")}</div>`;
    extra = timbro(sc, false); }
  else if (t === "confronto") { const l = sc.sinistra || {}, r = sc.destra || {};
    h = `${k}<div class="tit an" data-a="su" data-d=".08" style="font-size:78px">${esc(sc.titolo)}</div><div class="due"><div class="lato r ${sc.neutro ? "" : "neg"} an" data-a="sx" data-d=".35"><div class="et">${esc(l.etichetta)}</div><div class="val ${String(l.valore).length > 9 ? "t" : ""}">${esc(l.valore)}</div><div class="nt">${esc(l.nota)}</div></div><div class="freccia an" data-a="su" data-d=".7">→</div><div class="lato v an" data-a="dx" data-d=".9"><div class="et">${esc(r.etichetta)}</div><div class="val ${String(r.valore).length > 9 ? "t" : ""}">${esc(r.valore)}</div><div class="nt">${esc(r.nota)}</div></div></div>`; }
  else if (t === "barre") { const bb = sc.barre || []; const mx = Math.max(...bb.map(x => Math.abs(+x.valore) || 0), 1);
    h = `${k}<div class="tit an" data-a="su" data-d=".08" style="font-size:76px">${esc(sc.titolo)}</div><div class="barre">${bb.map((x, j) => { const p = Math.max(4, 100 * Math.abs(+x.valore) / mx) * .78;
      return `<div class="riga"><div class="et an" data-a="su" data-d="${.25 + j * .12}">${esc(x.etichetta)}</div><div class="tr"><div class="pi an" data-a="cresce" data-d="${.35 + j * .12}" style="width:${p}%"></div><div class="tx an" data-a="su" data-d="${.75 + j * .12}" style="left:calc(${p}% + 22px)">${esc(x.testo)}</div></div></div>`; }).join("")}</div>`; }
  else if (t === "tabellone") { h = `${k}<div class="tit an" data-a="su" data-d=".08" style="font-size:84px">${esc(sc.titolo)}</div><div class="tab">${(sc.caselle || []).map((c, j) => `<div class="cas an" data-a="zoom" data-d="${.4 + j * .13}"><div class="d">${esc(c[0])}</div><div class="t">${esc(c[1])}</div><div class="ok">✓ FIRMATO</div></div>`).join("")}</div>`; }
  else if (t === "frase") h = `<div class="virg an" data-a="su" data-d="0">“</div><div class="frase an" data-a="su" data-d=".2">${esc(sc.frase)}</div>${sc.fonte ? `<div class="fonte an" data-a="su" data-d=".7">${esc(sc.fonte)}</div>` : ""}`;
  else if (t === "finale") { cl = "fin"; const [a, bb] = sc.frase.split("|");
    h = `<div class="a an" data-a="su" data-d=".1">${esc(a)}</div><div class="sotto an" data-a="su" data-d=".6">${esc(sc.sotto)}</div><div class="b an" data-a="zoom" data-d="1.5">${esc(bb)}</div>`; }
  else if (t === "chiusura") { cl = "chi";
    h = `<img class="logone an" data-a="zoom" data-d=".05" src="${LOGO}"><div class="frase an" data-a="su" data-d=".45">${esc(sc.frase)}</div><div class="azione an" data-a="su" data-d=".85">${esc(sc.azione)}</div>`; }
  const fondo = chiaro ? `<div class="carta"></div>` : (sc.foto ? `<div class="bg" style="background-image:url('${img(sc.foto)}')"></div><div class="velo"></div>` : `<div class="fondo"></div>`);
  const pall = sc.passo ? `<span class="pallini">${Array.from({ length: TOT_ACCORDI }, (_, j) => `<i class="${j < sc.passo ? "on" : ""} ${j === sc.passo - 1 ? "ora" : ""}"></i>`).join("")}</span>` : `<span>Un anno al tavolo · CISL FP Padova Rovigo</span>`;
  return `<!doctype html><html><head><meta charset="utf-8"><style>${CSS}</style></head><body class="${chiaro ? "chiaro" : ""}">
${fondo}
<div class="testata"><img class="logo" src="${LOGO}">${pall}</div>
<div class="wrap ${cl}">${h}</div>${extra}
<div class="prog" style="width:${(100 * (i + 1) / tot).toFixed(2)}%"></div>
<div class="sub"></div></body></html>`;
}

function applica(t) {
  const ease = x => 1 - Math.pow(1 - Math.min(Math.max(x, 0), 1), 3);
  for (const el of document.querySelectorAll(".an")) {
    const d = +el.dataset.d || 0, p = ease((t - d) / 0.6), a = el.dataset.a;
    el.style.opacity = p;
    if (a === "su") el.style.transform = `translateY(${(1 - p) * 50}px)`;
    if (a === "dx") el.style.transform = `translateX(${(1 - p) * 90}px)`;
    if (a === "sx") el.style.transform = `translateX(${-(1 - p) * 90}px)`;
    if (a === "zoom") el.style.transform = `scale(${0.84 + 0.16 * p})`;
    if (a === "foglio") el.style.transform = `translateY(${-(1 - p) * 120}px) rotate(${-4 + 2 * p}deg)`;
    if (a === "larga") { el.style.transform = `scaleX(${p})`; el.style.transformOrigin = "left"; }
    if (a === "cresce") { el.style.transform = `scaleX(${p})`; el.style.transformOrigin = "left"; el.style.opacity = 1; }
    if (a === "timbro") { const q = Math.min(Math.max((t - d) / 0.28, 0), 1); el.style.opacity = q > 0 ? 1 : 0;
      el.style.transform = `rotate(-9deg) scale(${2.6 - 1.6 * (1 - Math.pow(1 - q, 3))})`; }
    if (el.dataset.conta) {
      const m = el.dataset.conta.match(/^([^\d]*)([\d.]+(?:,\d+)?)(.*)$/);
      if (m) { const raw = m[2].replace(/\./g, "").replace(",", "."), v = parseFloat(raw), dec = (m[2].split(",")[1] || "").length;
        const cur = v * ease((t - d) / 1.3);
        let s = cur.toFixed(dec).replace(".", ",");
        const [ip, dp] = s.split(","); s = ip.replace(/\B(?=(\d{3})+(?!\d))/g, ".") + (dp ? "," + dp : "");
        el.textContent = m[1] + s + m[3]; }
    }
  }
}

const tutti = JSON.parse(process.env.TOTALE || "0") || blocchi.length, base = +(process.env.BASE || 0);
const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1920, height: 1080 } });
for (let i = 0; i < blocchi.length; i++) {
  const b = blocchi[i];
  const dir = path.join(OUT, b.id);
  fs.mkdirSync(dir, { recursive: true });
  const html = path.join(dir, "scena.html");
  fs.writeFileSync(html, scenaHTML(b, base + i, tutti));
  await page.goto("file://" + path.resolve(html));
  await page.evaluate(() => document.fonts.ready);
  for (let f = 0; f <= N; f++) {
    await page.evaluate(applica, f / fps);
    await page.screenshot({ path: path.join(dir, `f${String(f).padStart(4, "0")}.png`) });
  }
  process.stdout.write(`${b.id} `);
}
console.log("\nfatto:", blocchi.length, "scene");
await browser.close();
