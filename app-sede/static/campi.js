// Campi e valori — i campi personalizzati dei contatti (in cartelle) e i valori della sede da riusare nei testi. Solo per il team; modifica solo l'amministratore.
"use strict";
(() => {
  const {$, $$, esc, api, io, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  const admin = io.ruolo === "admin";
  App.icone.campi = "M4 6h16M4 12h10M4 18h6M17 14v6M14 17h6";
  const opzioni = (voci, scelto) => voci.map(([v, t]) => `<option value="${esc(v)}" ${String(v) === String(scelto ?? "") ? "selected" : ""}>${esc(t)}</option>`).join("");
  const piu = (n, uno, molti) => `${n} ${n === 1 ? uno : molti}`;
  const copia = async t => { try { await navigator.clipboard.writeText(t); avviso("Copiato: " + t); } catch (e) { avviso("Non riesco a copiare: seleziona la chiave a mano.", "rosso"); } };
  const chiave = t => `<code style="overflow-wrap:anywhere">${esc(t)}</code>`;
  const RIGA = "flex-wrap:wrap;align-items:flex-start";
  let linguetta = "campi";

  App.registra("campi", {titolo: "Campi e valori", gruppo: "Persone", ordine: 16, soloTeam: true, async disegna(m) {
    m.innerHTML = `<h1>Campi e valori</h1>
      <p class="sotto">I dati in più che vuoi tenere per ogni contatto (codice fiscale, comparto, numero di tessera…) e i valori della sede da riusare nei testi. ${admin ? "" : "Li può cambiare solo un amministratore; qui trovi le chiavi da copiare."}</p>
      <div class="schede" id="kp_s" role="group" aria-label="Che cosa vedere" style="contain:inline-size">
        <button data-l="campi">Campi dei contatti</button><button data-l="valori">Valori personalizzati</button></div>
      <div id="kp"></div>`;
    $$("#kp_s [data-l]").forEach(b => b.onclick = () => { linguetta = b.dataset.l; mostra(); });
    let d = {cartelle: [], valori: [], tipi: [], standard: []};
    async function carica() { const r = await api("/api/campi"); if (!$("#kp")) return; if (r.errore) { $("#kp").innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; return; } d = r; mostra(); }
    function mostra() {
      $$("#kp_s [data-l]").forEach(b => { b.classList.toggle("on", b.dataset.l === linguetta); b.setAttribute("aria-pressed", b.dataset.l === linguetta); });
      linguetta === "campi" ? mostraCampi() : mostraValori();
    }
    const TIPI = () => Object.fromEntries(d.tipi);

    // ---------------------------------------------------------------- campi dei contatti
    function mostraCampi() {
      const box = $("#kp"), n = d.cartelle.reduce((s, k) => s + k.campi.length, 0), tipi = TIPI();
      box.innerHTML = (admin ? `<div class="barra"><button class="b p" id="kp_nuovo">+ Nuovo campo</button><button class="b" id="kp_cart">+ Nuova cartella</button>
          <button class="b" id="kp_tipici">Aggiungi i campi tipici di una sede sindacale</button></div>` : "") +
        (!n && !d.cartelle.length ? `<div class="card">${vuoto("Ancora nessun campo personalizzato", admin ? "Crea il primo campo, oppure parti dai campi tipici di una sede sindacale: codice fiscale, comparto, comprensorio, settore, qualifica, residenza, numero di tessera, data di iscrizione." : "Quando l’amministratore ne crea uno, lo trovi qui e nella scheda di ogni contatto.")}</div>` : "") +
        d.cartelle.map((k, ki) => `<div class="card"><div class="barra" style="margin:0 0 4px"><h2 style="flex:1;min-width:140px;overflow-wrap:anywhere">${esc(k.nome)}</h2><small class="mut">${piu(k.campi.length, "campo", "campi")}</small>
            ${admin && k.id ? `<button class="b s" data-ksu="${ki}" ${ki ? "" : "disabled"} aria-label="Sposta su la cartella ${esc(k.nome)}">↑</button><button class="b s" data-kgiu="${ki}" ${ki < d.cartelle.filter(x => x.id).length - 1 ? "" : "disabled"} aria-label="Sposta giù la cartella ${esc(k.nome)}">↓</button>
              <button class="b s" data-krin="${ki}">Rinomina</button><button class="b s r" data-kel="${ki}">Elimina</button>` : ""}</div>
          <div class="lista">${k.campi.map((c, ci) => `<div style="${RIGA}"><div class="cresce" style="min-width:180px"><b style="overflow-wrap:anywhere">${esc(c.nome)}</b> ${pill(tipi[c.tipo] || c.tipo, "blu")}<br>
              <small class="mut">${chiave(`{{contatto.${c.chiave}}}`)}${c.usato ? ` · compilato in ${piu(c.usato, "contatto", "contatti")}` : ""}${c.opzioni.length ? `<br>Scelte: ${esc(c.opzioni.join(", "))}` : ""}</small></div>
            <button class="b s" data-copia="{{contatto.${esc(c.chiave)}}}">Copia chiave</button>
            ${admin ? `<button class="b s" data-su="${ki}|${ci}" ${ci ? "" : "disabled"} aria-label="Sposta su ${esc(c.nome)}">↑</button><button class="b s" data-giu="${ki}|${ci}" ${ci < k.campi.length - 1 ? "" : "disabled"} aria-label="Sposta giù ${esc(c.nome)}">↓</button>
              <button class="b s" data-mod="${ki}|${ci}">Modifica</button><button class="b s r" data-el="${ki}|${ci}">Elimina</button>` : ""}</div>`).join("")
            || `<div><small class="mut">Cartella vuota. ${admin ? "Crea un campo e scegli questa cartella, oppure sposta qui un campo con «Modifica»." : ""}</small></div>`}</div></div>`).join("") +
        `<details class="card"><summary style="cursor:pointer;font-weight:600">Le chiavi dei dati di base</summary><p class="mut" style="margin:8px 0">Valgono per tutti i contatti, senza creare niente. Dopo una barra puoi scrivere che cosa mettere se il dato manca: ${chiave("{{contatto.nome | amica}}")}.</p>
          <div class="lista">${d.standard.map(([k, t]) => `<div style="${RIGA}"><span class="cresce" style="min-width:160px">${esc(t)}<br><small>${chiave(`{{contatto.${k}}}`)}</small></span><button class="b s" data-copia="{{contatto.${esc(k)}}}">Copia chiave</button></div>`).join("")}</div></details>`;
      $$("[data-copia]", box).forEach(b => b.onclick = () => copia(b.dataset.copia));
      if (!admin) return;
      $("#kp_nuovo").onclick = () => apriCampo(null);
      $("#kp_cart").onclick = () => apriCartella(null);
      $("#kp_tipici").onclick = async () => {
        if (!await conferma("Creo i campi tipici che mancano: codice fiscale, residenza, numero di tessera, data di iscrizione, comparto, comprensorio, settore, qualifica. Poi li puoi rinominare, spostare o eliminare.", "Crea i campi", false)) return;
        const r = await api("/api/campi/tipici", {json: {}}); if (r.errore) return avviso(r.errore, "rosso");
        avviso(r.creati.length ? `Creati ${piu(r.creati.length, "campo", "campi")}` : "C’erano già tutti: non ho creato niente"); carica();
      };
      const ordina = async () => { const r = await api("/api/campi/ordine", {json: {cartelle: d.cartelle.map(k => ({id: k.id, campi: k.campi.map(c => c.id)}))}}); if (r.errore) avviso(r.errore, "rosso"); carica(); };
      const scambia = (a, i, j) => { [a[i], a[j]] = [a[j], a[i]]; ordina(); };
      const dove = b => (b.dataset.su || b.dataset.giu || b.dataset.mod || b.dataset.el).split("|").map(Number);
      $$("[data-ksu]", box).forEach(b => b.onclick = () => scambia(d.cartelle, +b.dataset.ksu, +b.dataset.ksu - 1));
      $$("[data-kgiu]", box).forEach(b => b.onclick = () => scambia(d.cartelle, +b.dataset.kgiu, +b.dataset.kgiu + 1));
      $$("[data-su]", box).forEach(b => b.onclick = () => { const [k, c] = dove(b); scambia(d.cartelle[k].campi, c, c - 1); });
      $$("[data-giu]", box).forEach(b => b.onclick = () => { const [k, c] = dove(b); scambia(d.cartelle[k].campi, c, c + 1); });
      $$("[data-mod]", box).forEach(b => b.onclick = () => { const [k, c] = dove(b); apriCampo(d.cartelle[k].campi[c]); });
      $$("[data-el]", box).forEach(b => b.onclick = async () => { const [k, ci] = dove(b), c = d.cartelle[k].campi[ci];
        if (!await conferma(`Eliminare il campo «${c.nome}»?${c.usato ? ` Si cancella anche quello che è scritto in ${piu(c.usato, "contatto", "contatti")}.` : ""} Non si può annullare.`, "Elimina")) return;
        const r = await api("/api/campi/" + c.id, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Campo eliminato"); carica(); });
      $$("[data-krin]", box).forEach(b => b.onclick = () => apriCartella(d.cartelle[+b.dataset.krin]));
      $$("[data-kel]", box).forEach(b => b.onclick = async () => { const k = d.cartelle[+b.dataset.kel];
        if (k.campi.length) return avviso("La cartella non è vuota: sposta o elimina prima i suoi campi.", "rosso");
        if (!await conferma(`Eliminare la cartella «${k.nome}»?`, "Elimina")) return;
        const r = await api("/api/campi/cartelle/" + k.id, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Cartella eliminata"); carica(); });
    }

    function apriCartella(k) {
      const box = dialogo(`<form id="kc" novalidate><h2>${k ? "Rinomina la cartella" : "Nuova cartella"}</h2>
        <label class="c" style="margin-top:12px">Nome della cartella<input type="text" name="nome" maxlength="60" value="${esc(k ? k.nome : "")}" placeholder="es. Dati sindacali"></label>
        <p class="err" id="kc_err" role="alert" style="min-height:1.4em;margin:10px 0 0"></p>
        <div class="barra" style="margin:6px 0 0;justify-content:flex-end"><button type="button" class="b" data-chiudi>Annulla</button><button class="b p">${k ? "Salva" : "Crea cartella"}</button></div></form>`);
      $("[name=nome]", box).focus();
      $("#kc").onsubmit = async e => { e.preventDefault();
        const r = await api("/api/campi/cartelle" + (k ? "/" + k.id : ""), {json: modulo(box)});
        if (r.errore) { $("#kc_err").textContent = r.errore; return; }
        chiudi(); avviso(k ? "Cartella rinominata" : "Cartella creata"); carica(); };
    }

    function apriCampo(c) {
      const nuovo = !c, cartelle = d.cartelle.filter(k => k.id);
      const box = dialogo(`<form id="kf" novalidate><h2>${nuovo ? "Nuovo campo" : "Modifica il campo"}</h2>
        <div class="campi" style="margin-top:12px"><label class="tutta">Nome del campo<input type="text" name="nome" maxlength="60" value="${esc(c ? c.nome : "")}" placeholder="es. Codice fiscale"></label>
          <label>Tipo<select name="tipo" ${nuovo ? "" : "disabled"}>${opzioni(d.tipi, c ? c.tipo : "testo")}</select></label>
          <label>Cartella<select name="cartella_id"><option value="">Nessuna cartella</option>${opzioni(cartelle.map(k => [k.id, k.nome]), c ? c.cartella_id : (cartelle[0] || {}).id)}</select></label>
          <label class="tutta" id="kf_op">Scelte, una per riga<textarea name="opzioni" style="min-height:110px" placeholder="Sanità pubblica&#10;Funzioni locali">${esc(c ? c.opzioni.join("\n") : "")}</textarea></label></div>
        <p class="mut" style="margin:10px 0 0;font-size:13px">${nuovo ? "La chiave da usare nei testi nasce dal nome e poi non cambia più." : `Chiave: ${chiave(`{{contatto.${c.chiave}}}`)}. Tipo e chiave non si cambiano: potrebbero essere già usati.`}</p>
        <p class="err" id="kf_err" role="alert" style="min-height:1.4em;margin:6px 0 0"></p>
        <div class="barra" style="margin:6px 0 0;justify-content:flex-end"><button type="button" class="b" data-chiudi>Annulla</button><button class="b p" id="kf_ok">${nuovo ? "Crea campo" : "Salva"}</button></div></form>`);
      const tipo = $("[name=tipo]", box), vedi = () => { $("#kf_op").hidden = !["scelta", "multipla"].includes(tipo.value); };
      tipo.onchange = vedi; vedi(); $("[name=nome]", box).focus();
      $("#kf").onsubmit = async e => { e.preventDefault(); $("#kf_ok").disabled = true;
        const j = modulo(box); j.tipo = tipo.value;
        const r = await api("/api/campi" + (nuovo ? "" : "/" + c.id), {json: j}); $("#kf_ok").disabled = false;
        if (r.errore) { $("#kf_err").textContent = r.errore; return; }
        chiudi(); avviso(nuovo ? `Campo creato: {{contatto.${r.chiave}}}` : "Campo salvato"); carica(); };
    }

    // ---------------------------------------------------------------- valori personalizzati
    function mostraValori() {
      const box = $("#kp");
      box.innerHTML = `<p class="mut" style="margin:0 0 12px;max-width:70ch">Informazioni della sede uguali per tutti, da scrivere una volta e riusare nei testi: gli orari, il numero di telefono, il nome del segretario. Se cambiano, le cambi qui e si aggiornano dappertutto.</p>
        ${admin ? `<div class="barra"><button class="b p" id="kv_nuovo">+ Nuovo valore</button></div>` : ""}
        <div class="card">${d.valori.length ? `<div class="lista">${d.valori.map((v, i) => `<div style="${RIGA}"><div class="cresce" style="min-width:180px"><b style="overflow-wrap:anywhere">${esc(v.nome)}</b><br><small class="mut">${chiave(`{{valore.${v.chiave}}}`)}</small>
            <div style="white-space:pre-wrap;overflow-wrap:anywhere;margin-top:2px">${v.valore ? esc(v.valore.length > 200 ? v.valore.slice(0, 200) + "…" : v.valore) : `<span class="mut">(vuoto)</span>`}</div></div>
          <button class="b s" data-copia="{{valore.${esc(v.chiave)}}}">Copia chiave</button>${admin ? `<button class="b s" data-vmod="${i}">Modifica</button><button class="b s r" data-vel="${i}">Elimina</button>` : ""}</div>`).join("")}</div>`
          : vuoto("Ancora nessun valore", admin ? "Crea il primo: per esempio «Orari della sede» oppure «Telefono della sede»." : "Quando l’amministratore ne crea uno, lo trovi qui.")}</div>
        <div class="card"><h2>Prova un testo</h2><p class="mut" style="margin:4px 0 8px">Scrivi un testo con le chiavi e guarda come viene, riempito con i dati dell’ultimo contatto modificato.</p>
          <textarea id="kv_t" maxlength="4000" aria-label="Testo da provare" style="min-height:70px">Ciao {{contatto.nome | a tutti}}, ti aspettiamo in sede.</textarea>
          <div class="barra" style="margin:8px 0 0"><button class="b" id="kv_prova">Prova</button><span class="err" id="kv_err" role="alert"></span></div><div id="kv_ris"></div></div>`;
      $$("[data-copia]", box).forEach(b => b.onclick = () => copia(b.dataset.copia));
      $("#kv_prova").onclick = async () => { $("#kv_err").textContent = "";
        const r = await api("/api/campi/prova", {json: {testo: $("#kv_t").value, contatto_id: "esempio"}});
        if (r.errore) { $("#kv_err").textContent = r.errore; return; }
        $("#kv_ris").innerHTML = `<div class="avviso verde" style="margin:10px 0 0;white-space:pre-wrap;overflow-wrap:anywhere">${esc(r.testo)}</div><small class="mut">${r.contatto ? "Provato con i dati di " + esc(r.contatto) + "." : "Non c’è ancora nessun contatto: le chiavi dei contatti restano vuote."} Una chiave che resta scritta com’è non esiste: controlla come l’hai scritta.</small>`; };
      if (!admin) return;
      $("#kv_nuovo").onclick = () => apriValore(null);
      $$("[data-vmod]", box).forEach(b => b.onclick = () => apriValore(d.valori[+b.dataset.vmod]));
      $$("[data-vel]", box).forEach(b => b.onclick = async () => { const v = d.valori[+b.dataset.vel];
        if (!await conferma(`Eliminare il valore «${v.nome}»? Nei testi che lo usano la chiave resterà scritta com’è.`, "Elimina")) return;
        const r = await api("/api/campi/valori/" + v.id, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); avviso("Valore eliminato"); carica(); });
    }

    function apriValore(v) {
      const box = dialogo(`<form id="kg" novalidate><h2>${v ? "Modifica il valore" : "Nuovo valore"}</h2>
        <div class="campi" style="margin-top:12px"><label class="tutta">Nome<input type="text" name="nome" maxlength="60" value="${esc(v ? v.nome : "")}" placeholder="es. Orari della sede"></label>
          <label class="tutta">Valore<textarea name="valore" maxlength="2000" style="min-height:90px" placeholder="es. dal lunedì al venerdì, 9–13">${esc(v ? v.valore : "")}</textarea></label></div>
        <p class="mut" style="margin:10px 0 0;font-size:13px">${v ? `Chiave: ${chiave(`{{valore.${v.chiave}}}`)} (non cambia).` : "La chiave da usare nei testi nasce dal nome e poi non cambia più."}</p>
        <p class="err" id="kg_err" role="alert" style="min-height:1.4em;margin:6px 0 0"></p>
        <div class="barra" style="margin:6px 0 0;justify-content:flex-end"><button type="button" class="b" data-chiudi>Annulla</button><button class="b p">${v ? "Salva" : "Crea valore"}</button></div></form>`);
      $("[name=nome]", box).focus();
      $("#kg").onsubmit = async e => { e.preventDefault();
        const r = await api("/api/campi/valori" + (v ? "/" + v.id : ""), {json: modulo(box)});
        if (r.errore) { $("#kg_err").textContent = r.errore; return; }
        chiudi(); avviso(v ? "Valore salvato" : `Valore creato: {{valore.${r.chiave}}}`); carica(); };
    }
    await carica();
  }});
})();
