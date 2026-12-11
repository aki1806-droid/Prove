// Strumenti — le cose utili che il team mette a disposizione: link, pagine, file, video, calcolatrici.
// Indirizzi: #strumenti (griglia) · #strumenti/ID (lo strumento aperto) · solo team: #strumenti/m/ID e #strumenti/m/nuovo (editor)
"use strict";
(() => {
  const {$, $$, esc, api, io, avviso, conferma, modulo, pill, vuoto} = App;
  const va = p => App.vai("strumenti", p);

  // Icone tra cui il team sceglie (tratto, 24×24). Niente immagini caricate: così la griglia resta ordinata.
  const ICONE = {
    attrezzo: "M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z",
    calcolo: "M6 3h12a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1V4a1 1 0 0 1 1-1zM8 7h8M8 12h.01M12 12h.01M16 12h.01M8 16h.01M12 16h.01M16 16h.01",
    documento: "M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8zM14 3v5h5M9 13h6M9 17h6",
    link: "M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1",
    video: "M4 6h16v12H4zM10 9.5v5l4.5-2.5z",
    libro: "M5 4h13a1 1 0 0 1 1 1v15H6.5a1.5 1.5 0 0 1 0-3H19M5 4v14.5",
    euro: "M17 6.5a6.5 6.5 0 1 0 0 11M4 10h9M4 14h8",
    calendario: "M7 3v3M17 3v3M4 9h16M5 5h14a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1z",
    scudo: "M12 3l8 3v6c0 4.5-3.2 7.8-8 9-4.8-1.2-8-4.5-8-9V6z",
    cuore: "M12 20s-7-4.4-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.6-7 10-7 10z",
    lampadina: "M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.3 1 2.1h5c0-.8.4-1.6 1-2.1A6 6 0 0 0 12 3z",
    stella: "M12 3l2.7 5.6 6.1.9-4.4 4.3 1 6.1L12 17l-5.4 2.9 1-6.1L3.2 9.5l6.1-.9z"};
  const NOMI_ICONE = {attrezzo: "Attrezzo", calcolo: "Calcolatrice", documento: "Documento", link: "Link", video: "Video", libro: "Libro", euro: "Euro", calendario: "Calendario", scudo: "Scudo", cuore: "Cuore", lampadina: "Lampadina", stella: "Stella"};
  const TIPI = {link: "Link", pagina: "Pagina", file: "File", video: "Video", calcolo: "Calcolatrice"};
  const COLORI = {verde: "Verde", blu: "Blu", oro: "Oro", rosso: "Rosso"};
  App.icone.strumenti = ICONE.attrezzo;
  const ico = (n, lato = 24) => `<svg viewBox="0 0 24 24" width="${lato}" height="${lato}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${ICONE[n] || ICONE.attrezzo}"/></svg>`;

  const stile = document.createElement("style");
  stile.textContent = `
.st-griglia{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:14px}
.st-carta{margin:0!important;display:flex;flex-direction:column;gap:10px;text-align:left;font:inherit;color:inherit;text-decoration:none;cursor:pointer;transition:transform .12s,box-shadow .12s,border-color .12s;width:100%}
.st-carta:hover,.st-carta:focus-visible{border-color:var(--verde);transform:translateY(-2px);box-shadow:var(--ombra)}
.st-carta h3{font-size:16.5px;line-height:1.3;overflow-wrap:anywhere}.st-carta p{margin:0;color:var(--mut);font-size:14px;overflow-wrap:anywhere}
.st-ic{flex:none;width:46px;height:46px;border-radius:13px;display:grid;place-items:center;background:var(--verde2);color:var(--verde)}
.st-ic.blu{background:var(--blu2);color:var(--blu)}.st-ic.rosso{background:var(--rosso2);color:var(--rosso)}.st-ic.oro{background:var(--oro2);color:color-mix(in srgb,var(--oro) 55%,var(--ink))}
.st-piede{margin-top:auto;display:flex;gap:6px;align-items:center;flex-wrap:wrap;font-size:13px;color:var(--mut)}.st-piede .va{margin-left:auto;color:var(--verde);font-weight:600;white-space:nowrap}
.st-gest{display:flex;gap:6px;align-items:center;flex-wrap:wrap;border-top:1px solid var(--grigio2);padding-top:10px}
.st-chips{display:flex;gap:6px;flex-wrap:wrap;margin:0 0 14px}
.st-eroe{display:flex;gap:14px;align-items:flex-start;margin-bottom:16px}.st-eroe .st-ic{width:56px;height:56px;border-radius:16px}.st-eroe h1{overflow-wrap:anywhere}.st-eroe>div{min-width:0}
.st-testo{font-size:16px;line-height:1.7;max-width:70ch;overflow-wrap:anywhere}.st-testo p{margin:0 0 14px}.st-testo ul{margin:0 0 14px;padding-left:22px}.st-testo li{margin:4px 0}.st-testo>:last-child{margin-bottom:0}
.st-video{aspect-ratio:16/9;background:var(--ink);border-radius:var(--r);overflow:hidden;max-width:900px}.st-video iframe{width:100%;height:100%;border:0;display:block}
.st-calc{max-width:560px}.st-calc label.c{margin-bottom:12px}.st-un{display:flex;gap:8px;align-items:center}.st-un input{flex:1;min-width:0}.st-un span{color:var(--mut);white-space:nowrap}
.st-ris{background:var(--verde2);border-radius:var(--r);padding:16px;margin-top:14px}.st-ris small{display:block;color:var(--verde);font-weight:600}
.st-ris b{font-size:34px;font-weight:800;letter-spacing:-.02em;font-variant-numeric:tabular-nums;color:var(--verde);overflow-wrap:anywhere}
.st-icone{display:flex;gap:6px;flex-wrap:wrap}.st-icone label{cursor:pointer;display:block!important}.st-icone input{position:absolute;opacity:0;width:1px!important;height:1px}
.st-icone span{width:42px;height:42px;border-radius:11px;border:1px solid var(--bordo);display:grid;place-items:center;color:var(--mut)}
.st-icone input:checked+span{border-color:var(--verde);background:var(--verde2);color:var(--verde)}.st-icone input:focus-visible+span{outline:2px solid var(--verde);outline-offset:2px}
.st-campo{display:grid;grid-template-columns:minmax(0,2fr) minmax(0,1.3fr) minmax(0,1fr) minmax(0,1fr) auto;gap:8px;align-items:end;padding:10px 0;border-bottom:1px solid var(--grigio2)}
.st-campo label{font-size:12.5px;color:var(--mut);display:block;min-width:0}.st-campo input{width:100%;margin-top:3px}
@media(max-width:700px){.st-campo{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}.st-campo label:first-child{grid-column:1/-1}}
.st-nomi{display:flex;gap:6px;flex-wrap:wrap;margin:6px 0 0}`;
  document.head.append(stile);

  // Testo delle pagine: riga vuota = paragrafo, «- » = elenco, **grassetto**. Tutto passa da esc: niente HTML di chi scrive.
  function formatta(t) {
    const forte = s => esc(s).replace(/\*\*(.+?)\*\*/g, "<b>$1</b>");
    let out = "", par = [], lista = [];
    const chiudiPar = () => { if (par.length) out += `<p>${par.map(forte).join("<br>")}</p>`; par = []; };
    const chiudiLista = () => { if (lista.length) out += `<ul>${lista.map(x => `<li>${forte(x)}</li>`).join("")}</ul>`; lista = []; };
    for (const riga of String(t || "").replace(/\r/g, "").split("\n")) {
      const s = riga.trim();
      if (!s) { chiudiPar(); chiudiLista(); } else if (s.startsWith("- ")) { chiudiPar(); lista.push(s.slice(2)); } else { chiudiLista(); par.push(s); }
    }
    chiudiPar(); chiudiLista(); return out;
  }
  const peso = b => b > 1048576 ? (b / 1048576).toFixed(1).replace(".", ",") + " MB" : Math.max(1, Math.round(b / 1024)) + " KB";
  const NOME_FILE = {pdf: "PDF", docx: "Word", xlsx: "Excel", zip: "Archivio zip"};
  const httpsSicuro = u => /^https:\/\/[^\s<>"'`\\]+$/.test(u || "");
  const numero = (n, dec) => Number(n).toLocaleString("it-IT", {minimumFractionDigits: dec, maximumFractionDigits: dec});
  const quante = n => `${n} ${n === 1 ? "apertura" : "aperture"}`;

  // ------------------------------------------------------------ griglia
  let filtro = {q: "", cat: ""};
  async function griglia(m) {
    const d = await api("/api/strumenti");
    if (d.errore) { m.innerHTML = `<h1>Strumenti</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const tutti = d.strumenti, livelli = io.team && App.livelli ? await App.livelli.elenco() : [];
    if (filtro.cat && !d.categorie.includes(filtro.cat)) filtro.cat = "";
    m.innerHTML = `<div class="barra" style="align-items:flex-start"><div style="flex:1;min-width:0"><h1>Strumenti</h1>
        <p class="sotto">${io.team ? "Le cose utili che metti a disposizione di soci ed esterni: link, pagine, file da scaricare, video, calcolatrici. Li prepari in bozza, li pubblichi quando sono pronti e puoi riservarli ad alcuni livelli."
          : "Le cose utili preparate dalla sede: guide, moduli da scaricare, video, calcolatrici. Scegli quello che ti serve."}</p></div>
        ${io.team ? `<button class="b p" id="st_nuovo">Nuovo strumento</button>` : ""}</div>
      ${tutti.length ? `<div class="barra"><input type="search" id="st_q" value="${esc(filtro.q)}" placeholder="Cerca uno strumento" aria-label="Cerca uno strumento" style="flex:1 1 220px" autocomplete="off"></div>
        ${d.categorie.length ? `<div class="st-chips" role="group" aria-label="Categorie"><button class="b s ${filtro.cat ? "" : "on"}" data-cat="" aria-pressed="${!filtro.cat}">Tutti</button>${d.categorie.map(c => `<button class="b s ${filtro.cat === c ? "on" : ""}" data-cat="${esc(c)}" aria-pressed="${filtro.cat === c}">${esc(c)}</button>`).join("")}</div>` : ""}
        <div id="st_g" aria-live="polite"></div>`
        : `<div class="card">${io.team ? vuoto("Crea il primo strumento", "Uno strumento è una scheda che apre qualcosa di utile: il link a un servizio, una pagina di istruzioni, un modulo da scaricare, un video, una piccola calcolatrice. Lo prepari in bozza e lo pubblichi quando è pronto.") + `<div class="barra" style="justify-content:center;margin:0 0 12px"><button class="b p" id="st_nuovo2">Crea uno strumento</button></div>`
          : vuoto("Ancora nessuno strumento", "Quando la sede pubblica una guida, un modulo o una calcolatrice li trovi qui.")}</div>`}`;
    $$("#st_nuovo, #st_nuovo2", m).forEach(b => b.onclick = () => va("m/nuovo"));
    if (!tutti.length) return;
    const g = $("#st_g", m);
    const carta = (s, i, n) => {
      const corpo = `<div style="display:flex;gap:12px;align-items:center"><span class="st-ic ${esc(s.colore)}">${ico(s.icona)}</span><h3 style="flex:1;min-width:0">${esc(s.titolo)}</h3></div>
        ${s.descrizione ? `<p>${esc(s.descrizione)}</p>` : ""}
        <div class="st-piede">${pill(TIPI[s.tipo] || s.tipo)}${s.categoria ? `<span>${esc(s.categoria)}</span>` : ""}<span class="va">${s.tipo === "link" ? "Apri il link ↗" : s.tipo === "file" ? "Scarica →" : s.tipo === "calcolo" ? "Calcola →" : "Apri →"}</span></div>`;
      if (io.team) return `<article class="card st-carta" data-s="${s.id}" tabindex="0" aria-label="${esc(s.titolo)}">${corpo}
        <div class="st-gest" data-ferma>${s.stato === "pubblicato" ? pill("Pubblicato", "verde") : pill("Bozza", "oro")}${App.livelli ? App.livelli.pillole(s.livelli, livelli) : ""}<small class="mut">${quante(s.aperture)}${s.aperture ? ` · ${s.aperture_30} in 30 giorni` : ""}</small></div>
        ${s.manca && s.stato !== "pubblicato" ? `<small class="mut" data-ferma>Per pubblicare: ${esc(s.manca)}</small>` : ""}
        <div class="barra" style="margin:0" data-ferma><button class="b s" data-mod="${s.id}">Modifica</button><span class="spazio"></span>
          <button class="b s" data-su="${s.id}" aria-label="Sposta ${esc(s.titolo)} prima" ${i ? "" : "disabled"}>↑</button><button class="b s" data-giu="${s.id}" aria-label="Sposta ${esc(s.titolo)} dopo" ${i < n - 1 ? "" : "disabled"}>↓</button></div></article>`;
      return s.tipo === "link" && httpsSicuro(s.link) ? `<a class="card st-carta" href="${esc(s.link)}" target="_blank" rel="noopener noreferrer" data-link="${s.id}">${corpo}</a>` : `<button type="button" class="card st-carta" data-s="${s.id}">${corpo}</button>`;
    };
    function disegna() {
      const q = filtro.q.trim().toLowerCase();
      const visti = tutti.filter(s => (!filtro.cat || s.categoria === filtro.cat) && (!q || (s.titolo + " " + s.descrizione + " " + s.categoria).toLowerCase().includes(q)));
      const libero = !q && !filtro.cat;   // l'ordine si cambia solo guardando l'elenco intero
      g.innerHTML = visti.length ? `<div class="st-griglia">${visti.map((s, i) => carta(s, libero ? i : 0, libero ? visti.length : 1)).join("")}</div>` : `<div class="card">${vuoto("Nessuno strumento trovato", "Prova con un’altra parola o scegli «Tutti».")}</div>`;
      $$("[data-s]", g).forEach(a => { a.onclick = e => { if (!e.target.closest("[data-ferma]")) va(a.dataset.s); }; a.onkeydown = e => { if (e.key === "Enter" && e.target === a) va(a.dataset.s); }; });
      $$("[data-link]", g).forEach(a => a.onclick = () => { api(`/api/strumenti/${a.dataset.link}/apri`, {method: "POST"}); });   // conta l'apertura; il link si apre da solo
      $$("[data-mod]", g).forEach(b => b.onclick = () => va("m/" + b.dataset.mod));
      const sposta = async (id, verso) => { const ids = tutti.map(s => s.id), i = ids.indexOf(id), k = i + verso; if (k < 0 || k >= ids.length) return; [ids[i], ids[k]] = [ids[k], ids[i]];
        const r = await api("/api/strumenti/ordine", {json: {ids}}); if (r.errore) return avviso(r.errore, "rosso"); [tutti[i], tutti[k]] = [tutti[k], tutti[i]]; disegna(); };
      $$("[data-su]", g).forEach(b => b.onclick = () => sposta(+b.dataset.su, -1));
      $$("[data-giu]", g).forEach(b => b.onclick = () => sposta(+b.dataset.giu, 1));
    }
    $("#st_q", m).oninput = e => { filtro.q = e.target.value; disegna(); };
    $$("[data-cat]", m).forEach(b => b.onclick = () => { filtro.cat = b.dataset.cat; $$("[data-cat]", m).forEach(x => { const on = x === b; x.classList.toggle("on", on); x.setAttribute("aria-pressed", on); }); disegna(); });
    disegna();
  }

  // ------------------------------------------------------------ uno strumento aperto
  async function aperto(m, id) {
    const r = await api(`/api/strumenti/${id}/apri`, {method: "POST"});
    const indietro = `<div class="barra"><button class="b g s" id="st_ind">← Tutti gli strumenti</button><span class="spazio"></span>${io.team && !r.errore ? `<button class="b s" id="st_mod">Modifica</button>` : ""}</div>`;
    if (r.errore) { m.innerHTML = `${indietro}<div class="card">${vuoto("Questo strumento non c’è", "Forse è stato tolto, oppure non è tra quelli che puoi usare.")}</div>`; $("#st_ind", m).onclick = () => va(""); return; }
    const s = r.strumento;
    let corpo = "";
    if (s.tipo === "link") corpo = httpsSicuro(s.link) ? `<div class="card"><p style="margin:0 0 12px">Questo strumento apre una pagina fuori dalla piattaforma, in una nuova scheda.</p><a class="b p" href="${esc(s.link)}" target="_blank" rel="noopener noreferrer">Apri il link ↗</a></div>` : `<div class="card">${vuoto("Link non ancora pronto", "Il team deve ancora scrivere l’indirizzo.")}</div>`;
    else if (s.tipo === "pagina") corpo = `<div class="card"><div class="st-testo">${formatta(s.testo) || `<p class="mut">Questa pagina è ancora vuota.</p>`}</div></div>`;
    else if (s.tipo === "file") corpo = s.file ? `<div class="card"><div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap"><span class="st-ic ${esc(s.colore)}">${ico("documento")}</span><div style="flex:1 1 180px;min-width:0;overflow-wrap:anywhere"><b>${esc(s.file.nome)}</b><br><small class="mut">${NOME_FILE[s.file.tipo] || "File"} · ${peso(s.file.peso)}</small></div><a class="b p" href="${esc(s.file.url)}" download>Scarica</a></div></div>` : `<div class="card">${vuoto("File non ancora caricato", "Il team deve ancora caricare il file.")}</div>`;
    else if (s.tipo === "video") corpo = s.video && /^https:\/\/(www\.youtube-nocookie\.com|player\.vimeo\.com)\//.test(s.video) ? `<div class="st-video"><iframe src="${esc(s.video)}" title="${esc(s.titolo)}" allow="accelerometer; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>` : `<div class="card">${vuoto("Video non ancora pronto", "Il team deve ancora aggiungere il video.")}</div>`;
    else if (s.tipo === "calcolo") corpo = s.calcolo ? `<form class="card st-calc" id="st_calc" novalidate>${s.calcolo.campi.map(f => `<label class="c">${esc(f.etichetta)}<span class="st-un"><input type="text" inputmode="decimal" name="${esc(f.nome)}" value="${f.predefinito === null || f.predefinito === undefined ? "" : esc(String(f.predefinito).replace(".", ","))}" autocomplete="off">${f.unita ? `<span>${esc(f.unita)}</span>` : ""}</span></label>`).join("")}
        <div class="barra" style="margin:4px 0 0"><button class="b p" type="submit">Calcola</button><span class="err" role="alert" id="st_ce"></span></div>
        <div class="st-ris" id="st_ris" hidden aria-live="polite"></div>
        ${s.calcolo.nota ? `<p class="mut" style="margin:12px 0 0;font-size:13.5px;overflow-wrap:anywhere">${esc(s.calcolo.nota)}</p>` : ""}
        <p class="mut" style="margin:10px 0 0;font-size:12.5px">Il conto è indicativo: per i casi particolari chiedi alla sede.</p></form>` : `<div class="card">${vuoto("Calcolatrice non ancora pronta", "Il team deve ancora definire i campi e la formula.")}</div>`;
    m.innerHTML = `${indietro}
      ${io.team ? `<div class="avviso">${s.stato === "pubblicato" ? "Stai guardando lo strumento come lo vede chi lo apre. Le aperture del team non si contano." : "Questo strumento è in bozza: lo vede solo il team."}</div>` : ""}
      <div class="st-eroe"><span class="st-ic ${esc(s.colore)}">${ico(s.icona, 28)}</span><div><h1>${esc(s.titolo)}</h1><p class="sotto" style="margin-bottom:0">${esc(s.descrizione || (TIPI[s.tipo] || ""))}</p></div></div>${corpo}`;
    $("#st_ind", m).onclick = () => va("");
    if ($("#st_mod", m)) $("#st_mod", m).onclick = () => va("m/" + s.id);
    const f = $("#st_calc", m);
    if (f) f.onsubmit = async e => { e.preventDefault(); const err = $("#st_ce", m), ris = $("#st_ris", m); err.textContent = "";
      const x = await api(`/api/strumenti/${s.id}/calcola`, {json: {valori: modulo(f)}});
      if (x.errore) { ris.hidden = true; err.textContent = x.errore; return; }
      ris.hidden = false; ris.innerHTML = `<small>${esc(x.etichetta)}</small><b>${esc(numero(x.risultato, x.decimali))}</b>${x.unita ? ` <span>${esc(x.unita)}</span>` : ""}`; };
  }

  // ------------------------------------------------------------ editor (team)
  const slug = t => { let s = String(t || "").normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "").slice(0, 20).replace(/_+$/, ""); if (s && !/^[a-z]/.test(s)) s = "v_" + s; return s; };

  async function editor(m, id) {
    const nuovo = id === "nuovo";
    const [base, r, livelli] = await Promise.all([api("/api/strumenti"), nuovo ? {} : api("/api/strumenti/" + id), App.livelli ? App.livelli.elenco() : []]);
    if (base.errore || r.errore) { m.innerHTML = `<div class="barra"><button class="b g s" id="st_ind">← Tutti gli strumenti</button></div><div class="avviso rosso">${esc(base.errore || r.errore)}</div>`; $("#st_ind", m).onclick = () => va(""); return; }
    const s = r.strumento || {titolo: "", descrizione: "", categoria: "", tipo: "link", icona: "attrezzo", colore: "verde", stato: "bozza", link: "", testo: "", video_url: "", file: null, calcolo: null, livelli: []};
    const calc = s.calcolo || {campi: [{nome: "", etichetta: "", unita: "", predefinito: null}], formula: "", risultato: "", unita: "", decimali: 2, nota: ""};
    m.innerHTML = `<div class="barra"><button class="b g s" id="st_ind">← Tutti gli strumenti</button><span class="spazio"></span>${nuovo ? "" : `<button class="b s" id="st_vedi">Vedi com’è</button>`}</div>
      <h1 style="overflow-wrap:anywhere">${nuovo ? "Nuovo strumento" : esc(s.titolo)}</h1><p class="sotto">Scegli che cosa apre lo strumento e scrivi due righe che lo spieghino. Resta in bozza finché non scegli «Pubblicato».</p>
      <div class="card" id="st_f"><h2>La scheda</h2><div class="campi" style="margin-top:10px">
        <label class="tutta">Titolo<input type="text" name="titolo" maxlength="120" value="${esc(s.titolo)}" placeholder="Es. Calcola le ore di permesso"></label>
        <label class="tutta">Descrizione breve<input type="text" name="descrizione" maxlength="300" value="${esc(s.descrizione)}" placeholder="A cosa serve, in una riga"></label>
        <label>Che cos’è<select name="tipo">${Object.entries(base.tipi).map(([k, t]) => `<option value="${k}" ${k === s.tipo ? "selected" : ""}>${esc(t)}</option>`).join("")}</select></label>
        <label>Categoria<input type="text" name="categoria" maxlength="40" value="${esc(s.categoria)}" list="st_cat" placeholder="Es. Busta paga"><datalist id="st_cat">${base.categorie.map(c => `<option value="${esc(c)}">`).join("")}</datalist></label>
        <label>Colore<select name="colore">${base.colori.map(k => `<option value="${k}" ${k === s.colore ? "selected" : ""}>${COLORI[k] || k}</option>`).join("")}</select></label>
        <label>Stato<select name="stato"><option value="bozza">Bozza: lo vede solo il team</option><option value="pubblicato" ${s.stato === "pubblicato" ? "selected" : ""}>Pubblicato</option></select></label></div>
        <fieldset style="border:0;padding:0;margin:14px 0 0;min-width:0"><legend class="mut" style="font-size:13px;font-weight:500;padding:0;margin-bottom:6px">Icona</legend><div class="st-icone">${base.icone.map(k => `<label title="${NOMI_ICONE[k] || k}"><input type="radio" name="icona_s" value="${k}" ${k === s.icona ? "checked" : ""} aria-label="${NOMI_ICONE[k] || k}"><span>${ico(k, 22)}</span></label>`).join("")}</div></fieldset>
        ${App.livelli ? App.livelli.campo(livelli, s.livelli || [], "la sezione Strumenti") : ""}</div>
      <div class="card"><h2>Il contenuto</h2><div id="st_c" style="margin-top:10px"></div></div>
      <div class="barra" style="margin:16px 0 0"><button class="b p" id="st_salva">Salva</button><button class="b" id="st_ann">Annulla</button><span class="err" role="alert" id="st_e"></span><span class="spazio"></span>${nuovo ? "" : `<button class="b r" id="st_del">Elimina</button>`}</div>`;
    const f = $("#st_f", m), c = $("#st_c", m), err = $("#st_e", m), tipo = () => $("[name=tipo]", f).value;
    $("#st_ind", m).onclick = $("#st_ann", m).onclick = () => va("");
    if ($("#st_vedi", m)) $("#st_vedi", m).onclick = () => va(String(s.id));

    // i valori scritti restano anche se si cambia tipo e poi si torna indietro
    const tenuti = {link: s.link || "", testo: s.testo || "", video_url: s.video_url || "", calcolo: JSON.parse(JSON.stringify(calc))};
    const leggiCalc = () => { if (!$("#st_campi", c)) return tenuti.calcolo;
      tenuti.calcolo = {campi: $$(".st-campo", c).map(x => ({etichetta: $("[data-k=etichetta]", x).value, nome: $("[data-k=nome]", x).value.trim().toLowerCase(), unita: $("[data-k=unita]", x).value, predefinito: $("[data-k=predefinito]", x).value})),
        formula: $("[name=formula]", c).value, risultato: $("[name=risultato]", c).value, unita: $("[name=unita_r]", c).value, decimali: +$("[name=decimali]", c).value, nota: $("[name=nota]", c).value};
      return tenuti.calcolo; };
    const tieni = () => { const i = $("[name=link]", c), t = $("[name=testo]", c), v = $("[name=video_url]", c); if (i) tenuti.link = i.value; if (t) tenuti.testo = t.value; if (v) tenuti.video_url = v.value; leggiCalc(); };

    function contenuto() {
      const t = tipo();
      if (t === "link") c.innerHTML = `<label class="c">Indirizzo da aprire<input type="url" name="link" maxlength="500" value="${esc(tenuti.link)}" placeholder="https://…"></label><small class="mut">Deve cominciare con https://. Si apre in una nuova scheda.</small>`;
      else if (t === "pagina") c.innerHTML = `<label class="c">Testo della pagina<textarea name="testo" maxlength="30000" style="min-height:260px">${esc(tenuti.testo)}</textarea></label>
        <small class="mut">Una riga vuota separa i paragrafi. Una riga che comincia con «- » diventa un punto elenco. Due asterischi **così** fanno il grassetto.</small>`;
      else if (t === "video") c.innerHTML = `<label class="c">Link del video (YouTube o Vimeo)<input type="url" name="video_url" maxlength="300" value="${esc(tenuti.video_url)}" placeholder="https://www.youtube.com/watch?v=…"></label><small class="mut">Il video si guarda dentro la piattaforma, senza pubblicità collegata al profilo di chi guarda.</small>`;
      else if (t === "file") c.innerHTML = `${s.file ? `<p style="margin:0 0 10px;overflow-wrap:anywhere">File di adesso: <b>${esc(s.file.nome)}</b> <small class="mut">· ${NOME_FILE[s.file.tipo] || "File"} · ${peso(s.file.peso)}</small> <a class="b s" href="${esc(s.file.url)}" download>Scarica</a></p>` : ""}
        <label class="c">${s.file ? "Sostituiscilo con un altro file" : "File da far scaricare"}<input type="file" name="file" accept=".pdf,.docx,.xlsx,.zip"></label><small class="mut">PDF, Word (.docx), Excel (.xlsx) o archivio .zip, al massimo 20 MB. Il file viene caricato quando salvi.</small>`;
      else { const k = tenuti.calcolo;
        c.innerHTML = `<div class="avviso">La formula la scrive il team, e il team ne risponde: la piattaforma fa solo il conto. Prima di pubblicare provala con un esempio di cui conosci il risultato, e nella nota scrivi da dove vengono i numeri (contratto, articolo, anno).</div>
          <h3>I campi da compilare</h3><p class="mut" style="margin:2px 0 0;font-size:13.5px">Ogni campo è un numero che la persona scrive. Il «nome nella formula» è la parola con cui lo richiami: lettere minuscole, numeri e trattino basso (es. ore, paga_oraria).</p>
          <div id="st_campi"></div><div class="barra" style="margin:10px 0 16px"><button class="b s" type="button" id="st_piu">Aggiungi un campo</button></div>
          <label class="c">Formula<input type="text" name="formula" maxlength="300" value="${esc(k.formula)}" placeholder="Es. (ore * paga_oraria) * 1,30" autocomplete="off" spellcheck="false"></label>
          <small class="mut">Si possono usare solo i nomi dei campi, i numeri, i segni + − * / e le parentesi. Tocca un nome per inserirlo:</small><div class="st-nomi" id="st_nomi"></div>
          <div class="campi" style="margin-top:14px"><label>Nome del risultato<input type="text" name="risultato" maxlength="80" value="${esc(k.risultato)}" placeholder="Es. Importo lordo"></label>
            <label>Unità del risultato<input type="text" name="unita_r" maxlength="16" value="${esc(k.unita)}" placeholder="Es. €, ore, giorni"></label>
            <label>Cifre dopo la virgola<select name="decimali">${[0, 1, 2, 3, 4].map(n => `<option ${n === k.decimali ? "selected" : ""}>${n}</option>`).join("")}</select></label>
            <label class="tutta">Nota per chi la usa (da dove vengono i numeri)<input type="text" name="nota" maxlength="300" value="${esc(k.nota || "")}" placeholder="Es. Maggiorazione del 30% prevista dall’art. … del contratto"></label></div>
          <div class="barra" style="margin:14px 0 0"><button class="b" type="button" id="st_prova">Prova la formula</button><span id="st_pr" aria-live="polite"></span></div>`;
        const z = $("#st_campi", c);
        const riga = (x, n) => `<div class="st-campo"><label>Domanda ${n + 1}<input type="text" data-k="etichetta" maxlength="80" value="${esc(x.etichetta || "")}" placeholder="Es. Ore lavorate"></label>
          <label>Nome nella formula<input type="text" data-k="nome" maxlength="30" value="${esc(x.nome || "")}" placeholder="ore" autocapitalize="off" spellcheck="false" ${x.nome ? "data-mio" : ""}></label>
          <label>Unità<input type="text" data-k="unita" maxlength="16" value="${esc(x.unita || "")}" placeholder="ore"></label>
          <label>Esempio<input type="text" data-k="predefinito" inputmode="decimal" maxlength="14" value="${x.predefinito === null || x.predefinito === undefined ? "" : esc(String(x.predefinito).replace(".", ","))}" placeholder="8"></label>
          <button class="b s r" type="button" data-via aria-label="Togli la domanda ${n + 1}">Togli</button></div>`;
        const nomi = () => { const nn = $$("[data-k=nome]", z).map(i => i.value.trim().toLowerCase()).filter(Boolean);
          $("#st_nomi", c).innerHTML = nn.length ? nn.map(n => `<button type="button" class="b s" data-ins="${esc(n)}">${esc(n)}</button>`).join("") : `<small class="mut">Scrivi prima i campi.</small>`;
          $$("[data-ins]", c).forEach(b => b.onclick = () => { const i = $("[name=formula]", c), a = i.selectionStart ?? i.value.length, e = i.selectionEnd ?? a; i.value = i.value.slice(0, a) + b.dataset.ins + i.value.slice(e); i.focus(); i.setSelectionRange(a + b.dataset.ins.length, a + b.dataset.ins.length); }); };
        const campi = () => { z.innerHTML = tenuti.calcolo.campi.map(riga).join("");
          $$(".st-campo", z).forEach((x, n) => { const et = $("[data-k=etichetta]", x), no = $("[data-k=nome]", x);
            et.oninput = () => { if (!no.hasAttribute("data-mio")) { no.value = slug(et.value); nomi(); } };   // il nome si propone da solo finché non lo scrivi tu
            no.oninput = () => { no.setAttribute("data-mio", ""); nomi(); };
            $("[data-via]", x).onclick = () => { leggiCalc(); tenuti.calcolo.campi.splice(n, 1); if (!tenuti.calcolo.campi.length) tenuti.calcolo.campi.push({}); campi(); }; });
          nomi(); };
        campi();
        $("#st_piu", c).onclick = () => { leggiCalc(); if (tenuti.calcolo.campi.length >= 12) return avviso("Al massimo 12 campi.", "rosso"); tenuti.calcolo.campi.push({}); campi(); const u = $$("[data-k=etichetta]", z).pop(); if (u) u.focus(); };
        $("#st_prova", c).onclick = async () => { const x = await api("/api/strumenti/prova", {json: {calcolo: leggiCalc()}}), p = $("#st_pr", c);
          if (x.errore || x.messaggio) { p.className = "err"; p.textContent = x.errore || x.messaggio; return; }
          p.className = "ok"; p.textContent = `Con i valori d’esempio: ${x.etichetta} = ${numero(x.risultato, x.decimali)}${x.unita ? " " + x.unita : ""}`; };
      }
    }
    contenuto();
    $("[name=tipo]", f).onchange = () => { contenuto(); };
    c.addEventListener("input", tieni);

    $("#st_salva", m).onclick = async e => {
      tieni(); err.textContent = "";
      const v = modulo($(".campi", f)), t = v.tipo, file = t === "file" ? ($("[name=file]", c).files || [])[0] : null;
      const j = {titolo: v.titolo, descrizione: v.descrizione, categoria: v.categoria, tipo: t, colore: v.colore, stato: v.stato, icona: ($("[name=icona_s]:checked", f) || {}).value};
      if (!nuovo) j.id = s.id;
      const liv = App.livelli ? App.livelli.letti(f) : undefined; if (liv !== undefined) j.livelli = liv;
      if (t === "link") j.link = tenuti.link.trim(); else if (t === "pagina") j.testo = tenuti.testo; else if (t === "video") j.video_url = tenuti.video_url.trim(); else if (t === "calcolo") j.calcolo = leggiCalc();
      if (file) {
        if (!/\.(pdf|docx|xlsx|zip)$/i.test(file.name)) { err.textContent = "Si possono caricare solo PDF, .docx, .xlsx e .zip."; return; }
        if (file.size > 20 * 1024 * 1024) { err.textContent = "File troppo grande: il massimo è 20 MB."; return; }
        if (!s.file) j.stato = "bozza";   // senza file non si può pubblicare: prima si salva in bozza, poi si carica, poi si pubblica
      }
      const b = e.target; b.disabled = true; b.textContent = file ? "Salvo e carico…" : "Salvo…";
      const fine = t => { b.disabled = false; b.textContent = "Salva"; if (t) err.textContent = t; };
      let x = await api("/api/strumenti", {json: j});
      if (x.errore) return fine(x.errore);
      if (file) { const fd = new FormData(); fd.append("file", file); const y = await api(`/api/strumenti/${x.id}/file`, {body: fd});
        if (y.errore) { fine(y.errore + (nuovo ? " Lo strumento è stato salvato in bozza." : "")); if (nuovo) va("m/" + x.id); return; }
        if (v.stato === "pubblicato" && j.stato === "bozza") { const k = await api("/api/strumenti", {json: {id: x.id, stato: "pubblicato"}}); if (k.errore) { fine(k.errore); if (nuovo) va("m/" + x.id); return; } } }
      fine(); avviso(v.stato === "pubblicato" ? "Salvato: lo strumento è pubblicato." : "Salvato in bozza."); va("");
    };
    if ($("#st_del", m)) $("#st_del", m).onclick = async () => {
      if (!await conferma(`Eliminare lo strumento «${s.titolo}»? Si perdono anche il file caricato e il conto delle aperture. Non si può tornare indietro.`, "Elimina")) return;
      const x = await api("/api/strumenti/" + s.id, {method: "DELETE"}); if (x.errore) return avviso(x.errore, "rosso"); avviso("Strumento eliminato."); va(""); };
  }

  App.registra("strumenti", {titolo: "Strumenti", gruppo: "Comunità", ordine: 45, soloTeam: false, async disegna(m, par) {
    const [a, b] = String(par || "").split("/");
    if (a === "m" && io.team && (b === "nuovo" || /^\d+$/.test(b))) return editor(m, b);
    if (/^\d+$/.test(a)) return aperto(m, a);
    return griglia(m);
  }});
})();
