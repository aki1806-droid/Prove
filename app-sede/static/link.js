// Link e QR — link tracciati con indirizzo breve, codici QR da stampare, conteggio dei clic. Solo per il team.
"use strict";
(() => {
  const {$, $$, esc, api, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.icone.link = "M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1";

  const stile = document.createElement("style");
  stile.id = "lk_css";
  stile.textContent = `
    .lk-c{display:flex;flex-direction:column;gap:8px}
    .lk-c h3,.lk-d{overflow-wrap:anywhere;min-width:0}
    .lk-d{font-size:13px;color:var(--mut)}
    .lk-ind{display:flex;gap:8px}.lk-ind input{flex:1;min-width:0}
    .lk-n{display:flex;gap:16px;flex-wrap:wrap;font-size:13px;color:var(--mut)}.lk-n b{font-size:20px;color:var(--ink);font-variant-numeric:tabular-nums;margin-right:4px}
    .lk-c .barra{margin:auto 0 0;padding-top:4px}
    .lk-g{display:flex;align-items:flex-end;gap:2px;height:120px;margin:12px 0 4px;border-bottom:1px solid var(--bordo)}
    .lk-g i{flex:1;min-width:0;background:var(--verde);border-radius:3px 3px 0 0;min-height:1px}
    .lk-g i.z{background:var(--grigio2)}
    .lk-gd{display:flex;justify-content:space-between;font-size:12px;color:var(--mut)}
    .lk-qr{display:flex;gap:16px;align-items:center;flex-wrap:wrap}
    .lk-qr img,.lk-q img{width:148px;height:148px;border:1px solid var(--bordo);border-radius:12px;background:#fff;padding:4px;flex:none}
    .lk-q{display:flex;flex-direction:column;gap:8px;align-items:flex-start}
    .lk-q pre{margin:0;font:inherit;font-size:13px;color:var(--mut);white-space:pre-wrap;overflow-wrap:anywhere;max-height:66px;overflow:hidden;width:100%}
    .lk-v{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:2px 10px;align-items:center;margin:9px 0}.lk-v .prog{grid-column:1/-1}
    .lk-r{display:flex;flex-direction:column;gap:6px;margin-top:8px}.lk-r button{text-align:left;white-space:normal;overflow-wrap:anywhere;min-width:0}
  `;
  document.head.append(stile);

  const STATI = {attivo: ["Attivo", "verde"], spento: ["Disattivato", "rosso"], scaduto: ["Scaduto", "oro"]};
  const opzioni = (voci, scelto) => voci.map(([v, t]) => `<option value="${esc(v)}" ${String(v) === String(scelto ?? "") ? "selected" : ""}>${esc(t)}</option>`).join("");
  const cartelleOpz = (cc, scelto) => opzioni([["", "Nessuna cartella"], ...cc.map(c => [c.id, c.nome])], scelto);
  async function copia(t, cosa) { try { await navigator.clipboard.writeText(t); avviso(cosa + " copiato"); } catch (e) { avviso("Non riesco a copiare da solo: seleziona il testo e copialo a mano.", "rosso"); } }
  const ritarda = (f, ms = 300) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => f(...a), ms); }; };
  let scheda = "link", cartella = "";

  // ------------------------------------------------------------------ finestre
  function finestraLink(d, l, fatto) {
    const f = dialogo(`<h2>${l ? "Modifica il link" : "Nuovo link tracciato"}</h2>
      <div class="campi" style="margin-top:12px">
        <label class="tutta">Nome (lo vedi solo tu)<input type="text" name="nome" maxlength="120" value="${esc(l?.nome || "")}" placeholder="Esempio: Iscrizione assemblea di maggio"></label>
        <label class="tutta">Dove deve portare<input type="url" name="destinazione" maxlength="2000" value="${esc(l?.destinazione || "")}" placeholder="https://…"></label>
        <label>Codice breve (facoltativo)<input type="text" name="codice" maxlength="40" value="${esc(l?.codice || "")}" placeholder="lo scelgo io"></label>
        <label>Scade il (facoltativo)<input type="date" name="scadenza" value="${esc(l?.scadenza || "")}"></label>
        <label class="tutta">Cartella<select name="cartella_id">${cartelleOpz(d.cartelle, l?.cartella_id)}</select></label>
      </div>
      <p class="mut" style="font-size:13px;margin:10px 0 0">L’indirizzo sarà ${esc(d.base)}/l/<b>codice</b>. ${l ? "Se cambi il codice, i link già mandati e i QR già stampati smettono di funzionare." : "Solo lettere minuscole, numeri e trattini."}</p>
      <div class="barra" style="margin:14px 0 0"><span id="lk_err" class="err" style="flex:1"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="lk_ok">Salva</button></div>`);
    $("#lk_ok", f).onclick = async () => {
      const r = await api("/api/link" + (l ? "/" + l.id : ""), {json: modulo(f)});
      if (r.errore) { $("#lk_err", f).textContent = r.errore; return; }
      chiudi(); avviso(l ? "Link salvato" : "Link creato"); fatto(r);
    };
  }

  function finestraQr(d, q, fatto) {
    const f = dialogo(`<h2>${q ? "Modifica il codice QR" : "Nuovo codice QR"}</h2>
      <p class="sotto" style="margin-bottom:0">Un QR libero contiene quello che scrivi qui: un indirizzo o un testo. Non conta i clic: per contarli fai un link tracciato e usa il suo QR.</p>
      <div class="campi" style="margin-top:12px">
        <label class="tutta">Nome<input type="text" name="nome" maxlength="120" value="${esc(q?.nome || "")}" placeholder="Esempio: Wi-Fi della sala riunioni"></label>
        <label class="tutta">Contenuto (indirizzo o testo, al massimo 600 caratteri)<textarea name="contenuto" rows="4" maxlength="600">${esc(q?.contenuto || "")}</textarea></label>
        <label class="tutta">Cartella<select name="cartella_id">${cartelleOpz(d.cartelle, q?.cartella_id)}</select></label>
      </div>
      <div class="barra" style="margin:14px 0 0"><span id="lk_err" class="err" style="flex:1"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="lk_ok">Salva</button></div>`);
    $("#lk_ok", f).onclick = async () => {
      const r = await api("/api/link/qr" + (q ? "/" + q.id : ""), {json: modulo(f)});
      if (r.errore) { $("#lk_err", f).textContent = r.errore; return; }
      chiudi(); avviso(q ? "Codice QR salvato" : "Codice QR creato"); fatto(r);
    };
  }

  function finestraCartelle(d, fatto) {
    let ultimo = d;
    const f = dialogo(`<h2>Cartelle</h2><p class="sotto" style="margin-bottom:0">Servono a tenere in ordine link e codici QR. Se togli una cartella, quello che conteneva resta.</p>
      <div class="lista" id="lk_cl" style="margin-top:8px"></div>
      <div class="barra" style="margin:12px 0 0"><input type="text" id="lk_cn" maxlength="60" placeholder="Nome della nuova cartella" style="flex:1;min-width:0"><button class="b p" id="lk_ca">Aggiungi</button></div>
      <div class="barra" style="margin:10px 0 0"><span id="lk_err" class="err" style="flex:1"></span><button class="b" id="lk_cf">Chiudi</button></div>`);
    const disegna = () => {
      $("#lk_cl", f).innerHTML = ultimo.cartelle.length ? ultimo.cartelle.map(c => `<div><span class="cresce">${esc(c.nome)}</span><button class="b s r" data-via="${c.id}">Togli</button></div>`).join("") : `<div class="mut">Ancora nessuna cartella.</div>`;
      $$("[data-via]", f).forEach(b => b.onclick = async () => { const r = await api("/api/link/cartelle/" + b.dataset.via, {method: "DELETE"}); if (r.errore) { $("#lk_err", f).textContent = r.errore; return; } ultimo = r; disegna(); });
    };
    $("#lk_ca", f).onclick = async () => {
      const r = await api("/api/link/cartelle", {json: {nome: $("#lk_cn", f).value}});
      if (r.errore) { $("#lk_err", f).textContent = r.errore; return; }
      $("#lk_err", f).textContent = ""; $("#lk_cn", f).value = ""; ultimo = r; disegna();
    };
    $("#lk_cf", f).onclick = () => { chiudi(); fatto(ultimo); };
    disegna();
  }

  // ------------------------------------------------------------------ elenco
  async function elenco(m) {
    let d = await api("/api/link");
    if (d.errore) { m.innerHTML = `<h1>Link e QR</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const mostra = () => {
      if (cartella && !d.cartelle.some(c => String(c.id) === cartella)) cartella = "";
      const nella = x => !cartella || String(x.cartella_id || "") === cartella;
      const ll = d.link.filter(nella), qq = d.qr.filter(nella), nomeC = id => (d.cartelle.find(c => c.id === id) || {}).nome;
      m.innerHTML = `<div class="barra" style="margin-bottom:0"><h1 style="flex:1;min-width:160px">Link e QR</h1><button class="b" id="lk_cart">Cartelle</button><button class="b" id="lk_nq">+ Nuovo QR</button><button class="b p" id="lk_nuovo">+ Nuovo link</button></div>
        <p class="sotto">Link brevi che contano i clic e codici QR da stampare: per sapere quante persone aprono quello che mandi o appendi in bacheca.</p>
        <div class="schede"><button data-s="link" class="${scheda === "link" ? "on" : ""}">Link tracciati (${d.link.length})</button><button data-s="qr" class="${scheda === "qr" ? "on" : ""}">Codici QR liberi (${d.qr.length})</button></div>
        ${d.cartelle.length ? `<div class="barra"><label class="mut" for="lk_fc" style="font-size:13px">Cartella</label><select id="lk_fc">${opzioni([["", "Tutte"], ...d.cartelle.map(c => [c.id, c.nome])], cartella)}</select></div>` : ""}
        ${scheda === "link" ? (ll.length ? `<div class="griglia">${ll.map(l => `<div class="card lk-c">
            <div class="barra" style="margin:0"><h3 style="flex:1">${esc(l.nome)}</h3>${pill(...STATI[l.stato])}</div>
            <div class="lk-ind"><input type="text" readonly value="${esc(l.indirizzo)}" aria-label="Indirizzo breve"><button class="b s" data-copia="${esc(l.indirizzo)}">Copia</button></div>
            <div class="lk-d">Porta a: ${esc(l.destinazione.length > 90 ? l.destinazione.slice(0, 90) + "…" : l.destinazione)}${l.cartella_id && nomeC(l.cartella_id) ? " · cartella " + esc(nomeC(l.cartella_id)) : ""}${l.scadenza ? " · scade il " + data(l.scadenza) : ""}</div>
            <div class="lk-n"><span><b>${l.clic}</b>clic</span><span><b>${l.unici}</b>persone</span><span><b>${l.sette}</b>in 7 giorni</span></div>
            <div class="barra"><button class="b s p" data-apri="${l.id}">Analisi e QR</button><button class="b s" data-mod="${l.id}">Modifica</button><button class="b s" data-stato="${l.id}" data-v="${l.attivo ? 0 : 1}">${l.attivo ? "Disattiva" : "Riattiva"}</button></div>
          </div>`).join("")}</div>` : vuoto(d.link.length ? "Nessun link in questa cartella" : "Ancora nessun link", d.link.length ? "Scegli un’altra cartella o «Tutte»." : "Premi «+ Nuovo link», incolla l’indirizzo di arrivo e avrai un link breve da mandare e il suo codice QR da stampare."))
        : (qq.length ? `<div class="griglia">${qq.map(q => `<div class="card lk-q">
            <h3 style="overflow-wrap:anywhere">${esc(q.nome)}</h3>
            <img src="/api/link/qr/${q.id}/png?piccolo=1&v=${encodeURIComponent(q.contenuto.length + q.contenuto.slice(0, 12))}" alt="Codice QR: ${esc(q.nome)}" loading="lazy">
            <pre>${esc(q.contenuto)}</pre>
            <div class="barra" style="margin:0"><a class="b s p" href="/api/link/qr/${q.id}/png?scarica=1">Scarica PNG</a><button class="b s" data-qmod="${q.id}">Modifica</button><button class="b s r" data-qvia="${q.id}">Elimina</button></div>
          </div>`).join("")}</div>` : vuoto(d.qr.length ? "Nessun QR in questa cartella" : "Ancora nessun codice QR libero", d.qr.length ? "Scegli un’altra cartella o «Tutte»." : "Premi «+ Nuovo QR» e scrivi un indirizzo o un testo: avrai l’immagine da scaricare e stampare."))}`;
      const fatto = r => { d = r; mostra(); };
      $("#lk_nuovo").onclick = () => finestraLink(d, null, r => { scheda = "link"; fatto(r); });
      $("#lk_nq").onclick = () => finestraQr(d, null, r => { scheda = "qr"; fatto(r); });
      $("#lk_cart").onclick = () => finestraCartelle(d, fatto);
      $$("[data-s]", m).forEach(b => b.onclick = () => { scheda = b.dataset.s; mostra(); });
      if ($("#lk_fc")) $("#lk_fc").onchange = e => { cartella = e.target.value; mostra(); };
      $$("[data-copia]", m).forEach(b => b.onclick = () => copia(b.dataset.copia, "Link"));
      $$("[data-apri]", m).forEach(b => b.onclick = () => App.vai("link", b.dataset.apri));
      $$("[data-mod]", m).forEach(b => b.onclick = () => finestraLink(d, d.link.find(l => l.id === +b.dataset.mod), fatto));
      $$("[data-stato]", m).forEach(b => b.onclick = async () => {
        const r = await api(`/api/link/${b.dataset.stato}/stato`, {json: {attivo: b.dataset.v === "1"}});
        if (r.errore) return avviso(r.errore, "rosso");
        avviso(b.dataset.v === "1" ? "Link riattivato" : "Link disattivato: chi lo apre vede un avviso"); fatto(r);
      });
      $$("[data-qmod]", m).forEach(b => b.onclick = () => finestraQr(d, d.qr.find(q => q.id === +b.dataset.qmod), fatto));
      $$("[data-qvia]", m).forEach(b => b.onclick = async () => {
        if (!await conferma("Eliminare questo codice QR? Quelli già stampati continuano a funzionare: contengono il testo, non passano da qui.", "Elimina")) return;
        const r = await api("/api/link/qr/" + b.dataset.qvia, {method: "DELETE"});
        if (r.errore) return avviso(r.errore, "rosso");
        fatto(r);
      });
    };
    mostra();
  }

  // ------------------------------------------------------------------ un link: analisi, QR, link personale
  async function uno(m, id) {
    const d = await api("/api/link/" + encodeURIComponent(id));
    if (d.errore) { m.innerHTML = `<p><a href="#link">← Tutti i link</a></p><h1>Link e QR</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const l = d.link, a = d.analisi, max = Math.max(1, ...a.giorni.map(g => g.clic)), tot = Math.max(1, a.clic);
    m.innerHTML = `<p style="margin:0 0 8px"><a href="#link">← Tutti i link</a></p>
      <div class="barra" style="margin-bottom:0"><h1 style="flex:1;min-width:160px;overflow-wrap:anywhere">${esc(l.nome)}</h1>${pill(...STATI[l.stato])}</div>
      <p class="sotto">Quante volte è stato aperto, da chi (se il link era personale) e il codice QR da stampare.</p>
      ${l.stato === "scaduto" ? `<div class="avviso">Questo link è scaduto il ${data(l.scadenza)}: chi lo apre vede un avviso. Per riaprirlo cambia la data in «Modifica».</div>` : l.stato === "spento" ? `<div class="avviso">Questo link è disattivato: chi lo apre vede un avviso.</div>` : ""}
      <div class="card"><h2>Indirizzo</h2>
        <div class="lk-ind" style="margin-top:10px"><input type="text" readonly id="lk_ind" value="${esc(l.indirizzo)}" aria-label="Indirizzo breve"><button class="b" id="lk_cp">Copia</button></div>
        <p class="lk-d" style="margin:8px 0 0">Porta a: <a href="${esc(l.destinazione)}" target="_blank" rel="noopener noreferrer">${esc(l.destinazione)}</a>${l.scadenza ? " · scade il " + data(l.scadenza) : ""}</p>
        <p class="lk-d" style="margin:6px 0 0">Nelle mail scritte da «Messaggi» puoi mettere <b>${esc(d.segnaposto)}</b>: ogni persona riceve il suo link personale e il clic finisce nella sua cronologia.</p>
        <div class="barra" style="margin:12px 0 0"><button class="b" id="lk_mod">Modifica</button><button class="b" id="lk_st">${l.attivo ? "Disattiva" : "Riattiva"}</button><button class="b r" id="lk_via">Elimina</button></div>
      </div>
      <div class="kpi" style="margin-top:14px"><div class="k"><span>Clic in tutto</span><b>${a.clic}</b></div><div class="k"><span>Persone diverse</span><b>${a.unici}</b></div><div class="k"><span>Contatti riconosciuti</span><b>${a.persone}</b></div><div class="k"><span>Ultimi 7 giorni</span><b>${l.sette}</b></div></div>
      <div class="due">
        <div class="card"><h2>Clic per giorno</h2><p class="lk-d" style="margin:2px 0 0">Ultimi 30 giorni. Le «persone diverse» si contano giorno per giorno, senza salvare l’indirizzo di chi clicca.</p>
          <div class="lk-g" role="img" aria-label="Clic per giorno negli ultimi 30 giorni">${a.giorni.map(g => `<i class="${g.clic ? "" : "z"}" style="height:${g.clic ? Math.max(4, Math.round(g.clic / max * 100)) : 1}%" title="${data(g.giorno)}: ${g.clic} clic, ${g.unici} persone"></i>`).join("")}</div>
          <div class="lk-gd"><span>${data(a.giorni[0].giorno)}</span><span>oggi</span></div></div>
        <div class="card"><h2>Da dove</h2>${a.dispositivi.map(x => `<div class="lk-v"><span>${esc(x.nome)}</span><b>${x.clic}</b><div class="prog"><i style="width:${Math.round(x.clic / tot * 100)}%"></i></div></div>`).join("")}</div>
      </div>
      <div class="due" style="margin-top:14px">
        <div class="card"><h2>Codice QR</h2><div class="lk-qr" style="margin-top:10px"><img src="/api/link/${l.id}/qr.png?piccolo=1&v=${esc(l.codice)}" alt="Codice QR del link">
          <div style="flex:1;min-width:180px"><p class="lk-d" style="margin:0 0 10px">Chi lo inquadra passa dal link breve: anche questi clic vengono contati. L’immagine è grande, va bene per la stampa.</p><a class="b p" href="/api/link/${l.id}/qr.png?scarica=1">Scarica PNG</a></div></div></div>
        <div class="card"><h2>Link personale</h2><p class="lk-d" style="margin:2px 0 8px">Cerca un contatto: avrai un indirizzo solo suo. Se lo apre, lo vedi qui sotto e nella sua cronologia, e le automazioni possono partire.</p>
          <input type="search" id="lk_q" placeholder="Nome, cognome o mail" style="width:100%" aria-label="Cerca un contatto"><div class="lk-r" id="lk_ris"></div><div id="lk_pers"></div></div>
      </div>
      <div class="card" style="margin-top:14px"><div class="barra" style="margin-bottom:6px"><h2 style="flex:1">Ultimi clic</h2>${a.clic ? `<a class="b s" href="/api/link/${l.id}/clic.csv">Esporta CSV</a>` : ""}</div>
        ${a.ultimi.length ? `<div class="tw"><table><tr><th>Quando</th><th>Chi</th><th>Da dove</th></tr>${a.ultimi.map(u => `<tr><td style="white-space:nowrap">${dataOra(u.quando)}</td><td>${u.contatto_id ? `<a href="#contatti/${u.contatto_id}">${esc(u.contatto)}</a>` : `<span class="mut">non si sa</span>`}</td><td>${esc((a.dispositivi.find(x => x.id === u.dispositivo) || {}).nome || u.dispositivo)}</td></tr>`).join("")}</table></div>` : vuoto("Ancora nessun clic", "Manda il link o stampa il QR: i clic compaiono qui.")}</div>`;
    $("#lk_cp").onclick = () => copia(l.indirizzo, "Link");
    $("#lk_mod").onclick = () => finestraLink({cartelle: d.cartelle, base: l.indirizzo.split("/l/")[0]}, l, () => uno(m, id));
    $("#lk_st").onclick = async () => { const r = await api(`/api/link/${l.id}/stato`, {json: {attivo: !l.attivo}}); if (r.errore) return avviso(r.errore, "rosso"); uno(m, id); };
    $("#lk_via").onclick = async () => {
      if (!await conferma("Eliminare questo link? L’indirizzo breve e i QR già stampati smettono di funzionare e il conteggio dei clic va perso.", "Elimina")) return;
      const r = await api("/api/link/" + l.id, {method: "DELETE"});
      if (r.errore) return avviso(r.errore, "rosso");
      avviso("Link eliminato"); App.vai("link");
    };
    $("#lk_q").oninput = ritarda(async () => {
      const q = $("#lk_q").value.trim(), ris = $("#lk_ris");
      if (!ris) return;
      if (q.length < 2) { ris.innerHTML = ""; return; }
      const r = await api("/api/link/contatti?q=" + encodeURIComponent(q));
      ris.innerHTML = r.errore ? `<span class="err">${esc(r.errore)}</span>` : r.contatti.length ? r.contatti.map(c => `<button class="b s" data-c="${c.id}">${esc(c.nome)}${c.email ? ` <span class="mut">· ${esc(c.email)}</span>` : ""}</button>`).join("") : `<span class="mut">Nessun contatto con questo nome.</span>`;
      $$("[data-c]", ris).forEach(b => b.onclick = async () => {
        const p = await api(`/api/link/${l.id}/personale/${b.dataset.c}`);
        if (p.errore) return avviso(p.errore, "rosso");
        ris.innerHTML = "";
        $("#lk_pers").innerHTML = `<p class="lk-d" style="margin:10px 0 6px">Link solo per <b>${esc(p.contatto)}</b>:</p><div class="lk-ind"><input type="text" readonly value="${esc(p.indirizzo)}" aria-label="Link personale"><button class="b s" id="lk_pc">Copia</button></div>`;
        $("#lk_pc").onclick = () => copia(p.indirizzo, "Link personale");
      });
    });
  }

  App.registra("link", {titolo: "Link e QR", gruppo: "Contenuti", ordine: 74, soloTeam: true,
    disegna: (m, par) => par ? uno(m, par) : elenco(m)});
})();
