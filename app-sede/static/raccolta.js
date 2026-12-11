// Moduli online — il team costruisce un modulo con la sua pagina pubblica; chi lo compila entra nei contatti. Solo per il team.
"use strict";
(() => {
  const {$, $$, esc, api, dataOra, avviso, conferma, pill, vuoto} = App;
  App.icone.raccolta = "M9 3h6a1 1 0 0 1 1 1v2H8V4a1 1 0 0 1 1-1zM8 5H6a1 1 0 0 0-1 1v14a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1V6a1 1 0 0 0-1-1h-2M9 11h6M9 15h6";

  const stile = document.createElement("style");
  stile.id = "rc_css";
  stile.textContent = `
    .rc-ed{display:grid;grid-template-columns:minmax(0,1fr) 396px;gap:22px;align-items:start}
    .rc-ed>*{min-width:0}
    .rc-ant{position:sticky;top:14px}
    .rc-tel{width:100%;max-width:380px;margin:0 auto;height:min(720px,calc(100vh - 120px));min-height:420px;border:9px solid var(--ink);border-radius:36px;background:var(--bg);overflow:hidden;box-shadow:var(--ombra)}
    .rc-tel iframe{display:block;width:100%;height:100%;border:0;background:var(--bg)}
    @media(max-width:1120px){.rc-ed{grid-template-columns:minmax(0,1fr)}.rc-ant{position:static}.rc-tel{height:620px}}
    .rc-campo{border:1px solid var(--bordo);border-radius:12px;padding:12px;margin-bottom:10px;background:var(--card)}
    .rc-campo.contatto{background:var(--grigio2);border-color:transparent}
    .rc-r{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-bottom:8px}
    .rc-spunta{display:flex;gap:8px;align-items:flex-start;font-size:14px;margin-top:10px;color:var(--ink)}
    .rc-spunta input{margin-top:3px;flex:none}
    .rc-col{display:flex;gap:10px;flex-wrap:wrap;margin-top:6px}
    .rc-col label{display:flex;gap:7px;align-items:center;font-size:13.5px;color:var(--ink);cursor:pointer;padding:4px 10px 4px 4px;border:1px solid var(--bordo);border-radius:999px}
    .rc-col label:has(input:checked){border-color:var(--ink);font-weight:600}
    .rc-col input{position:absolute;opacity:0;width:1px;height:1px}
    .rc-col label:has(input:focus-visible){outline:2px solid var(--verde);outline-offset:2px}
    .rc-sw{width:22px;height:22px;border-radius:50%;flex:none}
    .rc-sw.verde{background:var(--verde)}.rc-sw.oro{background:var(--oro)}.rc-sw.blu{background:var(--blu)}.rc-sw.rosso{background:var(--rosso)}
    .rc-m{position:relative;overflow:hidden;padding-top:22px;display:flex;flex-direction:column;gap:8px}
    .rc-m::before{content:"";position:absolute;inset:0 0 auto 0;height:6px;background:var(--verde)}
    .rc-m.oro::before{background:var(--oro)}.rc-m.blu::before{background:var(--blu)}.rc-m.rosso::before{background:var(--rosso)}
    .rc-m h3{overflow-wrap:anywhere}.rc-m .barra{margin:auto 0 0;padding-top:6px}
    .rc-n{font-size:26px;font-weight:800;letter-spacing:-.02em;line-height:1.1}
    .rc-aiuto{font-size:13px;color:var(--mut);margin:6px 0 0}
    .rc-sez h2{margin-bottom:4px}.rc-sez>.sotto{margin-bottom:12px}
    .rc-voce{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:center;margin:9px 0}
    .rc-voce span{min-width:0;overflow-wrap:anywhere}.rc-voce b{font-variant-numeric:tabular-nums}.rc-voce .prog{grid-column:1/-1}
    .rc-qr{display:flex;gap:16px;align-items:center;flex-wrap:wrap;margin-top:12px}
    .rc-qr img{width:148px;height:148px;border:1px solid var(--bordo);border-radius:12px;background:var(--card);padding:6px;flex:none}
    .rc-t td{max-width:280px;overflow-wrap:anywhere}.rc-t td.q{white-space:nowrap}
    .rc-salva{position:sticky;bottom:0;z-index:5;background:var(--card);border:1px solid var(--bordo);border-radius:var(--r);padding:10px 12px;margin-top:14px;box-shadow:var(--ombra)}
    .rc-salva .barra{margin:0}
    .rc-link{display:flex;gap:8px}.rc-link input{flex:1;min-width:0}
  `;
  document.head.append(stile);

  const ritarda = (f, ms = 350) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => f(...a), ms); }; };
  const piu = (n, uno, molti) => `${n} ${n === 1 ? uno : molti}`;
  const opzioni = (voci, scelto) => voci.map(([v, t]) => `<option value="${esc(v)}" ${String(v) === String(scelto ?? "") ? "selected" : ""}>${esc(t)}</option>`).join("");
  async function copia(t, cosa) { try { await navigator.clipboard.writeText(t); avviso(cosa + " copiato"); } catch (e) { avviso("Non riesco a copiare da solo: seleziona il testo e copialo a mano.", "rosso"); } }
  const STATO = m => m.stato !== "pubblicato" ? pill("Bozza", "oro") : m.apertura === "chiuso" ? pill("Chiuso", "rosso") : m.apertura === "pieno" ? pill("Al completo", "rosso") : m.apertura === "presto" ? pill("Non ancora aperto", "blu") : pill("Pubblicato", "verde");

  // ------------------------------------------------------------------ elenco
  async function elenco(m) {
    const d = await api("/api/raccolta");
    if (d.errore) { m.innerHTML = `<h1>Moduli online</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    m.innerHTML = `<div class="barra" style="margin-bottom:0"><h1 style="flex:1;min-width:180px">Moduli online</h1><button class="b p" id="rc_nuovo">+ Nuovo modulo</button></div>
      <p class="sotto">Costruisci un modulo con la sua pagina, mandalo con un link o un QR: chi lo compila entra da solo fra i contatti, con le sue risposte.</p>
      ${d.moduli.length ? `<div class="griglia">${d.moduli.map(x => `<div class="card rc-m ${esc(x.colore)}">
          <div class="barra" style="margin:0"><h3 style="flex:1;min-width:0">${esc(x.titolo)}</h3>${STATO(x)}</div>
          <div><span class="rc-n">${x.risposte}</span> <span class="mut">${x.risposte === 1 ? "risposta" : "risposte"}${x.massimo ? " su " + x.massimo : ""}</span></div>
          <small class="mut">${x.ultima ? "Ultima: " + dataOra(x.ultima) : "Ancora nessuna risposta"}${x.chiude ? " · chiude il " + App.data(x.chiude) : ""}</small>
          <div class="barra"><button class="b s p" data-ris="${x.id}">Risposte e link</button><button class="b s" data-mod="${x.id}">Modifica</button>
            <button class="b s" data-dup="${x.id}">Duplica</button><button class="b s r" data-via="${x.id}" data-t="${esc(x.titolo)}" data-n="${x.risposte}">Elimina</button></div></div>`).join("")}</div>`
        : `<div class="card">${vuoto("Ancora nessun modulo", "Premi «Nuovo modulo»: scegli i campi, scrivi il consenso, pubblica. Poi manda il link o stampa il QR.")}</div>`}`;
    $("#rc_nuovo").onclick = () => App.vai("raccolta", "nuovo");
    $$("[data-ris]", m).forEach(b => b.onclick = () => App.vai("raccolta", b.dataset.ris + "/risposte"));
    $$("[data-mod]", m).forEach(b => b.onclick = () => App.vai("raccolta", b.dataset.mod));
    $$("[data-dup]", m).forEach(b => b.onclick = async () => { const r = await api(`/api/raccolta/${b.dataset.dup}/duplica`, {method: "POST"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Copia creata, in bozza"); App.vai("raccolta", r.id); });
    $$("[data-via]", m).forEach(b => b.onclick = async () => {
      const n = +b.dataset.n;
      if (!await conferma(`Eliminare il modulo «${b.dataset.t}»${n ? ` e le sue ${piu(n, "risposta", "risposte")}` : ""}? Il link smette di funzionare. I contatti restano.`, "Elimina")) return;
      const r = await api("/api/raccolta/" + b.dataset.via, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); elenco(m); });
  }

  // ------------------------------------------------------------------ costruttore
  async function editor(m, id) {
    const nuovo = id === "nuovo";
    const R = await api(nuovo ? "/api/raccolta" : "/api/raccolta/" + id);
    if (R.errore) { m.innerHTML = `<h1>Moduli online</h1><div class="avviso rosso">${esc(R.errore)}</div><button class="b" id="rc_ind">← Tutti i moduli</button>`; $("#rc_ind").onclick = () => App.vai("raccolta"); return; }
    const M = nuovo ? JSON.parse(JSON.stringify(R.vuoto)) : R.modulo;
    const nomiContatto = Object.fromEntries(R.tipi_contatto), nomiDomanda = Object.fromEntries(R.tipi_domanda);
    let sporco = false;
    m.innerHTML = `<div class="barra" style="margin-bottom:6px"><button class="b s" id="rc_ind">← Tutti i moduli</button><span class="spazio"></span><span id="rc_st"></span>
        ${nuovo ? "" : `<button class="b s" id="rc_ris">Risposte e link</button>`}</div>
      <h1>${nuovo ? "Nuovo modulo" : "Modifica il modulo"}</h1>
      <p class="sotto">A sinistra scegli che cosa chiedere, a destra vedi subito come lo vedrà chi lo apre dal telefono.</p>
      <div class="rc-ed"><div>
        <div class="card rc-sez"><h2>1 · Testata</h2><p class="sotto">Il titolo e due righe che dicono a che cosa serve.</p>
          <div class="campi"><label class="tutta">Titolo<input type="text" data-k="titolo" maxlength="120" value="${esc(M.titolo)}" placeholder="Per esempio: Iscriviti al corso sulla busta paga"></label>
            <label class="tutta">Testo di presentazione<textarea data-k="intro" maxlength="3000" rows="5" placeholder="Di che cosa si tratta, a chi è rivolto, entro quando.">${esc(M.intro)}</textarea></label></div>
          <p class="rc-aiuto">Una riga vuota separa i paragrafi; una riga che comincia con «- » diventa un punto elenco; **così** va in grassetto.</p>
          <div style="margin-top:12px"><span class="mut" style="font-size:13px;font-weight:500" id="rc_col_t">Colore della pagina</span>
            <div class="rc-col" role="radiogroup" aria-labelledby="rc_col_t">${R.colori.map(([v, t]) => `<label><input type="radio" name="rc_colore" value="${v}" ${M.colore === v ? "checked" : ""}><span class="rc-sw ${v}"></span>${esc(t)}</label>`).join("")}</div></div>
        </div>
        <div class="card rc-sez"><h2>2 · Che cosa chiedi</h2><p class="sotto">I campi «del contatto» finiscono nella sua scheda (solo se lì sono vuoti: non si sovrascrive mai). Le domande restano nella risposta.</p>
          <div id="rc_campi"></div>
          <div class="barra" style="margin:12px 0 0" id="rc_agg"></div>
        </div>
        <div class="card rc-sez"><h2>3 · Consensi</h2><p class="sotto">La casella del consenso è sempre obbligatoria: senza, il modulo non si può inviare.</p>
          <label class="c">Testo del consenso sul trattamento dei dati <span id="rc_ver"></span><textarea data-k="consenso_testo" maxlength="1500" rows="4">${esc(M.consenso_testo)}</textarea></label>
          <p class="rc-aiuto">Il testo proposto è solo una traccia. Risponde la sede di quello che c’è scritto e di avere un motivo valido per raccogliere e usare questi dati: questo strumento non lo verifica.</p>
          <label class="rc-spunta"><input type="checkbox" data-k="newsletter" ${M.newsletter ? "checked" : ""}> <span>Aggiungi una casella separata e facoltativa per ricevere notizie via mail</span></label>
          <div id="rc_news" class="campi" style="margin-top:10px" ${M.newsletter ? "" : "hidden"}>
            <label class="tutta">Testo della casella per le notizie<textarea data-k="newsletter_testo" maxlength="500" rows="2">${esc(M.newsletter_testo)}</textarea></label>
            <label>Etichetta per chi dice sì<input type="text" data-k="newsletter_etichetta" maxlength="40" value="${esc(M.newsletter_etichetta)}"></label></div>
        </div>
        <div class="card rc-sez"><h2>4 · Dopo l’invio</h2><p class="sotto">Che cosa vede la persona appena ha premuto il bottone.</p>
          <div class="campi"><label>Scritta sul bottone<input type="text" data-k="bottone" maxlength="40" value="${esc(M.bottone)}"></label>
            <label>Poi…<select data-k="dopo">${opzioni(R.dopo, M.dopo)}</select></label>
            <label class="tutta" data-dopo="grazie invito">Messaggio di ringraziamento<textarea data-k="grazie" maxlength="1500" rows="3">${esc(M.grazie)}</textarea></label>
            <label class="tutta" data-dopo="link">Link a cui portarla (https://…)<input type="url" data-k="link" maxlength="500" value="${esc(M.link)}" placeholder="https://"></label>
            <label class="tutta" data-dopo="invito">Livello a cui invitarla<select data-k="livello_id"><option value="">Scegli…</option>${R.livelli.map(l => `<option value="${l.id}" ${String(M.livello_id) === String(l.id) ? "selected" : ""}>${esc(l.nome)}${l.aperto ? "" : " (link d’invito chiuso)"}</option>`).join("")}</select></label></div>
          <p class="rc-aiuto" data-dopo="invito">Dopo il ringraziamento compare il bottone «Crea il tuo profilo», che porta al link d’invito di quel livello.${R.iscrizioni_aperte ? "" : " <b>Ora le registrazioni sono chiuse</b>: il bottone non comparirà finché non le riapri."}</p>
        </div>
        <div class="card rc-sez"><h2>5 · Apertura e limiti</h2><p class="sotto">Tutto facoltativo: lascia vuoto per un modulo sempre aperto.</p>
          <div class="campi"><label>Si apre il<input type="date" data-k="apre" value="${esc(M.apre)}"></label><label>Si chiude il (compreso)<input type="date" data-k="chiude" value="${esc(M.chiude)}"></label>
            <label>Numero massimo di risposte<input type="number" min="0" max="100000" data-k="massimo" value="${M.massimo || ""}" placeholder="senza limite"></label>
            <label class="tutta">Etichette da mettere a chi compila (separate da una virgola)<input type="text" id="rc_et" value="${esc((M.etichette || []).join(", "))}" list="rc_et_l" placeholder="Per esempio: Corso busta paga"></label></div>
          <datalist id="rc_et_l">${R.etichette.map(e => `<option value="${esc(e)}">`).join("")}</datalist>
          <label class="rc-spunta"><input type="checkbox" data-k="indicizzabile" ${M.indicizzabile ? "checked" : ""}> <span>Indicizzabile: togli da questa pagina il divieto per i motori di ricerca</span></label>
          <p class="rc-aiuto">Di norma le pagine dei moduli chiedono ai motori di ricerca di non comparire. Anche con la spunta, la piattaforma oggi chiede ai motori di non visitare nessuna sua pagina (file robots.txt): per comparire davvero serve cambiare anche quello.</p>
        </div>
        <div class="rc-salva"><div class="barra"><span id="rc_err" class="err" role="alert" style="flex:1;min-width:140px"></span>
          <button class="b" id="rc_salva">Salva</button><button class="b p" id="rc_pub"></button></div></div>
      </div>
      <aside class="rc-ant" aria-label="Anteprima"><div class="barra" style="margin-bottom:8px;justify-content:center"><b>Anteprima</b><small class="mut" id="rc_ant_n">come si vede dal telefono</small></div>
        <div class="rc-tel"><iframe id="rc_fr" title="Anteprima del modulo" sandbox="allow-same-origin"></iframe></div></aside></div>`;

    const anteprima = ritarda(async () => {
      const r = await api("/api/raccolta/anteprima", {json: M});
      if (!$("#rc_fr")) return;
      if (r.errore) { $("#rc_ant_n").textContent = r.errore; $("#rc_ant_n").className = "err"; return; }
      $("#rc_ant_n").textContent = "come si vede dal telefono"; $("#rc_ant_n").className = "mut";
      $("#rc_fr").srcdoc = r.html;
    });
    const cambiato = () => { sporco = true; anteprima(); };
    const stato = () => {
      $("#rc_st").innerHTML = nuovo ? pill("Non ancora salvato", "oro") : STATO(M);
      $("#rc_pub").textContent = M.stato === "pubblicato" ? "Riporta in bozza" : "Salva e pubblica";
      $("#rc_pub").className = "b " + (M.stato === "pubblicato" ? "" : "p");
      $("#rc_ver").innerHTML = (M.consenso_testo || "").trim() === (R.vuoto.consenso_testo || "").trim() ? pill("testo proposto: da far verificare", "oro") : "";
    };
    const dopo = () => { $$("[data-dopo]", m).forEach(e => e.hidden = !e.dataset.dopo.split(" ").includes(M.dopo)); };

    function campi() {
      $("#rc_campi").innerHTML = M.campi.map((c, i) => {
        const contatto = c.tipo in nomiContatto, mail = c.tipo === "email", scelte = c.tipo === "scelta" || c.tipo === "multipla";
        return `<div class="rc-campo ${contatto ? "contatto" : ""}" data-i="${i}">
          <div class="rc-r">${contatto ? pill("Del contatto · " + nomiContatto[c.tipo], "blu") : pill("Domanda " + nomiDomanda[c.tipo].toLowerCase())}<span class="spazio" style="flex:1"></span>
            <button class="b s" data-su ${i ? "" : "disabled"} aria-label="Sposta su: ${esc(c.etichetta || "campo")}">↑</button>
            <button class="b s" data-giu ${i < M.campi.length - 1 ? "" : "disabled"} aria-label="Sposta giù: ${esc(c.etichetta || "campo")}">↓</button>
            ${mail ? "" : `<button class="b s r" data-via aria-label="Togli: ${esc(c.etichetta || "campo")}">Togli</button>`}</div>
          <div class="campi"><label class="${contatto ? "" : "tutta"}">${contatto ? "Scritta sopra il campo" : "Testo della domanda"}<input type="text" data-f="etichetta" maxlength="${contatto ? 120 : 200}" value="${esc(c.etichetta)}"></label>
            ${contatto ? "" : `<label>Tipo di risposta<select data-f="tipo">${opzioni(R.tipi_domanda, c.tipo)}</select></label>`}
            <label>Aiuto sotto la scritta (facoltativo)<input type="text" data-f="aiuto" maxlength="200" value="${esc(c.aiuto)}"></label>
            ${scelte ? `<label class="tutta">Risposte possibili, una per riga<textarea data-f="opzioni" rows="4">${esc((c.opzioni || []).join("\n"))}</textarea></label>` : ""}</div>
          <label class="rc-spunta"><input type="checkbox" data-f="obbligatorio" ${c.obbligatorio || mail ? "checked" : ""} ${mail ? "disabled" : ""}> <span>Obbligatorio${mail ? " — la mail serve sempre: è con quella che si ritrova il contatto" : ""}</span></label></div>`;
      }).join("");
      const usati = M.campi.map(c => c.tipo);
      $("#rc_agg").innerHTML = R.tipi_contatto.filter(([v]) => !usati.includes(v)).map(([v, t]) => `<button class="b s" data-piu="${v}">+ ${esc(t)}</button>`).join("")
        + `<span class="spazio"></span><button class="b s p" id="rc_dom">+ Domanda</button>`;
      $$("#rc_campi .rc-campo").forEach(riga => {
        const i = +riga.dataset.i, c = M.campi[i];
        $$("[data-f]", riga).forEach(e => {
          const f = e.dataset.f;
          e.oninput = () => { c[f] = e.type === "checkbox" ? e.checked : f === "opzioni" ? e.value.split("\n").map(x => x.trim()).filter(Boolean) : e.value; cambiato(); };
          if (f === "tipo") e.onchange = () => { c.tipo = e.value; if (!c.opzioni || !c.opzioni.length) c.opzioni = ["Prima risposta", "Seconda risposta"]; cambiato(); campi(); };
        });
        const sposta = d => { M.campi.splice(i + d, 0, M.campi.splice(i, 1)[0]); cambiato(); campi(); const b = $(`#rc_campi [data-i="${i + d}"] [data-${d < 0 ? "su" : "giu"}]`); if (b && !b.disabled) b.focus(); };
        $("[data-su]", riga).onclick = () => sposta(-1); $("[data-giu]", riga).onclick = () => sposta(1);
        const via = $("[data-via]", riga); if (via) via.onclick = () => { M.campi.splice(i, 1); cambiato(); campi(); };
      });
      $$("[data-piu]", m).forEach(b => b.onclick = () => { M.campi.push({id: b.dataset.piu, tipo: b.dataset.piu, etichetta: nomiContatto[b.dataset.piu], obbligatorio: false, aiuto: "", opzioni: []}); cambiato(); campi(); });
      $("#rc_dom").onclick = () => { M.campi.push({id: "", tipo: "testo", etichetta: "", obbligatorio: false, aiuto: "", opzioni: []}); cambiato(); campi(); const e = $("#rc_campi .rc-campo:last-child [data-f=etichetta]"); if (e) e.focus(); };
    }

    $$("[data-k]", m).forEach(e => e.oninput = () => {
      const k = e.dataset.k; M[k] = e.type === "checkbox" ? e.checked : k === "massimo" ? (+e.value || 0) : e.value;
      if (k === "newsletter") $("#rc_news").hidden = !M.newsletter;
      if (k === "dopo") dopo();
      if (k === "consenso_testo") stato();
      cambiato(); });
    $$("[name=rc_colore]", m).forEach(e => e.onchange = () => { M.colore = e.value; cambiato(); });
    $("#rc_et").oninput = () => { M.etichette = $("#rc_et").value.split(",").map(x => x.trim()).filter(Boolean); sporco = true; };
    $("#rc_ind").onclick = async () => { if (!sporco || await conferma("Ci sono modifiche non salvate: uscire lo stesso?", "Esci senza salvare")) App.vai("raccolta"); };
    if (!nuovo) $("#rc_ris").onclick = () => App.vai("raccolta", id + "/risposte");

    async function salva() {
      $("#rc_err").textContent = "";
      const r = await api(nuovo ? "/api/raccolta" : "/api/raccolta/" + id, {json: M});
      if (r.errore) { $("#rc_err").textContent = r.errore; return null; }
      sporco = false; return r.modulo;
    }
    $("#rc_salva").onclick = async () => { const x = await salva(); if (!x) return; avviso("Modulo salvato"); if (nuovo) App.vai("raccolta", x.id); else { Object.assign(M, x); campi(); stato(); } };
    $("#rc_pub").onclick = async () => {
      const x = await salva(); if (!x) return;
      const verso = M.stato === "pubblicato" ? "bozza" : "pubblicato";
      if (verso === "pubblicato" && !await conferma("Pubblicare il modulo? Chiunque abbia il link potrà compilarlo. La sede risponde del testo del consenso e dell’uso dei dati raccolti.", "Pubblica", false)) { if (nuovo) App.vai("raccolta", x.id); return; }
      const r = await api(`/api/raccolta/${x.id}/stato`, {json: {stato: verso}});
      if (r.errore) { $("#rc_err").textContent = r.errore; if (nuovo) App.vai("raccolta", x.id); return; }
      avviso(verso === "pubblicato" ? "Modulo pubblicato" : "Modulo riportato in bozza: il link non funziona più");
      if (verso === "pubblicato") App.vai("raccolta", x.id + "/risposte"); else if (nuovo) App.vai("raccolta", x.id); else { Object.assign(M, r.modulo); stato(); }
    };
    campi(); stato(); dopo(); anteprima();
  }

  // ------------------------------------------------------------------ risposte, grafici, condivisione
  async function risultati(m, id) {
    let q = "";
    const d = await api(`/api/raccolta/${id}/risposte`);
    if (d.errore) { m.innerHTML = `<h1>Moduli online</h1><div class="avviso rosso">${esc(d.errore)}</div><button class="b" id="rc_ind">← Tutti i moduli</button>`; $("#rc_ind").onclick = () => App.vai("raccolta"); return; }
    const M = d.modulo, aperto = M.stato === "pubblicato";
    m.innerHTML = `<div class="barra" style="margin-bottom:6px"><button class="b s" id="rc_ind">← Tutti i moduli</button><span class="spazio"></span>${STATO(M)}<button class="b s" id="rc_mod">Modifica</button></div>
      <h1 style="overflow-wrap:anywhere">${esc(M.titolo)}</h1><p class="sotto">Le risposte arrivate, i numeri domanda per domanda e tutto quello che serve per far girare il modulo.</p>
      <div class="kpi"><div class="k"><span>Risposte</span><b>${d.totale}</b><small class="mut">${M.massimo ? "su " + M.massimo + " al massimo" : "in tutto"}</small></div>
        <div class="k bene"><span>Contatti nuovi</span><b>${d.nuovi}</b><small class="mut">persone che non c’erano</small></div>
        <div class="k"><span>Ultimi 7 giorni</span><b>${d.settimana}</b></div>
        ${M.newsletter ? `<div class="k"><span>Sì alle notizie via mail</span><b>${d.newsletter}</b></div>` : ""}</div>
      <div class="due"><div class="card"><h2>Fallo girare</h2>
          ${aperto ? "" : `<div class="avviso" style="margin-top:10px">Il modulo è in bozza: il link e il QR funzioneranno quando lo pubblichi.</div>`}
          <label class="c" style="margin-top:10px">Link della pagina<span class="rc-link" style="margin-top:4px"><input type="text" readonly id="rc_l" value="${esc(M.indirizzo)}" style="margin:0"><button class="b" id="rc_lc">Copia</button></span></label>
          <div class="rc-qr"><img src="/api/raccolta/${M.id}/qr.svg" alt="Codice QR che porta al modulo" width="148" height="148">
            <div style="flex:1;min-width:170px"><b>QR da stampare</b><p class="rc-aiuto" style="margin:2px 0 10px">In bacheca, su un volantino, sullo schermo in assemblea: si inquadra con il telefono.</p>
              <a class="b s" href="/api/raccolta/${M.id}/qr.svg?scarica=1" download>Scarica il QR</a>${aperto ? ` <a class="b s" href="${esc(M.indirizzo)}" target="_blank" rel="noopener">Apri la pagina</a>` : ""}</div></div>
          <label class="c" style="margin-top:14px">Testo pronto per WhatsApp<textarea readonly id="rc_tp" rows="4">${esc(d.testo_pronto)}</textarea></label>
          <div class="barra" style="margin:8px 0 0"><button class="b s" id="rc_tc">Copia il testo</button></div></div>
        <div class="card"><h2>Domanda per domanda</h2>
          ${d.grafici.length ? d.grafici.map(gq => `<div style="margin-top:14px"><b style="overflow-wrap:anywhere">${esc(gq.etichetta)}</b> <small class="mut">· ${piu(gq.risposte, "risposta", "risposte")}</small>
            ${gq.tipo === "numero" ? `<p style="margin:6px 0 0">Media <b>${esc(gq.media)}</b> · da ${esc(gq.minimo)} a ${esc(gq.massimo)}</p>`
              : gq.voci.map(v => `<div class="rc-voce"><span>${esc(v.nome)}</span><b>${v.n} <small class="mut">· ${v.pct}%</small></b><div class="prog" role="img" aria-label="${esc(v.nome)}: ${v.pct} per cento"><i style="width:${v.pct}%"></i></div></div>`).join("")}</div>`).join("")
            : vuoto(d.totale ? "Niente da contare" : "Ancora nessuna risposta", "Qui compaiono i conti delle domande a scelta, sì/no e numeriche.")}</div></div>
      <div class="card" style="margin-top:14px"><div class="barra"><h2 style="flex:1;min-width:120px">Risposte</h2>
          <input type="search" id="rc_q" placeholder="Cerca nelle risposte…" aria-label="Cerca nelle risposte" style="flex:1;min-width:160px">
          <a class="b" href="/api/raccolta/${M.id}/esporta.csv" title="Un file che si apre con Excel">Esporta per Excel</a></div>
        <div id="rc_tab"></div></div>`;
    $("#rc_ind").onclick = () => App.vai("raccolta"); $("#rc_mod").onclick = () => App.vai("raccolta", id);
    $("#rc_lc").onclick = () => copia($("#rc_l").value, "Link"); $("#rc_tc").onclick = () => copia($("#rc_tp").value, "Testo");
    function tabella(x) {
      const t = $("#rc_tab"); if (!t) return;
      if (!x.risposte.length) { t.innerHTML = vuoto(x.totale ? "Nessuna risposta con queste parole" : "Ancora nessuna risposta", x.totale ? "Prova a cercare altro." : "Copia il link qui sopra e mandalo: le risposte compaiono qui."); return; }
      t.innerHTML = `<div class="tw"><table class="rc-t"><thead><tr><th scope="col">Quando</th><th scope="col">Chi</th>${x.colonne.map(c => `<th scope="col">${esc(c.etichetta.length > 34 ? c.etichetta.slice(0, 32) + "…" : c.etichetta)}</th>`).join("")}<th scope="col"><span class="mut" style="font-weight:400;text-transform:none">Azioni</span></th></tr></thead><tbody>
        ${x.risposte.map(r => `<tr><td class="q">${dataOra(r.quando)}</td><td>${r.contatto_id ? `<a href="#contatti/${r.contatto_id}">${esc(r.chi)}</a>` : esc(r.chi)}${r.nuovo ? " " + pill("nuovo", "verde") : ""}</td>
          ${x.colonne.map(c => `<td>${esc(r.valori[c.id] || "")}</td>`).join("")}<td><button class="b s r" data-rv="${r.id}" aria-label="Elimina la risposta di ${esc(r.chi)}">Elimina</button></td></tr>`).join("")}</tbody></table></div>
        ${x.trovate > x.risposte.length ? `<p class="mut" style="margin:10px 0 0">Ne vedi ${x.risposte.length} su ${x.trovate}: per averle tutte usa «Esporta per Excel».</p>` : ""}`;
      $$("[data-rv]", t).forEach(b => b.onclick = async () => {
        if (!await conferma("Eliminare questa risposta? Il contatto resta nell’elenco dei contatti.", "Elimina")) return;
        const r = await api("/api/raccolta/risposte/" + b.dataset.rv, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); risultati(m, id); });
    }
    tabella(d);
    $("#rc_q").oninput = ritarda(async () => { q = $("#rc_q").value; const x = await api(`/api/raccolta/${id}/risposte?q=${encodeURIComponent(q)}`); if (!x.errore && $("#rc_q") && $("#rc_q").value === q) tabella(x); }, 250);
  }

  App.registra("raccolta", {titolo: "Moduli online", gruppo: "Persone", ordine: 16, soloTeam: true,
    disegna(m, par) {
      const [id, cosa] = String(par || "").split("/");
      if (!id) return elenco(m);
      if (cosa === "risposte") return risultati(m, id);
      return editor(m, id);
    }});
})();
