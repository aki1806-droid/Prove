/*
 * Slide animate CISL FP — video informativi.
 *
 *   node gen.mjs slides.json ./out [16x9|9x16] [png|clip] [secondi]
 *
 * Palette CISL FP (la stessa delle mail del kit): verde scuro #06331a,
 * verde #009640, rosso #c8102e, giallo #ffd200, bianco.
 * Logo sempre in alto a sinistra, stessa coordinata, dentro un badge bianco
 * (il PNG ha fondo bianco).
 * Il tempo delle animazioni lo sposta il capture, fotogramma per fotogramma:
 * il render e' deterministico. Il movimento entra e finisce: in HeyGen le
 * clip vanno in playback "freeze".
 */
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT_PATH || 'playwright');
import fs from 'fs';
import path from 'path';
import { execFileSync } from 'child_process';

const here = path.dirname(new URL(import.meta.url).pathname);
const [, , cardsPath, outDir = 'out', fmt = '16x9', mode = 'png', secArg = '3.5'] = process.argv;
const V = fmt === '9x16';
const W = V ? 1080 : 1920, H = V ? 1920 : 1080;
const FPS = 25, SEC = Number(secArg);
const FONTS = fs.readFileSync(path.join(here, 'fonts.css'), 'utf8');
const LOGO = 'data:image/png;base64,' + fs.readFileSync(path.join(here, 'logo_cisl.png')).toString('base64');

const DK = '#06331a', GR = '#009640', RD = '#c8102e', YL = '#ffd200', WH = '#ffffff',
      LIME = '#9be15d', MIST = '#d5e4da';

const css = `
${FONTS}
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:${W}px;height:${H}px;overflow:hidden;background:${DK}}
body{font-family:'Inter',sans-serif;color:${WH};position:relative;
  --u:${V ? 1.0 : 1.0}px;}
.bg{position:absolute;inset:0;
  background:
    radial-gradient(ellipse at ${V ? '80% 12%' : '88% 8%'}, rgba(0,150,64,.55), transparent 55%),
    radial-gradient(ellipse at 8% 100%, rgba(0,150,64,.30), transparent 50%),
    ${DK};}
.bg::after{content:'';position:absolute;inset:0;opacity:.07;
  background:repeating-linear-gradient(-55deg, ${WH} 0 2px, transparent 2px 26px);}
.stripe{position:absolute;left:0;top:0;bottom:0;width:${V ? 14 : 16}px;
  background:linear-gradient(${YL} 0 33%, ${RD} 33% 66%, ${GR} 66%);}
.logo{position:absolute;left:${V ? 64 : 72}px;top:${V ? 70 : 52}px;background:${WH};
  border-radius:18px;padding:10px 16px;box-shadow:0 10px 30px rgba(0,0,0,.25)}
.logo img{display:block;height:${V ? 92 : 78}px}
.chip{position:absolute;right:${V ? 64 : 80}px;top:${V ? 96 : 74}px;background:${RD};color:${WH};
  font:800 ${V ? 26 : 22}px/1 'Inter';letter-spacing:.14em;text-transform:uppercase;
  padding:12px 20px;border-radius:40px}
.fonte{position:absolute;left:${V ? 64 : 80}px;bottom:${V ? 260 : 40}px;right:${V ? 64 : 80}px;
  font:500 ${V ? 24 : 20}px/1.3 'Inter';color:${MIST};opacity:.75;letter-spacing:.02em}
.stage{position:absolute;left:${V ? 64 : 150}px;right:${V ? 64 : 150}px;
  top:${V ? 260 : 190}px;bottom:${V ? 330 : 110}px;display:flex;flex-direction:column;justify-content:center}
.kicker{font:800 ${V ? 32 : 28}px/1 'Inter';letter-spacing:.22em;text-transform:uppercase;color:${LIME};
  display:flex;align-items:center;gap:18px;margin-bottom:${V ? 36 : 30}px}
.kicker::before{content:'';width:54px;height:6px;background:${YL};border-radius:3px}
h1{font-family:'Archivo';font-stretch:75%;font-weight:900;text-transform:uppercase;
  font-size:${V ? 118 : 128}px;line-height:.94;letter-spacing:-.005em}
h1.m{font-size:${V ? 96 : 104}px} h1.s{font-size:${V ? 80 : 84}px}
h1 em{font-style:normal;color:${YL}}
h1 b{color:${RD};font-weight:900}
.sub{font:500 ${V ? 44 : 40}px/1.35 'Inter';color:${MIST};margin-top:${V ? 40 : 34}px;max-width:1400px}
.sub strong{color:${WH};font-weight:800}
.hl{background:linear-gradient(transparent 58%, rgba(255,210,0,.85) 58% 92%, transparent 92%);
  background-repeat:no-repeat;background-size:0% 100%;color:${WH}}

/* biglietto del buono */
.ticket{position:relative;width:${V ? 900 : 880}px;height:${V ? 470 : 440}px;border-radius:28px;
  background:linear-gradient(135deg,#fff8d6,#ffe36b);color:${DK};
  box-shadow:0 40px 80px rgba(0,0,0,.45);display:flex;overflow:hidden}
.ticket::before,.ticket::after{content:'';position:absolute;left:${V ? 640 : 620}px;width:54px;height:54px;
  border-radius:50%;background:${DK};}
.ticket::before{top:-27px}.ticket::after{bottom:-27px}
.tk-l{flex:1;padding:44px 48px;display:flex;flex-direction:column;justify-content:space-between;
  border-right:5px dashed rgba(6,51,26,.35)}
.tk-l .t1{font:800 26px/1 'Inter';letter-spacing:.2em;text-transform:uppercase;color:${GR}}
.tk-l .t2{font-family:'Archivo';font-stretch:75%;font-weight:900;font-size:190px;line-height:.85}
.tk-l .t2 small{font-size:110px}
.tk-l .t3{font:600 24px/1.2 'Inter';color:#3a5a46}
.tk-r{width:${V ? 260 : 260}px;display:flex;align-items:center;justify-content:center;
  font-family:'Archivo';font-stretch:75%;font-weight:900;font-size:54px;writing-mode:vertical-rl;
  transform:rotate(180deg);letter-spacing:.08em;color:${GR}}
.stamp{position:absolute;right:${V ? 30 : -40}px;top:${V ? -60 : -46}px;border:8px solid ${RD};color:${RD};
  font-family:'Archivo';font-stretch:75%;font-weight:900;font-size:64px;line-height:1;
  padding:14px 26px;border-radius:16px;transform:rotate(-9deg);background:rgba(255,255,255,.92);
  text-transform:uppercase;letter-spacing:.02em}
.row{display:flex;gap:${V ? 0 : 90}px;align-items:center;flex-direction:${V ? 'column' : 'row'}}
.row > .txt{flex:1}

/* grafico prezzi */
svg text{font-family:'Inter'}
.bars{display:flex;flex-direction:column;gap:${V ? 70 : 54}px;margin-top:20px}
.bar .lab{font:700 ${V ? 38 : 36}px/1.2 'Inter';margin-bottom:16px;display:flex;justify-content:space-between;align-items:baseline}
.bar .lab span{font-family:'Archivo';font-stretch:75%;font-weight:900;font-size:${V ? 120 : 110}px;line-height:.9}
.track{height:${V ? 64 : 58}px;border-radius:40px;background:rgba(255,255,255,.12);overflow:hidden}
.track i{display:block;height:100%;border-radius:40px;transform-origin:left center}

/* cartellino */
.coins{display:flex;align-items:center;gap:${V ? 40 : 70}px;justify-content:${V ? 'center' : 'flex-start'};
  flex-direction:${V ? 'column' : 'row'}}
.coin{border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;
  font-family:'Archivo';font-stretch:75%;font-weight:900;color:${DK}}
.coin small{font:800 22px/1 'Inter';letter-spacing:.16em;text-transform:uppercase;margin-top:10px}
.c1{width:${V ? 400 : 420}px;height:${V ? 400 : 420}px;background:${YL};font-size:${V ? 150 : 160}px}
.c2{width:${V ? 320 : 336}px;height:${V ? 320 : 336}px;background:${WH};font-size:${V ? 120 : 128}px;color:${RD}}
.freccia{font:900 ${V ? 90 : 110}px/1 'Archivo';color:${LIME}}
.limite{margin-top:${V ? 50 : 44}px;font:500 ${V ? 30 : 28}px/1.4 'Inter';color:${MIST};
  border-left:6px solid ${YL};padding-left:22px;max-width:1300px}

/* flusso */
.flow{display:flex;gap:${V ? 26 : 22}px;flex-direction:${V ? 'column' : 'row'};align-items:stretch;margin-top:20px}
.step{flex:1;background:rgba(255,255,255,.08);border:2px solid rgba(255,255,255,.18);border-radius:26px;
  padding:${V ? '30px 34px' : '34px 30px'};position:relative;display:flex;flex-direction:${V ? 'row' : 'column'};gap:18px;align-items:${V ? 'center' : 'flex-start'}}
.step .n{width:${V ? 84 : 76}px;height:${V ? 84 : 76}px;border-radius:50%;background:${YL};color:${DK};flex:none;
  font:900 ${V ? 46 : 42}px/1 'Archivo';display:flex;align-items:center;justify-content:center}
.step .t{font:700 ${V ? 40 : 34}px/1.22 'Inter'}
.step.fine{background:${YL};color:${DK};border-color:${YL}}
.step.fine .n{background:${DK};color:${YL}}
.arr{align-self:center;font:900 ${V ? 50 : 56}px/1 'Inter';color:${LIME}; ${V ? 'transform:rotate(90deg);margin:-6px 0' : ''}}

/* due colonne */
.split{display:grid;grid-template-columns:${V ? '1fr' : '1fr 1fr'};gap:${V ? 36 : 44}px;margin-top:10px}
.card{border-radius:30px;padding:${V ? '44px 46px' : '48px 50px'};background:rgba(255,255,255,.08);
  border:2px solid rgba(255,255,255,.16)}
.card.on{background:${WH};color:${DK};border-color:${WH}}
.card.no{background:rgba(200,16,46,.16);border-color:rgba(200,16,46,.6)}
.card .k{font:800 ${V ? 28 : 24}px/1 'Inter';letter-spacing:.18em;text-transform:uppercase;color:${LIME};margin-bottom:22px}
.card.on .k{color:${GR}} .card.no .k{color:#ff8b9c}
.card .big{font-family:'Archivo';font-stretch:75%;font-weight:900;font-size:${V ? 150 : 150}px;line-height:.88}
.card.on .big{color:${GR}} .card.no .big{color:${WH}}
.card .d{font:600 ${V ? 36 : 32}px/1.3 'Inter';margin-top:20px}
.card.on .d{color:#26332b}
.card .ic{font:900 ${V ? 64 : 60}px/1 'Inter';margin-bottom:12px}

/* citazione */
.quote{font-family:'Fraunces';font-style:italic;font-weight:600;font-size:${V ? 76 : 74}px;line-height:1.16;
  position:relative;padding-left:${V ? 0 : 10}px}
.quote::before{content:'«';color:${YL};margin-right:6px}
.quote::after{content:'»';color:${YL};margin-left:6px}
.quote.l{font-size:${V ? 64 : 60}px}
.who{display:flex;align-items:center;gap:22px;margin-top:${V ? 56 : 48}px}
.who .av{width:86px;height:86px;border-radius:50%;background:${GR};display:flex;align-items:center;justify-content:center;
  font:900 38px/1 'Archivo';color:${WH};border:4px solid ${YL}}
.who .nm{font:800 ${V ? 38 : 34}px/1.1 'Inter'}
.who .rl{font:500 ${V ? 30 : 26}px/1.2 'Inter';color:${MIST};margin-top:6px}
.target{display:inline-flex;align-items:center;gap:20px;margin-top:40px;background:${YL};color:${DK};
  padding:18px 34px;border-radius:60px;font:900 ${V ? 48 : 44}px/1 'Archivo';font-stretch:75%;text-transform:uppercase;letter-spacing:.02em;align-self:flex-start}

/* numero gigante */
.giant{font-family:'Archivo';font-stretch:75%;font-weight:900;font-size:${V ? 520 : 470}px;line-height:.8;color:${YL};
  letter-spacing:-.02em}
.giant small{font-size:.5em;color:${WH};margin-left:14px}

/* memo */
.wm{position:absolute;right:${V ? -60 : 40}px;bottom:${V ? 120 : -40}px;font-family:'Archivo';font-stretch:75%;font-weight:900;
  font-size:${V ? 760 : 900}px;line-height:.8;color:transparent;-webkit-text-stroke:5px rgba(255,210,0,.22)}
.memo-bg{position:absolute;inset:0;background:${YL}}
.memo-bg::after{content:'';position:absolute;inset:0;opacity:.08;
  background:repeating-linear-gradient(-55deg, ${DK} 0 2px, transparent 2px 26px);}
.memo{color:${DK};font-family:'Archivo';font-stretch:75%;font-weight:900;text-transform:uppercase;
  font-size:${V ? 112 : 118}px;line-height:.98}
.memo em{font-style:normal;color:${RD}}
.memo-k{color:${DK}}
.memo-k::before{background:${RD}}

/* elenco */
ol{list-style:none;display:flex;flex-direction:column;gap:${V ? 34 : 26}px;counter-reset:r}
ol li{counter-increment:r;display:flex;gap:30px;align-items:center;background:rgba(255,255,255,.08);
  border-radius:24px;padding:${V ? '30px 34px' : '26px 34px'};font:700 ${V ? 44 : 42}px/1.22 'Inter'}
ol li::before{content:counter(r);flex:none;width:${V ? 86 : 80}px;height:${V ? 86 : 80}px;border-radius:50%;
  background:${YL};color:${DK};font:900 46px/1 'Archivo';display:flex;align-items:center;justify-content:center}
ol li em{font-style:normal;color:${YL}}

/* copertina e chiusura */
.cover h1{font-size:${V ? 150 : 140}px}
.cover{flex:1}
.badge7{flex:none;white-space:nowrap;display:flex;align-items:center;gap:30px;margin-top:${V ? 60 : 0}px}
.covrow{display:flex;align-items:center;justify-content:space-between;gap:60px;flex-direction:${V ? 'column' : 'row'};${V ? 'align-items:flex-start' : ''}}
.strike{position:relative;display:inline-block;font-family:'Archivo';font-stretch:75%;font-weight:900;font-size:${V ? 170 : 150}px;line-height:.9;color:${WH};opacity:.85}
.strike::after{content:'';position:absolute;left:-10px;right:-10px;top:50%;height:16px;background:${RD};
  transform:rotate(-12deg) scaleX(var(--k,1));transform-origin:left center;border-radius:8px}
.ten{font-family:'Archivo';font-stretch:75%;font-weight:900;font-size:${V ? 230 : 210}px;line-height:.9;color:${YL}}
.closing{align-items:center;text-align:center}
.closing .bigl{background:${WH};border-radius:30px;padding:26px 40px;display:inline-block}
.closing .bigl img{height:${V ? 230 : 200}px;display:block}
.closing .slogan{margin-top:56px;font:900 ${V ? 72 : 70}px/1 'Archivo';font-stretch:75%;text-transform:uppercase;color:${YL};letter-spacing:.02em}
.contatti{display:flex;gap:${V ? 22 : 30}px;margin-top:${V ? 50 : 44}px;flex-direction:${V ? 'column' : 'row'};justify-content:center}
.ct{background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.2);border-radius:22px;padding:${V ? '24px 40px' : '22px 34px'};text-align:center}
.ct .n{font:700 ${V ? 26 : 22}px/1 'Inter';letter-spacing:.16em;text-transform:uppercase;color:${MIST}}
.ct .v{font:900 ${V ? 54 : 48}px/1.1 'Archivo';font-stretch:75%;color:${WH};margin-top:10px}
.mail{margin-top:${V ? 34 : 28}px;font:800 ${V ? 40 : 36}px/1.2 'Inter';color:${YL}}
.closing .cta{margin-top:30px;font:600 ${V ? 38 : 34}px/1.4 'Inter';color:${MIST}}


/* semaforo */
.semrow{display:flex;align-items:center;gap:${V ? 50 : 110}px;flex-direction:${V ? 'column-reverse' : 'row'};${V ? 'align-items:flex-start' : ''}}
.semrow .txt{flex:1}
.sem{flex:none;width:${V ? 230 : 250}px;padding:30px 0;border-radius:60px;background:#0c1a12;border:6px solid #1f3a29;
  display:flex;flex-direction:column;align-items:center;gap:26px;box-shadow:0 40px 80px rgba(0,0,0,.5);${V ? 'width:230px;gap:24px;padding:28px 0;border-radius:56px;align-self:center;' : ''}}
.lux{width:${V ? 165 : 170}px;height:${V ? 165 : 170}px;border-radius:50%;background:#2a3a30;position:relative}
.lux i{position:absolute;inset:0;border-radius:50%;opacity:0}
.lux.r i{background:radial-gradient(circle at 40% 35%,#ff8a9b,${RD} 60%);box-shadow:0 0 70px ${RD}}
.lux.g i{background:radial-gradient(circle at 40% 35%,#fff3a0,${YL} 60%);box-shadow:0 0 70px ${YL}}
.lux.v i{background:radial-gradient(circle at 40% 35%,#b9ffcb,#19c25b 60%);box-shadow:0 0 80px #19c25b}
@keyframes accendi{from{opacity:0}to{opacity:1}}
@keyframes spegni{from{opacity:1}to{opacity:0}}
/* soglia */
.soglia{position:relative;margin-top:${V ? 70 : 50}px;height:${V ? 120 : 110}px;border-radius:60px;background:rgba(255,255,255,.1);overflow:visible}
.soglia .riemp{position:absolute;left:0;top:0;bottom:0;border-radius:60px;transform-origin:left center}
.soglia .a{background:${YL}} .soglia .b{background:${RD}}
.soglia .linea{position:absolute;top:-46px;bottom:-46px;width:8px;background:${WH};border-radius:4px}
.soglia .linea b{position:absolute;top:-58px;left:50%;transform:translateX(-50%);white-space:nowrap;font:900 ${V ? 44 : 40}px/1 'Archivo';font-stretch:75%;color:${WH}}
.leg{display:flex;gap:40px;margin-top:${V ? 90 : 76}px;flex-wrap:wrap;font:700 ${V ? 34 : 30}px/1.2 'Inter'}
.leg span{display:flex;align-items:center;gap:14px}
.leg i{width:34px;height:34px;border-radius:10px;display:inline-block}
/* formula */
.formula{display:flex;align-items:center;gap:${V ? 22 : 34}px;flex-wrap:wrap;margin-top:${V ? 60 : 50}px;${V ? 'flex-direction:column;align-items:stretch' : ''}}
.formula .t{background:rgba(255,255,255,.1);border:2px solid rgba(255,255,255,.2);border-radius:26px;padding:${V ? '28px 36px' : '30px 38px'};
  font:800 ${V ? 46 : 42}px/1.15 'Inter';text-align:center}
.formula .t.tot{background:${YL};color:${DK};border-color:${YL}}
.formula .op{font:900 ${V ? 70 : 80}px/1 'Archivo';color:${LIME};text-align:center}

/* --- animazioni: tutte ferme, le fa avanzare il capture --- */
@keyframes sali{from{opacity:0;transform:translateY(46px)}to{opacity:1;transform:none}}
@keyframes velo{from{opacity:0}to{opacity:1}}
@keyframes pop{0%{opacity:0;transform:scale(.6) rotate(var(--r,0deg))}70%{opacity:1;transform:scale(1.08) rotate(var(--r,0deg))}100%{opacity:1;transform:scale(1) rotate(var(--r,0deg))}}
@keyframes riga{from{transform:scaleX(0)}to{transform:scaleX(1)}}
@keyframes evid{from{background-size:0% 100%}to{background-size:100% 100%}}
@keyframes entra{from{opacity:0;transform:translateX(-60px)}to{opacity:1;transform:none}}
@keyframes tratto{from{stroke-dashoffset:var(--len)}to{stroke-dashoffset:0}}
@keyframes barra{from{--k:0}to{--k:1}}
@property --k{syntax:'<number>';inherits:true;initial-value:1}
.a{animation-fill-mode:both;animation-play-state:paused;animation-timing-function:cubic-bezier(.22,.61,.36,1)}
.logo,.stripe,.chip{animation:velo .4s 0s both paused}
`;

const A = (name, dur, delay, extra = '') =>
  `class="a ${extra}" style="animation:${name} ${dur}s ${delay}s both paused cubic-bezier(.22,.61,.36,1)"`;
const st = (name, dur, delay) => `animation:${name} ${dur}s ${delay}s both paused cubic-bezier(.22,.61,.36,1);`;

function frame(c, inner, opts = {}) {
  return `<!doctype html><html><head><meta charset="utf-8"><style>${css}</style></head><body>
  ${opts.memo ? '<div class="memo-bg"></div>' : '<div class="bg"></div>'}
  ${c.wm ? `<div class="wm" style="${st('velo', 1.2, .2)}">${c.wm}</div>` : ''}
  <div class="stripe"></div>
  <div class="logo"><img src="${LOGO}"></div>
  ${c.chip !== false ? `<div class="chip">${c.chip || 'Buoni pasto · Manovra'}</div>` : ''}
  <div class="stage ${opts.cls || ''}">${inner}</div>
  ${c.fonte ? `<div class="fonte" style="${opts.memo ? 'color:' + DK : ''}">${c.fonte}</div>` : ''}
  </body></html>`;
}

const kick = (t, d = .15, cls = '') => t ? `<div class="kicker ${cls}" style="${st('velo', .5, d)}">${t}</div>` : '';

const L = {
  cover: (c) => frame({ ...c, chip: c.chip ?? 'Speciale Manovra' }, `
    ${kick(c.kicker, .1)}
    <div class="covrow">
      <div class="cover"><h1 style="${st('sali', .8, .2)}">${c.title}</h1></div>
      ${c.sem ? `<div class="sem" style="${st('sali', .8, .4)}">${['r','g','v'].map(k => `<div class="lux ${k}"><i style="${k === 'g' ? `animation:accendi .3s .6s both paused, spegni .3s 1.6s forwards paused` : k === 'v' ? `animation:accendi .35s 1.7s both paused` : ''}"></i></div>`).join('')}</div>` : `<div class="badge7">
        <div class="strike" style="--k:0;animation:barra .5s 1.0s both paused, velo .4s .5s both paused">7 €</div>
        <div class="freccia" style="${st('velo', .4, 1.3)}">→</div>
        <div class="ten" style="--r:-4deg;${st('pop', .6, 1.5)}">10 €?</div>
      </div>`}
    </div>`),

  ticket: (c) => frame(c, `
    <div class="row">
      <div class="txt">${kick(c.kicker)}
        <h1 class="m" style="${st('sali', .8, .25)}">${c.title}</h1>
        ${c.sub ? `<div class="sub" style="${st('velo', .7, .7)}">${c.sub}</div>` : ''}
      </div>
      <div style="position:relative;${V ? 'margin-top:70px;' : ''}${st('sali', .9, .45)}">
        <div class="ticket">
          <div class="tk-l"><div class="t1">Buono pasto · PA</div>
            <div class="t2">7<small>,00 €</small></div>
            <div class="t3">valore massimo per giorno lavorato</div></div>
          <div class="tk-r">DAL 2012</div>
        </div>
        <div class="stamp" style="--r:-9deg;${st('pop', .5, 1.4)}">${c.stamp}</div>
      </div>
    </div>`),

  prezzi: (c) => {
    // linea piatta del buono e linea che sale dei prezzi
    const w = V ? 950 : 1620, h = V ? 760 : 560, x0 = 70, x1 = w - 40, y0 = h - 70;
    const yr = [2012, 2014, 2016, 2018, 2020, 2022, 2024, 2026];
    const px = (i) => x0 + (x1 - x0) * i / (yr.length - 1);
    const flat = y0 - 210;
    const rise = [0, 8, 14, 20, 30, 120, 200, 240];
    const pts = rise.map((r, i) => `${px(i)},${flat - r}`).join(' ');
    const ticks = yr.map((y, i) => `<text x="${px(i)}" y="${y0 + 46}" text-anchor="middle" font-size="${V ? 30 : 26}" font-weight="600" fill="${MIST}">${y}</text>`).join('');
    return frame(c, `${kick(c.kicker)}
      <h1 class="s" style="${st('sali', .8, .25)}">${c.title}</h1>
      <svg width="${w}" height="${h}" style="margin-top:${V ? 60 : 20}px;overflow:visible">
        <line x1="${x0}" x2="${x1}" y1="${y0}" y2="${y0}" stroke="rgba(255,255,255,.3)" stroke-width="3"/>
        ${ticks}
        <polyline points="${x0},${flat} ${x1},${flat}" fill="none" stroke="${YL}" stroke-width="12" stroke-linecap="round"
          style="--len:2000;stroke-dasharray:2000;${st('tratto', 1.0, .6)}"/>
        <polyline points="${pts}" fill="none" stroke="${RD}" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"
          style="--len:2400;stroke-dasharray:2400;${st('tratto', 1.6, 1.0)}"/>
        <g style="${st('velo', .5, 1.4)}"><rect x="${x1 - (V ? 330 : 300)}" y="${flat + 22}" width="${V ? 330 : 300}" height="64" rx="32" fill="${YL}"/>
          <text x="${x1 - (V ? 165 : 150)}" y="${flat + 65}" text-anchor="middle" font-size="${V ? 32 : 30}" font-weight="800" fill="${DK}">buono: 7 € fermo</text></g>
        <g style="${st('velo', .5, 2.4)}"><rect x="${x1 - (V ? 300 : 280)}" y="${flat - 240 - 96}" width="${V ? 300 : 280}" height="64" rx="32" fill="${RD}"/>
          <text x="${x1 - (V ? 150 : 140)}" y="${flat - 240 - 53}" text-anchor="middle" font-size="${V ? 32 : 30}" font-weight="800" fill="${WH}">prezzi: su</text></g>
      </svg>`);
  },

  semaforo: (c) => {
    // luci: 'r','g','v'. c.da -> c.a: la luce c.da e' accesa, poi si spegne e si accende c.a
    const lux = ['r', 'g', 'v'].map((k) => {
      let a = '';
      if (k === c.da && c.a && c.a !== c.da) a = `animation:accendi .3s .3s both paused, spegni .3s ${c.t || 1.6}s forwards paused`;
      else if (k === c.da) a = `animation:accendi .3s .3s both paused`;
      else if (k === c.a) a = `animation:accendi .35s ${(c.t || 1.6) + .1}s both paused`;
      return `<div class="lux ${k}"><i style="${a}"></i></div>`;
    }).join('');
    return frame(c, `<div class="semrow">
      <div class="txt">${kick(c.kicker)}<h1 class="${c.size || 'm'}" style="${st('sali', .8, .25)}">${c.title}</h1>
        ${c.sub ? `<div class="sub" style="${st('velo', .7, .8)}">${c.sub}</div>` : ''}</div>
      <div class="sem" style="${st('sali', .8, .1)}">${lux}</div></div>`);
  },

  soglia: (c) => frame(c, `${kick(c.kicker)}
    <h1 class="s" style="${st('sali', .8, .25)}">${c.title}</h1>
    <div class="soglia" style="margin-top:${V ? 150 : 120}px">
      <div class="riemp b" style="width:${c.tot}%;${st('riga', 1.0, 1.7)}"></div>
      <div class="riemp a" style="width:${c.base}%;${st('riga', 1.0, .7)}"></div>
      <div class="linea" style="left:${c.soglia}%;${st('velo', .4, .5)}"><b>${c.etichetta}</b></div>
    </div>
    <div class="leg" style="${st('velo', .6, 2.3)}">${c.leg.map((l, i) => `<span><i style="background:${i ? RD : YL}"></i>${l}</span>`).join('')}</div>`),

  formula: (c) => frame(c, `${kick(c.kicker)}
    <h1 class="s" style="${st('sali', .8, .25)}">${c.title}</h1>
    <div class="formula">${c.parti.map((p, i) => i % 2
      ? `<div class="op" style="${st('velo', .3, .6 + i * .35)}">${p}</div>`
      : `<div class="t ${i === c.parti.length - 1 ? 'tot' : ''}" style="${st('pop', .5, .6 + i * .35)}">${p}</div>`).join('')}</div>
    ${c.sub ? `<div class="sub" style="${st('velo', .7, 2.2)}">${c.sub}</div>` : ''}`),

  barre: (c) => frame(c, `${kick(c.kicker)}
    <h1 class="s" style="${st('sali', .8, .25)}">${c.title}</h1>
    <div class="bars" style="margin-top:${V ? 80 : 50}px">
      ${c.rows.map((r, i) => `<div class="bar" style="${st('velo', .5, .6 + i * .4)}">
        <div class="lab">${r.label}<span style="color:${r.col === 'r' ? '#ff5a72' : YL}">${r.val}</span></div>
        <div class="track"><i style="width:${r.pct}%;background:${r.col === 'r' ? RD : YL};${st('riga', 1.1, .8 + i * .4)}"></i></div>
      </div>`).join('')}
    </div>`),

  cartellino: (c) => frame(c, `${kick(c.kicker)}
    <h1 class="s" style="${st('sali', .8, .25)}">${c.title}</h1>
    <div class="coins" style="margin-top:${V ? 70 : 50}px">
      <div class="coin c1" style="${st('pop', .6, .7)}">7,00<small>oggi</small></div>
      <div class="freccia" style="${st('velo', .4, 1.2)}">${V ? '↓' : '→'}</div>
      <div class="coin c2" style="${st('pop', .6, 1.5)}">5,60<small>nel 2021</small></div>
    </div>
    <div class="limite" style="${st('velo', .6, 2.0)}">${c.limite}</div>`),

  statement: (c) => frame(c, `${kick(c.kicker)}
    <h1 class="${c.size || ''}" style="${st('sali', .8, .25)}">${c.title}</h1>
    ${c.sub ? `<div class="sub" style="${st('velo', .7, .8)}">${c.sub}</div>` : ''}`),

  flusso: (c) => frame(c, `${kick(c.kicker)}
    <h1 class="s" style="${st('sali', .8, .25)}">${c.title}</h1>
    <div class="flow" style="margin-top:${V ? 60 : 50}px">
      ${c.steps.map((s, i) => `${i ? `<div class="arr" style="${st('velo', .3, .7 + i * .45)}">→</div>` : ''}
        <div class="step ${i === c.steps.length - 1 ? 'fine' : ''}" style="${st('sali', .6, .6 + i * .45)}">
          <div class="n">${i + 1}</div><div class="t">${s}</div></div>`).join('')}
    </div>`),

  split: (c) => frame(c, `${kick(c.kicker)}
    ${c.title ? `<h1 class="s" style="${st('sali', .8, .25)}">${c.title}</h1>` : ''}
    <div class="split" style="margin-top:${c.title ? (V ? 60 : 46) : 0}px">
      ${c.cards.map((k, i) => `<div class="card ${k.tone || ''}" style="${st('sali', .7, .6 + i * .5)}">
        ${k.ic ? `<div class="ic">${k.ic}</div>` : ''}
        <div class="k">${k.k}</div>${k.big ? `<div class="big">${k.big}</div>` : ''}<div class="d">${k.d}</div></div>`).join('')}
    </div>`),

  quote: (c) => frame(c, `${kick(c.kicker)}
    <div class="quote ${c.long ? 'l' : ''}" style="${st('sali', .9, .3)}">${c.text}</div>
    <div class="who" style="${st('velo', .6, 1.1)}"><div class="av">RC</div>
      <div><div class="nm">Roberto Chierchia</div><div class="rl">Segretario generale Cisl Fp</div></div></div>
    ${c.target ? `<div class="target" style="--r:-2deg;${st('pop', .6, 1.6)}">${c.target}</div>` : ''}`),

  giant: (c) => frame(c, `${kick(c.kicker)}
    <div class="giant" style="--r:0deg;${st('pop', .8, .3)}">${c.num}<small>${c.unit || ''}</small></div>
    <div class="sub" style="${st('velo', .7, 1.0)};font-size:${V ? 50 : 46}px;color:${WH};font-weight:700">${c.sub}</div>`),

  memo: (c) => frame({ ...c, chip: false }, `${kick(c.kicker, .15, 'memo-k')}
    <div class="memo" style="${st('sali', .9, .3)}">${c.text}</div>`, { memo: true }),

  elenco: (c) => frame(c, `${kick(c.kicker)}
    ${c.title ? `<h1 class="s" style="${st('sali', .8, .2)};margin-bottom:${V ? 60 : 40}px">${c.title}</h1>` : ''}
    <ol>${c.rows.map((r, i) => `<li style="${st('entra', .6, .5 + i * .45)}"><span>${r}</span></li>`).join('')}</ol>`),

  closing: (c) => frame({ ...c, chip: false }, `
    <div class="bigl" style="${st('pop', .7, .2)}"><img src="${LOGO}"></div>
    <div class="slogan" style="${st('sali', .7, .8)}">${c.slogan}</div>
    ${c.contatti ? `<div class="contatti">${c.contatti.map((k, i) => `<div class="ct" style="${st('sali', .6, 1.1 + i * .25)}"><div class="n">${k[0]}</div><div class="v">${k[1]}</div></div>`).join('')}</div>` : ''}
    ${c.mail ? `<div class="mail" style="${st('velo', .6, 1.7)}">${c.mail}</div>` : ''}
    <div class="cta" style="${st('velo', .7, 2.0)}">${c.cta}</div>`, { cls: 'closing' }),
};

const cards = JSON.parse(fs.readFileSync(cardsPath, 'utf8'));
const only = process.env.SOLO ? new Set(process.env.SOLO.split(',')) : null;
const browser = await chromium.launch();
const ctx = await browser.newContext({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
const p = await ctx.newPage();
fs.mkdirSync(outDir, { recursive: true });
for (const c of cards) {
  if (only && !only.has(c.file)) continue;
  const html = L[c.layout](c);
  await p.setContent(html);
  await p.evaluate(() => document.fonts.ready);
  await p.evaluate(() => new Promise((r) => requestAnimationFrame(() => requestAnimationFrame(r))));
  const seek = (ms) => p.evaluate((ms) => document.getAnimations().forEach((a) => { a.pause(); a.currentTime = ms; }), ms);
  if (mode === 'png') {
    await seek(60000);
    await p.screenshot({ path: path.join(outDir, `${c.file}.png`) });
    console.log(c.file);
    continue;
  }
  const sec = c.sec ?? SEC;
  const dir = path.join(outDir, '_f_' + c.file);
  fs.rmSync(dir, { recursive: true, force: true });
  fs.mkdirSync(dir, { recursive: true });
  const n = Math.round(sec * FPS);
  for (let i = 0; i < n; i++) {
    await seek((i / FPS) * 1000);
    await p.screenshot({ path: path.join(dir, `f${String(i).padStart(4, '0')}.png`) });
  }
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', String(FPS), '-i', path.join(dir, 'f%04d.png'),
    '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18', '-preset', 'medium', '-movflags', '+faststart',
    path.join(outDir, `${c.file}.mp4`)]);
  fs.rmSync(dir, { recursive: true, force: true });
  console.log(c.file, n, 'fotogrammi');
}
await browser.close();
