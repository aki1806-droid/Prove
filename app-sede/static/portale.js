// Portale: far entrare i contatti in piattaforma con un link personale, senza che si registrino da soli.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.icone.portale = "M15 3h4a2 2 0 0 1 2 2v14a2 2 0 0 1-2 2h-4M10 17l5-5-5-5M15 12H3";
  const admin = io.ruolo === "admin";
  const st = {filtro: "tutti", q: "", livello: "", pagina: 1};
  const FILTRI = [["tutti", "Tutti"], ["invitati", "Invitati in attesa"], ["senza_link", "Link scaduto"], ["entrati", "Entrati"], ["mai", "Mai entrati"], ["disattivati", "Disattivati"]];
  let D = null, giro = 0;

  const persone = n => n === 1 ? "1 persona" : n + " persone";
  async function copia(campo) {
    try { await navigator.clipboard.writeText(campo.value); avviso("Link copiato"); } catch (e) { campo.focus(); campo.select(); avviso("Premi Ctrl+C per copiare"); }
  }
  // Il link si vede una volta sola: il server ne tiene solo l'impronta.
  const scatolaLink = (link, durata) => `<div class="avviso verde" style="margin:12px 0 0"><b>Link personale</b> — vale ${esc(durata)} e una volta sola. Lo vedi solo adesso: copialo e dallo alla persona.
      <div class="barra" style="margin:8px 0 0"><input type="text" readonly data-link value="${esc(link)}" style="flex:1;min-width:0" aria-label="Link personale"><button class="b p" data-copia>Copia</button></div></div>`;
  const legaCopia = c => $$("[data-copia]", c).forEach(b => b.onclick = () => copia($("[data-link]", b.parentNode)));

  function statoDi(u) {
    if (!u.attivo) return pill("Disattivato", "rosso");
    if (u.ultimo) return pill("Entrato", "verde");
    if (!u.invitato) return pill("Mai entrato");
    return u.link_fino ? pill("Invitato", "oro") : pill("Link scaduto", "rosso");
  }

  function barraLavoro(l) {
    const e = $("#pl_lavoro"); if (!e) return;
    if (!l) { e.innerHTML = ""; return; }
    const perc = l.totale ? Math.round(l.fatti / l.totale * 100) : 100, inCorso = l.stato === "in corso";
    e.innerHTML = `<div class="card" style="margin-bottom:14px" role="status"><b>${inCorso ? "Sto mandando i link…" : l.stato === "finito" ? "Invio finito" : "Invio interrotto"}</b>
      <span class="mut"> ${esc(l.cosa)} · ${l.fatti} di ${l.totale}</span>
      <div class="prog" style="margin:8px 0"><i style="width:${perc}%"></i></div>
      <small>${l.mandate} mandate · ${l.saltate} non mandate · ${l.errori} errori${inCorso ? "" : " · " + esc(dataOra(l.aggiornato))}</small>
      ${!inCorso && (l.saltate || l.errori) ? `<p class="mut" style="margin:6px 0 0;font-size:13.5px">Nell’elenco, la colonna «Mail» dice perché una mail non è partita. Per quelle persone puoi creare un link da copiare.</p>` : ""}</div>`;
  }
  async function segui(id) {
    const mio = giro;
    for (;;) {
      const r = await api("/api/portale/lavoro/" + id);
      if (mio !== giro || !$("#pl_lavoro")) return;
      if (r.errore) return;
      barraLavoro(r.lavoro);
      if (r.lavoro.stato !== "in corso") { numeri(); elenco(); return; }
      await new Promise(f => setTimeout(f, 1500));
    }
  }

  async function numeri() {
    const d = await api("/api/portale"); if (d.errore || !$("#pl_kpi")) return;
    D = d; disegnaNumeri();
  }
  function disegnaNumeri() {
    const n = D.numeri;
    const k = (f, titolo, v, nota, tono = "") => `<div class="k ${tono}" data-f="${f}" data-vista="1" tabindex="0" role="button"><span>${titolo}</span><b>${v}</b><small class="mut">${nota}</small></div>`;
    $("#pl_kpi").innerHTML = k("tutti", "Profili attivi", n.attivi, "soci che possono entrare") + k("entrati", "Entrati", n.entrati, "almeno una volta", "bene") +
      k("invitati", "Invitati in attesa", n.invitati, "hanno il link, non sono entrati") + k("mai", "Mai entrati", n.mai, "invitati o no") +
      k("senza_link", "Link scaduto", n.senza_link, "serve un link nuovo", n.senza_link ? "attenzione" : "");
    $$("#pl_kpi [data-f]").forEach(e => { const va = () => { st.filtro = e.dataset.f; st.pagina = 1; schede(); elenco(); $("#pl_elenco").scrollIntoView({behavior: "smooth", block: "start"}); };
      e.onclick = va; e.onkeydown = x => { if (x.key === "Enter" || x.key === " ") { x.preventDefault(); va(); } }; });
    $("#pl_liv").innerHTML = D.livelli.length ? `<div class="tw"><table><thead><tr><th>Livello</th><th class="n">Attivi</th><th class="n">Entrati</th><th class="n">Invitati in attesa</th><th class="n">Mai entrati</th></tr></thead>
      <tbody>${D.livelli.map(l => `<tr><td>${pill(l.nome, l.colore)}</td><td class="n">${l.attivi}</td><td class="n">${l.entrati}</td><td class="n">${l.invitati}</td><td class="n">${l.mai}</td></tr>`).join("")}</tbody></table></div>` : vuoto("Nessun livello", "I livelli si creano in «Livelli».");
    const rim = $("#pl_rimanda"); if (rim) rim.disabled = !n.invitati || !D.posta;
  }
  function schede() { $$("#pl_schede button").forEach(b => b.classList.toggle("on", b.dataset.f === st.filtro)); }

  async function elenco() {
    const c = $("#pl_tab"); if (!c) return;
    const r = await api("/api/portale/utenti?" + new URLSearchParams({filtro: st.filtro, q: st.q, livello: st.livello, pagina: st.pagina}));
    if (!$("#pl_tab")) return;
    if (r.errore) { c.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    if (!r.utenti.length) {
      c.innerHTML = st.q || st.filtro !== "tutti" || st.livello ? vuoto("Nessuna persona con questi filtri", "Cambia filtro o cancella la ricerca.")
        : vuoto("Ancora nessuno nel portale", "Premi «Invita» e scegli i contatti da far entrare: ricevono una mail con un link personale.");
      $("#pl_pag").innerHTML = ""; return;
    }
    c.innerHTML = `<div class="tw"><table><thead><tr><th>Persona</th><th>Livello</th><th>Stato</th><th>Ultimo accesso</th><th>Mail</th><th></th></tr></thead><tbody>
      ${r.utenti.map(u => `<tr><td><b>${esc(u.nome)}</b><br><small style="overflow-wrap:anywhere">${esc(u.email)}</small></td><td>${pill(u.livello || "—", u.colore || "")}</td>
        <td>${statoDi(u)}${u.attivo && !u.ultimo && u.link_fino ? `<br><small>link fino al ${esc(dataOra(u.link_fino))}</small>` : ""}</td>
        <td style="white-space:nowrap">${u.ultimo ? esc(dataOra(u.ultimo)) : `<span class="mut">mai</span>`}</td>
        <td><small>${esc(u.mail_stato || (u.invitato ? "" : "registrato da sé"))}${u.mail_quando && u.mail_stato ? "<br>" + esc(dataOra(u.mail_quando)) : ""}</small></td>
        <td class="n"><button class="b s" data-u="${u.id}" aria-label="Gestisci ${esc(u.nome)}">Gestisci</button></td></tr>`).join("")}</tbody></table></div>`;
    $("#pl_pag").innerHTML = `<span class="mut">${persone(r.totale)} · pagina ${r.pagina} di ${r.pagine}</span><span class="spazio"></span>
      <button class="b s" data-p="${r.pagina - 1}" ${r.pagina <= 1 ? "disabled" : ""}>‹ Prima</button><button class="b s" data-p="${r.pagina + 1}" ${r.pagina >= r.pagine ? "disabled" : ""}>Dopo ›</button>`;
    $$("#pl_pag [data-p]").forEach(b => b.onclick = () => { st.pagina = +b.dataset.p; elenco(); });
    $$("#pl_tab [data-u]").forEach(b => b.onclick = () => gestisci(r.utenti.find(u => u.id === +b.dataset.u)));
  }

  function gestisci(u) {
    const c = dialogo(`<div class="barra"><h2 style="overflow-wrap:anywhere">${esc(u.nome)}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <dl><dt>Mail</dt><dd>${esc(u.email)}</dd><dt>Stato</dt><dd>${statoDi(u)}</dd>
        <dt>Invitato</dt><dd>${u.invitato ? esc(dataOra(u.invitato)) + (u.invitato_da ? " da " + esc(u.invitato_da) : "") : "si è registrato da sé"}</dd>
        <dt>Primo ingresso</dt><dd>${u.primo_ingresso ? esc(dataOra(u.primo_ingresso)) : u.ultimo && !u.invitato ? "—" : "non ancora"}</dd>
        <dt>Ultimo accesso</dt><dd>${u.ultimo ? esc(dataOra(u.ultimo)) : "mai"}</dd>
        <dt>Ultima mail</dt><dd>${esc(u.mail_stato || "—")}${u.mail_quando && u.mail_stato ? " · " + esc(dataOra(u.mail_quando)) : ""}</dd></dl>
      <h3 style="margin-top:16px">Link personale</h3>
      <p class="mut" style="margin:2px 0 8px;font-size:13.5px">Un link nuovo sostituisce quelli di prima. Vale ${esc(D.durata)} e una volta sola.</p>
      <div class="barra" style="margin:0"><button class="b p" id="g_manda" ${u.attivo && D.posta ? "" : "disabled"}>Manda un nuovo link per mail</button><button class="b" id="g_link" ${u.attivo ? "" : "disabled"}>Crea un link da copiare</button></div>
      ${D.posta ? "" : `<p class="mut" style="margin:6px 0 0;font-size:13.5px">La posta non è collegata: crea il link e dallo tu alla persona.</p>`}
      <div id="g_esito"></div>
      <h3 style="margin-top:16px">Livello di accesso</h3>
      <div class="barra" style="margin:6px 0 0"><select id="g_liv" aria-label="Livello di accesso">${D.livelli.map(l => `<option value="${l.id}" ${l.id === u.livello_id ? "selected" : ""}>${esc(l.nome)}</option>`).join("")}</select><button class="b" id="g_cambia">Cambia livello</button></div>
      <h3 style="margin-top:16px">${u.attivo ? "Togli l’accesso" : "Ridai l’accesso"}</h3>
      <p class="mut" style="margin:2px 0 8px;font-size:13.5px">${u.attivo ? "La persona non potrà più entrare, e i suoi link smettono di valere. Il contatto resta." : "La persona potrà di nuovo entrare: mandale un link nuovo."}</p>
      <button class="b ${u.attivo ? "r" : ""}" id="g_att">${u.attivo ? "Disattiva il profilo" : "Riattiva il profilo"}</button>`);
    const esito = (t, ok) => { $("#g_esito", c).innerHTML = `<p class="${ok ? "ok" : "err"}" style="margin:10px 0 0" role="status">${esc(t)}</p>`; };
    const base = "/api/portale/utenti/" + u.id;
    $("#g_link", c).onclick = async () => { const r = await api(base + "/link", {method: "POST"}); if (r.errore) return esito(r.errore);
      $("#g_esito", c).innerHTML = scatolaLink(r.link, r.durata); legaCopia(c); elenco(); numeri(); };
    $("#g_manda", c).onclick = async e => { e.target.disabled = true; const r = await api(base + "/manda", {method: "POST"}); e.target.disabled = false;
      esito(r.errore || "Mail mandata a " + u.email + ".", !r.errore); elenco(); numeri(); };
    $("#g_cambia", c).onclick = async () => { const r = await api(base + "/livello", {json: {livello_id: +$("#g_liv", c).value}});
      if (r.errore) return esito(r.errore); avviso("Livello cambiato: " + r.livello); chiudi(); elenco(); numeri(); };
    $("#g_att", c).onclick = async () => {
      if (u.attivo && !await conferma(`Disattivare il profilo di ${u.nome}? Non potrà più entrare finché non lo riattivi.`, "Disattiva")) return;
      const r = await api(base + "/attivo", {json: {attivo: !u.attivo}}); if (r.errore) return esito(r.errore);
      avviso(u.attivo ? "Profilo disattivato" : "Profilo riattivato"); chiudi(); elenco(); numeri(); };
  }

  // ---- invito
  async function invita(preso) {
    const scelti = new Map(); (preso || []).forEach(x => scelti.set(x.id, x));
    const I = D.impostazioni;
    const c = dialogo(`<div class="barra"><h2>Invita al portale</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <div id="i_passo">
      <h3>1. Chi vuoi invitare</h3>
      <div class="schede" style="margin:8px 0 12px" role="tablist"><button class="on" data-modo="contatti" role="tab">Scegli i contatti</button><button data-modo="etichetta" role="tab">Tutti quelli con un’etichetta</button></div>
      <div id="i_contatti">
        <label class="c">Cerca per nome o mail<input type="search" id="i_q" autocomplete="off" placeholder="Per esempio: Rossi"></label>
        <div class="lista" id="i_trovati" style="max-height:230px;overflow-y:auto;margin-top:6px"></div>
        <div id="i_scelti" style="margin-top:8px"></div>
      </div>
      <div id="i_etichetta" hidden>
        ${D.etichette.length ? `<label class="c">Etichetta<select id="i_et">${D.etichette.map(e => `<option value="${e.id}">${esc(e.nome)} (${e.quanti})</option>`).join("")}</select></label>
          <p class="mut" style="margin:6px 0 0;font-size:13.5px">Vengono invitati tutti i contatti con questa etichetta che hanno una mail e non hanno già un profilo.</p>`
          : `<div class="avviso">Non ci sono ancora etichette con dei contatti. Le etichette si mettono in «Contatti», anche durante l’importazione di un file.</div>`}
      </div>
      <h3 style="margin-top:16px">2. Che cosa potranno vedere</h3>
      <label class="c" style="margin-top:6px">Livello di accesso<select id="i_liv">${D.livelli.map(l => `<option value="${l.id}">${esc(l.nome)}</option>`).join("")}</select></label>
      <h3 style="margin-top:16px">3. La mail con il link</h3>
      ${D.posta ? `<label style="display:block;margin:6px 0"><input type="checkbox" id="i_manda" checked> Manda subito la mail con il link personale</label>`
        : `<div class="avviso" style="margin-top:6px">La posta non è collegata (la imposta un amministratore in «Integrazioni»). I profili si creano lo stesso: poi copi il link di ogni persona dall’elenco.</div>`}
      <div class="campi"><label class="tutta">Oggetto<input type="text" id="i_ogg" maxlength="200" value="${esc(I.oggetto)}"></label>
        <label class="tutta">Testo<textarea id="i_testo" rows="9" style="min-height:190px">${esc(I.testo)}</textarea></label></div>
      <p class="mut" style="margin:6px 0 0;font-size:13px">Puoi usare: ${I.segnaposto.map(s => `<code>${esc(s)}</code>`).join(" ")}. <b>{link}</b> è obbligatorio. Il testo che scrivi qui viene salvato e vale anche per i prossimi inviti.</p>
      <div class="barra" style="margin:10px 0 0"><button class="b s" id="i_ant">Anteprima della mail</button><button class="b s g" id="i_rip">Torna al testo di partenza</button></div>
      <div id="i_anteprima"></div>
      <div id="i_err" class="err" style="margin-top:10px" role="alert"></div>
      <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="i_controlla">Controlla e continua</button></div>
      </div><div id="i_esito"></div>`, {largo: true});
    let modo = "contatti";
    const err = t => { $("#i_err", c).textContent = t || ""; };
    $$("[data-modo]", c).forEach(b => b.onclick = () => { modo = b.dataset.modo; $$("[data-modo]", c).forEach(x => x.classList.toggle("on", x === b));
      $("#i_contatti", c).hidden = modo !== "contatti"; $("#i_etichetta", c).hidden = modo !== "etichetta"; err(""); });
    const disegnaScelti = () => { $("#i_scelti", c).innerHTML = scelti.size ? `<small class="mut">Scelti (${scelti.size}):</small> ` + [...scelti.values()].map(x =>
        `<button class="b s" data-via="${x.id}" aria-label="Togli ${esc(x.nome)}">${esc(x.nome || x.email)} ✕</button>`).join(" ") : `<small class="mut">Nessun contatto scelto.</small>`;
      $$("[data-via]", c).forEach(b => b.onclick = () => { scelti.delete(+b.dataset.via); disegnaScelti(); cerca(); }); };
    let ultimo = 0;
    async function cerca() {
      const n = ++ultimo, r = await api("/api/portale/contatti?" + new URLSearchParams({q: $("#i_q", c).value.trim()}));
      if (n !== ultimo || !$("#i_trovati", c)) return;
      const t = $("#i_trovati", c);
      if (r.errore) { t.innerHTML = `<div class="err">${esc(r.errore)}</div>`; return; }
      t.innerHTML = r.contatti.length ? r.contatti.map(x => { const no = x.ha_profilo ? "ha già un profilo" : !x.email ? "senza mail" : "";
        return `<label style="cursor:${no ? "default" : "pointer"}"><input type="checkbox" data-c="${x.id}" ${no ? "disabled" : ""} ${scelti.has(x.id) ? "checked" : ""}>
          <span class="cresce"><b>${esc(x.nome || "(senza nome)")}</b><br><small style="overflow-wrap:anywhere">${esc(x.email || "")}</small></span>${no ? pill(no) : ""}</label>`; }).join("")
        : vuoto("Nessun contatto trovato", "Prova con un altro nome. I contatti si aggiungono in «Contatti».");
      $$("[data-c]", t).forEach(i => i.onchange = () => { const x = r.contatti.find(y => y.id === +i.dataset.c); if (i.checked) scelti.set(x.id, x); else scelti.delete(x.id); disegnaScelti(); });
    }
    let attesa; $("#i_q", c).oninput = () => { clearTimeout(attesa); attesa = setTimeout(cerca, 250); };
    disegnaScelti(); cerca();
    const scelta = () => modo === "etichetta" ? {etichetta_id: +(($("#i_et", c) || {}).value || 0)} : {contatti: [...scelti.keys()]};
    const testoMail = () => ({oggetto: $("#i_ogg", c).value, testo: $("#i_testo", c).value});
    $("#i_ant", c).onclick = async () => { const r = await api("/api/portale/anteprima", {json: testoMail()}); const a = $("#i_anteprima", c);
      a.innerHTML = r.errore ? `<p class="err">${esc(r.errore)}</p>` : `<div class="card" style="margin-top:10px;background:var(--grigio2)"><small class="mut">Così la legge Maria Rossi</small>
        <p style="margin:6px 0"><b>${esc(r.oggetto)}</b></p><p style="margin:0;white-space:pre-wrap;overflow-wrap:anywhere">${esc(r.corpo)}</p></div>${r.manca_link ? `<p class="err">Nel testo manca {link}: senza, la persona non può entrare.</p>` : ""}`; };
    $("#i_rip", c).onclick = async () => { const r = await api("/api/portale/impostazioni", {json: {oggetto: "x", testo: "x", ripristina: true}}); if (r.errore) return err(r.errore);
      D.impostazioni = r.impostazioni; $("#i_ogg", c).value = r.impostazioni.oggetto; $("#i_testo", c).value = r.impostazioni.testo; $("#i_anteprima", c).innerHTML = ""; avviso("Testo di partenza rimesso"); };
    $("#i_controlla", c).onclick = async e => {
      err(""); const s = scelta();
      if (modo === "contatti" && !s.contatti.length) return err("Scegli almeno un contatto: cercalo e metti la spunta.");
      if (modo === "etichetta" && !s.etichetta_id) return err("Scegli un’etichetta.");
      e.target.disabled = true;
      const t = testoMail();
      if (t.oggetto !== D.impostazioni.oggetto || t.testo !== D.impostazioni.testo) {
        const r = await api("/api/portale/impostazioni", {json: t}); if (r.errore) { e.target.disabled = false; return err(r.errore); } D.impostazioni = r.impostazioni; }
      const a = await api("/api/portale/anteprima", {json: s}); e.target.disabled = false;
      if (a.errore) return err(a.errore);
      const manda = D.posta && $("#i_manda", c).checked, liv = D.livelli.find(l => l.id === +$("#i_liv", c).value);
      $("#i_passo", c).hidden = true;
      $("#i_esito", c).innerHTML = `<h3>Controlla prima di invitare</h3>
        <div class="kpi" style="margin:10px 0"><div class="k bene"><span>Da invitare</span><b>${a.nuovi}</b><small class="mut">livello «${esc(liv.nome)}»</small></div>
          <div class="k"><span>Hanno già un profilo</span><b>${a.gia}</b><small class="mut">non vengono toccati</small></div>
          <div class="k ${a.scartati_totale ? "attenzione" : ""}"><span>Scartati</span><b>${a.scartati_totale}</b><small class="mut">senza mail o con mail doppia</small></div></div>
        ${scartati(a)}
        ${a.disiscritti ? `<div class="avviso">${persone(a.disiscritti)} ${a.disiscritti === 1 ? "si è disiscritta" : "si sono disiscritte"} dalle mail: il profilo si crea, ma la mail non parte. Puoi copiare il link dall’elenco.</div>` : ""}
        <p class="mut">${a.nuovi ? (manda ? "Ogni persona riceve una mail con il suo link personale." : "Non parte nessuna mail: copi tu i link dall’elenco.") : "Non c’è nessuno da invitare con questa scelta."}</p>
        <div id="i_err2" class="err" role="alert"></div>
        <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" id="i_indietro">Indietro</button><button class="b p" id="i_vai" ${a.nuovi ? "" : "disabled"}>Invita ${persone(a.nuovi)}</button></div>`;
      $("#i_indietro", c).onclick = () => { $("#i_esito", c).innerHTML = ""; $("#i_passo", c).hidden = false; };
      $("#i_vai", c).onclick = async x => { x.target.disabled = true; x.target.textContent = "Sto creando i profili…";
        const r = await api("/api/portale/invita", {json: {...s, livello_id: liv.id, manda}});
        if (r.errore) { x.target.disabled = false; x.target.textContent = "Riprova"; $("#i_err2", c).textContent = r.errore; return; }
        fatto(r); };
    };
    function scartati(a) {
      return a.scartati_totale ? `<details style="margin-bottom:10px"><summary>Chi viene scartato e perché (${a.scartati_totale})</summary><div class="tw" style="max-height:220px;overflow-y:auto"><table><tbody>
        ${a.scartati.map(x => `<tr><td>${esc(x.nome)}</td><td>${esc(x.motivo)}</td></tr>`).join("")}</tbody></table></div>
        ${a.scartati_totale > a.scartati.length ? `<small class="mut">Sono mostrati i primi ${a.scartati.length}.</small>` : ""}</details>` : "";
    }
    function fatto(r) {
      $("#i_esito", c).innerHTML = `<div class="avviso verde" role="status"><b>${r.creati === 1 ? "1 profilo creato" : r.creati + " profili creati"}</b> con il livello «${esc(r.livello)}».
          ${r.gia ? ` ${r.gia} ${r.gia === 1 ? "aveva" : "avevano"} già un profilo.` : ""}${r.scartati_totale ? ` ${r.scartati_totale} ${r.scartati_totale === 1 ? "scartato" : "scartati"}.` : ""}</div>
        ${r.lavoro ? `<p>Le mail stanno partendo: puoi chiudere, l’avanzamento resta in cima alla pagina.</p>` : ""}
        ${r.mail ? `<p class="${r.mandata ? "ok" : "err"}">Mail ${esc(r.mail)}.</p>` : ""}
        ${r.link ? scatolaLink(r.link, r.durata) : ""}
        ${!r.lavoro && !r.mail && !r.link && r.creati ? `<p>Non è partita nessuna mail. Nell’elenco, con «Gestisci», crei il link di ogni persona e lo copi.</p>` : ""}
        ${scartati(r)}
        <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b p" data-chiudi>Chiudi</button></div>`;
      legaCopia(c); $$("[data-chiudi]", c).forEach(b => b.onclick = chiudi);
      st.filtro = "tutti"; st.pagina = 1; schede(); numeri(); elenco();
      if (r.lavoro) segui(r.lavoro);
    }
  }

  function regole() {
    const I = D.impostazioni;
    const c = dialogo(`<div class="barra"><h2>Regole del portale</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <h3>Pagina per chiedere un nuovo link</h3>
      <p class="mut" style="margin:2px 0 8px;font-size:13.5px">Chi ha un profilo scrive qui la sua mail e riceve un link nuovo. Puoi metterla sul sito o in fondo alle mail.</p>
      <div class="barra" style="margin:0"><input type="text" readonly data-link value="${esc(D.entra)}" style="flex:1;min-width:0" aria-label="Indirizzo della pagina"><button class="b" data-copia>Copia</button></div>
      <h3 style="margin-top:16px">Regole</h3>
      ${admin ? `<div class="campi" style="margin-top:8px"><label>Quante ore vale un link (da 1 a ${I.ore_max})<input type="number" name="ore" min="1" max="${I.ore_max}" value="${I.ore}"></label></div>
        <label style="display:block;margin:10px 0 0"><input type="checkbox" name="conferma" ${I.conferma ? "checked" : ""}> Chiedi di premere «Entra» dopo aver aperto il link
          <small class="mut" style="display:block;margin-left:22px">Utile se la posta di chi riceve apre i link da sola per controllarli: senza questa conferma il link risulterebbe «già usato».</small></label>
        <label style="display:block;margin:10px 0 0"><input type="checkbox" name="traccia" ${I.traccia ? "checked" : ""}> Tieni nota dei giorni in cui ogni persona usa la piattaforma
          <small class="mut" style="display:block;margin-left:22px">Una riga al giorno per persona: serve per «Ultimo accesso» e per la scheda «Accessi» del registro.</small></label>
        <div class="barra" style="margin:14px 0 0"><button class="b p" id="r_salva">Salva</button><span id="r_msg" role="status"></span></div>`
      : `<dl style="margin-top:8px"><dt>Durata di un link</dt><dd>${esc(D.durata)}</dd><dt>Conferma con «Entra»</dt><dd>${I.conferma ? "sì" : "no"}</dd><dt>Nota dei giorni di accesso</dt><dd>${I.traccia ? "sì" : "no"}</dd></dl>
        <p class="mut" style="font-size:13.5px">Queste regole le cambia un amministratore.</p>`}`);
    legaCopia(c);
    if (admin) $("#r_salva", c).onclick = async () => { const j = modulo(c); const r = await api("/api/portale/impostazioni", {json: {ore: j.ore, conferma: j.conferma, traccia: j.traccia}});
      const e = $("#r_msg", c); e.className = r.errore ? "err" : "ok"; e.textContent = r.errore || "Salvato."; if (!r.errore) { D.impostazioni = r.impostazioni; D.durata = r.durata; } };
  }

  App.registra("portale", {titolo: "Portale", gruppo: "Persone", ordine: 26, soloTeam: true, async disegna(m, par) {
    giro++;
    D = await api("/api/portale");
    if (D.errore) { m.innerHTML = `<h1>Portale</h1><div class="avviso rosso">${esc(D.errore)}</div>`; return; }
    m.innerHTML = `<h1>Portale</h1>
      <p class="sotto">Fai entrare in piattaforma le persone che sono già fra i contatti, senza che si registrino: scegli chi, dai un livello, e ognuno riceve una mail con un link personale.</p>
      ${D.posta ? "" : `<div class="avviso">La posta non è collegata: gli inviti si creano lo stesso, ma i link li copi e li mandi tu. ${admin ? "Collegala in «Integrazioni»." : "La collega un amministratore in «Integrazioni»."}</div>`}
      <div class="barra"><button class="b p" id="pl_invita">Invita</button><button class="b" id="pl_rimanda">Manda un nuovo link a chi non è entrato</button><span class="spazio"></span><button class="b" id="pl_regole">Regole</button></div>
      <div id="pl_lavoro"></div>
      <div class="kpi" id="pl_kpi"></div>
      <div class="card"><h2>Per livello</h2><div id="pl_liv" style="margin-top:8px"></div></div>
      <div class="card" id="pl_elenco"><h2>Persone</h2>
        <div class="schede" id="pl_schede" style="margin-top:10px">${FILTRI.map(f => `<button data-f="${f[0]}">${f[1]}</button>`).join("")}</div>
        <div class="barra"><input type="search" id="pl_q" placeholder="Cerca per nome o mail" aria-label="Cerca per nome o mail" value="${esc(st.q)}" style="flex:1;min-width:150px">
          <select id="pl_l" aria-label="Livello"><option value="">Tutti i livelli</option>${D.livelli.map(l => `<option value="${l.id}" ${String(l.id) === st.livello ? "selected" : ""}>${esc(l.nome)}</option>`).join("")}</select></div>
        <div id="pl_tab"></div><div class="barra" id="pl_pag" style="margin:12px 0 0"></div></div>`;
    disegnaNumeri(); schede();
    $$("#pl_schede button").forEach(b => b.onclick = () => { st.filtro = b.dataset.f; st.pagina = 1; schede(); elenco(); });
    let attesa; $("#pl_q").oninput = e => { clearTimeout(attesa); attesa = setTimeout(() => { st.q = e.target.value.trim(); st.pagina = 1; elenco(); }, 250); };
    $("#pl_l").onchange = e => { st.livello = e.target.value; st.pagina = 1; elenco(); };
    $("#pl_invita").onclick = () => invita();
    $("#pl_regole").onclick = regole;
    $("#pl_rimanda").onclick = async e => {
      if (!await conferma(`Mandare un link nuovo a ${persone(D.numeri.invitati)} che non ${D.numeri.invitati === 1 ? "è ancora entrata" : "sono ancora entrate"}? I link di prima smettono di valere.`, "Manda", false)) return;
      e.target.disabled = true; const r = await api("/api/portale/rimanda", {method: "POST"}); e.target.disabled = false;
      if (r.errore) return avviso(r.errore, "rosso");
      segui(r.lavoro);
    };
    barraLavoro(D.lavoro); if (D.lavoro) segui(D.lavoro.id);
    await elenco();
    // #portale/invita/12 apre l'invito con quel contatto già scelto (per un bottone nella scheda del contatto)
    const p = (par || "").split("/");
    if (p[0] === "invita") { let preso = [];
      if (/^\d+$/.test(p[1] || "")) { const r = await api("/api/portale/contatti?id=" + p[1]); preso = (r.contatti || []).filter(x => x.email && !x.ha_profilo);
        if (!preso.length && (r.contatti || []).length) avviso(r.contatti[0].ha_profilo ? "Questo contatto ha già un profilo." : "Questo contatto non ha una mail.", "rosso"); }
      invita(preso); }
  }});
})();
