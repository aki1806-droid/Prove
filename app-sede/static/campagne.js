// Campagne — mail a gruppi di contatti dalla casella della sede: pubblico, testo, anteprima, invio a gruppi, disiscritti. Solo per il team.
"use strict";
(() => {
  const {$, $$, esc, api, data, dataOra, avviso, dialogo, chiudi, conferma, pill, vuoto} = App;
  App.icone.campagne = "M4 6h16a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1zM3.5 7.5l8.5 6 8.5-6";

  const stile = document.createElement("style");
  stile.id = "cp_css";
  stile.textContent = `
    .cp-ed{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,460px);gap:22px;align-items:start}
    .cp-ed>*{min-width:0}
    .cp-ant{position:sticky;top:14px}
    @media(max-width:1120px){.cp-ed{grid-template-columns:minmax(0,1fr)}.cp-ant{position:static}}
    .cp-fs{border:0;padding:0;margin:0 0 14px;min-width:0}
    .cp-fs legend{padding:0;font-size:13px;color:var(--mut);font-weight:600;margin-bottom:6px}
    .cp-chips{display:flex;flex-wrap:wrap;gap:6px;max-height:132px;overflow-y:auto;padding:2px}
    .cp-chip{display:inline-flex;gap:6px;align-items:center;padding:4px 11px;border:1px solid var(--bordo);border-radius:999px;font-size:13.5px;cursor:pointer;background:var(--card);color:var(--ink);max-width:100%}
    .cp-chip span{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .cp-chip input{position:absolute;opacity:0;width:1px;height:1px}
    .cp-chip:has(input:checked){background:var(--verde2);border-color:var(--verde);color:var(--verde);font-weight:600}
    .cp-chip.no:has(input:checked){background:var(--rosso2);border-color:var(--rosso);color:var(--rosso)}
    .cp-chip:has(input:focus-visible){outline:2px solid var(--verde);outline-offset:2px}
    .cp-conta{background:var(--verde2);border-radius:12px;padding:14px 16px;margin-top:4px}
    .cp-conta b.n{font-size:30px;font-weight:800;letter-spacing:-.02em;color:var(--verde);line-height:1.1;font-variant-numeric:tabular-nums}
    .cp-conta ul{margin:8px 0 0;padding:0;list-style:none;display:flex;flex-wrap:wrap;gap:4px 6px}
    .cp-conta li{background:var(--card);border-radius:999px;padding:2px 10px;font-size:13px;max-width:100%;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
    .cp-aiuto{font-size:13px;color:var(--mut);margin:6px 0 0}
    .cp-spunta{display:flex;gap:8px;align-items:flex-start;font-size:14.5px;margin-top:12px}
    .cp-spunta input{margin-top:4px;flex:none}
    .cp-sez h2{margin-bottom:4px}.cp-sez>.sotto{margin-bottom:12px}
    .cp-busta{border:1px solid var(--bordo);border-radius:14px;background:var(--card);overflow:hidden;box-shadow:var(--ombra);margin:0 auto;transition:max-width .2s}
    .cp-busta.tel{max-width:380px}
    .cp-testa{padding:10px 14px;border-bottom:1px solid var(--bordo);font-size:13.5px}
    .cp-testa b{display:block;font-size:15px;overflow-wrap:anywhere}.cp-testa span{color:var(--mut);overflow-wrap:anywhere}
    .cp-busta iframe{display:block;width:100%;height:min(600px,calc(100vh - 250px));min-height:380px;border:0;background:var(--bg)}
    .cp-salva{position:sticky;bottom:0;z-index:5;background:var(--card);border:1px solid var(--bordo);border-radius:var(--r);padding:10px 12px;margin-top:14px;box-shadow:var(--ombra)}
    .cp-salva .barra{margin:0}
    .cp-riga{flex-wrap:wrap}.cp-riga .cresce{min-width:180px}.cp-riga b{overflow-wrap:anywhere}
    .cp-num{display:flex;gap:14px;font-variant-numeric:tabular-nums;font-size:13.5px;color:var(--mut);flex-wrap:wrap}.cp-num b{color:var(--ink)}
    .cp-pr{height:12px}
    .cp-t td{overflow-wrap:anywhere}.cp-t td.q{white-space:nowrap}
    .cp-dl{grid-template-columns:minmax(0,auto) minmax(0,1fr)}
  `;
  document.head.append(stile);

  const ritarda = (f, ms = 350) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => f(...a), ms); }; };
  const piu = (n, uno, molti) => `${n} ${n === 1 ? uno : molti}`;
  const opzioni = (voci, scelto) => voci.map(([v, t]) => `<option value="${esc(v)}" ${String(v) === String(scelto ?? "") ? "selected" : ""}>${esc(t)}</option>`).join("");
  const TONO = {"bozza": "oro", "in corso": "blu", "in pausa": "oro", "fermata": "rosso", "finita": "verde"};
  const TONO_E = {"inviata": "verde", "errore": "rosso", "incerta": "rosso", "saltata": "oro", "in coda": "", "in invio": "blu"};
  const FILTRI0 = () => ({stati: [], etichette: [], etichette_modo: "una", escludi: [], uo: [], profilo: [], livelli: [], registrato: "", dal: "", al: ""});
  const durata = s => s < 90 ? "meno di due minuti" : s < 3600 ? `circa ${Math.round(s / 60)} minuti` : `circa ${(s / 3600).toFixed(1).replace(".", ",")} ore`;
  const SENZA_POSTA = `<div class="avviso rosso" role="alert"><b>La posta non è collegata.</b> Le campagne partono dalla casella della sede: un amministratore la imposta in «Integrazioni», nella scheda «Posta (SMTP)» (server, utente, password e indirizzo del mittente). Finché manca puoi preparare tutto, ma non mandare. <button class="b s" data-vai-int>Apri Integrazioni</button></div>`;
  const legaInt = r => $$("[data-vai-int]", r).forEach(b => b.onclick = () => { chiudi(); App.vai("integrazioni"); });
  const RESPONSABILE = "La sede è responsabile di avere un motivo valido per scrivere a queste persone (per esempio il loro consenso): questo strumento non lo verifica.";

  // Frase che descrive un insieme di filtri.
  function frase(F, R) {
    const nomi = (ids, da) => ids.map(i => (da.find(x => String(x.id) === String(i)) || {}).nome).filter(Boolean).join(", ");
    const p = [];
    if (F.stati.length) p.push("stato: " + F.stati.map(s => (R.stati.find(x => x[0] === s) || [0, s])[1]).join(", "));
    if (F.etichette.length) p.push({una: "almeno una fra: ", tutte: "tutte: ", nessuna: "nessuna fra: "}[F.etichette_modo] + nomi(F.etichette, R.etichette));
    if (F.escludi.length) p.push("esclusi: " + nomi(F.escludi, R.etichette));
    if (F.uo.length) p.push("unità: " + F.uo.join(", "));
    if (F.profilo.length) p.push("profilo: " + F.profilo.join(", "));
    if (F.registrato) p.push(F.registrato === "si" ? "registrati sulla piattaforma" : "non registrati");
    if (F.livelli.length) p.push("livello: " + nomi(F.livelli, R.livelli));
    if (F.dal || F.al) p.push("creati " + (F.dal ? "dal " + data(F.dal) : "") + (F.al ? " fino al " + data(F.al) : ""));
    return p.length ? p.join(" · ") : "Tutti i contatti con una mail";
  }

  // ------------------------------------------------------------------ «A chi»: costruttore del pubblico
  function pubblico(el, F, R, cambiato) {
    const chips = (nome, voci, scelti, no) => voci.length ? `<div class="cp-chips">${voci.map(([v, t]) => `<label class="cp-chip ${no ? "no" : ""}"><input type="checkbox" data-g="${nome}" value="${esc(v)}" ${scelti.map(String).includes(String(v)) ? "checked" : ""}><span>${esc(t)}</span></label>`).join("")}</div>` : `<small class="mut">Ancora nessuna voce.</small>`;
    const et = R.etichette.map(e => [e.id, `${e.nome} (${e.n})`]);
    el.innerHTML = `
      <fieldset class="cp-fs"><legend>Stato del contatto</legend>${chips("stati", R.stati, F.stati)}</fieldset>
      <fieldset class="cp-fs"><legend>Etichette</legend><select data-f="etichette_modo" aria-label="Come contare le etichette scelte" style="margin-bottom:8px">${opzioni([["una", "Chi ha almeno una di queste"], ["tutte", "Chi le ha tutte"], ["nessuna", "Chi non ne ha nessuna di queste"]], F.etichette_modo)}</select>${chips("etichette", et, F.etichette)}</fieldset>
      <fieldset class="cp-fs"><legend>In ogni caso, lascia fuori chi ha queste etichette</legend>${chips("escludi", et, F.escludi, true)}</fieldset>
      ${R.uo.length ? `<fieldset class="cp-fs"><legend>Unità operativa</legend>${chips("uo", R.uo.map(x => [x, x]), F.uo)}</fieldset>` : ""}
      ${R.profili.length ? `<fieldset class="cp-fs"><legend>Profilo professionale</legend>${chips("profilo", R.profili.map(x => [x, x]), F.profilo)}</fieldset>` : ""}
      <div class="campi" style="margin-bottom:14px"><label>Registrato sulla piattaforma<select data-f="registrato">${opzioni([["", "Non importa"], ["si", "Sì, ha un profilo"], ["no", "No, non ha un profilo"]], F.registrato)}</select></label>
        <label>Contatto creato dal<input type="date" data-f="dal" value="${esc(F.dal)}"></label><label>fino al<input type="date" data-f="al" value="${esc(F.al)}"></label></div>
      <fieldset class="cp-fs"><legend>Livello di chi è registrato</legend>${chips("livelli", R.livelli.map(l => [l.id, l.nome]), F.livelli)}</fieldset>
      <div class="cp-conta" aria-live="polite" data-conta><span class="mut">Conto…</span></div>
      <p class="cp-aiuto">Si scrive solo a chi ha una mail e non si è disiscritto. ${RESPONSABILE}</p>`;
    const conta = ritarda(async () => {
      const r = await api("/api/campagne/pubblico", {json: {filtri: F}}), c = $("[data-conta]", el);
      if (!c) return;
      if (r.errore) { c.innerHTML = `<span class="err">${esc(r.errore)}</span>`; return; }
      const scarti = [r.senza_mail ? piu(r.senza_mail, "senza una mail valida", "senza una mail valida") : "", r.doppioni ? piu(r.doppioni, "doppione", "doppioni") : "", r.disiscritti ? piu(r.disiscritti, "disiscritto", "disiscritti") : ""].filter(Boolean);
      c.innerHTML = `<b class="n" data-n="${r.conta}">${r.conta}</b> ${r.conta === 1 ? "persona riceverebbe" : "persone riceverebbero"} la mail
        <div class="mut" style="font-size:13px">${piu(r.trovati, "contatto trovato", "contatti trovati")} con questi filtri${scarti.length ? " · lasciati fuori: " + scarti.join(", ") : ""}</div>
        ${r.campione.length ? `<ul aria-label="I primi nomi">${r.campione.map(x => `<li title="${esc(x.email)}">${esc(x.nome)}</li>`).join("")}${r.conta > r.campione.length ? `<li class="mut">e altri ${r.conta - r.campione.length}</li>` : ""}</ul>` : ""}`;
    }, 250);
    $$("[data-g]", el).forEach(i => i.onchange = () => { const g = i.dataset.g, v = ["etichette", "escludi", "livelli"].includes(g) ? +i.value : i.value; F[g] = i.checked ? [...F[g], v] : F[g].filter(x => String(x) !== String(v)); conta(); cambiato && cambiato(); });
    $$("[data-f]", el).forEach(i => i.onchange = () => { F[i.dataset.f] = i.value; conta(); cambiato && cambiato(); });
    conta();
  }

  // ------------------------------------------------------------------ elenco con le tre schede
  async function elenco(m, scheda) {
    const d = await api("/api/campagne");
    if (d.errore) { m.innerHTML = `<h1>Campagne</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    m.innerHTML = `<div class="barra" style="margin-bottom:0"><h1 style="flex:1;min-width:160px">Campagne</h1><button class="b p" id="cp_nuova">+ Nuova campagna</button></div>
      <p class="sotto">Mail a gruppi di contatti, dalla casella della sede. Non tracciamo aperture né clic: le sole cifre sono inviate, errori e disiscritti.</p>
      ${d.posta.pronta ? "" : SENZA_POSTA}
      <div class="schede" role="tablist" style="contain:inline-size">${[["", "Campagne", d.campagne.length], ["segmenti", "Segmenti", d.segmenti.length], ["disiscritti", "Disiscritti", d.disiscritti]].map(([k, t, n]) => `<button role="tab" aria-selected="${scheda === k}" class="${scheda === k ? "on" : ""}" data-s="${k}">${t} <small class="mut">${n}</small></button>`).join("")}</div>
      <div id="cp_c"></div>`;
    legaInt(m);
    $("#cp_nuova").onclick = () => App.vai("campagne", "nuova");
    $$("[data-s]", m).forEach(b => b.onclick = () => App.vai("campagne", b.dataset.s));
    const c = $("#cp_c");
    if (scheda === "segmenti") return segmenti(c, d);
    if (scheda === "disiscritti") return disiscritti(c);
    c.innerHTML = d.campagne.length ? `<div class="card"><div class="lista">${d.campagne.map(x => `<div class="cp-riga">
        <span class="cresce"><b>${esc(x.oggetto)}</b><br><small class="mut">${x.stato === "bozza" ? "Bozza del " + dataOra(x.aggiornato) : "Avviata il " + dataOra(x.avviata) + (x.avviata_da ? " da " + esc(x.avviata_da) : "")}</small>
          ${x.stato === "bozza" ? "" : `<div class="cp-num" style="margin-top:4px"><span><b>${x.conti.inviata}</b> inviate</span><span><b>${x.conti.errore + x.conti.incerta}</b> errori</span><span><b>${x.conti.saltata}</b> saltate</span><span><b>${x.disiscritti_dopo}</b> disiscritti</span>${x.conti["in coda"] ? `<span><b>${x.conti["in coda"]}</b> ${x.stato === "fermata" ? "mai partite" : "in attesa"}</span>` : ""}</div>`}</span>
        ${pill(x.stato_nome, TONO[x.stato])}
        <button class="b s p" data-ap="${x.id}">${x.stato === "bozza" ? "Continua" : "Apri"}</button><button class="b s" data-dup="${x.id}">Duplica</button>
        ${x.stato === "bozza" ? `<button class="b s r" data-via="${x.id}" data-t="${esc(x.oggetto)}">Elimina</button>` : ""}</div>`).join("")}</div></div>`
      : `<div class="card">${vuoto("Ancora nessuna campagna", "Premi «Nuova campagna»: scegli a chi scrivere, scrivi la mail, mandati una prova e poi conferma l’invio.")}</div>`;
    $$("[data-ap]", c).forEach(b => b.onclick = () => App.vai("campagne", b.dataset.ap));
    $$("[data-dup]", c).forEach(b => b.onclick = async () => { const r = await api(`/api/campagne/${b.dataset.dup}/duplica`, {method: "POST"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Copia creata, in bozza"); App.vai("campagne", r.id); });
    $$("[data-via]", c).forEach(b => b.onclick = async () => { if (!await conferma(`Eliminare la bozza «${b.dataset.t}»?`, "Elimina")) return; const r = await api("/api/campagne/" + b.dataset.via, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); elenco(m, ""); });
  }

  function segmenti(c, d) {
    c.innerHTML = `<div class="barra"><span class="mut" style="flex:1;min-width:200px">Un segmento è un gruppo di filtri salvato con un nome: lo richiami quando prepari una campagna e i conti si rifanno ogni volta.</span><button class="b" id="cp_sn">+ Nuovo segmento</button></div>
      ${d.segmenti.length ? `<div class="card"><div class="lista">${d.segmenti.map(s => `<div class="cp-riga"><span class="cresce"><b>${esc(s.nome)}</b><br><small class="mut">${esc(frase(s.filtri, d))}</small></span>
        <span class="pill" data-sn="${s.id}">…</span><button class="b s p" data-su="${s.id}">Scrivi a questo gruppo</button><button class="b s" data-sm="${s.id}">Modifica</button><button class="b s r" data-sv="${s.id}" data-t="${esc(s.nome)}">Elimina</button></div>`).join("")}</div></div>`
        : `<div class="card">${vuoto("Ancora nessun segmento", "Per esempio «Infermieri iscritti» o «Chi ha compilato il modulo del corso». Lo crei qui o mentre prepari una campagna.")}</div>`}`;
    d.segmenti.forEach(async s => { const r = await api("/api/campagne/pubblico", {json: {filtri: s.filtri}}), e = $(`[data-sn="${s.id}"]`, c); if (e) e.textContent = r.errore ? "?" : piu(r.conta, "persona", "persone"); });
    const apri = s => {
      const F = s ? JSON.parse(JSON.stringify(s.filtri)) : FILTRI0();
      const f = dialogo(`<div class="barra"><h2 style="flex:1">${s ? "Modifica il segmento" : "Nuovo segmento"}</h2><button class="b s" data-chiudi aria-label="Chiudi">✕</button></div>
        <label class="c" style="margin-bottom:14px">Nome del segmento<input type="text" id="cp_snome" maxlength="60" value="${esc(s ? s.nome : "")}" ${s ? "readonly" : ""} placeholder="Per esempio: Infermieri iscritti"></label>
        <div id="cp_sf"></div><div class="barra" style="margin:14px 0 0;justify-content:flex-end"><span class="err" id="cp_serr" role="alert" style="flex:1"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="cp_ssalva">Salva il segmento</button></div>`, {largo: true});
      pubblico($("#cp_sf", f), F, d);
      $("#cp_ssalva", f).onclick = async () => { const r = await api("/api/campagne/segmenti", {json: {nome: $("#cp_snome", f).value, filtri: F}}); if (r.errore) { $("#cp_serr", f).textContent = r.errore; return; } chiudi(); avviso("Segmento salvato"); App.vai("campagne", "segmenti"); };
    };
    $("#cp_sn").onclick = () => apri(null);
    $$("[data-sm]", c).forEach(b => b.onclick = () => apri(d.segmenti.find(s => s.id === +b.dataset.sm)));
    $$("[data-su]", c).forEach(b => b.onclick = () => { daSegmento = d.segmenti.find(s => s.id === +b.dataset.su); App.vai("campagne", "nuova"); });
    $$("[data-sv]", c).forEach(b => b.onclick = async () => { if (!await conferma(`Eliminare il segmento «${b.dataset.t}»? Le campagne già preparate non cambiano.`, "Elimina")) return; await api("/api/campagne/segmenti/" + b.dataset.sv, {method: "DELETE"}); App.vai("campagne", "segmenti"); });
  }
  let daSegmento = null;

  async function disiscritti(c) {
    const d = await api("/api/campagne/disiscritti");
    if (d.errore) { c.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    c.innerHTML = `<div class="card"><h2>Aggiungi un indirizzo a mano</h2><p class="sotto" style="margin-bottom:10px">Per chi ti ha chiesto a voce o per lettera di non ricevere più mail. Da quel momento nessuna campagna gli scrive.</p>
        <div class="campi"><label>Mail<input type="email" id="cp_dm" maxlength="120" placeholder="nome@esempio.it"></label><label>Nota (facoltativa)<input type="text" id="cp_dn" maxlength="200" placeholder="Per esempio: l’ha chiesto al telefono"></label></div>
        <div class="barra" style="margin:12px 0 0"><button class="b p" id="cp_da">Aggiungi ai disiscritti</button><span class="err" id="cp_de" role="alert"></span></div></div>
      <div class="card"><h2>Chi non riceve più le mail</h2>
        ${d.disiscritti.length ? `<div class="tw" style="margin-top:8px"><table class="cp-t"><thead><tr><th scope="col">Mail</th><th scope="col">Da quando</th><th scope="col">Come</th><th scope="col">Nota</th><th scope="col"></th></tr></thead><tbody>
          ${d.disiscritti.map(x => `<tr><td>${esc(x.email)}</td><td class="q">${dataOra(x.quando)}</td><td>${x.origine === "team" ? pill("Aggiunto dal team", "blu") + (x.chi ? ` <small class="mut">${esc(x.chi)}</small>` : "") : pill("Si è disiscritto da sé", "oro")}</td>
            <td>${esc(x.nota || (x.campagna ? "dalla mail «" + x.campagna + "»" : ""))}</td><td>${x.origine === "team" ? `<button class="b s" data-dr="${esc(x.email)}">Riammetti</button>` : `<small class="mut">solo la persona può cambiare idea</small>`}</td></tr>`).join("")}</tbody></table></div>`
          : vuoto("Nessun disiscritto", "Quando qualcuno preme «Non voglio più ricevere queste mail» in fondo a una campagna, compare qui.")}</div>`;
    $("#cp_da").onclick = async () => { const r = await api("/api/campagne/disiscritti", {json: {email: $("#cp_dm").value, nota: $("#cp_dn").value}}); if (r.errore) { $("#cp_de").textContent = r.errore; return; } avviso("Indirizzo aggiunto ai disiscritti"); App.vai("campagne", "disiscritti"); };
    $$("[data-dr]", c).forEach(b => b.onclick = async () => { if (!await conferma(`Riammettere ${b.dataset.dr}? Le prossime campagne potranno scrivergli di nuovo.`, "Riammetti", false)) return; const r = await api("/api/campagne/disiscritti/togli", {json: {email: b.dataset.dr}}); if (r.errore) return avviso(r.errore, "rosso"); App.vai("campagne", "disiscritti"); });
  }

  // ------------------------------------------------------------------ bozza: pubblico, testo, anteprima, prova, invio
  async function bozza(m, R, C) {
    let id = C.id || null, sporco = false, telefono = false;
    const F = C.filtri;
    m.innerHTML = `<div class="barra" style="margin-bottom:6px"><button class="b s" id="cp_ind">← Tutte le campagne</button><span class="spazio"></span>${pill(id ? "Bozza" : "Non ancora salvata", "oro")}</div>
      <h1>${id ? "Prepara la campagna" : "Nuova campagna"}</h1><p class="sotto">Tre passi: a chi scrivi, che cosa scrivi, con che ritmo parte. Niente parte finché non confermi due volte.</p>
      ${R.posta.pronta ? "" : SENZA_POSTA}
      <div class="cp-ed"><div>
        <div class="card cp-sez"><h2>1 · A chi</h2><p class="sotto">Combina i filtri: il conto qui sotto si aggiorna da solo.</p>
          ${R.segmenti.length ? `<div class="barra"><select id="cp_seg" aria-label="Parti da un segmento salvato"><option value="">Parti da un segmento salvato…</option>${R.segmenti.map(s => `<option value="${s.id}">${esc(s.nome)}</option>`).join("")}</select></div>` : ""}
          <div id="cp_pub"></div>
          <div class="barra" style="margin:12px 0 0"><input type="text" id="cp_segn" maxlength="60" placeholder="Nome per salvare questi filtri" aria-label="Nome del segmento da salvare" style="flex:1;min-width:150px"><button class="b" id="cp_segs">Salva come segmento</button></div>
        </div>
        <div class="card cp-sez"><h2>2 · Che cosa scrivi</h2><p class="sotto">Scrivi come in una mail normale: a destra vedi come arriva.</p>
          <div class="campi"><label class="tutta">Oggetto<input type="text" data-k="oggetto" maxlength="150" value="${esc(C.oggetto)}" placeholder="Per esempio: {nome}, giovedì c’è l’assemblea"></label>
            <label class="tutta">Riga di anteprima (quella che si legge accanto all’oggetto, facoltativa)<input type="text" data-k="preintestazione" maxlength="150" value="${esc(C.preintestazione)}"></label>
            <label class="tutta">Testo<textarea data-k="corpo" rows="12" maxlength="20000" placeholder="Ciao {nome},&#10;&#10;…">${esc(C.corpo)}</textarea></label></div>
          <p class="cp-aiuto">Riga vuota = nuovo paragrafo · «# » titolo · «## » sottotitolo · «- » punto elenco · **grassetto** · [testo del link](https://…). Con {nome} e {cognome} metti il nome di chi riceve.</p>
          <div class="campi" style="margin-top:12px"><label>Se il nome manca, scrivi<input type="text" data-k="riserva" maxlength="40" value="${esc(C.riserva)}" placeholder="Per esempio: collega"></label>
            <label>Scritta del bottone (facoltativo)<input type="text" data-k="bottone_testo" maxlength="60" value="${esc(C.bottone_testo)}"></label>
            <label>Link del bottone (https://…)<input type="url" data-k="bottone_link" maxlength="500" value="${esc(C.bottone_link)}" placeholder="https://"></label></div>
          <p class="cp-aiuto">In fondo a ogni mail aggiungiamo da soli il nome della sede e il link personale per disiscriversi.</p>
        </div>
        <div class="card cp-sez"><h2>3 · Con che ritmo parte</h2><p class="sotto">Le caselle di posta hanno un tetto di mail all’ora: meglio pochi alla volta. Se non sai il limite della tua, lascia così.</p>
          <div class="campi"><label>Mail per gruppo<input type="number" min="1" max="100" data-k="lotto" value="${C.lotto}"></label><label>Secondi di pausa fra un gruppo e l’altro<input type="number" min="5" max="3600" data-k="pausa" value="${C.pausa}"></label></div>
        </div>
        <div class="cp-salva"><div class="barra"><span id="cp_err" class="err" role="alert" style="flex:1;min-width:140px"></span>
          <button class="b" id="cp_salva">Salva la bozza</button><button class="b" id="cp_prova" ${R.posta.pronta ? "" : "disabled"} title="La manda a ${esc(R.io_mail)}">Manda una prova a me</button><button class="b p" id="cp_vai">Prepara l’invio…</button></div></div>
      </div>
      <aside class="cp-ant" aria-label="Anteprima della mail"><div class="barra" style="margin-bottom:8px"><b style="flex:1">Anteprima</b>
          <button class="b s on" data-dis="0" aria-pressed="true">Computer</button><button class="b s" data-dis="1" aria-pressed="false">Telefono</button></div>
        <div class="cp-busta" id="cp_busta"><div class="cp-testa"><b id="cp_ao"></b><span id="cp_ap"></span></div><iframe id="cp_fr" title="Anteprima della mail" sandbox=""></iframe></div>
        <p class="cp-aiuto" id="cp_an" style="text-align:center">Com’è per te: {nome} diventa il tuo nome. Non tracciamo aperture né clic.</p></aside></div>`;
    legaInt(m);
    const leggi = () => ({...C, filtri: F});
    const anteprima = ritarda(async () => {
      const r = await api("/api/campagne/anteprima", {json: leggi()});
      if (!$("#cp_fr")) return;
      if (r.errore) { $("#cp_an").textContent = r.errore; $("#cp_an").className = "cp-aiuto err"; return; }
      $("#cp_an").textContent = "Com’è per te: {nome} diventa il tuo nome. Non tracciamo aperture né clic."; $("#cp_an").className = "cp-aiuto";
      $("#cp_ao").textContent = r.oggetto; $("#cp_ap").textContent = r.preintestazione; $("#cp_fr").srcdoc = r.html;
    });
    const cambiato = () => { sporco = true; };
    const disegnaPubblico = () => pubblico($("#cp_pub"), F, R, cambiato);
    disegnaPubblico();
    $$("[data-k]", m).forEach(e => e.oninput = () => { C[e.dataset.k] = e.value; sporco = true; anteprima(); });
    $$("[data-dis]", m).forEach(b => b.onclick = () => { telefono = b.dataset.dis === "1"; $("#cp_busta").classList.toggle("tel", telefono); $$("[data-dis]", m).forEach(x => { const on = (x.dataset.dis === "1") === telefono; x.classList.toggle("on", on); x.setAttribute("aria-pressed", on); }); });
    if ($("#cp_seg")) $("#cp_seg").onchange = () => { const s = R.segmenti.find(x => x.id === +$("#cp_seg").value); if (!s) return; Object.assign(F, JSON.parse(JSON.stringify(s.filtri))); sporco = true; disegnaPubblico(); };
    $("#cp_segs").onclick = async () => { const r = await api("/api/campagne/segmenti", {json: {nome: $("#cp_segn").value, filtri: F}}); if (r.errore) return avviso(r.errore, "rosso"); R.segmenti = r.segmenti; $("#cp_segn").value = ""; avviso(r.aggiornato ? "Segmento aggiornato" : "Segmento salvato"); };
    $("#cp_ind").onclick = async () => { if (!sporco || await conferma("Ci sono modifiche non salvate: uscire lo stesso?", "Esci senza salvare")) App.vai("campagne"); };

    async function salva() {
      $("#cp_err").textContent = "";
      const r = await api(id ? "/api/campagne/" + id : "/api/campagne", {json: leggi()});
      if (r.errore) { $("#cp_err").textContent = r.errore; return false; }
      if (!id) { id = r.campagna.id; history.replaceState(null, "", "#campagne/" + id); }
      sporco = false; return true;
    }
    $("#cp_salva").onclick = async () => { if (await salva()) avviso("Bozza salvata"); };
    $("#cp_prova").onclick = async () => {
      const b = $("#cp_prova"); b.disabled = true; $("#cp_err").textContent = "";
      const r = await api("/api/campagne/prova", {json: leggi()}); b.disabled = false;
      if (r.errore) { $("#cp_err").textContent = r.errore; return; } avviso(r.testo);
    };
    $("#cp_vai").onclick = async () => {
      if (!await salva()) return;
      const r = await api(`/api/campagne/${id}/avvia`, {json: {}});
      if (r.errore) { $("#cp_err").textContent = r.errore; return; }
      const p = r.riepilogo, puo = p.posta_pronta && p.conta > 0;
      const passo1 = () => {
        const f = dialogo(`<div class="barra"><h2 style="flex:1">Controlla prima di mandare</h2><button class="b s" data-chiudi aria-label="Chiudi">✕</button></div>
          ${p.posta_pronta ? "" : SENZA_POSTA}
          ${p.conta ? "" : `<div class="avviso rosso" role="alert">Con questi filtri non c’è nessuno a cui scrivere.</div>`}
          <dl class="cp-dl"><dt>Oggetto</dt><dd><b>${esc(p.oggetto)}</b></dd>
            <dt>A quante persone</dt><dd><b id="cp_cn">${p.conta}</b>${p.disiscritti || p.senza_mail || p.doppioni ? ` <small class="mut">(${p.trovati} trovati; fuori ${p.senza_mail} senza mail, ${p.doppioni} doppioni, ${p.disiscritti} disiscritti)</small>` : ""}</dd>
            <dt>Dalla casella</dt><dd><b>${esc(p.mittente || "— non impostata —")}</b></dd>
            <dt>Ritmo</dt><dd>${p.lotto} mail, poi ${p.pausa} secondi di pausa: ${durata(p.durata)}</dd></dl>
          ${p.campione.length ? `<p class="mut" style="margin:14px 0 4px;font-size:13px">I primi nomi</p><div class="cp-conta" style="margin:0"><ul style="margin:0">${p.campione.map(x => `<li title="${esc(x.email)}">${esc(x.nome)}</li>`).join("")}${p.conta > p.campione.length ? `<li class="mut">e altri ${p.conta - p.campione.length}</li>` : ""}</ul></div>` : ""}
          <p class="cp-aiuto" style="margin-top:12px">${RESPONSABILE} Non tracciamo aperture né clic.</p>
          <div class="barra" style="margin:16px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="cp_p2" ${puo ? "" : "disabled"}>Continua</button></div>`);
        legaInt(f);
        $("#cp_p2", f).onclick = passo2;
      };
      const passo2 = () => {
        const f = dialogo(`<h2>Mandare davvero?</h2>
          <p style="margin:10px 0">Stai per mandare «<b>${esc(p.oggetto)}</b>» a <b>${piu(p.conta, "persona", "persone")}</b> dalla casella <b>${esc(p.mittente)}</b>.</p>
          <p class="mut" style="margin:0">Una mail partita non si richiama. Durante l’invio puoi mettere in pausa o fermare quelle non ancora partite.</p>
          <label class="cp-spunta"><input type="checkbox" id="cp_ok"> <span>Ho riletto il testo e controllato a chi va</span></label>
          <div class="barra" style="margin:16px 0 0;justify-content:flex-end"><span class="err" id="cp_e2" role="alert" style="flex:1"></span><button class="b" id="cp_ind2">Indietro</button><button class="b p" id="cp_manda" disabled>Manda a ${piu(p.conta, "persona", "persone")}</button></div>`);
        $("#cp_ok", f).onchange = () => { $("#cp_manda", f).disabled = !$("#cp_ok", f).checked; };
        $("#cp_ind2", f).onclick = passo1;
        $("#cp_manda", f).onclick = async () => {
          $("#cp_manda", f).disabled = true;
          const x = await api(`/api/campagne/${id}/avvia`, {json: {conferma: true, numero: p.conta}});
          if (x.errore) { $("#cp_e2", f).textContent = x.errore; return; }
          chiudi(); avviso("Invio partito"); App.vai("campagne", id);
        };
      };
      passo1();
    };
    anteprima();
  }

  // ------------------------------------------------------------------ rapporto di una campagna partita
  async function rapporto(m, d) {
    const id = d.campagna.id; let esito = "", q = "", giro = 0;
    m.innerHTML = `<div class="barra" style="margin-bottom:6px"><button class="b s" id="cp_ind">← Tutte le campagne</button><span class="spazio"></span><span id="cp_pill"></span><button class="b s" id="cp_dup">Duplica</button></div>
      <h1 style="overflow-wrap:anywhere">${esc(d.campagna.oggetto)}</h1>
      <p class="sotto">Avviata il ${dataOra(d.campagna.avviata)}${d.campagna.avviata_da ? " da " + esc(d.campagna.avviata_da) : ""} · dalla casella ${esc(d.campagna.mittente || "")}. Non tracciamo aperture né clic.</p>
      <div id="cp_rap" data-id="${id}"></div>
      <div class="card" style="margin-top:14px"><div class="barra"><h2 style="flex:1;min-width:130px">Destinatari</h2>
          <select id="cp_fe" aria-label="Filtra per esito"><option value="">Tutti gli esiti</option>${opzioni(d.esiti, "")}</select>
          <input type="search" id="cp_fq" placeholder="Cerca nome o mail…" aria-label="Cerca fra i destinatari" style="flex:1;min-width:150px"></div>
        <div id="cp_dest"></div></div>`;
    $("#cp_ind").onclick = () => App.vai("campagne");
    $("#cp_dup").onclick = async () => { const r = await api(`/api/campagne/${id}/duplica`, {method: "POST"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Copia creata, in bozza"); App.vai("campagne", r.id); };
    function disegna(x) {
      const c = x.campagna, n = c.conti, tutti = Object.values(n).reduce((a, b) => a + b, 0), chiusi = tutti - n["in coda"] - n["in invio"], pct = tutti ? Math.round(chiusi * 100 / tutti) : 0;
      $("#cp_pill").innerHTML = pill(c.stato_nome, TONO[c.stato]);
      $("#cp_rap").innerHTML = `${c.nota ? `<div class="avviso ${c.stato === "fermata" ? "rosso" : ""}" role="status">${esc(c.nota)}</div>` : ""}
        ${x.posta.pronta || !["in corso", "in pausa"].includes(c.stato) ? "" : SENZA_POSTA}
        <div class="card"><div class="barra" style="margin-bottom:8px"><b style="flex:1" id="cp_avanti">${chiusi} di ${tutti}</b><span class="mut">${c.stato === "in corso" ? (c.prossimo ? "prossimo gruppo alle " + esc(c.prossimo.slice(11, 19)) : "sta mandando…") : c.stato === "finita" ? "finita il " + dataOra(c.finita) : ""}</span></div>
          <div class="prog cp-pr" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pct}" aria-label="Avanzamento dell’invio"><i style="width:${pct}%"></i></div>
          <div class="kpi" style="margin:14px 0 0"><div class="k bene"><span>Inviate</span><b>${n.inviata}</b><small class="mut">consegnate al server di posta</small></div>
            <div class="k ${n.errore + n.incerta ? "attenzione" : ""}"><span>Errori</span><b>${n.errore + n.incerta}</b>${n.incerta ? `<small class="mut">${n.incerta} incerte</small>` : ""}</div>
            <div class="k"><span>Saltate</span><b>${n.saltata}</b><small class="mut">perché disiscritti</small></div>
            <div class="k"><span>${c.stato === "fermata" ? "Mai partite" : "In attesa"}</span><b>${n["in coda"] + n["in invio"]}</b></div>
            <div class="k"><span>Disiscritti dopo questa mail</span><b>${c.disiscritti_dopo}</b></div></div>
          <div class="barra" style="margin:14px 0 0">${c.stato === "in corso" ? `<button class="b" data-cmd="pausa">Metti in pausa</button>` : ""}
            ${c.stato === "in pausa" ? `<button class="b p" data-cmd="riprendi">Riprendi l’invio</button>${n.errore ? `<button class="b" data-cmd="riprova">Rimetti in coda i ${n.errore} errori</button>` : ""}` : ""}
            ${["in corso", "in pausa"].includes(c.stato) ? `<button class="b r" data-cmd="ferma">Ferma del tutto</button>` : ""}<span class="err" id="cp_ce" role="alert"></span></div></div>`;
      legaInt($("#cp_rap"));
      $$("[data-cmd]", m).forEach(b => b.onclick = async () => {
        const cmd = b.dataset.cmd;
        if (cmd === "ferma" && !await conferma("Fermare del tutto la campagna? Le mail non ancora partite non partiranno più, e una campagna fermata non si riprende.", "Ferma")) return;
        const r = await api(`/api/campagne/${id}/${cmd}`, {method: "POST"});
        if (r.errore) { $("#cp_ce").textContent = r.errore; return; }
        if (cmd === "riprova") avviso(`${piu(r.rimesse, "mail rimessa", "mail rimesse")} in coda: premi «Riprendi l’invio»`);
        aggiorna();
      });
      $("#cp_dest").innerHTML = x.destinatari.length ? `<div class="tw"><table class="cp-t"><thead><tr><th scope="col">Chi</th><th scope="col">Mail</th><th scope="col">Esito</th><th scope="col">Dettaglio</th><th scope="col">Quando</th></tr></thead><tbody>
        ${x.destinatari.map(r => { const chi = `${r.cognome || ""} ${r.nome || ""}`.trim() || "—"; return `<tr><td>${r.contatto_id ? `<a href="#contatti/${r.contatto_id}">${esc(chi)}</a>` : esc(chi)}</td><td>${esc(r.email)}</td><td>${pill(r.esito, TONO_E[r.stato])}</td><td>${esc(r.motivo || "")}</td><td class="q">${dataOra(r.quando)}</td></tr>`; }).join("")}</tbody></table></div>
        ${x.destinatari.length >= 300 ? `<p class="mut" style="margin:10px 0 0">Vedi i primi 300: restringi con il filtro o con la ricerca.</p>` : ""}` : vuoto("Nessun destinatario con questo filtro");
    }
    async function aggiorna() {
      const mio = ++giro, x = await api(`/api/campagne/${id}?esito=${encodeURIComponent(esito)}&q=${encodeURIComponent(q)}`);
      const r = $("#cp_rap"); if (!r || r.dataset.id !== String(id) || mio !== giro || x.errore) return;
      disegna(x);
      if (x.campagna.stato === "in corso") setTimeout(() => { if (mio === giro) aggiorna(); }, 2000);
    }
    $("#cp_fe").onchange = () => { esito = $("#cp_fe").value; aggiorna(); };
    $("#cp_fq").oninput = ritarda(() => { q = $("#cp_fq").value; aggiorna(); }, 250);
    disegna(d);
    if (d.campagna.stato === "in corso") setTimeout(() => { if (giro === 0) aggiorna(); }, 1500);
  }

  App.registra("campagne", {titolo: "Campagne", gruppo: "Persone", ordine: 18, soloTeam: true,
    async disegna(m, par) {
      par = String(par || "");
      if (par === "" || par === "segmenti" || par === "disiscritti") return elenco(m, par);
      const R = await api("/api/campagne");
      if (R.errore) { m.innerHTML = `<h1>Campagne</h1><div class="avviso rosso">${esc(R.errore)}</div>`; return; }
      if (par === "nuova") {
        const F = daSegmento ? JSON.parse(JSON.stringify(daSegmento.filtri)) : FILTRI0(); daSegmento = null;
        return bozza(m, R, {oggetto: "", preintestazione: "", corpo: "", bottone_testo: "", bottone_link: "", riserva: "", lotto: R.predefiniti.lotto, pausa: R.predefiniti.pausa, filtri: F});
      }
      const d = await api("/api/campagne/" + encodeURIComponent(par));
      if (d.errore) { m.innerHTML = `<h1>Campagne</h1><div class="avviso rosso">${esc(d.errore)}</div><button class="b" id="cp_ind">← Tutte le campagne</button>`; $("#cp_ind").onclick = () => App.vai("campagne"); return; }
      return d.campagna.stato === "bozza" ? bozza(m, R, d.campagna) : rapporto(m, d);
    }});
})();
