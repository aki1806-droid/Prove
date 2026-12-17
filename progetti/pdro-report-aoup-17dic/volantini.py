"""Due volantini AOUP dal report dell'incontro sindacale del 17/12/2026, 4:5 1080x1350, colori CISL.
    python3 volantini.py  ->  out/v1.jpg (report, 7 punti) e out/v2.jpg (welfare: 77.000 euro non usati)
Immagini: quelle già generate per il video (img/), nessuna spesa nuova. Contatti solo AOUP."""
import os, json, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(QUI, 'out'); os.makedirs(OUT, exist_ok=True)
FONT = ("@import url('https://fonts.googleapis.com/css2?family=Anton&family=Inter:wght@500;600;700;800;900"
        "&family=Poppins:wght@600;700;800;900&display=block');")
BASE = """*{box-sizing:border-box;margin:0;padding:0}
:root{--v:#00633B;--vs:#003D24;--vc:#00A25A;--r:#D6042B;--rs:#8E0018;--g:#FFCC00;--n:#0E1A14}
body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:Inter,sans-serif}
.logo{background:#fff;border-radius:16px;padding:10px 16px;display:inline-block}.logo img{width:150px;display:block}
.cont{display:flex;align-items:center;justify-content:space-between;gap:18px;font:700 24px Inter}
.cont b{font:900 26px Poppins}.cont .m{background:var(--g);color:var(--n);font:900 26px Poppins;padding:10px 20px;border-radius:12px}
"""
LOGO = '<div class="logo"><img src="asset/logo.png"></div>'
CONT = ('<div class="cont"><div>Achille <b>391 127 1018</b><br>Giovanna Vullo <b>389 928 5301</b></div>'
        '<div class="m">cisl.fp@aopd.veneto.it</div></div>')
V = {}

# 1 · BOLLETTINO DAL TAVOLO: foto del tavolo in alto, titolo enorme, sette punti a schede con i numeri forti
PUNTI = [('−40', 'infermieri sulla carta', 'Criteri degli organici da aggiornare', 'r'),
         ('120', 'posti dal concorso Azienda Zero', 'Chiesto il tempo determinato subito', 'v'),
         ('GEN', 'pediatria: non prima di fine gennaio', 'Prima un incontro con il personale', 'v'),
         ('SPDC', 'rischio da riconoscere', 'Azienda: stime in corso', 'r'),
         ('12 h', 'ISTAR 3', 'Volontarietà libera e consapevole', 'r'),
         ('147', 'corsi di formazione 2027', 'Ore riconosciute a tutti', 'v')]
schede = ''.join(f'<div class="s {c}"><div class="n">{n}</div><div class="t"><b>{t}</b>{d}</div></div>' for n, t, d, c in PUNTI)
V[1] = """<style>
body{background:var(--vs);color:#fff}
.foto{position:absolute;left:0;right:0;top:0;height:560px;background:url(img/i8.png) center 45%/cover}
.foto::after{content:'';position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,40,24,.25),rgba(0,61,36,1) 96%)}
.top{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center}
.data{background:var(--r);font:900 26px Poppins;padding:10px 20px;border-radius:10px;letter-spacing:.5px}
.eti{position:absolute;left:56px;top:300px;background:var(--g);color:var(--n);font:900 26px Poppins;padding:6px 16px;border-radius:8px}
.titolo{position:absolute;left:56px;right:40px;top:350px;font:400 112px/.92 Anton;text-transform:uppercase}
.titolo span{color:var(--g)}
.griglia{position:absolute;left:56px;right:56px;top:600px;display:grid;grid-template-columns:1fr 1fr;gap:14px}
.s{display:flex;align-items:center;gap:16px;background:#fff;color:var(--n);border-radius:18px;padding:14px 18px;min-height:112px}
.s .n{flex:0 0 120px;height:84px;border-radius:14px;display:grid;place-items:center;font:400 46px Anton;color:#fff;background:var(--v)}
.s.r .n{background:var(--r)}
.s .t{font:600 19px/1.25 Inter;color:#3b4a42}.s .t b{display:block;font:800 22px/1.15 Poppins;color:var(--n);margin-bottom:4px}
.wel{position:absolute;left:56px;right:56px;top:1018px;background:var(--g);color:var(--n);border-radius:18px;padding:14px 22px;
display:flex;align-items:center;gap:20px;font:700 23px/1.25 Inter}
.wel .n{font:400 64px Anton;color:var(--rs);white-space:nowrap}.wel b{font-weight:900}
.piede{position:absolute;left:56px;right:56px;bottom:40px;border-top:3px solid rgba(255,255,255,.25);padding-top:22px}
.piede h4{font:400 32px Anton;letter-spacing:1px;margin-bottom:12px;color:var(--g)}
</style><div class="foto"></div>
<div class="top">""" + LOGO + """<div class="data">REPORT · 17 DICEMBRE 2026</div></div>
<div class="eti">AZIENDA OSPEDALE-UNIVERSITÀ PADOVA</div>
<div class="titolo">Dal reparto<br><span>al tavolo.</span></div>
<div class="griglia">""" + schede + """</div>
<div class="wel"><div class="n">350 €</div><div><b>Voucher welfare attivo dal 15 dicembre.</b> L'anno scorso quasi 77.000 € inutilizzati: controlla la mail aziendale.</div></div>
<div class="piede"><h4>E DAL TAVOLO, DI NUOVO A VOI. CONTINUATE A SEGNALARCI TUTTO</h4>""" + CONT + "</div>"

# 2 · 77.000 EURO: manifesto d'allarme, cifra gigante su rosso, foto del telefono col voucher
V[2] = """<style>
body{background:var(--r);color:#fff}
.foto{position:absolute;right:56px;top:560px;width:300px;height:190px;border-radius:20px;border:6px solid #fff;background:url(img/i7.png) 62% center/cover;transform:rotate(3deg);box-shadow:0 14px 0 rgba(142,0,24,.6)}
.top{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center}
.eti{background:var(--n);color:var(--g);font:900 24px Poppins;padding:10px 18px;border-radius:10px}
.pre{position:absolute;left:56px;top:240px;font:800 42px/1.1 Poppins}
.cifra{position:absolute;left:46px;top:310px;font:400 260px/.9 Anton;letter-spacing:-2px;color:#fff;text-shadow:0 8px 0 var(--rs)}
.post{position:absolute;left:56px;top:570px;font:400 66px/1 Anton;text-transform:uppercase;color:var(--g);max-width:620px}
.box{position:absolute;left:56px;right:56px;top:780px;background:#fff;color:var(--n);border-radius:22px;padding:26px 30px;display:grid;grid-template-columns:auto 1fr;gap:12px 26px;align-items:center}
.box .n{font:400 92px/1 Anton;color:var(--r)}.box .n.v{color:var(--v)}
.box p{font:700 27px/1.25 Inter}.box p b{font-weight:900}
.cta{position:absolute;left:56px;right:56px;top:1080px;background:var(--n);color:#fff;border-radius:18px;padding:18px 26px;font:900 34px/1.15 Poppins;display:flex;gap:18px;align-items:center}
.cta i{font-style:normal;font-size:48px}
.piede{position:absolute;left:56px;right:56px;bottom:36px}
.piede .cont{color:#fff}
</style><div class="foto"></div>
<div class="top">""" + LOGO + """<div class="eti">WELFARE AOUP · 2026</div></div>
<div class="pre">L'anno scorso sono rimasti sul tavolo</div>
<div class="cifra">77.000 €</div>
<div class="post">di welfare mai usati.<br>Quest'anno no.</div>
<div class="box"><div class="n">106</div><p>colleghi del comparto <b>non hanno usato nemmeno un euro</b> del loro welfare.</p>
<div class="n v">350 €</div><p>è il tuo <b>nuovo voucher</b>, attivo <b>dal 15 dicembre</b>. Sono soldi tuoi.</p></div>
<div class="cta"><i>✉</i><span>Controlla la mail aziendale e attivalo adesso.</span></div>
<div class="piede">""" + CONT + "</div>"

lavori = []
for n, corpo in V.items():
    fn = os.path.join(QUI, f'volantino{n}.html')
    open(fn, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{FONT}{BASE}</style></head><body>{corpo}</body></html>')
    lavori.append(dict(url='file://' + fn, out=os.path.join(OUT, f'v{n}.jpg')))
JS = """const {chromium}=require('playwright');(async()=>{const L=JSON.parse(process.argv[1]);const b=await chromium.launch();
for(const j of L){const p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto(j.url);await p.waitForTimeout(1800);
const o=await p.evaluate(()=>[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&(r.bottom>1351||r.right>1081)&&!e.closest('.foto')}).length);
await p.screenshot({path:j.out,type:'jpeg',quality:92});console.log(j.out,o?'ESCE '+o:'');await p.close()}await b.close()})()"""
subprocess.run(['node', '-e', JS, json.dumps(lavori)], check=True)
