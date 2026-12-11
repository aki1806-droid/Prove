// Traguardi — punti, medaglie e gradi di partecipazione. Le medaglie sono disegnate qui in SVG, con i colori del tema.
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.icone.traguardi = "M12 14.5a5.5 5.5 0 1 0 0-11 5.5 5.5 0 0 0 0 11M8.6 13.4L7 21l5-2.6 5 2.6-1.6-7.6";
  const fermo = () => window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  const stile = document.createElement("style");
  stile.textContent = `
.tg-eroe{position:relative;overflow:hidden;border-radius:24px;padding:28px 30px;margin-bottom:26px;display:grid;grid-template-columns:minmax(0,1fr) auto;gap:26px;align-items:center;border:1px solid color-mix(in srgb,var(--verde) 14%,var(--bordo));
  background:radial-gradient(70% 120% at 100% 0%,color-mix(in srgb,var(--oro) 20%,transparent),transparent 62%),radial-gradient(80% 130% at 0% 100%,color-mix(in srgb,var(--verde) 16%,transparent),transparent 60%),linear-gradient(160deg,#fff,color-mix(in srgb,var(--verde2) 55%,#fff));
  box-shadow:0 1px 0 #fff inset,0 20px 44px -18px color-mix(in srgb,var(--verde) 34%,transparent),0 2px 6px rgba(16,24,21,.04)}
.tg-eroe::before{content:"";position:absolute;right:-70px;bottom:-110px;width:300px;height:300px;border-radius:50%;border:44px solid color-mix(in srgb,var(--verde) 6%,transparent);pointer-events:none}
.tg-eroe>*{position:relative;min-width:0}
.tg-occhiello{font-size:12px;font-weight:700;letter-spacing:.09em;text-transform:uppercase;color:var(--verde)}
.tg-grado{font-size:34px;line-height:1.08;font-weight:800;letter-spacing:-.025em;margin:6px 0 8px;overflow-wrap:anywhere}
.tg-eroe p{margin:0;color:var(--mut);max-width:46ch}.tg-eroe p b{color:var(--ink)}
.tg-passi{display:flex;margin-top:22px;max-width:520px}
.tg-passo{flex:1;min-width:0;position:relative;padding-top:20px;font-size:11.5px;line-height:1.25;color:var(--mut);font-weight:600;padding-right:6px;overflow-wrap:anywhere}
.tg-passo::before{content:"";position:absolute;left:0;right:0;top:5px;height:4px;border-radius:4px;background:color-mix(in srgb,var(--verde) 12%,var(--grigio2))}
.tg-passo:last-child::before{right:auto;width:0}
.tg-passo::after{content:"";position:absolute;left:0;top:0;width:14px;height:14px;border-radius:50%;background:#fff;border:3px solid color-mix(in srgb,var(--verde) 22%,var(--bordo));box-sizing:border-box}
.tg-passo.fatto{color:var(--ink)}.tg-passo.fatto::after{background:var(--verde);border-color:var(--verde)}
.tg-passo.fatto::before{background:linear-gradient(90deg,var(--verde) var(--p,100%),color-mix(in srgb,var(--verde) 12%,var(--grigio2)) var(--p,100%))}
.tg-passo.qui::after{box-shadow:0 0 0 5px color-mix(in srgb,var(--verde) 18%,transparent)}
.tg-passo small{display:block;font-weight:500;font-size:11px;color:var(--mut);font-variant-numeric:tabular-nums}
.tg-anello{position:relative;width:176px;height:176px;flex:none}
.tg-anello svg{display:block;width:100%;height:100%;filter:drop-shadow(0 10px 16px color-mix(in srgb,var(--verde) 22%,transparent))}
.tg-anello .arco{transition:stroke-dashoffset 1.1s cubic-bezier(.2,.8,.2,1)}
.tg-anello div{position:absolute;inset:0;display:grid;place-content:center;text-align:center}
.tg-anello b{font-size:44px;font-weight:800;letter-spacing:-.04em;line-height:1;font-variant-numeric:tabular-nums}
.tg-anello span{font-size:12px;color:var(--mut);font-weight:600;letter-spacing:.06em;text-transform:uppercase;margin-top:4px}
.tg-tit{display:flex;align-items:baseline;gap:10px;margin:0 0 12px}.tg-tit small{font-weight:500}
.tg-griglia{display:grid;grid-template-columns:repeat(auto-fill,minmax(158px,1fr));gap:12px;margin-bottom:26px}
.tg-tessera{background:var(--card);border:1px solid var(--bordo);border-radius:18px;padding:16px 12px 14px;text-align:center;font:inherit;color:var(--ink);cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:2px;min-width:0;position:relative;transition:transform .16s,box-shadow .16s,border-color .16s}
.tg-tessera:hover{transform:translateY(-3px);box-shadow:var(--ombra);border-color:color-mix(in srgb,var(--verde) 30%,var(--bordo))}
.tg-tessera.si{background:linear-gradient(180deg,#fff 40%,color-mix(in srgb,var(--c) 7%,#fff))}
.tg-tessera b{font-size:14px;line-height:1.25;margin-top:8px;display:block}.tg-tessera small{font-size:12px;line-height:1.3;display:block}
.tg-tessera .prog{width:72%;height:5px;margin:8px 0 3px}.tg-tessera.no b{color:var(--mut)}
.tg-nuovo{position:absolute;top:10px;right:10px}
.md{display:block;--c:var(--verde);filter:drop-shadow(0 7px 9px color-mix(in srgb,var(--c) 30%,transparent))}
.md.t-verde,.tg-tessera.t-verde{--c:var(--verde)}.md.t-oro,.tg-tessera.t-oro{--c:var(--oro)}.md.t-blu,.tg-tessera.t-blu{--c:var(--blu)}.md.t-rosso,.tg-tessera.t-rosso{--c:var(--rosso)}
.md.spento{--c:color-mix(in srgb,var(--mut) 38%,#fff);filter:drop-shadow(0 4px 6px rgba(16,24,21,.08))}
.tg-riga{display:flex;gap:12px;align-items:center;padding:10px 2px;border-bottom:1px solid var(--grigio2)}.tg-riga:last-child{border-bottom:0}#tg-altre:not([hidden])+.barra{display:none}
.tg-riga .cresce{flex:1;min-width:0}.tg-riga small{display:block;font-size:12.5px;line-height:1.35}
.tg-piu{flex:none;min-width:46px;text-align:center;font-weight:800;font-variant-numeric:tabular-nums;border-radius:10px;padding:5px 8px;background:var(--verde2);color:var(--verde)}
.tg-piu.zero{background:var(--grigio2);color:var(--mut)}.tg-piu.meno{background:var(--rosso2);color:var(--rosso)}
.tg-pos{flex:none;width:32px;height:32px;border-radius:50%;display:grid;place-items:center;font-weight:800;font-size:13.5px;background:var(--grigio2);color:var(--mut);font-variant-numeric:tabular-nums}
.tg-pos.p1{background:linear-gradient(140deg,color-mix(in srgb,var(--oro) 55%,#fff),var(--oro));color:#3a2800;box-shadow:0 4px 10px color-mix(in srgb,var(--oro) 40%,transparent)}
.tg-pos.p2{background:linear-gradient(140deg,#fff,color-mix(in srgb,var(--mut) 30%,#fff));color:var(--ink)}
.tg-pos.p3{background:linear-gradient(140deg,color-mix(in srgb,var(--rosso) 22%,#fff),color-mix(in srgb,var(--rosso) 45%,var(--oro)));color:#3a1a00}
.tg-riga.io{background:var(--verde2);border-radius:12px;padding-left:8px;padding-right:8px;border-bottom-color:transparent}
.tg-mio{border-radius:12px;padding:10px 12px;background:var(--grigio2);margin:10px 0 0;font-size:14px}
.tg-sw{display:flex;gap:10px;align-items:center;cursor:pointer;font-weight:500}.tg-sw input{appearance:none;-webkit-appearance:none;flex:none;width:42px;height:24px;border-radius:999px;background:color-mix(in srgb,var(--mut) 40%,#fff);position:relative;cursor:pointer;margin:0;transition:background .15s}
.tg-sw input::after{content:"";position:absolute;top:3px;left:3px;width:18px;height:18px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.25);transition:transform .15s}
.tg-sw input:checked{background:var(--verde)}.tg-sw input:checked::after{transform:translateX(18px)}.tg-sw input:disabled{opacity:.5;cursor:default}
.tg-come summary{cursor:pointer;font-weight:700}.tg-come summary::marker{color:var(--verde)}
.tg-barre{display:flex;gap:8px;align-items:flex-end;height:150px;padding-top:8px}
.tg-barre>div{flex:1;min-width:0;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;height:100%;gap:4px;font-size:11.5px;color:var(--mut);font-variant-numeric:tabular-nums}
.tg-barre i{display:block;width:100%;max-width:44px;border-radius:8px 8px 3px 3px;background:linear-gradient(180deg,color-mix(in srgb,var(--verde) 70%,#fff),var(--verde));min-height:3px}
.tg-barre b{color:var(--ink);font-size:12.5px}
.tg-num{width:86px}.tg-medrow{display:flex;gap:12px;align-items:center;min-width:0}
dialog.tg-festa{width:min(440px,92vw);overflow:hidden;text-align:center;border-radius:26px;background:linear-gradient(180deg,#fff,color-mix(in srgb,var(--oro2) 60%,#fff));box-shadow:0 30px 80px -20px color-mix(in srgb,var(--verde) 45%,transparent),0 2px 8px rgba(16,24,21,.08)}
dialog.tg-festa::backdrop{background:color-mix(in srgb,var(--bg) 82%,transparent);backdrop-filter:blur(6px)}
.tg-festa canvas{position:absolute;inset:0;width:100%;height:100%;pointer-events:none}
.tg-festa .dentro{position:relative;padding:34px 24px 24px}
.tg-scena{position:relative;width:190px;height:190px;margin:0 auto 14px;display:grid;place-items:center}
.tg-raggi{position:absolute;inset:-18px;border-radius:50%;background:repeating-conic-gradient(color-mix(in srgb,var(--oro) 26%,transparent) 0 9deg,transparent 9deg 22deg);-webkit-mask:radial-gradient(circle,#000 30%,transparent 68%);mask:radial-gradient(circle,#000 30%,transparent 68%);animation:tg-gira 16s linear infinite}
.tg-scena .md{position:relative;animation:tg-entra .7s cubic-bezier(.2,1.4,.4,1) both}
.tg-lampo{position:absolute;inset:20px;border-radius:50%;overflow:hidden;pointer-events:none}
.tg-lampo::after{content:"";position:absolute;top:-20%;bottom:-20%;left:-60%;width:38%;transform:skewX(-20deg);background:linear-gradient(90deg,transparent,rgba(255,255,255,.75),transparent);animation:tg-lampo 1.5s .55s ease-out both}
.tg-festa h2{font-size:24px;letter-spacing:-.02em;margin:2px 0 6px}.tg-festa p{margin:0 0 18px;color:var(--mut)}
@keyframes tg-gira{to{transform:rotate(360deg)}}
@keyframes tg-entra{0%{transform:scale(.3) rotate(-25deg);opacity:0}100%{transform:none;opacity:1}}
@keyframes tg-lampo{0%{left:-60%}100%{left:130%}}
@media(max-width:700px){.tg-eroe{grid-template-columns:minmax(0,1fr);padding:22px 18px;border-radius:20px;justify-items:center;text-align:center}.tg-eroe>div:first-child{width:100%}.tg-anello{order:-1;width:164px;height:164px}.tg-grado{font-size:28px}.tg-eroe p{margin:0 auto}.tg-passi{text-align:left;margin-top:20px}
  .tg-griglia{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}}
@media(prefers-reduced-motion:reduce){.tg-raggi,.tg-scena .md,.tg-lampo::after,.tg-anello .arco{animation:none;transition:none}.tg-lampo{display:none}.tg-tessera:hover{transform:none}}`;
  document.head.append(stile);

  // ------------------------------------------------------------ medaglie
  const SIMBOLI = {
    stella: "M12 3.5l2.6 5.3 5.9.9-4.2 4.1 1 5.8L12 16.9l-5.3 2.7 1-5.8L3.5 9.7l5.9-.9z",
    libro: "M4 5.5C6.5 4.5 9.5 4.5 12 6c2.5-1.5 5.5-1.5 8-.5v12.5c-2.5-1-5.5-1-8 .5-2.5-1.5-5.5-1.5-8-.5zM12 6v12.5",
    tocco: "M2.5 9.5L12 5l9.5 4.5L12 14zM6.5 11.8V16c0 1.4 2.5 2.6 5.5 2.6s5.5-1.2 5.5-2.6v-4.2M21.5 9.5v5",
    spunta: "M5 12.5l4.5 4.5L19 7.5",
    fumetto: "M20 11.5a7.5 7.5 0 0 1-11 6.6L4.5 19.5l1.2-4A7.5 7.5 0 1 1 20 11.5z",
    cuore: "M12 19.5s-7-4.3-7-9.6A3.9 3.9 0 0 1 12 7.6a3.9 3.9 0 0 1 7 2.3c0 5.3-7 9.6-7 9.6z",
    urna: "M4 12h16v7.5H4zM8 12V5h8v7M10.3 8.2l1.4 1.4 2.4-2.6",
    persone: "M9 11a3 3 0 1 0 0-6 3 3 0 0 0 0 6M3.5 19a5.5 5.5 0 0 1 11 0M16 11.2a2.6 2.6 0 1 0-.9-5M17 14.2a4.8 4.8 0 0 1 3.5 4.8",
    fiamma: "M12 20.5c3.6 0 6-2.5 6-5.8 0-2.6-1.6-4.3-2.8-6-.6 1.3-1.2 2-2.2 2.5.3-2.8-.8-5.6-3.2-7.7.2 2.6-1 4.4-2.2 6C6.6 11 6 12.6 6 14.7c0 3.3 2.4 5.8 6 5.8z",
    alba: "M4 18h16M6.5 18a5.5 5.5 0 0 1 11 0M12 5v3M4.6 9.6l2 2M19.4 9.6l-2 2",
    chiave: "M14.5 6.5a4 4 0 0 0-5.3 5.2L4 17l3 3 5.3-5.2a4 4 0 0 0 5.2-5.3l-2.6 2.6-2.5-.5-.5-2.5z",
    coppa: "M8 4.5h8v5a4 4 0 0 1-8 0zM8 6H5c0 2.5 1.2 4 3.2 4.3M16 6h3c0 2.5-1.2 4-3.2 4.3M12 13.5V17M8.5 19.5h7M10 17h4",
    fulmine: "M13 3L5 13.5h6L10 21l8-10.5h-6z",
    bandiera: "M6 21V4M6 5c4-2 6 2 11 0v8c-5 2-7-2-11 0",
    mano: "M7 11v8.5H4.5V11zM7 12l3.5-7c1.4 0 2.3 1 2.3 2.3V10h4.7c1.1 0 1.9 1 1.7 2.1l-1 5.6c-.2 1-1 1.8-2 1.8H7",
    bussola: "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM15.5 8.5l-2 5-5 2 2-5z"};
  // poligono con gli angoli arrotondati: una curva morbida passa vicino a ogni vertice
  function poli(pp, t) {
    const n = pp.length, f = x => x.toFixed(1); let d = "";
    for (let i = 0; i < n; i++) {
      const a = pp[(i + n - 1) % n], b = pp[i], c = pp[(i + 1) % n];
      const verso = (p, q) => { const l = Math.hypot(q[0] - p[0], q[1] - p[1]) || 1, k = Math.min(t, l / 2) / l; return [p[0] + (q[0] - p[0]) * k, p[1] + (q[1] - p[1]) * k]; };
      const e = verso(b, a), u = verso(b, c);
      d += `${i ? "L" : "M"}${f(e[0])} ${f(e[1])}Q${f(b[0])} ${f(b[1])} ${f(u[0])} ${f(u[1])}`;
    }
    return d + "Z";
  }
  const giro = (n, r, da = -90, r2 = r) => Array.from({length: n}, (_, i) => { const a = (da + 360 / n * i) * Math.PI / 180, q = i % 2 ? r2 : r; return [60 + q * Math.cos(a), 60 + q * Math.sin(a)]; });
  const FORME = {
    cerchio: "M60 8a52 52 0 1 0 0 104a52 52 0 1 0 0-104Z",
    esagono: poli(giro(6, 55), 11),
    rombo: poli(giro(4, 58), 17),
    sigillo: poli(giro(24, 54, -90, 47.5), 4.2),
    scudo: "M60 7C74 14 88 17 103 18.5C104 22 104 26 104 30V56C104 84 86 102 60 113C34 102 16 84 16 56V30C16 26 16 22 17 18.5C32 17 46 14 60 7Z"};
  let serie = 0;
  // Una medaglia: bordo, incavo, faccia bombata, riflesso e simbolo. Spenta = grigia, con l'arco di quanto manca.
  function medaglia(b, dim = 88, o = {}) {
    const id = "md" + (++serie), d = FORME[b.forma] || FORME.cerchio, s = SIMBOLI[b.simbolo] || SIMBOLI.stella, spento = !!o.spento;
    const k = v => `transform="translate(60 60) scale(${v}) translate(-60 -60)"`, parte = spento && b.su ? Math.max(0, Math.min(1, b.fatto / b.su)) : 0;
    const C = 2 * Math.PI * 57, mix = (p, con) => `style="stop-color:color-mix(in srgb,var(--c) ${p}%,${con})"`;
    return `<svg class="md t-${esc(b.tinta)} ${spento ? "spento" : ""}" viewBox="0 0 120 120" width="${dim}" height="${dim}" aria-hidden="true" focusable="false">
      <defs><linearGradient id="${id}a" x1=".15" y1="0" x2=".85" y2="1"><stop offset="0" ${mix(38, "#fff")}/><stop offset=".5" ${mix(100, "#fff")}/><stop offset="1" ${mix(70, "#000")}/></linearGradient>
        <radialGradient id="${id}b" cx=".36" cy=".26" r=".9"><stop offset="0" ${mix(50, "#fff")}/><stop offset=".55" ${mix(94, "#fff")}/><stop offset="1" ${mix(74, "#000")}/></radialGradient>
        <linearGradient id="${id}c" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".5"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
        <clipPath id="${id}d"><path d="${d}" ${k(.8)}/></clipPath></defs>
      <g ${spento ? k(.86) : ""}>
        <path d="${d}" fill="url(#${id}a)"/>
        <path d="${d}" ${k(.86)} style="fill:color-mix(in srgb,var(--c) 62%,#000)" opacity=".5"/>
        <path d="${d}" ${k(.8)} fill="url(#${id}b)"/>
        <g clip-path="url(#${id}d)"><ellipse cx="52" cy="22" rx="58" ry="36" fill="url(#${id}c)"/></g>
        <path d="${d}" ${k(.8)} fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.2"/>
        <g fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="1.75">
          <path d="${s}" transform="translate(37 38.4) scale(1.92)" style="stroke:color-mix(in srgb,var(--c) 55%,#000)" opacity=".45"/>
          <path d="${s}" transform="translate(37 37) scale(1.92)" stroke="#fff"/></g>
        ${spento ? "" : `<path d="M94 16l1.8 4.2 4.2 1.8-4.2 1.8L94 28l-1.8-4.2-4.2-1.8 4.2-1.8z" fill="#fff" opacity=".9"/>`}
      </g>
      ${spento ? `<circle cx="60" cy="60" r="57" fill="none" style="stroke:var(--grigio2)" stroke-width="3.5"/>${parte ? `<circle cx="60" cy="60" r="57" fill="none" style="stroke:var(--verde)" stroke-width="3.5" stroke-linecap="round" stroke-dasharray="${(C * parte).toFixed(1)} ${C.toFixed(1)}" transform="rotate(-90 60 60)"/>` : ""}` : ""}
    </svg>`;
  }
  App.medaglia = medaglia;

  // ------------------------------------------------------------ festa per un traguardo nuovo
  function coriandoli(tela) {
    const cs = getComputedStyle(document.documentElement), colori = ["--verde", "--oro", "--blu", "--rosso", "--oro"].map(v => cs.getPropertyValue(v).trim() || "#888");
    const r = tela.getBoundingClientRect(), dpr = Math.min(2, window.devicePixelRatio || 1); tela.width = r.width * dpr; tela.height = r.height * dpr;
    const x = tela.getContext("2d"); x.scale(dpr, dpr);
    const pp = Array.from({length: 90}, (_, i) => { const a = -Math.PI / 2 + (Math.random() - .5) * 2.4, v = 4 + Math.random() * 7; return {x: r.width / 2, y: 130, vx: Math.cos(a) * v, vy: Math.sin(a) * v - 2, g: .16 + Math.random() * .1, w: 5 + Math.random() * 6, h: 3 + Math.random() * 4, rot: Math.random() * 6, vr: (Math.random() - .5) * .35, c: colori[i % colori.length], tondo: i % 5 === 0}; });
    let t0 = null, vivo = true;
    (function passo(t) { if (!vivo || !tela.isConnected) return; t0 = t0 || t; const eta = (t - t0) / 2600; x.clearRect(0, 0, r.width, r.height);
      if (eta >= 1) return;
      pp.forEach(p => { p.vy += p.g; p.vx *= .985; p.x += p.vx; p.y += p.vy; p.rot += p.vr; x.save(); x.globalAlpha = Math.max(0, 1 - eta * eta); x.translate(p.x, p.y); x.rotate(p.rot); x.fillStyle = p.c;
        if (p.tondo) { x.beginPath(); x.arc(0, 0, p.h, 0, 7); x.fill(); } else x.fillRect(-p.w / 2, -p.h / 2, p.w, p.h * Math.abs(Math.cos(p.rot * 2)) + 1); x.restore(); });
      requestAnimationFrame(passo); })(performance.now());
    return () => { vivo = false; };
  }
  function festeggia(nuovi) {
    return new Promise(fine => {
      let i = 0, ferma = () => {};
      const d = document.createElement("dialog"); d.className = "tg-festa"; d.setAttribute("aria-labelledby", "tg-festa-t");
      const mostra = () => { const b = nuovi[i]; ferma();
        d.innerHTML = `<canvas aria-hidden="true"></canvas><div class="dentro"><div class="tg-scena"><div class="tg-raggi"></div>${medaglia(b, 150)}<div class="tg-lampo"></div></div>
          <div class="tg-occhiello">${nuovi.length > 1 ? `Traguardo ${i + 1} di ${nuovi.length}` : "Nuovo traguardo"}</div><h2 id="tg-festa-t">${esc(b.nome)}</h2><p>${esc(b.descrizione)}${b.nota ? `<br><i>«${esc(b.nota)}»</i>` : ""}</p>
          <button class="b p" id="tg-festa-ok">${i + 1 < nuovi.length ? "Avanti" : "Continua"}</button></div>`;
        $("#tg-festa-ok", d).onclick = () => { if (++i < nuovi.length) mostra(); else d.close(); };
        if (!fermo()) ferma = coriandoli($("canvas", d)); $("#tg-festa-ok", d).focus(); };
      d.addEventListener("close", () => { ferma(); d.remove(); fine(); });
      document.body.append(d); d.showModal(); mostra();
    });
  }

  // ------------------------------------------------------------ pezzi comuni
  const punti = n => `${n} ${n === 1 ? "punto" : "punti"}`;
  const piu = p => `<span class="tg-piu ${p > 0 ? "" : p < 0 ? "meno" : "zero"}">${p > 0 ? "+" : ""}${p}</span>`;
  const rigaAttivita = a => `<div class="tg-riga">${piu(a.punti)}<span class="cresce">${esc(a.descrizione)}${a.nota ? `<small class="mut">${esc(a.nota)}</small>` : ""}</span><small class="mut" style="white-space:nowrap">${data(a.quando)}</small></div>`;
  function anello(d) {
    const R = 76, C = 2 * Math.PI * R, da = d.grado.soglia, a = d.prossimo ? d.prossimo.soglia : da, q = d.prossimo ? Math.max(.02, Math.min(1, (d.punti - da) / (a - da))) : 1;
    return `<div class="tg-anello" role="img" aria-label="${esc(punti(d.punti))}${d.prossimo ? `, ${Math.round(q * 100)} per cento della strada verso ${esc(d.prossimo.nome)}` : ""}"><svg viewBox="0 0 180 180" aria-hidden="true"><defs><linearGradient id="tg-arco" x1="0" y1="0" x2="1" y2="1"><stop offset="0" style="stop-color:var(--oro)"/><stop offset="1" style="stop-color:var(--verde)"/></linearGradient></defs>
      <circle cx="90" cy="90" r="88" fill="#fff"/><circle cx="90" cy="90" r="${R}" fill="none" style="stroke:color-mix(in srgb,var(--verde) 10%,var(--grigio2))" stroke-width="13"/>
      <circle class="arco" cx="90" cy="90" r="${R}" fill="none" stroke="url(#tg-arco)" stroke-width="13" stroke-linecap="round" stroke-dasharray="${C.toFixed(1)}" stroke-dashoffset="${(fermo() ? C * (1 - q) : C).toFixed(1)}" data-a="${(C * (1 - q)).toFixed(1)}" transform="rotate(-90 90 90)"/></svg>
      <div><b>${d.punti}</b><span>${d.punti === 1 ? "punto" : "punti"}</span></div></div>`;
  }
  function eroe(d, nome) {
    const g = d.gradi, i = d.grado.indice;
    return `<section class="tg-eroe"><div><div class="tg-occhiello">${nome ? esc(nome) : "Il tuo grado"}</div><div class="tg-grado">${esc(d.grado.nome)}</div>
      <p>${d.prossimo ? `Ancora <b>${punti(d.prossimo.mancano)}</b> per diventare <b>${esc(d.prossimo.nome)}</b>.` : "Hai raggiunto il grado più alto: grazie per quello che fai."}${d.serie > 1 ? ` ${d.serie} settimane di fila con attività.` : ""}</p>
      <div class="tg-passi" aria-hidden="true">${g.map((x, k) => { const p = k === i && d.prossimo ? Math.round(100 * (d.punti - x.soglia) / (d.prossimo.soglia - x.soglia)) : 100;
        return `<div class="tg-passo ${k <= i ? "fatto" : ""} ${k === i ? "qui" : ""}" ${k === i ? `style="--p:${p}%"` : ""}>${esc(x.nome)}<small>${x.soglia}</small></div>`; }).join("")}</div></div>${anello(d)}</section>`;
  }
  function tessera(b) {
    const si = !!b.ottenuto;
    return `<button class="tg-tessera t-${esc(b.tinta)} ${si ? "si" : "no"}" data-b="${esc(b.codice)}" aria-label="${esc(b.nome)}: ${si ? "ottenuto" : `non ancora, ${b.fatto} di ${b.su}`}">${b.nuovo ? `<span class="tg-nuovo">${pill("nuovo", "oro")}</span>` : ""}${medaglia(b, 92, {spento: !si})}
      <b>${esc(b.nome)}</b>${si ? `<small class="mut">${data(b.ottenuto)}</small>` : b.su > 1 ? `<div class="prog"><i style="width:${Math.round(100 * b.fatto / b.su)}%"></i></div><small class="mut">${b.fatto} di ${b.su}</small>` : `<small class="mut">da sbloccare</small>`}</button>`;
  }
  function apriMedaglia(b) {
    const si = !!b.ottenuto;
    dialogo(`<div style="text-align:center;padding:8px 4px 0"><div style="display:grid;place-items:center;margin-bottom:10px">${medaglia(b, 150, {spento: !si})}</div>
      <h2>${esc(b.nome)}</h2><p class="mut" style="margin:6px auto 12px;max-width:40ch">${esc(b.descrizione)}</p>
      ${si ? `<p>${pill("Ottenuto il " + data(b.ottenuto), "verde")}</p>${b.nota ? `<p class="mut"><i>«${esc(b.nota)}»</i></p>` : ""}` : `<p>${pill(b.su > 1 ? `${b.fatto} di ${b.su}` : "Non ancora ottenuto")}</p>`}
      <div class="barra" style="justify-content:center;margin:16px 0 0"><button class="b" data-chiudi>Chiudi</button></div></div>`);
  }
  async function classifica(box, periodo = "mese") {
    const c = await api("/api/traguardi/classifica?periodo=" + periodo);
    if (c.errore) { box.innerHTML = `<p class="err">${esc(c.errore)}</p>`; return; }
    if (!c.attiva) { box.innerHTML = `<p class="mut" style="margin:0">La classifica è spenta: la sede ha scelto di non mostrarla.</p>`; return; }
    box.innerHTML = `<div class="schede" style="margin-bottom:8px"><button data-p="mese" class="${periodo === "mese" ? "on" : ""}">Questo mese</button><button data-p="sempre" class="${periodo !== "mese" ? "on" : ""}">Da sempre</button></div>
      ${c.righe.length ? c.righe.map(r => `<div class="tg-riga ${r.io ? "io" : ""}"><span class="tg-pos p${r.posizione}">${r.posizione}</span><span class="cresce"><b>${esc(r.nome)}</b>${r.io ? " · tu" : ""}${r.grado ? `<small class="mut">${esc(r.grado)}</small>` : ""}</span><b style="font-variant-numeric:tabular-nums">${r.punti}</b></div>`).join("")
        : `<p class="mut" style="margin:10px 0">${c.partecipanti ? "Nessuno ha ancora scelto di mostrare il proprio nome." : periodo === "mese" ? "Questo mese nessuno ha ancora raccolto punti." : "Ancora nessun punto raccolto."}</p>`}
      ${io.team ? `<p class="mut" style="margin:10px 0 0;font-size:13px">${c.partecipanti} ${c.partecipanti === 1 ? "persona ha" : "persone hanno"} punti in questo periodo. Qui compaiono solo i nomi di chi ha scelto di farsi vedere.</p>`
        : c.io ? `<div class="tg-mio">Sei al <b>${c.io.posizione}º posto</b> su ${c.partecipanti} con <b>${punti(c.io.punti)}</b>.${c.io.visibile ? "" : " Lo vedi solo tu: il tuo nome non compare."}</div>` : `<div class="tg-mio">Non hai ancora punti in questo periodo.</div>`}`;
    $$("[data-p]", box).forEach(b => b.onclick = () => classifica(box, b.dataset.p));
  }

  // ------------------------------------------------------------ pagina del socio
  async function socio(m) {
    const d = await api("/api/traguardi");
    if (d.errore) { m.innerHTML = `<h1>Traguardi</h1><div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const avuti = d.traguardi.filter(b => b.ottenuto).length;
    m.innerHTML = `<h1>Traguardi</h1><p class="sotto">Ogni cosa che fai nella sede lascia un segno: lezioni, voti, assemblee, una risposta a un collega. Qui vedi i tuoi punti, il tuo grado e i traguardi raggiunti.</p>
      ${eroe(d, "Ciao " + io.nome.split(" ")[0])}
      <div class="tg-tit"><h2>I tuoi traguardi</h2><small class="mut">${avuti} di ${d.traguardi.length}</small></div>
      <div class="tg-griglia">${d.traguardi.map(tessera).join("")}</div>
      <div class="due"><div class="card"><h2>Attività recente</h2><div style="margin-top:6px">${d.attivita.length ? d.attivita.slice(0, 8).map(rigaAttivita).join("") + (d.attivita.length > 8 ? `<div id="tg-altre" hidden>${d.attivita.slice(8).map(rigaAttivita).join("")}</div><div class="barra" style="margin:10px 0 0"><button class="b s" id="tg-tutte" aria-expanded="false">Mostra le altre ${d.attivita.length - 8}</button></div>` : "") : vuoto("Ancora nessun punto", "Completa una lezione, vota un sondaggio o scrivi nella community: i primi punti arrivano subito.")}</div></div>
        <div class="card"><h2>Classifica</h2><div id="tg-cl" style="margin-top:8px"></div>
          ${d.classifica_attiva ? `<div style="border-top:1px solid var(--grigio2);margin-top:12px;padding-top:12px"><label class="tg-sw"><input type="checkbox" id="tg-nome" ${d.mostra_nome ? "checked" : ""}><span>Mostra il mio nome in classifica</span></label>
            <small class="mut" style="display:block;margin-top:6px">Se resta spento, gli altri non vedono né il tuo nome né i tuoi punti. Puoi cambiare idea quando vuoi.</small></div>` : ""}</div></div>
      <details class="card tg-come" style="margin-top:14px"><summary>Come si guadagnano i punti</summary><div style="margin-top:8px">${d.regole.map(r => `<div class="tg-riga">${piu(r.punti)}<span class="cresce">${esc(r.etichetta)}${r.tetto ? `<small class="mut">al massimo ${r.tetto} ${r.tetto === 1 ? "volta" : "volte"} al giorno</small>` : ""}</span></div>`).join("")}
        <p class="mut" style="margin:10px 0 0;font-size:13px">Ogni cosa conta una volta sola. Segnalare un problema alla sede non dà punti: si fa perché serve, non per salire in classifica.</p></div></details>`;
    const arco = $(".tg-anello .arco", m); if (arco && !fermo()) requestAnimationFrame(() => requestAnimationFrame(() => arco.style.strokeDashoffset = arco.dataset.a));
    $$("[data-b]", m).forEach(b => b.onclick = () => apriMedaglia(d.traguardi.find(x => x.codice === b.dataset.b)));
    classifica($("#tg-cl", m));
    if ($("#tg-tutte", m)) $("#tg-tutte", m).onclick = e => { $("#tg-altre", m).hidden = false; e.target.closest(".barra").remove(); };
    const sw = $("#tg-nome", m);
    if (sw) sw.onchange = async () => { const r = await api("/api/traguardi/preferenze", {json: {classifica: sw.checked}}); if (r.errore) { sw.checked = !sw.checked; return avviso(r.errore, "rosso"); }
      avviso(sw.checked ? "Ora il tuo nome compare in classifica" : "Il tuo nome non compare più"); classifica($("#tg-cl", m), ($("#tg-cl [data-p].on", m) || {dataset: {p: "mese"}}).dataset.p); };
    const nuovi = d.traguardi.filter(b => b.nuovo);
    if (nuovi.length) { await api("/api/traguardi/visti", {method: "POST"}); App.conto("traguardi", 0); await festeggia(nuovi); $$(".tg-nuovo", m).forEach(e => e.remove()); }
  }

  // ------------------------------------------------------------ pagina del team
  const admin = io.ruolo === "admin";
  const SCHEDE = [["quadro", "Panoramica"], ["persone", "Persone"], ["regole", "Regole dei punti"], ["gradi", "Gradi"], ["catalogo", "Traguardi"], ["classifica", "Classifica"]];
  async function team(m, par) {
    const quale = SCHEDE.some(s => s[0] === par) ? par : "quadro";
    m.innerHTML = `<h1>Traguardi</h1><p class="sotto">Punti, traguardi e gradi di partecipazione dei soci. I punti arrivano da soli da lezioni, voti, assemblee e community; qui decidi le regole e premi a mano chi lo merita.</p>
      <div class="schede" role="tablist">${SCHEDE.map(s => `<button role="tab" data-s="${s[0]}" class="${s[0] === quale ? "on" : ""}" aria-selected="${s[0] === quale}">${s[1]}</button>`).join("")}</div><div id="tg-c"><p class="mut">Carico…</p></div>`;
    $$("[data-s]", m).forEach(b => b.onclick = () => App.vai("traguardi", b.dataset.s));
    await ({quadro, persone, regole, gradi, catalogo, classificaTeam})[quale === "classifica" ? "classificaTeam" : quale]($("#tg-c", m));
  }
  async function quadro(c) {
    const d = await api("/api/traguardi/quadro"); if (d.errore) { c.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const max = Math.max(1, ...d.settimane.map(s => s.punti)), maxg = Math.max(1, ...d.gradi.map(x => x.soci));
    c.innerHTML = `<div class="kpi"><div class="k"><span>Punti distribuiti</span><b>${d.punti_30}</b><small class="mut">negli ultimi 30 giorni</small></div><div class="k"><span>Traguardi ottenuti</span><b>${d.traguardi_30}</b><small class="mut">negli ultimi 30 giorni</small></div>
        <div class="k"><span>Soci</span><b>${d.soci}</b><small class="mut">${d.in_classifica} con il nome in classifica</small></div></div>
      <div class="due"><div class="card"><h2>Punti distribuiti per settimana</h2><div class="tg-barre" role="img" aria-label="Punti per settimana: ${d.settimane.map(s => `${data(s.dal)} ${s.punti}`).join(", ")}">${d.settimane.map(s => `<div><b>${s.punti || ""}</b><i style="height:${Math.round(100 * s.punti / max)}%"></i><span>${esc(data(s.dal).split(" ").slice(0, 2).join(" "))}</span></div>`).join("")}</div></div>
        <div class="card"><h2>Quanti soci per grado</h2><div style="margin-top:10px">${d.gradi.map(x => `<div style="margin-bottom:12px"><div style="display:flex;justify-content:space-between;gap:10px;margin-bottom:4px"><span>${esc(x.nome)} <small class="mut">da ${x.soglia}</small></span><b>${x.soci}</b></div><div class="prog"><i style="width:${Math.round(100 * x.soci / maxg)}%"></i></div></div>`).join("")}</div></div></div>
      <div class="card" style="margin-top:14px"><h2>I traguardi più ottenuti</h2>${d.piu_ottenuti.length ? `<div class="tg-griglia" style="margin:12px 0 0">${d.piu_ottenuti.map(b => `<div class="tg-tessera si t-${esc(b.tinta)}" style="cursor:default">${medaglia(b, 76)}<b>${esc(b.nome)}</b><small class="mut">${b.quanti} ${b.quanti === 1 ? "persona" : "persone"}</small></div>`).join("")}</div>` : vuoto("Ancora nessun traguardo", "Appena i soci completano una lezione, votano o partecipano a un'assemblea, i traguardi compaiono qui.")}</div>`;
  }
  async function persone(c) {
    c.innerHTML = `<div class="barra"><input type="search" id="tg-q" placeholder="Cerca una persona" aria-label="Cerca una persona" style="flex:1;max-width:340px"></div><div id="tg-p"></div>`;
    const carica = async () => { const d = await api("/api/traguardi/persone?q=" + encodeURIComponent($("#tg-q", c).value)); if (d.errore) return avviso(d.errore, "rosso");
      $("#tg-p", c).innerHTML = d.persone.length ? `<div class="card tw"><table><tr><th>Nome</th><th>Grado</th><th class="n">Punti</th><th class="n">Traguardi</th><th>In classifica</th></tr>${d.persone.map(p => `<tr class="clic" data-u="${p.id}" tabindex="0"><td><b>${esc(p.nome)}</b>${p.attivo ? "" : " " + pill("sospeso", "rosso")}</td><td>${esc(p.grado)}</td><td class="n">${p.punti}</td><td class="n">${p.traguardi}</td><td>${p.in_classifica ? pill("sì", "verde") : pill("no")}</td></tr>`).join("")}</table></div>`
        : `<div class="card">${vuoto("Nessuna persona trovata", "Qui compaiono i soci registrati sulla piattaforma: i profili del team non raccolgono punti.")}</div>`;
      $$("[data-u]", c).forEach(r => { r.onclick = () => persona(+r.dataset.u, d.manuali, carica); r.onkeydown = e => { if (e.key === "Enter") r.onclick(); }; }); };
    let t; $("#tg-q", c).oninput = () => { clearTimeout(t); t = setTimeout(carica, 250); }; await carica();
  }
  async function persona(uid, manuali, dopo) {
    const d = await api("/api/traguardi/persone/" + uid); if (d.errore) return avviso(d.errore, "rosso");
    const avuti = d.traguardi.filter(b => b.ottenuto), miei = avuti.filter(b => b.manuale), dare = manuali.filter(x => !avuti.some(b => b.codice === x.codice));
    const box = dialogo(`<div class="barra"><h2>${esc(d.persona.nome)}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <p style="margin:0 0 12px">${pill(d.grado.nome, "verde")} <b>${punti(d.punti)}</b> · ${avuti.length} traguardi</p>
      ${avuti.length ? `<div class="tg-medrow" style="flex-wrap:wrap;margin-bottom:14px">${avuti.map(b => `<span title="${esc(b.nome)}">${medaglia(b, 46)}</span>`).join("")}</div>` : ""}
      <div class="card" id="tg-az"><h3>Premia a mano</h3><label class="c" style="margin-top:8px">Nota (obbligatoria: resta nel registro e la persona la legge)<input type="text" name="nota" maxlength="300"></label>
        <div class="barra" style="margin:12px 0 0"><input type="number" name="punti" class="tg-num" value="10" min="-500" max="500" aria-label="Punti"><button class="b p" id="tg-bonus">Dai i punti</button><small class="mut">con il meno davanti li togli</small></div>
        ${dare.length ? `<div class="barra" style="margin:10px 0 0"><select name="codice" aria-label="Traguardo" style="flex:1;min-width:0">${dare.map(x => `<option value="${esc(x.codice)}">${esc(x.nome)}</option>`).join("")}</select><button class="b p" id="tg-dai">Assegna il traguardo</button></div>` : `<p class="mut" style="margin:10px 0 0;font-size:13px">${manuali.length ? "Ha già tutti i traguardi creati dal team." : "Per assegnare un traguardo a mano, creane uno nella scheda «Traguardi»."}</p>`}
        ${miei.length ? `<div class="barra" style="margin:10px 0 0">${miei.map(b => `<button class="b s r" data-togli="${esc(b.codice)}">Togli «${esc(b.nome)}»</button>`).join("")}</div>` : ""}
        <p class="err" id="tg-e" style="margin:8px 0 0"></p></div>
      <h3 style="margin:16px 0 4px">Registro dei punti</h3>${d.attivita.length ? d.attivita.map(rigaAttivita).join("") : `<p class="mut">Ancora nessun punto.</p>`}`);
    const manda = async (url, j) => { const r = await api(url, {json: {utente_id: uid, nota: $("[name=nota]", box).value, ...j}}); if (r.errore) { $("#tg-e", box).textContent = r.errore; return; } avviso("Fatto"); dopo && dopo(); persona(uid, manuali, dopo); };
    $("#tg-bonus", box).onclick = () => manda("/api/traguardi/bonus", {punti: $("[name=punti]", box).value});
    if ($("#tg-dai", box)) $("#tg-dai", box).onclick = () => manda("/api/traguardi/assegna", {codice: $("[name=codice]", box).value});
    $$("[data-togli]", box).forEach(b => b.onclick = () => manda("/api/traguardi/assegna", {codice: b.dataset.togli, revoca: true}));
  }
  async function regole(c) {
    const d = await api("/api/traguardi/regole"); if (d.errore) { c.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const riga = r => `<tr data-ev="${esc(r.evento)}"><td><input type="text" name="etichetta" value="${esc(r.etichetta)}" maxlength="80" aria-label="Nome della regola" style="min-width:190px;width:100%" ${admin ? "" : "disabled"}></td>
      <td><input type="number" name="punti" class="tg-num" min="0" max="500" value="${r.punti}" aria-label="Punti" ${admin ? "" : "disabled"}></td><td><input type="number" name="tetto" class="tg-num" min="0" max="100" value="${r.tetto}" aria-label="Tetto al giorno" ${admin ? "" : "disabled"}></td>
      <td><label class="tg-sw"><input type="checkbox" name="attiva" ${r.attiva ? "checked" : ""} aria-label="Regola attiva" ${admin ? "" : "disabled"}></label></td><td>${r.di_serie || !admin ? "" : `<button class="b s r" data-via>Togli</button>`}</td></tr>`;
    c.innerHTML = `<div class="card"><p class="mut" style="margin:0 0 10px">Per ogni fatto: quanti punti dà, quante volte al giorno può contare (0 = senza tetto) e se la regola è accesa. Ogni fatto conta una volta sola: rifare la stessa lezione o ripubblicare lo stesso post non dà altri punti. Le segnalazioni di un problema non si premiano mai.${admin ? "" : " <b>Le regole le cambia solo l’amministratore.</b>"}</p>
      <div class="tw"><table id="tg-r"><tr><th>Fatto</th><th>Punti</th><th>Tetto al giorno</th><th>Accesa</th><th></th></tr>${d.regole.map(riga).join("")}</table></div>
      ${admin ? `<div class="barra" style="margin:14px 0 0">${d.altri.length ? `<select id="tg-altro" aria-label="Altro fatto da premiare" style="min-width:0;max-width:100%"><option value="">Aggiungi un altro fatto…</option>${d.altri.map(a => `<option value="${esc(a.evento)}">${esc(a.etichetta)}</option>`).join("")}</select>` : ""}<span class="spazio"></span><button class="b p" id="tg-rs">Salva le regole</button></div><p class="err" id="tg-re" style="margin:8px 0 0"></p>` : ""}</div>`;
    if (!admin) return;
    const tolti = [], lega = () => $$("[data-via]", c).forEach(b => b.onclick = () => { tolti.push(b.closest("tr").dataset.ev); b.closest("tr").remove(); });
    lega();
    const sel = $("#tg-altro", c);
    if (sel) sel.onchange = () => { const a = d.altri.find(x => x.evento === sel.value); if (!a) return; $("#tg-r tbody", c).insertAdjacentHTML("beforeend", riga({...a, punti: 5, tetto: 3, attiva: 1})); sel.selectedOptions[0].remove(); sel.value = ""; lega(); };
    $("#tg-rs", c).onclick = async () => { const rr = $$("#tg-r tr[data-ev]", c).map(tr => ({evento: tr.dataset.ev, ...modulo(tr)}));
      const r = await api("/api/traguardi/regole", {json: {regole: rr, togli: tolti}}); if (r.errore) { $("#tg-re", c).textContent = r.errore; return; } avviso("Regole salvate"); regole(c); };
  }
  async function gradi(c) {
    const d = await api("/api/traguardi/gradi"); if (d.errore) { c.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const riga = x => `<div class="barra" data-g style="margin:0 0 8px;flex-wrap:nowrap"><input type="text" name="nome" value="${esc(x.nome)}" maxlength="40" aria-label="Nome del grado" style="flex:1;min-width:0" ${admin ? "" : "disabled"}><input type="number" name="soglia" class="tg-num" min="0" value="${x.soglia}" aria-label="Punti necessari" ${admin ? "" : "disabled"}>${admin ? `<button class="b s r" data-via aria-label="Togli il grado">✕</button>` : ""}</div>`;
    c.innerHTML = `<div class="card" style="max-width:640px"><p class="mut" style="margin:0 0 12px">I gradi sono i gradini della partecipazione: ognuno ha un nome e i punti che servono per arrivarci. Il primo parte da zero.${admin ? "" : " <b>I gradi li cambia solo l’amministratore.</b>"}</p>
      <div id="tg-g">${d.gradi.map(riga).join("")}</div>${admin ? `<div class="barra" style="margin:12px 0 0"><button class="b" id="tg-ga">Aggiungi un grado</button><span class="spazio"></span><button class="b p" id="tg-gs">Salva i gradi</button></div><p class="err" id="tg-ge" style="margin:8px 0 0"></p>` : ""}</div>`;
    if (!admin) return;
    const lega = () => $$("[data-via]", c).forEach(b => b.onclick = () => b.closest("[data-g]").remove()); lega();
    $("#tg-ga", c).onclick = () => { $("#tg-g", c).insertAdjacentHTML("beforeend", riga({nome: "", soglia: ""})); lega(); $$("#tg-g [name=nome]", c).pop().focus(); };
    $("#tg-gs", c).onclick = async () => { const r = await api("/api/traguardi/gradi", {json: {gradi: $$("[data-g]", c).map(modulo)}}); if (r.errore) { $("#tg-ge", c).textContent = r.errore; return; } avviso("Gradi salvati"); gradi(c); };
  }
  async function catalogo(c) {
    const d = await api("/api/traguardi/catalogo"); if (d.errore) { c.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    const tess = b => `<button class="tg-tessera ${b.attivo ? "si" : "no"} t-${esc(b.tinta)}" data-b="${esc(b.codice)}">${medaglia(b, 84, {spento: !b.attivo})}<b>${esc(b.nome)}</b><small class="mut">${b.attivo ? `${b.quanti} ${b.quanti === 1 ? "persona" : "persone"}` : "spento"}</small></button>`;
    const man = d.traguardi.filter(b => b.manuale), fis = d.traguardi.filter(b => !b.manuale);
    c.innerHTML = `<div class="tg-tit"><h2>Creati dal team</h2><small class="mut">si assegnano a mano, con una nota</small><span style="flex:1"></span><button class="b p" id="tg-nuovo">Nuovo traguardo</button></div>
      ${man.length ? `<div class="tg-griglia">${man.map(tess).join("")}</div>` : `<div class="card" style="margin-bottom:26px">${vuoto("Ancora nessun traguardo del team", "Creane uno per ringraziare chi ha fatto qualcosa di speciale: un turno coperto, un'idea utile, un aiuto a un collega.")}</div>`}
      <div class="tg-tit"><h2>Di serie</h2><small class="mut">si ottengono da soli, quando il criterio è raggiunto</small></div><div class="tg-griglia">${fis.map(tess).join("")}</div>`;
    $("#tg-nuovo", c).onclick = () => modifica({nome: "", descrizione: "", forma: "sigillo", tinta: "oro", simbolo: "stella", manuale: true}, d, c);
    $$("[data-b]", c).forEach(b => b.onclick = () => modifica(d.traguardi.find(x => x.codice === b.dataset.b), d, c));
  }
  function modifica(b, d, c) {
    const scelta = (nome, lista, val) => `<label>${nome[0].toUpperCase() + nome.slice(1)}<select name="${nome}">${lista.map(x => `<option ${x === val ? "selected" : ""}>${esc(x)}</option>`).join("")}</select></label>`;
    const bloccato = !b.manuale && !admin;
    const box = dialogo(`<div class="barra"><h2>${b.manuale ? (b.id ? "Modifica il traguardo" : "Nuovo traguardo") : "Traguardo di serie"}</h2><span class="spazio"></span><button class="b g" data-chiudi aria-label="Chiudi">✕</button></div>
      <div style="display:grid;place-items:center;margin:4px 0 12px" id="tg-ant">${medaglia(b, 130)}</div>
      <div class="campi"><label class="tutta">Nome<input type="text" name="nome" value="${esc(b.nome)}" maxlength="40" ${bloccato ? "disabled" : ""}></label><label class="tutta">Descrizione (la legge chi lo riceve)<input type="text" name="descrizione" value="${esc(b.descrizione)}" maxlength="160" ${bloccato ? "disabled" : ""}></label>
        ${b.manuale ? scelta("forma", d.forme, b.forma) + scelta("tinta", d.tinte, b.tinta) + scelta("simbolo", d.simboli, b.simbolo) : `<label class="tg-sw tutta" style="margin-top:4px"><input type="checkbox" name="attivo" ${b.attivo ? "checked" : ""} ${bloccato ? "disabled" : ""}><span style="color:var(--ink)">Acceso: i soci possono ottenerlo</span></label>`}</div>
      ${bloccato ? `<p class="mut" style="margin:10px 0 0">I traguardi di serie li cambia solo l’amministratore.</p>` : ""}<p class="err" id="tg-me" style="margin:8px 0 0"></p>
      <div class="barra" style="margin:14px 0 0">${b.manuale && b.id ? `<button class="b r" id="tg-el">Elimina</button>` : ""}<span class="spazio"></span><button class="b" data-chiudi>Annulla</button>${bloccato ? "" : `<button class="b p" id="tg-sa">Salva</button>`}</div>`);
    if (b.manuale) $$("select", box).forEach(s => s.onchange = () => $("#tg-ant", box).innerHTML = medaglia({...b, ...modulo(box)}, 130));
    if ($("#tg-sa", box)) $("#tg-sa", box).onclick = async () => { const j = modulo(box); const r = await api("/api/traguardi/catalogo", {json: b.manuale ? {...j, id: b.id} : {...j, codice: b.codice}});
      if (r.errore) { $("#tg-me", box).textContent = r.errore; return; } chiudi(); avviso("Traguardo salvato"); catalogo(c); };
    if ($("#tg-el", box)) $("#tg-el", box).onclick = async () => { if (!await conferma(`Eliminare «${b.nome}»? Viene tolto anche a chi lo ha ricevuto.`, "Elimina")) return;
      const r = await api("/api/traguardi/catalogo/" + b.id, {method: "DELETE"}); if (r.errore) return avviso(r.errore, "rosso"); chiudi(); avviso("Traguardo eliminato"); catalogo(c); };
  }
  async function classificaTeam(c) {
    const d = await api("/api/traguardi"); if (d.errore) { c.innerHTML = `<div class="avviso rosso">${esc(d.errore)}</div>`; return; }
    c.innerHTML = `<div class="card" style="max-width:640px"><label class="tg-sw"><input type="checkbox" id="tg-cla" ${d.classifica_attiva ? "checked" : ""}><span>Classifica accesa</span></label>
      <p class="mut" style="margin:8px 0 0;font-size:13.5px">La classifica è facoltativa due volte: la sede può spegnerla del tutto, e ogni socio sceglie se far comparire il proprio nome (all’inizio no). Chi non compare vede solo la propria posizione. I profili del team non entrano mai.</p></div>
      <div class="card" style="max-width:640px"><h2>Come la vedono i soci</h2><div id="tg-cl" style="margin-top:8px"></div></div>`;
    classifica($("#tg-cl", c));
    $("#tg-cla", c).onchange = async e => { const r = await api("/api/traguardi/impostazioni", {json: {classifica: e.target.checked}}); if (r.errore) return avviso(r.errore, "rosso"); avviso(r.classifica_attiva ? "Classifica accesa" : "Classifica spenta"); classifica($("#tg-cl", c)); };
  }

  App.registra("traguardi", {titolo: "Traguardi", gruppo: "Comunità", ordine: 44, disegna: (m, par) => io.team ? team(m, par) : socio(m)});
  if (!io.team && App.permessa(App.viste.traguardi)) api("/api/traguardi/conto").then(r => { if (r && r.nuovi) App.conto("traguardi", r.nuovi); });
})();
