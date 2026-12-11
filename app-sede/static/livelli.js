// Livelli di accesso — chi vede cosa: i livelli, la tabella «Chi vede cosa», le persone, l'anteprima.
// Indirizzi: #livelli · #livelli/matrice · #livelli/persone · #livelli/anteprima/ID
// In fondo: App.livelli, il campo «Riservato ai livelli» che usano corsi, community, documenti e strumenti.
"use strict";
(() => {
  const {$, $$, esc, api, io, dataOra, iniziali, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.icone.livelli = "M12 3l9 4.5-9 4.5-9-4.5zM3 12l9 4.5 9-4.5M3 16.5l9 4.5 9-4.5";

  const stile = document.createElement("style");
  stile.textContent = `
.lv-griglia{display:grid;grid-template-columns:repeat(auto-fill,minmax(300px,1fr));gap:14px}
@media(max-width:400px){.lv-griglia{grid-template-columns:minmax(0,1fr)}}
.lv-carta{margin:0!important;display:flex;flex-direction:column;gap:10px}
.lv-testa{display:flex;gap:6px;align-items:center;flex-wrap:wrap}.lv-testa .pill.nome{font-size:14px;padding:3px 12px}
.lv-testa .lv-n{margin-left:auto;color:var(--mut);font-size:13px;white-space:nowrap}.lv-testa .lv-n b{color:var(--ink);font-size:17px}
.lv-aree{display:flex;gap:5px;flex-wrap:wrap}
.lv-link{display:flex;gap:6px}.lv-link input{flex:1;min-width:0;font-size:13px}
.lv-int{display:flex;gap:8px;align-items:center;font-size:14px;cursor:pointer}
.lv-int input{appearance:none;-webkit-appearance:none;flex:none;width:38px;height:22px;border-radius:999px;background:var(--bordo);position:relative;cursor:pointer;margin:0;transition:background .15s}
.lv-int input::after{content:"";position:absolute;top:2px;left:2px;width:18px;height:18px;border-radius:50%;background:var(--card);box-shadow:0 1px 2px rgba(0,0,0,.25);transition:left .15s}
.lv-int input:checked{background:var(--verde)}.lv-int input:checked::after{left:18px}.lv-int input:disabled{opacity:.55;cursor:default}
.lv-carta .barra{margin:auto 0 0;padding-top:4px}
.lv-mat th,.lv-mat td{text-align:center;vertical-align:middle}.lv-mat th:first-child,.lv-mat td:first-child{text-align:left;position:sticky;left:0;background:var(--card);z-index:1}
.lv-mat th{text-transform:none;letter-spacing:0;font-size:13px}.lv-mat th small{display:block;font-weight:400}
.lv-mat input{width:20px;height:20px;accent-color:var(--verde);cursor:pointer}.lv-mat input:disabled{cursor:default}
.lv-riga{flex-wrap:wrap}.lv-riga>input{flex:none;width:18px;height:18px;accent-color:var(--verde)}.lv-riga .cresce{flex:1 1 180px;overflow-wrap:anywhere}
.lv-riga select{flex:0 1 190px;min-width:0}
.lv-massa{background:var(--verde2);border-radius:10px;padding:8px 10px}
.lv-voce{display:flex;gap:10px;align-items:center;padding:7px 2px;border-bottom:1px solid var(--grigio2)}.lv-voce:last-child{border-bottom:0}.lv-voce .ic{flex:none;color:var(--verde)}
.lv-voce span{flex:1;min-width:0;overflow-wrap:anywhere}.lv-voce small{display:block;color:var(--mut)}.lv-voce.no{color:var(--mut)}.lv-voce.no .ic{color:var(--mut)}
.lv-campo{border:1px solid var(--bordo);border-radius:10px;padding:8px 12px 10px;margin:12px 0 0;min-width:0}
.lv-campo legend{font-size:13px;color:var(--mut);font-weight:500;padding:0 4px}
.lv-spunte{display:flex;flex-wrap:wrap;gap:8px 16px;margin-bottom:6px}
.lv-spunte label{display:flex!important;gap:6px;align-items:center;font-size:14.5px!important;color:var(--ink)!important;font-weight:400!important;cursor:pointer}
.lv-spunte input{width:auto!important;margin:0!important;flex:none;accent-color:var(--verde)}`;
  document.head.append(stile);

  const COLORE = {verde: "Verde", blu: "Blu", oro: "Oro", rosso: "Rosso", "": "Grigio"};
  const persone = n => `${n} ${n === 1 ? "persona" : "persone"}`;
  const copia = async (testo, campo) => { try { await navigator.clipboard.writeText(testo); avviso("Link copiato"); } catch (e) { if (campo) { campo.focus(); campo.select(); } avviso("Seleziona il link e copialo a mano."); } };
  const schede = qui => `<div class="schede" role="tablist" aria-label="Parti dei livelli">${[["", "Livelli"], ["matrice", "Chi vede cosa"], ["persone", "Persone"], ["anteprima", "Anteprima"]]
    .map(([k, t]) => `<button role="tab" aria-selected="${k === qui}" class="${k === qui ? "on" : ""}" data-scheda="${k}">${t}</button>`).join("")}</div>`;
  const testa = qui => `<h1>Livelli</h1><p class="sotto">Decidi tu chi vede cosa. Il team vede sempre tutto; ogni altra persona ha un livello, e il livello dice quali sezioni compaiono nel suo menu. I singoli corsi, spazi, documenti e strumenti si possono poi riservare ad alcuni livelli.</p>${schede(qui)}`;
  const collega = m => $$("[data-scheda]", m).forEach(b => b.onclick = () => App.vai("livelli", b.dataset.scheda));

  // ---------------------------------------------------------------- i livelli
  async function elenco(m) {
    let d = await api("/api/livelli");
    if (d.errore) { m.innerHTML = `<h1>Livelli</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const etichetta = a => (d.aree.find(x => x.nome === a) || {}).etichetta || a;
    const disegna = () => {
      const L = d.livelli;
      m.innerHTML = `${testa("")}
        ${d.admin ? "" : `<div class="avviso">Qui puoi guardare: i livelli li cambia solo l’amministratore.</div>`}
        ${d.iscrizioni_aperte ? "" : `<div class="avviso">Le registrazioni sono chiuse per tutti (lo ha deciso l’amministratore nelle impostazioni generali): finché restano chiuse nessun link d’invito funziona.</div>`}
        ${d.admin ? `<div class="barra"><button class="b p" id="lv_nuovo">Nuovo livello</button></div>` : ""}
        <div class="lv-griglia">${L.map((l, i) => `<article class="card lv-carta" data-l="${l.id}" aria-label="Livello ${esc(l.nome)}">
          <div class="lv-testa"><span class="pill nome ${esc(l.colore)}">${esc(l.nome)}</span>${l.predefinito ? pill("Predefinito", "oro") : ""}${l.esterno ? pill("Per esterni", "blu") : ""}
            <span class="lv-n"><b>${l.persone}</b> ${l.persone === 1 ? "persona" : "persone"}</span></div>
          <div class="mut" style="font-size:14px;overflow-wrap:anywhere">${esc(l.descrizione) || "Senza descrizione."}</div>
          <div><small class="mut">Sezioni che vede</small><div class="lv-aree" style="margin-top:4px">${l.aree.length ? l.aree.map(a => pill(etichetta(a), "verde")).join("") : pill("Nessuna sezione: solo Casa e Profilo")}</div></div>
          <div><small class="mut" id="lv_ll${l.id}">Link d’invito: chi si registra da qui entra in questo livello</small>
            <div class="lv-link" style="margin-top:4px"><input type="text" readonly value="${esc(l.invito)}" aria-labelledby="lv_ll${l.id}" data-link><button class="b s" data-fa="copia">Copia</button></div></div>
          <label class="lv-int"><input type="checkbox" role="switch" data-fa="aperto" ${l.aperto ? "checked" : ""} ${d.admin ? "" : "disabled"}><span>${l.aperto ? "Registrazione aperta" : "Registrazione chiusa: il link non funziona"}</span></label>
          <div class="barra"><button class="b s" data-fa="anteprima">Anteprima</button>
            ${d.admin ? `<button class="b s" data-fa="modifica">Modifica</button>
            <button class="b s" data-fa="su" aria-label="Sposta ${esc(l.nome)} più in alto" ${i ? "" : "disabled"}>↑</button><button class="b s" data-fa="giu" aria-label="Sposta ${esc(l.nome)} più in basso" ${i < L.length - 1 ? "" : "disabled"}>↓</button>
            <span class="spazio"></span><button class="b s g" data-fa="rigenera">Nuovo link</button><button class="b s g r" data-fa="elimina">Elimina</button>` : ""}</div></article>`).join("")}</div>`;
      collega(m);
      if (d.admin) $("#lv_nuovo", m).onclick = () => modifica();
      $$("[data-fa]", m).forEach(b => { const l = L.find(x => x.id === +b.closest("[data-l]").dataset.l), ev = b.type === "checkbox" ? "onchange" : "onclick"; b[ev] = () => fai(b, l); });
    };
    const aggiorna = r => { if (r.errore) { avviso(r.errore, "rosso"); return false; } d = r; disegna(); return true; };

    async function fai(b, l) {
      const fa = b.dataset.fa, L = d.livelli;
      if (fa === "copia") return copia(l.invito, $("[data-link]", b.closest("[data-l]")));
      if (fa === "anteprima") return App.vai("livelli", "anteprima/" + l.id);
      if (fa === "modifica") return modifica(l);
      if (fa === "aperto") { const r = await api(`/api/livelli/${l.id}/aperto`, {json: {aperto: b.checked}}); if (!aggiorna(r)) b.checked = !b.checked; else avviso(b.checked ? `Registrazione aperta per «${l.nome}».` : `Registrazione chiusa per «${l.nome}»: il link non funziona più.`); return; }
      if (fa === "su" || fa === "giu") { const ids = L.map(x => x.id), i = ids.indexOf(l.id), k = i + (fa === "su" ? -1 : 1); if (k < 0 || k >= ids.length) return; [ids[i], ids[k]] = [ids[k], ids[i]]; return aggiorna(await api("/api/livelli/ordine", {json: {ids}})); }
      if (fa === "rigenera") { if (!await conferma(`Creare un nuovo link d’invito per «${l.nome}»? Quello vecchio smette subito di funzionare: chi lo ha ricevuto e non si è ancora registrato non potrà più usarlo.`, "Crea il nuovo link")) return;
        if (aggiorna(await api(`/api/livelli/${l.id}/chiave`, {method: "POST"}))) avviso("Nuovo link creato: quello vecchio non funziona più."); return; }
      if (fa === "elimina") return elimina(l);
    }

    async function elimina(l) {
      if (l.predefinito) return avviso("Questo è il livello predefinito: prima scegline un altro come predefinito.", "rosso");
      const altri = d.livelli.filter(x => x.id !== l.id);
      if (!l.persone && !l.riservate) {
        if (!await conferma(`Eliminare il livello «${l.nome}»? Il suo link d’invito smette di funzionare.`, "Elimina")) return;
        const r = await api(`/api/livelli/${l.id}`, {method: "DELETE"});
        if (!r.serve_destinazione) { if (aggiorna(r)) avviso("Livello eliminato."); return; }
      }
      const c = dialogo(`<h2>Elimina «${esc(l.nome)}»</h2>
        <p class="sotto" style="margin-bottom:12px">${l.persone ? `In questo livello ${l.persone === 1 ? "c’è 1 persona" : "ci sono " + l.persone + " persone"}. ` : ""}Scegli a quale livello passare le persone e i contenuti riservati solo a questo livello: così nessuno resta senza livello e niente diventa visibile a tutti per sbaglio.</p>
        <label class="c">Passa tutto al livello<select name="sposta">${altri.map(x => `<option value="${x.id}">${esc(x.nome)}</option>`).join("")}</select></label>
        <div class="err" role="alert" style="margin-top:8px"></div>
        <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b r" id="lv_el">Sposta ed elimina</button></div>`);
      $("#lv_el", c).onclick = async () => { const r = await api(`/api/livelli/${l.id}?sposta=${+modulo(c).sposta}`, {method: "DELETE"}); if (r.errore) { $(".err", c).textContent = r.errore; return; } chiudi(); aggiorna(r); avviso("Livello eliminato."); };
    }

    function modifica(l) {
      const v = l || {nome: "", descrizione: "", colore: "verde", aree: [], esterno: false, predefinito: false};
      const c = dialogo(`<h2>${l ? `Modifica «${esc(l.nome)}»` : "Nuovo livello"}</h2>
        <p class="sotto" style="margin-bottom:10px">Un livello è un gruppo di persone che vedono le stesse cose: per esempio «Socio», «Delegato», «Esterno».</p>
        <div class="campi"><label>Nome<input type="text" name="nome" maxlength="40" value="${esc(v.nome)}" placeholder="Es. Delegato"></label>
          <label>Colore dell’etichetta<select name="colore">${Object.entries(COLORE).map(([k, t]) => `<option value="${k}" ${k === v.colore ? "selected" : ""}>${t}</option>`).join("")}</select></label>
          <label class="tutta">A chi è rivolto<input type="text" name="descrizione" maxlength="240" value="${esc(v.descrizione)}" placeholder="Una riga, per ricordarsi a cosa serve"></label></div>
        <fieldset class="lv-campo"><legend>Sezioni che vede nel menu</legend><div class="lv-spunte">${d.aree.map(a => `<label><input type="checkbox" data-area value="${esc(a.nome)}" ${v.aree.includes(a.nome) ? "checked" : ""}>${esc(a.etichetta)}</label>`).join("")}</div>
          <small class="mut">Casa e Profilo ci sono sempre. Le sezioni senza spunta non compaiono e non si possono aprire nemmeno conoscendo l’indirizzo.</small></fieldset>
        <fieldset class="lv-campo"><legend>Altre scelte</legend><div class="lv-spunte" style="flex-direction:column">
          <label><input type="checkbox" name="esterno" ${v.esterno ? "checked" : ""}>Livello per esterni: persone che non fanno parte della sede (la pagina d’ingresso le saluta come ospiti)</label>
          <label><input type="checkbox" name="predefinito" ${v.predefinito ? "checked disabled" : ""}>Livello predefinito: quello del link d’invito generale${v.predefinito ? " (lo è già)" : ""}</label></div></fieldset>
        <div class="err" role="alert" style="margin-top:8px"></div>
        <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="lv_ok">${l ? "Salva" : "Crea il livello"}</button></div>`);
      $("[name=nome]", c).focus();
      $("#lv_ok", c).onclick = async () => { const j = modulo(c); j.aree = $$("[data-area]", c).filter(i => i.checked).map(i => i.value); if (l) { j.id = l.id; if (l.predefinito) delete j.predefinito; }
        const r = await api("/api/livelli", {json: j}); if (r.errore) { $(".err", c).textContent = r.errore; return; } chiudi(); aggiorna(r); avviso(l ? "Livello salvato." : "Livello creato: copia il suo link d’invito e mandalo a chi deve entrare."); };
    }
    disegna();
  }

  // ---------------------------------------------------------------- chi vede cosa
  async function matrice(m) {
    let d = await api("/api/livelli");
    if (d.errore) { m.innerHTML = `<h1>Livelli</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    m.innerHTML = `${testa("matrice")}
      <div class="card"><h2>Chi vede cosa</h2><p class="sotto" style="margin-bottom:10px">Una riga per sezione, una colonna per livello. ${d.admin ? "Metti o togli la spunta: vale subito, dal prossimo clic della persona." : "Le spunte le cambia solo l’amministratore."}</p>
        <div class="tw"><table class="lv-mat"><thead><tr><th scope="col">Sezione</th>${d.livelli.map(l => `<th scope="col"><span class="pill ${esc(l.colore)}">${esc(l.nome)}</span><small class="mut">${persone(l.persone)}</small></th>`).join("")}<th scope="col">Team</th></tr></thead>
          <tbody>${d.aree.map(a => `<tr><th scope="row" style="font-size:14px;color:var(--ink)">${esc(a.etichetta)}</th>${d.livelli.map(l => `<td><input type="checkbox" data-l="${l.id}" data-a="${esc(a.nome)}" ${l.aree.includes(a.nome) ? "checked" : ""} ${d.admin ? "" : "disabled"} aria-label="${esc(a.etichetta)} per il livello ${esc(l.nome)}"></td>`).join("")}<td><input type="checkbox" checked disabled aria-label="${esc(a.etichetta)} per il team: sempre"></td></tr>`).join("")}</tbody></table></div>
        <p class="mut" style="margin:12px 0 0;font-size:13.5px">Per riservare un singolo corso, uno spazio della community, un documento o uno strumento ad alcuni livelli, aprilo e usa «Riservato ai livelli». Nell’<a href="#livelli/anteprima">Anteprima</a> controlli il risultato.</p></div>`;
    collega(m);
    $$(".lv-mat input[data-l]", m).forEach(i => i.onchange = async () => { i.disabled = true;
      const r = await api("/api/livelli/matrice", {json: {livello_id: +i.dataset.l, area: i.dataset.a, attiva: i.checked}}); i.disabled = false;
      if (r.errore) { i.checked = !i.checked; return avviso(r.errore, "rosso"); }
      const l = r.livelli.find(x => x.id === +i.dataset.l), a = r.aree.find(x => x.nome === i.dataset.a); avviso(`${l.nome}: ${a.etichetta} ${i.checked ? "ora si vede" : "non si vede più"}.`); });
  }

  // ---------------------------------------------------------------- persone
  async function gente(m) {
    const d = await api("/api/livelli");
    if (d.errore) { m.innerHTML = `<h1>Livelli</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const L = d.livelli, opzioni = sel => L.map(l => `<option value="${l.id}" ${l.id === sel ? "selected" : ""}>${esc(l.nome)}</option>`).join("");
    m.innerHTML = `${testa("persone")}
      <div class="barra"><input type="search" id="lv_q" placeholder="Cerca per nome o mail" aria-label="Cerca una persona per nome o mail" style="flex:1 1 200px" autocomplete="off">
        <select id="lv_f" aria-label="Mostra solo un livello"><option value="">Tutti i livelli</option>${opzioni()}</select></div>
      ${d.admin ? `<div class="barra lv-massa" id="lv_massa" hidden><span id="lv_quante" aria-live="polite"></span><span class="spazio"></span><label class="mut" style="font-size:13px">Sposta a <select id="lv_dest">${opzioni()}</select></label><button class="b p s" id="lv_sposta">Sposta</button></div>` : ""}
      <div id="lv_p" aria-live="polite"></div>`;
    collega(m);
    const z = $("#lv_p", m), scelte = new Set(); let giro = 0, attesa;
    const massa = () => { if (!d.admin) return; $("#lv_massa", m).hidden = !scelte.size; $("#lv_quante", m).textContent = scelte.size === 1 ? "1 persona scelta" : scelte.size + " persone scelte"; };
    async function carica() {
      const mio = ++giro, r = await api("/api/livelli/persone?" + new URLSearchParams({q: $("#lv_q", m).value, livello: $("#lv_f", m).value}));
      if (mio !== giro) return;
      if (r.errore) { z.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
      scelte.clear(); massa();
      if (!r.totale) { z.innerHTML = `<div class="card">${vuoto("Ancora nessuna persona registrata", "Quando qualcuno si registra con un link d’invito compare qui, già nel livello di quel link. I profili del team non hanno un livello: vedono tutto.")}</div>`; return; }
      if (!r.persone.length) { z.innerHTML = `<div class="card">${vuoto("Nessuna persona trovata", "Prova con un altro nome o togli il filtro del livello.")}</div>`; return; }
      z.innerHTML = `<p class="mut" style="margin:0 0 8px">${persone(r.persone.length)}${r.altre ? " (le prime 300: restringi con la ricerca)" : ""}</p>
        <div class="card">${d.admin ? `<label class="lv-riga" style="display:flex;gap:12px;align-items:center;margin:0 0 6px 4px;font-size:13.5px;cursor:pointer"><input type="checkbox" id="lv_tutte"> Scegli tutte quelle in elenco</label>` : ""}
        <div class="lista">${r.persone.map(p => { const l = L.find(x => x.id === p.livello_id) || {nome: "—", colore: ""};
          return `<div class="lv-riga" data-p="${p.id}">${d.admin ? `<input type="checkbox" data-scegli aria-label="Scegli ${esc(p.nome)}">` : ""}<span class="avatar" aria-hidden="true">${esc(iniziali(p.nome))}</span>
            <span class="cresce"><b>${esc(p.nome)}</b> ${p.attivo ? "" : pill("Sospeso", "rosso")}<br><small class="mut">${esc(p.email)} · ${p.ultimo ? "ultimo accesso " + esc(dataOra(p.ultimo)) : "mai entrato"}</small></span>
            ${d.admin ? `<select data-cambia aria-label="Livello di ${esc(p.nome)}">${opzioni(p.livello_id)}</select>` : pill(l.nome, l.colore)}</div>`; }).join("")}</div></div>`;
      if (!d.admin) return;
      const sposta = async (ids, lid, poi) => { const x = await api("/api/livelli/persone", {json: {ids, livello_id: lid}}); if (x.errore) { avviso(x.errore, "rosso"); return poi && poi(false); }
        const nome = (L.find(l => l.id === lid) || {}).nome; avviso(x.spostate === 1 ? `1 persona spostata a «${nome}».` : `${x.spostate} persone spostate a «${nome}».`); if (poi) poi(true); };
      $$("[data-cambia]", z).forEach(s => { let prima = s.value; s.onchange = () => sposta([+s.closest("[data-p]").dataset.p], +s.value, ok => { if (ok) { prima = s.value; if ($("#lv_f", m).value) carica(); } else s.value = prima; }); });
      $$("[data-scegli]", z).forEach(i => i.onchange = () => { const id = +i.closest("[data-p]").dataset.p; i.checked ? scelte.add(id) : scelte.delete(id); massa(); });
      $("#lv_tutte", z).onchange = e => { $$("[data-scegli]", z).forEach(i => { i.checked = e.target.checked; const id = +i.closest("[data-p]").dataset.p; e.target.checked ? scelte.add(id) : scelte.delete(id); }); massa(); };
      $("#lv_sposta", m).onclick = async () => { const lid = +$("#lv_dest", m).value, nome = (L.find(l => l.id === lid) || {}).nome;
        if (!await conferma(`Spostare ${scelte.size === 1 ? "la persona scelta" : "le " + scelte.size + " persone scelte"} al livello «${nome}»? Da subito vedranno solo quello che quel livello può vedere.`, "Sposta", false)) return;
        sposta([...scelte], lid, ok => ok && carica()); };
    }
    $("#lv_q", m).oninput = () => { clearTimeout(attesa); attesa = setTimeout(carica, 250); };
    $("#lv_f", m).onchange = carica;
    await carica();
  }

  // ---------------------------------------------------------------- anteprima
  async function anteprima(m, id) {
    const d = await api("/api/livelli");
    if (d.errore) { m.innerHTML = `<h1>Livelli</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const l = d.livelli.find(x => x.id === +id) || d.livelli[0];
    m.innerHTML = `${testa("anteprima")}
      <div class="barra"><label class="mut" style="font-size:13px">Guarda come vede la piattaforma il livello <select id="lv_chi">${d.livelli.map(x => `<option value="${x.id}" ${l && x.id === l.id ? "selected" : ""}>${esc(x.nome)}</option>`).join("")}</select></label></div><div id="lv_a"></div>`;
    collega(m);
    $("#lv_chi", m).onchange = e => App.vai("livelli", "anteprima/" + e.target.value);
    if (!l) return;
    const r = await api(`/api/livelli/${l.id}/anteprima`), z = $("#lv_a", m);
    if (r.errore) { z.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    // Le voci del menu sono quelle che la piattaforma mostrerebbe a questo livello: stessa regola del menu vero, con le sezioni arrivate dal server.
    const voci = Object.values(App.viste).filter(v => !v.nascosta && !v.soloTeam).sort((a, b) => a.ordine - b.ordine);
    const vede = v => !r.tutte.includes(v.area || v.id) || r.aree.includes(v.area || v.id);
    const si = voci.filter(vede), no = voci.filter(v => !vede(v));
    z.innerHTML = `<div class="avviso">Sola lettura: è quello che vede oggi una persona del livello <b>${esc(r.livello.nome)}</b>${r.livello.esterno ? " (livello per esterni)" : ""}, calcolato dai contenuti che ci sono adesso. Le bozze e ciò che è solo per il team non compaiono.</div>
      <div class="lv-griglia">
        <section class="card lv-carta" aria-labelledby="lv_am"><h2 id="lv_am">Nel suo menu</h2><div>${si.map(v => `<div class="lv-voce">${App.icona(v.id)}<span>${esc(v.titolo)}</span></div>`).join("")}</div>
          ${no.length ? `<div><small class="mut">Non vede</small>${no.map(v => `<div class="lv-voce no">${App.icona(v.id)}<span>${esc(v.titolo)}</span></div>`).join("")}</div>` : ""}</section>
        ${r.gruppi.map(g => `<section class="card lv-carta" aria-label="${esc(g.titolo)}"><div class="lv-testa"><h2>${esc(g.titolo)}</h2><span class="lv-n">${g.ha_area ? `<b>${g.risorse.length}</b>` : ""}</span></div>
          ${!g.ha_area ? `<p class="mut" style="margin:0">Questa sezione non è nel livello: non vede niente di quello che c’è dentro.</p>`
            : g.risorse.length ? `<div>${g.risorse.map(x => `<div class="lv-voce"><span>${esc(x.titolo)}${x.nota ? `<small>${esc(x.nota)}</small>` : ""}</span>${x.riservato ? pill("Riservato", "blu") : ""}</div>`).join("")}</div>`
            : `<p class="mut" style="margin:0">Per ora non c’è niente da vedere.</p>`}
          ${g.ha_area && g.nascoste ? `<small class="mut">${g.nascoste === 1 ? "1 contenuto è riservato" : g.nascoste + " contenuti sono riservati"} ad altri livelli e non compare.</small>` : ""}</section>`).join("")}
      </div>`;
  }

  App.registra("livelli", {titolo: "Livelli", gruppo: "Strumenti", ordine: 88, soloTeam: true, async disegna(m, par) {
    const [scheda, id] = String(par || "").split("/");
    if (scheda === "matrice") return matrice(m);
    if (scheda === "persone") return gente(m);
    if (scheda === "anteprima") return anteprima(m, id);
    return elenco(m);
  }});

  // ---------------------------------------------------------------- «Riservato ai livelli»: il campo che usano gli altri moduli
  App.livelli = {
    // -> [{id, nome, colore, esterno, …}] (solo per il team; lista vuota se non si riesce a leggere)
    async elenco() { if (!io.team) return []; const r = await api("/api/livelli"); return r.errore ? [] : r.livelli; },
    // HTML del campo: una spunta per livello. scelti = id dei livelli a cui la risorsa è riservata.
    campo(tutti, scelti = [], sezione = "la sezione") {
      if (!tutti || !tutti.length) return "";
      return `<fieldset class="lv-campo" data-livelli><legend>Riservato ai livelli</legend><div class="lv-spunte">${tutti.map(l => `<label><input type="checkbox" data-livello value="${l.id}" ${scelti.includes(l.id) ? "checked" : ""}>${esc(l.nome)}</label>`).join("")}</div>
        <small class="mut">Nessuna spunta: lo vede chiunque abbia ${esc(sezione)}. Con le spunte lo vedono solo quei livelli; per gli altri è come se non esistesse. Il team vede sempre tutto.</small></fieldset>`;
    },
    // Gli id spuntati; undefined se il campo non c'è (così chi salva non tocca la scelta di prima).
    letti(el) { return $("[data-livelli]", el) ? $$("[data-livello]", el).filter(i => i.checked).map(i => +i.value) : undefined; },
    // Le etichette «Riservato: …» da mostrare al team accanto a una risorsa.
    pillole(ids, tutti) { const nomi = (ids || []).map(i => (tutti || []).find(l => l.id === i)).filter(Boolean).map(l => l.nome); if (!nomi.length) return "";
      const lungo = nomi.length > 2 || nomi.join(", ").length > 26;   // un'etichetta non va a capo: se i nomi sono tanti si dice quanti sono
      return `<span class="pill blu" title="Riservato ai livelli: ${esc(nomi.join(", "))}">${esc(lungo ? `Riservato a ${nomi.length} livelli` : "Riservato: " + nomi.join(", "))}</span>`; }
  };
})();
