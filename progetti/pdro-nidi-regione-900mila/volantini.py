"""Due volantini «Nidi aziendali, 900 mila euro», provinciale (AOUP, IOV, ULSS 6, ULSS 5), 4:5 1080x1350, colori CISL.
    python3 volantini.py  ->  out/v1.jpg (la notizia: 900.000 euro) e out/v2.jpg (la vertenza e cosa chiediamo)
Immagini: quelle già generate per il video (img/), nessuna spesa nuova. Contatti da metodo/REFERENTI-CISL-FP.md."""
import os, json, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(QUI, 'out'); os.makedirs(OUT, exist_ok=True)
FONT = ("@import url('https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght,SOFT@0,9..144,600..900,100;1,9..144,600..900,100"
        "&family=Unbounded:wght@600;800;900&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=block');")
BASE = """*{box-sizing:border-box;margin:0;padding:0}
:root{--v:#00633B;--vs:#00321F;--vc:#1FB673;--r:#D6042B;--rs:#7A0016;--g:#FFCC00;--n:#0E1A14}
body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:'Plus Jakarta Sans',sans-serif}
.fr{font-family:Fraunces,serif;font-variation-settings:'SOFT' 100,'opsz' 144}
.logo{background:rgba(255,255,255,.94);border-radius:28px;padding:12px 20px;display:inline-block;box-shadow:0 10px 30px rgba(0,0,0,.18)}
.logo img{width:150px;display:block}
.vetro{background:rgba(255,255,255,.13);border:1.5px solid rgba(255,255,255,.28);backdrop-filter:blur(14px);-webkit-backdrop-filter:blur(14px)}
.cont{display:flex;align-items:center;justify-content:space-between;gap:18px;font:600 23px/1.4 'Plus Jakarta Sans'}
.cont b{font:800 24px 'Plus Jakarta Sans'}
.cont .m{background:var(--g);color:var(--n);font:800 25px 'Plus Jakarta Sans';padding:14px 26px;border-radius:999px;box-shadow:0 8px 24px rgba(255,204,0,.35)}
.bolla{position:absolute;border-radius:50%;filter:blur(60px)}
"""
LOGO = '<div class="logo"><img src="asset/logo.png"></div>'
# contatti provinciali: tre colonne di vetro, poi la mail
CSS_CONT = """.rub{display:grid;grid-template-columns:1fr 1.25fr .95fr;gap:12px}
.rub>div{border-radius:24px;padding:12px 16px;font:500 16.5px/1.45 'Plus Jakarta Sans'}
.rub h5{display:inline-block;background:var(--g);color:var(--n);font:900 14px Unbounded;padding:5px 11px;border-radius:999px;margin:2px 0 4px}
.rub b{font-weight:800;white-space:nowrap}.rub .sp{height:6px}
.mail{margin-top:12px;display:flex;justify-content:space-between;align-items:center;font:600 19px 'Plus Jakarta Sans'}
.mail span{background:var(--g);color:var(--n);font:800 24px 'Plus Jakarta Sans';padding:10px 24px;border-radius:999px}"""
CONT = ('<div class="rub"><div class="vetro"><h5>AOUP</h5><br>Achille <b>391 127 1018</b><br>Giovanna Vullo <b>389 928 5301</b>'
        '<div class="sp"></div><h5>IOV</h5><br>Fabio Turato <b>335 686 5715</b></div>'
        '<div class="vetro"><h5>ULSS 6</h5><br>Fabio Turato <b>335 686 5715</b><br>Brenda Bergo <b>339 313 5967</b><br>'
        'Emiliano Bedon <b>346 743 0752</b><br>Alessandro Piovan <b>335 746 9671</b></div>'
        '<div class="vetro"><h5>ULSS 5</h5><br>Carlo Cogo <b>335 109 9506</b><div class="sp"></div>Contatta il tuo delegato di riferimento</div></div>'
        '<div class="mail">CISL FP Padova Rovigo · tutta la sanità<span>fp.padova.rovigo@cisl.it</span></div>')
V = {}

# 1 · LA NOTIZIA: l'abbraccio all'uscita dal nido a tutta pagina che si scioglie nel verde, cifra morbida enorme,
#     pillole dei territori, tre schede di vetro, il nido nuovo dentro una goccia
V[1] = """<style>""" + CSS_CONT + """
body{background:radial-gradient(120% 80% at 20% 100%,#00552F 0%,var(--vs) 60%,#001A10 100%);color:#fff}
.foto{position:absolute;inset:0 0 auto 0;height:720px;background:url(img/i6.png) 62% 30%/cover;
 -webkit-mask-image:linear-gradient(180deg,#000 40%,transparent 100%);mask-image:linear-gradient(180deg,#000 40%,transparent 100%)}
.velo{position:absolute;inset:0 0 auto 0;height:720px;background:linear-gradient(100deg,rgba(0,40,24,.85) 0%,rgba(0,60,35,.35) 55%,rgba(0,0,0,0) 80%)}
.b1{width:440px;height:440px;left:-140px;top:520px;background:rgba(31,182,115,.45)}
.b2{width:380px;height:380px;right:-100px;top:700px;background:rgba(255,204,0,.25)}
.top{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center}
.eti{font:800 20px Unbounded;padding:14px 24px;border-radius:999px}
.pre{position:absolute;left:56px;top:200px;font:italic 800 44px/1.1 Fraunces;font-variation-settings:'SOFT' 100;max-width:560px}
.pre span{color:var(--g)}
.cifra{position:absolute;left:44px;top:305px;font:900 172px/.9 Fraunces;font-variation-settings:'SOFT' 100,'opsz' 144;letter-spacing:-7px;
 background:linear-gradient(180deg,#fff 55%,#BFF0D6);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 14px 22px rgba(0,30,18,.5))}
.post{position:absolute;left:56px;top:500px;font:800 40px/1.12 'Plus Jakarta Sans';max-width:600px}
.post i{font:italic 900 46px Fraunces;font-variation-settings:'SOFT' 100;color:var(--g)}
.terr{position:absolute;left:56px;top:620px;display:flex;gap:10px;flex-wrap:wrap}
.terr span{background:var(--v);border:2px solid rgba(255,255,255,.5);font:800 19px Unbounded;padding:10px 18px;border-radius:999px}
.goccia{position:absolute;right:56px;top:560px;width:240px;height:220px;border-radius:58% 42% 50% 50%/50% 58% 42% 50%;
 background:url(img/i5.png) center/cover;border:6px solid rgba(255,255,255,.9);box-shadow:0 20px 50px rgba(0,0,0,.35)}
.griglia{position:absolute;left:56px;right:56px;top:850px;display:grid;grid-template-columns:1fr 1fr 1fr;gap:14px}
.s{border-radius:30px;padding:24px 22px;min-height:150px}
.s .n{font:900 36px/1 Unbounded;color:var(--g);margin-bottom:8px}
.s p{font:500 20px/1.35 'Plus Jakarta Sans';color:#D8F3E4}.s p b{color:#fff;font-weight:800}
.piede{position:absolute;left:56px;right:56px;bottom:34px}
</style><div class="foto"></div><div class="velo"></div><div class="bolla b1"></div><div class="bolla b2"></div>
<div class="top">""" + LOGO + """<div class="eti vetro">REGIONE VENETO · NIDI AZIENDALI</div></div>
<div class="pre">Per chi lavora <span>in sanità</span></div>
<div class="cifra">900.000€</div>
<div class="post">per le rette del nido.<br><i>Un grande risultato.</i></div>
<div class="terr"><span>AOUP</span><span>IOV</span><span>ULSS 6</span><span>ULSS 5</span></div>
<div class="goccia"></div>
<div class="griglia"><div class="s vetro"><div class="n">750.000 €</div><p>per il <b>triennio 2027-2029</b></p></div>
<div class="s vetro"><div class="n">+150.000 €</div><p>con la <b>prima variazione</b> di bilancio</p></div>
<div class="s vetro"><div class="n">+ NIDI</div><p>nuovi asili <b>nelle strutture sanitarie</b></p></div></div>
<div class="piede">""" + CONT + "</div>"

# 2 · LA VERTENZA E COSA CHIEDIAMO: rosso profondo con luci sfumate, la famiglia preoccupata in una forma organica che sfuma,
#     427 € che diventa 650 €, tre richieste numerate su vetro, la frase di Bedon
V[2] = """<style>""" + CSS_CONT + """
body{background:radial-gradient(110% 90% at 85% 10%,#FF2D55 0%,var(--r) 35%,#9E0020 75%,#5C0012 100%);color:#fff}
.b1{width:520px;height:520px;right:-160px;top:-120px;background:rgba(255,204,0,.32)}
.b2{width:500px;height:500px;left:-220px;top:620px;background:rgba(0,99,59,.6)}
.forma{position:absolute;right:-80px;top:140px;width:560px;height:520px;border-radius:58% 42% 48% 52%/52% 44% 56% 48%;
 background:url(img/i2.png) 62% center/cover;-webkit-mask-image:radial-gradient(closest-side,#000 60%,transparent 100%);mask-image:radial-gradient(closest-side,#000 60%,transparent 100%);opacity:.9}
.top{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center}
.eti{font:800 20px Unbounded;padding:14px 24px;border-radius:999px}
.pre{position:absolute;left:56px;top:186px;font:italic 800 38px/1.12 Fraunces;font-variation-settings:'SOFT' 100;white-space:nowrap}
.da{position:absolute;left:56px;top:298px;font:800 62px/1 'Plus Jakarta Sans';color:#FFD3DB;text-decoration:line-through;text-decoration-thickness:6px;text-decoration-color:var(--g)}
.cifra{position:absolute;left:44px;top:370px;font:900 200px/.9 Fraunces;font-variation-settings:'SOFT' 100,'opsz' 144;letter-spacing:-7px;
 background:linear-gradient(180deg,#fff 55%,#FFC2CE);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 14px 22px rgba(90,0,18,.45))}
.post{position:absolute;left:56px;top:560px;font:800 34px/1.15 'Plus Jakarta Sans'}
.post span{background:var(--g);color:var(--n);padding:4px 16px;border-radius:999px;margin-left:8px;font:900 30px Unbounded}
.chi{position:absolute;left:56px;right:56px;top:650px;font:700 22px Unbounded;letter-spacing:.5px;color:var(--g)}
.rich{position:absolute;left:56px;right:56px;top:690px;display:grid;gap:10px}
.r1{display:flex;align-items:center;gap:18px;border-radius:999px;padding:8px 26px 8px 8px;font:600 23px/1.25 'Plus Jakarta Sans'}
.r1 i{font-style:normal;flex:0 0 60px;height:60px;border-radius:50%;display:grid;place-items:center;background:#fff;color:var(--r);font:900 28px Unbounded}
.r1 b{font-weight:800}
.cit{position:absolute;left:56px;right:56px;top:972px;font:italic 800 34px/1.15 Fraunces;font-variation-settings:'SOFT' 100}
.cit small{display:block;font:600 17px 'Plus Jakarta Sans';font-style:normal;color:#FFD3DB;margin-top:6px}
.piede{position:absolute;left:56px;right:56px;bottom:34px}
</style><div class="bolla b1"></div><div class="bolla b2"></div><div class="forma"></div>
<div class="top">""" + LOGO + """<div class="eti vetro">NIDI AZIENDALI · LA VERTENZA</div></div>
<div class="pre">Camposampiero e Cittadella,<br>la retta mensile</div>
<div class="da">427 €</div>
<div class="cifra">650€</div>
<div class="post">per oltre 40 famiglie<span>+52%</span></div>
<div class="chi">ORA CHIEDIAMO</div>
<div class="rich"><div class="r1 vetro"><i>1</i><span><b>Voucher già sulle rette di gennaio 2027</b></span></div>
<div class="r1 vetro"><i>2</i><span><b>Nuovi nidi</b> a Piove di Sacco e a Schiavonia</span></div>
<div class="r1 vetro"><i>3</i><span><b>Tavoli con tutte le aziende</b>: AOUP, IOV, ULSS 6, ULSS 5</span></div></div>
<div class="cit">«Le famiglie hanno bisogno di certezze.»<small>Emiliano Bedon, CISL FP Padova Rovigo</small></div>
<div class="piede">""" + CONT + "</div>"

lavori = []
for n, corpo in V.items():
    fn = os.path.join(QUI, f'volantino{n}.html')
    open(fn, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{FONT}{BASE}</style></head><body>{corpo}</body></html>')
    lavori.append(dict(url='file://' + fn, out=os.path.join(OUT, f'v{n}.jpg')))
JS = """const {chromium}=require('playwright');(async()=>{const L=JSON.parse(process.argv[1]);const b=await chromium.launch();
for(const j of L){const p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto(j.url);await p.waitForTimeout(3000);
const o=await p.evaluate(()=>[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.bottom>1351||r.right>1081)&&!e.closest('.foto,.bolla,.forma')}).length);
await p.screenshot({path:j.out,type:'jpeg',quality:92});console.log(j.out,o?'ESCE '+o:'');await p.close()}await b.close()})()"""
subprocess.run(['node', '-e', JS, json.dumps(lavori)], check=True)
