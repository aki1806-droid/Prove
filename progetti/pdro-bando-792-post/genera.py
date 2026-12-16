"""Quattro volantini «bold» per il concorso 792 infermieri (provinciale), feed 4:5 e storia 9:16.
    python3 genera.py  ->  out/post{1..4}_{feed,storia}.jpg
Immagini: quelle del tutorial (Higgsfield GPT Image 2.6, già pagate). Grafica in HTML, resa con Playwright (node)."""
import os
QUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(QUI, 'out'); os.makedirs(OUT, exist_ok=True)

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@600;700;800;900&family=Inter:wght@500;600;700;800&display=block');
*{box-sizing:border-box;margin:0;padding:0}
:root{--g:#06381F;--y:#FFD60A;--l:#9BE15D;--w:#fff;--r:#D7263D}
body{width:1080px;height:var(--H);background:var(--y);font-family:Inter,sans-serif;color:var(--g);overflow:hidden;display:flex;flex-direction:column;position:relative}
.stripes{position:absolute;right:-140px;top:-140px;width:600px;height:600px;background:repeating-linear-gradient(-45deg,var(--g) 0 18px,transparent 18px 44px);opacity:.09;border-radius:50%}
.top{display:flex;justify-content:space-between;align-items:center;padding:40px 52px 0;position:relative}
.logo{background:#fff;padding:12px 18px;border:5px solid var(--g);border-radius:18px;box-shadow:8px 8px 0 var(--g)}.logo img{width:150px;display:block}
.tag{background:var(--g);color:var(--y);font:900 26px Poppins;padding:12px 24px;border-radius:50px;transform:rotate(3deg);box-shadow:7px 7px 0 #c9a600}
.foto{margin:30px 52px 0;height:var(--F);border:6px solid var(--g);border-radius:24px;box-shadow:12px 12px 0 var(--g);background-size:cover;background-position:center;position:relative;flex:none}
.foto .bollo{position:absolute;right:-18px;bottom:-30px;background:var(--l);border:6px solid var(--g);border-radius:50%;width:170px;height:170px;display:flex;flex-direction:column;align-items:center;justify-content:center;font:900 22px/1.05 Poppins;text-align:center;transform:rotate(-10deg);box-shadow:7px 7px 0 var(--g)}
.foto .bollo b{font-size:40px}
.kick{margin:34px 52px 0;align-self:flex-start;font:800 24px Poppins;letter-spacing:2px;background:var(--g);color:var(--y);padding:7px 16px;transform:rotate(-1.5deg);text-transform:uppercase}
h1{margin:14px 52px 0;font:900 var(--T)/1.1 Poppins;letter-spacing:-2px;text-transform:uppercase}
h1 span{background:var(--g);color:#fff;padding:0 12px;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.corpo{margin:26px 52px 0;flex:1;display:flex;flex-direction:column;gap:var(--G);min-height:0}
.riga{display:flex;align-items:center;gap:18px;background:#fff;border:5px solid var(--g);border-radius:18px;padding:14px 20px;box-shadow:7px 7px 0 var(--g);font:700 var(--R)/1.15 Inter}
.riga .n{flex:none;width:54px;height:54px;border-radius:50%;background:var(--g);color:var(--y);display:flex;align-items:center;justify-content:center;font:900 28px Poppins}
.riga.v .n{background:var(--l);color:var(--g)}
.riga b{font-weight:800}
.due{display:grid;grid-template-columns:1fr 1fr;gap:22px}
.data{background:#fff;border:5px solid var(--g);border-radius:18px;padding:14px 20px;box-shadow:7px 7px 0 var(--g)}
.data.s{background:var(--g);color:#fff}
.data small{display:block;font:800 17px Poppins;letter-spacing:2px;text-transform:uppercase;opacity:.85}
.data strong{display:block;font:900 38px/1.05 Poppins;margin-top:4px}
.avviso{background:var(--r);color:#fff;border:5px solid var(--g);border-radius:18px;padding:14px 20px;box-shadow:7px 7px 0 var(--g);font:800 25px/1.2 Inter}
.liste{display:grid;grid-template-columns:1fr 70px 1fr;align-items:center}
.lista{background:#fff;border:5px solid var(--g);border-radius:18px;box-shadow:7px 7px 0 var(--g);overflow:hidden}
.lista h3{background:var(--g);color:var(--y);font:900 21px Poppins;padding:10px 16px;letter-spacing:1px}
.lista.b h3{background:#1B3A8C;color:#fff}
.lista ul{list-style:none;padding:8px 14px 10px;font:700 var(--L)/1.5 Inter}
.quattro{display:grid;grid-template-columns:1fr 1fr;gap:var(--G)}
.quattro .riga{padding:12px 16px}
.lista li.hl{background:var(--y);border-radius:8px;padding:0 8px;margin:0 -8px}
.freccia{font:900 60px Poppins;text-align:center}
.corso{display:flex;gap:20px;align-items:center;background:var(--g);color:#fff;border-radius:20px;padding:16px 20px;box-shadow:7px 7px 0 #c9a600}
.corso .t{flex:1}.corso .k{font:800 16px Poppins;letter-spacing:2px;color:var(--l);text-transform:uppercase}
.corso h4{font:900 30px/1.05 Poppins;margin-top:4px}.corso h4 em{font-style:normal;color:var(--y)}
.corso p{font:600 18px/1.3 Inter;color:#cfe6d8;margin-top:6px}
.qr{background:#fff;border-radius:14px;padding:8px;text-align:center;font:800 13px Poppins;color:var(--g)}.qr img{width:var(--Q);display:block}
.play{position:absolute;left:50%;top:50%;width:150px;height:150px;margin:-75px 0 0 -75px;border-radius:50%;background:var(--y);border:6px solid var(--g);box-shadow:8px 8px 0 var(--g)}
.play:after{content:'';position:absolute;left:56px;top:38px;border-left:52px solid var(--g);border-top:32px solid transparent;border-bottom:32px solid transparent}
.cta{align-self:flex-start;background:var(--g);color:var(--y);font:900 30px Poppins;padding:16px 26px;border-radius:16px;box-shadow:7px 7px 0 #c9a600;transform:rotate(-1deg)}
.foot{flex:none;height:118px;background:var(--g);color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 52px;margin-top:30px}
.foot .a{font:800 22px/1.35 Inter}.foot .a b{color:var(--y);font:900 25px Poppins}
.foot .m{text-align:right;font:700 19px/1.35 Inter;color:#cfe6d8}.foot .m b{color:#fff}
"""
FOOT = """<div class="foot"><div class="a">WhatsApp <b>Achille 391 127 1018</b><br>o <b>Giovanna Vullo 389 928 5301</b></div>
<div class="m">Delegati in AOUP, ULSS 6, IOV e ULSS 5<br><b>fp.padova.rovigo@cisl.it</b></div></div>"""

def pagina(foto, tag, kick, titolo, corpo, bollo=''):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="stripes"></div>
<div class="top"><div class="logo"><img src="asset/logo.png"></div><div class="tag">{tag}</div></div>
<div class="foto" style="background-image:url(asset/{foto})">{bollo}</div>
<div class="kick">{kick}</div><h1>{titolo}</h1><div class="corpo">{corpo}</div>{FOOT}</body></html>"""

POST = {
 1: lambda: pagina('img1.jpg', 'CONCORSO 792', 'Video tutorial', 'La domanda <span>passo dopo passo</span>',
    """<div class="riga"><div class="n">6</div><div>tappe: <b>cerca, accedi, compila, allega, paga, invia</b></div></div>
<div class="riga"><div class="n">26</div><div>schede spiegate <b>con le schermate vere</b> del portale</div></div>
<div class="riga v"><div class="n">✓</div><div>Dalla ricerca del concorso <b>fino alla ricevuta</b></div></div>
<div class="cta">▶ Guarda il video su YouTube: link nei commenti</div>""",
    '<div class="play"></div><div class="bollo"><b>13</b>minuti</div>'),
 2: lambda: pagina('img4.jpg', 'CONCORSO 792', 'Prima di partire', 'Segna le date, <span>prepara 4 cose</span>',
    """<div class="due"><div class="data"><small>Domande dal</small><strong>16 dicembre 2026</strong></div>
<div class="data s"><small>Scadenza</small><strong>14 gennaio 2027 · ore 18:00</strong></div></div>
<div class="quattro"><div class="riga"><div class="n">1</div><div><b>SPID</b> o carta d'identità elettronica</div></div>
<div class="riga"><div class="n">2</div><div>Laurea: <b>ateneo, data e voto</b></div></div>
<div class="riga"><div class="n">3</div><div>Ordine: <b>numero e data d'iscrizione</b></div></div>
<div class="riga"><div class="n">4</div><div>Lavoro: <b>periodi con le date precise</b></div></div></div>
<div class="avviso">Contributo 15 € ad Azienda Zero. Non aspettare l'ultimo giorno: alle 18:00 il sistema chiude.</div>""",
    '<div class="bollo"><b>15 €</b>contributo</div>'),
 3: lambda: pagina('img2.jpg', 'CONCORSO 792', 'Scheda 5 · la scelta più importante', "Prima e seconda <span>scelta dell'azienda</span>",
    """<div class="riga"><div class="n">1</div><div>Scegli <b>una sola azienda</b>: puoi andare in <b>qualunque sua sede</b></div></div>
<div class="liste"><div class="lista"><h3>SE SCEGLI…</h3><ul><li>ULSS 3, 4, 5, 7, 8, 9</li><li class="hl">AOU Padova</li><li>IOV</li></ul></div>
<div class="freccia">→</div><div class="lista b"><h3>…SERVE ANCHE TRA</h3><ul><li>ULSS 1 Dolomiti</li><li>ULSS 2 Marca Trev.</li><li class="hl">ULSS 6 Euganea</li><li>AOU Verona</li></ul></div></div>
<div class="riga v"><div class="n">!</div><div>La seconda opzione <b>non è una seconda domanda</b>: conta solo se i posti vanno in mobilità</div></div>
<div class="avviso">Dopo la scadenza la scelta non si cambia più.</div>""",
    '<div class="bollo"><b>1</b>azienda sola</div>'),
 4: lambda: pagina('img7.jpg', 'CONCORSO 792', 'Ultimo controllo', 'Inviata <span>davvero?</span>',
    """<div class="riga v"><div class="n">✓</div><div>Stato: <b>«Candidatura inviata»</b>, con la data</div></div>
<div class="riga v"><div class="n">✓</div><div>Salvati <b>e-mail, PDF di riepilogo e codice personale</b></div></div>
<div class="avviso">«La domanda non è stata inviata» = sei ancora in bozza, anche se hai pagato.</div>
<div class="corso"><div class="t"><div class="k">E adesso si studia</div><h4>Corso online CISL FP: <em>gratis per gli iscritti</em></h4>
<p>24 moduli · 195 lezioni · 430 simulazioni · 12.900 domande spiegate</p></div><div class="qr"><img src="asset/qr-corso.png">Chiedi l'accesso</div></div>""",
    '<div class="bollo"><b>OK</b>inviata</div>'),
}
FORMATI = {'feed': dict(H=1350, F=250, T='66px', G='14px', Q='130px', R='26px', L='21px'), 'storia': dict(H=1920, F=600, T='84px', G='26px', Q='190px', R='32px', L='26px')}

import json, subprocess
lavori = []
for n, f in POST.items():
    fn = os.path.join(QUI, f'post{n}.html'); open(fn, 'w').write(f())
    for nome, v in FORMATI.items():
        css = ':root{' + ';'.join(f'--{k}:{x}{"px" if k in "HF" else ""}' for k, x in v.items()) + '}'
        lavori.append(dict(url='file://' + fn, h=v['H'], css=css, out=os.path.join(OUT, f'post{n}_{nome}.jpg')))
JS = """const {chromium}=require('playwright');(async()=>{const L=JSON.parse(process.argv[1]);const b=await chromium.launch();
for(const j of L){const p=await b.newPage({viewport:{width:1080,height:j.h}});await p.goto(j.url);await p.addStyleTag({content:j.css});
await p.waitForTimeout(1500);const o=await p.evaluate(()=>{const c=document.querySelector('.corpo');return c.scrollHeight-c.clientHeight});
await p.screenshot({path:j.out,type:'jpeg',quality:92});console.log(j.out,o>0?'ECCEDE '+o:'');await p.close()}await b.close()})()"""
subprocess.run(['node', '-e', JS, json.dumps(lavori)], check=True)
