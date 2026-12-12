// Messaggi — mail a un contatto dalla piattaforma, frammenti (risposte pronte) e cose da fare a mano. Solo per il team.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.icone.messaggi = "M4 5h16a1 1 0 0 1 1 1v12a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zM3 7l9 6 9-6";

  const stile = document.createElement("style");
  stile.id = "ms_css";
  stile.textContent = `
    .ms-riga{cursor:pointer}.ms-riga:hover{background:var(--grigio2)}
    .ms-riga .cresce b,.ms-riga .cresce small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .ms-riga small{color:var(--mut);font-size:13px}
    .ms-st{background:none;border:0;font-size:20px;line-height:1;cursor:pointer;color:var(--mut);padding:4px;flex:none}.ms-st.on{color:var(--oro)}
    .ms-pl{display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end;flex:none;max-width:45%}
    .ms-t{width:100%;min-height:190px;resize:vertical}
    .ms-m{border-bottom:1px solid var(--bordo);padding:12px 0}.ms-m:last-child{border-bottom:0}
    .ms-m summary{cursor:pointer;display:flex;gap:8px;flex-wrap:wrap;align-items:center;list-style:none}.ms-m summary::-webkit-details-marker{display:none}
    .ms-m summary b{flex:1;min-width:140px;overflow-wrap:anywhere}
    .ms-m pre,.ms-ant pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;margin:10px 0 0;background:var(--grigio2);border-radius:10px;padding:12px}
    .ms-a{display:block!important}.ms-a .barra{margin:8px 0 0}
    .ms-a p{margin:4px 0 0;overflow-wrap:anywhere;white-space:pre-wrap}
    .ms-f{display:flex;flex-direction:column;gap:8px}.ms-f pre{white-space:pre-wrap;overflow-wrap:anywhere;font:inherit;font-size:13.5px;color:var(--mut);margin:0;max-height:110px;overflow:hidden}
    .ms-f .barra{margin:auto 0 0}
    .ms-ris{display:flex;flex-direction:column;gap:6px;margin-top:8px}.ms-ris button{text-align:left;white-space:normal;overflow-wrap:anywhere;min-width:0}
    .ms-ind{overflow-wrap:anywhere}
  `;
  document.head.append(stile);

  const opzioni = (voci, scelto) => voci.map(([v, t]) => `<option value="${esc(v)}" ${String(v) === String(scelto ?? "") ? "selected" : ""}>${esc(t)}</option>`).join("");
  const ritarda = (f, ms = 300) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => f(...a), ms); }; };
  const ESITO = {inviata: "verde", "non inviata": "rosso"};
  const STATO = {"da fare": "oro", fatta: "verde", annullata: ""};
  const testata = (dove, aperte) => `<div class="barra" style="margin-bottom:0"><h1 style="flex:1;min-width:160px">Messaggi</h1><button class="b p" id="ms_nuovo">+ Scrivi una mail</button></div>
    <p class="sotto">Scrivi una mail a una persona, tieni pronte le risposte che usi spesso e segna le telefonate e i messaggi WhatsApp da fare. Qui si scrive soltanto: le risposte arrivano nella casella di posta della sede.</p>
    <div class="barra"><button class="b ${dove === "" ? "on" : ""}" data-dove="">Conversazioni</button><button class="b ${dove === "azioni" ? "on" : ""}" data-dove="azioni">Da fare a mano${aperte ? ` (${aperte})` : ""}</button><button class="b ${dove === "frammenti" ? "on" : ""}" data-dove="frammenti">Frammenti</button></div>`;
  function comandiTestata(m) {
    $$("[data-dove]", m).forEach(b => b.onclick = () => App.vai("messaggi", b.dataset.dove));
    $("#ms_nuovo", m).onclick = () => cercaContatto("A chi vuoi scrivere?", c => App.vai("messaggi", c.id));
  }
  const aggiornaConto = n => App.conto("messaggi", n || 0);

  function cercaContatto(titolo, scelto) {
    const f = dialogo(`<h2>${esc(titolo)}</h2><p class="sotto" style="margin-bottom:8px">Cerca fra i contatti per nome, cognome, mail o telefono.</p>
      <input type="search" id="ms_q" placeholder="Scrivi almeno due lettere" style="width:100%" aria-label="Cerca un contatto"><div class="ms-ris" id="ms_ris"></div>
      <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button></div>`);
    $("#ms_q", f).oninput = ritarda(async () => {
      const q = $("#ms_q", f).value.trim(), ris = $("#ms_ris", f);
      if (q.length < 2) { ris.innerHTML = ""; return; }
      const r = await api("/api/messaggi/contatti?q=" + encodeURIComponent(q));
      ris.innerHTML = r.errore ? `<span class="err">${esc(r.errore)}</span>` : r.contatti.length ? r.contatti.map(c => `<button class="b" data-c="${c.id}">${esc(c.nome)} <span class="mut">${esc([c.email, c.telefono].filter(Boolean).join(" · "))}</span></button>`).join("") : `<span class="mut">Nessun contatto trovato. Se è una persona nuova, aggiungila prima in «Contatti».</span>`;
      $$("[data-c]", ris).forEach(b => b.onclick = () => { chiudi(); scelto(r.contatti.find(c => c.id === +b.dataset.c)); });
    });
    setTimeout(() => $("#ms_q", f)?.focus(), 50);
  }

  // ------------------------------------------------------------------ conversazioni
  let scheda = "tutte";
  async function conversazioni(m) {
    m.innerHTML = testata("", 0) + `<div class="schede">${[["tutte", "Tutte"], ["recenti", "Recenti"], ["stella", "Con stella"], ["dafare", "Da fare"]].map(([k, t]) => `<button data-s="${k}" class="${k === scheda ? "on" : ""}">${t}</button>`).join("")}</div>
      <div class="barra"><input type="search" id="ms_cerca" placeholder="Cerca per nome o mail" style="flex:1;min-width:0" aria-label="Cerca fra le conversazioni"></div><div id="ms_avv"></div><div class="card" id="ms_el" style="padding:6px 12px"></div>`;
    comandiTestata(m);
    const carica = async () => {
      const d = await api(`/api/messaggi?scheda=${scheda}&q=${encodeURIComponent($("#ms_cerca")?.value || "")}`), el = $("#ms_el");
      if (!el) return;
      if (d.errore) { el.innerHTML = `<div class="avviso rosso" style="margin:8px 0">${esc(d.errore)}</div>`; return; }
      aggiornaConto(d.aperte);
      const bz = $('[data-dove="azioni"]', m); if (bz) bz.textContent = "Da fare a mano" + (d.aperte ? ` (${d.aperte})` : "");
      $("#ms_avv").innerHTML = d.posta === false ? `<div class="avviso">La posta non è ancora collegata: le mail non partono. La collega un amministratore in <a href="#integrazioni">Integrazioni</a>.</div>` : "";
      const VUOTI = {tutte: ["Ancora nessun messaggio", "Premi «+ Scrivi una mail», scegli un contatto e scrivi: da quel momento la sua conversazione compare qui."], recenti: ["Niente negli ultimi 7 giorni", "Qui trovi le persone con cui c’è stato qualcosa nell’ultima settimana."], stella: ["Nessuna conversazione con la stella", "Metti la stella alle conversazioni che vuoi ritrovare subito."], dafare: ["Niente da fare a mano", "Qui trovi le persone per cui c’è una telefonata o un messaggio WhatsApp in sospeso."]};
      el.innerHTML = d.conversazioni.length ? `<div class="lista">${d.conversazioni.map(c => `<div class="ms-riga" data-c="${c.id}" tabindex="0" role="link">
          <button class="ms-st ${c.stella ? "on" : ""}" data-stella="${c.id}" data-v="${c.stella ? 0 : 1}" aria-label="${c.stella ? "Togli la stella" : "Metti la stella"}" title="${c.stella ? "Togli la stella" : "Metti la stella"}">${c.stella ? "★" : "☆"}</button>
          <div class="cresce"><b>${esc(c.nome_intero)}</b><small>${c.ultima ? esc(c.ultima.oggetto) : "Nessuna mail, solo cose da fare"} · ${dataOra(c.ultimo)}</small></div>
          <div class="ms-pl">${c.ultima && c.ultima.esito === "non inviata" ? pill("Non inviata", "rosso") : ""}${c.aperte ? pill(c.aperte + " da fare", "oro") : ""}</div></div>`).join("")}</div>` : vuoto(...VUOTI[scheda]);
      $$("[data-c]", el).forEach(r => { r.onclick = e => { if (!e.target.closest("[data-stella]")) App.vai("messaggi", r.dataset.c); }; r.onkeydown = e => { if (e.key === "Enter" && e.target === r) App.vai("messaggi", r.dataset.c); }; });
      $$("[data-stella]", el).forEach(b => b.onclick = async () => { const r = await api(`/api/messaggi/contatto/${b.dataset.stella}/stella`, {json: {stella: b.dataset.v === "1"}}); if (r.errore) return avviso(r.errore, "rosso"); carica(); });
    };
    $$("[data-s]", m).forEach(b => b.onclick = () => { scheda = b.dataset.s; $$("[data-s]", m).forEach(x => x.classList.toggle("on", x === b)); carica(); });
    $("#ms_cerca").oninput = ritarda(carica);
    await carica();
  }

  // ------------------------------------------------------------------ righe delle cose da fare (usate in due viste)
  function rigaAzione(a, conNome) {
    return `<div class="ms-a"><div class="barra" style="margin:0"><b style="flex:1;min-width:140px">${esc(a.tipo_nome)}${conNome ? ` · <a href="#messaggi/${a.contatto_id}">${esc(a.contatto)}</a>` : ""}</b>${pill(a.stato === "da fare" ? "Da fare" : a.stato === "fatta" ? "Fatta" : "Annullata", STATO[a.stato])}${a.in_ritardo ? pill("In ritardo", "rosso") : ""}</div>
      ${a.testo ? `<p>${esc(a.testo_pronto || a.testo)}</p>` : ""}
      <small class="mut">${a.assegnato ? "Per " + esc(a.assegnato) : "Per tutto il team"}${a.entro ? " · entro il " + data(a.entro) : ""}${a.telefono ? " · tel. " + esc(a.telefono) : " · manca il telefono"}${a.origine === "automazione" ? " · creata da un’automazione" : ""}${a.chiusa ? " · chiusa il " + dataOra(a.chiusa) + (a.chiusa_da ? " da " + esc(a.chiusa_da) : "") : ""}</small>
      <div class="barra">${a.stato === "da fare" ? `${a.tipo === "whatsapp" ? (a.wa ? `<a class="b s p" href="${esc(a.wa)}" target="_blank" rel="noopener noreferrer" data-wa>Apri WhatsApp</a>` : `<span class="err">Il numero in scheda non è valido per WhatsApp.</span>`) : a.telefono ? `<a class="b s p" href="tel:${esc(a.telefono.replace(/[^\d+]/g, ""))}">Chiama</a>` : ""}<button class="b s" data-fatta="${a.id}">Segna come fatta</button><button class="b s" data-annulla="${a.id}">Annulla</button>` : `<button class="b s" data-riapri="${a.id}">Riapri</button>`}<button class="b s r" data-via="${a.id}">Elimina</button></div></div>`;
  }
  function comandiAzioni(el, dopo) {
    const cambia = async (id, json, metodo) => { const r = await api("/api/messaggi/azioni/" + id, metodo ? {method: metodo} : {json}); if (r.errore) return avviso(r.errore, "rosso"); aggiornaConto(r.aperte); dopo(r); };
    $$("[data-fatta]", el).forEach(b => b.onclick = () => cambia(b.dataset.fatta, {stato: "fatta"}));
    $$("[data-annulla]", el).forEach(b => b.onclick = () => cambia(b.dataset.annulla, {stato: "annullata"}));
    $$("[data-riapri]", el).forEach(b => b.onclick = () => cambia(b.dataset.riapri, {stato: "da fare"}));
    $$("[data-via]", el).forEach(b => b.onclick = async () => { if (await conferma("Eliminare questa cosa da fare?", "Elimina")) cambia(b.dataset.via, null, "DELETE"); });
  }
  function finestraAzione(d, contatto, fatto) {
    const f = dialogo(`<h2>Da fare a mano per ${esc(contatto.nome_intero || contatto.nome)}</h2>
      <p class="sotto" style="margin-bottom:0">La piattaforma non telefona e non manda WhatsApp: tiene il promemoria e, per WhatsApp, prepara il messaggio da aprire con un tocco.</p>
      <div class="campi" style="margin-top:12px">
        <label>Che cosa<select name="tipo">${opzioni(Object.entries(d.tipi))}</select></label>
        <label>Assegnata a<select name="assegnato_id">${opzioni([["", "Tutto il team"], ...d.squadra.map(u => [u.id, u.nome])], d.io)}</select></label>
        <label>Entro il<input type="date" name="entro"></label>
        <label class="tutta"><span id="ms_at">Appunto per chi telefona (facoltativo)</span><textarea name="testo" rows="4" maxlength="1500"></textarea></label>
      </div>
      <div class="barra" style="margin:14px 0 0"><span id="ms_err" class="err" style="flex:1"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="ms_ok">Metti in coda</button></div>`);
    $("[name=tipo]", f).onchange = e => $("#ms_at", f).textContent = e.target.value === "whatsapp" ? "Testo del messaggio WhatsApp (puoi usare {{contatto.nome}})" : "Appunto per chi telefona (facoltativo)";
    $("#ms_ok", f).onclick = async () => {
      const r = await api("/api/messaggi/azioni", {json: {...modulo(f), contatto_id: contatto.id}});
      if (r.errore) { $("#ms_err", f).textContent = r.errore; return; }
      chiudi(); avviso("Messa in coda"); aggiornaConto(r.aperte); fatto(r);
    };
  }

  // ------------------------------------------------------------------ una persona: scrivere, cose da fare, cronologia
  async function persona(m, id) {
    let d = await api("/api/messaggi/contatto/" + encodeURIComponent(id));
    if (d.errore) { m.innerHTML = `<p><a href="#messaggi">← Tutte le conversazioni</a></p><h1>Messaggi</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const c = d.contatto, blocco = !c.mail_valida ? "Questa persona non ha una mail valida in scheda: aggiungila in «Contatti» per poterle scrivere." : c.disiscritto ? "Questa persona si è disiscritta dalle mail: da qui non le si può scrivere. Puoi telefonarle o scriverle su WhatsApp." : "";
    const cartella = idc => (d.frammenti.cartelle.find(x => x.id === idc) || {}).nome;
    const gruppi = {}; d.frammenti.frammenti.forEach(f => (gruppi[cartella(f.cartella_id) || "Senza cartella"] ||= []).push(f));
    m.innerHTML = `<p style="margin:0 0 8px"><a href="#messaggi">← Tutte le conversazioni</a></p>
      <div class="barra" style="margin-bottom:0"><h1 style="flex:1;min-width:160px;overflow-wrap:anywhere">${esc(c.nome_intero)}</h1><button class="ms-st ${c.stella ? "on" : ""}" id="ms_stella" aria-label="${c.stella ? "Togli la stella" : "Metti la stella"}" title="${c.stella ? "Togli la stella" : "Metti la stella"}">${c.stella ? "★" : "☆"}</button></div>
      <p class="sotto ms-ind">${esc(c.email || "nessuna mail")} · ${esc(c.telefono || "nessun telefono")} · <a href="#contatti/${c.id}">apri la scheda</a>. Le risposte arrivano nella casella di posta della sede, non qui.</p>
      ${blocco ? `<div class="avviso" id="ms_blocco">${esc(blocco)}</div>` : d.posta_pronta === false ? `<div class="avviso">La posta non è ancora collegata: la mail non partirà. La collega un amministratore in <a href="#integrazioni">Integrazioni</a>.</div>` : ""}
      <div class="card"><h2>Scrivi una mail</h2>
        <div class="campi" style="margin-top:10px" id="ms_form">
          <label class="tutta">Oggetto<input type="text" name="oggetto" maxlength="200" ${blocco ? "disabled" : ""}></label>
          <label>Inserisci un frammento<select id="ms_fr" ${blocco ? "disabled" : ""}><option value="">${d.frammenti.frammenti.length ? "Scegli…" : "Ancora nessun frammento"}</option>${Object.entries(gruppi).map(([g, ff]) => `<optgroup label="${esc(g)}">${ff.map(f => `<option value="${f.id}">${esc(f.nome)}</option>`).join("")}</optgroup>`).join("")}</select></label>
          <label>Inserisci un segnaposto<select id="ms_sp" ${blocco ? "disabled" : ""}><option value="">Scegli…</option>${d.segnaposto.map(s => `<option value="${esc(s.codice)}">${esc(s.etichetta)}</option>`).join("")}</select></label>
          <label class="tutta">Testo (solo testo: gli a capo restano come li scrivi)<textarea name="testo" class="ms-t" maxlength="8000" ${blocco ? "disabled" : ""}></textarea></label>
        </div>
        <div class="barra" style="margin:12px 0 0"><button class="b p" id="ms_invia" ${blocco ? "disabled" : ""}>Invia</button><button class="b" id="ms_ant" ${blocco ? "disabled" : ""}>Anteprima</button><span id="ms_esito" class="err" style="flex:1;min-width:160px"></span></div>
        <div class="ms-ant" id="ms_antb"></div></div>
      <div class="card"><div class="barra" style="margin-bottom:4px"><h2 style="flex:1">Da fare a mano</h2>${c.wa ? `<a class="b s" href="${esc(c.wa)}" target="_blank" rel="noopener noreferrer">Apri WhatsApp</a>` : ""}<button class="b s p" id="ms_az">+ Aggiungi</button></div><div class="lista" id="ms_azl"></div></div>
      <div class="card"><h2>Mail scritte a questa persona</h2><div id="ms_cr"></div></div>`;
    const azioni = aa => { $("#ms_azl").innerHTML = aa.length ? aa.map(a => rigaAzione(a, false)).join("") : `<div class="mut" style="display:block">Nessuna telefonata o messaggio in coda per questa persona.</div>`; comandiAzioni($("#ms_azl"), r => azioni(r.azioni)); };
    const cronologia = pp => { $("#ms_cr").innerHTML = pp.length ? pp.map(p => `<details class="ms-m"><summary><b>${esc(p.oggetto)}</b>${pill(p.esito === "inviata" ? "Inviata" : "Non inviata", ESITO[p.esito] || "")}<small class="mut">${dataOra(p.quando)} · ${esc(p.chi)}${p.origine === "automazione" ? " (automazione)" : ""}</small></summary>${p.motivo ? `<div class="avviso rosso" style="margin:10px 0 0">${esc(p.motivo)}</div>` : ""}<pre>${esc(p.testo)}</pre></details>`).join("") : vuoto("Ancora nessuna mail", "Le mail che scrivi da qui restano in questo elenco, con l’esito.");};
    azioni(d.azioni); cronologia(d.posta);
    const area = $("[name=testo]", m), inserisci = t => { const a = area.selectionStart ?? area.value.length, b = area.selectionEnd ?? a; area.value = area.value.slice(0, a) + t + area.value.slice(b); area.focus(); area.selectionStart = area.selectionEnd = a + t.length; };
    $("#ms_fr").onchange = e => { const f = d.frammenti.frammenti.find(x => x.id === +e.target.value); if (f) inserisci(f.testo); e.target.value = ""; };
    $("#ms_sp").onchange = e => { if (e.target.value) inserisci(e.target.value); e.target.value = ""; };
    $("#ms_stella").onclick = async () => { const r = await api(`/api/messaggi/contatto/${c.id}/stella`, {json: {stella: !c.stella}}); if (r.errore) return avviso(r.errore, "rosso"); persona(m, id); };
    $("#ms_az").onclick = () => finestraAzione(d, c, r => azioni(r.azioni));
    const dati = () => ({...modulo($("#ms_form")), contatto_id: c.id});
    $("#ms_ant").onclick = async () => {
      const r = await api("/api/messaggi/anteprima", {json: dati()}), e = $("#ms_esito");
      if (r.errore) { e.className = "err"; e.textContent = r.errore; return; }
      e.textContent = "";
      $("#ms_antb").innerHTML = `${r.sconosciuti.length ? `<div class="avviso rosso" style="margin:12px 0 0">Segnaposto che non conosco: ${esc(r.sconosciuti.join(", "))}. Finché restano, la mail non parte.</div>` : ""}<pre><b>${esc(r.oggetto || "(senza oggetto)")}</b>\n\n${esc(r.testo)}</pre>`;
    };
    $("#ms_invia").onclick = async () => {
      const b = $("#ms_invia"), e = $("#ms_esito");
      b.disabled = true; e.className = "mut"; e.textContent = "Invio in corso…";
      const r = await api("/api/messaggi/invia", {json: dati()});
      b.disabled = false;
      if (r.posta) cronologia(r.posta);
      if (r.errore) { e.className = "err"; e.textContent = r.errore; return; }
      e.className = "ok"; e.textContent = "Mail inviata a " + c.email + ".";
      $("[name=oggetto]", m).value = ""; area.value = ""; $("#ms_antb").innerHTML = "";
    };
  }

  // ------------------------------------------------------------------ tutte le cose da fare a mano
  let filtro = "da fare", mie = false;
  async function coda(m) {
    m.innerHTML = testata("azioni", 0) + `<div class="barra"><select id="ms_fs" aria-label="Quali mostrare">${opzioni([["da fare", "Da fare"], ["fatta", "Fatte"], ["annullata", "Annullate"], ["", "Tutte"]], filtro)}</select><label style="display:flex;gap:6px;align-items:center;font-size:14px"><input type="checkbox" id="ms_mie" ${mie ? "checked" : ""}> Solo le mie</label><span class="spazio"></span><button class="b" id="ms_na">+ Nuova cosa da fare</button></div><div class="card" id="ms_cd" style="padding:6px 12px"></div>`;
    comandiTestata(m);
    let d;
    const carica = async () => {
      d = await api(`/api/messaggi/azioni?stato=${encodeURIComponent(filtro)}${mie ? "&mie=1" : ""}`);
      const el = $("#ms_cd"); if (!el) return;
      if (d.errore) { el.innerHTML = `<div class="avviso rosso" style="margin:8px 0">${esc(d.errore)}</div>`; return; }
      aggiornaConto(d.aperte);
      const bz = $('[data-dove="azioni"]', m); if (bz) bz.textContent = "Da fare a mano" + (d.aperte ? ` (${d.aperte})` : "");
      el.innerHTML = d.azioni.length ? `<div class="lista">${d.azioni.map(a => rigaAzione(a, true)).join("")}</div>` : vuoto(filtro === "da fare" ? "Niente in coda" : "Niente da mostrare", filtro === "da fare" ? "Le telefonate e i messaggi WhatsApp da fare compaiono qui: li aggiungi tu con «+ Nuova cosa da fare» oppure li crea un’automazione." : "Cambia il filtro per vedere le altre.");
      comandiAzioni(el, carica);
    };
    $("#ms_fs").onchange = e => { filtro = e.target.value; carica(); };
    $("#ms_mie").onchange = e => { mie = e.target.checked; carica(); };
    $("#ms_na").onclick = () => cercaContatto("Per quale contatto?", c => finestraAzione(d, {id: c.id, nome_intero: c.nome}, carica));
    await carica();
  }

  // ------------------------------------------------------------------ frammenti
  let cartellaF = "";
  async function frammenti(m) {
    let d = await api("/api/messaggi/frammenti");
    if (d.errore) { m.innerHTML = testata("frammenti", 0) + `<div class="avviso rosso">${esc(d.errore)}</div>`; comandiTestata(m); return; }
    const finestra = fr => {
      const f = dialogo(`<h2>${fr ? "Modifica il frammento" : "Nuovo frammento"}</h2><p class="sotto" style="margin-bottom:0">Una risposta pronta da inserire mentre scrivi. I segnaposto vengono riempiti con i dati della persona al momento dell’invio.</p>
        <div class="campi" style="margin-top:12px">
          <label>Nome<input type="text" name="nome" maxlength="80" value="${esc(fr?.nome || "")}" placeholder="Esempio: Orari dello sportello"></label>
          <label>Cartella<select name="cartella_id">${opzioni([["", "Nessuna cartella"], ...d.cartelle.map(c => [c.id, c.nome])], fr?.cartella_id)}</select></label>
          <label class="tutta">Testo<textarea name="testo" rows="8" maxlength="4000">${esc(fr?.testo || "")}</textarea></label>
        </div>
        <p class="mut" style="font-size:13px;margin:10px 0 0">Segnaposto: ${d.segnaposto.map(s => `<button class="b s" data-sp="${esc(s.codice)}" title="${esc(s.etichetta)}">${esc(s.codice)}</button>`).join(" ")}</p>
        <div class="barra" style="margin:14px 0 0"><span id="ms_err" class="err" style="flex:1"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="ms_ok">Salva</button></div>`, {largo: true});
      const area = $("[name=testo]", f);
      $$("[data-sp]", f).forEach(b => b.onclick = () => { const a = area.selectionStart ?? area.value.length; area.value = area.value.slice(0, a) + b.dataset.sp + area.value.slice(area.selectionEnd ?? a); area.focus(); });
      $("#ms_ok", f).onclick = async () => {
        const r = await api("/api/messaggi/frammenti" + (fr ? "/" + fr.id : ""), {json: modulo(f)});
        if (r.errore) { $("#ms_err", f).textContent = r.errore; return; }
        chiudi(); avviso("Frammento salvato"); d = {...d, ...r}; mostra();
      };
    };
    const cartelle = () => {
      const f = dialogo(`<h2>Cartelle dei frammenti</h2><p class="sotto" style="margin-bottom:0">Se togli una cartella, i frammenti che conteneva restano.</p><div class="lista" id="ms_cl" style="margin-top:8px"></div>
        <div class="barra" style="margin:12px 0 0"><input type="text" id="ms_cn" maxlength="60" placeholder="Nome della nuova cartella" style="flex:1;min-width:0"><button class="b p" id="ms_ca">Aggiungi</button></div>
        <div class="barra" style="margin:10px 0 0"><span id="ms_err" class="err" style="flex:1"></span><button class="b" id="ms_cf">Chiudi</button></div>`);
      const elenco = () => {
        $("#ms_cl", f).innerHTML = d.cartelle.length ? d.cartelle.map(c => `<div><span class="cresce">${esc(c.nome)}</span><button class="b s r" data-via="${c.id}">Togli</button></div>`).join("") : `<div class="mut">Ancora nessuna cartella.</div>`;
        $$("[data-via]", f).forEach(b => b.onclick = async () => { const r = await api("/api/messaggi/cartelle/" + b.dataset.via, {method: "DELETE"}); if (r.errore) { $("#ms_err", f).textContent = r.errore; return; } d = {...d, ...r}; elenco(); });
      };
      $("#ms_ca", f).onclick = async () => { const r = await api("/api/messaggi/cartelle", {json: {nome: $("#ms_cn", f).value}}); if (r.errore) { $("#ms_err", f).textContent = r.errore; return; } $("#ms_err", f).textContent = ""; $("#ms_cn", f).value = ""; d = {...d, ...r}; elenco(); };
      $("#ms_cf", f).onclick = () => { chiudi(); mostra(); };
      elenco();
    };
    const mostra = () => {
      if (cartellaF && !d.cartelle.some(c => String(c.id) === cartellaF)) cartellaF = "";
      const ff = d.frammenti.filter(f => !cartellaF || String(f.cartella_id || "") === cartellaF), nomeC = id => (d.cartelle.find(c => c.id === id) || {}).nome;
      m.innerHTML = testata("frammenti", 0) + `<div class="barra">${d.cartelle.length ? `<select id="ms_fc" aria-label="Cartella">${opzioni([["", "Tutte le cartelle"], ...d.cartelle.map(c => [c.id, c.nome])], cartellaF)}</select>` : ""}<span class="spazio"></span><button class="b" id="ms_cart">Cartelle</button><button class="b" id="ms_nf">+ Nuovo frammento</button></div>
        ${ff.length ? `<div class="griglia">${ff.map(f => `<div class="card ms-f"><div class="barra" style="margin:0"><h3 style="flex:1;min-width:0;overflow-wrap:anywhere">${esc(f.nome)}</h3>${f.cartella_id && nomeC(f.cartella_id) ? pill(nomeC(f.cartella_id), "blu") : ""}</div><pre>${esc(f.testo)}</pre><div class="barra"><button class="b s" data-mod="${f.id}">Modifica</button><button class="b s r" data-via="${f.id}">Elimina</button></div></div>`).join("")}</div>` : vuoto(d.frammenti.length ? "Nessun frammento in questa cartella" : "Ancora nessun frammento", d.frammenti.length ? "Scegli un’altra cartella." : "Un frammento è una risposta pronta: scrivila una volta con «+ Nuovo frammento» e inseriscila con un tocco quando scrivi una mail.")}`;
      comandiTestata(m);
      api("/api/messaggi/conto").then(r => { if (!r.errore) { aggiornaConto(r.conto); const bz = $('[data-dove="azioni"]', m); if (bz && r.conto) bz.textContent = `Da fare a mano (${r.conto})`; } });
      $("#ms_nf").onclick = () => finestra(null);
      $("#ms_cart").onclick = cartelle;
      if ($("#ms_fc")) $("#ms_fc").onchange = e => { cartellaF = e.target.value; mostra(); };
      $$("[data-mod]", m).forEach(b => b.onclick = () => finestra(d.frammenti.find(f => f.id === +b.dataset.mod)));
      $$("[data-via]", m).forEach(b => b.onclick = async () => {
        if (!await conferma("Eliminare questo frammento? Le automazioni che lo usano non manderanno più la mail.", "Elimina")) return;
        const r = await api("/api/messaggi/frammenti/" + b.dataset.via, {method: "DELETE"});
        if (r.errore) return avviso(r.errore, "rosso");
        d = {...d, ...r}; mostra();
      });
    };
    mostra();
  }

  App.registra("messaggi", {titolo: "Messaggi", gruppo: "Persone", ordine: 12, soloTeam: true,
    disegna: (m, par) => par === "azioni" ? coda(m) : par === "frammenti" ? frammenti(m) : par ? persona(m, par) : conversazioni(m)});
  if (io.team) api("/api/messaggi/conto").then(r => { if (!r.errore) aggiornaConto(r.conto); });
})();
