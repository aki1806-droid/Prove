// Statistiche — tutti i numeri della sede. Solo per il team.
// I grafici sono SVG disegnati qui (nessuna libreria): linee e aree, colonne, barre, pile, imbuto, ciambella, linee in miniatura.
// Colori presi solo dalle variabili di app.css, così seguono i colori scelti dall'amministratore.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, avviso, conferma} = App;
  App.icone.statistiche = "M3 3v18h18M7 15l4-5 3 3 5-7";

  // ------------------------------------------------------------------ stile (solo misure e variabili del tema)
  const CSS = `
  .stt svg text{font-variant-numeric:tabular-nums;font-family:inherit}
  .stt-barra{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center;padding:12px 14px;margin-bottom:8px}
  .stt-per{display:flex;flex-wrap:wrap;gap:6px}
  .stt-date{display:flex;flex-wrap:wrap;gap:8px;align-items:center;font-size:13.5px;color:var(--mut)}
  .stt-date input{padding:5px 8px}
  .stt-int{display:inline-flex;gap:8px;align-items:center;font-size:14px;cursor:pointer;user-select:none}
  .stt-int input{appearance:none;-webkit-appearance:none;width:36px;height:20px;border-radius:999px;background:var(--bordo);position:relative;cursor:pointer;margin:0;flex:none;transition:background .15s}
  .stt-int input::after{content:"";position:absolute;left:2px;top:2px;width:16px;height:16px;border-radius:50%;background:var(--card);box-shadow:0 1px 2px rgba(0,0,0,.25);transition:transform .15s}
  .stt-int input:checked{background:var(--verde)}.stt-int input:checked::after{transform:translateX(16px)}
  .stt-riga{color:var(--mut);font-size:13px;margin:0 2px 18px;display:flex;flex-wrap:wrap;gap:4px 14px;align-items:center}
  .stt-riga b{color:var(--ink);font-weight:600}
  .stt-sez{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap;margin:26px 0 12px}.stt-sez small{color:var(--mut)}
  .stt-kpi{display:grid;grid-template-columns:repeat(auto-fill,minmax(168px,1fr));gap:12px;margin-bottom:14px}.stt-kpi.pieno{grid-template-columns:repeat(auto-fit,minmax(168px,1fr))}
  .stt-k{background:var(--card);border:1px solid var(--bordo);border-radius:var(--r);padding:14px 16px 12px;min-width:0;display:flex;flex-direction:column;gap:2px;position:relative}
  .stt-k[data-vista]{cursor:pointer;transition:border-color .12s,box-shadow .12s}.stt-k[data-vista]:hover{border-color:var(--verde);box-shadow:var(--ombra)}
  .stt-kt{color:var(--mut);font-size:13px;line-height:1.3}
  .stt-kv{display:flex;align-items:baseline;gap:8px;flex-wrap:wrap}
  .stt-kv b{font-size:29px;font-weight:800;letter-spacing:-.02em;font-variant-numeric:tabular-nums;line-height:1.15}
  .stt-kv b small{font-size:16px;font-weight:700;color:var(--mut);margin-left:1px}
  .stt-k.attenzione .stt-kv b{color:var(--rosso)}
  .stt-kn{font-size:12.5px;color:var(--mut);line-height:1.35}
  .stt-k .stt-tela{margin-top:auto;padding-top:8px;height:44px}
  .stt-fermo{margin-top:auto;padding-top:8px;font-size:12px;color:var(--mut);opacity:.8}
  .stt-d{display:inline-flex;align-items:center;gap:3px;font-size:12.5px;font-weight:700;padding:1px 7px;border-radius:999px;font-variant-numeric:tabular-nums;white-space:nowrap}
  .stt-d.su{background:var(--verde2);color:var(--verde)}.stt-d.giu{background:var(--rosso2);color:var(--rosso)}.stt-d.nuovo{background:var(--blu2);color:var(--blu)}.stt-d.pari{background:var(--grigio2);color:var(--mut)}
  .stt.senza .stt-d,.stt.senza .stt-prima{display:none}
  .stt-come{background:none;border:0;padding:0;font:inherit;font-size:11.5px;color:var(--mut);text-decoration:underline dotted;text-underline-offset:2px;cursor:help;text-align:left;align-self:flex-start}
  .stt-griglia{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-bottom:14px}
  .stt-g{margin:0!important;display:flex;flex-direction:column;min-width:0}.stt-g.largo{grid-column:1/-1}
  @media(max-width:860px){.stt-griglia{grid-template-columns:minmax(0,1fr)}}
  .stt-gt{display:flex;gap:8px;align-items:baseline;justify-content:space-between;flex-wrap:wrap;margin-bottom:10px}.stt-gt h3{font-size:15.5px}
  .stt-leg{display:flex;flex-wrap:wrap;gap:4px 14px;font-size:12.5px;color:var(--mut);margin:0 0 8px;padding:0;list-style:none}
  .stt-leg i,.stt-cl i{display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:6px;flex:none}
  .stt-tela{min-width:0;width:100%}.stt-tela svg{display:block;overflow:visible;max-width:100%}
  .stt-tela svg:focus-visible{outline:2px solid var(--verde);outline-offset:4px;border-radius:6px}
  .stt-nota{font-size:12px;color:var(--mut);margin:10px 0 0;line-height:1.45}.stt-nota b{font-weight:600}
  .stt-dati{margin-top:8px;font-size:12.5px}.stt-dati summary{cursor:pointer;color:var(--mut);width:max-content}.stt-dati .tw{max-height:240px;overflow:auto;margin-top:6px;border:1px solid var(--bordo);border-radius:10px}
  .stt-dati table{font-size:13px}.stt-dati th{position:sticky;top:0;background:var(--card)}
  .stt-vuoto{border:1.5px dashed var(--bordo);border-radius:12px;padding:26px 16px;text-align:center;color:var(--mut);font-size:13.5px;display:flex;flex-direction:column;align-items:center;gap:8px;flex:1;justify-content:center;min-height:150px}
  .stt-vuoto svg{opacity:.45}
  .stt-grande{background:var(--card);border:1px solid var(--bordo);border-radius:var(--r);padding:44px 20px;text-align:center;display:flex;flex-direction:column;align-items:center;gap:10px}
  .stt-grande .stt-ic{width:56px;height:56px;border-radius:16px;background:var(--verde2);color:var(--verde);display:grid;place-items:center}
  .stt-grande b{font-size:18px}.stt-grande p{margin:0;color:var(--mut);max-width:52ch}
  .stt-tab .tw{max-height:440px;overflow:auto}.stt-tab th{position:sticky;top:0;background:var(--card);z-index:1}
  .stt-tip{position:fixed;z-index:120;pointer-events:none;background:var(--ink);color:#fff;border-radius:10px;padding:8px 11px;font-size:12.5px;line-height:1.45;max-width:min(300px,86vw);box-shadow:var(--ombra);font-variant-numeric:tabular-nums;white-space:pre-line}
  .stt-tip b{display:block;font-weight:700;margin-bottom:1px}
  .stt-hit{fill:transparent}.stt-b .stt-on{opacity:0;pointer-events:none}.stt-b:hover .stt-on,.stt-b.stt-foc .stt-on{opacity:1}
  .stt-b:hover .stt-hit.pieno,.stt-b.stt-foc .stt-hit.pieno{fill:var(--grigio2)}
  .stt-m{transition:opacity .12s}.stt-m:hover,.stt-m.stt-foc{opacity:.78}
  .stt-ciam{display:flex;gap:18px;align-items:center;flex-wrap:wrap;justify-content:center}.stt-cl{list-style:none;margin:0;padding:0;flex:1;min-width:170px;font-size:13.5px}
  .stt-cl li{display:flex;align-items:center;gap:4px;padding:5px 0;border-bottom:1px solid var(--grigio2)}.stt-cl li:last-child{border:0}.stt-cl span{flex:1;min-width:0}.stt-cl b{font-variant-numeric:tabular-nums}.stt-cl small{min-width:44px;text-align:right;font-variant-numeric:tabular-nums}
  .stt-pesi{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:6px 18px;margin:12px 0 0}
  .stt-pesi label{display:flex;align-items:center;gap:8px;justify-content:space-between;font-size:14px;padding:5px 0;border-bottom:1px solid var(--grigio2)}
  .stt-pesi input{width:64px;text-align:right;padding:4px 8px;font-variant-numeric:tabular-nums}.stt-pesi b{font-variant-numeric:tabular-nums;background:var(--verde2);color:var(--verde);border-radius:8px;padding:1px 9px}
  .stt-liste{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px}.stt-liste>.card{margin:0;display:flex;flex-direction:column}
  .stt-ln{font-size:34px;font-weight:800;letter-spacing:-.02em;font-variant-numeric:tabular-nums;line-height:1.1;margin:6px 0 2px}
  .stt-pers{list-style:none;margin:10px 0 0;padding:0;font-size:14px}.stt-pers li{display:flex;gap:10px;align-items:center;padding:7px 0;border-top:1px solid var(--grigio2)}
  .stt-pers span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.stt-pers small{display:block;font-size:12px;overflow:hidden;text-overflow:ellipsis}
  .stt-pt{font-weight:700;font-variant-numeric:tabular-nums;min-width:34px;text-align:right}
  .stt-csv{list-style:none;margin:10px 0 0;padding:0;display:grid;grid-template-columns:repeat(auto-fill,minmax(230px,1fr));gap:8px}
  @media(max-width:520px){.stt-kpi{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.stt-k{padding:12px 12px 10px}.stt-kv b{font-size:24px}.stt-barra{padding:10px}}
  @media(prefers-reduced-motion:reduce){.stt-int input,.stt-int input::after{transition:none}}`;
  if (!$("#stt-css")) { const s = document.createElement("style"); s.id = "stt-css"; s.textContent = CSS; document.head.append(s); }

  // ------------------------------------------------------------------ numeri, date, colori
  const COL = {verde: "var(--verde)", blu: "var(--blu)", oro: "var(--oro)", rosso: "var(--rosso)", mut: "var(--mut)",
    mut2: "color-mix(in srgb, var(--mut) 36%, var(--card))", verde3: "color-mix(in srgb, var(--verde) 52%, var(--card))"};
  const GIRO = ["verde", "blu", "oro", "mut", "verde3", "mut2"];
  const col = c => COL[c] || COL.verde;
  const MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];
  const MESI_L = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  function num(v, dec) {
    if (v === null || v === undefined || v === "") return "—";
    const d = dec !== undefined ? dec : (Number.isInteger(+v) ? 0 : 1);
    const [a, b] = Math.abs(+v).toFixed(d).split(".");
    return (+v < 0 ? "−" : "") + a.replace(/\B(?=(\d{3})+(?!\d))/g, ".") + (b ? "," + b : "");
  }
  const breve = t => { const [, m, g] = t.split("-"); return `${+g} ${MESI[+m - 1]}`; };
  const etX = (t, passo) => passo === "mese" ? `${MESI[+t.slice(5, 7) - 1]} ${t.slice(2, 4)}` : breve(t);
  const etLunga = (t, passo) => passo === "mese" ? `${MESI_L[+t.slice(5, 7) - 1]} ${t.slice(0, 4)}` : passo === "settimana" ? `Settimana dal ${data(t)}` : data(t);
  const tronca = (s, n) => { s = String(s); return s.length > n ? s.slice(0, Math.max(1, n - 1)).trimEnd() + "…" : s; };
  function scala(m) {
    const grezzo = Math.max(m, 1) / 4, p = Math.pow(10, Math.floor(Math.log10(grezzo)));
    const st = Math.max(1, [1, 2, 5, 10].map(k => k * p).find(k => k >= grezzo)), top = Math.max(st, Math.ceil(m / st) * st), passi = [];
    for (let v = 0; v <= top + 1e-9; v += st) passi.push(Math.round(v));
    return {max: top, passi};
  }
  const ICO_VUOTO = `<svg width="34" height="34" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 3v18h18"/><path d="M7 16h.01M11 16h.01M15 16h.01M19 16h.01"/></svg>`;

  // ------------------------------------------------------------------ fumetto dei grafici (passaggio del puntatore, tocco, tastiera)
  let tip = null, tipEl = null, tipFermo = false;   // tipFermo: aperto con la tastiera o da un bottone, resta agganciato all'elemento
  function mostraTip(el, x, y) {
    tipEl = el; tipFermo = x === undefined;
    if (!tip) { tip = document.createElement("div"); tip.className = "stt-tip"; tip.setAttribute("role", "tooltip"); }
    if (!tip.isConnected) (document.querySelector("dialog[open]") || document.body).append(tip);
    const [t, ...resto] = (el.getAttribute("data-tip") || "").split("\n");
    tip.innerHTML = ""; const b = document.createElement("b"); b.textContent = t; tip.append(b, resto.join("\n"));
    tip.hidden = false;
    const r = el.getBoundingClientRect(), L = tip.offsetWidth, A = tip.offsetHeight;
    if (x === undefined) { x = r.left + r.width / 2; y = r.top; }
    let sx = x - L / 2, su = Math.min(y, r.top + 4) - A - 10;
    if (su < 6) su = Math.min(window.innerHeight - A - 6, Math.max(y, r.bottom) + 14);
    tip.style.left = Math.max(6, Math.min(window.innerWidth - L - 6, sx)) + "px"; tip.style.top = Math.max(6, su) + "px";
  }
  const nascondiTip = () => { if (tip) tip.hidden = true; tipEl = null; $$(".stt-foc").forEach(e => e.classList.remove("stt-foc")); };
  const scorri = () => { if (!tip || tip.hidden) return; if (tipFermo && tipEl && tipEl.isConnected) mostraTip(tipEl); else nascondiTip(); };
  if (!window.__stTip) {
    window.__stTip = true;
    document.addEventListener("pointerover", e => { const el = e.target.closest && e.target.closest("[data-tip]"); if (el) mostraTip(el, e.clientX, e.clientY); });
    document.addEventListener("pointermove", e => { if (e.pointerType !== "mouse") return; const el = e.target.closest && e.target.closest("[data-tip]"); if (el) mostraTip(el, e.clientX, e.clientY); });
    document.addEventListener("pointerout", e => { const el = e.target.closest && e.target.closest("[data-tip]"); if (el && e.pointerType === "mouse") nascondiTip(); });
    document.addEventListener("pointerdown", e => { if (!(e.target.closest && e.target.closest("[data-tip]"))) nascondiTip(); });
    document.addEventListener("click", e => { const el = e.target.closest && e.target.closest("button[data-tip]"); if (el) { e.stopPropagation(); mostraTip(el); } }, true);
    document.addEventListener("focusin", e => {
      const el = e.target;
      if (el.matches && el.matches("button[data-tip]")) mostraTip(el);
      else if (el.matches && el.matches("svg.stt-svg")) { const p = $$("[data-tip]", el); if (!p.length) return; const i = el.dataset.fine === "1" ? p.length - 1 : 0; el.dataset.i = i; p[i].classList.add("stt-foc"); mostraTip(p[i]); }
    });
    document.addEventListener("focusout", e => { if (e.target.matches && e.target.matches("svg.stt-svg, button[data-tip]")) nascondiTip(); });
    document.addEventListener("keydown", e => {
      const el = e.target; if (!(el.matches && el.matches("svg.stt-svg"))) return;
      const passo = {ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1}[e.key]; if (e.key === "Escape") return nascondiTip(); if (!passo) return;
      const p = $$("[data-tip]", el); if (!p.length) return; e.preventDefault();
      const i = Math.max(0, Math.min(p.length - 1, (+el.dataset.i || 0) + passo)); el.dataset.i = i;
      p.forEach(x => x.classList.remove("stt-foc")); p[i].classList.add("stt-foc"); mostraTip(p[i]);
    });
    window.addEventListener("scroll", scorri, true); window.addEventListener("hashchange", nascondiTip);
  }

  // ------------------------------------------------------------------ i grafici: ognuno riceve i dati e la larghezza vera del riquadro
  const svg = (w, h, aria, dentro, fine) => `<svg class="stt-svg" width="${w}" height="${h}" viewBox="0 0 ${w} ${h}" role="img" tabindex="0" aria-label="${esc(aria)}" ${fine ? 'data-fine="1"' : ""}>${dentro}</svg>`;
  const T = (x, y, t, o = {}) => `<text x="${x.toFixed(1)}" y="${y.toFixed(1)}" text-anchor="${o.a || "start"}" style="fill:var(--${o.ink ? "ink" : "mut"});font-size:${o.s || 11.5}px;font-weight:${o.b ? 700 : 400}">${esc(t)}</text>`;
  const sopra = (x, y, w, h, r) => { r = Math.max(0, Math.min(r, w / 2, h)); return `M${x},${y + h}V${y + r}a${r},${r} 0 0 1 ${r},-${r}h${w - 2 * r}a${r},${r} 0 0 1 ${r},${r}V${y + h}z`; };

  function gTempo(s, w) {
    const n = s.x.length, barre = s.forma === "barre", pila = !!s.pila, H = w < 480 ? 196 : s.largo ? 264 : 232;
    const tot = s.x.map((_, i) => s.serie.reduce((a, r) => a + (r.valori[i] || 0), 0));
    const sc = scala(Math.max(1, ...(pila ? tot : s.serie.flatMap(r => r.valori))));
    const ml = 12 + Math.max(...sc.passi.map(v => num(v).length)) * 6.4, mr = barre ? 6 : 14, mt = 20, mb = 26, pw = w - ml - mr, ph = H - mt - mb, banda = pw / n;
    const X = i => barre ? ml + banda * (i + .5) : n > 1 ? ml + pw * i / (n - 1) : ml + pw / 2, Y = v => mt + ph - ph * v / sc.max;
    let o = "";
    sc.passi.forEach(v => { o += `<line x1="${ml}" x2="${w - mr}" y1="${Y(v)}" y2="${Y(v)}" style="stroke:var(--${v ? "bordo" : "mut"});stroke-opacity:${v ? 1 : .45}" stroke-width="1"/>` + T(ml - 7, Y(v) + 4, num(v), {a: "end"}); });
    const quante = Math.max(2, Math.floor(pw / 66)), idx = n <= quante ? s.x.map((_, i) => i) : [...new Set(Array.from({length: quante}, (_, j) => Math.round(j * (n - 1) / (quante - 1))))];
    idx.forEach(i => { const x = X(i); o += T(x, H - 7, etX(s.x[i], s.passo), {a: x - 24 < 0 ? "start" : x + 24 > w ? "end" : "middle"}); });
    const fum = i => etLunga(s.x[i], s.passo) + "\n" + s.serie.map(r => `${r.nome}: ${num(r.valori[i] || 0)}`).join("\n") + (pila && s.serie.length > 1 ? `\nIn tutto: ${num(tot[i])}` : "");
    if (barre) {
      const bw = Math.max(1, Math.min(banda * .72, 30));
      let hit = "", segni = "";
      for (let i = 0; i < n; i++) {
        hit += `<g class="stt-b" data-tip="${esc(fum(i))}"><rect class="stt-hit pieno" x="${(ml + banda * i).toFixed(1)}" y="${mt - 4}" width="${banda.toFixed(1)}" height="${ph + 4}" rx="3"/></g>`;
        let base = 0; const piene = s.serie.filter(r => r.valori[i] > 0);
        piene.forEach((r, k) => { const v = r.valori[i], y1 = Y(base + v), h = Math.max(1, Y(base) - y1 - (k && bw > 3 ? 1.5 : 0)), ult = k === piene.length - 1;
          segni += ult ? `<path d="${sopra(+(X(i) - bw / 2).toFixed(1), +y1.toFixed(1), +bw.toFixed(1), +h.toFixed(1), 3)}" style="fill:${col(r.colore)}"/>` : `<rect x="${(X(i) - bw / 2).toFixed(1)}" y="${y1.toFixed(1)}" width="${bw.toFixed(1)}" height="${h.toFixed(1)}" style="fill:${col(r.colore)}"/>`;
          base += pila ? v : 0; });
      }
      o += hit + `<g style="pointer-events:none">${segni}</g>`;
    } else {
      s.serie.forEach(r => {
        const p = r.valori.map((v, i) => `${X(i).toFixed(1)},${Y(v || 0).toFixed(1)}`);
        if (s.forma === "area" && s.serie.length === 1 && n > 1) o += `<path d="M${X(0)},${Y(0)}L${p.join("L")}L${X(n - 1)},${Y(0)}z" style="fill:${col(r.colore)};opacity:.13"/>`;
        if (n > 1) o += `<polyline points="${p.join(" ")}" fill="none" style="stroke:${col(r.colore)}" stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>`;
      });
      const lw = n > 1 ? pw / (n - 1) : pw;
      for (let i = 0; i < n; i++) o += `<g class="stt-b" data-tip="${esc(fum(i))}"><rect class="stt-hit" x="${Math.max(ml, X(i) - lw / 2).toFixed(1)}" y="${mt - 4}" width="${Math.max(2, Math.min(lw, w - mr - Math.max(ml, X(i) - lw / 2))).toFixed(1)}" height="${ph + 4}"/>
        <g class="stt-on"><line x1="${X(i)}" x2="${X(i)}" y1="${mt - 4}" y2="${mt + ph}" style="stroke:var(--mut)" stroke-width="1" stroke-dasharray="3 3"/>${s.serie.map(r => `<circle cx="${X(i)}" cy="${Y(r.valori[i] || 0)}" r="4" style="fill:${col(r.colore)};stroke:var(--card)" stroke-width="2"/>`).join("")}</g></g>`;
      // il punto finale in evidenza, con il suo valore se la serie è una sola
      s.serie.forEach(r => { const v = r.valori[n - 1] || 0; o += `<circle cx="${X(n - 1)}" cy="${Y(v)}" r="4.5" style="fill:${col(r.colore)};stroke:var(--card);pointer-events:none" stroke-width="2"/>`;
        if (s.serie.length === 1) o += `<g style="pointer-events:none">${T(X(n - 1) - (n > 1 ? 2 : -10), Y(v) - 10, num(v), {a: n > 1 ? "end" : "start", ink: 1, b: 1, s: 12.5})}</g>`; });
    }
    const mass = Math.max(...tot), iMass = tot.indexOf(mass);
    const aria = `${s.titolo}. ` + s.serie.map(r => s.cumulato ? `${r.nome}: da ${num(r.valori[0])} a ${num(r.valori[n - 1])}` : `${r.nome}: ${num(r.valori.reduce((a, b) => a + b, 0))} in tutto`).join("; ")
      + (s.cumulato ? "." : `. Punto più alto: ${num(mass)}, ${etLunga(s.x[iMass], s.passo)}.`) + " Con le frecce si scorrono i valori.";
    return svg(w, H, aria, o, true);
  }

  function gBarre(s, w) {
    const voci = s.voci, mass = s.massimo || Math.max(...voci.map(v => v.valore || 0), 1), riga = 42, u = s.unita === "%" ? "%" : "";
    let o = "";
    voci.forEach((v, i) => {
      const y = i * riga, val = v.valore === null || v.valore === undefined ? "—" : num(v.valore) + u, lv = val.length * 7.6 + 10;
      const pieno = Math.max(v.valore ? 4 : 0, (w * Math.min(v.valore || 0, mass)) / mass);
      o += `<g class="stt-b stt-m" data-tip="${esc(v.nome + "\n" + val + (s.unita && !u ? " " + s.unita : "") + (v.dettaglio ? "\n" + v.dettaglio : ""))}"><rect class="stt-hit" x="0" y="${y}" width="${w}" height="${riga - 4}"/>
        ${T(0, y + 14, tronca(v.nome, Math.floor((w - lv) / 6.5)), {ink: 1, s: 13})}${T(w, y + 14, val, {a: "end", ink: 1, b: 1, s: 13})}
        <rect x="0" y="${y + 22}" width="${w}" height="9" rx="4.5" style="fill:var(--grigio2)"/>${pieno ? `<rect x="0" y="${y + 22}" width="${pieno.toFixed(1)}" height="9" rx="4.5" style="fill:${col(v.colore)}"/>` : ""}</g>`;
    });
    const ord = [...voci].filter(v => v.valore).sort((a, b) => b.valore - a.valore);
    return svg(w, voci.length * riga - 6, `${s.titolo}. ` + (ord.length ? `La voce più alta è ${ord[0].nome} con ${num(ord[0].valore)}${u}. ` : "") + `${voci.length} voci. Con le frecce si scorrono i valori.`, o);
  }

  function spezza(t, n, righe) {
    const out = []; let r = "";
    String(t).split(/\s+/).forEach(p => { if ((r + " " + p).trim().length <= n) r = (r + " " + p).trim(); else { if (r) out.push(r); r = p; } });
    if (r) out.push(r);
    if (out.length > righe) { out.length = righe; out[righe - 1] = tronca(out[righe - 1] + "…", n); }
    return out.map(x => tronca(x, n));
  }
  function gColonne(s, w) {
    const voci = s.voci, n = voci.length, sc = scala(Math.max(...voci.map(v => v.valore || 0), 1));
    const ml = 12 + Math.max(...sc.passi.map(v => num(v).length)) * 6.4, mr = 4, mt = 24, pw = w - ml - mr, banda = pw / n, bw = Math.max(4, Math.min(banda * .62, 64));
    const car = Math.max(2, Math.floor((banda - 4) / 6.1)), etich = voci.map(v => v.breve && (banda < 70 || v.breve.length <= 3) ? [v.breve] : spezza(v.breve && banda < 110 ? v.breve : v.nome.replace(/^Lezione \d+: /, ""), car, 3));
    const righe = Math.max(...etich.map(e => e.length)), mb = 10 + righe * 13, H = (w < 480 ? 180 : 214) + mb, ph = H - mt - mb, Y = v => mt + ph - ph * v / sc.max;
    let o = "";
    sc.passi.forEach(v => { o += `<line x1="${ml}" x2="${w - mr}" y1="${Y(v)}" y2="${Y(v)}" style="stroke:var(--${v ? "bordo" : "mut"});stroke-opacity:${v ? 1 : .45}"/>` + T(ml - 7, Y(v) + 4, num(v), {a: "end"}); });
    voci.forEach((v, i) => {
      const x = ml + banda * (i + .5), val = v.valore || 0, y = Y(val), h = mt + ph - y;
      o += `<g class="stt-b stt-m" data-tip="${esc(v.nome + "\n" + num(val) + (s.unita ? " " + s.unita : "") + (v.dettaglio ? "\n" + v.dettaglio : ""))}"><rect class="stt-hit pieno" x="${(ml + banda * i).toFixed(1)}" y="${mt - 16}" width="${banda.toFixed(1)}" height="${ph + 16}" rx="4"/>
        ${val ? `<path d="${sopra(+(x - bw / 2).toFixed(1), +y.toFixed(1), +bw.toFixed(1), +Math.max(h, 1).toFixed(1), 4)}" style="fill:${col(v.colore)}"/>` : ""}
        ${T(x, y - 6, num(val), {a: "middle", ink: 1, b: 1, s: 12})}${etich[i].map((r, k) => T(x, mt + ph + 16 + k * 13, r, {a: "middle"})).join("")}</g>`;
    });
    return svg(w, H, `${s.titolo}. ` + voci.map(v => `${v.nome}: ${num(v.valore || 0)}`).join("; ") + ".", o);
  }

  function gImbuto(s, w) {
    const p = s.passi, base = p[0].valore || 1, riga = 84, lmax = Math.min(w, 560), cx = w / 2, op = [1, .72, .46, .3];
    let o = "";
    p.forEach((v, i) => {
      const y = i * riga, l = Math.max(lmax * v.valore / base, v.valore ? 8 : 2), quota = i ? (p[i - 1].valore ? v.valore * 100 / p[i - 1].valore : null) : null;
      if (i) { const lp = Math.max(lmax * p[i - 1].valore / base, 8);
        o += `<path d="M${cx - lp / 2},${y - riga + 46}L${cx + lp / 2},${y - riga + 46}L${cx + l / 2},${y + 22}L${cx - l / 2},${y + 22}z" style="fill:var(--verde);opacity:.09"/>`
          + T(cx, y - 9, quota === null ? "—" : `▼ passa il ${num(quota, 1)}%`, {a: "middle", s: 12, ink: 1, b: 1}); }
      o += `<g class="stt-b stt-m" data-tip="${esc(v.nome + "\n" + num(v.valore) + " persone" + (i ? `\n${quota === null ? "—" : num(quota, 1) + "%"} del passo prima\n${num(v.valore * 100 / base, 1)}% di tutto l'archivio` : ""))}">
        <rect class="stt-hit" x="0" y="${y + 4}" width="${w}" height="44"/>${T(cx - lmax / 2, y + 16, v.nome, {ink: 1, s: 13})}${T(cx + lmax / 2, y + 16, num(v.valore), {a: "end", ink: 1, b: 1, s: 13})}
        <rect x="${(cx - l / 2).toFixed(1)}" y="${y + 22}" width="${l.toFixed(1)}" height="24" rx="5" style="fill:var(--verde);opacity:${op[i] || .3}"/></g>`;
    });
    return svg(w, p.length * riga - 34, `${s.titolo}. ` + p.map((v, i) => `${v.nome}: ${num(v.valore)}` + (i && p[i - 1].valore ? ` (${num(v.valore * 100 / p[i - 1].valore, 1)}% del passo prima)` : "")).join("; ") + ".", o);
  }

  function gCiambella(s, w) {
    const voci = s.voci.map((v, i) => ({...v, colore: v.colore || GIRO[i % GIRO.length]})), tot = voci.reduce((a, v) => a + (v.valore || 0), 0);
    const D = Math.min(168, Math.max(120, w - 20)), r = D / 2 - 13, C = 2 * Math.PI * r, piene = voci.filter(v => v.valore > 0), stacco = piene.length > 1 ? 2.5 : 0;
    let giro = 0, o = `<circle cx="${D / 2}" cy="${D / 2}" r="${r}" fill="none" style="stroke:var(--grigio2)" stroke-width="20"/>`;
    piene.forEach(v => { const l = C * v.valore / tot;
      o += `<circle class="stt-m" data-tip="${esc(`${v.nome}\n${num(v.valore)} · ${num(v.valore * 100 / tot, 1)}%`)}" cx="${D / 2}" cy="${D / 2}" r="${r}" fill="none" style="stroke:${col(v.colore)}" stroke-width="20" stroke-dasharray="${Math.max(l - stacco, .5).toFixed(2)} ${(C - Math.max(l - stacco, .5)).toFixed(2)}" stroke-dashoffset="${(-giro).toFixed(2)}" transform="rotate(-90 ${D / 2} ${D / 2})"/>`; giro += l; });
    o += T(D / 2, D / 2 + 3, num(tot), {a: "middle", ink: 1, b: 1, s: 26}) + T(D / 2, D / 2 + 21, s.centro || "in tutto", {a: "middle", s: 12});
    return `<div class="stt-ciam">${svg(D, D, `${s.titolo}. In tutto ${num(tot)}. ` + voci.map(v => `${v.nome}: ${num(v.valore)}`).join("; ") + ".", o)}
      <ul class="stt-cl">${voci.map(v => `<li><i style="background:${col(v.colore)}"></i><span>${esc(v.nome)}</span><b>${num(v.valore)}</b><small class="mut">${tot ? num(v.valore * 100 / tot, 1) + "%" : "—"}</small></li>`).join("")}</ul></div>`;
  }

  function gSpark(s, w) {
    const v = s.valori, n = v.length, H = 36, mass = Math.max(...v, 1), min = s.cumulato ? Math.min(...v) : 0, X = i => n > 1 ? 3 + (w - 9) * i / (n - 1) : w / 2, Y = x => 5 + (H - 10) * (1 - (x - min) / Math.max(mass - min, 1));
    const p = v.map((x, i) => `${X(i).toFixed(1)},${Y(x).toFixed(1)}`);
    return `<svg width="${w}" height="${H}" viewBox="0 0 ${w} ${H}" aria-hidden="true">${n > 1 ? `<path d="M${X(0)},${H}L${p.join("L")}L${X(n - 1)},${H}z" style="fill:var(--verde);opacity:.1"/><polyline points="${p.join(" ")}" fill="none" style="stroke:var(--verde)" stroke-width="1.8" stroke-linejoin="round" stroke-linecap="round"/>` : ""}
      <circle cx="${X(n - 1)}" cy="${Y(v[n - 1])}" r="3.5" style="fill:var(--verde);stroke:var(--card)" stroke-width="2"/></svg>`;
  }
  const DISEGNI = {tempo: gTempo, barre: gBarre, colonne: gColonne, imbuto: gImbuto, ciambella: gCiambella, spark: gSpark};

  const senzaDati = s => s.tipo === "tempo" ? !s.x.length || !s.serie.length || s.serie.every(r => r.valori.every(v => !v))
    : s.tipo === "imbuto" ? !s.passi[0].valore : !s.voci.length || s.voci.every(v => !v.valore);

  // I riquadri dei grafici si ridisegnano da soli quando cambia la larghezza (telefono girato, menu aperto…).
  let TELE = [];
  const guardia = "ResizeObserver" in window ? new ResizeObserver(vv => vv.forEach(v => disegnaTela(v.target))) : null;
  function disegnaTela(el) {
    const s = TELE[+el.dataset.gi], w = Math.floor(el.clientWidth); if (!s || w < 40 || el._w === w) return;
    el._w = w; el.innerHTML = DISEGNI[s.tipo](s, w);
  }
  function monta(root) { $$(".stt-tela", root).forEach(el => { disegnaTela(el); if (guardia) guardia.observe(el); }); }
  const tela = s => `<div class="stt-tela" data-gi="${TELE.push(s) - 1}"></div>`;

  function datiDi(s) {
    let t, r;
    if (s.tipo === "tempo") { t = [s.passo === "giorno" ? "Giorno" : s.passo === "settimana" ? "Settimana dal" : "Mese", ...s.serie.map(x => x.nome)]; r = s.x.map((k, i) => [s.passo === "mese" ? etLunga(k, "mese") : data(k), ...s.serie.map(x => num(x.valori[i] || 0))]); }
    else if (s.tipo === "imbuto") { t = ["Passo", "Persone"]; r = s.passi.map(v => [v.nome, num(v.valore)]); }
    else { t = ["Voce", s.unita === "%" ? "%" : "Valore"]; r = s.voci.map(v => [v.nome, num(v.valore) + (v.dettaglio ? ` (${v.dettaglio})` : "")]); }
    return `<details class="stt-dati"><summary>Vedi i dati</summary><div class="tw"><table><tr>${t.map((x, i) => `<th${i ? ' class="n"' : ""}>${esc(x)}</th>`).join("")}</tr>${r.map(x => `<tr>${x.map((c, i) => `<td${i ? ' class="n"' : ""}>${esc(c)}</td>`).join("")}</tr>`).join("")}</table></div></details>`;
  }
  function grafico(s, extra = "") {
    const testa = `<div class="stt-gt"><h3>${esc(s.titolo)}</h3>${s.ambito ? `<span class="pill">${esc(s.ambito)}</span>` : ""}</div>`;
    if (s.tipo === "errore") return `<figure class="card stt-g">${testa}<div class="stt-vuoto">${ICO_VUOTO}<span>${esc(s.messaggio)}</span></div></figure>`;
    if (senzaDati(s)) return `<figure class="card stt-g ${s.largo ? "largo" : ""}">${testa}<div class="stt-vuoto">${ICO_VUOTO}<span>${esc(s.vuoto || "Non ci sono dati da mostrare.")}</span></div></figure>`;
    const leg = s.tipo === "tempo" && s.serie.length > 1 ? `<ul class="stt-leg">${s.serie.map(r => `<li><i style="background:${col(r.colore)}"></i>${esc(r.nome)}</li>`).join("")}</ul>` : "";
    return `<figure class="card stt-g ${s.largo ? "largo" : ""}">${testa}${leg}${tela(s)}${extra}${s.come ? `<p class="stt-nota"><b>Come si calcola.</b> ${esc(s.come)}</p>` : ""}${datiDi(s)}</figure>`;
  }

  // ------------------------------------------------------------------ pezzi della pagina
  function delta(d) {
    if (!d) return "";
    const t = {su: "▲", giu: "▼", nuovo: "", pari: "="}[d.tipo], testo = d.tipo === "nuovo" ? "nuovo" : d.tipo === "pari" ? "= uguale" : `${t} ${num(Math.abs(d.perc), 1)}%`;
    const voce = d.tipo === "nuovo" ? "Nuovo: nel periodo precedente era zero" : d.tipo === "pari" ? "Uguale al periodo precedente" : `${d.perc > 0 ? "Più" : "Meno"} ${num(Math.abs(d.perc), 1)} per cento rispetto al periodo precedente`;
    return `<span class="stt-d ${d.tipo}" title="${esc(voce)}" aria-label="${esc(voce)}">${testo}</span>`;
  }
  function cifra(x, conSpark) {
    const manca = x.valore === null || x.valore === undefined;
    const fermo = conSpark && !manca && x.spark && x.spark.every(v => !v);
    const mossa = conSpark && !manca && x.spark && !fermo && x.spark.length > 1;
    return `<div class="stt-k ${esc(x.tono || "")}" ${x.vista && App.viste[x.vista] ? `data-vista="${esc(x.vista)}" tabindex="0" role="link"` : ""}>
      <span class="stt-kt">${esc(x.titolo)}</span>
      <div class="stt-kv"><b>${manca ? "—" : num(x.valore, x.decimali)}${x.unita === "%" && !manca ? "<small>%</small>" : ""}</b>${delta(x.delta)}</div>
      ${x.errore ? `<span class="stt-kn">questa cifra non è disponibile</span>` : ""}
      ${x.precedente !== null && x.precedente !== undefined ? `<span class="stt-kn stt-prima">prima: ${num(x.precedente)}</span>` : ""}
      ${x.nota && !x.errore ? `<span class="stt-kn">${esc(x.nota)}</span>` : x.fotografia ? `<span class="stt-kn">fotografia di oggi</span>` : ""}
      ${x.come ? `<button type="button" class="stt-come" data-tip="${esc("Come si calcola\n" + x.come)}">come si calcola</button>` : ""}
      ${mossa ? tela({tipo: "spark", valori: x.spark, cumulato: x.chiave === "archivio" || x.chiave === "registrati"}) : fermo ? `<span class="stt-fermo">nessun movimento nel periodo</span>` : ""}</div>`;
  }
  function cella(v, tipo) {
    if (v === null || v === undefined || v === "") return `<td class="${tipo === "testo" ? "" : "n"} mut">—</td>`;
    if (tipo === "num") return `<td class="n">${num(v)}</td>`;
    if (tipo === "perc") return `<td class="n">${num(v, 1)}%</td>`;
    if (tipo === "data") return `<td style="white-space:nowrap">${esc(data(v))}</td>`;
    return `<td>${esc(v)}</td>`;
  }
  function tabella(t, nome) {
    if (!t) return "";
    return `<div class="card stt-tab"><div class="stt-gt"><h3>${esc(t.titolo)}</h3>${t.righe.length ? `<a class="b s" href="/api/statistiche/csv/${nome}?${q()}" download>Scarica CSV</a>` : ""}</div>
      ${t.righe.length ? `<div class="tw"><table><tr>${t.colonne.map(c => `<th class="${c.tipo === "num" || c.tipo === "perc" ? "n" : ""}">${esc(c.nome)}</th>`).join("")}</tr>
        ${t.righe.map(r => `<tr>${r.map((v, i) => cella(v, t.colonne[i].tipo)).join("")}</tr>`).join("")}</table></div>` : `<div class="stt-vuoto">${ICO_VUOTO}<span>Per questo periodo la tabella è vuota.</span></div>`}
      ${t.nota ? `<p class="stt-nota">${esc(t.nota)}</p>` : ""}</div>`;
  }
  const grande = (titolo, testo, vista) => `<div class="stt-grande"><span class="stt-ic">${ICO_VUOTO.replace('width="34" height="34"', 'width="28" height="28"')}</span><b>${esc(titolo)}</b><p>${esc(testo)}</p>
    ${vista && App.viste[vista] && App.permessa(App.viste[vista]) ? `<button class="b p" data-vai="${esc(vista)}">Apri ${esc(App.viste[vista].titolo)}</button>` : ""}</div>`;
  const nonDisp = t => `<div class="avviso" role="status"><b>${esc(t || "Questa sezione non è disponibile.")}</b> Le sue tabelle non si leggono in questo momento: il resto della pagina funziona lo stesso.</div>`;

  // ------------------------------------------------------------------ stato della vista
  const PERIODI = [["7", "7 giorni"], ["30", "30 giorni"], ["90", "90 giorni"], ["anno", "Quest’anno"], ["tutto", "Tutto"], ["date", "Date…"]];
  const SCHEDE = [["persone", "Persone"], ["formazione", "Formazione"], ["community", "Community"], ["sondaggi", "Sondaggi"], ["assemblee", "Assemblee"], ["tavolo", "Tavolo"],
    ["documenti", "Documenti"], ["contenuti", "Contenuti"], ["automazioni", "Automazioni"], ["piattaforma", "Piattaforma"], ["coinvolgimento", "Coinvolgimento"], ["rapporto", "Rapporto"]];
  const S = {periodo: "30", da: "", a: "", confronta: true, scheda: "persone"};
  try { Object.assign(S, JSON.parse(localStorage.getItem("st_stato") || "{}")); } catch (e) { /* senza memoria si parte dai valori di base */ }
  const ricorda = () => { try { localStorage.setItem("st_stato", JSON.stringify(S)); } catch (e) { /* pazienza */ } };
  const q = (fresco) => `periodo=${encodeURIComponent(S.periodo)}` + (S.periodo === "date" ? `&da=${encodeURIComponent(S.da)}&a=${encodeURIComponent(S.a)}` : "") + (fresco ? "&fresco=1" : "");
  let giro = 0, giroS = 0, fresco = false;

  async function disegnaPanoramica(m) {
    const mio = giro, box = $("#stt-pan", m), d = await api("/api/statistiche/panoramica?" + q(fresco));
    if (mio !== giro || !box.isConnected) return;
    if (d.errore) { box.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; $("#stt-riga", m).textContent = ""; return; }
    const P = d.periodo;
    $("#stt-riga", m).innerHTML = `<span>Periodo: <b>${esc(P.etichetta)}</b> (${esc(P.nome)})</span>`
      + (P.pda ? `<span class="stt-prima">confronto con <b>${esc(P.etichetta_prima)}</b></span>` : `<span>con «Tutto» non esiste un periodo precedente da confrontare</span>`)
      + `<span>calcolato alle ${esc((d.calcolato || "").slice(11, 16))} · i numeri restano in memoria un minuto</span>`;
    if (d.deserto) { box.innerHTML = grande("I numeri compariranno qui", "La sede è appena nata: non ci sono ancora persone in archivio né fatti nella cronologia. Appena arrivano i primi contatti e le prime attività, questa pagina si riempie da sola.", "contatti"); return attacca(box); }
    const a = d.attivita || {};
    box.innerHTML = `<div class="stt-sez"><h2>Panoramica</h2><small>le cifre principali del periodo</small><span class="spazio" style="flex:1"></span><a class="b s" href="/api/statistiche/csv/panoramica?${q()}" download>Scarica CSV</a></div>
      <div class="stt-kpi">${d.cifre.map(x => cifra(x, true)).join("")}</div>
      <div class="stt-griglia">${a.errore ? grafico({tipo: "errore", titolo: "Attività nel tempo", messaggio: a.messaggio}) : grafico({...a.grafico, largo: true},
        `<p class="stt-nota" style="margin-top:6px"><b>${num(a.totale)}</b> fatti registrati nel periodo ${delta(a.delta)}${a.picco ? ` · punto più alto: <b>${num(a.picco.n)}</b> (${esc(etLunga(a.picco.giorno, P.passo).toLowerCase())})` : ""}</p>`)}</div>
      ${a.tabella && a.tabella.righe.length ? `<details class="stt-dati" style="margin:-4px 2px 0"><summary>Vedi i fatti registrati, tipo per tipo</summary><div style="margin-top:8px">${tabella(a.tabella, "attivita")}</div></details>` : ""}`;
    attacca(box);
  }

  async function disegnaScheda(m) {
    const mio = giro, mioS = ++giroS, box = $("#stt-area", m), id = S.scheda; box.innerHTML = `<p class="mut">Carico…</p>`;
    if (id === "coinvolgimento") return disegnaCoinvolgimento(m, box, mio);
    if (id === "rapporto") return disegnaRapporto(box);
    const d = await api(`/api/statistiche/area/${id}?` + q(fresco));
    if (mio !== giro || mioS !== giroS || !box.isConnected) return;
    if (d.errore === true) { box.innerHTML = nonDisp(d.messaggio); return; }
    if (d.errore) { box.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    if (d.vuota) { box.innerHTML = grande(d.titolo, d.testo, d.vista); return attacca(box); }
    box.innerHTML = (d.parziale ? `<div class="avviso">Una parte di questa scheda non è disponibile: il resto è qui sotto.</div>` : "")
      + (d.definizione ? `<div class="avviso verde" style="font-size:13.5px"><b>Che cosa vuol dire «attiva».</b> ${esc(d.definizione.replace(/^«Attiva» è /, "È "))}</div>` : "")
      + `<div class="stt-kpi pieno">${d.numeri.map(x => cifra(x, false)).join("")}</div><div class="stt-griglia">${d.grafici.map(g => grafico(g)).join("")}</div>${tabella(d.tabella, id)}`;
    attacca(box);
  }

  async function disegnaCoinvolgimento(m, box, mio) {
    const d = await api("/api/statistiche/coinvolgimento" + (fresco ? "?fresco=1" : ""));
    if (mio !== giro || S.scheda !== "coinvolgimento" || !box.isConnected) return;
    if (d.errore_sezione || d.errore) { box.innerHTML = nonDisp(d.messaggio || d.errore); return; }
    if (!d.persone) { box.innerHTML = grande("Non ci sono ancora persone da misurare", "Il punteggio di coinvolgimento si calcola sulle persone in archivio. Aggiungi i contatti o invita i soci: qui vedrai chi partecipa di più e chi si sta allontanando.", "contatti"); return attacca(box); }
    const lista = l => `<div class="card"><h3>${esc(l.titolo)}</h3><div class="stt-ln">${num(l.totale)}</div><p class="stt-kn" style="margin:0">${esc(l.descrizione)}</p>
      ${l.totale ? `<ul class="stt-pers">${l.righe.map((p, i) => `<li ${i >= 6 ? "hidden data-altri" : ""}><span>${esc(p.nome)}<small class="mut">${esc((l.chiave === "mai" ? [p.uo, p.registrato ? "registrata, mai un’azione" : "solo in archivio"] : [p.uo, p.ultima ? "ultima azione " + breve(p.ultima) : ""]).filter(Boolean).join(" · "))}</small></span>${l.chiave === "mai" ? "" : `<b class="stt-pt" title="punteggio da 0 a 100">${p.punteggio}</b>`}</li>`).join("")}</ul>
        ${l.totale > 6 ? `<button class="b g s" data-tutti style="align-self:flex-start;margin-top:4px">Mostra ${l.totale > 50 ? "i primi 50" : "tutti"}</button>` : ""}
        <div class="barra" style="margin:auto 0 0;padding-top:14px"><button class="b p s" data-et="${l.chiave}" data-n="${l.totale}" data-nome="${esc(l.etichetta)}">Metti l’etichetta «${esc(l.etichetta)}»</button><a class="b s" href="/api/statistiche/csv/${l.chiave}" download>CSV</a></div>`
      : `<div class="stt-vuoto" style="margin-top:12px;min-height:90px"><span>${l.chiave === "coinvolti" ? "Nessuno ha ancora raggiunto 50 punti su 100." : l.chiave === "allontanano" ? "Nessuno: chi era attivo lo è ancora." : "Tutte le persone in archivio hanno fatto almeno un’azione."}</span></div>`}</div>`;
    box.innerHTML = `<div class="card"><div class="stt-gt"><h3>Come si calcola il punteggio</h3><span class="pill">azioni degli ultimi 90 giorni</span></div>
        <p style="margin:0;max-width:78ch">Ogni azione di una persona vale dei punti. Si sommano i punti delle azioni fatte dal <b>${esc(data(d.dal))}</b> a oggi; <b id="stt-sg">${num(d.soglia)}</b> punti valgono 100 e oltre non si sale. Chi non ha fatto nulla ha 0. Nessun dato è stimato: contano solo i fatti scritti nella cronologia.</p>
        <div class="stt-pesi" id="stt-pesi">${d.pesi.map(p => `<label><span>${esc(p.etichetta)}</span>${d.modificabile ? `<input type="number" min="0" max="50" step="1" name="${esc(p.evento)}" value="${p.peso}" aria-label="Punti per: ${esc(p.etichetta)}">` : `<b>${p.peso}</b>`}</label>`).join("")}
          <label><span><b>Punti che valgono 100</b></span>${d.modificabile ? `<input type="number" min="10" max="1000" step="1" name="soglia" value="${d.soglia}" aria-label="Punti che valgono 100">` : `<b>${d.soglia}</b>`}</label></div>
        ${d.modificabile ? `<div class="barra" style="margin:14px 0 0"><button class="b p" id="stt-salva">Salva i pesi</button><button class="b" id="stt-base">Torna ai pesi di partenza</button><span class="err" id="stt-perr"></span></div>` : `<p class="stt-nota">I pesi li può cambiare un amministratore.</p>`}</div>
      <div class="stt-griglia" style="margin-top:14px">${grafico(d.distribuzione, `<p class="stt-nota" style="margin-top:6px"><b>${num(d.con_punti)}</b> persone su <b>${num(d.persone)}</b> in archivio hanno almeno un punto.</p>`)}</div>
      <div class="stt-liste">${d.liste.map(lista).join("")}</div>
      <p class="stt-nota">L’etichetta fotografa la lista di oggi: viene aggiunta ai contatti e non si toglie da sola quando una persona esce dalla lista. Le automazioni con l’innesco «Etichetta aggiunta a un contatto» scattano per ogni persona che la riceve.</p>`;
    attacca(box);
    $$("[data-tutti]", box).forEach(b => b.onclick = () => { $$("[data-altri]", b.closest(".card")).forEach(x => x.hidden = false); b.remove(); });
    $$("[data-et]", box).forEach(b => b.onclick = async () => {
      if (!await conferma(`Mettere l’etichetta «${b.dataset.nome}» a ${num(+b.dataset.n)} ${+b.dataset.n === 1 ? "persona" : "persone"}? Chi ce l’ha già non cambia. Le automazioni collegate alle etichette scatteranno.`, "Metti l’etichetta", false)) return;
      b.disabled = true; const r = await api("/api/statistiche/etichetta", {json: {lista: b.dataset.et}}); b.disabled = false;
      if (r.errore) return avviso(r.errore, "rosso");
      avviso(`Etichetta «${r.etichetta}»: aggiunta a ${num(r.aggiunte)} ${r.aggiunte === 1 ? "persona" : "persone"}` + (r.gia ? `, ${num(r.gia)} l’avevano già` : ""));
    });
    if (!d.modificabile) return;
    const manda = async j => { const r = await api("/api/statistiche/pesi", {json: j}); if (r.errore) { $("#stt-perr").textContent = r.errore; return; } avviso("Pesi salvati: punteggi ricalcolati"); fresco = true; await disegnaCoinvolgimento(m, box, giro); fresco = false; };
    $("#stt-salva").onclick = () => { const pesi = {}; let soglia; $$("#stt-pesi input").forEach(i => { if (i.name === "soglia") soglia = i.value; else pesi[i.name] = i.value; }); manda({pesi, soglia}); };
    $("#stt-base").onclick = async () => { if (await conferma("Tornare ai pesi di partenza? I punteggi vengono ricalcolati.", "Ripristina", false)) manda({ripristina: true}); };
  }

  function disegnaRapporto(box) {
    const tabelle = [["panoramica", "Panoramica: le cifre principali"], ["attivita", "Fatti registrati, per tipo"], ...SCHEDE.slice(0, 10).map(([k, t]) => [k, t]), ["coinvolti", "Lista: i più coinvolti"], ["allontanano", "Lista: si stanno allontanando"], ["mai", "Lista: mai entrati"]];
    box.innerHTML = `<div class="due"><div class="card"><h3>Rapporto in una pagina</h3>
        <p class="stt-kn" style="margin:6px 0 14px;font-size:14px">Un PDF in formato A4 con il nome della sede, il periodo scelto qui sopra, le cifre principali con il confronto, quattro grafici e un testo breve costruito solo con i numeri: nessun giudizio, nessuna stima. Si può stampare o mandare così com’è.</p>
        <div class="barra" style="margin:0"><a class="b p" href="/api/statistiche/rapporto.pdf?${q()}" download>Scarica il PDF</a><a class="b" href="/api/statistiche/rapporto.pdf?${q()}&apri=1" target="_blank" rel="noopener">Apri in un’altra scheda</a></div></div>
      <div class="card"><h3>Tutte le tabelle in CSV</h3><p class="stt-kn" style="margin:6px 0 0;font-size:14px">File che si aprono con Excel: separatore punto e virgola, accenti giusti, e le celle che potrebbero sembrare formule sono rese innocue. Le tabelle seguono il periodo scelto; le tre liste guardano gli ultimi 90 giorni.</p>
        <ul class="stt-csv">${tabelle.map(([k, t]) => `<li><a class="b s" style="width:100%;justify-content:space-between;white-space:normal" href="/api/statistiche/csv/${k}?${q()}" download><span>${esc(t)}</span><span class="mut">CSV</span></a></li>`).join("")}</ul></div></div>`;
  }

  function attacca(box) {
    monta(box);
    $$("[data-vista]", box).forEach(k => { const va = e => { if (e.target.closest(".stt-come")) return; App.vai(k.dataset.vista); }; k.onclick = va; k.onkeydown = e => { if (e.key === "Enter" && e.target === k) va(e); }; });
    $$("[data-vai]", box).forEach(b => b.onclick = () => App.vai(b.dataset.vai));
  }

  App.registra("statistiche", {titolo: "Statistiche", gruppo: "", ordine: 3, soloTeam: true,
    async disegna(m, par) {
      if (SCHEDE.some(s => s[0] === par)) S.scheda = par;
      if (guardia) guardia.disconnect(); TELE = []; giro++;
      const oggi = new Date().toISOString().slice(0, 10);
      m.innerHTML = `<div class="stt ${S.confronta ? "" : "senza"}" id="stt"><h1>Statistiche</h1>
        <p class="sotto">Tutti i numeri della sede in un posto solo: persone, formazione, community, partecipazione, trattative e contenuti. Scegli il periodo; ogni numero dice come è calcolato.</p>
        <div class="card stt-barra"><div class="stt-per" role="group" aria-label="Periodo">${PERIODI.map(([k, t]) => `<button class="b s ${S.periodo === k ? "on" : ""}" data-p="${k}" aria-pressed="${S.periodo === k}">${t}</button>`).join("")}</div>
          <div class="stt-date" id="stt-date" ${S.periodo === "date" ? "" : "hidden"}><label>dal <input type="date" id="stt-da" value="${esc(S.da)}" max="${oggi}"></label><label>al <input type="date" id="stt-a" value="${esc(S.a)}"></label><button class="b s p" id="stt-vai">Mostra</button><span class="err" id="stt-derr"></span></div>
          <span style="flex:1"></span>
          <label class="stt-int"><input type="checkbox" id="stt-conf" ${S.confronta ? "checked" : ""}>Confronta con il periodo precedente</label>
          <a class="b s" id="stt-pdf" href="/api/statistiche/rapporto.pdf?${q()}" download>Rapporto PDF</a><button class="b s" id="stt-agg" title="Ricalcola adesso senza aspettare il minuto di memoria">Aggiorna</button></div>
        <p class="stt-riga" id="stt-riga">&nbsp;</p>
        <section id="stt-pan"><p class="mut">Carico…</p></section>
        <div class="stt-sez"><h2>Area per area</h2><small>grafici e una tabella per ogni parte della sede</small></div>
        <div class="schede" role="tablist" id="stt-schede">${SCHEDE.map(([k, t]) => `<button role="tab" data-s="${k}" class="${S.scheda === k ? "on" : ""}" aria-selected="${S.scheda === k}">${t}</button>`).join("")}</div>
        <section id="stt-area"></section></div>`;
      const tutto = () => { ricorda(); App.vai("statistiche", S.scheda); };
      $$("[data-p]", m).forEach(b => b.onclick = () => {
        if (b.dataset.p === "date") { S.periodo = "date"; if (!S.a) S.a = oggi; if (!S.da) { const d = new Date(); d.setDate(d.getDate() - 29); S.da = d.toISOString().slice(0, 10); } }
        else S.periodo = b.dataset.p;
        tutto();
      });
      $("#stt-vai").onclick = () => { const da = $("#stt-da").value, a = $("#stt-a").value; if (!da || !a) { $("#stt-derr").textContent = "Scrivi tutte e due le date."; return; } if (da > a) { $("#stt-derr").textContent = "La prima data viene dopo la seconda."; return; } S.da = da; S.a = a; tutto(); };
      $("#stt-conf").onchange = e => { S.confronta = e.target.checked; ricorda(); $("#stt").classList.toggle("senza", !S.confronta); };
      $("#stt-agg").onclick = async () => { giro++; if (guardia) guardia.disconnect(); TELE = []; fresco = true; $("#stt-pan").innerHTML = `<p class="mut">Ricalcolo…</p>`; await Promise.all([disegnaPanoramica(m), disegnaScheda(m)]); fresco = false; avviso("Numeri ricalcolati adesso"); };
      $$("[data-s]", m).forEach(b => b.onclick = () => {
        S.scheda = b.dataset.s; ricorda(); $$("[data-s]", m).forEach(x => { x.classList.toggle("on", x === b); x.setAttribute("aria-selected", x === b); });
        history.replaceState(null, "", "#statistiche/" + S.scheda); nascondiTip(); disegnaScheda(m);
      });
      const on = $("#stt-schede .on"); if (on) $("#stt-schede").scrollLeft = Math.max(0, on.offsetLeft - 60);
      await Promise.all([disegnaPanoramica(m), disegnaScheda(m)]);
    }});
})();
