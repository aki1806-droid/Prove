// Pratiche — vertenze, ricorsi, conciliazioni e tesseramenti seguiti fase per fase. Solo per il team.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.icone.pratiche = "M3 8h18v11H3zM9 8V5h6v3M3 13h18";
  if (!io.team) return;

  const VAR = {blu: "--blu", verde: "--verde", oro: "--oro", rosso: "--rosso", grigio: "--mut"};
  const ESITI = {vinta: ["Vinta", "verde", "Vinte"], persa: ["Persa", "rosso", "Perse"], abbandonata: ["Abbandonata", "", "Abbandonate"]};
  const SCHEDE = [["", "Bacheca"], ["elenco", "Elenco"], ["previsioni", "Previsioni"], ["percorsi", "Percorsi"]];
  const soldi = c => { if (c == null) return ""; const n = Math.abs(c); return (c < 0 ? "-" : "") + String(Math.floor(n / 100)).replace(/\B(?=(\d{3})+(?!\d))/g, ".") + "," + String(n % 100).padStart(2, "0"); };
  const euro = c => c == null ? "" : soldi(c) + " €";
  const virgola = x => String(x).replace(".", ",");
  const peso = n => n > 1048576 ? virgola((n / 1048576).toFixed(1)) + " MB" : Math.max(1, Math.round(n / 1024)) + " KB";
  const punto = colore => `<i class="pr-p" style="background:var(${VAR[colore] || "--mut"})"></i>`;
  const conto = n => App.conto("pratiche", n || 0);
  const S = {pid: null, q: "", assegnata: "", scadute: false, esito: "", ordine: "scadenza", sel: new Set()};
  let D = null, L = null, aggiorna = async () => {}, trascinata = 0;
  const percorso = () => D.percorsi.find(p => p.id === S.pid);

  const css = document.createElement("style");
  css.textContent = `
.pr-p{display:inline-block;width:10px;height:10px;border-radius:50%;flex:none}
.pr-col{border-top:4px solid var(--pc,var(--bordo))}.pr-col h3 span:first-child{overflow-wrap:anywhere;padding-right:8px}
.pr-tot{font-size:12.5px;color:var(--mut);margin:-4px 4px 8px}
.pr-col.sopra,.pr-zona.sopra{outline:2px dashed var(--verde);outline-offset:-3px;background:var(--verde2)}
.pr-sch{cursor:grab}.pr-sch.trascino{opacity:.4}.pr-sch>b{display:block;overflow-wrap:anywhere}.pr-sch>small{display:block;overflow-wrap:anywhere}
.pr-sch .riga{display:flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:7px}.pr-sch .riga .spazio{flex:1}
.pr-vuota{font-size:13px;margin:6px 4px}
.pr-esiti{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin-top:14px}
.pr-zona{border:2px dashed var(--bordo);border-radius:var(--r);padding:12px;min-height:92px;background:var(--card);min-width:0}
.pr-zona h3{display:flex;justify-content:space-between;gap:8px;align-items:center}.pr-zona .pr-tot{margin:2px 0 6px}
.pr-zona summary{cursor:pointer;color:var(--verde);font-size:13.5px;margin-bottom:8px}
.pr-filtri select,.pr-filtri input[type=search]{max-width:100%}.pr-filtri input[type=search]{flex:1 1 180px}
.pr-spunta{display:inline-flex;gap:6px;align-items:center;font-size:14px;white-space:nowrap}
.pr-et{display:block;font-size:13px;color:var(--mut);font-weight:500;margin-bottom:4px}
.pr-trov{display:flex;flex-direction:column;gap:4px;margin-top:6px}.pr-trov button{justify-content:flex-start;white-space:normal;text-align:left}
.pr-st>div{align-items:flex-start}.pr-st .tx{white-space:pre-wrap;overflow-wrap:anywhere}
.pr-fr{display:flex;flex-wrap:wrap;gap:6px;align-items:center;padding:8px 0;border-bottom:1px solid var(--bordo)}
.pr-fr input[type=text]{flex:1 1 160px}.pr-fr input[type=number]{width:76px}
.pr-vai{display:flex;flex-direction:column;gap:6px}.pr-vai .b{justify-content:flex-start;white-space:normal;text-align:left}
.pr-blocco{background:var(--verde2);border-radius:12px;padding:10px 12px}
td.pr-c,th.pr-c{width:34px}.pr-c input{width:18px;height:18px}
tr.pr-spenta td{color:var(--mut)}
.pr-kpi .k b{font-size:23px;white-space:nowrap}
@media(max-width:820px){.pr-esiti{grid-template-columns:minmax(0,1fr)}}`;
  document.head.append(css);

  api("/api/pratiche/avvio").then(r => { if (!r.errore) conto(r.n); });

  App.registra("pratiche", {titolo: "Pratiche", gruppo: "Sindacale", ordine: 57, soloTeam: true,
    async disegna(m, par) {
      const d = await api("/api/pratiche/percorsi");
      if (d.errore) { m.innerHTML = `<h1>Pratiche</h1><div class="avviso rosso" role="alert">${esc(d.errore)}</div>`; return; }
      D = d; conto(d.n);
      const vista = ["elenco", "previsioni", "percorsi"].includes(par) ? par : "";
      if (!percorso()) S.pid = D.percorsi.length ? D.percorsi[0].id : null;
      m.innerHTML = `<h1>Pratiche</h1><p class="sotto">Vertenze individuali, ricorsi, conciliazioni e tesseramenti: ogni pratica avanza di fase in fase finché non si chiude. Qui vede e scrive solo il team.</p>
        <div class="schede" role="tablist">${SCHEDE.map(([k, t]) => `<button role="tab" aria-selected="${k === vista}" class="${k === vista ? "on" : ""}" data-scheda="${k}">${t}</button>`).join("")}</div>
        <div id="pr_c"></div>`;
      $$("[data-scheda]", m).forEach(b => b.onclick = () => App.vai("pratiche", b.dataset.scheda));
      const c = $("#pr_c", m);
      aggiorna = async () => {};
      if (vista === "percorsi") percorsi(c);
      else if (!D.percorsi.length) senzaPercorsi(c);
      else if (vista === "previsioni") await previsioni(c);
      else await lavoro(c, vista);
      if (/^\d+$/.test(par || "")) scheda(+par);
    }});

  function senzaPercorsi(c) {
    c.innerHTML = `<div class="card">${vuoto("Ancora nessun percorso", "Un percorso è una bacheca con le sue fasi, per esempio «Vertenza individuale». Puoi partire dai tre già pronti e poi cambiarli come vuoi, oppure costruirne uno tuo.")}
      <div class="barra" style="justify-content:center;margin:0"><button class="b p" id="pr_pronti">Crea i tre percorsi già pronti</button><button class="b" id="pr_miei">Ne costruisco uno io</button></div><p class="err" id="pr_perr" style="text-align:center"></p></div>`;
    $("#pr_pronti").onclick = async e => { e.target.disabled = true; const r = await api("/api/pratiche/percorsi/pronti", {json: {}}); if (r.errore) { e.target.disabled = false; $("#pr_perr").textContent = r.errore; return; } avviso("Percorsi creati: ora puoi aprire la prima pratica"); App.vai("pratiche", ""); };
    $("#pr_miei").onclick = () => App.vai("pratiche", "percorsi");
  }

  // ------------------------------------------------------------------ bacheca ed elenco: stessa barra dei filtri
  const domanda = () => new URLSearchParams({percorso: S.pid, q: S.q, assegnata: S.assegnata, esito: S.esito, ordine: S.ordine, ...(S.scadute ? {scadute: 1} : {})}).toString();

  async function lavoro(c, vista) {
    const sel = (v, x) => v === x ? "selected" : "";
    c.innerHTML = `<div class="barra pr-filtri">
        <select id="pr_pe" aria-label="Percorso">${D.percorsi.map(p => `<option value="${p.id}" ${sel(p.id, S.pid)}>${esc(p.nome)}</option>`).join("")}</select>
        <input type="search" id="pr_q" placeholder="Cerca per titolo, persona o fonte" aria-label="Cerca tra le pratiche" value="${esc(S.q)}">
        <select id="pr_as" aria-label="Assegnate a"><option value="">Di tutti</option><option value="io" ${sel("io", S.assegnata)}>Le mie</option><option value="nessuno" ${sel("nessuno", S.assegnata)}>Da assegnare</option>${D.team.filter(u => u.id !== io.id).map(u => `<option value="${u.id}" ${sel(String(u.id), S.assegnata)}>${esc(u.nome)}</option>`).join("")}</select>
        <select id="pr_es" aria-label="Esito"><option value="">Aperte e chiuse</option><option value="aperta" ${sel("aperta", S.esito)}>Solo aperte</option><option value="chiuse" ${sel("chiuse", S.esito)}>Solo chiuse</option>${Object.entries(ESITI).map(([k, v]) => `<option value="${k}" ${sel(k, S.esito)}>${v[2]}</option>`).join("")}</select>
        <select id="pr_or" aria-label="Ordine">${[["scadenza", "Per scadenza"], ["valore", "Per valore"], ["recenti", "Ultime modificate"], ["nuove", "Ultime aperte"], ["titolo", "Per titolo"]].map(([k, t]) => `<option value="${k}" ${sel(k, S.ordine)}>${t}</option>`).join("")}</select>
        <label class="pr-spunta"><input type="checkbox" id="pr_sc" ${S.scadute ? "checked" : ""}> Solo scadute</label>
        <span class="spazio"></span>
        ${vista === "elenco" ? `<a class="b" id="pr_csv" href="#">Esporta CSV</a>` : ""}
        <button class="b p" id="pr_nuova">+ Nuova pratica</button></div>
      <div id="pr_dati"><p class="mut">Carico…</p></div>`;
    const dati = $("#pr_dati", c);
    aggiorna = async () => {
      const r = await api("/api/pratiche?" + domanda());
      if (!dati.isConnected) return;
      if (r.errore) { dati.innerHTML = `<div class="avviso rosso" role="alert">${esc(r.errore)}</div>`; return; }
      L = r; conto(r.n);
      if ($("#pr_csv")) $("#pr_csv").href = "/api/pratiche/esporta.csv?" + domanda();
      vista === "elenco" ? elenco(dati) : bacheca(dati);
    };
    let attesa = 0;
    $("#pr_pe").onchange = e => { S.pid = +e.target.value; S.sel.clear(); aggiorna(); };
    $("#pr_q").oninput = e => { S.q = e.target.value.trim(); clearTimeout(attesa); attesa = setTimeout(aggiorna, 250); };
    $("#pr_as").onchange = e => { S.assegnata = e.target.value; aggiorna(); };
    $("#pr_es").onchange = e => { S.esito = e.target.value; aggiorna(); };
    $("#pr_or").onchange = e => { S.ordine = e.target.value; aggiorna(); };
    $("#pr_sc").onchange = e => { S.scadute = e.target.checked; aggiorna(); };
    $("#pr_nuova").onclick = () => nuova();
    await aggiorna();
  }

  const filtrata = () => S.q || S.assegnata || S.scadute || S.esito;
  const scad = p => p.scadenza ? pill((p.esito !== "aperta" ? "Scadenza " : p.scaduta ? "Scaduta il " : "Scade il ") + data(p.scadenza), p.scaduta ? "rosso" : "") : "";
  const carta = p => `<article class="scheda pr-sch" draggable="true" data-p="${p.id}" tabindex="0" aria-label="Pratica: ${esc(p.titolo)}">
      <b>${esc(p.titolo)}</b>${p.contatto ? `<small class="mut">${esc(p.contatto)}</small>` : ""}
      <div class="riga">${scad(p)}${p.valore_cent != null ? pill(euro(p.valore_cent), "verde") : ""}${p.assegnata_nome ? pill(p.assegnata_nome.split(" ")[0], "blu") : pill("Da assegnare", "oro")}${p.allegati ? pill(p.allegati === 1 ? "1 allegato" : p.allegati + " allegati") : ""}</div>
      <div class="riga"><small class="mut">${p.esito === "aperta" ? (p.giorni_fase ? `da ${p.giorni_fase} ${p.giorni_fase === 1 ? "giorno" : "giorni"} in questa fase` : "in questa fase da oggi") : "chiusa il " + data(p.chiusa_il)}</small><span class="spazio"></span><button type="button" class="b s" data-sposta="${p.id}">Sposta in…</button></div></article>`;

  function bacheca(el) {
    const pe = percorso(), aperte = L.pratiche.filter(p => p.esito === "aperta");
    if (!pe) { el.innerHTML = ""; return; }
    const nessuna = !L.pratiche.length;
    el.innerHTML = `${nessuna ? `<div class="avviso">${filtrata() ? "Nessuna pratica corrisponde alla ricerca o ai filtri scelti: prova a toglierne qualcuno." : `In «${esc(pe.nome)}» non c’è ancora nessuna pratica: tocca «+ Nuova pratica» per aprire la prima.`}</div>` : ""}
      <div class="colonne" id="pr_col">${pe.fasi.map(f => { const pp = aperte.filter(p => p.fase_id === f.id), t = L.colonne.fasi[f.id] || {n: 0, valore_cent: 0};
        return `<section class="col pr-col" data-fase="${f.id}" style="--pc:var(${VAR[f.colore] || "--mut"})" aria-label="Fase ${esc(f.nome)}"><h3><span>${esc(f.nome)}</span><span data-n>${t.n}</span></h3>
          <p class="pr-tot"><span data-somma>${t.valore_cent ? euro(t.valore_cent) : "nessun valore"}</span> · buon esito ${f.prob}%${f.conta ? "" : " · non conta nei rapporti"}</p>
          ${pp.map(carta).join("")}${pp.length ? "" : `<p class="mut pr-vuota">Nessuna pratica in questa fase.</p>`}</section>`; }).join("")}</div>
      <div class="pr-esiti" aria-label="Pratiche chiuse">${Object.entries(ESITI).map(([k, v]) => { const pp = L.pratiche.filter(p => p.esito === k), t = L.colonne.esiti[k];
        return `<section class="pr-zona" data-esito="${k}" aria-label="${v[2]}"><h3><span>${pill(v[2], v[1])}</span><span data-n>${t.n}</span></h3>
          <p class="pr-tot"><span data-somma>${t.valore_cent ? euro(t.valore_cent) : "nessun valore"}</span>${t.n ? "" : " · trascina qui una pratica per chiuderla"}</p>
          ${pp.length ? `<details><summary>Mostra ${pp.length === 1 ? "la pratica" : "le " + pp.length + " pratiche"}</summary>${pp.map(carta).join("")}</details>` : ""}</section>`; }).join("")}</div>`;
    $$(".pr-sch", el).forEach(a => {
      a.onclick = e => { if (e.target.closest("[data-sposta]")) menuSposta(+a.dataset.p); else scheda(+a.dataset.p); };
      a.onkeydown = e => { if (e.key === "Enter" && e.target === a) scheda(+a.dataset.p); };
      a.ondragstart = e => { trascinata = +a.dataset.p; e.dataTransfer.setData("text/plain", a.dataset.p); e.dataTransfer.effectAllowed = "move"; a.classList.add("trascino"); };
      a.ondragend = () => { a.classList.remove("trascino"); $$(".sopra", el).forEach(x => x.classList.remove("sopra")); };
    });
    $$("[data-fase],[data-esito]", el).forEach(z => {
      z.ondragover = e => { e.preventDefault(); e.dataTransfer.dropEffect = "move"; z.classList.add("sopra"); };
      z.ondragleave = e => { if (!z.contains(e.relatedTarget)) z.classList.remove("sopra"); };
      z.ondrop = e => { e.preventDefault(); z.classList.remove("sopra"); const id = +e.dataTransfer.getData("text/plain") || trascinata; trascinata = 0; if (!id) return;
        if (z.dataset.fase) sposta(id, +z.dataset.fase); else chiediChiusura([id], z.dataset.esito); };
    });
  }

  async function sposta(id, faseId, zitto) {
    const p = L && L.pratiche.find(x => x.id === id);
    if (p && p.esito === "aperta" && p.fase_id === faseId) return true;
    const r = await api(`/api/pratiche/${id}/sposta`, {json: {fase_id: faseId}});
    if (r.errore) { avviso(r.errore, "rosso"); return false; }
    if (!zitto) avviso(r.riaperta ? `Riaperta in «${r.pratica.fase}»` : `Spostata in «${r.pratica.fase}»`);
    await aggiorna(); return true;
  }

  // Finestra che chiede il motivo e chiude una o più pratiche. dopo(): che cosa fare alla fine.
  function chiediChiusura(ids, esito, dopo) {
    const e = ESITI[esito], serve = esito !== "vinta", tante = ids.length > 1;
    const c = dialogo(`<h2>${tante ? `Chiudi ${ids.length} pratiche` : "Chiudi la pratica"} come ${e[0].toLowerCase()}</h2>
      <p class="sotto" style="margin-bottom:12px">${esito === "vinta" ? "Il lavoratore ha ottenuto quello che chiedeva, o il tesseramento è andato a buon fine." : esito === "persa" ? "La pratica è arrivata in fondo ma senza il risultato voluto." : "La pratica si ferma prima della fine: la persona rinuncia o non si fa più sentire."} Si potrà sempre riaprire.</p>
      <label class="c">${serve ? "Motivo (serve per capire, col tempo, che cosa non funziona)" : "Nota sull’esito (facoltativa)"}<textarea name="motivo" id="pr_mot" maxlength="500"></textarea></label>
      <div class="barra" style="margin:14px 0 0"><span class="err" id="pr_cerr" role="alert"></span><span class="spazio"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="pr_cok">Chiudi come ${e[0].toLowerCase()}</button></div>`);
    $("#pr_mot", c).focus();
    $("#pr_cok", c).onclick = async b => {
      const motivo = $("#pr_mot", c).value;
      b.target.disabled = true;
      const r = tante ? await api("/api/pratiche/blocco", {json: {ids, azione: "chiudi", esito, motivo}}) : await api(`/api/pratiche/${ids[0]}/chiudi`, {json: {esito, motivo}});
      if (r.errore) { b.target.disabled = false; $("#pr_cerr", c).textContent = r.errore; return; }
      chiudi(); avviso(tante ? `${r.fatte} ${r.fatte === 1 ? "pratica chiusa" : "pratiche chiuse"}${r.saltate ? `, ${r.saltate} lo ${r.saltate === 1 ? "era" : "erano"} già` : ""}` : `Pratica chiusa come ${e[0].toLowerCase()}`);
      S.sel.clear(); await aggiorna(); if (dopo) dopo();
    };
  }

  // Il menu «Sposta in…»: stessa cosa del trascinamento, per il telefono e per la tastiera.
  function menuSposta(id) {
    const p = L.pratiche.find(x => x.id === id), pe = D.percorsi.find(x => x.id === p.percorso_id);
    const c = dialogo(`<div class="barra"><h2 style="flex:1;min-width:0">Sposta in…</h2><button class="b s g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p class="sotto" style="margin-bottom:12px">${esc(p.titolo)}</p>
      <span class="pr-et">Fasi di «${esc(pe.nome)}»</span>
      <div class="pr-vai">${pe.fasi.map(f => { const qui = p.esito === "aperta" && p.fase_id === f.id; return `<button class="b ${qui ? "on" : ""}" data-f="${f.id}" ${qui ? "disabled" : ""}>${punto(f.colore)}<span>${esc(f.nome)}${qui ? " (è qui)" : ""}</span></button>`; }).join("")}</div>
      <span class="pr-et" style="margin-top:14px">Oppure chiudila</span>
      <div class="pr-vai">${Object.entries(ESITI).map(([k, v]) => `<button class="b" data-e="${k}" ${p.esito === k ? "disabled" : ""}>${pill(v[0], v[1])}<span>${k === "vinta" ? "Ha avuto buon esito" : k === "persa" ? "Non è andata come si voleva" : "Si ferma prima della fine"}</span></button>`).join("")}</div>`);
    $$("[data-f]", c).forEach(b => b.onclick = async () => { chiudi(); await sposta(id, +b.dataset.f); });
    $$("[data-e]", c).forEach(b => b.onclick = () => chiediChiusura([id], b.dataset.e));
  }

  // ------------------------------------------------------------------ elenco con azioni in blocco
  function elenco(el) {
    const pe = percorso(), pp = L.pratiche, visibili = new Set(pp.map(p => p.id));
    [...S.sel].forEach(i => { if (!visibili.has(i)) S.sel.delete(i); });
    if (!pp.length) { el.innerHTML = `<div class="card">${filtrata() ? vuoto("Nessuna pratica trovata", "Nessuna pratica corrisponde alla ricerca o ai filtri scelti: prova a toglierne qualcuno.") : vuoto("Ancora nessuna pratica", `In «${pe.nome}» non c’è ancora niente: tocca «+ Nuova pratica» per aprire la prima.`)}</div>`; return; }
    const tot = pp.reduce((s, p) => s + (p.valore_cent || 0), 0);
    el.innerHTML = `<div class="barra pr-blocco" id="pr_bl" hidden role="region" aria-label="Azioni sulle pratiche scelte"><b id="pr_quante"></b>
        <select id="pr_bf" aria-label="Fase in cui spostare">${pe.fasi.map(f => `<option value="${f.id}">${esc(f.nome)}</option>`).join("")}</select><button class="b s" id="pr_bsp">Sposta</button>
        <select id="pr_ba" aria-label="Persona a cui assegnare"><option value="">Nessuno</option>${D.team.map(u => `<option value="${u.id}">${esc(u.nome)}</option>`).join("")}</select><button class="b s" id="pr_bas">Assegna</button>
        <select id="pr_be" aria-label="Esito con cui chiudere">${Object.entries(ESITI).map(([k, v]) => `<option value="${k}">${v[0]}</option>`).join("")}</select><button class="b s" id="pr_bch">Chiudi</button>
        <span class="err" id="pr_berr" role="alert"></span></div>
      <div class="card"><div class="tw"><table id="pr_tab"><thead><tr><th class="pr-c"><input type="checkbox" id="pr_tutte" aria-label="Scegli tutte le pratiche dell’elenco"></th><th>Pratica</th><th>Fase</th><th>Assegnata a</th><th class="n">Valore</th><th>Scadenza</th></tr></thead><tbody>
        ${pp.map(p => `<tr class="clic ${p.esito === "aperta" ? "" : "pr-spenta"}" data-p="${p.id}"><td class="pr-c"><input type="checkbox" data-s="${p.id}" ${S.sel.has(p.id) ? "checked" : ""} aria-label="Scegli: ${esc(p.titolo)}"></td>
          <td><b>${esc(p.titolo)}</b>${p.contatto ? `<br><small class="mut">${esc(p.contatto)}</small>` : ""}</td>
          <td>${p.esito === "aperta" ? `<span style="display:inline-flex;gap:6px;align-items:center">${punto(p.colore)}${esc(p.fase || "—")}</span>` : pill(ESITI[p.esito][0], ESITI[p.esito][1])}</td>
          <td>${p.assegnata_nome ? esc(p.assegnata_nome) : pill("Da assegnare", "oro")}</td><td class="n">${p.valore_cent != null ? euro(p.valore_cent) : "—"}</td>
          <td style="white-space:nowrap">${p.scadenza ? (p.scaduta ? pill("Scaduta il " + data(p.scadenza), "rosso") : esc(data(p.scadenza))) : "—"}</td></tr>`).join("")}
        </tbody></table></div><p class="mut" style="margin:10px 0 0;font-size:13.5px" id="pr_piede">${pp.length === 1 ? "1 pratica" : pp.length + " pratiche"}${tot ? " · valore in tutto " + euro(tot) : ""}</p></div>`;
    const barra = () => { const n = S.sel.size; $("#pr_bl").hidden = !n; $("#pr_quante").textContent = n === 1 ? "1 pratica scelta" : n + " pratiche scelte"; $("#pr_tutte").checked = n === pp.length; $("#pr_berr").textContent = ""; };
    barra();
    $$("[data-s]", el).forEach(x => x.onchange = () => { x.checked ? S.sel.add(+x.dataset.s) : S.sel.delete(+x.dataset.s); barra(); });
    $("#pr_tutte").onchange = e => { pp.forEach(p => e.target.checked ? S.sel.add(p.id) : S.sel.delete(p.id)); $$("[data-s]", el).forEach(x => x.checked = e.target.checked); barra(); };
    $$("tr[data-p]", el).forEach(r => r.onclick = e => { if (!e.target.closest(".pr-c")) scheda(+r.dataset.p); });
    const blocco = async json => { const r = await api("/api/pratiche/blocco", {json: {ids: [...S.sel], ...json}}); if (r.errore) { $("#pr_berr").textContent = r.errore; return; }
      avviso(`${r.fatte} ${r.fatte === 1 ? "pratica cambiata" : "pratiche cambiate"}${r.saltate ? `, ${r.saltate} ${r.saltate === 1 ? "era" : "erano"} già a posto` : ""}`); S.sel.clear(); await aggiorna(); };
    $("#pr_bsp").onclick = () => blocco({azione: "sposta", fase_id: +$("#pr_bf").value});
    $("#pr_bas").onclick = () => blocco({azione: "assegna", assegnata_a: $("#pr_ba").value});
    $("#pr_bch").onclick = () => chiediChiusura([...S.sel], $("#pr_be").value);
  }

  // ------------------------------------------------------------------ scheda di una pratica e pratica nuova
  // Ricerca tra i contatti: mette l'id scelto in un campo nascosto «contatto_id».
  function scegliContatto(el, scelto) {
    let attesa = 0;
    const mostra = () => {
      el.innerHTML = `<input type="hidden" name="contatto_id" value="${scelto ? scelto.id : ""}">` + (scelto
        ? `<div class="barra" style="margin:0"><b style="overflow-wrap:anywhere;min-width:0">${esc(scelto.nome || "Contatto senza nome")}</b>${App.viste.contatti ? `<a href="#contatti/${scelto.id}" data-apri>Apri la sua scheda</a>` : ""}<button type="button" class="b s" data-cambia>Cambia</button></div>`
        : `<input type="search" data-cerca placeholder="Scrivi nome, cognome, mail o matricola" aria-label="Cerca tra i contatti" style="width:100%"><div class="pr-trov" data-trovati></div>`);
      if (scelto) { $("[data-cambia]", el).onclick = () => { scelto = null; mostra(); $("[data-cerca]", el).focus(); }; if ($("[data-apri]", el)) $("[data-apri]", el).onclick = chiudi; return; }
      $("[data-cerca]", el).oninput = e => { clearTimeout(attesa); const q = e.target.value.trim(), dove = $("[data-trovati]", el);
        if (q.length < 2) { dove.innerHTML = ""; return; }
        attesa = setTimeout(async () => { const r = await api("/api/pratiche/contatti?q=" + encodeURIComponent(q)); if (!dove.isConnected) return;
          if (r.errore) { dove.innerHTML = `<span class="err">${esc(r.errore)}</span>`; return; }
          dove.innerHTML = r.contatti.length ? r.contatti.map(x => `<button type="button" class="b s" data-c="${x.id}" data-n="${esc(`${x.nome} ${x.cognome}`.trim())}"><b>${esc(`${x.cognome} ${x.nome}`.trim() || "Senza nome")}</b><small class="mut">${esc([x.uo, x.email].filter(Boolean).join(" · "))}</small></button>`).join("")
            : `<small class="mut">Nessun contatto trovato con «${esc(q)}». Se la persona è nuova, aggiungila prima dalla sezione «Contatti».</small>`;
          $$("[data-c]", dove).forEach(b => b.onclick = () => { scelto = {id: +b.dataset.c, nome: b.dataset.n}; mostra(); }); }, 220); };
    };
    mostra();
  }
  const campiPratica = (p, fasi) => `<label class="tutta">Titolo<input type="text" name="titolo" maxlength="120" value="${esc(p.titolo || "")}" placeholder="Per esempio: Ricalcolo straordinari 2025"></label>
      ${fasi}<label>Assegnata a<select name="assegnata_a"><option value="">Nessuno, per ora</option>${D.team.map(u => `<option value="${u.id}" ${u.id === p.assegnata_a ? "selected" : ""}>${esc(u.nome)}${u.id === io.id ? " (io)" : ""}</option>`).join("")}</select></label>
      <label>Valore in euro (facoltativo)<input type="text" name="valore" inputmode="decimal" value="${soldi(p.valore_cent)}" placeholder="1.250,00"></label>
      <label>Scadenza<input type="date" name="scadenza" value="${esc(p.scadenza || "")}"></label>
      <label>Fonte<input type="text" name="fonte" maxlength="60" list="pr_fonti" value="${esc(p.fonte || "")}" placeholder="Da dove arriva"><datalist id="pr_fonti">${D.fonti.map(f => `<option value="${esc(f)}">`).join("")}</datalist></label>
      <div class="tutta"><span class="pr-et">Contatto collegato</span><div id="pr_ct"></div></div>
      <label class="tutta">Note<textarea name="note" maxlength="4000" placeholder="Che cosa chiede la persona, che cosa si è deciso di fare">${esc(p.note || "")}</textarea></label>`;

  function nuova() {
    if (!D.percorsi.length) return;
    const pe0 = percorso() || D.percorsi[0];
    const opz = pe => pe.fasi.map(f => `<option value="${f.id}">${esc(f.nome)}</option>`).join("");
    const c = dialogo(`<div class="barra"><h2 style="flex:1;min-width:0">Nuova pratica</h2><button class="b s g" data-chiudi aria-label="Chiudi">✕</button></div>
      <div class="campi" id="pr_f">${campiPratica({assegnata_a: io.id}, `<label>Percorso<select name="percorso_id">${D.percorsi.map(p => `<option value="${p.id}" ${p.id === pe0.id ? "selected" : ""}>${esc(p.nome)}</option>`).join("")}</select></label>
        <label>Fase<select name="fase_id">${opz(pe0)}</select></label>`)}</div>
      <div class="barra" style="margin:14px 0 0"><span class="err" id="pr_nerr" role="alert"></span><span class="spazio"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="pr_nok">Apri la pratica</button></div>`, {largo: true});
    scegliContatto($("#pr_ct", c), null);
    $("[name=percorso_id]", c).onchange = e => { $("[name=fase_id]", c).innerHTML = opz(D.percorsi.find(p => p.id === +e.target.value)); };
    $("[name=titolo]", c).focus();
    $("#pr_nok", c).onclick = async b => {
      b.target.disabled = true;
      const j = modulo($("#pr_f", c)), r = await api("/api/pratiche", {json: j});
      if (r.errore) { b.target.disabled = false; $("#pr_nerr", c).textContent = r.errore; return; }
      S.pid = +j.percorso_id; if ($("#pr_pe")) $("#pr_pe").value = S.pid;
      chiudi(); avviso("Pratica aperta"); await aggiorna();
    };
  }

  const TIPI_ST = {creata: "Aperta", spostata: "Spostata", nota: "Nota", chiusa: "Chiusa", riaperta: "Riaperta", modifica: "Modifica", allegato: "Allegato"};
  async function scheda(id, d) {
    d = d || await api("/api/pratiche/" + id);
    if (d.errore) { avviso(d.errore, "rosso"); return; }
    const p = d.pratica, pe = D.percorsi.find(x => x.id === p.percorso_id) || {fasi: [], nome: p.percorso}, aperta = p.esito === "aperta";
    const c = dialogo(`<div class="barra"><h2 style="flex:1;min-width:0">Pratica n. ${p.id}</h2><button class="b s g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p style="margin:0 0 12px;display:flex;gap:6px;flex-wrap:wrap;align-items:center">${pill(pe.nome)}${aperta ? `<span class="pill" style="display:inline-flex;gap:6px;align-items:center">${punto(p.colore)}${esc(p.fase || "senza fase")}</span>` : pill(ESITI[p.esito][0], ESITI[p.esito][1])}${p.scaduta ? pill("Scaduta", "rosso") : ""}<small class="mut">aperta il ${esc(data(p.creata))}</small></p>
      ${aperta ? "" : `<div class="avviso ${p.esito === "vinta" ? "verde" : ""}"><b>Chiusa come ${ESITI[p.esito][0].toLowerCase()}</b> il ${esc(data(p.chiusa_il))}${p.motivo ? `<br><span style="white-space:pre-wrap;overflow-wrap:anywhere">${esc(p.motivo)}</span>` : ""}<div class="barra" style="margin:8px 0 0"><button class="b s" id="pr_riapri">Riapri la pratica</button></div></div>`}
      <div class="campi" id="pr_f">${campiPratica(p, aperta ? `<label>Fase<select id="pr_fase" aria-label="Fase">${pe.fasi.map(f => `<option value="${f.id}" ${f.id === p.fase_id ? "selected" : ""}>${esc(f.nome)}</option>`).join("")}</select></label>` : "")}</div>
      <div class="barra" style="margin:14px 0 0"><button class="b p" id="pr_salva">Salva</button><span id="pr_serr" class="err" role="alert"></span><span class="spazio"></span>
        ${aperta ? Object.entries(ESITI).map(([k, v]) => `<button class="b s" data-esito="${k}">Chiudi: ${v[0].toLowerCase()}</button>`).join("") : ""}</div>
      <h3 style="margin:22px 0 8px">Allegati</h3>
      <div class="lista" id="pr_all">${d.allegati.map(a => `<div><span class="cresce"><a href="/api/pratiche/allegati/${a.id}" target="_blank" rel="noopener" style="overflow-wrap:anywhere">${esc(a.nome)}</a> <small class="mut">${a.tipo === "pdf" ? "PDF" : "Foto"} · ${peso(a.dimensione)} · ${esc(data(a.creato))}</small></span><button class="b s r" data-via="${a.id}" aria-label="Togli l’allegato ${esc(a.nome)}">Togli</button></div>`).join("")}</div>
      ${d.allegati.length ? "" : `<p class="mut" style="margin:0 0 8px;font-size:13.5px">Nessun allegato. Puoi aggiungere un PDF o una foto (JPG, PNG) fino a 10 MB: lettere dell’azienda, buste paga, verbali.</p>`}
      <div class="barra" style="margin:8px 0 0"><label class="b s"><input type="file" id="pr_file" accept="application/pdf,image/jpeg,image/png,.pdf,.jpg,.jpeg,.png" hidden>Aggiungi un file</label><span id="pr_ferr" class="err" role="alert"></span></div>
      <h3 style="margin:22px 0 8px">Storia</h3>
      <label class="c">Aggiungi una nota alla storia<textarea id="pr_nota" maxlength="2000" style="min-height:64px" placeholder="Per esempio: sentito il lavoratore, porta la busta paga giovedì"></textarea></label>
      <div class="barra" style="margin:8px 0 6px"><button class="b s" id="pr_nok2">Aggiungi la nota</button><span id="pr_nerr2" class="err" role="alert"></span></div>
      <div class="lista pr-st" id="pr_storia">${d.storia.map(s => `<div><span class="cresce"><span>${pill(TIPI_ST[s.tipo] || s.tipo, s.tipo === "nota" ? "oro" : s.tipo === "chiusa" ? "blu" : "")} <small class="mut">${esc(s.chi)} · ${esc(dataOra(s.quando))}</small></span><div class="tx">${esc(s.testo)}</div></span></div>`).join("")}</div>
      <div class="barra" style="margin:18px 0 0"><span class="spazio"></span><button class="b s r" id="pr_elimina">Elimina la pratica</button></div>`, {largo: true});
    scegliContatto($("#pr_ct", c), p.contatto_id ? {id: p.contatto_id, nome: p.contatto} : null);
    const ancora = r => { if (r.pratica && r.storia) scheda(id, r); else scheda(id); aggiorna(); };
    $("#pr_salva", c).onclick = async () => { const r = await api("/api/pratiche/" + id, {json: modulo($("#pr_f", c))}); if (r.errore) { $("#pr_serr", c).textContent = r.errore; return; } avviso(r.cambiati.length ? "Pratica salvata" : "Non c’era niente da salvare"); ancora(r); };
    if ($("#pr_fase", c)) $("#pr_fase", c).onchange = async e => { if (await sposta(id, +e.target.value)) scheda(id); else e.target.value = p.fase_id; };
    $$("[data-esito]", c).forEach(b => b.onclick = () => chiediChiusura([id], b.dataset.esito, () => scheda(id)));
    if ($("#pr_riapri", c)) $("#pr_riapri", c).onclick = async () => { const r = await api(`/api/pratiche/${id}/riapri`, {json: {}}); if (r.errore) { avviso(r.errore, "rosso"); return; } avviso(`Riaperta in «${r.pratica.fase}»`); ancora({}); };
    $("#pr_nok2", c).onclick = async () => { const r = await api(`/api/pratiche/${id}/nota`, {json: {testo: $("#pr_nota", c).value}}); if (r.errore) { $("#pr_nerr2", c).textContent = r.errore; return; } ancora(r); };
    $("#pr_file", c).onchange = async e => { const f = e.target.files[0]; if (!f) return; const corpo = new FormData(); corpo.append("file", f); $("#pr_ferr", c).className = "mut"; $("#pr_ferr", c).textContent = "Carico…";
      const r = await api(`/api/pratiche/${id}/allegati`, {body: corpo}); if (r.errore) { $("#pr_ferr", c).className = "err"; $("#pr_ferr", c).textContent = r.errore; e.target.value = ""; return; } avviso("Allegato aggiunto"); ancora(r); };
    $$("[data-via]", c).forEach(b => b.onclick = async () => { if (!await conferma("Togliere questo allegato? Il file viene cancellato.", "Togli")) return; const r = await api("/api/pratiche/allegati/" + b.dataset.via, {method: "DELETE"}); if (r.errore) { avviso(r.errore, "rosso"); return; } ancora(r); });
    $("#pr_elimina", c).onclick = async () => { if (!await conferma(`Eliminare la pratica «${p.titolo}» con la sua storia e i suoi allegati? Non si può tornare indietro. Se è solo finita, chiudila invece di eliminarla.`, "Elimina")) return;
      const r = await api("/api/pratiche/" + id, {method: "DELETE"}); if (r.errore) { avviso(r.errore, "rosso"); return; } chiudi(); avviso("Pratica eliminata"); aggiorna(); };
  }

  // ------------------------------------------------------------------ previsioni: solo numeri calcolati sulle pratiche vere
  async function previsioni(c) {
    const r = await api("/api/pratiche/previsioni");
    if (r.errore) { c.innerHTML = `<div class="avviso rosso" role="alert">${esc(r.errore)}</div>`; return; }
    const k = (titolo, valore, nota, tono = "") => `<div class="k ${tono}"><span>${titolo}</span><b>${valore == null ? "—" : esc(valore)}</b><small class="mut">${esc(nota)}</small></div>`;
    c.innerHTML = `<p class="mut" style="margin:0 0 14px;max-width:75ch;font-size:13.5px">I numeri si calcolano solo sulle pratiche che esistono davvero: dove mancano i dati compare un trattino. Il valore pesato è il valore di ogni pratica aperta moltiplicato per la probabilità di buon esito della sua fase. L’esito positivo è la parte di pratiche vinte sul totale di vinte e perse: le abbandonate non entrano nel conto.</p>
      ${r.percorsi.map(p => `<div class="card" data-prev="${p.id}"><h2 style="margin-bottom:12px">${esc(p.nome)}</h2>${!p.pratiche ? vuoto("Ancora nessuna pratica in questo percorso", "Le previsioni compaiono quando ci sono pratiche vere: apri la prima dalla bacheca.") : `
        <div class="kpi pr-kpi">
          ${k("Pratiche aperte", p.aperte, p.escluse ? `più ${p.escluse} in fasi che non contano nei rapporti` : "nelle fasi che contano nei rapporti")}
          ${k("Valore totale", p.valore_cent == null ? null : euro(p.valore_cent), p.valore_cent == null ? "nessuna pratica aperta ha un valore" : p.con_valore === p.aperte ? "tutte le aperte hanno un valore" : `${p.con_valore} su ${p.aperte} aperte hanno un valore`)}
          ${k("Valore pesato", p.pesato_cent == null ? null : euro(p.pesato_cent), p.pesato_cent == null ? "serve almeno una pratica aperta con un valore" : "valore × probabilità della fase")}
          ${k("Durata media di chiusura", p.durata_giorni == null ? null : p.durata_giorni < 1 ? "meno di 1 giorno" : `${virgola(p.durata_giorni)} ${p.durata_giorni === 1 ? "giorno" : "giorni"}`, p.durata_giorni == null ? "nessuna pratica chiusa finora" : `dall’apertura alla chiusura, su ${p.chiuse} ${p.chiuse === 1 ? "chiusa" : "chiuse"}`)}
          ${k("Esito positivo", p.tasso == null ? null : virgola(p.tasso) + "%", p.tasso == null ? (p.abbandonate ? `solo abbandonate finora (${p.abbandonate})` : "nessuna pratica vinta o persa finora") : `${p.vinte} ${p.vinte === 1 ? "vinta" : "vinte"}, ${p.perse} ${p.perse === 1 ? "persa" : "perse"}${p.abbandonate ? `, ${p.abbandonate} ${p.abbandonate === 1 ? "abbandonata" : "abbandonate"}` : ""}`, p.tasso == null ? "" : "bene")}
        </div>
        <div class="tw"><table><thead><tr><th>Fase</th><th class="n">Buon esito</th><th class="n">Aperte</th><th class="n">Valore</th><th class="n">Valore pesato</th></tr></thead><tbody>
          ${p.fasi.map(f => `<tr class="${f.conta ? "" : "pr-spenta"}"><td><span style="display:inline-flex;gap:6px;align-items:center">${punto(f.colore)}${esc(f.nome)}</span>${f.conta ? "" : " " + pill("non conta")}</td><td class="n">${f.prob}%</td><td class="n">${f.n}</td><td class="n">${f.con_valore ? euro(f.valore_cent) : "—"}</td><td class="n">${f.con_valore ? euro(f.pesato_cent) : "—"}</td></tr>`).join("")}
        </tbody></table></div>
        ${p.vinto_cent ? `<p class="mut" style="margin:10px 0 0;font-size:13.5px">Valore delle pratiche vinte finora: <b>${euro(p.vinto_cent)}</b>.</p>` : ""}`}</div>`).join("")}`;
  }

  // ------------------------------------------------------------------ percorsi e fasi
  function percorsi(c) {
    const bozze = {};   // per ogni percorso, le fasi come si vedono a schermo (anche non ancora salvate)
    D.percorsi.forEach(p => bozze[p.id] = p.fasi.map(f => ({...f})));
    const riga = (f, i, n) => `<div class="pr-fr" data-i="${i}">
        <button type="button" class="b s" data-su="${i}" ${i ? "" : "disabled"} aria-label="Sposta su la fase ${esc(f.nome)}">↑</button><button type="button" class="b s" data-giu="${i}" ${i < n - 1 ? "" : "disabled"} aria-label="Sposta giù la fase ${esc(f.nome)}">↓</button>
        <input type="text" data-k="nome" maxlength="40" value="${esc(f.nome)}" placeholder="Nome della fase" aria-label="Nome della fase">
        <select data-k="colore" aria-label="Colore della fase">${Object.entries(D.colori).map(([k, t]) => `<option value="${k}" ${k === f.colore ? "selected" : ""}>${esc(t)}</option>`).join("")}</select>
        <label class="pr-spunta" title="Probabilità di buon esito"><input type="number" data-k="prob" min="0" max="100" step="1" value="${+f.prob}" aria-label="Probabilità di buon esito, in percentuale">%</label>
        <label class="pr-spunta"><input type="checkbox" data-k="conta" ${f.conta ? "checked" : ""}> Conta nei rapporti</label>
        <button type="button" class="b s r" data-togli="${i}" aria-label="Togli la fase ${esc(f.nome)}">Togli</button></div>`;
    const disegna = () => {
      c.innerHTML = `<p class="mut" style="margin:0 0 14px;max-width:75ch;font-size:13.5px">Ogni percorso è una bacheca. Le fasi si leggono da sinistra a destra nell’ordine scritto qui: usa le frecce per cambiarlo. La percentuale è la probabilità che una pratica arrivata a quella fase finisca bene: serve per il «valore pesato» delle previsioni. Le fasi con «Conta nei rapporti» spento restano in bacheca ma non entrano nei numeri delle previsioni.</p>
        ${D.percorsi.length ? "" : `<div class="card">${vuoto("Ancora nessun percorso", "Scegli qui sotto uno dei percorsi già pronti oppure creane uno tuo: si può cambiare tutto anche dopo.")}</div>`}
        ${D.percorsi.map(p => `<div class="card" data-pe="${p.id}"><div class="campi"><label>Nome del percorso<input type="text" data-nome maxlength="60" value="${esc(p.nome)}"></label><label>A che cosa serve (facoltativo)<input type="text" data-descr maxlength="300" value="${esc(p.descrizione)}"></label></div>
          <h3 style="margin:16px 0 2px">Fasi</h3><div data-fasi>${bozze[p.id].map((f, i) => riga(f, i, bozze[p.id].length)).join("")}</div>
          <div class="barra" style="margin:12px 0 0"><button class="b s" data-piu>+ Aggiungi una fase</button><span class="spazio"></span><span class="err" data-err role="alert"></span><button class="b s r" data-via>Elimina il percorso</button><button class="b p" data-salva>Salva</button></div>
          <p class="mut" style="margin:8px 0 0;font-size:13px">${p.pratiche === 1 ? "1 pratica" : p.pratiche + " pratiche"} in questo percorso.</p></div>`).join("")}
        <div class="card"><h2>Nuovo percorso</h2><div class="barra" style="margin:10px 0 0"><input type="text" id="pr_pn" maxlength="60" placeholder="Per esempio: Ricorsi per mobilità" aria-label="Nome del nuovo percorso" style="flex:1 1 220px"><button class="b" id="pr_pcrea">Crea con tre fasi di base</button></div><p class="err" id="pr_pnerr" role="alert" style="margin:6px 0 0"></p>
          <h3 style="margin:18px 0 8px">Oppure parti da uno già pronto</h3><div class="griglia">${D.modelli.map(x => { const gia = D.percorsi.some(p => p.nome.toLowerCase() === x.nome.toLowerCase());
            return `<div class="card"><h3>${esc(x.nome)}</h3><p class="mut" style="margin:4px 0 8px;font-size:13.5px">${esc(x.descrizione)}</p><p style="margin:0 0 10px;font-size:13.5px">${x.fasi.map(esc).join(" → ")}</p><button class="b s" data-modello="${x.id}" ${gia ? "disabled" : ""}>${gia ? "Già creato" : `Crea «${esc(x.nome)}»`}</button></div>`; }).join("")}</div></div>`;
      $$("[data-pe]", c).forEach(card => { const id = +card.dataset.pe, ff = bozze[id];
        const leggi = () => $$(".pr-fr", card).forEach(r => { const f = ff[+r.dataset.i]; f.nome = $("[data-k=nome]", r).value; f.colore = $("[data-k=colore]", r).value; f.prob = $("[data-k=prob]", r).value; f.conta = $("[data-k=conta]", r).checked ? 1 : 0; });
        const poi = (fa, fuoco) => { leggi(); fa(); disegna(); const el = fuoco && $(`[data-pe="${id}"] ${fuoco}`, c); if (el) el.focus(); };
        $$("[data-su]", card).forEach(b => b.onclick = () => { const i = +b.dataset.su; poi(() => ff.splice(i - 1, 0, ff.splice(i, 1)[0]), `[data-i="${i - 1}"] [data-k=nome]`); });
        $$("[data-giu]", card).forEach(b => b.onclick = () => { const i = +b.dataset.giu; poi(() => ff.splice(i + 1, 0, ff.splice(i, 1)[0]), `[data-i="${i + 1}"] [data-k=nome]`); });
        $$("[data-togli]", card).forEach(b => b.onclick = () => poi(() => ff.splice(+b.dataset.togli, 1)));
        $("[data-piu]", card).onclick = () => poi(() => ff.push({nome: "", colore: "blu", prob: 50, conta: 1}), `[data-i="${ff.length}"] [data-k=nome]`);
        $("[data-salva]", card).onclick = async () => { leggi();
          const r = await api("/api/pratiche/percorsi/" + id, {json: {nome: $("[data-nome]", card).value, descrizione: $("[data-descr]", card).value, fasi: ff.map(f => ({id: f.id, nome: f.nome, colore: f.colore, prob: f.prob === "" ? null : +f.prob, conta: !!f.conta}))}});
          if (r.errore) { $("[data-err]", card).textContent = r.errore; return; }
          D = r; avviso("Percorso salvato"); percorsi(c); };
        $("[data-via]", card).onclick = async () => { if (!await conferma(`Eliminare il percorso «${$("[data-nome]", card).value}»? Si può fare solo se non contiene pratiche.`, "Elimina")) return;
          const r = await api("/api/pratiche/percorsi/" + id, {method: "DELETE"}); if (r.errore) { $("[data-err]", card).textContent = r.errore; return; }
          D = r; if (S.pid === id) S.pid = null; avviso("Percorso eliminato"); percorsi(c); };
      });
      $("#pr_pcrea").onclick = async () => { const r = await api("/api/pratiche/percorsi", {json: {nome: $("#pr_pn").value}}); if (r.errore) { $("#pr_pnerr").textContent = r.errore; return; } D = r; S.pid = r.id; avviso("Percorso creato: ora sistema le fasi"); percorsi(c); };
      $$("[data-modello]", c).forEach(b => b.onclick = async () => { b.disabled = true; const r = await api("/api/pratiche/percorsi/pronti", {json: {modelli: [b.dataset.modello]}}); if (r.errore) { b.disabled = false; $("#pr_pnerr").textContent = r.errore; return; } D = r; avviso(r.creati.length ? `Creato «${r.creati[0]}»` : "C’era già"); percorsi(c); });
    };
    disegna();
  }
})();
