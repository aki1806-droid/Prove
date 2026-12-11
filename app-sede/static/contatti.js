// Contatti — elenco e scheda, percorso (kanban), attività del team, importazione ed esportazione CSV. Solo per il team.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, iniziali, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  const STATI = {contatto: "Contatto", interessato: "Interessato", iscritto: "Iscritto", ex: "Ex iscritto"};
  const TONO = {contatto: "", interessato: "oro", iscritto: "verde", ex: "rosso"};
  const nomeDi = c => `${c.cognome || ""} ${c.nome || ""}`.trim() || c.email || "Senza nome";
  const pillEt = e => pill(e.nome, ["oro", "rosso", "blu"].includes(e.colore) ? e.colore : "blu");
  const piu = (n, uno, molti) => `${n} ${n === 1 ? uno : molti}`;
  const ritarda = (f, ms = 250) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => f(...a), ms); }; };
  const opzioni = (voci, scelto) => voci.map(([v, t]) => `<option value="${esc(v)}" ${String(v) === String(scelto ?? "") ? "selected" : ""}>${esc(t)}</option>`).join("");
  // Le fasce che scorrono in orizzontale non devono allargare la pagina sul telefono (la colonna del guscio non ha min-width:0).
  const STRETTO = "contain:inline-size";
  const legaChiudi = d => $$("[data-chiudi]", d).forEach(b => b.onclick = chiudi);

  // Numero accanto ad «Attività»: il menu viene ridisegnato a ogni cambio di pagina, quindi lo rimetto ogni volta.
  let nConto = 0;
  const conto = n => { if (n !== undefined && n !== null) nConto = n; App.conto("attivita", nConto); };
  if (io.team) {
    new MutationObserver(() => conto()).observe($("#nav"), {childList: true});
    api("/api/contatti/attivita/conto").then(r => conto(r.conto || 0));
  }

  // ------------------------------------------------------------------ elenco
  const F = {q: "", stato: "", etichetta: "", uo: "", ordine: "cognome", pagina: 1};
  const scelti = new Set();
  let tuttiFiltro = false, giro = 0;
  const filtri = () => ({q: F.q, stato: F.stato, etichetta: F.etichetta, uo: F.uo});
  const qs = () => new URLSearchParams(F).toString();
  const azzeraFiltri = () => Object.assign(F, {q: "", stato: "", etichetta: "", uo: "", pagina: 1});

  function lista(m) {
    m.innerHTML = `<div class="barra" style="margin-bottom:0"><h1 style="flex:1;min-width:160px">Contatti</h1>
        <button class="b" id="ct_imp">Importa</button><a class="b" id="ct_esp" href="/api/contatti/esporta" title="Scarica un file per Excel con i contatti filtrati">Esporta</a>
        <button class="b p" id="ct_nuovo">+ Nuovo contatto</button></div>
      <p class="sotto">Tutte le persone che la sede conosce. Cerca, filtra e apri una scheda per vedere storia, note e attività.</p>
      <div class="barra"><input type="search" id="ct_q" value="${esc(F.q)}" placeholder="Cerca per nome, mail, telefono, matricola…" aria-label="Cerca nei contatti" style="flex:1;min-width:200px">
        <select id="ct_et" aria-label="Filtra per etichetta" hidden></select><select id="ct_uo" aria-label="Filtra per unità operativa" hidden></select>
        <select id="ct_ord" aria-label="Ordine dell’elenco">${opzioni([["cognome", "In ordine di cognome"], ["recenti", "Prima i più recenti"]], F.ordine)}</select></div>
      <div class="schede" id="ct_stati" role="group" aria-label="Filtra per stato" style="${STRETTO}"></div>
      <div id="ct_massa" aria-live="polite"></div>
      <div class="card" id="ct_ris"><p class="mut">Carico…</p></div>
      <div class="barra" id="ct_pag" style="margin:14px 0 0;justify-content:center"></div>`;
    let rif = {uo: [], etichette: []};
    const cambia = (k, v) => { F[k] = v; if (k !== "pagina") { F.pagina = 1; scelti.clear(); tuttiFiltro = false; } carica(); };
    $("#ct_q").oninput = ritarda(e => cambia("q", e.target.value.trim()));
    $("#ct_et").onchange = e => cambia("etichetta", e.target.value);
    $("#ct_uo").onchange = e => cambia("uo", e.target.value);
    $("#ct_ord").onchange = e => cambia("ordine", e.target.value);
    $("#ct_nuovo").onclick = () => apriContatto(null, rif, id => App.vai("contatti", id));
    $("#ct_imp").onclick = () => apriImporta(carica);

    function massa(d) {
      const n = tuttiFiltro ? d.totale : scelti.size, box = $("#ct_massa");
      if (!n) { box.innerHTML = ""; return; }
      box.innerHTML = `<div class="avviso verde"><div class="barra" style="margin:0"><b>${tuttiFiltro ? `Tutti i ${d.totale} contatti dell’elenco` : piu(n, "contatto scelto", "contatti scelti")}</b>
        ${!tuttiFiltro && d.totale > scelti.size ? `<button class="b s" id="ms_tutti">Scegli tutti i ${d.totale}</button>` : ""}<span class="spazio"></span>
        <input type="text" id="ms_et" list="ms_dl" maxlength="40" placeholder="Etichetta da aggiungere" aria-label="Etichetta da aggiungere ai contatti scelti" style="width:210px">
        <datalist id="ms_dl">${rif.etichette.map(e => `<option value="${esc(e.nome)}">`).join("")}</datalist>
        <button class="b p s" id="ms_ok">Aggiungi etichetta</button><button class="b s" id="ms_no">Annulla</button></div><div class="err" id="ms_err"></div></div>`;
      if ($("#ms_tutti")) $("#ms_tutti").onclick = () => { tuttiFiltro = true; $$("[data-sel]").forEach(c => c.checked = true); massa(d); };
      $("#ms_no").onclick = () => { scelti.clear(); tuttiFiltro = false; carica(); };
      const vai = async () => {
        const nome = $("#ms_et").value.trim();
        if (!nome) { $("#ms_err").textContent = "Scrivi il nome dell’etichetta."; $("#ms_et").focus(); return; }
        $("#ms_ok").disabled = true;
        const r = await api("/api/contatti/etichetta-a-molti", {json: tuttiFiltro ? {nome, filtri: filtri()} : {nome, ids: [...scelti]}});
        if (r.errore) { $("#ms_err").textContent = r.errore; $("#ms_ok").disabled = false; return; }
        avviso(`Etichetta «${nome}» aggiunta a ${piu(r.aggiunte, "contatto", "contatti")}` + (r.gia ? ` (${r.gia} l’avevano già)` : ""));
        scelti.clear(); tuttiFiltro = false; carica();
      };
      $("#ms_ok").onclick = vai; $("#ms_et").onkeydown = e => { if (e.key === "Enter") vai(); };
    }

    async function carica() {
      const mio = ++giro, d = await api("/api/contatti?" + qs());
      if (mio !== giro || !$("#ct_ris")) return;
      if (d.errore) { $("#ct_ris").innerHTML = `<div class="avviso rosso" style="margin:0">${esc(d.errore)}</div>`; return; }
      rif = d; F.pagina = d.pagina;
      const et = $("#ct_et"), uo = $("#ct_uo");
      et.hidden = !d.etichette.length; et.innerHTML = `<option value="">Tutte le etichette</option>` + opzioni(d.etichette.map(e => [e.id, `${e.nome} (${e.n})`]), F.etichetta);
      uo.hidden = !d.uo.length; uo.innerHTML = `<option value="">Tutte le unità operative</option>` + opzioni(d.uo.map(u => [u, u]), F.uo);
      $("#ct_esp").href = "/api/contatti/esporta?" + new URLSearchParams(filtri()); $("#ct_esp").hidden = !d.totale;
      $("#ct_stati").innerHTML = [["", "Tutti", d.tutti], ...Object.entries(STATI).map(([k, t]) => [k, t, d.conti[k] || 0])]
        .map(([k, t, n]) => `<button class="${F.stato === k ? "on" : ""}" data-s="${k}" aria-pressed="${F.stato === k}">${esc(t)} <small>${n}</small></button>`).join("");
      $$("#ct_stati [data-s]").forEach(b => b.onclick = () => cambia("stato", b.dataset.s));
      const ris = $("#ct_ris"), filtrato = F.q || F.stato || F.etichetta || F.uo;
      if (!d.in_archivio) {
        ris.innerHTML = vuoto("Ancora nessun contatto", "Aggiungi la prima persona a mano, oppure carica un elenco da Excel salvato come CSV.") +
          `<div class="barra" style="justify-content:center;margin:0 0 20px"><button class="b p" id="v_nuovo">+ Nuovo contatto</button><button class="b" id="v_imp">Importa un elenco</button></div>`;
        $("#v_nuovo").onclick = () => $("#ct_nuovo").click(); $("#v_imp").onclick = () => $("#ct_imp").click();
      } else if (!d.totale) {
        ris.innerHTML = vuoto("Nessun contatto con questi filtri", "Prova con meno parole o togli un filtro.") +
          `<div class="barra" style="justify-content:center;margin:0 0 20px"><button class="b" id="v_via">Togli i filtri</button></div>`;
        $("#v_via").onclick = () => { azzeraFiltri(); $("#ct_q").value = ""; carica(); };
      } else {
        const pagTutta = d.contatti.every(c => tuttiFiltro || scelti.has(c.id));
        ris.innerHTML = `<div class="barra" style="margin:0 4px 4px"><label style="display:flex;gap:8px;align-items:center" class="mut"><input type="checkbox" id="ct_tutti" ${pagTutta ? "checked" : ""}> Scegli questa pagina</label>
            <span class="spazio"></span><small class="mut">${piu(d.totale, "contatto", "contatti")}${filtrato ? ` su ${d.in_archivio}` : ""}</small></div>
          <div class="lista">${d.contatti.map(c => { const n = nomeDi(c), sotto = [c.email, c.telefono, c.uo].filter(Boolean).map(esc).join(" · ");
            return `<div><input type="checkbox" data-sel="${c.id}" ${tuttiFiltro || scelti.has(c.id) ? "checked" : ""} aria-label="Scegli ${esc(n)}">
              <a class="cresce" href="#contatti/${c.id}" style="display:flex;gap:12px;align-items:center;text-decoration:none;color:inherit">
                <span class="avatar" aria-hidden="true">${esc(iniziali(n))}</span>
                <span style="min-width:0;overflow-wrap:anywhere"><b>${esc(n)}</b> ${pill(STATI[c.stato] || c.stato, TONO[c.stato])}
                  ${sotto ? `<br><small class="mut">${sotto}</small>` : ""}${c.etichette.length ? `<br>${c.etichette.map(pillEt).join(" ")}` : ""}</span></a></div>`; }).join("")}</div>`;
        $$("[data-sel]", ris).forEach(c => c.onchange = () => { if (tuttiFiltro) { tuttiFiltro = false; d.contatti.forEach(x => scelti.add(x.id)); }
          c.checked ? scelti.add(+c.dataset.sel) : scelti.delete(+c.dataset.sel); massa(d); });
        $("#ct_tutti").onchange = e => { tuttiFiltro = false; d.contatti.forEach(c => e.target.checked ? scelti.add(c.id) : scelti.delete(c.id)); $$("[data-sel]", ris).forEach(c => c.checked = e.target.checked); massa(d); };
      }
      massa(d);
      $("#ct_pag").innerHTML = d.pagine > 1 ? `<button class="b s" id="pg_prima" ${d.pagina <= 1 ? "disabled" : ""}>‹ Precedente</button><span class="mut">Pagina ${d.pagina} di ${d.pagine}</span><button class="b s" id="pg_dopo" ${d.pagina >= d.pagine ? "disabled" : ""}>Successiva ›</button>` : "";
      if (d.pagine > 1) { $("#pg_prima").onclick = () => { cambia("pagina", d.pagina - 1); window.scrollTo(0, 0); }; $("#pg_dopo").onclick = () => { cambia("pagina", d.pagina + 1); window.scrollTo(0, 0); }; }
    }
    return carica();
  }

  // Finestra per creare o modificare un contatto.
  function apriContatto(c, rif, fatto) {
    const nuovo = !c; c = c || {stato: F.stato || "contatto"};
    const campo = (k, t, tipo = "text", extra = "") => `<label>${t}<input type="${tipo}" name="${k}" value="${esc(c[k] || "")}" ${extra}></label>`;
    const d = dialogo(`<form id="cf" novalidate><h2>${nuovo ? "Nuovo contatto" : "Modifica " + esc(nomeDi(c))}</h2>
      <div class="campi" style="margin-top:12px">${campo("nome", "Nome", "text", 'maxlength="60" autocomplete="off"')}${campo("cognome", "Cognome", "text", 'maxlength="60" autocomplete="off"')}
        ${campo("email", "Mail", "email", 'maxlength="120" autocomplete="off" inputmode="email"')}${campo("telefono", "Telefono", "tel", 'maxlength="30" autocomplete="off"')}
        ${campo("matricola", "Matricola", "text", 'maxlength="30"')}${campo("uo", "Unità operativa", "text", 'maxlength="80" list="cf_uo"')}
        ${campo("profilo", "Profilo professionale", "text", 'maxlength="80"')}<label>Stato<select name="stato">${opzioni(Object.entries(STATI), c.stato)}</select></label>
        <label class="tutta">Promemoria fisso (resta in cima alla scheda)<textarea name="note" maxlength="4000" style="min-height:64px">${esc(c.note || "")}</textarea></label></div>
      <datalist id="cf_uo">${(rif.uo || []).map(u => `<option value="${esc(u)}">`).join("")}</datalist>
      <p class="err" id="cf_err" role="alert" style="min-height:1.4em;margin:10px 0 0"></p>
      <div class="barra" style="margin:6px 0 0;justify-content:flex-end"><button type="button" class="b" data-chiudi>Annulla</button><button class="b p" id="cf_ok">${nuovo ? "Crea contatto" : "Salva"}</button></div></form>`);
    $("[name=nome]", d).focus();
    $("#cf").onsubmit = async e => {
      e.preventDefault(); $("#cf_ok").disabled = true;
      const r = await api("/api/contatti" + (nuovo ? "" : "/" + c.id), {json: modulo(d)});
      $("#cf_ok").disabled = false;
      if (r.errore) { $("#cf_err").innerHTML = esc(r.errore) + (r.esistente ? ` <a href="#contatti/${+r.esistente}" id="cf_vai">Apri la sua scheda</a>` : ""); if ($("#cf_vai")) $("#cf_vai").onclick = chiudi; return; }
      chiudi(); avviso(nuovo ? "Contatto creato" : "Modifiche salvate"); fatto(r.id);
    };
  }

  // ------------------------------------------------------------------ importazione CSV
  function apriImporta(fatto) {
    let file = null, mappa = null, aggiorna = true, etichetta = "";
    const d = dialogo(`<h2>Importa contatti da un file</h2><div id="im"></div>`, {largo: true}), box = $("#im", d);
    const passo1 = err => {
      file = mappa = null;
      box.innerHTML = `<p class="sotto" style="margin-bottom:12px">Carica un elenco salvato come CSV (da Excel: «Salva con nome» → «CSV»). La prima riga deve avere i nomi delle colonne:
          nome, cognome, email, telefono, matricola, uo, profilo, stato, etichette. Prima di scrivere qualcosa ti mostro che cosa succederà.</p>
        <label class="c">File CSV<input type="file" id="im_f" accept=".csv,.txt,text/csv" style="display:block;margin-top:6px;max-width:100%"></label>
        <p class="err" role="alert" style="min-height:1.4em">${esc(err || "")}</p>
        <div class="barra" style="margin:0"><a class="b g" href="/api/contatti/modello.csv">Scarica un file di esempio</a><span class="spazio"></span><button class="b" data-chiudi>Annulla</button></div>`;
      legaChiudi(box);
      $("#im_f").onchange = e => { file = e.target.files[0]; if (file) manda(false); };
    };
    async function manda(conferma) {
      const f = new FormData(); f.append("file", file); f.append("aggiorna", aggiorna ? "1" : "0"); f.append("etichetta", etichetta);
      if (mappa) f.append("mappa", JSON.stringify(mappa)); if (conferma) f.append("conferma", "1");
      const ok = $("#im_ok"); if (ok) { ok.disabled = true; ok.textContent = conferma ? "Importo…" : ok.textContent; }
      const r = await api("/api/contatti/importa", {body: f});
      if (r.errore) { if (mappa && $("#im_err")) { $("#im_err").textContent = r.errore; if (ok) ok.disabled = false; } else passo1(r.errore); return; }
      conferma ? passo3(r) : passo2(r);
    }
    const ESITO = {crea: ["Nuovo", "verde"], aggiorna: ["Da aggiornare", "blu"], uguale: ["C’è già", ""], salta: ["Saltato", "rosso"]};
    const NOMI = {nome: "nome", cognome: "cognome", telefono: "telefono", matricola: "matricola", uo: "unità operativa", profilo: "profilo", stato: "stato", etichette: "etichette"};
    function passo2(r) {
      mappa = r.mappa; const c = r.conti, da = c.crea + c.aggiorna;
      box.innerHTML = `<p class="sotto" style="margin-bottom:10px"><b>${esc(file.name)}</b> · ${piu(r.righe_totali, "riga", "righe")}. Non ho ancora scritto niente: controlla e conferma.</p>
        ${r.avviso ? `<div class="avviso">${esc(r.avviso)}</div>` : `<div class="barra">${pill(piu(c.crea, "nuovo", "nuovi"), "verde")}${pill(c.aggiorna + " da aggiornare", "blu")}${pill(piu(c.uguale, "già presente", "già presenti"))}${pill(piu(c.salta, "saltato", "saltati"), c.salta ? "rosso" : "")}</div>`}
        <h3>Colonne del file</h3>
        <div class="campi" style="margin:8px 0 14px">${r.colonne.map((h, i) => `<label>«${esc(h || "senza nome")}»${r.esempi[i].filter(Boolean).length ? ` <small>es. ${esc(r.esempi[i].filter(Boolean)[0].slice(0, 24))}</small>` : ""}
          <select data-col="${i}"><option value="">Non importare</option>${opzioni(r.campi, r.mappa[i])}</select></label>`).join("")}</div>
        <div class="campi" style="margin-bottom:14px"><label style="display:flex;gap:8px;align-items:center;color:inherit"><input type="checkbox" id="im_agg" style="width:auto;margin:0" ${aggiorna ? "checked" : ""}> Aggiorna chi c’è già con i dati del file</label>
          <label>Etichetta per tutti (facoltativa)<input type="text" id="im_et" maxlength="40" value="${esc(etichetta)}" placeholder="es. Assemblea di marzo"></label></div>
        ${r.righe.length ? `<div class="tw" style="max-height:260px;overflow-y:auto;border:1px solid var(--bordo);border-radius:10px"><table><tr><th>Riga</th><th>Persona</th><th>Che cosa succede</th></tr>
          ${r.righe.map(x => `<tr><td class="n">${x.riga}</td><td><b>${esc(x.nome)}</b>${x.email ? `<br><small class="mut">${esc(x.email)}</small>` : ""}</td>
            <td>${pill(...ESITO[x.azione])} <small class="mut">${esc(x.azione === "aggiorna" ? "cambia: " + x.cambi.map(k => NOMI[k] || k).join(", ") : x.motivo)}</small></td></tr>`).join("")}</table></div>
          ${r.righe_totali > r.righe.length ? `<p class="mut" style="margin:6px 0 0">Vedi le prime ${r.righe.length} righe; l’importazione le prende tutte.</p>` : ""}` : ""}
        <p class="err" id="im_err" role="alert" style="min-height:1.4em;margin:8px 0 0"></p>
        <div class="barra" style="margin:4px 0 0"><button class="b g" id="im_altro">Cambia file</button><span class="spazio"></span><button class="b" data-chiudi>Annulla</button>
          <button class="b p" id="im_ok" ${da ? "" : "disabled"}>${da ? `Importa ${piu(da, "contatto", "contatti")}` : "Niente da importare"}</button></div>`;
      legaChiudi(box);
      $$("[data-col]", box).forEach(s => s.onchange = () => { mappa = {}; $$("[data-col]", box).forEach(x => { if (x.value) mappa[x.dataset.col] = x.value; }); manda(false); });
      $("#im_agg").onchange = e => { aggiorna = e.target.checked; manda(false); };
      $("#im_et").onchange = e => { etichetta = e.target.value.trim(); manda(false); };
      $("#im_altro").onclick = () => passo1();
      $("#im_ok").onclick = () => manda(true);
    }
    function passo3(r) {
      const c = r.conti;
      box.innerHTML = `<div class="avviso verde">Fatto: ${piu(c.crea, "contatto nuovo", "contatti nuovi")}, ${piu(c.aggiorna, "aggiornato", "aggiornati")}${c.salta ? `, ${piu(c.salta, "riga saltata", "righe saltate")}` : ""}.</div>
        <div class="barra" style="margin:0;justify-content:flex-end"><button class="b p" data-chiudi>Chiudi</button></div>`;
      legaChiudi(box); fatto();
    }
    passo1();
  }

  // ------------------------------------------------------------------ attività: pezzi comuni
  const giorno = (iso, n) => { const d = new Date(iso + "T12:00:00"); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10); };
  function scadenza(a, oggi) {
    if (a.fatta) return `<span class="ok">Fatta${a.fatta_il ? " il " + data(a.fatta_il) : ""}${a.fatta_da ? " da " + esc(a.fatta_da) : ""}</span>`;
    if (!a.scadenza) return "Senza scadenza";
    if (a.scadenza < oggi) return pill("Scaduta il " + data(a.scadenza), "rosso");
    if (a.scadenza === oggi) return pill("Oggi", "oro");
    if (a.scadenza === giorno(oggi, 1)) return pill("Domani");
    return "Entro il " + data(a.scadenza);
  }
  const rigaAttivita = (a, oggi, conContatto = true) => `<div style="align-items:flex-start">
      <input type="checkbox" data-fatta="${a.id}" ${a.fatta ? "checked" : ""} aria-label="${a.fatta ? "Riapri" : "Segna come fatta"}: ${esc(a.titolo)}" style="width:18px;height:18px;margin:3px 0 0;flex:none">
      <div class="cresce" style="overflow-wrap:anywhere"><span ${a.fatta ? 'class="mut" style="text-decoration:line-through"' : ""}>${esc(a.titolo)}</span><br>
        <small class="mut">${[scadenza(a, oggi), a.assegnata_nome ? esc(a.assegnata_a === io.id ? "a me" : "a " + a.assegnata_nome) : "non assegnata",
          conContatto && a.contatto_id ? `<a href="#contatti/${a.contatto_id}">${esc(nomeDi({nome: a.c_nome, cognome: a.c_cognome, email: a.c_email}))}</a>` : ""].filter(Boolean).join(" · ")}</small></div>
      <button class="b g s" data-mod="${a.id}" aria-label="Modifica: ${esc(a.titolo)}">Modifica</button></div>`;
  // Collega le caselle «fatta» e i pulsanti «Modifica» di un elenco di attività.
  function legaAttivita(el, elenco, team, ricarica, fisso) {
    $$("[data-fatta]", el).forEach(c => c.onchange = async () => {
      const r = await api("/api/contatti/attivita/" + c.dataset.fatta, {json: {fatta: c.checked}});
      if (r.errore) { avviso(r.errore, "rosso"); c.checked = !c.checked; return; }
      conto(r.conto); avviso(c.checked ? "Fatta" : "Riaperta"); ricarica();
    });
    $$("[data-mod]", el).forEach(b => b.onclick = () => apriAttivita(elenco.find(a => a.id === +b.dataset.mod), team, ricarica, fisso));
  }
  // Finestra per creare o modificare un'attività. «fisso» è il contatto della scheda da cui si parte: non si cambia.
  function apriAttivita(a, team, fatto, fisso, bozza = {}) {
    const nuova = !a; a = a || {assegnata_a: io.id, scadenza: "", titolo: "", ...bozza};
    let scelto = fisso || (a.contatto_id ? {id: a.contatto_id, nome: a.c_nome, cognome: a.c_cognome, email: a.c_email} : null);
    const d = dialogo(`<form id="af" novalidate><h2>${nuova ? "Nuova attività" : "Modifica attività"}</h2>
      <div class="campi" style="margin-top:12px"><label class="tutta">Che cosa c’è da fare<input type="text" name="titolo" maxlength="200" value="${esc(a.titolo)}"></label>
        <label>Scadenza<input type="date" name="scadenza" value="${esc(a.scadenza || "")}"></label>
        <label>Assegnata a<select name="assegnata_a"><option value="">Nessuno in particolare</option>${opzioni(team.map(u => [u.id, u.id === io.id ? u.nome + " (io)" : u.nome]), a.assegnata_a)}</select></label>
        <div class="tutta"><span class="mut" style="font-size:13px;font-weight:500">Contatto collegato${fisso ? "" : " (facoltativo)"}</span><div id="af_c" style="margin-top:4px"></div></div></div>
      <p class="err" id="af_err" role="alert" style="min-height:1.4em;margin:10px 0 0"></p>
      <div class="barra" style="margin:6px 0 0">${nuova ? "" : `<button type="button" class="b r" id="af_el">Elimina</button>`}<span class="spazio"></span>
        <button type="button" class="b" data-chiudi>Annulla</button><button class="b p" id="af_ok">${nuova ? "Crea attività" : "Salva"}</button></div></form>`);
    const cerca = ritarda(async q => {
      const out = $("#af_r"); if (!out) return;
      if (q.length < 2) { out.innerHTML = ""; return; }
      const r = await api("/api/contatti?per=6&q=" + encodeURIComponent(q));
      if (!$("#af_r") || $("#af_q").value.trim() !== q) return;
      out.innerHTML = (r.contatti || []).length ? r.contatti.map((c, i) => `<button type="button" class="b s" data-i="${i}">${esc(nomeDi(c))}</button>`).join("") : `<small class="mut">Nessun contatto con questo nome.</small>`;
      $$("[data-i]", out).forEach(b => b.onclick = () => { scelto = r.contatti[+b.dataset.i]; collegato(); });
    });
    function collegato() {
      const box = $("#af_c");
      if (scelto) { box.innerHTML = `<span class="barra" style="margin:0">${pill(nomeDi(scelto), "blu")}${fisso ? "" : `<button type="button" class="b g s" id="af_via">Togli</button>`}</span>`;
        if (!fisso) $("#af_via").onclick = () => { scelto = null; collegato(); $("#af_q").focus(); }; return; }
      box.innerHTML = `<input type="search" id="af_q" placeholder="Cerca un contatto per nome o mail…" aria-label="Cerca un contatto da collegare" style="width:100%"><div class="barra" id="af_r" style="margin:8px 0 0"></div>`;
      $("#af_q").oninput = e => cerca(e.target.value.trim());
      $("#af_q").onkeydown = e => { if (e.key === "Enter") e.preventDefault(); };
    }
    collegato(); $("[name=titolo]", d).focus();
    $("#af").onsubmit = async e => {
      e.preventDefault(); $("#af_ok").disabled = true;
      const r = await api("/api/contatti/attivita" + (nuova ? "" : "/" + a.id), {json: {...modulo($("#af")), contatto_id: scelto ? scelto.id : ""}});
      $("#af_ok").disabled = false;
      if (r.errore) { $("#af_err").textContent = r.errore; return; }
      conto(r.conto); chiudi(); avviso(nuova ? "Attività creata" : "Attività salvata"); fatto();
    };
    if (!nuova) $("#af_el").onclick = async () => {
      if (!await conferma(`Eliminare l’attività «${a.titolo}»?`, "Elimina")) return;
      const r = await api("/api/contatti/attivita/" + a.id, {method: "DELETE"});
      if (r.errore) { $("#af_err").textContent = r.errore; return; }
      conto(r.conto); chiudi(); avviso("Attività eliminata"); fatto();
    };
  }

  // ------------------------------------------------------------------ scheda di un contatto
  const DETTAGLIO = e => { const d = e.dati || {}, p = [];
    if (d.etichetta) p.push(pill(d.etichetta, "blu")); if (d.stato) p.push("→ " + esc(STATI[d.stato] || d.stato));
    if (d.fonte) p.push("da " + esc(d.fonte)); if (d.titolo) p.push("«" + esc(d.titolo) + "»"); return p.length ? " " + p.join(" ") : ""; };

  async function scheda(m, id) {
    let d = await api("/api/contatti/" + encodeURIComponent(id));
    if (d.errore) { m.innerHTML = `<div class="barra"><a class="b" href="#contatti">‹ Tutti i contatti</a></div><h1>Contatto non trovato</h1><div class="card" style="margin-top:14px">${vuoto("Questa scheda non si apre", d.errore)}</div>`; return; }
    const cid = d.contatto.id, admin = io.ruolo === "admin";
    m.innerHTML = `<div class="barra"><a class="b g" href="#contatti" style="padding-left:0">‹ Tutti i contatti</a></div>
      <div class="barra" style="margin-bottom:18px"><span class="avatar" id="sc_av" aria-hidden="true" style="width:52px;height:52px;font-size:18px"></span>
        <div style="flex:1;min-width:180px"><h1 id="sc_nome" style="overflow-wrap:anywhere"></h1><p class="sotto" id="sc_sotto" style="margin:0"></p></div>
        <label class="mut" style="font-size:13px;font-weight:500;display:flex;gap:8px;align-items:center">Stato <select id="sc_stato">${opzioni(Object.entries(STATI), d.contatto.stato)}</select></label>
        <button class="b" id="sc_mod">Modifica</button><button class="b r" id="sc_el">Elimina</button></div>
      <div class="tre"><div>
          <div class="card"><h2>Dati</h2><div id="sc_dati" style="margin-top:10px"></div></div>
          <div class="card"><h2>Note</h2>
            <textarea id="sc_nota" maxlength="4000" aria-label="Nuova nota" placeholder="Scrivi una nota: una telefonata, una richiesta, un promemoria…" style="min-height:58px;margin-top:10px"></textarea>
            <div class="barra" style="margin:6px 0 4px"><small class="mut">Invio salva · Maiusc+Invio va a capo</small><span class="spazio"></span><span class="err" id="sc_nerr" role="alert"></span><button class="b p s" id="sc_nok">Salva nota</button></div>
            <div class="lista" id="sc_note"></div></div>
          <div class="card"><h2>Cronologia</h2><div class="lista" id="sc_cr" style="margin-top:6px"></div></div>
        </div><div>
          <div class="card"><h2>Etichette</h2><div id="sc_et" style="margin:10px 0"></div>
            <div class="barra" style="margin:0"><input type="text" id="sc_etn" list="sc_etl" maxlength="40" placeholder="Nuova etichetta" aria-label="Etichetta da aggiungere" style="flex:1;min-width:120px"><datalist id="sc_etl"></datalist><button class="b s" id="sc_etok">Aggiungi</button></div>
            <div class="err" id="sc_eterr" role="alert"></div></div>
          <div class="card"><div class="barra" style="margin:0"><h2 style="flex:1">Attività</h2><button class="b s" id="sc_at">+ Nuova</button></div><div class="lista" id="sc_atl" style="margin-top:6px"></div></div>
          <div class="card"><h2>Profilo sulla piattaforma</h2><div id="sc_ut" style="margin-top:8px"></div></div>
        </div></div>`;

    function disegna() {
      const c = d.contatto, n = nomeDi(c), v = x => x ? esc(x) : `<span class="mut">—</span>`;
      $("#sc_av").textContent = iniziali(n); $("#sc_nome").textContent = n; $("#sc_stato").value = c.stato;
      $("#sc_sotto").textContent = [c.profilo, c.uo, "in archivio dal " + data(c.creato)].filter(Boolean).join(" · ");
      $("#sc_dati").innerHTML = (c.note ? `<div class="avviso" style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(c.note)}</div>` : "") +
        `<dl><dt>Mail</dt><dd>${c.email ? `<a href="mailto:${esc(c.email)}">${esc(c.email)}</a>` : v("")}</dd>
          <dt>Telefono</dt><dd>${c.telefono ? `<a href="tel:${esc(c.telefono.replace(/[^\d+]/g, ""))}">${esc(c.telefono)}</a>` : v("")}</dd>
          <dt>Matricola</dt><dd>${v(c.matricola)}</dd><dt>Unità operativa</dt><dd>${v(c.uo)}</dd><dt>Profilo</dt><dd>${v(c.profilo)}</dd>
          <dt>Arrivato da</dt><dd>${v(c.fonte)}</dd><dt>Ultima modifica</dt><dd>${esc(dataOra(c.aggiornato))}</dd></dl>`;
      $("#sc_note").innerHTML = d.note.length ? d.note.map(x => `<div style="align-items:flex-start"><span class="avatar" aria-hidden="true">${esc(iniziali(x.autore))}</span>
          <div class="cresce"><b>${esc(x.autore || "Qualcuno")}</b> <small class="mut">${esc(dataOra(x.creata))}</small><div style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(x.testo)}</div></div>
          ${x.autore_id === io.id || admin ? `<button class="b g s" data-nota="${x.id}" aria-label="Elimina la nota del ${esc(data(x.creata))}">Elimina</button>` : ""}</div>`).join("")
        : vuoto("Ancora nessuna nota", "Scrivi qui sopra quello che vale la pena ricordare di questa persona.");
      $$("[data-nota]", m).forEach(b => b.onclick = async () => { if (!await conferma("Eliminare questa nota?", "Elimina")) return;
        const r = await api("/api/contatti/note/" + b.dataset.nota, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); ricarica(); });
      $("#sc_cr").innerHTML = d.cronologia.length ? d.cronologia.map(e => `<div><span class="cresce">${esc(e.etichetta)}${DETTAGLIO(e)}</span><small class="mut" style="white-space:nowrap">${esc(dataOra(e.quando))}</small></div>`).join("")
        : vuoto("Niente in cronologia", "Qui compare quello che succede a questa persona: etichette, cambi di stato, corsi, presenze.");
      $("#sc_et").innerHTML = d.etichette.length ? d.etichette.map(e => `<span class="pill ${["oro", "rosso", "blu"].includes(e.colore) ? e.colore : "blu"}" style="margin:0 4px 6px 0">${esc(e.nome)}
          <button data-via="${e.id}" aria-label="Togli l’etichetta ${esc(e.nome)}" style="border:0;background:none;color:inherit;cursor:pointer;font:inherit;padding:0 0 0 4px">✕</button></span>`).join("")
        : `<small class="mut">Nessuna etichetta. Servono per raggruppare le persone: «RSU», «Assemblea di marzo»…</small>`;
      $$("[data-via]", m).forEach(b => b.onclick = async () => { const r = await api(`/api/contatti/${cid}/etichette/${b.dataset.via}`, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); ricarica(); });
      $("#sc_etl").innerHTML = d.etichette_tutte.filter(e => !d.etichette.some(x => x.id === e.id)).map(e => `<option value="${esc(e.nome)}">`).join("");
      $("#sc_atl").innerHTML = d.attivita.length ? d.attivita.map(a => rigaAttivita(a, d.oggi, false)).join("")
        : `<div><small class="mut">Niente da fare per questa persona. Con «+ Nuova» crei un promemoria per te o per un collega.</small></div>`;
      legaAttivita($("#sc_atl"), d.attivita, d.team, ricarica, {id: cid, nome: c.nome, cognome: c.cognome, email: c.email});
      const u = d.utente, R = {admin: "Amministratore", team: "Team", socio: "Socio"};
      $("#sc_ut").innerHTML = u ? `<dl><dt>Entra come</dt><dd>${esc(u.email)}</dd><dt>Tipo</dt><dd>${esc(R[u.ruolo] || u.ruolo)} ${u.attivo ? pill("attivo", "verde") : pill("sospeso", "rosso")}</dd>
          <dt>Registrato</dt><dd>${esc(data(u.creato))}</dd><dt>Ultimo accesso</dt><dd>${esc(dataOra(u.ultimo)) || "mai"}</dd></dl>`
        : `<small class="mut">Non si è ancora registrata sulla piattaforma. Il link d’invito per i soci è in «Profilo e impostazioni».</small>`;
    }
    async function ricarica() { const r = await api("/api/contatti/" + cid); if (r.errore) return avviso(r.errore, "rosso"); d = r; if ($("#sc_dati")) disegna(); }
    disegna();

    $("#sc_stato").onchange = async e => {
      const r = await api(`/api/contatti/${cid}/stato`, {json: {stato: e.target.value}});
      if (r.errore) { avviso(r.errore, "rosso"); e.target.value = d.contatto.stato; return; }
      avviso("Stato cambiato in «" + STATI[r.stato] + "»"); ricarica();
    };
    $("#sc_mod").onclick = () => apriContatto(d.contatto, d, ricarica);
    $("#sc_el").onclick = async () => {
      if (!await conferma(`Eliminare ${nomeDi(d.contatto)}? Spariscono anche le sue note, le etichette e la cronologia. Non si può annullare.`, "Elimina")) return;
      const r = await api("/api/contatti/" + cid, {method: "DELETE"});
      if (r.errore) return avviso(r.errore, "rosso");
      avviso("Contatto eliminato"); App.vai("contatti");
    };
    const nota = async () => {
      const t = $("#sc_nota"), testo = t.value.trim(); $("#sc_nerr").textContent = "";
      if (!testo) { t.focus(); return; }
      $("#sc_nok").disabled = true;
      const r = await api(`/api/contatti/${cid}/note`, {json: {testo}}); $("#sc_nok").disabled = false;
      if (r.errore) { $("#sc_nerr").textContent = r.errore; return; }
      t.value = ""; t.focus(); ricarica();
    };
    $("#sc_nok").onclick = nota;
    $("#sc_nota").onkeydown = e => { if (e.key === "Enter" && !e.shiftKey && !e.isComposing) { e.preventDefault(); nota(); } };
    const etichetta = async () => {
      const i = $("#sc_etn"), nome = i.value.trim(); $("#sc_eterr").textContent = "";
      if (!nome) { i.focus(); return; }
      const r = await api(`/api/contatti/${cid}/etichette`, {json: {nome}});
      if (r.errore) { $("#sc_eterr").textContent = r.errore; return; }
      i.value = ""; if (!r.nuova) avviso("Aveva già questa etichetta"); ricarica();
    };
    $("#sc_etok").onclick = etichetta; $("#sc_etn").onkeydown = e => { if (e.key === "Enter") etichetta(); };
    $("#sc_at").onclick = () => apriAttivita(null, d.team, ricarica, {id: cid, nome: d.contatto.nome, cognome: d.contatto.cognome, email: d.contatto.email}, {scadenza: d.oggi});
  }
  App.registra("contatti", {titolo: "Contatti", gruppo: "Persone", ordine: 10, soloTeam: true, disegna: (m, par) => par ? scheda(m, par) : lista(m)});

  // ------------------------------------------------------------------ percorso (kanban)
  App.registra("percorso", {titolo: "Percorso", gruppo: "Persone", ordine: 12, soloTeam: true, async disegna(m) {
    let q = "";
    m.innerHTML = `<h1>Percorso</h1><p class="sotto">Dal primo contatto all’iscrizione: ogni persona sta nella colonna del suo stato. Per spostarla usa «Sposta in» sulla scheda, oppure trascinala.</p>
      <div class="barra"><input type="search" id="pc_q" placeholder="Cerca una persona…" aria-label="Cerca nel percorso" style="flex:1;min-width:200px;max-width:420px"></div><div id="pc"></div>`;
    const sposta = async (id, stato, nome) => {
      const r = await api(`/api/contatti/${id}/stato`, {json: {stato}});
      if (r.errore) avviso(r.errore, "rosso"); else if (r.cambiato) avviso(`${nome} ora è in «${STATI[stato]}»`);
      carica();
    };
    async function carica() {
      const d = await api("/api/contatti/percorso?q=" + encodeURIComponent(q)), box = $("#pc"); if (!box) return;
      if (d.errore) { box.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
      if (!q && !d.colonne.some(c => c.n)) { box.innerHTML = `<div class="card">${vuoto("Il percorso è vuoto", "Appena aggiungi dei contatti li trovi qui, divisi per stato.")}<div class="barra" style="justify-content:center;margin:0 0 20px"><a class="b p" href="#contatti">Vai ai contatti</a></div></div>`; return; }
      box.innerHTML = `<div class="colonne" style="${STRETTO}">${d.colonne.map(col => `<div class="col" data-stato="${col.stato}"><h3><span>${esc(col.nome)}</span><span class="mut">${col.n}</span></h3>
        ${col.contatti.map(c => { const n = nomeDi(c); return `<div class="scheda" data-id="${c.id}" data-nome="${esc(n)}" draggable="true">
            <a href="#contatti/${c.id}" style="color:inherit;text-decoration:none;font-weight:600;overflow-wrap:anywhere">${esc(n)}</a>
            ${c.uo ? `<br><small class="mut">${esc(c.uo)}</small>` : ""}${c.etichette.length ? `<div style="margin-top:4px">${c.etichette.map(pillEt).join(" ")}</div>` : ""}
            <label class="mut" style="display:flex;gap:6px;align-items:center;font-size:12.5px;margin-top:8px">Sposta in <select data-sposta style="flex:1;padding:4px 6px;font-size:13px" aria-label="Sposta ${esc(n)} in">${opzioni(d.stati, c.stato)}</select></label></div>`; }).join("")
          || `<p class="mut" style="font-size:13px;margin:6px 4px">${q ? "Nessuno con questo nome." : "Nessuno in questa fase."}</p>`}
        ${col.n > col.contatti.length ? `<button class="b s" data-tutti="${col.stato}" style="width:100%;justify-content:center">Vedi tutti i ${col.n}</button>` : ""}</div>`).join("")}</div>`;
      $$(".scheda", box).forEach(s => {
        s.onclick = e => { if (!e.target.closest("select, label, a")) App.vai("contatti", s.dataset.id); };
        $("[data-sposta]", s).onchange = e => sposta(s.dataset.id, e.target.value, s.dataset.nome);
        s.ondragstart = e => { e.dataTransfer.setData("text/plain", s.dataset.id + "|" + s.dataset.nome); e.dataTransfer.effectAllowed = "move"; };
      });
      $$(".col", box).forEach(c => {
        c.ondragover = e => { e.preventDefault(); c.style.outline = "2px dashed var(--verde)"; };
        c.ondragleave = () => { c.style.outline = ""; };
        c.ondrop = e => { e.preventDefault(); c.style.outline = ""; const [id, nome] = e.dataTransfer.getData("text/plain").split("|"); if (+id) sposta(+id, c.dataset.stato, nome || "Il contatto"); };
      });
      $$("[data-tutti]", box).forEach(b => b.onclick = () => { azzeraFiltri(); F.stato = b.dataset.tutti; F.q = q; App.vai("contatti"); });
    }
    $("#pc_q").oninput = ritarda(e => { q = e.target.value.trim(); carica(); });
    await carica();
  }});

  // ------------------------------------------------------------------ attività
  const A = {filtro: "mie", fatte: false};
  App.registra("attivita", {titolo: "Attività", gruppo: "Persone", ordine: 14, soloTeam: true, async disegna(m) {
    let d = await api("/api/contatti/attivita?filtro=" + A.filtro + (A.fatte ? "&fatte=1" : ""));
    if (d.errore) { m.innerHTML = `<h1>Attività</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    m.innerHTML = `<h1>Attività</h1><p class="sotto">Le cose da fare del team: che cosa, chi, entro quando e per quale persona. Spunta la casella quando è fatta.</p>
      <form class="card" id="at_f" novalidate><div class="barra" style="margin:0">
        <input type="text" name="titolo" maxlength="200" placeholder="Aggiungi un’attività e premi Invio…" aria-label="Nuova attività: che cosa c’è da fare" style="flex:1;min-width:220px">
        <input type="date" name="scadenza" value="${esc(d.oggi)}" aria-label="Scadenza">
        <select name="assegnata_a" aria-label="Assegnata a"><option value="">Nessuno in particolare</option>${opzioni(d.team.map(u => [u.id, u.id === io.id ? "A me" : u.nome]), io.id)}</select>
        <button class="b p">Aggiungi</button><button type="button" class="b" id="at_piu">Con un contatto…</button></div><div class="err" id="at_err" role="alert"></div></form>
      <div class="schede" id="at_s" role="group" aria-label="Quali attività vedere" style="margin-top:18px;${STRETTO}"></div>
      <div class="card"><label id="at_fl" class="mut" style="display:flex;gap:8px;align-items:center;margin-bottom:4px"><input type="checkbox" id="at_fatte" ${A.fatte ? "checked" : ""}> Mostra anche quelle già fatte</label><div class="lista" id="at_l"></div></div>`;
    const VUOTI = {mie: ["Niente da fare per te", "Quando crei un’attività o un collega te ne assegna una, la trovi qui."],
      tutte: ["Nessuna attività aperta", "Scrivi qui sopra la prima cosa da fare: una telefonata, un documento da consegnare, un invito."],
      scadute: ["Nessuna attività scaduta", "Bene così: il team è in pari."]};
    async function carica() { const r = await api("/api/contatti/attivita?filtro=" + A.filtro + (A.fatte ? "&fatte=1" : "")); if (r.errore) return avviso(r.errore, "rosso"); d = r; if ($("#at_l")) mostra(); }
    function mostra() {
      conto(d.conto);
      $("#at_s").innerHTML = [["mie", "Mie", d.conti.mie], ["tutte", "Di tutto il team", d.conti.tutte], ["scadute", "Scadute", d.conti.scadute]]
        .map(([k, t, n]) => `<button class="${A.filtro === k ? "on" : ""}" data-f="${k}" aria-pressed="${A.filtro === k}">${t} <small>${n}</small></button>`).join("");
      $$("[data-f]", m).forEach(b => b.onclick = () => { A.filtro = b.dataset.f; carica(); });
      $("#at_fl").hidden = A.filtro === "scadute"; $("#at_fl").style.display = A.filtro === "scadute" ? "none" : "flex";
      $("#at_l").innerHTML = d.attivita.length ? d.attivita.map(a => rigaAttivita(a, d.oggi)).join("") : vuoto(...VUOTI[A.filtro]);
      legaAttivita($("#at_l"), d.attivita, d.team, carica);
    }
    mostra();
    $("#at_fatte").onchange = e => { A.fatte = e.target.checked; carica(); };
    $("#at_f").onsubmit = async e => {
      e.preventDefault(); const j = modulo($("#at_f")); $("#at_err").textContent = "";
      const r = await api("/api/contatti/attivita", {json: j});
      if (r.errore) { $("#at_err").textContent = r.errore; $("[name=titolo]", m).focus(); return; }
      $("[name=titolo]", m).value = ""; $("[name=titolo]", m).focus(); avviso("Attività aggiunta"); carica();
    };
    $("#at_piu").onclick = () => apriAttivita(null, d.team, carica, null, modulo($("#at_f")));
  }});
})();
