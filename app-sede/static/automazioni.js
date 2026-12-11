// Automazioni: elenco, costruttore in parole semplici, ricette pronte, prova a mano, ultime esecuzioni.
// Inneschi e azioni arrivano da /api/automazioni/catalogo: qui non c'è scritto il nome di nessuno.
"use strict";
(() => {
  const {$, $$, esc, api, dataOra, avviso, dialogo, chiudi, conferma, pill, vuoto} = App;
  let cat = {inneschi: [], azioni: []}, stato = {automazioni: [], log: [], ricette: []}, radice = null;

  const innesco = n => cat.inneschi.find(i => i.nome === n);
  const azione = n => cat.azioni.find(a => a.nome === n);
  // Le scelte di un parametro arrivano come coppie [valore, etichetta], ma si accettano anche testi semplici e oggetti.
  const scelte = p => (p.scelte || []).map(s => Array.isArray(s) ? [String(s[0]), String(s[1] ?? s[0])]
    : s && typeof s === "object" ? [String(s.valore ?? s.id ?? ""), String(s.etichetta ?? s.nome ?? s.valore ?? "")] : [String(s), String(s)]);
  const nomeCampo = c => c.replace(/_id$/, "").replace(/_/g, " ");
  const breve = (t, n = 60) => { t = String(t ?? ""); return t.length > n ? t.slice(0, n - 1) + "…" : t; };

  function frase(a) {
    const i = innesco(a.innesco), cond = Object.entries(a.condizione || {}).filter(([, v]) => v !== "" && v != null);
    return `<b>Quando</b> ${esc(i ? i.etichetta.toLowerCase() : "«" + a.innesco + "» (non più disponibile)")}` +
      (cond.length ? ` <span class="mut">solo se</span> ${cond.map(([k, v]) => `${esc(nomeCampo(k))} = «${esc(v)}»`).join(" e ")}` : "") +
      ` <b>→</b> ${(a.azioni || []).map((p, n) => { const z = azione(p.azione); return `${n + 1}. ${esc(z ? z.etichetta : p.azione)}`; }).join(" · ")}`;
  }

  function disegna() {
    const m = radice, aa = stato.automazioni, accese = aa.filter(a => a.attiva).length;
    App.conto("automazioni", 0);
    m.innerHTML = `<h1>Automazioni</h1>
      <p class="sotto">Le cose ripetitive le fa la piattaforma: quando succede qualcosa (un socio si registra, qualcuno finisce un corso…), partono da sole le azioni che decidi tu.</p>
      <div class="barra"><button class="b p" id="au_nuova">Nuova automazione</button><span class="spazio"></span>
        <span class="mut">${aa.length ? `${accese} ${accese === 1 ? "accesa" : "accese"} su ${aa.length}` : ""}</span></div>
      <div id="au_elenco">${aa.length ? aa.map(a => `<div class="card" data-a="${a.id}">
          <div class="barra" style="margin:0 0 6px"><h3 class="cresce" style="flex:1;min-width:0;overflow-wrap:anywhere">${esc(a.nome)}</h3>
            ${a.problema ? pill("da completare", "oro") : ""}
            <button class="b s ${a.attiva ? "on" : ""}" role="switch" aria-checked="${a.attiva}" data-int="${a.id}" aria-label="${a.attiva ? "Accesa: premi per spegnere" : "Spenta: premi per accendere"}">${a.attiva ? "● Accesa" : "○ Spenta"}</button></div>
          <p style="margin:0 0 8px;overflow-wrap:anywhere">${frase(a)}</p>
          ${a.problema ? `<div class="avviso" style="margin-bottom:8px">${esc(a.problema)}</div>` : ""}
          <p class="mut" style="margin:0 0 10px;font-size:13.5px;overflow-wrap:anywhere">${a.eseguite ? `Partita ${a.eseguite} ${a.eseguite === 1 ? "volta" : "volte"} · ultima: ${esc(dataOra(a.ultimo_quando))}${a.ultimo_esito ? " — " + esc(breve(a.ultimo_esito, 160)) : ""}` : "Non è ancora mai partita."}</p>
          <div class="barra" style="margin:0"><button class="b s" data-prova="${a.id}">Prova</button><button class="b s" data-mod="${a.id}">Modifica</button>
            <button class="b s" data-dup="${a.id}">Duplica</button><span class="spazio"></span><button class="b s r" data-del="${a.id}">Elimina</button></div>
        </div>`).join("") : `<div class="card">${vuoto("Ancora nessuna automazione", stato.ricette.length ? "Comincia da una delle ricette pronte qui sotto: si aggiunge con un clic e poi la adatti." : "Premi «Nuova automazione» e scegli che cosa la fa partire e che cosa deve fare.")}</div>`}</div>
      ${stato.ricette.length ? `<h2 style="margin:26px 0 4px">Ricette pronte</h2><p class="sotto">Automazioni già scritte. Si aggiungono spente: le guardi, le adatti e le accendi tu.</p>
        <div class="griglia">${stato.ricette.map(r => `<div class="card"><h3>${esc(r.titolo)}</h3><p class="mut" style="margin:4px 0 8px;font-size:13.5px">${esc(r.descrizione)}</p>
          <p style="margin:0 0 12px;font-size:13.5px"><b>Quando</b> ${esc(r.quando.toLowerCase())} <b>→</b> ${r.passi.map(esc).join(" · ")}</p>
          <button class="b s" data-ric="${esc(r.chiave)}">Aggiungi</button></div>`).join("")}</div>` : ""}
      <h2 style="margin:26px 0 4px">Ultime esecuzioni</h2><p class="sotto">Che cosa hanno fatto le automazioni, da sole o provate a mano.</p>
      <div class="card">${stato.log.length ? `<div class="tw"><table><tr><th>Quando</th><th>Automazione</th><th>Come</th><th>Contatto</th><th>Esito</th></tr>
        ${stato.log.map(l => `<tr><td style="white-space:nowrap">${esc(dataOra(l.quando))}</td><td>${esc(l.nome)}</td>
          <td>${l.modo === "a mano" ? pill("a mano", "blu") : pill("da sola", "verde")}</td><td>${esc(l.contatto || "—")}</td>
          <td style="min-width:220px">${(l.esiti || []).map(e => `<div>${e.ok ? "" : pill("errore", "rosso") + " "}${e.etichetta ? `<span class="mut">${esc(e.etichetta)}:</span> ` : ""}${esc(e.esito)}</div>`).join("")}
            ${l.saltate ? `<small>Prima di questa ne sono partite altre ${l.saltate}, senza dettaglio.</small>` : ""}</td></tr>`).join("")}</table></div>`
        : vuoto("Ancora nessuna esecuzione", "Quando un'automazione parte, qui trovi che cosa ha fatto. Puoi anche provarne una a mano con «Prova».")}</div>`;

    $("#au_nuova").onclick = () => costruttore(null);
    $$("[data-int]", m).forEach(b => b.onclick = async () => {
      const a = aa.find(x => x.id === +b.dataset.int); b.disabled = true;
      const r = await api("/api/automazioni/" + a.id, {json: {attiva: !a.attiva}});
      if (r.errore) { b.disabled = false; return avviso(r.errore, "rosso"); }
      stato = r; disegna(); avviso(a.attiva ? "Automazione spenta" : "Automazione accesa");
    });
    $$("[data-mod]", m).forEach(b => b.onclick = () => costruttore(aa.find(x => x.id === +b.dataset.mod)));
    $$("[data-prova]", m).forEach(b => b.onclick = () => prova(aa.find(x => x.id === +b.dataset.prova)));
    $$("[data-dup]", m).forEach(b => b.onclick = async () => {
      const r = await api(`/api/automazioni/${b.dataset.dup}/duplica`, {method: "POST"});
      if (r.errore) return avviso(r.errore, "rosso");
      stato = r; disegna(); avviso("Copia creata, spenta"); costruttore(stato.automazioni.find(x => x.id === r.id));
    });
    $$("[data-del]", m).forEach(b => b.onclick = async () => {
      const a = aa.find(x => x.id === +b.dataset.del);
      if (!await conferma(`Eliminare l'automazione «${a.nome}»? Non partirà più. Le esecuzioni passate restano nell'elenco qui sotto.`, "Elimina")) return;
      const r = await api("/api/automazioni/" + a.id, {method: "DELETE"});
      if (r.errore) return avviso(r.errore, "rosso");
      stato = r; disegna(); avviso("Automazione eliminata");
    });
    $$("[data-ric]", m).forEach(b => b.onclick = async () => {
      b.disabled = true;
      const r = await api("/api/automazioni/ricette/" + encodeURIComponent(b.dataset.ric), {method: "POST"});
      if (r.errore) { b.disabled = false; return avviso(r.errore, "rosso"); }
      stato = r; disegna(); avviso("Ricetta aggiunta, spenta: controllala e accendila"); costruttore(stato.automazioni.find(x => x.id === r.id));
    });
  }

  // ---------------------------------------------------------------- costruttore
  function campoParametro(p, v, n) {
    const id = `au_p_${n}_${p.nome}`, et = esc(p.etichetta || p.nome);
    if (p.tipo === "scelta") {
      const ss = scelte(p), c = ss.some(s => s[0] === String(v ?? ""));
      return `<label>${et}<select data-par="${esc(p.nome)}" id="${id}">${ss.some(s => s[0] === "") ? "" : `<option value="">${ss.length ? "Scegli…" : "Nessuna scelta disponibile"}</option>`}
        ${v && !c ? `<option value="${esc(v)}" selected>${esc(v)} (non più in elenco)</option>` : ""}
        ${ss.map(s => `<option value="${esc(s[0])}" ${s[0] === String(v ?? "") ? "selected" : ""}>${esc(s[1])}</option>`).join("")}</select>
        ${ss.length ? "" : `<small>L'elenco è vuoto: probabilmente il servizio non è ancora collegato (vedi «Integrazioni»).</small>`}</label>`;
    }
    if (p.tipo === "lungo") return `<label class="tutta">${et}<textarea data-par="${esc(p.nome)}" id="${id}" rows="5">${esc(v ?? "")}</textarea></label>`;
    return `<label>${et}<input type="text" data-par="${esc(p.nome)}" id="${id}" value="${esc(v ?? "")}"></label>`;
  }

  function costruttore(orig) {
    const b = orig ? JSON.parse(JSON.stringify(orig)) : {nome: "", innesco: "", condizione: {}, azioni: [{azione: "", parametri: {}}], attiva: true};
    const d = dialogo(`<div class="barra"><h2 class="cresce" style="flex:1">${orig ? "Modifica l'automazione" : "Nuova automazione"}</h2><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <label class="c">Nome (per riconoscerla nell'elenco)<input type="text" id="au_nome" maxlength="80" value="${esc(b.nome)}" placeholder="Es. Benvenuto ai nuovi soci"></label>
      <h3 style="margin:18px 0 6px">Quando succede…</h3>
      <select id="au_inn" style="width:100%" aria-label="Che cosa fa partire l'automazione"><option value="">Scegli che cosa la fa partire…</option>
        ${b.innesco && !innesco(b.innesco) ? `<option value="${esc(b.innesco)}" selected>${esc(b.innesco)} (non più disponibile)</option>` : ""}
        ${cat.inneschi.map(i => `<option value="${esc(i.nome)}" ${i.nome === b.innesco ? "selected" : ""}>${esc(i.etichetta)}</option>`).join("")}</select>
      <div id="au_cond"></div>
      <h3 style="margin:18px 0 6px">…allora fai, in quest'ordine:</h3>
      <div id="au_passi"></div>
      <button class="b s" id="au_piu" style="margin-top:8px">+ Aggiungi un'azione</button>
      <div class="err" id="au_err" role="alert" style="margin-top:12px"></div>
      <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="au_salva">${orig ? "Salva" : "Crea l'automazione"}</button></div>`, {largo: true});

    const raccogli = () => {
      b.nome = $("#au_nome", d).value; b.innesco = $("#au_inn", d).value;
      $$("[data-cond]", d).forEach(i => b.condizione[i.dataset.cond] = i.value);
      $$("[data-passo]", d).forEach(c => { const p = b.azioni[+c.dataset.passo]; if (!p) return; p.parametri = p.parametri || {}; $$("[data-par]", c).forEach(i => p.parametri[i.dataset.par] = i.value); });
    };
    const condizioni = () => {
      const i = innesco(b.innesco), campi = i ? i.campi : [];
      $("#au_cond", d).innerHTML = campi.length ? `<p class="mut" style="margin:10px 0 6px;font-size:13.5px">Solo se… <small>(lascia vuoto per farla partire sempre)</small></p>
        <div class="campi">${campi.map(c => `<label>${esc(nomeCampo(c))} uguale a<input type="text" data-cond="${esc(c)}" value="${esc(b.condizione[c] ?? "")}" placeholder="qualunque"></label>`).join("")}</div>` : "";
    };
    const passi = () => {
      $("#au_passi", d).innerHTML = b.azioni.map((p, n) => { const z = azione(p.azione);
        return `<div class="card" data-passo="${n}" style="padding:12px"><div class="barra" style="margin:0 0 8px">
          <span class="avatar" style="width:28px;height:28px" aria-hidden="true">${n + 1}</span>
          <select data-az="${n}" style="flex:1;min-width:150px" aria-label="Azione ${n + 1}"><option value="">Scegli che cosa fare…</option>
            ${p.azione && !z ? `<option value="${esc(p.azione)}" selected>${esc(p.azione)} (non più disponibile)</option>` : ""}
            ${cat.azioni.map(a => `<option value="${esc(a.nome)}" ${a.nome === p.azione ? "selected" : ""}>${esc(a.etichetta)}</option>`).join("")}</select>
          <button class="b s" data-su="${n}" ${n === 0 ? "disabled" : ""} aria-label="Sposta su">↑</button><button class="b s" data-giu="${n}" ${n === b.azioni.length - 1 ? "disabled" : ""} aria-label="Sposta giù">↓</button>
          <button class="b s r" data-via="${n}" aria-label="Togli questa azione">✕</button></div>
          ${z && z.parametri.length ? `<div class="campi">${z.parametri.map(q => campoParametro(q, (p.parametri || {})[q.nome], n)).join("")}</div>` : z ? `<small>Questa azione non ha niente da impostare.</small>` : ""}</div>`; }).join("");
      $$("[data-az]", d).forEach(s => s.onchange = () => { raccogli(); const p = b.azioni[+s.dataset.az]; p.azione = s.value; p.parametri = {}; passi(); });
      const sposta = (n, k) => { raccogli(); [b.azioni[n], b.azioni[n + k]] = [b.azioni[n + k], b.azioni[n]]; passi(); };
      $$("[data-su]", d).forEach(x => x.onclick = () => sposta(+x.dataset.su, -1));
      $$("[data-giu]", d).forEach(x => x.onclick = () => sposta(+x.dataset.giu, 1));
      $$("[data-via]", d).forEach(x => x.onclick = () => { raccogli(); b.azioni.splice(+x.dataset.via, 1); if (!b.azioni.length) b.azioni.push({azione: "", parametri: {}}); passi(); });
    };
    condizioni(); passi();
    d.oninput = d.onchange = () => { const e = $("#au_err", d); if (e) e.textContent = ""; };
    $("#au_inn", d).onchange = () => { raccogli(); b.condizione = {}; condizioni(); };
    $("#au_piu", d).onclick = () => { raccogli(); if (b.azioni.length >= 10) return avviso("Al massimo 10 azioni per automazione", "rosso"); b.azioni.push({azione: "", parametri: {}}); passi(); };
    $("#au_salva", d).onclick = async () => {
      raccogli(); const err = $("#au_err", d), tasto = $("#au_salva", d);
      const corpo = {nome: b.nome, innesco: b.innesco, condizione: b.condizione, azioni: b.azioni.filter(p => p.azione)};
      if (!orig) corpo.attiva = true;
      tasto.disabled = true;
      const r = await api(orig ? "/api/automazioni/" + orig.id : "/api/automazioni", {json: corpo});
      tasto.disabled = false;
      if (r.errore) { err.textContent = r.errore; return; }
      stato = r; chiudi(); disegna();
      avviso(orig ? (orig.attiva ? "Automazione salvata" : "Salvata. È spenta: accendila quando sei pronto") : "Automazione creata e accesa");
    };
  }

  // ---------------------------------------------------------------- prova a mano
  function prova(a) {
    const i = innesco(a.innesco), campi = i ? i.campi : [];
    let scelto = null, tempo = null;
    const d = dialogo(`<div class="barra"><h2 class="cresce" style="flex:1">Prova «${esc(a.nome)}»</h2><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p class="sotto" style="margin-bottom:10px">${frase(a)}</p>
      <div class="avviso">Le azioni vengono eseguite <b>davvero</b> sul contatto che scegli (etichette, mail, iscrizioni a liste…). Usa un contatto di prova, o il tuo.</div>
      <label class="c">Su quale contatto? Cerca per nome, cognome o mail<input type="search" id="au_q" placeholder="Es. Rossi" autocomplete="off"></label>
      <div id="au_ris" class="lista" style="margin-top:4px"></div>
      ${campi.length ? `<p class="mut" style="margin:12px 0 6px;font-size:13.5px">Dati dell'evento da simulare <small>(facoltativi)</small></p>
        <div class="campi">${campi.map(c => `<label>${esc(nomeCampo(c))}<input type="text" data-dato="${esc(c)}" value="${esc((a.condizione || {})[c] ?? "")}"></label>`).join("")}</div>` : ""}
      <div class="err" id="au_perr" role="alert" style="margin-top:10px"></div>
      <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Chiudi</button><button class="b p" id="au_vai" disabled>Esegui ora</button></div>
      <div id="au_esito"></div>`);
    const mostra = cc => {
      $("#au_ris", d).innerHTML = scelto ? `<div><span class="avatar" aria-hidden="true">${esc(App.iniziali(scelto.nome + " " + scelto.cognome))}</span><span class="cresce"><b>${esc(scelto.nome)} ${esc(scelto.cognome)}</b><br><small>${esc(scelto.email || "senza mail")}</small></span><button class="b s" id="au_cambia">Cambia</button></div>`
        : cc === null ? "" : cc.length ? cc.map(c => `<button class="b g" style="width:100%;justify-content:flex-start;text-align:left;white-space:normal" data-c="${c.id}"><span class="cresce"><b>${esc(c.nome)} ${esc(c.cognome)}</b> <small>${esc(c.email || "senza mail")}</small></span></button>`).join("")
        : `<small style="padding:8px 4px">Nessun contatto con questo nome. Controlla come è scritto, o aggiungilo dai Contatti.</small>`;
      $("#au_vai", d).disabled = !scelto;
      if (scelto) $("#au_cambia", d).onclick = () => { scelto = null; mostra(null); $("#au_q", d).focus(); };
      else $$("[data-c]", d).forEach(x => x.onclick = () => { scelto = cc.find(c => c.id === +x.dataset.c); mostra(null); });
    };
    $("#au_q", d).oninput = e => { clearTimeout(tempo); const q = e.target.value.trim(); if (scelto) return;
      if (q.length < 2) return mostra(null);
      tempo = setTimeout(async () => { const r = await api("/api/automazioni/contatti?q=" + encodeURIComponent(q)); if (!scelto && $("#au_q", d)?.value.trim() === q) mostra(r.contatti || []); }, 220); };
    $("#au_vai", d).onclick = async () => {
      const dati = {}; $$("[data-dato]", d).forEach(x => dati[x.dataset.dato] = x.value);
      const tasto = $("#au_vai", d); tasto.disabled = true; tasto.textContent = "Eseguo…"; $("#au_perr", d).textContent = "";
      const r = await api(`/api/automazioni/${a.id}/prova`, {json: {contatto_id: scelto.id, dati}});
      tasto.disabled = false; tasto.textContent = "Esegui di nuovo";
      if (r.errore) { $("#au_perr", d).textContent = r.errore; return; }
      $("#au_esito", d).innerHTML = `<h3 style="margin:16px 0 6px">Ecco che cosa è successo con ${esc(r.contatto)}</h3>
        ${r.scatterebbe ? "" : `<div class="avviso">Con questi dati dell'evento l'automazione <b>non</b> sarebbe partita da sola (la condizione non è soddisfatta): le azioni le ho eseguite lo stesso, perché è una prova.</div>`}
        <div class="lista">${r.esiti.map((e, n) => `<div><span class="avatar" style="width:28px;height:28px" aria-hidden="true">${n + 1}</span><span class="cresce"><b>${esc(e.etichetta)}</b><br><span class="${e.ok ? "" : "err"}">${esc(e.esito)}</span></span>${e.ok ? pill("fatto", "verde") : pill("errore", "rosso")}</div>`).join("")}</div>`;
      stato = {automazioni: r.automazioni, log: r.log, ricette: r.ricette}; disegna();
    };
  }

  App.registra("automazioni", {titolo: "Automazioni", gruppo: "Strumenti", ordine: 80, soloTeam: true,
    async disegna(m) {
      radice = m;
      const [c, s] = await Promise.all([api("/api/automazioni/catalogo"), api("/api/automazioni")]);
      if (c.errore || s.errore) { m.innerHTML = `<h1>Automazioni</h1><div class="avviso rosso">${esc(c.errore || s.errore)}</div>`; return; }
      cat = c; stato = s; disegna();
    }});
})();
