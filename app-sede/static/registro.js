// Registro: chi ha fatto cosa. Solo per gli amministratori, sola lettura.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, pill, vuoto} = App;
  App.icone.registro = "M8 6h12M8 12h12M8 18h12M4 6h.01M4 12h.01M4 18h.01";
  const admin = io.ruolo === "admin";
  const SCHEDE = [["azioni", "Operazioni"], ["eventi", "Eventi"], ["accessi", "Accessi"]];
  const RUOLI = {admin: ["Amministratore", "oro"], team: ["Team", "blu"], socio: ["Socio", ""]};
  const st = {scheda: "azioni", dal: "", al: "", chi: "", q: "", nome: "", pagina: 1};
  let S = null, giro = 0;

  const filtri = (extra = {}) => new URLSearchParams(Object.fromEntries(Object.entries({dal: st.dal, al: st.al, chi: st.chi, q: st.q,
    nome: st.scheda === "eventi" ? st.nome : "", ...extra}).filter(x => x[1] !== "" && x[1] != null)));
  const conFiltri = () => st.dal || st.al || st.chi || st.q || (st.scheda === "eventi" && st.nome);
  const tab = (teste, righe) => `<div class="tw"><table><thead><tr>${teste.map(t => `<th${t[1] ? ` class="n"` : ""}>${t[0]}</th>`).join("")}</tr></thead><tbody>${righe.join("")}</tbody></table></div>`;
  const lungo = t => `<span style="overflow-wrap:anywhere">${esc(t)}</span>`;
  const ruolo = r => pill((RUOLI[r] || [r, ""])[0], (RUOLI[r] || [r, ""])[1]);

  function pagine(r) {
    const e = $("#rg_pag"); if (!e) return;
    e.innerHTML = r.totale ? `<span class="mut">${r.totale === 1 ? "1 riga" : r.totale + " righe"} · pagina ${r.pagina} di ${r.pagine}</span><span class="spazio"></span>
      <button class="b s" data-p="${r.pagina - 1}" ${r.pagina <= 1 ? "disabled" : ""}>‹ Prima</button><button class="b s" data-p="${r.pagina + 1}" ${r.pagina >= r.pagine ? "disabled" : ""}>Dopo ›</button>` : "";
    $$("[data-p]", e).forEach(b => b.onclick = () => { st.pagina = +b.dataset.p; carica(); });
  }
  const niente = (titolo, testo) => conFiltri() ? vuoto("Niente con questi filtri", "Allarga il periodo o cancella la ricerca.") : vuoto(titolo, testo);

  async function carica() {
    const c = $("#rg_corpo"), mio = ++giro; if (!c) return;
    $("#rg_csv").href = "/api/registro/esporta.csv?" + filtri({tipo: st.scheda});
    $("#rg_tipo").hidden = st.scheda !== "eventi";
    const r = await api(`/api/registro/${st.scheda}?` + filtri({pagina: st.pagina}));
    if (mio !== giro || !$("#rg_corpo")) return;
    if (r.errore) { c.innerHTML = `<div class="avviso rosso">${esc(r.errore)}</div>`; $("#rg_pag").innerHTML = ""; return; }
    if (st.scheda === "azioni") {
      c.innerHTML = r.righe.length ? tab([["Quando"], ["Chi"], ["Cosa"], ["Dettaglio"]], r.righe.map(x =>
        `<tr><td style="white-space:nowrap">${esc(dataOra(x.quando))}</td><td>${x.chi ? esc(x.chi) : `<span class="mut">sistema</span>`}</td><td>${lungo(x.cosa)}</td><td><small>${lungo(x.dettaglio)}</small></td></tr>`))
        : niente("Ancora nessuna operazione", "Qui compaiono le operazioni importanti del team: impostazioni, profili, inviti, cancellazioni.");
    } else if (st.scheda === "eventi") {
      c.innerHTML = r.righe.length ? tab([["Quando"], ["Evento"], ["Contatto"], ["Fatto da"], ["Dettaglio"]], r.righe.map(x =>
        `<tr><td style="white-space:nowrap">${esc(dataOra(x.quando))}</td><td>${esc(x.etichetta)}</td><td>${x.contatto ? esc(x.contatto) : `<span class="mut">—</span>`}</td>
          <td>${x.chi ? esc(x.chi) : `<span class="mut">sistema</span>`}</td><td><small>${lungo(x.dettaglio)}</small></td></tr>`))
        : niente("Ancora nessun evento", "Qui compare quello che succede ai contatti: iscrizioni, voti, presenze, inviti.");
    } else {
      const p = r.profili;
      const profili = p == null ? "" : `<h3>Ultimo accesso di ogni profilo</h3>
        <p class="mut" style="margin:2px 0 8px;font-size:13.5px">Una fotografia di adesso: il periodo scelto sopra qui non conta. <a href="/api/registro/esporta.csv?${filtri({tipo: "profili"})}">Scarica questo elenco</a></p>
        ${p.length ? `<div style="max-height:420px;overflow-y:auto">${tab([["Chi"], ["Ruolo"], ["Ultimo accesso"], ...(r.giornate ? [["Giorni su 30", 1]] : [])], p.map(x =>
          `<tr><td><b>${esc(x.chi)}</b>${x.attivo ? "" : " " + pill("disattivato", "rosso")}<br><small style="overflow-wrap:anywhere">${esc(x.email)}</small></td><td>${ruolo(x.ruolo)}</td>
            <td style="white-space:nowrap">${x.ultimo ? esc(dataOra(x.ultimo)) : `<span class="mut">mai</span>`}</td>${r.giornate ? `<td class="n">${x.giorni_30 ?? ""}</td>` : ""}</tr>`))}</div>`
          : vuoto("Nessun profilo con questi filtri", "Cancella la ricerca.")}`;
      const giorni = !r.giornate ? `<div class="avviso" style="margin-top:16px">Il dettaglio giorno per giorno lo tiene il modulo «Portale»: qui non c’è. Resta l’ultimo accesso di ogni profilo.</div>`
        : `<h3 style="margin-top:20px">Giorno per giorno</h3><p class="mut" style="margin:2px 0 8px;font-size:13.5px">Una riga per persona e per giorno: la prima e l’ultima volta che ha usato la piattaforma.</p>
          ${r.righe.length ? tab([["Giorno"], ["Chi"], ["Ruolo"], ["Dalle"], ["Alle"], ["Volte", 1]], r.righe.map(x =>
            `<tr><td style="white-space:nowrap">${esc(data(x.giorno))}</td><td><b>${esc(x.chi)}</b><br><small style="overflow-wrap:anywhere">${esc(x.email)}</small></td><td>${ruolo(x.ruolo)}</td>
              <td>${esc(x.prima.slice(11, 16))}</td><td>${esc(x.ultima.slice(11, 16))}</td><td class="n">${x.volte}</td></tr>`))
            : niente("Ancora nessun accesso annotato", "Le giornate si riempiono da sole man mano che le persone usano la piattaforma.")}`;
      c.innerHTML = profili + giorni;
    }
    pagine(r);
  }

  App.registra("registro", {titolo: "Registro", gruppo: "Strumenti", ordine: 95, soloTeam: true, nascosta: !admin, async disegna(m) {
    if (!admin) { m.innerHTML = `<h1>Registro</h1><div class="avviso">Il registro lo può leggere solo un amministratore.</div>`; return; }
    S = await api("/api/registro");
    if (S.errore) { m.innerHTML = `<h1>Registro</h1><div class="avviso rosso">${esc(S.errore)}</div>`; return; }
    m.innerHTML = `<h1>Registro</h1>
      <p class="sotto">Chi ha fatto cosa, e quando. Si può solo leggere e scaricare: da qui non si cambia e non si cancella niente.</p>
      <div class="schede" id="rg_schede">${SCHEDE.map(s => `<button data-s="${s[0]}">${s[1]} <small class="mut">${S[s[0]]}</small></button>`).join("")}</div>
      <div class="card">
        <div class="campi" id="rg_filtri">
          <label>Dal<input type="date" name="dal" value="${esc(st.dal)}" max="${esc(S.oggi)}"></label>
          <label>Al<input type="date" name="al" value="${esc(st.al)}" max="${esc(S.oggi)}"></label>
          <label>Persona<input type="search" name="chi" list="rg_persone" value="${esc(st.chi)}" placeholder="Nome, anche in parte" autocomplete="off"></label>
          <label>Testo<input type="search" name="q" value="${esc(st.q)}" placeholder="Una parola da cercare" autocomplete="off"></label>
          <label id="rg_tipo" hidden>Tipo di evento<select name="nome"><option value="">Tutti</option>${S.tipi.map(t => `<option value="${esc(t[0])}" ${t[0] === st.nome ? "selected" : ""}>${esc(t[1])}</option>`).join("")}</select></label>
        </div>
        <datalist id="rg_persone">${S.persone.map(p => `<option value="${esc(p)}">`).join("")}</datalist>
        <div class="barra" style="margin:12px 0 14px"><button class="b" id="rg_pulisci">Togli i filtri</button><span class="spazio"></span><a class="b" id="rg_csv" href="#" download>Scarica in Excel (CSV)</a></div>
        <div id="rg_corpo"><p class="mut">Carico…</p></div>
        <div class="barra" id="rg_pag" style="margin:12px 0 0"></div>
      </div>`;
    const segna = () => $$("#rg_schede button").forEach(b => b.classList.toggle("on", b.dataset.s === st.scheda));
    $$("#rg_schede button").forEach(b => b.onclick = () => { st.scheda = b.dataset.s; st.pagina = 1; segna(); carica(); });
    let attesa;
    $$("#rg_filtri [name]").forEach(i => i.oninput = () => { clearTimeout(attesa); attesa = setTimeout(() => { st[i.name] = i.value.trim(); st.pagina = 1; carica(); }, i.type === "search" ? 300 : 0); });
    $("#rg_pulisci").onclick = () => { Object.assign(st, {dal: "", al: "", chi: "", q: "", nome: "", pagina: 1}); $$("#rg_filtri [name]").forEach(i => i.value = ""); carica(); };
    segna(); await carica();
  }});
})();
