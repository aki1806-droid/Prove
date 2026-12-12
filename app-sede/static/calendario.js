// Calendario: tutto ciò che ha una data in un solo posto. Solo per il team.
// Legge le voci degli altri moduli (sola lettura) e scrive soltanto le fasce bloccate e le note.
// Tutti gli orari sono ore di Roma: «adesso» e «oggi» si calcolano su quel fuso, non su quello del computer.
"use strict";
(() => {
  const {$, $$, esc, api, io, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.icone.calendario = "M7 3v3M17 3v3M4 9h16M5 5h14a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zM8 13h.01M12 13h.01M16 13h.01M8 17h.01M12 17h.01";

  const css = document.createElement("style");
  css.textContent = `
.cl-barra h2{font-size:17px;margin:0 4px;min-width:0}
.cl-barra h2::first-letter{text-transform:uppercase}
.cl-fr{width:40px;justify-content:center;padding-left:0;padding-right:0;font-size:18px;line-height:1.2}
.cl-filtri{gap:8px;align-items:flex-start}
.cl-chips{display:flex;flex-wrap:wrap;gap:6px;flex:1;min-width:0}
.cl-fa{display:none}
.cl-f{display:inline-flex;gap:6px;align-items:center;font:inherit;font-size:13px;background:var(--card);color:var(--ink);border:1px solid var(--bordo);border-radius:999px;padding:4px 11px 4px 8px;cursor:pointer;min-height:32px}
.cl-f i{width:10px;height:10px;border-radius:50%;background:var(--c);flex:none}
.cl-f[aria-pressed=false]{color:var(--mut);background:var(--grigio2);text-decoration:line-through}
.cl-f[aria-pressed=false] i{background:var(--bordo)}
.cl-c,.cl-f{--c:var(--verde);--c2:var(--verde2)}
.cl-c.oro,.cl-f.oro{--c:var(--oro);--c2:var(--oro2)}.cl-c.rosso,.cl-f.rosso{--c:var(--rosso);--c2:var(--rosso2)}
.cl-c.blu,.cl-f.blu{--c:var(--blu);--c2:var(--blu2)}.cl-c.grigio,.cl-f.grigio{--c:var(--mut);--c2:var(--grigio2)}
.cl-v{display:block;width:100%;text-align:left;font:inherit;font-size:12.5px;line-height:1.35;background:var(--c2);color:var(--ink);border:0;border-left:3px solid var(--c);border-radius:6px;padding:2px 6px;cursor:pointer;overflow:hidden;white-space:nowrap;text-overflow:ellipsis;min-width:0}
.cl-v:hover{outline:1px solid var(--c)}
.cl-v.fasce{background:repeating-linear-gradient(135deg,var(--c2),var(--c2) 7px,var(--card) 7px,var(--card) 11px)}
.cl-v b{font-weight:600;font-variant-numeric:tabular-nums}
.cl-mese{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));border:1px solid var(--bordo);border-radius:var(--r);overflow:hidden;background:var(--card)}
.cl-gs{padding:6px 4px;text-align:center;font-size:11.5px;font-weight:600;color:var(--mut);text-transform:uppercase;letter-spacing:.04em;border-bottom:1px solid var(--bordo);overflow:hidden}
.cl-cella{min-height:104px;padding:4px;border-right:1px solid var(--bordo);border-bottom:1px solid var(--bordo);display:flex;flex-direction:column;gap:2px;min-width:0}
.cl-cella:nth-child(7n){border-right:0}
.cl-cella.fuori{background:var(--bg)}.cl-cella.fuori .cl-n{color:var(--mut);font-weight:400}
.cl-n{align-self:flex-start;font:inherit;font-size:13px;font-weight:600;background:none;border:0;color:var(--ink);cursor:pointer;border-radius:999px;min-width:26px;height:26px;padding:0 6px}
.cl-n:hover{background:var(--grigio2)}
.oggi>.cl-n,.cl-gt.oggi b{background:var(--verde);color:#fff}
.cl-altri{font:inherit;font-size:12px;color:var(--mut);background:none;border:0;text-align:left;padding:0 4px;cursor:pointer}
.cl-altri:hover{color:var(--verde)}
.cl-punti{display:flex;flex-wrap:wrap;gap:3px;padding:2px 3px}
.cl-punti i{width:7px;height:7px;border-radius:50%;background:var(--c)}
.cl-mese.stretto .cl-cella{min-height:58px;cursor:pointer;align-items:center}
.cl-mese.stretto .cl-n{align-self:center}
.cl-g{overflow:auto;max-height:max(420px,calc(100vh - 300px));border:1px solid var(--bordo);border-radius:var(--r);background:var(--card)}
.cl-r{display:grid;grid-template-columns:52px repeat(var(--n),minmax(0,1fr))}
.cl-su{position:sticky;top:0;z-index:4;background:var(--card);border-bottom:1px solid var(--bordo)}
.cl-o{position:sticky;left:0;z-index:3;background:var(--card);font-size:11px;color:var(--mut);text-align:right;padding-right:6px}
.cl-gt{font:inherit;background:none;border:0;border-left:1px solid var(--bordo);padding:6px 2px;text-align:center;color:var(--mut);font-size:12px;cursor:pointer;min-width:0}
.cl-gt b{display:inline-grid;place-items:center;min-width:26px;height:26px;border-radius:999px;color:var(--ink);font-size:14px;margin-left:3px;padding:0 5px}
.cl-tg{border-left:1px solid var(--bordo);border-top:1px solid var(--bordo);padding:3px;display:flex;flex-direction:column;gap:2px;min-height:28px;min-width:0}
.cl-tutto .cl-o{border-top:1px solid var(--bordo);padding-top:5px;line-height:1.2}
.cl-ore{position:relative}
.cl-ore .cl-o span{position:absolute;right:6px;transform:translateY(-50%)}
.cl-col{position:relative;border-left:1px solid var(--bordo);background-image:linear-gradient(var(--bordo) 1px,transparent 1px);background-size:100% var(--h);cursor:cell;min-width:0}
.cl-col.oggi{background-color:color-mix(in srgb,var(--verde2) 45%,transparent)}
.cl-col .cl-v{position:absolute;white-space:normal;padding:1px 5px;line-height:1.25;z-index:1}
.cl-adesso{position:absolute;left:0;right:0;height:0;border-top:2px solid var(--rosso);z-index:2;pointer-events:none}
.cl-adesso::before{content:"";position:absolute;left:-5px;top:-5px;width:8px;height:8px;border-radius:50%;background:var(--rosso)}
.cl-ag h3{margin:18px 0 4px;display:flex;gap:8px;align-items:center}.cl-ag h3:first-child{margin-top:0}
.cl-ag h3::first-letter{text-transform:uppercase}
.cl-riga{width:100%;text-align:left;font:inherit;background:none;border:0;color:var(--ink);cursor:pointer}
.cl-riga:hover{background:var(--grigio2)}
.cl-riga time{flex:none;width:92px;font-variant-numeric:tabular-nums;color:var(--mut);font-size:13.5px}
.cl-riga .cl-c{flex:none;width:4px;align-self:stretch;border-radius:3px;background:var(--c)}
.cl-riga small{display:block}
.cl-nota{margin-top:10px;font-size:13.5px}
@media(max-width:700px){.cl-fa{display:inline-flex}.cl-filtri{justify-content:space-between}.cl-chips{display:none;flex:none;width:100%;order:3}.cl-filtri.aperti .cl-chips{display:flex}}
@media(max-width:600px){.cl-riga time{width:64px}.cl-g{max-height:max(380px,calc(100vh - 240px))}}`;
  document.head.append(css);

  const CHIAVE = "calendario", H = 44;        // H: altezza di un'ora nella griglia, in pixel
  const VISTE = [["mese", "Mese"], ["settimana", "Settimana"], ["giorno", "Giorno"], ["agenda", "Agenda"]];
  const GS = ["lun", "mar", "mer", "gio", "ven", "sab", "dom"], GL = ["lunedì", "martedì", "mercoledì", "giovedì", "venerdì", "sabato", "domenica"];
  const MC = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];
  const ML = ["gennaio", "febbraio", "marzo", "aprile", "maggio", "giugno", "luglio", "agosto", "settembre", "ottobre", "novembre", "dicembre"];
  const GIORNI_AGENDA = 30;

  // ---- date: sempre stringhe «AAAA-MM-GG», i conti si fanno in UTC così il fuso del computer non c'entra
  const D = s => { const [a, m, g] = s.split("-").map(Number); return new Date(Date.UTC(a, m - 1, g)); };
  const iso = d => d.toISOString().slice(0, 10);
  const piu = (s, n) => iso(new Date(D(s).getTime() + n * 864e5));
  const gsett = s => (D(s).getUTCDay() + 6) % 7;                      // 0 = lunedì
  const lunedi = s => piu(s, -gsett(s));
  const piuMesi = (s, n) => { const d = D(s); return iso(new Date(Date.UTC(d.getUTCFullYear(), d.getUTCMonth() + n, 1))); };
  const minuti = t => +t.slice(11, 13) * 60 + +t.slice(14, 16);
  const hhmm = n => String(Math.floor(n / 60)).padStart(2, "0") + ":" + String(n % 60).padStart(2, "0");
  function adessoRoma() {
    try {
      const p = Object.fromEntries(new Intl.DateTimeFormat("en-GB", {timeZone: "Europe/Rome", year: "numeric", month: "2-digit", day: "2-digit", hour: "2-digit", minute: "2-digit", hourCycle: "h23"}).formatToParts(new Date()).map(x => [x.type, x.value]));
      return `${p.year}-${p.month}-${p.day}T${p.hour}:${p.minute}`;
    } catch (e) { const d = new Date(); return iso(new Date(Date.UTC(d.getFullYear(), d.getMonth(), d.getDate()))) + "T" + hhmm(d.getHours() * 60 + d.getMinutes()); }
  }
  const oggi = () => adessoRoma().slice(0, 10);
  const giornoLungo = s => `${GL[gsett(s)]} ${+s.slice(8)} ${ML[+s.slice(5, 7) - 1]}`;
  const giornoCorto = s => `${+s.slice(8)} ${MC[+s.slice(5, 7) - 1]}`;

  // ---- ciò che si ricorda tra una visita e l'altra: vista scelta e filtri
  function leggi() { try { return JSON.parse(localStorage.getItem(CHIAVE) || "{}") || {}; } catch (e) { return {}; } }
  function ricorda() { try { localStorage.setItem(CHIAVE, JSON.stringify({vista: S.vista, spenti: [...S.spenti], persona: S.persona})); } catch (e) { /* senza memoria si va avanti lo stesso */ } }
  const telefono = () => window.innerWidth < 700;

  const S = {vista: null, cursore: null, spenti: new Set(), persona: "", dati: null, giro: 0, orologio: 0, filtriAperti: false};

  // ---- periodo che la vista mostra
  function periodo() {
    const c = S.cursore;
    if (S.vista === "mese") { const primo = c.slice(0, 8) + "01", dal = lunedi(primo), ultimo = piu(piuMesi(primo, 1), -1); return {dal, al: piu(lunedi(ultimo), 6), primo}; }
    if (S.vista === "settimana") return {dal: lunedi(c), al: piu(lunedi(c), 6)};
    if (S.vista === "giorno") return {dal: c, al: c};
    return {dal: c, al: piu(c, GIORNI_AGENDA - 1)};
  }
  function titoloPeriodo(p) {
    const c = S.cursore;
    if (S.vista === "mese") return `${ML[+c.slice(5, 7) - 1]} ${c.slice(0, 4)}`;
    if (S.vista === "giorno") return `${giornoLungo(c)} ${c.slice(0, 4)}`;
    const stessoAnno = p.dal.slice(0, 4) === p.al.slice(0, 4), stessoMese = stessoAnno && p.dal.slice(5, 7) === p.al.slice(5, 7);
    return `${stessoMese ? +p.dal.slice(8) : giornoCorto(p.dal)}${stessoAnno ? "" : " " + p.dal.slice(0, 4)} – ${giornoCorto(p.al)} ${p.al.slice(0, 4)}`;
  }
  function sposta(verso) {
    if (S.vista === "mese") S.cursore = piuMesi(S.cursore, verso);
    else S.cursore = piu(S.cursore, verso * (S.vista === "settimana" ? 7 : S.vista === "giorno" ? 1 : GIORNI_AGENDA));
    carica();
  }

  // ---- voci: preparazione e filtri
  function prepara(v) {
    v.gi = v.inizio.slice(0, 10); v.gf = v.fine.slice(0, 10);
    if (!v.tutto) { v.mi = minuti(v.inizio); v.mf = minuti(v.fine); if (v.mf === 0 && v.gf > v.gi) { v.gf = piu(v.gf, -1); v.mf = 1440; } }
    return v;
  }
  const visibili = () => S.dati.voci.filter(v => !S.spenti.has(v.tipo) && (!S.persona || v.persona_id == null || String(v.persona_id) === S.persona));
  const delGiorno = (voci, g) => voci.filter(v => v.gi <= g && g <= v.gf);
  // il pezzo di una voce con orario che cade in un giorno: [minuto d'inizio, minuto di fine]; null se copre il giorno intero
  function pezzo(v, g) { if (v.tutto) return null; const a = g === v.gi ? v.mi : 0, b = g === v.gf ? v.mf : 1440; return a === 0 && b === 1440 ? null : [a, Math.max(b, a + 1)]; }
  const oraDi = (v, g) => { const p = pezzo(v, g); return p ? (g === v.gi ? hhmm(p[0]) : "…") : ""; };
  const quando = v => v.tutto ? (v.gi === v.gf ? `${giornoLungo(v.gi)} ${v.gi.slice(0, 4)}, tutto il giorno` : `da ${giornoLungo(v.gi)} a ${giornoLungo(v.gf)} ${v.gf.slice(0, 4)}`)
    : v.gi === v.gf ? `${giornoLungo(v.gi)} ${v.gi.slice(0, 4)}, dalle ${hhmm(v.mi)} alle ${v.mf === 1440 ? "24:00" : hhmm(v.mf)}` : `da ${giornoLungo(v.gi)} alle ${hhmm(v.mi)} a ${giornoLungo(v.gf)} alle ${v.mf === 1440 ? "24:00" : hhmm(v.mf)}`;
  const nomeTipo = t => (S.dati.tipi.find(x => x.id === t) || {}).nome || t;
  const bottone = (v, g, conOra = true) => { const o = conOra ? oraDi(v, g) : ""; return `<button class="cl-v cl-c ${esc(v.colore)} ${esc(v.tipo)}" data-k="${esc(v.chiave)}" title="${esc((o ? o + " " : "") + v.titolo)}">${o ? `<b>${o}</b> ` : ""}${esc(v.titolo)}</button>`; };

  // ---- vista: mese
  function mese(corpo, voci, p) {
    const stretto = corpo.clientWidth < 620, og = oggi(), m = S.cursore.slice(0, 7);
    let h = GS.map(g => `<div class="cl-gs">${g}</div>`).join("");
    for (let g = p.dal; g <= p.al; g = piu(g, 1)) {
      const vv = delGiorno(voci, g).sort((a, b) => (pezzo(a, g) ? 1 : 0) - (pezzo(b, g) ? 1 : 0) || (pezzo(a, g) || [0])[0] - (pezzo(b, g) || [0])[0]);
      const etichetta = `${giornoLungo(g)}${vv.length ? `, ${vv.length === 1 ? "una voce" : vv.length + " voci"}` : ""}`;
      h += `<div class="cl-cella ${g.slice(0, 7) === m ? "" : "fuori"} ${g === og ? "oggi" : ""}" data-g="${g}"><button class="cl-n" data-giorno="${g}" aria-label="${esc(etichetta)}">${+g.slice(8)}</button>`
        + (stretto ? `<div class="cl-punti">${vv.slice(0, 6).map(v => `<i class="cl-c ${esc(v.colore)}"></i>`).join("")}</div>`
          : vv.slice(0, 3).map(v => bottone(v, g)).join("") + (vv.length > 3 ? `<button class="cl-altri" data-giorno="${g}">+ altre ${vv.length - 3}</button>` : "")) + `</div>`;
    }
    corpo.innerHTML = `<div class="cl-mese ${stretto ? "stretto" : ""}">${h}</div>`;
    if (stretto) $$(".cl-cella", corpo).forEach(c => c.onclick = () => apriGiorno(c.dataset.g));
  }

  // ---- viste: settimana e giorno (griglia delle ore)
  function incolonna(pezzi) {
    // voci che si accavallano: ognuna prende la prima colonna libera, e il gruppo si divide lo spazio
    pezzi.sort((x, y) => x.a - y.a || y.b - x.b);
    let gruppo = [], fine = -1;
    const chiudiGruppo = () => { const n = Math.max(...gruppo.map(s => s.col)) + 1; gruppo.forEach(s => s.n = n); gruppo = []; };
    for (const s of pezzi) {
      if (gruppo.length && s.a >= fine) chiudiGruppo();
      const prese = gruppo.filter(x => x.b > s.a).map(x => x.col); let c = 0; while (prese.includes(c)) c++;
      s.col = c; gruppo.push(s); fine = Math.max(fine, s.b);
    }
    if (gruppo.length) chiudiGruppo();
    return pezzi;
  }
  function griglia(corpo, voci, p) {
    const giorni = []; for (let g = p.dal; g <= p.al; g = piu(g, 1)) giorni.push(g);
    const og = oggi(), n = giorni.length;
    const testa = giorni.map(g => `<button class="cl-gt ${g === og ? "oggi" : ""}" data-giorno="${g}" aria-label="${esc(giornoLungo(g))}">${GS[gsett(g)]}<b>${+g.slice(8)}</b></button>`).join("");
    const tutto = giorni.map(g => `<div class="cl-tg" data-g="${g}">${delGiorno(voci, g).filter(v => !pezzo(v, g)).map(v => bottone(v, g, false)).join("")}</div>`).join("");
    const colonne = giorni.map(g => {
      const pezzi = incolonna(delGiorno(voci, g).map(v => ({v, p: pezzo(v, g)})).filter(x => x.p).map(x => ({v: x.v, a: x.p[0], b: Math.max(x.p[1], x.p[0] + 26)})));
      return `<div class="cl-col ${g === og ? "oggi" : ""}" data-g="${g}">${pezzi.map(s => { const pz = pezzo(s.v, g);
        return `<button class="cl-v cl-c ${esc(s.v.colore)} ${esc(s.v.tipo)}" data-k="${esc(s.v.chiave)}" title="${esc(hhmm(pz[0]) + " " + s.v.titolo)}" style="top:${(pz[0] / 60 * H).toFixed(1)}px;height:${Math.max(19, (pz[1] - pz[0]) / 60 * H - 2).toFixed(1)}px;left:calc(${(100 * s.col / s.n).toFixed(2)}% + 1px);width:calc(${(100 / s.n).toFixed(2)}% - 3px)"><b>${hhmm(pz[0])}</b> ${esc(s.v.titolo)}</button>`; }).join("")}</div>`; }).join("");
    const ore = Array.from({length: 23}, (_, i) => `<span style="top:${(i + 1) * H}px">${String(i + 1).padStart(2, "0")}:00</span>`).join("");
    corpo.innerHTML = `<div class="cl-g" tabindex="0" aria-label="Griglia delle ore"><div style="--n:${n};--h:${H}px;${n > 1 ? "min-width:640px" : ""}">
      <div class="cl-su"><div class="cl-r"><div class="cl-o"></div>${testa}</div><div class="cl-r cl-tutto"><div class="cl-o">Tutto il giorno</div>${tutto}</div></div>
      <div class="cl-r cl-ore" style="height:${24 * H}px"><div class="cl-o">${ore}</div>${colonne}</div></div></div>`;
    const g = $(".cl-g", corpo); g.scrollTop = 7 * H - 6;
    // un clic su un'ora libera apre una voce nuova già a quell'ora
    $$(".cl-col", corpo).forEach(c => c.onclick = e => { if (e.target !== c) return; const mm = Math.min(23 * 60, Math.floor((e.clientY - c.getBoundingClientRect().top) / H * 2) * 30); scheda({data: c.dataset.g, ora: hhmm(mm), ora_fine: hhmm(mm + 60 > 1439 ? 1439 : mm + 60)}); });
    lineaAdesso(corpo);
    clearInterval(S.orologio);
    S.orologio = setInterval(() => { if (!document.body.contains(corpo) || !$(".cl-g", corpo)) return clearInterval(S.orologio); lineaAdesso(corpo); }, 30000);
  }
  function lineaAdesso(corpo) {
    $$(".cl-adesso", corpo).forEach(e => e.remove());
    const a = adessoRoma(), col = $(`.cl-col[data-g="${a.slice(0, 10)}"]`, corpo);
    if (!col) return;
    const l = document.createElement("i"); l.className = "cl-adesso"; l.style.top = (minuti(a) / 60 * H).toFixed(1) + "px"; l.title = "Adesso: " + a.slice(11); col.append(l);
  }

  // ---- vista: agenda (elenco)
  function agenda(corpo, voci, p) {
    const og = oggi(); let h = "";
    for (let g = p.dal; g <= p.al; g = piu(g, 1)) {
      const vv = delGiorno(voci, g).sort((a, b) => (pezzo(a, g) || [-1])[0] - (pezzo(b, g) || [-1])[0]);
      if (!vv.length) continue;
      h += `<h3>${esc(giornoLungo(g))}${g === og ? " " + pill("oggi", "verde") : ""}</h3><div class="lista">${vv.map(v => { const pz = pezzo(v, g);
        return `<button class="cl-riga" data-k="${esc(v.chiave)}"><time>${pz ? `${g === v.gi ? hhmm(pz[0]) : "…"}–${g === v.gf ? (pz[1] >= 1440 ? "24:00" : hhmm(pz[1])) : "…"}` : "tutto il giorno"}</time><i class="cl-c ${esc(v.colore)}"></i><span class="cresce"><b>${esc(v.titolo)}</b><small class="mut">${esc([nomeTipo(v.tipo), v.persona, v.luogo].filter(Boolean).join(" · "))}</small></span></button>`; }).join("")}</div>`;
    }
    corpo.innerHTML = h ? `<div class="card cl-ag">${h}</div>` : `<div class="card">${vuoto(`Niente in calendario dal ${giornoCorto(p.dal)} al ${giornoCorto(p.al)}`, S.dati.voci.length ? "Con questi filtri non resta nessuna voce: riaccendi un tipo qui sopra." : "Le voci arrivano da sole dalle altre sezioni (appuntamenti, assemblee, scadenze…). Con «Nuova voce» blocchi una fascia o scrivi una nota.")}</div>`;
  }

  // ---- disegno della pagina
  function mostra() {
    const m = S.m, corpo = $("#cl-corpo", m); if (!corpo || !S.dati) return;
    clearInterval(S.orologio);
    const p = periodo(), voci = visibili();
    $("#cl-per", m).textContent = titoloPeriodo(p);
    $$("#cl-viste button", m).forEach(b => { const on = b.dataset.vista === S.vista; b.classList.toggle("on", on); b.setAttribute("aria-selected", on); });
    const presenti = S.dati.tipi.filter(t => t.presente), nSpenti = presenti.filter(t => S.spenti.has(t.id)).length;
    $("#cl-filtri", m).classList.toggle("aperti", S.filtriAperti);
    // sul telefono i tipi stanno dietro al bottone «Filtri», così il calendario resta in alto
    $("#cl-filtri", m).innerHTML = `<button class="b cl-fa" id="cl-fa" aria-expanded="${S.filtriAperti}" aria-controls="cl-chips">Filtri${nSpenti ? ` · ${nSpenti === 1 ? "1 spento" : nSpenti + " spenti"}` : ""}</button>`
      + `<div class="cl-chips" id="cl-chips">${presenti.map(t => `<button class="cl-f ${esc(t.colore)}" data-tipo="${esc(t.id)}" aria-pressed="${!S.spenti.has(t.id)}"><i></i>${esc(t.nome)}</button>`).join("")}</div>`
      + `<select id="cl-persona" aria-label="Filtra per persona"><option value="">Tutte le persone</option>${S.dati.persone.map(u => `<option value="${u.id}" ${String(u.id) === S.persona ? "selected" : ""}>${esc(u.nome)}${u.id === S.dati.io ? " (io)" : ""}</option>`).join("")}</select>`;
    $$("[data-tipo]", m).forEach(b => b.onclick = () => { const t = b.dataset.tipo; if (S.spenti.has(t)) S.spenti.delete(t); else S.spenti.add(t); ricorda(); mostra(); });
    $("#cl-fa", m).onclick = () => { S.filtriAperti = !S.filtriAperti; mostra(); };
    $("#cl-persona", m).onchange = e => { S.persona = e.target.value; ricorda(); mostra(); };
    const q = new URLSearchParams({dal: p.dal, al: p.al, tipi: S.dati.tipi.filter(t => !S.spenti.has(t.id)).map(t => t.id).join(",")}); if (S.persona) q.set("persona", S.persona);
    $("#cl-esp", m).href = "/api/calendario/esporta.ics?" + q;
    if (S.vista === "mese") mese(corpo, voci, p); else if (S.vista === "agenda") agenda(corpo, voci, p); else griglia(corpo, voci, p);
    const nota = $("#cl-nota", m), tolte = S.dati.voci.length - voci.length;
    nota.textContent = S.vista === "agenda" ? "" : !S.dati.voci.length ? "In questo periodo non c’è niente. Le voci arrivano da sole dalle altre sezioni; con «Nuova voce» blocchi una fascia o scrivi una nota."
      : tolte ? `${tolte === 1 ? "Una voce nascosta" : tolte + " voci nascoste"} dai filtri.` : "";
    if (S.persona) nota.textContent += (nota.textContent ? " " : "") + "Con una persona scelta si vedono le sue voci e quelle che riguardano tutta la sede.";
    $$("[data-k]", corpo).forEach(b => b.onclick = e => { e.stopPropagation(); const v = S.dati.voci.find(x => x.chiave === b.dataset.k); if (v) dettagli(v); });
    $$("[data-giorno]", corpo).forEach(b => b.onclick = e => { e.stopPropagation(); apriGiorno(b.dataset.giorno); });
  }
  function apriGiorno(g) { S.cursore = g; S.vista = "giorno"; ricorda(); carica(); }
  async function carica() {
    const m = S.m, giro = ++S.giro, p = periodo();
    const r = await api(`/api/calendario?dal=${p.dal}&al=${p.al}`);
    if (giro !== S.giro || !document.body.contains(m) || !$("#cl-corpo", m)) return;
    if (r.errore) { $("#cl-corpo", m).innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; }
    r.voci.forEach(prepara); S.dati = r; mostra();
  }

  // ---- finestra con i dettagli di una voce
  function dettagli(v) {
    const mia = !!v.propria, dest = App.viste[v.vista], rip = {settimana: "Ogni settimana", mese: "Ogni mese"}[v.ripeti];
    const d = dialogo(`<div class="barra"><h2 style="min-width:0;overflow-wrap:anywhere">${esc(v.titolo)}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p style="margin:0 0 12px">${pill(nomeTipo(v.tipo), {verde: "verde", oro: "oro", rosso: "rosso", blu: "blu"}[v.colore] || "")} ${v.stato ? pill(v.stato) : ""}</p>
      <dl><dt>Quando</dt><dd>${esc(quando(v))}</dd>${rip ? `<dt>Si ripete</dt><dd>${esc(rip)}${v.propria.ripeti_fino ? ` fino al ${esc(giornoCorto(v.propria.ripeti_fino))} ${esc(v.propria.ripeti_fino.slice(0, 4))}` : ""}</dd>` : ""}
      ${v.persona ? `<dt>Chi</dt><dd>${esc(v.persona)}</dd>` : mia ? `<dt>Chi</dt><dd>Tutta la sede</dd>` : ""}${v.luogo ? `<dt>Dove</dt><dd>${esc(v.luogo)}</dd>` : ""}${v.dettaglio ? `<dt>${mia ? "Note" : "Dettagli"}</dt><dd style="white-space:pre-wrap">${esc(v.dettaglio)}</dd>` : ""}</dl>
      ${mia ? "" : `<p class="mut" style="margin:12px 0 0;font-size:13.5px">Qui si guarda soltanto: per cambiarla, aprila nella sua sezione.</p>`}
      <div class="barra" style="margin:16px 0 0">${mia ? `<button class="b p" id="cl-mod">Modifica</button><button class="b r" id="cl-eli">Elimina</button>` : dest ? `<button class="b p" id="cl-apri">Apri in «${esc(dest.titolo)}»</button>` : ""}<span class="spazio"></span><button class="b" data-chiudi>Chiudi</button></div>`);
    if (mia) {
      $("#cl-mod", d).onclick = () => scheda(v.propria);
      $("#cl-eli", d).onclick = async () => {
        if (!await conferma(v.ripeti ? `Eliminare «${v.titolo}»? Si ripete: spariscono tutte le sue date, passate e future.` : `Eliminare «${v.titolo}»?`, "Elimina")) return;
        const r = await api("/api/calendario/voci/" + v.propria.id, {method: "DELETE"});
        if (r.errore) return avviso(r.errore, "rosso");
        chiudi(); avviso("Voce eliminata"); carica();
      };
    } else if (dest) $("#cl-apri", d).onclick = () => { chiudi(); App.vai(v.vista, v.par); };
  }

  // ---- finestra per scrivere o cambiare una fascia bloccata o una nota
  function scheda(x = {}) {
    const nuova = !x.id, c = S.dati.colori, v = {tipo: "fascia", titolo: "", data: S.vista === "giorno" ? S.cursore : oggi(), ora: "09:00", ora_fine: "10:00", colore: "verde", ripeti: "", note: "", ...x};
    const tutto = !!v.tutto_giorno;
    const d = dialogo(`<div class="barra"><h2>${nuova ? "Nuova voce" : "Modifica la voce"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p class="sotto" style="margin-bottom:12px">Una <b>fascia bloccata</b> segna un tempo in cui non si è disponibili (ferie, riunioni, permessi). Una <b>nota</b> è un promemoria con una data.${nuova ? "" : v.ripeti ? " Questa voce si ripete: le modifiche valgono per tutte le sue date." : ""}</p>
      <div class="campi" id="cl-campi">
        <label class="tutta">Titolo<input type="text" name="titolo" maxlength="140" value="${esc(v.titolo)}" placeholder="Per esempio: Riunione di segreteria"></label>
        <label>Tipo<select name="tipo"><option value="fascia" ${v.tipo === "fascia" ? "selected" : ""}>Fascia bloccata</option><option value="nota" ${v.tipo === "nota" ? "selected" : ""}>Nota</option></select></label>
        <label>Persona<select name="utente_id"><option value="">Tutta la sede</option>${S.dati.persone.map(u => `<option value="${u.id}" ${u.id === v.utente_id ? "selected" : ""}>${esc(u.nome)}</option>`).join("")}</select></label>
        <label class="tutta" style="display:flex;gap:8px;align-items:center;color:var(--ink);font-size:15px"><input type="checkbox" name="tutto_giorno" ${tutto ? "checked" : ""} style="width:auto;margin:0"> Tutto il giorno</label>
        <label>Comincia il<input type="date" name="data" value="${esc(v.data)}"></label>
        <label data-ora>Alle<input type="time" name="ora" value="${esc(v.ora || "09:00")}"></label>
        <label>Finisce il<input type="date" name="data_fine" value="${esc(v.data_fine || v.data)}"></label>
        <label data-ora>Alle<input type="time" name="ora_fine" value="${esc(v.ora_fine || "10:00")}"></label>
        <label>Si ripete<select name="ripeti">${Object.entries(S.dati.ripeti).map(([k, t]) => `<option value="${esc(k)}" ${k === v.ripeti ? "selected" : ""}>${esc(t)}</option>`).join("")}</select></label>
        <label data-fino>Fino al (vuoto = sempre)<input type="date" name="ripeti_fino" value="${esc(v.ripeti_fino || "")}"></label>
        <label>Colore<select name="colore">${Object.entries(c).map(([k, t]) => `<option value="${esc(k)}" ${k === v.colore ? "selected" : ""}>${esc(t)}</option>`).join("")}</select></label>
        <label class="tutta">Note (le vede solo il team)<textarea name="note" maxlength="1000" style="min-height:64px">${esc(v.note || "")}</textarea></label>
      </div>
      <div class="barra" style="margin:14px 0 0"><button class="b p" id="cl-salva">${nuova ? "Aggiungi" : "Salva"}</button><button class="b" data-chiudi>Annulla</button><span class="err" id="cl-err" role="alert"></span></div>`);
    const campo = n => $(`[name=${n}]`, d);
    const aggiorna = () => { const t = campo("tutto_giorno").checked; $$("[data-ora]", d).forEach(e => e.hidden = t); $("[data-fino]", d).hidden = !campo("ripeti").value; };
    campo("tutto_giorno").onchange = aggiorna; campo("ripeti").onchange = aggiorna; aggiorna();
    // se si sposta l'inizio oltre la fine, la fine lo segue
    campo("data").onchange = () => { if (campo("data_fine").value < campo("data").value) campo("data_fine").value = campo("data").value; };
    $("#cl-salva", d).onclick = async () => {
      const j = modulo($("#cl-campi", d)); if (!nuova) j.id = v.id;
      const b = $("#cl-salva", d); b.disabled = true;
      const r = await api("/api/calendario/voci", {json: j}); b.disabled = false;
      if (r.errore) { $("#cl-err", d).textContent = r.errore; return; }
      chiudi(); avviso(nuova ? "Voce aggiunta" : "Voce salvata"); carica();
    };
    if (nuova) campo("titolo").focus();
  }

  // ---- finestra dell'indirizzo iCal personale
  async function ical() {
    const disegna = f => {
      const d = dialogo(`<div class="barra"><h2>Collega il tuo calendario</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
        <p class="sotto" style="margin-bottom:12px">Con un indirizzo personale puoi vedere queste voci dentro Google Calendar, il Calendario di Apple o Outlook: si aggiornano da sole.</p>
        <div class="avviso verde">Fuori da qui escono solo <b>l’orario e il tipo di voce</b>, con un titolo generico come «Appuntamento» o «Assemblea». Mai nomi di soci o di contatti, mai titoli veri, luoghi, note o dettagli delle vertenze. Vale anche per il file di «Esporta .ics».</div>
        ${f.errore ? `<div class="avviso rosso">${esc(f.errore)}</div>` : f.attivo ? `
        <label class="c">Il tuo indirizzo<div class="barra" style="margin:4px 0 0"><input type="text" readonly id="cl-ind-url" value="${esc(f.indirizzo)}" style="flex:1;margin:0"><button class="b" id="cl-copia">Copia</button></div></label>
        <label class="c" style="margin-top:12px">Che cosa ci metto<select id="cl-ambito"><option value="mie" ${f.ambito === "mie" ? "selected" : ""}>Le mie voci e quelle di tutta la sede</option><option value="tutte" ${f.ambito === "tutte" ? "selected" : ""}>Le voci di tutto il team</option></select></label>
        <p class="mut" style="font-size:13.5px;margin:12px 0 0"><b>Google Calendar</b> (dal computer): «Altri calendari» → «+» → «Da URL», incolla l’indirizzo. <b>iPhone</b>: Impostazioni → Calendario → Account → Aggiungi account → Altro → «Aggiungi calendario sottoscritto». Ci sono gli ultimi ${f.giorni_indietro} giorni e i prossimi ${f.giorni_avanti}. Google lo rilegge ogni qualche ora: una voce nuova può arrivare più tardi.</p>
        <p class="mut" style="font-size:13.5px;margin:8px 0 0">Chi ha l’indirizzo vede quegli orari senza password: non darlo ad altri. Se è finito in mani sbagliate, rigeneralo: quello vecchio smette subito di funzionare.</p>
        <div class="barra" style="margin:16px 0 0"><button class="b" id="cl-rig">Rigenera l’indirizzo</button><button class="b r" id="cl-spegni">Spegni</button><span class="spazio"></span><button class="b" data-chiudi>Chiudi</button></div>`
        : `<p>Non hai ancora un indirizzo. Lo crei con un clic e lo puoi spegnere quando vuoi.</p><div class="barra" style="margin:16px 0 0"><button class="b p" id="cl-crea">Crea il mio indirizzo</button><button class="b" data-chiudi>Chiudi</button></div>`}`);
      const comando = async (j, fatto) => { const r = await api("/api/calendario/feed", {json: j}); if (r.errore) return avviso(r.errore, "rosso"); disegna(r); if (fatto) avviso(fatto); };
      if ($("#cl-crea", d)) $("#cl-crea", d).onclick = () => comando({azione: "crea"}, "Indirizzo creato");
      if (!f.attivo) return;
      $("#cl-copia", d).onclick = async () => { try { await navigator.clipboard.writeText(f.indirizzo); avviso("Indirizzo copiato"); } catch (e) { $("#cl-ind-url", d).select(); avviso("Seleziona l’indirizzo e copialo a mano"); } };
      $("#cl-ambito", d).onchange = e => comando({azione: "ambito", ambito: e.target.value}, "Scelta salvata");
      $("#cl-rig", d).onclick = async () => { if (await conferma("Rigenerare l’indirizzo? Quello vecchio smette di funzionare: andrà rimesso nei calendari dove l’avevi aggiunto.", "Rigenera")) comando({azione: "rigenera"}, "Indirizzo nuovo pronto"); };
      $("#cl-spegni", d).onclick = async () => { if (await conferma("Spegnere l’indirizzo? I calendari esterni non riceveranno più niente.", "Spegni")) comando({azione: "spegni"}, "Indirizzo spento"); };
    };
    disegna(await api("/api/calendario/feed"));
  }

  App.registra("calendario", {titolo: "Calendario", gruppo: "", ordine: 4, soloTeam: true,
    async disegna(m, par) {
      const r = leggi();
      if (!S.cursore) { S.spenti = new Set(Array.isArray(r.spenti) ? r.spenti : []); S.persona = typeof r.persona === "string" ? r.persona : ""; }
      // sul telefono si parte sempre dall'elenco; su schermo largo dall'ultima vista usata
      if (!S.cursore || !S.vista) S.vista = telefono() ? "agenda" : VISTE.some(x => x[0] === r.vista) ? r.vista : "mese";
      if (/^\d{4}-\d{2}-\d{2}$/.test(par || "") && !isNaN(D(par))) { S.cursore = par; S.vista = "giorno"; }
      if (!S.cursore) S.cursore = oggi();
      S.m = m; S.dati = null;
      m.innerHTML = `<h1>Calendario</h1><p class="sotto">Tutto ciò che ha una data, in un solo posto: appuntamenti, assemblee, incontri al tavolo, scadenze, contenuti in uscita. Qui si guarda; per cambiare una voce la apri nella sua sezione. Le fasce bloccate e le note si scrivono qui.</p>
        <div class="barra cl-barra"><button class="b" id="cl-oggi">Oggi</button><button class="b cl-fr" id="cl-ind" aria-label="Indietro">‹</button><button class="b cl-fr" id="cl-av" aria-label="Avanti">›</button><h2 id="cl-per" aria-live="polite"></h2><span class="spazio"></span>
          <button class="b p" id="cl-nuova">Nuova voce</button><a class="b" id="cl-esp" href="#" download>Esporta .ics</a><button class="b" id="cl-ical">Collega calendario</button></div>
        <div class="schede" id="cl-viste" role="tablist">${VISTE.map(([k, t]) => `<button role="tab" data-vista="${k}">${t}</button>`).join("")}</div>
        <div class="barra cl-filtri" id="cl-filtri"></div>
        <div id="cl-corpo"><p class="mut">Carico…</p></div><p class="mut cl-nota" id="cl-nota"></p>`;
      $("#cl-oggi", m).onclick = () => { S.cursore = oggi(); carica(); };
      $("#cl-ind", m).onclick = () => sposta(-1); $("#cl-av", m).onclick = () => sposta(1);
      $$("#cl-viste button", m).forEach(b => b.onclick = () => { S.vista = b.dataset.vista; ricorda(); carica(); });
      $("#cl-nuova", m).onclick = () => S.dati && scheda();
      $("#cl-ical", m).onclick = ical;
      await carica();
    }});
})();
