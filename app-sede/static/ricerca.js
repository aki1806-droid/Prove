// Ricerca universale: una tavolozza di comandi (Ctrl+K, ⌘K oppure «/») per trovare pagine, azioni e contenuti.
"use strict";
(() => {
  const {$, $$, esc, api, io} = App;
  const MAC = /Mac|iPhone|iPad/.test(navigator.platform || "");
  App.icone.ricerca = "M11 18a7 7 0 1 0 0-14 7 7 0 0 0 0 14zM20 20l-4-4";
  const FRECCIA = "M5 12h14M13 6l6 6-6 6", OROLOGIO = "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM12 7v5l3 2", LAMPO = "M13 2L4 14h7l-1 8 9-12h-7z";
  const svg = d => `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;

  const stile = document.createElement("style");
  stile.textContent = `
#rc_dlg{width:min(640px,calc(100vw - 20px));max-width:none;margin:11vh auto auto;padding:0;border-radius:16px;overflow:hidden;max-height:none}
#rc_dlg::backdrop{background:color-mix(in srgb,var(--ink) 42%,transparent)}
#rc_dlg[open]{display:flex;flex-direction:column;animation:rc-entra .14s ease-out}
@keyframes rc-entra{from{opacity:0;transform:translateY(-8px) scale(.985)}to{opacity:1;transform:none}}
.rc-testa{display:flex;align-items:center;gap:10px;padding:12px 14px;border-bottom:1px solid var(--bordo);color:var(--mut)}
.rc-testa input{flex:1;min-width:0;border:0;background:none;font:inherit;font-size:17px;color:var(--ink);padding:4px 0;outline:none}
.rc-testa input::-webkit-search-cancel-button{display:none}
.rc-tasto{font:600 11.5px/1 Inter,system-ui,sans-serif;color:var(--mut);background:var(--grigio2);border:1px solid var(--bordo);border-bottom-width:2px;border-radius:6px;padding:4px 6px;white-space:nowrap}
button.rc-tasto{cursor:pointer}button.rc-tasto:hover{color:var(--ink)}
#rc_lista{overflow-y:auto;max-height:min(56vh,460px);padding:6px;overscroll-behavior:contain;scroll-padding:36px 0 8px}
.rc-g{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--mut);font-weight:600;padding:10px 10px 4px;display:flex;justify-content:space-between;gap:8px}
.rc-g button{border:0;background:none;font:inherit;color:var(--mut);cursor:pointer;text-transform:none;letter-spacing:0;padding:0}.rc-g button:hover{color:var(--verde)}
.rc-v{display:flex;align-items:center;gap:11px;padding:8px 10px;border-radius:10px;cursor:pointer;min-height:44px}
.rc-v .rc-i{flex:none;width:32px;height:32px;border-radius:9px;display:grid;place-items:center;background:var(--grigio2);color:var(--mut)}
.rc-v .rc-t{flex:1;min-width:0}.rc-v b{display:block;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rc-v small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:12.5px;line-height:1.35}
.rc-v .rc-d{flex:none;font-size:12px;color:var(--mut);opacity:0}
.rc-v[aria-selected=true]{background:var(--verde2)}.rc-v[aria-selected=true] .rc-i{background:var(--card);color:var(--verde)}.rc-v[aria-selected=true] .rc-d{opacity:1}
.rc-v mark{background:var(--oro2);color:inherit;border-radius:3px;padding:0 1px}
.rc-nulla{padding:30px 16px;text-align:center;color:var(--mut)}.rc-nulla b{display:block;color:var(--ink);margin-bottom:2px}
.rc-piede{display:flex;gap:14px;align-items:center;padding:8px 14px;border-top:1px solid var(--bordo);font-size:12.5px;color:var(--mut);background:var(--bg)}
.rc-piede span{display:inline-flex;gap:5px;align-items:center}.rc-piede .rc-stato{margin-left:auto}
.rc-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
@media(max-width:600px){#rc_dlg{margin:8px auto auto;width:calc(100vw - 16px)}#rc_lista{max-height:calc(100dvh - 150px)}.rc-piede span.rc-pc{display:none}.rc-v .rc-d{display:none}.rc-testa input{font-size:16px}}
@media(prefers-reduced-motion:reduce){#rc_dlg[open]{animation:none}}`;
  document.head.append(stile);

  // ---------------------------------------------------------------- che cosa si può fare senza chiedere al server
  // Un'azione porta a una vista e, se serve, preme il comando giusto appena compare (il primo selettore che esiste).
  const AZIONI = [
    {t: "Nuovo contatto", v: "contatti", clic: ["#ct_nuovo", "#v_nuovo"], team: 1, k: "aggiungi persona crea"},
    {t: "Importa contatti da un file", v: "contatti", clic: ["#ct_imp", "#v_imp"], team: 1, k: "excel csv elenco carica"},
    {t: "Nuova attività per il team", v: "attivita", fuoco: ["#m form input[type=text]", "#m input[type=text]"], team: 1, k: "cosa da fare promemoria compito"},
    {t: "Nuovo corso", v: "corsi", clic: ["#cz_nuovo", "#cz_nuovo2"], team: 1, k: "crea lezione formazione"},
    {t: "I miei corsi", v: "corsi", par: "miei", soci: 1, k: "iscritto riprendi lezioni"},
    {t: "Scrivi un post", v: "community", fuoco: ["#cm_nuovo textarea"], k: "pubblica messaggio bacheca"},
    {t: "Segnalazioni della community", v: "community", par: "segnalazioni", team: 1, k: "moderazione contenuti segnalati"},
    {t: "Nuovo sondaggio", v: "sondaggi", par: "nuovo", team: 1, k: "crea domande voto"},
    {t: "Nuova assemblea o evento", v: "assemblee", clic: ["#as_nuovo"], team: 1, k: "crea riunione convocazione incontro"},
    {t: "Registra la mia presenza con il codice", v: "assemblee", fuoco: ["#as_cod"], soci: 1, k: "assemblea codice sala qr"},
    {t: "Ore di assemblea dell’anno", v: "assemblee", par: "ore", team: 1, k: "tetto permessi"},
    {t: "Nuova trattativa", v: "tavolo", clic: ["#tv_nuova"], team: 1, k: "crea tavolo incontro"},
    {t: "Carica un documento", v: "documenti", clic: ["#dnuovo", "#dprimo"], team: 1, k: "pdf contratto accordo archivio"},
    {t: "Cerca dentro i documenti", v: "documenti", fuoco: ["#dq"], k: "testo pagina contratto"},
    {t: "Nuovo contenuto in regia", v: "regia", clic: ["#rnuovo"], team: 1, k: "video post newsletter idea"},
    {t: "Nuova automazione", v: "automazioni", clic: ["#au_nuova"], team: 1, k: "crea ricetta innesco"},
    {t: "Cambia la password", v: "profilo", fuoco: ["[name=vecchia]"], k: "sicurezza accesso"},
    {t: "Copia il link d’invito", v: "profilo", clic: ["#invc"], team: 1, k: "invita soci registrazione"},
    {t: "Apri la guida", v: "guida", k: "aiuto come si fa istruzioni"},
    {t: "Fammi vedere questa pagina", fa: () => App.guida && App.guida.giro(), se: () => !!App.guida, k: "guida giro tour aiuto"},
    {t: "Tutte le notifiche", v: "notifiche", k: "campanella avvisi"},
    {t: "Esci dalla piattaforma", fa: () => { location.href = "/esci"; }, k: "logout disconnetti chiudi sessione"},
  ];
  const norm = s => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  const parole = q => norm(q).split(/\s+/).filter(Boolean).slice(0, 6);
  const vistaOk = id => { const v = App.viste[id]; return !!v && App.permessa(v); };

  function locali() {
    const viste = Object.values(App.viste).filter(v => App.permessa(v) && (!v.nascosta || v.id === "notifiche")).sort((a, b) => a.ordine - b.ordine)
      .map(v => ({tipo: "vista", titolo: "Vai a " + v.titolo, cerca: norm(v.titolo + " " + (v.gruppo || "")), icona: App.icone[v.id], sotto: v.gruppo || "", detto: "Apri", fa: () => App.vai(v.id)}));
    const azioni = AZIONI.filter(a => (!a.v || vistaOk(a.v)) && (!a.team || io.team) && (!a.soci || !io.team) && (!a.se || a.se()))
      .map(a => ({tipo: "azione", titolo: a.t, cerca: norm(a.t + " " + (a.k || "")), icona: a.v ? App.icone[a.v] : LAMPO, sotto: a.v ? App.viste[a.v].titolo : "", detto: "Esegui", fa: () => esegui(a)}));
    return {viste, azioni};
  }
  // Va alla vista e aspetta che il comando compaia (la pagina si disegna dopo una chiamata al server).
  function esegui(a) {
    if (a.fa) return a.fa();
    App.vai(a.v, a.par);
    const cerca = a.clic || a.fuoco; if (!cerca) return;
    const fine = Date.now() + 4000;
    (function prova() {
      const e = cerca.map(s => $(s)).find(x => x && x.getClientRects().length);
      if (e) { if (a.clic) e.click(); else { e.focus(); e.scrollIntoView({block: "center"}); } return; }
      if (Date.now() < fine) setTimeout(prova, 80);
    })();
  }

  // ---------------------------------------------------------------- ricerche recenti (solo in questo browser)
  const CHIAVE = "sede_ricerche_" + io.id;
  function recenti() { try { const v = JSON.parse(localStorage.getItem(CHIAVE) || "[]"); return Array.isArray(v) ? v.filter(x => typeof x === "string").slice(0, 6) : []; } catch (e) { return []; } }
  function ricorda(q) { q = q.trim(); if (q.length < 2) return; try { localStorage.setItem(CHIAVE, JSON.stringify([q, ...recenti().filter(x => norm(x) !== norm(q))].slice(0, 6))); } catch (e) { /* memoria piena o spenta: si va avanti senza */ } }
  function dimentica() { try { localStorage.removeItem(CHIAVE); } catch (e) { /* niente */ } }

  // Mette in evidenza le parole cercate. Il testo passa da esc() pezzo per pezzo: niente HTML arriva dal server tale e quale.
  function evid(t, pp) {
    t = String(t ?? ""); if (!pp.length) return esc(t);
    const base = norm(t); if (base.length !== t.length) return esc(t);   // caratteri che cambiano lunghezza: meglio nessuna evidenza che una sbagliata
    const segni = new Array(t.length).fill(false);
    pp.forEach(p => { let i = -1; while (p && (i = base.indexOf(p, i + 1)) >= 0) for (let k = i; k < i + p.length; k++) segni[k] = true; });
    let fuori = "", da = 0;
    for (let i = 1; i <= t.length; i++) if (i === t.length || segni[i] !== segni[da]) { const pezzo = esc(t.slice(da, i)); fuori += segni[da] ? `<mark>${pezzo}</mark>` : pezzo; da = i; }
    return fuori;
  }

  // ---------------------------------------------------------------- la finestra
  let dlg, campo, lista, stato, voci = [], scelta = 0, giro = 0, attesa = 0, remoti = [], ultimaQ = "", carico = false;
  function costruisci() {
    dlg = document.createElement("dialog"); dlg.id = "rc_dlg"; dlg.setAttribute("aria-label", "Cerca nella piattaforma");
    dlg.innerHTML = `<div class="rc-testa">${svg(App.icone.ricerca)}
        <input type="search" id="rc_q" placeholder="Cerca una pagina, una persona, un documento…" autocomplete="off" spellcheck="false" enterkeyhint="search"
          role="combobox" aria-expanded="true" aria-controls="rc_lista" aria-autocomplete="list" aria-label="Cerca nella piattaforma">
        <button type="button" class="rc-tasto" id="rc_esc" aria-label="Chiudi la ricerca">Esc</button></div>
      <div id="rc_lista" role="listbox" aria-label="Risultati"></div>
      <div class="rc-piede"><span class="rc-pc"><kbd class="rc-tasto">↑</kbd><kbd class="rc-tasto">↓</kbd> per scorrere</span><span class="rc-pc"><kbd class="rc-tasto">Invio</kbd> per aprire</span>
        <span class="rc-stato" id="rc_stato"></span></div><div class="rc-sr" role="status" aria-live="polite" id="rc_voce"></div>`;
    document.body.append(dlg);
    campo = $("#rc_q", dlg); lista = $("#rc_lista", dlg); stato = $("#rc_stato", dlg);
    $("#rc_esc", dlg).onclick = () => dlg.close();
    dlg.addEventListener("click", e => { if (e.target === dlg) dlg.close(); });   // tocco fuori dal riquadro
    campo.addEventListener("input", () => { ridisegna(); clearTimeout(attesa); attesa = setTimeout(chiedi, 150); });
    campo.addEventListener("keydown", tasti);
    lista.addEventListener("click", e => { const b = e.target.closest("[data-dimentica]"); if (b) { dimentica(); ridisegna(); campo.focus(); return; }
      const v = e.target.closest(".rc-v"); if (v) scegli(+v.dataset.n); });
    lista.addEventListener("mousemove", e => { const v = e.target.closest(".rc-v"); if (v && +v.dataset.n !== scelta) segna(+v.dataset.n, false); });
  }
  function apri(testo) {
    if (!dlg) costruisci();
    if (dlg.open) { campo.focus(); campo.select(); return; }
    if (document.querySelector("dialog[open]")) return;      // c'è già una finestra aperta: non le si passa sopra
    campo.value = testo || ""; remoti = []; ultimaQ = ""; carico = false; ridisegna();
    dlg.showModal(); campo.focus(); if (campo.value) chiedi();
  }
  function tasti(e) {
    if (e.key === "ArrowDown" || e.key === "ArrowUp") { e.preventDefault(); if (voci.length) segna((scelta + (e.key === "ArrowDown" ? 1 : voci.length - 1)) % voci.length, true); }
    else if (e.key === "Home" && voci.length && !campo.value) { e.preventDefault(); segna(0, true); }
    else if (e.key === "End" && voci.length && !campo.value) { e.preventDefault(); segna(voci.length - 1, true); }
    else if (e.key === "Enter") { e.preventDefault(); if (voci.length) scegli(scelta); }
    else if (e.key === "Escape") { e.preventDefault(); dlg.close(); }      // in un campo di ricerca il browser, al primo Esc, svuoterebbe solo il testo
  }
  function segna(n, scorri) {
    scelta = n; $$(".rc-v", lista).forEach(v => v.setAttribute("aria-selected", +v.dataset.n === n));
    const v = $(`#rc_o${n}`, lista); if (v) { campo.setAttribute("aria-activedescendant", v.id); if (scorri) v.scrollIntoView({block: "nearest"}); } else campo.removeAttribute("aria-activedescendant");
  }
  function scegli(n) {
    const v = voci[n]; if (!v) return;
    if (v.tipo === "recente") { campo.value = v.titolo; ridisegna(); chiedi(); campo.focus(); return; }
    if (v.tipo === "trovato") ricorda(campo.value);
    dlg.close(); v.fa();
  }
  function ridisegna() {
    const q = campo.value.trim(), pp = parole(q), L = locali(); let gruppi = [];
    if (!pp.length) {
      const r = recenti();
      if (r.length) gruppi.push({titolo: "Ricerche recenti", extra: `<button type="button" data-dimentica>Cancella</button>`, voci: r.map(t => ({tipo: "recente", titolo: t, icona: OROLOGIO, sotto: "", detto: "Ripeti"}))});
      gruppi.push({titolo: "Azioni rapide", voci: L.azioni.slice(0, 6)}, {titolo: "Vai a", voci: L.viste});
    } else {
      const ok = x => pp.every(p => x.cerca.includes(p)), prima = (a, b) => (b.cerca.startsWith(pp[0]) ? 1 : 0) - (a.cerca.startsWith(pp[0]) ? 1 : 0);
      const az = L.azioni.filter(ok).sort(prima).slice(0, 6), vi = L.viste.filter(ok).sort(prima).slice(0, 6);
      if (vi.length) gruppi.push({titolo: "Pagine", voci: vi}); if (az.length) gruppi.push({titolo: "Azioni", voci: az});
      if (norm(q) === norm(ultimaQ)) remoti.forEach(g => gruppi.push({titolo: g.titolo, voci: g.voci.map(x => { const [id, ...r] = x.vista.split("/");
        return {tipo: "trovato", titolo: x.titolo, sotto: x.sotto, icona: App.icone[g.icona], detto: "Apri", fa: () => App.vai(id, r.join("/"))}; })}));
    }
    gruppi = gruppi.filter(g => g.voci.length); voci = gruppi.flatMap(g => g.voci);
    let n = 0;
    lista.innerHTML = gruppi.map(g => `<div role="group" aria-label="${esc(g.titolo)}"><div class="rc-g" aria-hidden="true"><span>${esc(g.titolo)}</span>${g.extra || ""}</div>${g.voci.map(v => { const i = n++;
      return `<div class="rc-v" role="option" id="rc_o${i}" data-n="${i}" aria-selected="false"><span class="rc-i">${svg(v.icona || FRECCIA)}</span><span class="rc-t"><b>${evid(v.titolo, pp)}</b>${v.sotto ? `<small class="mut">${evid(v.sotto, pp)}</small>` : ""}</span><span class="rc-d">${esc(v.detto || "")} ↵</span></div>`; }).join("")}</div>`).join("")
      || `<div class="rc-nulla"><b>${carico || norm(q) !== norm(ultimaQ) ? "Cerco…" : `Niente per «${esc(q)}»`}</b>${carico || norm(q) !== norm(ultimaQ) ? "" : "Prova con meno parole, o con un pezzo del nome."}</div>`;
    segna(0, false);
    stato.textContent = carico ? "Cerco…" : pp.length && voci.length ? (voci.length === 1 ? "1 risultato" : voci.length + " risultati") : "";
    if (!carico) $("#rc_voce", dlg).textContent = pp.length ? (voci.length ? stato.textContent : "Nessun risultato") : "";
  }
  async function chiedi() {
    const q = campo.value.trim(), mio = ++giro;
    if (q.length < 2) { remoti = []; ultimaQ = q; carico = false; ridisegna(); return; }
    carico = true; stato.textContent = "Cerco…";
    const r = await api("/api/ricerca?q=" + encodeURIComponent(q));
    if (mio !== giro) return;               // nel frattempo è stato scritto altro: questa risposta è vecchia
    carico = false; remoti = r.errore ? [] : r.gruppi; ultimaQ = q; ridisegna();
    if (r.errore) stato.textContent = r.errore;
  }

  // ---------------------------------------------------------------- comandi per aprirla
  App.attrezzo("ricerca", {titolo: `Cerca (${MAC ? "⌘K" : "Ctrl+K"})`, ordine: 10, azione: () => apri()});
  document.addEventListener("keydown", e => {
    if ((e.ctrlKey || e.metaKey) && !e.altKey && !e.shiftKey && e.key.toLowerCase() === "k") { e.preventDefault(); if (dlg && dlg.open) dlg.close(); else apri(); return; }
    if (e.key === "/" && !e.ctrlKey && !e.metaKey && !e.altKey) {
      const t = e.target; if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName))) return;
      if (document.querySelector("dialog[open]")) return;
      e.preventDefault(); apri();
    }
  });
  App.ricerca = {apri};
})();
