// Sportello — il socio scrive alla sede per un problema di lavoro e segue la risposta; il team risponde dalla sua casella.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.icone.sportello = "M4 5h16v11H10l-5 4v-4H4zM8 9h8M8 12h5";
  const STATI = {ricevuta: ["Ricevuta", "blu"], in_carico: ["Presa in carico", "verde"], attesa: ["Aspettiamo te", "oro"], risolta: ["Risolta", "verde"], chiusa: ["Chiusa", ""]};
  const STATI_TEAM = {ricevuta: "Ricevuta", in_carico: "Presa in carico", attesa: "In attesa di informazioni dal socio", risolta: "Risolta", chiusa: "Chiusa"};
  const ESITI = {risolta: "Risolta", non_risolvibile: "Non risolvibile", inoltrata: "Inoltrata ad altri"};
  const TIPI_OK = ["application/pdf", "image/jpeg", "image/png"];
  const peso = n => n > 1048576 ? (n / 1048576).toFixed(1).replace(".", ",") + " MB" : Math.max(1, Math.round(n / 1024)) + " KB";
  const conto = n => App.conto("sportello", n || 0);
  const errori = (m, t) => { m.innerHTML = `<h1>Sportello</h1><div class="avviso rosso" role="alert">${esc(t)}</div>`; };
  const LUCCHETTO = `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3"/></svg>`;
  const RISERVATO = "Quello che scrivi qui lo legge solo il team della sede: non i colleghi, non l’azienda. Puoi chiederci in ogni momento di cancellare tutto.";

  const css = document.createElement("style");
  css.textContent = `
.sp-priv{display:flex;gap:10px;align-items:flex-start;background:var(--verde2);color:var(--verde);border-radius:12px;padding:11px 13px;margin:0 0 16px;font-size:14px;max-width:70ch}
.sp-priv svg{flex:none;margin-top:1px}
.sp-grande{padding:13px 18px;font-size:16px;border-radius:12px;justify-content:center}
.sp-riga{display:flex;gap:12px;align-items:flex-start;width:100%;text-align:left;font:inherit;color:inherit;background:var(--card);border:1px solid var(--bordo);border-radius:var(--r);padding:13px 14px;cursor:pointer;margin:0 0 10px}
.sp-riga:hover{border-color:var(--verde)}.sp-riga .cresce{flex:1;min-width:0}.sp-riga p{margin:4px 0 0;color:var(--mut);font-size:13.5px;overflow:hidden;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow-wrap:anywhere}
.sp-riga .tt{display:flex;gap:6px;flex-wrap:wrap;align-items:center}.sp-riga .dx{flex:none;text-align:right;font-size:12.5px;color:var(--mut);max-width:38%}
.sp-riga.nuova{border-color:var(--oro);box-shadow:inset 3px 0 0 var(--oro)}
.sp-passi{display:flex;gap:6px;list-style:none;padding:0;margin:0 0 18px}.sp-passi li{flex:1;border-top:3px solid var(--bordo);padding-top:6px;font-size:12.5px;color:var(--mut)}
.sp-passi li.f{border-color:var(--verde)}.sp-passi li.ora{border-color:var(--verde);color:var(--ink);font-weight:600}
.sp-cat{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:10px}
.sp-cat button{font:inherit;font-weight:600;text-align:left;background:var(--card);color:var(--ink);border:1px solid var(--bordo);border-radius:12px;padding:16px 14px;cursor:pointer;min-height:62px}
.sp-cat button:hover,.sp-cat button[aria-checked=true]{border-color:var(--verde);background:var(--verde2);color:var(--verde)}
.sp-urg{display:flex;gap:10px;align-items:flex-start;border:1px solid var(--bordo);border-radius:12px;padding:12px;margin-top:12px;cursor:pointer}
.sp-urg input{width:20px;height:20px;margin:2px 0 0;flex:none;accent-color:var(--rosso)}.sp-urg small{display:block;margin-top:2px}
.sp-file{display:flex;align-items:center;justify-content:center;gap:8px;border:2px dashed var(--bordo);border-radius:12px;padding:20px 12px;cursor:pointer;color:var(--verde);font-weight:600;text-align:center}
.sp-file:hover,.sp-file:focus-within{border-color:var(--verde);background:var(--verde2)}.sp-file input{position:absolute;opacity:0;width:1px;height:1px}
.sp-all{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.sp-all a,.sp-all span{display:inline-flex;gap:6px;align-items:center;max-width:100%;background:var(--grigio2);border-radius:8px;padding:4px 9px;font-size:13px;color:var(--ink);text-decoration:none;overflow-wrap:anywhere}
.sp-all a:hover{background:var(--verde2);color:var(--verde)}.sp-all button{border:0;background:none;cursor:pointer;color:var(--rosso);font:inherit;padding:0 2px}
.sp-stato{display:flex;list-style:none;padding:0;margin:0 0 12px}.sp-stato li{flex:1;text-align:center;font-size:12.5px;line-height:1.25;color:var(--mut);position:relative;padding:22px 2px 0}
.sp-stato li::before{content:"";position:absolute;top:3px;left:50%;width:14px;height:14px;margin-left:-7px;border-radius:50%;background:var(--card);border:2px solid var(--bordo);z-index:1;box-sizing:border-box}
.sp-stato li::after{content:"";position:absolute;top:9px;right:50%;width:100%;height:2px;background:var(--bordo)}.sp-stato li:first-child::after{display:none}
.sp-stato li.f::before{background:var(--verde);border-color:var(--verde)}.sp-stato li.f::after{background:var(--verde)}.sp-stato li.ora{color:var(--ink);font-weight:600}
.sp-filo{display:flex;flex-direction:column;gap:10px;margin:0 0 14px}
.sp-msg{max-width:88%;border-radius:14px;padding:10px 13px;border:1px solid var(--bordo);background:var(--card);align-self:flex-start;min-width:0}
.sp-msg.mio{align-self:flex-end;background:var(--verde2);border-color:transparent}.sp-msg.int{background:var(--oro2);border:1px dashed var(--oro);align-self:stretch;max-width:100%}
.sp-msg .chi{font-size:12.5px;color:var(--mut);margin-bottom:2px}.sp-msg .tx{white-space:pre-wrap;overflow-wrap:anywhere}
.sp-comp textarea{min-height:96px}.sp-comp.int textarea{background:var(--oro2)}
.sp-lato dt{font-size:12.5px}.sp-lato label.c{margin-top:10px}.sp-lato h3{margin:16px 0 6px}
.sp-q th.n,.sp-q td.n{padding-left:3px;padding-right:3px}.sp-q th.n{letter-spacing:0}.sp-q td.n i{display:inline-block;min-width:28px;padding:2px 4px;border-radius:6px;font-style:normal;text-align:center}.sp-q td.h{color:var(--mut)}
.sp-q th:first-child,.sp-q td:first-child{position:sticky;left:0;background:var(--card);max-width:46vw}
.sp-ce{display:flex;gap:6px;align-items:center;margin-bottom:6px}.sp-ce input[type=text]{flex:1;min-width:0}
@media(max-width:600px){.sp-riga .dx{max-width:none;text-align:left}.sp-riga{flex-wrap:wrap}.sp-msg{max-width:96%}}`;
  document.head.append(css);

  if (io.team || io.aree.includes("sportello")) api("/api/sportello/avvio").then(r => { if (!r.errore) conto(r.n); });

  App.registra("sportello", {titolo: "Sportello", gruppo: "Comunità", ordine: 42, soloTeam: false,
    async disegna(m, par) {
      if (io.team) return par === "quadro" ? quadro(m) : par === "impostazioni" ? impostazioni(m) : /^\d+$/.test(par || "") ? schedaTeam(m, +par) : casella(m);
      return par === "nuova" ? nuova(m) : /^\d+$/.test(par || "") ? schedaSocio(m, +par) : mie(m);
    }});

  const allegati = aa => aa && aa.length ? `<div class="sp-all">${aa.map(a => `<a href="/api/sportello/allegati/${a.id}" target="_blank" rel="noopener" aria-label="Apri l’allegato ${esc(a.nome)}"><b>${a.tipo === "pdf" ? "PDF" : "Foto"}</b> ${esc(a.nome)} <small>${peso(a.dimensione)}</small></a>`).join("")}</div>` : "";
  // Controllo fatto subito sul telefono; il server ricontrolla guardando dentro al file.
  function scegliFile(input, lista, max, mostra) {
    for (const f of input.files) {
      if (lista.length >= max) { avviso(`Al massimo ${max} file per volta`, "rosso"); break; }
      if (!TIPI_OK.includes(f.type) && !/\.(pdf|jpe?g|png)$/i.test(f.name)) { avviso(`«${f.name}» non va bene: servono PDF, JPG o PNG`, "rosso"); continue; }
      if (f.size > 10 * 1048576) { avviso(`«${f.name}» supera i 10 MB`, "rosso"); continue; }
      lista.push(f);
    }
    input.value = ""; mostra();
  }
  const elencoFile = (lista, dove, ridisegna) => { dove.innerHTML = lista.map((f, i) => `<span>${esc(f.name)} <small>${peso(f.size)}</small><button type="button" data-via="${i}" aria-label="Togli ${esc(f.name)}">✕</button></span>`).join("");
    $$("[data-via]", dove).forEach(b => b.onclick = () => { lista.splice(+b.dataset.via, 1); ridisegna(); }); };
  async function caricaFile(rid, mid, lista, stato) {
    const falliti = [];
    for (let i = 0; i < lista.length; i++) {
      if (stato) stato(`Carico l’allegato ${i + 1} di ${lista.length}…`);
      const f = new FormData(); f.append("file", lista[i]); if (mid) f.append("messaggio_id", mid);
      const r = await api(`/api/sportello/richieste/${rid}/allegati`, {body: f});
      if (r.errore) falliti.push(r.errore);
    }
    return falliti;
  }

  // ------------------------------------------------------------------ socio: le mie richieste
  async function mie(m) {
    const d = await api("/api/sportello");
    if (d.errore) return errori(m, d.errore);
    conto(d.n);
    m.innerHTML = `<h1>Sportello</h1><p class="sotto">Hai un problema al lavoro? Scrivilo alla sede e segui qui la risposta, senza telefonate e senza code.</p>
      <div class="sp-priv" role="note">${LUCCHETTO}<span>${RISERVATO}</span></div>
      <div class="barra"><button class="b p sp-grande" id="sp_nuova">+ Nuova richiesta</button></div>
      <h2 style="margin:20px 0 10px">Le mie richieste</h2>
      <div id="sp_lista">${d.richieste.length ? d.richieste.map(r => { const s = STATI[r.stato] || [r.stato, ""];
          return `<button class="sp-riga ${r.da_leggere ? "nuova" : ""}" data-r="${r.id}"><span class="cresce"><span class="tt"><b>${esc(r.categoria)}</b>${pill(s[0], s[1])}${r.urgente ? pill("Urgente", "rosso") : ""}${r.da_leggere ? pill("Nuova risposta", "oro") : ""}</span><p>${esc(r.anteprima)}</p></span><span class="dx">n. ${r.id}<br>${esc(data(r.creata))}</span></button>`; }).join("")
        : `<div class="card">${vuoto("Non hai ancora scritto allo sportello", "Tocca «Nuova richiesta»: scegli l’argomento, racconta che cosa è successo e, se vuoi, allega una foto o un PDF. Ci vuole un minuto.")}</div>`}</div>
      ${d.telefono ? `<p class="mut" style="font-size:13.5px;margin-top:16px">Per le cose che non possono aspettare chiama la sede: <a href="tel:${esc(d.telefono.replace(/[^\d+]/g, ""))}"><b>${esc(d.telefono)}</b></a>${d.orari ? " · " + esc(d.orari) : ""}</p>` : ""}`;
    $("#sp_nuova").onclick = () => App.vai("sportello", "nuova");
    $$("[data-r]", m).forEach(b => b.onclick = () => App.vai("sportello", b.dataset.r));
  }

  // ------------------------------------------------------------------ socio: nuova richiesta in tre passi
  let bozza = null;
  async function nuova(m) {
    const d = await api("/api/sportello");
    if (d.errore) return errori(m, d.errore);
    const b = bozza = bozza || {passo: 1, categoria: "", testo: "", uo: d.uo || "", data_dal: "", data_al: "", urgente: false, file: []};
    const PASSI = ["Argomento", "Che cosa è successo", "Allegati e invio"];
    const telefono = d.telefono ? `telefona alla sede al <a href="tel:${esc(d.telefono.replace(/[^\d+]/g, ""))}"><b>${esc(d.telefono)}</b></a>${d.orari ? ` (${esc(d.orari)})` : ""}` : "telefona alla sede o parla con un delegato";
    const disegna = () => {
      const p = b.passo;
      m.innerHTML = `<div class="barra"><button class="b" id="sp_ind">← ${p === 1 ? "Le mie richieste" : "Indietro"}</button></div>
        <h1 tabindex="-1" id="sp_t">Nuova richiesta</h1><p class="sotto">Passo ${p} di 3 · ${PASSI[p - 1]}</p>
        <ol class="sp-passi" aria-label="Passi">${PASSI.map((t, i) => `<li class="${i + 1 < p ? "f" : i + 1 === p ? "ora" : ""}" ${i + 1 === p ? 'aria-current="step"' : ""}>${i + 1}. ${t}</li>`).join("")}</ol>
        <div class="card" id="sp_c"></div>`;
      const c = $("#sp_c");
      $("#sp_ind").onclick = () => { if (p === 1) { bozza = null; App.vai("sportello"); } else { raccogli(); b.passo--; disegna(); } };
      if (p === 1) {
        c.innerHTML = `<h2 id="sp_cl">Di che cosa si tratta?</h2><p class="mut" style="margin:4px 0 12px;font-size:13.5px">Scegli l’argomento più vicino. Se non sai, va benissimo «Altro».</p>
          <div class="sp-cat" role="radiogroup" aria-labelledby="sp_cl">${d.categorie.map(x => `<button role="radio" aria-checked="${x === b.categoria}" data-c="${esc(x)}">${esc(x)}</button>`).join("")}</div>`;
        $$("[data-c]", c).forEach(x => x.onclick = () => { b.categoria = x.dataset.c; b.passo = 2; disegna(); });
      } else if (p === 2) {
        c.innerHTML = `<div class="barra" style="margin-bottom:8px">${pill(b.categoria, "blu")}</div>
          <label class="c" for="sp_tx" style="font-size:15px;color:var(--ink);font-weight:600">Che cosa è successo?</label>
          <textarea id="sp_tx" maxlength="6000" style="min-height:150px;margin-top:6px" placeholder="Racconta con parole tue: che cosa è successo, quando, chi c’era, che cosa vorresti ottenere.">${esc(b.testo)}</textarea>
          <div class="campi" style="margin-top:10px">
            <label>Unità operativa o servizio (facoltativo)<input type="text" id="sp_uo" maxlength="80" value="${esc(b.uo)}" placeholder="Es. Medicina 2"></label>
            <label>Dal giorno (facoltativo)<input type="date" id="sp_dal" value="${esc(b.data_dal)}"></label>
            <label>Al giorno (facoltativo)<input type="date" id="sp_al" value="${esc(b.data_al)}"></label></div>
          <label class="sp-urg"><input type="checkbox" id="sp_urg" ${b.urgente ? "checked" : ""}><span><b>È urgente</b><small class="mut">Segnalo se c’è una scadenza nei prossimi giorni: una contestazione a cui rispondere, un turno che cambia, un termine che sta per passare. La leggiamo per prima.</small></span></label>
          <p class="mut" style="font-size:13.5px;margin:8px 0 0">Se è questione di ore, o ti serve una risposta oggi, non aspettare quella scritta: ${telefono}.</p>
          <p class="err" id="sp_e" role="alert" style="margin:8px 0 0"></p>
          <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b p" id="sp_av">Avanti</button></div>`;
        $("#sp_av").onclick = () => { raccogli(); if (b.testo.trim().length < 10) { $("#sp_e").textContent = "Scrivi almeno una riga su che cosa è successo."; $("#sp_tx").focus(); return; }
          if (b.data_dal && b.data_al && b.data_al < b.data_dal) { $("#sp_e").textContent = "La data di fine viene prima di quella di inizio."; return; } b.passo = 3; disegna(); };
        $("#sp_tx").oninput = () => { $("#sp_e").textContent = ""; };
        $("#sp_tx").focus(); return;
      } else {
        c.innerHTML = `<h2>Vuoi allegare qualcosa?</h2><p class="mut" style="margin:4px 0 12px;font-size:13.5px">Facoltativo: una foto del turno, la busta paga, la lettera che hai ricevuto. PDF, JPG o PNG, fino a ${d.max_allegati} file da ${d.max_mb} MB l’uno.</p>
          <label class="sp-file"><input type="file" id="sp_f" multiple accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png"><span>+ Aggiungi foto o PDF</span></label>
          <div class="sp-all" id="sp_fl" aria-live="polite"></div>
          <h3 style="margin:18px 0 6px">Riepilogo</h3>
          <dl><dt>Argomento</dt><dd>${esc(b.categoria)}${b.urgente ? " " + pill("Urgente", "rosso") : ""}</dd>${b.uo ? `<dt>Unità operativa</dt><dd>${esc(b.uo)}</dd>` : ""}${b.data_dal || b.data_al ? `<dt>Periodo</dt><dd>${esc([b.data_dal, b.data_al].filter(Boolean).map(data).join(" – "))}</dd>` : ""}
            <dt>Racconto</dt><dd style="white-space:pre-wrap">${esc(b.testo.length > 280 ? b.testo.slice(0, 280) + "…" : b.testo)}</dd></dl>
          <div class="sp-priv" role="note" style="margin:14px 0 0">${LUCCHETTO}<span>${RISERVATO}</span></div>
          <p class="err" id="sp_e" role="alert" style="margin:8px 0 0"></p>
          <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><span class="mut" id="sp_st" role="status"></span><button class="b p sp-grande" id="sp_inv">Invia la richiesta</button></div>`;
        const fl = () => elencoFile(b.file, $("#sp_fl"), fl); fl();
        $("#sp_f").onchange = e => scegliFile(e.target, b.file, d.max_allegati, fl);
        $("#sp_inv").onclick = async () => {
          const bt = $("#sp_inv"); bt.disabled = true; $("#sp_st").textContent = "Invio…";
          const r = await api("/api/sportello/richieste", {json: {categoria: b.categoria, testo: b.testo, uo: b.uo, data_dal: b.data_dal, data_al: b.data_al, urgente: b.urgente}});
          if (r.errore) { bt.disabled = false; $("#sp_st").textContent = ""; $("#sp_e").textContent = r.errore; return; }
          const falliti = await caricaFile(r.id, null, b.file, t => $("#sp_st").textContent = t);
          bozza = null; conto(r.n);
          avviso(falliti.length ? "Richiesta inviata, ma un allegato non è stato caricato: " + falliti[0] : "Richiesta inviata: ti rispondiamo qui", falliti.length ? "rosso" : "");
          inviata = r.id; App.vai("sportello", r.id);
        };
      }
      $("#sp_t").focus({preventScroll: true});
    };
    const raccogli = () => { if (b.passo !== 2 || !$("#sp_tx")) return; b.testo = $("#sp_tx").value; b.uo = $("#sp_uo").value.trim(); b.data_dal = $("#sp_dal").value; b.data_al = $("#sp_al").value; b.urgente = $("#sp_urg").checked; };
    disegna();
  }
  let inviata = 0;

  // ------------------------------------------------------------------ la conversazione (uguale per socio e team, con più cose per il team)
  const filo = (r, team) => `<div class="sp-filo" aria-label="Conversazione">
      <div class="sp-msg ${team ? "" : "mio"}"><div class="chi">${team ? esc(r.utente.nome) : "Tu"} · ${esc(dataOra(r.creata))}</div><div class="tx">${esc(r.testo)}</div>
        ${r.uo || r.data_dal || r.data_al ? `<div class="chi" style="margin-top:6px">${esc([r.uo, [r.data_dal, r.data_al].filter(Boolean).map(data).join(" – ")].filter(Boolean).join(" · "))}</div>` : ""}${allegati(r.allegati)}</div>
      ${r.messaggi.map(x => `<div class="sp-msg ${x.interna ? "int" : (x.da_team ? team : !team) ? "mio" : ""}"><div class="chi">${x.interna ? "<b>Nota interna</b> · " : ""}${esc(x.autore)}${x.da_team && !team ? " · sede" : ""} · ${esc(dataOra(x.creato))}</div><div class="tx">${esc(x.testo)}</div>${allegati(x.allegati)}</div>`).join("")}</div>`;

  async function schedaSocio(m, id) {
    const d = await api(`/api/sportello/richieste/${id}`);
    if (d.errore) { m.innerHTML = `<div class="barra"><button class="b" id="sp_ind">← Le mie richieste</button></div><div class="card">${vuoto("Richiesta non trovata", d.errore)}</div>`; $("#sp_ind").onclick = () => App.vai("sportello"); return; }
    conto(d.n);
    const file = [];
    const disegna = () => {
      const r = d.richiesta, chiusa = !r.aperta, ordine = ["ricevuta", "in_carico", r.stato === "attesa" ? "attesa" : null, "fine"].filter(Boolean);
      const dove = chiusa ? ordine.length - 1 : ordine.indexOf(r.stato);
      const nomi = {ricevuta: "Ricevuta", in_carico: "Presa in carico", attesa: "Aspettiamo te", fine: chiusa ? (r.stato === "risolta" ? "Risolta" : "Chiusa") : "Risolta o chiusa"};
      const frase = chiusa ? `<b>${r.stato === "risolta" ? "Richiesta risolta" : "Richiesta chiusa"}</b> il ${esc(data(r.chiusa_il))}${r.esito && r.esito !== "risolta" ? " · " + esc(ESITI[r.esito] || "") : ""}.${r.nota_chiusura ? `<br>${esc(r.nota_chiusura)}` : ""}`
        : r.stato === "ricevuta" ? "<b>L’abbiamo ricevuta.</b> Appena qualcuno del team la prende in carico lo vedi qui." + (r.urgente ? " È segnata come urgente: la leggiamo per prima." : "")
        : r.stato === "attesa" ? "<b>Aspettiamo una tua risposta.</b> Leggi l’ultimo messaggio e rispondi qui sotto."
        : `<b>${r.presa_da ? esc(r.presa_da) + " la sta seguendo" : "La stiamo seguendo"}.</b> Se hai altro da aggiungere, scrivilo qui sotto.`;
      m.innerHTML = `<div class="barra"><button class="b" id="sp_ind">← Le mie richieste</button></div>
        ${inviata === r.id ? `<div class="avviso verde" role="status"><b>Richiesta inviata.</b> Ti rispondiamo qui: quando c’è una novità vedi un numero accanto a «Sportello».</div>` : ""}
        <div class="barra" style="margin-bottom:6px">${pill(r.categoria, "blu")}${r.urgente ? pill("Urgente", "rosso") : ""}</div>
        <h1>Richiesta n. ${r.id}</h1><p class="sotto">Scritta il ${esc(dataOra(r.creata))}</p>
        <div class="card"><ol class="sp-stato" aria-label="A che punto è">${ordine.map((s, i) => `<li class="${i <= dove ? "f" : ""} ${i === dove ? "ora" : ""}" ${i === dove ? 'aria-current="step"' : ""}>${nomi[s]}</li>`).join("")}</ol>
          <p style="margin:0" class="${r.stato === "attesa" ? "avviso" : ""}">${frase}</p></div>
        <div class="card">${filo(r, false)}
          ${chiusa ? `<p class="mut" style="margin:0;font-size:13.5px">Questa richiesta è chiusa. Se il problema continua, <a href="#sportello/nuova">aprine una nuova</a>.</p>`
            : `<div class="sp-comp"><label class="c" for="sp_rx">Scrivi alla sede</label><textarea id="sp_rx" maxlength="6000" placeholder="Aggiungi un’informazione o rispondi al messaggio."></textarea>
              <div class="sp-all" id="sp_fl" aria-live="polite"></div><p class="err" id="sp_e" role="alert" style="margin:6px 0 0"></p>
              <div class="barra" style="margin:8px 0 0"><label class="b" style="position:relative"><input type="file" id="sp_f" multiple accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png" style="position:absolute;opacity:0;width:1px;height:1px">+ Allega un file</label><span class="spazio"></span><span class="mut" id="sp_st" role="status"></span><button class="b p" id="sp_inv">Invia</button></div></div>`}</div>
        <div class="sp-priv" role="note" style="margin-top:14px">${LUCCHETTO}<span>${RISERVATO} <a href="/api/sportello/richieste/${r.id}/testo" download>Scarica una copia della richiesta</a>.</span></div>`;
      inviata = 0;
      $("#sp_ind").onclick = () => App.vai("sportello");
      if (chiusa) return;
      const fl = () => elencoFile(file, $("#sp_fl"), fl); fl();
      $("#sp_f").onchange = e => scegliFile(e.target, file, d.max_allegati, fl);
      $("#sp_inv").onclick = () => manda(`/api/sportello/richieste/${r.id}`, {testo: $("#sp_rx").value}, file, r.id, x => { d.richiesta = x.richiesta; conto(x.n); file.length = 0; disegna(); avviso("Messaggio inviato"); });
    };
    disegna();
  }
  // Invia un messaggio e poi i suoi allegati, uno per volta.
  async function manda(base, json, file, rid, fatto) {
    const bt = $("#sp_inv"), st = $("#sp_st"), e = $("#sp_e");
    if (!json.testo.trim() && !file.length) { e.textContent = "Scrivi qualcosa prima di inviare."; return; }
    bt.disabled = true; e.textContent = ""; st.textContent = "Invio…";
    if (!json.testo.trim()) json.testo = file.length === 1 ? "Ti mando un allegato." : "Ti mando alcuni allegati.";
    let r = await api(base + "/messaggi", {json});
    if (r.errore) { bt.disabled = false; st.textContent = ""; e.textContent = r.errore; return; }
    let nota = "";
    if (file.length) { const falliti = await caricaFile(rid, r.id, file, t => st.textContent = t); if (falliti.length) nota = (falliti.length === 1 ? "Il messaggio è partito, ma un allegato non è stato caricato: " : "Il messaggio è partito, ma alcuni allegati non sono stati caricati: ") + falliti[0]; r = await api(base); if (r.errore) return App.vai("sportello", rid); }
    fatto(r);
    if (nota) { const e2 = $("#sp_e"); if (e2) e2.textContent = nota; else avviso(nota, "rosso"); }
  }

  // ------------------------------------------------------------------ team: casella
  const schede = q => `<div class="schede" role="tablist">${[["", "Richieste"], ["quadro", "Quadro d’insieme"], ["impostazioni", "Impostazioni"]].map(([k, t]) => `<button role="tab" aria-selected="${q === k}" class="${q === k ? "on" : ""}" data-s="${k}">${t}</button>`).join("")}</div>`;
  const legaSchede = m => $$(".schede [data-s]", m).forEach(b => b.onclick = () => App.vai("sportello", b.dataset.s));
  const F = {stato: "aperte", categoria: "", assegnata: "", urgente: "", giorni: "", q: ""};
  const qs = () => Object.entries(F).filter(([, v]) => v).map(([k, v]) => `${k}=${encodeURIComponent(v)}`).join("&");

  async function casella(m) {
    const d = await api("/api/sportello?" + qs());
    if (d.errore) return errori(m, d.errore);
    conto(d.n);
    const c = d.conti, sel = (id, et, opz, v) => `<select id="${id}" aria-label="${et}">${opz.map(([k, t]) => `<option value="${esc(k)}" ${String(k) === String(v) ? "selected" : ""}>${esc(t)}</option>`).join("")}</select>`;
    if (!$("#sp_lista", m)) {
      m.innerHTML = `<h1>Sportello</h1><p class="sotto">Le richieste che i soci scrivono alla sede. Rispondi, assegna, chiudi con un esito. I testi li legge solo il team.</p>
        ${schede("")}
        <div class="kpi" id="sp_kpi"></div>
        <div class="barra" id="sp_filtri"></div>
        <div id="sp_lista" aria-live="polite"></div>`;
      legaSchede(m);
    }
    $("#sp_kpi").innerHTML = [["Aperte", c.aperte, "", {stato: "aperte"}], ["Da rispondere", c.da_rispondere, c.da_rispondere ? "attenzione" : "", {stato: "aperte", giorni: ""}, "aspettano il team"],
      [`Ferme da più di ${d.giorni_soglia} giorni`, c.ferme, c.ferme ? "attenzione" : "bene", {stato: "aperte", giorni: String(d.giorni_soglia)}], ["Urgenti aperte", c.urgenti, c.urgenti ? "attenzione" : "", {stato: "aperte", urgente: "1"}]]
      .map(([t, n, tono, f, nota], i) => `<div class="k ${tono}" data-vista="1" data-k="${i}" tabindex="0" role="button"><span>${t}</span><b>${n}</b>${nota ? `<small class="mut">${nota}</small>` : ""}</div>`).join("");
    const kf = [{stato: "aperte"}, {stato: "aperte"}, {stato: "aperte", giorni: String(d.giorni_soglia)}, {stato: "aperte", urgente: "1"}];
    $$("#sp_kpi [data-k]").forEach(k => { const va = () => { Object.assign(F, {stato: "aperte", categoria: "", assegnata: "", urgente: "", giorni: "", q: ""}, kf[+k.dataset.k]); casella(m); }; k.onclick = va; k.onkeydown = e => { if (e.key === "Enter") va(); }; });
    $("#sp_filtri").innerHTML = sel("sp_fs", "Stato", [["aperte", "Aperte"], ["ricevuta", "Ricevute"], ["in_carico", "Prese in carico"], ["attesa", "In attesa del socio"], ["chiuse", "Chiuse e risolte"], ["tutte", "Tutte"]], F.stato)
      + sel("sp_fc", "Categoria", [["", "Tutte le categorie"], ...d.categorie.map(x => [x, x])], F.categoria)
      + sel("sp_fa", "Assegnata a", [["", "Di chiunque"], ["io", "Assegnate a me"], ["nessuno", "Non assegnate"], ...d.team.filter(u => u.id !== d.io).map(u => [u.id, u.nome])], F.assegnata)
      + sel("sp_fg", "Senza risposta da", [["", "Con o senza risposta"], ["1", "Senza risposta da 1 giorno"], ["3", "Senza risposta da 3 giorni"], ["7", "Senza risposta da 7 giorni"]], F.giorni)
      + `<label style="display:inline-flex;gap:6px;align-items:center"><input type="checkbox" id="sp_fu" ${F.urgente ? "checked" : ""}> Solo urgenti</label>
        <input type="search" id="sp_fq" placeholder="Cerca per nome, reparto o numero" aria-label="Cerca" value="${esc(F.q)}" style="flex:1;min-width:150px"><a class="b" href="/api/sportello/esporta.csv?${qs()}" download title="Elenco senza i testi delle richieste">Scarica CSV</a>`;
    const cambia = (k, v) => { F[k] = v; casella(m); };
    $("#sp_fs").onchange = e => cambia("stato", e.target.value); $("#sp_fc").onchange = e => cambia("categoria", e.target.value);
    $("#sp_fa").onchange = e => cambia("assegnata", e.target.value); $("#sp_fg").onchange = e => cambia("giorni", e.target.value);
    $("#sp_fu").onchange = e => cambia("urgente", e.target.checked ? "1" : "");
    let t = null; $("#sp_fq").oninput = e => { clearTimeout(t); const v = e.target.value.trim(); t = setTimeout(async () => { F.q = v; await casella(m); const q = $("#sp_fq"); if (q) { q.focus(); q.setSelectionRange(q.value.length, q.value.length); } }, 300); };
    const filtrato = F.stato !== "aperte" || F.categoria || F.assegnata || F.urgente || F.giorni || F.q;
    $("#sp_lista").innerHTML = d.richieste.length ? d.richieste.map(r => { const s = STATI[r.stato] || [r.stato, ""];
        return `<button class="sp-riga ${r.aspetta ? "nuova" : ""}" data-r="${r.id}"><span class="avatar" aria-hidden="true">${esc(App.iniziali(r.chi))}</span>
          <span class="cresce"><span class="tt"><b>${esc(r.chi)}</b>${pill(r.categoria, "blu")}${r.urgente ? pill("Urgente", "rosso") : ""}${pill(STATI_TEAM[r.stato].split(" di ")[0], s[1])}${r.esito && r.esito !== "risolta" ? pill(ESITI[r.esito]) : ""}</span><p>${esc(r.anteprima)}</p></span>
          <span class="dx">n. ${r.id} · ${esc(data(r.creata))}<br>${r.aspetta ? (r.giorni >= d.giorni_soglia ? pill(`aspetta da ${r.giorni} giorni`, "rosso") : pill(r.giorni ? `aspetta da ${r.giorni} ${r.giorni === 1 ? "giorno" : "giorni"}` : "da rispondere", "oro")) : ""}${r.assegnata_nome ? `<br>${esc(r.assegnata_nome)}` : r.stato === "risolta" || r.stato === "chiusa" ? "" : "<br>non assegnata"}</span></button>`; }).join("")
      : `<div class="card">${filtrato ? vuoto("Nessuna richiesta con questi filtri", "Cambia i filtri qui sopra, oppure torna a «Aperte».") : c.tutte ? vuoto("Nessuna richiesta aperta", "Tutto in pari. Le richieste chiuse le trovi scegliendo «Chiuse e risolte».") : vuoto("Ancora nessuna richiesta", "Quando un socio scrive dallo «Sportello» del suo profilo, la richiesta compare qui. Intanto, in «Impostazioni», controlla le categorie e scrivi il telefono della sede per le urgenze.")}</div>`;
    $$("#sp_lista [data-r]").forEach(b => b.onclick = () => App.vai("sportello", b.dataset.r));
  }

  // ------------------------------------------------------------------ team: una richiesta
  async function schedaTeam(m, id) {
    let d = await api(`/api/sportello/richieste/${id}`);
    if (d.errore) { m.innerHTML = `<div class="barra"><button class="b" id="sp_ind">← Tutte le richieste</button></div><div class="card">${vuoto("Richiesta non trovata", d.errore)}</div>`; $("#sp_ind").onclick = () => App.vai("sportello"); return; }
    const file = []; let interna = false, bozzaTesto = "";
    const opz = (lista, v) => lista.map(([k, t]) => `<option value="${esc(k)}" ${String(k) === String(v ?? "") ? "selected" : ""}>${esc(t)}</option>`).join("");
    const gestisci = async j => { const r = await api(`/api/sportello/richieste/${id}/gestione`, {json: j}); if (r.errore) { avviso(r.errore, "rosso"); disegna(); return false; } d = r; conto(r.n); disegna(); return true; };
    const disegna = () => {
      const r = d.richiesta, chiusa = !r.aperta, s = STATI[r.stato] || [r.stato, ""];
      m.innerHTML = `<div class="barra"><button class="b" id="sp_ind">← Tutte le richieste</button></div>
        <div class="barra" style="margin-bottom:6px">${pill(r.categoria, "blu")}${r.urgente ? pill("Urgente", "rosso") : ""}${pill(STATI_TEAM[r.stato], s[1])}${r.aspetta_team && !chiusa && r.stato !== "attesa" ? pill("Da rispondere", "oro") : ""}</div>
        <h1>Richiesta n. ${r.id} · ${esc(r.utente.nome)}</h1><p class="sotto">Scritta il ${esc(dataOra(r.creata))}${r.prima_risposta_il ? " · prima risposta il " + esc(dataOra(r.prima_risposta_il)) : ""}</p>
        <div class="tre"><div class="card">
          ${chiusa ? `<div class="avviso ${r.stato === "risolta" ? "verde" : ""}"><b>${esc(ESITI[r.esito] || "Chiusa")}</b> il ${esc(dataOra(r.chiusa_il))}${r.nota_chiusura ? `<br>${esc(r.nota_chiusura)}` : ""}</div>` : ""}
          ${filo(r, true)}
          <div class="sp-comp ${interna ? "int" : ""}"><div class="schede" role="tablist" style="margin-bottom:10px"><button role="tab" aria-selected="${!interna}" class="${interna ? "" : "on"}" data-int="0">Risposta al socio</button><button role="tab" aria-selected="${interna}" class="${interna ? "on" : ""}" data-int="1">Nota interna</button></div>
            ${!interna && d.pronte.length ? `<label class="c">Risposte pronte<select id="sp_pr"><option value="">Scegli un testo da inserire…</option>${d.pronte.map((p, i) => `<option value="${i}">${esc(p.titolo)}</option>`).join("")}</select></label>` : ""}
            <label class="c" for="sp_rx" style="margin-top:8px">${interna ? "Nota per il team: il socio non la vede mai" : "Messaggio per " + esc(r.utente.nome.split(" ")[0])}</label>
            <textarea id="sp_rx" maxlength="6000">${esc(bozzaTesto)}</textarea>
            <div class="sp-all" id="sp_fl" aria-live="polite"></div><p class="err" id="sp_e" role="alert" style="margin:6px 0 0"></p>
            <div class="barra" style="margin:8px 0 0"><label class="b" style="position:relative"><input type="file" id="sp_f" multiple accept=".pdf,.jpg,.jpeg,.png,application/pdf,image/jpeg,image/png" style="position:absolute;opacity:0;width:1px;height:1px">+ Allega un file</label>
              ${interna || chiusa ? "" : `<label style="display:inline-flex;gap:6px;align-items:center;font-size:13.5px"><input type="checkbox" id="sp_att"> Mi serve una sua risposta</label>`}
              <span class="spazio"></span><span class="mut" id="sp_st" role="status"></span><button class="b ${interna ? "oro" : "p"}" id="sp_inv">${interna ? "Salva la nota" : "Invia la risposta"}</button></div></div></div>
        <div class="card sp-lato"><h2>Gestione</h2>
          ${chiusa ? `<div class="barra" style="margin:10px 0 0"><button class="b" id="sp_riapri">Riapri la richiesta</button></div>`
            : `<label class="c">Stato<select id="sp_stato">${opz(["ricevuta", "in_carico", "attesa"].map(k => [k, STATI_TEAM[k]]), r.stato)}</select></label>
              <div class="barra" style="margin:10px 0 0"><button class="b p" id="sp_chiudi">Chiudi con un esito…</button></div>`}
          <label class="c">Assegnata a<select id="sp_ass">${opz([["", "Nessuno"], ...d.team.map(u => [u.id, u.id === d.io ? u.nome + " (io)" : u.nome])], r.assegnata_a)}</select></label>
          <label class="c">Categoria<select id="sp_cat">${opz([...new Set([...d.categorie, r.categoria])].map(x => [x, x]), r.categoria)}</select></label>
          <label style="display:flex;gap:8px;align-items:center;margin-top:10px"><input type="checkbox" id="sp_urg" ${r.urgente ? "checked" : ""}> Urgente</label>
          <h3>Chi scrive</h3><p style="margin:0"><b>${esc(r.utente.nome)}</b><br><small class="mut">${esc(r.utente.email)}</small></p>
          <h3>Scheda contatto</h3>
          ${r.contatto ? `<p style="margin:0">${esc((r.contatto.nome + " " + r.contatto.cognome).trim() || r.contatto.email || "Contatto")}${r.contatto.uo ? ` <small class="mut">· ${esc(r.contatto.uo)}</small>` : ""}${r.contatto.telefono ? `<br><a href="tel:${esc(r.contatto.telefono.replace(/[^\d+]/g, ""))}">${esc(r.contatto.telefono)}</a>` : ""}</p>
              <p class="mut" style="margin:4px 0 0;font-size:12.5px">Nella cronologia della scheda compare solo «richiesta allo sportello», mai il testo.</p>
              <div class="barra" style="margin:8px 0 0">${App.viste.contatti ? `<button class="b s" id="sp_apri">Apri la scheda</button>` : ""}<button class="b s r" id="sp_scollega">Scollega</button></div>`
            : `<p class="mut" style="margin:0 0 6px;font-size:13.5px">Non collegata a una scheda: cercala per metterla nella sua cronologia.</p>`}
          <label class="c">${r.contatto ? "Collega a un’altra scheda" : "Cerca un contatto"}<input type="search" id="sp_cerca" autocomplete="off" placeholder="Nome, mail o matricola"></label><div class="lista" id="sp_trovati" aria-live="polite"></div>
          ${d.contatti ? `<h3>Attività del team</h3>${r.attivita_il ? `<p class="mut" style="margin:0 0 6px;font-size:13.5px">Attività creata il ${esc(dataOra(r.attivita_il))}.</p>` : ""}<button class="b s" id="sp_att_b">Crea un’attività da questa richiesta</button>` : ""}
          <h3>Dati della persona</h3>
          <div class="barra" style="margin:0"><a class="b s" href="/api/sportello/richieste/${r.id}/testo" download>Scarica come testo</a><button class="b s r" id="sp_eli">Elimina per sempre</button></div>
          <p class="mut" style="margin:6px 0 0;font-size:12.5px">«Elimina per sempre» si usa quando è la persona a chiederlo: cancella richiesta, messaggi, note e file.</p></div></div>`;
      $("#sp_ind").onclick = () => App.vai("sportello");
      $$("[data-int]", m).forEach(b => b.onclick = () => { bozzaTesto = $("#sp_rx").value; interna = b.dataset.int === "1"; disegna(); $("#sp_rx").focus(); });
      if ($("#sp_pr")) $("#sp_pr").onchange = e => { const p = d.pronte[+e.target.value]; if (!p) return; const x = $("#sp_rx"); x.value = (x.value.trim() ? x.value.trim() + "\n\n" : "") + p.testo; e.target.value = ""; x.focus(); };
      const fl = () => elencoFile(file, $("#sp_fl"), fl); fl();
      $("#sp_f").onchange = e => scegliFile(e.target, file, d.max_allegati, fl);
      $("#sp_inv").onclick = () => manda(`/api/sportello/richieste/${id}`, {testo: $("#sp_rx").value, interna, attendo: !!($("#sp_att") && $("#sp_att").checked)}, file, id, x => { d = x; conto(x.n); file.length = 0; bozzaTesto = ""; const era = interna; interna = false; disegna(); avviso(era ? "Nota interna salvata" : "Risposta inviata"); });
      if ($("#sp_stato")) $("#sp_stato").onchange = async e => { if (await gestisci({stato: e.target.value})) avviso("Stato aggiornato"); };
      if ($("#sp_riapri")) $("#sp_riapri").onclick = async () => { if (await gestisci({stato: "in_carico"})) avviso("Richiesta riaperta"); };
      $("#sp_ass").onchange = async e => { if (await gestisci({assegnata_a: e.target.value})) avviso("Assegnazione salvata"); };
      $("#sp_cat").onchange = e => gestisci({categoria: e.target.value});
      $("#sp_urg").onchange = e => gestisci({urgente: e.target.checked});
      if ($("#sp_apri")) $("#sp_apri").onclick = () => App.vai("contatti", r.contatto.id);
      if ($("#sp_scollega")) $("#sp_scollega").onclick = async () => { if (await conferma("Scollegare la richiesta da questa scheda? Sparisce dalla sua cronologia.", "Scollega")) gestisci({contatto_id: null}); };
      let t = null; $("#sp_cerca").oninput = e => { clearTimeout(t); t = setTimeout(async () => {
        const q = e.target.value.trim(), box = $("#sp_trovati"); if (!box) return; if (q.length < 2) { box.innerHTML = ""; return; }
        const x = await api("/api/sportello/contatti?q=" + encodeURIComponent(q)); if (!$("#sp_cerca") || $("#sp_cerca").value.trim() !== q) return;
        box.innerHTML = (x.contatti || []).length ? x.contatti.map(c => `<div><span class="cresce">${esc(c.cognome)} ${esc(c.nome)}<br><small>${esc([c.uo, c.email].filter(Boolean).join(" · "))}</small></span><button class="b s p" data-col="${c.id}">Collega</button></div>`).join("") : `<div class="mut">Nessun contatto con «${esc(q)}».</div>`;
        $$("[data-col]", box).forEach(b => b.onclick = async () => { if (await gestisci({contatto_id: +b.dataset.col})) avviso("Scheda collegata"); });
      }, 250); };
      if ($("#sp_chiudi")) $("#sp_chiudi").onclick = () => {
        const c = dialogo(`<div class="barra"><h2>Chiudi la richiesta</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
          <fieldset style="border:0;padding:0;margin:0"><legend class="mut" style="font-size:13px;margin-bottom:6px">Com’è finita?</legend>
            ${Object.entries(ESITI).map(([k, t], i) => `<label style="display:flex;gap:8px;align-items:center;padding:6px 0"><input type="radio" name="sp_es" value="${k}" ${i ? "" : "checked"}> ${t}</label>`).join("")}</fieldset>
          <label class="c" style="margin-top:8px">Due righe per la persona (facoltative): le legge nella sua richiesta<textarea id="sp_nc" maxlength="600" style="min-height:70px" placeholder="Es. L’ufficio personale ha corretto la busta di marzo."></textarea></label>
          <p class="err" id="sp_ce" role="alert" style="margin:6px 0 0"></p>
          <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="sp_cok">Chiudi la richiesta</button></div>`);
        $("#sp_cok", c).onclick = async () => { const x = await api(`/api/sportello/richieste/${id}/chiudi`, {json: {esito: $("[name=sp_es]:checked", c).value, nota: $("#sp_nc", c).value}});
          if (x.errore) { $("#sp_ce", c).textContent = x.errore; return; } chiudi(); d = x; conto(x.n); disegna(); avviso("Richiesta chiusa"); };
      };
      if ($("#sp_att_b")) $("#sp_att_b").onclick = () => {
        const c = dialogo(`<div class="barra"><h2>Nuova attività per il team</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
          <p class="mut" style="margin:0 0 10px;font-size:13.5px">Finisce nella sezione «Attività». Nel titolo non mettere i particolari della richiesta: lì la vedono in più persone.</p>
          <div class="campi" id="sp_af"><label class="tutta">Che cosa c’è da fare<input type="text" name="titolo" maxlength="160" value="Sportello: seguire la richiesta n. ${r.id} (${esc(r.categoria)})"></label>
            <label>Fra quanti giorni scade<input type="number" name="giorni" min="0" max="365" value="3"></label>
            <label>Assegnata a<select name="assegnata_a">${opz(d.team.map(u => [u.id, u.nome]), r.assegnata_a || d.io)}</select></label></div>
          <p class="err" id="sp_ae" role="alert" style="margin:6px 0 0"></p>
          <div class="barra" style="margin:12px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="sp_aok">Crea l’attività</button></div>`);
        $("#sp_aok", c).onclick = async () => { const x = await api(`/api/sportello/richieste/${id}/attivita`, {json: modulo($("#sp_af", c))}); if (x.errore) { $("#sp_ae", c).textContent = x.errore; return; } chiudi(); d = x; disegna(); avviso("Attività creata"); };
      };
      $("#sp_eli").onclick = async () => {
        if (!await conferma(`Eliminare per sempre la richiesta n. ${r.id} di ${r.utente.nome}? Si cancellano il testo, i messaggi, le note interne e gli allegati. Non si può tornare indietro.`, "Elimina per sempre")) return;
        const x = await api(`/api/sportello/richieste/${id}`, {method: "DELETE"}); if (x.errore) return avviso(x.errore, "rosso");
        conto(x.n); avviso("Richiesta eliminata in modo definitivo"); App.vai("sportello");
      };
    };
    disegna();
  }

  // ------------------------------------------------------------------ team: quadro d'insieme (solo conteggi)
  const Q = {mesi: 12, passo: "mese"};
  const MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];
  const periodo = p => p.includes("T") ? `${p.slice(5)} ${p.slice(2, 4)}` : `${MESI[+p.slice(5, 7) - 1]} ${p.slice(2, 4)}`;
  async function quadro(m) {
    const d = await api(`/api/sportello/quadro?mesi=${Q.mesi}&passo=${Q.passo}`);
    if (d.errore) return errori(m, d.errore);
    const massimo = Math.max(1, ...d.categorie.concat(d.uo).flatMap(r => r.valori.map(v => v || 0)));
    const casella_ = v => v === null ? `<td class="n h" title="Meno di ${d.soglia} richieste: non si mostra"><i>&lt;${d.soglia}</i></td>` : `<td class="n"><i style="background:color-mix(in srgb,var(--verde) ${v ? Math.round(10 + 55 * v / massimo) : 0}%,transparent)">${v || "·"}</i></td>`;
    const tabella = (titolo, prima, righe_, nota) => `<div class="card"><h2>${titolo}</h2>
      ${righe_.length ? `<div class="tw sp-q" style="margin-top:8px"><table><tr><th>${prima}</th>${d.periodi.map(p => `<th class="n">${esc(periodo(p))}</th>`).join("")}<th class="n">Totale</th></tr>
        ${righe_.map(r => `<tr><td>${r.raggruppata ? `<span class="mut">${esc(r.nome)}</span>` : `<b>${esc(r.nome)}</b>`}</td>${r.valori.map(casella_).join("")}<td class="n">${r.totale === null ? `<span class="mut">&lt;${d.soglia}</span>` : `<b>${r.totale}</b>`}</td></tr>`).join("")}</table></div>
        <p class="mut" style="margin:8px 0 0;font-size:12.5px">${nota}</p>` : vuoto("Nessuna richiesta nel periodo", "Allunga il periodo qui sopra, oppure aspetta le prime richieste.")}</div>`;
    m.innerHTML = `<h1>Sportello</h1><p class="sotto">Di che cosa scrivono i soci e da quali reparti, nel tempo. Sono solo conteggi: è il quadro da portare al tavolo di trattativa, senza nomi e senza storie.</p>
      ${schede("quadro")}
      <div class="sp-priv" role="note">${LUCCHETTO}<span>Qui non compare nessuna persona. Le caselle con meno di ${d.soglia} richieste restano nascoste (si legge «&lt;${d.soglia}»), e a volte anche una casella vicina, perché da un numero piccolo si potrebbe risalire a chi ha scritto. Le voci con meno di ${d.soglia} richieste in tutto sono raggruppate in «Altre».</span></div>
      <div class="barra"><label class="c" style="min-width:150px">Periodo<select id="sp_qm">${[[3, "Ultimi 3 mesi"], [6, "Ultimi 6 mesi"], [12, "Ultimi 12 mesi"], [24, "Ultimi 24 mesi"]].map(([k, t]) => `<option value="${k}" ${k === d.mesi ? "selected" : ""}>${t}</option>`).join("")}</select></label>
        <label class="c" style="min-width:150px">Raggruppa per<select id="sp_qp"><option value="mese" ${d.passo === "mese" ? "selected" : ""}>Mese</option><option value="trimestre" ${d.passo === "trimestre" ? "selected" : ""}>Trimestre</option></select></label></div>
      <div class="kpi"><div class="k"><span>Richieste nel periodo</span><b>${d.totale === null ? "&lt;" + d.soglia : d.totale}</b></div>${d.esiti.map(e => `<div class="k"><span>${esc(e.nome)}</span><b>${e.n === null ? "&lt;" + d.soglia : e.n}</b></div>`).join("")}</div>
      ${tabella("Per categoria", "Categoria", d.categorie, "Quante richieste per ogni argomento, periodo per periodo.")}
      ${tabella("Per unità operativa", "Unità operativa", d.uo, "L’unità operativa è quella scritta dalla persona nella richiesta; «Non indicata» se l’ha lasciata vuota.")}`;
    legaSchede(m);
    $("#sp_qm").onchange = e => { Q.mesi = +e.target.value; quadro(m); }; $("#sp_qp").onchange = e => { Q.passo = e.target.value; quadro(m); };
  }

  // ------------------------------------------------------------------ team: impostazioni
  async function impostazioni(m) {
    let d = await api("/api/sportello/impostazioni");
    if (d.errore) return errori(m, d.errore);
    let cat = d.categorie.map(c => ({...c}));
    const disegna = () => {
      m.innerHTML = `<h1>Sportello</h1><p class="sotto">Le categorie fra cui i soci scelgono, il telefono per le urgenze e le risposte pronte del team.</p>
        ${schede("impostazioni")}
        <div class="due"><div class="card"><h2>Categorie</h2><p class="mut" style="margin:4px 0 10px;font-size:13.5px">L’ordine è quello che vede il socio. Una categoria spenta non si può più scegliere, ma resta sulle richieste già scritte.</p>
            <div id="sp_ce"></div><div class="barra" style="margin:8px 0 0"><button class="b s" id="sp_cadd">+ Aggiungi una categoria</button><span class="spazio"></span><span class="err" id="sp_cerr" role="alert"></span><button class="b p" id="sp_csalva">Salva le categorie</button></div></div>
          <div class="card"><h2>Per le urgenze</h2><p class="mut" style="margin:4px 0 10px;font-size:13.5px">Il socio lo legge quando segna «urgente»: gli dice quando è meglio telefonare invece di scrivere.</p>
            <div class="campi" id="sp_tf"><label>Telefono della sede<input type="tel" name="telefono" maxlength="40" value="${esc(d.telefono)}" placeholder="Es. 049 000 0000"></label><label>Quando rispondete<input type="text" name="orari" maxlength="160" value="${esc(d.orari)}" placeholder="Es. lun–ven 9–13"></label></div>
            <div class="barra" style="margin:10px 0 0"><button class="b p" id="sp_tsalva">Salva</button></div></div></div>
        <div class="card" style="margin-top:14px"><div class="barra" style="margin:0 0 6px"><h2>Risposte pronte</h2><span class="spazio"></span><button class="b s p" id="sp_padd">+ Nuova risposta</button></div>
          <p class="mut" style="margin:0 0 8px;font-size:13.5px">Testi che si usano spesso: si inseriscono con un tocco mentre si risponde, e poi si adattano.</p>
          <div class="lista">${d.pronte.length ? d.pronte.map(p => `<div><span class="cresce"><b>${esc(p.titolo)}</b><br><small style="display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">${esc(p.testo)}</small></span><button class="b s" data-pm="${p.id}">Modifica</button></div>`).join("") : vuoto("Nessuna risposta pronta", "Aggiungi le frasi che scrivi più spesso: «presa in carico», «servono documenti»…")}</div></div>`;
      legaSchede(m);
      const ce = () => { $("#sp_ce").innerHTML = cat.map((c, i) => `<div class="sp-ce"><input type="text" maxlength="60" value="${esc(c.nome)}" data-cn="${i}" aria-label="Nome della categoria ${i + 1}"><button class="b s" data-su="${i}" aria-label="Sposta su" ${i ? "" : "disabled"}>↑</button><button class="b s" data-giu="${i}" aria-label="Sposta giù" ${i < cat.length - 1 ? "" : "disabled"}>↓</button><label style="display:inline-flex;gap:4px;align-items:center;font-size:13px"><input type="checkbox" data-ca="${i}" ${c.attiva ? "checked" : ""}> attiva</label>${c.id ? "" : `<button class="b s r" data-cv="${i}" aria-label="Togli">✕</button>`}</div>`).join("");
        $$("[data-cn]").forEach(x => x.oninput = () => cat[+x.dataset.cn].nome = x.value); $$("[data-ca]").forEach(x => x.onchange = () => cat[+x.dataset.ca].attiva = x.checked ? 1 : 0);
        $$("[data-su]").forEach(x => x.onclick = () => { const i = +x.dataset.su; [cat[i - 1], cat[i]] = [cat[i], cat[i - 1]]; ce(); }); $$("[data-giu]").forEach(x => x.onclick = () => { const i = +x.dataset.giu; [cat[i + 1], cat[i]] = [cat[i], cat[i + 1]]; ce(); });
        $$("[data-cv]").forEach(x => x.onclick = () => { cat.splice(+x.dataset.cv, 1); ce(); }); };
      ce();
      $("#sp_cadd").onclick = () => { cat.push({nome: "", attiva: 1}); ce(); const tutti = $$("[data-cn]"); tutti[tutti.length - 1].focus(); };
      $("#sp_csalva").onclick = async () => { const r = await api("/api/sportello/impostazioni", {json: {categorie: cat}}); if (r.errore) { $("#sp_cerr").textContent = r.errore; return; } d = r; cat = d.categorie.map(c => ({...c})); disegna(); avviso("Categorie salvate"); };
      $("#sp_tsalva").onclick = async () => { const r = await api("/api/sportello/impostazioni", {json: modulo($("#sp_tf"))}); if (r.errore) return avviso(r.errore, "rosso"); d = r; avviso("Salvato"); };
      const pronta = p => { const c = dialogo(`<div class="barra"><h2>${p ? "Modifica la risposta pronta" : "Nuova risposta pronta"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
          <div id="sp_pf"><label class="c">Titolo (lo vede solo il team)<input type="text" name="titolo" maxlength="80" value="${esc(p ? p.titolo : "")}"></label><label class="c" style="margin-top:10px">Testo<textarea name="testo" maxlength="2000" style="min-height:130px">${esc(p ? p.testo : "")}</textarea></label></div>
          <p class="err" id="sp_pe" role="alert" style="margin:6px 0 0"></p>
          <div class="barra" style="margin:12px 0 0">${p ? `<button class="b r" id="sp_pdel">Elimina</button>` : ""}<span class="spazio"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="sp_pok">Salva</button></div>`);
        const invia = async extra => { const r = await api("/api/sportello/impostazioni", {json: {pronta: {...modulo($("#sp_pf", c)), id: p ? p.id : null, ...extra}}}); if (r.errore) { $("#sp_pe", c).textContent = r.errore; return; } chiudi(); d = r; disegna(); avviso("Risposte pronte aggiornate"); };
        $("#sp_pok", c).onclick = () => invia({}); if (p) $("#sp_pdel", c).onclick = () => invia({elimina: true}); $("[name=titolo]", c).focus(); };
      $("#sp_padd").onclick = () => pronta(null); $$("[data-pm]").forEach(b => b.onclick = () => pronta(d.pronte.find(p => p.id === +b.dataset.pm)));
    };
    disegna();
  }
})();
