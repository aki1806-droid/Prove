"""Due volantini AOUP dal report dell'incontro sindacale del 17/12/2026, 4:5 1080x1350, colori CISL.
    python3 volantini.py  ->  out/v1.jpg (report, 7 punti) e out/v2.jpg (welfare: 77.000 euro non usati)
Immagini: quelle già generate per il video (img/), nessuna spesa nuova. Contatti solo AOUP."""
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
CONT = ('<div class="cont"><div>Achille <b>391 127 1018</b><br>Giovanna Vullo <b>389 928 5301</b></div>'
        '<div class="m">cisl.fp@aopd.veneto.it</div></div>')
V = {}

# 1 · DAL REPARTO AL TAVOLO: foto del tavolo a tutta pagina che si scioglie nel verde, titolo morbido,
#     schede di vetro con i numeri in pastiglie tonde, una seconda foto (il reparto) dentro una goccia
PUNTI = [('−40', 'infermieri sulla carta', 'Criteri degli organici da aggiornare', 'r'),
         ('120', 'posti da Azienda Zero', 'Chiesto il tempo determinato subito', 'v'),
         ('GEN', 'pediatria, non prima di fine gennaio', 'Prima un incontro con il personale', 'v'),
         ('SPDC', 'rischio da riconoscere', 'Azienda: stime in corso', 'r'),
         ('12h', 'ISTAR 3', 'Volontarietà libera e consapevole', 'r'),
         ('147', 'corsi di formazione 2027', 'Ore riconosciute a tutti', 'v')]
schede = ''.join(f'<div class="s vetro {c}"><div class="n">{n}</div><div class="t"><b>{t}</b>{d}</div></div>' for n, t, d, c in PUNTI)
V[1] = """<style>
body{background:radial-gradient(120% 80% at 20% 100%,#00552F 0%,var(--vs) 60%,#001A10 100%);color:#fff}
.foto{position:absolute;inset:0 0 auto 0;height:760px;background:url(img/i8.png) center 40%/cover;
 -webkit-mask-image:linear-gradient(180deg,#000 35%,transparent 100%);mask-image:linear-gradient(180deg,#000 35%,transparent 100%);filter:saturate(1.1)}
.velo{position:absolute;inset:0 0 auto 0;height:760px;background:linear-gradient(160deg,rgba(0,50,31,.15),rgba(0,99,59,.55) 70%)}
.b1{width:420px;height:420px;left:-120px;top:420px;background:rgba(31,182,115,.45)}
.b2{width:360px;height:360px;right:-80px;top:860px;background:rgba(255,204,0,.22)}
.top{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center}
.data{font:800 22px Unbounded;padding:14px 24px;border-radius:999px;letter-spacing:.5px}
.goccia{position:absolute;right:60px;top:330px;width:250px;height:250px;border-radius:62% 38% 55% 45%/48% 60% 40% 52%;
 background:url(img/i1.png) center/cover;border:6px solid rgba(255,255,255,.9);box-shadow:0 20px 50px rgba(0,0,0,.35)}
.eti{position:absolute;left:56px;top:330px;font:700 22px 'Plus Jakarta Sans';letter-spacing:3px;text-transform:uppercase;color:#D8F3E4}
.titolo{position:absolute;left:50px;top:362px;font:900 118px/.9 Fraunces;font-variation-settings:'SOFT' 100,'opsz' 144;letter-spacing:-2px}
.titolo i{font-style:italic;color:var(--g);font-weight:800}
.griglia{position:absolute;left:56px;right:56px;top:618px;display:grid;grid-template-columns:1fr 1fr;gap:14px}
.s{display:flex;align-items:center;gap:16px;border-radius:30px;padding:12px 16px;min-height:104px}
.s .n{flex:0 0 88px;height:88px;border-radius:50%;display:grid;place-items:center;font:900 26px Unbounded;color:#fff;
 background:radial-gradient(circle at 30% 25%,#2fd389,var(--v) 70%);box-shadow:0 8px 20px rgba(0,0,0,.25)}
.s.r .n{background:radial-gradient(circle at 30% 25%,#ff5a76,var(--r) 70%)}
.s .t{font:500 18px/1.3 'Plus Jakarta Sans';color:#CFE9DB}.s .t b{display:block;font:800 21px/1.2 'Plus Jakarta Sans';color:#fff;margin-bottom:4px}
.wel{position:absolute;left:56px;right:56px;top:1036px;border-radius:999px;padding:12px 30px 12px 12px;display:flex;align-items:center;gap:22px;
 background:linear-gradient(90deg,#FFD84D,#FFB800);color:var(--n);font:600 21px/1.3 'Plus Jakarta Sans';box-shadow:0 14px 40px rgba(255,190,0,.28)}
.wel .n{flex:0 0 auto;background:var(--n);color:var(--g);border-radius:999px;padding:16px 24px;font:900 34px Unbounded}.wel b{font-weight:800}
.piede{position:absolute;left:56px;right:56px;bottom:40px}
.piede h4{font:italic 800 34px Fraunces;font-variation-settings:'SOFT' 100;margin-bottom:14px;color:#fff}.piede h4 span{color:var(--g)}
</style><div class="foto"></div><div class="velo"></div><div class="bolla b1"></div><div class="bolla b2"></div>
<div class="top">""" + LOGO + """<div class="data vetro">REPORT · 17.12.2026</div></div>
<div class="goccia"></div>
<div class="eti">Azienda Ospedale-Università Padova</div>
<div class="titolo">Dal reparto<br><i>al tavolo.</i></div>
<div class="griglia">""" + schede + """</div>
<div class="wel"><div class="n">350 €</div><div><b>Voucher welfare attivo dal 15 dicembre.</b> L'anno scorso quasi 77.000 € non usati: controlla la mail aziendale.</div></div>
<div class="piede"><h4>E dal tavolo, <span>di nuovo a voi.</span></h4>""" + CONT + "</div>"

# 2 · 77.000 €: rosso profondo con luci sfumate, foto del voucher dentro una grande forma organica che sfuma,
#     cifra morbida enorme con riflesso, schede di vetro
V[2] = """<style>
body{background:radial-gradient(110% 90% at 85% 10%,#FF2D55 0%,var(--r) 35%,#9E0020 75%,#5C0012 100%);color:#fff}
.b1{width:520px;height:520px;right:-160px;top:-120px;background:rgba(255,204,0,.35)}
.b2{width:480px;height:480px;left:-200px;bottom:120px;background:rgba(0,99,59,.55)}
.forma{position:absolute;right:-70px;top:470px;width:540px;height:500px;border-radius:58% 42% 48% 52%/52% 44% 56% 48%;
 background:url(img/i7.png) 58% center/cover;-webkit-mask-image:radial-gradient(closest-side,#000 62%,transparent 100%);mask-image:radial-gradient(closest-side,#000 62%,transparent 100%);opacity:.92}
.top{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center}
.eti{font:800 20px Unbounded;padding:14px 24px;border-radius:999px;letter-spacing:.5px}
.pre{position:absolute;left:56px;top:230px;font:italic 800 46px/1.1 Fraunces;font-variation-settings:'SOFT' 100;max-width:600px}
.cifra{position:absolute;left:44px;top:330px;font:900 236px/.9 Fraunces;font-variation-settings:'SOFT' 100,'opsz' 144;letter-spacing:-8px;
 background:linear-gradient(180deg,#fff 55%,#FFC2CE);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 14px 22px rgba(90,0,18,.45))}
.post{position:absolute;left:56px;top:570px;font:800 44px/1.12 'Plus Jakarta Sans';max-width:560px}
.post i{font:italic 900 52px Fraunces;font-variation-settings:'SOFT' 100;color:var(--g)}
.box{position:absolute;left:56px;right:56px;top:800px;display:grid;grid-template-columns:1fr 1fr;gap:16px}
.c{border-radius:34px;padding:24px 26px}
.c .n{font:900 64px/1 Unbounded;margin-bottom:10px}.c.g .n{color:var(--g)}
.c p{font:500 22px/1.35 'Plus Jakarta Sans';color:#FFE3E8}.c p b{color:#fff;font-weight:800}
.cta{position:absolute;left:56px;right:56px;top:1050px;background:#fff;color:var(--rs);border-radius:999px;padding:14px 16px 14px 14px;
 font:800 29px 'Plus Jakarta Sans';display:flex;gap:20px;align-items:center;box-shadow:0 16px 40px rgba(80,0,15,.35)}
.cta i{font-style:normal;width:64px;height:64px;border-radius:50%;display:grid;place-items:center;background:var(--r);color:#fff;font-size:30px}
.piede{position:absolute;left:56px;right:56px;bottom:36px}
</style><div class="bolla b1"></div><div class="bolla b2"></div><div class="forma"></div>
<div class="top">""" + LOGO + """<div class="eti vetro">WELFARE AOUP · 2026</div></div>
<div class="pre">L'anno scorso sono rimasti sul tavolo</div>
<div class="cifra">77.000€</div>
<div class="post">di welfare mai usati.<br><i>Quest'anno no.</i></div>
<div class="box"><div class="c vetro"><div class="n">106</div><p>colleghi del comparto <b>non hanno usato nemmeno un euro</b>.</p></div>
<div class="c vetro g"><div class="n">350 €</div><p>il tuo <b>nuovo voucher</b>, attivo <b>dal 15 dicembre</b>. Sono soldi tuoi.</p></div></div>
<div class="cta"><i>✉</i><span>Controlla la mail aziendale e attivalo adesso</span></div>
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
