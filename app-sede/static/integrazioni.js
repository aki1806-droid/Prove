// Integrazioni: una scheda per servizio. Le chiavi non arrivano mai al browser: il server dice solo se ci sono
// e con quali 4 lettere finiscono. Ogni chiamata che costa parte da un pulsante e chiede conferma dicendo quanto consuma.
"use strict";
(() => {
  const {$, $$, esc, api, io, dataOra, avviso, conferma, pill, vuoto} = App;
  let S = null, radice = null;
  const admin = io.ruolo === "admin";

  const TESTI = {
    posta: {serve: "Per mandare mail ai contatti dalle automazioni: il benvenuto a chi si registra, i complimenti a chi finisce un corso.",
      dove: "I dati li dà chi gestisce la casella di posta della sede: nome del server SMTP, porta, utente e password. Con le caselle Google o Microsoft di solito serve una «password per le app», da creare nelle impostazioni di sicurezza dell'account.",
      prova: "La prova apre il collegamento e fa l'accesso, senza mandare niente."},
    sendfox: {serve: "La newsletter. I contatti della sede finiscono nelle liste di SendFox, da soli con le automazioni o tutti insieme con «Sincronizza».",
      dove: "In SendFox: Settings → API tokens (pagina sendfox.com/account/oauth) → crea un «personal access token» e incollalo qui. Con il piano gratuito funzionano la lettura delle liste e l'aggiunta dei contatti uno alla volta.",
      prova: "La prova legge i dati dell'account (nome e numero di contatti)."},
    elevenlabs: {serve: "La voce. Trasforma un testo in un audio con la voce scelta: serve ai corsi e ai video con l'avatar.",
      dove: "Nel pannello di ElevenLabs, alla voce «API keys»: crea una chiave che possa usare «Text to Speech» e leggere le voci. Poi premi «Aggiorna l'elenco» e scegli la voce.",
      prova: "La prova legge l'elenco delle voci e, se la chiave lo permette, quanti crediti restano. Non genera audio."},
    heygen: {serve: "I video con l'avatar. La voce è sempre un audio fatto con ElevenLabs: la piattaforma non usa mai la sintesi vocale di HeyGen.",
      dove: "Nel pannello di HeyGen, nelle impostazioni dell'API (guida: developers.heygen.com/docs/api-key). Incolla qui la chiave, poi premi «Aggiorna l'elenco» e scegli l'avatar.",
      prova: "La prova legge i dati dell'account e il saldo. Non crea video."},
    higgsfield: {serve: "Immagini e clip. Higgsfield ha un'API pubblica con un saldo prepagato suo, separato dall'abbonamento del sito.",
      dove: "Le credenziali sono due, un «Key ID» e un «Key secret», e si creano nella console per sviluppatori di Higgsfield (guida: docs.higgsfield.ai, pagina «Authentication»).",
      prova: "La prova chiede lo stato di una richiesta inesistente: serve solo a vedere se le credenziali sono accettate, non genera niente.",
      nota: "Per ora la piattaforma conserva le credenziali e prova il collegamento, ma non genera immagini da sola: ogni modello di Higgsfield ha una sua chiamata e un suo prezzo. Le immagini le prepara l'assistente, su richiesta."},
  };
  const TONO = {"collegato": "verde", "da provare": "oro", "errore": "rosso", "da collegare": ""};
  const NOMI = {posta: "Posta", sendfox: "SendFox", elevenlabs: "ElevenLabs", heygen: "HeyGen", higgsfield: "Higgsfield", sistema: "Sistema"};
  const s_ = id => S.servizi.find(x => x.id === id);

  function campo(s, c) {
    if (c.segreto) return `<div><label>${esc(c.etichetta)}<input type="password" name="${c.nome}" autocomplete="new-password" placeholder="${c.impostata ? "Lascia vuoto per tenerla" : "Incolla qui"}"></label>
      <small>${c.impostata ? `Impostata${c.coda ? ` · finisce con ••••${esc(c.coda)}` : ""} <button class="b s r" data-togli="${c.nome}" type="button" style="margin-left:6px">Togli</button>` : "Non impostata"}</small></div>`;
    if (c.scelte) return `<label>${esc(c.etichetta)}<select name="${c.nome}">${c.scelte.map(x => `<option value="${esc(x[0])}" ${x[0] === c.valore ? "selected" : ""}>${esc(x[1])}</option>`).join("")}</select></label>`;
    if (c.elenco) return `<div><label>${esc(c.etichetta)}<select name="${c.nome}" data-elenco="${c.elenco}">${c.valore ? `<option value="${esc(c.valore)}">${esc(c.valore_nome || c.valore)}</option>` : `<option value="">Prima premi «Aggiorna l'elenco»</option>`}</select></label>
      <div class="barra" style="margin:6px 0 0"><button class="b s" type="button" data-carica="${c.elenco}">Aggiorna l'elenco</button>${c.elenco === "avatar" ? `<span style="font-size:13px"><input type="checkbox" data-pubblici id="in_pubblici" style="width:auto;margin:0;vertical-align:middle"> <label for="in_pubblici" style="display:inline">anche quelli pubblici</label></span>` : ""}</div><small class="err" data-elerr></small></div>`;
    return `<label>${esc(c.etichetta)}<input type="text" name="${c.nome}" value="${esc(c.valore)}" placeholder="${esc(c.nome === "modello" ? S.modello_predefinito : c.esempio || "")}">
      ${c.nome === "modello" ? `<small>Vuoto = ${esc(S.modello_predefinito)}. Puoi scrivere un altro modello.</small>` : ""}</label>`;
  }
  const sola = c => `<dt>${esc(c.etichetta)}</dt><dd>${c.segreto ? (c.impostata ? `impostata${c.coda ? ` · ••••${esc(c.coda)}` : ""}` : "non impostata") : esc(c.valore_nome || (c.scelte && (c.scelte.find(x => x[0] === c.valore) || [])[1]) || c.valore || "—")}</dd>`;

  function extra(s) {
    if (s.id === "higgsfield") return `<div class="avviso" style="margin:14px 0 0">${esc(TESTI.higgsfield.nota)}</div>`;
    if (!s.pronta) return "";
    if (s.id === "posta") return `<h3 style="margin:18px 0 6px">Manda una mail di prova</h3>
      <div class="barra" style="margin:0"><input type="email" id="in_mail_a" placeholder="A quale indirizzo?" style="flex:1;min-width:170px" aria-label="Indirizzo per la mail di prova"><button class="b" id="in_mail">Manda</button></div><div id="in_mail_m" style="margin-top:6px"></div>`;
    if (s.id === "sendfox") return `<h3 style="margin:18px 0 6px">Sincronizza i contatti</h3>
      <p class="mut" style="margin:0 0 8px;font-size:13.5px">Manda a una lista di SendFox tutti i contatti iscritti, oppure quelli con un'etichetta. Prima ti dico quanti sono. Chi su SendFox si è disiscritto resta disiscritto.</p>
      <div class="campi" id="in_sf"><label>Lista di SendFox<select name="lista"><option value="">Prima premi «Leggi le liste»</option></select></label>
        <label>Chi mandare<select name="chi"><option value="iscritti">I contatti con stato «Iscritto»</option><option value="etichetta" ${S.etichette.length ? "" : "disabled"}>I contatti con un'etichetta…</option></select></label>
        <label id="in_sf_et" hidden>Etichetta<select name="etichetta">${S.etichette.map(e => `<option>${esc(e)}</option>`).join("")}</select></label></div>
      <div class="barra" style="margin:10px 0 0"><button class="b" id="in_sf_liste">Leggi le liste</button><button class="b" id="in_sf_conta" disabled>Conta quanti sono</button></div><div id="in_sf_m" style="margin-top:8px"></div>`;
    if (s.id === "elevenlabs") return `<h3 style="margin:18px 0 6px">Prova la voce</h3>
      <textarea id="in_voce_t" rows="3" maxlength="${S.prova_voce_max}" placeholder="Scrivi una frase da far dire alla voce…" aria-label="Testo da far dire alla voce"></textarea>
      <div class="barra" style="margin:8px 0 0"><button class="b" id="in_voce" disabled>Genera l'audio</button><span class="mut" id="in_voce_n" style="font-size:13.5px">0 caratteri · non consuma niente finché non premi</span></div>
      <div id="in_voce_m" style="margin-top:8px"></div>
      ${S.voci_prova.length ? `<div class="lista" style="margin-top:6px">${S.voci_prova.map(v => `<div style="flex-wrap:wrap"><span class="cresce" style="min-width:160px"><b>${esc(v.inizio || v.file)}</b><br><small>${esc(dataOra(v.quando))} · ${v.caratteri} caratteri · ${esc(v.modello || "")}</small></span><audio controls preload="none" src="/api/integrazioni/voce/${esc(v.file)}" style="max-width:100%;height:36px"></audio></div>`).join("")}</div>` : ""}`;
    if (s.id === "heygen") return `<h3 style="margin:18px 0 6px">Crea un video di prova</h3>
      ${S.voci_prova.length ? `<p class="mut" style="margin:0 0 8px;font-size:13.5px">L'avatar dice un audio già fatto con ElevenLabs (quelli di «Prova la voce»). Creare il video consuma crediti HeyGen, in proporzione alla durata.</p>
        <div class="campi" id="in_hg"><label>Audio<select name="audio">${S.voci_prova.map(v => `<option value="${esc(v.file)}">${esc((v.inizio || v.file).slice(0, 50))} · ${v.caratteri} car.</option>`).join("")}</select></label>
          <label>Titolo<input type="text" name="titolo" value="Video di prova" maxlength="120"></label></div>
        <div class="barra" style="margin:10px 0 0"><button class="b" id="in_hg_crea">Crea il video</button></div><div id="in_hg_m" style="margin-top:8px"></div>`
        : `<p class="mut" style="margin:0;font-size:13.5px">Serve prima un audio: generane uno con «Prova la voce» nella scheda di ElevenLabs. L'avatar non legge mai un testo con la voce di HeyGen.</p>`}
      ${S.video.length ? `<div class="lista" style="margin-top:6px">${S.video.map(v => `<div style="flex-wrap:wrap"><span class="cresce" style="min-width:160px"><b>${esc(v.titolo || "Video")}</b><br><small>${esc(dataOra(v.creato))}${v.errore ? " · " + esc(v.errore) : ""}</small></span>
        ${pill(v.stato, v.stato === "pronto" ? "verde" : v.stato === "non riuscito" ? "rosso" : "oro")}
        ${v.url ? `<a class="b s" href="${esc(v.url)}" target="_blank" rel="noopener noreferrer">Guarda</a>` : ""}${v.stato === "pronto" || v.stato === "non riuscito" ? "" : `<button class="b s" data-vid="${esc(v.video_id)}">Aggiorna</button>`}</div>`).join("")}</div>` : ""}`;
    return "";
  }

  function scheda(s) {
    const t = TESTI[s.id], p = s.prova, campi = s.campi;
    return `<div class="card" data-s="${s.id}" id="in_${s.id}">
      <div class="barra" style="margin:0 0 4px"><h2 style="flex:1">${esc(s.nome)}</h2>${pill(s.stato === "errore" ? "la prova non è riuscita" : s.stato, TONO[s.stato])}</div>
      <p class="mut" style="margin:0 0 12px;max-width:75ch">${esc(t.serve)}</p>
      ${admin ? `<div class="campi" data-campi>${campi.map(c => campo(s, c)).join("")}</div>` : `<dl>${campi.map(sola).join("")}</dl><p class="mut" style="margin:10px 0 0;font-size:13.5px">Chiavi e impostazioni le cambia un amministratore.</p>`}
      <details style="margin:12px 0 0"><summary style="cursor:pointer;color:var(--verde);font-weight:500">Dove si prende</summary><p class="mut" style="margin:6px 0 0;max-width:75ch">${esc(t.dove)}</p></details>
      <div class="barra" style="margin:14px 0 0">${admin ? `<button class="b p" data-salva>Salva</button>` : ""}<button class="b" data-prova ${s.pronta ? "" : "disabled"}>Prova il collegamento</button><span class="err" data-err role="alert"></span></div>
      <p class="mut" style="margin:6px 0 0;font-size:13px">${s.pronta ? esc(t.prova) : "Per provare il collegamento, prima " + (admin ? "compila i campi e salva." : "un amministratore deve impostarlo.")}</p>
      ${p ? `<div class="avviso ${p.ok ? "verde" : "rosso"}" style="margin:10px 0 0" data-esito>${esc(p.testo)} <small style="opacity:.8">(${esc(dataOra(p.quando))})</small></div>` : ""}
      ${extra(s)}</div>`;
  }

  function disegna() {
    const m = radice, collegati = S.servizi.filter(s => s.stato === "collegato").length;
    m.innerHTML = `<h1>Integrazioni</h1>
      <p class="sotto">I servizi esterni che la piattaforma usa: posta, newsletter, voce, video, immagini. ${collegati} su ${S.servizi.length} collegati. Le chiavi restano sul server: qui si vede solo se ci sono.</p>
      ${S.servizi.map(scheda).join("")}
      <h2 style="margin:26px 0 4px">Ultime operazioni</h2><p class="sotto">Che cosa è stato mandato o generato, e com'è andata.</p>
      <div class="card">${S.esiti.length ? `<div class="tw"><table><tr><th>Quando</th><th>Servizio</th><th>Che cosa</th><th>Esito</th><th>Chi</th></tr>
        ${S.esiti.map(e => `<tr><td style="white-space:nowrap">${esc(dataOra(e.quando))}</td><td>${esc(NOMI[e.servizio] || e.servizio)}</td><td style="min-width:180px;overflow-wrap:anywhere">${esc(e.cosa)}</td>
          <td style="min-width:160px">${e.ok ? pill("riuscito", "verde") : pill("non riuscito", "rosso")} ${esc(e.dettaglio || "")}</td><td>${esc(e.chi || "")}</td></tr>`).join("")}</table></div>`
        : vuoto("Ancora nessuna operazione", "Quando parte una mail, un contatto va su SendFox o si genera una voce, lo trovi qui.")}</div>`;
    S.servizi.forEach(s => collega(s, $(`[data-s="${s.id}"]`, m)));
  }
  const aggiorna = r => { const y = window.scrollY; S = r; disegna(); window.scrollTo(0, y); };

  function collega(s, c) {
    const err = $("[data-err]", c), dice = t => { err.textContent = t || ""; };
    if (admin) {
      $("[data-salva]", c).onclick = async () => {
        const j = {}; $$("[data-campi] [name]", c).forEach(i => { j[i.name] = i.value; if (i.dataset.elenco) j[i.name + "_nome"] = i.value ? i.selectedOptions[0].textContent : ""; });
        const r = await api(`/api/integrazioni/${s.id}/impostazioni`, {json: j});
        if (r.errore) return dice(r.errore);
        aggiorna(r); avviso("Impostazioni salvate");
      };
      $$("[data-togli]", c).forEach(b => b.onclick = async () => {
        if (!await conferma(`Togliere «${s.campi.find(x => x.nome === b.dataset.togli).etichetta}» di ${s.nome}? Finché non la rimetti, questo servizio non funziona.`, "Togli")) return;
        const r = await api(`/api/integrazioni/${s.id}/impostazioni`, {json: {togli: [b.dataset.togli]}});
        if (r.errore) return dice(r.errore);
        aggiorna(r); avviso("Chiave tolta");
      });
      $$("[data-carica]", c).forEach(b => b.onclick = async () => {
        const sel = $(`select[data-elenco="${b.dataset.carica}"]`, c), ee = $("[data-elerr]", b.closest("[data-campi] > div")), ora = sel.value; ee.textContent = ""; b.disabled = true;
        const pubblici = $("[data-pubblici]", c)?.checked;
        const r = await api(b.dataset.carica === "voci" ? "/api/integrazioni/elevenlabs/voci?aggiorna=1" : "/api/integrazioni/heygen/avatar?aggiorna=1" + (pubblici ? "&pubblici=1" : ""));
        b.disabled = false;
        if (r.errore) { ee.textContent = r.errore; return; }
        const voci = r.voci || r.avatar || [];
        if (!voci.length) { ee.textContent = b.dataset.carica === "voci" ? "Nessuna voce in questo account." : "Nessun avatar tuo in questo account: prova con «anche quelli pubblici»."; return; }
        sel.innerHTML = `<option value="">Scegli…</option>` + voci.map(v => `<option value="${esc(v.id)}" ${v.id === ora ? "selected" : ""}>${esc(v.nome)}${v.categoria || v.tipo ? " · " + esc((v.categoria || v.tipo).replace(/_/g, " ")) : ""}${v.lingua ? " · " + esc(v.lingua) : ""}</option>`).join("");
        avviso(`${voci.length} ${b.dataset.carica === "voci" ? "voci" : "avatar"} in elenco: scegli e salva`);
      });
    }
    $("[data-prova]", c).onclick = async e => {
      const b = e.currentTarget; b.disabled = true; b.textContent = "Provo…"; dice("");
      const r = await api(`/api/integrazioni/${s.id}/prova`, {method: "POST"});
      if (r.errore) { b.disabled = false; b.textContent = "Prova il collegamento"; return dice(r.errore); }
      aggiorna(r); avviso(r.prova.ok ? `${s.nome}: collegamento riuscito` : `${s.nome}: la prova non è riuscita`, r.prova.ok ? "" : "rosso");
    };
    const msg = (el, t, tono) => { el.innerHTML = t ? `<div class="avviso ${tono}" style="margin:0">${t}</div>` : ""; };

    if (s.id === "posta" && $("#in_mail", c)) $("#in_mail", c).onclick = async e => {
      const b = e.currentTarget; b.disabled = true;
      const r = await api("/api/integrazioni/posta/mail", {json: {a: $("#in_mail_a", c).value}});
      b.disabled = false;
      if (r.errore) return msg($("#in_mail_m", c), esc(r.errore), "rosso");
      aggiorna(r); msg($("#in_mail_m", radice), esc(r.testo), "verde");
    };

    if (s.id === "sendfox" && $("#in_sf", c)) {
      const f = $("#in_sf", c), out = $("#in_sf_m", c), sel = $("[name=lista]", f), conta = $("#in_sf_conta", c);
      $("[name=chi]", f).onchange = e => { $("#in_sf_et", c).hidden = e.target.value !== "etichetta"; };
      $("#in_sf_liste", c).onclick = async e => {
        const b = e.currentTarget; b.disabled = true; msg(out, "");
        const r = await api("/api/integrazioni/sendfox/liste?aggiorna=1"); b.disabled = false;
        if (r.errore) return msg(out, esc(r.errore), "rosso");
        if (!r.liste.length) return msg(out, "Su SendFox non c'è ancora nessuna lista: creane una là, poi torna qui.", "");
        sel.innerHTML = `<option value="">Scegli…</option>` + r.liste.map(l => `<option value="${esc(l.id)}">${esc(l.nome)}${l.iscritti != null ? ` · ${l.iscritti} iscritti` : ""}</option>`).join("");
        conta.disabled = false; msg(out, `${r.liste.length} ${r.liste.length === 1 ? "lista trovata" : "liste trovate"}: scegline una.`, "verde");
      };
      const corpo = () => ({lista: sel.value, chi: $("[name=chi]", f).value, etichetta: $("[name=etichetta]", f)?.value || ""});
      const segui = async id => {
        const r = await api("/api/integrazioni/lavori/" + id); if (!out.isConnected) return;
        const l = r.lavoro; if (!l) return msg(out, esc(r.errore || "Non trovo più il lavoro."), "rosso");
        if (l.stato === "in corso") { msg(out, `Sto mandando: ${l.fatti} su ${l.totale}… Puoi anche cambiare pagina, continua da solo.`, ""); return setTimeout(() => segui(id), 1500); }
        const tutto = await api("/api/integrazioni"); if (!tutto.errore) aggiorna(tutto);
        msg($("#in_sf_m", radice), l.stato === "finito" ? `Fatto: ${l.fatti} contatti mandati (${esc(l.esito || "")}).` : `Si è fermata dopo ${l.fatti} contatti: ${esc(l.esito || "")}`, l.stato === "finito" ? "verde" : "rosso");
      };
      conta.onclick = async () => {
        const r = await api("/api/integrazioni/sendfox/sincronizza", {json: corpo()});
        if (r.errore) return msg(out, esc(r.errore), "rosso");
        if (!r.conta) return msg(out, `Non c'è nessun contatto ${esc(r.quali)} con una mail valida: niente da mandare.`, "");
        msg(out, `Pronti <b>${r.conta}</b> contatti ${esc(r.quali)} per la lista «${esc(r.lista)}»${r.scartati ? ` (${r.scartati} lasciati fuori: senza mail valida o doppi)` : ""}. Non ho ancora mandato niente.
          <div class="barra" style="margin:8px 0 0"><button class="b p" id="in_sf_vai">Manda ${r.conta} contatti a SendFox</button></div>`, "");
        $("#in_sf_vai", out).onclick = async () => {
          if (!await conferma(`Mandare ${r.conta} contatti alla lista «${r.lista}» di SendFox? Riceveranno le newsletter di quella lista.`, "Manda", false)) return;
          const a = await api("/api/integrazioni/sendfox/sincronizza", {json: {...corpo(), conferma: true}});
          if (a.errore) return msg(out, esc(a.errore), "rosso");
          msg(out, "Partita…", ""); segui(a.lavoro.id);
        };
      };
    }

    if (s.id === "elevenlabs" && $("#in_voce", c)) {
      const t = $("#in_voce_t", c), b = $("#in_voce", c), n = $("#in_voce_n", c);
      t.oninput = () => { const k = t.value.trim().length; b.disabled = !k; n.textContent = k ? `${k} caratteri · consumerà circa ${k} crediti ElevenLabs` : "0 caratteri · non consuma niente finché non premi"; };
      b.onclick = async () => {
        const k = t.value.trim().length;
        if (!await conferma(`Generare l'audio? Sono ${k} caratteri: consuma circa ${k} crediti ElevenLabs.`, "Genera", false)) return;
        b.disabled = true; b.textContent = "Genero…";
        const r = await api("/api/integrazioni/elevenlabs/voce", {json: {testo: t.value, conferma: true}});
        if (r.errore) { b.disabled = false; b.textContent = "Genera l'audio"; return msg($("#in_voce_m", c), esc(r.errore), "rosso"); }
        aggiorna(r);
        $("#in_voce_m", radice).innerHTML = `<div class="avviso verde" style="margin:0">Audio pronto (${r.caratteri} caratteri).<br><audio controls src="/api/integrazioni/voce/${esc(r.file)}" style="max-width:100%;margin-top:6px"></audio></div>`;
      };
    }

    if (s.id === "heygen") {
      const crea = $("#in_hg_crea", c);
      if (crea) crea.onclick = async () => {
        const f = $("#in_hg", c), audio = $("[name=audio]", f).value;
        if (!await conferma("Creare il video con l'avatar predefinito e l'audio scelto? Consuma crediti HeyGen, in proporzione alla durata dell'audio.", "Crea il video", false)) return;
        crea.disabled = true; crea.textContent = "Carico l'audio…";
        const r = await api("/api/integrazioni/heygen/video", {json: {audio, titolo: $("[name=titolo]", f).value, conferma: true}});
        if (r.errore) { crea.disabled = false; crea.textContent = "Crea il video"; return msg($("#in_hg_m", c), esc(r.errore), "rosso"); }
        aggiorna(r); msg($("#in_hg_m", radice), "Video avviato: ci vogliono alcuni minuti. Premi «Aggiorna» per vedere a che punto è.", "verde");
      };
      $$("[data-vid]", c).forEach(b => b.onclick = async () => {
        b.disabled = true;
        const r = await api("/api/integrazioni/heygen/video/" + encodeURIComponent(b.dataset.vid));
        if (r.errore) { b.disabled = false; return avviso(r.errore, "rosso"); }
        aggiorna(r); avviso(r.stato.errore && r.stato.stato === "sconosciuto" ? r.stato.errore : "Video: " + r.stato.stato, r.stato.stato === "sconosciuto" ? "rosso" : "");
      });
    }
  }

  App.registra("integrazioni", {titolo: "Integrazioni", gruppo: "Strumenti", ordine: 85, soloTeam: true,
    async disegna(m) {
      radice = m;
      const r = await api("/api/integrazioni");
      if (r.errore) { m.innerHTML = `<h1>Integrazioni</h1><div class="avviso rosso">${esc(r.errore)}</div>`; return; }
      S = r; disegna();
    }});
})();
