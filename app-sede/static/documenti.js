// Documenti — archivio di contratti e accordi: ricerca dentro al testo pagina per pagina, lettore, citazioni.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  const cerca = {q: "", categoria: "", anno: ""};   // resta in memoria: tornando dalla scheda si ritrova la ricerca

  // Il server racchiude le parole trovate tra due segni (\u0002 … \u0003): prima si ripulisce tutto, poi solo quei segni diventano <mark>.
  const ev = t => esc(t).replace(/\u0002([^\u0002\u0003]*)\u0003/g, "<mark>$1</mark>").replace(/[\u0002\u0003]/g, "");
  const netto = t => String(t ?? "").replace(/[\u0002\u0003]/g, "");
  const peso = n => n >= 1048576 ? (n / 1048576).toFixed(1).replace(".", ",") + " MB" : Math.max(1, Math.round(n / 1024)) + " KB";
  const TIPO = {pdf: "PDF", txt: "Testo", docx: "Word"};
  const unita = d => d.tipo === "pdf" ? "Pagina" : "Parte";
  const quante = d => d.tipo === "pdf" ? (d.pagine === 1 ? "1 pagina" : d.pagine + " pagine") : "file " + TIPO[d.tipo];
  const urlFile = (d, n) => `/api/documenti/${d.id}/file` + (d.tipo === "pdf" && n ? `#page=${n}` : "");
  const stretto = () => window.matchMedia("(max-width: 820px)").matches;
  const meta = d => [data(d.data_doc), d.ente, quante(d)].filter(Boolean).map(esc).join(" · ");
  // «Riservato ai livelli»: il campo e le etichette li offre il modulo Livelli (se c'è).
  const Liv = () => App.livelli || {elenco: async () => [], campo: () => "", letti: () => undefined, pillole: () => ""};
  let livelli = [];
  const chiVede = d => d.visibile_soci ? (Liv().pillole(d.livelli, livelli) || pill("Visibile ai soci", "verde")) : pill("Solo team");

  if (!$("#documenti-stile")) {
    const s = document.createElement("style"); s.id = "documenti-stile";
    s.textContent = `.doc-testo{font-size:15px;line-height:1.6}.doc-testo p,.doc-testo pre{margin:0 0 6px;padding:6px 8px;border-radius:8px;cursor:pointer;overflow-wrap:anywhere}
      .doc-testo pre{font:12.5px/1.5 ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;overflow-x:auto;white-space:pre}
      @media(hover:hover){.doc-testo p:hover,.doc-testo pre:hover{background:var(--grigio2)}}.doc-testo p[aria-pressed=true],.doc-testo pre[aria-pressed=true]{background:var(--verde2);box-shadow:inset 3px 0 0 var(--verde)}
      .doc-testo mark,.doc-ris mark{background:var(--oro2);color:inherit;border-radius:3px;padding:0 2px;font-weight:600}
      .doc-colpo{display:block;width:100%;text-align:left;font:inherit;color:inherit;background:none;text-decoration:none;border:1px solid var(--bordo);border-radius:10px;padding:8px 10px;margin-top:8px;cursor:pointer;overflow-wrap:anywhere}
      .doc-colpo:hover,.doc-colpo.on{border-color:var(--verde)}.doc-colpo.on{background:var(--verde2)}
      .doc-riga{flex-wrap:wrap}.doc-riga a{text-decoration:none;color:inherit}.doc-riga a:hover b{color:var(--verde)}
      .doc-num{width:74px}
      @media(min-width:821px){.doc-lato{position:sticky;top:14px;max-height:calc(100vh - 28px);overflow-y:auto}}`;
    document.head.append(s);
  }

  // Il testo di una pagina diventa paragrafi che si possono scegliere; le righe a colonne (tabelle) restano allineate.
  function paragrafi(t) {
    const out = [];
    for (const blocco of String(t).split(/\n\s*\n/)) {
      const righe = blocco.split("\n").filter(r => netto(r).trim());
      if (!righe.length) continue;
      if (righe.some(r => /\S {3,}\S/.test(netto(r).trim()))) { out.push(`<pre tabindex="0" role="button" aria-pressed="false">${ev(righe.join("\n"))}</pre>`); continue; }
      const lung = Math.max(...righe.map(r => netto(r).trim().length));
      let cur = [];
      const chiudiPar = () => { if (cur.length) out.push(`<p tabindex="0" role="button" aria-pressed="false">${ev(cur.join(" "))}</p>`); cur = []; };
      righe.forEach((r, i) => {
        const x = r.trim(), prima = i ? netto(righe[i - 1]).trim() : "";
        const nuovo = /^(Art\.|Articolo\s|\d{1,3}[.)]\s|[a-z]\)\s|[-–•]\s)/.test(netto(x)) || (prima && /[.;:]$/.test(prima) && prima.length < lung * .8);
        if (nuovo) chiudiPar();
        cur.push(x);
      });
      chiudiPar();
    }
    return out.join("");
  }

  function campi(d, categorie, conFile) {
    const cat = [...new Set([...categorie, d.categoria].filter(Boolean))];
    return `<div class="campi" data-scheda>
      ${conFile ? `<label class="tutta">File (PDF, .txt o .docx, massimo 40 MB)<input type="file" name="file" accept=".pdf,.txt,.docx,application/pdf,text/plain"></label>` : ""}
      <label class="tutta">Titolo<input type="text" name="titolo" maxlength="200" value="${esc(d.titolo || "")}" placeholder="Es. CCNL Sanità 2019-2021"></label>
      <label>Categoria<select name="categoria">${cat.map(c => `<option ${c === d.categoria ? "selected" : ""}>${esc(c)}</option>`).join("")}</select></label>
      <label>Data del documento<input type="date" name="data_doc" value="${esc(d.data_doc || "")}"></label>
      <label>Ente o fonte<input type="text" name="ente" maxlength="120" value="${esc(d.ente || "")}" placeholder="Es. ARAN, Azienda ospedaliera"></label>
      <label>Chi lo vede<select name="visibile_soci"><option value="0">Solo il team</option><option value="1" ${d.visibile_soci ? "selected" : ""}>Anche chi non è del team</option></select></label>
      <label class="tutta">Note<textarea name="note" maxlength="2000" placeholder="Facoltative: a cosa serve, cosa sostituisce…">${esc(d.note || "")}</textarea></label></div>
      <div data-riserva ${d.visibile_soci ? "" : "hidden"}>${Liv().campo(livelli, d.livelli || [], "la sezione Documenti")}</div>`;
  }
  const fileGiusto = (f, e) => {
    if (!f) { e.textContent = "Scegli il file da caricare."; return false; }
    if (!/\.(pdf|txt|docx)$/i.test(f.name)) { e.textContent = "Si possono caricare solo PDF, testi .txt e documenti Word .docx."; return false; }
    if (f.size > 40 * 1024 * 1024) { e.textContent = "File troppo grande (massimo 40 MB)."; return false; }
    return true;
  };

  function apriCarica(categorie) {
    const c = dialogo(`<h2>Carica un documento</h2><p class="sotto">Il testo viene letto subito, pagina per pagina, così poi si può cercare dentro.</p>
      ${campi({categoria: categorie[0]}, categorie, true)}
      <div class="barra" style="margin:14px 0 0"><button class="b p" id="dsalva">Carica</button><button class="b" data-chiudi>Annulla</button><span class="err" id="derr" role="alert"></span></div>`);
    const file = $("[name=file]", c), tit = $("[name=titolo]", c), err = $("#derr", c);
    $("[name=visibile_soci]", c).onchange = e => { $("[data-riserva]", c).hidden = e.target.value !== "1"; };
    file.onchange = () => { const f = file.files[0]; if (f && !tit.value.trim()) tit.value = f.name.replace(/\.[^.]+$/, "").replace(/[_-]+/g, " ").trim(); err.textContent = ""; if (f) fileGiusto(f, err); };
    $("#dsalva", c).onclick = async e => {
      err.className = "err";
      if (!fileGiusto(file.files[0], err)) return;
      if (tit.value.trim().length < 3) { err.textContent = "Dai un titolo al documento."; tit.focus(); return; }
      const fd = new FormData(); Object.entries(modulo(c)).forEach(([k, v]) => { if (k !== "file") fd.append(k, v); }); fd.append("file", file.files[0]);
      const liv = Liv().letti(c); if (liv !== undefined) fd.append("livelli", liv.join(","));
      e.target.disabled = true; err.className = "mut"; err.textContent = "Carico e leggo il testo…";
      const r = await api("/api/documenti", {body: fd});
      e.target.disabled = false;
      if (r.errore) { err.className = "err"; err.textContent = r.errore; return; }
      chiudi(); avviso(r.documento.avviso ? "Documento caricato, ma senza testo da cercare" : "Documento caricato"); App.vai("documenti", r.documento.id);
    };
  }

  function apriCategorie(categorie, poi) {
    const c = dialogo(`<h2>Categorie dei documenti</h2><p class="sotto">Una per riga, nell’ordine in cui vuoi vederle. I documenti già caricati tengono la loro categoria.</p>
      <label class="c">Categorie<textarea name="categorie" rows="9" style="min-height:200px">${esc(categorie.join("\n"))}</textarea></label>
      <div class="barra" style="margin:14px 0 0"><button class="b p" id="dcs">Salva</button><button class="b" data-chiudi>Annulla</button><span class="err" id="dce" role="alert"></span></div>`);
    $("#dcs", c).onclick = async () => {
      const r = await api("/api/documenti/categorie", {json: {categorie: $("[name=categorie]", c).value.split("\n")}});
      if (r.errore) { $("#dce", c).textContent = r.errore; return; }
      chiudi(); avviso("Categorie salvate"); poi();
    };
  }

  // ------------------------------------------------------------ archivio e ricerca
  async function archivio(m) {
    const base = await api("/api/documenti");
    if (base.errore) { m.innerHTML = `<h1>Documenti</h1><div class="avviso rosso">${esc(base.errore)}</div>`; return; }
    if (io.team) livelli = await Liv().elenco();
    if (cerca.categoria && !base.categorie.includes(cerca.categoria)) cerca.categoria = "";
    if (cerca.anno && !base.anni.includes(cerca.anno)) cerca.anno = "";
    m.innerHTML = `<h1>Documenti</h1><p class="sotto">Contratti, accordi, circolari e regolamenti in un posto solo. Scrivi una parola: la ricerca guarda dentro al testo e ti dice a che pagina si trova.</p>
      <div class="barra">
        <input type="search" id="dq" value="${esc(cerca.q)}" placeholder="Cerca dentro ai documenti: es. indennità di turno" aria-label="Cerca dentro ai documenti" style="flex:1 1 240px" autocomplete="off">
        <select id="dcat" aria-label="Filtra per categoria"><option value="">Tutte le categorie</option>${base.categorie.map(c => `<option ${c === cerca.categoria ? "selected" : ""}>${esc(c)}</option>`).join("")}</select>
        <select id="danno" aria-label="Filtra per anno"><option value="">Tutti gli anni</option>${base.anni.map(a => `<option ${a === cerca.anno ? "selected" : ""}>${esc(a)}</option>`).join("")}</select>
        ${io.team ? `<button class="b p" id="dnuovo">Carica un documento</button><button class="b" id="dcatm">Categorie</button>` : ""}
      </div><div id="dris" class="doc-ris" aria-live="polite"></div>`;
    const ris = $("#dris", m);
    let giro = 0, attesa;
    const par = () => new URLSearchParams({categoria: cerca.categoria, anno: cerca.anno});
    const filtrato = () => cerca.categoria || cerca.anno;

    function elenco(r) {
      if (!base.totale) {
        ris.innerHTML = `<div class="card">${io.team ? vuoto("L’archivio è ancora vuoto", "Carica il primo contratto o accordo: il testo viene letto subito e da quel momento si può cercare dentro, pagina per pagina.") + `<div class="barra" style="justify-content:center;margin:0 0 14px"><button class="b p" id="dprimo">Carica un documento</button></div>` : vuoto("Ancora nessun documento", "Quando la sede pubblica un contratto o un accordo, lo trovi qui e ci puoi cercare dentro.")}</div>`;
        if (io.team) $("#dprimo", ris).onclick = () => apriCarica(base.categorie_base);
        return;
      }
      if (!r.documenti.length) { ris.innerHTML = `<div class="card">${vuoto("Nessun documento con questi filtri", "Cambia categoria o anno per vederne altri.")}</div>`; return; }
      ris.innerHTML = `<p class="mut" style="margin:0 0 8px">${r.documenti.length === 1 ? "1 documento" : r.documenti.length + " documenti"}${filtrato() ? " con questi filtri" : " in archivio"}</p>
        <div class="card"><div class="lista">${r.documenti.map(d => `<div class="doc-riga"><div class="cresce"><a href="#documenti/${d.id}"><b>${esc(d.titolo)}</b></a><br><small>${meta(d)}</small></div>
          <span>${pill(d.categoria, "blu")} ${d.stato_testo !== "ok" ? pill("Senza testo", "oro") : ""} ${io.team ? chiVede(d) : ""}</span></div>`).join("")}</div></div>`;
    }

    function risultati(r) {
      if (r.errore) { ris.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
      if (!r.risultati.length) { ris.innerHTML = `<div class="card">${vuoto(`Niente per «${r.q}»`, "Prova con meno parole o con un sinonimo. Accenti e maiuscole non contano; i PDF fatti di sole scansioni non si possono cercare." + (filtrato() ? " Ci sono anche dei filtri attivi." : ""))}</div>`; return; }
      const nd = r.risultati.length;
      ris.innerHTML = `<p class="mut" style="margin:0 0 8px">${r.pagine_trovate === 1 ? "1 pagina trovata" : r.pagine_trovate + " pagine trovate"} in ${nd === 1 ? "1 documento" : nd + " documenti"}</p>
        ${r.alcune ? `<div class="avviso">Nessuna pagina contiene tutte le parole insieme: qui sotto quelle che ne contengono almeno una.</div>` : ""}
        <div class="tre"><div>${r.risultati.map(d => `<div class="card">
            <div class="barra" style="margin:0;align-items:flex-start"><h3 class="cresce" style="flex:1;min-width:0;overflow-wrap:anywhere"><a href="#documenti/${d.id}">${d.titolo_ev ? ev(d.titolo_ev) : esc(d.titolo)}</a></h3>${pill(d.categoria, "blu")}</div>
            <small class="mut">${meta(d)}${d.pagine_trovate ? ` · trovato in ${d.pagine_trovate === 1 ? "1 " + unita(d).toLowerCase() : d.pagine_trovate + (d.tipo === "pdf" ? " pagine" : " parti")}` : ""}</small>
            ${d.colpi.map(c => d.tipo === "docx"
              ? `<button class="doc-colpo" data-d="${d.id}" data-p="${c.pagina}"><b>${unita(d)} ${c.pagina}</b><br>${ev(c.brano)}</button>`
              : `<a class="doc-colpo" href="${urlFile(d, c.pagina)}" target="_blank" rel="noopener" data-d="${d.id}" data-p="${c.pagina}"><b>${unita(d)} ${c.pagina}</b> <small class="mut">· ${d.tipo === "pdf" ? "apre il PDF a questa pagina" : "apre il file"}</small><br>${ev(c.brano)}</a>`).join("")}
            ${d.pagine_trovate > d.colpi.length ? `<p style="margin:8px 0 0"><a href="#documenti/${d.id}">Altre ${d.pagine_trovate - d.colpi.length} nella scheda del documento</a></p>` : ""}
            ${!d.colpi.length ? `<p class="mut" style="margin:8px 0 0">Le parole sono nel titolo. ${esc(d.avviso || "")}</p>` : ""}
          </div>`).join("")}</div>
          <aside class="card doc-lato" id="dlato" aria-label="Testo della pagina"><div class="vuoto"><b>Il testo della pagina</b>Clicca un risultato: il PDF si apre a quella pagina in una nuova scheda e qui compare il testo, con le parole evidenziate.</div></aside></div>`;
      const perId = Object.fromEntries(r.risultati.map(d => [d.id, d]));
      $$(".doc-colpo", ris).forEach(a => a.onclick = () => { $$(".doc-colpo.on", ris).forEach(x => x.classList.remove("on")); a.classList.add("on"); mostra(perId[a.dataset.d], +a.dataset.p, true); });
    }

    async function mostra(d, n, salta) {
      const lato = $("#dlato", ris); if (!lato) return;
      const r = await api(`/api/documenti/${d.id}/pagina/${n}?` + new URLSearchParams({q: cerca.q}));
      if (r.errore) { lato.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
      lato.innerHTML = `<h3 style="overflow-wrap:anywhere">${esc(d.titolo)}</h3>
        <div class="barra" style="margin:8px 0"><button class="b s" id="dlp" aria-label="${unita(d)} precedente" ${n <= 1 ? "disabled" : ""}>‹</button><span>${unita(d)} <b>${n}</b> di ${r.pagine}</span><button class="b s" id="dls" aria-label="${unita(d)} successiva" ${n >= r.pagine ? "disabled" : ""}>›</button>
          <span class="spazio"></span>${d.tipo === "pdf" ? `<a class="b s" href="${urlFile(d, n)}" target="_blank" rel="noopener">Apri il PDF</a>` : ""}<a class="b s" href="#documenti/${d.id}/${n}">Scheda</a></div>
        <div class="doc-testo">${paragrafi(r.testo) || `<p class="mut">Questa pagina non ha testo.</p>`}</div>`;
      $("#dlp", lato).onclick = () => mostra(d, n - 1); $("#dls", lato).onclick = () => mostra(d, n + 1);
      const primo = $("mark", lato);
      if (stretto()) { if (salta) lato.scrollIntoView({block: "start", behavior: "smooth"}); }
      else lato.scrollTop = primo ? Math.max(0, primo.offsetTop - 90) : 0;
    }

    async function aggiorna() {
      const mio = ++giro, q = cerca.q.trim();
      if (q) { const p = par(); p.set("q", q); const r = await api("/api/documenti/cerca?" + p); if (mio === giro) risultati(r); }
      else { const r = await api("/api/documenti?" + par()); if (mio === giro) { if (r.errore) ris.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; else elenco(r); } }
    }
    const q = $("#dq", m);
    q.oninput = () => { cerca.q = q.value; clearTimeout(attesa); attesa = setTimeout(aggiorna, 280); };
    q.onkeydown = e => { if (e.key === "Enter") { clearTimeout(attesa); cerca.q = q.value; aggiorna(); } };
    $("#dcat", m).onchange = e => { cerca.categoria = e.target.value; aggiorna(); };
    $("#danno", m).onchange = e => { cerca.anno = e.target.value; aggiorna(); };
    if (io.team) { $("#dnuovo", m).onclick = () => apriCarica(base.categorie_base); $("#dcatm", m).onclick = () => apriCategorie(base.categorie_base, () => App.vai("documenti")); }
    if (cerca.q.trim() || filtrato()) await aggiorna(); else elenco(base);
  }

  // ------------------------------------------------------------ scheda di un documento
  async function scheda(m, id, pag) {
    const r = await api("/api/documenti/" + id);
    if (io.team && !r.errore) livelli = await Liv().elenco();
    if (r.errore) { m.innerHTML = `<div class="barra"><a class="b s" href="#documenti">← Archivio</a></div><div class="card">${vuoto("Documento non trovato", "Forse è stato eliminato, oppure non è tra quelli che puoi vedere.")}</div>`; return; }
    const d = r.documento, U = unita(d), leggibile = d.stato_testo === "ok" && d.pagine > 0;
    m.innerHTML = `<div class="barra"><a class="b s" href="#documenti">← Archivio</a></div>
      <h1 style="overflow-wrap:anywhere">${esc(d.titolo)}</h1>
      <p class="sotto">${[d.categoria, data(d.data_doc), d.ente].filter(Boolean).map(esc).join(" · ")} — si legge pagina per pagina e si cita con un tocco.</p>
      ${d.avviso ? `<div class="avviso" role="note">${esc(d.avviso)}</div>` : ""}
      <div class="tre">
        <div class="card" id="dlett">${leggibile ? `<div class="barra">
            <button class="b" id="dprec" aria-label="${U} precedente">‹</button>
            <label>${U} <input type="number" class="doc-num" id="dnum" min="1" max="${d.pagine}" inputmode="numeric" aria-label="Vai alla ${U.toLowerCase()} numero"> di ${d.pagine}</label>
            <button class="b" id="dsucc" aria-label="${U} successiva">›</button><span class="spazio"></span>
            ${d.tipo === "pdf" ? `<a class="b" id="dapri" target="_blank" rel="noopener" href="${urlFile(d, 1)}">Apri il PDF qui</a>` : ""}</div>
          <div class="doc-testo doc-ris" id="dtesto"></div>
          <div class="barra" style="margin:12px 0 0"><button class="b p" id="dcita">Copia la citazione</button><small class="mut" id="dcitm">Tocca un paragrafo (o seleziona una frase) e copia: titolo e pagina vengono aggiunti da soli.</small></div>
          <div id="dcit"></div>`
          : vuoto("Nessun testo da leggere", d.avviso || "Questo file non ha testo.") + `<div class="barra" style="justify-content:center"><a class="b p" target="_blank" rel="noopener" href="${urlFile(d)}">${d.tipo === "docx" ? "Scarica il file" : "Apri il file"}</a></div>`}</div>
        <div>
          <div class="card"><h2>Scheda</h2><dl style="margin-top:10px">
            <dt>Categoria</dt><dd>${esc(d.categoria)}</dd>
            <dt>Data</dt><dd>${d.data_doc ? esc(data(d.data_doc)) : `<span class="mut">non indicata</span>`}</dd>
            <dt>Ente o fonte</dt><dd>${d.ente ? esc(d.ente) : `<span class="mut">non indicato</span>`}</dd>
            <dt>File</dt><dd>${TIPO[d.tipo]}${d.tipo === "pdf" ? ", " + quante(d) : ""} · ${peso(d.dimensione)}</dd>
            ${io.team ? `<dt>Chi lo vede</dt><dd>${d.visibile_soci ? (Liv().pillole(d.livelli, livelli) || pill("Team e tutti i livelli con i Documenti", "verde")) : pill("Solo il team")}</dd><dt>Caricato</dt><dd>${esc(dataOra(d.creato))}${d.creato_da ? " da " + esc(d.creato_da) : ""}</dd>` : `<dt>Aggiornato</dt><dd>${esc(data(d.caricato))}</dd>`}
            ${io.team && d.note ? `<dt>Note</dt><dd style="white-space:pre-wrap">${esc(d.note)}</dd>` : ""}</dl>
            <div class="barra" style="margin:14px 0 0"><a class="b" target="_blank" rel="noopener" href="${urlFile(d)}">${d.tipo === "docx" ? "Scarica il file" : "Apri il file"}</a>
              ${io.team ? `<button class="b" id="dmod">Modifica</button><button class="b" id="dsost">Sostituisci il file</button><button class="b r" id="delim">Elimina</button>` : ""}</div></div>
          ${io.team ? `<div class="card"><h2>Versioni</h2><p class="sotto" style="margin-bottom:6px">La ricerca guarda sempre l’ultima; le precedenti restano qui.</p><div class="lista">${r.versioni.map(v => `<div style="flex-wrap:wrap"><span class="cresce"><b>Versione ${v.numero}</b> ${v.corrente ? pill("in uso", "verde") : ""}<br><small>${esc(dataOra(v.caricato))}${v.caricato_da ? " · " + esc(v.caricato_da) : ""} · ${TIPO[v.tipo]} · ${peso(v.dimensione)}${v.nota ? "<br>" + esc(v.nota) : ""}</small></span><a class="b s" target="_blank" rel="noopener" href="/api/documenti/versione/${v.id}/file" aria-label="${v.tipo === "docx" ? "Scarica" : "Apri"} la versione ${v.numero}">${v.tipo === "docx" ? "Scarica" : "Apri"}</a></div>`).join("")}</div></div>` : ""}
        </div></div>`;

    if (leggibile) {
      const tx = $("#dtesto", m), num = $("#dnum", m);
      let n = 0;
      const vai = async k => {
        k = Math.min(d.pagine, Math.max(1, k || 1));
        const p = await api(`/api/documenti/${d.id}/pagina/${k}?` + new URLSearchParams({q: cerca.q}));
        if (p.errore) { tx.innerHTML = `<div class="avviso rosso">${esc(p.errore)}</div>`; return; }
        n = k; num.value = k; $("#dprec", m).disabled = k <= 1; $("#dsucc", m).disabled = k >= d.pagine;
        if ($("#dapri", m)) $("#dapri", m).href = urlFile(d, k);
        tx.innerHTML = paragrafi(p.testo) || `<p class="mut" style="cursor:default">Questa pagina non ha testo: può essere una scansione o una pagina bianca.</p>`;
        $("#dcit", m).innerHTML = "";
        history.replaceState(null, "", `#documenti/${d.id}/${k}`);
      };
      const scegli = el => { const era = el.getAttribute("aria-pressed") === "true"; $$("[aria-pressed=true]", tx).forEach(x => x.setAttribute("aria-pressed", "false")); el.setAttribute("aria-pressed", era ? "false" : "true"); };
      tx.onclick = e => { const el = e.target.closest("[aria-pressed]"); if (el && !String(window.getSelection()).trim()) scegli(el); };
      tx.onkeydown = e => { const el = e.target.closest("[aria-pressed]"); if (el && (e.key === "Enter" || e.key === " ")) { e.preventDefault(); scegli(el); } };
      $("#dprec", m).onclick = () => vai(n - 1); $("#dsucc", m).onclick = () => vai(n + 1);
      num.onchange = () => vai(+num.value);
      $("#dcita", m).onclick = async () => {
        const sel = window.getSelection(), dentro = sel && sel.anchorNode && tx.contains(sel.anchorNode) && String(sel).trim();
        const brano = (dentro || ($("[aria-pressed=true]", tx) || {}).textContent || "").replace(/\s+/g, " ").trim();
        const msg = $("#dcitm", m);
        if (!brano) { msg.className = "err"; msg.textContent = "Prima tocca il paragrafo da citare, oppure seleziona una frase."; return; }
        const cit = `«${brano}» — ${d.titolo}${d.ente ? ", " + d.ente : ""}${d.data_doc ? ", " + data(d.data_doc) : ""}, ${d.tipo === "pdf" ? "pag." : "parte"} ${n}.`;
        $("#dcit", m).innerHTML = `<label class="c" style="margin-top:10px">Citazione<textarea readonly rows="4" id="dcitt">${esc(cit)}</textarea></label>`;
        let fatto = false;
        try { await navigator.clipboard.writeText(cit); fatto = true; } catch (e) { const t = $("#dcitt", m); t.focus(); t.select(); try { fatto = document.execCommand("copy"); } catch (e2) { fatto = false; } }
        msg.className = fatto ? "ok" : "mut"; msg.textContent = fatto ? "Citazione copiata: incollala dove ti serve." : "Non si è potuta copiare da sola: è qui sotto, già selezionata.";
        if (fatto) avviso("Citazione copiata");
      };
      await vai(+pag || 1);
    }
    if (!io.team) return;
    $("#dmod", m).onclick = () => {
      const c = dialogo(`<h2>Modifica la scheda</h2>${campi(d, r.categorie, false)}<div class="barra" style="margin:14px 0 0"><button class="b p" id="dms">Salva</button><button class="b" data-chiudi>Annulla</button><span class="err" id="dme" role="alert"></span></div>`);
      $("[name=visibile_soci]", c).onchange = e => { $("[data-riserva]", c).hidden = e.target.value !== "1"; };
      $("#dms", c).onclick = async () => { const liv = Liv().letti(c); const x = await api("/api/documenti/" + d.id, {json: {...modulo($("[data-scheda]", c)), ...(liv === undefined ? {} : {livelli: liv})}}); if (x.errore) { $("#dme", c).textContent = x.errore; return; } chiudi(); avviso("Scheda salvata"); App.vai("documenti", d.id); };
    };
    $("#dsost", m).onclick = () => {
      const c = dialogo(`<h2>Sostituisci il file</h2><p class="sotto">Il nuovo file diventa quello che si apre e in cui si cerca. Quello di adesso resta nell’elenco delle versioni.</p>
        <div class="campi"><label class="tutta">Nuovo file (PDF, .txt o .docx, massimo 40 MB)<input type="file" name="file" accept=".pdf,.txt,.docx,application/pdf,text/plain"></label>
        <label class="tutta">Cosa cambia (facoltativo)<input type="text" name="nota" maxlength="200" placeholder="Es. testo firmato il 12 marzo"></label></div>
        <div class="barra" style="margin:14px 0 0"><button class="b p" id="dss">Sostituisci</button><button class="b" data-chiudi>Annulla</button><span class="err" id="dse" role="alert"></span></div>`);
      $("#dss", c).onclick = async e => {
        const f = $("[name=file]", c).files[0], err = $("#dse", c); err.className = "err";
        if (!fileGiusto(f, err)) return;
        const fd = new FormData(); fd.append("nota", $("[name=nota]", c).value); fd.append("file", f);
        e.target.disabled = true; err.className = "mut"; err.textContent = "Carico e leggo il testo…";
        const x = await api(`/api/documenti/${d.id}/versione`, {body: fd}); e.target.disabled = false;
        if (x.errore) { err.className = "err"; err.textContent = x.errore; return; }
        chiudi(); avviso("File sostituito"); App.vai("documenti", d.id);
      };
    };
    $("#delim", m).onclick = async () => {
      if (!await conferma(`Eliminare «${d.titolo}»? Si cancellano il file, le versioni precedenti e il testo per la ricerca. Non si può tornare indietro.`, "Elimina")) return;
      const x = await api("/api/documenti/" + d.id, {method: "DELETE"});
      if (x.errore) { avviso(x.errore, "rosso"); return; }
      avviso("Documento eliminato"); App.vai("documenti");
    };
  }

  App.registra("documenti", {titolo: "Documenti", gruppo: "Sindacale", ordine: 60, soloTeam: false,
    async disegna(m, par) { const [id, pag] = String(par || "").split("/"); if (/^\d+$/.test(id)) await scheda(m, id, pag); else await archivio(m); }});
})();
