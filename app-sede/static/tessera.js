// Tessera — la tessera digitale: fronte, retro con il codice da inquadrare, convenzioni; per il team elenco, verifica e impostazioni.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.icone.tessera = "M4 6h16a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1zM3 10h18M7 14.5h4";
  const fermo = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const stile = document.createElement("style");
  stile.textContent = `
.ts-palco{perspective:1100px;width:min(100%,440px);margin:6px auto 0;container-type:inline-size;touch-action:pan-y;-webkit-tap-highlight-color:transparent}
.ts-carta{position:relative;aspect-ratio:85.6/54;transform-style:preserve-3d;transform:rotateX(var(--rx,0deg)) rotateY(calc(var(--ry,0deg) + var(--giro,0deg)));transition:transform .7s cubic-bezier(.2,.85,.25,1);cursor:pointer;border-radius:4.4cqw}
.ts-carta.mossa{transition:transform .08s linear}.ts-carta.ferma{cursor:default}
.ts-faccia{position:absolute;inset:0;border-radius:4.4cqw;overflow:hidden;backface-visibility:hidden;-webkit-backface-visibility:hidden;
  box-shadow:0 1px 0 rgba(255,255,255,.35) inset,0 0 0 1px rgba(255,255,255,.14) inset,0 34px 44px -26px color-mix(in srgb,var(--verde) 70%,#000),0 10px 18px -10px rgba(16,24,21,.28)}
.ts-fronte{color:#fff;padding:6.6cqw 6.4cqw 5.6cqw;display:flex;flex-direction:column;
  background:repeating-radial-gradient(circle at 88% -18%,rgba(255,255,255,.055) 0 1px,transparent 1px 2.6cqw),radial-gradient(95% 110% at 100% 0%,color-mix(in srgb,var(--verde) 42%,#fff) 0%,transparent 58%),radial-gradient(75% 95% at 0% 100%,color-mix(in srgb,var(--oro) 62%,transparent) 0%,transparent 56%),linear-gradient(135deg,color-mix(in srgb,var(--verde) 76%,#000),var(--verde) 52%,color-mix(in srgb,var(--verde) 80%,#fff))}
.ts-testa{display:flex;justify-content:space-between;gap:3cqw;align-items:flex-start}
.ts-sede{font-weight:800;font-size:4.5cqw;line-height:1.15;letter-spacing:-.01em;text-shadow:0 1px 2px rgba(0,0,0,.18);overflow-wrap:anywhere}
.ts-riga{font-size:2.85cqw;opacity:.86;margin-top:.9cqw;font-weight:500;letter-spacing:.02em}
.ts-sigillo{flex:none;width:11.5cqw;height:11.5cqw;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:5.2cqw;color:color-mix(in srgb,var(--oro) 30%,#2a1d00);
  background:radial-gradient(circle at 32% 26%,#fff 0%,color-mix(in srgb,var(--oro) 45%,#fff) 26%,var(--oro) 62%,color-mix(in srgb,var(--oro) 72%,#000) 100%);box-shadow:0 0 0 .7cqw rgba(255,255,255,.2),0 1.2cqw 2.4cqw rgba(0,0,0,.28),inset 0 0 0 .35cqw color-mix(in srgb,var(--oro) 60%,#fff)}
.ts-nome{margin-top:auto;font-weight:800;font-size:7cqw;line-height:1.08;letter-spacing:-.022em;text-shadow:0 1px 3px rgba(0,0,0,.22);overflow-wrap:anywhere;padding-right:2cqw}
.ts-nome.lungo{font-size:5.6cqw}
.ts-nastro{align-self:flex-end;margin:2.6cqw -6.4cqw 0 0;padding:1.25cqw 6.4cqw 1.25cqw 6.2cqw;font-weight:800;font-size:3cqw;letter-spacing:.11em;text-transform:uppercase;color:#2a1d00;max-width:80%;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;
  background:linear-gradient(180deg,color-mix(in srgb,var(--oro) 62%,#fff),var(--oro) 55%,color-mix(in srgb,var(--oro) 84%,#000));clip-path:polygon(2.6cqw 0,100% 0,100% 100%,2.6cqw 100%,0 50%);filter:drop-shadow(0 1cqw 1.2cqw rgba(0,0,0,.25))}
.ts-piede{display:flex;justify-content:space-between;gap:4cqw;align-items:flex-end;margin-top:3.2cqw}
.ts-piede small{display:block;font-size:2.4cqw;letter-spacing:.12em;text-transform:uppercase;opacity:.78;color:inherit;font-weight:600}
.ts-piede b{font-size:3.7cqw;font-weight:700;font-variant-numeric:tabular-nums;letter-spacing:.01em}.ts-piede div:last-child{text-align:right}
.ts-luce{position:absolute;inset:0;pointer-events:none;mix-blend-mode:soft-light;background:linear-gradient(112deg,transparent 28%,rgba(255,255,255,.75) 47%,rgba(255,255,255,.15) 54%,transparent 68%);background-size:220% 100%;background-position:var(--lx,68%) 0;transition:background-position .7s cubic-bezier(.2,.85,.25,1)}
.ts-carta.mossa .ts-luce{transition:none}
.ts-retro{transform:rotateY(180deg);color:var(--ink);display:flex;flex-direction:column;background:linear-gradient(165deg,#fff 30%,color-mix(in srgb,var(--verde2) 70%,#fff));
  box-shadow:0 0 0 1px var(--bordo) inset,0 34px 44px -26px color-mix(in srgb,var(--verde) 55%,#000),0 10px 18px -10px rgba(16,24,21,.22)}
.ts-fascia{flex:none;padding:2.5cqw 6cqw;color:#fff;font-weight:700;font-size:3.2cqw;background:linear-gradient(90deg,color-mix(in srgb,var(--verde) 82%,#000),var(--verde) 60%,color-mix(in srgb,var(--verde) 70%,var(--oro)));white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ts-dietro{flex:1;display:flex;gap:5cqw;align-items:center;padding:3.4cqw 6cqw 4cqw;min-height:0}
.ts-qr{flex:none;height:100%;aspect-ratio:1;background:#fff;border-radius:2.6cqw;padding:2.2cqw;box-shadow:0 0 0 1px var(--bordo),0 2cqw 4cqw -1.6cqw rgba(16,24,21,.25)}.ts-qr svg{display:block;width:100%;height:100%}
.ts-qr.senza{display:grid;place-items:center;text-align:center;font-size:2.6cqw;color:var(--mut);line-height:1.3;background:var(--grigio2);box-shadow:none}
.ts-cod{min-width:0}.ts-cod small{display:block;font-size:2.4cqw;letter-spacing:.12em;text-transform:uppercase;color:var(--mut);font-weight:600}
.ts-cod b{display:block;font:700 6.1cqw ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;letter-spacing:.04em;margin:.6cqw 0 2cqw;white-space:nowrap}
.ts-cod p{margin:0;font-size:2.75cqw;line-height:1.35;color:var(--mut)}
.ts-neutra .ts-fronte{color:var(--ink);background:repeating-radial-gradient(circle at 88% -18%,rgba(16,24,21,.03) 0 1px,transparent 1px 2.6cqw),radial-gradient(90% 110% at 100% 0%,color-mix(in srgb,var(--blu) 14%,#fff),transparent 60%),linear-gradient(135deg,#fff,var(--grigio2))}
.ts-neutra .ts-faccia{box-shadow:0 0 0 1px var(--bordo) inset,0 30px 40px -28px rgba(16,24,21,.4),0 8px 16px -10px rgba(16,24,21,.16)}
.ts-neutra .ts-sede,.ts-neutra .ts-nome{text-shadow:none}.ts-neutra .ts-nastro{background:var(--grigio2);color:var(--mut);filter:none;box-shadow:0 0 0 1px var(--bordo) inset}
.ts-neutra .ts-sigillo{background:linear-gradient(145deg,#fff,var(--grigio2));color:var(--mut);box-shadow:0 0 0 1px var(--bordo)}.ts-neutra .ts-luce{display:none}
.ts-sospesa .ts-fronte{filter:grayscale(.85) brightness(.97)}
.ts-timbro{position:absolute;left:66%;top:34%;transform:translate(-50%,-50%) rotate(-9deg);padding:1.4cqw 4.5cqw;border:.7cqw solid var(--rosso);color:var(--rosso);background:rgba(255,255,255,.93);border-radius:2cqw;font-weight:800;font-size:5.4cqw;letter-spacing:.14em;text-transform:uppercase;white-space:nowrap}
.ts-sotto{text-align:center;margin:20px auto 0;max-width:440px}.ts-sotto p{margin:8px 0 0;color:var(--mut);font-size:14px}
.ts-azioni{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:16px 0 0}
.ts-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
.ts-cv{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}.ts-cv .card{margin:0;display:flex;flex-direction:column;gap:6px}.ts-cv p{margin:0;overflow-wrap:anywhere}
.ts-esito{display:flex;gap:14px;align-items:center;border-radius:16px;padding:14px 16px;margin-top:14px;background:var(--verde2)}.ts-esito.no{background:var(--rosso2)}
.ts-esito i{flex:none;width:46px;height:46px;border-radius:50%;display:grid;place-items:center;color:#fff;background:var(--verde)}.ts-esito.no i{background:var(--rosso)}
.ts-esito b{display:block;font-size:17px}.ts-scelta{display:flex;gap:10px;align-items:flex-start;padding:12px;border:1px solid var(--bordo);border-radius:12px;margin-top:8px;cursor:pointer}
.ts-scelta:has(input:checked){border-color:var(--verde);background:var(--verde2)}.ts-scelta input{margin-top:4px;flex:none}.ts-scelta small{display:block}
.ts-liv{display:flex;flex-wrap:wrap;gap:6px 14px;margin-top:4px}.ts-liv label{display:flex;gap:6px;align-items:center;color:var(--ink);font-size:14px}.ts-liv input{width:auto;margin:0}
@supports not (font-size:1cqw){.ts-sede{font-size:16px}.ts-riga{font-size:10.5px}.ts-nome{font-size:24px}.ts-nastro{font-size:11px;padding:4px 22px;margin-right:-22px}.ts-piede small{font-size:9px}.ts-piede b{font-size:13px}.ts-fronte{padding:22px}.ts-sigillo{width:40px;height:40px}.ts-cod b{font-size:20px}.ts-cod p,.ts-cod small{font-size:10px}.ts-fascia{font-size:12px;padding:8px 20px}.ts-dietro{padding:12px 20px;gap:16px}.ts-faccia,.ts-carta{border-radius:16px}}
@media(prefers-reduced-motion:reduce){.ts-carta,.ts-luce{transition:none!important}}`;
  document.head.append(stile);

  // ------------------------------------------------------------ disegno della tessera
  function qr(righe) {
    const n = righe.length; let d = "";
    righe.forEach((r, y) => { for (let x = 0; x < n; x++) if (r[x] === "1") { let l = 1; while (x + l < n && r[x + l] === "1") l++; d += `M${x} ${y}h${l}v1h-${l}z`; x += l - 1; } });
    return `<svg viewBox="-1 -1 ${n + 2} ${n + 2}" shape-rendering="crispEdges" role="img" aria-label="Codice QR per verificare la tessera"><path d="${d}" style="fill:var(--ink)"/></svg>`;
  }
  const attesta = t => t.attesta === "iscrizione" ? "l’iscrizione al sindacato" : "la registrazione alla piattaforma";
  function descrizione(t) {
    const base = `Tessera di ${t.nome}, ${t.sede}. ${t.riga}. Livello: ${t.livello || "nessuno"}. Sulla piattaforma dal ${t.dal}. Tessera numero ${t.numero}.`;
    if (t.stato === "valida") return `${base} Valida: attesta ${attesta(t)}. Codice di verifica ${t.codice}.`;
    return base + (t.stato === "sospesa" ? " In questo momento è sospesa." : " È la carta del profilo sulla piattaforma: non attesta l’iscrizione al sindacato.");
  }
  function carta(t, o = {}) {
    const valida = t.stato === "valida", lettera = (t.sede || "S").trim()[0].toUpperCase();
    return `<div class="ts-palco ${valida ? "" : t.stato === "sospesa" ? "ts-sospesa" : "ts-neutra"}"><div class="ts-carta ${valida ? "" : "ferma"}" data-carta>
        <div class="ts-faccia ts-fronte" aria-hidden="true"><div class="ts-testa"><div><div class="ts-sede">${esc(t.sede)}</div><div class="ts-riga">${esc(t.stato === "profilo" ? "Profilo della piattaforma" : t.riga)}</div></div><div class="ts-sigillo">${esc(lettera)}</div></div>
          <div class="ts-nome ${t.nome.length > 22 ? "lungo" : ""}">${esc(t.nome)}</div>${t.livello ? `<div class="ts-nastro">${esc(t.livello)}</div>` : ""}
          <div class="ts-piede"><div><small>Sulla piattaforma dal</small><b>${esc(t.dal)}</b></div><div><small>Tessera n.</small><b>${esc(t.numero)}</b></div></div>
          <i class="ts-luce"></i>${t.stato === "sospesa" ? `<span class="ts-timbro">Sospesa</span>` : ""}</div>
        ${valida ? `<div class="ts-faccia ts-retro" aria-hidden="true"><div class="ts-fascia">${esc(t.sede)}</div><div class="ts-dietro">${t.qr ? `<div class="ts-qr">${qr(t.qr)}</div>` : `<div class="ts-qr senza">Il codice da inquadrare lo vede solo la persona</div>`}
          <div class="ts-cod"><small>Codice di verifica</small><b>${esc(t.codice)}</b><p>${t.qr ? "Inquadra il codice per controllare che la tessera sia valida." : "Chi controlla può dettare questo codice alla sede."}</p><p style="margin-top:1.6cqw">${esc(t.riga)}</p></div></div></div>` : ""}
      </div></div><p class="ts-sr" ${o.senzaTesto ? "hidden" : ""}>${esc(descrizione(t))}</p>`;
  }
  // inclinazione che segue il dito o il mouse, riflesso che scorre, giro fronte/retro
  function anima(radice, bottone) {
    const palco = $(".ts-palco", radice), c = $("[data-carta]", radice); if (!c) return;
    let girata = false, mosso = false;
    const gira = () => { if (c.classList.contains("ferma")) return; girata = !girata; c.classList.remove("mossa"); c.style.setProperty("--giro", girata ? "180deg" : "0deg"); c.style.setProperty("--lx", girata ? "20%" : "68%");
      if (bottone) { bottone.setAttribute("aria-pressed", girata); bottone.textContent = girata ? "Mostra il fronte" : "Mostra il retro"; } };
    if (bottone) bottone.onclick = gira;
    let giu = null;
    palco.addEventListener("pointerdown", e => { giu = [e.clientX, e.clientY]; mosso = false; });
    palco.addEventListener("pointermove", e => { if (fermo()) return; if (e.pointerType !== "mouse" && !giu) return;
      const r = palco.getBoundingClientRect(), x = Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)), y = Math.max(0, Math.min(1, (e.clientY - r.top) / r.height));
      if (giu && Math.hypot(e.clientX - giu[0], e.clientY - giu[1]) > 8) mosso = true;
      c.classList.add("mossa"); c.style.setProperty("--ry", ((x - .5) * 18).toFixed(1) + "deg"); c.style.setProperty("--rx", ((.5 - y) * 14).toFixed(1) + "deg"); c.style.setProperty("--lx", (100 - x * 100).toFixed(0) + "%"); });
    const riposo = () => { giu = null; c.classList.remove("mossa"); c.style.setProperty("--rx", "0deg"); c.style.setProperty("--ry", "0deg"); c.style.setProperty("--lx", girata ? "20%" : "68%"); };
    palco.addEventListener("pointerleave", riposo); palco.addEventListener("pointercancel", riposo);
    palco.addEventListener("pointerup", e => { const era = mosso; if (e.pointerType !== "mouse") riposo(); else giu = null; if (!era) gira(); });
  }

  // ------------------------------------------------------------ pagina della persona
  async function mia(m) {
    const d = await api("/api/tessera");
    if (d.errore) { m.innerHTML = `<h1>Tessera</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const t = d.tessera, valida = t.stato === "valida", inApp = window.matchMedia("(display-mode: standalone)").matches;
    m.innerHTML = `<h1>Tessera</h1><p class="sotto">${valida ? "La tua tessera digitale: mostrala quando serve. Chi la controlla inquadra il codice sul retro e vede solo se è valida, il tuo nome con l’iniziale del cognome e il tuo livello." : "La carta del tuo profilo sulla piattaforma della sede."}</p>
      ${carta(t)}
      <div class="ts-sotto">${valida ? pill("Valida", "verde") : t.stato === "sospesa" ? pill("Sospesa", "rosso") : pill("Profilo della piattaforma", "blu")}
        <p>${valida ? `Attesta ${attesta(t)}${t.attesta === "iscrizione" ? ", come risulta alla sede" : ": non è la tessera d’iscrizione al sindacato"}.`
          : t.stato === "sospesa" ? `In questo momento la tessera è sospesa${t.nota ? `: ${esc(t.nota)}` : ""}. Per chiarimenti scrivi alla sede.`
          : "La sede usa la tessera per attestare l’iscrizione al sindacato. Il tuo profilo non risulta tra gli iscritti: questa è la carta del tuo profilo sulla piattaforma. Se sei iscritto o vuoi iscriverti, parlane con la sede."}</p>
        ${valida ? `<div class="ts-azioni"><button class="b p" id="ts-gira" aria-pressed="false">Mostra il retro</button><a class="b" href="/api/tessera/pdf" download>Scarica il PDF</a><a class="b" href="/api/tessera/png" download>Scarica l’immagine</a></div>
          <div class="ts-azioni" style="margin-top:8px"><button class="b g s" id="ts-rig">Rigenera il codice</button></div>` : ""}</div>
      ${valida && !inApp ? `<details class="card" style="max-width:560px;margin:22px auto 0"><summary style="cursor:pointer;font-weight:700">Aggiungi alla schermata Home</summary><div style="margin-top:8px;color:var(--mut);font-size:14px">
        <p style="margin:0 0 6px">Così la tessera si apre con un tocco, come un’app.</p><p style="margin:0 0 4px"><b style="color:var(--ink)">iPhone</b>: in Safari tocca «Condividi», poi «Aggiungi alla schermata Home».</p><p style="margin:0"><b style="color:var(--ink)">Android</b>: in Chrome apri il menu con i tre puntini, poi «Aggiungi a schermata Home» o «Installa app».</p></div></details>` : ""}
      ${d.convenzioni.length ? `<h2 style="margin:30px 0 4px">Convenzioni</h2><p class="sotto" style="margin-bottom:12px">Sconti e vantaggi per chi ha la tessera.</p><div class="ts-cv">${d.convenzioni.map(c => `<div class="card"><h3>${esc(c.titolo)}</h3>${c.descrizione ? `<p>${esc(c.descrizione)}</p>` : ""}${c.come ? `<p class="mut" style="font-size:14px"><b>Come averla:</b> ${esc(c.come)}</p>` : ""}${c.link ? `<p style="margin-top:auto;padding-top:4px"><a class="b s" href="${esc(c.link)}" target="_blank" rel="noopener noreferrer">Apri il sito</a></p>` : ""}</div>`).join("")}</div>` : ""}`;
    anima(m, $("#ts-gira", m));
    const rig = $("#ts-rig", m);
    if (rig) rig.onclick = async () => { if (!await conferma("Rigenerare il codice della tessera? Il codice di prima smette di funzionare: se hai stampato o salvato la tessera, scaricala di nuovo.", "Rigenera", false)) return;
      const r = await api("/api/tessera/rigenera", {method: "POST"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Codice rigenerato"); mia(m); };
  }

  // ------------------------------------------------------------ pagina del team
  const SCHEDE = [["tessere", "Tessere"], ["verifica", "Verifica"], ["convenzioni", "Convenzioni"], ["impostazioni", "Impostazioni"]];
  const STATO = {valida: ["Valida", "verde"], sospesa: ["Sospesa", "rosso"], profilo: ["Solo profilo", "blu"]};
  const ESITO = {valida: ["Valida", "verde"], non_valida: ["Non valida", "rosso"], sconosciuta: ["Codice sconosciuto", ""]};
  async function team(m, par) {
    const quale = SCHEDE.some(s => s[0] === par) ? par : "tessere";
    const d = await api("/api/tessera");
    m.innerHTML = `<h1>Tessere</h1><p class="sotto">Ogni persona registrata ha una tessera digitale con un codice da inquadrare. Qui cerchi una persona, sospendi o rigeneri la sua tessera, controlli un codice e scegli che cosa la tessera attesta.</p>
      <div class="schede" role="tablist">${SCHEDE.map(s => `<button role="tab" data-s="${s[0]}" class="${s[0] === quale ? "on" : ""}" aria-selected="${s[0] === quale}">${s[1]}</button>`).join("")}</div><div id="ts-c"><p class="mut">Carico…</p></div>`;
    $$("[data-s]", m).forEach(b => b.onclick = () => App.vai("tessera", b.dataset.s));
    if (d.errore) { $("#ts-c", m).innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    await ({tessere, verifica, convenzioni, impostazioni})[quale]($("#ts-c", m), d);
  }
  async function tessere(c, info) {
    c.innerHTML = `<div class="barra"><input type="search" id="ts-q" placeholder="Cerca una persona" aria-label="Cerca una persona" style="flex:1;max-width:340px"><span class="spazio"></span>${pill("La tessera attesta: " + (info.attesta === "iscrizione" ? "iscrizione al sindacato" : "registrazione alla piattaforma"), "blu")}</div><div id="ts-e"></div>`;
    const carica = async () => { const d = await api("/api/tessera/elenco?q=" + encodeURIComponent($("#ts-q", c).value)); if (d.errore) return avviso(d.errore, "rosso");
      $("#ts-e", c).innerHTML = d.persone.length ? `<div class="card tw"><table><tr><th>Nome</th><th>Livello</th><th>Tessera n.</th><th>Stato</th></tr>${d.persone.map(p => `<tr class="clic" data-u="${p.id}" tabindex="0"><td><b>${esc(p.nome)}</b></td><td>${esc(p.livello)}</td><td>${esc(p.numero || "—")}</td><td>${pill(...STATO[p.stato])}</td></tr>`).join("")}</table></div>`
        : `<div class="card">${vuoto("Nessuna persona trovata", "Qui compaiono le persone registrate sulla piattaforma. Chi fa parte del team non ha una tessera.")}</div>`;
      $$("[data-u]", c).forEach(r => { r.onclick = () => persona(+r.dataset.u, carica); r.onkeydown = e => { if (e.key === "Enter") r.onclick(); }; }); };
    let t; $("#ts-q", c).oninput = () => { clearTimeout(t); t = setTimeout(carica, 250); }; await carica();
  }
  async function persona(uid, dopo) {
    const d = await api("/api/tessera/persona/" + uid); if (d.errore) return avviso(d.errore, "rosso");
    const t = d.tessera, valida = t.stato === "valida";
    const box = dialogo(`<div class="barra"><h2>${esc(t.nome)}</h2>${pill(...STATO[t.stato])}<span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      ${carta(t)}
      <p class="mut" style="text-align:center;margin:14px 0 0;font-size:14px">${t.profilo_sospeso ? "Il profilo di questa persona è sospeso: la tessera non è valida finché non viene riattivato." : t.stato === "profilo" ? "Non risulta tra gli iscritti nella scheda contatto: vede la carta del profilo, senza codice." : t.tessera_sospesa ? `Tessera sospesa${t.nota ? ": " + esc(t.nota) : ""}.` : `Attesta ${attesta(t)}.`}</p>
      <div class="ts-azioni">${valida ? `<button class="b" id="ts-gira" aria-pressed="false">Mostra il retro</button><a class="b" href="/api/tessera/pdf?utente=${uid}" download>Scarica il PDF</a>` : ""}<button class="b" id="ts-rig">Rigenera il codice</button>
        ${t.tessera_sospesa ? `<button class="b p" id="ts-riatt">Riattiva la tessera</button>` : `<button class="b r" id="ts-sosp">Sospendi la tessera</button>`}</div>
      <div id="ts-nota" hidden style="margin-top:12px"><label class="c">Motivo della sospensione (lo legge la persona)<input type="text" name="nota" maxlength="200"></label><div class="barra" style="margin:10px 0 0;justify-content:flex-end"><button class="b r" id="ts-sosp2">Sospendi</button></div></div>
      <h3 style="margin:18px 0 4px">Ultime verifiche</h3>${d.verifiche.length ? `<div class="lista">${d.verifiche.map(v => `<div><span class="cresce">${dataOra(v.quando)} <small class="mut">· ${v.modo === "qr" ? "codice inquadrato" : "codice dettato"}</small></span>${pill(...ESITO[v.esito])}</div>`).join("")}</div>` : `<p class="mut" style="margin:0">Nessuna verifica finora.</p>`}`);
    anima(box, $("#ts-gira", box));
    const manda = async (url, j, msg) => { const r = await api(url, {json: {utente_id: uid, ...j}}); if (r.errore) return avviso(r.errore, "rosso"); avviso(msg); dopo && dopo(); persona(uid, dopo); };
    $("#ts-rig", box).onclick = async () => { if (await conferma("Rigenerare il codice di questa tessera? Quello di prima smette di funzionare.", "Rigenera", false)) manda("/api/tessera/rigenera", {}, "Codice rigenerato"); };
    if ($("#ts-sosp", box)) { $("#ts-sosp", box).onclick = () => { $("#ts-nota", box).hidden = false; $("[name=nota]", box).focus(); }; $("#ts-sosp2", box).onclick = () => manda("/api/tessera/sospendi", {sospesa: true, nota: $("[name=nota]", box).value}, "Tessera sospesa"); }
    if ($("#ts-riatt", box)) $("#ts-riatt", box).onclick = () => manda("/api/tessera/sospendi", {sospesa: false}, "Tessera riattivata");
  }
  async function verifica(c) {
    c.innerHTML = `<div class="card" style="max-width:560px"><h2>Controlla un codice</h2><p class="mut" style="margin:4px 0 12px">Scrivi il codice di 8 caratteri che la persona ha sul retro della tessera.</p>
        <form class="barra" id="ts-vf" style="margin:0"><input type="text" name="codice" placeholder="ABCD-2345" maxlength="12" autocomplete="off" autocapitalize="characters" spellcheck="false" aria-label="Codice di verifica" style="flex:1;min-width:0;font:600 18px ui-monospace,Menlo,Consolas,monospace;letter-spacing:.08em;text-transform:uppercase"><button class="b p">Verifica</button></form>
        <p class="err" id="ts-ve" style="margin:8px 0 0"></p><div id="ts-vr" aria-live="polite"></div></div>
      <div class="card"><h2>Registro delle verifiche</h2><p class="mut" style="margin:4px 0 8px;font-size:13.5px">Quando e con quale esito. Di chi controlla non si conserva l’indirizzo: solo un’impronta che cambia ogni giorno, per frenare chi prova codici a raffica.</p><div id="ts-vl"></div></div>`;
    const registro = async () => { const d = await api("/api/tessera/verifiche"); if (d.errore) return;
      $("#ts-vl", c).innerHTML = d.verifiche.length ? `<div class="tw"><table><tr><th>Quando</th><th>Esito</th><th>Tessera di</th><th>Modo</th></tr>${d.verifiche.map(v => `<tr><td style="white-space:nowrap">${dataOra(v.quando)}</td><td>${pill(...ESITO[v.esito])}</td><td>${esc(v.nome || "—")}</td><td>${v.modo === "qr" ? "codice inquadrato" : "codice dettato"}</td></tr>`).join("")}</table></div>` : vuoto("Ancora nessuna verifica", "Ogni volta che qualcuno inquadra una tessera o tu controlli un codice, resta una riga qui.");
    };
    $("#ts-vf", c).onsubmit = async e => { e.preventDefault(); $("#ts-ve", c).textContent = ""; $("#ts-vr", c).innerHTML = "";
      const r = await api("/api/tessera/verifica", {json: modulo(e.target)}); if (r.errore) { $("#ts-ve", c).textContent = r.errore; return; } const v = r.verifica;
      $("#ts-vr", c).innerHTML = `<div class="ts-esito ${v.valida ? "" : "no"}"><i><svg viewBox="0 0 24 24" width="26" height="26" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${v.valida ? "M5 12.5l4.5 4.5L19 7.5" : "M7 7l10 10M17 7L7 17"}"/></svg></i>
        <div>${v.valida ? `<b>Tessera valida</b>${esc(v.nome)}${v.livello ? " · " + esc(v.livello) : ""}<br><small class="mut">Attesta ${esc(v.attesta)} · ${esc(v.quando)}</small>` : `<b>Tessera non valida</b><small class="mut">Il codice non corrisponde a una tessera valida: può essere stato rigenerato, sospeso o scritto male. ${esc(v.quando)}</small>`}</div></div>`; registro(); };
    await registro();
  }
  async function convenzioni(c) {
    const d = await api("/api/tessera/convenzioni"); if (d.errore) { c.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const nomi = ids => ids.map(i => (d.livelli.find(l => l.id === i) || {}).nome).filter(Boolean);
    c.innerHTML = `<div class="barra"><span class="mut" style="flex:1;min-width:200px">Sconti e vantaggi dei negozi e dei servizi amici: compaiono sotto la tessera di chi ne ha una valida.</span><button class="b p" id="ts-cn">Nuova convenzione</button></div>
      ${d.convenzioni.length ? `<div class="ts-cv">${d.convenzioni.map(x => `<div class="card scheda" data-c="${x.id}" tabindex="0" style="padding:16px"><h3>${esc(x.titolo)} ${x.attiva ? "" : pill("nascosta")}</h3>${x.descrizione ? `<p>${esc(x.descrizione)}</p>` : ""}<p class="mut" style="font-size:13px">${x.livelli.length ? "Solo per: " + esc(nomi(x.livelli).join(", ")) : "Per tutti i livelli che hanno la tessera"}</p></div>`).join("")}</div>`
        : `<div class="card">${vuoto("Ancora nessuna convenzione", "Aggiungi la prima: un titolo, due righe su cosa offre e come si ottiene.")}</div>`}`;
    const apri = x => { const box = dialogo(`<div class="barra"><h2>${x.id ? "Modifica la convenzione" : "Nuova convenzione"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
        <div class="campi"><label class="tutta">Titolo<input type="text" name="titolo" value="${esc(x.titolo || "")}" maxlength="80"></label><label class="tutta">Che cosa offre<textarea name="descrizione" maxlength="400">${esc(x.descrizione || "")}</textarea></label>
          <label class="tutta">Come si ottiene<input type="text" name="come" value="${esc(x.come || "")}" maxlength="400" placeholder="Per esempio: mostra la tessera alla cassa"></label><label class="tutta">Link (facoltativo, deve cominciare con https://)<input type="url" name="link" value="${esc(x.link || "")}" maxlength="300" placeholder="https://"></label>
          <div class="tutta"><span class="mut" style="font-size:13px;font-weight:500">Chi la vede (nessuna spunta = tutti)</span><div class="ts-liv">${d.livelli.map(l => `<label><input type="checkbox" data-l="${l.id}" ${(x.livelli || []).includes(l.id) ? "checked" : ""}>${esc(l.nome)}</label>`).join("")}</div></div>
          <label class="tutta" style="display:flex;gap:8px;align-items:center;color:var(--ink)"><input type="checkbox" data-attiva ${x.attiva === 0 ? "" : "checked"} style="width:auto;margin:0">Visibile ai soci</label></div>
        <p class="err" id="ts-ce" style="margin:8px 0 0"></p><div class="barra" style="margin:14px 0 0">${x.id ? `<button class="b r" id="ts-cd">Elimina</button>` : ""}<span class="spazio"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="ts-cs">Salva</button></div>`);
      $("#ts-cs", box).onclick = async () => { const r = await api("/api/tessera/convenzioni", {json: {...modulo(box), id: x.id, attiva: $("[data-attiva]", box).checked, livelli: $$("[data-l]:checked", box).map(i => +i.dataset.l)}});
        if (r.errore) { $("#ts-ce", box).textContent = r.errore; return; } chiudi(); avviso("Convenzione salvata"); convenzioni(c); };
      if (x.id) $("#ts-cd", box).onclick = async () => { if (!await conferma(`Eliminare «${x.titolo}»?`, "Elimina")) return; const r = await api("/api/tessera/convenzioni/" + x.id, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); chiudi(); avviso("Convenzione eliminata"); convenzioni(c); }; };
    $("#ts-cn", c).onclick = () => apri({});
    $$("[data-c]", c).forEach(e => { e.onclick = () => apri(d.convenzioni.find(x => x.id === +e.dataset.c)); e.onkeydown = k => { if (k.key === "Enter") e.onclick(); }; });
  }
  async function impostazioni(c, d) {
    const no = d.admin ? "" : "disabled";
    c.innerHTML = `<div class="card" style="max-width:680px"><h2>La tessera attesta</h2>
        <p class="mut" style="margin:4px 0 6px">Scegli con cura: è quello che legge chi controlla una tessera. In nessun caso questa è la tessera ufficiale del sindacato.</p>
        <label class="ts-scelta"><input type="radio" name="attesta" value="registrazione" ${d.attesta === "registrazione" ? "checked" : ""} ${no}><span><b>Solo la registrazione alla piattaforma</b><small class="mut">Ogni persona registrata e non sospesa ha una tessera valida. Dice soltanto: «questa persona ha un profilo sulla piattaforma della sede», con il suo livello. Non dice niente sull’iscrizione al sindacato.</small></span></label>
        <label class="ts-scelta"><input type="radio" name="attesta" value="iscrizione" ${d.attesta === "iscrizione" ? "checked" : ""} ${no}><span><b>L’iscrizione al sindacato</b><small class="mut">La tessera è valida solo per chi ha la scheda contatto nello stato «Iscritto». Gli altri vedono una carta neutra, «Profilo della piattaforma», senza codice. Vale quanto è aggiornato lo stato dei contatti: se un’iscrizione cessa e la scheda non viene cambiata, la tessera resta valida. Scegli questa voce solo se tenete gli stati in ordine.</small></span></label>
        <label class="c" style="margin-top:14px">Riga sotto il nome della sede (compare su tessera e pagina di verifica)<input type="text" name="riga" value="${esc(d.riga)}" maxlength="60" ${no}></label>
        ${d.admin ? `<div class="barra" style="margin:14px 0 0"><button class="b p" id="ts-is">Salva</button><span class="err" id="ts-ie"></span></div>` : `<p class="mut" style="margin:12px 0 0">Queste impostazioni le cambia solo l’amministratore.</p>`}</div>
      <div class="card" style="max-width:680px"><h2>Che cosa vede chi controlla</h2><p class="mut" style="margin:4px 0 0">Inquadrando il codice si apre una pagina senza accesso che mostra soltanto: valida o non valida, nome e iniziale del cognome, livello, nome della sede, giorno e ora del controllo. Mai mail, telefono, cognome intero o altro. Se la persona rigenera il codice, quello vecchio smette subito di funzionare; se viene sospesa o cambia livello, la pagina lo riflette all’istante.</p></div>`;
    if (d.admin) $("#ts-is", c).onclick = async () => { const r = await api("/api/tessera/impostazioni", {json: {attesta: ($("[name=attesta]:checked", c) || {}).value, riga: $("[name=riga]", c).value}});
      if (r.errore) { $("#ts-ie", c).textContent = r.errore; return; } avviso("Impostazioni salvate"); App.vai("tessera", "impostazioni"); };
  }

  App.registra("tessera", {titolo: io.team ? "Tessere" : "Tessera", gruppo: "Comunità", ordine: 46, disegna: (m, par) => io.team ? team(m, par) : mia(m)});
})();
