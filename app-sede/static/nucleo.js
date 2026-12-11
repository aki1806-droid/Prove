// Sede digitale — nucleo del frontend. I moduli si registrano con App.registra() e usano solo questi attrezzi.
"use strict";
const App = window.App = (() => {
  const B = document.body.dataset, io = {id: +B.uid, nome: B.nome, ruolo: B.ruolo, team: B.team === "1"};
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
  const conti = {};
  function nav() {
    const gruppi = {}; Object.values(viste).filter(v => !v.nascosta && (io.team || !v.soloTeam)).sort((a, b) => a.ordine - b.ordine).forEach(v => (gruppi[v.gruppo] ||= []).push(v));
    $("#nav").innerHTML = Object.entries(gruppi).map(([g, vv]) => (g ? `<h4>${esc(g)}</h4>` : "") + vv.map(v => `<button class="v ${corrente === v.id ? "on" : ""}" data-v="${v.id}">${esc(v.titolo)}<em data-conto="${v.id}" ${conti[v.id] ? "" : "hidden"}>${conti[v.id] || ""}</em></button>`).join("")).join("");
    $$("#nav [data-v]").forEach(b => b.onclick = () => { document.body.classList.remove("menu"); vai(b.dataset.v); });
  }
  // Numero accanto alla voce di menu (es. cose da fare). 0 lo nasconde.
  function conto(id, n) { conti[id] = n; const e = $(`[data-conto="${id}"]`); if (e) { e.hidden = !n; e.textContent = n; } }
  async function apri() {
    const [id, ...resto] = decodeURIComponent(location.hash.slice(1)).split("/"), par = resto.join("/");
    let v = viste[id]; if (!v || (v.soloTeam && !io.team)) v = viste[io.team ? "cruscotto" : "casa"] || Object.values(viste)[0];
    corrente = v.id; nav(); $("#titolo").textContent = v.titolo; const m = $("#m"); m.innerHTML = `<p class="mut">Carico…</p>`; window.scrollTo(0, 0);
    try { await v.disegna(m, par); } catch (e) { console.error(e); m.innerHTML = `<div class="avviso rosso">Questa pagina non si è aperta: ${esc(e.message)}</div>`; }
  }
  function avvia() { $("#apri").onclick = () => document.body.classList.toggle("menu"); document.addEventListener("click", e => { if (document.body.classList.contains("menu") && !e.target.closest(".lato") && !e.target.closest("#apri")) document.body.classList.remove("menu"); });
    window.addEventListener("hashchange", apri); apri(); }
  return {io, $, $$, esc, data, dataOra, iniziali, api, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto, registra, vai, conto, avvia, viste};
})();
