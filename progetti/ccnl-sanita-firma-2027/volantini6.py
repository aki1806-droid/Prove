"""Sei volantini «CCNL Sanità 2025-2027: firma definitiva» (PROVINCIALE), 4:5 1080x1350, sei stili diversi, colori CISL.
    python3 volantini6.py  ->  out/v1..v6.jpg (e controllo che niente esca dal foglio)
Immagini: quelle già generate per il reel (img/), nessuna spesa nuova. Niente Tarantelli (Achille, 16/12).
1 Manifesto tipografico · 2 Calendario da strappo · 3 Busta paga · 4 Firma a mano · 5 Linea del tempo · 6 Ultim'ora"""
import os, json, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(QUI, 'out'); os.makedirs(OUT, exist_ok=True)

FONT = ("@import url('https://fonts.googleapis.com/css2?family=Anton&family=Archivo+Black&family=Bebas+Neue"
        "&family=Caveat:wght@700&family=DM+Serif+Display&family=Inter:wght@500;600;700;800;900"
        "&family=Oswald:wght@500;700&family=Poppins:wght@600;700;800;900&display=block');")
BASE = """*{box-sizing:border-box;margin:0;padding:0}
:root{--v:#00633B;--vs:#003D24;--vc:#00A25A;--r:#D6042B;--rs:#8E0018;--b:#fff;--n:#0E1A14}
body{width:1080px;height:1350px;overflow:hidden;position:relative;font-family:Inter,sans-serif}
.logo{background:#fff;border-radius:16px;padding:10px 16px;display:inline-block}.logo img{width:150px;display:block}
.cont{display:grid;grid-template-columns:1.05fr 1.25fr .8fr .7fr;gap:0 22px;font:600 16.5px/1.35 Inter}
.cont b{display:block;font:800 17px Poppins;margin-bottom:2px}
.cont .m{grid-column:1/-1;margin-top:10px;padding-top:9px;display:flex;justify-content:space-between;font:800 18px Inter}
"""
CONT = """<div class="cont"><div><b>AOUP Padova</b>Achille 391 127 1018<br>Giovanna Vullo 389 928 5301</div>
<div><b>ULSS 6 Euganea</b>Fabio Turato 335 686 5715<br>Brenda Bergo 339 313 5967<br>Emiliano Bedon 346 743 0752<br>Alessandro Piovan 335 746 9671</div>
<div><b>ULSS 5 Polesana</b>Carlo Cogo<br>335 109 9506</div><div><b>IOV</b>Fabio Turato<br>335 686 5715</div>
<div class="m"><span>cisl.fp@aopd.veneto.it</span><span>fp.padova.rovigo@cisl.it</span></div></div>"""
LOGO = '<div class="logo"><img src="asset/logo.png"></div>'
FIRMA_SVG = ('<svg viewBox="0 0 600 160" class="firma"><path d="M20 110 C60 20 90 20 80 90 C75 130 110 60 140 70 C170 80 150 120 '
             '190 100 C230 80 220 40 260 60 C300 80 270 130 320 110 C370 90 360 50 410 70 C450 86 430 120 480 100 C520 84 540 60 580 70" '
             'fill="none" stroke="currentColor" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/></svg>')

V = {}

# 1 · MANIFESTO TIPOGRAFICO: numeri giganti, foto in bicromia verde, fascia rossa obliqua
V[1] = """<style>
body{background:var(--vs);color:#fff}
.foto{position:absolute;inset:0;background:url(img/img1.jpg) center 40%/cover;filter:grayscale(1) contrast(1.15);opacity:.55;mix-blend-mode:luminosity}
.tinta{position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,99,59,.55),rgba(0,40,24,.95) 70%)}
.top{position:absolute;top:50px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center}
.etq{font:700 26px Oswald;letter-spacing:4px;border:3px solid #fff;padding:8px 18px}
.data{position:absolute;left:44px;top:190px;font:400 330px/.82 Anton;letter-spacing:-6px;color:#fff}
.data span{color:var(--r);-webkit-text-stroke:0}
.mese{position:absolute;left:56px;top:475px;font:400 86px/1 Anton;letter-spacing:2px}
.fascia{position:absolute;left:-40px;right:-40px;top:610px;background:var(--r);transform:rotate(-4deg);padding:22px 90px;font:400 92px/1 Anton;letter-spacing:1px;box-shadow:0 20px 40px rgba(0,0,0,.35)}
.punti{position:absolute;left:56px;right:56px;top:820px;display:grid;grid-template-columns:1fr 1fr;gap:18px}
.p{border-top:6px solid var(--vc);padding-top:12px}.p b{display:block;font:400 72px/1 Anton;color:#fff}.p span{font:600 26px/1.3 Inter;color:#CFEBDC}
.piede{position:absolute;left:0;right:0;bottom:0;background:#fff;color:var(--vs);padding:24px 56px 22px}
.piede h4{font:400 30px Anton;letter-spacing:1px;color:var(--r);margin-bottom:10px}
.piede .cont b{color:var(--v)}.piede .cont .m{border-top:2px solid #DDE8E1;color:var(--v)}
</style><div class="foto"></div><div class="tinta"></div>
<div class="top">""" + LOGO + """<div class="etq">CCNL SANITÀ 2025-2027</div></div>
<div class="data">04.01<span>.</span></div><div class="mese">2027 · ORE 11 · SEDE ARAN</div>
<div class="fascia">FIRMA DEFINITIVA</div>
<div class="punti"><div class="p"><b>FEBBRAIO</b><span>pagamento degli arretrati contrattuali</span></div>
<div class="p"><b>AUMENTI</b><span>stipendiali e novità normative del rinnovo</span></div></div>
<div class="piede"><h4>DUBBI? CHIAMA IL TUO DELEGATO CISL FP</h4>""" + CONT + "</div>"

# 2 · CALENDARIO DA STRAPPO: foglio di calendario con anelli, pagina che si stacca
V[2] = """<style>
body{background:radial-gradient(circle at 80% 10%,#0FA35E,transparent 45%),linear-gradient(160deg,#00824D,var(--vs));color:var(--n)}
body:before{content:"";position:absolute;inset:0;background:repeating-linear-gradient(-45deg,rgba(255,255,255,.05) 0 20px,transparent 20px 50px)}
.top{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center}
.kick{font:900 30px Poppins;color:#fff;text-align:right;line-height:1.05}.kick small{display:block;font:700 20px Inter;color:#BFE3CF;letter-spacing:2px}
.cal{position:absolute;left:150px;top:170px;width:560px;height:620px;background:#fff;border-radius:26px;box-shadow:0 40px 70px rgba(0,0,0,.4);transform:rotate(-4deg);overflow:hidden}
.cal .h{background:var(--r);color:#fff;height:150px;display:flex;align-items:flex-end;justify-content:center;padding-bottom:20px;font:900 62px Poppins;letter-spacing:6px}
.cal .g{font:400 330px/1 'Archivo Black';text-align:center;color:var(--vs);margin-top:6px;letter-spacing:-10px}
.cal .d{text-align:center;font:800 40px Poppins;color:var(--r);margin-top:-14px}
.anelli{position:absolute;left:150px;top:150px;width:560px;transform:rotate(-4deg);display:flex;justify-content:space-around;z-index:3}
.anelli i{width:26px;height:64px;border-radius:14px;background:linear-gradient(90deg,#8a9a92,#e9efe9,#8a9a92);box-shadow:0 4px 8px rgba(0,0,0,.3)}
.post{position:absolute;right:60px;top:330px;width:330px;background:#FFE14D;padding:26px 24px;transform:rotate(6deg);box-shadow:0 22px 40px rgba(0,0,0,.35);font:800 30px/1.15 Poppins;color:var(--n);z-index:4}
.post b{display:block;font:900 54px/1 Poppins;color:var(--r)}
.post2{position:absolute;right:90px;top:640px;width:300px;background:#fff;padding:22px;transform:rotate(-3deg);box-shadow:0 22px 40px rgba(0,0,0,.35);font:700 25px/1.2 Poppins;color:var(--vs);z-index:4;border-left:12px solid var(--vc)}
.titolo{position:absolute;left:56px;right:56px;top:830px;color:#fff;font:900 66px/1.02 Poppins;letter-spacing:-1px;text-transform:uppercase}
.titolo span{background:#fff;color:var(--v);padding:0 12px;border-radius:12px}
.piede{position:absolute;left:0;right:0;bottom:0;background:var(--vs);color:#fff;padding:22px 56px;border-top:8px solid var(--r)}
.piede h4{font:900 24px Poppins;margin-bottom:10px}.piede .cont{color:#BFE3CF}.piede .cont b{color:#fff}.piede .cont .m{border-top:1px solid rgba(255,255,255,.25);color:#fff}
</style>
<div class="top">""" + LOGO + """<div class="kick">CCNL SANITÀ<small>2025 · 2027</small></div></div>
<div class="anelli"><i></i><i></i><i></i><i></i></div>
<div class="cal"><div class="h">GENNAIO</div><div class="g">4</div><div class="d">2027 · ore 11.00</div></div>
<div class="post"><b>FEBBRAIO</b>arretrati in busta paga 💶</div>
<div class="post2">Aumenti stipendiali e novità normative</div>
<div class="titolo">Firma <span>definitiva</span><br>all'ARAN</div>
<div class="piede"><h4>DUBBI? CHIAMA IL TUO DELEGATO CISL FP</h4>""" + CONT + "</div>"

# 3 · BUSTA PAGA: cedolino stilizzato con timbro "ARRETRATI"
V[3] = """<style>
body{background:#EEF4F0;color:var(--n)}
.alto{position:absolute;left:0;right:0;top:0;height:560px;background:url(img/img3.jpg) center 28%/cover}
.alto:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,40,24,.15),rgba(0,40,24,.0) 40%,rgba(238,244,240,1) 100%)}
.top{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center;z-index:2}
.pill{background:var(--r);color:#fff;font:900 26px Poppins;padding:12px 24px;border-radius:40px}
.titolo{position:absolute;left:56px;right:56px;top:420px;font:900 84px/.98 Poppins;color:var(--vs);letter-spacing:-2px;z-index:2}
.titolo span{color:var(--r)}
.ced{position:absolute;left:56px;right:56px;top:610px;background:#fff;border-radius:18px;box-shadow:0 26px 50px rgba(0,60,30,.18);overflow:hidden;font:600 25px Inter}
.ced .h{background:var(--v);color:#fff;display:flex;justify-content:space-between;padding:16px 28px;font:800 24px Poppins;letter-spacing:1px}
.ced .r{display:flex;justify-content:space-between;padding:16px 28px;border-bottom:2px dashed #DCE7E0}
.ced .r b{font:900 26px Poppins;color:var(--v)}
.ced .r.t{background:#E2F5EA}.ced .r.t b{color:var(--r);font-size:30px}
.timbro{position:absolute;right:60px;top:360px;width:230px;height:230px;border:10px solid var(--r);border-radius:50%;color:var(--r);display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(-16deg);font:400 46px/1 Anton;text-align:center;background:rgba(255,255,255,.75);opacity:.92}
.timbro small{font:800 22px Poppins;margin-top:6px}
.piede{position:absolute;left:0;right:0;bottom:0;background:var(--v);color:#fff;padding:22px 56px}
.piede h4{font:900 24px Poppins;margin-bottom:10px;color:#fff}.piede .cont{color:#D7F0E2}.piede .cont .m{border-top:1px solid rgba(255,255,255,.3)}
</style><div class="alto"></div>
<div class="top">""" + LOGO + """<div class="pill">CCNL SANITÀ 2025-2027</div></div>
<div class="titolo">A febbraio,<br><span>gli arretrati.</span></div>
<div class="ced"><div class="h"><span>CEDOLINO · FEBBRAIO 2027</span><span>SANITÀ PUBBLICA</span></div>
<div class="r"><span>Firma definitiva CCNL</span><b>4 gennaio · ore 11</b></div>
<div class="r"><span>Aumenti stipendiali</span><b>in applicazione</b></div>
<div class="r"><span>Novità normative</span><b>in vigore</b></div>
<div class="r t"><span>Arretrati contrattuali</span><b>IN PAGAMENTO</b></div></div>
<div class="timbro">ARRETRATI<small>FEB 2027</small></div>
<div class="piede"><h4>DUBBI? CHIAMA IL TUO DELEGATO CISL FP</h4>""" + CONT + "</div>"

# 4 · FIRMA A MANO: taglio diagonale foto/verde, «FIRMATO.» enorme e firma calligrafica rossa
V[4] = """<style>
body{background:var(--v);color:#fff}
.foto{position:absolute;left:0;top:0;width:1080px;height:760px;background:url(img/img1.jpg) center 62%/cover;clip-path:polygon(0 0,100% 0,100% 72%,0 100%)}
.foto:after{content:"";position:absolute;inset:0;background:linear-gradient(200deg,rgba(0,0,0,0) 40%,rgba(0,40,24,.5))}
.top{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center}
.ch{background:var(--vs);color:#fff;font:700 24px Oswald;letter-spacing:3px;padding:10px 20px}
.big{position:absolute;left:50px;top:600px;font:400 210px/1 'Bebas Neue';letter-spacing:2px;color:#fff;text-shadow:0 12px 30px rgba(0,0,0,.3)}
.firma{position:absolute;left:670px;top:650px;width:360px;color:var(--r);filter:drop-shadow(0 4px 0 #fff) drop-shadow(0 -3px 0 #fff);transform:rotate(-6deg)}
.sotto{position:absolute;left:56px;right:56px;top:820px;font:700 32px/1.3 Inter;color:#E3F4EA}
.sotto b{color:#fff;font-weight:900}
.chip{position:absolute;left:56px;right:56px;top:930px;display:flex;gap:14px}
.chip div{flex:1;background:#fff;color:var(--vs);border-radius:16px;padding:14px 16px;font:700 20px/1.2 Inter}
.chip div b{display:block;font:900 30px Poppins;color:var(--r)}
.piede{position:absolute;left:0;right:0;bottom:0;background:#fff;color:var(--vs);padding:22px 56px;border-top:10px solid var(--r)}
.piede h4{font:400 32px 'Bebas Neue';letter-spacing:1px;color:var(--v);margin-bottom:8px}.piede .cont .m{border-top:2px solid #DDE8E1;color:var(--v)}
</style><div class="foto"></div>
<div class="top">""" + LOGO + """<div class="ch">SANITÀ PUBBLICA</div></div>
<div class="big">FIRMATO.</div>""" + FIRMA_SVG + """
<div class="sotto">Il nuovo <b>CCNL Sanità 2025-2027</b> si firma in via definitiva il <b>4 gennaio 2027</b>, ore 11, alla sede ARAN.</div>
<div class="chip"><div><b>FEB 2027</b>arretrati contrattuali</div><div><b>+ €</b>aumenti stipendiali</div><div><b>NEW</b>novità normative</div></div>
<div class="piede"><h4>DUBBI? CHIAMA IL TUO DELEGATO CISL FP</h4>""" + CONT + "</div>"

# 5 · LINEA DEL TEMPO: bianco pulito, percorso verticale dal 2022-2024 agli arretrati
V[5] = """<style>
body{background:#fff;color:var(--n)}
.lato{position:absolute;right:0;top:0;width:420px;height:1010px;background:url(img/img5.jpg) center/cover}
.lato:after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,#fff 0,rgba(255,255,255,0) 30%)}
.top{position:absolute;top:44px;left:56px}
.tit{position:absolute;left:56px;top:150px;width:640px;font:900 76px/.98 Poppins;letter-spacing:-2px;color:var(--vs)}
.tit span{color:var(--r)}
.tl{position:absolute;left:56px;top:370px;width:620px}
.tl:before{content:"";position:absolute;left:31px;top:20px;bottom:40px;width:6px;background:linear-gradient(var(--v),var(--r))}
.st{position:relative;padding-left:90px;margin-bottom:34px}
.st .dot{position:absolute;left:8px;top:2px;width:52px;height:52px;border-radius:50%;background:var(--v);color:#fff;display:flex;align-items:center;justify-content:center;font:900 24px Poppins;box-shadow:0 0 0 6px #fff}
.st.r .dot{background:var(--r)}
.st small{font:800 20px Poppins;letter-spacing:2px;color:var(--vc)}.st.r small{color:var(--r)}
.st b{display:block;font:900 34px/1.1 Poppins;color:var(--vs)}.st span{font:600 21px/1.3 Inter;color:#4A5A52}
.piede{position:absolute;left:0;right:0;bottom:0;background:var(--vs);color:#fff;padding:22px 56px}
.piede h4{font:900 24px Poppins;margin-bottom:10px}.piede .cont{color:#BFE3CF}.piede .cont b{color:#fff}.piede .cont .m{border-top:1px solid rgba(255,255,255,.25);color:#fff}
</style><div class="lato"></div><div class="top">""" + LOGO + """</div>
<div class="tit">Non è <span>un caso.</span></div>
<div class="tl">
<div class="st"><div class="dot">1</div><small>LA NOSTRA LINEA</small><b>Firmato il CCNL 2022-2024</b><span>una scelta di responsabilità</span></div>
<div class="st"><div class="dot">2</div><small>RISULTATO</small><b>Sbloccate le risorse 2025-2027</b><span>senza firma, sarebbero rimaste ferme</span></div>
<div class="st"><div class="dot">3</div><small>4 GENNAIO 2027 · ORE 11</small><b>Firma definitiva all'ARAN</b><span>controlli superati, adempimenti conclusi</span></div>
<div class="st r"><div class="dot">€</div><small>FEBBRAIO 2027</small><b>Arretrati in busta paga</b><span>e il rinnovo si applica davvero</span></div>
</div>
<div class="piede"><h4>DUBBI? CHIAMA IL TUO DELEGATO CISL FP</h4>""" + CONT + "</div>"

# 6 · ULTIM'ORA: foto a tutta pagina, bandiera rossa da notiziario, scorrimento in basso
V[6] = """<style>
body{background:#000;color:#fff}
.foto{position:absolute;inset:0;background:url(img/img8.jpg) center 30%/cover}
.foto:after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35) 0,rgba(0,0,0,0) 25%,rgba(0,30,18,.6) 52%,rgba(0,30,18,.97) 74%)}
.top{position:absolute;top:44px;left:56px;right:56px;display:flex;justify-content:space-between;align-items:center}
.live{display:flex;align-items:center;gap:12px;background:var(--r);font:900 28px Poppins;padding:10px 22px;border-radius:8px}
.live i{width:16px;height:16px;border-radius:50%;background:#fff;box-shadow:0 0 0 6px rgba(255,255,255,.35)}
.band{position:absolute;left:56px;top:560px;display:flex}
.band div{background:var(--r);font:400 44px Anton;padding:8px 20px;letter-spacing:1px}.band div+div{background:#fff;color:var(--vs)}
.titolo{position:absolute;left:56px;right:56px;top:640px;font:400 120px/.95 Anton;text-transform:uppercase;letter-spacing:1px}
.titolo span{color:#59E39A}
.sotto{position:absolute;left:56px;right:56px;top:890px;font:600 28px/1.35 Inter;color:#E1F2E8}.sotto b{color:#fff;font-weight:900}
.ticker{position:absolute;left:0;right:0;top:1000px;background:#fff;color:var(--vs);font:800 26px Inter;padding:12px 30px;white-space:nowrap;display:flex;justify-content:space-between}
.ticker span+span{border-left:4px solid var(--r);padding-left:30px}
.piede{position:absolute;left:0;right:0;bottom:0;padding:20px 56px 22px;background:var(--vs)}
.piede h4{font:400 30px Anton;letter-spacing:1px;margin-bottom:8px;color:#59E39A}.piede .cont{color:#CFEBDC}.piede .cont b{color:#fff}.piede .cont .m{border-top:1px solid rgba(255,255,255,.25)}
</style><div class="foto"></div>
<div class="top">""" + LOGO + """<div class="live"><i></i>ULTIM'ORA</div></div>
<div class="band"><div>CCNL SANITÀ</div><div>2025-2027</div></div>
<div class="titolo">Il contratto<br><span>è fatto.</span></div>
<div class="sotto">Firma definitiva <b>lunedì 4 gennaio 2027, ore 11</b>, sede ARAN. A <b>febbraio</b> gli arretrati.</div>
<div class="ticker"><span>ARRETRATI A FEBBRAIO</span><span>AUMENTI STIPENDIALI</span><span>NOVITÀ NORMATIVE</span></div>
<div class="piede"><h4>DUBBI? CHIAMA IL TUO DELEGATO CISL FP</h4>""" + CONT + "</div>"

lavori = []
for n, corpo in V.items():
    fn = os.path.join(QUI, f'volantino{n}.html')
    open(fn, 'w').write(f'<!doctype html><html><head><meta charset="utf-8"><style>{FONT}{BASE}</style></head><body>{corpo}</body></html>')
    lavori.append(dict(url='file://' + fn, out=os.path.join(OUT, f'v{n}.jpg')))
JS = """const {chromium}=require('playwright');(async()=>{const L=JSON.parse(process.argv[1]);const b=await chromium.launch();
for(const j of L){const p=await b.newPage({viewport:{width:1080,height:1350}});await p.goto(j.url);await p.waitForTimeout(1800);
const o=await p.evaluate(()=>[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width&&r.bottom>1351&&!e.closest('.foto,.lato,.alto')}).length);
await p.screenshot({path:j.out,type:'jpeg',quality:92});console.log(j.out,o?'ESCE '+o:'');await p.close()}await b.close()})()"""
subprocess.run(['node', '-e', JS, json.dumps(lavori)], check=True)
