// Corsi — catalogo, pagina del corso, lezione, quiz e certificato per chi studia; struttura, quiz e andamento per il team.
// Indirizzi: #corsi (catalogo) · #corsi/miei · #corsi/c/ID (corso) · #corsi/l/ID (lezione) · #corsi/q/ID (quiz)
// solo team: #corsi/c/ID/andamento · #corsi/c/ID/dirette · #corsi/c/ID/commenti · #corsi/c/ID/anteprima · #corsi/m/ID (modifica lezione)
//            #corsi/qm/CORSO/LEZIONE (modifica quiz, 0 = finale) · #corsi/cruscotto · #corsi/iscritti · #corsi/p/CONTATTO (una persona)
//            #corsi/valutazioni · #corsi/commenti
"use strict";
(() => {
  const {$, $$, esc, api, io, data, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto, iniziali} = App;
  const va = p => App.vai("corsi", p);

  // ------------------------------------------------------------ stile (solo misure e colori già del tema)
  const stile = document.createElement("style");
  stile.textContent = `
.cz-griglia{display:grid;grid-template-columns:repeat(auto-fill,minmax(270px,1fr));gap:16px}
.cz-carta{padding:0;overflow:hidden;display:flex;flex-direction:column;cursor:pointer;margin:0!important;transition:border-color .15s,transform .15s,box-shadow .15s}
.cz-carta:hover,.cz-carta:focus-visible{border-color:var(--verde);transform:translateY(-2px);box-shadow:var(--ombra)}
.cz-cop{aspect-ratio:16/9;position:relative;display:grid;place-items:center;overflow:hidden;background:linear-gradient(135deg,var(--verde),var(--blu))}
.cz-cop.t1{background:linear-gradient(135deg,var(--blu),var(--verde))}.cz-cop.t2{background:linear-gradient(160deg,var(--verde),var(--oro))}
.cz-cop img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.cz-cop b{color:var(--card);font-size:42px;font-weight:800;letter-spacing:-.02em;opacity:.92}
.cz-cop .cz-sopra{position:absolute;top:10px;left:10px;display:flex;gap:6px;flex-wrap:wrap}
.cz-cop .pill{background:var(--card);box-shadow:0 1px 2px rgba(0,0,0,.12)}
.cz-corpo{padding:14px 16px 16px;display:flex;flex-direction:column;gap:8px;flex:1;min-width:0}
.cz-corpo h3{font-size:16.5px;line-height:1.3;overflow-wrap:anywhere}
.cz-corpo p{margin:0;color:var(--mut);font-size:14px;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden}
.cz-meta{color:var(--mut);font-size:13px}
.cz-piede{margin-top:auto;padding-top:6px;display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.cz-eroe{display:grid;grid-template-columns:minmax(0,360px) minmax(0,1fr);gap:22px;align-items:center}
.cz-eroe .cz-cop{border-radius:10px}.cz-eroe h1{overflow-wrap:anywhere}
@media(max-width:760px){.cz-eroe{grid-template-columns:1fr;gap:14px}}
.cz-video{aspect-ratio:16/9;background:var(--ink);border-radius:var(--r);overflow:hidden;margin-bottom:16px}
.cz-video iframe,.cz-video video{width:100%;height:100%;border:0;display:block}
.cz-testo{font-size:16px;line-height:1.7;max-width:70ch;overflow-wrap:anywhere}.cz-testo p{margin:0 0 14px}.cz-testo ul{margin:0 0 14px;padding-left:22px}.cz-testo li{margin:4px 0}
.cz-riga{display:flex;gap:12px;align-items:center;width:100%;padding:11px 8px;border:0;border-bottom:1px solid var(--bordo);background:none;font:inherit;color:inherit;text-align:left;cursor:pointer;min-width:0}
.cz-riga:last-child{border-bottom:0}.cz-riga:hover:not(:disabled){background:var(--grigio2)}.cz-riga:disabled{cursor:default;color:var(--mut)}
.cz-riga.ora{background:var(--verde2);border-radius:8px}.cz-riga .cresce{flex:1;min-width:0;overflow-wrap:anywhere}
.cz-riga .cz-coda{display:flex;gap:6px;align-items:center;flex-wrap:wrap;justify-content:flex-end;color:var(--mut);font-size:13px;white-space:nowrap}
@media(max-width:520px){.cz-riga{flex-wrap:wrap;row-gap:4px}.cz-riga .cresce{flex:1 1 calc(100% - 40px)}.cz-riga .cz-coda{padding-left:34px;justify-content:flex-start}.cz-riga .cz-coda:empty{display:none}}
.cz-st{width:22px;height:22px;border-radius:50%;border:2px solid var(--bordo);flex:none;display:grid;place-items:center;font-size:12px;font-weight:800;color:var(--card);line-height:1}
.cz-st.f{background:var(--verde);border-color:var(--verde)}.cz-st.c{background:var(--grigio2)}.cz-st.q{border-color:var(--oro)}
.cz-lez{display:grid;grid-template-columns:minmax(0,1fr) 330px;gap:22px;align-items:start}
.cz-lato{position:sticky;top:16px;max-height:calc(100vh - 32px);overflow-y:auto}
@media(max-width:1040px){.cz-lez{grid-template-columns:1fr}.cz-lato{position:static;max-height:none}}
.cz-nav{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-top:22px;padding-top:16px;border-top:1px solid var(--bordo)}
.cz-opz{display:flex;gap:10px;align-items:flex-start;padding:11px 12px;border:1px solid var(--bordo);border-radius:10px;margin-top:8px;cursor:pointer;overflow-wrap:anywhere}
.cz-opz input{margin:4px 0 0;flex:none}.cz-opz span{flex:1;min-width:0}
label.cz-opz:hover{border-color:var(--verde)}.cz-opz.g{border-color:var(--verde);background:var(--verde2)}.cz-opz.s{border-color:var(--rosso);background:var(--rosso2)}
div.cz-opz{cursor:default}
.cz-voto{font-size:56px;font-weight:800;line-height:1;letter-spacing:-.03em;font-variant-numeric:tabular-nums}
label.cz-spunta{display:flex!important;align-items:center;gap:8px;color:var(--ink)!important;font-size:15px!important;font-weight:400!important}
.cz-spunta input{width:auto!important;margin:0!important;flex:none}
.cz-fila{display:flex;gap:10px;align-items:center;flex-wrap:wrap;padding:10px 4px;border-bottom:1px solid var(--bordo)}.cz-fila:last-child{border-bottom:0}
.cz-fila .cresce{flex:1 1 180px;min-width:0;overflow-wrap:anywhere}.cz-fila .barra{margin:0}
.cz-risp{display:flex;gap:8px;align-items:center;margin-top:8px}.cz-risp input[type=text]{flex:1;min-width:0}
.cz-festa{text-align:center;padding:26px 16px}.cz-festa .cz-st{width:56px;height:56px;font-size:28px;margin:0 auto 12px}
.cz-comm{display:flex;gap:10px;align-items:flex-start;padding:12px 0;border-bottom:1px solid var(--bordo);min-width:0}.cz-comm:last-child{border-bottom:0}
.cz-comm .cresce{flex:1;min-width:0}.cz-comm p{margin:4px 0 6px;white-space:pre-line;overflow-wrap:anywhere}.cz-comm.n>.cresce>p{color:var(--mut);font-style:italic}
.cz-comm .cz-comm{border-bottom:0;padding:10px 0 0}.cz-comm .barra{margin:0}
.cz-foto{width:64px;height:64px;border-radius:50%;object-fit:cover;flex:none}.cz-foto.avatar{font-size:20px}
.cz-lz{display:flex;gap:10px;align-items:flex-start;padding:8px 2px;border-bottom:1px solid var(--bordo)}.cz-lz:last-child{border-bottom:0}
.cz-lz input{margin:4px 0 0;flex:none;width:18px;height:18px}.cz-lz span{flex:1;min-width:0;overflow-wrap:anywhere}
.cz-su{color:var(--verde);font-weight:600}.cz-giu{color:var(--rosso);font-weight:600}`;
  document.head.append(stile);

  // ------------------------------------------------------------ attrezzi
  const durata = m => !m ? "" : m < 60 ? `${m} min` : `${Math.floor(m / 60)} h${m % 60 ? ` ${m % 60} min` : ""}`;
  const quanti = (n, uno, molti) => `${n} ${n === 1 ? uno : molti}`;
  const cento = (a, b) => b ? Math.round(100 * a / b) : 0;
  const passo = p => p ? (p.tipo === "q" ? "q/" : "l/") + p.id : "";
  const peso = b => b > 1048576 ? (b / 1048576).toFixed(1).replace(".", ",") + " MB" : Math.max(1, Math.round(b / 1024)) + " KB";
  const prog = (p, oro) => `<div class="prog" role="progressbar" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${p}"><i ${oro ? 'class="oro" ' : ""}style="width:${p}%"></i></div>`;
  const copertina = (c, sopra = "") => `<div class="cz-cop t${c.id % 3}">${c.cover ? `<img src="/api/corsi/file/cover/${c.id}?v=${encodeURIComponent(c.aggiornato)}" alt="" loading="lazy">` : `<b aria-hidden="true">${esc(iniziali(c.titolo))}</b>`}${sopra ? `<div class="cz-sopra">${sopra}</div>` : ""}</div>`;
  const riassunto = c => [quanti(c.lezioni ?? c.totale ?? 0, "lezione", "lezioni"), durata(c.minuti), c.certificato ? "con certificato" : ""].filter(Boolean).join(" · ");
  const indietro = (testo, dove) => `<div class="barra"><button class="b g s" data-vai="${esc(dove)}">← ${esc(testo)}</button><span class="spazio"></span><span data-destra class="barra" style="margin:0"></span></div>`;
  const collega = m => $$("[data-vai]", m).forEach(b => b.onclick = e => { e.stopPropagation(); va(b.dataset.vai); });
  const erroreDi = (m, r, dove = "") => { m.innerHTML = `${indietro(dove ? "Torna al corso" : "Tutti i corsi", dove)}<div class="avviso rosso">${esc(r.errore)}</div>`; collega(m); };
  const dataOra = App.dataOra, virgola = v => String(v).replace(".", ",");
  const DIFF = {base: "Livello base", intermedio: "Livello intermedio", avanzato: "Livello avanzato"};
  const schedaPill = c => (DIFF[c.difficolta] ? pill(DIFF[c.difficolta]) : "") + (c.argomento ? pill(c.argomento, "blu") : "") + (c.lingua ? pill("In " + c.lingua.toLowerCase()) : "");
  const https = u => /^https:\/\/[^\s"'<>]+$/i.test(u || "") ? u : "";
  // L'accesso a tempo di un'iscrizione, in una pillola (vuota se è attivo e senza scadenza).
  const accessoPill = a => !a ? "" : a.stato === "scaduto" ? pill("Accesso scaduto il " + data(a.fino), "rosso") : a.stato === "revocato" ? pill("Accesso sospeso", "rosso")
    : a.stato === "non_iniziato" ? pill("Si apre il " + data(a.inizio), "oro") : a.fino ? pill("Accesso fino al " + data(a.fino), "blu") : "";
  const bloccato = a => !!a && a.stato !== "attivo";
  const schedeTeam = on => `<div class="schede">${[["", "Corsi"], ["cruscotto", "Cruscotto"], ["iscritti", "Iscritti"], ["valutazioni", "Valutazioni"], ["commenti", "Commenti"]].map(([k, t]) => `<button data-vai="${k}" class="${on === k ? "on" : ""}">${t}</button>`).join("")}</div>`;
  const rigaDiretta = (x, team) => `<div class="cz-fila"><span class="cresce"><b>${esc(x.titolo)}</b> ${x.stato === "conclusa" ? pill("Conclusa") : pill("In programma", "verde")}<br><small class="mut">${dataOra(x.quando)} · dura ${durata(x.durata)}</small>${x.descrizione ? `<br><small>${esc(x.descrizione)}</small>` : ""}</span>
    ${x.stato === "programma" && https(x.link) ? `<a class="b s p" href="${esc(x.link)}" target="_blank" rel="noopener noreferrer">Partecipa</a>` : ""}
    ${x.stato === "conclusa" ? (https(x.registrazione) ? `<a class="b s" href="${esc(x.registrazione)}" target="_blank" rel="noopener noreferrer">Guarda la registrazione</a>` : `<small class="mut">Registrazione non ancora disponibile</small>`) : ""}
    ${team ? `<button class="b s" data-dmod="${x.id}">Modifica</button><button class="b s r" data-dvia="${x.id}" data-t="${esc(x.titolo)}">Elimina</button>` : ""}</div>`;

  // Testo delle lezioni: riga vuota = paragrafo, «- » = elenco, **grassetto**. Tutto passa da esc: niente HTML di chi scrive.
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

  function lettore(v) {
    if (!v) return "";
    if (v.embed && /^https:\/\/(www\.youtube-nocookie\.com|player\.vimeo\.com)\//.test(v.embed))
      return `<div class="cz-video"><iframe src="${esc(v.embed)}" title="Video della lezione" allow="accelerometer; encrypted-media; picture-in-picture; fullscreen" allowfullscreen referrerpolicy="strict-origin-when-cross-origin"></iframe></div>`;
    if (v.tipo === "file") return `<div class="cz-video"><video controls playsinline preload="metadata" controlslist="nodownload" src="${esc(v.url)}"></video></div>`;
    if (v.tipo === "audio") return `<div class="card" style="margin-bottom:16px"><h3>Ascolta la lezione</h3><audio controls preload="metadata" style="width:100%;margin-top:8px" src="${esc(v.url)}"></audio></div>`;
    return "";
  }

  // Numero accanto alla voce di menu, per chi studia: i corsi in corso (il nucleo lo ricorda tra una pagina e l'altra).
  let inCorso = 0;
  const mostraConto = () => App.conto("corsi", inCorso);
  async function aggiornaConto() { if (io.team) return; const r = await api("/api/corsi/conto"); if (!r.errore) { inCorso = r.n; mostraConto(); } }
  if (!io.team && App.permessa({id: "corsi"})) aggiornaConto();
  // «Riservato ai livelli»: il campo e le etichette li offre il modulo Livelli (se c'è).
  const Liv = () => App.livelli || {elenco: async () => [], campo: () => "", letti: () => undefined, pillole: () => ""};

  function festa(corso, codice) {
    const d = dialogo(`<div class="cz-festa"><div class="cz-st f">✓</div><h2>Complimenti, hai completato il corso!</h2><p class="sotto" style="margin:6px auto 16px">${esc(corso.titolo)}</p>
      ${codice ? `<p>Il tuo certificato è pronto. Codice di verifica: <b>${esc(codice)}</b></p>` : ""}
      <div class="barra" style="justify-content:center;margin:18px 0 0">${codice ? `<a class="b p" href="/api/corsi/${corso.id}/certificato?scarica=1" download>Scarica il certificato</a>` : ""}<button class="b" id="cz_fc">Torna al corso</button></div></div>`);
    $("#cz_fc", d).onclick = () => { chiudi(); va("c/" + corso.id); };
  }
  async function finito(corsoId) { const d = await api("/api/corsi/" + corsoId); aggiornaConto(); if (!d.errore) festa(d.corso, d.codice); }

  // ------------------------------------------------------------ catalogo
  async function catalogo(m, miei) {
    const d = await api("/api/corsi");
    if (d.errore) { m.innerHTML = `<h1>Corsi</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    if (io.team) return catalogoTeam(m, d.corsi, await Liv().elenco());
    const tutti = d.corsi, seguiti = tutti.filter(c => c.iscritto).sort((a, b) => !!a.completato - !!b.completato);
    inCorso = seguiti.filter(c => !c.completato).length; mostraConto();
    const lista = miei ? seguiti : tutti;
    const carta = c => {
      const p = c.completato ? 100 : cento(c.fatte, c.lezioni);
      const fermo = bloccato(c.accesso);
      const sopra = (c.completato ? pill("Completato", "verde") : fermo ? "" : c.iscritto ? pill("In corso", "oro") : c.anteprime ? pill("Anteprima libera", "blu") : "") + accessoPill(c.accesso);
      const azione = fermo ? `<button class="b" data-vai="c/${c.id}">Perché non si apre</button>${c.completato && c.certificato ? `<a class="b" href="/api/corsi/${c.id}/certificato?scarica=1" download data-ferma>Certificato</a>` : ""}` : c.completato ?`<button class="b" data-vai="c/${c.id}">Rivedi</button>${c.certificato ? `<a class="b" href="/api/corsi/${c.id}/certificato?scarica=1" download data-ferma>Certificato</a>` : ""}`
        : c.iscritto ? `<button class="b p" data-vai="${passo(c.prossima) || "c/" + c.id}">${c.fatte ? "Continua" : "Inizia"}</button>` : `<button class="b" data-vai="c/${c.id}">Scopri il corso</button>`;
      return `<article class="card cz-carta" data-c="${c.id}" tabindex="0" aria-label="${esc(c.titolo)}">${copertina(c, sopra)}<div class="cz-corpo"><h3>${esc(c.titolo)}</h3>${c.descrizione ? `<p>${esc(c.descrizione)}</p>` : ""}
        <div class="cz-meta">${esc(riassunto(c))}</div>${schedaPill(c) ? `<div style="display:flex;gap:6px;flex-wrap:wrap">${schedaPill(c)}</div>` : ""}${c.iscritto ? `${prog(p)}<small class="mut">${c.completato ? "Completato il " + data(c.completato) : `${c.fatte} di ${quanti(c.lezioni, "lezione", "lezioni")} · ${p}%`}</small>` : ""}
        <div class="cz-piede">${azione}</div></div></article>`;
    };
    m.innerHTML = `<h1>Corsi</h1><p class="sotto">Le lezioni della sede, da seguire quando vuoi: video, dispense e quiz. Riprendi sempre da dove eri rimasto.</p>
      <div class="schede"><button data-vai="" class="${miei ? "" : "on"}">Catalogo</button><button data-vai="miei" class="${miei ? "on" : ""}">I miei corsi${seguiti.length ? ` (${seguiti.length})` : ""}</button></div>
      ${lista.length ? `<div class="cz-griglia">${lista.map(carta).join("")}</div>`
        : miei ? `<div class="card">${vuoto("Non stai ancora seguendo nessun corso", tutti.length ? "Apri il catalogo, scegli un corso e premi «Iscriviti e inizia»: lo ritrovi qui con il tuo avanzamento." : "Quando la sede pubblica un corso lo trovi nel catalogo.")}${tutti.length ? `<div class="barra" style="justify-content:center"><button class="b p" data-vai="">Apri il catalogo</button></div>` : ""}</div>`
        : `<div class="card">${vuoto("Ancora nessun corso", "Quando la sede pubblica un corso lo trovi qui, pronto da seguire.")}</div>`}`;
    collega(m);
    $$("[data-ferma]", m).forEach(a => a.onclick = e => e.stopPropagation());
    $$("[data-c]", m).forEach(a => { a.onclick = () => va("c/" + a.dataset.c); a.onkeydown = e => { if (e.key === "Enter" && e.target === a) va("c/" + a.dataset.c); }; });
  }

  function catalogoTeam(m, corsi, livelli) {
    const carta = c => `<article class="card cz-carta" data-c="${c.id}" tabindex="0" aria-label="${esc(c.titolo)}">${copertina(c, (c.stato === "pubblicato" ? pill("Pubblicato", "verde") : pill("Bozza", "oro")) + (c.accesso === "iscritti" ? pill("Solo iscritti dal team", "blu") : "") + Liv().pillole(c.livelli, livelli))}
      <div class="cz-corpo"><h3>${esc(c.titolo)}</h3>${c.descrizione ? `<p>${esc(c.descrizione)}</p>` : ""}<div class="cz-meta">${esc(riassunto(c))}</div>
      <div class="cz-meta">${quanti(c.iscritti, "iscritto", "iscritti")}${c.iscritti ? ` · ${c.completati} ${c.completati === 1 ? "ha" : "hanno"} completato` : ""}</div>
      <div class="cz-piede"><button class="b" data-vai="c/${c.id}">Gestisci</button>${c.iscritti ? `<button class="b g" data-vai="c/${c.id}/andamento">Andamento</button>` : ""}</div></div></article>`;
    m.innerHTML = `<div class="barra" style="align-items:flex-start"><div class="cresce" style="flex:1;min-width:0"><h1>Corsi</h1><p class="sotto">Prepara i corsi della sede: moduli, lezioni con video e dispense, quiz e certificato. I soci vedono solo quelli pubblicati.</p></div><button class="b p" id="cz_nuovo">Nuovo corso</button></div>
      ${schedeTeam("")}
      ${corsi.length ? `<div class="cz-griglia">${corsi.map(carta).join("")}</div>` : `<div class="card">${vuoto("Crea il primo corso", "Un corso è fatto di moduli e lezioni: video, testo, dispense in PDF e quiz. Lo prepari in bozza con calma e lo pubblichi quando è pronto.")}<div class="barra" style="justify-content:center"><button class="b p" id="cz_nuovo2">Crea un corso</button></div></div>`}`;
    collega(m);
    $$("[data-c]", m).forEach(a => { a.onclick = () => va("c/" + a.dataset.c); a.onkeydown = e => { if (e.key === "Enter" && e.target === a) va("c/" + a.dataset.c); }; });
    const nuovo = () => {
      const d = dialogo(`<h2>Nuovo corso</h2><p class="sotto">Nasce in bozza: i soci non lo vedono finché non lo pubblichi.</p><div class="campi"><label class="tutta">Titolo<input type="text" name="titolo" maxlength="120"></label>
        <label class="tutta">Descrizione breve (cosa si impara, a chi serve)<textarea name="descrizione" maxlength="2000"></textarea></label></div>
        <div class="barra" style="margin:14px 0 0"><button class="b p" id="cz_crea">Crea il corso</button><button class="b" data-chiudi>Annulla</button><span class="err" id="cz_ce"></span></div>`);
      $("[name=titolo]", d).focus();
      $("#cz_crea", d).onclick = async () => { const r = await api("/api/corsi", {json: modulo(d)}); if (r.errore) { $("#cz_ce", d).textContent = r.errore; return; } chiudi(); va("c/" + r.id); };
    };
    $$("#cz_nuovo, #cz_nuovo2", m).forEach(b => b.onclick = nuovo);
  }

  // ------------------------------------------------------------ programma (l'elenco delle lezioni, usato nella pagina del corso e accanto alla lezione)
  function programma(d, attuale, corto) {
    const riga = l => `<button class="cz-riga ${l.id === attuale ? "ora" : ""}" ${l.aperta ? `data-vai="l/${l.id}"` : `disabled title="${d.iscritto || d.team ? "Si apre quando completi le lezioni che vengono prima" : "Iscriviti al corso per aprire questa lezione"}"`} ${l.id === attuale ? 'aria-current="true"' : ""}>
      <span class="cz-st ${l.fatta ? "f" : l.aperta ? "" : "c"}" aria-hidden="true">${l.fatta ? "✓" : ""}</span><span class="cresce">${esc(l.titolo)}${l.fatta ? '<span class="mut" style="position:absolute;left:-9999px"> (completata)</span>' : ""}</span>
      <span class="cz-coda">${d.team && l.bozza ? pill("Bozza", "oro") : ""}${!d.iscritto && !d.team && l.anteprima ? pill("Anteprima", "blu") : ""}${l.quiz ? (l.quiz.superato ? pill("Quiz " + l.quiz.migliore + "%", "verde") : pill("Quiz", "oro")) : ""}${corto || !l.durata ? "" : `<span>${durata(l.durata)}</span>`}</span></button>`;
    const f = d.finale;
    return d.moduli.map(mo => `<div class="card" style="padding:12px 12px 6px"><h3 style="margin:2px 8px 6px">${esc(mo.titolo)}</h3>${mo.lezioni.length ? mo.lezioni.map(riga).join("") : `<p class="mut" style="margin:4px 8px 8px">Ancora nessuna lezione.</p>`}</div>`).join("") +
      (f ? `<div class="card" style="padding:6px 12px"><button class="cz-riga" ${f.aperta ? `data-vai="q/${f.id}"` : 'disabled title="Si apre quando hai completato tutte le lezioni"'}><span class="cz-st ${f.superato ? "f" : f.aperta ? "q" : "c"}" aria-hidden="true">${f.superato ? "✓" : ""}</span>
        <span class="cresce"><b>${esc(f.titolo)}</b>${corto ? "" : `<br><small class="mut">${quanti(f.domande, "domanda", "domande")} · si supera con il ${f.soglia}%${f.aperta ? "" : " · si apre alla fine delle lezioni"}</small>`}</span>
        <span class="cz-coda">${f.superato ? pill("Superato " + f.migliore + "%", "verde") : f.migliore != null ? pill("Da rifare · " + f.migliore + "%", "rosso") : ""}</span></button></div>` : "");
  }

  // ------------------------------------------------------------ pagina del corso (chi studia, e anteprima per il team)
  async function corso(m, id) {
    const d = await api("/api/corsi/" + id);
    if (d.errore && d.accesso) {   // iscritto, ma l'accesso è scaduto, sospeso o non ancora cominciato: si dice chiaro e il corso resta chiuso
      m.innerHTML = `${indietro("Tutti i corsi", "")}<div class="card"><h1 style="overflow-wrap:anywhere">${esc(d.corso.titolo)}</h1><p style="margin:8px 0 12px">${accessoPill(d.accesso)}</p>
        <div class="avviso rosso" style="margin:0">${esc(d.errore)}</div>${d.codice ? `<div class="barra" style="margin:14px 0 0"><a class="b" href="/api/corsi/${d.corso.id}/certificato?scarica=1" download>Scarica il certificato che hai già ottenuto</a></div>` : ""}</div>`;
      return collega(m);
    }
    if (d.errore) return erroreDi(m, d);
    const c = d.corso, p = d.completato ? 100 : cento(d.fatte, d.totale), vuotoCorso = !d.totale, ist = c.istruttore || {};
    let azione = "";
    if (d.team) azione = "";
    else if (d.completato) azione = (d.codice ? `<a class="b p" href="/api/corsi/${c.id}/certificato?scarica=1" download>Scarica il certificato</a>` : "") + (d.moduli[0]?.lezioni[0] ? `<button class="b" data-vai="l/${d.moduli[0].lezioni[0].id}">Rivedi le lezioni</button>` : "");
    else if (d.iscritto) azione = d.prossima ? `<button class="b p" data-vai="${passo(d.prossima)}">${d.fatte ? "Continua da dove eri" : "Inizia la prima lezione"}</button>` : "";
    else azione = `<button class="b p" id="cz_isc">Iscriviti e inizia</button><span class="err" id="cz_ie"></span>`;
    m.innerHTML = `${indietro("Tutti i corsi", "")}
      ${d.team ? `<div class="avviso">Stai guardando il corso come lo vede un socio. I tuoi passaggi non vengono registrati. <button class="b s" data-vai="c/${c.id}">Torna alla gestione</button></div>` : ""}
      <div class="card cz-eroe">${copertina(c)}<div style="min-width:0"><h1>${esc(c.titolo)}</h1>${c.descrizione ? `<p class="sotto" style="margin:6px 0 12px;white-space:pre-line">${esc(c.descrizione)}</p>` : ""}
        <div class="cz-meta" style="margin-bottom:12px">${esc(riassunto({...c, lezioni: d.totale, minuti: d.minuti}))}</div>
        ${schedaPill(c) || accessoPill(d.accesso) ? `<div style="display:flex;gap:6px;flex-wrap:wrap;margin-bottom:12px">${schedaPill(c)}${accessoPill(d.accesso)}</div>` : ""}
        ${d.iscritto ? `${prog(p)}<small class="mut" style="display:block;margin:6px 0 12px">${d.completato ? `Completato il ${data(d.completato)}` : `${d.fatte} di ${quanti(d.totale, "lezione", "lezioni")} · ${p}%`}</small>` : ""}
        <div class="barra" style="margin:0">${azione}</div></div></div>
      ${d.completato && d.codice ? `<div class="avviso verde" style="margin-top:14px">Hai completato questo corso. Codice di verifica del certificato: <b>${esc(d.codice)}</b></div>` : ""}
      ${ist.nome ? `<div class="card" style="margin-top:14px"><div class="cz-fila" style="padding:0;border:0;align-items:flex-start">${ist.foto ? `<img class="cz-foto" src="/api/corsi/file/istruttore/${c.id}?v=${encodeURIComponent(c.aggiornato)}" alt="">` : `<span class="avatar cz-foto" aria-hidden="true">${esc(iniziali(ist.nome))}</span>`}
        <span class="cresce"><small class="mut">Chi tiene il corso</small><h3>${esc(ist.nome)}</h3>${ist.titolo ? `<div class="mut">${esc(ist.titolo)}</div>` : ""}${ist.bio ? `<p style="margin:8px 0 0;white-space:pre-line;overflow-wrap:anywhere">${esc(ist.bio)}</p>` : ""}</span></div></div>` : ""}
      ${d.dirette.length ? `<h2 style="margin:22px 0 4px">Sessioni dal vivo</h2><p class="sotto" style="margin-bottom:12px">Gli incontri in diretta di questo corso. Il link per partecipare si apre in una nuova scheda.</p><div class="card" style="padding:6px 14px">${d.dirette.map(x => rigaDiretta(x)).join("")}</div>`
        : d.dirette_n && !d.iscritto ? `<div class="avviso" style="margin-top:14px">Questo corso ha ${quanti(d.dirette_n, "sessione dal vivo", "sessioni dal vivo")} in programma: giorno, ora e link li vedi dopo l’iscrizione.</div>` : ""}
      <h2 style="margin:22px 0 4px">Programma</h2>
      <p class="sotto" style="margin-bottom:12px">${vuotoCorso ? "" : !d.iscritto && !d.team ? "Iscriviti per aprire tutte le lezioni. Quelle con «Anteprima» si possono guardare subito." : c.in_ordine ? "Le lezioni si aprono in ordine: completane una per aprire la successiva." : "Puoi seguire le lezioni nell’ordine che preferisci."}</p>
      ${vuotoCorso ? `<div class="card">${vuoto("Le lezioni stanno arrivando", "Il corso è stato aperto ma non ha ancora lezioni: torna fra poco.")}</div>` : programma(d)}`;
    collega(m);
    const b = $("#cz_isc", m);
    if (b) b.onclick = async () => { b.disabled = true; const r = await api(`/api/corsi/${c.id}/iscrivimi`, {method: "POST"}); if (r.errore) { b.disabled = false; $("#cz_ie", m).textContent = r.errore; return; }
      aggiornaConto(); avviso("Iscrizione fatta: buon corso!"); r.prossima ? va(passo(r.prossima)) : corso(m, id); };
  }

  // ------------------------------------------------------------ lezione
  async function lezione(m, id) {
    const d = await api("/api/corsi/lezioni/" + id);
    if (d.errore) return erroreDi(m, d, d.corso_id ? "c/" + d.corso_id : "");
    const l = d.lezione, c = d.corso, casa = "c/" + c.id + (d.team ? "/anteprima" : "");
    const audio = l.allegati.filter(a => a.tipo === "audio"), pdf = l.allegati.filter(a => a.tipo !== "audio");
    const q = l.quiz, quizDaFare = q && !q.superato;
    let avanti;
    if (d.succ) avanti = `<button class="b ${l.fatta && !(quizDaFare && q.obbligatorio) ? "p" : ""}" ${d.succ.aperta ? `data-vai="l/${d.succ.id}"` : 'disabled title="Si apre quando completi questa lezione"'}>Successiva →</button>`;
    else if (d.finale && d.finale.aperta && !d.finale.superato) avanti = `<button class="b p" data-vai="q/${d.finale.id}">Vai al quiz finale →</button>`;
    else avanti = `<button class="b" data-vai="${casa}">Torna al corso</button>`;
    const segna = d.team ? `<span class="mut">Anteprima del team: niente viene registrato.</span>`
      : !d.iscritto ? `<button class="b p" id="cz_isc">Iscriviti al corso</button>`
      : l.fatta ? `<span class="pill verde" style="padding:6px 12px;font-size:13.5px">✓ Completata</span>${d.completato ? "" : `<button class="b g s" id="cz_togli">Togli il segno</button>`}`
      : `<button class="b p" id="cz_fatta">Segna come completata</button>`;
    m.innerHTML = `${indietro(c.titolo, casa)}
      <div class="cz-lez"><div style="min-width:0">
        ${lettore(l.video)}
        <div class="cz-meta">Lezione ${d.numero} di ${d.totale}${l.durata ? " · " + durata(l.durata) : ""}${!d.iscritto && !d.team ? " · anteprima libera" : ""}</div>
        <h1 style="margin:2px 0 16px;overflow-wrap:anywhere">${esc(l.titolo)}</h1>
        ${audio.map(a => `<div class="card" style="margin:0 0 16px"><h3>Ascolta la lezione</h3><audio controls preload="none" style="width:100%;margin-top:8px" src="/api/corsi/file/allegato/${a.id}"></audio></div>`).join("")}
        ${l.testo ? `<div class="cz-testo">${formatta(l.testo)}</div>` : !l.video && !audio.length && !pdf.length ? `<div class="card">${vuoto("Lezione in preparazione", "Il contenuto di questa lezione non è ancora stato caricato.")}</div>` : ""}
        ${pdf.length ? `<div class="card" style="margin-top:16px"><h3>Materiali da scaricare</h3>${pdf.map(a => `<div class="cz-fila"><span class="cresce"><b>${esc(a.nome)}</b><br><small class="mut">PDF · ${peso(a.peso)}</small></span><a class="b s" href="/api/corsi/file/allegato/${a.id}" target="_blank" rel="noopener">Apri</a><a class="b s" href="/api/corsi/file/allegato/${a.id}?scarica=1" download>Scarica</a></div>`).join("")}</div>` : ""}
        ${q ? `<div class="card" style="margin-top:16px"><div class="cz-fila" style="padding:0"><span class="cresce"><h3>${esc(q.titolo)}</h3><small class="mut">${quanti(q.domande, "domanda", "domande")} · si supera con il ${q.soglia}%${q.obbligatorio ? " · serve per completare il corso" : " · facoltativo"}</small></span>
          ${q.superato ? pill("Superato " + q.migliore + "%", "verde") : q.migliore != null ? pill("Da rifare · " + q.migliore + "%", "rosso") : ""}
          ${d.iscritto || d.team ? `<button class="b ${l.fatta && quizDaFare ? "p" : ""}" data-vai="q/${q.id}">${q.superato ? "Rifai il quiz" : q.tentativi ? "Riprova il quiz" : "Fai il quiz"}</button>` : ""}</div></div>` : ""}
        <div class="cz-nav">${d.prec ? `<button class="b" data-vai="l/${d.prec.id}" ${d.prec.aperta ? "" : "disabled"}>← Precedente</button>` : ""}<span class="spazio" style="flex:1"></span>${segna}<span class="err" id="cz_le"></span>${avanti}</div>
        ${c.commenti ? `<div id="cz_comm"></div>` : ""}
      </div>
      <aside class="cz-lato" aria-label="Programma del corso">${d.iscritto ? `<div class="card" style="margin-bottom:14px"><div class="cz-meta" style="margin-bottom:6px">${d.completato ? "Corso completato" : `Il tuo avanzamento: ${d.fatte} di ${d.totale}`}</div>${prog(d.completato ? 100 : cento(d.fatte, d.totale))}</div>` : ""}${programma(d, l.id, true)}</aside></div>`;
    collega(m);
    if (d.team) { $("[data-destra]", m).innerHTML = `<button class="b s" data-vai="m/${l.id}">Modifica la lezione</button>`; collega($("[data-destra]", m)); }
    const fatta = $("#cz_fatta", m), togli = $("#cz_togli", m), isc = $("#cz_isc", m);
    const segnala = async (b, valore) => { b.disabled = true; const r = await api(`/api/corsi/lezioni/${id}/completa`, {json: {fatta: valore}}); if (r.errore) { b.disabled = false; $("#cz_le", m).textContent = r.errore; return; }
      await lezione(m, id); if (r.corso_completato) finito(c.id); else if (valore) { avviso("Lezione completata"); aggiornaConto(); } };
    if (fatta) fatta.onclick = () => segnala(fatta, true);
    if (togli) togli.onclick = () => segnala(togli, false);
    if (isc) isc.onclick = async () => { isc.disabled = true; const r = await api(`/api/corsi/${c.id}/iscrivimi`, {method: "POST"}); if (r.errore) { isc.disabled = false; $("#cz_le", m).textContent = r.errore; return; } aggiornaConto(); avviso("Iscrizione fatta: buon corso!"); lezione(m, id); };
    if ($("#cz_comm", m)) commenti($("#cz_comm", m), id);
  }

  // ------------------------------------------------------------ commenti sotto la lezione (chi studia scrive, il team risponde e modera)
  async function commenti(box, lezioneId) {
    let d = await api(`/api/corsi/lezioni/${lezioneId}/commenti`), rispondo = 0;
    if (d.errore) { box.innerHTML = ""; return; }
    const uno = (k, figlio) => `<div class="cz-comm ${k.nascosto ? "n" : ""}"><span class="avatar" aria-hidden="true">${esc(iniziali(k.autore))}</span><div class="cresce">
        <b>${esc(k.autore)}</b> ${k.team ? pill("Team", "verde") : ""}${k.nascosto ? " " + pill("Nascosto ai soci", "rosso") : ""} <small class="mut">${dataOra(k.quando)}</small>
        <p>${esc(k.testo)}</p>
        <div class="barra">${!figlio && d.puo_scrivere ? `<button class="b s g" data-risp="${k.id}">Rispondi</button>` : ""}${d.team ? `<button class="b s g" data-nasc="${k.id}" data-v="${k.nascosto ? 0 : 1}">${k.nascosto ? "Mostra di nuovo" : "Nascondi"}</button>` : ""}${d.team || k.mio ? `<button class="b s g r" data-kvia="${k.id}">Elimina</button>` : ""}</div>
        ${(k.risposte || []).map(r => uno(r, true)).join("")}
        ${rispondo === k.id ? `<div style="margin-top:8px"><textarea id="cz_rt" maxlength="2000" rows="2" style="min-height:60px" aria-label="La tua risposta" placeholder="Scrivi la risposta"></textarea><div class="barra" style="margin-top:6px"><button class="b s p" id="cz_rinvia">Invia la risposta</button><button class="b s" id="cz_rno">Annulla</button><span class="err" id="cz_rerr" role="alert"></span></div></div>` : ""}</div></div>`;
    const disegna = () => {
      box.innerHTML = `<div class="card" style="margin-top:22px"><h2>Domande e commenti</h2><p class="sotto" style="margin-bottom:10px">${d.team ? "Rispondi alle domande di chi segue la lezione. Puoi nascondere o eliminare i commenti fuori luogo." : "Hai un dubbio su questa lezione? Scrivilo qui: ti risponde il team della sede. I commenti li vedono anche gli altri iscritti."}</p>
        ${d.puo_scrivere ? `<textarea id="cz_kt" maxlength="2000" rows="3" aria-label="Il tuo commento" placeholder="${d.team ? "Scrivi un avviso o una nota per chi segue la lezione" : "Scrivi la tua domanda o il tuo commento"}"></textarea><div class="barra" style="margin:8px 0 4px"><button class="b p" id="cz_kinvia">Invia</button><span class="err" id="cz_kerr" role="alert"></span></div>`
          : `<p class="mut">Per scrivere un commento bisogna essere iscritti al corso.</p>`}
        ${d.commenti.length ? d.commenti.map(k => uno(k)).join("") : `<p class="mut" style="margin:12px 0 0">Ancora nessun commento: il primo può essere il tuo.</p>`}</div>`;
      const manda = async (testo, risposta_a, err) => { const r = await api(`/api/corsi/lezioni/${lezioneId}/commenti`, {json: {testo, risposta_a}}); if (r.errore) { err.textContent = r.errore; return; } d.commenti = r.commenti; rispondo = 0; disegna(); avviso("Commento inviato"); };
      if ($("#cz_kinvia", box)) $("#cz_kinvia", box).onclick = () => manda($("#cz_kt", box).value, null, $("#cz_kerr", box));
      $$("[data-risp]", box).forEach(b => b.onclick = () => { rispondo = +b.dataset.risp; disegna(); $("#cz_rt", box).focus(); });
      if ($("#cz_rinvia", box)) { $("#cz_rinvia", box).onclick = () => manda($("#cz_rt", box).value, rispondo, $("#cz_rerr", box)); $("#cz_rno", box).onclick = () => { rispondo = 0; disegna(); }; }
      const ricarica = async () => { const r = await api(`/api/corsi/lezioni/${lezioneId}/commenti`); if (!r.errore) { d = r; disegna(); } };
      $$("[data-nasc]", box).forEach(b => b.onclick = async () => { const r = await api("/api/corsi/commenti/" + b.dataset.nasc, {json: {nascosto: b.dataset.v === "1"}}); if (r.errore) return avviso(r.errore, "rosso"); ricarica(); });
      $$("[data-kvia]", box).forEach(b => b.onclick = async () => { if (!await conferma("Eliminare questo commento (con le sue risposte)? Non si può annullare.", "Elimina")) return;
        const r = await api("/api/corsi/commenti/" + b.dataset.kvia, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); ricarica(); });
    };
    disegna();
  }

  // ------------------------------------------------------------ quiz
  async function quiz(m, id) {
    const d = await api("/api/corsi/quiz/" + id);
    if (d.errore) return erroreDi(m, d, d.corso_id ? "c/" + d.corso_id : "");
    const q = d.quiz, casa = q.lezione_id ? "l/" + q.lezione_id : "c/" + d.corso.id + (d.team ? "/anteprima" : "");
    m.innerHTML = `${indietro(q.lezione_id ? "Torna alla lezione" : d.corso.titolo, casa)}
      <h1>${esc(q.titolo)}</h1><p class="sotto">${quanti(d.domande.length, "domanda", "domande")} · si supera con il ${q.soglia}% di risposte giuste · puoi rifarlo quando vuoi${q.obbligatorio ? " · serve per completare il corso" : ""}</p>
      ${d.team ? `<div class="avviso">Anteprima del team: puoi provare il quiz, ma il risultato non viene registrato.</div>` : q.superato ? `<div class="avviso verde">Hai già superato questo quiz (miglior risultato: ${q.migliore}%). Se vuoi puoi rifarlo.</div>` : ""}
      <div id="cz_dom" style="max-width:780px">${d.domande.map((x, n) => `<fieldset class="card" data-d="${x.id}" style="margin:0 0 14px"><legend style="position:absolute;left:-9999px">Domanda ${n + 1}</legend><h3>${n + 1}. ${esc(x.testo)}</h3><small class="mut">${x.tipo === "multipla" ? "Più risposte possibili: segna tutte quelle giuste" : "Una sola risposta"}</small>
        ${x.risposte.map(r => `<label class="cz-opz"><input type="${x.tipo === "multipla" ? "checkbox" : "radio"}" name="d${x.id}" value="${r.id}"><span>${esc(r.testo)}</span></label>`).join("")}</fieldset>`).join("")}
        <div class="barra"><button class="b p" id="cz_cons">Consegna le risposte</button><span class="err" id="cz_qe" role="alert"></span></div>
        ${d.tentativi.length ? `<div class="card"><h3>I tuoi tentativi</h3>${d.tentativi.map(t => `<div class="cz-fila"><span class="cresce">${App.dataOra(t.quando)}</span><b>${t.punteggio}%</b>${t.superato ? pill("Superato", "verde") : pill("Non superato", "rosso")}</div>`).join("")}</div>` : ""}</div>`;
    collega(m);
    $("#cz_cons", m).onclick = async () => {
      const risposte = {}; let mancano = 0;
      d.domande.forEach(x => { const v = $$(`[name=d${x.id}]:checked`, m).map(i => +i.value); risposte[x.id] = v; if (!v.length) mancano++; });
      if (mancano) { $("#cz_qe", m).textContent = mancano === 1 ? "Manca una risposta: rispondi a tutte le domande prima di consegnare." : `Mancano ${mancano} risposte: rispondi a tutte le domande prima di consegnare.`; return; }
      $("#cz_cons", m).disabled = true;
      const r = await api(`/api/corsi/quiz/${id}/consegna`, {json: {risposte}});
      if (r.errore) { $("#cz_cons", m).disabled = false; $("#cz_qe", m).textContent = r.errore; return; }
      esito(m, id, d, r, casa);
    };
  }

  function esito(m, id, d, r, casa) {
    const per = Object.fromEntries(r.correzione.map(x => [x.domanda_id, x]));
    const poi = r.prossima ? passo(r.prossima) : casa;
    m.innerHTML = `${indietro(d.quiz.lezione_id ? "Torna alla lezione" : d.corso.titolo, casa)}
      <div class="card" style="text-align:center;padding:26px 16px;max-width:780px"><div class="cz-voto ${r.superato ? "ok" : "err"}">${r.punteggio}%</div>
        <h2 style="margin:10px 0 4px">${r.superato ? "Quiz superato" : "Non ancora superato"}</h2>
        <p class="mut" style="margin:0 0 16px">${r.giuste} ${r.giuste === 1 ? "risposta giusta" : "risposte giuste"} su ${r.totale} · per superarlo serve il ${r.soglia}%${r.registrato ? "" : " · prova del team, non registrata"}</p>
        <div class="barra" style="justify-content:center;margin:0">${r.superato ? `<button class="b p" data-vai="${poi}">Continua</button><button class="b" id="cz_rifai">Rifai il quiz</button>` : `<button class="b p" id="cz_rifai">Riprova</button><button class="b" data-vai="${casa}">${d.quiz.lezione_id ? "Rivedi la lezione" : "Torna al corso"}</button>`}</div></div>
      <h2 style="margin:22px 0 10px">Le risposte, una per una</h2>
      <div style="max-width:780px">${d.domande.map((x, n) => { const k = per[x.id] || {corrette: [], date: []};
        return `<div class="card" style="margin:0 0 14px"><div class="cz-fila" style="padding:0;border:0"><h3 class="cresce">${n + 1}. ${esc(x.testo)}</h3>${k.giusta ? pill("Giusta", "verde") : pill("Sbagliata", "rosso")}</div>
          ${x.risposte.map(a => { const buona = k.corrette.includes(a.id), scelta = k.date.includes(a.id);
            return `<div class="cz-opz ${buona ? "g" : scelta ? "s" : ""}"><span>${esc(a.testo)}</span><small class="${buona ? "ok" : "err"}" style="white-space:nowrap">${buona ? (scelta ? "✓ giusta, l’hai scelta" : "✓ era questa") : scelta ? "✗ la tua risposta" : ""}</small></div>`; }).join("")}
          ${k.spiegazione ? `<p class="mut" style="margin:10px 0 0"><b>Perché:</b> ${esc(k.spiegazione)}</p>` : ""}</div>`; }).join("")}</div>`;
    collega(m); window.scrollTo(0, 0);
    $("#cz_rifai", m).onclick = () => quiz(m, id);
    if (r.corso_completato) finito(d.corso.id);
  }

  // ------------------------------------------------------------ gestione del corso (team)
  async function gestione(m, id, scheda) {
    const [d, livelli] = await Promise.all([api("/api/corsi/" + id), Liv().elenco()]);
    if (d.errore) return erroreDi(m, d);
    const c = d.corso, ridisegna = () => gestione(m, id, scheda);
    m.innerHTML = `${indietro("Tutti i corsi", "")}
      <h1 style="overflow-wrap:anywhere">${esc(c.titolo)}</h1>
      <p class="sotto" style="display:flex;gap:6px;flex-wrap:wrap;align-items:center">${c.stato === "pubblicato" ? pill("Pubblicato", "verde") : pill("Bozza", "oro")}${pill(c.accesso === "iscritti" ? "Solo iscritti dal team" : "Ci si iscrive da soli", "blu")}${Liv().pillole(c.livelli, livelli) || pill("Per tutti i livelli con i Corsi")}${c.in_ordine ? pill("Lezioni in ordine") : ""}${c.certificato ? pill("Con certificato") : ""}
        <span>${esc([quanti(d.totale, "lezione", "lezioni"), durata(d.minuti), quanti(d.iscritti, "iscritto", "iscritti")].filter(Boolean).join(" · "))}</span></p>
      <div class="schede">${[["", "Struttura"], ["andamento", "Iscritti e andamento"], ["dirette", "Dal vivo"], ["commenti", "Commenti"]].map(([k, t]) => `<button data-vai="c/${c.id}${k ? "/" + k : ""}" class="${(scheda || "") === k ? "on" : ""}">${t}</button>`).join("")}</div><div id="cz_s"></div>`;
    $("[data-destra]", m).innerHTML = `<button class="b s" data-vai="c/${c.id}/anteprima">Vedi come un socio</button><button class="b s" id="cz_dup">Duplica</button><button class="b s" id="cz_imp">Impostazioni</button><button class="b s ${c.stato === "bozza" ? "p" : ""}" id="cz_pub">${c.stato === "bozza" ? "Pubblica" : "Riporta in bozza"}</button>`;
    collega(m);
    $("#cz_dup", m).onclick = async () => {
      if (!await conferma(`Creare una copia di «${c.titolo}»? Si copiano impostazioni, moduli, lezioni, video, allegati e quiz. La copia nasce in bozza e senza iscritti: iscrizioni, progressi, commenti e sessioni dal vivo restano a questo corso.`, "Duplica", false)) return;
      const b = $("#cz_dup", m); b.disabled = true; b.textContent = "Copio…";
      const r = await api(`/api/corsi/${c.id}/duplica`, {method: "POST"}); if (r.errore) { b.disabled = false; b.textContent = "Duplica"; return avviso(r.errore, "rosso"); }
      avviso("Copia creata: è in bozza"); va("c/" + r.id); };
    $("#cz_pub", m).onclick = async () => {
      if (c.stato === "pubblicato" && !await conferma("Riportare il corso in bozza? I soci non lo vedranno più finché non lo ripubblichi. Iscrizioni e progressi restano.", "Riporta in bozza", false)) return;
      const r = await api("/api/corsi", {json: {id: c.id, stato: c.stato === "bozza" ? "pubblicato" : "bozza"}}); if (r.errore) return avviso(r.errore, "rosso");
      avviso(c.stato === "bozza" ? "Corso pubblicato: ora i soci lo vedono" : "Corso riportato in bozza"); ridisegna(); };
    $("#cz_imp", m).onclick = () => impostazioni(c, d.iscritti, ridisegna, livelli);
    if (scheda === "andamento") return schedaAndamento($("#cz_s", m), c, ridisegna);
    if (scheda === "dirette") return schedaDirette($("#cz_s", m), c);
    if (scheda === "commenti") return schedaCommenti($("#cz_s", m), c.id, c.commenti);
    schedaStruttura($("#cz_s", m), d, ridisegna);
  }

  // ------------------------------------------------------------ sessioni dal vivo di un corso (team)
  async function schedaDirette(s, c) {
    const d = await api(`/api/corsi/${c.id}/dirette`);
    if (d.errore) { s.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    s.innerHTML = `<div class="card"><div class="barra"><h2>Sessioni dal vivo</h2><span class="spazio"></span><button class="b p" id="cz_dn">Nuova sessione</button></div>
      <p class="sotto" style="margin-bottom:6px">Incontri in diretta su Meet, Zoom, Teams o simili: qui metti giorno, ora e link. Li vedono solo gli iscritti al corso. Dopo l’incontro segnala come conclusa e, se c’è, aggiungi il link alla registrazione.</p>
      ${d.dirette.length ? d.dirette.map(x => rigaDiretta(x, true)).join("") : vuoto("Nessuna sessione dal vivo", "Premi «Nuova sessione» per mettere in calendario il primo incontro di questo corso.")}</div>`;
    const apri = x => {
      const g = dialogo(`<h2>${x ? "Modifica la sessione" : "Nuova sessione dal vivo"}</h2><div class="campi" style="margin-top:12px">
        <label class="tutta">Titolo<input type="text" name="titolo" maxlength="160" value="${esc(x ? x.titolo : "")}"></label>
        <label>Giorno e ora<input type="datetime-local" name="quando" value="${esc(x ? x.quando : "")}"></label>
        <label>Durata in minuti<input type="number" name="durata" min="5" max="1440" value="${x ? x.durata : 60}"></label>
        <label class="tutta">Link per partecipare (comincia con https://)<input type="url" name="link" maxlength="500" placeholder="https://meet.google.com/…" value="${esc(x ? x.link : "")}"></label>
        <label class="tutta">Di cosa si parla (facoltativo)<textarea name="descrizione" maxlength="1000">${esc(x ? x.descrizione : "")}</textarea></label>
        ${x ? `<label>Stato<select name="stato"><option value="programma" ${x.stato === "programma" ? "selected" : ""}>In programma</option><option value="conclusa" ${x.stato === "conclusa" ? "selected" : ""}>Conclusa</option></select></label>
        <label class="tutta">Link alla registrazione (quando è conclusa, facoltativo)<input type="url" name="registrazione" maxlength="500" placeholder="https://…" value="${esc(x && x.registrazione || "")}"></label>` : ""}</div>
        <div class="barra" style="margin:14px 0 0"><button class="b p" id="cz_ds">Salva</button><button class="b" data-chiudi>Annulla</button><span class="err" id="cz_de" role="alert"></span></div>`);
      $("[name=titolo]", g).focus();
      $("#cz_ds", g).onclick = async () => { const r = await api(`/api/corsi/${c.id}/dirette`, {json: {...modulo(g), ...(x ? {id: x.id} : {})}}); if (r.errore) { $("#cz_de", g).textContent = r.errore; return; } chiudi(); avviso("Sessione salvata"); schedaDirette(s, c); };
    };
    $("#cz_dn", s).onclick = () => apri(null);
    $$("[data-dmod]", s).forEach(b => b.onclick = () => apri(d.dirette.find(x => x.id === +b.dataset.dmod)));
    $$("[data-dvia]", s).forEach(b => b.onclick = async () => { if (!await conferma(`Eliminare la sessione «${b.dataset.t}»?`, "Elimina")) return;
      const r = await api("/api/corsi/dirette/" + b.dataset.dvia, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); schedaDirette(s, c); });
  }

  // ------------------------------------------------------------ commenti recenti (team): di un corso, o di tutti
  async function schedaCommenti(s, corsoId, attivi) {
    const d = await api("/api/corsi/commenti/recenti" + (corsoId ? "?corso=" + corsoId : ""));
    if (d.errore) { s.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const spenti = corsoId ? !attivi : !d.attivi;
    s.innerHTML = `${spenti ? `<div class="avviso">${corsoId ? "In questo corso i commenti sono spenti: si accendono dalle «Impostazioni» del corso." : "Nessun corso ha i commenti accesi: si accendono dalle «Impostazioni» di ogni corso."}</div>` : ""}
      <div class="card"><div class="barra"><h2>Commenti recenti</h2>${d.da_rispondere ? pill(d.da_rispondere === 1 ? "1 da rispondere" : d.da_rispondere + " da rispondere", "oro") : ""}</div>
      ${d.commenti.length ? d.commenti.map(k => `<div class="cz-comm ${k.nascosto ? "n" : ""}"><span class="avatar" aria-hidden="true">${esc(iniziali(k.autore))}</span><div class="cresce">
          <b>${esc(k.autore)}</b> ${k.team ? pill("Team", "verde") : ""}${k.da_rispondere ? " " + pill("Da rispondere", "oro") : ""}${k.nascosto ? " " + pill("Nascosto ai soci", "rosso") : ""} <small class="mut">${dataOra(k.quando)}</small>
          <div class="cz-meta">${corsoId ? "" : esc(k.corso) + " · "}${esc(k.lezione)}${k.risposta_a ? " · in risposta a un altro commento" : ""}</div><p>${esc(k.testo)}</p>
          <div class="barra"><button class="b s" data-vai="l/${k.lezione_id}">${k.da_rispondere ? "Apri la lezione e rispondi" : "Apri la lezione"}</button><button class="b s g" data-nasc="${k.id}" data-v="${k.nascosto ? 0 : 1}">${k.nascosto ? "Mostra di nuovo" : "Nascondi"}</button><button class="b s g r" data-kvia="${k.id}">Elimina</button></div></div></div>`).join("")
        : vuoto("Ancora nessun commento", "Quando un iscritto scrive sotto una lezione, il commento compare qui: così non serve aprire le lezioni una per una.")}</div>`;
    collega(s);
    $$("[data-nasc]", s).forEach(b => b.onclick = async () => { const r = await api("/api/corsi/commenti/" + b.dataset.nasc, {json: {nascosto: b.dataset.v === "1"}}); if (r.errore) return avviso(r.errore, "rosso"); schedaCommenti(s, corsoId, attivi); });
    $$("[data-kvia]", s).forEach(b => b.onclick = async () => { if (!await conferma("Eliminare questo commento (con le sue risposte)? Non si può annullare.", "Elimina")) return;
      const r = await api("/api/corsi/commenti/" + b.dataset.kvia, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); schedaCommenti(s, corsoId, attivi); });
  }

  // ------------------------------------------------------------ accesso a tempo di un iscritto (team)
  function dialogoAccesso(corsoId, contattoId, nome, a, poi) {
    const FRASE = {attivo: a.fino ? `Accesso attivo fino al ${data(a.fino)}.` : "Accesso attivo, senza scadenza.", scaduto: `Accesso scaduto il ${data(a.fino)}: il corso non si apre.`, revocato: "Accesso sospeso: il corso non si apre. Progressi e certificato restano.", non_iniziato: `L’accesso comincia il ${data(a.inizio)}: fino ad allora il corso non si apre.`};
    const g = dialogo(`<h2>Accesso di ${esc(nome)}</h2><p class="sotto">${FRASE[a.stato]}</p>
      <div class="campi"><label>Data d’inizio (vuota = dal giorno dell’iscrizione)<input type="date" name="inizio" value="${esc(a.data_inizio || "")}"></label>
        <label>Durata in giorni (vuota = senza scadenza)<input type="number" name="giorni" min="1" max="3650" value="${a.giorni || ""}"></label></div>
      <div class="barra" style="margin:12px 0 0"><button class="b p" id="cz_as">Salva inizio e durata</button></div>
      ${a.fino ? `<h3 style="margin:18px 0 8px">Prolunga</h3><div class="barra" style="margin:0"><input type="number" id="cz_ap" min="1" max="3650" value="30" style="width:96px" aria-label="Giorni di proroga"><span>giorni in più</span><button class="b" id="cz_apb">Prolunga</button></div><small class="mut">Si contano dalla scadenza; se è già scaduto, da oggi.</small>` : ""}
      <div class="barra" style="margin:18px 0 0">${a.stato === "revocato" ? `<button class="b" id="cz_ar" data-v="0">Riapri l’accesso</button>` : `<button class="b r" id="cz_ar" data-v="1">Revoca l’accesso</button>`}<button class="b" data-chiudi>Chiudi</button><span class="err" id="cz_ae2" role="alert"></span></div>`);
    const manda = async (json, detto) => { const r = await api(`/api/corsi/${corsoId}/iscrizioni/${contattoId}/accesso`, {json}); if (r.errore) { $("#cz_ae2", g).textContent = r.errore; return; } chiudi(); avviso(detto); poi(); };
    $("#cz_as", g).onclick = () => manda(modulo($(".campi", g)), "Accesso aggiornato");
    if ($("#cz_apb", g)) $("#cz_apb", g).onclick = () => manda({prolunga: $("#cz_ap", g).value}, "Accesso prolungato");
    $("#cz_ar", g).onclick = () => manda({revocato: $("#cz_ar", g).dataset.v === "1"}, $("#cz_ar", g).dataset.v === "1" ? "Accesso revocato" : "Accesso riaperto");
  }

  function impostazioni(c, iscritti, ridisegna, livelli) {
    const d = dialogo(`<h2>Impostazioni del corso</h2><div class="campi" style="margin-top:12px">
      <label class="tutta">Titolo<input type="text" name="titolo" maxlength="120" value="${esc(c.titolo)}"></label>
      <label class="tutta">Descrizione<textarea name="descrizione" maxlength="2000">${esc(c.descrizione)}</textarea></label>
      <label>Chi può seguirlo<select name="accesso"><option value="tutti" ${c.accesso === "tutti" ? "selected" : ""}>Chi lo vede si iscrive da solo</option><option value="iscritti" ${c.accesso === "iscritti" ? "selected" : ""}>Solo chi viene iscritto dal team</option></select></label>
      <label>Soglia dei quiz (% di risposte giuste)<input type="number" name="soglia" min="1" max="100" value="${c.soglia}"></label>
      <label class="tutta cz-spunta"><input type="checkbox" name="in_ordine" ${c.in_ordine ? "checked" : ""}>Le lezioni si aprono in ordine, una dopo l’altra</label>
      <label class="tutta cz-spunta"><input type="checkbox" name="certificato" ${c.certificato ? "checked" : ""}>Chi completa il corso riceve il certificato in PDF</label>
      <label class="tutta cz-spunta"><input type="checkbox" name="commenti" ${c.commenti ? "checked" : ""}>Gli iscritti possono scrivere domande e commenti sotto le lezioni</label>
      <label class="tutta">Durata dell’accesso in giorni per chi si iscrive da ora (vuoto = senza scadenza)<input type="number" name="accesso_giorni" min="1" max="3650" value="${c.accesso_giorni || ""}" placeholder="senza scadenza"></label>
      <h3 class="tutta" style="margin-top:8px">Scheda del corso</h3>
      <label>Difficoltà<select name="difficolta"><option value="">Non indicata</option>${Object.entries(DIFF).map(([k, t]) => `<option value="${k}" ${c.difficolta === k ? "selected" : ""}>${t.replace("Livello ", "").replace(/^./, x => x.toUpperCase())}</option>`).join("")}</select></label>
      <label>Argomento<input type="text" name="argomento" maxlength="60" value="${esc(c.argomento)}" placeholder="es. Contratto, Sicurezza"></label>
      <label>Lingua<input type="text" name="lingua" maxlength="40" value="${esc(c.lingua)}" placeholder="es. Italiano"></label>
      <label>Chi tiene il corso (nome)<input type="text" name="istruttore_nome" maxlength="80" value="${esc(c.istruttore.nome)}"></label>
      <label class="tutta">Il suo ruolo o titolo<input type="text" name="istruttore_titolo" maxlength="120" value="${esc(c.istruttore.titolo)}" placeholder="es. Responsabile della formazione"></label>
      <label class="tutta">Due righe su di lui o di lei<textarea name="istruttore_bio" maxlength="1500">${esc(c.istruttore.bio)}</textarea></label></div>
      <div class="cz-fila" style="border:0;padding:10px 0 0;align-items:flex-start">${c.istruttore.foto ? `<img class="cz-foto" src="/api/corsi/file/istruttore/${c.id}?v=${encodeURIComponent(c.aggiornato)}" alt="">` : `<span class="avatar cz-foto" aria-hidden="true">${esc(iniziali(c.istruttore.nome || "?"))}</span>`}
        <div class="cresce"><input type="file" id="cz_ff" accept="image/jpeg,image/png,image/webp" aria-label="Scegli la foto di chi tiene il corso"><div class="barra" style="margin:8px 0 0"><button class="b s" id="cz_fc2">Carica la foto</button>${c.istruttore.foto ? `<button class="b s r" id="cz_ft">Togli</button>` : ""}</div><small class="mut">Foto di chi tiene il corso: JPG, PNG o WebP. Viene ritagliata quadrata.</small></div></div>
      ${Liv().campo(livelli, c.livelli || [], "la sezione Corsi")}
      <h3 style="margin:18px 0 8px">Copertina</h3>
      <div class="cz-fila" style="border:0;padding:0;align-items:flex-start"><div style="width:160px;flex:none">${copertina(c).replace('class="cz-cop', 'style="border-radius:10px" class="cz-cop')}</div>
        <div class="cresce"><input type="file" id="cz_cf" accept="image/jpeg,image/png,image/webp" aria-label="Scegli l’immagine di copertina"><div class="barra" style="margin:8px 0 0"><button class="b s" id="cz_cc">Carica la copertina</button>${c.cover ? `<button class="b s r" id="cz_ct">Togli</button>` : ""}</div><small class="mut">JPG, PNG o WebP, meglio orizzontale (16:9).</small></div></div>
      <div class="barra" style="margin:18px 0 0"><button class="b p" id="cz_is">Salva</button><button class="b" data-chiudi>Chiudi</button><span class="err" id="cz_ie" role="alert"></span><span class="spazio"></span><button class="b r" id="cz_del">Elimina il corso</button></div>`);
    const err = t => $("#cz_ie", d).textContent = t || "";
    $("#cz_is", d).onclick = async () => { const liv = Liv().letti(d); const r = await api("/api/corsi", {json: {id: c.id, ...modulo($(".campi", d)), ...(liv === undefined ? {} : {livelli: liv})}}); if (r.errore) return err(r.errore); chiudi(); avviso("Impostazioni salvate"); ridisegna(); };
    $("#cz_cc", d).onclick = async () => { const f = $("#cz_cf", d).files[0]; if (!f) return err("Scegli prima un’immagine.");
      const fd = new FormData(); fd.append("file", f); $("#cz_cc", d).disabled = true; const r = await api(`/api/corsi/${c.id}/cover`, {body: fd}); $("#cz_cc", d).disabled = false;
      if (r.errore) return err(r.errore); chiudi(); avviso("Copertina caricata"); ridisegna(); };
    if ($("#cz_ct", d)) $("#cz_ct", d).onclick = async () => { const r = await api(`/api/corsi/${c.id}/cover`, {method: "DELETE"}); if (r.errore) return err(r.errore); chiudi(); ridisegna(); };
    $("#cz_fc2", d).onclick = async () => { const f = $("#cz_ff", d).files[0]; if (!f) return err("Scegli prima una foto.");
      const fd = new FormData(); fd.append("file", f); $("#cz_fc2", d).disabled = true; const r = await api(`/api/corsi/${c.id}/istruttore/foto`, {body: fd}); $("#cz_fc2", d).disabled = false;
      if (r.errore) return err(r.errore); chiudi(); avviso("Foto caricata"); ridisegna(); };
    if ($("#cz_ft", d)) $("#cz_ft", d).onclick = async () => { const r = await api(`/api/corsi/${c.id}/istruttore/foto`, {method: "DELETE"}); if (r.errore) return err(r.errore); chiudi(); ridisegna(); };
    $("#cz_del", d).onclick = async () => {
      if (!await conferma(`Eliminare «${c.titolo}» con tutte le lezioni, i file e i quiz?${iscritti ? ` Si perdono anche i progressi e i certificati di ${quanti(iscritti, "persona iscritta", "persone iscritte")}.` : ""} Non si può annullare.`, "Elimina il corso")) return;
      const r = await api("/api/corsi/" + c.id, {method: "DELETE"}); if (r.errore) return err(r.errore); chiudi(); avviso("Corso eliminato"); va(""); };
  }

  function schedaStruttura(s, d, ridisegna) {
    const c = d.corso, VIDEO = {youtube: "Video YouTube", vimeo: "Video Vimeo", file: "File caricato"};
    const fai = async (url, o) => { const r = await api(url, o); if (r.errore) { avviso(r.errore, "rosso"); return null; } ridisegna(); return r; };
    const riga = (l, n, mo, im) => `<div class="cz-fila"><span class="cresce"><b>${esc(l.titolo)}</b><br><small class="mut" style="display:inline-flex;gap:6px;flex-wrap:wrap;align-items:center">${l.video ? pill(VIDEO[l.video] || "Video", "verde") : ""}${l.testo ? pill("Testo") : ""}${!l.video && !l.testo ? pill("Manca il contenuto", "rosso") : ""}${l.quiz ? pill(l.quiz.domande ? "Quiz · " + quanti(l.quiz.domande, "domanda", "domande") : "Quiz senza domande", l.quiz.domande ? "oro" : "rosso") : ""}${l.anteprima ? pill("Anteprima libera", "blu") : ""}${l.stato === "bozza" ? pill("Bozza: i soci non la vedono", "oro") : ""}${l.durata ? `<span>${durata(l.durata)}</span>` : ""}</small></span>
      <span class="barra" style="margin:0"><button class="b s" data-lst="${l.id}" data-s="${l.stato === "bozza" ? "pubblicato" : "bozza"}">${l.stato === "bozza" ? "Pubblica" : "Metti in bozza"}</button><button class="b s" data-su="${l.id}" aria-label="Sposta su la lezione ${esc(l.titolo)}" ${n === 0 && im === 0 ? "disabled" : ""}>↑</button><button class="b s" data-giu="${l.id}" aria-label="Sposta giù la lezione ${esc(l.titolo)}" ${n === mo.lezioni.length - 1 && im === d.moduli.length - 1 ? "disabled" : ""}>↓</button>
      <button class="b s" data-vai="m/${l.id}">Modifica</button><button class="b s r" data-via="${l.id}" data-t="${esc(l.titolo)}" aria-label="Elimina la lezione ${esc(l.titolo)}">Elimina</button></span></div>`;
    const f = d.finale;
    s.innerHTML = `${c.stato === "bozza" ? `<div class="avviso">Il corso è in bozza: i soci non lo vedono. Quando le lezioni sono pronte premi «Pubblica».</div>` : ""}
      ${d.moduli.map((mo, im) => `<div class="card" data-m="${mo.id}"><div class="cz-fila" style="padding:0 0 8px"><h3 class="cresce">${esc(mo.titolo)} ${mo.stato === "bozza" ? pill("Modulo in bozza: i soci non lo vedono", "oro") : ""}</h3><span class="barra" style="margin:0">
          <button class="b s" data-mst="${mo.id}" data-s="${mo.stato === "bozza" ? "pubblicato" : "bozza"}">${mo.stato === "bozza" ? "Pubblica il modulo" : "Metti in bozza"}</button>
          <button class="b s" data-msu="${mo.id}" aria-label="Sposta su il modulo ${esc(mo.titolo)}" ${im === 0 ? "disabled" : ""}>↑</button><button class="b s" data-mgiu="${mo.id}" aria-label="Sposta giù il modulo ${esc(mo.titolo)}" ${im === d.moduli.length - 1 ? "disabled" : ""}>↓</button>
          <button class="b s" data-mnome="${mo.id}" data-t="${esc(mo.titolo)}">Rinomina</button>${mo.lezioni.length ? "" : `<button class="b s r" data-mvia="${mo.id}">Elimina</button>`}</span></div>
        ${mo.lezioni.length ? mo.lezioni.map((l, n) => riga(l, n, mo, im)).join("") : `<p class="mut" style="margin:10px 4px">Questo modulo è vuoto: scrivi qui sotto il titolo della prima lezione.</p>`}
        <div class="barra" style="margin:12px 0 0"><input type="text" placeholder="Titolo della nuova lezione" maxlength="160" style="flex:1 1 180px" aria-label="Titolo della nuova lezione in ${esc(mo.titolo)}"><button class="b" data-nl="${mo.id}">Aggiungi lezione</button></div></div>`).join("")}
      <div class="card"><div class="barra" style="margin:0"><input type="text" id="cz_nm" placeholder="Titolo di un nuovo modulo (es. «Il contratto»)" maxlength="120" style="flex:1 1 180px" aria-label="Titolo del nuovo modulo"><button class="b" id="cz_nmb">Aggiungi modulo</button></div></div>
      <div class="card"><div class="cz-fila" style="padding:0;border:0"><span class="cresce"><h3>Quiz finale del corso</h3><small class="mut">${f ? (f.domande ? `${quanti(f.domande, "domanda", "domande")} · si supera con il ${f.soglia}%${f.obbligatorio ? " · serve per completare il corso" : " · facoltativo"}` : "È stato creato ma non ha ancora domande: i soci non lo vedono.") : "Facoltativo: si apre quando tutte le lezioni sono completate."}</small></span>
        <button class="b" data-vai="qm/${c.id}/0">${f ? "Modifica il quiz finale" : "Crea il quiz finale"}</button></div></div>`;
    collega(s);
    const sposta = (sel, attr, cosa, verso) => $$(sel, s).forEach(b => b.onclick = () => fai(`/api/corsi/${cosa}/${b.dataset[attr]}/sposta`, {json: {verso}}));
    sposta("[data-su]", "su", "lezioni", -1); sposta("[data-giu]", "giu", "lezioni", 1); sposta("[data-msu]", "msu", "moduli", -1); sposta("[data-mgiu]", "mgiu", "moduli", 1);
    $$("[data-via]", s).forEach(b => b.onclick = async () => { if (await conferma(`Eliminare la lezione «${b.dataset.t}» con il suo video, gli allegati e il quiz? Si perdono anche i progressi di chi l’ha seguita.`, "Elimina")) fai("/api/corsi/lezioni/" + b.dataset.via, {method: "DELETE"}); });
    $$("[data-mvia]", s).forEach(b => b.onclick = () => fai("/api/corsi/moduli/" + b.dataset.mvia, {method: "DELETE"}));
    $$("[data-lst]", s).forEach(b => b.onclick = () => fai("/api/corsi/lezioni/" + b.dataset.lst, {json: {stato: b.dataset.s}}));
    $$("[data-mst]", s).forEach(b => b.onclick = () => fai(`/api/corsi/${c.id}/moduli`, {json: {id: +b.dataset.mst, stato: b.dataset.s}}));
    $$("[data-mnome]", s).forEach(b => b.onclick = () => { const g = dialogo(`<h2>Rinomina il modulo</h2><label class="c" style="margin-top:10px">Titolo<input type="text" name="titolo" maxlength="120" value="${esc(b.dataset.t)}"></label><div class="barra" style="margin:14px 0 0"><button class="b p" id="cz_rn">Salva</button><button class="b" data-chiudi>Annulla</button><span class="err" id="cz_re"></span></div>`);
      $("[name=titolo]", g).focus(); $("#cz_rn", g).onclick = async () => { const r = await api(`/api/corsi/${c.id}/moduli`, {json: {id: +b.dataset.mnome, ...modulo(g)}}); if (r.errore) { $("#cz_re", g).textContent = r.errore; return; } chiudi(); ridisegna(); }; });
    $$("[data-nl]", s).forEach(b => { const campo = b.previousElementSibling; const crea = () => fai(`/api/corsi/moduli/${b.dataset.nl}/lezioni`, {json: {titolo: campo.value}}); b.onclick = crea; campo.onkeydown = e => { if (e.key === "Enter") crea(); }; });
    const nuovoModulo = () => fai(`/api/corsi/${c.id}/moduli`, {json: {titolo: $("#cz_nm", s).value}});
    $("#cz_nmb", s).onclick = nuovoModulo; $("#cz_nm", s).onkeydown = e => { if (e.key === "Enter") nuovoModulo(); };
  }

  async function schedaAndamento(s, c, ridisegna) {
    const a = await api(`/api/corsi/${c.id}/andamento`);
    if (a.errore) { s.innerHTML = `<div class="avviso rosso">${esc(a.errore)}</div>`; return; }
    let prima = a.iscritti, peggio = null, calo = 0;
    a.lezioni.forEach(l => { if (prima - l.completate > calo) { calo = prima - l.completate; peggio = l.id; } prima = l.completate; });
    s.innerHTML = `<div class="kpi"><div class="k"><span>Iscritti</span><b>${a.iscritti}</b><small class="mut">${a.attivi ? quanti(a.attivi, "sta seguendo", "stanno seguendo") : "&nbsp;"}</small></div>
        <div class="k ${a.completati ? "bene" : ""}"><span>Hanno completato</span><b>${a.completati}</b><small class="mut">${a.tasso == null ? "&nbsp;" : a.tasso + "% degli iscritti"}</small></div>
        <div class="k"><span>Media dei quiz</span><b>${a.media_quiz == null ? "—" : a.media_quiz + "%"}</b><small class="mut">miglior risultato di ognuno</small></div></div>
      <div class="card"><div class="barra" style="margin-bottom:6px"><h2>Iscrivi una persona</h2></div><p class="sotto" style="margin-bottom:10px">Cerca tra i contatti per nome, mail o matricola. Si può iscrivere anche chi non si è ancora registrato: troverà il corso al primo accesso.</p>
        <input type="search" id="cz_cerca" placeholder="Cerca una persona…" style="width:100%" aria-label="Cerca una persona da iscrivere"><div id="cz_trovati"></div></div>
      <div class="card"><div class="barra"><h2>Persone iscritte</h2><span class="spazio"></span>${a.iscritti ? `<a class="b s" href="/api/corsi/${c.id}/andamento.csv" download>Esporta CSV</a>` : ""}</div>
        ${a.persone.length ? `<div class="tw"><table><tr><th>Persona</th><th>Iscritta il</th><th style="min-width:130px">Avanzamento</th><th class="n">Quiz</th><th>Ultima attività</th><th></th></tr>
          ${a.persone.map(p => `<tr><td><a href="#corsi/p/${p.contatto_id}"><b>${esc(p.nome)}</b></a>${p.utente ? "" : " " + pill("Non ancora registrata", "oro")}<br><small class="mut">${esc(p.email || "")}</small></td><td style="white-space:nowrap">${data(p.quando)}<br>${accessoPill(p.accesso) || `<small class="mut">senza scadenza</small>`}</td>
            <td>${p.completato ? pill("Completato il " + data(p.completato), "verde") : `${prog(p.percento)}<small class="mut">${p.fatte} di ${a.totale} · ${p.percento}%</small>`}</td><td class="n">${p.quiz == null ? "—" : p.quiz + "%"}</td><td style="white-space:nowrap">${p.ultima ? data(p.ultima) : "mai"}</td>
            <td style="white-space:nowrap">${p.completato && c.certificato ? `<a class="b s" href="/api/corsi/${c.id}/certificato?contatto=${p.contatto_id}" target="_blank" rel="noopener">Certificato</a> ` : ""}<button class="b s" data-acc="${p.contatto_id}">Accesso</button> <button class="b s r" data-togli="${p.contatto_id}" data-t="${esc(p.nome)}" data-f="${p.completato ? 1 : 0}">Togli</button></td></tr>`).join("")}</table></div>`
          : vuoto("Ancora nessun iscritto", c.accesso === "tutti" ? "I soci si iscrivono da soli dal catalogo, quando il corso è pubblicato. Puoi anche iscriverli tu, cercandoli qui sopra." : "A questo corso le persone le iscrivi tu: cercale qui sopra.")}</div>
      <div class="card"><h2>Dove ci si ferma</h2><p class="sotto" style="margin-bottom:8px">Per ogni lezione, quanti iscritti l’hanno completata. Dove la barra si accorcia di colpo, lì le persone lasciano.</p>
        ${!a.lezioni.length ? vuoto("Il corso non ha ancora lezioni", "Aggiungile dalla scheda «Struttura».") : !a.iscritti ? `<p class="mut">Si riempie quando ci sono degli iscritti.</p>` : a.lezioni.map((l, n) => `<div class="cz-fila"><span class="cresce">${n + 1}. ${esc(l.titolo)} ${l.id === peggio && calo > 0 ? pill(`qui ${calo === 1 ? "si ferma 1 persona" : "si fermano in " + calo}`, "oro") : ""}<div style="margin-top:6px">${prog(cento(l.completate, a.iscritti))}</div></span>
          <span class="cz-meta" style="white-space:nowrap;text-align:right">${l.completate} su ${a.iscritti}<br><small>${l.aperte} l’${l.aperte === 1 ? "ha" : "hanno"} aperta</small></span></div>`).join("")}</div>`;
    $$("[data-togli]", s).forEach(b => b.onclick = async () => {
      if (!await conferma(`Togliere ${b.dataset.t} da questo corso? Si cancellano i suoi progressi e i risultati dei quiz${b.dataset.f === "1" ? ", e il suo certificato non sarà più valido" : ""}.`, "Togli")) return;
      const r = await api(`/api/corsi/${c.id}/iscrizioni/${b.dataset.togli}`, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); ridisegna(); });
    $$("[data-acc]", s).forEach(b => b.onclick = () => { const p = a.persone.find(x => x.contatto_id === +b.dataset.acc); dialogoAccesso(c.id, p.contatto_id, p.nome, p.accesso, ridisegna); });
    const campo = $("#cz_cerca", s), trovati = $("#cz_trovati", s); let giro = 0, attesa;
    const cerca = async () => { const n = ++giro, r = await api(`/api/corsi/${c.id}/persone?q=${encodeURIComponent(campo.value.trim())}`); if (n !== giro) return;
      if (r.errore) { trovati.innerHTML = `<p class="err">${esc(r.errore)}</p>`; return; }
      trovati.innerHTML = r.persone.length ? `<div style="margin-top:8px">${campo.value.trim() ? "" : `<small class="mut">Soci registrati non ancora iscritti a questo corso:</small>`}${r.persone.map(p => `<div class="cz-fila"><span class="avatar" aria-hidden="true">${esc(iniziali(p.nome || p.email))}</span><span class="cresce"><b>${esc(p.nome || p.email || "Senza nome")}</b>${p.profilo ? "" : " " + pill("Non ancora registrata", "oro")}<br><small class="mut">${esc([p.email, p.uo].filter(Boolean).join(" · "))}</small></span><button class="b s p" data-iscrivi="${p.id}">Iscrivi</button></div>`).join("")}</div>`
        : `<p class="mut" style="margin:10px 0 0">${campo.value.trim() ? "Nessun contatto trovato con queste parole (oppure è già iscritto)." : "Tutti i soci registrati sono già iscritti. Per gli altri contatti, cerca per nome o mail."}</p>`;
      $$("[data-iscrivi]", trovati).forEach(b => b.onclick = async () => { b.disabled = true; const x = await api(`/api/corsi/${c.id}/iscrizioni`, {json: {contatto_id: +b.dataset.iscrivi}}); if (x.errore) { b.disabled = false; return avviso(x.errore, "rosso"); } avviso("Persona iscritta"); ridisegna(); }); };
    campo.oninput = () => { clearTimeout(attesa); attesa = setTimeout(cerca, 250); }; campo.onfocus = () => { if (!trovati.innerHTML) cerca(); };
  }

  // ------------------------------------------------------------ modifica di una lezione (team)
  async function modLezione(m, id) {
    const d = await api("/api/corsi/lezioni/" + id);
    if (d.errore) return erroreDi(m, d);
    const l = d.lezione, c = d.corso, v = l.video, q = l.quiz;
    const audio = l.allegati.filter(a => a.tipo === "audio"), pdf = l.allegati.filter(a => a.tipo !== "audio");
    m.innerHTML = `${indietro("Struttura del corso", "c/" + c.id)}
      <h1>Modifica la lezione</h1><p class="sotto">${esc(c.titolo)} · lezione ${d.numero} di ${d.totale}</p>
      <div class="card" id="cz_cont"><h2>Contenuto</h2><div class="campi" style="margin-top:12px">
        <label class="tutta">Titolo<input type="text" name="titolo" maxlength="160" value="${esc(l.titolo)}"></label>
        <label>Durata in minuti<input type="number" name="durata" min="0" max="1000" value="${l.durata || ""}" placeholder="es. 12"></label>
        <label class="cz-spunta" style="align-self:end;padding-bottom:9px"><input type="checkbox" name="anteprima" ${l.anteprima ? "checked" : ""}>Anteprima libera: si può guardare anche senza iscrizione</label>
        <label class="tutta">Testo della lezione<textarea name="testo" rows="12" maxlength="30000" style="min-height:220px">${esc(l.testo)}</textarea></label></div>
        <small class="mut">Per dare forma al testo: una riga vuota apre un nuovo paragrafo · una riga che comincia con «- » diventa un punto elenco · le parole tra **due asterischi** vanno in grassetto.</small>
        <details style="margin-top:10px"><summary class="mut" style="cursor:pointer">Guarda come verrà letto</summary><div class="cz-testo" id="cz_prova" style="margin-top:10px"></div></details>
        <div class="barra" style="margin:14px 0 0"><button class="b p" id="cz_salva">Salva</button><button class="b" data-vai="l/${l.id}">Anteprima</button><span id="cz_sm" role="status"></span></div></div>
      <div class="card"><h2>Video</h2><p class="sotto" style="margin-bottom:10px">Incolla il link di un video di YouTube o di Vimeo (va bene anche «non in elenco»), oppure carica un file. Uno dei due: il nuovo sostituisce il vecchio.</p>
        ${v ? `<div style="max-width:460px">${lettore(v)}</div><p class="mut" style="margin:0 0 12px;overflow-wrap:anywhere">${v.embed ? "Link: " + esc(l.video_url) : "File caricato: " + esc(l.video_nome || "senza nome")} <button class="b s r" id="cz_vt">Togli il video</button></p>` : ""}
        <div class="barra"><input type="url" id="cz_vu" placeholder="https://www.youtube.com/watch?v=…" value="${v && v.embed ? esc(l.video_url) : ""}" style="flex:1 1 220px" aria-label="Link del video"><button class="b" id="cz_vl">Usa questo link</button></div>
        <div class="barra" style="margin:0"><input type="file" id="cz_vf" accept=".mp4,.webm,.mp3,video/mp4,video/webm,audio/mpeg" style="flex:1 1 220px" aria-label="File video o audio"><button class="b" id="cz_vc">Carica il file</button></div>
        <small class="mut">File MP4, WebM o MP3 fino a 40 MB. Per i video più lunghi conviene YouTube o Vimeo.</small><div class="err" id="cz_ve" role="alert"></div></div>
      <div class="card"><h2>Dispense e allegati</h2><p class="sotto" style="margin-bottom:6px">Slide e dispense in PDF (fino a 20 MB l’una), da aprire o scaricare sotto la lezione.</p>
        ${pdf.map(a => `<div class="cz-fila"><span class="cresce"><b>${esc(a.nome)}</b><br><small class="mut">PDF · ${peso(a.peso)}</small></span><a class="b s" href="/api/corsi/file/allegato/${a.id}" target="_blank" rel="noopener">Apri</a><button class="b s r" data-at="${a.id}">Togli</button></div>`).join("") || `<p class="mut" style="margin:4px 0 10px">Nessun allegato.</p>`}
        <div class="barra" style="margin:12px 0 0"><input type="file" id="cz_af" accept=".pdf,application/pdf" style="flex:1 1 220px" aria-label="File PDF da allegare"><button class="b" id="cz_ac">Carica il PDF</button></div><div class="err" id="cz_ae" role="alert"></div></div>
      <div class="card"><h2>Audio della lezione</h2><p class="sotto" style="margin-bottom:6px">Il testo letto ad alta voce, da ascoltare al posto di leggere.</p>
        ${audio.map(a => `<div class="cz-fila"><audio controls preload="none" class="cresce" src="/api/corsi/file/allegato/${a.id}"></audio><small class="mut">${peso(a.peso)}</small><button class="b s r" data-at="${a.id}">Togli</button></div>`).join("")}
        ${d.voce ? `<div class="barra" style="margin:10px 0 0"><button class="b" id="cz_voce">Genera l’audio della lezione</button><span class="err" id="cz_ue" role="alert"></span></div>` : `<p class="mut" style="margin:8px 0 0">Per generare l’audio dal testo va prima collegata una voce nella sezione Integrazioni. Finché non c’è, questa funzione resta spenta.</p>`}</div>
      <div class="card"><div class="cz-fila" style="padding:0;border:0"><span class="cresce"><h2>Quiz della lezione</h2><small class="mut">${q ? (q.domande ? `${quanti(q.domande, "domanda", "domande")} · si supera con il ${q.soglia}%${q.obbligatorio ? " · serve per completare il corso" : " · facoltativo"}` : "È stato creato ma non ha ancora domande: i soci non lo vedono.") : "Facoltativo: qualche domanda per fissare quello che si è visto."}</small></span>
        <button class="b" id="cz_qz">${q ? "Modifica il quiz" : "Crea il quiz"}</button></div></div>`;
    collega(m);
    const campi = $("#cz_cont", m), ta = $("[name=testo]", campi), prova = () => $("#cz_prova", m).innerHTML = formatta(ta.value) || `<p class="mut">Ancora niente da leggere.</p>`;
    ta.oninput = prova; prova();
    let cambiato = false; $$("input, textarea", campi).forEach(i => i.addEventListener("input", () => cambiato = true));
    const salva = async zitto => { if (zitto && !cambiato) return true; const r = await api("/api/corsi/lezioni/" + id, {json: modulo($(".campi", campi))}); const e = $("#cz_sm", m);
      if (r.errore) { e.className = "err"; e.textContent = r.errore; return false; } cambiato = false; if (!zitto) { e.className = "ok"; e.textContent = "Salvato."; setTimeout(() => e.textContent = "", 2500); } return true; };
    $("#cz_salva", m).onclick = () => salva(false);
    // Le azioni qui sotto ridisegnano la pagina: prima si salva il testo, così non si perde niente.
    const poi = async (bottone, errId, lavoro) => { if (!await salva(true)) return; bottone.disabled = true; const r = await lavoro(); bottone.disabled = false;
      if (r.errore) { $(errId, m).textContent = r.errore; return; } modLezione(m, id); };
    const carica = (campoId, bottoneId, errId, url, massimo) => $(bottoneId, m).onclick = () => { const f = $(campoId, m).files[0];
      if (!f) { $(errId, m).textContent = "Scegli prima un file."; return; } if (f.size > massimo * 1048576) { $(errId, m).textContent = `Il file pesa ${peso(f.size)}: il massimo è ${massimo} MB.`; return; }
      const fd = new FormData(); fd.append("file", f); const b = $(bottoneId, m), t = b.textContent; b.textContent = "Carico…"; poi(b, errId, () => api(url, {body: fd})).then(() => b.textContent = t); };
    carica("#cz_vf", "#cz_vc", "#cz_ve", `/api/corsi/lezioni/${id}/video`, 40); carica("#cz_af", "#cz_ac", "#cz_ae", `/api/corsi/lezioni/${id}/allegati`, 20);
    $("#cz_vl", m).onclick = () => { const u = $("#cz_vu", m).value.trim(); if (!u) { $("#cz_ve", m).textContent = "Incolla prima il link del video."; return; } poi($("#cz_vl", m), "#cz_ve", () => api("/api/corsi/lezioni/" + id, {json: {video_url: u}})); };
    if ($("#cz_vt", m)) $("#cz_vt", m).onclick = async () => { if (await conferma("Togliere il video da questa lezione?", "Togli")) poi($("#cz_vt", m), "#cz_ve", () => v.embed ? api("/api/corsi/lezioni/" + id, {json: {video_url: ""}}) : api(`/api/corsi/lezioni/${id}/video`, {method: "DELETE"})); };
    $$("[data-at]", m).forEach(b => b.onclick = async () => { if (await conferma("Togliere questo file dalla lezione?", "Togli")) poi(b, "#cz_ae", () => api("/api/corsi/allegati/" + b.dataset.at, {method: "DELETE"})); });
    if ($("#cz_voce", m)) $("#cz_voce", m).onclick = async () => {
      if (!await conferma(`Il testo della lezione (${ta.value.length} caratteri) viene letto dalla voce collegata nelle Integrazioni e allegato come audio. Costa crediti del servizio della voce, più o meno uno per carattere, e può richiedere un po’ di tempo. Procedo?`, "Genera l’audio", false)) return;
      const b = $("#cz_voce", m); b.textContent = "Genero l’audio…"; await poi(b, "#cz_ue", () => api(`/api/corsi/lezioni/${id}/audio`, {method: "POST"})); b.textContent = "Genera l’audio della lezione"; };
    $("#cz_qz", m).onclick = async () => { if (await salva(true)) va(`qm/${c.id}/${l.id}`); };
  }

  // ------------------------------------------------------------ modifica di un quiz (team)
  async function modQuiz(m, corsoId, lezioneId) {
    const d = await api(`/api/corsi/${corsoId}/quiz/modifica${lezioneId ? "?lezione=" + lezioneId : ""}`);
    if (d.errore) return erroreDi(m, d);
    const casa = lezioneId ? "m/" + lezioneId : "c/" + corsoId, esiste = d.quiz;
    const Q = esiste ? {titolo: esiste.titolo, soglia: esiste.soglia ?? "", obbligatorio: esiste.obbligatorio, domande: esiste.domande.map(x => ({testo: x.testo, tipo: x.tipo, spiegazione: x.spiegazione, risposte: x.risposte.map(r => ({testo: r.testo, giusta: r.giusta}))}))}
      : {titolo: lezioneId ? "Quiz della lezione" : "Quiz finale", soglia: "", obbligatorio: true, domande: []};
    const nuova = () => ({testo: "", tipo: "singola", spiegazione: "", risposte: [{testo: "", giusta: false}, {testo: "", giusta: false}]});
    if (!Q.domande.length) Q.domande.push(nuova());
    const leggi = () => { const t = $("#cz_qt", m); if (!t) return; Q.titolo = t.value; Q.soglia = $("#cz_qs", m).value; Q.obbligatorio = $("#cz_qo", m).checked;
      $$("[data-d]", m).forEach(e => { const x = Q.domande[+e.dataset.d]; x.testo = $("[data-testo]", e).value; x.tipo = $("[data-tipo]", e).value; x.spiegazione = $("[data-sp]", e).value;
        $$("[data-r]", e).forEach(r => { const a = x.risposte[+r.dataset.r]; a.testo = $("input[type=text]", r).value; a.giusta = $("input[type=checkbox]", r).checked; }); }); };
    const disegna = fuoco => {
      m.innerHTML = `${indietro(lezioneId ? "Torna alla lezione" : "Struttura del corso", casa)}
        <h1>${lezioneId ? "Quiz della lezione" : "Quiz finale"}</h1><p class="sotto">${esc(lezioneId ? d.lezione.titolo : d.corso.titolo)} · le risposte giuste restano riservate: chi fa il quiz le vede solo dopo aver consegnato.</p>
        ${esiste && esiste.tentativi ? `<div class="avviso">Questo quiz è già stato fatto ${quanti(esiste.tentativi, "volta", "volte")}. Se cambi le domande, i risultati già ottenuti restano validi.</div>` : ""}
        <div style="max-width:820px"><div class="card"><div class="campi"><label>Titolo<input type="text" id="cz_qt" maxlength="120" value="${esc(Q.titolo)}"></label>
          <label>Soglia per superarlo (%)<input type="number" id="cz_qs" min="1" max="100" value="${esc(Q.soglia)}" placeholder="come il corso: ${d.corso.soglia}"></label>
          <label class="tutta cz-spunta"><input type="checkbox" id="cz_qo" ${Q.obbligatorio ? "checked" : ""}>Bisogna superarlo per completare il corso${lezioneId ? " (e, se le lezioni sono in ordine, per aprire la successiva)" : ""}</label></div></div>
        ${Q.domande.map((x, n) => `<div class="card" data-d="${n}"><div class="cz-fila" style="padding:0 0 8px;border:0"><h3 class="cresce">Domanda ${n + 1}</h3><span class="barra"><button class="b s" data-qsu="${n}" aria-label="Sposta su la domanda ${n + 1}" ${n ? "" : "disabled"}>↑</button><button class="b s" data-qgiu="${n}" aria-label="Sposta giù la domanda ${n + 1}" ${n < Q.domande.length - 1 ? "" : "disabled"}>↓</button><button class="b s r" data-qvia="${n}">Togli</button></span></div>
          <textarea data-testo rows="2" maxlength="600" style="min-height:60px" placeholder="Scrivi la domanda" aria-label="Testo della domanda ${n + 1}">${esc(x.testo)}</textarea>
          <label class="c" style="margin-top:10px">Tipo di risposta<select data-tipo><option value="singola" ${x.tipo === "singola" ? "selected" : ""}>Una sola risposta giusta</option><option value="multipla" ${x.tipo === "multipla" ? "selected" : ""}>Più risposte giuste</option></select></label>
          <div style="margin-top:10px"><small class="mut">Risposte possibili: metti la spunta su ${x.tipo === "multipla" ? "quelle giuste" : "quella giusta"}.</small>
          ${x.risposte.map((r, k) => `<div class="cz-risp" data-r="${k}"><input type="checkbox" ${r.giusta ? "checked" : ""} aria-label="La risposta ${k + 1} è giusta" title="Risposta giusta"><input type="text" maxlength="300" value="${esc(r.testo)}" placeholder="Risposta ${k + 1}" aria-label="Testo della risposta ${k + 1}"><button class="b s" data-rvia="${n}:${k}" aria-label="Togli la risposta ${k + 1}" ${x.risposte.length > 2 ? "" : "disabled"}>✕</button></div>`).join("")}</div>
          <div class="barra" style="margin:10px 0 0"><button class="b s" data-rpiu="${n}" ${x.risposte.length < 10 ? "" : "disabled"}>Aggiungi una risposta</button></div>
          <label class="c" style="margin-top:10px">Spiegazione (facoltativa, si legge dopo la consegna)<input type="text" data-sp maxlength="1000" value="${esc(x.spiegazione)}"></label></div>`).join("")}
        <div class="barra" style="margin-top:14px"><button class="b" id="cz_qpiu">Aggiungi una domanda</button></div>
        <div class="barra" style="margin-top:6px"><button class="b p" id="cz_qsalva">Salva il quiz</button><button class="b" data-vai="${casa}">Annulla</button><span class="err" id="cz_qe" role="alert"></span><span class="spazio"></span>${esiste ? `<button class="b r" id="cz_qdel">Elimina il quiz</button>` : ""}</div></div>`;
      collega(m);
      const cambia = (sel, f) => $$(sel, m).forEach(b => b.onclick = () => { leggi(); f(b); disegna(); });
      cambia("[data-qvia]", b => Q.domande.splice(+b.dataset.qvia, 1));
      cambia("[data-qsu]", b => { const n = +b.dataset.qsu; [Q.domande[n - 1], Q.domande[n]] = [Q.domande[n], Q.domande[n - 1]]; });
      cambia("[data-qgiu]", b => { const n = +b.dataset.qgiu; [Q.domande[n + 1], Q.domande[n]] = [Q.domande[n], Q.domande[n + 1]]; });
      cambia("[data-rpiu]", b => Q.domande[+b.dataset.rpiu].risposte.push({testo: "", giusta: false}));
      cambia("[data-rvia]", b => { const [n, k] = b.dataset.rvia.split(":"); Q.domande[+n].risposte.splice(+k, 1); });
      $("#cz_qpiu", m).onclick = () => { leggi(); Q.domande.push(nuova()); disegna(Q.domande.length - 1); };
      $$("[data-d]", m).forEach(e => { // a risposta singola, una spunta toglie le altre
        $("[data-tipo]", e).onchange = () => { leggi(); const x = Q.domande[+e.dataset.d]; if (x.tipo === "singola") { let vista = false; x.risposte.forEach(r => { if (r.giusta && vista) r.giusta = false; vista = vista || r.giusta; }); } disegna(); };
        $$("input[type=checkbox]", e).forEach(s => s.onchange = () => { if (s.checked && $("[data-tipo]", e).value === "singola") $$("input[type=checkbox]", e).forEach(o => { if (o !== s) o.checked = false; }); }); });
      if (fuoco !== undefined) { const e = $(`[data-d="${fuoco}"] [data-testo]`, m); if (e) { e.focus(); e.scrollIntoView({block: "center"}); } }
      $("#cz_qsalva", m).onclick = async () => { leggi();
        const r = await api(`/api/corsi/${corsoId}/quiz`, {json: {lezione_id: lezioneId || null, titolo: Q.titolo, soglia: Q.soglia, obbligatorio: Q.obbligatorio, domande: Q.domande.filter(x => x.testo.trim() || x.risposte.some(a => a.testo.trim()))}});
        if (r.errore) { $("#cz_qe", m).textContent = r.errore; return; } avviso(r.domande ? "Quiz salvato" : "Quiz salvato senza domande: i soci non lo vedono ancora"); va(casa); };
      if (esiste) $("#cz_qdel", m).onclick = async () => { if (!await conferma(`Eliminare questo quiz${esiste.tentativi ? " e i risultati di chi l’ha già fatto" : ""}?`, "Elimina il quiz")) return;
        const r = await api("/api/corsi/quiz/" + esiste.id, {method: "DELETE"}); if (r.errore) { $("#cz_qe", m).textContent = r.errore; return; } avviso("Quiz eliminato"); va(casa); };
    };
    disegna();
  }

  // ------------------------------------------------------------ cruscotto dei corsi (team)
  let periodo = 30;
  async function cruscotto(m) {
    const d = await api("/api/corsi/cruscotto?giorni=" + periodo);
    const testa = `<h1>Cruscotto dei corsi</h1><p class="sotto">Come vanno i corsi: quante persone si iscrivono, quante cominciano davvero e quante arrivano in fondo. I numeri riguardano le iscrizioni fatte nel periodo scelto, a confronto con il periodo di pari durata subito prima.</p>${schedeTeam("cruscotto")}`;
    if (d.errore) { m.innerHTML = `${testa}<div class="avviso rosso">${esc(d.errore)}</div>`; return collega(m); }
    const scelta = `<div class="barra" role="group" aria-label="Periodo">${[30, 90, 180].map(g => `<button class="b s ${d.giorni === g ? "on" : ""}" data-per="${g}" aria-pressed="${d.giorni === g}">Ultimi ${g} giorni</button>`).join("")}</div>`;
    // variazione % = (corrente − precedente) ÷ precedente; quando il precedente è zero non si calcola e si scrive «—»
    const vario = (k, meglioSeSale = true) => { const v = d.variazione[k]; if (v == null) return `<small class="mut">— rispetto ai ${d.giorni} giorni prima</small>`;
      return `<small class="${v === 0 ? "mut" : (v > 0) === meglioSeSale ? "cz-su" : "cz-giu"}">${v > 0 ? "+" : ""}${virgola(v)}% <span class="mut" style="font-weight:400">rispetto ai ${d.giorni} giorni prima</span></small>`; };
    const cento100 = v => v == null ? "—" : virgola(v) + "%";
    const corpo = d.vuoto ? `<div class="card">${vuoto(`Nessuna iscrizione negli ultimi ${d.giorni} giorni`, !d.corsi_totali ? "Non c’è ancora nessun corso: creane uno dalla scheda «Corsi» e pubblicalo." : !d.iscrizioni_totali ? "I corsi ci sono, ma nessuno si è ancora iscritto. Pubblica un corso o iscrivi tu le persone dalla scheda «Iscritti e andamento» del corso." : "Prova con un periodo più lungo: qui si contano solo le iscrizioni fatte nel periodo scelto.")}</div>` : `
      <div class="kpi"><div class="k"><span>Iscrizioni</span><b>${d.corrente.iscritti}</b>${vario("iscritti")}</div>
        <div class="k ${d.corrente.completamento >= 50 ? "bene" : ""}"><span>Completamento</span><b>${cento100(d.corrente.completamento)}</b>${vario("completamento")}</div>
        <div class="k"><span>Avanzamento medio</span><b>${cento100(d.corrente.avanzamento)}</b>${vario("avanzamento")}</div>
        <div class="k"><span>Tempo medio per completare</span><b>${d.corrente.tempo_medio == null ? "—" : virgola(d.corrente.tempo_medio) + " g"}</b>${d.corrente.tempo_medio == null ? `<small class="mut">nessuno ha ancora completato</small>` : vario("tempo_medio", false)}</div></div>
      <div class="due"><div class="card"><h2>Dall’iscrizione al completamento</h2><p class="sotto" style="margin-bottom:6px">Dove si perdono le persone, sulle ${quanti(d.corrente.iscritti, "iscrizione", "iscrizioni")} del periodo.</p>
          ${d.imbuto.map(p => `<div class="cz-fila"><span class="cresce">${esc(p.nome)}<div style="margin-top:6px">${prog(cento(p.n, d.corrente.iscritti))}</div></span><span style="text-align:right;white-space:nowrap"><b>${p.n}</b><br><small class="mut">${cento(p.n, d.corrente.iscritti)}%</small></span></div>`).join("")}</div>
        <div class="card"><h2>Il corso che va meglio e quello che va peggio</h2><p class="sotto" style="margin-bottom:6px">Per tasso di completamento, fra i corsi con iscrizioni nel periodo.</p>
          <div class="cz-fila"><span class="cresce"><small class="mut">Va meglio</small><br><a href="#corsi/c/${d.migliore.id}/andamento"><b>${esc(d.migliore.titolo)}</b></a><br><small class="mut">${d.migliore.completati} su ${quanti(d.migliore.iscritti, "iscrizione", "iscrizioni")}</small></span>${pill(virgola(d.migliore.tasso) + "%", "verde")}</div>
          ${d.peggiore ? `<div class="cz-fila"><span class="cresce"><small class="mut">Va peggio</small><br><a href="#corsi/c/${d.peggiore.id}/andamento"><b>${esc(d.peggiore.titolo)}</b></a><br><small class="mut">${d.peggiore.completati} su ${quanti(d.peggiore.iscritti, "iscrizione", "iscrizioni")}</small></span>${pill(virgola(d.peggiore.tasso) + "%", "rosso")}</div>` : `<p class="mut" style="margin:10px 4px 0">Nel periodo c’è un solo corso con iscrizioni: per un confronto ne servono almeno due.</p>`}</div></div>
      <div class="card" style="margin-top:14px"><h2>Corso per corso</h2><div class="tw" style="margin-top:8px"><table><tr><th>Corso</th><th class="n">Iscrizioni</th><th class="n">Completate</th><th class="n">Completamento</th></tr>
        ${d.corsi.map(c => `<tr><td><a href="#corsi/c/${c.id}/andamento">${esc(c.titolo)}</a></td><td class="n">${c.iscritti}</td><td class="n">${c.completati}</td><td class="n">${virgola(c.tasso)}%</td></tr>`).join("")}</table></div>
        <p class="mut" style="margin:10px 0 0;font-size:13px">Completamento = iscrizioni completate ÷ iscrizioni del periodo. Avanzamento medio = media di lezioni completate ÷ lezioni pubblicate. Tempo medio = giorni fra iscrizione e completamento.</p></div>`;
    m.innerHTML = testa + scelta + corpo;
    collega(m);
    $$("[data-per]", m).forEach(b => b.onclick = () => { periodo = +b.dataset.per; cruscotto(m); });
  }

  // ------------------------------------------------------------ iscritti: elenco e scheda di una persona (team)
  async function iscritti(m) {
    m.innerHTML = `<h1>Iscritti ai corsi</h1><p class="sotto">Tutte le persone iscritte ad almeno un corso. Apri una persona per vedere lezione per lezione cosa ha fatto, i quiz, e per darle o toglierle un corso.</p>${schedeTeam("iscritti")}
      <input type="search" id="cz_ic" placeholder="Cerca per nome o mail…" style="width:100%;margin-bottom:12px" aria-label="Cerca tra gli iscritti"><div id="cz_il"></div>`;
    collega(m);
    let giro = 0, attesa;
    const carica = async () => { const n = ++giro, d = await api("/api/corsi/iscritti?q=" + encodeURIComponent($("#cz_ic", m).value.trim())), box = $("#cz_il", m); if (n !== giro || !box) return;
      if (d.errore) { box.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
      box.innerHTML = `<div class="card">${d.persone.length ? `<div class="tw"><table><tr><th>Persona</th><th class="n">Corsi</th><th class="n">Completati</th><th>Ultima attività</th></tr>
        ${d.persone.map(p => `<tr class="clic" data-p="${p.contatto_id}" tabindex="0"><td><b>${esc(p.nome)}</b>${p.profilo ? "" : " " + pill("Non ancora registrata", "oro")}<br><small class="mut">${esc(p.email || "")}</small></td><td class="n">${p.corsi}</td><td class="n">${p.completati}</td><td style="white-space:nowrap">${p.ultima ? data(p.ultima) : "mai"}</td></tr>`).join("")}</table></div>`
        : $("#cz_ic", m).value.trim() ? vuoto("Nessun iscritto con questo nome", "Controlla come è scritto, oppure cerca la persona tra i contatti e iscrivila da un corso.") : vuoto("Ancora nessun iscritto", "Le persone compaiono qui quando si iscrivono a un corso, o quando le iscrivi tu dalla scheda «Iscritti e andamento» di un corso.")}</div>`;
      $$("[data-p]", box).forEach(r => { r.onclick = () => va("p/" + r.dataset.p); r.onkeydown = e => { if (e.key === "Enter") va("p/" + r.dataset.p); }; }); };
    $("#cz_ic", m).oninput = () => { clearTimeout(attesa); attesa = setTimeout(carica, 250); };
    carica();
  }

  async function persona(m, id) {
    const d = await api("/api/corsi/iscritti/" + id);
    if (d.errore) { m.innerHTML = `${indietro("Iscritti", "iscritti")}<div class="avviso rosso">${esc(d.errore)}</div>`; return collega(m); }
    const p = d.persona, ridisegna = () => persona(m, id);
    m.innerHTML = `${indietro("Iscritti", "iscritti")}<h1 style="overflow-wrap:anywhere">${esc(p.nome)}</h1>
      <p class="sotto">${esc([p.email, p.uo].filter(Boolean).join(" · "))}${p.profilo ? "" : " " + pill("Non ancora registrata", "oro")}<br>Ultimo accesso alla piattaforma: <b>${p.ultimo_accesso ? dataOra(p.ultimo_accesso) : "mai"}</b> · ultima attività nei corsi: <b>${p.ultima_attivita ? dataOra(p.ultima_attivita) : "nessuna"}</b></p>
      <div class="card"><h2>Concedi un corso</h2>${d.altri.length ? `<div class="campi" style="margin-top:10px" id="cz_pc"><label>Corso<select name="corso">${d.altri.map(c => `<option value="${c.id}">${esc(c.titolo)}${c.stato === "bozza" ? " (bozza)" : ""}</option>`).join("")}</select></label>
          <label>Data d’inizio (facoltativa)<input type="date" name="inizio"></label><label>Durata in giorni (facoltativa)<input type="number" name="giorni" min="1" max="3650" placeholder="senza scadenza"></label></div>
        <div class="barra" style="margin:12px 0 0"><button class="b p" id="cz_pcb">Concedi il corso</button><span class="err" id="cz_pce" role="alert"></span></div>` : `<p class="mut" style="margin:8px 0 0">È già iscritta a tutti i corsi.</p>`}</div>
      ${d.corsi.length ? d.corsi.map((k, n) => `<div class="card" data-k="${n}"><div class="cz-fila" style="padding:0 0 8px"><span class="cresce"><h2><a href="#corsi/c/${k.corso.id}/andamento">${esc(k.corso.titolo)}</a></h2>
            <small class="mut" style="display:inline-flex;gap:6px;flex-wrap:wrap;align-items:center;margin-top:4px">${k.iscrizione.completato ? pill("Completato il " + data(k.iscrizione.completato), "verde") : pill(`${k.fatte} di ${k.totale} · ${k.percento}%`, k.fatte ? "oro" : "")}${accessoPill(k.accesso) || pill("Senza scadenza")}${k.corso.stato === "bozza" ? pill("Corso in bozza", "oro") : ""}<span>iscritta il ${data(k.iscrizione.quando)}${k.iscrizione.origine ? " (" + esc(k.iscrizione.origine) + ")" : ""}</span></small></span>
          <span class="barra" style="margin:0">${k.iscrizione.completato && k.corso.certificato ? `<a class="b s" href="/api/corsi/${k.corso.id}/certificato?contatto=${p.id}" target="_blank" rel="noopener">Certificato</a>` : ""}<button class="b s" data-pacc="${n}">Accesso</button><button class="b s ${k.accesso.stato === "revocato" ? "" : "r"}" data-prev="${n}">${k.accesso.stato === "revocato" ? "Riapri" : "Revoca"}</button></span></div>
          ${prog(k.percento)}
          ${k.moduli.map(mo => `<h3 style="margin:14px 0 2px">${esc(mo.titolo)} <small class="mut" style="font-weight:400">${mo.fatte} di ${mo.totale}${mo.stato === "bozza" ? " · in bozza" : ""}</small></h3>
            ${mo.lezioni.length ? mo.lezioni.map(l => `<label class="cz-lz"><input type="checkbox" data-lez="${l.id}" data-c="${n}" ${l.completata ? "checked" : ""} aria-label="Completata: ${esc(l.titolo)}"><span>${esc(l.titolo)}${l.bozza ? " " + pill("Bozza", "oro") : ""}<br>
              <small class="mut">${l.completata ? `Completata il ${dataOra(l.completata)}${l.da_team ? ` · segnata dal team (${esc(l.da_team)})` : ""}` : l.aperta ? `Aperta il ${dataOra(l.aperta)}, non completata` : "Mai aperta"}</small></span></label>`).join("") : `<p class="mut" style="margin:4px 0">Nessuna lezione.</p>`}`).join("")}
          ${k.quiz.length ? `<h3 style="margin:14px 0 6px">Quiz</h3><div class="tw"><table><tr><th>Quiz</th><th class="n">Tentativi</th><th class="n">Migliore</th><th>Esito</th><th>Ultimo</th></tr>
            ${k.quiz.map(z => `<tr><td>${esc(z.titolo)}<br><small class="mut">${z.lezione ? esc(z.lezione) : "Quiz finale del corso"} · soglia ${z.soglia}%</small></td><td class="n">${z.tentativi}</td><td class="n">${z.migliore == null ? "—" : z.migliore + "%"}</td><td>${!z.tentativi ? `<span class="mut">non fatto</span>` : z.superato ? pill("Superato", "verde") : pill("Non superato", "rosso")}</td><td style="white-space:nowrap">${z.ultimo ? data(z.ultimo) : "—"}</td></tr>`).join("")}</table></div>` : ""}
          <p class="mut" style="margin:12px 0 0;font-size:13px">La spunta segna la lezione come completata per conto della persona: resta scritto che l’ha messa il team, e da chi.</p></div>`).join("")
        : `<div class="card">${vuoto("Non segue ancora nessun corso", "Scegli un corso qui sopra e premi «Concedi il corso».")}</div>`}`;
    collega(m);
    if ($("#cz_pcb", m)) $("#cz_pcb", m).onclick = async () => { const j = modulo($("#cz_pc", m)); const r = await api(`/api/corsi/${j.corso}/iscrizioni`, {json: {contatto_id: p.id, inizio: j.inizio, giorni: j.giorni}});
      if (r.errore) { $("#cz_pce", m).textContent = r.errore; return; } avviso("Corso concesso"); ridisegna(); };
    $$("[data-pacc]", m).forEach(b => b.onclick = () => { const k = d.corsi[+b.dataset.pacc]; dialogoAccesso(k.corso.id, p.id, p.nome, k.accesso, ridisegna); });
    $$("[data-prev]", m).forEach(b => b.onclick = async () => { const k = d.corsi[+b.dataset.prev], revoca = k.accesso.stato !== "revocato";
      if (revoca && !await conferma(`Revocare a ${p.nome} l’accesso a «${k.corso.titolo}»? Il corso non si aprirà più; progressi, quiz e certificato restano e l’accesso si può riaprire quando vuoi.`, "Revoca")) return;
      const r = await api(`/api/corsi/${k.corso.id}/iscrizioni/${p.id}/accesso`, {json: {revocato: revoca}}); if (r.errore) return avviso(r.errore, "rosso"); avviso(revoca ? "Accesso revocato" : "Accesso riaperto"); ridisegna(); });
    $$("[data-lez]", m).forEach(s => s.onchange = async () => { s.disabled = true; const r = await api(`/api/corsi/lezioni/${s.dataset.lez}/completa-team`, {json: {contatto_id: p.id, fatta: s.checked}});
      if (r.errore) { s.disabled = false; s.checked = !s.checked; return avviso(r.errore, "rosso"); } avviso(r.corso_completato ? "Lezione segnata: il corso risulta completato" : s.checked ? "Lezione segnata come completata" : "Segno tolto"); ridisegna(); });
  }

  // ------------------------------------------------------------ valutazioni: i tentativi dei quiz (team)
  const filtriVal = {corso: "", esito: ""};
  async function valutazioni(m) {
    const qs = new URLSearchParams(Object.entries(filtriVal).filter(([, v]) => v)).toString(), d = await api("/api/corsi/valutazioni" + (qs ? "?" + qs : ""));
    const testa = `<h1>Valutazioni</h1><p class="sotto">Tutti i tentativi dei quiz, dal più recente: chi li ha fatti, con che punteggio e se li ha superati. Si possono filtrare ed esportare.</p>${schedeTeam("valutazioni")}`;
    if (d.errore) { m.innerHTML = `${testa}<div class="avviso rosso">${esc(d.errore)}</div>`; return collega(m); }
    const r = d.riassunto, filtrato = filtriVal.corso || filtriVal.esito;
    m.innerHTML = `${testa}<div class="barra"><label class="c" style="flex:1 1 200px">Corso<select id="cz_vc"><option value="">Tutti i corsi</option>${d.corsi.map(c => `<option value="${c.id}" ${String(c.id) === filtriVal.corso ? "selected" : ""}>${esc(c.titolo)}</option>`).join("")}</select></label>
        <label class="c" style="flex:1 1 160px">Esito<select id="cz_ve2"><option value="">Tutti</option><option value="superato" ${filtriVal.esito === "superato" ? "selected" : ""}>Superati</option><option value="non_superato" ${filtriVal.esito === "non_superato" ? "selected" : ""}>Non superati</option></select></label>
        ${r.tentativi ? `<a class="b" style="align-self:flex-end" href="/api/corsi/valutazioni.csv${qs ? "?" + qs : ""}" download>Esporta CSV</a>` : ""}</div>
      ${r.tentativi ? `<div class="kpi"><div class="k"><span>Tentativi</span><b>${r.tentativi}</b></div><div class="k bene"><span>Superati</span><b>${r.superati}</b><small class="mut">${cento(r.superati, r.tentativi)}% dei tentativi</small></div><div class="k"><span>Punteggio medio</span><b>${virgola(r.media)}%</b></div></div>
        <div class="card"><div class="tw"><table><tr><th>Quando</th><th>Persona</th><th>Corso e quiz</th><th class="n">Punteggio</th><th>Esito</th></tr>
          ${d.tentativi.map(t => `<tr><td style="white-space:nowrap">${dataOra(t.quando)}</td><td><a href="#corsi/p/${t.contatto_id}"><b>${esc(t.nome)}</b></a><br><small class="mut">${esc(t.email || "")}</small></td><td>${esc(t.corso)}<br><small class="mut">${esc(t.quiz)} · ${esc(t.lezione)}</small></td>
            <td class="n">${t.punteggio}%<br><small class="mut">soglia ${t.soglia}%</small></td><td>${t.superato ? pill("Superato", "verde") : pill("Non superato", "rosso")}</td></tr>`).join("")}</table></div>
          ${r.tentativi > d.tentativi.length ? `<p class="mut" style="margin:10px 0 0">Qui vedi i ${d.tentativi.length} tentativi più recenti su ${r.tentativi}: nel file CSV ci sono tutti.</p>` : ""}</div>`
        : `<div class="card">${filtrato ? vuoto("Nessun tentativo con questi filtri", "Cambia corso o esito per vedere gli altri.") : vuoto("Ancora nessun quiz fatto", "Quando un iscritto consegna un quiz, il tentativo compare qui. I quiz si creano nelle lezioni o alla fine del corso.")}</div>`}`;
    collega(m);
    $("#cz_vc", m).onchange = e => { filtriVal.corso = e.target.value; valutazioni(m); };
    $("#cz_ve2", m).onchange = e => { filtriVal.esito = e.target.value; valutazioni(m); };
  }

  async function commentiTutti(m) {
    m.innerHTML = `<h1>Commenti alle lezioni</h1><p class="sotto">Le domande e i commenti scritti dagli iscritti sotto le lezioni di tutti i corsi, dal più recente. Per rispondere apri la lezione.</p>${schedeTeam("commenti")}<div id="cz_s"></div>`;
    collega(m);
    return schedaCommenti($("#cz_s", m), 0, true);
  }

  // ------------------------------------------------------------ la vista
  App.registra("corsi", {titolo: "Corsi", gruppo: "Formazione", ordine: 20, soloTeam: false,
    async disegna(m, par) {
      const [a, b, c] = (par || "").split("/"), n = +b;
      if (io.team && a === "cruscotto") return cruscotto(m);
      if (io.team && a === "iscritti") return iscritti(m);
      if (io.team && a === "p" && n) return persona(m, n);
      if (io.team && a === "valutazioni") return valutazioni(m);
      if (io.team && a === "commenti") return commentiTutti(m);
      if (a === "c" && n) return io.team && c !== "anteprima" ? gestione(m, n, c) : corso(m, n);
      if (a === "l" && n) return lezione(m, n);
      if (a === "q" && n) return quiz(m, n);
      if (io.team && a === "m" && n) return modLezione(m, n);
      if (io.team && a === "qm" && n) return modQuiz(m, n, +c || 0);
      return catalogo(m, a === "miei");
    }});
})();
