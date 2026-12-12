// Contatti — elenco con viste salvate, filtri a gruppi e azioni in blocco; scheda con i campi personalizzati; percorso (kanban);
// attività del team; importazione in quattro passi ed esportazione CSV. Solo per il team.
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

  // ------------------------------------------------------------------ campi personalizzati: come si scrivono e come si leggono
  // f = {tipo, opzioni: [testi]}. Il comando porta data-campo="<id>": leggiCampo() ne prende il valore.
  const inputCampo = (f, v, id) => {
    const a = `data-campo="${esc(id)}"`; v = v ?? "";
    if (f.tipo === "lungo") return `<textarea ${a} maxlength="4000" style="min-height:70px">${esc(v)}</textarea>`;
    if (f.tipo === "data") return `<input type="date" ${a} value="${esc(v)}">`;
    if (f.tipo === "sino") return `<select ${a}>${opzioni([["", "—"], ["1", "Sì"], ["0", "No"]], v)}</select>`;
    if (f.tipo === "scelta") return `<select ${a}>${opzioni([["", "—"], ...f.opzioni.map(o => [o, o])], v)}</select>`;
    if (f.tipo === "multipla") { const s = String(v).split("\n");
      return `<div ${a} data-multi style="margin-top:4px">${f.opzioni.map(o => `<label style="display:flex;gap:8px;align-items:center;color:var(--ink);font-weight:400;margin:3px 0"><input type="checkbox" value="${esc(o)}" ${s.includes(o) ? "checked" : ""} style="width:auto;margin:0"> ${esc(o)}</label>`).join("")}</div>`; }
    if (f.tipo === "web") return `<input type="url" ${a} value="${esc(v)}" maxlength="500" placeholder="https://">`;
    return `<input type="text" ${a} value="${esc(v)}" maxlength="300" ${f.tipo === "numero" ? 'inputmode="decimal"' : ""}>`;
  };
  const leggiCampo = el => el.hasAttribute("data-multi") ? $$("input:checked", el).map(i => i.value) : el.value;
  const linkWeb = v => /^https?:\/\//i.test(v) ? `<a href="${esc(v)}" target="_blank" rel="noopener noreferrer" style="overflow-wrap:anywhere">${esc(v)}</a>` : esc(v);
  // Scarica un file da una rotta POST (serve l'intestazione di sicurezza, quindi niente link semplice).
  async function scarica(url, json, nome) {
    let r; try { r = await fetch(url, {method: "POST", headers: {"X-Sede": document.body.dataset.csrf, "Content-Type": "application/json"}, body: JSON.stringify(json)}); } catch (e) { return avviso("Collegamento non riuscito: riprova.", "rosso"); }
    if (!r.ok) { const j = await r.json().catch(() => ({})); return avviso(j.errore || "Esportazione non riuscita.", "rosso"); }
    const a = document.createElement("a"); a.href = URL.createObjectURL(await r.blob()); a.download = nome; document.body.append(a); a.click(); a.remove();
    setTimeout(() => URL.revokeObjectURL(a.href), 10000); avviso("File scaricato"); return true;
  }

  // ------------------------------------------------------------------ elenco: viste salvate, filtri, colonne, azioni in blocco
  // V resta in memoria mentre si gira per l'app: tornando da una scheda si ritrova l'elenco com'era.
  const V = {viste: [], campi: [], per: {}, pred: null, soglia: 500, attiva: 0, st: null, q: "", pagina: 1, linguetta: "elenco", filtriAperti: false, daAprire: null};
  const scelti = new Set();
  let tuttiFiltro = false, giro = 0;
  const admin = io.ruolo === "admin";
  const clona = o => JSON.parse(JSON.stringify(o));
  const SENZA_VALORE = ["vuoto", "non_vuoto"];
  const completa = c => V.per[c.campo] && V.per[c.campo].op.includes(c.op) && (SENZA_VALORE.includes(c.op) || String(c.valore ?? "").trim() !== "");
  // Al server vanno solo le condizioni finite: una riga lasciata a metà non deve cambiare l'elenco.
  const pronte = f => ({gruppi: f.gruppi.map(g => g.filter(completa).map(c => ({campo: c.campo, op: c.op, valore: SENZA_VALORE.includes(c.op) ? "" : String(c.valore).trim()}))).filter(g => g.length)});
  const vistaAttiva = () => V.viste.find(x => x.id === V.attiva);
  const salvata = () => { const v = vistaAttiva(); return clona(v ? {filtro: v.filtro, colonne: v.colonne, ordine: v.ordine, verso: v.verso, gruppo: v.gruppo} : V.pred); };
  const forma = s => JSON.stringify([pronte(s.filtro), s.colonne, s.ordine, s.verso, s.gruppo]);
  const sporca = () => forma(V.st) !== forma(salvata());
  const selezione = () => tuttiFiltro ? {tutti: true, q: V.q, filtro: pronte(V.st.filtro)} : {ids: [...scelti]};
  const OP = {
    testo: {contiene: "contiene", non_contiene: "non contiene", e: "è", non_e: "non è", inizia: "inizia con"},
    numero: {e: "è uguale a", non_e: "è diverso da", maggiore: "è maggiore di", minore: "è minore di"},
    data: {e: "è il giorno", prima: "è prima del", dopo: "è dopo il", ultimi: "è negli ultimi … giorni", oltre: "è più vecchia di … giorni"},
    sino: {e: "è"}, scelta: {e: "è", non_e: "non è"}, multipla: {contiene: "comprende", non_contiene: "non comprende"},
    etichette: {contiene: "c’è l’etichetta", non_contiene: "non c’è l’etichetta", vuoto: "nessuna etichetta", non_vuoto: "almeno un’etichetta"}};
  const nomeOp = (f, o) => (OP[f.tipo] || {})[o] || {vuoto: "è vuoto", non_vuoto: "non è vuoto"}[o] || o;
  const GIORNI = ["ultimi", "oltre"];
  // Dal percorso: «Vedi tutti» apre l'elenco di tutti i contatti filtrato per stato.
  function apriConStato(stato, q) { V.daAprire = {stato, q: q || ""}; App.vai("contatti"); }

  async function lista(m) {
    m.innerHTML = `<div class="barra" style="margin-bottom:0"><h1 style="flex:1;min-width:160px">Contatti</h1>
        <button class="b" id="ct_imp">Importa</button><button class="b" id="ct_esp" title="Scarica un file per Excel con i contatti che vedi, con le stesse colonne">Esporta</button>
        <button class="b p" id="ct_nuovo">+ Nuovo contatto</button></div>
      <p class="sotto">Tutte le persone che la sede conosce. Filtra, scegli le colonne e salva l’elenco come vista: la ritrovi qui sotto, pronta, per te e per i colleghi.</p>
      <div class="schede" id="ct_stati" role="group" aria-label="Viste salvate" style="${STRETTO}"></div>
      <div id="ct_corpo"><p class="mut">Carico…</p></div>`;
    let ultimo = null, rif = {uo: []};
    $("#ct_nuovo").onclick = async () => { if (!rif.uo.length) { const r = await api("/api/contatti?per=5"); if (!r.errore) rif = r; } apriContatto(null, rif, id => App.vai("contatti", id)); };
    $("#ct_imp").onclick = () => apriImporta(async () => { await catalogo(); if (V.linguetta === "operazioni") operazioni(); else { tutto(); } }, () => { V.linguetta = "operazioni"; schede(); operazioni(); });
    $("#ct_esp").onclick = () => scarica("/api/contatti/blocco/esporta", {tutti: true, q: V.q, filtro: pronte(V.st.filtro), colonne: V.st.colonne, ordine: V.st.ordine, verso: V.st.verso}, "contatti.csv");

    async function catalogo() {
      const r = await api("/api/contatti/viste"); if (r.errore) return r;
      V.viste = r.viste; V.campi = r.campi; V.per = Object.fromEntries(r.campi.map(f => [f.id, f])); V.pred = r.predefinita; V.soglia = r.soglia_automazioni;
      if (!vistaAttiva()) V.attiva = 0;
      if (!V.st) V.st = salvata();
      // Se nel frattempo un campo è stato eliminato, lo tolgo da ciò che sto guardando.
      V.st.colonne = V.st.colonne.filter(k => k === "persona" || V.per[k]); V.st.filtro.gruppi = V.st.filtro.gruppi.map(g => g.filter(c => V.per[c.campo])).filter(g => g.length);
      if (V.st.ordine !== "persona" && !V.per[V.st.ordine]) V.st.ordine = "persona"; if (V.st.gruppo && !V.per[V.st.gruppo]) V.st.gruppo = "";
      if (V.daAprire) { V.attiva = 0; V.st = clona(V.pred); V.st.filtro.gruppi = [[{campo: "stato", op: "e", valore: V.daAprire.stato}]]; V.q = V.daAprire.q; V.pagina = 1; V.linguetta = "elenco"; V.filtriAperti = true; V.daAprire = null; }
      return r;
    }
    const azzera = () => { V.pagina = 1; scelti.clear(); tuttiFiltro = false; };

    function schede() {
      const on = c => c ? ' class="on" aria-pressed="true"' : ' aria-pressed="false"', el = V.linguetta === "elenco";
      $("#ct_stati").innerHTML = `<button data-v="0"${on(el && !V.attiva)}>Tutti</button>` + V.viste.map(v => `<button data-v="${v.id}"${on(el && V.attiva === v.id)}>${esc(v.nome)}</button>`).join("") +
        `<button id="ct_vnuova" title="Salva quello che vedi come vista nuova">+ Nuova vista</button><button id="ct_op"${on(!el)}>Operazioni</button>`;
      $$("#ct_stati [data-v]").forEach(b => b.onclick = async () => {
        const id = +b.dataset.v;
        if (V.linguetta === "elenco" && id === V.attiva && !sporca()) return;
        if (V.linguetta === "elenco" && V.attiva && sporca() && !await conferma("Le modifiche a questa vista non sono salvate. Cambiare vista lo stesso?", "Cambia vista", false)) return;
        V.attiva = id; V.st = salvata(); V.linguetta = "elenco"; V.filtriAperti = false; azzera(); tutto();
      });
      $("#ct_vnuova").onclick = () => { if (V.linguetta !== "elenco") { V.linguetta = "elenco"; tutto(); } salvaNuova(); };
      $("#ct_op").onclick = () => { V.linguetta = "operazioni"; schede(); operazioni(); };
      $("#ct_esp").hidden = !el;
    }

    // Disegna tutto l'elenco: barra dei comandi, filtri, avviso di modifiche, risultati.
    function tutto() {
      schede();
      const ordinabili = [["persona", "Cognome e nome"], ...V.campi.filter(f => f.ordinabile && !["nome", "cognome", "note"].includes(f.id)).map(f => [f.id, f.nome])];
      $("#ct_corpo").innerHTML = `<div class="barra"><input type="search" id="ct_q" value="${esc(V.q)}" placeholder="Cerca per nome, mail, telefono, matricola…" aria-label="Cerca nei contatti" style="flex:1;min-width:200px">
          <button class="b" id="ct_et" aria-expanded="${V.filtriAperti}">Filtri<span id="ct_nf"></span></button><button class="b" id="ct_col">Colonne</button>
          <select id="ct_ord" aria-label="Ordina per">${opzioni(ordinabili.map(([k, t]) => [k, "Ordina per: " + t]), V.st.ordine)}</select>
          <button class="b" id="ct_verso"></button>
          <select id="ct_gr" aria-label="Raggruppa per">${opzioni([["", "Non raggruppare"], ...V.campi.filter(f => f.raggruppabile).map(f => [f.id, "Raggruppa per: " + f.nome])], V.st.gruppo)}</select></div>
        <div id="ct_filtri"></div><div id="ct_salva"></div><div id="ct_massa" aria-live="polite"></div>
        <div class="card" id="ct_ris"><p class="mut">Carico…</p></div>
        <div class="barra" id="ct_pag" style="margin:14px 0 0;justify-content:center"></div>`;
      const verso = () => { const b = $("#ct_verso"); b.textContent = V.st.verso === "giu" ? "↓ Z-A" : "↑ A-Z"; b.setAttribute("aria-label", V.st.verso === "giu" ? "Ordine decrescente: premi per invertire" : "Ordine crescente: premi per invertire"); };
      verso();
      $("#ct_q").oninput = ritarda(e => { V.q = e.target.value.trim(); azzera(); carica(); });
      $("#ct_et").onclick = () => { V.filtriAperti = !V.filtriAperti; $("#ct_et").setAttribute("aria-expanded", V.filtriAperti); filtri(); };
      $("#ct_col").onclick = apriColonne;
      $("#ct_ord").onchange = e => { V.st.ordine = e.target.value; applica(); };
      $("#ct_verso").onclick = () => { V.st.verso = V.st.verso === "giu" ? "su" : "giu"; verso(); applica(); };
      $("#ct_gr").onchange = e => { V.st.gruppo = e.target.value; applica(); };
      filtri(); salva(); return carica();
    }
    // Dopo ogni cambio della vista: aggiorna l'avviso «Modifiche non salvate» e ricarica.
    const applica = () => { azzera(); salva(); contaFiltri(); return carica(); };
    const contaFiltri = () => { const n = pronte(V.st.filtro).gruppi.reduce((s, g) => s + g.length, 0), e = $("#ct_nf"); if (e) e.innerHTML = n ? " " + pill(n, "verde") : ""; };

    // ---------------------------------------------------------------- filtri a gruppi
    function valoreFiltro(f, c) {
      const a = `data-k="valore" aria-label="Valore per ${esc(f.nome)}"`;
      if (SENZA_VALORE.includes(c.op)) return "";
      if (f.tipo === "data") return GIORNI.includes(c.op) ? `<input type="number" ${a} min="0" max="36500" value="${esc(c.valore)}" placeholder="giorni" style="width:100px">` : `<input type="date" ${a} value="${esc(c.valore)}">`;
      if (f.opzioni.length || ["sino", "scelta", "multipla", "etichette"].includes(f.tipo)) return `<select ${a} style="max-width:220px"><option value="">Scegli…</option>${opzioni(f.opzioni, c.valore)}</select>`;
      return `<input type="text" ${a} value="${esc(c.valore)}" maxlength="200" ${f.tipo === "numero" ? 'inputmode="decimal" style="width:120px"' : 'style="flex:1;min-width:120px"'} placeholder="${f.tipo === "numero" ? "numero" : "testo"}">`;
    }
    function filtri() {
      const box = $("#ct_filtri"); contaFiltri(); if (!box) return;
      if (!V.filtriAperti) { box.innerHTML = ""; return; }
      const gg = V.st.filtro.gruppi, gruppiCampi = [...new Set(V.campi.map(f => f.gruppo))];
      const scegliCampo = scelto => gruppiCampi.map(g => `<optgroup label="${esc(g)}">${opzioni(V.campi.filter(f => f.gruppo === g).map(f => [f.id, f.nome]), scelto)}</optgroup>`).join("");
      box.innerHTML = `<div class="card" id="fl" style="margin-bottom:14px">${gg.length ? gg.map((g, gi) => `${gi ? `<p class="mut" style="margin:8px 0;font-weight:600;text-align:center">oppure</p>` : ""}
          <div data-gruppo="${gi}" style="border:1px solid var(--bordo);border-radius:10px;padding:10px 10px 2px">${g.map((c, ci) => { const f = V.per[c.campo];
            return `<div class="barra" data-cond="${gi}|${ci}" style="margin:0 0 8px"><small class="mut" style="width:12px">${ci ? "e" : ""}</small>
              <select data-k="campo" aria-label="Su quale dato" style="max-width:190px">${scegliCampo(c.campo)}</select>
              <select data-k="op" aria-label="Confronto" style="max-width:210px">${opzioni(f.op.map(o => [o, nomeOp(f, o)]), c.op)}</select>${valoreFiltro(f, c)}
              <button class="b s g" data-via aria-label="Togli questa condizione">✕</button></div>`; }).join("")}
            <div class="barra" style="margin:0 0 8px"><button class="b s" data-piu="${gi}">+ Condizione (e)</button></div></div>`).join("")
          : `<p class="mut" style="margin:0">Nessun filtro: vedi tutti i contatti. Aggiungi una condizione per restringere l’elenco.</p>`}
        <div class="barra" style="margin:12px 0 0"><button class="b s" id="fl_gruppo">${gg.length ? "+ Gruppo (oppure)" : "+ Aggiungi una condizione"}</button>${gg.length ? `<button class="b s g" id="fl_via">Togli tutti i filtri</button>` : ""}
          <small class="mut" style="flex:1;min-width:200px">${gg.length ? "Dentro un riquadro devono valere tutte le condizioni; tra un riquadro e l’altro ne basta uno." : ""}</small></div></div>`;
      const nuova = () => ({campo: "stato", op: "e", valore: ""});
      $("#fl_gruppo").onclick = () => { gg.push([nuova()]); filtri(); salva(); };
      if ($("#fl_via")) $("#fl_via").onclick = () => { V.st.filtro.gruppi = []; filtri(); applica(); };
      $$("[data-piu]", box).forEach(b => b.onclick = () => { gg[+b.dataset.piu].push(nuova()); filtri(); salva(); });
      $$("[data-cond]", box).forEach(r => {
        const [gi, ci] = r.dataset.cond.split("|").map(Number), c = gg[gi][ci];
        $("[data-via]", r).onclick = () => { gg[gi].splice(ci, 1); if (!gg[gi].length) gg.splice(gi, 1); filtri(); applica(); };
        $('[data-k="campo"]', r).onchange = e => { c.campo = e.target.value; c.op = V.per[c.campo].op[0]; c.valore = ""; filtri(); applica(); };
        $('[data-k="op"]', r).onchange = e => { const prima = c.op; c.op = e.target.value; if (GIORNI.includes(prima) !== GIORNI.includes(c.op)) c.valore = ""; filtri(); applica(); };
        const v = $('[data-k="valore"]', r); if (!v) return;
        if (v.tagName === "SELECT" || v.type === "date") v.onchange = () => { c.valore = v.value; applica(); };
        else v.oninput = ritarda(() => { c.valore = v.value; applica(); }, 350);
      });
    }

    // ---------------------------------------------------------------- «Modifiche non salvate»
    function salva() {
      const box = $("#ct_salva"), v = vistaAttiva(); if (!box) return;
      box.innerHTML = (v && v.rotta ? `<div class="avviso">Questa vista usava un campo che è stato eliminato: l’ho tolto dal filtro e dalle colonne. Controlla e premi «Salva».</div>` : "") +
        (sporca() || (v && v.rotta) ? `<div class="avviso" id="sv"><div class="barra" style="margin:0"><b>Modifiche non salvate</b><span class="spazio"></span>
            ${v ? `<button class="b s p" id="sv_salva">Salva</button>` : ""}<button class="b s" id="sv_nuova">Salva come nuova</button>${sporca() ? `<button class="b s g" id="sv_annulla">Annulla le modifiche</button>` : ""}</div></div>`
          : v ? `<div class="barra" style="margin:-6px 0 10px"><small class="mut">Vista salvata${v.creata_da ? " da " + esc(v.creata_da) : ""}: la vedono tutti i colleghi del team.</small><span class="spazio"></span><button class="b s" id="sv_gest">Rinomina, sposta, elimina</button></div>` : "");
      if ($("#sv_salva")) $("#sv_salva").onclick = async () => {
        const r = await api("/api/contatti/viste/" + v.id, {json: {...V.st, filtro: pronte(V.st.filtro)}}); if (r.errore) return avviso(r.errore, "rosso");
        V.viste = r.viste; V.st = salvata(); avviso("Vista salvata"); schede(); filtri(); salva();
      };
      if ($("#sv_nuova")) $("#sv_nuova").onclick = salvaNuova;
      if ($("#sv_annulla")) $("#sv_annulla").onclick = () => { V.st = salvata(); azzera(); tutto(); };
      if ($("#sv_gest")) $("#sv_gest").onclick = gestisci;
    }
    function salvaNuova() {
      const box = dialogo(`<form id="vn" novalidate><h2>Salva come vista nuova</h2><p class="mut" style="margin:4px 0 12px">Salvo i filtri, le colonne, l’ordine e il raggruppamento che vedi adesso. La vista compare in alto per tutto il team.</p>
        <label class="c">Nome della vista<input type="text" name="nome" maxlength="40" placeholder="es. Iscritti di Medicina"></label>
        <p class="err" id="vn_err" role="alert" style="min-height:1.4em;margin:10px 0 0"></p>
        <div class="barra" style="margin:6px 0 0;justify-content:flex-end"><button type="button" class="b" data-chiudi>Annulla</button><button class="b p">Salva vista</button></div></form>`);
      $("[name=nome]", box).focus();
      $("#vn").onsubmit = async e => { e.preventDefault();
        const r = await api("/api/contatti/viste", {json: {...V.st, filtro: pronte(V.st.filtro), nome: $("[name=nome]", box).value}});
        if (r.errore) { $("#vn_err").textContent = r.errore; return; }
        V.viste = r.viste; V.attiva = r.id; V.st = salvata(); chiudi(); avviso("Vista salvata"); schede(); filtri(); salva();
      };
    }
    function gestisci() {
      const v = vistaAttiva(), i = V.viste.indexOf(v);
      const box = dialogo(`<form id="vg" novalidate><h2>La vista «${esc(v.nome)}»</h2>
        <label class="c" style="margin-top:12px">Nome<input type="text" name="nome" maxlength="40" value="${esc(v.nome)}"></label>
        <p class="err" id="vg_err" role="alert" style="min-height:1.4em;margin:10px 0 0"></p>
        <div class="barra" style="margin:6px 0 0"><button type="button" class="b" id="vg_sx" ${i ? "" : "disabled"}>‹ Sposta prima</button><button type="button" class="b" id="vg_dx" ${i < V.viste.length - 1 ? "" : "disabled"}>Sposta dopo ›</button>
          <button type="button" class="b r" id="vg_el">Elimina</button><span class="spazio"></span><button type="button" class="b" data-chiudi>Chiudi</button><button class="b p">Salva il nome</button></div></form>`);
      $("#vg").onsubmit = async e => { e.preventDefault();
        const r = await api("/api/contatti/viste/" + v.id, {json: {nome: $("[name=nome]", box).value}}); if (r.errore) { $("#vg_err").textContent = r.errore; return; }
        V.viste = r.viste; chiudi(); avviso("Nome cambiato"); schede(); salva(); };
      const sposta = async d => { const ids = V.viste.map(x => x.id); [ids[i], ids[i + d]] = [ids[i + d], ids[i]];
        const r = await api("/api/contatti/viste/ordine", {json: {ids}}); if (r.errore) { $("#vg_err").textContent = r.errore; return; }
        V.viste = r.viste; schede(); gestisci(); };
      $("#vg_sx").onclick = () => sposta(-1); $("#vg_dx").onclick = () => sposta(1);
      $("#vg_el").onclick = async () => { if (!await conferma(`Eliminare la vista «${v.nome}»? I contatti restano dove sono: sparisce solo l’elenco salvato, per tutti.`, "Elimina")) return;
        const r = await api("/api/contatti/viste/" + v.id, {method: "DELETE"}); if (r.errore) { $("#vg_err").textContent = r.errore; return; }
        V.viste = r.viste; V.attiva = 0; V.st = salvata(); chiudi(); avviso("Vista eliminata"); azzera(); tutto(); };
    }

    // ---------------------------------------------------------------- colonne
    function apriColonne() {
      let cols = [...V.st.colonne];
      const nome = k => k === "persona" ? "Persona (cognome e nome)" : V.per[k].nome, tutte = ["persona", ...V.campi.filter(f => f.colonna).map(f => f.id)];
      const box = dialogo(`<h2>Colonne dell’elenco</h2><p class="mut" style="margin:4px 0 10px">Spunta i dati da vedere e mettili in ordine con le frecce. Valgono anche per l’esportazione.</p><div id="cl"></div>
        <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="cl_ok">Applica</button></div>`);
      const disegna = () => {
        $("#cl").innerHTML = `<div class="lista" style="max-height:52vh;overflow-y:auto">${cols.map((k, i) => `<div><label class="cresce" style="display:flex;gap:10px;align-items:center"><input type="checkbox" data-c="${esc(k)}" checked ${k === "persona" ? "disabled" : ""}> ${esc(nome(k))}</label>
            <button class="b s" data-su="${i}" ${i ? "" : "disabled"} aria-label="Sposta prima ${esc(nome(k))}">↑</button><button class="b s" data-giu="${i}" ${i < cols.length - 1 ? "" : "disabled"} aria-label="Sposta dopo ${esc(nome(k))}">↓</button></div>`).join("")}
          ${tutte.filter(k => !cols.includes(k)).map(k => `<div><label class="cresce" style="display:flex;gap:10px;align-items:center"><input type="checkbox" data-c="${esc(k)}"> <span>${esc(nome(k))} <small class="mut">${esc(V.per[k].gruppo)}</small></span></label></div>`).join("")}</div>`;
        $$("[data-c]", box).forEach(c => c.onchange = () => { c.checked ? cols.push(c.dataset.c) : cols = cols.filter(k => k !== c.dataset.c); disegna(); });
        $$("[data-su]", box).forEach(b => b.onclick = () => { const i = +b.dataset.su; [cols[i - 1], cols[i]] = [cols[i], cols[i - 1]]; disegna(); });
        $$("[data-giu]", box).forEach(b => b.onclick = () => { const i = +b.dataset.giu; [cols[i + 1], cols[i]] = [cols[i], cols[i + 1]]; disegna(); });
      };
      disegna();
      $("#cl_ok").onclick = () => { if (cols.length > 20) return avviso("Al massimo 20 colonne: togline qualcuna.", "rosso"); V.st.colonne = cols; chiudi(); salva(); carica(); };
    }

    // ---------------------------------------------------------------- risultati
    const corpo = altro => ({q: V.q, filtro: pronte(V.st.filtro), colonne: V.st.colonne, ordine: V.st.ordine, verso: V.st.verso, gruppo: V.st.gruppo, pagina: V.pagina, per: 25, ...altro});
    const DATE = ["creato", "aggiornato", "ultima_attivita"];
    function cella(c, k) {
      if (k === "persona") return `<a href="#contatti/${c.id}" style="font-weight:600;text-decoration:none;overflow-wrap:anywhere">${esc(nomeDi(c))}</a>`;
      if (k === "stato") return pill(STATI[c.stato] || c.stato, TONO[c.stato]);
      if (k === "etichette") return c.etichette.map(pillEt).join(" ");
      if (DATE.includes(k)) return esc(data(c[k]));
      if (k.startsWith("cf_")) { const v = (c.campi || {})[k] || ""; return V.per[k] && V.per[k].tipo_campo === "web" ? linkWeb(v) : `<span style="white-space:pre-wrap">${esc(v.length > 120 ? v.slice(0, 120) + "…" : v)}</span>`; }
      return esc(c[k] || "");
    }
    const tabella = (cc, cols) => `<div class="tw"><table><tr><th style="width:30px"><input type="checkbox" data-pag aria-label="Scegli tutte le righe di questa tabella" ${cc.length && cc.every(c => tuttiFiltro || scelti.has(c.id)) ? "checked" : ""}></th>${cols.map(k => `<th>${esc(k === "persona" ? "Persona" : V.per[k].nome)}</th>`).join("")}</tr>
      ${cc.map(c => `<tr><td><input type="checkbox" data-sel="${c.id}" ${tuttiFiltro || scelti.has(c.id) ? "checked" : ""} aria-label="Scegli ${esc(nomeDi(c))}"></td>${cols.map(k => `<td>${cella(c, k)}</td>`).join("")}</tr>`).join("")}</table></div>`;

    async function carica() {
      const mio = ++giro, d = await api("/api/contatti/cerca", {json: corpo()});
      if (mio !== giro || !$("#ct_ris")) return;
      if (d.errore) { $("#ct_ris").innerHTML = `<div class="avviso rosso" style="margin:0">${esc(d.errore)}</div>`; $("#ct_pag").innerHTML = ""; return; }
      ultimo = d; if (d.pagina) V.pagina = d.pagina; mostra();
    }
    function mostra() {
      const d = ultimo, ris = $("#ct_ris"), cols = d.colonne.filter(k => k === "persona" || V.per[k]), filtrato = V.q || pronte(V.st.filtro).gruppi.length;
      if (!d.in_archivio) {
        ris.innerHTML = vuoto("Ancora nessun contatto", "Aggiungi la prima persona a mano, oppure carica un elenco da Excel salvato come CSV.") +
          `<div class="barra" style="justify-content:center;margin:0 0 20px"><button class="b p" id="v_nuovo">+ Nuovo contatto</button><button class="b" id="v_imp">Importa un elenco</button></div>`;
        $("#v_nuovo").onclick = () => $("#ct_nuovo").click(); $("#v_imp").onclick = () => $("#ct_imp").click();
      } else if (!d.totale) {
        ris.innerHTML = vuoto("Nessun contatto con questi filtri", "Prova con meno parole o togli una condizione.") +
          `<div class="barra" style="justify-content:center;margin:0 0 20px"><button class="b" id="v_via">Togli ricerca e filtri</button></div>`;
        $("#v_via").onclick = () => { V.q = ""; V.st.filtro.gruppi = []; azzera(); tutto(); };
      } else {
        const conto = `<div class="barra" style="margin:0 4px 6px"><small class="mut">${piu(d.totale, "contatto", "contatti")}${filtrato ? ` su ${d.in_archivio}` : ""}</small></div>`;
        ris.innerHTML = conto + (d.gruppi ? d.gruppi.map((g, i) => `<div data-sez="${i}" style="margin-top:${i ? 18 : 4}px"><h3 style="margin:0 4px 6px;overflow-wrap:anywhere">${esc(g.etichetta)} ${pill(g.n)}</h3>${tabella(g.contatti, cols)}
            ${g.n > g.contatti.length ? `<div class="barra" style="margin:8px 0 0;justify-content:center"><button class="b s" data-altri="${i}">Mostra altri (${g.contatti.length} di ${g.n})</button></div>` : ""}</div>`).join("") +
            (d.altri_gruppi ? `<p class="mut" style="margin:14px 4px 0">Ci sono altre ${d.altri_gruppi} sezioni più piccole: restringi l’elenco con un filtro per vederle.</p>` : "") : tabella(d.contatti, cols));
        $$("[data-sel]", ris).forEach(c => c.onchange = () => { const id = +c.dataset.sel;
          if (tuttiFiltro) { tuttiFiltro = false; $$("[data-sel]", ris).forEach(x => scelti.add(+x.dataset.sel)); }
          c.checked ? scelti.add(id) : scelti.delete(id); $$(`[data-sel="${id}"]`, ris).forEach(x => x.checked = c.checked); massa(); });
        $$("[data-pag]", ris).forEach(t => t.onchange = () => { tuttiFiltro = false; $$("[data-sel]", t.closest("table")).forEach(c => { c.checked = t.checked; t.checked ? scelti.add(+c.dataset.sel) : scelti.delete(+c.dataset.sel); }); massa(); });
        $$("[data-altri]", ris).forEach(b => b.onclick = async () => { const g = d.gruppi[+b.dataset.altri]; b.disabled = true; g.pag = (g.pag || 0) + 1;
          const r = await api("/api/contatti/cerca", {json: corpo({gruppo_valore: g.valore, pagina: g.pag})}); if (r.errore) return avviso(r.errore, "rosso");
          g.contatti = g.pag === 1 ? r.contatti : g.contatti.concat(r.contatti); g.n = r.totale; if (ultimo === d && $("#ct_ris")) mostra(); });
      }
      massa();
      const pag = $("#ct_pag");
      pag.innerHTML = !d.gruppi && d.pagine > 1 ? `<button class="b s" id="pg_prima" ${d.pagina <= 1 ? "disabled" : ""}>‹ Precedente</button><span class="mut">Pagina ${d.pagina} di ${d.pagine}</span><button class="b s" id="pg_dopo" ${d.pagina >= d.pagine ? "disabled" : ""}>Successiva ›</button>` : "";
      if (pag.innerHTML) { const vai = n => { V.pagina = n; carica(); window.scrollTo(0, 0); }; $("#pg_prima").onclick = () => vai(d.pagina - 1); $("#pg_dopo").onclick = () => vai(d.pagina + 1); }
    }

    // ---------------------------------------------------------------- azioni in blocco
    function massa() {
      const box = $("#ct_massa"), n = tuttiFiltro ? ultimo.totale : scelti.size; if (!box) return;
      if (!n || !ultimo.totale) { box.innerHTML = ""; return; }
      box.innerHTML = `<div class="avviso verde" id="ms"><div class="barra" style="margin:0"><b>${tuttiFiltro ? `Tutti i ${ultimo.totale} risultati` : piu(n, "contatto scelto", "contatti scelti")}</b>
        ${!tuttiFiltro && ultimo.totale > scelti.size ? `<button class="b s" id="ms_tutti">Scegli tutti i ${ultimo.totale} risultati</button>` : ""}<span class="spazio"></span>
        <button class="b s" data-bl="etichetta_aggiungi">Aggiungi etichetta</button><button class="b s" data-bl="etichetta_togli">Togli etichetta</button><button class="b s" data-bl="stato">Cambia stato</button>
        <button class="b s" data-bl="campo">Imposta un campo</button><button class="b s" data-bl="esporta">Esporta CSV</button>${admin ? `<button class="b s r" data-bl="elimina">Elimina</button>` : ""}<button class="b s g" id="ms_no">Annulla</button></div></div>`;
      if ($("#ms_tutti")) $("#ms_tutti").onclick = () => { tuttiFiltro = true; $$("#ct_ris [data-sel], #ct_ris [data-pag]").forEach(c => c.checked = true); massa(); };
      $("#ms_no").onclick = () => { scelti.clear(); tuttiFiltro = false; mostra(); };
      $$("[data-bl]", box).forEach(b => b.onclick = () => blocco(b.dataset.bl, n));
    }
    async function fatto(r, frase) {
      avviso(frase + (r.saltati ? ` · ${r.saltati} ${r.saltati === 1 ? "saltato" : "saltati"}` : "")); azzera(); await catalogo(); filtri(); carica();
    }
    async function blocco(az, n) {
      const sel = selezione(), quanti = piu(n, "contatto", "contatti");
      if (az === "esporta") return scarica("/api/contatti/blocco/esporta", {...sel, colonne: V.st.colonne, ordine: V.st.ordine, verso: V.st.verso}, "contatti.csv");
      if (az === "elimina") {
        if (!await conferma(`Eliminare ${quanti}? Spariscono anche le loro note, le etichette, la cronologia e i campi compilati. Chi ha un profilo sulla piattaforma non viene eliminato. Non si può annullare.`, `Elimina ${quanti}`)) return;
        const r = await api("/api/contatti/blocco", {json: {...sel, azione: "elimina", quanti: n}});
        if (r.errore) { avviso(r.errore, "rosso"); azzera(); return carica(); }
        return fatto(r, `${piu(r.fatti, "contatto eliminato", "contatti eliminati")}`);
      }
      const personali = V.campi.filter(f => f.id.startsWith("cf_")), etichette = V.per.etichette.opzioni;
      const def = id => ({tipo: V.per[id] ? V.per[id].tipo_campo : "testo", opzioni: V.per[id] && V.per[id].tipo_campo !== "sino" ? V.per[id].opzioni.map(o => o[0]) : []});
      const TITOLO = {etichetta_aggiungi: "Aggiungi un’etichetta", etichetta_togli: "Togli un’etichetta", stato: "Cambia lo stato", campo: "Imposta un campo"};
      const CORPO = {
        etichetta_aggiungi: `<label class="c">Etichetta da aggiungere<input type="text" id="bl_nome" list="bl_dl" maxlength="40" placeholder="es. Assemblea di marzo"></label><datalist id="bl_dl">${etichette.map(e => `<option value="${esc(e[1])}">`).join("")}</datalist>`,
        etichetta_togli: etichette.length ? `<label class="c">Etichetta da togliere<select id="bl_eid"><option value="">Scegli…</option>${opzioni(etichette)}</select></label>` : `<p class="mut">Non c’è ancora nessuna etichetta da togliere.</p>`,
        stato: `<label class="c">Nuovo stato<select id="bl_stato">${opzioni(Object.entries(STATI))}</select></label>`,
        campo: `<label class="c">Quale campo<select id="bl_campo">${opzioni([["uo", "Unità operativa"], ["profilo", "Profilo"], ...personali.map(f => [f.id, f.nome])])}</select></label><div class="c" style="margin-top:12px;font-size:13px;color:var(--mut);font-weight:500">Valore da scrivere a tutti (vuoto = svuota il campo)<div id="bl_val" class="campi" style="grid-template-columns:1fr;margin-top:0"></div></div>`};
      const conAuto = ["etichetta_aggiungi", "stato"].includes(az);
      const box = dialogo(`<form id="bl" novalidate><h2>${TITOLO[az]}</h2><p class="mut" style="margin:4px 0 12px">Riguarda <b>${tuttiFiltro ? `tutti i ${n} risultati dell’elenco` : quanti}</b>.</p>${CORPO[az]}
        ${conAuto ? `<label style="display:flex;gap:8px;align-items:flex-start;margin-top:12px"><input type="checkbox" id="bl_auto" ${n <= V.soglia ? "checked" : ""} style="margin-top:4px"> <span>Fai partire le automazioni collegate, una per contatto${n > V.soglia ? ` <small class="mut">(con più di ${V.soglia} contatti ci vuole tempo: di solito è meglio di no)</small>` : ""}</span></label>` : ""}
        <p class="err" id="bl_err" role="alert" style="min-height:1.4em;margin:10px 0 0"></p>
        <div class="barra" style="margin:6px 0 0;justify-content:flex-end"><button type="button" class="b" data-chiudi>Annulla</button><button class="b p" id="bl_ok">Applica a ${quanti}</button></div></form>`);
      if (az === "campo") { const cambia = () => { $("#bl_val").innerHTML = inputCampo(def($("#bl_campo").value), "", "bl"); }; $("#bl_campo").onchange = cambia; cambia(); }
      const primo = $("input[type=text], select", box); if (primo) primo.focus();
      $("#bl").onsubmit = async e => {
        e.preventDefault();
        const j = {...sel, azione: az};
        if (conAuto) j.automazioni = $("#bl_auto").checked;
        if (az === "etichetta_aggiungi") j.nome = $("#bl_nome").value.trim();
        if (az === "etichetta_togli") j.etichetta_id = ($("#bl_eid") || {}).value || "";
        if (az === "stato") j.stato = $("#bl_stato").value;
        if (az === "campo") { j.campo = $("#bl_campo").value; j.valore = leggiCampo($('[data-campo="bl"]', box)); }
        $("#bl_ok").disabled = true; $("#bl_ok").textContent = "Un momento…";
        const r = await api("/api/contatti/blocco", {json: j});
        if (r.errore) { $("#bl_err").textContent = r.errore; $("#bl_ok").disabled = false; $("#bl_ok").textContent = `Applica a ${quanti}`; return; }
        chiudi();
        fatto(r, {etichetta_aggiungi: `Etichetta aggiunta a ${piu(r.fatti, "contatto", "contatti")}`, etichetta_togli: `Etichetta tolta a ${piu(r.fatti, "contatto", "contatti")}`,
          stato: `Stato cambiato a ${piu(r.fatti, "contatto", "contatti")}`, campo: `Campo impostato a ${piu(r.fatti, "contatto", "contatti")}`}[az]);
      };
    }

    // ---------------------------------------------------------------- scheda «Operazioni»
    async function operazioni() {
      const box = $("#ct_corpo"); box.innerHTML = `<p class="mut">Carico…</p>`;
      const d = await api("/api/contatti/operazioni"); if (!$("#ct_corpo") || V.linguetta !== "operazioni") return;
      if (d.errore) { box.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
      box.innerHTML = `<div class="card"><h2>Operazioni in blocco</h2><p class="mut" style="margin:2px 0 10px">Quello che è stato fatto su tanti contatti insieme: che cosa, a quanti, da chi e quando.</p>
          ${d.operazioni.length ? `<div class="tw"><table><tr><th>Quando</th><th>Che cosa</th><th class="n">Contatti</th><th>Esito</th><th>Chi</th></tr>${d.operazioni.map(o => `<tr><td style="white-space:nowrap">${esc(dataOra(o.quando))}</td>
            <td><b>${esc(o.nome)}</b>${o.dettaglio ? ` <span class="mut">${esc(o.dettaglio)}</span>` : ""}${o.automazioni ? ` ${pill("con automazioni", "blu")}` : ""}</td>
            <td class="n">${o.fatti} su ${o.quanti}${o.saltati ? `<br><small class="mut">${o.saltati} ${o.saltati === 1 ? "saltato" : "saltati"}</small>` : ""}</td>
            <td>${pill(o.esito || "", o.esito === "riuscita" ? "verde" : "rosso")}</td><td>${esc(o.chi || "")}</td></tr>`).join("")}</table></div>`
            : vuoto("Ancora nessuna operazione", "Nell’elenco spunta alcuni contatti (o «Scegli tutti i risultati») e usa i bottoni che compaiono: etichette, stato, campi, esportazione.")}</div>
        <div class="card"><h2>Importazioni</h2><p class="mut" style="margin:2px 0 10px">I file caricati con «Importa»: quante righe avevano e che fine hanno fatto.</p>
          ${d.importazioni.length ? `<div class="tw"><table><tr><th>Quando</th><th>File</th><th class="n">Righe</th><th class="n">Nuovi</th><th class="n">Aggiornati</th><th class="n">Scartati</th><th>Chi</th></tr>${d.importazioni.map(i => `<tr><td style="white-space:nowrap">${esc(dataOra(i.quando))}</td>
            <td style="overflow-wrap:anywhere"><b>${esc(i.file || "")}</b>${i.motivi.length ? `<br><small class="mut">${i.motivi.map(([t, n]) => `${esc(t)}: ${n}`).join(" · ")}</small>` : ""}</td>
            <td class="n">${i.trovati}</td><td class="n">${i.creati}</td><td class="n">${i.aggiornati}</td><td class="n">${i.scartati}</td><td>${esc(i.chi || "")}<br><small class="mut">${i.secondi != null ? String(i.secondi).replace(".", ",") + " s" : ""}</small></td></tr>`).join("")}</table></div>`
            : vuoto("Ancora nessuna importazione", "Con «Importa» carichi un elenco da Excel salvato come CSV: qui resta la traccia di ogni file.")}</div>`;
    }

    const r = await catalogo();
    if (!$("#ct_corpo")) return;
    if (r.errore) { $("#ct_corpo").innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    if (V.linguetta === "operazioni") { schede(); return operazioni(); }
    return tutto();
  }

  // Finestra per creare o modificare un contatto.
  function apriContatto(c, rif, fatto) {
    const nuovo = !c; c = c || {stato: "contatto"};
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

  // ------------------------------------------------------------------ importazione CSV in quattro passi: carica, abbina, anteprima, importa
  // Il file resta nel browser e viene rimandato a ogni passo: sul server non rimane niente finché non si conferma.
  function apriImporta(fatto, storico) {
    let file = null, mappa = null, aggiorna = true, etichetta = "", auto = null, passo = 1;
    const d = dialogo(`<h2>Importa contatti da un file</h2><div class="barra" id="im_passi" style="margin:8px 0 12px" aria-label="A che punto sei"></div><div id="im"></div>`, {largo: true}), box = $("#im", d);
    const PASSI = ["Carica", "Abbina le colonne", "Anteprima", "Importa"];
    const passi = n => { passo = n; $("#im_passi").innerHTML = PASSI.map((t, i) => `<span class="pill ${i + 1 === n ? "verde" : ""}" ${i + 1 === n ? 'aria-current="step"' : ""}>${i + 1}. ${t}</span>`).join(""); };
    const vaiStorico = () => { chiudi(); storico(); };

    function passo1(err) {
      file = mappa = auto = null; passi(1);
      box.innerHTML = `<p class="sotto" style="margin-bottom:12px">Carica un elenco salvato come CSV (da Excel: «Salva con nome» → «CSV»). La prima riga deve avere i nomi delle colonne: vanno bene anche quelli di altri programmi
          (First Name, Last Name, Email, Phone, Tags…). Poi scegli tu a che cosa corrisponde ogni colonna e, prima di scrivere qualcosa, ti mostro che cosa succederà.</p>
        <label class="c">File CSV<input type="file" id="im_f" accept=".csv,.txt,text/csv" style="display:block;margin-top:6px;max-width:100%"></label>
        <p class="err" id="im_err" role="alert" style="min-height:1.4em">${esc(err || "")}</p>
        <div class="barra" style="margin:0"><a class="b g" href="/api/contatti/modello.csv">Scarica un file di esempio</a><button class="b g" id="im_st">Vedi le importazioni passate</button><span class="spazio"></span><button class="b" data-chiudi>Annulla</button></div>`;
      legaChiudi(box); $("#im_st").onclick = vaiStorico;
      $("#im_f").onchange = e => { file = e.target.files[0]; if (file) manda(false, 2); };
    }
    // Manda il file con le scelte fatte fin qui. «poi» è il passo da mostrare se va bene.
    async function manda(conferma, poi) {
      const f = new FormData(); f.append("file", file); f.append("aggiorna", aggiorna ? "1" : "0"); f.append("etichetta", etichetta);
      if (mappa) f.append("mappa", JSON.stringify(mappa)); if (auto !== null) f.append("automazioni", auto ? "1" : "0"); if (conferma) f.append("conferma", "1");
      const ok = $("#im_ok"), testo = ok && ok.textContent; if (ok) { ok.disabled = true; ok.textContent = conferma ? "Importo…" : "Un momento…"; }
      const r = await api("/api/contatti/importa", {body: f});
      if (!$("#im")) return;
      if (r.errore) { if (passo === 1) return passo1(r.errore); $("#im_err").textContent = r.errore; if (ok) { ok.disabled = false; ok.textContent = testo; } return; }
      if (conferma) return passo4(r);
      if (poi === 3 && r.avviso) { passo2(r); $("#im_err").textContent = r.avviso; return; }
      poi === 3 ? passo3(r) : passo2(r);
    }

    function passo2(r) {
      mappa = r.mappa; passi(2);
      const scelte = (h, scelto) => `<option value="">Ignora questa colonna</option>` + r.gruppi_campi.map(g => `<optgroup label="${esc(g.nome)}">${opzioni(g.voci, scelto)}</optgroup>`).join("") +
        (r.puo_creare_campi && h ? `<optgroup label="Non c’è ancora"><option value="nuovo" ${scelto === "nuovo" ? "selected" : ""}>Crea un campo nuovo: «${esc(h)}»</option></optgroup>` : "");
      const riconosciute = Object.keys(r.mappa).length;
      box.innerHTML = `<p class="sotto" style="margin-bottom:10px"><b>${esc(file.name)}</b> · ${piu(r.righe_totali, "riga", "righe")} · ${piu(r.colonne.length, "colonna", "colonne")}, ${riconosciute === r.colonne.length ? "tutte riconosciute" : riconosciute + " riconosciute da sole"}.
          Per ogni colonna del file scegli dove va a finire. Non ho ancora scritto niente.</p>
        <div class="lista" style="max-height:48vh;overflow-y:auto;border:1px solid var(--bordo);border-radius:10px;padding:0 10px">${r.colonne.map((h, i) => { const es = r.esempi[i].filter(Boolean)[0];
          return `<div style="flex-wrap:wrap"><div class="cresce" style="min-width:150px;overflow-wrap:anywhere"><b>${esc(h || "(colonna senza nome)")}</b>${es ? `<br><small class="mut">es. ${esc(es.slice(0, 40))}</small>` : `<br><small class="mut">vuota nelle prime righe</small>`}</div>
            <select data-col="${i}" aria-label="Dove va la colonna ${esc(h || i + 1)}" style="flex:1;min-width:190px;max-width:320px">${scelte(h, r.mappa[i])}</select></div>`; }).join("")}</div>
        <p class="mut" style="margin:8px 0 0;font-size:13px">Chi c’è già viene riconosciuto dalla mail (o dalla matricola, se non ha la mail). Più colonne possono andare tutte nelle etichette.</p>
        <p class="err" id="im_err" role="alert" style="min-height:1.4em;margin:8px 0 0">${esc(r.avviso || "")}</p>
        <div class="barra" style="margin:4px 0 0"><button class="b g" id="im_altro">‹ Cambia file</button><span class="spazio"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="im_ok">Avanti: anteprima ›</button></div>`;
      legaChiudi(box);
      $("#im_altro").onclick = () => passo1();
      $("#im_ok").onclick = () => { mappa = {}; $$("[data-col]", box).forEach(x => { if (x.value) mappa[x.dataset.col] = x.value; }); manda(false, 3); };
    }

    const ESITO = {crea: ["Nuovo", "verde"], aggiorna: ["Da aggiornare", "blu"], uguale: ["C’è già", ""], salta: ["Scartato", "rosso"]};
    function passo3(r) {
      mappa = r.mappa; passi(3);
      const c = r.conti, da = c.crea + c.aggiorna, nomi = {...r.nomi_cambi, uo: "unità operativa"};
      box.innerHTML = `<p class="sotto" style="margin-bottom:10px"><b>${esc(file.name)}</b> · ${piu(r.righe_totali, "riga", "righe")}. Non ho ancora scritto niente: controlla i numeri e conferma.</p>
        <div class="kpi" style="grid-template-columns:repeat(auto-fit,minmax(120px,1fr));margin-bottom:12px"><div class="k bene"><span>Nuovi</span><b>${c.crea}</b></div><div class="k"><span>Da aggiornare</span><b>${c.aggiorna}</b><small>stessa mail</small></div>
          <div class="k"><span>Già presenti</span><b>${c.uguale}</b><small>niente da cambiare</small></div><div class="k ${c.salta ? "attenzione" : ""}"><span>Scartati</span><b>${c.salta}</b></div></div>
        ${r.nuovi_campi.length ? `<div class="avviso verde">Con l’importazione creo ${r.nuovi_campi.length === 1 ? "il campo nuovo" : "i campi nuovi"} ${r.nuovi_campi.map(n => "«" + esc(n) + "»").join(", ")} (testo, nella cartella «Importati»).</div>` : ""}
        ${r.motivi.length ? `<div class="avviso rosso" id="im_motivi"><b>Righe scartate, e perché</b><ul style="margin:4px 0 0;padding-left:20px">${r.motivi.map(([t, n]) => `<li>${piu(n, "riga", "righe")}: ${esc(t)}</li>`).join("")}</ul></div>` : ""}
        ${r.avvisi.length ? `<div class="avviso" id="im_avvisi"><b>Valori che non posso scrivere</b> (la riga entra lo stesso, quel dato resta vuoto)<ul style="margin:4px 0 0;padding-left:20px">${r.avvisi.map(a => `<li>${piu(a.n, "riga", "righe")}: ${esc(a.esempio)}</li>`).join("")}</ul></div>` : ""}
        <div class="campi" style="margin-bottom:12px"><label style="display:flex;gap:8px;align-items:center;color:inherit"><input type="checkbox" id="im_agg" style="width:auto;margin:0" ${aggiorna ? "checked" : ""}> Aggiorna chi c’è già con i dati del file</label>
          <label>Etichetta per tutti (facoltativa)<input type="text" id="im_et" maxlength="40" value="${esc(etichetta)}" placeholder="es. Assemblea di marzo"></label>
          <label class="tutta" style="display:flex;gap:8px;align-items:flex-start;color:inherit"><input type="checkbox" id="im_auto" style="width:auto;margin:4px 0 0" ${r.automazioni ? "checked" : ""}>
            <span>Fai partire le automazioni per ogni contatto importato <small class="mut" style="display:block">${da > r.soglia_automazioni ? `Con più di ${r.soglia_automazioni} contatti di solito è meglio di no: l’importazione resta veloce.` : "Per esempio un messaggio di benvenuto ai nuovi contatti."} La cronologia di ogni contatto viene scritta in ogni caso.</small></span></label></div>
        ${r.righe.length ? `<div class="tw" style="max-height:230px;overflow-y:auto;border:1px solid var(--bordo);border-radius:10px"><table><tr><th>Riga</th><th>Persona</th><th>Che cosa succede</th></tr>
          ${r.righe.map(x => `<tr><td class="n">${x.riga}</td><td><b>${esc(x.nome)}</b>${x.email ? `<br><small class="mut">${esc(x.email)}</small>` : ""}</td>
            <td>${pill(...ESITO[x.azione])} <small class="mut">${esc(x.azione === "aggiorna" ? "cambia: " + x.cambi.map(k => nomi[k] || k).join(", ").toLowerCase() : x.motivo)}</small></td></tr>`).join("")}</table></div>
          ${r.righe_totali > r.righe.length ? `<p class="mut" style="margin:6px 0 0">Vedi le prime ${r.righe.length} righe; l’importazione le prende tutte.</p>` : ""}` : ""}
        <p class="err" id="im_err" role="alert" style="min-height:1.4em;margin:8px 0 0"></p>
        <div class="barra" style="margin:4px 0 0"><button class="b g" id="im_ind">‹ Indietro</button><span class="spazio"></span><button class="b" data-chiudi>Annulla</button>
          <button class="b p" id="im_ok" ${da ? "" : "disabled"}>${da ? `Importa ${piu(da, "contatto", "contatti")}` : "Niente da importare"}</button></div>`;
      legaChiudi(box);
      $("#im_agg").onchange = e => { aggiorna = e.target.checked; manda(false, 3); };
      $("#im_et").onchange = e => { etichetta = e.target.value.trim(); manda(false, 3); };
      $("#im_auto").onchange = e => { auto = e.target.checked; };
      $("#im_ind").onclick = () => passo2(r);
      $("#im_ok").onclick = () => manda(true);
    }

    function passo4(r) {
      passi(4); const c = r.conti;
      box.innerHTML = `<div class="avviso verde" id="im_fatto">Fatto in ${String(r.secondi).replace(".", ",")} secondi: ${piu(c.crea, "contatto nuovo", "contatti nuovi")}, ${piu(c.aggiorna, "aggiornato", "aggiornati")}${c.salta ? `, ${piu(c.salta, "riga scartata", "righe scartate")}` : ""}.
          ${r.nuovi_campi.length ? ` Campi creati: ${r.nuovi_campi.map(n => "«" + esc(n) + "»").join(", ")}.` : ""}${r.automazioni ? " Le automazioni sono partite." : ""}</div>
        <div class="barra" style="margin:0;justify-content:flex-end"><button class="b" id="im_st">Vedi le importazioni</button><button class="b p" data-chiudi>Chiudi</button></div>`;
      legaChiudi(box); $("#im_st").onclick = vaiStorico; fatto();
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
  // Finestra per scrivere i campi personalizzati di un contatto, raggruppati per cartella.
  function apriCampi(d, fatto) {
    const uno = f => f.tipo === "multipla" ? `<div class="tutta"><span class="mut" style="font-size:13px;font-weight:500">${esc(f.nome)}</span>${inputCampo(f, f.valore, f.id)}</div>`
      : `<label ${f.tipo === "lungo" ? 'class="tutta"' : ""}>${esc(f.nome)}${inputCampo(f, f.valore, f.id)}</label>`;
    const box = dialogo(`<form id="kd" novalidate><h2>Altri dati di ${esc(nomeDi(d.contatto))}</h2>
      ${d.campi.map(k => `<h3 style="margin:16px 0 8px">${esc(k.cartella)}</h3><div class="campi">${k.campi.map(uno).join("")}</div>`).join("")}
      <p class="err" id="kd_err" role="alert" style="min-height:1.4em;margin:10px 0 0"></p>
      <div class="barra" style="margin:6px 0 0;justify-content:flex-end"><button type="button" class="b" data-chiudi>Annulla</button><button class="b p" id="kd_ok">Salva</button></div></form>`, {largo: true});
    $("#kd").onsubmit = async e => {
      e.preventDefault(); const valori = {}; $$("[data-campo]", box).forEach(el => valori[el.dataset.campo] = leggiCampo(el));
      $("#kd_ok").disabled = true; const r = await api(`/api/contatti/${d.contatto.id}/campi`, {json: {valori}}); $("#kd_ok").disabled = false;
      if (r.errore) { $("#kd_err").textContent = r.errore; return; }
      chiudi(); avviso("Dati salvati"); fatto();
    };
  }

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
          <div class="card"><div class="barra" style="margin:0"><h2 style="flex:1">Altri dati</h2><button class="b s" id="sc_cmod">Modifica</button></div><div id="sc_campi" style="margin-top:4px"></div></div>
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
      const kk = d.campi || []; $("#sc_cmod").hidden = !kk.length;
      $("#sc_campi").innerHTML = kk.length ? kk.map(k => `<h3 class="mut" style="margin:12px 0 6px;font-size:13px">${esc(k.cartella)}</h3><dl>${k.campi.map(f => `<dt>${esc(f.nome)}</dt><dd>${f.mostra
          ? (f.tipo === "web" ? linkWeb(f.valore) : `<span style="white-space:pre-wrap">${esc(f.mostra)}</span>`) : `<span class="mut">—</span>`}</dd>`).join("")}</dl>`).join("")
        : `<small class="mut">Qui compaiono i campi personalizzati: codice fiscale, comparto, numero di tessera… ${admin ? "Li crei in «Campi e valori», nel menu." : "Li crea l’amministratore in «Campi e valori»."}</small>`;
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
    $("#sc_cmod").onclick = () => apriCampi(d, ricarica);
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
      $$("[data-tutti]", box).forEach(b => b.onclick = () => apriConStato(b.dataset.tutti, q));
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
