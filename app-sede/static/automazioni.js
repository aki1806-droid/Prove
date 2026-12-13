// Automazioni: flussi a nodi con editor visuale (schema su schermo largo, elenco rientrato sul telefono),
// prova a secco, cronologia passo per passo, chi è dentro, da rivedere, credenziali, modelli pronti.
// Inneschi, azioni e tipi di passo arrivano da /api/automazioni/flussi/catalogo: qui non c'è scritto il nome di nessun modulo.
"use strict";
(() => {
  const {$, $$, esc, api, dataOra, avviso, dialogo, chiudi, conferma, pill, vuoto} = App;
  let cat = null, casa = null, radice = null, scheda = "flussi", filtro = {q: "", cartella: ""};
  const B = "/api/automazioni";
  const breve = (t, n = 60) => { t = String(t ?? ""); return t.length > n ? t.slice(0, n - 1) + "…" : t; };
  const copia = x => JSON.parse(JSON.stringify(x));
  const json = x => esc(typeof x === "string" ? x : JSON.stringify(x ?? {}, null, 1));
  const scelte = p => (p.scelte || []).map(s => Array.isArray(s) ? [String(s[0]), String(s[1] ?? s[0])]
    : s && typeof s === "object" ? [String(s.valore ?? s.id ?? ""), String(s.etichetta ?? s.nome ?? s.valore ?? "")] : [String(s), String(s)]);
  const nomeCampo = c => String(c).replace(/_id$/, "").replace(/_/g, " ");
  const innesco = n => cat.inneschi.find(i => i.nome === n);
  const azione = n => cat.azioni.find(a => a.nome === n);
  const opzioni = (coppie, v, primo) => (primo !== undefined ? `<option value="">${esc(primo)}</option>` : "") +
    coppie.map(([k, t]) => `<option value="${esc(k)}" ${String(k) === String(v ?? "") ? "selected" : ""}>${esc(t)}</option>`).join("");

  // Lo stile dell'editor: solo forme e misure, i colori sono quelli comuni di app.css.
  function stile() {
    if ($("#au_stile")) return;
    const s = document.createElement("style"); s.id = "au_stile";
    s.textContent = `
.auf-tela{position:relative;height:calc(100vh - 290px);min-height:440px;background-color:var(--bg);background-image:radial-gradient(var(--bordo) 1.2px,transparent 1.2px);background-size:22px 22px;border:1px solid var(--bordo);border-radius:var(--r);overflow:hidden;touch-action:none;cursor:grab;user-select:none}
.auf-tela.presa{cursor:grabbing}
.auf-mondo{position:absolute;left:0;top:0;transform-origin:0 0}
.auf-mondo svg{position:absolute;left:0;top:0;width:1px;height:1px;overflow:visible;pointer-events:none}
.auf-mondo path{fill:none;stroke:var(--mut);stroke-width:1.6}
.auf-n{position:absolute;width:230px;height:64px;background:var(--card);border:1px solid var(--bordo);border-left:5px solid var(--verde);border-radius:12px;padding:8px 10px;box-shadow:0 1px 2px rgba(16,24,21,.06);cursor:pointer;font-size:13px;line-height:1.3;overflow:visible}
.auf-n:hover{border-color:var(--verde)}.auf-n.guasto{border-color:var(--rosso);background:var(--rosso2)}
.auf-n b,.auf-riga b{display:block;font-size:13.5px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.auf-n span{display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden;color:var(--mut);font-size:12.5px}
.auf-n[data-fam=inn],.auf-riga[data-fam=inn]{border-left-color:var(--oro)}
.auf-n[data-fam=log],.auf-riga[data-fam=log]{border-left-color:var(--blu)}
.auf-n[data-fam=est],.auf-riga[data-fam=est]{border-left-color:var(--rosso)}
.auf-n[data-fam=fin],.auf-riga[data-fam=fin]{border-left-color:var(--mut)}
.auf-n em{position:absolute;right:8px;top:-10px;font-style:normal;font-size:11px;font-weight:700;background:var(--verde2);color:var(--verde);border:1px solid var(--bordo);border-radius:999px;padding:0 7px;line-height:17px;white-space:nowrap}
.auf-n em.male{background:var(--rosso2);color:var(--rosso)}
.auf-piu{position:absolute;width:24px;height:24px;border-radius:50%;border:1px solid var(--bordo);background:var(--card);color:var(--verde);font:700 16px/1 Inter,system-ui;display:grid;place-items:center;cursor:pointer;transform:translate(-50%,-50%);padding:0}
.auf-piu:hover{border-color:var(--verde);background:var(--verde2)}
.auf-et{position:absolute;transform:translate(-50%,-50%);font-size:11.5px;font-weight:600;background:var(--card);border:1px solid var(--bordo);border-radius:999px;padding:0 7px;color:var(--mut);white-space:nowrap;pointer-events:none}
.auf-mini{position:absolute;right:10px;bottom:10px;width:150px;height:96px;background:var(--card);border:1px solid var(--bordo);border-radius:8px;overflow:hidden;cursor:pointer}
.auf-mini i{position:absolute;background:var(--verde);border-radius:2px;opacity:.5}.auf-mini u{position:absolute;border:1.5px solid var(--oro);border-radius:2px}
.auf-zoom{position:absolute;left:10px;bottom:10px;display:flex;gap:4px}
.auf-lista{max-width:640px}
.auf-riga{display:flex;gap:10px;align-items:center;width:100%;text-align:left;background:var(--card);border:1px solid var(--bordo);border-left:5px solid var(--verde);border-radius:12px;padding:9px 11px;font:inherit;font-size:13.5px;color:var(--ink);cursor:pointer;min-width:0}
.auf-riga.guasto{border-color:var(--rosso);background:var(--rosso2)}
.auf-riga>span:first-child{flex:1;min-width:0}.auf-riga small{display:block;overflow-wrap:anywhere;line-height:1.3}
.auf-ramo{margin:6px 0 6px 6px;padding:2px 0 2px 12px;border-left:2px dashed var(--bordo)}
.auf-ramo>h4{margin:4px 0 0;font-size:12px;text-transform:uppercase;letter-spacing:.05em;color:var(--mut)}
.auf-tra{display:flex;justify-content:center;padding:4px 0}.auf-tra .auf-piu{position:static;transform:none;width:28px;height:28px}
.auf-reg{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr) minmax(0,1fr) auto;gap:6px;margin-bottom:6px;align-items:center}
.auf-reg.due2{grid-template-columns:minmax(0,1fr) minmax(0,1.4fr) auto}
.auf-reg input,.auf-reg select,.auf-reg textarea{width:100%;min-width:0}
.auf-gr{border:1px dashed var(--bordo);border-radius:10px;padding:8px;margin-bottom:6px}
.auf-json{background:var(--grigio2);border-radius:8px;padding:8px;font:12px/1.45 ui-monospace,Menlo,Consolas,monospace;white-space:pre-wrap;overflow-wrap:anywhere;max-height:220px;overflow:auto;margin:4px 0 8px}
.auf-chip{display:inline-block;margin:2px 4px 2px 0;padding:1px 8px;border-radius:999px;border:1px solid var(--bordo);background:var(--card);font:12px ui-monospace,Menlo,Consolas,monospace;color:var(--ink);cursor:pointer}
.auf-chip:hover{border-color:var(--verde)}
.auf-sez{margin:16px 0 6px;font-size:14px}
.auf-passo{border:1px solid var(--bordo);border-radius:10px;padding:8px 10px;margin-bottom:8px}.auf-passo summary{cursor:pointer;overflow-wrap:anywhere}
.auf-tavolozza{display:grid;grid-template-columns:repeat(auto-fill,minmax(190px,1fr));gap:8px}
.auf-tavolozza .b{white-space:normal;text-align:left;justify-content:flex-start}
.auf-nome{overflow-wrap:anywhere}
@media(max-width:560px){.auf-reg,.auf-reg.due2{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}}`;
    document.head.appendChild(s);
  }

  const STATI = {coda: ["in fila", "blu"], in_corso: ["in corso", "blu"], attesa: ["in attesa", "oro"], finita: ["finita", "verde"], errore: ["errore", "rosso"],
    annullata: ["annullata", ""], da_rivedere: ["da rivedere", "rosso"]};
  const STATI_PASSO = {ok: ["fatto", "verde"], errore: ["errore", "rosso"], incerto: ["esito incerto", "rosso"], attesa: ["in attesa", "oro"], saltato: ["saltato", ""],
    interrotto: ["interrotto", "rosso"], in_partenza: ["in partenza", "blu"], in_corso: ["in corso", "blu"]};
  const MODI = {evento: "da sola", orario: "a orario", data: "per una data", webhook: "da webhook", mano: "a mano", flusso: "da un altro flusso", prova: "prova", automatica: "da sola"};
  const pillStato = s => pill(...(STATI[s] || [s, ""]));

  // Cerca un contatto e lo fa scegliere. el: contenitore; fatto(c | null) viene chiamata a ogni scelta.
  function cercaContatto(el, fatto, nota = "Cerca per nome, cognome o mail") {
    let scelto = null, tempo = null;
    el.innerHTML = `<label class="c">${esc(nota)}<input type="search" data-cq placeholder="Es. Rossi" autocomplete="off"></label><div class="lista" data-cr style="margin-top:4px"></div>`;
    const q = $("[data-cq]", el), ris = $("[data-cr]", el);
    const mostra = cc => {
      ris.innerHTML = scelto ? `<div><span class="avatar" aria-hidden="true">${esc(App.iniziali(scelto.nome + " " + scelto.cognome))}</span><span class="cresce"><b>${esc(scelto.nome)} ${esc(scelto.cognome)}</b><br><small>${esc(scelto.email || "senza mail")}</small></span><button class="b s" data-cx>Cambia</button></div>`
        : cc === null ? "" : cc.length ? cc.map(c => `<button class="b g" style="width:100%;justify-content:flex-start;text-align:left;white-space:normal" data-cc="${c.id}"><span class="cresce"><b>${esc(c.nome)} ${esc(c.cognome)}</b> <small>${esc(c.email || "senza mail")}</small></span></button>`).join("")
        : `<small style="padding:8px 4px">Nessun contatto con questo nome. Controlla come è scritto, o aggiungilo dai Contatti.</small>`;
      if (scelto) $("[data-cx]", el).onclick = () => { scelto = null; fatto(null); mostra(null); q.focus(); };
      else $$("[data-cc]", el).forEach(x => x.onclick = () => { scelto = cc.find(c => c.id === +x.dataset.cc); fatto(scelto); mostra(null); });
    };
    q.oninput = () => { clearTimeout(tempo); const t = q.value.trim(); if (scelto) return; if (t.length < 2) return mostra(null);
      tempo = setTimeout(async () => { const r = await api(B + "/contatti?q=" + encodeURIComponent(t)); if (!scelto && q.isConnected && q.value.trim() === t) mostra(r.contatti || []); }, 220); };
  }

  // ---------------------------------------------------------------- la pagina principale, a schede
  const SCHEDE = [["flussi", "Flussi"], ["cronologia", "Cronologia"], ["dentro", "Dentro ora"], ["rivedere", "Da rivedere"], ["modelli", "Modelli pronti"], ["credenziali", "Credenziali"]];

  async function paginaCasa() {
    const r = await api(B + "/flussi");
    if (r.errore) { radice.innerHTML = `<h1>Automazioni</h1><div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    casa = r; App.conto("automazioni", r.da_rivedere || 0);
    radice.innerHTML = `<h1>Automazioni</h1>
      <p class="sotto">Le cose ripetitive le fa la piattaforma. Un flusso dice quando partire (un evento, un orario, una data, un webhook) e che cosa fare, passo dopo passo, anche con attese e bivi.</p>
      ${r.fermo ? `<div class="avviso rosso" id="au_fermo"><b>Automazioni ferme.</b> Non parte niente e niente va avanti; chi era in attesa resta dov'è. <button class="b s" data-ferma="0">Riaccendi tutto</button></div>` : ""}
      <div class="schede" role="tablist">${SCHEDE.map(([k, t]) => `<button role="tab" data-scheda="${k}" class="${scheda === k ? "on" : ""}" aria-selected="${scheda === k}">${esc(t)}${k === "rivedere" && r.da_rivedere ? " (" + r.da_rivedere + ")" : ""}</button>`).join("")}</div>
      <div id="au_corpo"></div>`;
    $$("[data-scheda]", radice).forEach(b => b.onclick = () => { scheda = b.dataset.scheda; history.replaceState(null, "", "#automazioni" + (scheda === "flussi" ? "" : "/" + scheda)); paginaCasa(); });
    const f = $("[data-ferma]", radice); if (f) f.onclick = () => ferma(false);
    const c = $("#au_corpo");
    ({flussi: schedaFlussi, cronologia: schedaCronologia, dentro: schedaDentro, rivedere: schedaRivedere, modelli: schedaModelli, credenziali: schedaCredenziali}[scheda] || schedaFlussi)(c);
  }

  async function ferma(si) {
    if (si && !await conferma("Fermare tutte le automazioni? Non partirà più niente e niente andrà avanti finché non le riaccendi. Chi è in attesa resta dov'è.", "Ferma tutto")) return;
    const r = await api(B + "/ferma", {json: {fermo: si}});
    if (r.errore) return avviso(r.errore, "rosso");
    avviso(si ? "Automazioni ferme" : "Automazioni riaccese"); paginaCasa();
  }

  function schedaFlussi(c) {
    const tutti = casa.flussi, q = filtro.q.toLowerCase();
    const ff = tutti.filter(f => (!filtro.cartella || f.cartella === filtro.cartella) && (!q || (f.nome + " " + f.note + " " + f.inneschi.join(" ")).toLowerCase().includes(q)));
    const attivi = tutti.filter(f => f.stato === "attivo").length;
    c.innerHTML = `<div class="barra"><button class="b p" id="au_nuova">Nuovo flusso</button><button class="b" id="au_importa">Importa</button>
        <input type="search" id="au_q" placeholder="Cerca un flusso" value="${esc(filtro.q)}" aria-label="Cerca un flusso" style="flex:1;min-width:130px;max-width:260px">
        ${casa.cartelle.length ? `<select id="au_cart" aria-label="Cartella">${opzioni(casa.cartelle.map(x => [x, x]), filtro.cartella, "Tutte le cartelle")}</select>` : ""}
        <span class="spazio"></span><span class="mut">${tutti.length ? `${attivi} ${attivi === 1 ? "attivo" : "attivi"} su ${tutti.length}` : ""}</span>
        ${casa.fermo ? "" : `<button class="b s r" data-ferma="1">Ferma tutto</button>`}</div>
      <input type="file" id="au_file" accept=".json,application/json" hidden>
      <div id="au_elenco">${ff.length ? ff.map(f => `<div class="card" data-f="${f.id}">
          <div class="barra" style="margin:0 0 6px"><h3 class="auf-nome" style="flex:1;min-width:0">${esc(f.nome)}</h3>
            ${f.cartella ? pill(f.cartella, "blu") : ""}${f.problemi.length ? pill("da completare", "oro") : ""}${f.errori ? pill(f.errori + (f.errori === 1 ? " errore" : " errori"), "rosso") : ""}
            <button class="b s ${f.stato === "attivo" ? "on" : ""}" role="switch" aria-checked="${f.stato === "attivo"}" data-int="${f.id}" aria-label="${f.stato === "attivo" ? "Attivo: premi per metterlo in bozza" : "In bozza: premi per attivarlo"}">${f.stato === "attivo" ? "● Attivo" : "○ Bozza"}</button></div>
          <p style="margin:0 0 6px;overflow-wrap:anywhere"><b>Quando</b> ${f.inneschi.length ? f.inneschi.map(x => esc(x.charAt(0).toLowerCase() + x.slice(1))).join(" <span class=\"mut\">oppure</span> ") : `<span class="mut">manca l'innesco</span>`}
            <b>→</b> ${f.passi} ${f.passi === 1 ? "passo" : "passi"}</p>
          ${f.note ? `<p class="mut" style="margin:0 0 6px;font-size:13.5px;overflow-wrap:anywhere">${esc(f.note)}</p>` : ""}
          ${f.problemi.length ? `<div class="avviso" style="margin-bottom:8px">${esc(f.problemi[0])}</div>` : ""}
          <p class="mut" style="margin:0 0 10px;font-size:13.5px">${f.partite ? `Partito ${f.partite} ${f.partite === 1 ? "volta" : "volte"}` : "Mai partito"}${f.dentro ? ` · ${f.dentro} ${f.dentro === 1 ? "persona dentro" : "persone dentro"} adesso` : ""} · modificato ${esc(dataOra(f.aggiornato))}</p>
          <div class="barra" style="margin:0"><button class="b s p" data-apri="${f.id}">Apri</button><button class="b s" data-prova="${f.id}">Prova</button>
            ${f.manuale && f.stato === "attivo" ? `<button class="b s" data-avvia="${f.id}">Avvia su…</button>` : ""}
            <button class="b s" data-dup="${f.id}">Duplica</button><a class="b s" href="${B}/flussi/${f.id}/esporta" download>Esporta</a>
            <span class="spazio"></span><button class="b s r" data-del="${f.id}">Elimina</button></div>
        </div>`).join("") : `<div class="card">${tutti.length ? vuoto("Nessun flusso con questa ricerca", "Cambia le parole o la cartella.") : vuoto("Ancora nessun flusso", "Premi «Nuovo flusso», oppure parti da uno dei «Modelli pronti»: lo guardi, lo adatti e lo attivi tu.")}</div>`}</div>`;
    $("#au_nuova").onclick = nuovoFlusso;
    $("#au_importa").onclick = () => $("#au_file").click();
    $("#au_file").onchange = importa;
    $("#au_q").oninput = e => { filtro.q = e.target.value; const pos = e.target.selectionStart; schedaFlussi(c); const i = $("#au_q"); i.focus(); i.setSelectionRange(pos, pos); };
    const sc = $("#au_cart"); if (sc) sc.onchange = () => { filtro.cartella = sc.value; schedaFlussi(c); };
    const fm = $("[data-ferma]", c); if (fm) fm.onclick = () => ferma(true);
    const uno = id => tutti.find(x => x.id === +id);
    $$("[data-apri]", c).forEach(b => b.onclick = () => App.vai("automazioni", "flusso/" + b.dataset.apri));
    $$("[data-prova]", c).forEach(b => b.onclick = () => provaFlusso(+b.dataset.prova, null));
    $$("[data-avvia]", c).forEach(b => b.onclick = () => avviaSu(uno(b.dataset.avvia)));
    $$("[data-int]", c).forEach(b => b.onclick = async () => {
      const f = uno(b.dataset.int); b.disabled = true;
      const r = await api(`${B}/flussi/${f.id}/stato`, {json: {stato: f.stato === "attivo" ? "bozza" : "attivo"}});
      if (r.errore) { b.disabled = false; return avviso(r.errore, "rosso"); }
      avviso(f.stato === "attivo" ? "Flusso messo in bozza: non parte più" : "Flusso attivo"); paginaCasa();
    });
    $$("[data-dup]", c).forEach(b => b.onclick = async () => {
      const r = await api(`${B}/flussi/${b.dataset.dup}/duplica`, {method: "POST"});
      if (r.errore) return avviso(r.errore, "rosso");
      avviso("Copia creata, in bozza"); App.vai("automazioni", "flusso/" + r.id);
    });
    $$("[data-del]", c).forEach(b => b.onclick = async () => {
      const f = uno(b.dataset.del);
      if (!await conferma(`Eliminare il flusso «${f.nome}»? Non partirà più${f.dentro ? ` e chi è dentro adesso (${f.dentro}) viene tolto` : ""}. La cronologia resta.`, "Elimina")) return;
      const r = await api(`${B}/flussi/${f.id}`, {method: "DELETE"});
      if (r.errore) return avviso(r.errore, "rosso");
      avviso("Flusso eliminato"); paginaCasa();
    });
  }

  function nuovoFlusso() {
    const d = dialogo(`<div class="barra"><h2 style="flex:1">Nuovo flusso</h2><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <label class="c">Nome (per riconoscerlo nell'elenco)<input type="text" id="au_nn" maxlength="80" placeholder="Es. Benvenuto ai nuovi soci"></label>
      <p class="mut" style="margin:10px 0 0;font-size:13.5px">Nasce vuoto e in bozza: aggiungi l'innesco e i passi, provalo e poi attivalo. Se preferisci partire da un esempio, guarda i «Modelli pronti».</p>
      <div class="err" id="au_ne" role="alert" style="margin-top:10px"></div>
      <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="au_nc">Crea e apri</button></div>`);
    const crea = async () => {
      const r = await api(B + "/flussi", {json: {nome: $("#au_nn", d).value}});
      if (r.errore) { $("#au_ne", d).textContent = r.errore; return; }
      chiudi(); App.vai("automazioni", "flusso/" + r.id);
    };
    $("#au_nc", d).onclick = crea; $("#au_nn", d).onkeydown = e => { if (e.key === "Enter") crea(); }; $("#au_nn", d).focus();
  }

  async function importa(e) {
    const file = e.target.files[0]; e.target.value = "";
    if (!file) return;
    if (file.size > 600000) return avviso("Il file è troppo grande per essere un flusso.", "rosso");
    let dati;
    try { dati = JSON.parse(await file.text()); } catch (x) { return avviso("Questo file non si legge: non è un flusso esportato.", "rosso"); }
    const r = await api(B + "/flussi/importa", {json: {dati}});
    if (r.errore) return avviso(r.errore, "rosso");
    avviso(r.problemi && r.problemi.length ? "Importato in bozza: ci sono cose da completare" : "Flusso importato, in bozza"); App.vai("automazioni", "flusso/" + r.id);
  }

  function avviaSu(f) {
    let ids = [];
    const d = dialogo(`<div class="barra"><h2 style="flex:1">Avvia «${esc(f.nome)}»</h2><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <div class="avviso">Il flusso parte <b>davvero</b> per le persone che scegli. Per vedere soltanto che cosa farebbe usa «Prova».</div>
      <label class="c">Per chi?<select id="au_ac">${opzioni([["uno", "Una persona"], ["etichetta", "Tutti quelli con un'etichetta"]].concat(cat.elenchi.length ? [["elenco", "Un elenco salvato dei contatti"]] : []), "uno")}</select></label>
      <div id="au_ad" style="margin-top:10px"></div>
      <div class="err" id="au_ae" role="alert" style="margin-top:10px"></div>
      <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="au_av">Avvia</button></div>`);
    const sotto = () => { const m = $("#au_ac", d).value, z = $("#au_ad", d); ids = [];
      if (m === "uno") cercaContatto(z, c => ids = c ? [c.id] : []);
      else if (m === "etichetta") z.innerHTML = `<label class="c">Etichetta<select id="au_ax">${opzioni(cat.etichette.map(x => [x, x]), "", cat.etichette.length ? "Scegli…" : "Non ci sono etichette")}</select></label>`;
      else z.innerHTML = `<label class="c">Elenco salvato<select id="au_ax">${opzioni(cat.elenchi.map(x => [x.id, x.nome]), "", "Scegli…")}</select></label>`; };
    $("#au_ac", d).onchange = sotto; sotto();
    $("#au_av", d).onclick = async () => {
      const m = $("#au_ac", d).value, corpo = m === "uno" ? {contatti: ids} : {[m]: $("#au_ax", d).value};
      if (m !== "uno" && !corpo[m]) { $("#au_ae", d).textContent = "Scegli per chi farlo partire."; return; }
      const b = $("#au_av", d); b.disabled = true;
      const r = await api(`${B}/flussi/${f.id}/avvia`, {json: corpo}); b.disabled = false;
      if (r.errore) { $("#au_ae", d).textContent = r.errore; return; }
      chiudi(); avviso(`Partito per ${r.partiti} ${r.partiti === 1 ? "persona" : "persone"}` + (r.saltati ? ` (${r.saltati} saltate: erano già dentro)` : "")); if (!F) paginaCasa();
    };
  }

  // ---- cronologia
  const fc = {flusso: "", esito: "", contatto: "", dal: "", al: "", prove: "", pagina: 0};
  async function schedaCronologia(c) {
    c.innerHTML = `<div class="barra">
        <select id="au_cf" aria-label="Flusso">${opzioni(casa.flussi.map(f => [f.id, f.nome]), fc.flusso, "Tutti i flussi")}</select>
        <select id="au_ce" aria-label="Esito">${opzioni([["finita", "Finite bene"], ["errore", "Con errore"], ["da_rivedere", "Da rivedere"], ["dentro", "Ancora in corso"], ["attesa", "In attesa"], ["annullata", "Annullate"]], fc.esito, "Tutti gli esiti")}</select>
        <input type="search" id="au_cc" placeholder="Contatto" value="${esc(fc.contatto)}" aria-label="Contatto" style="width:140px">
        <label class="mut" style="font-size:13px">dal <input type="date" id="au_cd" value="${esc(fc.dal)}"></label><label class="mut" style="font-size:13px">al <input type="date" id="au_ca" value="${esc(fc.al)}"></label>
        <select id="au_cp" aria-label="Prove">${opzioni([["", "Senza le prove"], ["tutte", "Anche le prove"], ["solo", "Solo le prove"]], fc.prove)}</select></div>
      <div class="card" id="au_cl"><p class="mut">Carico…</p></div>`;
    const carica = async () => {
      const p = new URLSearchParams(Object.entries(fc).filter(([, v]) => v !== "" && v !== 0));
      const r = await api(B + "/esecuzioni?" + p), z = $("#au_cl"); if (!z) return;
      if (r.errore) { z.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
      z.innerHTML = r.esecuzioni.length ? `<div class="tw"><table><tr><th>Quando</th><th>Flusso</th><th>Contatto</th><th>Come</th><th>Esito</th><th class="n">Passi</th></tr>
        ${r.esecuzioni.map(e => `<tr class="clic" data-e="${e.id}" tabindex="0"><td style="white-space:nowrap">${esc(dataOra(e.creata))}</td><td>${esc(e.flusso)}</td><td>${esc(e.contatto || "—")}</td>
          <td>${esc(MODI[e.modo] || e.modo)}${e.secco ? " " + pill("prova", "blu") : ""}</td>
          <td>${pillStato(e.stato)}${e.stato === "attesa" && e.scadenza ? ` <small>fino al ${esc(dataOra(e.scadenza))}</small>` : ""}${e.errore ? `<div class="err" style="overflow-wrap:anywhere">${esc(breve(e.errore, 140))}</div>` : ""}</td>
          <td class="n">${e.passi}</td></tr>`).join("")}</table></div>
        <div class="barra" style="margin:10px 0 0"><button class="b s" id="au_ci" ${r.pagina ? "" : "disabled"}>← Più recenti</button><span class="spazio"></span><button class="b s" id="au_cs" ${r.altre ? "" : "disabled"}>Più vecchie →</button></div>`
        : vuoto("Nessuna esecuzione con questi filtri", "Quando un flusso parte, qui trovi che cosa ha fatto, passo per passo.");
      $$("[data-e]", z).forEach(t => { t.onclick = () => dettaglio(+t.dataset.e, carica); t.onkeydown = e => { if (e.key === "Enter") t.click(); }; });
      const i = $("#au_ci"), s = $("#au_cs"); if (i) i.onclick = () => { fc.pagina--; carica(); }; if (s) s.onclick = () => { fc.pagina++; carica(); };
    };
    [["au_cf", "flusso"], ["au_ce", "esito"], ["au_cc", "contatto"], ["au_cd", "dal"], ["au_ca", "al"], ["au_cp", "prove"]].forEach(([id, k]) => $("#" + id).onchange = e => { fc[k] = e.target.value; fc.pagina = 0; carica(); });
    carica();
  }

  const htmlPassi = (e, azioni) => e.passi.length ? e.passi.map(p => `<details class="auf-passo" ${p.stato === "errore" || p.stato === "incerto" ? "open" : ""}>
      <summary><b>${esc(p.nome || (cat.tipi[p.tipo] || p.tipo))}</b> ${pill(...(STATI_PASSO[p.stato] || [p.stato, ""]))}${p.tentativo > 1 ? " " + pill("tentativo " + p.tentativo, "oro") : ""}
        ${p.uscita && p.uscita !== "ok" ? `<small> → uscita «${esc(p.uscita)}»</small>` : ""}${p.ms != null ? `<small> · ${p.ms} ms</small>` : ""}
        <div class="${p.errore ? "err" : "mut"}" style="font-size:13.5px">${esc(p.errore || (p.risultato || {}).testo || "")}</div></summary>
      <small>Che cosa è entrato</small><div class="auf-json">${json(p.ingresso)}</div>
      <small>Che cosa è uscito</small><div class="auf-json">${json(p.risultato)}</div>
      ${azioni && p.tipo !== "innesco" ? `<button class="b s" data-riprova="${p.id}">Riprova da qui</button>` : ""}</details>`).join("")
    : `<p class="mut">Nessun passo registrato.</p>`;

  async function dettaglio(id, poi) {
    const e = await api(`${B}/esecuzioni/${id}`);
    if (e.errore) return avviso(e.errore, "rosso");
    const riprovabile = !e.secco && ["errore", "da_rivedere", "annullata"].includes(e.stato), ferma_ = !e.secco && ["coda", "attesa"].includes(e.stato);
    const d = dialogo(`<div class="barra"><h2 style="flex:1;min-width:0;overflow-wrap:anywhere">${esc(e.flusso)}</h2><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p class="sotto" style="margin-bottom:10px">${pillStato(e.stato)} ${e.secco ? pill("prova a secco", "blu") : ""} ${esc(MODI[e.modo] || e.modo)} · ${esc(dataOra(e.creata))}${e.contatto ? " · " + esc(e.contatto) : ""}${e.scadenza && e.stato === "attesa" ? " · riparte il " + esc(dataOra(e.scadenza)) : ""}</p>
      ${e.guasto ? `<div class="avviso rosso" style="overflow-wrap:anywhere">${esc(e.guasto)}</div>` : ""}
      ${e.stato === "da_rivedere" ? `<div class="avviso">Un passo che manda qualcosa fuori è rimasto a metà (per esempio per un riavvio): non so se è arrivato, quindi non l'ho ripetuto da solo. Controlla e, se serve, premi «Riprova da qui».</div>` : ""}
      <h3 class="auf-sez">Passo per passo</h3>${htmlPassi(e, riprovabile)}
      <details class="auf-passo"><summary>Variabili e dati dell'evento</summary><small>Variabili</small><div class="auf-json">${json(e.variabili)}</div><small>Evento</small><div class="auf-json">${json(e.evento)}</div></details>
      <div class="barra" style="margin:14px 0 0;justify-content:flex-end">${ferma_ ? `<button class="b r" id="au_dx">Annulla questa esecuzione</button>` : ""}<button class="b" data-chiudi>Chiudi</button></div>`, {largo: true});
    $$("[data-riprova]", d).forEach(b => b.onclick = async () => {
      const r = await api(`${B}/esecuzioni/${id}/riprova`, {json: {passo: +b.dataset.riprova}});
      if (r.errore) return avviso(r.errore, "rosso");
      avviso("Rimessa in fila: riparte da quel passo"); chiudi(); if (poi) poi();
    });
    const x = $("#au_dx", d); if (x) x.onclick = async () => {
      const r = await api(`${B}/esecuzioni/${id}/annulla`, {method: "POST"});
      if (r.errore) return avviso(r.errore, "rosso");
      avviso("Esecuzione annullata"); chiudi(); if (poi) poi();
    };
  }

  async function schedaDentro(c) {
    c.innerHTML = `<p class="mut">Carico…</p>`;
    const r = await api(B + "/dentro");
    if (r.errore) { c.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    c.innerHTML = `<p class="sotto">Le persone che in questo momento stanno percorrendo un flusso: di solito sono ferme a un'attesa.</p><div class="card">${r.dentro.length ? `<div class="tw"><table>
      <tr><th>Contatto</th><th>Flusso</th><th>Dove si trova</th><th>Riparte</th><th></th></tr>
      ${r.dentro.map(e => `<tr><td>${esc(e.contatto || "—")}<br><small>${esc(e.email || "")}</small></td><td>${esc(e.flusso)}</td><td>${esc(e.passo)}<br><small>${esc(e.perche)}</small></td>
        <td style="white-space:nowrap">${esc(e.scadenza ? dataOra(e.scadenza) : "appena possibile")}</td>
        <td class="n"><button class="b s" data-vedi="${e.id}">Vedi</button> <button class="b s r" data-togli="${e.id}">Togli dal flusso</button></td></tr>`).join("")}</table></div>`
      : vuoto("Nessuno dentro un flusso adesso", "Quando un flusso aspetta (un giorno, un evento, un orario), qui vedi chi sta aspettando.")}</div>`;
    $$("[data-vedi]", c).forEach(b => b.onclick = () => dettaglio(+b.dataset.vedi, () => schedaDentro(c)));
    $$("[data-togli]", c).forEach(b => b.onclick = async () => {
      if (!await conferma("Togliere questa persona dal flusso? I passi che restavano non verranno fatti.", "Togli")) return;
      const x = await api(`${B}/esecuzioni/${b.dataset.togli}/annulla`, {method: "POST"});
      if (x.errore) return avviso(x.errore, "rosso");
      avviso("Tolta dal flusso"); schedaDentro(c);
    });
  }

  async function schedaRivedere(c) {
    c.innerHTML = `<p class="mut">Carico…</p>`;
    const r = await api(B + "/rivedere");
    if (r.errore) { c.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    c.innerHTML = `<p class="sotto">Flussi con qualcosa di rotto (un'azione o un evento che non esiste più, un passo incompleto) o con esecuzioni finite male negli ultimi 14 giorni.</p>
      ${r.flussi.length ? r.flussi.map(f => `<div class="card"><div class="barra" style="margin:0 0 6px"><h3 class="auf-nome" style="flex:1;min-width:0">${esc(f.nome)}</h3>${pill(f.stato === "attivo" ? "attivo" : "bozza", f.stato === "attivo" ? "verde" : "")}
          <button class="b s p" data-apri="${f.id}">Apri</button></div>
        ${f.problemi.map(p => `<div class="avviso" style="margin-bottom:6px">${esc(p)}</div>`).join("")}
        ${f.ultime.length ? `<p style="margin:6px 0 4px"><b>${f.errori}</b> ${f.errori === 1 ? "esecuzione finita male" : "esecuzioni finite male"}:</p><div class="lista">${f.ultime.map(e => `<div><span class="cresce">${pillStato(e.stato)} <small>${esc(dataOra(e.creata))}</small><br><span class="err" style="overflow-wrap:anywhere">${esc(breve(e.errore || "", 160))}</span></span><button class="b s" data-vedi="${e.id}">Vedi</button></div>`).join("")}</div>` : ""}
      </div>`).join("") : `<div class="card">${vuoto("Niente da rivedere", "Tutti i flussi sono completi e nessuna esecuzione recente è finita male.")}</div>`}`;
    $$("[data-apri]", c).forEach(b => b.onclick = () => App.vai("automazioni", "flusso/" + b.dataset.apri));
    $$("[data-vedi]", c).forEach(b => b.onclick = () => dettaglio(+b.dataset.vedi, () => schedaRivedere(c)));
  }

  function schedaModelli(c) {
    const mm = casa.modelli, rr = casa.ricette;
    c.innerHTML = `<p class="sotto">Flussi già scritti per i casi più comuni. Nascono in bozza: li guardi, li adatti e li attivi tu. Vedi solo quelli che questa sede può usare davvero.</p>
      ${mm.length ? `<div class="griglia">${mm.map(m => `<div class="card"><h3>${esc(m.titolo)}</h3><p class="mut" style="margin:4px 0 12px;font-size:13.5px">${esc(m.descrizione)}</p>
        ${m.admin && !casa.admin ? `<small>Lo può creare solo un amministratore (usa un webhook).</small>` : `<button class="b s" data-mod="${esc(m.chiave)}">Usa questo modello</button>`}</div>`).join("")}</div>`
        : `<div class="card">${vuoto("Nessun modello disponibile", "Mancano le sezioni che servono ai modelli (per esempio la posta).")}</div>`}
      ${rr.length ? `<h2 style="margin:26px 0 4px">Ricette semplici</h2><p class="sotto">Un evento e una o due azioni, senza attese. Si aggiungono in bozza.</p>
        <div class="griglia">${rr.map(r => `<div class="card"><h3>${esc(r.titolo)}</h3><p class="mut" style="margin:4px 0 8px;font-size:13.5px">${esc(r.descrizione)}</p>
          <p style="margin:0 0 12px;font-size:13.5px"><b>Quando</b> ${esc(r.quando.toLowerCase())} <b>→</b> ${(r.passi || []).map(esc).join(" · ")}</p>
          <button class="b s" data-ric="${esc(r.chiave)}">Aggiungi</button></div>`).join("")}</div>` : ""}`;
    $$("[data-mod]", c).forEach(b => b.onclick = async () => {
      b.disabled = true;
      const r = await api(B + "/flussi", {json: {modello: b.dataset.mod}});
      if (r.errore) { b.disabled = false; return avviso(r.errore, "rosso"); }
      avviso("Flusso creato dal modello, in bozza: controllalo e attivalo"); App.vai("automazioni", "flusso/" + r.id);
    });
    $$("[data-ric]", c).forEach(b => b.onclick = async () => {
      b.disabled = true;
      const r = await api(B + "/ricette/" + encodeURIComponent(b.dataset.ric), {method: "POST"});
      if (r.errore) { b.disabled = false; return avviso(r.errore, "rosso"); }
      const a = (r.automazioni || []).find(x => x.id === r.id);
      avviso("Ricetta aggiunta, in bozza: controllala e attivala");
      if (a && a.flusso_id) App.vai("automazioni", "flusso/" + a.flusso_id); else { scheda = "flussi"; paginaCasa(); }
    });
  }

  async function schedaCredenziali(c) {
    c.innerHTML = `<p class="mut">Carico…</p>`;
    const r = await api(B + "/segreti");
    if (r.errore) { c.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    c.innerHTML = `<p class="sotto">Chiavi e token per le richieste HTTP. Si scrivono una volta e si usano con <code>{{segreto.nome}}</code>: il valore non si rilegge più, nemmeno da qui, e nella cronologia compare come •••.</p>
      <div class="card">${r.segreti.length ? `<div class="tw"><table><tr><th>Nome</th><th>Come si usa</th><th>Aggiornata</th><th></th></tr>
        ${r.segreti.map(s => `<tr><td><b>${esc(s.nome)}</b></td><td><code>{{segreto.${esc(s.nome)}}}</code></td><td>${esc(dataOra(s.aggiornato))} <small>${esc(s.da || "")}</small></td>
          <td class="n">${r.admin ? `<button class="b s r" data-sdel="${esc(s.nome)}">Elimina</button>` : ""}</td></tr>`).join("")}</table></div>`
        : vuoto("Nessuna credenziale", r.admin ? "Aggiungine una qui sotto quando un servizio esterno ti dà una chiave." : "Le credenziali le aggiunge un amministratore.")}</div>
      ${r.admin ? `<div class="card"><h3>Aggiungi o sostituisci</h3><div class="campi" style="margin-top:10px">
          <label>Nome (lettere, numeri e _)<input type="text" id="au_sn" maxlength="40" placeholder="es. chiave_crm" autocomplete="off"></label>
          <label>Valore<input type="password" id="au_sv" maxlength="4000" autocomplete="new-password"></label></div>
        <div class="err" id="au_se" role="alert" style="margin-top:8px"></div>
        <div class="barra" style="margin:10px 0 0"><button class="b p" id="au_ss">Salva la credenziale</button><small>Se il nome c'è già, il valore viene sostituito.</small></div></div>`
        : `<p class="mut" style="margin-top:12px">Le credenziali le può scrivere solo un amministratore.</p>`}`;
    const s = $("#au_ss"); if (s) s.onclick = async () => {
      const x = await api(B + "/segreti", {json: {nome: $("#au_sn").value, valore: $("#au_sv").value}});
      if (x.errore) { $("#au_se").textContent = x.errore; return; }
      avviso("Credenziale salvata"); cat.segreti = x.segreti.map(y => y.nome); schedaCredenziali(c);
    };
    $$("[data-sdel]", c).forEach(b => b.onclick = async () => {
      if (!await conferma(`Eliminare la credenziale «${b.dataset.sdel}»? I passi che la usano smetteranno di funzionare.`, "Elimina")) return;
      const x = await api(B + "/segreti/" + encodeURIComponent(b.dataset.sdel), {method: "DELETE"});
      if (x.errore) return avviso(x.errore, "rosso");
      avviso("Credenziale eliminata"); cat.segreti = x.segreti.map(y => y.nome); schedaCredenziali(c);
    });
  }

  // ---------------------------------------------------------------- «Prova il flusso»: a secco, niente parte davvero
  // id del flusso; grafo = quello non ancora salvato dell'editor (o null per provare quello salvato)
  async function provaFlusso(id, grafo) {
    let g = grafo, nome = "";
    if (!g) { const f = await api(`${B}/flussi/${id}`); if (f.errore) return avviso(f.errore, "rosso"); g = f.grafo; nome = f.nome; } else nome = F ? F.nome : "";
    const inn = g.nodi.filter(n => n.tipo === "innesco"), attese = g.nodi.some(n => n.tipo === "attendi" && n.par.modo === "evento");
    let contatto = null;
    const d = dialogo(`<div class="barra"><h2 style="flex:1;min-width:0;overflow-wrap:anywhere">Prova «${esc(nome)}»</h2><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <div class="avviso verde">È una prova <b>a secco</b>: non parte nessuna mail, non cambia nessun contatto, non esce niente. Ogni passo ti dice che cosa <b>farebbe</b>. Le attese vengono saltate.</div>
      ${inn.length > 1 ? `<label class="c">Da quale innesco parto?<select id="au_pi">${opzioni(inn.map(n => [n.id, nomeNodo(n)]), inn[0].id)}</select></label>` : ""}
      <div id="au_pc" style="margin-top:8px"></div>
      <div id="au_pd"></div>
      ${attese ? `<label class="c" style="margin-top:10px">Dove il flusso aspetta un evento, faccio finta che…<select id="au_pa">${opzioni([["successo", "l'evento sia successo"], ["scaduto", "il tempo sia scaduto"]], "successo")}</select></label>` : ""}
      <div class="err" id="au_pe" role="alert" style="margin-top:10px"></div>
      <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Chiudi</button><button class="b p" id="au_pv">Prova adesso</button></div>
      <div id="au_pr"></div>`, {largo: true});
    cercaContatto($("#au_pc", d), c => contatto = c, "Contatto di prova (facoltativo): cerca per nome, cognome o mail");
    const scelto = () => inn.find(n => n.id === +(($("#au_pi", d) || {}).value || (inn[0] || {}).id));
    const dati = () => { const n = scelto(), z = $("#au_pd", d), i = n && n.par.genere === "evento" ? innesco(n.par.evento) : null, campi = i ? i.campi : [];
      z.innerHTML = n && n.par.genere === "webhook" ? `<label class="c" style="margin-top:10px">Corpo ricevuto dal webhook (JSON)<textarea id="au_pj" rows="4" spellcheck="false">{"email": "prova@esempio.it", "nome": "Prova"}</textarea></label>`
        : campi.length ? `<p class="mut" style="margin:12px 0 6px;font-size:13.5px">Dati dell'evento da simulare <small>(facoltativi)</small></p>
          <div class="campi">${campi.map(k => `<label>${esc(nomeCampo(k))}<input type="text" data-dato="${esc(k)}" value="${esc(((n.par.filtri || []).find(x => x.campo === k && x.op === "uguale") || {}).valore || "")}"></label>`).join("")}</div>` : ""; };
    const si = $("#au_pi", d); if (si) si.onchange = dati; dati();
    $("#au_pv", d).onclick = async () => {
      let evento = {}; const pj = $("#au_pj", d), err = $("#au_pe", d); err.textContent = "";
      if (pj) { try { evento = JSON.parse(pj.value || "{}"); } catch (x) { err.textContent = "Il corpo di prova non è un JSON valido."; return; } }
      $$("[data-dato]", d).forEach(x => { if (x.value !== "") evento[x.dataset.dato] = x.value; });
      const b = $("#au_pv", d), n = scelto(); b.disabled = true; b.textContent = "Provo…";
      const corpo = {contatto_id: contatto ? contatto.id : null, evento, innesco: n ? n.id : null, attese: ($("#au_pa", d) || {}).value || "successo"};
      if (grafo) corpo.grafo = grafo;
      const r = await api(`${B}/flussi/${id}/prova`, {json: corpo}); b.disabled = false; b.textContent = "Prova di nuovo";
      if (r.errore) { err.textContent = r.errore; return; }
      $("#au_pr", d).innerHTML = `<h3 class="auf-sez">Ecco che cosa farebbe ${pillStato(r.stato)}</h3>${r.guasto ? `<div class="avviso rosso">${esc(r.guasto)}</div>` : ""}${htmlPassi(r, false)}`;
      $("#au_pr", d).scrollIntoView({block: "nearest"});
    };
  }

  // ---------------------------------------------------------------- l'editor di un flusso
  let F = null, G = null, salvato = "", storia = [], futuro = [], vista = {x: 40, y: 24, z: 1}, modoVista = "schema", daAdattare = true;
  const largo = matchMedia("(min-width:900px)");
  const NW = 230, NH = 64, DX = 270, DY = 140;
  const FAM = {innesco: "inn", se: "log", scelta: "log", ab: "log", unisci: "log", per_ogni: "log", attendi: "log", obiettivo: "log", http: "est", webhook_out: "est", fine: "fin", fine_errore: "fin"};
  const SENZA_ERRORE = ["innesco", "fine", "fine_errore", "unisci", "se", "scelta", "ab", "attendi", "obiettivo"];
  const riservato = n => n.tipo === "http" || n.tipo === "webhook_out" || (n.tipo === "innesco" && n.par.genere === "webhook");
  const GIORNI = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"];
  const nodo = id => G.nodi.find(n => n.id === +id);
  const arco = (da, u) => G.archi.find(a => a.da === +da && a.uscita === u);
  const prendi = (o, p) => p.split(".").reduce((x, k) => x == null ? x : x[k], o);
  const metti = (o, p, v) => { const kk = p.split("."), u = kk.pop(); kk.reduce((x, k) => x[k] ??= {}, o)[u] = v; };

  function uscite(n) {
    const p = n.par || {}; let u;
    if (n.tipo === "se") u = [{id: "si", t: "Sì"}, {id: "no", t: "No"}];
    else if (n.tipo === "scelta") u = (p.rami || []).map((r, i) => ({id: "r" + i, t: r.nome || "Ramo " + (i + 1)})).concat([{id: "altrimenti", t: "Altrimenti"}]);
    else if (n.tipo === "ab") u = (p.rami || []).map((r, i) => ({id: "r" + i, t: `${r.nome || "AB"[i] || "Ramo " + (i + 1)} ${r.percento || 0}%`}));
    else if (n.tipo === "attendi" && p.modo === "evento") u = [{id: "successo", t: "È successo"}, {id: "scaduto", t: "Tempo scaduto"}];
    else if (n.tipo === "per_ogni") u = [{id: "ogni", t: "Per ogni elemento"}, {id: "fine", t: "Alla fine"}];
    else if (n.tipo === "fine" || n.tipo === "fine_errore") u = [];
    else u = [{id: "ok", t: "Poi"}];
    if (!SENZA_ERRORE.includes(n.tipo) && (n.opz || {}).se_errore === "ramo") u.push({id: "errore", t: "Se va in errore"});
    return u;
  }

  function nomeNodo(n) {
    if (n.nome) return n.nome;
    if (n.tipo === "innesco") return n.par.genere === "evento" ? "Quando succede un evento" : cat.generi[n.par.genere] || "Innesco";
    if (n.tipo === "azione") { const z = azione(n.par.azione); return z ? z.etichetta : "Azione"; }
    return cat.tipi[n.tipo] || n.tipo;
  }
  const condFrase = c => !c || !(c.regole || []).length ? "Nessuna condizione ancora" :
    c.regole.map(r => r.regole ? "(" + condFrase(r) + ")" : `${r.campo} ${cat.operatori[r.op] || r.op}${r.valore ? " «" + r.valore + "»" : ""}`).join(c.tutte ? " e " : " oppure ");
  const etEvento = e => { const i = innesco(e); return i ? i.etichetta : e ? `«${e}» non più disponibile` : "scegli l'evento"; };
  function riass(n) {
    const p = n.par || {};
    switch (n.tipo) {
      case "innesco":
        if (p.genere === "evento") return etEvento(p.evento) + ((p.filtri || []).length ? " · con filtri" : "");
        if (p.genere === "orario") return ({giorno: "Ogni giorno", settimana: "Ogni settimana (" + (p.giorni || []).map(g => GIORNI[g]).join(", ") + ")", mese: "Ogni mese, il giorno " + p.giorno_mese}[p.ogni] || "") + " alle " + (p.ora || "");
        if (p.genere === "data") { const s = cat.sorgenti.find(x => x.chiave === p.sorgente), g = +p.giorni || 0; return (g ? Math.abs(g) + (Math.abs(g) === 1 ? " giorno " : " giorni ") + (g < 0 ? "prima" : "dopo") : "Il giorno stesso") + ": " + (s ? s.etichetta : "scegli la data"); }
        if (p.genere === "webhook") return "Un altro servizio chiama l'indirizzo del flusso";
        if (p.genere === "manuale") return "Lo fa partire una persona del team";
        return "Lo chiama un altro flusso";
      case "azione": { const z = azione(p.azione); if (!z) return p.azione ? "Azione non più disponibile" : "Scegli l'azione"; return breve(Object.values(p.parametri || {}).filter(x => x)[0] || "", 70); }
      case "se": return condFrase(p.condizioni);
      case "scelta": return (p.rami || []).map(r => r.nome).join(" / ");
      case "ab": return (p.rami || []).map(r => `${r.nome} ${r.percento}%`).join(" / ");
      case "attendi":
        if (p.modo === "durata") return `${p.quanto} ${p.unita}`;
        if (p.modo === "fino_a") return "fino a " + (p.quando || "…");
        if (p.modo === "fascia") return `fino a ${(p.giorni || []).map(g => GIORNI[g]).join(", ")} ${p.dalle}–${p.alle}`;
        return `finché: ${etEvento(p.evento)} (al massimo ${p.scad_quanto} ${p.scad_unita})`;
      case "obiettivo": return "Se: " + etEvento(p.evento) + (p.poi === "esci" ? " → esce" : " → salta qui");
      case "variabile": return `${p.nome || "…"} = ${breve(p.valore, 50)}`;
      case "calcola": return `${p.nome || "…"} = ${breve(p.espressione, 50)}`;
      case "testo": return `${p.nome || "…"}: ${breve(p.modello, 50)}`;
      case "http": return `${p.metodo} ${breve(p.url, 50)}`;
      case "webhook_out": return breve(p.url, 60);
      case "per_ogni": return `«${p.variabile}» in ${breve(p.lista, 40)}`;
      case "vai_flusso": { const f = cat.flussi.find(x => x.id === +p.flusso); return f ? f.nome : "Scegli il flusso"; }
      case "fine_errore": return p.messaggio || "";
      case "notifica_team": return p.titolo || "";
      case "nota": return breve(p.testo, 70);
      case "unisci": return "Più strade tornano una sola";
      case "fine": return "Il flusso finisce qui";
    }
    return "";
  }

  const parInnesco = g => ({evento: {genere: g, evento: "", filtri: []}, orario: {genere: g, ogni: "giorno", ora: "09:00", giorni: [0], giorno_mese: 1, per: "nessuno", etichetta: "", elenco: ""},
    data: {genere: g, sorgente: (cat.sorgenti[0] || {}).chiave || "", giorni: 0, ora: "09:00", annuale: false}, webhook: {genere: g, mappa: {email: "email"}, variabili: [], crea: true}}[g] || {genere: g});
  const parAttesa = m => ({durata: {modo: m, quanto: 1, unita: "giorni"}, fino_a: {modo: m, quando: ""}, fascia: {modo: m, giorni: [0, 1, 2, 3, 4], dalle: "09:00", alle: "18:00"},
    evento: {modo: m, evento: "", filtri: [], scad_quanto: 7, scad_unita: "giorni"}}[m]);
  const CONDV = () => ({tutte: true, regole: [{campo: "", op: "uguale", valore: ""}]});
  const parTipo = t => ({se: {condizioni: CONDV()}, scelta: {rami: [{nome: "Ramo 1", condizioni: CONDV()}]}, ab: {rami: [{nome: "A", percento: 50}, {nome: "B", percento: 50}]}, attendi: parAttesa("durata"),
    obiettivo: {evento: "", filtri: [], poi: "continua"}, variabile: {nome: "", valore: ""}, calcola: {nome: "", espressione: ""}, testo: {nome: "", modello: ""},
    http: {metodo: "GET", url: "", intestazioni: [], corpo: "", tipo_corpo: "json", timeout: 10, salva: [], errore_stato: true}, webhook_out: {url: "", campi: [], segreto: ""},
    per_ogni: {lista: "", variabile: "elemento", tetto: 50}, vai_flusso: {flusso: 0, passa: true}, fine_errore: {messaggio: ""}, notifica_team: {titolo: "", testo: ""}, nota: {testo: ""}}[t] || {});

  async function paginaFlusso(id) {
    const r = await api(`${B}/flussi/${id}`);
    if (r.errore) { radice.innerHTML = `<h1>Automazioni</h1><p class="sotto">Questo flusso non si è aperto.</p><div class="avviso rosso">${esc(r.errore)}</div><button class="b" id="auf_torna">← Tutti i flussi</button>`;
      $("#auf_torna").onclick = () => App.vai("automazioni"); return; }
    F = r; G = copia(r.grafo); storia = []; futuro = [];
    if (sovrapposti()) riordina();
    salvato = JSON.stringify(G); modoVista = "schema"; daAdattare = true;
    cornice();
  }

  function cornice() {
    const attivo = F.stato === "attivo";
    radice.innerHTML = `<div class="barra" style="margin-bottom:8px"><button class="b s" id="auf_torna">← Tutti i flussi</button><span class="spazio"></span>
        <button class="b s ${attivo ? "on" : ""}" role="switch" aria-checked="${attivo}" id="auf_stato" aria-label="${attivo ? "Attivo: premi per metterlo in bozza" : "In bozza: premi per attivarlo"}">${attivo ? "● Attivo" : "○ Bozza"}</button></div>
      <h1 class="auf-nome">${esc(F.nome)}</h1>
      <p class="sotto" id="auf_sotto" style="margin-bottom:10px"></p>
      <div id="auf_guai"></div>
      <div class="barra">
        <button class="b s" id="auf_undo" title="Ctrl+Z">↶ Annulla</button><button class="b s" id="auf_redo" title="Ctrl+Y">↷ Ripeti</button>
        <button class="b s" id="auf_inn">+ Innesco</button><button class="b s" id="auf_ord">Riordina</button>
        <button class="b s" id="auf_vista" ${largo.matches ? "" : "hidden"}>${modoVista === "schema" ? "Vista a elenco" : "Vista a schema"}</button>
        <span class="spazio"></span>
        <button class="b s" id="auf_imp">Impostazioni e note</button><button class="b s" id="auf_ver">Versioni</button><a class="b s" href="${B}/flussi/${F.id}/esporta" download>Esporta</a>
        <button class="b" id="auf_prova">Prova il flusso</button><button class="b p" id="auf_salva">Salva</button></div>
      <div id="auf_area"></div>`;
    $("#auf_torna").onclick = async () => { if (JSON.stringify(G) !== salvato && !await conferma("Hai modifiche non salvate. Uscire lo stesso? Andranno perse.", "Esci senza salvare")) return; F = null; App.vai("automazioni"); };
    $("#auf_undo").onclick = annulla; $("#auf_redo").onclick = ripeti;
    $("#auf_inn").onclick = nuovoInnesco;
    $("#auf_ord").onclick = () => { segna(); riordina(); daAdattare = true; area(); aggiorna(); };
    $("#auf_vista").onclick = () => { modoVista = modoVista === "schema" ? "elenco" : "schema"; $("#auf_vista").textContent = modoVista === "schema" ? "Vista a elenco" : "Vista a schema"; area(); };
    $("#auf_imp").onclick = impostazioni; $("#auf_ver").onclick = versioni;
    $("#auf_prova").onclick = () => provaFlusso(F.id, copia(G));
    $("#auf_salva").onclick = () => salva();
    $("#auf_stato").onclick = async () => {
      if (JSON.stringify(G) !== salvato && !await salva(true)) return;
      const r = await api(`${B}/flussi/${F.id}/stato`, {json: {stato: F.stato === "attivo" ? "bozza" : "attivo"}});
      if (r.errore) return avviso(r.errore, "rosso");
      F = r; cornice(); avviso(F.stato === "attivo" ? "Flusso attivo: da adesso parte davvero" : "Flusso in bozza: non parte più");
    };
    area(); aggiorna();
  }

  function aggiorna() {
    const s = $("#auf_sotto"); if (!s) return;
    const sporco = JSON.stringify(G) !== salvato;
    s.innerHTML = `${F.stato === "attivo" ? "Attivo" : "In bozza"} · versione ${F.versione} · salvato ${esc(dataOra(F.aggiornato))}${F.aggiornato_da ? " da " + esc(F.aggiornato_da) : ""}${F.cartella ? " · cartella «" + esc(F.cartella) + "»" : ""}${sporco ? " · " + pill("modifiche non salvate", "oro") : ""}`;
    $("#auf_undo").disabled = !storia.length; $("#auf_redo").disabled = !futuro.length;
    const pr = F.problemi || [];
    $("#auf_guai").innerHTML = (F.fermo ? `<div class="avviso rosso">Le automazioni sono ferme («Ferma tutto»): anche questo flusso non parte finché non le riaccendi.</div>` : "") +
      (pr.length ? `<div class="avviso"><b>${F.stato === "attivo" ? "Da sistemare" : "Per poterlo attivare"}:</b> ${pr.slice(0, 4).map(p => esc(p.testo)).join(" ")}${pr.length > 4 ? ` …e altri ${pr.length - 4}.` : ""}${sporco ? " <small>(controllo fatto all'ultimo salvataggio)</small>" : ""}</div>` : "");
  }

  function area() {
    const a = $("#auf_area"); if (!a) return;
    const v = $("#auf_vista"); if (v) v.hidden = !largo.matches;
    if (modoVista === "schema" && largo.matches) {
      a.innerHTML = `<div class="auf-tela" id="auf_tela" aria-label="Schema del flusso. Trascina lo sfondo per spostarti e i passi per metterli dove vuoi; tocca un passo per aprirlo."><div class="auf-mondo" id="auf_mondo"></div>
        <div class="auf-zoom"><button class="b s" data-z="-" aria-label="Rimpicciolisci">−</button><button class="b s" data-z="+" aria-label="Ingrandisci">+</button><button class="b s" data-z="a">Adatta</button></div>
        <div class="auf-mini" id="auf_mini" aria-hidden="true"></div></div>`;
      gesti($("#auf_tela")); if (daAdattare) { adatta(); daAdattare = false; } dipingi();
    } else { a.innerHTML = `<div class="auf-lista" id="auf_lista"></div>`; elenca(); }
  }
  const ridisegna = () => { if ($("#auf_tela")) dipingi(); else elenca(); aggiorna(); };
  largo.addEventListener("change", () => { if (F && $("#auf_area")) { daAdattare = true; area(); } });

  // ---- lo schema: nodi come riquadri, frecce in SVG, tutto dentro un «mondo» che si sposta e si ingrandisce
  const porta = (n, i, k) => [n.x + NW * (i + 1) / (k + 1), n.y + NH];
  const conteggi = c => c.entrati ? `${c.entrati}${c.errori ? " · " + c.errori + " err." : ""}${c.in_attesa ? " · " + c.in_attesa + " in attesa" : ""}` : "";
  function dipingi() {
    const m = $("#auf_mondo"); if (!m) return;
    const guasti = new Set((F.problemi || []).map(p => p.nodo)), num = (F.numeri || {}).nodi || {};
    let linee = "", sopra = "";
    for (const n of G.nodi) {
      const us = uscite(n), c = num[n.id] || {};
      us.forEach((u, i) => {
        const [px, py] = porta(n, i, us.length), e = arco(n.id, u.id), t = e && nodo(e.a), chiave = `${n.id}|${u.id}`, quanti = c["uscita:" + u.id];
        if (us.length > 1 || u.id !== "ok") sopra += `<span class="auf-et" style="left:${px}px;top:${py + 13}px${us.length > 1 && i === 0 ? ";transform:translate(-88%,-50%)" : us.length > 1 && i === us.length - 1 ? ";transform:translate(-12%,-50%)" : ""}">${esc(breve(u.t, us.length > 2 ? 10 : 22))}${quanti ? " · " + quanti : ""}</span>`;
        if (t) { const tx = t.x + NW / 2, ty = t.y, k = Math.max(30, Math.abs(ty - py) / 2);
          linee += `<path d="M${px},${py} C${px},${py + k} ${tx},${ty - k} ${tx},${ty - 2}" marker-end="url(#auf_fr)"/>`;
          sopra += `<button class="auf-piu" data-piu="${chiave}" style="left:${(px + tx) / 2}px;top:${(py + ty) / 2 + 6}px" aria-label="Aggiungi un passo qui" title="Aggiungi un passo qui">+</button>`;
        } else { linee += `<path d="M${px},${py} L${px},${py + 40}"/>`;
          sopra += `<button class="auf-piu" data-piu="${chiave}" style="left:${px}px;top:${py + 44}px" aria-label="Aggiungi un passo qui" title="Aggiungi un passo qui">+</button>`; }
      });
    }
    m.innerHTML = `<svg aria-hidden="true"><defs><marker id="auf_fr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" style="fill:var(--mut);stroke:none"/></marker></defs>${linee}</svg>` +
      G.nodi.map(n => { const c = num[n.id] || {}, q = conteggi(c);
        return `<div class="auf-n ${guasti.has(n.id) ? "guasto" : ""}" data-n="${n.id}" data-fam="${FAM[n.tipo] || "az"}" style="left:${n.x}px;top:${n.y}px" role="button" tabindex="0"><b>${esc(nomeNodo(n))}</b><span>${esc(riass(n))}</span>${q ? `<em class="${c.errori ? "male" : ""}" title="entrati · errori · in attesa">${esc(q)}</em>` : ""}</div>`; }).join("") + sopra;
    m.style.transform = `translate(${vista.x}px,${vista.y}px) scale(${vista.z})`;
    mini();
  }
  function limiti() {
    if (!G.nodi.length) return {x0: 0, y0: 0, x1: NW, y1: NH};
    return {x0: Math.min(...G.nodi.map(n => n.x)), y0: Math.min(...G.nodi.map(n => n.y)), x1: Math.max(...G.nodi.map(n => n.x)) + NW, y1: Math.max(...G.nodi.map(n => n.y)) + NH + 60};
  }
  function mini() {
    const el = $("#auf_mini"), t = $("#auf_tela"); if (!el || !t) return;
    const l = limiti(), vx0 = -vista.x / vista.z, vy0 = -vista.y / vista.z, vx1 = vx0 + t.clientWidth / vista.z, vy1 = vy0 + t.clientHeight / vista.z;
    const x0 = Math.min(l.x0, vx0), y0 = Math.min(l.y0, vy0), x1 = Math.max(l.x1, vx1), y1 = Math.max(l.y1, vy1), s = Math.min(150 / (x1 - x0), 96 / (y1 - y0));
    el.innerHTML = G.nodi.map(n => `<i style="left:${(n.x - x0) * s}px;top:${(n.y - y0) * s}px;width:${NW * s}px;height:${Math.max(2, NH * s)}px"></i>`).join("") +
      `<u style="left:${(vx0 - x0) * s}px;top:${(vy0 - y0) * s}px;width:${Math.max(4, (vx1 - vx0) * s - 3)}px;height:${Math.max(4, (vy1 - vy0) * s - 3)}px"></u>`;
    el.onclick = e => { const r = el.getBoundingClientRect(), wx = x0 + (e.clientX - r.left) / s, wy = y0 + (e.clientY - r.top) / s;
      vista.x = t.clientWidth / 2 - wx * vista.z; vista.y = t.clientHeight / 2 - wy * vista.z; dipingi(); };
  }
  function adatta() {
    const t = $("#auf_tela"); if (!t) return;
    const l = limiti(), W = t.clientWidth, H = t.clientHeight, z = Math.max(.3, Math.min(1, (W - 60) / (l.x1 - l.x0), (H - 40) / (l.y1 - l.y0)));
    vista = {z, x: (W - (l.x1 - l.x0) * z) / 2 - l.x0 * z, y: 24 - l.y0 * z};
  }
  function zoom(f, cx, cy) {
    const t = $("#auf_tela"); cx ??= t.clientWidth / 2; cy ??= t.clientHeight / 2;
    const z = Math.max(.3, Math.min(1.6, vista.z * f));
    vista.x = cx - (cx - vista.x) * z / vista.z; vista.y = cy - (cy - vista.y) * z / vista.z; vista.z = z; dipingi();
  }
  function gesti(t) {
    let g = null;
    t.onpointerdown = e => {
      if (e.target.closest("button,.auf-mini") || e.button > 0) return;
      const el = e.target.closest("[data-n]"), n = el && nodo(el.dataset.n);
      g = {x: e.clientX, y: e.clientY, n, nx: n && n.x, ny: n && n.y, vx: vista.x, vy: vista.y, mosso: false, prima: JSON.stringify(G), raf: 0};
      try { t.setPointerCapture(e.pointerId); } catch (x) { /* puntatore già rilasciato */ }
      if (!n) t.classList.add("presa");
    };
    t.onpointermove = e => {
      if (!g) return; const dx = e.clientX - g.x, dy = e.clientY - g.y;
      if (!g.mosso && Math.hypot(dx, dy) < 5) return; g.mosso = true;
      if (g.n) { g.n.x = Math.round(g.nx + dx / vista.z); g.n.y = Math.round(g.ny + dy / vista.z); } else { vista.x = g.vx + dx; vista.y = g.vy + dy; }
      if (!g.raf) { const h = g; h.raf = requestAnimationFrame(() => { h.raf = 0; dipingi(); }); }
    };
    t.onpointerup = t.onpointercancel = e => {
      if (!g) return; const h = g; g = null; t.classList.remove("presa");
      if (h.n && h.mosso) { storia.push(h.prima); futuro = []; ridisegna(); } else if (h.n && e.type === "pointerup") apriNodo(h.n.id); else dipingi();
    };
    t.addEventListener("wheel", e => { if (!e.ctrlKey && !e.metaKey) return; e.preventDefault(); const r = t.getBoundingClientRect(); zoom(e.deltaY < 0 ? 1.12 : 1 / 1.12, e.clientX - r.left, e.clientY - r.top); }, {passive: false});
    t.onkeydown = e => { if (e.key === "Enter" && e.target.dataset && e.target.dataset.n) apriNodo(+e.target.dataset.n); };
    t.onclick = e => { const p = e.target.closest("[data-piu]"); if (p) return tavolozza(...p.dataset.piu.split("|"));
      const z = e.target.closest("[data-z]"); if (z) { if (z.dataset.z === "a") { adatta(); dipingi(); } else zoom(z.dataset.z === "+" ? 1.2 : 1 / 1.2); } };
  }

  // ---- l'elenco rientrato: lo stesso flusso, dall'alto in basso; ogni bivio apre un rientro. È la vista del telefono.
  function elenca() {
    const el = $("#auf_lista"); if (!el) return;
    const guasti = new Set((F.problemi || []).map(p => p.nodo)), num = (F.numeri || {}).nodi || {}, visti = new Set();
    const riga = n => { const q = conteggi(num[n.id] || {});
      return `<button class="auf-riga ${guasti.has(n.id) ? "guasto" : ""}" data-n="${n.id}" data-fam="${FAM[n.tipo] || "az"}"><span><b>${esc(nomeNodo(n))}</b><small>${esc(riass(n))}</small></span>${q ? pill(q, (num[n.id] || {}).errori ? "rosso" : "verde") : ""}</button>`; };
    const tra = (da, u) => `<div class="auf-tra"><button class="auf-piu" data-piu="${da}|${u}" aria-label="Aggiungi un passo qui" title="Aggiungi un passo qui">+</button></div>`;
    const ramo = id => { let out = "";
      while (id != null) {
        const n = nodo(id); if (!n) break;
        if (visti.has(id)) { out += `<p class="mut" style="margin:0 0 6px;font-size:13.5px">↪ prosegue da «${esc(nomeNodo(n))}»</p>`; break; }
        visti.add(id); out += riga(n);
        const us = uscite(n); if (!us.length) break;
        if (us.length === 1) { out += tra(n.id, us[0].id); const e = arco(n.id, us[0].id); id = e ? e.a : null; continue; }
        out += us.map(u => { const e = arco(n.id, u.id); return `<div class="auf-ramo"><h4>${esc(u.t)}</h4>${tra(n.id, u.id)}${e ? ramo(e.a) : ""}</div>`; }).join(""); break;
      }
      return out; };
    let html = G.nodi.filter(n => n.tipo === "innesco").map(n => `<div style="margin-bottom:18px">${ramo(n.id)}</div>`).join("");
    const orfani = G.nodi.filter(n => !visti.has(n.id) && !G.archi.some(a => a.a === n.id));
    if (orfani.length) html += `<h3 class="auf-sez">Passi non collegati</h3>` + orfani.map(n => `<div style="margin-bottom:18px">${ramo(n.id)}</div>`).join("");
    el.innerHTML = html || `<div class="card">${vuoto("Il flusso è vuoto", "Premi «+ Innesco» per dire che cosa lo fa partire.")}</div>`;
    el.onclick = e => { const p = e.target.closest("[data-piu]"); if (p) return tavolozza(...p.dataset.piu.split("|")); const n = e.target.closest("[data-n]"); if (n) apriNodo(+n.dataset.n); };
  }

  // ---- modifiche al grafo (ognuna segna un punto a cui «Annulla» può tornare)
  const segna = () => { storia.push(JSON.stringify(G)); if (storia.length > 80) storia.shift(); futuro = []; };
  function annulla() { if (!storia.length) return; futuro.push(JSON.stringify(G)); G = JSON.parse(storia.pop()); ridisegna(); }
  function ripeti() { if (!futuro.length) return; storia.push(JSON.stringify(G)); G = JSON.parse(futuro.pop()); ridisegna(); }
  const nuovoId = () => Math.max(0, ...G.nodi.map(n => n.id)) + 1;
  const pota = () => { G.archi = G.archi.filter(a => { const n = nodo(a.da); return n && nodo(a.a) && uscite(n).some(u => u.id === a.uscita); }); };
  function discendenti(id) { const v = new Set(), pila = [+id]; while (pila.length) { const x = pila.pop(); if (v.has(x)) continue; v.add(x); G.archi.filter(a => a.da === x).forEach(a => pila.push(a.a)); } return v; }
  const sovrapposti = () => G.nodi.some((a, i) => G.nodi.some((b, j) => j > i && Math.abs(a.x - b.x) < 60 && Math.abs(a.y - b.y) < 40));

  function inserisci(da, u, tipo, par) {
    segna();
    const n = {id: nuovoId(), tipo, nome: "", par, opz: {}, x: 0, y: 0}, e = da != null ? arco(da, u) : null, src = da != null ? nodo(da) : null;
    G.nodi.push(n);
    if (e) { const t = nodo(e.a); n.x = t.x; n.y = t.y; discendenti(t.id).forEach(id => nodo(id).y += DY); e.a = n.id;
      const us = uscite(n); if (us.length) G.archi.push({da: n.id, uscita: us[0].id, a: t.id}); }
    else if (src) { const us = uscite(src), i = us.findIndex(x => x.id === u); n.x = Math.round(src.x + (i - (us.length - 1) / 2) * DX); n.y = src.y + DY;
      G.archi.push({da: src.id, uscita: u, a: n.id}); }
    else { const inn = G.nodi.filter(x => x.tipo === "innesco" && x !== n), primo = inn.length && arco(inn[0].id, "ok");
      n.x = inn.length ? Math.max(...inn.map(x => x.x)) + DX : 0; n.y = inn.length ? Math.min(...inn.map(x => x.y)) : 0;
      if (primo) G.archi.push({da: n.id, uscita: "ok", a: primo.a}); }
    while (G.nodi.some(x => x !== n && Math.abs(x.x - n.x) < NW && Math.abs(x.y - n.y) < NH)) n.x += DX;
    ridisegna(); apriNodo(n.id);
  }
  function collega(da, u, a) {
    if (discendenti(a).has(+da)) return avviso("Così il flusso girerebbe in cerchio: un flusso va solo in avanti.", "rosso");
    segna(); G.archi = G.archi.filter(x => !(x.da === +da && x.uscita === u)); G.archi.push({da: +da, uscita: u, a: +a}); ridisegna();
  }
  function elimina(id) {
    segna();
    const n = nodo(id), us = uscite(n), e0 = us.length ? arco(id, us[0].id) : null;
    G.archi = G.archi.filter(a => a.da !== id);
    G.archi = G.archi.filter(a => { if (a.a !== id) return true; if (!e0 || a.da === e0.a) return false; a.a = e0.a; return true; });
    G.nodi = G.nodi.filter(x => x.id !== id); ridisegna();
  }
  // Rimette in ordine da solo: ogni passo sotto quello che lo precede, i rami affiancati.
  function riordina() {
    const figli = id => uscite(nodo(id)).map(u => arco(id, u.id)).filter(Boolean).map(a => a.a);
    const entranti = new Set(G.archi.map(a => a.a));
    const radici = G.nodi.filter(n => !entranti.has(n.id)).sort((a, b) => (a.tipo === "innesco" ? 0 : 1) - (b.tipo === "innesco" ? 0 : 1) || a.id - b.id);
    const prof = {}, padre = {}, larg = {};
    const scendi = (id, p) => { if (p > 400 || (prof[id] ?? -1) >= p) return; prof[id] = p; figli(id).forEach(f => scendi(f, p + 1)); };
    radici.forEach(r => scendi(r.id, 0));
    const miei = id => figli(id).filter(f => { if (padre[f] === undefined && prof[f] === prof[id] + 1) padre[f] = id; return padre[f] === id; });
    const misura = id => larg[id] = Math.max(1, miei(id).reduce((s, f) => s + misura(f), 0));
    const posa = (id, x0) => { const n = nodo(id); n.x = Math.round((x0 + (larg[id] - 1) / 2) * DX); n.y = prof[id] * DY; let c = x0; miei(id).forEach(f => { posa(f, c); c += larg[f]; }); };
    let x = 0; radici.forEach(r => { misura(r.id); posa(r.id, x); x += larg[r.id]; });
  }

  // ---- la tavolozza: che cosa aggiungere in un punto
  const DESCR = {se: "Due strade: la condizione è vera oppure no", scelta: "Più strade, la prima condizione vera vince", ab: "Divide a caso le persone in percentuale", unisci: "Più strade tornano una sola",
    attendi: "Un tempo, una data, una fascia oraria o un evento", obiettivo: "Se la persona fa una cosa, salta qui o esce", variabile: "Tiene da parte un valore con un nome", calcola: "Somme, confronti e piccole formule",
    testo: "Compone un testo con i segnaposto", per_ogni: "Ripete una strada per ogni elemento di un elenco", notifica_team: "Un avviso a chi lavora in sede", nota: "Scrive una nota sulla scheda del contatto",
    http: "Chiama un altro servizio (solo amministratori)", webhook_out: "Manda dei dati a un indirizzo (solo amministratori)", vai_flusso: "Fa partire un altro flusso", fine: "Il flusso finisce qui", fine_errore: "Finisce e segnala un errore"};
  function tavolozza(da, u) {
    const e = arco(da, u), src = nodo(da);
    const gruppi = [["Azioni", cat.azioni.map(a => ["azione:" + a.nome, a.etichetta, ""])],
      ["Bivi", ["se", "scelta", "ab", "unisci"]], ["Attese", ["attendi", "obiettivo"]], ["Dati", ["variabile", "calcola", "testo", "per_ogni"]],
      ["Verso le persone e verso fuori", ["notifica_team", "nota"].filter(t => t !== "notifica_team" || cat.notifiche).filter(t => t !== "nota" || cat.note).concat(cat.admin ? ["http", "webhook_out"] : [])],
      ["Flusso", ["vai_flusso", "fine", "fine_errore"]]].map(([g, vv]) => [g, vv.map(v => Array.isArray(v) ? v : [v, cat.tipi[v], DESCR[v] || ""])]);
    const altri = G.nodi.filter(n => n.tipo !== "innesco" && n.id !== +da && !(e && e.a === n.id) && !discendenti(n.id).has(+da));
    const d = dialogo(`<div class="barra"><h2 style="flex:1">Che cosa aggiungo qui?</h2><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p class="sotto" style="margin-bottom:10px">Dopo «${esc(nomeNodo(src))}»${uscite(src).length > 1 ? `, sulla strada «${esc((uscite(src).find(x => x.id === u) || {}).t || u)}»` : ""}.</p>
      <input type="search" id="auf_tq" placeholder="Cerca un passo…" aria-label="Cerca un passo" style="width:100%;margin-bottom:10px">
      ${gruppi.filter(([, vv]) => vv.length).map(([g, vv]) => `<div data-gruppo><h3 class="auf-sez">${esc(g)}</h3><div class="auf-tavolozza">${vv.map(([k, t, x]) => `<button class="b" data-t="${esc(k)}"><span><b>${esc(t)}</b>${x ? `<br><small>${esc(x)}</small>` : ""}</span></button>`).join("")}</div></div>`).join("")}
      ${cat.admin ? "" : `<p class="mut" style="margin-top:10px;font-size:13.5px">Richieste HTTP e webhook li aggiunge un amministratore: fanno uscire dati dalla piattaforma.</p>`}
      ${altri.length || e ? `<h3 class="auf-sez">Oppure</h3><div class="barra" style="margin:0">
        ${altri.length ? `<select id="auf_tc" aria-label="Collega a un passo che c'è già" style="flex:1;min-width:160px">${opzioni(altri.map(n => [n.id, nomeNodo(n) + " — " + breve(riass(n), 40)]), "", "Collega a un passo che c'è già…")}</select>` : ""}
        ${e ? `<button class="b r" id="auf_tx">Togli questa freccia</button>` : ""}</div>` : ""}`, {largo: true});
    $("#auf_tq", d).oninput = x => { const q = x.target.value.trim().toLowerCase();
      $$("[data-t]", d).forEach(b => b.hidden = q && !b.textContent.toLowerCase().includes(q)); $$("[data-gruppo]", d).forEach(g => g.hidden = !$$("[data-t]", g).some(b => !b.hidden)); };
    $$("[data-t]", d).forEach(b => b.onclick = () => { const k = b.dataset.t; chiudi();
      if (k.startsWith("azione:")) inserisci(+da, u, "azione", {azione: k.slice(7), parametri: {}}); else inserisci(+da, u, k, parTipo(k)); });
    const c = $("#auf_tc", d); if (c) c.onchange = () => { if (c.value) { chiudi(); collega(da, u, c.value); } };
    const x = $("#auf_tx", d); if (x) x.onclick = () => { chiudi(); segna(); G.archi = G.archi.filter(a => a !== e); ridisegna(); };
  }
  function nuovoInnesco() {
    const d = dialogo(`<div class="barra"><h2 style="flex:1">Che cosa fa partire il flusso?</h2><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p class="sotto" style="margin-bottom:10px">Un flusso può avere più inneschi: parte quando ne scatta uno qualunque.</p>
      <div class="auf-tavolozza">${Object.entries(cat.generi).filter(([k]) => k !== "webhook" || cat.admin).map(([k, t]) => `<button class="b" data-g="${esc(k)}"><b>${esc(t)}</b></button>`).join("")}</div>`);
    $$("[data-g]", d).forEach(b => b.onclick = () => { chiudi(); inserisci(null, null, "innesco", parInnesco(b.dataset.g)); });
  }

  // ---- i pezzi dei moduli di un passo. Ogni campo porta data-p="percorso" e scrive direttamente nel nodo.
  const campo = (et, html, tutta) => `<label class="${tutta ? "tutta" : ""}">${esc(et)}${html}</label>`;
  const inT = (p, v, extra = "") => `<input type="text" data-p="${p}" value="${esc(v ?? "")}" ${extra}>`;
  const inN = (p, v, min, max) => `<input type="number" data-p="${p}" value="${esc(v ?? "")}" min="${min}" max="${max}">`;
  const inO = (p, v) => `<input type="time" data-p="${p}" value="${esc(v || "09:00")}">`;
  const inA = (p, v, righe = 4, extra = "") => `<textarea data-p="${p}" rows="${righe}" ${extra}>${esc(v ?? "")}</textarea>`;
  const sel = (p, coppie, v, primo, rifai) => `<select data-p="${p}" ${rifai ? "data-rifai" : ""}>${opzioni(coppie, v, primo)}</select>`;
  const spunta = (p, v, et) => `<label class="tutta" style="display:flex;gap:8px;align-items:center;color:var(--ink);font-size:14px"><input type="checkbox" style="width:auto;flex:none" data-p="${p}" ${v ? "checked" : ""}> <span>${esc(et)}</span></label>`;
  const evOpz = v => opzioni(cat.inneschi.map(i => [i.nome, i.etichetta]).concat(v && !innesco(v) ? [[v, v + " (non più disponibile)"]] : []), v, "Scegli l'evento…");
  const OPS_FILTRO = ["uguale", "diverso", "contiene", "non_contiene", "vuoto", "non_vuoto", "maggiore", "minore"];
  const selOp = (p, v, solo) => `<select data-p="${p}" aria-label="Confronto">${opzioni(Object.entries(cat.operatori).filter(([k]) => !solo || solo.includes(k)), v || "uguale")}</select>`;
  const REGOLA = `{"campo":"","op":"uguale","valore":""}`;
  const rGiorni = (p, v) => `<div class="tutta"><small>Giorni</small><div class="barra" style="margin:4px 0 0">${GIORNI.map((g, i) => `<button class="b s ${(v || []).includes(i) ? "on" : ""}" data-giorno="${p}|${i}" aria-pressed="${(v || []).includes(i)}">${g}</button>`).join("")}</div></div>`;
  function rCond(p, c, liv = 0) {
    c = c || {tutte: true, regole: []};
    return `<div class="${liv ? "auf-gr" : ""}"><div class="barra" style="margin:0 0 6px"><select data-p="${p}.tutte" data-bool aria-label="Come si combinano le condizioni">${opzioni([["1", "Devono valere tutte"], ["", "Ne basta una"]], c.tutte ? "1" : "")}</select>
        ${liv ? `<span class="spazio"></span><button class="b s r" data-togli="${p.replace(/\.(\d+)$/, "|$1")}">Togli il gruppo</button>` : ""}</div>
      ${(c.regole || []).map((r, i) => r.regole ? rCond(`${p}.regole.${i}`, r, liv + 1) : `<div class="auf-reg"><input type="text" list="auf_campi" data-p="${p}.regole.${i}.campo" value="${esc(r.campo)}" placeholder="campo, es. contatto.stato" aria-label="Campo">
        ${selOp(`${p}.regole.${i}.op`, r.op)}<input type="text" data-p="${p}.regole.${i}.valore" value="${esc(r.valore)}" placeholder="valore" aria-label="Valore">
        <button class="b s r" data-togli="${p}.regole|${i}" aria-label="Togli questa condizione">✕</button></div>`).join("")}
      <div class="barra" style="margin:0"><button class="b s" data-agg="${p}.regole" data-nuovo='${REGOLA}'>+ Condizione</button>
        ${liv < 2 ? `<button class="b s" data-agg="${p}.regole" data-nuovo='{"tutte":false,"regole":[${REGOLA}]}'>+ Gruppo</button>` : ""}</div></div>`;
  }
  function rFiltri(p, arr, evento) {
    const i = innesco(evento), campi = i ? i.campi : [];
    return (arr || []).map((r, k) => `<div class="auf-reg">${campi.length ? `<select data-p="${p}.${k}.campo" aria-label="Campo dell'evento">${opzioni(campi.concat(campi.includes(r.campo) || !r.campo ? [] : [r.campo]).map(x => [x, nomeCampo(x)]), r.campo, "Scegli il campo…")}</select>`
        : `<input type="text" data-p="${p}.${k}.campo" value="${esc(r.campo)}" placeholder="campo" aria-label="Campo dell'evento">`}
      ${selOp(`${p}.${k}.op`, r.op, OPS_FILTRO)}<input type="text" data-p="${p}.${k}.valore" value="${esc(r.valore)}" placeholder="valore" aria-label="Valore">
      <button class="b s r" data-togli="${p}|${k}" aria-label="Togli questo filtro">✕</button></div>`).join("") + `<button class="b s" data-agg="${p}" data-nuovo='${REGOLA}'>+ Filtro</button>`;
  }
  const rCoppie = (p, arr, k1, k2, s1, s2, piu, lungo) => (arr || []).map((r, k) => `<div class="auf-reg due2"><input type="text" data-p="${p}.${k}.${k1}" value="${esc(r[k1])}" placeholder="${esc(s1)}" aria-label="${esc(s1)}">
      ${lungo ? `<textarea data-p="${p}.${k}.${k2}" rows="1" placeholder="${esc(s2)}" aria-label="${esc(s2)}" style="min-height:38px">${esc(r[k2])}</textarea>` : `<input type="text" data-p="${p}.${k}.${k2}" value="${esc(r[k2])}" placeholder="${esc(s2)}" aria-label="${esc(s2)}">`}
      <button class="b s r" data-togli="${p}|${k}" aria-label="Togli questa riga">✕</button></div>`).join("") + `<button class="b s" data-agg="${p}" data-nuovo='{"${k1}":"","${k2}":""}'>${esc(piu)}</button>`;
  function campoParametro(q, v) {
    const p = "par.parametri." + q.nome, et = q.etichetta || q.nome;
    if (q.tipo === "scelta") { const ss = scelte(q), c = ss.some(s => s[0] === String(v ?? ""));
      return campo(et, `<select data-p="${p}">${ss.some(s => s[0] === "") ? "" : `<option value="">${ss.length ? "Scegli…" : "Nessuna scelta disponibile"}</option>`}${v && !c ? `<option value="${esc(v)}" selected>${esc(v)} (non più in elenco)</option>` : ""}${opzioni(ss, v)}</select>
        ${ss.length ? "" : `<small>L'elenco è vuoto: forse il servizio non è ancora collegato (vedi «Integrazioni»).</small>`}`); }
    return q.tipo === "lungo" ? campo(et, inA(p, v, 5), true) : campo(et, inT(p, v));
  }
  const variabiliNote = () => [...new Set(G.nodi.flatMap(x => ["variabile", "calcola", "testo"].includes(x.tipo) ? [x.par.nome] : x.tipo === "per_ogni" ? [x.par.variabile] : x.tipo === "http" ? (x.par.salva || []).map(s => s.variabile)
    : x.tipo === "innesco" && x.par.genere === "webhook" ? (x.par.variabili || []).map(s => s.nome) : []).filter(Boolean))];
  const campiNoti = () => { const ev = new Set(); G.nodi.filter(x => x.tipo === "innesco" && x.par.genere === "evento").forEach(x => ((innesco(x.par.evento) || {}).campi || []).forEach(c => ev.add("evento." + c)));
    return cat.campi.map(c => c.chiave).concat([...ev], variabiliNote().map(v => "variabile." + v)); };

  function corpoNodo(n) {
    const p = n.par;
    switch (n.tipo) {
      case "innesco": {
        let h = `<div class="campi">${campo("Che cosa fa partire il flusso", sel("par.genere", Object.entries(cat.generi).filter(([k]) => k !== "webhook" || cat.admin || p.genere === "webhook"), p.genere, undefined, true), true)}`;
        if (p.genere === "evento") h += campo("Quale evento", `<select data-p="par.evento" data-rifai>${evOpz(p.evento)}</select>`, true) + `</div><h3 class="auf-sez">Solo se… <small>(facoltativo: filtri sui dati dell'evento)</small></h3>` + rFiltri("par.filtri", p.filtri, p.evento);
        else if (p.genere === "orario") h += campo("Ogni", sel("par.ogni", [["giorno", "Giorno"], ["settimana", "Settimana"], ["mese", "Mese"]], p.ogni, undefined, true)) + campo("Alle (ora italiana)", inO("par.ora", p.ora)) +
          (p.ogni === "settimana" ? rGiorni("par.giorni", p.giorni) : "") + (p.ogni === "mese" ? campo("Giorno del mese", inN("par.giorno_mese", p.giorno_mese, 1, 31)) : "") +
          campo("Per chi", sel("par.per", [["nessuno", "Nessun contatto: il flusso parte una volta"], ["tutti", "Per ogni contatto"], ["etichetta", "Per chi ha un'etichetta"]].concat(cat.elenchi.length ? [["elenco", "Per un elenco salvato"]] : []), p.per, undefined, true), true) +
          (p.per === "etichetta" ? campo("Etichetta", sel("par.etichetta", cat.etichette.map(x => [x, x]), p.etichetta, "Scegli…")) : "") + (p.per === "elenco" ? campo("Elenco salvato", sel("par.elenco", cat.elenchi.map(x => [x.id, x.nome]), p.elenco, "Scegli…")) : "") + `</div>`;
        else if (p.genere === "data") h += campo("Quale data", sel("par.sorgente", cat.sorgenti.map(s => [s.chiave, s.etichetta]), p.sorgente, "Scegli…"), true) +
          campo("Giorni di distanza (negativo = prima, 0 = il giorno stesso)", inN("par.giorni", p.giorni, -366, 366)) + campo("Alle (ora italiana)", inO("par.ora", p.ora)) + spunta("par.annuale", p.annuale, "Ogni anno, nello stesso giorno (compleanni, anniversari)") + `</div>`;
        else if (p.genere === "webhook") h += `</div><div id="auf_gancio"></div><h3 class="auf-sez">Dal corpo ricevuto al contatto</h3><p class="mut" style="margin:0 0 8px;font-size:13.5px">Scrivi dove si trova ogni dato nel corpo ricevuto, per esempio <code>email</code> oppure <code>persona.email</code>. Il contatto si cerca per mail.</p>
          <div class="campi">${["email", "nome", "cognome", "telefono"].map(k => campo(k.charAt(0).toUpperCase() + k.slice(1), inT("par.mappa." + k, (p.mappa || {})[k]))).join("")}${spunta("par.crea", p.crea, "Se quella mail non c'è tra i contatti, crea il contatto")}</div>
          <h3 class="auf-sez">Variabili prese dal corpo</h3>` + rCoppie("par.variabili", p.variabili, "nome", "percorso", "nome della variabile", "dove si trova, es. ordine.id", "+ Variabile");
        else h += `</div><p class="mut" style="margin-top:10px">${p.genere === "manuale" ? "Il flusso parte quando una persona del team preme «Avvia su…» nell'elenco dei flussi e sceglie una persona, un'etichetta o un elenco." : "Il flusso parte quando un altro flusso lo chiama con il passo «Vai a un altro flusso»."}</p>`;
        return h; }
      case "azione": { const z = azione(p.azione);
        return `<div class="campi">${campo("Che cosa fare", `<select data-p="par.azione" data-rifai>${opzioni(cat.azioni.map(a => [a.nome, a.etichetta]).concat(p.azione && !z ? [[p.azione, p.azione + " (non più disponibile)"]] : []), p.azione, "Scegli…")}</select>`, true)}
          ${z ? z.parametri.map(q => campoParametro(q, (p.parametri || {})[q.nome])).join("") : ""}</div>${z && !z.parametri.length ? `<small>Questa azione non ha niente da impostare.</small>` : ""}`; }
      case "se": return `<p class="mut" style="margin:0 0 8px">Se le condizioni sono vere il flusso prende la strada «Sì», altrimenti «No».</p>` + rCond("par.condizioni", p.condizioni);
      case "scelta": return `<p class="mut" style="margin:0 0 8px">Si guarda un ramo alla volta, dall'alto: il primo con le condizioni vere vince. Se nessuno è vero si prende «Altrimenti».</p>` +
        (p.rami || []).map((r, i) => `<div class="auf-gr"><div class="barra" style="margin:0 0 6px"><input type="text" data-p="par.rami.${i}.nome" value="${esc(r.nome)}" aria-label="Nome del ramo" style="flex:1;min-width:0">
          ${p.rami.length > 1 ? `<button class="b s r" data-togli="par.rami|${i}">Togli il ramo</button>` : ""}</div>${rCond(`par.rami.${i}.condizioni`, r.condizioni)}</div>`).join("") +
        (p.rami.length < 8 ? `<button class="b s" data-agg="par.rami" data-nuovo='{"nome":"Ramo ${p.rami.length + 1}","condizioni":{"tutte":true,"regole":[${REGOLA}]}}'>+ Ramo</button>` : "");
      case "ab": return `<p class="mut" style="margin:0 0 8px">Ogni persona prende a caso una delle strade, con queste probabilità. Le percentuali devono fare 100.</p>` +
        (p.rami || []).map((r, i) => `<div class="auf-reg due2"><input type="text" data-p="par.rami.${i}.nome" value="${esc(r.nome)}" aria-label="Nome del ramo"><input type="number" data-p="par.rami.${i}.percento" value="${esc(r.percento)}" min="0" max="100" aria-label="Percentuale">
          ${p.rami.length > 2 ? `<button class="b s r" data-togli="par.rami|${i}" aria-label="Togli il ramo">✕</button>` : "<span></span>"}</div>`).join("") + (p.rami.length < 5 ? `<button class="b s" data-agg="par.rami" data-nuovo='{"nome":"${"ABCDE"[p.rami.length]}","percento":0}'>+ Ramo</button>` : "");
      case "attendi": { const U = [["minuti", "minuti"], ["ore", "ore"], ["giorni", "giorni"]];
        let h = `<div class="campi">${campo("Aspetta", sel("par.modo", [["durata", "un certo tempo"], ["fino_a", "fino a una data e ora"], ["fascia", "fino a un giorno e orario adatto"], ["evento", "finché la persona fa una cosa"]], p.modo, undefined, true), true)}`;
        if (p.modo === "durata") h += campo("Quanto", inN("par.quanto", p.quanto, 0, 3660)) + campo("Unità", sel("par.unita", U, p.unita)) + `</div>`;
        else if (p.modo === "fino_a") h += campo("Fino a (ora italiana)", inT("par.quando", p.quando, `placeholder="2027-03-01 09:00 oppure {{variabile.scadenza}}"`), true) + `</div><small>Se la data è già passata, il flusso prosegue subito.</small>`;
        else if (p.modo === "fascia") h += rGiorni("par.giorni", p.giorni) + campo("Dalle", inO("par.dalle", p.dalle)) + campo("Alle", inO("par.alle", p.alle)) + `</div><small>Se è già un giorno e un orario adatto il flusso prosegue subito; altrimenti riparte alla prima apertura. Ora italiana, anche col cambio dell'ora.</small>`;
        else h += campo("Quale evento", `<select data-p="par.evento" data-rifai>${evOpz(p.evento)}</select>`, true) + campo("Al massimo", inN("par.scad_quanto", p.scad_quanto, 1, 3660)) + campo("Unità", sel("par.scad_unita", U, p.scad_unita)) +
          `</div><h3 class="auf-sez">Solo se… <small>(facoltativo)</small></h3>` + rFiltri("par.filtri", p.filtri, p.evento) + `<p class="mut" style="margin:8px 0 0;font-size:13.5px">Dopo questo passo ci sono due strade: «È successo» e «Tempo scaduto».</p>`;
        return h; }
      case "obiettivo": return `<p class="mut" style="margin:0 0 8px">Vale per tutto il flusso: se la persona fa questa cosa mentre è in un punto qualunque più in alto, smette di aspettare.</p>
        <div class="campi">${campo("Se la persona…", `<select data-p="par.evento" data-rifai>${evOpz(p.evento)}</select>`, true)}${campo("allora", sel("par.poi", [["continua", "salta a questo punto e prosegue da qui"], ["esci", "esce dal flusso"]], p.poi), true)}</div>
        <h3 class="auf-sez">Solo se… <small>(facoltativo)</small></h3>` + rFiltri("par.filtri", p.filtri, p.evento);
      case "variabile": return `<div class="campi">${campo("Nome della variabile (lettere, numeri e _)", inT("par.nome", p.nome, `placeholder="es. saluto"`))}${campo("Valore (puoi usare i segnaposto)", inA("par.valore", p.valore, 3), true)}</div><small>Poi la usi con <code>{{variabile.nome}}</code>.</small>`;
      case "calcola": return `<div class="campi">${campo("Metti il risultato nella variabile", inT("par.nome", p.nome, `placeholder="es. totale"`))}${campo("Formula", inA("par.espressione", p.espressione, 2, `spellcheck="false" placeholder="es. variabile.quota * 12 + 5"`), true)}</div>
        <small>Numeri, testi tra virgolette, <code>+ - * / %</code>, confronti (<code>== != &lt; &gt;</code>), <code>e</code> / <code>o</code> / <code>non</code>, parentesi, campi come <code>contatto.nome</code> o <code>variabile.x</code>. Funzioni: ${cat.funzioni.map(f => `<code>${esc(f)}()</code>`).join(" ")}</small>`;
      case "testo": return `<div class="campi">${campo("Metti il testo nella variabile", inT("par.nome", p.nome, `placeholder="es. messaggio"`))}${campo("Testo (con i segnaposto)", inA("par.modello", p.modello, 5), true)}</div>`;
      case "http": return `<div class="avviso"><b>Attenzione: esce dalla piattaforma.</b> I dati dei contatti sono sensibili (dicono chi è iscritto al sindacato). All'altro servizio arriva solo quello che scrivi tu qui sotto, nell'indirizzo, nelle intestazioni e nel corpo: mettici il minimo che serve. Le chiavi non scriverle qui: usa le «Credenziali» con <code>{{segreto.nome}}</code>.</div>
        <div class="campi">${campo("Metodo", sel("par.metodo", ["GET", "POST", "PUT", "PATCH", "DELETE"].map(x => [x, x]), p.metodo))}${campo("Tempo massimo (secondi)", inN("par.timeout", p.timeout, 1, 30))}
          ${campo("Indirizzo (solo http o https, verso Internet)", inT("par.url", p.url, `placeholder="https://esempio.it/api/contatti" spellcheck="false"`), true)}</div>
        <h3 class="auf-sez">Intestazioni</h3>${rCoppie("par.intestazioni", p.intestazioni, "nome", "valore", "nome, es. Authorization", "valore, es. Bearer {{segreto.chiave_crm}}", "+ Intestazione")}
        <h3 class="auf-sez">Corpo</h3><div class="campi">${campo("Tipo", sel("par.tipo_corpo", [["json", "JSON"], ["testo", "Testo semplice"]], p.tipo_corpo))}${campo("Corpo (i segnaposto vanno dentro le virgolette)", inA("par.corpo", p.corpo, 5, `spellcheck="false" placeholder='{"email": "{{contatto.email}}"}'`), true)}
          ${spunta("par.errore_stato", p.errore_stato, "Se la risposta è un errore (codice da 400 in su), considera il passo fallito")}</div>
        <h3 class="auf-sez">Leggi la risposta nelle variabili</h3>${rCoppie("par.salva", p.salva, "variabile", "percorso", "nome della variabile", "dove si trova, es. json.id oppure stato", "+ Variabile")}
        <small>La risposta è letta fino a 1 MB. I reindirizzamenti sono seguiti al massimo 3 volte, con gli stessi controlli.</small>`;
      case "webhook_out": return `<div class="avviso"><b>Attenzione: esce dalla piattaforma.</b> I dati dei contatti sono sensibili (dicono chi è iscritto al sindacato). All'altro servizio arrivano solo i campi che elenchi qui sotto: mettici il minimo che serve.</div>
        <div class="campi">${campo("Indirizzo a cui mandare (POST con JSON)", inT("par.url", p.url, `placeholder="https://esempio.it/ricevi" spellcheck="false"`), true)}
          ${campo("Firma con la credenziale (facoltativo)", sel("par.segreto", cat.segreti.map(s => [s, s]).concat(p.segreto && !cat.segreti.includes(p.segreto) ? [[p.segreto, p.segreto + " (non c'è più)"]] : []), p.segreto, "Senza firma"), true)}</div>
        <h3 class="auf-sez">Campi da mandare</h3>${rCoppie("par.campi", p.campi, "nome", "valore", "nome del campo, es. email", "valore, es. {{contatto.email}}", "+ Campo", true)}`;
      case "per_ogni": return `<div class="campi">${campo("Elenco da scorrere (una variabile, un JSON, o voci separate da virgola)", inA("par.lista", p.lista, 2, `placeholder="es. variabile.righe  oppure  rosso, verde, blu"`), true)}
        ${campo("Ogni elemento si chiama", inT("par.variabile", p.variabile))}${campo("Al massimo quanti elementi", inN("par.tetto", p.tetto, 1, 500))}</div>
        <p class="mut" style="margin:8px 0 0;font-size:13.5px">La strada «Per ogni elemento» si ripete per ciascuno (lo trovi in <code>{{variabile.${esc(p.variabile || "elemento")}}}</code>); alla fine il flusso prosegue da «Alla fine».</p>`;
      case "vai_flusso": { const ff = cat.flussi.filter(f => f.id !== F.id);
        return `<div class="campi">${campo("Quale flusso far partire", sel("par.flusso", ff.map(f => [f.id, f.nome + (f.chiamabile ? "" : " (gli manca l'innesco «Chiamata da un altro flusso»)")]), p.flusso || "", "Scegli…"), true)}${spunta("par.passa", p.passa, "Passa all'altro flusso anche le variabili di questo")}</div>
          <small>L'altro flusso deve avere l'innesco «Chiamata da un altro flusso». I flussi possono chiamarsi al massimo cinque volte di fila.</small>`; }
      case "fine_errore": return `<div class="campi">${campo("Messaggio dell'errore (lo vedi nella cronologia)", inT("par.messaggio", p.messaggio), true)}</div>`;
      case "notifica_team": return `<div class="campi">${campo("Titolo", inT("par.titolo", p.titolo), true)}${campo("Testo", inA("par.testo", p.testo, 3), true)}</div><small>Arriva nelle notifiche di chi lavora in sede.</small>`;
      case "nota": return `<div class="campi">${campo("Testo della nota", inA("par.testo", p.testo, 4), true)}</div><small>Finisce tra le note interne della scheda del contatto: la vede solo il team.</small>`;
      case "unisci": return `<p class="mut">Non c'è niente da impostare: serve a far tornare più strade in una sola. Per portare qui un'altra strada, premi il «+» alla sua fine e scegli «Collega a un passo che c'è già».</p>`;
      case "fine": return `<p class="mut">Il flusso finisce qui. Non c'è niente da impostare.</p>`;
    }
    return "";
  }
  const rOpz = n => SENZA_ERRORE.includes(n.tipo) ? "" : `<details class="auf-passo" style="margin-top:14px" ${(n.opz.ritenta || (n.opz.se_errore && n.opz.se_errore !== "ferma")) ? "open" : ""}><summary><b>Se qualcosa va storto</b> <small>tentativi, errori, tempo massimo</small></summary><div class="campi" style="margin-top:10px">
      ${campo("Quante volte riprovare", inN("opz.ritenta", n.opz.ritenta ?? 0, 0, 5))}${campo("Attesa prima di riprovare (secondi; raddoppia ogni volta)", inN("opz.attesa", n.opz.attesa ?? 60, 5, 86400))}
      ${campo("Se continua a non riuscire", sel("opz.se_errore", [["ferma", "Ferma il flusso con un errore"], ["continua", "Vai avanti lo stesso"], ["ramo", "Prendi la strada «Se va in errore»"]], n.opz.se_errore || "ferma"))}
      ${campo("Tempo massimo del passo (secondi, 0 = senza limite)", inN("opz.tempo_max", n.opz.tempo_max ?? 0, 0, 604800))}</div></details>`;
  const rSegnaposto = n => `<details class="auf-passo" style="margin-top:8px"><summary><b>Segnaposto</b> <small>tocca per inserirli nel campo dove stavi scrivendo</small></summary><div style="margin-top:8px">
      ${campiNoti().concat(["passo.precedente.testo", "oggi"], n.tipo === "http" ? cat.segreti.map(s => "segreto." + s) : []).map(t => `<button class="auf-chip" data-chip="${esc(t)}">{{${esc(t)}}}</button>`).join("")}</div></details>`;

  // ---- il modulo di un passo, in una finestra. Le modifiche valgono subito; «Annulla» torna a com'era prima di aprirla.
  function apriNodo(id) {
    const prima = JSON.stringify(G), dlg = $("#dlg");
    if (!nodo(id)) return;
    let fuoco = null, tolto = false;
    dialogo(`<div id="auf_nd"></div>`, {largo: true});
    const w = $("#auf_nd");
    const fai = () => {
      const n = nodo(id), bloccato = riservato(n) && !cat.admin, c = ((F.numeri || {}).nodi || {})[n.id] || {}, guai = (F.problemi || []).filter(p => p.nodo === n.id);
      w.innerHTML = `<div class="barra"><h2 style="flex:1;min-width:0">${esc(n.tipo === "innesco" ? "Innesco" : cat.tipi[n.tipo] || n.tipo)}</h2><button class="b g" data-fatto aria-label="Chiudi">✕</button></div>
        ${bloccato ? `<div class="avviso">Questo passo fa uscire o entrare dati dalla piattaforma: lo può cambiare solo un amministratore. Tu puoi guardarlo.</div>` : ""}
        ${guai.map(g => `<div class="avviso rosso">${esc(g.testo)}</div>`).join("")}
        ${c.entrati ? `<p class="mut" style="margin:0 0 10px;font-size:13.5px">Finora: ${c.entrati} entrati · ${c.completati || 0} completati · ${c.errori || 0} errori · ${c.in_attesa || 0} in attesa adesso${Object.entries(c).filter(([k]) => k.startsWith("uscita:")).map(([k, v]) => ` · «${esc(k.slice(7))}» ${v}`).join("")}</p>` : ""}
        <label class="c">Nome del passo <small>(facoltativo)</small><input type="text" data-p="nome" maxlength="80" value="${esc(n.nome)}" placeholder="${esc(nomeNodo({...n, nome: ""}))}"></label>
        <div style="margin-top:12px">${corpoNodo(n)}</div>${rOpz(n)}${["innesco", "unisci", "fine", "se", "scelta", "ab"].includes(n.tipo) ? "" : rSegnaposto(n)}
        <datalist id="auf_campi">${campiNoti().concat(["passo.precedente.esito"]).map(x => `<option value="${esc(x)}">`).join("")}</datalist>
        <div id="auf_np"></div>
        <div class="barra" style="margin:16px 0 0"><button class="b r" id="auf_nx">Elimina il passo</button><span class="spazio"></span>
          ${n.tipo === "innesco" ? "" : `<button class="b" id="auf_nt">Prova questo passo</button>`}<button class="b p" data-fatto>Fatto</button></div>`;
      if (bloccato) $$("input,select,textarea,button", w).forEach(x => { if (x.dataset.fatto === undefined) x.disabled = true; });
      $$("[data-fatto]", w).forEach(b => b.onclick = chiudi);
      $("#auf_nx", w).onclick = async () => { if (!await conferma(`Eliminare il passo «${nomeNodo(n)}»? Quello che veniva prima viene collegato a quello che veniva dopo.`, "Elimina")) return; tolto = true; chiudi(); };
      const t = $("#auf_nt", w); if (t) t.onclick = () => provaPasso(w, nodo(id));
      if (n.tipo === "innesco" && n.par.genere === "webhook" && cat.admin) gancio(w, n, () => fuoco);
    };
    w.addEventListener("focusin", e => { if (e.target.matches("input[type=text],textarea") && e.target.dataset.p) fuoco = e.target; });
    w.oninput = e => { const t = e.target, p = t.dataset.p; if (!p || t.tagName === "SELECT") return; metti(nodo(id), p, t.type === "checkbox" ? t.checked : t.value); };
    w.onchange = e => {
      const t = e.target, p = t.dataset.p, n = nodo(id); if (!p) return;
      if (t.tagName === "SELECT") metti(n, p, t.dataset.bool !== undefined ? !!t.value : t.value);
      if (p === "par.genere") { n.par = parInnesco(t.value); return fai(); }
      if (p === "par.modo" && n.tipo === "attendi") { n.par = parAttesa(t.value); return fai(); }
      if (p === "par.azione") { n.par.parametri = {}; return fai(); }
      if (p === "par.evento") { n.par.filtri = []; return fai(); }
      if (t.dataset.rifai !== undefined) fai();
    };
    w.onclick = e => {
      const n = nodo(id), b = e.target.closest("button"); if (!b || !n) return;
      if (b.dataset.agg) { let arr = prendi(n, b.dataset.agg); if (!Array.isArray(arr)) { metti(n, b.dataset.agg, []); arr = prendi(n, b.dataset.agg); } arr.push(JSON.parse(b.dataset.nuovo)); return fai(); }
      if (b.dataset.togli) { const [p, i] = b.dataset.togli.split("|"), arr = prendi(n, p); if (!Array.isArray(arr)) return; arr.splice(+i, 1);
        if (p === "par.rami") G.archi = G.archi.filter(a => !(a.da === n.id && a.uscita === "r" + i)).map(a => { const m = a.da === n.id && /^r(\d+)$/.exec(a.uscita); return m && +m[1] > +i ? {...a, uscita: "r" + (+m[1] - 1)} : a; });
        return fai(); }
      if (b.dataset.giorno) { const [p, i] = b.dataset.giorno.split("|"), arr = prendi(n, p) || [], k = arr.indexOf(+i); if (k >= 0) arr.splice(k, 1); else arr.push(+i); metti(n, p, arr.sort()); return fai(); }
      const testo = b.dataset.chip ? `{{${b.dataset.chip}}}` : b.dataset.campo;
      if (testo) { if (!fuoco || !fuoco.isConnected) return avviso("Tocca prima il campo in cui vuoi inserirlo");
        const s = b.dataset.campo ? 0 : fuoco.selectionStart ?? fuoco.value.length, f = b.dataset.campo ? fuoco.value.length : fuoco.selectionEnd ?? s;
        fuoco.value = fuoco.value.slice(0, s) + testo + fuoco.value.slice(f); fuoco.dispatchEvent(new Event("input", {bubbles: true})); fuoco.focus(); }
    };
    // (l'evento «close» di una finestra chiusa un attimo prima può arrivare adesso: se questa è ancora aperta, si aspetta il prossimo)
    const alChiudere = () => {
      if (dlg.open && w.isConnected) return dlg.addEventListener("close", alChiudere, {once: true});
      if (!F) return;
      if (tolto) { G = JSON.parse(prima); return elimina(id); }
      if (JSON.stringify(G) !== prima) { pota(); storia.push(prima); futuro = []; }
      ridisegna();
    };
    dlg.addEventListener("close", alChiudere, {once: true});
    fai();
  }

  function provaPasso(w, n) {
    const z = $("#auf_np", w), vero = (n.tipo === "http" || n.tipo === "webhook_out") && cat.admin; let contatto = null;
    z.innerHTML = `<h3 class="auf-sez">Prova questo passo</h3><p class="mut" style="margin:0 0 8px;font-size:13.5px">A secco: ti dico che cosa farebbe con i dati che scrivi qui. Non parte niente.</p>
      <div data-pc></div><div class="campi" style="margin-top:8px"><label>Dati dell'evento (JSON)<textarea id="auf_pe" rows="3" spellcheck="false">{}</textarea></label>
        <label>Variabili (JSON)<textarea id="auf_pv" rows="3" spellcheck="false">${esc(JSON.stringify(Object.fromEntries(variabiliNote().map(v => [v, ""])), null, 1))}</textarea></label></div>
      ${vero ? `<label style="display:flex;gap:8px;align-items:center;margin-top:8px"><input type="checkbox" style="width:auto;flex:none" id="auf_pvero"> <span>Fai <b>davvero</b> la richiesta (esce dalla piattaforma e arriva all'altro servizio)</span></label>` : ""}
      <div class="err" id="auf_perr" role="alert" style="margin-top:8px"></div><button class="b" id="auf_pvai" style="margin-top:8px">Esegui la prova</button><div id="auf_pris" style="margin-top:10px"></div>`;
    cercaContatto($("[data-pc]", z), c => contatto = c, "Contatto di prova (facoltativo)");
    $("#auf_pvai", z).onclick = async () => {
      const err = $("#auf_perr", z); err.textContent = ""; let evento, variabili;
      try { evento = JSON.parse($("#auf_pe", z).value || "{}"); variabili = JSON.parse($("#auf_pv", z).value || "{}"); } catch (x) { err.textContent = "I dati di prova non sono un JSON valido: controlla virgole e virgolette."; return; }
      const b = $("#auf_pvai", z); b.disabled = true;
      const r = await api(`${B}/flussi/${F.id}/prova-passo`, {json: {nodo: n, ingresso: {contatto_id: contatto ? contatto.id : null, evento, variabili}, vero: !!($("#auf_pvero", z) || {}).checked}});
      b.disabled = false;
      if (r.errore) { err.textContent = r.errore; return; }
      $("#auf_pris", z).innerHTML = r.ok ? `<div class="avviso verde">${r.vero ? "<b>Fatto davvero.</b> " : "Farebbe questo: "}${esc(r.testo || "niente da segnalare")}${r.uscita && r.uscita !== "ok" ? ` → strada «${esc(r.uscita)}»` : ""}</div>
          <small>Che cosa è entrato</small><div class="auf-json">${json(r.ingresso)}</div><small>Che cosa è uscito</small><div class="auf-json">${json(r.dati)}</div><small>Variabili dopo il passo</small><div class="auf-json">${json(r.variabili)}</div>`
        : `<div class="avviso rosso">Il passo fallirebbe: ${esc(r.errore_passo)}</div>${r.ingresso ? `<small>Che cosa è entrato</small><div class="auf-json">${json(r.ingresso)}</div>` : ""}`;
      $("#auf_pris", z).scrollIntoView({block: "nearest"});
    };
    z.scrollIntoView({block: "nearest"});
  }

  // Il pannello del webhook in entrata: indirizzo, firma, limite e l'ultimo corpo ricevuto (aiuta la mappatura). Solo amministratori.
  async function gancio(w, n) {
    const z = $("#auf_gancio", w); if (!z) return;
    if (!F.ganci || !F.ganci[n.id]) { z.innerHTML = `<div class="avviso" style="margin-top:10px">L'indirizzo del webhook nasce quando salvi il flusso: premi «Fatto», poi «Salva», e riapri questo passo.</div>`; return; }
    const url = `${B}/flussi/${F.id}/ganci/${n.id}`;
    const mostra = r => {
      if (!z.isConnected) return;
      if (r.errore) { z.innerHTML = `<div class="avviso rosso" style="margin-top:10px">${esc(r.errore)}</div>`; return; }
      z.innerHTML = `<h3 class="auf-sez">Indirizzo da dare all'altro servizio</h3><div class="auf-json" id="auf_gi">${esc(r.indirizzo)}</div>
        <p class="mut" style="margin:0 0 8px;font-size:13.5px">${pill(r.attivo ? "acceso" : "spento", r.attivo ? "verde" : "rosso")} ${pill(r.firma ? "con firma" : "senza firma", r.firma ? "verde" : "oro")} Accetta POST con JSON o con un modulo, fino a 256 KB. Chi chiama riceve sempre la stessa risposta. Ricevute ${r.ricevute}, rifiutate ${r.rifiutate}.</p>
        <div class="barra"><button class="b s" data-g="copia">Copia l'indirizzo</button><button class="b s" data-g="${r.attivo ? "spegni" : "accendi"}">${r.attivo ? "Spegni" : "Accendi"}</button><button class="b s r" data-g="rigenera">Rigenera l'indirizzo</button></div>
        <details class="auf-passo"><summary><b>Firma e limite</b> <small>chi chiama deve dimostrare di essere lui</small></summary><div class="campi" style="margin-top:8px">
          <label>Segreto della firma (almeno 16 caratteri; vuoto = senza firma)<input type="password" id="auf_gs" autocomplete="new-password"></label>
          <label>Intestazione che porta la firma<input type="text" id="auf_gh" value="${esc(r.intestazione || "X-Firma")}"></label>
          <label>Richieste al minuto, al massimo<input type="number" id="auf_gl" value="${esc(r.limite)}" min="1" max="600"></label></div>
          <small>La firma è l'HMAC-SHA256 del corpo, scritto in esadecimale, calcolato con il segreto. Il segreto non si rilegge più da qui.</small>
          <div class="barra" style="margin:8px 0 0"><button class="b s" data-g="firma">Salva la firma</button><button class="b s" data-g="limite">Salva il limite</button></div></details>
        <h3 class="auf-sez">Ultimo corpo ricevuto</h3>${r.ultimo_corpo != null ? `<small>${esc(dataOra(r.ultimo_quando))}</small><div class="auf-json">${json(r.ultimo_corpo)}</div>
          <small>Campi trovati: tocca prima una casella della mappatura qui sotto, poi il campo.</small><div>${Object.keys(r.campi).map(k => `<button class="auf-chip" data-campo="${esc(k)}">${esc(k)}</button>`).join("")}</div>
          <button class="b s" data-g="dimentica" style="margin-top:6px">Dimentica questo corpo</button>`
          : `<p class="mut" style="margin:0">Ancora niente. Fai mandare una prova dall'altro servizio e riapri questo passo: vedere il corpo aiuta a scrivere la mappatura.</p>`}`;
      $$("[data-g]", z).forEach(b => b.onclick = async () => {
        const az = b.dataset.g;
        if (az === "copia") { try { await navigator.clipboard.writeText(r.indirizzo); avviso("Indirizzo copiato"); } catch (x) { const s = getSelection(), g = document.createRange(); g.selectNodeContents($("#auf_gi", z)); s.removeAllRanges(); s.addRange(g); avviso("Selezionato: copialo con Ctrl+C"); } return; }
        if (az === "rigenera" && !await conferma("Rigenerare l'indirizzo? Quello di adesso smette subito di funzionare: dovrai dare il nuovo all'altro servizio.", "Rigenera")) return;
        const corpo = {azione: az}; if (az === "firma") { corpo.segreto = $("#auf_gs", z).value; corpo.intestazione = $("#auf_gh", z).value; } if (az === "limite") corpo.limite = $("#auf_gl", z).value;
        const x = await api(url, {json: corpo}); if (x.errore) return avviso(x.errore, "rosso");
        avviso({rigenera: "Indirizzo nuovo: quello vecchio non funziona più", spegni: "Webhook spento", accendi: "Webhook acceso", firma: corpo.segreto ? "Firma salvata" : "Firma tolta", limite: "Limite salvato", dimentica: "Corpo dimenticato"}[az]); mostra(x);
      });
    };
    z.innerHTML = `<p class="mut">Carico l'indirizzo…</p>`; mostra(await api(url));
  }

  function impostazioni() {
    const i = F.impostazioni || {};
    const d = dialogo(`<div class="barra"><h2 style="flex:1">Impostazioni e note</h2><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <div class="campi"><label class="tutta">Nome del flusso<input type="text" id="auf_in" maxlength="80" value="${esc(F.nome)}"></label>
        <label>Cartella (per ritrovarlo)<input type="text" id="auf_ic" maxlength="40" value="${esc(F.cartella || "")}" list="auf_cart" placeholder="es. Iscrizioni"><datalist id="auf_cart">${((casa || {}).cartelle || []).map(x => `<option value="${esc(x)}">`).join("")}</datalist></label>
        <label>Se la persona è già dentro questo flusso<select id="auf_ir">${opzioni([["uno", "Non rientra finché non ha finito"], ["sempre", "Rientra lo stesso (può esserci più volte)"]], i.rientro || "uno")}</select></label>
        <label>Al massimo quante partenze al minuto (0 = senza limite)<input type="number" id="auf_il" min="0" max="10000" value="${esc(i.limite_minuto ?? 300)}"></label>
        <label>Al massimo quanti passi per esecuzione<input type="number" id="auf_ip" min="5" max="1000" value="${esc(i.max_passi ?? 200)}"></label>
        <label>Dopo quanti giorni un'esecuzione ferma viene chiusa<input type="number" id="auf_ig" min="1" max="730" value="${esc(i.durata_giorni ?? 120)}"></label>
        <label class="tutta">Note (a che cosa serve, a chi chiedere)<textarea id="auf_io" rows="4" maxlength="4000">${esc(F.note || "")}</textarea></label></div>
      <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="auf_is">Salva</button></div>`);
    $("#auf_is", d).onclick = async () => {
      const prima = {nome: F.nome, cartella: F.cartella, note: F.note, impostazioni: F.impostazioni};
      F.nome = $("#auf_in", d).value; F.cartella = $("#auf_ic", d).value; F.note = $("#auf_io", d).value;
      F.impostazioni = {rientro: $("#auf_ir", d).value, limite_minuto: $("#auf_il", d).value, max_passi: $("#auf_ip", d).value, durata_giorni: $("#auf_ig", d).value};
      if (await salva()) chiudi(); else Object.assign(F, prima);
    };
  }

  function versioni() {
    const vv = F.versioni || [];
    const d = dialogo(`<div class="barra"><h2 style="flex:1">Versioni del flusso</h2><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p class="sotto" style="margin-bottom:10px">Ogni salvataggio lascia una versione. Ripristinarne una non cancella le altre: diventa la versione più nuova.</p>
      ${vv.length ? `<div class="lista">${vv.map(v => `<div><span class="cresce"><b>Versione ${v.n}</b>${v.n === F.versione ? " " + pill("quella di adesso", "verde") : ""} <small>${esc(dataOra(v.quando))} · ${esc(v.chi || "")}</small>${v.nota ? `<br><small>${esc(v.nota)}</small>` : ""}</span>
        ${v.n === F.versione ? "" : `<button class="b s" data-rip="${v.n}">Ripristina</button>`}</div>`).join("")}</div>` : vuoto("Ancora nessuna versione", "La prima nasce al primo salvataggio.")}`);
    $$("[data-rip]", d).forEach(b => b.onclick = async () => {
      if (!await conferma(`Tornare alla versione ${b.dataset.rip}? ${JSON.stringify(G) !== salvato ? "Le modifiche non salvate andranno perse. " : ""}La versione di adesso resta nell'elenco.`, "Ripristina", false)) return;
      const r = await api(`${B}/flussi/${F.id}/versioni/${b.dataset.rip}`, {method: "POST"});
      if (r.errore) return avviso(r.errore, "rosso");
      F = r; G = copia(r.grafo); if (sovrapposti()) riordina(); salvato = JSON.stringify(G); storia = []; futuro = []; daAdattare = true; chiudi(); cornice(); avviso("Versione ripristinata");
    });
  }

  async function salva(zitto) {
    const b = $("#auf_salva"); if (b) b.disabled = true;
    const r = await api(`${B}/flussi/${F.id}`, {json: {nome: F.nome, grafo: G, impostazioni: F.impostazioni, note: F.note || "", cartella: F.cartella || ""}});
    if (b) b.disabled = false;
    if (r.errore) { avviso(r.errore, "rosso"); return false; }
    F = r; G = copia(r.grafo); salvato = JSON.stringify(G); cornice();
    if (!zitto) avviso(r.problemi.length ? "Salvato. Ci sono ancora cose da completare" : "Flusso salvato");
    return true;
  }

  document.addEventListener("keydown", e => {
    if (!F || !$("#auf_area") || $("#dlg").open || $("#dlg2").open || !(e.ctrlKey || e.metaKey) || e.target.closest("input,textarea,select")) return;
    const k = e.key.toLowerCase();
    if (k === "z") { e.preventDefault(); if (e.shiftKey) ripeti(); else annulla(); } else if (k === "y") { e.preventDefault(); ripeti(); } else if (k === "s") { e.preventDefault(); salva(); }
  });

  App.registra("automazioni", {titolo: "Automazioni", gruppo: "Strumenti", ordine: 80, soloTeam: true,
    async disegna(m, par) {
      radice = m; stile(); F = null;
      const c = await api(B + "/flussi/catalogo");
      if (c.errore) { m.innerHTML = `<h1>Automazioni</h1><div class="avviso rosso">${esc(c.errore)}</div>`; return; }
      cat = c;
      const [k, id] = String(par || "").split("/");
      if (k === "flusso" && +id) return paginaFlusso(+id);
      scheda = SCHEDE.some(s => s[0] === k) ? k : "flussi";
      return paginaCasa();
    }});
})();
