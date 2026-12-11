// Notifiche: la campanella con il numero di quelle da leggere, il riquadro con le ultime e la pagina con tutte e le preferenze.
"use strict";
(() => {
  const {$, $$, esc, api, io, avviso, vuoto} = App;
  App.icone.notifiche = "M6 9a6 6 0 0 1 12 0c0 6 2.5 7.5 2.5 7.5h-17S6 15 6 9M10 20a2 2 0 0 0 4 0";
  // un'icona per tipo di notifica: quella della sezione a cui porta
  const ICONA = {registrazione: "contatti", segnalazione: "community", voti: "sondaggi", corso_finito: "corsi", sportello_richiesta: "sportello", prenotazione: "appuntamenti",
    modulo: "raccolta", post: "community", risposta: "community", corso: "corsi", sondaggio: "sondaggi", assemblea: "assemblee", sportello_risposta: "sportello",
    appuntamento: "appuntamenti", traguardo: "traguardi", avviso: "notifiche"};
  const icona = t => App.icona(App.icone[ICONA[t]] ? ICONA[t] : "notifiche");

  const stile = document.createElement("style");
  stile.textContent = `
#nt_dlg{margin:0;left:256px;top:58px;width:min(400px,calc(100vw - 20px));max-height:min(640px,calc(100vh - 76px));padding:0;border-radius:16px;overflow:hidden;border:1px solid var(--bordo)}
#nt_dlg::backdrop{background:color-mix(in srgb,var(--ink) 18%,transparent)}
#nt_dlg[open]{display:flex;flex-direction:column;animation:nt-entra .14s ease-out}
@keyframes nt-entra{from{opacity:0;transform:translateY(-6px)}to{opacity:1;transform:none}}
.nt-testa{display:flex;align-items:center;gap:8px;padding:12px 12px 10px 16px;border-bottom:1px solid var(--bordo)}.nt-testa h2{flex:1;font-size:17px}
.nt-corpo{overflow-y:auto;overscroll-behavior:contain;flex:1;min-height:90px}
.nt-piede{display:flex;gap:8px;justify-content:space-between;padding:8px 10px;border-top:1px solid var(--bordo);background:var(--bg)}
.nt-r{display:flex;gap:11px;align-items:flex-start;width:100%;text-align:left;background:none;border:0;border-bottom:1px solid var(--bordo);padding:12px 14px 12px 16px;font:inherit;color:inherit;cursor:pointer;position:relative}
.nt-r:last-child{border-bottom:0}.nt-r:hover,.nt-r:focus-visible{background:var(--grigio2)}.nt-r:focus-visible{outline-offset:-2px}
.nt-r .ic{flex:none;width:34px;height:34px;padding:8px;border-radius:10px;background:var(--grigio2);color:var(--mut)}
.nt-r.nuova .ic{background:var(--verde2);color:var(--verde)}
.nt-r .nt-t{flex:1;min-width:0}.nt-r b{display:block;font-weight:500;overflow-wrap:anywhere}.nt-r.nuova b{font-weight:700}
.nt-r .nt-x{display:block;color:var(--mut);font-size:13.5px;line-height:1.4;overflow-wrap:anywhere;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.nt-r small{display:block;font-size:12px;margin-top:2px}
.nt-r .nt-p{flex:none;width:9px;height:9px;border-radius:50%;background:var(--verde);margin-top:6px;visibility:hidden}.nt-r.nuova .nt-p{visibility:visible}
.nt-riga{display:flex;align-items:stretch;border-bottom:1px solid var(--bordo)}.nt-riga:last-child{border-bottom:0}.nt-riga .nt-r{border-bottom:0}
.nt-via{flex:none;border:0;background:none;color:var(--mut);cursor:pointer;padding:0 14px;font-size:16px;border-radius:0 var(--r) var(--r) 0}.nt-via:hover{color:var(--rosso);background:var(--rosso2)}
.nt-pref label{display:flex;gap:10px;align-items:center;padding:9px 2px;border-bottom:1px solid var(--bordo);cursor:pointer}.nt-pref label:last-child{border-bottom:0}
.nt-pref input{width:18px;height:18px;flex:none;accent-color:var(--verde)}
.nt-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
@media(max-width:900px){#nt_dlg{left:8px;right:8px;top:58px;width:auto;max-height:calc(100dvh - 70px)}}
@media(prefers-reduced-motion:reduce){#nt_dlg[open]{animation:none}}`;
  document.head.append(stile);

  // «3 min fa», «ieri alle 14:20»… rispetto all'ora del server, così un orologio sbagliato sul telefono non conta
  function quando(t, adesso) {
    const a = new Date(adesso || Date.now()), d = new Date(t), s = Math.max(0, (a - d) / 1000);
    if (isNaN(s)) return App.dataOra(t);
    if (s < 60) return "adesso"; if (s < 3600) return Math.floor(s / 60) + " min fa";
    if (s < 86400 && a.getDate() === d.getDate()) return Math.floor(s / 3600) === 1 ? "un’ora fa" : Math.floor(s / 3600) + " ore fa";
    if (s < 172800 && new Date(a - 86400000).getDate() === d.getDate()) return "ieri alle " + t.slice(11, 16);
    return App.dataOra(t);
  }
  const riga = (n, adesso) => `<button type="button" class="nt-r ${n.letta ? "" : "nuova"}" data-n="${n.id}" data-vista="${esc(n.vista)}">${icona(n.tipo)}
      <span class="nt-t"><b>${esc(n.titolo)}</b>${n.testo ? `<span class="nt-x">${esc(n.testo)}</span>` : ""}<small class="mut">${esc(quando(n.creata, adesso))}${n.letta ? "" : `<span class="nt-sr"> · da leggere</span>`}</small></span>
      <span class="nt-p" aria-hidden="true"></span></button>`;

  // ---------------------------------------------------------------- il numero sulla campanella
  let conto = null, voce;
  function metti(n, annuncia) {
    const prima = conto; conto = n; App.contoAttrezzo("notifiche", n);
    const b = $('[data-at="notifiche"]'); if (b) b.setAttribute("aria-label", n ? `Notifiche: ${n} da leggere` : "Notifiche");
    if (!voce) { voce = document.createElement("div"); voce.className = "nt-sr"; voce.setAttribute("role", "status"); voce.setAttribute("aria-live", "polite"); document.body.append(voce); }
    if (annuncia && prima !== null && n > prima) voce.textContent = n === 1 ? "Hai una notifica da leggere" : `Hai ${n} notifiche da leggere`;
    return prima !== null && n > prima;
  }
  let ultimo = 0;
  async function aggiorna() {
    if (document.visibilityState !== "visible") return;
    ultimo = Date.now();
    const r = await api("/api/notifiche/conto"); if (r.errore) return;
    if (metti(r.n, true) && !(dlg && dlg.open)) {
      const u = await api("/api/notifiche?limite=1&solo=nuove");
      if (u.notifiche && u.notifiche[0] && !document.querySelector("dialog[open]")) avviso("Nuova notifica: " + u.notifiche[0].titolo);
      if (location.hash.split("/")[0] === "#notifiche") App.vai("notifiche");
    }
  }
  setInterval(aggiorna, 60000);     // aggiorna() non chiede niente se la scheda non è in vista
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "visible" && Date.now() - ultimo > 20000) aggiorna(); });

  // Apre la pagina a cui porta la notifica e la segna come letta.
  async function segui(id, vista) {
    const r = await api("/api/notifiche/lette", {json: {id}}); if (!r.errore) metti(r.non_lette);
    if (vista) { const [v, ...p] = vista.split("/"); if (App.viste[v] && App.permessa(App.viste[v])) return App.vai(v, p.join("/")); }
    return false;
  }

  // ---------------------------------------------------------------- il riquadro
  let dlg, chiAveva;
  function costruisci() {
    dlg = document.createElement("dialog"); dlg.id = "nt_dlg"; dlg.setAttribute("aria-labelledby", "nt_tit");
    dlg.innerHTML = `<div class="nt-testa"><h2 id="nt_tit">Notifiche</h2><button type="button" class="b s" id="nt_tutte">Segna tutte come lette</button>
        <button type="button" class="b s g" id="nt_chiudi" aria-label="Chiudi le notifiche">✕</button></div>
      <div class="nt-corpo" id="nt_corpo" aria-live="polite"></div>
      <div class="nt-piede"><button type="button" class="b s g" id="nt_pagina">Vedi tutte</button><button type="button" class="b s g" id="nt_pref">Scegli che cosa ricevere</button></div>`;
    document.body.append(dlg);
    $("#nt_chiudi", dlg).onclick = () => dlg.close();
    dlg.addEventListener("click", e => { if (e.target === dlg) dlg.close(); });
    dlg.addEventListener("close", () => { if (chiAveva && chiAveva.isConnected) chiAveva.focus(); });
    $("#nt_pagina", dlg).onclick = () => { dlg.close(); App.vai("notifiche"); };
    $("#nt_pref", dlg).onclick = () => { dlg.close(); App.vai("notifiche", "preferenze"); };
    $("#nt_tutte", dlg).onclick = async () => { const r = await api("/api/notifiche/lette", {json: {tutte: true}}); if (r.errore) return avviso(r.errore, "rosso");
      metti(0); $$(".nt-r.nuova", dlg).forEach(x => x.classList.remove("nuova")); $("#nt_tutte", dlg).disabled = true; if (location.hash.split("/")[0] === "#notifiche") App.vai("notifiche"); };
    $("#nt_corpo", dlg).addEventListener("click", e => { const b = e.target.closest(".nt-r"); if (!b) return; dlg.close(); chiAveva = null; segui(+b.dataset.n, b.dataset.vista); });
  }
  async function apri(bottone) {
    if (!dlg) costruisci();
    if (dlg.open) return dlg.close();
    if (document.querySelector("dialog[open]")) return;
    chiAveva = bottone || document.activeElement;
    const c = $("#nt_corpo", dlg); c.innerHTML = `<p class="mut" style="padding:18px 16px;margin:0">Carico…</p>`; dlg.showModal();
    const r = await api("/api/notifiche?limite=12");
    if (r.errore) { c.innerHTML = `<div class="avviso rosso" style="margin:14px">${esc(r.errore)}</div>`; return; }
    metti(r.non_lette); $("#nt_tutte", dlg).disabled = !r.non_lette;
    c.innerHTML = r.notifiche.length ? r.notifiche.map(n => riga(n, r.adesso)).join("") + (r.altre ? `<p class="mut" style="padding:10px 16px;margin:0;font-size:13px">Le più vecchie sono nella pagina «Vedi tutte».</p>` : "")
      : vuoto("Nessuna notifica", io.team ? "Qui arriva quello che succede: registrazioni, segnalazioni, richieste, corsi completati." : "Qui arriva quello che ti riguarda: nuovi post, corsi, sondaggi, risposte.");
    const primo = $(".nt-r", c); if (primo) primo.focus();
  }
  App.attrezzo("notifiche", {titolo: "Notifiche", ordine: 20, azione: apri});

  // ---------------------------------------------------------------- la pagina con tutte le notifiche e le preferenze
  let filtro = "";
  App.registra("notifiche", {titolo: "Notifiche", gruppo: "Altro", ordine: 96, nascosta: true, async disegna(m, par) {
    const [r, p] = await Promise.all([api("/api/notifiche?" + (filtro ? "solo=nuove" : "")), api("/api/notifiche/preferenze")]);
    if (r.errore) { m.innerHTML = `<h1>Notifiche</h1><div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    metti(r.non_lette);
    let ultima = r.notifiche.length ? r.notifiche[r.notifiche.length - 1].id : 0;
    const righe = (l, adesso) => l.map(n => `<div class="nt-riga" data-riga="${n.id}">${riga(n, adesso)}<button type="button" class="nt-via" data-via="${n.id}" aria-label="Elimina la notifica: ${esc(n.titolo)}">✕</button></div>`).join("");
    m.innerHTML = `<h1>Notifiche</h1><p class="sotto">${io.team ? "Quello che succede nella sede e chiede uno sguardo." : "Quello che ti riguarda: novità, risposte, appuntamenti."} Tocca una notifica per aprire la pagina giusta. Restano le ultime 200.</p>
      <div class="barra"><div class="schede" role="group" aria-label="Quali notifiche vedere" style="margin:0;border:0"><button data-f="" class="${filtro ? "" : "on"}" aria-pressed="${!filtro}">Tutte</button><button data-f="nuove" class="${filtro ? "on" : ""}" aria-pressed="${!!filtro}">Da leggere${r.non_lette ? " (" + r.non_lette + ")" : ""}</button></div>
        <span class="spazio"></span><button class="b" id="nt_ptutte" ${r.non_lette ? "" : "disabled"}>Segna tutte come lette</button></div>
      <div class="card" style="padding:0;overflow:hidden" id="nt_plista">${r.notifiche.length ? righe(r.notifiche, r.adesso) : vuoto(filtro ? "Niente da leggere" : "Nessuna notifica", filtro ? "Hai già visto tutto." : "Quando succede qualcosa che ti riguarda lo trovi qui e sulla campanella.")}</div>
      <div class="barra" style="margin:12px 0 0"><button class="b" id="nt_paltre" ${r.altre ? "" : "hidden"}>Carica le precedenti</button></div>
      <div class="card nt-pref" id="nt_ppref" style="margin-top:18px" tabindex="-1"><h2>Che cosa vuoi ricevere</h2><p class="sotto" style="margin-bottom:6px">Togli la spunta a quello che non ti serve: vale solo per te e solo per le notifiche dentro la piattaforma.</p>
        <div id="nt_pp">${(p.preferenze || []).map(x => `<label><input type="checkbox" data-tipo="${esc(x.tipo)}" ${x.attiva ? "checked" : ""} ${x.fissa ? "disabled" : ""}><span>${esc(x.etichetta)}${x.fissa ? ` <small class="mut">· sempre attivi</small>` : ""}</span></label>`).join("")}</div><div class="err" id="nt_pe" role="alert"></div></div>`;
    $$("[data-f]", m).forEach(b => b.onclick = () => { filtro = b.dataset.f; App.vai("notifiche"); });
    $("#nt_ptutte", m).onclick = async () => { const x = await api("/api/notifiche/lette", {json: {tutte: true}}); if (x.errore) return avviso(x.errore, "rosso"); avviso("Tutte lette."); App.vai("notifiche"); };
    const l = $("#nt_plista", m);
    l.addEventListener("click", async e => {
      const via = e.target.closest("[data-via]");
      if (via) { const x = await api("/api/notifiche/" + via.dataset.via, {method: "DELETE"}); if (x.errore) return avviso(x.errore, "rosso"); metti(x.non_lette); via.closest(".nt-riga").remove();
        if (!$(".nt-riga", l)) App.vai("notifiche"); return; }
      const b = e.target.closest(".nt-r"); if (!b) return; b.classList.remove("nuova");
      if (await segui(+b.dataset.n, b.dataset.vista) === false) App.vai("notifiche");
    });
    $("#nt_paltre", m).onclick = async () => { const x = await api(`/api/notifiche?prima=${ultima}${filtro ? "&solo=nuove" : ""}`); if (x.errore) return avviso(x.errore, "rosso");
      l.insertAdjacentHTML("beforeend", righe(x.notifiche, x.adesso)); if (x.notifiche.length) ultima = x.notifiche[x.notifiche.length - 1].id; $("#nt_paltre", m).hidden = !x.altre; };
    $$("#nt_pp input", m).forEach(c => c.onchange = async () => { const x = await api("/api/notifiche/preferenze", {json: {tipo: c.dataset.tipo, attiva: c.checked}});
      if (x.errore) { c.checked = !c.checked; $("#nt_pe", m).textContent = x.errore; return; } $("#nt_pe", m).textContent = ""; avviso(c.checked ? "Riceverai queste notifiche." : "Non riceverai più queste notifiche."); });
    if (par === "preferenze") { const c = $("#nt_ppref", m); c.scrollIntoView({block: "start"}); c.focus({preventScroll: true}); }
  }});

  // primo conto appena la pagina è pronta
  if (document.readyState === "complete") aggiorna(); else window.addEventListener("load", aggiorna);
  App.notifiche = {apri, aggiorna};
})();
