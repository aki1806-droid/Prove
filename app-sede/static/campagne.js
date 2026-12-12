// Campagne — mail a gruppi di contatti: editor a blocchi, modelli, anteprima, invio da SendFox o dalla posta della sede, disiscritti. Solo per il team.
// L'HTML della mail lo scrive sempre il server: qui si compone solo l'elenco dei blocchi (JSON) e lo si guarda in un iframe isolato, senza script.
"use strict";
(() => {
  const {$, $$, esc, api, data, dataOra, avviso, dialogo, chiudi, conferma, pill, vuoto} = App;
  App.icone.campagne = "M4 6h16a1 1 0 0 1 1 1v10a1 1 0 0 1-1 1H4a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1zM3.5 7.5l8.5 6 8.5-6";

  const stile = document.createElement("style");
  stile.id = "cp_css";
  stile.textContent = `
    .cp-ed{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,520px);gap:22px;align-items:start}
    .cp-ed>*{min-width:0}
    .cp-ant{position:sticky;top:14px}
    .cp-tab-ant{display:none}
    @media(max-width:1120px){.cp-ed{grid-template-columns:minmax(0,1fr)}.cp-ant{position:static;display:none}.cp-ed.vedi .cp-ant{display:block}.cp-ed.vedi .cp-sx>.card,.cp-ed.vedi #cp_p{display:none}.cp-tab-ant{display:inline-block}}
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
    .cp-busta.tel{max-width:390px}
    .cp-testa{padding:10px 14px;border-bottom:1px solid var(--bordo);font-size:13.5px}
    .cp-testa b{display:block;font-size:15px;overflow-wrap:anywhere}.cp-testa span{color:var(--mut);overflow-wrap:anywhere}
    .cp-vista{height:min(680px,calc(100vh - 240px));min-height:400px;overflow:hidden;background:var(--bg)}
    .cp-busta iframe{display:block;width:100%;height:100%;border:0;background:var(--bg);transform-origin:0 0}
    .cp-busta>iframe{height:min(680px,calc(100vh - 240px));min-height:400px}
    .cp-salva{position:sticky;bottom:0;z-index:5;background:var(--card);border:1px solid var(--bordo);border-radius:var(--r);padding:10px 12px;margin-top:14px;box-shadow:var(--ombra)}
    .cp-salva .barra{margin:0}.cp-salva .err:empty{display:none}
    .cp-riga{flex-wrap:wrap}.cp-riga .cresce{min-width:180px}.cp-riga b{overflow-wrap:anywhere}
    .cp-num{display:flex;gap:14px;font-variant-numeric:tabular-nums;font-size:13.5px;color:var(--mut);flex-wrap:wrap}.cp-num b{color:var(--ink)}
    .cp-pr{height:12px}
    .cp-t td{overflow-wrap:anywhere}.cp-t td.q{white-space:nowrap}
    .cp-dl{display:grid;grid-template-columns:minmax(0,auto) minmax(0,1fr);gap:6px 14px;margin:0}.cp-dl dt{color:var(--mut);font-size:13.5px}.cp-dl dd{margin:0;overflow-wrap:anywhere}
    .cp-bl{border:1px solid var(--bordo);border-radius:12px;background:var(--card);margin-bottom:8px;position:relative}
    .cp-bl.on{border-color:var(--verde);box-shadow:0 0 0 2px var(--verde2)}
    .cp-bl.via{opacity:.45}
    .cp-bl.su::before,.cp-bl.giu::after{content:"";position:absolute;left:8px;right:8px;height:3px;border-radius:3px;background:var(--verde)}
    .cp-bl.su::before{top:-6px}.cp-bl.giu::after{bottom:-6px}
    .cp-bt{display:flex;align-items:center;gap:4px;padding:6px 6px 6px 2px}
    .cp-man{cursor:grab;color:var(--mut);padding:6px 6px;font-size:16px;line-height:1;user-select:none;flex:none}
    .cp-bn{flex:1;min-width:0;background:none;border:0;padding:4px 2px;font:inherit;color:var(--ink);text-align:left;cursor:pointer;border-radius:8px}
    .cp-bn b{display:block;font-size:14.5px}.cp-bn small{display:block;color:var(--mut);overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:12.5px}
    .cp-bn:focus-visible{outline:2px solid var(--verde)}
    .cp-az{display:flex;gap:2px;flex:none}.cp-az .b{padding:4px 7px;min-width:30px;justify-content:center}
    .cp-bf{padding:4px 12px 14px;border-top:1px solid var(--bordo)}
    .cp-bf .campi{margin-top:10px}
    .cp-gr{grid-column:1/-1;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);margin:8px 0 -4px}
    .cp-rt{display:flex;flex-wrap:wrap;gap:4px;margin:4px 0}
    .cp-rt select{max-width:190px;padding:3px 6px;font-size:13px}
    .cp-et{display:block;font-size:13px;color:var(--mut);font-weight:500}
    .cp-im{display:flex;gap:10px;align-items:center;flex-wrap:wrap;margin-top:4px}
    .cp-im img{width:84px;height:56px;object-fit:cover;border-radius:8px;border:1px solid var(--bordo);background:var(--grigio2)}
    .cp-voce{border:1px dashed var(--bordo);border-radius:10px;padding:8px 10px;margin-top:6px}
    .cp-voce .barra{margin:0 0 4px}
    .cp-pal{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:6px;margin-top:8px}
    .cp-pal button{white-space:normal;text-align:left;display:block;line-height:1.3}.cp-pal button small{display:block;font-weight:400;color:var(--mut);font-size:12px}
    .cp-mod{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:14px}
    .cp-mo{border:1px solid var(--bordo);border-radius:14px;background:var(--card);overflow:hidden;display:flex;flex-direction:column;text-align:left;padding:0;font:inherit;color:var(--ink);cursor:pointer}
    .cp-mo:hover,.cp-mo:focus-visible{border-color:var(--verde);box-shadow:0 0 0 2px var(--verde2);outline:0}
    .cp-mi{height:230px;overflow:hidden;background:var(--bg);border-bottom:1px solid var(--bordo);position:relative}
    .cp-mi iframe{width:660px;height:720px;border:0;transform:scale(.32);transform-origin:0 0;pointer-events:none;position:absolute;left:50%;margin-left:-106px}
    .cp-mi.vuota{display:grid;place-items:center;color:var(--mut);font-size:34px}
    .cp-mo div.t{padding:10px 12px 12px}.cp-mo b{display:block}.cp-mo small{color:var(--mut);display:block;line-height:1.35;margin-top:2px}
    .cp-gal{display:grid;grid-template-columns:repeat(auto-fill,minmax(110px,1fr));gap:8px;margin-top:10px}
    .cp-gal button{padding:0;border:2px solid var(--bordo);border-radius:10px;overflow:hidden;background:var(--grigio2);cursor:pointer;aspect-ratio:3/2}
    .cp-gal button:hover,.cp-gal button:focus-visible{border-color:var(--verde);outline:0}
    .cp-gal img{width:100%;height:100%;object-fit:cover;display:block}
    .cp-seg{display:inline-flex;border:1px solid var(--bordo);border-radius:10px;overflow:hidden;flex-wrap:wrap}
    .cp-seg label{padding:7px 12px;cursor:pointer;font-size:14px}.cp-seg input{position:absolute;opacity:0;width:1px;height:1px}
    .cp-seg label:has(input:checked){background:var(--verde);color:#fff;font-weight:600}.cp-seg label:has(input:focus-visible){outline:2px solid var(--verde);outline-offset:-2px}
    .cp-avv{margin:8px 0 0;padding:0 0 0 18px;font-size:13px;color:#6b4800}
    .cp-link td:first-child{overflow-wrap:anywhere;word-break:break-all}
  `;
  document.head.append(stile);

  const ritarda = (f, ms = 350) => { let t; return (...a) => { clearTimeout(t); t = setTimeout(() => f(...a), ms); }; };
  const aspetta = ms => new Promise(r => setTimeout(r, ms));
  const piu = (n, uno, molti) => `${n} ${n === 1 ? uno : molti}`;
  const copia = x => JSON.parse(JSON.stringify(x));
  const opzioni = (voci, scelto) => voci.map(([v, t]) => `<option value="${esc(v)}" ${String(v) === String(scelto ?? "") ? "selected" : ""}>${esc(t)}</option>`).join("");
  const TONO = {"bozza": "oro", "in corso": "blu", "in pausa": "oro", "fermata": "rosso", "finita": "verde", "programmata": "blu", "incerta": "rosso"};
  const TONO_E = {"inviata": "verde", "errore": "rosso", "incerta": "rosso", "saltata": "oro", "in coda": "", "in invio": "blu"};
  const FILTRI0 = () => ({stati: [], etichette: [], etichette_modo: "una", escludi: [], uo: [], profilo: [], livelli: [], registrato: "", dal: "", al: ""});
  const durata = s => s < 90 ? "meno di due minuti" : s < 3600 ? `circa ${Math.round(s / 60)} minuti` : `circa ${(s / 3600).toFixed(1).replace(".", ",")} ore`;
  const fra = s => s < 90 ? `fra ${s} secondi` : s < 5400 ? `fra ${Math.round(s / 60)} minuti` : `fra circa ${Math.round(s / 3600)} ore`;
  const pct = (n, su) => su ? ` · ${(n * 100 / su).toFixed(1).replace(".", ",")}%` : "";
  const SENZA_POSTA = `<div class="avviso rosso" role="alert"><b>La posta della sede non è collegata.</b> Un amministratore la imposta in «Integrazioni», nella scheda «Posta (SMTP)». Finché manca puoi preparare tutto, ma non mandare da lì. <button class="b s" data-vai-int>Apri Integrazioni</button></div>`;
  const SENZA_SF = `<div class="avviso" role="status"><b>SendFox non è ancora collegato.</b> Un amministratore incolla il token in «Integrazioni», nella scheda «SendFox». Intanto puoi preparare la mail, oppure mandarla dalla posta della sede. <button class="b s" data-vai-int>Apri Integrazioni</button></div>`;
  const legaInt = r => $$("[data-vai-int]", r).forEach(b => b.onclick = () => { chiudi(); App.vai("integrazioni"); });
  const RESPONSABILE = "La sede è responsabile di avere un motivo valido per scrivere a queste persone (per esempio il loro consenso): questo strumento non lo verifica.";
  const NOMI = [["", "Inserisci nome…"], ["{{contact.first_name}}", "Il nome di chi riceve"], ["{{contact.first_name | a tutte e a tutti}}", "Il nome, oppure «a tutte e a tutti» se manca"], ["{{contact.last_name}}", "Il cognome"]];
  const errSF = r => r.errore + (r.attesa && !/Riprova/.test(r.errore) ? ` Riprova ${fra(r.attesa)}.` : "");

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
  const chips = (nome, voci, scelti, no) => voci.length ? `<div class="cp-chips">${voci.map(([v, t]) => `<label class="cp-chip ${no ? "no" : ""}"><input type="checkbox" data-g="${nome}" value="${esc(v)}" ${scelti.map(String).includes(String(v)) ? "checked" : ""}><span>${esc(t)}</span></label>`).join("")}</div>` : `<small class="mut">Ancora nessuna voce.</small>`;

  // ------------------------------------------------------------------ «A chi»: costruttore del pubblico con i filtri della piattaforma
  function pubblico(el, F, R, cambiato) {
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
      <p class="sotto">Mail a gruppi di contatti: le componi qui a blocchi, partono da SendFox oppure dalla posta della sede.</p>
      ${d.posta.pronta || d.sendfox.pronto ? "" : SENZA_SF}
      <div class="schede" role="tablist" style="contain:inline-size">${[["", "Campagne", d.campagne.length], ["segmenti", "Segmenti", d.segmenti.length], ["disiscritti", "Disiscritti", d.disiscritti]].map(([k, t, n]) => `<button role="tab" aria-selected="${scheda === k}" class="${scheda === k ? "on" : ""}" data-s="${k}">${t} <small class="mut">${n}</small></button>`).join("")}</div>
      <div id="cp_c"></div>`;
    legaInt(m);
    $("#cp_nuova").onclick = () => App.vai("campagne", "nuova");
    $$("[data-s]", m).forEach(b => b.onclick = () => App.vai("campagne", b.dataset.s));
    const c = $("#cp_c");
    if (scheda === "segmenti") return segmenti(c, d);
    if (scheda === "disiscritti") return disiscritti(c);
    const numeri = x => {
      if (x.stato === "bozza") return "";
      if (x.canale === "sendfox") { const n = x.sf_numeri || {}; return x.stato === "finita" && n.inviate !== undefined ? `<div class="cp-num" style="margin-top:4px"><span><b>${n.inviate}</b> inviate</span><span><b>${n.aperte}</b> aperte</span><span><b>${n.cliccate}</b> cliccate</span><span><b>${n.disiscritti}</b> disiscritti</span></div>` : ""; }
      return `<div class="cp-num" style="margin-top:4px"><span><b>${x.conti.inviata}</b> inviate</span><span><b>${x.conti.errore + x.conti.incerta}</b> errori</span><span><b>${x.conti.saltata}</b> saltate</span><span><b>${x.disiscritti_dopo}</b> disiscritti</span>${x.conti["in coda"] ? `<span><b>${x.conti["in coda"]}</b> ${x.stato === "fermata" ? "mai partite" : "in attesa"}</span>` : ""}</div>`;
    };
    c.innerHTML = d.campagne.length ? `<div class="card"><div class="lista">${d.campagne.map(x => `<div class="cp-riga">
        <span class="cresce"><b>${esc(x.oggetto)}</b><br><small class="mut">${x.stato === "bozza" ? "Bozza del " + dataOra(x.aggiornato) : x.stato === "programmata" ? "Parte il " + dataOra(x.programmata) : "Avviata il " + dataOra(x.avviata) + (x.avviata_da ? " da " + esc(x.avviata_da) : "")} · ${esc(x.canale_nome)}</small>${numeri(x)}</span>
        ${pill(x.stato_nome, TONO[x.stato])}
        <button class="b s p" data-ap="${x.id}">${x.stato === "bozza" ? "Continua" : "Apri"}</button><button class="b s" data-dup="${x.id}">Duplica</button>
        ${x.stato === "bozza" ? `<button class="b s r" data-via="${x.id}" data-t="${esc(x.oggetto)}">Elimina</button>` : ""}</div>`).join("")}</div></div>`
      : `<div class="card">${vuoto("Ancora nessuna campagna", "Premi «Nuova campagna»: scegli un modello, scrivi la mail, mandati una prova e poi conferma l’invio.")}</div>`;
    $$("[data-ap]", c).forEach(b => b.onclick = () => App.vai("campagne", b.dataset.ap));
    $$("[data-dup]", c).forEach(b => b.onclick = async () => { const r = await api(`/api/campagne/${b.dataset.dup}/duplica`, {method: "POST"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Copia creata, in bozza"); App.vai("campagne", r.id); });
    $$("[data-via]", c).forEach(b => b.onclick = async () => { if (!await conferma(`Eliminare la bozza «${b.dataset.t}»?`, "Elimina")) return; const r = await api("/api/campagne/" + b.dataset.via, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); if (r.nota) avviso(r.nota); elenco(m, ""); });
  }

  function segmenti(c, d) {
    c.innerHTML = `<div class="barra"><span class="mut" style="flex:1;min-width:200px">Un segmento è un gruppo di filtri salvato con un nome: lo richiami quando prepari una campagna e i conti si rifanno ogni volta.</span><button class="b" id="cp_sn">+ Nuovo segmento</button></div>
      ${d.segmenti.length ? `<div class="card"><div class="lista">${d.segmenti.map(s => `<div class="cp-riga"><span class="cresce"><b>${esc(s.nome)}</b><br><small class="mut">${esc(frase(s.filtri, d))}</small></span>
        <span class="pill" data-sn="${s.id}">…</span><button class="b s p" data-su="${s.id}">Scrivi a questo gruppo</button><button class="b s" data-sm="${s.id}">Modifica</button><button class="b s r" data-sv="${s.id}" data-t="${esc(s.nome)}">Elimina</button></div>`).join("")}</div></div>`
        : `<div class="card">${vuoto("Ancora nessun segmento", "Per esempio «Infermieri iscritti» o «Chi ha compilato il modulo del corso». Lo crei qui o mentre prepari una campagna.")}</div>`}`;
    d.segmenti.forEach(async s => { const r = await api("/api/campagne/pubblico", {json: {filtri: s.filtri}}), e = $(`[data-sn="${s.id}"]`, c); if (e) e.textContent = r.errore ? "?" : piu(r.conta, "persona", "persone"); });
    const apri = s => {
      const F = s ? copia(s.filtri) : FILTRI0();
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
    const come = x => x.origine === "team" ? pill("Aggiunto dal team", "blu") + (x.chi ? ` <small class="mut">${esc(x.chi)}</small>` : "") : x.origine === "sendfox" ? pill("Si è disiscritto su SendFox", "oro") : pill("Si è disiscritto da sé", "oro");
    c.innerHTML = `<div class="card"><h2>Aggiungi un indirizzo a mano</h2><p class="sotto" style="margin-bottom:10px">Per chi ti ha chiesto a voce o per lettera di non ricevere più mail. Da quel momento nessuna campagna gli scrive, né dalla posta della sede né da SendFox.</p>
        <div class="campi"><label>Mail<input type="email" id="cp_dm" maxlength="120" placeholder="nome@esempio.it"></label><label>Nota (facoltativa)<input type="text" id="cp_dn" maxlength="200" placeholder="Per esempio: l’ha chiesto al telefono"></label></div>
        <div class="barra" style="margin:12px 0 0"><button class="b p" id="cp_da">Aggiungi ai disiscritti</button><span class="err" id="cp_de" role="alert"></span></div></div>
      <div class="card"><h2>Chi non riceve più le mail</h2>
        ${d.disiscritti.length ? `<div class="tw" style="margin-top:8px"><table class="cp-t"><thead><tr><th scope="col">Mail</th><th scope="col">Da quando</th><th scope="col">Come</th><th scope="col">Nota</th><th scope="col"></th></tr></thead><tbody>
          ${d.disiscritti.map(x => `<tr><td>${esc(x.email)}</td><td class="q">${dataOra(x.quando)}</td><td>${come(x)}</td>
            <td>${esc(x.campagna ? "dalla mail «" + x.campagna + "»" : x.nota || "")}</td><td>${x.origine === "team" ? `<button class="b s" data-dr="${esc(x.email)}">Riammetti</button>` : `<small class="mut">solo la persona può cambiare idea</small>`}</td></tr>`).join("")}</tbody></table></div>`
          : vuoto("Nessun disiscritto", "Quando qualcuno preme il link per non ricevere più mail in fondo a una campagna, compare qui.")}</div>`;
    $("#cp_da").onclick = async () => { const r = await api("/api/campagne/disiscritti", {json: {email: $("#cp_dm").value, nota: $("#cp_dn").value}}); if (r.errore) { $("#cp_de").textContent = r.errore; return; } avviso("Indirizzo aggiunto ai disiscritti"); App.vai("campagne", "disiscritti"); };
    $$("[data-dr]", c).forEach(b => b.onclick = async () => { if (!await conferma(`Riammettere ${b.dataset.dr}? Le prossime campagne potranno scrivergli di nuovo.`, "Riammetti", false)) return; const r = await api("/api/campagne/disiscritti/togli", {json: {email: b.dataset.dr}}); if (r.errore) return avviso(r.errore, "rosso"); App.vai("campagne", "disiscritti"); });
  }

  // ------------------------------------------------------------------ i modelli: da che cosa si parte
  // el: dove disegnare; scegli(documento): che cosa fare con il modello scelto. Le miniature sono la mail vera, rimpicciolita.
  function modelli(el, ED, scegli, conVuota) {
    const disegna = () => {
      el.innerHTML = `<div class="cp-mod">${conVuota ? `<button class="cp-mo" data-mo="-1"><div class="cp-mi vuota" aria-hidden="true">＋</div><div class="t"><b>Mail vuota</b><small>Parti da zero: solo l’intestazione, e aggiungi i blocchi che vuoi.</small></div></button>` : ""}
        ${ED.modelli.map((x, i) => `<button class="cp-mo" data-mo="${i}"><div class="cp-mi" aria-hidden="true"><iframe sandbox="" tabindex="-1" title="" data-mi="${i}"></iframe></div><div class="t"><b>${esc(x.nome)}</b><small>${esc(x.descrizione)}</small>${x.mio ? `<span class="pill blu" style="margin-top:6px">Mio modello</span>` : ""}</div></button>`).join("")}</div>
        ${ED.modelli.some(x => x.mio) ? `<p class="cp-aiuto" style="margin-top:12px">I tuoi modelli: ${ED.modelli.filter(x => x.mio).map(x => `${esc(x.nome)} <button class="b s r" data-mv="${esc(x.id)}" data-t="${esc(x.nome)}">Elimina</button>`).join(" · ")}</p>` : ""}`;
      $$("[data-mo]", el).forEach(b => b.onclick = () => { const i = +b.dataset.mo; scegli(i < 0 ? {stile: copia(ED.stile), blocchi: [copia(ED.tipi.find(t => t.tipo === "intestazione").nuovo), copia(ED.tipi.find(t => t.tipo === "testo").nuovo)]} : copia(ED.modelli[i].documento)); });
      $$("[data-mv]", el).forEach(b => b.onclick = async () => { if (!await conferma(`Eliminare il modello «${b.dataset.t}»? Le campagne già fatte non cambiano.`, "Elimina")) return; const r = await api("/api/campagne/modelli/" + b.dataset.mv.replace("mio-", ""), {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); ED.modelli = r.modelli; disegna(); });
      ED.modelli.forEach(async (x, i) => {
        if (!x.mini) { const r = await api("/api/campagne/anteprima", {json: {oggetto: x.nome, documento: x.documento, canale: "posta"}}); x.mini = r.html || ""; }
        const f = $(`[data-mi="${i}"]`, el); if (f) f.srcdoc = x.mini;
      });
    };
    disegna();
  }

  // ------------------------------------------------------------------ bozza: l'editor a blocchi
  async function bozza(m, R, C, ED) {
    let id = C.id || null, sporco = false, scheda = "blocchi", aperto = -1, paletta = false, SF = null;
    const F = C.filtri, D = () => C.documento, B = () => C.documento.blocchi, TIPO = t => ED.tipi.find(x => x.tipo === t);
    let storia = [JSON.stringify(C.documento)], pos = 0, tStoria = null;

    m.innerHTML = `<div class="barra" style="margin-bottom:6px"><button class="b s" id="cp_ind">← Tutte le campagne</button><span class="spazio"></span>
        <button class="b s" id="cp_undo" title="Annulla l’ultima modifica" disabled>↶ Annulla</button><button class="b s" id="cp_redo" title="Rifai" disabled>↷ Rifai</button>${pill(id ? "Bozza" : "Non ancora salvata", "oro")}</div>
      <h1>${id ? "Prepara la campagna" : "Nuova campagna"}</h1><p class="sotto">Componi la mail con i blocchi, guarda l’anteprima, poi scegli a chi mandarla. Niente parte finché non confermi due volte.</p>
      <div class="cp-ed" id="cp_ed"><div class="cp-sx">
        <div class="card cp-sez"><div class="campi"><label class="tutta">Oggetto <select class="cp-on" data-per="oggetto" aria-label="Inserisci il nome nell’oggetto" style="float:right;max-width:170px;padding:2px 6px;font-size:12.5px">${opzioni(NOMI, "")}</select><input type="text" data-k="oggetto" maxlength="150" value="${esc(C.oggetto)}" placeholder="Per esempio: Giovedì c’è l’assemblea"></label>
          <label class="tutta">Riga di anteprima (si legge accanto all’oggetto, facoltativa)<input type="text" data-k="preintestazione" maxlength="150" value="${esc(C.preintestazione)}"></label></div></div>
        <div class="schede" role="tablist" style="contain:inline-size;margin-bottom:12px">${[["blocchi", "1 · Blocchi"], ["stile", "2 · Stile"], ["invio", "3 · A chi e da dove"], ["anteprima", "Anteprima"]].map(([k, t]) => `<button role="tab" data-sch="${k}" class="${k === "anteprima" ? "cp-tab-ant" : ""}">${t}</button>`).join("")}</div>
        <div id="cp_p"></div>
        <div class="cp-salva"><div class="barra" style="justify-content:flex-end"><span id="cp_err" class="err" role="alert" style="flex:1 1 100%"></span>
          <button class="b" id="cp_salva">Salva la bozza</button><button class="b" id="cp_prova">Manda una prova…</button><button class="b p" id="cp_vai">Prepara l’invio…</button></div></div>
      </div>
      <aside class="cp-ant" aria-label="Anteprima della mail"><div class="barra" style="margin-bottom:8px"><b style="flex:1">Anteprima</b>
          <button class="b s" data-dis="0">Computer</button><button class="b s" data-dis="1">Telefono</button></div>
        <div class="cp-busta" id="cp_busta"><div class="cp-testa"><b id="cp_ao"></b><span id="cp_ap"></span></div><div class="cp-vista" id="cp_vista"><iframe id="cp_fr" title="Anteprima della mail" sandbox="allow-same-origin"></iframe></div></div>
        <p class="cp-aiuto" id="cp_an" style="text-align:center"></p><div id="cp_avv"></div></aside></div>`;

    const leggi = () => ({...C, filtri: F});
    // ---- anteprima: la disegna il server; qui si tiene il punto di scorrimento e si lega il clic sui blocchi
    const anteprima = ritarda(async () => {
      const r = await api("/api/campagne/anteprima", {json: leggi()}), fr = $("#cp_fr");
      if (!fr) return;
      if (r.errore) { $("#cp_an").textContent = r.errore; $("#cp_an").className = "cp-aiuto err"; return; }
      $("#cp_an").textContent = `Com’è per te: al posto del nome c’è il tuo. Peso ${Math.max(1, Math.round(r.peso / 1024))} KB. Tocca un pezzo della mail per modificarlo.`; $("#cp_an").className = "cp-aiuto";
      $("#cp_ao").textContent = r.oggetto; $("#cp_ap").textContent = r.preintestazione;
      $("#cp_avv").innerHTML = r.avvisi.length ? `<details class="avviso" style="margin-top:8px"><summary>${piu(r.avvisi.length, "cosa da sistemare", "cose da sistemare")} prima di mandare</summary><ul class="cp-avv">${r.avvisi.map(a => `<li>${esc(a)}</li>`).join("")}</ul></details>` : "";
      let y = 0; try { y = fr.contentWindow.scrollY || 0; } catch (e) { y = 0; }
      fr.onload = () => { try {
        const doc = fr.contentDocument; fr.contentWindow.scrollTo(0, y);
        doc.addEventListener("click", e => { e.preventDefault(); const b = e.target.closest ? e.target.closest("[data-b]") : null; if (b) apri(+b.dataset.b, true); });
        segnaInAnteprima();
      } catch (e) { /* senza accesso all'iframe l'anteprima resta solo da guardare */ } };
      fr.srcdoc = r.html;
    });
    function segnaInAnteprima() { try { $$("[data-b]", $("#cp_fr").contentDocument).forEach(e => { e.style.outline = +e.dataset.b === aperto ? "2px solid #2f7fd1" : ""; e.style.outlineOffset = "-2px"; e.style.cursor = "pointer"; }); } catch (e) { /* vedi sopra */ } }

    // ---- storia per annulla / rifai
    const bottoniStoria = () => { $("#cp_undo").disabled = pos <= 0; $("#cp_redo").disabled = pos >= storia.length - 1; };
    function fissa() { clearTimeout(tStoria); tStoria = null; const s = JSON.stringify(C.documento); if (s === storia[pos]) return; storia = storia.slice(0, pos + 1); storia.push(s); if (storia.length > 100) storia.shift(); pos = storia.length - 1; bottoniStoria(); }
    function toccato(subito) { sporco = true; anteprima(); if (subito) fissa(); else { clearTimeout(tStoria); tStoria = setTimeout(fissa, 700); } }
    function torna(passo) { fissa(); if (pos + passo < 0 || pos + passo >= storia.length) return; pos += passo; C.documento = JSON.parse(storia[pos]); aperto = Math.min(aperto, B().length - 1); sporco = true; bottoniStoria(); disegna(); anteprima(); }
    $("#cp_undo").onclick = () => torna(-1); $("#cp_redo").onclick = () => torna(1);

    // ---- i campi di un blocco, dal catalogo che arriva dal server
    const riassunto = b => { const v = b.testo || b.titolo || b.nome || b.a_titolo || b.luogo || (b.voci && b.voci[0] && b.voci[0].titolo) || b.etichetta || b.alt || ""; return String(v).replace(/\*\*|\{\{[^}]*\}\}|\[|\]\([^)]*\)/g, "").replace(/\s+/g, " ").trim().slice(0, 70); };
    const barraRicco = `<div class="cp-rt"><button type="button" class="b s" data-rt="g" title="Grassetto"><b>G</b></button><button type="button" class="b s" data-rt="c" title="Corsivo"><i>C</i></button><button type="button" class="b s" data-rt="link" title="Link">Link</button><button type="button" class="b s" data-rt="elenco" title="Elenco puntato">• Elenco</button><select data-rt="nome" aria-label="Inserisci il nome di chi riceve">${opzioni(NOMI, "")}</select></div>`;
    function campo(c, v, pre) {
      const k = `data-c="${esc(c.k)}"`, et = esc(c.etichetta), gr = c.gruppo ? `<h3 class="cp-gr">${esc(c.gruppo)}</h3>` : "";
      if (c.tipo === "riga") return gr + `<label>${et}<input type="text" ${k} maxlength="${c.max || 200}" value="${esc(v)}" placeholder="${esc(c.segna || "")}"></label>`;
      if (c.tipo === "lungo") return gr + `<label class="tutta">${et}<textarea ${k} rows="3" maxlength="${c.max || 4000}">${esc(v)}</textarea></label>`;
      if (c.tipo === "ricco") return gr + `<div class="tutta"><label class="cp-et" for="${pre}${esc(c.k)}">${et}</label>${barraRicco}<textarea id="${pre}${esc(c.k)}" ${k} rows="${c.max > 3000 ? 8 : 4}" maxlength="${c.max || 4000}" style="width:100%">${esc(v)}</textarea></div>`;
      if (c.tipo === "link") return gr + `<label>${et}<input type="text" inputmode="url" ${k} maxlength="500" value="${esc(v)}" placeholder="https://…"></label>`;
      if (c.tipo === "scelta") return gr + `<label>${et}<select ${k}>${opzioni(c.scelte, v)}</select></label>`;
      if (c.tipo === "data") return gr + `<label>${et}<input type="date" ${k} value="${esc(v)}"></label>`;
      if (c.tipo === "ora") return gr + `<label>${et}<input type="time" ${k} value="${esc(v)}"></label>`;
      if (c.tipo === "numero") return gr + `<label>${et}: <output>${esc(v)}</output> px<input type="range" ${k} min="${c.min}" max="${c.max}" step="${c.passo || 1}" value="${esc(v)}"></label>`;
      if (c.tipo === "img") return gr + `<div class="tutta"><span class="cp-et">${et}</span><div class="cp-im">${v ? `<img src="/campagne/img/${esc(v)}" alt="">` : ""}<button type="button" class="b s" data-img="${esc(c.k)}">${v ? "Cambia immagine" : "Scegli un’immagine"}</button>${v ? `<button type="button" class="b s r" data-img-via="${esc(c.k)}">Togli</button>` : ""}</div></div>`;
      if (c.tipo === "voci") return gr + `<div class="tutta"><span class="cp-et">${et}</span>${(v || []).map((x, n) => `<div class="cp-voce" data-v="${n}"><div class="barra"><b style="flex:1;font-size:13px">${n + 1}</b><button type="button" class="b s" data-vm="-1" aria-label="Sposta su il punto ${n + 1}" ${n ? "" : "disabled"}>↑</button><button type="button" class="b s" data-vm="1" aria-label="Sposta giù il punto ${n + 1}" ${n < v.length - 1 ? "" : "disabled"}>↓</button><button type="button" class="b s r" data-vx aria-label="Togli il punto ${n + 1}">✕</button></div><div class="campi">${c.campi.map(s => campo(s, x[s.k], pre + n + "_")).join("")}</div></div>`).join("")}
        ${(v || []).length < (c.max || 12) ? `<button type="button" class="b s" data-vn="${esc(c.k)}" style="margin-top:8px">+ Aggiungi un punto</button>` : ""}</div>`;
      return "";
    }
    function blocchi() {
      const bb = B();
      return `<p class="cp-aiuto" style="margin:0 0 10px">Ogni riga è un pezzo della mail, dall’alto in basso. Toccane uno per cambiarlo; trascinalo dalla maniglia ⠿ (o usa le frecce) per spostarlo.</p>
        <div id="cp_bl">${bb.map((b, i) => { const t = TIPO(b.tipo), on = i === aperto; return `<div class="cp-bl ${on ? "on" : ""}" data-i="${i}">
          <div class="cp-bt" draggable="true"><span class="cp-man" title="Trascina per spostare" aria-hidden="true">⠿</span>
            <button type="button" class="cp-bn" data-apri="${i}" aria-expanded="${on}"><b>${esc(t.nome)}</b><small data-ria>${esc(riassunto(b)) || "&nbsp;"}</small></button>
            <span class="cp-az"><button type="button" class="b s g" data-az="su" aria-label="Sposta su: ${esc(t.nome)}" ${i ? "" : "disabled"}>↑</button><button type="button" class="b s g" data-az="giu" aria-label="Sposta giù: ${esc(t.nome)}" ${i < bb.length - 1 ? "" : "disabled"}>↓</button><button type="button" class="b s g" data-az="doppio" aria-label="Duplica: ${esc(t.nome)}" title="Duplica">⧉</button><button type="button" class="b s g r" data-az="via" aria-label="Elimina: ${esc(t.nome)}" title="Elimina">✕</button></span></div>
          ${on ? `<div class="cp-bf"><p class="cp-aiuto">${esc(t.aiuto)}</p><div class="campi">${t.campi.map(c => campo(c, b[c.k], `cp_b${i}_`)).join("")}</div></div>` : ""}</div>`; }).join("")}</div>
        ${bb.length ? "" : `<div class="card">${vuoto("La mail è vuota", "Aggiungi il primo blocco qui sotto, oppure parti da un modello.")}</div>`}
        <div class="barra" style="margin:12px 0 0"><button class="b p" id="cp_piu" aria-expanded="${paletta}">+ Aggiungi un blocco</button><button class="b" id="cp_cm">Cambia modello…</button></div>
        ${paletta ? `<div class="cp-pal" id="cp_pal">${ED.tipi.map(t => `<button type="button" class="b" data-nuovo="${esc(t.tipo)}">${esc(t.nome)}<small>${esc(t.aiuto)}</small></button>`).join("")}</div>` : ""}`;
    }
    function apri(i, daAnteprima) {
      if (i < 0 || i >= B().length) return;
      if (daAnteprima) { scheda = "blocchi"; $("#cp_ed").classList.remove("vedi"); aperto = i; } else aperto = aperto === i ? -1 : i;
      disegna(); segnaInAnteprima();
      const e = $(`.cp-bl[data-i="${aperto}"]`); if (e && daAnteprima) e.scrollIntoView({block: "nearest", behavior: "smooth"});
    }
    function sposta(da, a) { const bb = B(); if (da === a || da < 0 || a < 0 || da >= bb.length || a >= bb.length) return; const ap = bb[aperto], [x] = bb.splice(da, 1); bb.splice(a, 0, x); aperto = ap ? bb.indexOf(ap) : -1; toccato(true); disegna(); }
    function inserisci(el, testo, selDa, selA) { const s = el.selectionStart ?? el.value.length, e = el.selectionEnd ?? s; el.setRangeText(testo, s, e, "end"); if (selDa !== undefined) el.setSelectionRange(s + selDa, s + selA); el.focus(); el.dispatchEvent(new Event("input", {bubbles: true})); }
    function ricco(ta, cosa, valore) {
      const s = ta.selectionStart, e = ta.selectionEnd, scelto = ta.value.slice(s, e);
      if (cosa === "g") inserisci(ta, `**${scelto || "testo"}**`, 2, 2 + (scelto || "testo").length);
      else if (cosa === "c") inserisci(ta, `*${scelto || "testo"}*`, 1, 1 + (scelto || "testo").length);
      else if (cosa === "link") { const t = scelto || "testo del link"; inserisci(ta, `[${t}](https://)`, t.length + 3, t.length + 11); }
      else if (cosa === "elenco") inserisci(ta, (s && ta.value[s - 1] !== "\n" ? "\n" : "") + (scelto || "primo punto").split("\n").map(r => "- " + r.replace(/^- /, "")).join("\n"));
      else if (cosa === "nome" && valore) inserisci(ta, valore);
    }
    // immagini: galleria + caricamento
    function scegliImmagine(fatto) {
      const f = dialogo(`<div class="barra"><h2 style="flex:1">Scegli un’immagine</h2><button class="b s" data-chiudi aria-label="Chiudi">✕</button></div>
        <label class="c">Carica dal tuo computer o dal telefono (PNG, JPG o GIF, fino a 8 MB)<input type="file" id="cp_file" accept="image/png,image/jpeg,image/gif"></label>
        <p class="cp-aiuto">La rimpiccioliamo noi a 1200 punti di lato. Sta su questa piattaforma, a un indirizzo che non si indovina.</p><span class="err" id="cp_ie" role="alert"></span>
        <div id="cp_gal"></div>`, {largo: true});
      const gal = () => { $("#cp_gal", f).innerHTML = ED.immagini.length ? `<p class="mut" style="margin:14px 0 0;font-size:13px">Già caricate</p><div class="cp-gal">${ED.immagini.map(x => `<button type="button" data-n="${esc(x.nome)}" title="${x.larghezza}×${x.altezza}"><img src="/campagne/img/${esc(x.nome)}" alt="Immagine ${x.larghezza} per ${x.altezza}" loading="lazy"></button>`).join("")}</div>` : `<p class="mut" style="margin:14px 0 0">Ancora nessuna immagine caricata.</p>`;
        $$("[data-n]", f).forEach(b => b.onclick = () => { chiudi(); fatto(b.dataset.n); }); };
      gal();
      $("#cp_file", f).onchange = async () => {
        const file = $("#cp_file", f).files[0]; if (!file) return;
        const fd = new FormData(); fd.append("file", file); $("#cp_ie", f).textContent = "Carico…";
        const r = await api("/api/campagne/immagini", {body: fd});
        if (r.errore) { $("#cp_ie", f).textContent = r.errore; return; }
        ED.immagini = r.immagini; chiudi(); fatto(r.immagine.nome);
      };
    }
    function legaBlocchi(p) {
      const lista = $("#cp_bl", p);
      const dove = e => { const bl = e.target.closest(".cp-bl"), v = e.target.closest("[data-v]"); return {i: bl ? +bl.dataset.i : -1, v: v ? +v.dataset.v : -1, bl}; };
      lista.addEventListener("input", e => {
        const c = e.target.dataset.c; if (!c) return; const {i, v, bl} = dove(e); if (i < 0) return;
        const b = B()[i], val = e.target.type === "range" ? +e.target.value : e.target.value;
        if (v >= 0) b.voci[v][c] = val; else b[c] = val;
        if (e.target.type === "range") e.target.parentNode.querySelector("output").textContent = val;
        $("[data-ria]", bl).textContent = riassunto(b) || " "; toccato(e.target.tagName === "SELECT" || e.target.type === "date" || e.target.type === "time");
      });
      lista.addEventListener("change", e => { if (e.target.dataset.rt === "nome") { const ta = e.target.closest(".tutta").querySelector("textarea"); ricco(ta, "nome", e.target.value); e.target.value = ""; } else if (e.target.dataset.c) fissa(); });
      lista.addEventListener("click", async e => {
        const t = e.target.closest("button"); if (!t) return; const {i, v} = dove(e), bb = B(), b = bb[i];
        if (t.dataset.apri !== undefined) return apri(+t.dataset.apri);
        if (t.dataset.rt) return ricco(t.closest(".tutta").querySelector("textarea"), t.dataset.rt);
        if (t.dataset.az === "su") return sposta(i, i - 1);
        if (t.dataset.az === "giu") return sposta(i, i + 1);
        if (t.dataset.az === "doppio") { if (bb.length >= 60) return avviso("Una mail può avere al massimo 60 blocchi.", "rosso"); bb.splice(i + 1, 0, copia(b)); aperto = i + 1; toccato(true); return disegna(); }
        if (t.dataset.az === "via") { bb.splice(i, 1); aperto = -1; toccato(true); disegna(); return avviso("Blocco eliminato: con «Annulla» torna indietro."); }
        if (t.dataset.img) return scegliImmagine(n => { b[t.dataset.img] = n; toccato(true); disegna(); });
        if (t.dataset.imgVia) { b[t.dataset.imgVia] = ""; toccato(true); return disegna(); }
        if (t.dataset.vn) { b[t.dataset.vn].push({titolo: "", testo: ""}); toccato(true); return disegna(); }
        if (t.dataset.vx !== undefined) { b.voci.splice(v, 1); toccato(true); return disegna(); }
        if (t.dataset.vm) { const a = v + +t.dataset.vm; if (a < 0 || a >= b.voci.length) return; [b.voci[v], b.voci[a]] = [b.voci[a], b.voci[v]]; toccato(true); return disegna(); }
      });
      // trascinamento (col mouse); sul telefono ci sono le frecce
      let da = null, a = null;
      const pulisci = () => $$(".cp-bl", lista).forEach(x => x.classList.remove("su", "giu"));
      lista.addEventListener("dragstart", e => { const h = e.target.closest ? e.target.closest(".cp-bt") : null; if (!h) return; da = +h.parentNode.dataset.i; e.dataTransfer.effectAllowed = "move"; e.dataTransfer.setData("text/plain", String(da)); h.parentNode.classList.add("via"); });
      lista.addEventListener("dragover", e => { if (da === null) return; const bl = e.target.closest(".cp-bl"); if (!bl) return; e.preventDefault(); const r = bl.getBoundingClientRect(), sotto = e.clientY > r.top + r.height / 2; pulisci(); bl.classList.add(sotto ? "giu" : "su"); a = +bl.dataset.i + (sotto ? 1 : 0); });
      lista.addEventListener("drop", e => { if (da === null || a === null) return; e.preventDefault(); const x = da, y = a > da ? a - 1 : a; da = a = null; sposta(x, y); });
      lista.addEventListener("dragend", () => { da = a = null; pulisci(); $$(".cp-bl.via", lista).forEach(x => x.classList.remove("via")); });
      $("#cp_piu", p).onclick = () => { paletta = !paletta; disegna(); if (paletta) $("#cp_pal").scrollIntoView({block: "nearest", behavior: "smooth"}); };
      $$("[data-nuovo]", p).forEach(b => b.onclick = () => { if (B().length >= 60) return avviso("Una mail può avere al massimo 60 blocchi.", "rosso"); const i = aperto >= 0 ? aperto + 1 : (B().length && B()[B().length - 1].tipo === "piede" ? B().length - 1 : B().length); B().splice(i, 0, copia(TIPO(b.dataset.nuovo).nuovo)); aperto = i; paletta = false; toccato(true); disegna(); const e = $(`.cp-bl[data-i="${i}"]`); if (e) e.scrollIntoView({block: "nearest", behavior: "smooth"}); });
      $("#cp_cm", p).onclick = () => { const f = dialogo(`<div class="barra"><h2 style="flex:1">Cambia modello</h2><button class="b s" data-chiudi aria-label="Chiudi">✕</button></div><p class="sotto" style="margin-bottom:12px">I blocchi di adesso vengono sostituiti da quelli del modello. Se ci ripensi, c’è «Annulla».</p><div id="cp_cmm"></div>`, {largo: true});
        modelli($("#cp_cmm", f), ED, doc => { chiudi(); C.documento = doc; aperto = -1; toccato(true); disegna(); }, true); };
    }

    // ---- scheda «Stile»
    function stileHtml() {
      const s = D().stile;
      return `<div class="card cp-sez"><h2>Lo stile di tutta la mail</h2><p class="sotto">Vale per ogni blocco. I colori di partenza sono quelli della piattaforma.</p>
        <div class="campi"><label>Colore principale<input type="color" data-st="principale" value="${esc(s.principale || ED.colori.principale)}" style="height:40px;padding:2px"></label>
          <label>Colore d’accento<input type="color" data-st="accento" value="${esc(s.accento || ED.colori.accento)}" style="height:40px;padding:2px"></label>
          <label>Carattere<select data-st="carattere">${opzioni(ED.caratteri, s.carattere)}</select></label>
          <label>Angoli<select data-st="angoli">${opzioni(ED.angoli, s.angoli)}</select></label>
          <label>Sfondo intorno alla mail<select data-st="sfondo">${opzioni(ED.sfondi, s.sfondo)}</select></label></div>
        <div class="barra" style="margin:12px 0 0"><button class="b s" id="cp_stp" ${s.principale || s.accento ? "" : "disabled"}>Torna ai colori della piattaforma</button></div>
        <p class="cp-aiuto">La mail è larga 600 punti e sul telefono si stringe da sola. Lo sfondo resta sempre chiaro: così si legge bene ovunque.</p></div>
        <div class="card cp-sez"><h2>Salva come mio modello</h2><p class="sotto">Tieni da parte questa mail (blocchi e stile) per ripartire da qui la prossima volta.</p>
          <div class="barra" style="margin:0"><input type="text" id="cp_mn" maxlength="60" placeholder="Per esempio: Avviso di sciopero" aria-label="Nome del modello" style="flex:1;min-width:150px"><button class="b" id="cp_ms">Salva come mio modello</button></div></div>`;
    }
    function legaStile(p) {
      $$("[data-st]", p).forEach(e => e.oninput = () => { D().stile[e.dataset.st] = e.value; $("#cp_stp").disabled = false; toccato(e.type !== "color"); });
      $$("[data-st]", p).forEach(e => e.onchange = fissa);
      $("#cp_stp", p).onclick = () => { D().stile.principale = ""; D().stile.accento = ""; toccato(true); disegna(); };
      $("#cp_ms", p).onclick = async () => { const r = await api("/api/campagne/modelli", {json: {nome: $("#cp_mn").value, documento: C.documento}}); if (r.errore) return avviso(r.errore, "rosso"); ED.modelli = r.modelli; $("#cp_mn").value = ""; avviso(r.aggiornato ? "Modello aggiornato" : "Modello salvato: lo ritrovi fra i modelli"); };
    }

    // ---- scheda «A chi e da dove»
    function invioHtml() {
      const sf = C.canale === "sendfox", filtri = !sf || C.sf_pubblico === "filtri";
      return `<div class="card cp-sez"><h2>Da dove parte</h2>
          <div class="cp-seg" role="radiogroup" aria-label="Canale">${R.canali.map(([k, t]) => `<label><input type="radio" name="cp_can" value="${k}" ${C.canale === k ? "checked" : ""}>${esc(t)}</label>`).join("")}</div>
          <p class="cp-aiuto">${sf ? "SendFox manda la mail, conta aperture e clic e mette in fondo il suo link per disiscriversi. Chi si è disiscritto qui viene disiscritto anche là, prima di ogni invio." : "Parte dalla casella della sede, a piccoli gruppi. Ognuno trova in fondo il suo link per disiscriversi. Non contiamo aperture né clic."}</p>
          ${sf ? (R.sendfox.pronto ? "" : SENZA_SF) : (R.posta.pronta ? "" : SENZA_POSTA)}</div>
        <div class="card cp-sez"><h2>A chi</h2>
          ${sf ? `<div class="cp-seg" role="radiogroup" aria-label="Come scegli i destinatari" style="margin-bottom:12px"><label><input type="radio" name="cp_pub" value="liste" ${filtri ? "" : "checked"}>Liste di SendFox</label><label><input type="radio" name="cp_pub" value="filtri" ${filtri ? "checked" : ""}>Persone scelte qui, con i filtri</label></div>` : ""}
          ${filtri ? `${sf ? `<p class="cp-aiuto" style="margin:0 0 12px">Prima dell’invio copiamo queste persone in una lista di SendFox fatta apposta per questa campagna.</p>` : ""}
            ${R.segmenti.length ? `<div class="barra"><select id="cp_seg" aria-label="Parti da un segmento salvato"><option value="">Parti da un segmento salvato…</option>${R.segmenti.map(s => `<option value="${s.id}">${esc(s.nome)}</option>`).join("")}</select></div>` : ""}
            <div id="cp_pub"></div>
            <div class="barra" style="margin:12px 0 0"><input type="text" id="cp_segn" maxlength="60" placeholder="Nome per salvare questi filtri" aria-label="Nome del segmento da salvare" style="flex:1;min-width:150px"><button class="b" id="cp_segs">Salva come segmento</button></div>`
            : `<div id="cp_sfl"><p class="mut">Leggo le liste da SendFox…</p></div>`}</div>
        ${sf ? `<div class="card cp-sez"><h2>Chi risulta come mittente</h2><p class="sotto">Se lasci vuoto, vale quello che hai impostato su SendFox.</p>
          <div class="campi"><label>Nome del mittente<input type="text" data-k="sf_mittente_nome" maxlength="100" value="${esc(C.sf_mittente_nome)}" placeholder="${esc(R.sede || "")}"></label>
            <label>Mail del mittente<input type="email" data-k="sf_mittente_email" maxlength="120" value="${esc(C.sf_mittente_email)}" placeholder="quella di SendFox"></label>
            <label>Le risposte arrivano a<input type="email" data-k="sf_rispondi" maxlength="120" value="${esc(C.sf_rispondi)}" placeholder="la stessa del mittente"></label></div></div>`
          : `<div class="card cp-sez"><h2>Con che ritmo parte</h2><p class="sotto">Le caselle di posta hanno un tetto di mail all’ora: meglio pochi alla volta. Se non sai il limite della tua, lascia così.</p>
          <div class="campi"><label>Mail per gruppo<input type="number" min="1" max="100" data-k="lotto" value="${esc(C.lotto)}"></label><label>Secondi di pausa fra un gruppo e l’altro<input type="number" min="5" max="3600" data-k="pausa" value="${esc(C.pausa)}"></label></div></div>`}`;
    }
    async function listeSF(fresco) {
      const el = $("#cp_sfl"); if (!el) return;
      if (!R.sendfox.pronto) { el.innerHTML = `<p class="mut">Quando SendFox sarà collegato, qui compaiono le sue liste.</p>`; return; }
      if (!SF || fresco) SF = await api("/api/campagne/sendfox" + (fresco ? "?aggiorna=1" : ""));
      if (!$("#cp_sfl")) return;
      if (SF.errore) { el.innerHTML = `<div class="avviso rosso" role="alert">${esc(SF.errore)}</div><button class="b s" id="cp_sfr">Riprova</button>`; $("#cp_sfr").onclick = () => listeSF(true); return; }
      const ll = SF.liste.map(x => [x.id, x.nome + (x.iscritti === null || x.iscritti === undefined ? "" : ` (${x.iscritti})`)]), tt = SF.etichette.map(x => [x.id, x.nome + (x.contatti === null || x.contatti === undefined ? "" : ` (${x.contatti})`)]);
      el.innerHTML = `<fieldset class="cp-fs"><legend>Manda a queste liste</legend>${ll.length ? chips("sf_liste", ll, C.sf_liste) : `<small class="mut">Su SendFox non c’è ancora nessuna lista: creane una là, oppure scegli le persone qui con i filtri.</small>`}</fieldset>
        ${tt.length ? `<fieldset class="cp-fs"><legend>E a chi ha queste etichette di SendFox</legend>${chips("sf_etichette", tt, C.sf_etichette)}</fieldset>
          <fieldset class="cp-fs"><legend>In ogni caso, lascia fuori chi ha queste etichette</legend>${chips("sf_escludi", tt, C.sf_escludi, true)}</fieldset>` : SF.senza_etichette ? `<p class="cp-aiuto">Non riesco a leggere le etichette di SendFox: puoi comunque mandare alle liste.</p>` : ""}
        ${ll.length > 1 ? `<fieldset class="cp-fs"><legend>Lascia fuori chi sta in queste liste</legend>${chips("sf_escludi_liste", ll, C.sf_escludi_liste, true)}</fieldset>` : ""}
        <div class="barra" style="margin:0"><button class="b s" id="cp_sfr">Rileggi da SendFox</button><span class="mut" style="font-size:13px">${SF.account && SF.account.email ? "Account: " + esc(SF.account.email) : ""}</span></div>
        <p class="cp-aiuto">Chi sta in più liste la riceve una volta sola. ${RESPONSABILE}</p>`;
      $$("[data-g]", el).forEach(i => i.onchange = () => { const g = i.dataset.g, v = +i.value; C[g] = i.checked ? [...C[g], v] : C[g].filter(x => x !== v); sporco = true; });
      $("#cp_sfr").onclick = () => listeSF(true);
    }
    function legaInvio(p) {
      legaInt(p);
      $$("[name=cp_can]", p).forEach(e => e.onchange = () => { C.canale = e.value; sporco = true; disegna(); anteprima(); });
      $$("[name=cp_pub]", p).forEach(e => e.onchange = () => { C.sf_pubblico = e.value; sporco = true; disegna(); });
      $$("[data-k]", p).forEach(e => e.oninput = () => { C[e.dataset.k] = e.value; sporco = true; });
      if ($("#cp_pub", p)) {
        const ridisegna = () => pubblico($("#cp_pub"), F, R, () => { sporco = true; });
        ridisegna();
        if ($("#cp_seg")) $("#cp_seg").onchange = () => { const s = R.segmenti.find(x => x.id === +$("#cp_seg").value); if (!s) return; Object.assign(F, copia(s.filtri)); sporco = true; ridisegna(); };
        $("#cp_segs").onclick = async () => { const r = await api("/api/campagne/segmenti", {json: {nome: $("#cp_segn").value, filtri: F}}); if (r.errore) return avviso(r.errore, "rosso"); R.segmenti = r.segmenti; $("#cp_segn").value = ""; avviso(r.aggiornato ? "Segmento aggiornato" : "Segmento salvato"); };
      } else listeSF(false);
    }

    function disegna() {
      const p = $("#cp_p"); if (!p) return;
      $$("[data-sch]", m).forEach(b => { const on = b.dataset.sch === scheda; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); });
      $("#cp_ed").classList.toggle("vedi", scheda === "anteprima");
      if (scheda === "stile") { p.innerHTML = stileHtml(); legaStile(p); }
      else if (scheda === "invio") { p.innerHTML = invioHtml(); legaInvio(p); }
      else { p.innerHTML = blocchi(); legaBlocchi(p); }
    }
    $$("[data-sch]", m).forEach(b => b.onclick = () => { scheda = b.dataset.sch; disegna(); if (scheda === "anteprima") { misura(); anteprima(); } });
    $$(".cp-sx>.card [data-k]", m).forEach(e => e.oninput = () => { C[e.dataset.k] = e.value; sporco = true; anteprima(); });
    $("[data-per=oggetto]", m).onchange = e => { if (e.target.value) inserisci($("[data-k=oggetto]", m), e.target.value); e.target.value = ""; };
    // «Computer»: la mail è disegnata a 660 punti e rimpicciolita quanto serve, così si vede com'è su uno schermo largo anche in una colonna stretta
    let tel = window.innerWidth < 700;
    function misura() { const v = $("#cp_vista"), fr = $("#cp_fr"); if (!v || !fr) return window.removeEventListener("resize", misura); const w = v.clientWidth; if (!w) return; const s = tel ? 1 : Math.min(1, w / 660);
      fr.style.width = s < 1 ? "660px" : "100%"; fr.style.height = (v.clientHeight / s) + "px"; fr.style.transform = s < 1 ? `scale(${s})` : ""; }
    function dispositivo(t) { tel = t; $("#cp_busta").classList.toggle("tel", tel); $$("[data-dis]", m).forEach(x => { const on = (x.dataset.dis === "1") === tel; x.classList.toggle("on", on); x.setAttribute("aria-pressed", on); }); misura(); setTimeout(misura, 260); }
    $$("[data-dis]", m).forEach(b => b.onclick = () => dispositivo(b.dataset.dis === "1"));
    window.addEventListener("resize", misura); dispositivo(tel);
    $("#cp_ind").onclick = async () => { if (!sporco || await conferma("Ci sono modifiche non salvate: uscire lo stesso?", "Esci senza salvare")) App.vai("campagne"); };

    async function salva() {
      $("#cp_err").textContent = ""; fissa();
      const r = await api(id ? "/api/campagne/" + id : "/api/campagne", {json: leggi()});
      if (r.errore) { $("#cp_err").textContent = r.errore; return false; }
      if (!id) { id = r.campagna.id; C.id = id; history.replaceState(null, "", "#campagne/" + id); }
      sporco = false; return true;
    }
    $("#cp_salva").onclick = async () => { if (await salva()) avviso("Bozza salvata"); };

    // ---- prova: solo agli indirizzi scritti qui
    function prova() {
      const sf = C.canale === "sendfox", max = sf ? 30 : 5;
      if (sf ? !R.sendfox.pronto : !R.posta.pronta) { $("#cp_err").textContent = sf ? "SendFox non è ancora collegato: la prova non può partire. Lo si collega in «Integrazioni»." : "La posta della sede non è collegata: la prova non può partire. La si imposta in «Integrazioni»."; return; }
      const f = dialogo(`<div class="barra"><h2 style="flex:1">Manda una prova</h2><button class="b s" data-chiudi aria-label="Chiudi">✕</button></div>
        <p class="sotto" style="margin-bottom:10px">La prova arriva <b>solo</b> agli indirizzi che scrivi qui (al massimo ${max}), ${sf ? "mandata da SendFox così com’è adesso. I destinatari della campagna non vengono toccati." : "dalla casella della sede, con «[PROVA]» nell’oggetto."}</p>
        <label class="c">Indirizzi, separati da virgola o a capo<textarea id="cp_pe" rows="3">${esc(R.io_mail || "")}</textarea></label>
        ${sf ? `<p class="cp-aiuto">SendFox concede 30 prove al giorno. Con il suo piano gratuito la prova arriva solo alla mail dell’account.</p>` : ""}
        <div class="barra" style="margin:14px 0 0;justify-content:flex-end"><span class="err" id="cp_pr" role="alert" style="flex:1"></span><button class="b" data-chiudi>Chiudi</button><button class="b p" id="cp_pm">Manda la prova</button></div>`);
      $("#cp_pm", f).onclick = async () => {
        const b = $("#cp_pm", f), emails = $("#cp_pe", f).value; b.disabled = true; $("#cp_pr", f).className = "mut"; $("#cp_pr", f).textContent = "Mando…";
        let r;
        if (sf) { if (!await salva()) { chiudi(); return; } r = await api(`/api/campagne/${id}/sf/prova`, {json: {emails}}); }
        else r = await api("/api/campagne/prova", {json: {...leggi(), emails}});
        b.disabled = false; $("#cp_pr", f).className = "err";
        if (r.errore) { $("#cp_pr", f).textContent = errSF(r); return; }
        chiudi(); avviso(r.testo);
      };
    }
    $("#cp_prova").onclick = prova;

    // ---- invio dalla posta della sede: riepilogo e conferma
    async function preparaPosta() {
      const r = await api(`/api/campagne/${id}/avvia`, {json: {}});
      if (r.errore) { $("#cp_err").textContent = r.errore; return; }
      const p = r.riepilogo, puo = p.posta_pronta && p.conta > 0;
      const passo1 = () => {
        const f = dialogo(`<div class="barra"><h2 style="flex:1">Controlla prima di mandare</h2><button class="b s" data-chiudi aria-label="Chiudi">✕</button></div>
          ${p.posta_pronta ? "" : SENZA_POSTA}
          ${p.conta ? "" : `<div class="avviso rosso" role="alert">Con questi filtri non c’è nessuno a cui scrivere.</div>`}
          ${p.avvisi.length ? `<div class="avviso" role="status"><b>Da sistemare, se serve:</b><ul class="cp-avv">${p.avvisi.map(a => `<li>${esc(a)}</li>`).join("")}</ul></div>` : ""}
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
    }

    // ---- invio da SendFox: preparazione a passi, riepilogo, conferma
    async function preparaSF() {
      if (!R.sendfox.pronto) { $("#cp_err").textContent = "SendFox non è ancora collegato: lo collega un amministratore in «Integrazioni». Oppure cambia «Da dove parte» in «Posta della sede»."; return; }
      let vivo = true;
      const f = dialogo(`<h2>Preparo la campagna su SendFox</h2><p id="cp_pt" style="margin:10px 0" aria-live="polite">Salvo la bozza su SendFox…</p>
        <div class="prog"><i id="cp_pb" style="width:15%"></i></div><p class="cp-aiuto">Non parte ancora niente: alla fine vedi il riepilogo e decidi tu.</p>
        <div class="barra" style="margin:16px 0 0;justify-content:flex-end"><span class="err" id="cp_pe2" role="alert" style="flex:1"></span><button class="b" id="cp_pa">Annulla</button></div>`);
      $("#cp_pa", f).onclick = () => { vivo = false; chiudi(); };
      let r;
      for (let giro = 0; vivo && giro < 400; giro++) {
        r = await api(`/api/campagne/${id}/sf/prepara`, {method: "POST"});
        if (!vivo) return;
        if (r.errore) { $("#cp_pt", f).textContent = "Non sono riuscito a prepararla."; $("#cp_pe2", f).textContent = errSF(r); $("#cp_pa", f).textContent = "Chiudi"; return; }
        if (!r.ancora) break;
        $("#cp_pt", f).textContent = r.testo || "Un momento…";
        $("#cp_pb", f).style.width = (r.totale ? Math.max(15, Math.round(100 * r.fatti / r.totale)) : 30) + "%";
        await aspetta(Math.min(60, r.attendi || 1) * 1000);
      }
      if (!vivo || !r || r.ancora) return;
      riepilogoSF(r.riepilogo);
    }
    function riepilogoSF(p) {
      const nomi = v => v.map(x => `${esc(x.nome)}${x.conta === null || x.conta === undefined ? "" : ` <small class="mut">(${x.conta})</small>`}`).join(", ");
      let quando = "";
      const passo1 = () => {
        const f = dialogo(`<div class="barra"><h2 style="flex:1">Controlla prima di mandare</h2><button class="b s" data-chiudi aria-label="Chiudi">✕</button></div>
          ${p.avvisi.length ? `<div class="avviso" role="status"><b>Da sistemare, se serve:</b><ul class="cp-avv">${p.avvisi.map(a => `<li>${esc(a)}</li>`).join("")}</ul></div>` : ""}
          <dl class="cp-dl"><dt>Oggetto</dt><dd><b>${esc(p.oggetto)}</b>${p.preintestazione ? `<br><small class="mut">${esc(p.preintestazione)}</small>` : ""}</dd>
            <dt>Mittente</dt><dd><b>${esc(p.mittente_nome || "")}</b> ${p.mittente_email ? "&lt;" + esc(p.mittente_email) + "&gt;" : `<small class="mut">la mail impostata su SendFox</small>`}${p.rispondi ? `<br><small class="mut">risposte a ${esc(p.rispondi)}</small>` : ""}</dd>
            <dt>A chi</dt><dd>${p.liste.length || p.etichette.length ? [p.liste.length ? "Liste: " + nomi(p.liste) : "", p.etichette.length ? "Etichette: " + nomi(p.etichette) : ""].filter(Boolean).join("<br>") : `<span class="err">Nessuna lista scelta</span>`}
              ${p.escludi.length || p.escludi_liste.length ? `<br><small class="mut">Lasciati fuori: ${nomi([...p.escludi_liste, ...p.escludi])}</small>` : ""}</dd>
            <dt>Quante persone</dt><dd>${p.conta === null || p.conta === undefined ? `<small class="mut">SendFox non dice il numero prima dell’invio</small>` : `<b id="cp_cn">${p.conta}</b>`}${p.conta_nota ? `<br><small class="mut">${esc(p.conta_nota)}</small>` : ""}</dd>
            <dt>Peso</dt><dd>${Math.max(1, Math.round(p.peso / 1024))} KB</dd></dl>
          <fieldset class="cp-fs" style="margin-top:14px"><legend>Quando</legend><div class="cp-seg"><label><input type="radio" name="cp_q" value="" checked>Manda subito</label><label><input type="radio" name="cp_q" value="1">Programma giorno e ora</label></div>
            <label class="c" id="cp_ql" hidden style="margin-top:8px">Giorno e ora dell’invio<input type="datetime-local" id="cp_qd"></label></fieldset>
          <p class="cp-aiuto">In fondo alla mail c’è il link di SendFox per disiscriversi. ${RESPONSABILE}</p>
          <div class="barra" style="margin:16px 0 0;justify-content:flex-end"><span class="err" id="cp_e1" role="alert" style="flex:1"></span><button class="b" data-chiudi>Annulla</button><button class="b p" id="cp_p2" ${p.puo_partire ? "" : "disabled"}>Continua</button></div>`);
        $$("[name=cp_q]", f).forEach(e => e.onchange = () => { $("#cp_ql", f).hidden = !e.value || !e.checked; });
        $("#cp_p2", f).onclick = () => { quando = $("[name=cp_q]:checked", f).value ? $("#cp_qd", f).value : ""; if ($("[name=cp_q]:checked", f).value && !quando) { $("#cp_e1", f).textContent = "Scegli giorno e ora dell’invio."; return; } passo2(); };
      };
      const passo2 = () => {
        const a = [...p.liste, ...p.etichette].map(x => x.nome).join(", ");
        const f = dialogo(`<h2>${quando ? "Programmare l’invio?" : "Mandare davvero?"}</h2>
          <p style="margin:10px 0">Stai per ${quando ? "programmare" : "mandare"} «<b>${esc(p.oggetto)}</b>» con SendFox a: <b>${esc(a)}</b>${p.conta ? ` (${piu(p.conta, "persona", "persone")}${p.conta_nota ? " al massimo" : ""})` : ""}${quando ? `, per il <b>${esc(dataOra(quando))}</b>` : ""}.</p>
          <p class="mut" style="margin:0">${quando ? "Fino a quel momento puoi annullare l’invio da qui." : "Una mail partita non si richiama, e da SendFox l’invio non si può fermare a metà."}</p>
          <label class="cp-spunta"><input type="checkbox" id="cp_ok"> <span>Ho riletto il testo e controllato a chi va</span></label>
          <div class="barra" style="margin:16px 0 0;justify-content:flex-end"><span class="err" id="cp_e2" role="alert" style="flex:1"></span><button class="b" id="cp_ind2">Indietro</button><button class="b p" id="cp_manda" disabled>${quando ? "Programma l’invio" : "Manda adesso"}</button></div>`);
        $("#cp_ok", f).onchange = () => { $("#cp_manda", f).disabled = !$("#cp_ok", f).checked; };
        $("#cp_ind2", f).onclick = passo1;
        $("#cp_manda", f).onclick = async () => {
          $("#cp_manda", f).disabled = true;
          const x = await api(`/api/campagne/${id}/sf/invia`, {json: {conferma: true, impronta: p.impronta, quando}});
          if (x.errore && !(x.campagna && x.campagna.stato !== "bozza")) { $("#cp_e2", f).textContent = errSF(x); return; }
          chiudi(); avviso(x.errore ? x.errore : quando ? "Invio programmato" : "Affidata a SendFox: sta partendo", x.errore ? "rosso" : ""); sporco = false; App.vai("campagne", id);
        };
      };
      passo1();
    }
    $("#cp_vai").onclick = async () => { if (!await salva()) return; return C.canale === "sendfox" ? preparaSF() : preparaPosta(); };

    disegna(); bottoniStoria(); anteprima();
  }

  // Una campagna nuova: prima si sceglie da che cosa partire.
  function nuova(m, R, ED, C) {
    m.innerHTML = `<div class="barra" style="margin-bottom:6px"><button class="b s" id="cp_ind">← Tutte le campagne</button></div>
      <h1>Nuova campagna</h1><p class="sotto">Da che cosa parti? Ogni modello è una mail già impaginata, con i testi da riscrivere: dopo puoi cambiare tutto.</p><div id="cp_nm"></div>`;
    $("#cp_ind").onclick = () => App.vai("campagne");
    modelli($("#cp_nm"), ED, doc => { C.documento = doc; bozza(m, R, C, ED); window.scrollTo(0, 0); }, true);
  }

  // ------------------------------------------------------------------ rapporto di una campagna partita dalla posta della sede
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
      const c = x.campagna, n = c.conti, tutti = Object.values(n).reduce((a, b) => a + b, 0), chiusi = tutti - n["in coda"] - n["in invio"], pc = tutti ? Math.round(chiusi * 100 / tutti) : 0;
      $("#cp_pill").innerHTML = pill(c.stato_nome, TONO[c.stato]);
      $("#cp_rap").innerHTML = `${c.nota ? `<div class="avviso ${c.stato === "fermata" ? "rosso" : ""}" role="status">${esc(c.nota)}</div>` : ""}
        ${x.posta.pronta || !["in corso", "in pausa"].includes(c.stato) ? "" : SENZA_POSTA}
        <div class="card"><div class="barra" style="margin-bottom:8px"><b style="flex:1" id="cp_avanti">${chiusi} di ${tutti}</b><span class="mut">${c.stato === "in corso" ? (c.prossimo ? "prossimo gruppo alle " + esc(c.prossimo.slice(11, 19)) : "sta mandando…") : c.stato === "finita" ? "finita il " + dataOra(c.finita) : ""}</span></div>
          <div class="prog cp-pr" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pc}" aria-label="Avanzamento dell’invio"><i style="width:${pc}%"></i></div>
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

  // ------------------------------------------------------------------ rapporto di una campagna affidata a SendFox
  async function rapportoSF(m, d) {
    const id = d.campagna.id;
    m.innerHTML = `<div class="barra" style="margin-bottom:6px"><button class="b s" id="cp_ind">← Tutte le campagne</button><span class="spazio"></span><span id="cp_pill"></span><button class="b s" id="cp_dup">Duplica</button></div>
      <h1 style="overflow-wrap:anywhere">${esc(d.campagna.oggetto)}</h1><p class="sotto" id="cp_sot"></p><div id="cp_rap" data-id="${id}"></div>
      <div class="card" style="margin-top:14px"><h2>Com’era la mail</h2><div class="cp-busta" style="margin-top:10px;max-width:640px"><iframe id="cp_fr" title="La mail mandata" sandbox=""></iframe></div></div>`;
    $("#cp_ind").onclick = () => App.vai("campagne");
    $("#cp_dup").onclick = async () => { const r = await api(`/api/campagne/${id}/duplica`, {method: "POST"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Copia creata, in bozza"); App.vai("campagne", r.id); };
    api("/api/campagne/anteprima", {json: {oggetto: d.campagna.oggetto, preintestazione: d.campagna.preintestazione, documento: d.campagna.documento, canale: "sendfox"}}).then(r => { if (r.html && $("#cp_fr")) $("#cp_fr").srcdoc = r.html; });
    function disegna(c) {
      const n = c.sf_numeri || {}, p = c.sf_riepilogo || {}, a = [...(p.liste || []), ...(p.etichette || [])].map(x => x.nome).join(", ");
      $("#cp_pill").innerHTML = pill(c.stato_nome, TONO[c.stato]);
      $("#cp_sot").textContent = `Affidata a SendFox il ${dataOra(c.avviata)}${c.avviata_da ? " da " + c.avviata_da : ""}${a ? " · a: " + a : ""}${c.mittente ? " · mittente " + c.mittente : ""}`;
      const bottoni = `<div class="barra" style="margin:14px 0 0"><button class="b ${c.stato === "finita" ? "" : "p"}" data-sf="aggiorna">${c.stato === "incerta" ? "Controlla su SendFox" : "Aggiorna"}</button>
        ${c.stato === "programmata" ? `<button class="b r" data-sf="annulla">Annulla l’invio programmato</button>` : ""}${c.stato === "incerta" ? `<button class="b" data-sf="bozza">Riporta in bozza</button>` : ""}
        <span class="${"err"}" id="cp_ce" role="alert" style="flex:1"></span>${c.sf_letto ? `<small class="mut">Letto da SendFox il ${dataOra(c.sf_letto)}</small>` : ""}</div>`;
      let corpo;
      if (c.stato === "finita") corpo = `<div class="kpi" style="margin:0"><div class="k bene"><span>Inviate</span><b>${n.inviate ?? "—"}</b></div>
          <div class="k"><span>Aperte</span><b>${n.aperte ?? "—"}</b><small class="mut">persone${pct(n.aperte, n.inviate)}</small></div>
          <div class="k"><span>Cliccate</span><b>${n.cliccate ?? "—"}</b><small class="mut">persone${pct(n.cliccate, n.inviate)}</small></div>
          <div class="k"><span>Disiscritti</span><b>${n.disiscritti ?? "—"}</b></div>
          <div class="k ${n.rimbalzi ? "attenzione" : ""}"><span>Rimbalzi</span><b>${n.rimbalzi ?? "—"}</b><small class="mut">indirizzi che non esistono più</small></div>
          <div class="k ${n.spam ? "attenzione" : ""}"><span>Segnalate come spam</span><b>${n.spam ?? "—"}</b></div></div>
        <p class="cp-aiuto">I numeri li conta SendFox, e crescono per qualche giorno: premi «Aggiorna» per rileggerli. Chi si disiscrive là smette di ricevere mail anche da qui.</p>`;
      else if (c.stato === "programmata") corpo = `<p style="margin:0"><b>Partirà il ${esc(dataOra(c.programmata))}.</b> Fino ad allora puoi annullare l’invio: la campagna torna in bozza.</p>`;
      else if (c.stato === "incerta") corpo = `<p style="margin:0"><b>Non so se è partita.</b> Per sicurezza non la rimando da sola: controlla che cosa risulta a SendFox.</p>`;
      else corpo = `<p style="margin:0"><b>SendFox la sta mandando.</b> Di solito bastano pochi minuti: premi «Aggiorna» per vedere i numeri.</p>`;
      $("#cp_rap").innerHTML = `${c.nota ? `<div class="avviso ${c.stato === "incerta" ? "rosso" : ""}" role="status">${esc(c.nota)}</div>` : ""}<div class="card">${corpo}${bottoni}</div>
        ${c.stato === "finita" ? `<div class="card" style="margin-top:14px"><h2>I link più cliccati</h2>${(n.link || []).length ? `<div class="tw" style="margin-top:8px"><table class="cp-t cp-link"><thead><tr><th scope="col">Link</th><th scope="col">Clic</th></tr></thead><tbody>${n.link.map(x => `<tr><td>${esc(x.url)}</td><td class="q"><b>${x.volte}</b></td></tr>`).join("")}</tbody></table></div>` : vuoto("Ancora nessun clic", "Quando qualcuno preme un link della mail, compare qui.")}</div>` : ""}`;
      $$("[data-sf]", m).forEach(b => b.onclick = async () => {
        const cmd = b.dataset.sf;
        if (cmd === "annulla" && !await conferma("Annullare l’invio programmato? La campagna torna in bozza e non parte.", "Annulla l’invio")) return;
        b.disabled = true; $("#cp_ce").className = "mut"; $("#cp_ce").textContent = "Chiedo a SendFox…";
        const r = await api(`/api/campagne/${id}/sf/${cmd}`, {method: "POST"});
        if (!$("#cp_rap") || $("#cp_rap").dataset.id !== String(id)) return;
        if (r.campagna && r.campagna.stato === "bozza") { avviso(r.testo || "Tornata in bozza"); return App.vai("campagne", id); }
        if (r.campagna) disegna(r.campagna);
        const e = $("#cp_ce"); e.className = r.errore ? "err" : "mut"; e.textContent = r.errore ? errSF(r) : (r.testo || ""); b.disabled = false;
      });
    }
    disegna(d.campagna);
  }

  let ED = null;
  App.registra("campagne", {titolo: "Campagne", gruppo: "Persone", ordine: 18, soloTeam: true,
    async disegna(m, par) {
      par = String(par || "");
      if (par === "" || par === "segmenti" || par === "disiscritti") return elenco(m, par);
      const R = await api("/api/campagne");
      if (R.errore) { m.innerHTML = `<h1>Campagne</h1><div class="avviso rosso">${esc(R.errore)}</div>`; return; }
      const editor = async () => { if (!ED) { const e = await api("/api/campagne/editor"); if (e.errore) throw new Error(e.errore); ED = e; } return ED; };
      if (par === "nuova") {
        const F = daSegmento ? copia(daSegmento.filtri) : FILTRI0(), daFiltri = !!daSegmento; daSegmento = null;
        return nuova(m, R, await editor(), {oggetto: "", preintestazione: "", corpo: "", bottone_testo: "", bottone_link: "", riserva: "", lotto: R.predefiniti.lotto, pausa: R.predefiniti.pausa, filtri: F,
          canale: R.predefiniti.canale, sf_pubblico: daFiltri ? "filtri" : "liste", sf_liste: [], sf_etichette: [], sf_escludi: [], sf_escludi_liste: [], sf_mittente_nome: "", sf_mittente_email: "", sf_rispondi: "", documento: null});
      }
      const d = await api("/api/campagne/" + encodeURIComponent(par));
      if (d.errore) { m.innerHTML = `<h1>Campagne</h1><div class="avviso rosso">${esc(d.errore)}</div><button class="b" id="cp_ind">← Tutte le campagne</button>`; $("#cp_ind").onclick = () => App.vai("campagne"); return; }
      if (d.campagna.stato === "bozza") return bozza(m, R, d.campagna, await editor());
      return d.campagna.canale === "sendfox" ? rapportoSF(m, d) : rapporto(m, d);
    }});
})();
