"""Due volantini comma 340, 4:5, provinciale. python3 volantini.py -> volantini/v1.jpg, v2.jpg (2160x2700)"""
import os
import subprocess
Q = os.path.dirname(os.path.abspath(__file__))
BASE = """@font-face{font-family:N;src:url(font/next.ttf);font-weight:200 800}*{box-sizing:border-box;margin:0;padding:0}
body{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:N;background:#00140d;color:#fff}
.logo{position:absolute;background:#fff;border-radius:16px;padding:10px 16px}.logo img{width:132px;display:block}
.con{position:absolute;left:44px;right:44px;bottom:24px;font:600 19px/1.45 N;border-top:3px solid #D80027;padding-top:10px}.con p{display:flex;justify-content:space-between;white-space:nowrap}
.con b{font-weight:800}.con i{font-style:normal;font-weight:800;color:#8ff0bf;margin-right:6px}.con .m{font-size:21px;margin-top:3px}"""
CON = """<div class=con><p><span><i>AOUP</i>Achille <b>391 127 1018</b> · Giovanna Vullo <b>389 928 5301</b></span><span><i>ULSS 5</i>Carlo Cogo <b>335 109 9506</b></span></p>
<p><span><i>ULSS 6</i>Fabio Turato <b>335 686 5715</b></span><span>Brenda Bergo <b>339 313 5967</b></span><span>Emiliano Bedon <b>346 743 0752</b></span></p>
<p><span>Alessandro Piovan <b>335 746 9671</b></span><span><i>IOV</i>Fabio Turato <b>335 686 5715</b></span></p>
<p class=m><span>CISL FP Padova Rovigo</span><b>fp.padova.rovigo@cisl.it</b></p></div>"""
V1 = """<style>.f{position:absolute;right:0;top:0;width:800px;height:1072px;background:url(img/v1.png) top right/800px auto no-repeat;-webkit-mask-image:linear-gradient(90deg,transparent,#000 22%),linear-gradient(#000 90%,transparent 99%);-webkit-mask-composite:source-in;mask-composite:intersect}
h1{position:absolute;left:44px;top:40px;font:800 118px/1 N;letter-spacing:-3px}.s{position:absolute;inset:auto 0 0 0;height:390px;background:linear-gradient(transparent,#00140d 9%)}
.t{position:absolute;left:44px;right:44px;top:985px;font:700 35px/1.25 N}.k{position:absolute;left:44px;top:1088px;font:800 56px/1 N;background:#D80027;padding:10px 22px 14px;border-radius:12px}</style>
<div class=f></div><div class=s></div><h1>Buon appetito,<br>sanità.</h1><div class=logo style="right:44px;top:44px"><img src=asset/logo.png></div>
<div class=t>Con il comma 340 mensa e buoni pasto li decide ogni azienda. Il contratto nazionale non conta più.</div><div class=k>La CISL non ci sta.</div>"""
V2 = """<style>body{background:url(img/v2.png) top center/cover}.s{position:absolute;inset:auto 0 0 0;height:330px;background:linear-gradient(transparent,#00140d 40%)}
.r{position:absolute;left:236px;top:34px;width:640px;height:985px;background:linear-gradient(100deg,#fff,#f1f2ee);color:#14201b;padding:44px 42px;transform:rotate(-1.6deg);filter:drop-shadow(18px 26px 24px rgba(0,0,0,.5));clip-path:polygon(ZIG)}
.r h1{font:800 106px/.98 N;letter-spacing:-2px;color:#14201b;padding-bottom:22px;border-bottom:4px dashed #14201b}
.v{display:flex;justify-content:space-between;align-items:baseline;gap:14px;font:600 30px/1.2 N;padding:15px 0;border-bottom:2px dashed #aab3ae}.v b{font:800 46px/1 N;white-space:nowrap}.v .x{color:#D80027}
.q{font:800 42px/1.12 N;color:#00633A;margin-top:22px}.q span{display:block;font:600 24px/1.3 N;color:#14201b;margin-top:6px}
.k{position:absolute;left:44px;right:44px;top:1050px;text-align:center;background:#D80027;font:800 56px/1 N;padding:14px 0 20px;border-radius:14px}</style>
<div class=s></div><div class=r><h1>Il conto<br>lo paga<br>chi cura.</h1>
<div class=v><span>Buono pasto in sanità</span><b>5,16 €</b></div><div class=v><span>di cui a carico tuo</span><b class=x>1,16 €</b></div>
<div class=v><span>Regole del contratto nazionale</span><b class=x style="font-size:36px">ANNULLATE</b></div><div class=v style="border-bottom:4px dashed #14201b"><span style="white-space:nowrap">Chi decide</span><b style="font-size:27px">ogni azienda, per conto suo</b></div>
<div class=q>«Una vera e propria<br>invasione di campo»<span>Roberto Chierchia, segretario generale CISL FP</span></div></div>
<div class=k>Cambiate quella norma. Adesso.</div><div class=logo style="left:24px;top:24px"><img src=asset/logo.png></div>"""
n = 32; zig = ','.join(['0 0', '100% 0'] + [f'{100 - 100 * i / n:.2f}% {100 if i % 2 else 98.6}%' for i in range(n + 1)]); V2 = V2.replace('ZIG', zig)
for k, h in (('v1', V1), ('v2', V2)): open(os.path.join(Q, k + '.html'), 'w').write(f'<!doctype html><html lang=it><meta charset=utf-8><style>{BASE}</style><body>{h}{CON}</body></html>')
JS = """const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});for(const k of ['v1','v2']){await p.goto('file://'+process.argv[1]+'/'+k+'.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);console.log(k,JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll('.con,.r,.t,.k,h1')].map(e=>[e.className||e.tagName,e.scrollHeight-e.clientHeight,e.scrollWidth-e.clientWidth,Math.round(e.getBoundingClientRect().top),Math.round(e.getBoundingClientRect().bottom)]))));await p.screenshot({path:process.argv[1]+'/volantini/'+k+'.jpg',type:'jpeg',quality:93})}await b.close()})()"""
subprocess.run(['node', '-e', JS, Q], check=True)
