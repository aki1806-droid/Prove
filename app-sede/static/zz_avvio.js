// Ultimo script caricato: viste comuni (cruscotto, profilo e impostazioni) e avvio.
"use strict";
(() => {
  const {$, $$, esc, api, io, dataOra, avviso, modulo, pill, conferma} = App;
  App.registra("cruscotto", {titolo: "Cruscotto", ordine: 1, soloTeam: true, async disegna(m) {
    const d = await api("/api/cruscotto"), V = App.viste;
    const ora = new Date().getHours(), saluto = ora < 13 ? "Buongiorno" : ora < 18 ? "Buon pomeriggio" : "Buonasera";
    const oggi = new Date().toLocaleDateString("it-IT", {weekday: "long", day: "numeric", month: "long"});
    // i riquadri si raggruppano per la sezione a cui portano
    const gruppi = {};
    d.riquadri.forEach(k => { const v = (k.vista || "").split("/")[0]; (gruppi[v] = gruppi[v] || []).push(k); });
    const ordine = Object.keys(gruppi).sort((a, b) => ((V[a] || {}).ordine || 90) - ((V[b] || {}).ordine || 90));
    const allerta = d.riquadri.filter(k => k.tono === "attenzione");
    const vuota = d.eventi.length < 10;
    const passi = [["profilo", "Invita i soci", "Copia il link d’invito e mandalo a chi vuoi far entrare."], ["contatti", "Porta dentro i contatti", "Aggiungili a mano o importa un file da Excel."],
      ["corsi", "Crea il primo corso", "Moduli, lezioni video, quiz e certificato."], ["community", "Apri la community", "Crea gli spazi «Annunci» e «Bacheca» con un clic."],
      ["automazioni", "Accendi una ricetta", "Esempio: quando un socio si registra, dagli il benvenuto."], ["integrazioni", "Collega posta e newsletter", "Posta, SendFox, ElevenLabs, HeyGen."]].filter(p => V[p[0]]);
    m.innerHTML = `<section class="eroe"><div><small>${esc(oggi)}</small><h1>${saluto}, ${esc(io.nome.split(" ")[0])}</h1>
        <p>${allerta.length ? `Ci ${allerta.length === 1 ? "è una cosa" : "sono " + allerta.length + " cose"} da guardare oggi.` : vuota ? "La sede è pronta. Comincia dai passi qui sotto." : "Tutto in ordine. Ecco la situazione, sezione per sezione."}</p></div>
        <div class="eroe-n">${allerta.map(k => `<button class="b oro" data-vista="${esc(k.vista || "")}">${esc(k.titolo)}: <b>${esc(k.valore)}</b></button>`).join("")}</div></section>
      ${vuota ? `<h2 class="tit">Per cominciare</h2><div class="passi">${passi.map((p, i) => `<button class="passo" data-vista="${p[0]}"><i>${i + 1}</i><span><b>${esc(p[1])}</b><small>${esc(p[2])}</small></span>${App.icona(p[0])}</button>`).join("")}</div>` : ""}
      <h2 class="tit">La situazione</h2>
      <div class="sezioni">${ordine.map(v => `<div class="sez" ${v && V[v] ? `data-vista="${esc(v)}" tabindex="0" role="link"` : ""}><h3>${App.icona(v)}<span>${esc((V[v] || {}).titolo || "Altro")}</span></h3>
        ${gruppi[v].map(k => `<div class="riga ${esc(k.tono || "")}"><span>${esc(k.titolo)}${k.nota ? `<small>${esc(k.nota)}</small>` : ""}</span><b>${esc(k.valore)}</b></div>`).join("")}</div>`).join("")}</div>
      <div class="card"><h2>Ultimi movimenti</h2><div class="lista" style="margin-top:8px">${d.eventi.map(e => `<div><span class="cresce">${esc(e.etichetta)}${e.chi ? ` · <b>${esc(e.chi)}</b>` : ""}</span><small>${dataOra(e.quando)}</small></div>`).join("")}</div>
        ${d.eventi.length ? "" : App.vuoto("Ancora nessun movimento", "Qui compare quello che succede: nuovi contatti, iscrizioni ai corsi, voti, presenze.")}</div>`;
    $$("[data-vista]", m).forEach(k => { const va = () => k.dataset.vista && App.vai(k.dataset.vista); k.onclick = va; k.onkeydown = e => { if (e.key === "Enter") va(); }; });
  }});
  App.registra("profilo", {titolo: "Profilo e impostazioni", ordine: 99, gruppo: "Altro", async disegna(m) {
    const info = await api("/api/io"), admin = io.ruolo === "admin";
    m.innerHTML = `<h1>Profilo e impostazioni</h1><p class="sotto">${esc(io.nome)} · ${admin ? "amministratore" : io.team ? "team" : "socio"}</p>
      <div class="card"><h2>Cambia password</h2><div class="campi" style="margin-top:10px"><label>Password attuale<input type="password" name="vecchia" autocomplete="current-password"></label><label>Nuova password (almeno 10 caratteri)<input type="password" name="nuova" autocomplete="new-password"></label></div>
        <div class="barra" style="margin:12px 0 0"><button class="b p" id="pw">Cambia</button><span id="pwm" class="err"></span></div></div>
      ${io.team ? `<div class="card"><h2>Link d’invito per i soci</h2><p class="sotto" style="margin-bottom:10px">Chi ha questo link si registra con il livello predefinito. Ogni livello ha il suo link: li trovi in «Livelli». ${info.iscrizioni_aperte ? "" : "<b>Ora le registrazioni sono chiuse.</b>"}</p><div class="barra" style="margin:0"><input type="text" readonly value="${esc(info.invito)}" style="flex:1" id="inv"><button class="b" id="invc">Copia</button></div></div>` : ""}
      ${admin ? `<div class="card"><h2>Chi entra</h2><div id="ut" class="tw" style="margin-top:8px"></div><h3 style="margin-top:16px">Aggiungi una persona del team</h3><div class="campi" style="margin-top:8px" id="nu"><label>Nome<input type="text" name="nome"></label><label>Mail<input type="email" name="email"></label><label>Password provvisoria<input type="password" name="password" autocomplete="new-password"></label><label>Profilo<select name="ruolo"><option value="team">Team</option><option value="admin">Amministratore</option></select></label></div><div class="barra" style="margin:12px 0 0"><button class="b p" id="nua">Aggiungi</button><span id="num" class="err"></span></div></div>
      <div class="card"><h2>Impostazioni generali</h2><div class="campi" style="margin-top:10px" id="im"></div><div class="barra" style="margin:12px 0 0"><button class="b p" id="ims">Salva</button><button class="b r" id="rig">Rigenera il link d’invito</button></div></div>
      <div class="card"><h2>Registro</h2><div class="tw" id="rg" style="margin-top:8px"></div></div>` : ""}`;
    $("#pw").onclick = async () => { const r = await api("/api/password", {json: modulo($("#pw").closest(".card"))}); $("#pwm").className = r.ok ? "ok" : "err"; $("#pwm").textContent = r.ok ? "Password cambiata." : r.errore; };
    if (io.team) $("#invc").onclick = async () => { try { await navigator.clipboard.writeText($("#inv").value); avviso("Link copiato"); } catch (e) { $("#inv").select(); } };
    if (!admin) return;
    const R = {admin: "Amministratore", team: "Team", socio: "Socio"};
    const ut = d => { $("#ut").innerHTML = `<table><tr><th>Nome</th><th>Mail</th><th>Profilo</th><th>Ultimo accesso</th><th></th></tr>${d.utenti.map(u => `<tr><td>${esc(u.nome)}</td><td>${esc(u.email)}</td><td>${u.id === io.id ? R[u.ruolo] : `<select data-r="${u.id}">${Object.entries(R).map(([k, t]) => `<option value="${k}" ${k === u.ruolo ? "selected" : ""}>${t}</option>`).join("")}</select>`}</td><td>${dataOra(u.ultimo) || "mai"}</td><td>${u.id === io.id ? "" : `<button class="b s ${u.attivo ? "r" : ""}" data-a="${u.id}" data-v="${u.attivo ? 0 : 1}">${u.attivo ? "Sospendi" : "Riattiva"}</button>`}</td></tr>`).join("")}</table>`;
      $$("[data-r]", m).forEach(s => s.onchange = async () => ut(await api("/api/utenti", {json: {id: +s.dataset.r, ruolo: s.value}})));
      $$("[data-a]", m).forEach(b => b.onclick = async () => ut(await api("/api/utenti", {json: {id: +b.dataset.a, attivo: b.dataset.v === "1"}}))); };
    ut(await api("/api/utenti"));
    $("#nua").onclick = async () => { const r = await api("/api/utenti", {json: modulo($("#nu"))}); if (r.errore) { $("#num").textContent = r.errore; return; } $("#num").textContent = ""; $$("#nu input").forEach(i => i.value = ""); ut(r); };
    const im = d => { $("#im").innerHTML = Object.entries(d.etichette).map(([k, t]) => `<label>${esc(t)}<input type="text" name="${k}" value="${esc(d.valori[k])}"></label>`).join("");
      $("#rg").innerHTML = `<table>${d.registro.map(x => `<tr><td style="white-space:nowrap">${dataOra(x.quando)}</td><td>${esc(x.chi || "")}</td><td>${esc(x.cosa)}</td><td>${esc(x.dettaglio || "")}</td></tr>`).join("")}</table>`; };
    im(await api("/api/impostazioni"));
    $("#ims").onclick = async () => { im(await api("/api/impostazioni", {json: modulo($("#im"))})); avviso("Impostazioni salvate"); };
    $("#rig").onclick = async () => { if (await conferma("Rigenerare il link d’invito? Quello vecchio smette di funzionare.", "Rigenera")) { await api("/api/impostazioni", {json: {rigenera_invito: true}}); App.vai("profilo"); } };
  }});
  App.avvia();
})();
