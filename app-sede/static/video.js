// Video — due cose in un file.
// 1) Per chi studia: osserva i <video> delle lezioni (senza toccare il lettore) e ogni dieci secondi circa manda
//    al server i pezzi appena visti. Il team guarda in anteprima: per lui non si manda niente.
// 2) Per il team: la vista «Video» con le statistiche. Indirizzi: #video (elenco) · #video/ID (un video, ID = lezione)
"use strict";
(() => {
  const {$, $$, esc, api, io, dataOra, avviso, conferma, pill, vuoto} = App;

  // ------------------------------------------------------------ 1) il battito
  // Gli eventi dei video non risalgono la pagina, ma in fase di cattura passano dal document: basta ascoltare lì.
  const SRC = /\/api\/corsi\/file\/video\/(\d+)/, OGNI = 10000;
  const stati = new Map();   // elemento <video> → {lezione, sessione, da, ultimo, pezzi}
  let orologio = null, inviati = 0;
  const codice = () => [...crypto.getRandomValues(new Uint8Array(16))].map(b => b.toString(16).padStart(2, "0")).join("");

  function stato(v) {
    if (!(v instanceof HTMLVideoElement)) return null;
    let s = stati.get(v);
    if (s) return s;
    const m = SRC.exec(v.currentSrc || v.src || "");
    if (!m) return null;                                   // non è il video di una lezione
    s = {lezione: +m[1], sessione: codice(), da: null, ultimo: v.currentTime || 0, pezzi: []};
    stati.set(v, s);
    if (!orologio) orologio = setInterval(giro, OGNI);
    return s;
  }
  // Un «pezzo» è un tratto visto di fila: [secondo d'inizio, secondo di fine].
  const chiudi = (s, fine) => { if (s.da !== null && fine - s.da > 0.05) s.pezzi.push([s.da, fine]); s.da = null; };

  function senti(e) {
    if (io.team) return;
    const v = e.target, s = stato(v);
    if (!s) return;
    const t = v.currentTime, fermo = v.paused || v.ended || v.seeking;
    if (e.type === "play") { if (s.da === null && !v.seeking) s.da = s.ultimo = t; }
    else if (e.type === "timeupdate") {
      if (s.da === null) { if (!fermo) s.da = t; }
      else if (v.seeking || t < s.ultimo - 0.05 || t - s.ultimo > 2 * Math.max(1, v.playbackRate || 1)) { chiudi(s, s.ultimo); if (!fermo) s.da = t; }   // un salto: il pezzo finisce dov'era arrivato
      s.ultimo = t;
    }
    else if (e.type === "seeked") { chiudi(s, s.ultimo); if (!v.paused && !v.ended) s.da = t; s.ultimo = t; }
    else if (e.type === "pause") { chiudi(s, Math.abs(t - s.ultimo) < 2 ? Math.max(t, s.ultimo) : s.ultimo); s.ultimo = t; }
    else if (e.type === "ended") { chiudi(s, isFinite(v.duration) && v.duration - s.ultimo < 2 ? v.duration : s.ultimo); manda(v, s); }
  }
  ["play", "pause", "timeupdate", "seeked", "ended"].forEach(n => document.addEventListener(n, senti, true));

  async function manda(v, s) {
    const durata = v.duration;
    if (!isFinite(durata) || durata <= 0) return;
    const pezzi = s.pezzi; s.pezzi = [];
    if (s.da !== null && s.ultimo - s.da > 0.05) { pezzi.push([s.da, s.ultimo]); s.da = s.ultimo; }   // il pezzo in corso si spezza qui e prosegue
    if (!pezzi.length) return;
    const corpo = JSON.stringify({sessione: s.sessione, lezione: s.lezione, durata: +durata.toFixed(2), larghezza: screen.width || window.innerWidth,
      intervalli: pezzi.slice(0, 60).map(([a, b]) => [+a.toFixed(2), +b.toFixed(2)])});
    try {   // fetch diretto e non App.api: serve «keepalive» perché l'ultimo invio parte mentre la pagina si chiude
      const r = await fetch("/api/video/battito", {method: "POST", keepalive: true, headers: {"X-Sede": document.body.dataset.csrf, "Content-Type": "application/json"}, body: corpo});
      if (r.ok) inviati++; else if (r.status >= 500) s.pezzi = pezzi.concat(s.pezzi);   // un rifiuto (4xx) non si ritenta
    } catch (e) { s.pezzi = pezzi.concat(s.pezzi); }   // collegamento caduto: si riprova al prossimo giro
  }
  function giro() {
    for (const [v, s] of stati) {
      if (!v.isConnected) { chiudi(s, s.ultimo); manda(v, s); stati.delete(v); }   // si è cambiata pagina: ultimo invio e si smette di seguirlo
      else manda(v, s);
    }
    if (!stati.size && orologio) { clearInterval(orologio); orologio = null; }
  }
  window.addEventListener("hashchange", () => setTimeout(giro, 0));
  window.addEventListener("pagehide", giro);
  document.addEventListener("visibilitychange", () => { if (document.visibilityState === "hidden") giro(); });
  App.video = {inviati: () => inviati, seguiti: () => stati.size, ora: giro};

  // ------------------------------------------------------------ 2) la vista del team
  App.icone.video = "M3 6h12v12H3zM15 10l6-3v10l-6-3M8 10v4l3-2z";
  const stile = document.createElement("style");
  stile.textContent = `
.vd-curva{display:flex;align-items:flex-end;gap:1px;height:150px;padding-top:6px;border-bottom:1px solid var(--bordo)}
.vd-curva i{flex:1 1 0;min-width:0;background:var(--verde);border-radius:2px 2px 0 0;min-height:1px}
.vd-curva.oro i{background:var(--oro)}
.vd-asse{display:flex;justify-content:space-between;color:var(--mut);font-size:12.5px;margin-top:4px;font-variant-numeric:tabular-nums}
.vd-fila{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:9px 2px;border-bottom:1px solid var(--bordo)}.vd-fila:last-child{border-bottom:0}
.vd-fila .cresce{flex:1 1 160px;min-width:0}.vd-fila b{font-variant-numeric:tabular-nums;white-space:nowrap}
th button.vd-ord{background:none;border:0;padding:0;font:inherit;color:inherit;text-transform:inherit;letter-spacing:inherit;cursor:pointer;white-space:nowrap}
th button.vd-ord.on{color:var(--verde)}`;
  document.head.append(stile);

  const tempo = s => { s = Math.round(s || 0); if (s < 60) return s + " s"; const m = Math.floor(s / 60); return m < 60 ? `${m} min${s % 60 ? " " + (s % 60) + " s" : ""}` : `${Math.floor(m / 60)} h${m % 60 ? " " + (m % 60) + " min" : ""}`; };
  const orario = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
  const cento = v => v == null ? "—" : String(v).replace(".", ",") + "%";
  const prog = (p, oro) => `<div class="prog" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${Math.round(p)}"><i ${oro ? 'class="oro" ' : ""}style="width:${Math.min(100, p)}%"></i></div>`;
  const NON_MISURABILI = "I video di YouTube e di Vimeo incorporati nelle lezioni non si possono misurare: girano dentro la pagina del loro servizio, che non fa sapere quanto viene visto. Per avere le statistiche, il video va caricato come file nella lezione.";

  const ordine = {campo: "visualizzazioni", verso: -1};
  async function elenco(m) {
    const d = await api("/api/video/elenco");
    if (d.errore) { m.innerHTML = `<h1>Video</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const COL = [["titolo", "Video", ""], ["visualizzazioni", "Visualizzazioni", "n"], ["tempo", "Tempo guardato", "n"], ["coinvolgimento", "Coinvolgimento medio", "n"], ["fine", "Tasso di fine", "n"]];
    const disegna = () => {
      const rr = [...d.video].sort((a, b) => { const x = a[ordine.campo], y = b[ordine.campo]; if (x == null || y == null) return (x == null) - (y == null);
        return (typeof x === "string" ? x.localeCompare(y, "it") : x - y) * ordine.verso; });
      m.innerHTML = `<h1>Video</h1><p class="sotto">Come vengono guardati i video caricati nelle lezioni: quante volte, per quanto tempo, fino a dove. Tocca un video per vedere dove le persone smettono e cosa riguardano.</p>
        <div class="avviso">${d.incorporati ? `<b>${d.incorporati === 1 ? "Una lezione usa" : d.incorporati + " lezioni usano"} un video di YouTube o di Vimeo.</b> ` : ""}${NON_MISURABILI}</div>
        <div class="card"><div class="barra"><h2>Video caricati</h2><span class="spazio"></span>${d.video.length ? `<a class="b s" href="/api/video/elenco.csv" download>Esporta CSV</a>` : ""}</div>
        ${d.video.length ? `<div class="tw"><table><tr>${COL.map(([k, t, c]) => `<th class="${c}" aria-sort="${ordine.campo === k ? (ordine.verso > 0 ? "ascending" : "descending") : "none"}"><button class="vd-ord ${ordine.campo === k ? "on" : ""}" data-ord="${k}">${t}${ordine.campo === k ? (ordine.verso > 0 ? " ↑" : " ↓") : ""}</button></th>`).join("")}</tr>
          ${rr.map(v => `<tr class="clic" data-v="${v.id}" tabindex="0"><td><b>${esc(v.titolo)}</b><br><small class="mut">${esc(v.corso)}${v.durata ? " · dura " + tempo(v.durata) : ""}${v.corso_stato === "bozza" ? " · corso in bozza" : ""}</small></td>
            <td class="n">${v.visualizzazioni}</td><td class="n">${v.visualizzazioni ? tempo(v.tempo) : "—"}</td><td class="n">${cento(v.coinvolgimento)}</td><td class="n">${cento(v.fine)}</td></tr>`).join("")}</table></div>
          <p class="mut" style="margin:10px 0 0;font-size:13px">Una visualizzazione è una volta che il video è stato fatto partire. Il coinvolgimento è la parte di video vista in media (i pezzi riguardati contano una volta sola); «finito» vuol dire visto almeno al 95%. Le prove del team in anteprima non vengono contate.</p>`
          : vuoto("Ancora nessun video caricato", "Apri una lezione di un corso, premi «Modifica» e carica un file MP4 o WebM: da quel momento qui vedi come viene guardato.")}</div>
        <div class="card"><h2>Dati conservati</h2><p class="sotto" style="margin-bottom:10px">Di ogni visione si tiene una riga con il profilo, i secondi visti e il tipo di schermo (telefono, tablet o computer). Niente indirizzi IP, niente paese. Dopo ${d.giorni_grezzi} giorni le righe si possono cancellare: i totali, l’imbuto e le curve restano.</p>
          <div class="barra" style="margin:0"><span>${d.grezze ? `${d.grezze === 1 ? "Una riga conservata" : d.grezze + " righe conservate"}, ${d.vecchie ? `di cui <b>${d.vecchie}</b> più ${d.vecchie === 1 ? "vecchia" : "vecchie"} di ${d.giorni_grezzi} giorni` : `nessuna più vecchia di ${d.giorni_grezzi} giorni`}.` : "Ancora nessuna riga conservata."}</span><span class="spazio"></span>
          <button class="b ${d.vecchie ? "r" : ""}" id="vd_pul" ${d.vecchie ? "" : "disabled"}>Cancella le righe oltre ${d.giorni_grezzi} giorni</button></div></div>`;
      $$("[data-ord]", m).forEach(b => b.onclick = () => { const k = b.dataset.ord; if (ordine.campo === k) ordine.verso *= -1; else { ordine.campo = k; ordine.verso = k === "titolo" ? 1 : -1; } disegna(); });
      $$("[data-v]", m).forEach(r => { r.onclick = () => App.vai("video", r.dataset.v); r.onkeydown = e => { if (e.key === "Enter") App.vai("video", r.dataset.v); }; });
      $("#vd_pul", m).onclick = async () => {
        if (!await conferma(`Cancellare ${d.vecchie === 1 ? "la riga" : "le " + d.vecchie + " righe"} delle sessioni più vecchie di ${d.giorni_grezzi} giorni? I totali dei video restano; si perde l’elenco di chi ha guardato in quelle sessioni. Non si può annullare.`, "Cancella")) return;
        const r = await api("/api/video/pulizia", {method: "POST"}); if (r.errore) return avviso(r.errore, "rosso");
        avviso(r.tolte === 1 ? "Cancellata una riga" : `Cancellate ${r.tolte} righe`); elenco(m); };
    };
    disegna();
  }

  async function dettaglio(m, id) {
    const d = await api("/api/video/" + id), indietro = `<div class="barra"><button class="b g s" id="vd_ind">← Tutti i video</button></div>`;
    if (d.errore) { m.innerHTML = `${indietro}<div class="avviso rosso">${esc(d.errore)}</div>`; $("#vd_ind", m).onclick = () => App.vai("video"); return; }
    const n = d.visualizzazioni, l = d.lezione, DISP = {telefono: "Telefono", tablet: "Tablet", computer: "Computer", "non riconosciuto": "Non riconosciuto"};
    const maxRi = Math.max(0, ...d.blocchi.map(b => b.riascolti)), picco = d.blocchi.reduce((a, b) => b.riascolti > (a ? a.riascolti : 0) ? b : a, null);
    let calo = null; d.blocchi.forEach((b, i) => { if (i && (!calo || d.blocchi[i - 1].quota - b.quota > calo.quanto)) calo = {quanto: d.blocchi[i - 1].quota - b.quota, b}; });
    const curva = (campo, massimo, oro, cosa) => `<div class="vd-curva ${oro ? "oro" : ""}" role="img" aria-label="${esc(cosa)}">${d.blocchi.map(b => `<i style="height:${massimo ? Math.max(0, Math.min(100, 100 * b[campo] / massimo)) : 0}%" title="${orario(b.da)}–${orario(b.a)}: ${campo === "quota" ? cento(b.quota) + " delle visualizzazioni" : String(b.riascolti).replace(".", ",") + " riascolti in media per secondo"}"></i>`).join("")}</div>
      <div class="vd-asse"><span>0:00</span><span>${orario((d.durata || 0) / 2)}</span><span>${orario(d.durata || 0)}</span></div>`;
    m.innerHTML = `${indietro}<h1 style="overflow-wrap:anywhere">${esc(l.titolo)}</h1><p class="sotto">${esc(l.corso)}${d.durata ? " · il video dura " + tempo(d.durata) : ""}${l.file ? " · " + esc(l.file) : ""} · <a href="#corsi/l/${l.id}">apri la lezione</a></p>
      ${!n ? `<div class="card">${vuoto("Ancora nessuna visualizzazione", "Quando un iscritto fa partire questo video, qui compaiono i numeri. Le prove del team in anteprima non vengono contate.")}</div>` : `
      <div class="kpi"><div class="k"><span>Visualizzazioni</span><b>${n}</b><small class="mut">volte che è stato fatto partire</small></div>
        <div class="k"><span>Spettatori unici</span><b>${d.spettatori}</b><small class="mut">persone diverse</small></div>
        <div class="k"><span>Tempo guardato</span><b>${tempo(d.tempo)}</b><small class="mut">in tutto, riascolti compresi</small></div>
        <div class="k"><span>Coinvolgimento medio</span><b>${cento(d.coinvolgimento)}</b><small class="mut">parte di video vista, in media</small></div>
        <div class="k ${d.fine >= 50 ? "bene" : ""}"><span>Tasso di fine</span><b>${cento(d.fine)}</b><small class="mut">l’hanno visto almeno al ${d.finito_da}%</small></div></div>
      <div class="due"><div class="card"><h2>Fin dove si arriva</h2><p class="sotto" style="margin-bottom:6px">Quante visualizzazioni hanno coperto almeno un quarto, metà, tre quarti del video, e quante l’hanno finito.</p>
          ${d.imbuto.map(p => `<div class="vd-fila"><span class="cresce">${esc(p.nome)}<div style="margin-top:5px">${prog(100 * p.n / n)}</div></span><b>${p.n}</b><small class="mut" style="width:44px;text-align:right">${Math.round(100 * p.n / n)}%</small></div>`).join("")}</div>
        <div class="card"><h2>Da dove si guarda</h2><p class="sotto" style="margin-bottom:6px">Il tipo di apparecchio, dedotto dalla larghezza dello schermo.</p>
          ${d.dispositivi.filter(x => x.n || x.nome !== "non riconosciuto").map(x => `<div class="vd-fila"><span class="cresce">${DISP[x.nome]}<div style="margin-top:5px">${prog(100 * x.n / n, true)}</div></span><b>${x.n}</b><small class="mut" style="width:44px;text-align:right">${Math.round(100 * x.n / n)}%</small></div>`).join("")}</div></div>
      <div class="card" style="margin-top:14px"><h2>Quanti restano, secondo per secondo</h2><p class="sotto" style="margin-bottom:6px">Per ogni tratto del video, la parte di visualizzazioni che l’ha visto. ${calo && calo.quanto > 0 ? `Il calo più forte è intorno a <b>${orario(calo.b.da)}</b> (−${String(Math.round(calo.quanto * 10) / 10).replace(".", ",")} punti).` : "Non c’è un punto in cui si perde pubblico di colpo."}</p>
        ${curva("quota", 100, false, "Curva di permanenza")}<small class="mut">Ogni barra copre ${d.blocchi.length ? tempo(d.blocchi[0].a - d.blocchi[0].da) : "—"} di video.</small></div>
      <div class="card"><h2>Cosa viene riguardato</h2><p class="sotto" style="margin-bottom:6px">${maxRi > 0 ? `I tratti più alti sono quelli che le persone tornano a rivedere: di solito un passaggio difficile o importante. Il più riguardato è intorno a <b>${orario(picco.da)}</b>.` : "Finora nessuno è tornato indietro a rivedere un pezzo di questo video."}</p>
        ${maxRi > 0 ? curva("riascolti", maxRi, true, "Densità dei riascolti") : ""}</div>
      <div class="card"><h2>Sessioni recenti</h2>${d.recenti.length ? `<div class="tw"><table><tr><th>Chi</th><th>Quando</th><th class="n">Guardato</th><th class="n">Visto</th><th>Schermo</th></tr>
        ${d.recenti.map(s => `<tr><td>${esc(s.chi)}</td><td style="white-space:nowrap">${dataOra(s.quando)}</td><td class="n">${tempo(s.guardato)}</td><td class="n">${s.quota}% ${s.finito ? pill("finito", "verde") : ""}</td><td>${DISP[s.dispositivo] || "—"}</td></tr>`).join("")}</table></div>` : `<p class="mut">Le righe delle singole sessioni sono state cancellate: restano i totali.</p>`}
        ${d.archiviate ? `<p class="mut" style="margin:10px 0 0;font-size:13px">${d.archiviate === 1 ? "Una sessione più vecchia è stata archiviata" : d.archiviate + " sessioni più vecchie sono state archiviate"}: conta nei totali ma non è più in elenco.</p>` : ""}</div>`}`;
    $("#vd_ind", m).onclick = () => App.vai("video");
  }

  App.registra("video", {titolo: "Video", gruppo: "Formazione", ordine: 22, soloTeam: true,
    async disegna(m, par) { return +par ? dettaglio(m, +par) : elenco(m); }});
})();
