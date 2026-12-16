"""Volantino «Quel meno è un più» (AOUP, trattenuta sciopero), feed 4:5 e storia 9:16.
    python3 genera.py  ->  out/volantino_{feed,storia}.jpg
Stessa grafica «bold» dei volantini del concorso 792; immagini Higgsfield GPT Image 2.6 di questo progetto."""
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
.top{display:flex;justify-content:space-between;align-items:center;padding:40px 52px 0;position:relative}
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
.foot{flex:none;height:124px;background:var(--n);color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 52px;margin-top:30px;border-top:6px solid var(--c)}
.foot .a{font:800 22px/1.35 Inter}.foot .a b{color:#fff;font:900 25px Poppins}
.foot .m{text-align:right;font:700 19px/1.35 Inter;color:#BFE3CF}.foot .m b{color:#fff}
"""
FOOT = """<div class="foot"><div class="a">Dubbi? WhatsApp <b>Achille 391 127 1018</b><br>o <b>Giovanna Vullo 389 928 5301</b></div>
<div class="m">CISL FP Azienda Ospedale<br>Università di Padova<br><b>cisl.fp@aopd.veneto.it</b></div></div>"""
M = "\u2212"
HTML = f"""<!doctype html><html><head><meta charset="utf-8"><style>{CSS}</style></head><body><div class="fascia"></div><div class="deco m">−</div><div class="deco p">+</div>
<div class="top"><div class="logo"><img src="asset/logo.png"></div><div class="tag">BUSTA PAGA</div></div>
<div class="foto" style="background-image:url(asset/img1.jpg);background-position:center 21%"><div class="bollo"><b>+17,56 €</b>nell'esempio</div></div>
<div class="kick">Trattenuta per lo sciopero</div><h1>Quel <em class="meno" style="font-style:normal">meno</em> <span>è un più</span></h1>
<div class="corpo">
<div class="riga"><div class="n">1</div><div>In passato l'algoritmo ha trattenuto <b>un po' più del dovuto</b></div></div>
<div class="riga v"><div class="n">2</div><div>Questo mese <b>ti è stato restituito</b> quanto trattenuto ed è stata applicata <b>la trattenuta giusta</b></div></div>
<div class="ced"><h3><span>Esempio · voce SCIOPERO</span><span>tipo · importo</span></h3>
<div class="r p"><span>Rimborso</span><span>1,20</span><span>74,1534</span><span>{M}</span><span>88,98{M}</span><em>+88,98 €</em></div>
<div class="r m"><span>Trattenuta giusta</span><span>1,00</span><span>71,4223</span><span>{M}</span><span>71,42</span><em>{M}71,42 €</em></div>
<div class="tot"><span>Differenza a tuo favore</span><b>+17,56 €</b></div></div>
<div class="algebra"><div class="f">({M})×({M})=(+)</div><div>Nella riga del rimborso i meno sono <b>due</b>: nella colonna tipo e accanto all'importo. <b>Meno per meno fa più.</b></div></div>
</div>{FOOT}</body></html>"""
FORMATI = {'feed': dict(H=1350, F=240, T='70px', G='14px', R='24px', S='21px'),
           'storia': dict(H=1920, F=660, T='92px', G='24px', R='30px', S='26px')}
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
