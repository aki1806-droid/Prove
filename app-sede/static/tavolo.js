// Agenda del tavolo: trattative, punti, incontri, impegni, linea del tempo e riepilogo. Solo per il team.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  const SP = {da_porre: ["Da porre", ""], posto: ["Posto", "blu"], discussione: ["In discussione", "oro"], ottenuto: ["Ottenuto", "verde"], parziale: ["Ottenuto in parte", "verde"], respinto: ["Respinto", "rosso"]};
  const APERTI = ["da_porre", "posto", "discussione"];
  const PR = {alta: ["Priorità alta", "rosso"], media: ["Priorità media", ""], bassa: ["Priorità bassa", ""]};
  const SI = {aperto: ["Aperto", "oro"], mantenuto: ["Mantenuto", "verde"], non_mantenuto: ["Non mantenuto", "rosso"]};
  const SCHEDE = [["punti", "Punti"], ["incontri", "Incontri"], ["impegni", "Impegni"], ["linea", "Linea del tempo"], ["riepilogo", "Riepilogo"]];
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const oggi = () => iso(new Date()), fra = n => { const d = new Date(); d.setDate(d.getDate() + n); return iso(d); };
  const testo = t => `<span style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(t)}</span>`;
  const peso = b => b > 1048576 ? (b / 1048576).toFixed(1).replace(".", ",") + " MB" : Math.max(1, Math.round(b / 1024)) + " KB";
  const scad = i => !i.scadenza ? `<span class="pill">senza scadenza</span>` : i.stato !== "aperto" ? `<span class="pill">scadenza ${esc(data(i.scadenza))}</span>`
    : i.scaduto ? pill(i.giorni === -1 ? "scaduto ieri" : `scaduto da ${-i.giorni} giorni`, "rosso") : pill(i.giorni === 0 ? "scade oggi" : i.giorni === 1 ? "scade domani" : `fra ${i.giorni} giorni · ${data(i.scadenza)}`, i.giorni <= 7 ? "oro" : "");

  // Il numero accanto alla voce di menu: il nucleo ridisegna il menu a ogni cambio di pagina, quindi lo rimetto.
  let nMenu = 0;
  const conto = n => { nMenu = n || 0; App.conto("tavolo", nMenu); };
  if (io.team) {
    const nav = $("#nav");
    if (nav) new MutationObserver(() => { const e = $('[data-conto="tavolo"]'); if (e && nMenu && e.hidden) App.conto("tavolo", nMenu); }).observe(nav, {childList: true});
    api("/api/tavolo/conto").then(r => { if (!r.errore) conto(r.n); });
  }

  App.registra("tavolo", {titolo: "Tavolo", gruppo: "Sindacale", ordine: 55, soloTeam: true,
    async disegna(m, par) {
      const [id, scheda] = (par || "").split("/");
      return /^\d+$/.test(id) ? trattativa(m, +id, scheda) : elenco(m);
    }});

  const rigaImpegno = (i, conTrattativa) => `<div data-imp="${i.id}" style="align-items:flex-start;flex-wrap:wrap">
      <span class="cresce" style="min-width:180px"><b>${esc(i.chi_testo)}</b>: ${testo(i.cosa)}<br>${i.stato === "aperto" ? "" : pill(SI[i.stato][0], SI[i.stato][1]) + " "}${scad(i)}
        ${conTrattativa ? ` <a href="#tavolo/${i.trattativa_id}/impegni">${esc(i.trattativa)}</a>` : ""}${i.punto ? `<br><small>Punto: ${esc(i.punto)}</small>` : ""}${i.incontro_data ? `<br><small>Dall’incontro del ${esc(data(i.incontro_data))}</small>` : ""}</span>
      <span class="barra" style="margin:0;gap:6px">${i.stato === "aperto" ? `<button class="b s" data-si="mantenuto" aria-label="Segna come mantenuto: ${esc(i.cosa)}">✓ Mantenuto</button><button class="b s r" data-si="non_mantenuto" aria-label="Segna come non mantenuto: ${esc(i.cosa)}">✕ Non mantenuto</button>` : `<button class="b s" data-si="aperto">Riapri</button>`}${conTrattativa ? "" : `<button class="b s" data-im aria-label="Modifica l’impegno">Modifica</button><button class="b s r" data-ie aria-label="Elimina l’impegno">Elimina</button>`}</span></div>`;

  // ------------------------------------------------------------------ elenco delle trattative e scadenze
  async function elenco(m) {
    const d = await api("/api/tavolo");
    if (d.errore) { m.innerHTML = `<h1>Tavolo</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    conto(d.scaduti);
    const carta = t => `<div class="card scheda" data-t="${t.id}" tabindex="0" role="link" aria-label="Apri ${esc(t.titolo)}" style="margin:0;padding:14px">
        <div class="barra" style="margin:0 0 6px">${pill(t.stato === "aperta" ? "Aperta" : "Chiusa", t.stato === "aperta" ? "verde" : "")}${t.impegni_scaduti ? pill(t.impegni_scaduti === 1 ? "1 impegno scaduto" : t.impegni_scaduti + " impegni scaduti", "rosso") : ""}</div>
        <h3>${esc(t.titolo)}</h3><p class="mut" style="margin:2px 0 8px;font-size:13.5px">${t.controparte ? "Con " + esc(t.controparte) : "Controparte non indicata"}</p>
        <p style="margin:0;font-size:13.5px"><b>${t.punti_aperti}</b> punti aperti · <b>${t.ottenuti}</b> ottenuti · <b>${t.impegni_aperti}</b> impegni aperti</p>
        <p class="mut" style="margin:2px 0 0;font-size:13px">${t.incontri ? `${t.incontri === 1 ? "1 incontro" : t.incontri + " incontri"}, ultimo il ${esc(data(t.ultimo_incontro))}` : "Nessun incontro ancora"}</p></div>`;
    m.innerHTML = `<h1>Tavolo</h1><p class="sotto">L’agenda delle trattative: che cosa chiediamo, che cosa si è detto a ogni incontro, chi ha promesso che cosa e per quando.</p>
      <div class="barra"><button class="b p" id="tv_nuova">+ Nuova trattativa</button></div>
      <div class="tre"><div>${d.trattative.length ? `<div class="griglia">${d.trattative.map(carta).join("")}</div>`
          : `<div class="card">${vuoto("Ancora nessuna trattativa", "Comincia da «Nuova trattativa»: basta il titolo. Poi dentro scrivi i punti che chiediamo, gli incontri e gli impegni presi.")}</div>`}</div>
        <div class="card"><h2>Scadenze</h2><p class="mut" style="margin:2px 0 6px;font-size:13px">Impegni aperti di tutte le trattative aperte: prima quelli scaduti.</p>
          <div id="tv_sc">${d.scadenze.length ? `<div class="lista">${d.scadenze.map(i => rigaImpegno(i, true)).join("")}</div>` : vuoto("Nessuna scadenza", "Quando segni un impegno con una data, compare qui.")}</div></div></div>`;
    $("#tv_nuova").onclick = () => formTrattativa(null, r => App.vai("tavolo", r.trattativa.id));
    $$("[data-t]", m).forEach(c => { c.onclick = () => App.vai("tavolo", c.dataset.t); c.onkeydown = e => { if (e.key === "Enter") c.click(); }; });
    $$("#tv_sc [data-si]", m).forEach(b => b.onclick = async () => { const r = await api(`/api/tavolo/impegni/${b.closest("[data-imp]").dataset.imp}/stato`, {json: {stato: b.dataset.si}}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Impegno aggiornato"); elenco(m); });
  }

  function formTrattativa(t, fatto) {
    const n = !t; t = t || {titolo: "", controparte: "", descrizione: ""};
    const c = dialogo(`<div class="barra"><h2>${n ? "Nuova trattativa" : "Modifica la trattativa"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <div class="campi" id="tv_ft"><label class="tutta">Titolo<input type="text" name="titolo" maxlength="140" value="${esc(t.titolo)}" placeholder="Es. Turni e reperibilità"></label>
        <label class="tutta">Controparte<input type="text" name="controparte" maxlength="140" value="${esc(t.controparte)}" placeholder="Es. Direzione delle professioni sanitarie"></label>
        <label class="tutta">Di che cosa si tratta (facoltativo)<textarea name="descrizione" maxlength="3000">${esc(t.descrizione)}</textarea></label></div>
      <p class="err" id="tv_fte" role="alert" style="margin:8px 0 0"></p>
      <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="tv_fts">${n ? "Crea" : "Salva"}</button></div>`);
    $("#tv_fts", c).onclick = async () => { const j = modulo($("#tv_ft", c)); if (!n) j.id = t.id; const r = await api("/api/tavolo/trattative", {json: j}); if (r.errore) { $("#tv_fte", c).textContent = r.errore; return; } chiudi(); avviso(n ? "Trattativa creata" : "Trattativa salvata"); fatto(r); };
    $("[name=titolo]", c).focus();
  }

  // ------------------------------------------------------------------ una trattativa
  async function trattativa(m, id, scheda) {
    let d = await api(`/api/tavolo/trattative/${id}`), quale = SCHEDE.some(s => s[0] === scheda) ? scheda : "punti";
    if (d.errore) { m.innerHTML = `<div class="barra"><button class="b" id="tv_ind">← Tutte le trattative</button></div><div class="card">${vuoto("Trattativa non trovata", d.errore)}</div>`; $("#tv_ind").onclick = () => App.vai("tavolo"); return; }
    // ogni comando risponde con la trattativa intera aggiornata: la ridisegno senza richiederla
    const esito = (r, frase, dove) => { if (r.errore) { if (dove) dove.textContent = r.errore; else avviso(r.errore, "rosso"); return false; } d = r; conto(d.scaduti); disegna(); if (frase) avviso(frase); return true; };
    const selStato = (attuale, attr) => `<select ${attr} aria-label="Stato del punto">${Object.entries(SP).map(([k, v]) => `<option value="${k}" ${k === attuale ? "selected" : ""}>${v[0]}</option>`).join("")}</select>`;

    const punti = () => {
      const carta = p => `<div class="card" data-p="${p.id}" style="margin:0 0 10px">
          <div class="barra" style="margin:0 0 6px">${pill(SP[p.stato][0], SP[p.stato][1])}${pill(PR[p.priorita][0], PR[p.priorita][1])}<span class="spazio"></span><label class="mut" style="font-size:13px">Cambia stato ${selStato(p.stato, "data-ps")}</label></div>
          <h3 style="font-size:16.5px;overflow-wrap:anywhere">${esc(p.richiesta)}</h3>
          ${p.nostra || p.loro ? `<dl style="margin-top:8px">${p.nostra ? `<dt>Noi</dt><dd>${testo(p.nostra)}</dd>` : ""}${p.loro ? `<dt>Controparte</dt><dd>${testo(p.loro)}</dd>` : ""}</dl>` : `<p class="mut" style="margin:6px 0 0;font-size:13.5px">Posizioni non ancora scritte.</p>`}
          ${p.note ? `<p class="mut" style="margin:8px 0 0;font-size:13.5px">Note: ${testo(p.note)}</p>` : ""}
          <details style="margin-top:8px"><summary class="mut" style="cursor:pointer;font-size:13.5px">Storia del punto (${p.storia.length})</summary><div class="lista" style="font-size:13.5px">${p.storia.map(s => `<div style="align-items:flex-start"><small style="white-space:nowrap">${esc(dataOra(s.quando))}</small><span class="cresce">${s.da ? `${esc(SP[s.da] ? SP[s.da][0] : s.da)} → ` : "Aggiunto come "}<b>${esc(SP[s.a] ? SP[s.a][0] : s.a)}</b>${s.nota ? ` — ${esc(s.nota)}` : ""}<br><small>${esc(s.autore || "")}</small></span></div>`).join("")}</div></details>
          <div class="barra" style="margin:10px 0 0"><button class="b s" data-pm>Modifica</button><button class="b s" data-pi>+ Impegno su questo punto</button><button class="b s r" data-pe>Elimina</button></div></div>`;
      const ap = d.punti.filter(p => APERTI.includes(p.stato)), ch = d.punti.filter(p => !APERTI.includes(p.stato));
      return `<div class="card" style="margin-bottom:14px"><label class="c" for="tv_pr">Aggiungi un punto: che cosa chiediamo?</label>
          <div class="barra" style="margin:4px 0 0"><input type="text" id="tv_pr" maxlength="600" style="flex:1;min-width:160px" placeholder="Es. Un infermiere in più nel turno di notte"><select id="tv_pp" aria-label="Priorità"><option value="alta">Alta</option><option value="media" selected>Media</option><option value="bassa">Bassa</option></select><button class="b p" id="tv_pa">Aggiungi</button></div>
          <p class="err" id="tv_pe" role="alert" style="margin:6px 0 0"></p></div>
        ${d.punti.length ? `${ap.length ? `<h2 style="margin:0 0 10px">Aperti (${ap.length})</h2>${ap.map(carta).join("")}` : `<div class="avviso verde">Nessun punto aperto: sono tutti chiusi.</div>`}${ch.length ? `<h2 style="margin:18px 0 10px">Chiusi (${ch.length})</h2>${ch.map(carta).join("")}` : ""}`
          : `<div class="card">${vuoto("Nessun punto ancora", "Scrivi qui sopra la prima richiesta e premi Invio. Le posizioni e le note le aggiungi dopo, con «Modifica».")}</div>`}`;
    };

    const incontri = () => `<div class="barra"><button class="b p" id="tv_in">+ Nuovo incontro</button></div>
      ${d.incontri.length ? d.incontri.map(i => `<div class="card" data-i="${i.id}" style="margin:0 0 12px">
          <div class="barra" style="margin:0 0 6px"><h2>${esc(data(i.data))}</h2>${i.luogo ? `<span class="mut">${esc(i.luogo)}</span>` : ""}<span class="spazio"></span><button class="b s" data-im2>Modifica</button><button class="b s" data-ii>+ Impegno</button><button class="b s r" data-ie2>Elimina</button></div>
          ${i.presenti ? `<p style="margin:0 0 8px"><span class="mut">Presenti:</span> ${testo(i.presenti)}</p>` : ""}
          ${i.verbale ? (i.verbale.length > 600 ? `<details><summary style="cursor:pointer"><b>Verbale</b> <span class="mut">(${i.verbale.length} caratteri: tocca per leggerlo)</span></summary><p style="margin:8px 0 0">${testo(i.verbale)}</p></details>` : `<p style="margin:0"><b>Verbale</b><br>${testo(i.verbale)}</p>`) : `<p class="mut" style="margin:0">Verbale non ancora scritto.</p>`}
          ${i.discussi.length ? `<h3 style="margin:12px 0 2px">Punti discussi</h3><div class="lista">${i.discussi.map(x => `<div style="align-items:flex-start"><span class="cresce"><b>${esc(x.richiesta)}</b>${x.detto ? `<br>${testo(x.detto)}` : ""}</span></div>`).join("")}</div>` : ""}
          <h3 style="margin:12px 0 2px">Allegati</h3>
          <div class="lista">${i.allegati.map(a => `<div><span class="cresce"><a href="/api/tavolo/allegati/${a.id}" target="_blank" rel="noopener">${esc(a.nome)}</a> <small>${peso(a.peso)}</small></span><button class="b s r" data-ae="${a.id}" aria-label="Elimina l’allegato ${esc(a.nome)}">Elimina</button></div>`).join("")}</div>
          <div class="barra" style="margin:6px 0 0"><label class="b s" style="cursor:pointer">+ Allega un PDF<input type="file" accept="application/pdf,.pdf" data-af hidden></label><span class="err" data-am role="alert"></span></div></div>`).join("")
        : `<div class="card">${vuoto("Nessun incontro ancora", "Dopo ogni incontro premi «Nuovo incontro»: data, presenti, verbale e, per ogni punto discusso, che cosa si è detto.")}</div>`}`;

    const impegni = () => {
      const ap = d.impegni.filter(i => i.stato === "aperto"), ch = d.impegni.filter(i => i.stato !== "aperto");
      return `<div class="barra"><button class="b p" id="tv_gn">+ Nuovo impegno</button></div>
        ${d.impegni.length ? `<div class="card"><h2>Aperti (${ap.length})</h2><div class="lista">${ap.map(i => rigaImpegno(i)).join("") || `<div class="mut">Nessun impegno aperto.</div>`}</div></div>
          ${ch.length ? `<div class="card"><h2>Chiusi (${ch.length})</h2><div class="lista">${ch.map(i => rigaImpegno(i)).join("")}</div></div>` : ""}`
          : `<div class="card">${vuoto("Nessun impegno ancora", "Segna qui chi ha promesso che cosa e per quando: noi, la controparte o una persona precisa. Alla scadenza lo trovi in evidenza.")}</div>`}`;
    };

    const linea = () => {
      const T = {incontro: ["Incontro", "blu"], stato: ["Punto", ""], impegno: ["Impegno", "oro"], esito: ["Esito", ""], scaduto: ["Scaduto", "rosso"]};
      const tono = x => x.tipo === "stato" ? (SP[x.a] || ["", ""])[1] : x.tipo === "esito" ? (SI[x.a] || ["", ""])[1] : T[x.tipo][1];
      return `<div class="card">${d.linea.length ? `<p class="mut" style="margin:0 0 6px;font-size:13px">Dal più recente: incontri, cambi di stato dei punti, impegni presi e scaduti.</p><div class="lista">${d.linea.map(x => `<div style="align-items:flex-start"><small style="width:86px;flex:none">${esc(data(x.quando))}</small><span class="cresce">${pill(T[x.tipo][0], tono(x))} <b>${esc(x.titolo)}</b>${x.testo ? `<br>${testo(x.testo)}` : ""}${x.autore ? `<br><small>${esc(x.autore)}</small>` : ""}</span></div>`).join("")}</div>`
        : vuoto("Linea del tempo vuota", "Si riempie da sola con gli incontri, i cambi di stato dei punti e gli impegni.")}</div>`;
    };

    const riepilogo = () => `<div class="card"><div class="barra" style="margin:0 0 4px"><h2>Stato della trattativa</h2><span class="spazio"></span><button class="b p" id="tv_rc">Copia il testo</button><a class="b" href="/api/tavolo/trattative/${id}/riepilogo.pdf" target="_blank" rel="noopener">Apri il PDF</a><a class="b" href="/api/tavolo/trattative/${id}/riepilogo.pdf?scarica=1" download>Scarica il PDF</a></div>
        <p class="mut" style="margin:0 0 10px;font-size:13px">Testo pronto da incollare in una mail o in un messaggio. È ricavato solo da quello che è scritto nelle schede: per cambiarlo, correggi punti e impegni.</p>
        <pre id="tv_rt" tabindex="0" style="white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:14px;margin:0;background:var(--grigio2);border-radius:10px;padding:14px">Preparo il riepilogo…</pre></div>`;

    function disegna() {
      const t = d.trattativa, ns = d.impegni.filter(i => i.scaduto).length;
      const n = {punti: d.punti.length, incontri: d.incontri.length, impegni: d.impegni.filter(i => i.stato === "aperto").length};
      m.innerHTML = `<div class="barra"><button class="b" id="tv_ind">← Tutte le trattative</button><span class="spazio"></span><button class="b s" id="tv_tm">Modifica</button><button class="b s" id="tv_ts">${t.stato === "aperta" ? "Chiudi la trattativa" : "Riapri la trattativa"}</button><button class="b s r" id="tv_te">Elimina</button></div>
        <div class="barra" style="margin-bottom:6px">${pill(t.stato === "aperta" ? "Aperta" : "Chiusa", t.stato === "aperta" ? "verde" : "")}${ns ? pill(ns === 1 ? "1 impegno scaduto" : ns + " impegni scaduti", "rosso") : ""}</div>
        <h1 style="overflow-wrap:anywhere">${esc(t.titolo)}</h1><p class="sotto">${t.controparte ? "Con " + esc(t.controparte) : "Controparte non indicata"}${t.descrizione ? `<br>${testo(t.descrizione)}` : ""}</p>
        <div class="schede" role="tablist">${SCHEDE.map(([k, e]) => `<button role="tab" aria-selected="${k === quale}" class="${k === quale ? "on" : ""}" data-s="${k}">${e}${n[k] !== undefined ? ` <small>${n[k]}</small>` : ""}</button>`).join("")}</div>
        <div id="tv_c">${{punti, incontri, impegni, linea, riepilogo}[quale]()}</div>`;
      lega();
    }

    function lega() {
      const t = d.trattativa;
      $("#tv_ind").onclick = () => App.vai("tavolo");
      $$(".schede [data-s]", m).forEach(b => b.onclick = () => { quale = b.dataset.s; history.replaceState(null, "", `#tavolo/${id}/${quale}`); disegna(); });
      $("#tv_tm").onclick = () => formTrattativa(t, r => esito(r));
      $("#tv_ts").onclick = async () => esito(await api("/api/tavolo/trattative", {json: {id, titolo: t.titolo, controparte: t.controparte, descrizione: t.descrizione, stato: t.stato === "aperta" ? "chiusa" : "aperta"}}), t.stato === "aperta" ? "Trattativa chiusa" : "Trattativa riaperta");
      $("#tv_te").onclick = async () => { if (!await conferma("Eliminare tutta la trattativa? Si perdono punti, incontri, verbali, allegati e impegni. Non si può annullare.", "Elimina tutto")) return; const r = await api(`/api/tavolo/trattative/${id}`, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Trattativa eliminata"); App.vai("tavolo"); };

      if (quale === "punti") {
        const agg = async () => { const v = $("#tv_pr").value.trim(); if (!v) { $("#tv_pe").textContent = "Scrivi che cosa chiediamo."; return; } if (esito(await api("/api/tavolo/punti", {json: {trattativa_id: id, richiesta: v, priorita: $("#tv_pp").value}}), "Punto aggiunto", $("#tv_pe"))) $("#tv_pr").focus(); };
        $("#tv_pa").onclick = agg; $("#tv_pr").onkeydown = e => { if (e.key === "Enter") agg(); };
        $$("[data-p]", m).forEach(c => { const p = d.punti.find(x => x.id === +c.dataset.p);
          $("[data-ps]", c).onchange = async e => { if (!esito(await api(`/api/tavolo/punti/${p.id}/stato`, {json: {stato: e.target.value}}), `Stato: ${SP[e.target.value][0]}`)) e.target.value = p.stato; };
          $("[data-pm]", c).onclick = () => formPunto(p);
          $("[data-pi]", c).onclick = () => formImpegno(null, {punto_id: p.id});
          $("[data-pe]", c).onclick = async () => { if (await conferma("Eliminare questo punto con la sua storia?", "Elimina")) esito(await api(`/api/tavolo/punti/${p.id}`, {method: "DELETE"}), "Punto eliminato"); }; });
      }
      if (quale === "incontri") {
        $("#tv_in").onclick = () => formIncontro(null);
        $$("[data-i]", m).forEach(c => { const i = d.incontri.find(x => x.id === +c.dataset.i);
          $("[data-im2]", c).onclick = () => formIncontro(i);
          $("[data-ii]", c).onclick = () => formImpegno(null, {incontro_id: i.id});
          $("[data-ie2]", c).onclick = async () => { if (await conferma("Eliminare questo incontro con il verbale e gli allegati?", "Elimina")) esito(await api(`/api/tavolo/incontri/${i.id}`, {method: "DELETE"}), "Incontro eliminato"); };
          $("[data-af]", c).onchange = async e => { const f = e.target.files[0], mm = $("[data-am]", c); if (!f) return; mm.className = "mut"; mm.textContent = "Carico…"; const fd = new FormData(); fd.append("file", f); mm.className = "err"; esito(await api(`/api/tavolo/incontri/${i.id}/allegati`, {body: fd}), "PDF allegato", mm); };
          $$("[data-ae]", c).forEach(b => b.onclick = async () => { if (await conferma("Eliminare questo allegato?", "Elimina")) esito(await api(`/api/tavolo/allegati/${b.dataset.ae}`, {method: "DELETE"}), "Allegato eliminato"); }); });
      }
      if (quale === "impegni") {
        $("#tv_gn").onclick = () => formImpegno(null, {});
        $$("[data-imp]", m).forEach(c => { const i = d.impegni.find(x => x.id === +c.dataset.imp);
          $$("[data-si]", c).forEach(b => b.onclick = async () => esito(await api(`/api/tavolo/impegni/${i.id}/stato`, {json: {stato: b.dataset.si}}), `Impegno: ${SI[b.dataset.si][0].toLowerCase()}`));
          $("[data-im]", c).onclick = () => formImpegno(i, {});
          $("[data-ie]", c).onclick = async () => { if (await conferma("Eliminare questo impegno?", "Elimina")) esito(await api(`/api/tavolo/impegni/${i.id}`, {method: "DELETE"}), "Impegno eliminato"); }; });
      }
      if (quale === "riepilogo") {
        api(`/api/tavolo/trattative/${id}/riepilogo`).then(r => { const e = $("#tv_rt"); if (e) e.textContent = r.errore || r.testo; });
        $("#tv_rc").onclick = async () => { const e = $("#tv_rt"); try { await navigator.clipboard.writeText(e.textContent); avviso("Testo copiato"); } catch (x) { const s = getSelection(), r = document.createRange(); r.selectNodeContents(e); s.removeAllRanges(); s.addRange(r); avviso("Testo selezionato: copialo con il tasto Copia"); } };
      }
    }

    function formPunto(p) {
      const c = dialogo(`<div class="barra"><h2>Modifica il punto</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
        <div class="campi" id="tv_fp"><label class="tutta">Che cosa chiediamo<textarea name="richiesta" maxlength="600" style="min-height:60px">${esc(p.richiesta)}</textarea></label>
          <label class="tutta">La nostra posizione<textarea name="nostra" maxlength="3000">${esc(p.nostra)}</textarea></label>
          <label class="tutta">La posizione della controparte<textarea name="loro" maxlength="3000">${esc(p.loro)}</textarea></label>
          <label>Stato${selStato(p.stato, 'name="stato"').replace(' aria-label="Stato del punto"', "")}</label>
          <label>Priorità<select name="priorita">${Object.entries(PR).map(([k, v]) => `<option value="${k}" ${k === p.priorita ? "selected" : ""}>${v[0].replace("Priorità ", "")}</option>`).join("")}</select></label>
          <label class="tutta">Se cambi lo stato: una riga sul perché (facoltativa, resta nella storia)<input type="text" name="nota_stato" maxlength="500"></label>
          <label class="tutta">Note<textarea name="note" maxlength="3000" style="min-height:60px">${esc(p.note)}</textarea></label></div>
        <p class="err" id="tv_fpe" role="alert" style="margin:8px 0 0"></p>
        <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="tv_fps">Salva</button></div>`);
      $("#tv_fps", c).onclick = async () => { const r = await api("/api/tavolo/punti", {json: {...modulo($("#tv_fp", c)), id: p.id}}); if (r.errore) { $("#tv_fpe", c).textContent = r.errore; return; } chiudi(); esito(r, "Punto salvato"); };
    }

    function formIncontro(i) {
      const n = !i; i = i || {data: oggi(), luogo: "", presenti: "", verbale: "", discussi: []};
      const detto = Object.fromEntries(i.discussi.map(x => [x.punto_id, x.detto]));
      // prima i punti aperti: sono quelli di cui si parla di solito
      const pp = [...d.punti].sort((a, b) => APERTI.includes(b.stato) - APERTI.includes(a.stato));
      const c = dialogo(`<div class="barra"><h2>${n ? "Nuovo incontro" : "Modifica l’incontro"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
        <div class="campi" id="tv_fi"><label>Data<input type="date" name="data" value="${esc(i.data)}"></label><label>Luogo<input type="text" name="luogo" maxlength="160" value="${esc(i.luogo)}"></label>
          <label class="tutta">Presenti<textarea name="presenti" maxlength="1000" style="min-height:56px" placeholder="Per noi: …&#10;Per la controparte: …">${esc(i.presenti)}</textarea></label>
          <label class="tutta">Verbale: che cosa si è detto e deciso<textarea name="verbale" maxlength="60000" style="min-height:160px">${esc(i.verbale)}</textarea></label></div>
        <h3 style="margin:16px 0 2px">Punti discussi</h3><p class="mut" style="margin:0 0 6px;font-size:13px">Spunta i punti di cui si è parlato: per ognuno puoi scrivere che cosa si è detto e aggiornare lo stato.</p>
        <div id="tv_fd">${pp.length ? pp.map(p => `<div data-dp="${p.id}" style="border-top:1px solid var(--bordo);padding:8px 0">
            <label style="display:flex;gap:8px;align-items:flex-start;cursor:pointer"><input type="checkbox" data-dc ${p.id in detto ? "checked" : ""} style="margin-top:4px"><span class="cresce" style="flex:1;overflow-wrap:anywhere">${esc(p.richiesta)} ${pill(SP[p.stato][0], SP[p.stato][1])}</span></label>
            <div data-dd ${p.id in detto ? "" : "hidden"} style="margin:6px 0 0 24px"><label class="c">Che cosa si è detto<textarea data-dt maxlength="3000" style="min-height:56px">${esc(detto[p.id] || "")}</textarea></label>
              <label class="c" style="margin-top:6px">Stato dopo l’incontro${selStato(p.stato, "data-ds").replace(' aria-label="Stato del punto"', "")}</label></div></div>`).join("")
          : `<p class="mut">Questa trattativa non ha ancora punti: aggiungili dalla scheda «Punti», poi potrai collegarli all’incontro.</p>`}</div>
        <p class="err" id="tv_fie" role="alert" style="margin:8px 0 0"></p>
        <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="tv_fis">Salva l’incontro</button></div>`, {largo: true});
      $$("[data-dc]", c).forEach(k => k.onchange = () => { const dd = $("[data-dd]", k.closest("[data-dp]")); dd.hidden = !k.checked; if (k.checked) $("[data-dt]", dd).focus(); });
      $("#tv_fis", c).onclick = async () => {
        const j = {...modulo($("#tv_fi", c)), discussi: $$("[data-dp]", c).filter(x => $("[data-dc]", x).checked).map(x => ({punto_id: +x.dataset.dp, detto: $("[data-dt]", x).value, stato: $("[data-ds]", x).value}))};
        if (n) j.trattativa_id = id; else j.id = i.id;
        $("#tv_fis", c).disabled = true; const r = await api("/api/tavolo/incontri", {json: j}); $("#tv_fis", c).disabled = false;
        if (r.errore) { $("#tv_fie", c).textContent = r.errore; return; }
        chiudi(); esito(r, n ? "Incontro salvato. Ora puoi allegare il PDF e segnare gli impegni" : "Incontro salvato");
      };
    }

    function formImpegno(i, pre) {
      const n = !i; i = i || {chi: "controparte", chi_nome: "", cosa: "", scadenza: "", punto_id: pre.punto_id || "", incontro_id: pre.incontro_id || (d.incontri[0] && pre.punto_id === undefined && d.incontri[0].data === oggi() ? d.incontri[0].id : "")};
      const c = dialogo(`<div class="barra"><h2>${n ? "Nuovo impegno" : "Modifica l’impegno"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
        <div class="campi" id="tv_fg"><label>Chi si è impegnato<select name="chi"><option value="controparte" ${i.chi === "controparte" ? "selected" : ""}>${esc(d.trattativa.controparte || "La controparte")}</option><option value="noi" ${i.chi === "noi" ? "selected" : ""}>Noi</option><option value="persona" ${i.chi === "persona" ? "selected" : ""}>Una persona precisa…</option></select></label>
          <div id="tv_fgn" ${i.chi === "persona" ? "" : "hidden"}><label class="c">Nome della persona<input type="text" name="chi_nome" maxlength="100" value="${esc(i.chi_nome)}"></label></div>
          <label class="tutta">Che cosa ha promesso<textarea name="cosa" maxlength="1000" style="min-height:60px" placeholder="Es. Inviare la bozza dell’accordo">${esc(i.cosa)}</textarea></label>
          <div class="tutta"><label class="c">Entro quando<input type="date" name="scadenza" value="${esc(i.scadenza || "")}"></label><div class="barra" style="margin:6px 0 0" role="group" aria-label="Scadenze rapide">${[[7, "fra 7 giorni"], [15, "fra 15 giorni"], [30, "fra 30 giorni"]].map(([g, e]) => `<button class="b s" type="button" data-g="${g}">${e}</button>`).join("")}<button class="b s" type="button" data-g="">nessuna</button></div></div>
          <label>Punto collegato<select name="punto_id"><option value="">Nessuno</option>${d.punti.map(p => `<option value="${p.id}" ${p.id === +i.punto_id ? "selected" : ""}>${esc(p.richiesta.slice(0, 70))}</option>`).join("")}</select></label>
          <label>Incontro in cui è stato preso<select name="incontro_id"><option value="">Nessuno</option>${d.incontri.map(x => `<option value="${x.id}" ${x.id === +i.incontro_id ? "selected" : ""}>${esc(data(x.data))}</option>`).join("")}</select></label></div>
        <p class="err" id="tv_fge" role="alert" style="margin:8px 0 0"></p>
        <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="tv_fgs">Salva</button></div>`);
      $("[name=chi]", c).onchange = e => { $("#tv_fgn", c).hidden = e.target.value !== "persona"; if (e.target.value === "persona") $("[name=chi_nome]", c).focus(); };
      $$("[data-g]", c).forEach(b => b.onclick = () => { $("[name=scadenza]", c).value = b.dataset.g ? fra(+b.dataset.g) : ""; });
      $("#tv_fgs", c).onclick = async () => { const j = modulo($("#tv_fg", c)); j.punto_id = +j.punto_id || null; j.incontro_id = +j.incontro_id || null; if (n) j.trattativa_id = id; else j.id = i.id;
        const r = await api("/api/tavolo/impegni", {json: j}); if (r.errore) { $("#tv_fge", c).textContent = r.errore; return; } chiudi(); esito(r, n ? "Impegno segnato" : "Impegno salvato"); };
      $("[name=cosa]", c).focus();
    }

    disegna();
  }
})();
