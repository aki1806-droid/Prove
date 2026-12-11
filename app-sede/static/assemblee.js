// Assemblee e presenze: il team crea gli eventi e tiene il foglio presenze; i soci rispondono e vedono le loro ore.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  const TIPI = {assemblea: "Assemblea", riunione: "Riunione", formazione: "Incontro formativo"};
  const STATI = {bozza: ["Bozza", ""], pubblicata: ["Pubblicata", "verde"], conclusa: ["Conclusa", "blu"], annullata: ["Annullata", "rosso"]};
  const MODI = {qr: "QR", codice: "codice", manuale: "a mano"};
  const SITUA = {ok: ["Nel tetto", "verde"], vicino: ["Vicino al tetto", "oro"], raggiunto: ["Tetto raggiunto", "oro"], oltre: ["Oltre il tetto", "rosso"]};
  const ore = n => String(Math.round((+n || 0) * 100) / 100).replace(".", ",");
  const oreTesto = n => ore(n) + (+n === 1 ? " ora" : " ore");
  const giorno = d => { try { return new Date(d + "T12:00:00").toLocaleDateString("it-IT", {weekday: "long", day: "numeric", month: "long", year: "numeric"}); } catch (e) { return data(d); } };
  const oggi = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };
  const dove = e => [e.luogo ? esc(e.luogo) : "", e.link ? `<a href="${esc(e.link)}" target="_blank" rel="noopener noreferrer">Collegati online</a>` : ""].filter(Boolean).join(" · ");
  const barraOre = (usate, tetto) => `<div class="prog" role="img" aria-label="${esc(ore(usate))} ore usate su ${esc(ore(tetto))}"><i class="${usate >= tetto * 0.8 ? "oro" : ""}" style="width:${Math.min(100, tetto ? usate / tetto * 100 : 0)}%"></i></div>`;

  // Il numero accanto alla voce di menu: il nucleo ridisegna il menu a ogni cambio di pagina, quindi lo rimetto.
  let nMenu = 0, intervallo = null;
  const conto = n => { nMenu = n || 0; App.conto("assemblee", nMenu); };
  const nav = $("#nav");
  if (nav) new MutationObserver(() => { const e = $('[data-conto="assemblee"]'); if (e && nMenu && e.hidden) App.conto("assemblee", nMenu); }).observe(nav, {childList: true});
  // All'apertura: se la persona ha inquadrato il QR prima di entrare, la riporto alla pagina della presenza.
  if (App.io.team || App.io.aree.includes("assemblee")) api("/api/assemblee/avvio").then(r => { if (r.presenza) location.href = "/presenza/" + encodeURIComponent(r.presenza); else if (!r.errore) conto(r.n); });

  App.registra("assemblee", {titolo: "Assemblee", gruppo: "Sindacale", ordine: 50, soloTeam: false,
    async disegna(m, par) {
      clearInterval(intervallo);
      if (!io.team) return soci(m);
      if (par === "ore") return oreAnno(m);
      if (/^\d+$/.test(par || "")) return scheda(m, +par);
      return elenco(m);
    }});

  // ------------------------------------------------------------------ soci
  async function soci(m) {
    const d = await api("/api/assemblee");
    if (d.errore) { m.innerHTML = `<h1>Assemblee</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    conto(d.n);
    const o = d.ore, s = SITUA[o.situazione];
    m.innerHTML = `<h1>Assemblee</h1><p class="sotto">Gli incontri in programma, la tua risposta e le ore di assemblea che hai usato quest’anno.</p>
      <div class="due" style="margin-bottom:14px">
        <div class="card"><h2>Le tue ore di assemblea nel ${o.anno}</h2>
          <p style="margin:8px 0 6px"><b style="font-size:26px">${esc(ore(o.usate))}</b> su ${esc(oreTesto(o.tetto))} ${pill(s[0], s[1])}</p>${barraOre(o.usate, o.tetto)}
          <p class="mut" style="margin:8px 0 0;font-size:13.5px">${o.residue >= 0 ? `Te ne restano ${esc(ore(o.residue))}.` : `Hai superato il tetto di ${esc(ore(-o.residue))}.`} Il tetto di ${esc(oreTesto(o.tetto))} è il valore impostato dalla sede; contano le assemblee in cui risulti presente.</p></div>
        <div class="card"><h2>Sei in sala?</h2><p class="mut" style="margin:6px 0 10px;font-size:13.5px">Inquadra il QR mostrato in sala, oppure scrivi qui il codice di sei caratteri.</p>
          <div class="barra" style="margin:0"><label class="c" style="flex:1;min-width:140px">Codice della presenza<input type="text" id="as_cod" maxlength="8" autocomplete="off" autocapitalize="characters" spellcheck="false" style="letter-spacing:.15em;text-transform:uppercase"></label><button class="b p" id="as_codb" style="align-self:flex-end">Registra la presenza</button></div>
          <p id="as_codm" class="err" role="status" style="margin:8px 0 0"></p></div>
      </div>
      <h2 style="margin:22px 0 10px">In programma</h2>
      <div id="as_pross">${d.prossimi.length ? d.prossimi.map(e => `<div class="card" data-ev="${e.id}">
          <div class="barra" style="margin:0 0 6px">${pill(TIPI[e.tipo] || e.tipo, "blu")}${e.invitato ? pill("Invito personale", "oro") : ""}${e.presente ? pill("Presenza registrata", "verde") : ""}${e.registrazione_aperta && !e.presente ? pill("Registrazione aperta", "oro") : ""}</div>
          <h3 style="font-size:17px">${esc(e.titolo)}</h3>
          <p style="margin:4px 0 0">${esc(giorno(e.data))} · ${esc(e.ora_inizio)}–${esc(e.ora_fine)}${dove(e) ? " · " + dove(e) : ""}</p>
          ${e.ore && e.tipo === "assemblea" ? `<p class="mut" style="margin:2px 0 0;font-size:13.5px">Ore riconosciute: ${esc(ore(e.ore))}</p>` : ""}
          ${e.descrizione ? `<p style="margin:8px 0 0;white-space:pre-wrap">${esc(e.descrizione)}</p>` : ""}
          <div class="barra" style="margin:12px 0 0" role="group" aria-label="La tua risposta"><button class="b ${e.risposta === "si" ? "on" : ""}" data-r="si" aria-pressed="${e.risposta === "si"}">${e.risposta === "si" ? "✓ " : ""}Partecipo</button><button class="b ${e.risposta === "no" ? "on" : ""}" data-r="no" aria-pressed="${e.risposta === "no"}">${e.risposta === "no" ? "✓ " : ""}Non partecipo</button>${e.risposta ? "" : `<span class="mut" style="font-size:13.5px">Facci sapere se ci sei.</span>`}<span class="err" data-m></span></div></div>`).join("")
        : `<div class="card">${vuoto("Nessun incontro in programma", "Quando la sede pubblica un’assemblea la trovi qui, con il tasto per dire se partecipi.")}</div>`}</div>
      <h2 style="margin:22px 0 10px">Le tue presenze</h2>
      <div class="card">${d.storico.length ? `<div class="tw"><table><tr><th>Data</th><th>Incontro</th><th>Tipo</th><th class="n">Ore</th></tr>${d.storico.map(x => `<tr><td style="white-space:nowrap">${esc(data(x.data))}</td><td>${esc(x.titolo)}</td><td>${esc(TIPI[x.tipo] || x.tipo)}</td><td class="n">${x.tipo === "assemblea" ? esc(ore(x.ore)) : "—"}</td></tr>`).join("")}</table></div>`
        : vuoto("Ancora nessuna presenza", "Dopo la prima assemblea a cui partecipi, qui trovi l’elenco e le ore.")}</div>`;
    $$("[data-ev] [data-r]", m).forEach(b => b.onclick = async () => {
      const c = b.closest("[data-ev]"); b.disabled = true;
      const r = await api(`/api/assemblee/eventi/${c.dataset.ev}/adesione`, {json: {risposta: b.dataset.r}});
      if (r.errore) { b.disabled = false; $("[data-m]", c).textContent = r.errore; return; }
      avviso(b.dataset.r === "si" ? "Risposta salvata: partecipi" : "Risposta salvata: non partecipi"); soci(m);
    });
    const manda = async () => {
      const mm = $("#as_codm"), cod = $("#as_cod").value.trim();
      if (!cod) { mm.className = "err"; mm.textContent = "Scrivi il codice mostrato in sala."; return; }
      $("#as_codb").disabled = true;
      const r = await api("/api/assemblee/codice", {json: {codice: cod}});
      $("#as_codb").disabled = false;
      if (r.errore) { mm.className = "err"; mm.textContent = r.errore; return; }
      avviso(r.messaggio); await soci(m);
      const m2 = $("#as_codm"); m2.className = "ok"; m2.textContent = `${r.messaggio} ${r.evento.titolo}.`;
    };
    $("#as_codb").onclick = manda; $("#as_cod").onkeydown = e => { if (e.key === "Enter") manda(); };
  }

  // ------------------------------------------------------------------ team: elenco
  const schede = quale => `<div class="schede" role="tablist"><button role="tab" aria-selected="${quale === "eventi"}" class="${quale === "eventi" ? "on" : ""}" data-s="">Eventi</button><button role="tab" aria-selected="${quale === "ore"}" class="${quale === "ore" ? "on" : ""}" data-s="ore">Ore dell’anno</button></div>`;
  const legaSchede = m => $$(".schede [data-s]", m).forEach(b => b.onclick = () => App.vai("assemblee", b.dataset.s));
  const cartaEvento = e => `<div class="card scheda" data-ev="${e.id}" tabindex="0" role="link" aria-label="Apri ${esc(e.titolo)}" style="margin:0;padding:14px">
      <div class="barra" style="margin:0 0 6px">${pill(TIPI[e.tipo] || e.tipo, "blu")}${pill(STATI[e.stato][0], STATI[e.stato][1])}${e.uo ? pill(e.uo) : ""}</div>
      <h3>${esc(e.titolo)}</h3><p class="mut" style="margin:2px 0 8px;font-size:13.5px">${esc(data(e.data))} · ${esc(e.ora_inizio)}–${esc(e.ora_fine)}${e.luogo ? " · " + esc(e.luogo) : e.link ? " · online" : ""}</p>
      <p style="margin:0;font-size:13.5px"><b>${e.si}</b> partecipano · <b>${e.no}</b> no · <b>${e.presenti}</b> presenti</p></div>`;

  async function elenco(m) {
    const d = await api("/api/assemblee");
    if (d.errore) { m.innerHTML = `<h1>Assemblee</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const pross = d.eventi.filter(e => e.futuro && e.stato !== "conclusa" && e.stato !== "annullata").reverse(), altri = d.eventi.filter(e => !pross.includes(e));
    m.innerHTML = `<h1>Assemblee</h1><p class="sotto">Crea assemblee, riunioni e incontri formativi, raccogli le adesioni e tieni il foglio presenze con il QR.</p>
      ${schede("eventi")}
      <div class="barra"><button class="b p" id="as_nuovo">+ Nuovo evento</button></div>
      ${d.avvisi.length ? `<div class="avviso" role="status"><b>${d.avvisi.length === 1 ? "1 persona è vicina" : d.avvisi.length + " persone sono vicine"} al tetto di ${esc(oreTesto(d.tetto))} o l’${d.avvisi.length === 1 ? "ha" : "hanno"} superato nel ${d.anno}.</b> <a href="#assemblee/ore">Vedi le ore dell’anno</a></div>` : ""}
      ${d.eventi.length ? `${pross.length ? `<h2 style="margin:6px 0 10px">In programma</h2><div class="griglia">${pross.map(cartaEvento).join("")}</div>` : `<div class="card">${vuoto("Nessun evento in programma", "Crea il prossimo con «Nuovo evento», oppure apri un evento passato e usa «Duplica».")}</div>`}
        ${altri.length ? `<h2 style="margin:22px 0 10px">Passati, conclusi e annullati</h2><div class="griglia">${altri.map(cartaEvento).join("")}</div>` : ""}`
        : `<div class="card">${vuoto("Ancora nessun evento", "Comincia da «Nuovo evento»: scrivi titolo, data e orario. Quando lo pubblichi i soci lo vedono e possono dire se partecipano; in sala mostri il QR per le presenze.")}</div>`}`;
    legaSchede(m);
    $("#as_nuovo").onclick = () => modulistica(null, d);
    $$("[data-ev]", m).forEach(c => { c.onclick = () => App.vai("assemblee", c.dataset.ev); c.onkeydown = e => { if (e.key === "Enter") c.click(); }; });
  }

  // Finestra per creare o modificare un evento.
  function modulistica(e, d) {
    const n = !e, uo = [...new Set([...(d.uo || []), ...(e && e.uo ? [e.uo] : [])])];
    e = e || {tipo: "assemblea", titolo: "", descrizione: "", data: oggi(), ora_inizio: "10:00", ora_fine: "12:00", luogo: "", link: "", ore: 2, uo: ""};
    const c = dialogo(`<div class="barra"><h2>${n ? "Nuovo evento" : "Modifica l’evento"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <div class="campi" id="as_f">
        <label>Tipo<select name="tipo">${Object.entries(TIPI).map(([k, t]) => `<option value="${k}" ${k === e.tipo ? "selected" : ""}>${t}</option>`).join("")}</select></label>
        <label>A chi è rivolta<select name="uo"><option value="">Tutti</option>${uo.map(u => `<option ${u === e.uo ? "selected" : ""}>${esc(u)}</option>`).join("")}</select></label>
        <label class="tutta">Titolo<input type="text" name="titolo" maxlength="140" value="${esc(e.titolo)}" placeholder="Es. Assemblea del personale"></label>
        <label>Data<input type="date" name="data" value="${esc(e.data)}"></label>
        <label>Inizio<input type="time" name="ora_inizio" value="${esc(e.ora_inizio)}"></label>
        <label>Fine<input type="time" name="ora_fine" value="${esc(e.ora_fine)}"></label>
        <label>Ore riconosciute<input type="text" inputmode="decimal" name="ore" value="${esc(ore(e.ore))}"></label>
        <label class="tutta">Luogo<input type="text" name="luogo" maxlength="160" value="${esc(e.luogo)}" placeholder="Es. Aula magna, piano terra"></label>
        <label class="tutta">Link per chi si collega online (facoltativo)<input type="url" name="link" maxlength="400" value="${esc(e.link)}" placeholder="https://…"></label>
        <label class="tutta">Descrizione o ordine del giorno<textarea name="descrizione" maxlength="4000">${esc(e.descrizione)}</textarea></label>
      </div>
      <p class="mut" style="margin:8px 0 0;font-size:13px">Le ore riconosciute entrano nel conto delle ore dell’anno solo per gli eventi di tipo «Assemblea».${uo.length ? "" : " Per rivolgerla a una sola unità operativa, questa deve essere scritta nelle schede dei contatti."}</p>
      <p class="err" id="as_fe" role="alert" style="margin:8px 0 0"></p>
      <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button>${n ? `<button class="b" id="as_fb">Salva in bozza</button><button class="b p" id="as_fp">Salva e pubblica</button>` : `<button class="b p" id="as_fb">Salva</button>`}</div>`);
    const salva = async pubblica => {
      const j = {...modulo($("#as_f", c)), pubblica}; if (!n) j.id = e.id;
      const r = await api("/api/assemblee/eventi", {json: j});
      if (r.errore) { $("#as_fe", c).textContent = r.errore; return; }
      chiudi(); avviso(n ? (pubblica ? "Evento pubblicato" : "Bozza salvata") : "Evento salvato"); App.vai("assemblee", r.id);
    };
    $("#as_fb", c).onclick = () => salva(false); if (n) $("#as_fp", c).onclick = () => salva(true);
    $("[name=titolo]", c).focus();
  }

  // ------------------------------------------------------------------ team: scheda di un evento con il foglio presenze
  async function scheda(m, id) {
    let d = await api(`/api/assemblee/eventi/${id}`);
    if (d.errore) { m.innerHTML = `<div class="barra"><button class="b" id="as_ind">← Tutti gli eventi</button></div><div class="card">${vuoto("Evento non trovato", d.errore)}</div>`; $("#as_ind").onclick = () => App.vai("assemblee"); return; }
    const disegna = () => {
      const e = d.evento, f = d.finestra, pub = e.stato === "pubblicata", si = d.adesioni.filter(a => a.risposta === "si"), no = d.adesioni.filter(a => a.risposta === "no");
      const presenti = new Set(d.presenze.map(p => p.contatto_id));
      m.innerHTML = `<div class="barra"><button class="b" id="as_ind">← Tutti gli eventi</button></div>
        <div class="barra" style="margin-bottom:6px">${pill(TIPI[e.tipo] || e.tipo, "blu")}${pill(STATI[e.stato][0], STATI[e.stato][1])}${pill(e.uo ? "Per: " + e.uo : "Per tutti")}</div>
        <h1>${esc(e.titolo)}</h1>
        <p class="sotto">${esc(giorno(e.data))} · ${esc(e.ora_inizio)}–${esc(e.ora_fine)}${dove(e) ? " · " + dove(e) : ""}${e.tipo === "assemblea" ? ` · ore riconosciute: ${esc(ore(e.ore))}` : ""}</p>
        <div class="barra">
          ${e.stato === "bozza" ? `<button class="b p" data-st="pubblicata">Pubblica</button>` : ""}
          ${pub ? `<button class="b p" id="as_qrb">Mostra il QR in sala</button><button class="b" data-st="conclusa">Chiudi il foglio</button>` : ""}
          ${e.stato === "conclusa" ? `<button class="b" data-st="pubblicata">Riapri il foglio</button>` : ""}
          ${e.stato === "annullata" ? `<button class="b" data-st="bozza">Riporta in bozza</button>` : ""}
          <button class="b" id="as_mod">Modifica</button><button class="b" id="as_dup">Duplica</button>
          ${e.stato === "bozza" || pub ? `<button class="b r" data-st="annullata">Annulla l’evento</button>` : ""}
          ${d.presenze.length ? "" : `<button class="b r" id="as_eli">Elimina</button>`}<span class="err" id="as_err" role="alert"></span></div>
        ${e.descrizione ? `<div class="card" style="margin-bottom:14px"><h3>Descrizione</h3><p style="margin:6px 0 0;white-space:pre-wrap">${esc(e.descrizione)}</p></div>` : ""}
        <div class="kpi"><div class="k"><span>Partecipano</span><b>${si.length}</b><small class="mut">${no.length} non partecipano</small></div><div class="k bene"><span>Presenti</span><b>${d.presenze.length}</b><small class="mut">${pub ? (f.aperta ? "Registrazione aperta ora" : "Registrazione non aperta ora") : e.stato === "conclusa" ? "Foglio chiuso" : "—"}</small></div></div>
        <div class="due">
          <div class="card"><h2>Registrazione in sala</h2>
            ${pub ? `<div style="display:flex;gap:14px;flex-wrap:wrap;align-items:center;margin-top:10px"><img src="/api/assemblee/eventi/${e.id}/qr.svg" alt="Codice QR per registrare la presenza" width="150" height="150" style="border-radius:8px">
                <div style="flex:1;min-width:160px"><span class="mut" style="font-size:13px">Codice da scrivere a mano</span><div style="font-size:30px;font-weight:800;letter-spacing:.12em">${esc(e.codice)}</div>
                <p class="mut" style="margin:6px 0 0;font-size:13.5px">Il QR e il codice funzionano da ${f.prima_min} minuti prima dell’inizio a ${f.dopo_ore} ore dopo la fine: dal ${esc(dataOra(f.apre))} al ${esc(dataOra(f.chiude))}. Fuori da questo tempo le presenze si aggiungono a mano.</p></div></div>
              <div class="barra" style="margin:12px 0 0"><input type="text" readonly value="${esc(d.indirizzo)}" aria-label="Link della presenza" style="flex:1;min-width:120px" id="as_link"><button class="b" id="as_copia">Copia il link</button></div>`
            : `<p class="mut" style="margin:8px 0 0">${e.stato === "bozza" ? "Pubblica l’evento per avere il QR e il codice da mostrare in sala." : e.stato === "conclusa" ? `Il foglio è stato chiuso${e.chiuso_il ? " il " + esc(dataOra(e.chiuso_il)) : ""}: il QR non registra più. Per correggere le presenze, riaprilo.` : "L’evento è annullato: il QR non registra presenze."}</p>`}
          </div>
          <div class="card"><div class="barra" style="margin:0"><h2>Foglio presenze</h2><span class="spazio"></span>${d.presenze.length ? `<a class="b s" href="/api/assemblee/eventi/${e.id}/presenze.csv" download>Scarica CSV</a>` : ""}</div>
            ${pub ? `<label class="c" style="margin-top:10px">Aggiungi a mano: cerca per nome, mail o matricola<input type="search" id="as_cerca" autocomplete="off" placeholder="Scrivi almeno due lettere"></label><div id="as_trovati" class="lista" aria-live="polite"></div>` : ""}
            ${d.presenze.length ? `<div class="lista" style="margin-top:6px">` + d.presenze.map(p => `<div><span class="avatar" aria-hidden="true">${esc(App.iniziali(p.chi))}</span><span class="cresce"><b>${esc(p.chi || "Contatto eliminato")}</b><br><small>${esc([p.uo, "ore " + (p.quando || "").slice(11, 16), MODI[p.modo] || p.modo].filter(Boolean).join(" · "))}</small></span>${pub ? `<button class="b s r" data-togli="${p.contatto_id}" aria-label="Togli ${esc(p.chi)} dal foglio">Togli</button>` : ""}</div>`).join("") + `</div>`
              : vuoto("Nessuna presenza", pub ? "Mostra il QR in sala oppure aggiungi le persone a mano qui sopra." : "Le presenze si registrano quando l’evento è pubblicato.")}</div>
        </div>
        <div class="card" style="margin-top:14px"><h2>Adesioni</h2>${d.adesioni.length ? `<div class="due" style="margin-top:10px"><div><h3>Partecipano (${si.length})</h3><div class="lista">${si.map(a => `<div><span class="cresce">${esc(a.chi || "Contatto eliminato")}${a.uo ? ` <small>· ${esc(a.uo)}</small>` : ""}</span>${presenti.has(a.contatto_id) ? pill("presente", "verde") : ""}</div>`).join("") || `<div class="mut">Nessuno per ora.</div>`}</div></div>
            <div><h3>Non partecipano (${no.length})</h3><div class="lista">${no.map(a => `<div><span class="cresce">${esc(a.chi || "Contatto eliminato")}${a.uo ? ` <small>· ${esc(a.uo)}</small>` : ""}</span></div>`).join("") || `<div class="mut">Nessuno per ora.</div>`}</div></div></div>`
          : vuoto("Nessuna risposta", e.stato === "bozza" ? "I soci potranno rispondere quando pubblichi l’evento." : "Qui compare chi ha risposto «Partecipo» o «Non partecipo».")}</div>`;
      lega();
    };
    const esito = r => { if (r.errore) { const x = $("#as_err"); if (x) x.textContent = r.errore; avviso(r.errore, "rosso"); return false; } d = r; disegna(); return true; };
    const lega = () => {
      const e = d.evento;
      $("#as_ind").onclick = () => App.vai("assemblee");
      $$("[data-st]", m).forEach(b => b.onclick = async () => {
        const st = b.dataset.st;
        if (st === "annullata" && !await conferma("Annullare questo evento? I soci non lo vedranno più tra quelli in programma.", "Annulla l’evento")) return;
        if (st === "conclusa" && !await conferma("Chiudere il foglio presenze? Il QR e il codice smettono di registrare. Puoi sempre riaprirlo.", "Chiudi il foglio", false)) return;
        if (esito(await api(`/api/assemblee/eventi/${e.id}/stato`, {json: {stato: st}}))) avviso({pubblicata: "Evento pubblicato", conclusa: "Foglio chiuso", annullata: "Evento annullato", bozza: "Riportato in bozza"}[st]);
      });
      $("#as_mod").onclick = async () => modulistica(e, await api("/api/assemblee"));
      $("#as_dup").onclick = async () => { const r = await api(`/api/assemblee/eventi/${e.id}/duplica`, {method: "POST"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Copia creata in bozza: cambia la data e pubblicala"); App.vai("assemblee", r.id); };
      if ($("#as_eli")) $("#as_eli").onclick = async () => { if (!await conferma("Eliminare questo evento? Si perdono anche le adesioni raccolte.", "Elimina")) return; const r = await api(`/api/assemblee/eventi/${e.id}`, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Evento eliminato"); App.vai("assemblee"); };
      if ($("#as_copia")) $("#as_copia").onclick = async () => { try { await navigator.clipboard.writeText($("#as_link").value); avviso("Link copiato"); } catch (x) { $("#as_link").select(); } };
      if ($("#as_qrb")) $("#as_qrb").onclick = () => proietta(d, async () => esito(await api(`/api/assemblee/eventi/${e.id}`)));
      $$("[data-togli]", m).forEach(b => b.onclick = async () => { if (await conferma("Togliere questa persona dal foglio presenze?", "Togli")) esito(await api(`/api/assemblee/eventi/${e.id}/presenze/${b.dataset.togli}`, {method: "DELETE"})); });
      const cerca = $("#as_cerca"); if (!cerca) return;
      let t = null, ultimi = [];
      const aggiungi = async cid => { if (esito(await api(`/api/assemblee/eventi/${e.id}/presenze`, {json: {contatto_id: cid}}))) { avviso("Presenza aggiunta"); $("#as_cerca").focus(); } };
      cerca.oninput = () => { clearTimeout(t); t = setTimeout(async () => {
        const q = cerca.value.trim(), box = $("#as_trovati"); if (!box) return;
        if (q.length < 2) { box.innerHTML = ""; ultimi = []; return; }
        const r = await api("/api/assemblee/contatti?q=" + encodeURIComponent(q)); if (cerca.value.trim() !== q) return;
        const gia = new Set(d.presenze.map(p => p.contatto_id)); ultimi = (r.contatti || []).filter(x => !gia.has(x.id));
        box.innerHTML = (r.contatti || []).length ? r.contatti.map(x => `<div><span class="cresce">${esc(x.cognome)} ${esc(x.nome)}<br><small>${esc([x.uo, x.matricola].filter(Boolean).join(" · "))}</small></span>${gia.has(x.id) ? pill("già presente", "verde") : `<button class="b s p" data-agg="${x.id}">Aggiungi</button>`}</div>`).join("") : `<div class="mut">Nessun contatto con «${esc(q)}». Se la persona manca, aggiungila prima tra i contatti.</div>`;
        $$("[data-agg]", box).forEach(b => b.onclick = () => aggiungi(+b.dataset.agg));
      }, 220); };
      cerca.onkeydown = ev => { if (ev.key === "Enter" && ultimi.length === 1) aggiungi(ultimi[0].id); };
    };
    disegna();
  }

  // Il QR in grande, da proiettare: si aggiorna da solo il numero dei presenti.
  function proietta(d, allaChiusura) {
    const e = d.evento;
    const c = dialogo(`<div id="as_pro" style="background:var(--card);padding:10px;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:8px">
        <div class="barra" style="margin:0;width:100%"><span class="spazio"></span><button class="b" id="as_pieno">Schermo intero</button><button class="b" data-chiudi>Chiudi</button></div>
        <h1 style="font-size:clamp(20px,4vw,40px)">${esc(e.titolo)}</h1>
        <p style="margin:0;font-size:clamp(15px,2.2vw,24px)">Inquadra il QR con il telefono per registrare la presenza</p>
        <img src="/api/assemblee/eventi/${e.id}/qr.svg" alt="Codice QR per registrare la presenza" id="as_proq" style="width:min(42vh,100%);height:auto;aspect-ratio:1">
        <p style="margin:0;font-size:clamp(15px,2.2vw,24px)">oppure apri «Assemblee» nella piattaforma e scrivi il codice</p>
        <div style="font-size:clamp(34px,7vw,84px);font-weight:800;letter-spacing:.14em;line-height:1.1">${esc(e.codice)}</div>
        <p class="mut" style="margin:0;font-size:clamp(14px,2vw,22px)" aria-live="polite">Presenti: <b id="as_pron">${d.presenze.length}</b></p></div>`, {largo: true});
    $("#as_pieno", c).onclick = () => { const x = $("#as_pro", c); if (document.fullscreenElement) document.exitFullscreen(); else if (x.requestFullscreen) x.requestFullscreen().catch(() => avviso("Questo dispositivo non permette lo schermo intero", "rosso")); };
    const misura = () => { const q = $("#as_proq"); if (q) q.style.width = document.fullscreenElement ? "min(54vh,100%)" : "min(42vh,100%)"; };
    document.addEventListener("fullscreenchange", misura);
    clearInterval(intervallo);
    intervallo = setInterval(async () => { if (!$("#as_pron")) return clearInterval(intervallo); const r = await api(`/api/assemblee/eventi/${e.id}`); if (!r.errore && $("#as_pron")) $("#as_pron").textContent = r.presenze.length; }, 5000);
    $("#dlg").addEventListener("close", () => { clearInterval(intervallo); document.removeEventListener("fullscreenchange", misura); if (document.fullscreenElement) document.exitFullscreen(); allaChiusura(); }, {once: true});
  }

  // ------------------------------------------------------------------ team: ore dell'anno e tetto
  async function oreAnno(m, anno) {
    const d = await api("/api/assemblee/ore" + (anno ? "?anno=" + anno : ""));
    if (d.errore) { m.innerHTML = `<h1>Assemblee</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const fuori = d.persone.filter(p => p.situazione !== "ok");
    m.innerHTML = `<h1>Assemblee</h1><p class="sotto">Le ore di assemblea usate da ogni persona nell’anno, confrontate con il tetto impostato dal team.</p>
      ${schede("ore")}
      <div class="card"><h2>Tetto delle ore di assemblea</h2>
        <p class="mut" style="margin:6px 0 10px;max-width:75ch">È il numero di ore all’anno con cui la piattaforma fa i confronti. <b>È il valore che imposta il team</b>: la piattaforma non lo ricava dal contratto e non sa se è quello giusto per la vostra azienda. Controllatelo voi e cambiatelo qui quando serve.</p>
        <div class="barra" style="margin:0"><label class="c" style="width:150px">Ore all’anno per persona<input type="text" inputmode="decimal" id="as_tetto" value="${esc(ore(d.tetto))}"></label><button class="b p" id="as_tettob" style="align-self:flex-end">Salva il tetto</button><span id="as_tettom" class="err" role="status" style="align-self:flex-end;padding-bottom:8px"></span></div></div>
      <div class="card"><div class="barra" style="margin:0 0 10px"><h2>Ore usate nel</h2><select id="as_anno" aria-label="Anno">${d.anni.map(a => `<option ${a === d.anno ? "selected" : ""}>${a}</option>`).join("")}</select><span class="spazio"></span>${d.persone.length ? `<a class="b s" href="/api/assemblee/ore.csv?anno=${d.anno}" download>Scarica CSV</a>` : ""}</div>
        ${fuori.length ? `<div class="avviso" role="status"><b>Da tenere d’occhio (${fuori.length}):</b> ${fuori.map(p => `${esc(p.cognome)} ${esc(p.nome)} (${esc(ore(p.ore))} ore, ${SITUA[p.situazione][0].toLowerCase()})`).join("; ")}. Compare qui chi ha usato almeno l’${d.soglia}% del tetto.</div>` : d.persone.length ? `<div class="avviso verde" role="status">Nessuno è vicino al tetto: tutti sotto l’${d.soglia}%.</div>` : ""}
        ${d.persone.length ? `<div class="tw"><table><tr><th>Persona</th><th class="n">Ore usate</th><th style="min-width:120px">Situazione</th><th class="n">Restano</th><th class="n">Assemblee</th><th>Unità operativa</th></tr>${d.persone.map(p => `<tr><td><b>${esc(p.cognome)} ${esc(p.nome)}</b>${p.matricola ? `<br><small>matr. ${esc(p.matricola)}</small>` : ""}</td><td class="n"><b>${esc(ore(p.ore))}</b></td><td>${pill(SITUA[p.situazione][0], SITUA[p.situazione][1])}<div style="margin-top:6px">${barraOre(p.ore, d.tetto)}</div></td><td class="n">${esc(ore(p.residue))}</td><td class="n">${p.presenze}</td><td>${esc(p.uo)}</td></tr>`).join("")}</table></div>
          <p class="mut" style="margin:10px 0 0;font-size:13px">Contano le ore riconosciute degli eventi di tipo «Assemblea», pubblicati o conclusi, in cui la persona è nel foglio presenze. Riunioni, incontri formativi ed eventi annullati non contano.</p>`
          : vuoto(`Nessuna presenza nel ${d.anno}`, "Le ore compaiono qui dopo la prima assemblea con il foglio presenze compilato.")}</div>`;
    legaSchede(m);
    $("#as_anno").onchange = ev => oreAnno(m, ev.target.value);
    $("#as_tettob").onclick = async () => {
      const r = await api("/api/assemblee/tetto", {json: {ore: $("#as_tetto").value}});
      if (r.errore) { $("#as_tettom").className = "err"; $("#as_tettom").textContent = r.errore; return; }
      avviso("Tetto salvato: " + oreTesto(r.tetto)); oreAnno(m, d.anno);
    };
  }
})();
