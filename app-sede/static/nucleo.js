// Sede digitale — nucleo del frontend. I moduli si registrano con App.registra() e usano solo questi attrezzi.
"use strict";
const App = window.App = (() => {
  const B = document.body.dataset, io = {id: +B.uid, nome: B.nome, ruolo: B.ruolo, team: B.team === "1", aree: JSON.parse(B.aree || "[]"), livello: B.livello || "", esterno: B.esterno === "1"};
  const TUTTE = JSON.parse(B.tutte || "[]");
  // Una vista è permessa se è del team, oppure se la sua area (di solito il suo id) è nel livello di chi guarda.
  const permessa = v => io.team ? true : !v.soloTeam && (!TUTTE.includes(v.area || v.id) || io.aree.includes(v.area || v.id));
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const esc = s => String(s ?? "").replace(/[&<>"']/g, c => ({"&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"}[c]));
  const MESI = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"];
  const data = t => { if (!t) return ""; const [a, m, g] = t.slice(0, 10).split("-"); return `${+g} ${MESI[+m - 1]} ${a}`; };
  const dataOra = t => t ? data(t) + (t.length > 10 ? " · " + t.slice(11, 16) : "") : "";
  const iniziali = n => String(n || "?").trim().split(/\s+/).slice(0, 2).map(x => x[0]).join("").toUpperCase();
  const viste = {};
  let corrente = null;

  async function api(url, o = {}) {
    const h = {"X-Sede": B.csrf}; let body = o.body;
    if (o.json !== undefined) { h["Content-Type"] = "application/json"; body = JSON.stringify(o.json); }
    try {
      const r = await fetch(url, {method: o.method || (body ? "POST" : "GET"), headers: h, body});
      if (r.status === 401) { location.href = "/accesso"; return {errore: "Sessione scaduta."}; }
      const j = await r.json().catch(() => ({errore: "Risposta non leggibile (" + r.status + ")."}));
      if (!r.ok && !j.errore) j.errore = "Errore " + r.status;
      return j;
    } catch (e) { return {errore: "Collegamento non riuscito: riprova."}; }
  }
  function avviso(t, tipo) { let e = $("#toast"); if (e) e.remove(); e = document.createElement("div"); e.id = "toast"; if (tipo === "rosso") e.className = "rosso"; e.textContent = t; e.setAttribute("role", "status"); const ap = [...document.querySelectorAll("dialog[open]")].pop(); (ap || document.body).append(e); setTimeout(() => e.remove(), 3500); }
  function dialogo(html, o = {}) {
    const d = $("#dlg"); d.className = o.largo ? "largo" : ""; $("#dlgc").innerHTML = html;
    $$("[data-chiudi]", d).forEach(b => b.onclick = () => d.close());
    if (!d.open) d.showModal(); return $("#dlgc");
  }
  const chiudi = () => $("#dlg").close();
  function conferma(t, ok = "Conferma", rosso = true) {
    return new Promise(res => { const d = $("#dlg2"); $("#dlg2c").innerHTML = `<p style="margin:0 0 16px">${esc(t)}</p><div class="barra" style="margin:0;justify-content:flex-end"><button class="b" id="c_no">Annulla</button><button class="b ${rosso ? "r" : "p"}" id="c_si">${esc(ok)}</button></div>`;
      const fine = v => { d.close(); res(v); }; $("#c_no").onclick = () => fine(false); $("#c_si").onclick = () => fine(true); d.oncancel = () => res(false); d.showModal(); });
  }
  // Raccoglie i valori di tutti i campi con attributo name dentro un contenitore.
  function modulo(el) { const j = {}; $$("[name]", el).forEach(i => j[i.name] = i.type === "checkbox" ? i.checked : i.value); return j; }
  const pill = (t, tono = "") => `<span class="pill ${tono}">${esc(t)}</span>`;
  const vuoto = (titolo, testo = "") => `<div class="vuoto"><b>${esc(titolo)}</b>${esc(testo)}</div>`;

  function registra(id, def) { viste[id] = {ordine: 50, gruppo: "", ...def, id}; }
  function vai(id, par) { const h = "#" + id + (par !== undefined && par !== "" ? "/" + par : ""); if (location.hash === h) apri(); else location.hash = h; }
  const ICONE = {cruscotto: "M3 13h8V3H3zM13 21h8V11h-8zM3 21h8v-6H3zM13 3v6h8V3z", casa: "M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10",
    contatti: "M16 19v-1a4 4 0 0 0-4-4H7a4 4 0 0 0-4 4v1M9.5 10a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7M21 19v-1a4 4 0 0 0-3-3.9M16 3.2a3.5 3.5 0 0 1 0 6.6",
    percorso: "M4 5h4v14H4zM10 5h4v9h-4zM16 5h4v6h-4z", attivita: "M9 11l3 3 8-8M20 12v6a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2V6a2 2 0 0 1 2-2h9",
    corsi: "M2 9l10-5 10 5-10 5zM6 11.5V16c0 1.5 3 3 6 3s6-1.5 6-3v-4.5M22 9v6", community: "M21 12a8 8 0 0 1-11.6 7.1L4 20l1-4.6A8 8 0 1 1 21 12z",
    sondaggi: "M5 20V10M12 20V4M19 20v-7", assemblee: "M7 3v3M17 3v3M4 9h16M5 5h14a1 1 0 0 1 1 1v13a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V6a1 1 0 0 1 1-1zM9 15l2 2 4-4",
    tavolo: "M17 20v-1a4 4 0 0 0-4-4h-2a4 4 0 0 0-4 4v1M12 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6M3 20v-1a3 3 0 0 1 2-2.8M21 20v-1a3 3 0 0 0-2-2.8", documenti: "M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8zM14 3v5h5M9 13h6M9 17h6",
    regia: "M4 6h16v12H4zM10 9.5v5l4.5-2.5z", automazioni: "M13 2L4 14h7l-1 8 9-12h-7z", integrazioni: "M9 7V3M15 7V3M7 7h10v4a5 5 0 0 1-10 0zM12 16v5",
    profilo: "M12 12a4 4 0 1 0 0-8 4 4 0 0 0 0 8M4 21a8 8 0 0 1 16 0"};
  const icona = id => `<svg class="ic" viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${ICONE[id] || "M12 12h.01"}"/></svg>`;
  const conti = {};
  function nav() {
    const gruppi = {}; Object.values(viste).filter(v => !v.nascosta && permessa(v)).sort((a, b) => a.ordine - b.ordine).forEach(v => (gruppi[v.gruppo] ||= []).push(v));
    $("#nav").innerHTML = Object.entries(gruppi).map(([g, vv]) => (g ? `<h4>${esc(g)}</h4>` : "") + vv.map(v => `<button class="v ${corrente === v.id ? "on" : ""}" data-v="${v.id}">${icona(v.id)}<span>${esc(v.titolo)}</span><em data-conto="${v.id}" ${conti[v.id] ? "" : "hidden"}>${conti[v.id] || ""}</em></button>`).join("")).join("");
    $$("#nav [data-v]").forEach(b => b.onclick = () => { document.body.classList.remove("menu"); vai(b.dataset.v); });
  }
  // Numero accanto alla voce di menu (es. cose da fare). 0 lo nasconde.
  function conto(id, n) { conti[id] = n; const e = $(`[data-conto="${id}"]`); if (e) { e.hidden = !n; e.textContent = n; } }
  let giri = 0;
  async function apri() {
    const [id, ...resto] = decodeURIComponent(location.hash.slice(1)).split("/"), par = resto.join("/");
    let v = viste[id]; if (!v || !permessa(v)) v = viste[io.team ? "cruscotto" : "casa"] || Object.values(viste)[0];
    corrente = v.id; nav(); $("#titolo").textContent = v.titolo; const giro = ++giri, m = $("#m"); m.innerHTML = `<p class="mut">Carico…</p>`; window.scrollTo(0, 0);
    try { await v.disegna(m, par); } catch (e) { if (giro !== giri) return; console.error(e); m.innerHTML = `<div class="avviso rosso">Questa pagina non si è aperta: ${esc(e.message)}</div>`; }
  }
  // Bottoni rapidi sempre visibili (ricerca, notifiche, guida…): App.attrezzo("id", {titolo, ordine, azione})
  const attrezzi = {};
  function attrezzo(id, def) { attrezzi[id] = {ordine: 50, ...def, id}; const c = $("#attrezzi"); if (!c) return;
    c.innerHTML = Object.values(attrezzi).sort((a, b) => a.ordine - b.ordine).map(a => `<button class="at" data-at="${a.id}" title="${esc(a.titolo)}" aria-label="${esc(a.titolo)}">${icona(a.id)}<em data-ac="${a.id}" ${a.n ? "" : "hidden"}>${a.n || ""}</em></button>`).join("");
    $$("[data-at]", c).forEach(b => b.onclick = () => attrezzi[b.dataset.at].azione(b)); }
  function contoAttrezzo(id, n) { if (attrezzi[id]) attrezzi[id].n = n; const e = $(`[data-ac="${id}"]`); if (e) { e.hidden = !n; e.textContent = n > 99 ? "99+" : n; } }
  if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
  function avvia() { $("#apri").onclick = () => document.body.classList.toggle("menu"); document.addEventListener("click", e => { if (document.body.classList.contains("menu") && !e.target.closest(".lato") && !e.target.closest("#apri")) document.body.classList.remove("menu"); });
    window.addEventListener("hashchange", apri); apri(); }
  return {io, $, $$, esc, data, dataOra, iniziali, api, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto, registra, vai, conto, avvia, viste, icona, icone: ICONE, permessa, attrezzo, contoAttrezzo, aree: TUTTE};
})();
