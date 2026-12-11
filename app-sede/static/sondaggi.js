// Sondaggi: il team li prepara e legge i risultati, i soci votano una volta sola.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, avviso, conferma, modulo, pill, vuoto} = App;

  // Per i soci: quanti sondaggi aspettano il loro voto, accanto alla voce di menu (il menu si ridisegna a ogni pagina).
  let daVotare = 0;
  const mettiConto = n => { if (n !== undefined) daVotare = n || 0; App.conto("sondaggi", io.team ? 0 : daVotare); };
  const aggiornaConto = () => (App.io.team || App.io.aree.includes("sondaggi")) && api("/api/sondaggi/conto").then(r => mettiConto(r.da_votare));
  if (!io.team) {
    const nav = document.getElementById("nav");
    if (nav) new MutationObserver(() => mettiConto()).observe(nav, {childList: true});
    aggiornaConto();
  }

  const STATI = {bozza: ["Bozza", ""], aperto: ["Aperto", "verde"], chiuso: ["Chiuso", "blu"]};
  const TIPI = {singola: "Una sola risposta", multipla: "Più risposte", scala: "Voto da 1 a 5", testo: "Risposta scritta"};
  const stato = s => pill(STATI[s.stato][0], STATI[s.stato][1]);
  const quanti = (n, uno, tanti) => `${n} ${n === 1 ? uno : tanti}`;
  const chiude = s => s.chiusura ? (s.stato === "chiuso" ? `chiuso il ${data(s.chiusura)}` : `si vota fino al ${data(s.chiusura)}`) : (s.stato === "chiuso" ? "chiuso" : "senza scadenza");
  const SPUNTA = "display:flex;gap:10px;align-items:flex-start;margin-top:14px";
  const SCELTA = "display:flex;gap:10px;align-items:center;padding:9px 0;min-height:40px;cursor:pointer";

  // Le domande come le vede chi vota. Con spento=true è l'anteprima del team.
  const htmlDomande = (dd, spento) => dd.map((d, i) => {
    const n = `d${d.id}`, dis = spento ? "disabled" : "";
    let corpo;
    if (d.tipo === "singola") corpo = d.opzioni.map((o, k) => `<label style="${SCELTA}"><input type="radio" name="${n}" value="${k}" ${dis}> <span>${esc(o)}</span></label>`).join("");
    else if (d.tipo === "multipla") corpo = `<small class="mut">Puoi sceglierne più di una.</small>` + d.opzioni.map((o, k) => `<label style="${SCELTA}"><input type="checkbox" name="${n}" value="${k}" ${dis}> <span>${esc(o)}</span></label>`).join("");
    else if (d.tipo === "scala") corpo = `<small class="mut">1 è il minimo, 5 il massimo.</small><div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px">${[1, 2, 3, 4, 5].map(k => `<label class="b" style="cursor:pointer;min-width:52px;justify-content:center"><input type="radio" name="${n}" value="${k}" ${dis}> ${k}</label>`).join("")}</div>`;
    else corpo = `<textarea name="${n}" maxlength="2000" aria-label="${esc(d.testo)}" placeholder="Scrivi qui la tua risposta" ${dis}></textarea>`;
    return `<fieldset class="card" data-d="${d.id}" data-tipo="${d.tipo}" style="margin:14px 0 0;min-inline-size:0"><legend style="float:left;width:100%;padding:0;margin-bottom:8px;font-weight:700">${i + 1}. ${esc(d.testo)} ${d.obbligatoria ? "" : `<small class="mut" style="font-weight:400">(facoltativa)</small>`}</legend><div style="clear:both">${corpo}</div></fieldset>`;
  }).join("");

  const htmlRisultati = (r, s) => {
    const perc = r.soci ? Math.min(100, Math.round(100 * r.voti / r.soci)) : 0;
    return `<div class="card"><h2>Partecipazione</h2><p style="margin:6px 0 8px"><b style="font-size:22px">${r.voti}</b> ${r.voti === 1 ? "persona ha votato" : "persone hanno votato"}${r.soci !== undefined ? ` su ${quanti(r.soci, "socio registrato", "soci registrati")} (${perc}%)` : ""}</p>
        ${r.soci !== undefined ? `<div class="prog" role="img" aria-label="Partecipazione ${perc}%"><i style="width:${perc}%"></i></div>` : ""}</div>
      ${r.voti ? r.domande.map((d, i) => `<div class="card"><h3>${i + 1}. ${esc(d.testo)}</h3><small class="mut">${TIPI[d.tipo]} · ${quanti(d.risposte, "risposta", "risposte")}${d.tipo === "multipla" ? " · le percentuali sono su chi ha risposto, quindi la somma può superare 100" : ""}</small>
        ${d.tipo === "scala" && d.media !== null && d.media !== undefined ? `<p style="margin:8px 0 0">Media <b style="font-size:20px">${String(d.media).replace(".", ",")}</b> su 5</p>` : ""}
        ${d.opzioni ? `<div style="margin-top:10px">${d.opzioni.map(o => `<div style="margin-top:10px"><div style="display:flex;gap:10px;justify-content:space-between"><span style="min-width:0;overflow-wrap:anywhere">${esc(o.testo)}</span><b style="white-space:nowrap">${o.perc}% <small class="mut" style="font-weight:400">· ${o.n}</small></b></div>
          <div class="prog" role="img" aria-label="${esc(o.testo)}: ${o.perc}%" style="margin-top:4px"><i style="width:${o.perc}%"></i></div></div>`).join("")}</div>`
        : d.testi ? (d.testi.length ? `<div class="lista" style="margin-top:6px">${d.testi.map(t => `<div><span class="cresce" style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(t)}</span></div>`).join("")}</div>` : `<p class="mut" style="margin:8px 0 0">Nessuno ha scritto una risposta.</p>`)
        : `<p class="mut" style="margin:8px 0 0">Le risposte scritte le legge solo il team.</p>`}</div>`).join("")
      : `<div class="card">${vuoto("Ancora nessun voto", s.stato === "aperto" ? "I risultati compaiono qui appena arriva il primo voto." : "Nessuno ha votato questo sondaggio.")}</div>`}`;
  };

  App.registra("sondaggi", {titolo: "Sondaggi", gruppo: "Comunità", ordine: 40, soloTeam: false, async disegna(m, par) {
    if (io.team && (par === "nuovo" || /^m\d+$/.test(par))) return modifica(m, par === "nuovo" ? 0 : +par.slice(1));
    if (/^\d+$/.test(par)) return io.team ? schedaTeam(m, +par) : schedaSocio(m, +par);
    return io.team ? elencoTeam(m) : elencoSocio(m);
  }});

  // ---------------------------------------------------------------- team: elenco
  async function elencoTeam(m) {
    const r = await api("/api/sondaggi");
    if (r.errore) { m.innerHTML = `<h1>Sondaggi</h1><div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    m.innerHTML = `<h1>Sondaggi</h1><p class="sotto">Chiedi il parere dei soci: prepari le domande, apri il sondaggio e leggi i risultati mentre arrivano.</p>
      <div class="barra"><button class="b p" id="sn_nuovo">Nuovo sondaggio</button></div>
      ${r.sondaggi.length ? `<div class="griglia">${r.sondaggi.map(s => `<div class="card"><div style="display:flex;gap:8px;align-items:flex-start;justify-content:space-between"><h3 style="min-width:0;overflow-wrap:anywhere">${esc(s.titolo)}</h3>${stato(s)}</div>
          <p class="mut" style="margin:6px 0 10px">${quanti(s.n_domande, "domanda", "domande")} · ${s.anonimo ? "anonimo" : "con nome"} · ${chiude(s)}</p>
          ${s.stato === "bozza" ? `<p style="margin:0 0 12px">Non ancora visibile ai soci.</p>` : `<p style="margin:0 0 4px"><b>${s.voti}</b> ${s.voti === 1 ? "voto" : "voti"} su ${quanti(s.soci, "socio", "soci")}</p><div class="prog" role="img" aria-label="Partecipazione" style="margin-bottom:12px"><i style="width:${s.soci ? Math.min(100, Math.round(100 * s.voti / s.soci)) : 0}%"></i></div>`}
          <button class="b" data-apri="${s.id}">${s.stato === "bozza" ? "Apri la bozza" : "Vedi i risultati"}<span aria-hidden="true"> →</span></button></div>`).join("")}</div>`
        : `<div class="card">${vuoto("Ancora nessun sondaggio", "Tocca «Nuovo sondaggio», scrivi le domande e aprilo: i soci lo trovano subito nella loro pagina.")}</div>`}`;
    $("#sn_nuovo", m).onclick = () => App.vai("sondaggi", "nuovo");
    $$("[data-apri]", m).forEach(b => b.onclick = () => App.vai("sondaggi", b.dataset.apri));
  }

  // ---------------------------------------------------------------- team: scheda con comandi e risultati
  async function schedaTeam(m, id) {
    const r = await api(`/api/sondaggi/${id}`);
    if (r.errore) { m.innerHTML = `<div class="barra"><button class="b" id="sn_ind">← Tutti i sondaggi</button></div><div class="card">${vuoto("Sondaggio non trovato", "Forse è stato eliminato.")}</div>`; $("#sn_ind", m).onclick = () => App.vai("sondaggi"); return; }
    const s = r.sondaggio, bozza = s.stato === "bozza";
    const ris = bozza ? null : (await api(`/api/sondaggi/${id}/risultati`)).risultati;
    m.innerHTML = `<div class="barra"><button class="b" id="sn_ind">← Tutti i sondaggi</button></div>
      <h1 style="overflow-wrap:anywhere">${esc(s.titolo)}</h1>
      <p class="sotto">${stato(s)} ${pill(s.anonimo ? "Anonimo" : "Con nome", s.anonimo ? "oro" : "")} ${quanti(s.n_domande, "domanda", "domande")} · ${chiude(s)}${s.mostra_risultati ? " · chi vota vede i risultati" : ""}</p>
      ${s.descrizione ? `<p style="white-space:pre-wrap;overflow-wrap:anywhere;max-width:70ch;margin:-8px 0 16px">${esc(s.descrizione)}</p>` : ""}
      <div class="barra">
        ${bozza ? `<button class="b p" data-fa="apri">Apri ai soci</button>` : ""}
        ${s.stato === "aperto" ? `<button class="b p" data-fa="chiudi">Chiudi il sondaggio</button>` : ""}
        ${s.stato === "chiuso" ? `<button class="b" data-fa="riapri">Riapri</button>` : ""}
        <button class="b" data-fa="modifica">Modifica</button><button class="b" data-fa="duplica">Duplica</button>
        ${bozza ? "" : `<a class="b" href="/api/sondaggi/${id}/csv" download>Scarica i risultati (CSV)</a>`}
        <span class="spazio"></span><button class="b r" data-fa="elimina">Elimina</button></div>
      <div class="err" role="alert" id="sn_err" style="margin-bottom:10px"></div>
      <div class="avviso">${s.anonimo ? "<b>Sondaggio anonimo.</b> La piattaforma sa chi ha votato (serve a non far votare due volte e alle automazioni), ma le risposte sono salvate senza nome: nemmeno il team può collegarle a una persona. Con pochi voti o con risposte scritte molto precise, però, qualcuno potrebbe riconoscersi: tienine conto quando condividi i risultati."
        : "<b>Sondaggio con nome.</b> Chi vota è avvisato che il team vede le risposte insieme al nome. Nel file CSV trovi una riga per persona."}</div>
      ${bozza ? `<h2 style="margin-top:18px">Anteprima</h2><p class="sotto" style="margin-bottom:0">Così lo vedranno i soci. Finché è una bozza puoi cambiare tutto.</p>${s.domande.length ? htmlDomande(s.domande, true) : `<div class="card" style="margin-top:14px">${vuoto("Mancano le domande", "Tocca «Modifica» e aggiungi almeno una domanda: poi potrai aprire il sondaggio.")}</div>`}`
        : `<h2 style="margin:18px 0 12px">Risultati</h2>${htmlRisultati(ris, s)}`}`;
    $("#sn_ind", m).onclick = () => App.vai("sondaggi");
    const cambia = async st => { const x = await api(`/api/sondaggi/${id}/stato`, {json: {stato: st}}); if (x.errore) { $("#sn_err", m).textContent = x.errore; return; }
      avviso(st === "aperto" ? "Sondaggio aperto: i soci possono votare." : "Sondaggio chiuso."); App.vai("sondaggi", id); };
    $$("[data-fa]", m).forEach(b => b.onclick = async () => { const fa = b.dataset.fa;
      if (fa === "modifica") App.vai("sondaggi", "m" + id);
      else if (fa === "apri") { if (await conferma(`Aprire «${s.titolo}» ai soci? Da quel momento domande e anonimato non si possono più cambiare.`, "Apri ai soci", false)) cambia("aperto"); }
      else if (fa === "riapri") cambia("aperto");
      else if (fa === "chiudi") { if (await conferma("Chiudere il sondaggio? I soci non potranno più votare.", "Chiudi", false)) cambia("chiuso"); }
      else if (fa === "duplica") { const x = await api(`/api/sondaggi/${id}/duplica`, {method: "POST"}); if (x.errore) return avviso(x.errore, "rosso"); avviso("Copia creata come bozza: cambia quello che serve."); App.vai("sondaggi", "m" + x.sondaggio.id); }
      else if (fa === "elimina") { if (!await conferma(s.voti ? `Eliminare «${s.titolo}» con i suoi ${quanti(s.voti, "voto", "voti")}? Non si può recuperare.` : `Eliminare «${s.titolo}»?`, "Elimina")) return;
        const x = await api(`/api/sondaggi/${id}`, {method: "DELETE"}); if (x.errore) return avviso(x.errore, "rosso"); avviso("Sondaggio eliminato."); App.vai("sondaggi"); } });
  }

  // ---------------------------------------------------------------- team: nuovo e modifica
  async function modifica(m, id) {
    let s = {titolo: "", descrizione: "", chiusura: "", anonimo: true, mostra_risultati: false, stato: "bozza", domande: []};
    if (id) { const r = await api(`/api/sondaggi/${id}`); if (r.errore) { m.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; } s = r.sondaggio; }
    const bozza = s.stato === "bozza";
    let dom = s.domande.map(d => ({testo: d.testo, tipo: d.tipo, opzioni: d.opzioni.join("\n"), obbligatoria: d.obbligatoria}));
    if (!id) dom = [{testo: "", tipo: "singola", opzioni: "", obbligatoria: true}];
    m.innerHTML = `<div class="barra"><button class="b" id="sn_ind">← ${id ? "Torna al sondaggio" : "Tutti i sondaggi"}</button></div>
      <h1>${id ? "Modifica il sondaggio" : "Nuovo sondaggio"}</h1><p class="sotto">${bozza ? "Resta una bozza finché non lo apri: i soci non vedono niente prima." : "Il sondaggio è già stato aperto: puoi correggere titolo, descrizione, scadenza e visibilità dei risultati."}</p>
      <div class="card" id="sn_testa"><div class="campi"><label class="tutta">Titolo<input type="text" name="titolo" maxlength="140" value="${esc(s.titolo)}" placeholder="Es. Turni estivi: cosa ne pensi?"></label>
          <label class="tutta">Descrizione (facoltativa)<textarea name="descrizione" maxlength="1500" placeholder="Due righe per dire perché lo chiedi e cosa farai con le risposte.">${esc(s.descrizione)}</textarea></label>
          <label>Si vota fino al (facoltativo)<input type="date" name="chiusura" value="${esc(s.chiusura)}"></label></div>
        <label style="${SPUNTA}"><input type="checkbox" name="anonimo" ${s.anonimo ? "checked" : ""} ${bozza ? "" : "disabled"}> <span><b>Sondaggio anonimo</b><br><small class="mut">Le risposte sono salvate senza nome: nessuno, nemmeno il team, può collegarle a chi le ha date. Resta registrato solo chi ha votato, per impedire il doppio voto. ${bozza ? "Dopo l’apertura questa scelta non si può più cambiare." : "Non si può più cambiare perché il sondaggio è già stato aperto."}</small></span></label>
        <label style="${SPUNTA}"><input type="checkbox" name="mostra_risultati" ${s.mostra_risultati ? "checked" : ""}> <span><b>Mostra i risultati a chi ha votato</b><br><small class="mut">Dopo il voto il socio vede numeri e percentuali. Le risposte scritte restano visibili solo al team.</small></span></label></div>
      <h2 style="margin:20px 0 0">Domande</h2>
      ${bozza ? `<div id="sn_dom"></div><div class="barra" style="margin:14px 0 0"><button class="b" id="sn_piu">+ Aggiungi una domanda</button></div>`
        : `<div class="avviso" style="margin-top:10px">Le domande non si possono più cambiare perché qualcuno potrebbe avere già risposto. Per farne una versione diversa torna al sondaggio e tocca «Duplica».</div>`}
      <div class="err" role="alert" id="sn_err" style="margin-top:14px"></div>
      <div class="barra" style="margin:10px 0 0"><button class="b p" id="sn_salva">${bozza ? "Salva la bozza" : "Salva"}</button>${bozza ? `<button class="b" id="sn_salvapri">Salva e apri ai soci</button>` : ""}<button class="b g" id="sn_ann">Annulla</button></div>`;
    const indietro = () => App.vai("sondaggi", id || "");
    $("#sn_ind", m).onclick = indietro; $("#sn_ann", m).onclick = indietro;

    const leggi = () => { $$("[data-q]", m).forEach((c, i) => { const j = modulo(c); dom[i] = {testo: j.testo, tipo: j.tipo, opzioni: j.opzioni, obbligatoria: j.obbligatoria}; }); };
    const disegnaDom = fuoco => {
      $("#sn_dom", m).innerHTML = dom.length ? dom.map((d, i) => `<div class="card" data-q="${i}" style="margin-top:14px">
          <div class="barra" style="margin-bottom:8px"><b>Domanda ${i + 1}</b><span class="spazio"></span>
            <button class="b s" data-su="${i}" ${i ? "" : "disabled"} aria-label="Sposta su la domanda ${i + 1}">↑</button><button class="b s" data-giu="${i}" ${i < dom.length - 1 ? "" : "disabled"} aria-label="Sposta giù la domanda ${i + 1}">↓</button>
            <button class="b s r" data-via="${i}" aria-label="Togli la domanda ${i + 1}">Togli</button></div>
          <div class="campi"><label class="tutta">Testo della domanda<input type="text" name="testo" maxlength="300" value="${esc(d.testo)}" placeholder="Es. Quale turno preferisci?"></label>
            <label>Tipo di risposta<select name="tipo">${Object.entries(TIPI).map(([k, t]) => `<option value="${k}" ${k === d.tipo ? "selected" : ""}>${t}</option>`).join("")}</select></label>
            <label class="tutta" data-opz ${d.tipo === "singola" || d.tipo === "multipla" ? "" : `hidden style="display:none"`}>Risposte possibili, una per riga<textarea name="opzioni" placeholder="Mattina&#10;Pomeriggio&#10;Notte">${esc(d.opzioni)}</textarea></label></div>
          <p class="mut" data-nota style="margin:8px 0 0;font-size:13px" ${d.tipo === "scala" || d.tipo === "testo" ? "" : "hidden"}>${d.tipo === "scala" ? "Chi vota sceglie un numero da 1 (minimo) a 5 (massimo): dillo nella domanda, per esempio «Quanto sei soddisfatto, da 1 a 5?»." : "Chi vota scrive liberamente."}</p>
          <label style="display:flex;gap:8px;align-items:center;margin-top:10px"><input type="checkbox" name="obbligatoria" ${d.obbligatoria ? "checked" : ""}> Risposta obbligatoria</label></div>`).join("")
        : `<div class="card" style="margin-top:14px">${vuoto("Nessuna domanda", "Tocca «Aggiungi una domanda» qui sotto per scrivere la prima.")}</div>`;
      $$("select[name=tipo]", m).forEach(sel => sel.onchange = () => { leggi(); disegnaDom(); });
      const sposta = (i, k) => { leggi(); [dom[i], dom[k]] = [dom[k], dom[i]]; disegnaDom(); };
      $$("[data-su]", m).forEach(b => b.onclick = () => sposta(+b.dataset.su, +b.dataset.su - 1));
      $$("[data-giu]", m).forEach(b => b.onclick = () => sposta(+b.dataset.giu, +b.dataset.giu + 1));
      $$("[data-via]", m).forEach(b => b.onclick = () => { leggi(); dom.splice(+b.dataset.via, 1); disegnaDom(); });
      if (fuoco !== undefined) { const c = $(`[data-q="${fuoco}"] input[name=testo]`, m); if (c) c.focus(); }
    };
    if (bozza) { disegnaDom(); $("#sn_piu", m).onclick = () => { leggi(); dom.push({testo: "", tipo: "singola", opzioni: "", obbligatoria: true}); disegnaDom(dom.length - 1); }; }

    const salva = async apri => {
      const err = $("#sn_err", m), j = modulo($("#sn_testa", m)); err.textContent = ""; if (id) j.id = id;
      if (bozza) { leggi(); j.domande = dom.filter(d => d.testo.trim() || d.opzioni.trim()).map(d => ({...d, opzioni: d.opzioni.split("\n").map(x => x.trim()).filter(Boolean)})); }
      if (apri && !j.domande.length) { err.textContent = "Aggiungi almeno una domanda prima di aprire il sondaggio."; return; }
      const x = await api("/api/sondaggi", {json: j}); if (x.errore) { err.textContent = x.errore; return; }
      const nid = x.sondaggio.id;
      if (apri) { if (!await conferma(`Aprire «${x.sondaggio.titolo}» ai soci? Da quel momento domande e anonimato non si possono più cambiare.`, "Apri ai soci", false)) { avviso("Salvato come bozza."); return App.vai("sondaggi", nid); }
        const y = await api(`/api/sondaggi/${nid}/stato`, {json: {stato: "aperto"}}); if (y.errore) { id = nid; err.textContent = "Bozza salvata, ma non aperta. " + y.errore; return; } avviso("Sondaggio aperto: i soci possono votare."); }
      else avviso(bozza ? "Bozza salvata." : "Sondaggio aggiornato.");
      App.vai("sondaggi", nid);
    };
    $("#sn_salva", m).onclick = () => salva(false);
    if (bozza) $("#sn_salvapri", m).onclick = () => salva(true);
  }

  // ---------------------------------------------------------------- soci: elenco
  async function elencoSocio(m) {
    const r = await api("/api/sondaggi");
    if (r.errore) { m.innerHTML = `<h1>Sondaggi</h1><div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    const da = r.sondaggi.filter(s => s.stato === "aperto" && !s.votato), fatti = r.sondaggi.filter(s => s.votato);
    mettiConto(da.length);
    const carta = s => `<div class="card"><div style="display:flex;gap:8px;align-items:flex-start;justify-content:space-between"><h3 style="min-width:0;overflow-wrap:anywhere">${esc(s.titolo)}</h3>${s.votato ? pill("Hai votato", "verde") : pill("Da votare", "oro")}</div>
        <p class="mut" style="margin:6px 0 12px">${quanti(s.n_domande, "domanda", "domande")} · ${s.anonimo ? "anonimo" : "con nome"} · ${chiude(s)}</p>
        ${s.votato ? (s.vede_risultati ? `<button class="b" data-apri="${s.id}">Vedi i risultati<span aria-hidden="true"> →</span></button>` : `<span class="mut">Grazie: il tuo voto è stato registrato.</span>`) : `<button class="b p" data-apri="${s.id}">Rispondi<span aria-hidden="true"> →</span></button>`}</div>`;
    m.innerHTML = `<h1>Sondaggi</h1><p class="sotto">La sede chiede il tuo parere. Si vota una volta sola per sondaggio e bastano pochi minuti.</p>
      ${da.length ? `<h2 style="margin-bottom:10px">Da votare</h2><div class="griglia">${da.map(carta).join("")}</div>` : `<div class="card">${vuoto(fatti.length ? "Hai votato tutto" : "Nessun sondaggio aperto", "Quando la sede apre un nuovo sondaggio lo trovi qui, con un numero accanto alla voce del menu.")}</div>`}
      ${fatti.length ? `<h2 style="margin:22px 0 10px">Già votati</h2><div class="griglia">${fatti.map(carta).join("")}</div>` : ""}`;
    $$("[data-apri]", m).forEach(b => b.onclick = () => App.vai("sondaggi", b.dataset.apri));
  }

  // ---------------------------------------------------------------- soci: votare e vedere i risultati
  async function schedaSocio(m, id) {
    const r = await api(`/api/sondaggi/${id}`);
    const testa = `<div class="barra"><button class="b" id="sn_ind">← Tutti i sondaggi</button></div>`;
    const torna = () => { $("#sn_ind", m).onclick = () => App.vai("sondaggi"); };
    if (r.errore) { m.innerHTML = `${testa}<div class="card">${vuoto("Sondaggio non disponibile", "Forse è stato chiuso. Torna all’elenco per vedere quelli aperti.")}</div>`; return torna(); }
    const s = r.sondaggio;
    const intest = `${testa}<h1 style="overflow-wrap:anywhere">${esc(s.titolo)}</h1><p class="sotto">${pill(s.anonimo ? "Anonimo" : "Con nome", s.anonimo ? "oro" : "")} ${quanti(s.n_domande, "domanda", "domande")} · ${chiude(s)}</p>
      ${s.descrizione ? `<p style="white-space:pre-wrap;overflow-wrap:anywhere;max-width:70ch;margin:-8px 0 16px">${esc(s.descrizione)}</p>` : ""}`;
    if (s.votato) {
      let corpo = `<div class="avviso verde">Hai già votato questo sondaggio. Grazie per aver partecipato.</div>`;
      if (s.vede_risultati) { const x = await api(`/api/sondaggi/${id}/risultati`); corpo += x.errore ? `<div class="avviso rosso">${esc(x.errore)}</div>` : `<h2 style="margin:18px 0 12px">Risultati finora</h2>${htmlRisultati(x.risultati, s)}`; }
      else corpo += `<div class="card">${vuoto("Risultati riservati al team", "Per questo sondaggio la sede comunicherà l’esito quando sarà chiuso.")}</div>`;
      m.innerHTML = intest + corpo; return torna();
    }
    m.innerHTML = `${intest}<div class="avviso">${s.anonimo ? "<b>Questo sondaggio è anonimo.</b> Le tue risposte vengono salvate senza il tuo nome: nessuno, nemmeno il team, può collegarle a te. La piattaforma registra solo che hai votato, per non far votare due volte. Un consiglio: nelle risposte scritte non mettere dettagli che ti rendono riconoscibile."
        : "<b>Questo sondaggio non è anonimo.</b> Il team vede le tue risposte insieme al tuo nome."}</div>
      <form id="sn_voto" novalidate>${htmlDomande(s.domande)}
        <div class="err" role="alert" id="sn_err" style="margin-top:14px"></div>
        <div class="barra" style="margin:10px 0 0"><button class="b p" type="submit">Invia le risposte</button><small class="mut">Dopo l’invio non si possono più cambiare.</small></div></form>`;
    torna();
    $("#sn_voto", m).onsubmit = async e => {
      e.preventDefault(); const err = $("#sn_err", m), risposte = {}; err.textContent = "";
      for (const f of $$("[data-d]", m)) { const d = s.domande.find(x => x.id === +f.dataset.d), scelti = $$("input:checked", f).map(i => +i.value);
        const v = d.tipo === "multipla" ? scelti : d.tipo === "testo" ? $("textarea", f).value.trim() : (scelti.length ? scelti[0] : "");
        if (d.obbligatoria && (v === "" || (Array.isArray(v) && !v.length))) { err.textContent = `Manca la risposta a «${d.testo}».`; f.scrollIntoView({block: "center"}); const c = $("input,textarea", f); if (c) c.focus({preventScroll: true}); return; }
        risposte[d.id] = v; }
      const b = $("button[type=submit]", m); b.disabled = true;
      const x = await api(`/api/sondaggi/${id}/voto`, {json: {risposte}}); b.disabled = false;
      if (x.errore) { err.textContent = x.errore; return; }
      avviso("Voto registrato. Grazie!"); aggiornaConto(); App.vai("sondaggi", id);
    };
  }
})();
