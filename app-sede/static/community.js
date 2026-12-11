// Community dei soci e pagina «Casa». Dei soci si vedono solo i nomi.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, iniziali, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;

  // Numero delle segnalazioni aperte accanto alla voce di menu (solo team). Il nucleo lo ricorda tra una pagina e l'altra.
  let aperte = 0;
  const mettiConto = n => { if (n !== undefined) aperte = n || 0; App.conto("community", io.team ? aperte : 0); };
  if (io.team) api("/api/community/conto").then(r => mettiConto(r.segnalazioni));
  // «Riservato ai livelli»: il campo e le etichette li offre il modulo Livelli (se c'è).
  const Liv = () => App.livelli || {elenco: async () => [], campo: () => "", letti: () => undefined, pillole: () => ""};

  // «5 min fa», «ieri», poi la data. adesso = l'ora del server, così non contano i fusi di chi guarda.
  function quando(t, adesso) {
    const s = (new Date(adesso) - new Date(t)) / 1000;
    let f;
    if (!(s >= 0)) f = data(t);
    else if (s < 60) f = "adesso";
    else if (s < 3600) f = `${Math.floor(s / 60)} min fa`;
    else if (s < 7200) f = "un’ora fa";
    else if (s < 86400) f = `${Math.floor(s / 3600)} ore fa`;
    else if (s < 172800) f = "ieri";
    else if (s < 604800) f = `${Math.floor(s / 86400)} giorni fa`;
    else f = data(t);
    return `<time datetime="${esc(t)}" title="${esc(dataOra(t))}">${f}</time>`;
  }
  const RIGHE = "white-space:pre-wrap;overflow-wrap:anywhere";
  const taglia = (t, n) => { t = String(t || "").replace(/\s+/g, " "); return t.length > n ? t.slice(0, n - 1) + "…" : t; };
  const chi = x => `<b>${esc(x.autore)}</b>${x.del_team ? " " + pill("Team", "verde") : ""}`;

  // ---------------------------------------------------------------- Casa
  // La pagina d'ingresso di tutti: funziona con qualunque livello. Mostra solo le sezioni che la persona può aprire
  // (App.permessa) e chiede i post solo a chi ha la community.
  const SCORCIATOIE = [
    ["community", "Chiedi, racconta, confrontati con gli altri."],
    ["corsi", "Segui i corsi quando vuoi, anche dal telefono."],
    ["strumenti", "Guide, moduli da scaricare e calcolatrici."],
    ["sondaggi", "Di’ la tua: bastano due minuti."],
    ["assemblee", "Date, convocazioni e documenti delle assemblee."],
    ["documenti", "Contratti e accordi, con la ricerca dentro al testo."],
    ["sportello", "Fai una domanda alla sede e segui la risposta."],
    ["appuntamenti", "Prenota un incontro con un delegato."],
    ["traguardi", "I tuoi progressi e i riconoscimenti ottenuti."],
    ["tessera", "La tua tessera, sempre con te."]];
  if (!$("#casa-stile")) {
    const st = document.createElement("style"); st.id = "casa-stile";
    st.textContent = `.casa-vie{display:grid;grid-template-columns:repeat(auto-fill,minmax(210px,1fr));gap:12px;margin-bottom:18px}
      .casa-via{display:flex;gap:12px;align-items:center;text-align:left;font:inherit;color:inherit;cursor:pointer;margin:0!important;transition:transform .12s,box-shadow .12s,border-color .12s}
      .casa-via:hover,.casa-via:focus-visible{border-color:var(--verde);transform:translateY(-2px);box-shadow:var(--ombra)}
      .casa-via .ic{flex:none;width:38px;height:38px;padding:9px;border-radius:11px;background:var(--verde2);color:var(--verde)}
      .casa-via span{flex:1;min-width:0}.casa-via b{display:block}.casa-via small{display:block;color:var(--mut);line-height:1.35}
      .casa-riga{width:100%;text-align:left;background:none;border-left:0;border-right:0;border-top:0;font:inherit;color:inherit;cursor:pointer}`;
    document.head.append(st);
  }

  App.registra("casa", {titolo: "Casa", gruppo: "", ordine: 2, async disegna(m) {
    const V = App.viste, aperta = id => V[id] && !V[id].nascosta && App.permessa(V[id]);
    const haCommunity = aperta("community");
    const d = haCommunity ? await api("/api/community/casa") : await api("/api/io");
    if (d.errore) { m.innerHTML = `<h1>Casa</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const sc = SCORCIATOIE.filter(([id]) => aperta(id));
    const riga = p => `<button type="button" class="casa-riga" data-apri="${p.id}">
        <span class="avatar" aria-hidden="true">${esc(iniziali(p.autore))}</span>
        <span class="cresce"><span style="display:block;overflow-wrap:anywhere">${esc(taglia(p.testo, 140)) || "<i>Foto</i>"}</span>
        <small class="mut">${esc(p.autore)} · ${esc(p.spazio)} · ${quando(p.creato, d.adesso)}${p.n_commenti ? ` · ${p.n_commenti} ${p.n_commenti === 1 ? "commento" : "commenti"}` : ""}</small></span></button>`;
    const saluto = io.team ? `Questa è la pagina d’ingresso di ${esc(d.sede)}: ognuno ci trova gli avvisi e le sezioni del suo livello.`
      : io.esterno ? `Ti diamo il benvenuto nello spazio che ${esc(d.sede)} apre anche a chi non fa parte della sede. Qui sotto trovi quello che è stato preparato per te.`
      : `Ti diamo il benvenuto nella sede digitale di ${esc(d.sede)}. Qui trovi gli avvisi della sede, quello che scrivono i colleghi e le aree pensate per te.`;
    m.innerHTML = `<h1>Ciao, ${esc(io.nome.split(" ")[0])} ${io.livello && !io.team ? `<span class="pill livello" style="vertical-align:middle" title="Il tuo livello di accesso">${esc(io.livello)}</span>` : ""}</h1>
      <p class="sotto">${saluto}</p>
      ${io.team ? `<div class="avviso">Tu vedi tutto perché sei del team. Gli altri vedono solo le sezioni del loro livello (si decide in «Livelli») e, se hanno la community, gli annunci che fissi in alto.</div>` : ""}
      ${sc.length ? `<nav class="casa-vie" aria-label="Le tue sezioni">${sc.map(([id, s]) => `<button type="button" class="card casa-via" data-vai="${id}">${App.icona(id)}<span><b>${esc(V[id].titolo)}</b><small>${esc(s)}</small></span></button>`).join("")}</nav>`
        : `<div class="card">${vuoto("Per ora non ci sono sezioni aperte per te", "Appena la sede ne apre una per il tuo livello la trovi qui e nel menu. Se pensi che manchi qualcosa, scrivi alla sede.")}</div>`}
      ${haCommunity ? `<div class="due">
        <section class="card" aria-labelledby="casa_ev"><h2 id="casa_ev">In evidenza</h2>
          ${d.fissati.length ? `<div class="lista" style="margin-top:6px">${d.fissati.map(riga).join("")}</div>` : vuoto("Nessun annuncio in evidenza", io.team ? "Apri un post nella Community e scegli «Fissa in alto»: comparirà qui." : "Quando la sede ha una comunicazione importante la trovi qui.")}</section>
        <section class="card" aria-labelledby="casa_ul"><h2 id="casa_ul">Ultimi post</h2>
          ${d.ultimi.length ? `<div class="lista" style="margin-top:6px">${d.ultimi.map(riga).join("")}</div>` : vuoto("Ancora nessun post", d.spazi ? "Apri la Community e scrivi il primo: una domanda, una notizia, un’informazione utile." : io.team ? "Per cominciare apri la Community e crea il primo spazio." : "La community sta per partire: torna presto.")}
          <div class="barra" style="margin:12px 0 0"><button class="b" data-vai="community">Vai alla Community</button></div></section>
      </div>` : ""}`;
    $$("[data-vai]", m).forEach(b => b.onclick = () => App.vai(b.dataset.vai));
    $$("[data-apri]", m).forEach(b => b.onclick = () => App.vai("community", "p" + b.dataset.apri));
  }});

  // ---------------------------------------------------------------- Community
  App.registra("community", {titolo: "Community", gruppo: "Comunità", ordine: 30, soloTeam: false, async disegna(m, par) {
    if (par === "segnalazioni" && io.team) return segnalazioni(m);
    const unico = /^p\d+$/.test(par) ? +par.slice(1) : 0, spazio = /^\d+$/.test(par) ? +par : 0;
    const rs = await api("/api/community/spazi");
    if (rs.errore) { m.innerHTML = `<h1>Community</h1><div class="avviso rosso">${esc(rs.errore)}</div>`; return; }
    const livelli = io.team ? await Liv().elenco() : [];
    let spazi = rs.spazi, adesso = "", ultimo = 0, spaziCambiati = false, ascolto = false;
    const qui = spazi.find(s => s.id === spazio), posts = new Map();
    const scrivibili = () => spazi.filter(s => io.team || !s.solo_team);
    const z = document.createElement("div"); m.innerHTML = ""; m.append(z);

    // --- un post
    const htmlPost = p => `<article class="card" data-post="${p.id}" style="margin-top:14px" aria-label="Post di ${esc(p.autore)}">
        <div style="display:flex;gap:10px;align-items:center"><span class="avatar" aria-hidden="true">${esc(iniziali(p.autore))}</span>
          <div style="flex:1;min-width:0">${chi(p)}<br><small class="mut">${esc(p.spazio)} · ${quando(p.creato, adesso)}${p.modificato ? " · modificato" : ""}</small></div>
          ${p.fissato ? pill("In evidenza", "oro") : ""}</div>
        ${p.testo ? `<p style="${RIGHE};margin:12px 0 0">${esc(p.testo)}</p>` : ""}
        ${p.immagine ? `<img src="${esc(p.immagine)}" alt="Foto pubblicata da ${esc(p.autore)}" loading="lazy" style="display:block;max-width:100%;max-height:520px;border-radius:10px;margin-top:12px">` : ""}
        <div class="barra" style="margin:12px 0 0">
          <button class="b s ${p.piace ? "on" : ""}" data-fa="piace" aria-pressed="${p.piace}">Mi piace${p.n_piace ? " · " + p.n_piace : ""}</button>
          <button class="b s" data-fa="commenti" aria-expanded="false">${p.n_commenti ? `Commenti · ${p.n_commenti}` : "Commenta"}</button>
          <span class="spazio"></span>
          ${io.team ? `<button class="b s g" data-fa="fissa">${p.fissato ? "Togli dall’evidenza" : "Fissa in alto"}</button>` : ""}
          ${p.mio ? `<button class="b s g" data-fa="modifica">Modifica</button>` : ""}
          ${p.mio || io.team ? `<button class="b s g r" data-fa="elimina">Elimina</button>` : ""}
          ${p.mio ? "" : `<button class="b s g" data-fa="segnala">Segnala</button>`}
        </div><div data-zona hidden style="margin-top:12px;border-top:1px solid var(--bordo);padding-top:8px"></div></article>`;
    const nodo = id => $(`[data-post="${id}"]`, z);
    function rimetti(p) {  // ridisegna un post dopo una modifica, lasciando aperti i commenti se lo erano
      posts.set(p.id, p); const el = nodo(p.id); if (!el) return;
      const aperti = !$("[data-zona]", el).hidden; el.outerHTML = htmlPost(p); if (aperti) commenti(p.id);
    }

    // --- commenti
    async function commenti(pid, dati) {
      const el = nodo(pid); if (!el) return; const zona = $("[data-zona]", el), p = posts.get(pid);
      const r = dati || await api(`/api/community/post/${pid}/commenti`);
      if (r.errore) { zona.hidden = false; zona.innerHTML = `<p class="err">${esc(r.errore)}</p>`; return; }
      adesso = r.adesso || adesso; p.n_commenti = r.commenti.length;
      $('[data-fa="commenti"]', el).textContent = p.n_commenti ? `Commenti · ${p.n_commenti}` : "Commenta"; $('[data-fa="commenti"]', el).setAttribute("aria-expanded", "true");
      zona.hidden = false;
      zona.innerHTML = `${r.commenti.length ? `<div class="lista">${r.commenti.map(c => `<div style="align-items:flex-start" data-commento="${c.id}">
          <span class="avatar" aria-hidden="true" style="width:30px;height:30px;font-size:11px">${esc(iniziali(c.autore))}</span>
          <div class="cresce">${chi(c)} <small class="mut">· ${quando(c.creato, adesso)}${c.modificato ? " · modificato" : ""}</small>
            <div style="${RIGHE}" data-testo>${esc(c.testo)}</div>
            <div style="margin-top:2px">${c.mio ? `<button class="b s g" data-c="modifica">Modifica</button>` : ""}${c.mio || io.team ? `<button class="b s g r" data-c="elimina">Elimina</button>` : ""}${c.mio ? "" : `<button class="b s g" data-c="segnala">Segnala</button>`}</div></div></div>`).join("")}</div>` : `<p class="mut" style="margin:4px 0 8px">Ancora nessun commento: scrivi il primo.</p>`}
        <form style="display:flex;gap:8px;margin-top:8px"><input type="text" name="testo" maxlength="1500" autocomplete="off" aria-label="Scrivi un commento" placeholder="Scrivi un commento…" style="flex:1"><button class="b p" type="submit">Invia</button></form><div class="err" role="alert"></div>`;
      const f = $("form", zona), err = zona.lastElementChild;
      f.onsubmit = async e => { e.preventDefault(); const t = f.testo.value.trim(); if (!t) { f.testo.focus(); return; }
        f.querySelector("button").disabled = true; const x = await api(`/api/community/post/${pid}/commenti`, {json: {testo: t}});
        if (x.errore) { err.textContent = x.errore; f.querySelector("button").disabled = false; return; }
        await commenti(pid, x); const nf = $("form input", nodo(pid)); if (nf) nf.focus(); };
      $$("[data-c]", zona).forEach(b => b.onclick = async () => { const riga = b.closest("[data-commento]"), cid = +riga.dataset.commento, c = r.commenti.find(x => x.id === cid);
        if (b.dataset.c === "segnala") return segnala("commento", cid);
        if (b.dataset.c === "elimina") { if (!await conferma("Eliminare questo commento? Non si può recuperare.", "Elimina")) return;
          const x = await api(`/api/community/commenti/${cid}`, {method: "DELETE"}); if (x.errore) return avviso(x.errore, "rosso"); if (io.team) mettiConto(x.segnalazioni); return commenti(pid, x); }
        const d = dialogo(`<h2>Modifica il commento</h2><label class="c" style="margin-top:10px">Testo<textarea name="testo" maxlength="1500">${esc(c.testo)}</textarea></label>
          <div class="err" role="alert"></div><div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="cm_ok">Salva</button></div>`);
        $("#cm_ok", d).onclick = async () => { const x = await api(`/api/community/commenti/${cid}`, {json: modulo(d)}); if (x.errore) { $(".err", d).textContent = x.errore; return; } chiudi(); commenti(pid, x); }; });
    }

    // --- segnala
    function segnala(tipo, id) {
      const d = dialogo(`<h2>Segnala al team</h2><p class="sotto" style="margin-bottom:10px">Usa la segnalazione se ${tipo === "post" ? "questo post" : "questo commento"} è offensivo, fuori luogo o contiene dati personali. La legge solo il team; chi ha scritto non viene avvisato.</p>
        <label class="c">Cosa non va? (facoltativo)<textarea name="motivo" maxlength="500" placeholder="Due parole aiutano il team a capire."></textarea></label>
        <div class="err" role="alert"></div><div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="cm_ok">Invia la segnalazione</button></div>`);
      $("#cm_ok", d).onclick = async () => { const x = await api("/api/community/segnala", {json: {tipo, id, motivo: modulo(d).motivo}});
        if (x.errore) { $(".err", d).textContent = x.errore; return; } chiudi(); avviso(x.gia ? "L’avevi già segnalato: il team lo sta guardando." : "Segnalazione inviata al team. Grazie.");
        if (io.team && !x.gia) mettiConto(aperte + 1); };
    }

    // --- comandi di un post
    z.addEventListener("click", async e => {
      const b = e.target.closest("[data-fa]"); if (!b) return; const el = b.closest("[data-post]"), pid = +el.dataset.post, p = posts.get(pid), fa = b.dataset.fa;
      if (fa === "piace") { const x = await api(`/api/community/post/${pid}/reazione`, {method: "POST"}); if (x.errore) return avviso(x.errore, "rosso");
        Object.assign(p, x); b.classList.toggle("on", x.piace); b.setAttribute("aria-pressed", x.piace); b.textContent = "Mi piace" + (x.n_piace ? " · " + x.n_piace : ""); }
      else if (fa === "commenti") { const zona = $("[data-zona]", el); if (zona.hidden) { await commenti(pid); const i = $("form input", zona); if (i) i.focus(); } else { zona.hidden = true; b.setAttribute("aria-expanded", "false"); } }
      else if (fa === "segnala") segnala("post", pid);
      else if (fa === "fissa") { const x = await api(`/api/community/post/${pid}/fissa`, {json: {fissato: !p.fissato}}); if (x.errore) return avviso(x.errore, "rosso");
        avviso(x.post.fissato ? "Post fissato in alto: i soci lo vedono anche in Casa." : "Post tolto dall’evidenza."); if (unico) rimetti(x.post); else App.vai("community", par); }
      else if (fa === "elimina") { if (!await conferma(p.mio ? "Eliminare questo post con i suoi commenti? Non si può recuperare." : `Eliminare il post di ${p.autore} con i suoi commenti? Non si può recuperare.`, "Elimina")) return;
        const x = await api(`/api/community/post/${pid}`, {method: "DELETE"}); if (x.errore) return avviso(x.errore, "rosso"); if (io.team) mettiConto(x.segnalazioni);
        avviso("Post eliminato."); if (unico) return App.vai("community"); el.remove(); posts.delete(pid); if (!posts.size) App.vai("community", par); }
      else if (fa === "modifica") { const d = dialogo(`<h2>Modifica il post</h2><label class="c" style="margin-top:10px">Testo<textarea name="testo" maxlength="4000" style="min-height:160px">${esc(p.testo)}</textarea></label>
          ${p.immagine ? `<label style="display:flex;gap:8px;align-items:center;margin-top:10px"><input type="checkbox" name="togli_immagine"> Togli la foto</label>` : ""}
          <div class="err" role="alert"></div><div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Annulla</button><button class="b p" id="cm_ok">Salva</button></div>`);
        $("#cm_ok", d).onclick = async () => { const x = await api(`/api/community/post/${pid}`, {json: modulo(d)}); if (x.errore) { $(".err", d).textContent = x.errore; return; } chiudi(); adesso = x.adesso; rimetti(x.post); avviso("Post aggiornato."); }; }
    });

    // --- un solo post (ci si arriva da Casa e dalle segnalazioni)
    if (unico) {
      const r = await api(`/api/community/post/${unico}`);
      z.innerHTML = `<div class="barra"><button class="b" id="cm_ind">← Tutti i post</button></div><h1>Community</h1><p class="sotto">Un post e i suoi commenti.</p><div id="cm_lista"></div>`;
      $("#cm_ind", z).onclick = () => App.vai("community");
      if (r.errore) { $("#cm_lista", z).innerHTML = `<div class="card">${vuoto("Questo post non c’è più", "Forse chi l’ha scritto lo ha eliminato. Torna a tutti i post.")}</div>`; return; }
      adesso = r.adesso; posts.set(r.post.id, r.post); $("#cm_lista", z).innerHTML = htmlPost(r.post); commenti(r.post.id, r); return;
    }

    // --- pagina con gli spazi e l'elenco dei post
    const scr = scrivibili();
    const puoScrivere = qui ? (io.team || !qui.solo_team) : scr.length > 0;
    z.innerHTML = `<h1>Community</h1><p class="sotto">${io.esterno ? "Uno spazio per fare domande, leggere gli avvisi e confrontarsi. Delle altre persone vedi solo il nome." : "Lo spazio dei soci: domande, notizie dai reparti, avvisi della sede. Dei colleghi vedi solo il nome."}</p>
      ${io.team ? `<div class="barra"><button class="b" id="cm_spazi">Gestisci gli spazi</button><button class="b ${aperte ? "oro" : ""}" id="cm_segn">Segnalazioni${aperte ? " · " + aperte : ""}</button></div>` : ""}
      ${spazi.length ? `<div class="schede" role="tablist" aria-label="Spazi della community"><button role="tab" aria-selected="${!qui}" class="${qui ? "" : "on"}" data-spazio="">Tutti</button>${spazi.map(s => `<button role="tab" aria-selected="${qui === s}" class="${qui === s ? "on" : ""}" data-spazio="${s.id}">${esc(s.nome)}</button>`).join("")}</div>
        ${qui ? `<p class="mut" style="margin:-6px 0 14px">${esc(qui.descrizione)}${qui.solo_team ? ` ${pill("Pubblica solo il team", "blu")}` : ""}${io.team ? " " + Liv().pillole(qui.livelli, livelli) : ""}</p>` : ""}
        ${puoScrivere ? `<div class="card" id="cm_nuovo"><label class="c">${qui ? `Scrivi in «${esc(qui.nome)}»` : "Scrivi alla community"}<textarea name="testo" maxlength="4000" placeholder="Una domanda, una notizia dal reparto, un’informazione utile ai colleghi…"></textarea></label>
            <div id="cm_ant" hidden style="margin-top:8px"></div>
            <div class="barra" style="margin:10px 0 0">
              ${qui ? "" : `<label class="mut" style="font-size:13px">Spazio <select name="spazio_id">${scr.map(s => `<option value="${s.id}">${esc(s.nome)}</option>`).join("")}</select></label>`}
              <button class="b" type="button" id="cm_foto">Aggiungi una foto</button><input type="file" id="cm_file" accept="image/jpeg,image/png,image/webp" hidden>
              <span class="spazio"></span><button class="b p" id="cm_pub">Pubblica</button></div><div class="err" role="alert" id="cm_err"></div></div>`
          : `<div class="avviso">${qui ? "In questo spazio pubblica solo il team: tu puoi commentare e mettere «Mi piace»." : "Per ora pubblica solo il team: tu puoi commentare e mettere «Mi piace»."}</div>`}
        <div id="cm_lista" aria-live="polite"></div><div class="barra" style="margin:16px 0 0;justify-content:center"><button class="b" id="cm_altri" hidden style="display:none">Carica altri</button></div>`
        : `<div class="card">${io.team ? `${vuoto("La community è pronta: manca il primo spazio", "Uno spazio è una stanza a tema. Puoi partire dai due più usati (gli annunci della sede e una bacheca libera) o crearne uno tuo.")}<div class="barra" style="justify-content:center;margin:0 0 12px"><button class="b p" id="cm_cons">Crea «Annunci» e «Bacheca»</button><button class="b" id="cm_primo">Crea uno spazio tuo</button></div>`
          : vuoto("La community sta per partire", "Il team sta preparando gli spazi: appena sono pronti li trovi qui.")}</div>`}`;
    $$("[data-spazio]", z).forEach(b => b.onclick = () => App.vai("community", b.dataset.spazio));
    if (io.team) {
      $("#cm_spazi", z).onclick = () => gestisci();
      $("#cm_segn", z).onclick = () => App.vai("community", "segnalazioni");
      if ($("#cm_primo", z)) $("#cm_primo", z).onclick = () => gestisci();
      if ($("#cm_cons", z)) $("#cm_cons", z).onclick = async () => {
        await api("/api/community/spazi", {json: {nome: "Annunci", descrizione: "Le comunicazioni della sede.", solo_team: true}});
        const x = await api("/api/community/spazi", {json: {nome: "Bacheca", descrizione: "Domande, notizie dai reparti, quattro chiacchiere tra colleghi."}});
        if (x.errore) return avviso(x.errore, "rosso"); avviso("Spazi creati: ora puoi scrivere il primo post."); App.vai("community"); };
    }
    if (!spazi.length) return;

    // scrivere un post
    if (puoScrivere) {
      const file = $("#cm_file", z), ant = $("#cm_ant", z), err = $("#cm_err", z); let url = "";
      const pulisciFoto = () => { file.value = ""; ant.hidden = true; ant.innerHTML = ""; if (url) URL.revokeObjectURL(url); url = ""; $("#cm_foto", z).textContent = "Aggiungi una foto"; };
      $("#cm_foto", z).onclick = () => file.click();
      file.onchange = () => { const f = file.files[0]; err.textContent = ""; if (!f) return pulisciFoto();
        if (!["image/jpeg", "image/png", "image/webp"].includes(f.type)) { pulisciFoto(); err.textContent = "Questo file non è una foto che possiamo pubblicare: servono JPEG, PNG o WebP."; return; }
        if (f.size > 5 * 1024 * 1024) { pulisciFoto(); err.textContent = "La foto pesa più di 5 MB: scegline una più leggera o riducila."; return; }
        if (url) URL.revokeObjectURL(url); url = URL.createObjectURL(f); ant.hidden = false; $("#cm_foto", z).textContent = "Cambia foto";
        ant.innerHTML = `<div style="display:flex;gap:10px;align-items:center"><img src="${url}" alt="Anteprima della foto scelta" style="width:72px;height:72px;object-fit:cover;border-radius:10px"><span class="cresce mut" style="flex:1;min-width:0;overflow-wrap:anywhere">${esc(f.name)}</span><button class="b s" type="button" id="cm_via">Togli</button></div>`;
        $("#cm_via", ant).onclick = pulisciFoto; };
      $("#cm_pub", z).onclick = async () => { const c = $("#cm_nuovo", z), t = $("textarea", c).value.trim(), f = file.files[0]; err.textContent = "";
        if (!t && !f) { err.textContent = "Scrivi qualcosa o aggiungi una foto prima di pubblicare."; $("textarea", c).focus(); return; }
        const fd = new FormData(); fd.append("testo", t); fd.append("spazio_id", qui ? qui.id : $("select", c).value); if (f) fd.append("immagine", f);
        const b = $("#cm_pub", z); b.disabled = true; b.textContent = "Pubblico…"; const x = await api("/api/community/post", {body: fd}); b.disabled = false; b.textContent = "Pubblica";
        if (x.errore) { err.textContent = x.errore; return; }
        $("textarea", c).value = ""; pulisciFoto(); adesso = x.adesso; posts.set(x.post.id, x.post);
        const l = $("#cm_lista", z); if ($(".vuoto", l)) l.innerHTML = ""; const primo = $$("[data-post]", l).find(a => !posts.get(+a.dataset.post).fissato);
        if (primo) primo.insertAdjacentHTML("beforebegin", htmlPost(x.post)); else l.insertAdjacentHTML("beforeend", htmlPost(x.post)); avviso("Pubblicato."); };
    }

    // elenco con «Carica altri»
    async function carica() {
      const l = $("#cm_lista", z), altri = $("#cm_altri", z); altri.disabled = true;
      const r = await api(`/api/community/post?spazio=${qui ? qui.id : ""}${ultimo ? "&prima=" + ultimo : ""}`); altri.disabled = false;
      if (r.errore) { if (!ultimo) l.innerHTML = `<div class="avviso rosso" style="margin-top:14px">${esc(r.errore)}</div>`; else avviso(r.errore, "rosso"); return; }
      adesso = r.adesso; const nuovi = [...(r.fissati || []), ...r.post]; nuovi.forEach(p => posts.set(p.id, p));
      if (!ultimo && !nuovi.length) l.innerHTML = `<div class="card" style="margin-top:14px">${vuoto("Ancora nessun post", puoScrivere ? "Rompi il ghiaccio: scrivi il primo nel riquadro qui sopra." : "Appena il team pubblica qualcosa lo trovi qui.")}</div>`;
      else l.insertAdjacentHTML("beforeend", nuovi.map(htmlPost).join(""));
      if (r.post.length) ultimo = r.post[r.post.length - 1].id; altri.hidden = !r.altri; altri.style.display = r.altri ? "" : "none";
    }
    $("#cm_altri", z).onclick = carica;
    await carica();

    // --- gestione degli spazi (team)
    function gestisci(inModifica) {
      const s0 = inModifica || {};
      const d = dialogo(`<h2>Spazi della community</h2><p class="sotto" style="margin-bottom:10px">Ogni spazio è una stanza a tema. In uno spazio per gli annunci conviene far pubblicare solo il team: i soci possono comunque commentare.</p>
        ${spazi.length ? `<div class="lista" style="margin-bottom:14px">${spazi.map(s => `<div><span class="cresce"><b>${esc(s.nome)}</b> ${s.solo_team ? pill("Pubblica solo il team", "blu") : ""} ${Liv().pillole(s.livelli, livelli)}<br><small class="mut">${esc(s.descrizione || "Senza descrizione")} · ${s.post} post</small></span>
          <button class="b s" data-m="${s.id}" aria-label="Modifica lo spazio ${esc(s.nome)}">Modifica</button><button class="b s r" data-e="${s.id}" aria-label="Elimina lo spazio ${esc(s.nome)}">Elimina</button></div>`).join("")}</div>` : ""}
        <h3>${s0.id ? `Modifica «${esc(s0.nome)}»` : "Nuovo spazio"}</h3>
        <div class="campi" style="margin-top:8px"><label>Nome<input type="text" name="nome" maxlength="60" value="${esc(s0.nome || "")}" placeholder="Es. Bacheca"></label>
          <label>A cosa serve<input type="text" name="descrizione" maxlength="240" value="${esc(s0.descrizione || "")}" placeholder="Una riga che lo spiega ai soci"></label></div>
        <label style="display:flex;gap:8px;align-items:center;margin-top:12px"><input type="checkbox" name="solo_team" ${s0.solo_team ? "checked" : ""}> Solo il team può pubblicare (gli altri commentano)</label>
        ${Liv().campo(livelli, s0.livelli || [], "la community")}
        <div class="err" role="alert"></div><div class="barra" style="margin:14px 0 0;justify-content:flex-end"><button class="b" data-chiudi>Chiudi</button>${s0.id ? `<button class="b" id="cm_ann">Annulla la modifica</button>` : ""}<button class="b p" id="cm_ok">${s0.id ? "Salva" : "Crea lo spazio"}</button></div>`);
      if (!ascolto) { ascolto = true; d.closest("dialog").addEventListener("close", () => { ascolto = false; if (spaziCambiati) App.vai("community", par); }, {once: true}); }
      const dopo = x => { if (x.errore) { $(".err", d).textContent = x.errore; return false; } spazi = x.spazi; spaziCambiati = true; return true; };
      $$("[data-m]", d).forEach(b => b.onclick = () => gestisci(spazi.find(s => s.id === +b.dataset.m)));
      if ($("#cm_ann", d)) $("#cm_ann", d).onclick = () => gestisci();
      $$("[data-e]", d).forEach(b => b.onclick = async () => { const s = spazi.find(x => x.id === +b.dataset.e);
        if (!await conferma(s.post ? `Eliminare lo spazio «${s.nome}» con i suoi ${s.post} post e tutti i commenti? Non si può recuperare.` : `Eliminare lo spazio «${s.nome}»?`, "Elimina")) return;
        if (dopo(await api(`/api/community/spazi/${s.id}`, {method: "DELETE"}))) gestisci(); });
      $("#cm_ok", d).onclick = async () => { const j = modulo(d), liv = Liv().letti(d); if (liv !== undefined) j.livelli = liv; if (s0.id) j.id = s0.id; if (dopo(await api("/api/community/spazi", {json: j}))) { avviso(s0.id ? "Spazio aggiornato." : "Spazio creato."); gestisci(); } };
    }
  }});

  // ---------------------------------------------------------------- Segnalazioni (team)
  async function segnalazioni(m) {
    const r = await api("/api/community/segnalazioni");
    m.innerHTML = `<div class="barra"><button class="b" id="sg_ind">← Community</button></div><h1>Segnalazioni</h1>
      <p class="sotto">I contenuti che i soci hanno chiesto al team di guardare. Se è tutto a posto archivia la segnalazione; se il contenuto non va, eliminalo. Chi ha scritto non viene avvisato in automatico.</p><div id="sg"></div>`;
    $("#sg_ind", m).onclick = () => App.vai("community");
    const disegna = d => {
      if (d.errore) { $("#sg", m).innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
      mettiConto(d.segnalazioni.length);
      $("#sg", m).innerHTML = d.segnalazioni.length ? d.segnalazioni.map(s => `<div class="card" data-s="${s.id}">
          <div><b>${esc(s.da || "Un socio")}</b> ha segnalato un ${s.tipo === "post" ? "post" : "commento"} di <b>${esc(s.autore)}</b> <small class="mut">· ${quando(s.creato, d.adesso)}</small></div>
          ${s.motivo ? `<p style="margin:8px 0 0;${RIGHE}"><span class="mut">Motivo:</span> ${esc(s.motivo)}</p>` : `<p class="mut" style="margin:8px 0 0">Nessun motivo indicato.</p>`}
          <blockquote style="margin:10px 0 0;padding:8px 12px;border-left:3px solid var(--bordo);${RIGHE}">${esc(taglia(s.testo, 600)) || "<i>Solo foto</i>"}${s.con_foto ? ` ${pill("con foto")}` : ""}</blockquote>
          <div class="barra" style="margin:12px 0 0"><button class="b s" data-a="apri" data-p="${s.post_id}">Apri il post</button><span class="spazio"></span>
            <button class="b s" data-a="archivia">È tutto a posto: archivia</button><button class="b s r" data-a="elimina">Elimina il ${s.tipo === "post" ? "post" : "commento"}</button></div></div>`).join("")
        : `<div class="card">${vuoto("Nessuna segnalazione da guardare", "Quando un socio tocca «Segnala» su un post o un commento, lo trovi qui.")}</div>`;
      $$("[data-a]", m).forEach(b => b.onclick = async () => { const id = b.closest("[data-s]").dataset.s, s = d.segnalazioni.find(x => x.id === +id);
        if (b.dataset.a === "apri") return App.vai("community", "p" + b.dataset.p);
        if (b.dataset.a === "elimina" && !await conferma(`Eliminare il ${s.tipo === "post" ? "post" : "commento"} di ${s.autore}? Non si può recuperare.`, "Elimina")) return;
        const x = await api(`/api/community/segnalazioni/${id}`, {json: {azione: b.dataset.a}}); if (x.errore) return avviso(x.errore, "rosso");
        avviso(b.dataset.a === "elimina" ? "Contenuto eliminato." : "Segnalazione archiviata."); disegna(x); });
    };
    disegna(r);
  }
})();
