// Appuntamenti — il socio prenota un colloquio con un delegato; il team tiene disponibilità e agenda.
// Giorni e ore arrivano dal server già nell'ora di Roma e qui si mostrano così come sono, senza conversioni di fuso.
"use strict";
(() => {
  const {$, $$, esc, api, io, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.icone.appuntamenti = "M7 3v3M17 3v3M4 9h16M5 5h14a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zM12 12.5v3l2 1";
  const GG = ["domenica", "lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato"], GC = ["dom", "lun", "mar", "mer", "gio", "ven", "sab"];
  const MM = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  const MODI = {presenza: "Di persona", telefonata: "Telefonata", videochiamata: "Videochiamata"};
  const STATI = {prenotato: ["In programma", "blu"], svolto: ["Svolto", "verde"], mancato: ["Non si è presentato", "rosso"], annullato: ["Annullato", ""]};
  const pd = s => { const [a, m, g] = s.split("-").map(Number); return new Date(a, m - 1, g, 12); };
  const iso = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
  const piu = (s, n) => { const d = pd(s); d.setDate(d.getDate() + n); return iso(d); };
  const giorno = s => { const d = pd(s); return `${GG[d.getDay()]} ${d.getDate()} ${MM[d.getMonth()]}`; };
  const maiuscola = t => t.charAt(0).toUpperCase() + t.slice(1);
  const dove = a => a.modo === "presenza" ? (a.luogo || "Di persona") : MODI[a.modo] + (a.luogo ? " · " + a.luogo : "");
  const conto = n => App.conto("appuntamenti", n || 0);
  const errori = (m, t) => { m.innerHTML = `<h1>Appuntamenti</h1><div class="avviso rosso" role="alert">${esc(t)}</div>`; };
  const opz = (lista, v) => lista.map(([k, t]) => `<option value="${esc(k)}" ${String(k) === String(v ?? "") ? "selected" : ""}>${esc(t)}</option>`).join("");
  const SPUNTA = `<svg viewBox="0 0 24 24" width="30" height="30" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>`;

  const css = document.createElement("style");
  css.textContent = `
.ap-chi{display:flex;flex-wrap:wrap;gap:8px}
.ap-chi button{display:inline-flex;gap:8px;align-items:center;font:inherit;font-weight:600;background:var(--card);color:var(--ink);border:1px solid var(--bordo);border-radius:999px;padding:6px 14px 6px 6px;cursor:pointer;min-height:44px}
.ap-chi button .avatar{width:32px;height:32px;font-size:12px}.ap-chi button[aria-checked=true]{border-color:var(--verde);background:var(--verde2);color:var(--verde)}
.ap-g{border-top:1px solid var(--bordo);padding:12px 0 4px}.ap-g:first-child{border-top:0;padding-top:0}.ap-g h3{margin:0 0 8px}.ap-g h3::first-letter{text-transform:uppercase}.ap-g h3 small{font-weight:500;text-transform:none}
.ap-ore{display:grid;grid-template-columns:repeat(auto-fill,minmax(76px,1fr));gap:8px}
.ap-ore button{font:inherit;font-weight:700;font-variant-numeric:tabular-nums;background:var(--card);color:var(--verde);border:1px solid var(--verde);border-radius:10px;padding:10px 4px;cursor:pointer;min-height:44px}
.ap-ore button:hover{background:var(--verde);color:var(--card)}.ap-ore button small{display:block;font-weight:500;font-size:11px;color:inherit;opacity:.85;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.ap-mio{display:flex;gap:14px;align-items:flex-start}.ap-data{flex:none;width:58px;text-align:center;background:var(--verde2);color:var(--verde);border-radius:12px;padding:7px 2px;line-height:1.15}
.ap-data b{display:block;font-size:22px}.ap-data span{font-size:12px;text-transform:uppercase;letter-spacing:.04em}
.ap-ok{text-align:center;padding:6px 0 2px}.ap-ok .cer{width:64px;height:64px;border-radius:50%;background:var(--verde2);color:var(--verde);display:grid;place-items:center;margin:0 auto 10px}
.ap-ok dl{text-align:left;margin:14px auto;max-width:360px}
.ap-sett{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:8px;align-items:start}.ap-sett.uno{grid-template-columns:minmax(0,1fr)}
.ap-col{background:var(--grigio2);border-radius:12px;padding:8px;min-height:96px;min-width:0}.ap-col.oggi{outline:2px solid var(--verde);outline-offset:-2px}
.ap-col h3{font-size:13px;margin:2px 2px 8px;display:flex;justify-content:space-between;gap:6px;text-transform:capitalize}.ap-col h3 small{font-weight:500;text-transform:none}
.ap-a{display:block;width:100%;text-align:left;font:inherit;color:var(--ink);background:var(--card);border:1px solid var(--bordo);border-left:4px solid var(--blu);border-radius:10px;padding:7px 9px;margin-bottom:6px;cursor:pointer;min-width:0}
.ap-a:hover{border-color:var(--verde)}.ap-a b{font-variant-numeric:tabular-nums}.ap-a span{display:block;font-size:13px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.ap-a small{display:block;font-size:12px}
.ap-a.svolto{border-left-color:var(--verde)}.ap-a.mancato{border-left-color:var(--rosso)}.ap-a.annullato{border-left-color:var(--bordo);opacity:.6;text-decoration:line-through}.ap-a.segna{border-left-color:var(--oro)}
.ap-vuoto{font-size:12.5px;color:var(--mut);padding:2px}
.ap-f{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:9px 2px;border-bottom:1px solid var(--bordo)}.ap-f:last-child{border-bottom:0}.ap-f .cresce{flex:1;min-width:150px}
@media(max-width:900px){.ap-sett{grid-template-columns:minmax(0,1fr)}.ap-col{min-height:0}.ap-col.niente{padding:6px 8px}.ap-col.niente h3{margin:0}}`;
  document.head.append(css);

  if (io.team || io.aree.includes("appuntamenti")) api("/api/appuntamenti/avvio").then(r => { if (!r.errore) conto(r.n); });

  App.registra("appuntamenti", {titolo: "Appuntamenti", gruppo: "Comunità", ordine: 43, soloTeam: false,
    async disegna(m, par) {
      if (!io.team) return soci(m);
      return par === "disponibilita" ? disponibilita(m) : par === "regole" ? regole(m) : agenda(m);
    }});

  // ------------------------------------------------------------------ socio
  const S = {delegato: 0, sposta: null, quanti: 5};
  async function soci(m) {
    const d = await api("/api/appuntamenti");
    if (d.errore) return errori(m, d.errore);
    conto(d.n);
    const r = d.regole, sp = S.sposta && d.prossimi.find(a => a.id === S.sposta);
    if (!sp) S.sposta = null;
    if (S.delegato && !d.delegati.some(u => u.id === S.delegato)) S.delegato = 0;
    const carta = a => { const g = pd(a.data), s = STATI[a.stato];
      return `<div class="card ap-mio" data-a="${a.id}"><div class="ap-data" aria-hidden="true"><span>${GC[g.getDay()]}</span><b>${g.getDate()}</b><span>${MM[g.getMonth()].slice(0, 3)}</span></div>
        <div style="flex:1;min-width:0"><h3 style="font-size:16.5px">${esc(maiuscola(giorno(a.data)))} alle ${esc(a.ora)}</h3>
          <p style="margin:2px 0 0">con <b>${esc(a.delegato)}</b> · ${a.durata} minuti${a.stato !== "prenotato" ? " " + pill(s[0], s[1]) : ""}</p>
          <p class="mut" style="margin:2px 0 0;font-size:13.5px;overflow-wrap:anywhere">${esc(dove(a))}${a.categoria ? " · " + esc(a.categoria) : ""}</p>
          ${a.link ? `<p style="margin:4px 0 0;font-size:13.5px"><a href="${esc(a.link)}" target="_blank" rel="noopener noreferrer">Apri la videochiamata</a></p>` : ""}
          ${a.stato === "annullato" && a.motivo && a.annullato_da === "team" ? `<p class="mut" style="margin:4px 0 0;font-size:13.5px">Annullato dalla sede: ${esc(a.motivo)}</p>` : ""}
          ${a.stato === "prenotato" && !a.passato ? `<div class="barra" style="margin:10px 0 0"><a class="b s" href="/api/appuntamenti/${a.id}/ics" download>Aggiungi al calendario</a>${a.puo_cambiare ? `<button class="b s" data-sposta="${a.id}">Sposta</button><button class="b s r" data-annulla="${a.id}">Annulla</button>` : `<span class="mut" style="font-size:12.5px">Mancano meno di ${r.disdetta_ore} ore: per cambiarlo chiama la sede.</span>`}</div>` : ""}</div></div>`; };
    m.innerHTML = `<h1>Appuntamenti</h1><p class="sotto">Prenota un colloquio con un delegato: scegli il giorno e l’ora fra i posti liberi, senza telefonare.</p>
      ${d.prossimi.length ? `<h2 style="margin:0 0 10px">I tuoi appuntamenti</h2>${d.prossimi.map(carta).join("")}` : ""}
      <h2 style="margin:${d.prossimi.length ? 22 : 0}px 0 10px" id="ap_pren" tabindex="-1">${sp ? "Scegli il nuovo orario" : "Prenota un appuntamento"}</h2>
      ${sp ? `<div class="avviso" role="status">Stai spostando l’appuntamento di <b>${esc(giorno(sp.data))} alle ${esc(sp.ora)}</b>. Tocca il nuovo orario qui sotto. <button class="b s" id="ap_nosp">Lascia com’è</button></div>` : ""}
      ${d.delegati.length ? `<div class="card"><h3 id="ap_cl" style="margin-bottom:8px">Con chi?</h3>
          <div class="ap-chi" role="radiogroup" aria-labelledby="ap_cl"><button role="radio" aria-checked="${!S.delegato}" data-d="0"><span class="avatar" aria-hidden="true">★</span>Il primo disponibile</button>
            ${d.delegati.map(u => `<button role="radio" aria-checked="${S.delegato === u.id}" data-d="${u.id}"><span class="avatar" aria-hidden="true">${esc(App.iniziali(u.nome))}</span>${esc(u.nome)}</button>`).join("")}</div>
          <h3 style="margin:18px 0 8px">Quando?</h3><div id="ap_posti" aria-live="polite"><p class="mut">Cerco i posti liberi…</p></div>
          <p class="mut" style="margin:12px 0 0;font-size:12.5px">${r.max_mese ? `Si possono prenotare al massimo ${r.max_mese} appuntamenti al mese. ` : ""}Puoi spostare o annullare fino a ${r.disdetta_ore} ore prima.</p></div>`
        : `<div class="card">${vuoto("Per ora non si prenota da qui", "Nessun delegato ha ancora aperto la sua agenda. Per parlare con la sede scrivi allo Sportello oppure telefona.")}</div>`}
      ${d.passati.length ? `<h2 style="margin:22px 0 10px">Passati e annullati</h2><div class="card"><div class="lista">${d.passati.map(a => `<div><span class="cresce">${esc(maiuscola(giorno(a.data)))} alle ${esc(a.ora)} · ${esc(a.delegato)}${a.categoria ? `<br><small>${esc(a.categoria)}</small>` : ""}${a.stato === "annullato" && a.annullato_da === "team" ? `<br><small>Annullato dalla sede${a.motivo ? ": " + esc(a.motivo) : ""}</small>` : ""}</span>${pill(...(a.stato === "prenotato" ? ["Passato", ""] : STATI[a.stato]))}</div>`).join("")}</div></div>` : ""}`;
    if ($("#ap_nosp")) $("#ap_nosp").onclick = () => { S.sposta = null; soci(m); };
    $$("[data-sposta]", m).forEach(b => b.onclick = async () => { S.sposta = +b.dataset.sposta; await soci(m); $("#ap_pren").scrollIntoView({block: "start"}); $("#ap_pren").focus({preventScroll: true}); });
    $$("[data-annulla]", m).forEach(b => b.onclick = async () => {
      const a = d.prossimi.find(x => x.id === +b.dataset.annulla);
      if (!await conferma(`Annullare l’appuntamento di ${giorno(a.data)} alle ${a.ora} con ${a.delegato}? Il posto torna libero per un’altra persona.`, "Annulla l’appuntamento")) return;
      const x = await api(`/api/appuntamenti/${a.id}/annulla`, {json: {}}); if (x.errore) return avviso(x.errore, "rosso");
      avviso("Appuntamento annullato"); soci(m);
    });
    $$("[data-d]", m).forEach(b => b.onclick = () => { S.delegato = +b.dataset.d; S.quanti = 5; $$("[data-d]", m).forEach(x => x.setAttribute("aria-checked", x === b)); posti(m, d); });
    if (d.delegati.length) posti(m, d);
  }

  async function posti(m, d) {
    const box = $("#ap_posti"); if (!box) return;
    const scelto = S.delegato;
    const p = await api(`/api/appuntamenti/posti?delegato=${scelto}${S.sposta ? "&sposta=" + S.sposta : ""}`);
    if (scelto !== S.delegato || !$("#ap_posti")) return;
    if (p.errore) { box.innerHTML = `<div class="avviso rosso" role="alert">${esc(p.errore)}</div>`; return; }
    if (!p.giorni.length) { box.innerHTML = vuoto("Nessun posto libero", `Nei prossimi ${p.regole.giorni_avanti} giorni ${scelto ? "questo delegato non ha" : "non ci sono"} posti liberi. ${scelto ? "Prova con «Il primo disponibile», oppure" : "Riprova fra qualche giorno, oppure"} scrivi allo Sportello.`); return; }
    const oggi = p.oggi || iso(new Date()), vis = p.giorni.slice(0, S.quanti);
    box.innerHTML = vis.map(g => `<section class="ap-g"><h3>${g.data === oggi ? "oggi, " : g.data === piu(oggi, 1) ? "domani, " : ""}${esc(giorno(g.data))} <small class="mut">· ${g.posti.length === 1 ? "1 posto" : g.posti.length + " posti"}</small></h3>
        <div class="ap-ore">${g.posti.map(x => `<button data-data="${g.data}" data-ora="${x.ora}" data-del="${x.delegato_id}" aria-label="${esc(giorno(g.data))} alle ${x.ora}${scelto ? "" : " con " + esc(x.delegato)}">${x.ora}${scelto ? "" : `<small>${esc(x.delegato.split(" ")[0])}</small>`}</button>`).join("")}</div></section>`).join("")
      + (p.giorni.length > vis.length ? `<div class="barra" style="margin:12px 0 0"><button class="b" id="ap_altri">Mostra altri giorni</button></div>` : "");
    if ($("#ap_altri")) $("#ap_altri").onclick = () => { S.quanti += 7; posti(m, d); };
    $$("[data-ora]", box).forEach(b => b.onclick = () => { const g = p.giorni.find(x => x.data === b.dataset.data), x = g.posti.find(y => y.ora === b.dataset.ora); conferma_(m, d, g.data, x); });
  }

  // Il foglio di conferma: motivo, nota facoltativa, «Conferma». Poi la ricevuta con «Aggiungi al calendario».
  function conferma_(m, d, data_, x) {
    const sp = S.sposta && d.prossimi.find(a => a.id === S.sposta);
    const c = dialogo(`<div class="barra"><h2>${sp ? "Sposta l’appuntamento" : "Conferma l’appuntamento"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p style="margin:0 0 4px;font-size:17px"><b>${esc(maiuscola(giorno(data_)))} alle ${esc(x.ora)}</b></p>
      <p class="mut" style="margin:0 0 12px">con ${esc(x.delegato)} · ${x.durata} minuti · ${esc(dove(x))}</p>
      ${sp ? "" : `<div id="ap_cf"><label class="c">Di che cosa vuoi parlare?<select name="categoria">${opz(d.categorie.map(k => [k, k]), d.categorie.includes("Altro") ? "" : d.categorie[0])}</select></label>
        <label class="c" style="margin-top:10px">Vuoi aggiungere due righe? (facoltativo)<textarea name="nota" maxlength="500" style="min-height:70px" placeholder="Così il delegato arriva preparato."></textarea></label></div>
        <p class="mut" style="margin:8px 0 0;font-size:12.5px">Il motivo e la nota li legge solo il team della sede.</p>`}
      <p class="err" id="ap_ce" role="alert" style="margin:8px 0 0"></p>
      <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Indietro</button><button class="b p" id="ap_cok" style="padding:11px 18px">${sp ? "Sposta qui" : "Conferma"}</button></div>`);
    $("#ap_cok", c).onclick = async () => {
      const bt = $("#ap_cok", c); bt.disabled = true;
      const corpo = {delegato_id: x.delegato_id, data: data_, ora: x.ora, ...(sp ? {} : modulo($("#ap_cf", c)))};
      const r = await api(sp ? `/api/appuntamenti/${sp.id}/sposta` : "/api/appuntamenti/prenota", {json: corpo});
      if (r.errore) { bt.disabled = false; $("#ap_ce", c).textContent = r.errore; posti(m, d); return; }
      const a = r.appuntamento; S.sposta = null; conto(r.n);
      const c2 = dialogo(`<div class="ap-ok" role="status"><div class="cer">${SPUNTA}</div><h2>${sp ? "Appuntamento spostato" : "Appuntamento confermato"}</h2>
        <dl><dt>Quando</dt><dd><b>${esc(maiuscola(giorno(a.data)))} alle ${esc(a.ora)}</b> (${a.durata} minuti)</dd><dt>Con</dt><dd>${esc(a.delegato)}</dd><dt>Dove</dt><dd>${esc(dove(a))}${a.link ? `<br><a href="${esc(a.link)}" target="_blank" rel="noopener noreferrer">Link della videochiamata</a>` : ""}</dd>${a.categoria ? `<dt>Motivo</dt><dd>${esc(a.categoria)}</dd>` : ""}</dl>
        <div class="barra" style="margin:0;justify-content:center"><a class="b p" href="/api/appuntamenti/${a.id}/ics" download id="ap_cal">Aggiungi al calendario</a><button class="b" data-chiudi>Fatto</button></div>
        <p class="mut" style="margin:12px 0 0;font-size:12.5px">Lo ritrovi in «I tuoi appuntamenti»${a.puo_cambiare ? ": da lì puoi spostarlo o annullarlo" : ""}.</p></div>`);
      $("#ap_cal", c2).focus();
      soci(m);
    };
    $(sp ? "#ap_cok" : "[name=categoria]", c).focus();
  }

  // ------------------------------------------------------------------ team: agenda
  const schede = q => `<div class="schede" role="tablist">${[["", "Agenda"], ["disponibilita", "Disponibilità"], ["regole", "Regole"]].map(([k, t]) => `<button role="tab" aria-selected="${q === k}" class="${q === k ? "on" : ""}" data-s="${k}">${t}</button>`).join("")}</div>`;
  const legaSchede = m => $$(".schede [data-s]", m).forEach(b => b.onclick = () => App.vai("appuntamenti", b.dataset.s));
  const A = {da: "", giorni: 7, delegato: "io"};

  async function agenda(m) {
    const d = await api(`/api/appuntamenti/agenda?giorni=${A.giorni}${A.da ? "&da=" + A.da : ""}&delegato=${A.delegato === "io" ? io.id : A.delegato}`);
    if (d.errore) return errori(m, d.errore);
    conto(d.n);
    const titolo = A.giorni === 7 ? `${pd(d.da).getDate()} ${MM[pd(d.da).getMonth()].slice(0, 3)} – ${pd(d.a).getDate()} ${MM[pd(d.a).getMonth()]} ${pd(d.a).getFullYear()}` : maiuscola(giorno(d.da)) + " " + pd(d.da).getFullYear();
    const tutti = A.delegato === "tutti", n = d.giorni.reduce((s, g) => s + g.appuntamenti.filter(a => a.stato !== "annullato").length, 0);
    const carta = a => { const segna = a.stato === "prenotato" && a.passato;
      return `<button class="ap-a ${a.stato} ${segna ? "segna" : ""}" data-a="${a.id}" aria-label="${esc(a.ora)} ${esc(a.persona.nome)}, ${esc(STATI[a.stato][0])}"><b>${esc(a.ora)}</b>–${esc(a.fine)}<span>${esc(a.persona.nome)}</span>
        <small class="mut">${esc([a.categoria, a.modo === "presenza" ? "" : MODI[a.modo], tutti ? a.delegato.split(" ")[0] : ""].filter(Boolean).join(" · "))}</small>${segna ? `<small style="color:var(--rosso)">da segnare: svolto o no?</small>` : a.stato === "mancato" ? `<small style="color:var(--rosso)">non si è presentato</small>` : ""}</button>`; };
    m.innerHTML = `<h1>Appuntamenti</h1><p class="sotto">L’agenda dei colloqui prenotati dai soci. Apri un appuntamento per segnare com’è andato o per annullarlo.</p>
      ${schede("")}
      <div class="barra"><button class="b" id="ap_prima" aria-label="${A.giorni === 7 ? "Settimana precedente" : "Giorno precedente"}">‹</button><button class="b" id="ap_oggi">Oggi</button><button class="b" id="ap_dopo" aria-label="${A.giorni === 7 ? "Settimana successiva" : "Giorno successivo"}">›</button>
        <b style="margin:0 4px">${esc(titolo)}</b><span class="spazio"></span>
        <span role="group" aria-label="Vista" style="display:inline-flex;gap:4px"><button class="b ${A.giorni === 1 ? "on" : ""}" data-vg="1" aria-pressed="${A.giorni === 1}">Giorno</button><button class="b ${A.giorni === 7 ? "on" : ""}" data-vg="7" aria-pressed="${A.giorni === 7}">Settimana</button></span>
        <select id="ap_del" aria-label="Di chi è l’agenda">${opz([["io", "La mia agenda"], ["tutti", "Tutto il team"], ...d.team.filter(u => u.id !== d.io).map(u => [u.id, u.nome])], A.delegato)}</select>
        <button class="b p" id="ap_mano">+ Aggiungi a mano</button></div>
      <div class="ap-sett ${A.giorni === 1 ? "uno" : ""}">${d.giorni.map(g => { const x = pd(g.data);
        return `<section class="ap-col ${g.oggi ? "oggi" : ""} ${g.appuntamenti.length ? "" : "niente"}"><h3><span>${A.giorni === 7 ? `${GC[x.getDay()]} ${x.getDate()}` : "appuntamenti"}${g.oggi ? " · oggi" : ""}</span><small class="mut">${g.liberi ? (g.liberi === 1 ? "1 libero" : g.liberi + " liberi") : ""}</small></h3>
          ${g.appuntamenti.map(carta).join("") || `<div class="ap-vuoto">${A.giorni === 7 ? "—" : "Nessun appuntamento in questo giorno."}</div>`}</section>`; }).join("")}</div>
      ${n ? "" : `<div class="card" style="margin-top:14px">${vuoto(A.giorni === 7 ? "Settimana senza appuntamenti" : "Giornata senza appuntamenti", "I soci prenotano dalla loro sezione «Appuntamenti» nei posti che apri in «Disponibilità». Per segnare un colloquio preso al telefono usa «Aggiungi a mano».")}</div>`}
      <div class="barra" style="margin:14px 0 0"><a class="b s" href="/api/appuntamenti/agenda.ics${A.delegato !== "io" && A.delegato !== "tutti" ? "?delegato=" + A.delegato : ""}" download>Scarica l’agenda (.ics)</a><span class="mut" style="font-size:12.5px">Per averla sempre aggiornata nel calendario del telefono, vai in «Disponibilità».</span></div>`;
    legaSchede(m);
    const muovi = n_ => { A.da = piu(d.da, n_ * A.giorni); agenda(m); };
    $("#ap_prima").onclick = () => muovi(-1); $("#ap_dopo").onclick = () => muovi(1); $("#ap_oggi").onclick = () => { A.da = ""; agenda(m); };
    $$("[data-vg]", m).forEach(b => b.onclick = () => { A.giorni = +b.dataset.vg; if (A.giorni === 1 && d.giorni.some(g => g.oggi)) A.da = d.oggi; agenda(m); });
    $("#ap_del").onchange = e => { A.delegato = e.target.value; agenda(m); };
    $("#ap_mano").onclick = () => aMano(m, d);
    $$("[data-a]", m).forEach(b => b.onclick = () => scheda(m, d.giorni.flatMap(g => g.appuntamenti).find(a => a.id === +b.dataset.a)));
  }

  function scheda(m, a) {
    const s = STATI[a.stato], p = a.persona;
    const c = dialogo(`<div class="barra"><h2>${esc(p.nome)}</h2>${pill(s[0], s[1])}<span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <dl><dt>Quando</dt><dd><b>${esc(maiuscola(giorno(a.data)))}, ${esc(a.ora)}–${esc(a.fine)}</b></dd><dt>Con</dt><dd>${esc(a.delegato)}</dd><dt>Come</dt><dd>${esc(dove(a))}${a.link ? ` · <a href="${esc(a.link)}" target="_blank" rel="noopener noreferrer">apri il link</a>` : ""}</dd>
        ${a.categoria ? `<dt>Motivo</dt><dd>${esc(a.categoria)}</dd>` : ""}${a.nota ? `<dt>Nota della persona</dt><dd style="white-space:pre-wrap">${esc(a.nota)}</dd>` : ""}
        ${p.telefono || p.email ? `<dt>Contatti</dt><dd>${[p.telefono ? `<a href="tel:${esc(p.telefono.replace(/[^\d+]/g, ""))}">${esc(p.telefono)}</a>` : "", esc(p.email)].filter(Boolean).join(" · ")}</dd>` : ""}
        ${a.stato === "annullato" ? `<dt>Annullato</dt><dd>${a.annullato_da === "team" ? "dalla sede" : "dalla persona"}${a.motivo ? ": " + esc(a.motivo) : ""}</dd>` : ""}
        <dt>Prenotato</dt><dd>${a.origine === "team" ? "dal team, a mano" : "dalla persona"}</dd></dl>
      ${a.stato === "annullato" ? "" : `<h3 style="margin:16px 0 6px">Com’è andato?</h3>
        ${a.passato ? `<div class="barra" style="margin:0" role="group" aria-label="Esito"><button class="b ${a.stato === "svolto" ? "on" : ""}" data-es="svolto" aria-pressed="${a.stato === "svolto"}">Svolto</button><button class="b ${a.stato === "mancato" ? "on" : ""}" data-es="mancato" aria-pressed="${a.stato === "mancato"}">Non si è presentato</button>${a.stato !== "prenotato" ? `<button class="b g" data-es="prenotato">Togli l’esito</button>` : ""}</div>`
          : `<p class="mut" style="margin:0;font-size:13.5px">L’esito si segna dopo l’ora dell’appuntamento.</p>`}
        <label class="c" style="margin-top:12px">Note dopo l’incontro (le vede solo il team)<textarea id="ap_note" maxlength="3000" style="min-height:80px">${esc(a.note_team)}</textarea></label>
        <div class="barra" style="margin:8px 0 0"><button class="b p s" id="ap_nsalva">Salva le note</button><span class="ok" id="ap_nok" role="status"></span></div>`}
      <p class="err" id="ap_se" role="alert" style="margin:8px 0 0"></p>
      ${a.stato === "prenotato" ? `<div id="ap_ann" hidden><label class="c" style="margin-top:8px">Motivo (la persona lo legge nel suo elenco)<input type="text" id="ap_mot" maxlength="200" placeholder="Es. il delegato è in trattativa: riprenota quando vuoi"></label><div class="barra" style="margin:8px 0 0"><button class="b r" id="ap_annok">Conferma l’annullamento</button></div></div>` : ""}
      <div class="barra" style="margin:14px 0 0">${a.stato === "prenotato" ? `<button class="b s r" id="ap_annb">Annulla l’appuntamento…</button>` : ""}${a.contatto_id && App.viste.contatti ? `<button class="b s" id="ap_sch">Apri la scheda contatto</button>` : ""}${a.stato !== "annullato" ? `<a class="b s" href="/api/appuntamenti/${a.id}/ics" download>.ics</a>` : ""}<span class="spazio"></span><button class="b" data-chiudi>Chiudi</button></div>`);
    const esito = async j => { const r = await api(`/api/appuntamenti/${a.id}/esito`, {json: j}); if (r.errore) { $("#ap_se", c).textContent = r.errore; return null; } conto(r.n); return r.appuntamento; };
    $$("[data-es]", c).forEach(b => b.onclick = async () => { const x = await esito({stato: b.dataset.es, note_team: $("#ap_note", c).value}); if (!x) return; avviso(b.dataset.es === "svolto" ? "Segnato come svolto" : b.dataset.es === "mancato" ? "Segnato: non si è presentato" : "Esito tolto"); await agenda(m); scheda(m, x); });
    if ($("#ap_nsalva", c)) $("#ap_nsalva", c).onclick = async () => { const x = await esito({note_team: $("#ap_note", c).value}); if (x) { a.note_team = x.note_team; $("#ap_nok", c).textContent = "Note salvate."; agenda(m); } };
    if ($("#ap_annb", c)) { $("#ap_annb", c).onclick = () => { $("#ap_ann", c).hidden = false; $("#ap_mot", c).focus(); };
      $("#ap_annok", c).onclick = async () => { const r = await api(`/api/appuntamenti/${a.id}/annulla`, {json: {motivo: $("#ap_mot", c).value}}); if (r.errore) { $("#ap_se", c).textContent = r.errore; return; } chiudi(); avviso("Appuntamento annullato"); agenda(m); }; }
    if ($("#ap_sch", c)) $("#ap_sch", c).onclick = () => { chiudi(); App.vai("contatti", a.contatto_id); };
  }

  function aMano(m, d) {
    let scelto = null;
    const c = dialogo(`<div class="barra"><h2>Aggiungi un appuntamento a mano</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p class="mut" style="margin:0 0 10px;font-size:13.5px">Per un colloquio preso al telefono o di persona. Non è legato alle fasce di disponibilità, ma non può sovrapporsi a un altro.</p>
      <label class="c">Per chi: cerca fra i contatti<input type="search" id="ap_mc" autocomplete="off" placeholder="Nome, mail o matricola"></label><div class="lista" id="ap_mt" aria-live="polite"></div>
      <div class="campi" id="ap_mf" style="margin-top:10px"><label>Con quale delegato<select name="delegato_id">${opz(d.team.map(u => [u.id, u.nome]), A.delegato === "io" || A.delegato === "tutti" ? d.io : A.delegato)}</select></label>
        <label>Giorno<input type="date" name="data" value="${esc(A.giorni === 1 ? d.da : d.oggi)}"></label><label>Ora<input type="time" name="ora" step="300" value="09:00"></label>
        <label>Durata<select name="durata">${opz([15, 20, 30, 45, 60, 90].map(x => [x, x + " minuti"]), 30)}</select></label>
        <label>Come<select name="modo">${opz(Object.entries(d.modi), "presenza")}</select></label><label>Dove (stanza, indirizzo) o indicazioni<input type="text" name="luogo" maxlength="120"></label>
        <label class="tutta">Link della videochiamata (solo se serve)<input type="url" name="link" maxlength="300" placeholder="https://…"></label>
        <label>Motivo<select name="categoria">${opz([["", "Non indicato"], ...d.categorie.map(k => [k, k])], "")}</select></label><label class="tutta">Nota (facoltativa)<input type="text" name="nota" maxlength="500"></label></div>
      <p class="err" id="ap_me" role="alert" style="margin:8px 0 0"></p>
      <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="ap_mok">Aggiungi all’agenda</button></div>`);
    let t = null; const cerca = $("#ap_mc", c), box = $("#ap_mt", c);
    cerca.oninput = () => { clearTimeout(t); scelto = null; t = setTimeout(async () => { const q = cerca.value.trim(); if (q.length < 2) { box.innerHTML = ""; return; }
      const r = await api("/api/appuntamenti/contatti?q=" + encodeURIComponent(q)); if (cerca.value.trim() !== q || scelto) return;
      box.innerHTML = (r.contatti || []).length ? r.contatti.map(x => `<div><span class="cresce">${esc(x.cognome)} ${esc(x.nome)}<br><small>${esc([x.uo, x.email].filter(Boolean).join(" · "))}</small></span><button class="b s p" data-c="${x.id}" data-n="${esc((x.nome + " " + x.cognome).trim())}">Scegli</button></div>`).join("") : `<div class="mut">Nessun contatto con «${esc(q)}». Se la persona manca, aggiungila prima tra i contatti.</div>`;
      $$("[data-c]", box).forEach(b => b.onclick = () => { scelto = +b.dataset.c; cerca.value = b.dataset.n; box.innerHTML = `<div class="ok">Scelto: ${esc(b.dataset.n)}</div>`; }); }, 250); };
    $("#ap_mok", c).onclick = async () => { const r = await api("/api/appuntamenti/a-mano", {json: {...modulo($("#ap_mf", c)), contatto_id: scelto}}); if (r.errore) { $("#ap_me", c).textContent = r.errore; return; }
      const j = modulo($("#ap_mf", c)); chiudi(); avviso("Appuntamento aggiunto"); A.da = j.data; agenda(m); };
    cerca.focus();
  }

  // ------------------------------------------------------------------ team: disponibilità
  let delegatoScelto = null;
  async function disponibilita(m) {
    let d = await api("/api/appuntamenti/disponibilita" + (delegatoScelto ? "?delegato=" + delegatoScelto : ""));
    if (d.errore) return errori(m, d.errore);
    const campiFascia = f => `<label>Dalle<input type="time" name="dalle" step="300" value="${esc(f.dalle || "09:00")}"></label><label>Alle<input type="time" name="alle" step="300" value="${esc(f.alle || "12:00")}"></label>
      <label>Ogni appuntamento dura<select name="durata">${opz(d.durate.map(x => [x, x + " minuti"]), f.durata || 30)}</select></label><label>Come<select name="modo">${opz(Object.entries(d.modi), f.modo || "presenza")}</select></label>
      <label class="tutta">Dove ricevi (stanza, piano) oppure indicazioni per la telefonata<input type="text" name="luogo" maxlength="120" value="${esc(f.luogo || "")}" placeholder="Es. Sede CISL, stanza 3 · oppure: ti chiamo io al tuo numero"></label>
      <label class="tutta">Link della videochiamata (solo per «Videochiamata»)<input type="url" name="link" maxlength="300" value="${esc(f.link || "")}" placeholder="https://…"></label>`;
    const disegna = () => {
      const mio = d.delegato_id === d.io, chi = (d.team.find(u => u.id === d.delegato_id) || {}).nome || "";
      m.innerHTML = `<h1>Appuntamenti</h1><p class="sotto">Quando ricevi: le fasce di ogni settimana, i giorni in cui non ci sei e le aperture in più. I soci vedono solo i posti liberi.</p>
        ${schede("disponibilita")}
        <div class="barra"><label class="c" style="min-width:200px">Disponibilità di<select id="ap_dd">${opz(d.team.map(u => [u.id, u.id === d.io ? u.nome + " (io)" : u.nome]), d.delegato_id)}</select></label>
          <span class="spazio"></span><span class="pill ${d.liberi ? "verde" : "oro"}">${d.liberi === 1 ? "1 posto libero" : d.liberi + " posti liberi"} nei prossimi ${d.regole.giorni_avanti} giorni</span></div>
        <div class="due"><div class="card"><div class="barra" style="margin:0 0 6px"><h2>Ogni settimana</h2><span class="spazio"></span><button class="b s p" id="ap_fadd">+ Aggiungi una fascia</button></div>
            ${d.finestre.length ? d.finestre.map(f => `<div class="ap-f"><span class="cresce"><b style="text-transform:capitalize">${d.giorni[f.giorno]}</b> ${esc(f.dalle)}–${esc(f.alle)} ${f.attiva ? "" : pill("sospesa", "oro")}<br><small class="mut">un appuntamento ogni ${f.durata} minuti · ${esc(dove(f))}</small></span><button class="b s" data-fm="${f.id}">Modifica</button><button class="b s r" data-fv="${f.id}" aria-label="Elimina la fascia del ${d.giorni[f.giorno]} ${esc(f.dalle)}">Elimina</button></div>`).join("")
              : vuoto("Nessuna fascia", "Aggiungi la prima: per esempio il martedì dalle 9 alle 12, un appuntamento ogni 30 minuti. Da quel momento i soci possono prenotare.")}</div>
          <div class="card"><div class="barra" style="margin:0 0 6px"><h2>Giorni particolari</h2><span class="spazio"></span><button class="b s" id="ap_echi">+ Chiusura</button><button class="b s" id="ap_eape">+ Apertura in più</button></div>
            ${d.eccezioni.length ? d.eccezioni.map(e => `<div class="ap-f"><span class="cresce"><b>${esc(maiuscola(giorno(e.data)))}</b> ${e.tipo === "chiuso" ? pill("non ricevo", "rosso") : pill("apertura in più", "verde")}<br><small class="mut">${e.tipo === "chiuso" ? (e.dalle ? `dalle ${esc(e.dalle)} alle ${esc(e.alle)}` : "tutto il giorno") : `${esc(e.dalle)}–${esc(e.alle)} · ogni ${e.durata} minuti · ${esc(dove(e))}`}${e.nota ? " · " + esc(e.nota) : ""}</small></span><button class="b s r" data-ev="${e.id}" aria-label="Togli">Togli</button></div>`).join("")
              : vuoto("Nessun giorno particolare", "Ferie, una trattativa, un giorno di assemblea: segna qui quando non ricevi. Oppure aggiungi un’apertura fuori dalle fasce solite.")}</div></div>
        ${d.primi.length ? `<div class="card" style="margin-top:14px"><h2>Che cosa vedono i soci</h2><p class="mut" style="margin:4px 0 8px;font-size:13.5px">I primi posti liberi di ${esc(chi)}, tenuto conto del preavviso di ${d.regole.preavviso_ore} ore:</p><div class="barra" style="margin:0">${d.primi.map(p => `<span class="pill verde">${esc(GC[pd(p.data).getDay()])} ${pd(p.data).getDate()} ${MM[pd(p.data).getMonth()].slice(0, 3)} · ${esc(p.ora)}</span>`).join("")}</div></div>` : ""}
        ${mio ? `<div class="card" style="margin-top:14px"><h2>La tua agenda nel calendario del telefono</h2>
            <p class="mut" style="margin:4px 0 10px;font-size:13.5px;max-width:75ch">Copia questo indirizzo e aggiungilo al tuo programma di calendario come «calendario in abbonamento»: gli appuntamenti si aggiornano da soli. Si vedono solo nome, iniziale del cognome e motivo. <b>L’indirizzo è personale e segreto</b>: chi lo ha può leggere la tua agenda. Se finisce in mani sbagliate, rigeneralo: quello vecchio smette di funzionare.</p>
            <div class="barra" style="margin:0"><input type="text" readonly id="ap_feed" value="${esc(d.feed)}" aria-label="Indirizzo del calendario" style="flex:1;min-width:140px"><button class="b" id="ap_fcopia">Copia</button><button class="b r" id="ap_frig">Rigenera</button><a class="b" href="/api/appuntamenti/agenda.ics" download>Scarica .ics</a></div></div>` : ""}`;
      legaSchede(m);
      $("#ap_dd").onchange = e => { delegatoScelto = +e.target.value; disponibilita(m); };
      const esito = (r, box, testo) => { if (r.errore) { if (box) box.textContent = r.errore; else avviso(r.errore, "rosso"); return false; } d = r; chiudi(); disegna(); avviso(testo); return true; };
      const fascia = f => { const c = dialogo(`<div class="barra"><h2>${f ? "Modifica la fascia" : "Nuova fascia settimanale"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
          <div class="campi" id="ap_ff"><label>Giorno<select name="giorno">${opz(d.giorni.map((g, i) => [i, maiuscola(g)]), f ? f.giorno : 0)}</select></label>${campiFascia(f || {})}
            ${f ? `<label class="tutta" style="display:flex;gap:8px;align-items:center"><input type="checkbox" name="attiva" ${f.attiva ? "checked" : ""} style="width:auto;margin:0"> Attiva (togli la spunta per sospenderla senza cancellarla)</label>` : ""}</div>
          <p class="err" id="ap_fe" role="alert" style="margin:8px 0 0"></p><div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="ap_fok">Salva</button></div>`);
        $("#ap_fok", c).onclick = async () => esito(await api("/api/appuntamenti/finestre", {json: {...modulo($("#ap_ff", c)), id: f ? f.id : null, delegato_id: d.delegato_id}}), $("#ap_fe", c), "Fascia salvata"); };
      $("#ap_fadd").onclick = () => fascia(null);
      $$("[data-fm]", m).forEach(b => b.onclick = () => fascia(d.finestre.find(f => f.id === +b.dataset.fm)));
      $$("[data-fv]", m).forEach(b => b.onclick = async () => { if (await conferma("Eliminare questa fascia? Gli appuntamenti già presi restano in agenda.", "Elimina")) esito(await api(`/api/appuntamenti/finestre/${b.dataset.fv}`, {method: "DELETE"}), null, "Fascia eliminata"); });
      $$("[data-ev]", m).forEach(b => b.onclick = async () => esito(await api(`/api/appuntamenti/eccezioni/${b.dataset.ev}`, {method: "DELETE"}), null, "Tolto"));
      const eccezione = tipo => { const c = dialogo(`<div class="barra"><h2>${tipo === "chiuso" ? "Quando non ricevi" : "Apertura in più"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
          <div class="campi" id="ap_ef"><label>Giorno<input type="date" name="data"></label>
            ${tipo === "chiuso" ? `<label>Dalle (vuoto = tutto il giorno)<input type="time" name="dalle" step="300"></label><label>Alle<input type="time" name="alle" step="300"></label>` : campiFascia({})}
            <label class="tutta">Nota per il team (facoltativa)<input type="text" name="nota" maxlength="120" placeholder="${tipo === "chiuso" ? "Es. ferie" : "Es. sportello straordinario in reparto"}"></label></div>
          <p class="err" id="ap_ee" role="alert" style="margin:8px 0 0"></p><div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="ap_eok">Salva</button></div>`);
        $("#ap_eok", c).onclick = async () => { const r = await api("/api/appuntamenti/eccezioni", {json: {...modulo($("#ap_ef", c)), tipo, delegato_id: d.delegato_id}});
          if (esito(r, $("#ap_ee", c), tipo === "chiuso" ? "Chiusura salvata" : "Apertura salvata") && r.gia_prenotati) avviso(`Attenzione: in quelle ore ${r.gia_prenotati === 1 ? "c’è già 1 appuntamento" : "ci sono già " + r.gia_prenotati + " appuntamenti"}. Restano in agenda: avvisa le persone o annullali.`, "rosso"); };
        $("[name=data]", c).focus(); };
      $("#ap_echi").onclick = () => eccezione("chiuso"); $("#ap_eape").onclick = () => eccezione("apertura");
      if (!mio) return;
      $("#ap_fcopia").onclick = async () => { try { await navigator.clipboard.writeText($("#ap_feed").value); avviso("Indirizzo copiato"); } catch (e) { $("#ap_feed").select(); } };
      $("#ap_frig").onclick = async () => { if (!await conferma("Rigenerare l’indirizzo del calendario? Quello vecchio smette subito di funzionare: dovrai rimetterlo nel telefono.", "Rigenera")) return;
        const r = await api("/api/appuntamenti/feed", {method: "POST"}); if (r.errore) return avviso(r.errore, "rosso"); d.feed = r.url; disegna(); avviso("Nuovo indirizzo pronto"); };
    };
    disegna();
  }

  // ------------------------------------------------------------------ team: regole
  async function regole(m) {
    const d = await api("/api/appuntamenti/impostazioni");
    if (d.errore) return errori(m, d.errore);
    const r = d.regole, L = d.limiti, num = (k, t) => `<label>${t}<input type="number" name="${k}" min="${L[k][0]}" max="${L[k][1]}" value="${r[k]}" inputmode="numeric"></label>`;
    m.innerHTML = `<h1>Appuntamenti</h1><p class="sotto">Le regole valgono per tutti i delegati: con quanto anticipo si prenota, quanto avanti, quante volte al mese.</p>
      ${schede("regole")}
      <div class="card"><h2>Regole di prenotazione</h2><div class="campi" id="ap_rf" style="margin-top:10px">
          ${num("preavviso_ore", "Preavviso minimo per prenotare (ore)")}${num("giorni_avanti", "Si prenota fino a (giorni avanti)")}${num("max_mese", "Massimo di appuntamenti al mese per persona (0 = nessun limite)")}${num("disdetta_ore", "Il socio può spostare o annullare fino a (ore prima)")}</div>
        ${d.da_sportello ? `<p class="mut" style="margin:12px 0 0;font-size:13.5px">I motivi fra cui il socio sceglie sono le categorie dello Sportello (${esc(d.categorie.join(", "))}): si cambiano da lì.</p>`
          : `<label class="c" style="margin-top:12px">Motivi fra cui il socio sceglie (uno per riga)<textarea id="ap_rc" style="min-height:150px">${esc(d.categorie.join("\n"))}</textarea></label>`}
        <div class="barra" style="margin:12px 0 0"><button class="b p" id="ap_rs">Salva le regole</button><span class="err" id="ap_re" role="alert"></span></div>
        <p class="mut" style="margin:10px 0 0;font-size:12.5px">Tutti gli orari sono quelli italiani, anche nei giorni del cambio fra ora solare e ora legale.</p></div>`;
    legaSchede(m);
    $("#ap_rs").onclick = async () => { const j = modulo($("#ap_rf")); if ($("#ap_rc")) j.categorie = $("#ap_rc").value.split("\n").map(x => x.trim()).filter(Boolean);
      const x = await api("/api/appuntamenti/impostazioni", {json: j}); if (x.errore) { $("#ap_re").textContent = x.errore; return; } avviso("Regole salvate"); regole(m); };
  }
})();
