// Regia dei contenuti — bacheca, calendario, elenco e risultati di video, lezioni, post e newsletter. Solo team.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  const SCHEDE = [["bacheca", "Bacheca"], ["calendario", "Calendario"], ["elenco", "Elenco"], ["risultati", "Risultati"]];
  const TONO = {idea: "", lavorazione: "oro", pronto: "blu", programmato: "blu", pubblicato: "verde"};
  const COLONNA_VUOTA = {idea: "Le idee scritte al volo arrivano qui.", lavorazione: "Quello su cui si sta lavorando.", pronto: "Finito, in attesa di una data.",
    programmato: "Ha una data di uscita fissata.", pubblicato: "Quello che è già uscito."};
  const MESI = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  const GIORNI = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"];
  const num = n => n === null || n === undefined ? "—" : Number(n).toLocaleString("it-IT");
  const due = n => String(n).padStart(2, "0");
  const iso = (a, m, g) => `${a}-${due(m)}-${due(g)}`;
  const piuGiorni = (t, n) => { const [a, m, g] = t.split("-").map(Number), d = new Date(a, m - 1, g + n); return iso(d.getFullYear(), d.getMonth() + 1, d.getDate()); };
  const breve = t => { const [, m, g] = t.split("-"); return `${+g} ${MESI[+m - 1].slice(0, 3)}`; };
  const giornoDi = x => x.stato === "pubblicato" ? (x.data_uscita || x.data_prevista) : x.data_prevista;
  const telefono = window.matchMedia("(max-width: 700px)");

  let D = null, scheda = "bacheca", mese = "", corpo = null, noto = 0;
  const filtri = {testo: "", tipo: "", canale: "", serie: "", stato: ""};
  const periodo = {dal: "", al: "", per: "visualizzazioni"};

  // Numero accanto alla voce di menu: contenuti oltre la data prevista e non ancora usciti. Il menu viene ridisegnato a ogni cambio di pagina.
  const fraseRitardo = n => n ? (n === 1 ? "Un contenuto è" : n + " contenuti sono") + " oltre la data prevista." : "";
  const segna = n => { noto = n || 0; App.conto("regia", noto); const e = $("#rscad"); if (e) e.textContent = fraseRitardo(noto); };
  if (io.team) {
    const nav = $("#nav"); if (nav) new MutationObserver(() => App.conto("regia", noto)).observe(nav, {childList: true});
    api("/api/regia/conto").then(r => { if (r && !r.errore) segna(r.scaduti); });
  }

  if (!$("#regia-stile")) {
    const s = document.createElement("style"); s.id = "regia-stile";
    s.textContent = `.rg-cal{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:6px}.rg-gs{font-size:12px;color:var(--mut);font-weight:600;text-transform:uppercase;padding:0 4px}
      .rg-g{background:var(--card);border:1px solid var(--bordo);border-radius:10px;min-height:104px;padding:4px;min-width:0;cursor:pointer}.rg-g:hover{border-color:var(--verde)}
      .rg-g.oggi{border-color:var(--verde);box-shadow:inset 0 0 0 1px var(--verde)}.rg-g.fuori{background:none;border-style:dashed;cursor:default}.rg-g.fuori:hover{border-color:var(--bordo)}
      .rg-n{background:none;border:0;font:inherit;font-weight:700;font-size:13px;color:var(--mut);cursor:pointer;padding:2px 5px;border-radius:6px}.rg-g.oggi .rg-n{color:var(--verde)}
      .rg-chip{display:block;width:100%;max-width:100%;text-align:left;border:0;cursor:pointer;font:inherit;font-size:12px;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-top:3px;border-radius:6px;padding:3px 6px}
      .rg-tit{background:none;border:0;padding:0;font:inherit;font-weight:600;text-align:left;cursor:pointer;color:var(--ink);overflow-wrap:anywhere;white-space:normal}.rg-tit:hover{color:var(--verde)}
      .rg-riga{display:flex;gap:6px;align-items:center;flex-wrap:wrap;margin-top:8px}.rg-riga select{flex:1;min-width:0;padding:4px 8px;font-size:13px}
      .rg-fs{border:1px solid var(--bordo);border-radius:10px;padding:8px 12px 12px;margin:0;min-width:0}.rg-fs legend{font-size:13px;color:var(--mut);font-weight:500;padding:0 4px}
      .rg-fs input[type=checkbox]{width:18px;height:18px;flex:none;margin:0}.rg-canali{display:flex;flex-wrap:wrap;gap:8px 16px}.rg-canali label{display:flex;gap:6px;align-items:center;font-size:14px;color:var(--ink)}
      .rg-passo{display:flex;gap:8px;align-items:center;margin-top:6px}.rg-passo input[type=text]{flex:1;min-width:0;margin:0}
      .rg-barre{display:grid;grid-template-columns:minmax(80px,max-content) minmax(40px,1fr) max-content;gap:8px 12px;align-items:center;font-size:14px}.rg-barre>span:nth-child(3n+1){overflow-wrap:anywhere}
      .rg-idea{display:flex;gap:8px;flex-wrap:wrap;align-items:flex-end}.rg-idea label{flex:1 1 220px}
      .rg-lg>div{align-items:flex-start}.rg-lg .rg-dn{flex:none;width:64px;font-weight:600}.rg-lg .rg-chip{margin-top:0;margin-bottom:3px;white-space:normal}`;
    document.head.append(s);
  }

  const statoPill = x => pill(x.stato_nome, TONO[x.stato]);
  const fatti = x => x.passi.filter(p => p.fatto).length;
  const perId = id => D.contenuti.find(x => x.id === +id);

  function applica(r) {   // dopo un salvataggio: aggiorna i dati in memoria senza ricaricare tutto
    if (r.contenuto) { const i = D.contenuti.findIndex(x => x.id === r.contenuto.id); if (i < 0) D.contenuti.unshift(r.contenuto); else D.contenuti[i] = r.contenuto; }
    D.serie = [...new Set(D.contenuti.map(x => x.serie).filter(Boolean))].sort((a, b) => a.localeCompare(b, "it"));
    if (r.scaduti !== undefined) segna(r.scaduti);
    disegnaCorpo();
  }
  async function sposta(id, stato) {
    const r = await api("/api/regia/" + id, {json: {stato}});
    if (r.errore) { avviso(r.errore, "rosso"); return; }
    avviso(stato === "pubblicato" ? "Segnato come pubblicato: quando hai i numeri, scrivili nei risultati" : "Spostato in «" + r.contenuto.stato_nome + "»"); applica(r);
  }

  // ------------------------------------------------------------ finestra di un contenuto
  function apri(x, pre = {}) {
    const nuovo = !x; x = x || {titolo: "", tipo: "video", stato: "idea", canali: [], passi: null, data_prevista: "", data_uscita: "", serie: "", link_materiale: "", link_pubblico: "", note: "", risultati_letti: "", ...pre};
    let passi = (x.passi || D.checklist[x.tipo] .map(t => ({testo: t, fatto: false}))).map(p => ({...p})), toccati = passi.length > 0 && !nuovo;
    const canali = [...new Set([...D.canali, ...x.canali])];
    const apriLink = u => /^https?:\/\//i.test(u || "") ? `<a href="${esc(u)}" target="_blank" rel="noopener noreferrer">Apri</a>` : "";
    const c = dialogo(`<h2>${nuovo ? "Nuovo contenuto" : "Scheda del contenuto"}</h2>
      <div class="campi" style="margin-top:12px">
        <label class="tutta">Titolo<input type="text" name="titolo" maxlength="200" value="${esc(x.titolo)}" placeholder="Es. Come si legge la busta paga"></label>
        <label>Tipo<select name="tipo">${D.tipi.map(([k, n]) => `<option value="${k}" ${k === x.tipo ? "selected" : ""}>${esc(n)}</option>`).join("")}</select></label>
        <label>Stato<select name="stato">${D.stati.map(([k, n]) => `<option value="${k}" ${k === x.stato ? "selected" : ""}>${esc(n)}</option>`).join("")}</select></label>
        <label>Data prevista<input type="date" name="data_prevista" value="${esc(x.data_prevista)}"></label>
        <label>Data di uscita<input type="date" name="data_uscita" value="${esc(x.data_uscita)}"></label>
        <label>Responsabile<select name="responsabile_id"><option value="">Nessuno</option>${D.team.map(u => `<option value="${u.id}" ${u.id === x.responsabile_id ? "selected" : ""}>${esc(u.nome)}</option>`).join("")}</select></label>
        <label>Serie o progetto<input type="text" name="serie" maxlength="80" value="${esc(x.serie)}" list="rg-serie" placeholder="Es. il nome di un corso"><datalist id="rg-serie">${D.serie.map(s => `<option value="${esc(s)}">`).join("")}</datalist></label>
        <fieldset class="rg-fs tutta"><legend>Canali</legend><div class="rg-canali">${canali.map(k => `<label><input type="checkbox" data-canale="${esc(k)}" ${x.canali.includes(k) ? "checked" : ""}>${esc(k)}</label>`).join("")}</div></fieldset>
        <label>Link al materiale <span id="rl1">${apriLink(x.link_materiale)}</span><input type="url" name="link_materiale" maxlength="500" value="${esc(x.link_materiale)}" placeholder="https://… cartella, copione, bozza"></label>
        <label>Link pubblico <span id="rl2">${apriLink(x.link_pubblico)}</span><input type="url" name="link_pubblico" maxlength="500" value="${esc(x.link_pubblico)}" placeholder="https://… dove si vede una volta uscito"></label>
        <fieldset class="rg-fs tutta"><legend>Passi da fare</legend><div id="rpassi"></div>
          <div class="rg-passo"><input type="text" id="rpn" maxlength="120" placeholder="Aggiungi un passo e premi Invio" aria-label="Nuovo passo"><button class="b s" id="rpa" type="button">Aggiungi</button></div></fieldset>
        <label class="tutta">Note<textarea name="note" maxlength="4000" placeholder="Appunti, scaletta, cose da ricordare">${esc(x.note)}</textarea></label>
        <fieldset class="rg-fs tutta"><legend>Risultati, da scrivere a mano dopo l’uscita</legend><div class="campi">
          ${D.metriche.map(([k, n]) => `<label>${esc(n)}<input type="number" name="${k}" min="0" step="1" inputmode="numeric" value="${x[k] ?? ""}"></label>`).join("")}
          <label>Letti il<input type="date" name="risultati_letti" value="${esc(x.risultati_letti)}"></label></div></fieldset>
      </div>
      <div class="barra" style="margin:14px 0 0"><button class="b p" id="rsalva">Salva</button><button class="b" data-chiudi>Annulla</button><span class="err" id="rerr" role="alert" style="flex:1"></span>${nuovo ? "" : `<button class="b r" id="relim">Elimina</button>`}</div>`, {largo: true});
    const boxPassi = $("#rpassi", c);
    const leggiPassi = () => { passi = $$(".rg-passo[data-i]", boxPassi).map(r => ({testo: $("input[type=text]", r).value.trim(), fatto: $("input[type=checkbox]", r).checked})).filter(p => p.testo); };
    const mostraPassi = () => {
      boxPassi.innerHTML = passi.length ? passi.map((p, i) => `<div class="rg-passo" data-i="${i}"><input type="checkbox" ${p.fatto ? "checked" : ""} aria-label="Fatto: ${esc(p.testo)}"><input type="text" maxlength="120" value="${esc(p.testo)}" aria-label="Passo ${i + 1}"><button class="b s r" type="button" data-via="${i}" aria-label="Togli il passo ${esc(p.testo)}">Togli</button></div>`).join("")
        : `<small class="mut">Nessun passo: aggiungine uno qui sotto, oppure imposta quelli abituali da «Canali e passi».</small>`;
      $$("[data-via]", boxPassi).forEach(b => b.onclick = () => { leggiPassi(); passi.splice(+b.dataset.via, 1); toccati = true; mostraPassi(); });
      $$("input", boxPassi).forEach(i => i.onchange = () => { toccati = true; });
    };
    mostraPassi();
    const aggiungiPasso = () => { const i = $("#rpn", c), t = i.value.trim(); if (!t) return; leggiPassi(); passi.push({testo: t, fatto: false}); toccati = true; i.value = ""; mostraPassi(); i.focus(); };
    $("#rpa", c).onclick = aggiungiPasso; $("#rpn", c).onkeydown = e => { if (e.key === "Enter") { e.preventDefault(); aggiungiPasso(); } };
    $("[name=tipo]", c).onchange = e => { if (!toccati) { passi = D.checklist[e.target.value].map(t => ({testo: t, fatto: false})); mostraPassi(); } };
    $("[name=stato]", c).onchange = e => { const u = $("[name=data_uscita]", c); if (e.target.value === "pubblicato" && !u.value) u.value = D.oggi; };
    $("#rsalva", c).onclick = async e => {
      leggiPassi(); const j = modulo(c); j.passi = passi; j.canali = $$("[data-canale]", c).filter(i => i.checked).map(i => i.dataset.canale);
      const err = $("#rerr", c);
      if (j.titolo.trim().length < 2) { err.textContent = "Scrivi un titolo."; $("[name=titolo]", c).focus(); return; }
      e.target.disabled = true; const r = await api(nuovo ? "/api/regia" : "/api/regia/" + x.id, {json: j}); e.target.disabled = false;
      if (r.errore) { err.textContent = r.errore; return; }
      chiudi(); avviso(nuovo ? "Contenuto aggiunto" : "Salvato"); applica(r);
    };
    if (!nuovo) $("#relim", c).onclick = async () => {
      if (!await conferma(`Eliminare «${x.titolo}»? Si perdono anche passi, note e risultati.`, "Elimina")) return;
      const r = await api("/api/regia/" + x.id, {method: "DELETE"});
      if (r.errore) { $("#rerr", c).textContent = r.errore; return; }
      D.contenuti = D.contenuti.filter(y => y.id !== x.id); chiudi(); avviso("Contenuto eliminato"); applica(r);
    };
    if (nuovo) $("[name=titolo]", c).focus();
  }

  function apriImpostazioni() {
    const c = dialogo(`<h2>Canali e passi abituali</h2><p class="sotto">Una voce per riga. I passi qui sotto vengono proposti ogni volta che crei un contenuto di quel tipo; quelli già creati non cambiano.</p>
      <label class="c">Canali<textarea id="ric" rows="5">${esc(D.canali.join("\n"))}</textarea></label>
      <h3 style="margin:16px 0 8px">Passi per ogni tipo di contenuto</h3>
      <div class="campi">${D.tipi.map(([k, n]) => `<label>${esc(n)}<textarea data-tipo="${k}" rows="5">${esc(D.checklist[k].join("\n"))}</textarea></label>`).join("")}</div>
      <div class="barra" style="margin:14px 0 0"><button class="b p" id="ris">Salva</button><button class="b" data-chiudi>Annulla</button><span class="err" id="rie" role="alert"></span></div>`, {largo: true});
    $("#ris", c).onclick = async () => {
      const r = await api("/api/regia/impostazioni", {json: {canali: $("#ric", c).value.split("\n"), checklist: Object.fromEntries($$("[data-tipo]", c).map(t => [t.dataset.tipo, t.value.split("\n")]))}});
      if (r.errore) { $("#rie", c).textContent = r.errore; return; }
      D.canali = r.canali; D.checklist = r.checklist; chiudi(); avviso("Impostazioni salvate"); disegnaCorpo();
    };
  }

  // ------------------------------------------------------------ bacheca
  function carta(x) {
    const i = D.stati.findIndex(s => s[0] === x.stato), poi = D.stati[i + 1], g = giornoDi(x), tot = x.passi.length;
    return `<div class="scheda" data-apri="${x.id}"><button class="rg-tit" data-apri="${x.id}">${esc(x.titolo)}</button>
      <div style="margin-top:5px">${pill(x.tipo_nome, "blu")} ${x.in_ritardo ? pill("in ritardo", "rosso") : ""} ${x.stato === "programmato" && !x.data_prevista ? pill("senza data", "oro") : ""}</div>
      <small class="mut" style="display:block;margin-top:5px">${[g ? (x.stato === "pubblicato" ? "uscito il " : "previsto il ") + data(g) : "", x.responsabile, x.serie, x.canali.join(", ")].filter(Boolean).map(esc).join(" · ") || "senza data"}</small>
      ${tot ? `<div style="display:flex;gap:8px;align-items:center;margin-top:7px"><div class="prog" style="flex:1" role="img" aria-label="${fatti(x)} passi fatti su ${tot}"><i style="width:${Math.round(fatti(x) / tot * 100)}%"></i></div><small class="mut">${fatti(x)}/${tot}</small></div>` : ""}
      <div class="rg-riga"><select data-sposta="${x.id}" aria-label="Sposta «${esc(x.titolo)}» in un altro stato">${D.stati.map(([k, n]) => `<option value="${k}" ${k === x.stato ? "selected" : ""}>${esc(n)}</option>`).join("")}</select>
        ${poi ? `<button class="b s" data-avanti="${x.id}" data-stato="${poi[0]}" aria-label="Sposta «${esc(x.titolo)}» in ${esc(poi[1])}">→ ${esc(poi[1])}</button>` : ""}</div></div>`;
  }
  function bacheca() {
    if (!D.contenuti.length) { corpo.innerHTML = `<div class="card">${vuoto("Ancora nessun contenuto", "Scrivi un’idea nel campo qui sopra e premi Invio: finisce nella prima colonna. Poi la sposti avanti man mano che prende forma, fino a «Pubblicato».")}</div>`; return; }
    const lontano = "9999";
    corpo.innerHTML = `<div class="colonne">${D.stati.map(([k, n]) => {
      const v = D.contenuti.filter(x => x.stato === k).sort((a, b) => k === "pubblicato" ? (b.data_uscita || "").localeCompare(a.data_uscita || "") || b.id - a.id : (a.data_prevista || lontano).localeCompare(b.data_prevista || lontano) || b.id - a.id);
      const visibili = k === "pubblicato" ? v.slice(0, 12) : v;
      return `<section class="col" aria-label="${esc(n)}"><h3><span>${esc(n)}</span><span class="mut">${v.length}</span></h3>${visibili.map(carta).join("") || `<p class="mut" style="font-size:13px;margin:4px">${COLONNA_VUOTA[k]}</p>`}
        ${v.length > visibili.length ? `<button class="b s" data-tutti style="width:100%;justify-content:center">Altri ${v.length - visibili.length} nell’Elenco</button>` : ""}</section>`; }).join("")}</div>`;
    $$("[data-sposta]", corpo).forEach(s => { s.onclick = e => e.stopPropagation(); s.onchange = () => sposta(s.dataset.sposta, s.value); });
    $$("[data-avanti]", corpo).forEach(b => b.onclick = e => { e.stopPropagation(); sposta(b.dataset.avanti, b.dataset.stato); });
    $$(".scheda", corpo).forEach(s => s.onclick = () => apri(perId(s.dataset.apri)));
    $$("[data-tutti]", corpo).forEach(b => b.onclick = () => { Object.assign(filtri, {testo: "", tipo: "", canale: "", serie: "", stato: "pubblicato"}); cambia("elenco"); });
  }

  // ------------------------------------------------------------ calendario
  function calendario() {
    if (!mese) mese = D.oggi.slice(0, 7);
    const [a, m] = mese.split("-").map(Number), primo = (new Date(a, m - 1, 1).getDay() + 6) % 7, giorni = new Date(a, m, 0).getDate();
    const perGiorno = {}; D.contenuti.forEach(x => { const g = giornoDi(x); if (g && g.startsWith(mese)) (perGiorno[g] ||= []).push(x); });
    const senza = D.contenuti.filter(x => !giornoDi(x)).length, nelMese = Object.values(perGiorno).reduce((s, v) => s + v.length, 0);
    const chip = x => `<button class="pill ${x.in_ritardo ? "rosso" : TONO[x.stato]} rg-chip" data-apri="${x.id}" title="${esc(x.titolo)} · ${esc(x.stato_nome)}">${esc(x.titolo)}<span class="mut" style="font-weight:500"> · ${esc(x.stato_nome)}</span></button>`;
    const nomeGiorno = g => `${g} ${MESI[m - 1]}`;
    let griglia;
    if (telefono.matches) {
      griglia = `<div class="card"><div class="lista rg-lg">${Array.from({length: giorni}, (_, i) => { const g = i + 1, t = iso(a, m, g), v = perGiorno[t] || [];
        return `<div><span class="rg-dn ${t === D.oggi ? "ok" : v.length ? "" : "mut"}">${GIORNI[(primo + i) % 7]} ${g}</span><span class="cresce">${v.map(chip).join("") || (t === D.oggi ? `<small class="mut">oggi</small>` : "")}</span><button class="b s" data-giorno="${t}" aria-label="Aggiungi un contenuto il ${nomeGiorno(g)}">+</button></div>`; }).join("")}</div></div>`;
    } else {
      const celle = [];
      for (let i = 0; i < primo; i++) celle.push(`<div class="rg-g fuori" aria-hidden="true"></div>`);
      for (let g = 1; g <= giorni; g++) { const t = iso(a, m, g), v = perGiorno[t] || [];
        celle.push(`<div class="rg-g ${t === D.oggi ? "oggi" : ""}" data-giorno="${t}"><button class="rg-n" data-giorno="${t}" aria-label="Aggiungi un contenuto il ${nomeGiorno(g)}${t === D.oggi ? " (oggi)" : ""}">${g}</button>${v.map(chip).join("")}</div>`); }
      while (celle.length % 7) celle.push(`<div class="rg-g fuori" aria-hidden="true"></div>`);
      griglia = `<div class="rg-cal">${GIORNI.map(g => `<div class="rg-gs">${g}</div>`).join("")}${celle.join("")}</div>`;
    }
    corpo.innerHTML = `<div class="barra"><button class="b" id="rcp" aria-label="Mese precedente">‹</button><h2 style="min-width:170px;text-align:center" aria-live="polite">${MESI[m - 1]} ${a}</h2><button class="b" id="rcs" aria-label="Mese successivo">›</button>
        <button class="b" id="rco" ${mese === D.oggi.slice(0, 7) ? "disabled" : ""}>Oggi</button><span class="spazio"></span>
        <small class="mut">${nelMese === 1 ? "1 contenuto" : nelMese + " contenuti"} nel mese${senza ? ` · ${senza} senza data (in Bacheca ed Elenco)` : ""}</small></div>
      ${griglia}<p class="mut" style="font-size:13px;margin:10px 2px 0">${telefono.matches ? "Tocca + per mettere un contenuto in quel giorno." : "Clicca un giorno per metterci un contenuto; clicca un contenuto per aprirlo."} Chi è già uscito sta nel giorno di uscita, gli altri nella data prevista.</p>`;
    const salta = n => { const d = new Date(a, m - 1 + n, 1); mese = `${d.getFullYear()}-${due(d.getMonth() + 1)}`; calendario(); };
    $("#rcp", corpo).onclick = () => salta(-1); $("#rcs", corpo).onclick = () => salta(1); $("#rco", corpo).onclick = () => { mese = D.oggi.slice(0, 7); calendario(); };
    $$("[data-apri]", corpo).forEach(b => b.onclick = e => { e.stopPropagation(); apri(perId(b.dataset.apri)); });
    $$("[data-giorno]", corpo).forEach(b => b.onclick = e => { e.stopPropagation(); apri(null, {data_prevista: b.dataset.giorno, stato: "lavorazione"}); });
  }
  telefono.addEventListener("change", () => { if ((scheda === "calendario" || scheda === "elenco") && corpo && corpo.isConnected) disegnaCorpo(); });

  // ------------------------------------------------------------ elenco
  function elenco() {
    if (!D.contenuti.length) { corpo.innerHTML = `<div class="card">${vuoto("Ancora nessun contenuto", "Scrivi un’idea nel campo qui sopra, oppure usa «Nuovo contenuto» per compilare subito tutta la scheda.")}</div>`; return; }
    const canali = [...new Set([...D.canali, ...D.contenuti.flatMap(x => x.canali)])];
    const sel = (id, nome, voci, v) => `<select id="${id}" aria-label="Filtra per ${nome}"><option value="">${nome === "serie" ? "Tutte le serie" : nome === "canale" ? "Tutti i canali" : nome === "tipo" ? "Tutti i tipi" : "Tutti gli stati"}</option>${voci.map(([k, n]) => `<option value="${esc(k)}" ${k === v ? "selected" : ""}>${esc(n)}</option>`).join("")}</select>`;
    corpo.innerHTML = `<div class="barra"><input type="search" id="rft" value="${esc(filtri.testo)}" placeholder="Cerca nel titolo, nelle note, nella serie" aria-label="Cerca tra i contenuti" style="flex:1 1 200px" autocomplete="off">
        ${sel("rfy", "tipo", D.tipi, filtri.tipo)}${sel("rfc", "canale", canali.map(k => [k, k]), filtri.canale)}${sel("rfs", "serie", D.serie.map(k => [k, k]), filtri.serie)}${sel("rfo", "stato", D.stati, filtri.stato)}
        <button class="b" id="rfx">Togli i filtri</button></div><div id="rtab"></div>`;
    const tab = $("#rtab", corpo);
    const righe = () => {
      const t = filtri.testo.trim().toLowerCase();
      const v = D.contenuti.filter(x => (!filtri.tipo || x.tipo === filtri.tipo) && (!filtri.stato || x.stato === filtri.stato) && (!filtri.canale || x.canali.includes(filtri.canale)) && (!filtri.serie || x.serie === filtri.serie)
        && (!t || [x.titolo, x.note, x.serie, x.responsabile, x.tipo_nome].join(" ").toLowerCase().includes(t)))
        .sort((p, q) => (giornoDi(q) || "0").localeCompare(giornoDi(p) || "0") || q.id - p.id);
      $("#rfx", corpo).disabled = !Object.values(filtri).some(Boolean);
      if (!v.length) { tab.innerHTML = `<div class="card">${vuoto("Nessun contenuto con questi filtri", "Togli un filtro o cambia le parole cercate.")}</div>`; return; }
      const quanti = `<p class="mut" style="margin:0 0 8px">${v.length === 1 ? "1 contenuto" : v.length + " contenuti"}${v.length < D.contenuti.length ? " su " + D.contenuti.length : ""}</p>`;
      if (telefono.matches) tab.innerHTML = quanti + `<div class="card"><div class="lista">${v.map(x => `<div data-apri="${x.id}" style="cursor:pointer;flex-wrap:wrap"><span class="cresce"><button class="rg-tit" data-apri="${x.id}">${esc(x.titolo)}</button><br>
          <small>${[x.tipo_nome, data(giornoDi(x)), x.responsabile, x.serie, x.canali.join(", "), x.passi.length ? `passi ${fatti(x)}/${x.passi.length}` : ""].filter(Boolean).map(esc).join(" · ")}</small></span>
          <span>${statoPill(x)}${x.in_ritardo ? " " + pill("in ritardo", "rosso") : ""}</span></div>`).join("")}</div></div>`;
      else tab.innerHTML = quanti + `
        <div class="card"><div class="tw"><table><tr><th>Titolo</th><th>Tipo</th><th>Canali</th><th>Stato</th><th>Data</th><th>Responsabile</th><th>Serie</th><th class="n">Passi</th></tr>
        ${v.map(x => `<tr class="clic" data-apri="${x.id}"><td style="min-width:180px"><button class="rg-tit" data-apri="${x.id}">${esc(x.titolo)}</button></td><td>${esc(x.tipo_nome)}</td><td>${esc(x.canali.join(", "))}</td>
          <td>${statoPill(x)}${x.in_ritardo ? " " + pill("in ritardo", "rosso") : ""}</td><td style="white-space:nowrap">${esc(data(giornoDi(x)))}</td><td>${esc(x.responsabile || "")}</td><td>${esc(x.serie)}</td><td class="n">${x.passi.length ? fatti(x) + "/" + x.passi.length : ""}</td></tr>`).join("")}</table></div></div>`;
      $$("tr[data-apri], .lista > [data-apri]", tab).forEach(r => r.onclick = () => apri(perId(r.dataset.apri)));
    };
    const lega = (id, k) => { $("#" + id, corpo).onchange = e => { filtri[k] = e.target.value; righe(); }; };
    lega("rfy", "tipo"); lega("rfc", "canale"); lega("rfs", "serie"); lega("rfo", "stato");
    $("#rft", corpo).oninput = e => { filtri.testo = e.target.value; righe(); };
    $("#rfx", corpo).onclick = () => { Object.keys(filtri).forEach(k => filtri[k] = ""); elenco(); };
    righe();
  }

  // ------------------------------------------------------------ risultati
  async function risultati() {
    if (!periodo.al) { periodo.al = D.oggi; periodo.dal = piuGiorni(D.oggi, -89); }
    corpo.innerHTML = `<div class="barra"><label>Dal <input type="date" id="rrd" value="${periodo.dal}"></label><label>al <input type="date" id="rra" value="${periodo.al}"></label>
        <button class="b s" data-giorni="29">30 giorni</button><button class="b s" data-giorni="89">90 giorni</button><button class="b s" data-giorni="anno">Quest’anno</button><span class="spazio"></span>
        <label>Guarda <select id="rrp">${D.metriche.map(([k, n]) => `<option value="${k}" ${k === periodo.per ? "selected" : ""}>${esc(n)}</option>`).join("")}</select></label></div><div id="rris"><p class="mut">Carico…</p></div>`;
    const ris = $("#rris", corpo);
    const carica = async () => {
      const r = await api("/api/regia/risultati?" + new URLSearchParams(periodo));
      if (r.errore) { ris.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
      const per = r.per, nomePer = Object.fromEntries(r.metriche)[per].toLowerCase(), T = r.totale;
      if (!T.contenuti) { ris.innerHTML = `<div class="card">${vuoto("Nessun contenuto uscito in questo periodo", "Qui si contano i contenuti nello stato «Pubblicato» con la data di uscita tra le due date. Allarga il periodo, oppure segna come pubblicato quello che è già uscito.")}</div>`; return; }
      const barre = (voci, vuotoTesto) => { const mas = Math.max(1, ...voci.map(v => v.totali[per] || 0));
        return voci.length ? `<div class="rg-barre">${voci.map(v => `<span>${esc(v.nome)} <small class="mut">(${v.contenuti})</small></span><div class="prog" role="img" aria-label="${esc(v.nome)}: ${num(v.totali[per])} ${nomePer}"><i style="width:${Math.round((v.totali[per] || 0) / mas * 100)}%"></i></div><b>${num(v.totali[per])}</b>`).join("")}</div>` : `<p class="mut">${vuotoTesto}</p>`; };
      const tabella = (voci, prima) => `<div class="tw" style="margin-top:12px"><table><tr><th>${prima}</th><th class="n">Usciti</th>${r.metriche.map(([, n]) => `<th class="n">${esc(n)}</th>`).join("")}</tr>
        ${voci.map(v => `<tr><td>${esc(v.nome)}</td><td class="n">${v.contenuti}</td>${r.metriche.map(([k]) => `<td class="n"><b>${num(v.totali[k])}</b>${v.medie[k] !== null ? `<br><small class="mut">media ${num(v.medie[k])}</small>` : ""}</td>`).join("")}</tr>`).join("")}</table></div>`;
      const masM = Math.max(1, ...r.migliori.map(x => x[per] || 0)), masR = Math.max(1, ...r.ritmo.map(s => s.n));
      ris.innerHTML = `<div class="kpi"><div class="k"><span>Contenuti usciti</span><b>${T.contenuti}</b><small class="mut">${T.con_risultati} con i risultati scritti</small></div>
          ${r.metriche.map(([k, n]) => `<div class="k"><span>${esc(n)}</span><b>${num(T.totali[k])}</b><small class="mut">${T.medie[k] !== null ? "media " + num(T.medie[k]) + " a contenuto" : "ancora nessun numero"}</small></div>`).join("")}</div>
        ${r.senza_risultati.length ? `<div class="avviso">${r.senza_risultati.length === 1 ? "Un contenuto uscito non ha ancora i risultati" : r.senza_risultati.length + " contenuti usciti non hanno ancora i risultati"}: ${r.senza_risultati.map(x => `<button class="b s" data-apri="${x.id}" style="margin:2px">${esc(x.titolo)}</button>`).join(" ")}</div>` : ""}
        <div class="due"><div class="card"><h2>Per tipo</h2><p class="sotto" style="margin-bottom:10px">Totale di ${esc(nomePer)}; tra parentesi quanti contenuti.</p>${barre(r.per_tipo, "")}${tabella(r.per_tipo, "Tipo")}</div>
          <div class="card"><h2>Per canale</h2><p class="sotto" style="margin-bottom:10px">Un contenuto uscito su più canali conta in ognuno.</p>${barre(r.per_canale, "Nessun contenuto del periodo ha un canale indicato.")}${r.per_canale.length ? tabella(r.per_canale, "Canale") : ""}</div></div>
        <div class="due" style="margin-top:14px"><div class="card"><h2>Quelli andati meglio</h2><p class="sotto" style="margin-bottom:10px">I primi cinque per ${esc(nomePer)}.</p>
            ${r.migliori.length ? `<div class="rg-barre">${r.migliori.map((x, i) => `<span><button class="rg-tit" data-apri="${x.id}">${i + 1}. ${esc(x.titolo)}</button><br><small class="mut">${esc(x.tipo_nome)} · ${esc(data(x.data_uscita))}</small></span><div class="prog" role="img" aria-label="${num(x[per])} ${nomePer}"><i class="oro" style="width:${Math.round(x[per] / masM * 100)}%"></i></div><b>${num(x[per])}</b>`).join("")}</div>` : `<p class="mut">Nessun contenuto del periodo ha questo numero: aprine uno e scrivilo nei risultati.</p>`}</div>
          <div class="card"><h2>Ritmo di pubblicazione</h2><p class="sotto" style="margin-bottom:10px">In media <b>${num(r.media_settimana)}</b> a settimana, su ${r.ritmo.length} settimane.</p>
            <div class="rg-barre">${r.ritmo.map(s => `<span class="mut">dal ${breve(s.da)}</span><div class="prog" role="img" aria-label="Settimana dal ${breve(s.da)}: ${s.n} usciti"><i style="width:${Math.round(s.n / masR * 100)}%"></i></div><b>${s.n}</b>`).join("")}</div></div></div>
        <p class="mut" style="font-size:13px;margin-top:12px">Tutti i numeri vengono da quello che è stato scritto a mano nelle schede: un campo lasciato vuoto non conta come zero.</p>`;
      $$("[data-apri]", ris).forEach(b => b.onclick = () => apri(perId(b.dataset.apri)));
    };
    $("#rrd", corpo).onchange = e => { periodo.dal = e.target.value; carica(); }; $("#rra", corpo).onchange = e => { periodo.al = e.target.value; carica(); };
    $("#rrp", corpo).onchange = e => { periodo.per = e.target.value; carica(); };
    $$("[data-giorni]", corpo).forEach(b => b.onclick = () => { periodo.al = D.oggi; periodo.dal = b.dataset.giorni === "anno" ? D.oggi.slice(0, 4) + "-01-01" : piuGiorni(D.oggi, -b.dataset.giorni); risultati(); });
    await carica();
  }

  function disegnaCorpo() { if (!corpo || !corpo.isConnected) return; ({bacheca, calendario, elenco, risultati})[scheda](); }
  function cambia(s) {
    scheda = s; $$("#rschede button").forEach(b => { const on = b.dataset.s === s; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); });
    history.replaceState(null, "", "#regia/" + s); disegnaCorpo();
  }

  App.registra("regia", {titolo: "Regia", gruppo: "Contenuti", ordine: 70, soloTeam: true, async disegna(m, par) {
    if (SCHEDE.some(s => s[0] === par)) scheda = par;
    const r = await api("/api/regia");
    if (r.errore) { m.innerHTML = `<h1>Regia dei contenuti</h1><div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    D = r; segna(r.scaduti);
    m.innerHTML = `<h1>Regia dei contenuti</h1><p class="sotto">Video, lezioni, short, post e newsletter in un posto solo: dall’idea all’uscita, e poi i risultati. <b id="rscad">${fraseRitardo(r.scaduti)}</b></p>
      <div class="rg-idea" style="margin-bottom:14px"><label class="c">Un’idea al volo<input type="text" id="ridea" maxlength="200" placeholder="Scrivila e premi Invio" enterkeyhint="done" autocomplete="off"></label>
        <button class="b p" id="rideab">Aggiungi idea</button><button class="b" id="rnuovo">Nuovo contenuto</button><button class="b" id="rimp">Canali e passi</button></div>
      <div class="schede" id="rschede" role="tablist" aria-label="Modi di guardare la regia">${SCHEDE.map(([k, n]) => `<button role="tab" data-s="${k}" aria-selected="${k === scheda}" class="${k === scheda ? "on" : ""}">${n}</button>`).join("")}</div>
      <div id="rcorpo" role="tabpanel" aria-label="Contenuti della regia"></div>`;
    corpo = $("#rcorpo", m);
    const idea = $("#ridea", m);
    const aggiungi = async () => {
      const t = idea.value.trim(); if (t.length < 2) { idea.focus(); return; }
      idea.disabled = true; const x = await api("/api/regia", {json: {titolo: t, tipo: "altro", stato: "idea"}}); idea.disabled = false;
      if (x.errore) { avviso(x.errore, "rosso"); return; }
      idea.value = ""; avviso("Idea aggiunta"); applica(x); idea.focus();
    };
    idea.onkeydown = e => { if (e.key === "Enter") aggiungi(); };
    $("#rideab", m).onclick = aggiungi; $("#rnuovo", m).onclick = () => apri(null); $("#rimp", m).onclick = apriImpostazioni;
    $$("#rschede button", m).forEach(b => b.onclick = () => cambia(b.dataset.s));
    disegnaCorpo();
  }});
})();
