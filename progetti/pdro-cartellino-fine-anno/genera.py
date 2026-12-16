"""Volantino «Fine anno: controlla il cartellino» (PROVINCIALE), feed 4:5 e storia 9:16, colori CISL.
    python3 genera.py  ->  out/volantino_{feed,storia}.jpg
Stessa grafica del volantino trattenuta sciopero; immagine Higgsfield GPT Image 2.6 di questo progetto."""
import os, json, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(QUI, 'out'); os.makedirs(OUT, exist_ok=True)

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;700;800;900&family=Inter:wght@500;600;700;800&display=block');
*{box-sizing:border-box;margin:0;padding:0}
:root{--n:#003D24;--b:#00633B;--v:#00633B;--l:#FFFFFF;--c:#D6042B;--y:#FFFFFF;--w:#fff;--g2:#00A25A}
body{width:1080px;height:var(--H);font-family:Inter,sans-serif;color:var(--n);overflow:hidden;display:flex;flex-direction:column;position:relative;
 background:repeating-linear-gradient(-45deg,rgba(255,255,255,.045) 0 22px,transparent 22px 56px),radial-gradient(circle at 90% 8%,#0FA35E 0,transparent 42%),linear-gradient(160deg,#00824D 0%,var(--b) 45%,var(--n) 100%)}
.fascia{position:absolute;left:0;right:0;top:0;height:14px;background:linear-gradient(90deg,var(--b) 0 33%,#fff 33% 66%,var(--c) 66%)}
.deco{position:absolute;font:900 520px/1 Poppins;opacity:.13;color:#fff;pointer-events:none}
.deco.m{right:-40px;top:calc(var(--H) * .42);transform:rotate(-12deg)}.deco.p{left:-60px;bottom:120px;transform:rotate(10deg)}
.top{display:flex;justify-content:space-between;align-items:center;padding:64px 52px 0;position:relative}
.logo{background:#fff;padding:12px 18px;border-radius:18px;box-shadow:0 10px 30px rgba(0,0,0,.25)}.logo img{width:150px;display:block}
.tag{background:var(--c);color:#fff;font:900 26px Poppins;padding:12px 26px;border-radius:50px;transform:rotate(3deg);box-shadow:0 0 0 5px rgba(255,255,255,.35),0 12px 30px rgba(0,0,0,.3)}
.foto{margin:30px 52px 0;height:var(--F);border-radius:28px;box-shadow:0 0 0 6px #fff,0 24px 50px rgba(0,0,0,.35);background-size:cover;background-position:center;position:relative;flex:none}
.foto .bollo{position:absolute;right:-20px;bottom:-34px;background:var(--c);color:#fff!important;border-radius:50%;width:200px;height:200px;display:flex;flex-direction:column;align-items:center;justify-content:center;font:900 22px/1.05 Poppins;text-align:center;transform:rotate(-10deg);box-shadow:0 0 0 7px #fff,0 16px 36px rgba(0,0,0,.35);}
.foto .bollo b{font-size:42px}
.kick{margin:38px 52px 0;align-self:flex-start;font:800 24px Poppins;letter-spacing:2px;background:#fff;color:var(--b);padding:8px 18px;border-radius:10px;transform:rotate(-1.5deg);text-transform:uppercase}
h1{margin:16px 52px 0;font:900 var(--T)/1.05 Poppins;letter-spacing:-2px;text-transform:uppercase;color:#fff;text-shadow:0 6px 24px rgba(0,0,0,.25)}
h1 .meno{color:#fff;background:var(--c);padding:0 12px;border-radius:14px}h1 span{background:#fff;color:var(--b);padding:0 14px;border-radius:14px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.corpo{margin:26px 52px 0;flex:1;display:flex;flex-direction:column;gap:var(--G);min-height:0}
.riga{display:flex;align-items:center;gap:18px;background:rgba(255,255,255,.96);border-radius:20px;padding:14px 20px;box-shadow:0 12px 30px rgba(11,15,58,.3);font:700 var(--R)/1.2 Inter}
.riga .n{flex:none;width:54px;height:54px;border-radius:50%;background:var(--b);color:#fff;display:flex;align-items:center;justify-content:center;font:900 28px Poppins}
.riga.v .n{background:var(--g2);color:#fff}
.riga b{font-weight:800;color:var(--b)}
.ced{background:#fff;border-radius:20px;box-shadow:0 14px 34px rgba(11,15,58,.35);overflow:hidden}
.ced h3{background:var(--b);color:#fff;font:800 var(--S) Poppins;padding:10px 18px;display:flex;justify-content:space-between;letter-spacing:.5px}
.ced .r{display:grid;grid-template-columns:1.6fr .7fr 1fr .4fr 1fr 1.25fr;gap:6px;align-items:center;padding:10px 18px;font:700 var(--S) Inter}
.ced .r span:nth-child(n+2){text-align:right}
.ced .r.p{background:#E2F5EA}.ced .r.m{background:#FCE3E8}
.ced .r em{font-style:normal;font:900 var(--S) Poppins;text-align:right}
.ced .r.p em{color:var(--b)}.ced .r.m em{color:var(--c)}
.ced .tot{background:var(--n);color:#fff;display:flex;justify-content:space-between;align-items:center;padding:12px 18px;font:800 var(--S) Inter}
.ced .tot b{color:#fff;background:var(--g2);padding:2px 14px;border-radius:10px;font:900 calc(var(--S) * 1.6) Poppins}
.algebra{display:flex;align-items:center;gap:18px;background:#fff;border:5px solid var(--c);border-radius:20px;padding:14px 20px;box-shadow:0 12px 30px rgba(11,15,58,.3);font:700 var(--R)/1.2 Inter}
.algebra .f{flex:none;font:900 calc(var(--R) * 1.5) Poppins;background:var(--c);color:#fff;padding:6px 14px;border-radius:12px}
.foot{flex:none;background:var(--n);color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 52px;margin-top:30px;border-top:6px solid var(--c)}
.foot .a{font:800 22px/1.35 Inter}.foot .a b{color:#fff;font:900 25px Poppins}
.foot .m{text-align:right;font:700 19px/1.35 Inter;color:#BFE3CF}.foot .m b{color:#fff}
.riga.r .n{background:var(--c)}.riga.r{border:5px solid var(--c)}.riga.r b{color:var(--c)}
.riga .ok{margin-left:auto;flex:none;width:46px;height:46px;border-radius:12px;background:var(--g2);color:#fff;display:flex;align-items:center;justify-content:center;font:900 30px Poppins}
.riga small{display:block;font:600 calc(var(--R) * .78) Inter;color:#4A5A52;margin-top:2px}
.foot{padding:20px 44px 22px;display:grid;grid-template-columns:1fr 1fr;gap:6px 30px;align-items:start;justify-content:stretch}
.foot h4{grid-column:1/-1;font:900 24px Poppins;letter-spacing:.5px;color:#fff}
.foot .t{font:600 18px/1.3 Inter;color:#BFE3CF;margin-bottom:8px}.foot .t b{display:block;font:900 19px Poppins;color:#fff;margin-bottom:1px}
.foot .mail{grid-column:1/-1;text-align:center;font:800 20px Inter;color:#fff;border-top:1px solid rgba(255,255,255,.25);padding-top:8px;margin-top:4px}
.neve{position:absolute;inset:0;pointer-events:none;z-index:0;
 background-image:radial-gradient(circle,rgba(255,255,255,.55) 0 3px,transparent 4px),radial-gradient(circle,rgba(255,255,255,.35) 0 2px,transparent 3px),radial-gradient(circle,rgba(255,255,255,.25) 0 5px,transparent 6px);
 background-size:120px 130px,70px 80px,210px 190px;background-position:10px 20px,40px 55px,90px 10px}
.luci{position:absolute;left:0;right:0;top:0;height:70px;pointer-events:none;z-index:5}
.luci svg{width:1080px;height:70px;display:block}
.fiocco{position:absolute;opacity:.16;pointer-events:none}
.oro{color:#F3C54B}
.foto .nastro{position:absolute;top:0;bottom:0;left:170px;width:34px;background:linear-gradient(90deg,#B00020,var(--c) 40%,#FF4A6A 55%,var(--c) 70%,#B00020)}
.foto .fiocco2{position:absolute;left:128px;top:-34px;width:118px}
.foto .bollo{border-radius:50%;background:radial-gradient(circle at 35% 30%,#FF5C7A 0,var(--c) 45%,#8E0018 100%)!important;box-shadow:0 0 0 6px #F3C54B,0 16px 36px rgba(0,0,0,.35)!important}
.foto .bollo:before{content:"";position:absolute;top:-30px;left:50%;width:46px;height:30px;margin-left:-23px;background:linear-gradient(90deg,#B8862B,#F3C54B,#B8862B);border-radius:8px 8px 4px 4px}
.foto .bollo:after{content:"";position:absolute;top:-56px;left:50%;width:26px;height:30px;margin-left:-13px;border:5px solid #F3C54B;border-bottom:none;border-radius:14px 14px 0 0}
.tag{background:var(--c)!important;box-shadow:0 0 0 5px #F3C54B,0 12px 30px rgba(0,0,0,.3)!important}
h1 span{box-shadow:0 0 0 5px #F3C54B}
.kick{border:3px dashed var(--c)}
.cumulo{flex:none;height:34px;margin-top:14px;margin-bottom:-2px;background:radial-gradient(circle at 50% 100%,#F4FAF6 0 34px,transparent 35px) 0 0/90px 34px repeat-x}
.foot{margin-top:0!important;border-top:none!important;background:#F4FAF6!important;color:var(--n)!important}
.foot h4{color:var(--c)!important}.foot .t{color:#38554A!important}.foot .t b{color:var(--b)!important}.foot .mail{color:var(--b)!important;border-top-color:#CFE3D7!important}
.riga .ok{background:var(--c)!important}
.top,.kick,h1,.corpo,.cumulo,.foot{position:relative;z-index:2}.foto{z-index:2}
"""
FOOT = """<div class="foot"><h4>DUBBI? CHIAMA IL TUO DELEGATO CISL FP</h4>
<div><div class="t"><b>AOUP Padova</b>Achille 391 127 1018<br>Giovanna Vullo 389 928 5301<br>cisl.fp@aopd.veneto.it</div>
<div class="t"><b>ULSS 5 Polesana</b>Carlo Cogo 335 109 9506</div></div>
<div><div class="t"><b>ULSS 6 Euganea</b>Fabio Turato 335 686 5715<br>Brenda Bergo 339 313 5967<br>Emiliano Bedon 346 743 0752<br>Alessandro Piovan 335 746 9671</div>
<div class="t"><b>IOV</b>Fabio Turato 335 686 5715</div></div>
<div class="mail">fp.padova.rovigo@cisl.it</div></div>"""
HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="neve"></div><div class="luci"><svg viewBox="0 0 1080 70"><path d="M0 14 Q2 4 30 24 Q59 44 87 32 Q116 4 144 18 Q173 44 201 32 Q230 4 258 24 Q287 44 315 32 Q344 4 372 18 Q401 44 429 32 Q458 4 486 24 Q515 44 543 32 Q572 4 600 18 Q629 44 657 32 Q686 4 714 24 Q743 44 771 32 Q800 4 828 18 Q857 44 885 32 Q914 4 942 24 Q971 44 999 32 Q1028 4 1056 18 T1080 14" stroke="#0B2A1A" stroke-width="3" fill="none"/><rect x="25" y="18" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="30" cy="36" rx="10" ry="15" fill="#FF2E4D"/><ellipse cx="30" cy="36" rx="22" ry="26" fill="#FF2E4D" opacity=".22"/><rect x="82" y="26" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="87" cy="44" rx="10" ry="15" fill="#F3C54B"/><ellipse cx="87" cy="44" rx="22" ry="26" fill="#F3C54B" opacity=".22"/><rect x="139" y="12" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="144" cy="30" rx="10" ry="15" fill="#FFFFFF"/><ellipse cx="144" cy="30" rx="22" ry="26" fill="#FFFFFF" opacity=".22"/><rect x="196" y="26" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="201" cy="44" rx="10" ry="15" fill="#2EE07A"/><ellipse cx="201" cy="44" rx="22" ry="26" fill="#2EE07A" opacity=".22"/><rect x="253" y="18" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="258" cy="36" rx="10" ry="15" fill="#FF2E4D"/><ellipse cx="258" cy="36" rx="22" ry="26" fill="#FF2E4D" opacity=".22"/><rect x="310" y="26" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="315" cy="44" rx="10" ry="15" fill="#F3C54B"/><ellipse cx="315" cy="44" rx="22" ry="26" fill="#F3C54B" opacity=".22"/><rect x="367" y="12" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="372" cy="30" rx="10" ry="15" fill="#FFFFFF"/><ellipse cx="372" cy="30" rx="22" ry="26" fill="#FFFFFF" opacity=".22"/><rect x="424" y="26" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="429" cy="44" rx="10" ry="15" fill="#2EE07A"/><ellipse cx="429" cy="44" rx="22" ry="26" fill="#2EE07A" opacity=".22"/><rect x="481" y="18" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="486" cy="36" rx="10" ry="15" fill="#FF2E4D"/><ellipse cx="486" cy="36" rx="22" ry="26" fill="#FF2E4D" opacity=".22"/><rect x="538" y="26" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="543" cy="44" rx="10" ry="15" fill="#F3C54B"/><ellipse cx="543" cy="44" rx="22" ry="26" fill="#F3C54B" opacity=".22"/><rect x="595" y="12" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="600" cy="30" rx="10" ry="15" fill="#FFFFFF"/><ellipse cx="600" cy="30" rx="22" ry="26" fill="#FFFFFF" opacity=".22"/><rect x="652" y="26" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="657" cy="44" rx="10" ry="15" fill="#2EE07A"/><ellipse cx="657" cy="44" rx="22" ry="26" fill="#2EE07A" opacity=".22"/><rect x="709" y="18" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="714" cy="36" rx="10" ry="15" fill="#FF2E4D"/><ellipse cx="714" cy="36" rx="22" ry="26" fill="#FF2E4D" opacity=".22"/><rect x="766" y="26" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="771" cy="44" rx="10" ry="15" fill="#F3C54B"/><ellipse cx="771" cy="44" rx="22" ry="26" fill="#F3C54B" opacity=".22"/><rect x="823" y="12" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="828" cy="30" rx="10" ry="15" fill="#FFFFFF"/><ellipse cx="828" cy="30" rx="22" ry="26" fill="#FFFFFF" opacity=".22"/><rect x="880" y="26" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="885" cy="44" rx="10" ry="15" fill="#2EE07A"/><ellipse cx="885" cy="44" rx="22" ry="26" fill="#2EE07A" opacity=".22"/><rect x="937" y="18" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="942" cy="36" rx="10" ry="15" fill="#FF2E4D"/><ellipse cx="942" cy="36" rx="22" ry="26" fill="#FF2E4D" opacity=".22"/><rect x="994" y="26" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="999" cy="44" rx="10" ry="15" fill="#F3C54B"/><ellipse cx="999" cy="44" rx="22" ry="26" fill="#F3C54B" opacity=".22"/><rect x="1051" y="12" width="10" height="9" rx="2" fill="#1B3A2A"/><ellipse cx="1056" cy="30" rx="10" ry="15" fill="#FFFFFF"/><ellipse cx="1056" cy="30" rx="22" ry="26" fill="#FFFFFF" opacity=".22"/></svg></div><div class="fiocco" style="right:-60px;top:calc(var(--H) * .40);width:380px;transform:rotate(12deg)"><svg viewBox="-50 -50 100 100"><g stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none"><g transform="rotate(0)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(60)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(120)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(180)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(240)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(300)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g></g></svg></div><div class="fiocco" style="left:-70px;bottom:260px;width:300px"><svg viewBox="-50 -50 100 100"><g stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none"><g transform="rotate(0)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(60)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(120)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(180)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(240)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(300)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g></g></svg></div><div class="fiocco" style="left:420px;top:calc(var(--H) * .30);width:110px;opacity:.22"><svg viewBox="-50 -50 100 100"><g stroke="#fff" stroke-width="5" stroke-linecap="round" fill="none"><g transform="rotate(0)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(60)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(120)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(180)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(240)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g><g transform="rotate(300)"><path d="M0 0V-46M0 -30l-10 -10M0 -30l10 -10M0 -16l-8 -8M0 -16l8 -8"/></g></g></svg></div>
<div class="top"><div class="logo"><img src="asset/logo.png"></div><div class="tag">FINE ANNO ✦</div></div>
<div class="foto" style="background-image:url(asset/img1.jpg);background-position:center 20.5%"><div class="nastro"></div><svg class="fiocco2" viewBox="0 0 120 80"><path d="M60 40 C30 0 0 10 8 34 C14 54 40 52 60 40Z" fill="#D6042B" stroke="#8E0018" stroke-width="3"/><path d="M60 40 C90 0 120 10 112 34 C106 54 80 52 60 40Z" fill="#D6042B" stroke="#8E0018" stroke-width="3"/><path d="M56 44 L40 78 L52 74 L60 80 Z M64 44 L80 78 L68 74 L60 80 Z" fill="#B00020"/><circle cx="60" cy="40" r="11" fill="#F3C54B" stroke="#B8862B" stroke-width="3"/></svg><div class="bollo"><b>−1 min</b>= premio<br>bloccato</div></div>
<div class="kick">Conguaglio produttività</div><h1>Controlla il <span>cartellino</span></h1>
<div class="corpo">
<div class="riga r"><div class="n">!</div><div>Un debito orario anche di <b>un solo minuto</b> blocca il pagamento del <b>conguaglio della produttività</b></div></div>
<div class="riga"><div class="n">1</div><div>Saldo ore<small>deve essere a zero o in positivo</small></div><div class="ok">✓</div></div>
<div class="riga"><div class="n">2</div><div>Timbrature<small>cerca quelle mancanti, doppie o con l'orario sbagliato</small></div><div class="ok">✓</div></div>
<div class="riga"><div class="n">3</div><div>Giustificativi<small>ferie, permessi, formazione, recuperi: tutti inseriti</small></div><div class="ok">✓</div></div>
<div class="riga v"><div class="n">→</div><div>Qualcosa non torna? <b>Chiedi subito la correzione</b> al tuo coordinatore, <b>prima del 31 dicembre</b></div></div>
</div><div class="cumulo"></div>{FOOT}</body></html>"""
FORMATI = {'feed': dict(H=1350, F=132, T='60px', G='10px', R='21px', S='21px'),
           'storia': dict(H=1920, F=455, T='92px', G='18px', R='29px', S='26px')}
fn = os.path.join(QUI, 'volantino.html'); open(fn, 'w').write(HTML)
lavori = []
for nome, v in FORMATI.items():
    css = ':root{' + ';'.join(f'--{k}:{x}{"px" if k in "HF" else ""}' for k, x in v.items()) + '}'
    lavori.append(dict(url='file://' + fn, h=v['H'], css=css, out=os.path.join(OUT, f'volantino_{nome}.jpg')))
JS = """const {chromium}=require('playwright');(async()=>{const L=JSON.parse(process.argv[1]);const b=await chromium.launch();
for(const j of L){const p=await b.newPage({viewport:{width:1080,height:j.h}});await p.goto(j.url);await p.addStyleTag({content:j.css});
await p.waitForTimeout(1500);const o=await p.evaluate(()=>{const c=document.querySelector('.corpo');return c.scrollHeight-c.clientHeight});
await p.screenshot({path:j.out,type:'jpeg',quality:92});console.log(j.out,o>0?'ECCEDE '+o:'');await p.close()}await b.close()})()"""
subprocess.run(['node', '-e', JS, json.dumps(lavori)], check=True)
