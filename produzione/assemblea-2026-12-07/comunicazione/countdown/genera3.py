#!/usr/bin/env python3
"""Tre varianti grafiche (A verde/oro, B manifesto chiaro, C blu elettrico) dei 9 volantini
countdown e dei 4 volantini «Perché venire». Scrive html/<stile>/<nome>.html."""
import os
QUI = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(QUI, "genera.py")).read()
ns = {"os": os, "__file__": os.path.join(QUI, "genera.py")}
exec(src[:src.index("os.makedirs")], ns)      # prende V (i 9 del countdown) e T (lo stile A)
V, TA = ns["V"], ns["T"]

# i 4 volantini «Perché venire»: senza conto alla rovescia, con la data
EXTRA = [
 ("perche-1-retribuita", "PERCHÉ VENIRE · NON TI COSTA NIENTE", "Timbri. Ti siedi.<br><em>E scopri quanto ti spetta.</em>", "In orario di servizio, retribuita e autorizzata: non perdi un minuto e non ti costa un giorno di ferie.", "50% 0%", "50% 22%"),
 ("perche-2-voci", "PERCHÉ VENIRE · I FATTI", "Le voci di corridoio<br><em>le conosci già.</em>", "Lunedì vieni a vedere le carte: contratto, accordi firmati, sentenze. Tutto verificabile.", "50% 0%", "50% 30%"),
 ("perche-3-collega", "PERCHÉ VENIRE · INSIEME", "Porta il collega che<br><em>si lamenta in pausa caffè.</em>", "Lunedì è il suo giorno. E più siamo, più pesa la nostra voce al tavolo.", "50% 0%", "50% 12%"),
 ("perche-4-microfono", "PERCHÉ VENIRE · LA TUA VOCE", "Il microfono è aperto.<br><em>Anche per te.</em>", "Ogni domanda che farai diventa una nostra richiesta al prossimo tavolo con l’Azienda.", "50% 0%", "50% 12%"),
]
POSB = {1: "50% 18%", 2: "50% 14%", 3: "50% 22%", 4: "50% 20%", 5: "50% 24%", 6: "50% 20%", 7: "50% 34%", 8: "50% 22%", 9: "50% 88%"}
ITEMS = []
for i, (f, c, l, tag, h, sub, pos) in enumerate(V, 1):
    ITEMS.append(dict(f="countdown-" + f, n=i, c=c, l=l, a="È IL GIORNO" if c == "OGGI" else "ALL’ASSEMBLEA", tag=tag, h=h, sub=sub, pos=pos, posb=POSB[i], step=i))
for k, (f, tag, h, sub, pos, posb) in enumerate(EXTRA, 10):
    ITEMS.append(dict(f=f, n=k, c="7.12", l="LUNEDÌ", a="DICEMBRE · 7:30", tag=tag, h=h, sub=sub, pos=pos, posb=posb, step=0))

# ---------- stile C: blu elettrico e arancio, foto in bicromia
CSS_C = '''
body{background:#070F3D}
.bg{filter:grayscale(1) brightness(2.1) contrast(1.25);background-color:#070F3D}
.du1{position:absolute;inset:0;background:#4A6BFF;mix-blend-mode:multiply}
.du2{position:absolute;inset:0;background:#070F3D;mix-blend-mode:lighten}
.glow{display:none}
.sh{background:linear-gradient(180deg,rgba(7,15,61,.78) 0%,rgba(7,15,61,.25) 20%,rgba(7,15,61,0) 30%,rgba(7,15,61,0) 40%,rgba(7,15,61,.9) 60%,#070F3D 78%)}
.cd .n,.as .a{background:linear-gradient(180deg,#FFE0B8 0%,#FF9A3D 45%,#FF7A1A 70%,#F25C05 100%);-webkit-background-clip:text;background-clip:text;color:transparent;filter:drop-shadow(0 0 22px rgba(255,122,26,.5)) drop-shadow(0 6px 0 rgba(0,0,0,.35))}
.cd .l,.as .b{text-shadow:0 0 14px rgba(0,0,0,.8)}
.cd .a{color:#C9D2FF}
.tag{background:#FF7A1A;color:#070F3D;box-shadow:0 0 30px rgba(255,122,26,.4)}
h1 em{background:linear-gradient(180deg,#FFC58A,#FF8A1F 55%,#FF6A00);-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{color:#E3E8FF}
.dots i.on{background:#FF7A1A;box-shadow:0 0 12px rgba(255,122,26,.7)}.dots span{color:#A9B4F5}
.ok{background:#FFFFFF;border-top:4px solid #FF7A1A}.ok span{color:#070F3D}.ok span i{background:#FF7A1A;color:#fff;box-shadow:none}
.ft{background:linear-gradient(115deg,#FF9A3D,#FF7A1A 45%,#F25C05);color:#070F3D;box-shadow:0 -20px 50px rgba(255,122,26,.16)}
'''
TC = TA.replace("</style>", CSS_C + "</style>").replace('<div class="bg"></div>', '<div class="bg"></div><div class="du1"></div><div class="du2"></div>')

# ---------- stile B: manifesto chiaro, verde e rosso CISL
TB = '''<!doctype html><html lang="it"><head><meta charset="utf-8"><style>
@font-face{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Medium.otf);font-weight:500}
@font-face{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Bold.otf);font-weight:700}
@font-face{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Black.otf);font-weight:900}
@font-face{font-family:D;src:url(file:///usr/share/fonts/opentype/inter/InterDisplay-Black.otf);font-weight:900}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;font-family:I;background:#FBF4E4;color:#06381F;overflow:hidden}
.p{position:relative;width:1080px;height:1350px;overflow:hidden;background:radial-gradient(ellipse 90% 60% at 30% 0%,#FFFDF6,#FBF4E4 60%,#F3E8CF)}
.logo{position:absolute;left:54px;top:44px;background:#fff;border-radius:14px;padding:9px 15px;box-shadow:0 4px 14px rgba(6,56,31,.12)}.logo img{height:50px;display:block}
.cd{position:absolute;right:46px;top:36px;width:236px;height:236px;border-radius:50%;background:#D7263D;color:#fff;display:flex;flex-direction:column;align-items:center;justify-content:center;transform:rotate(6deg);box-shadow:0 14px 30px rgba(215,38,61,.35)}
.cd .n{font-family:D;font-weight:900;font-size:__NSB__px;line-height:.9;letter-spacing:-.05em}
.cd .l{margin-top:6px;font-weight:900;font-size:22px;letter-spacing:.3em;margin-right:-.3em}
.cd .a{margin-top:3px;font-weight:700;font-size:13px;letter-spacing:.22em;margin-right:-.22em;opacity:.9}
.as{position:absolute;left:50px;top:138px}
.as .a{font-family:D;font-weight:900;font-size:126px;line-height:.86;letter-spacing:-.05em;color:#06381F}
.as .b{margin-top:12px;font-weight:900;font-size:20px;letter-spacing:.3em;color:#D7263D}
.blk{position:absolute;left:72px;right:36px;top:336px;height:360px;border-radius:34px;background:#0B6B3A}
.ph{position:absolute;left:54px;right:54px;top:318px;height:360px;border-radius:34px;background:url(../img/__N__.jpg) __POSB__/cover;box-shadow:0 18px 40px rgba(6,56,31,.28)}
.tx{position:absolute;left:54px;right:54px;bottom:292px}
.tag{display:inline-block;background:#06381F;color:#fff;font-weight:900;font-size:20px;letter-spacing:.16em;padding:10px 18px;border-radius:30px}
h1{margin-top:18px;font-family:D;font-weight:900;font-size:__HSB__px;line-height:.98;letter-spacing:-.04em;color:#06381F}
h1 em{font-style:normal;color:#D7263D}
.sub{margin-top:14px;font-size:27px;line-height:1.3;font-weight:500;color:#3F5247;max-width:920px}
.dots{position:absolute;left:54px;bottom:244px;display:flex;gap:9px;align-items:center}
.dots i{width:44px;height:7px;border-radius:4px;background:rgba(6,56,31,.15)}
.dots i.on{background:#0B6B3A}
.dots span{margin-left:10px;font-size:15px;font-weight:700;letter-spacing:.22em;color:#7B8C82}
.ok{position:absolute;left:0;right:0;bottom:140px;height:74px;background:#06381F;display:flex;align-items:center;justify-content:space-between;padding:0 54px}
.ok span{display:flex;align-items:center;gap:12px;font-weight:900;font-size:25px;letter-spacing:.1em;color:#fff;white-space:nowrap}
.ok span i{font-style:normal;width:36px;height:36px;border-radius:50%;background:#D7263D;color:#fff;display:grid;place-items:center;font-size:23px}
.ft{position:absolute;left:0;right:0;bottom:0;height:140px;background:#D7263D;color:#fff;display:flex;align-items:center;justify-content:space-between;padding:0 54px}
.ft .a{font-family:D;font-weight:900;font-size:40px;line-height:.98;letter-spacing:-.03em}
.ft .a small{display:block;font-family:I;font-weight:900;font-size:16px;letter-spacing:.24em;margin-bottom:7px}
.ft .b{text-align:right;font-weight:700;font-size:20px;line-height:1.35}
.ft .b b{font-weight:900;font-size:25px}
</style></head><body><div class="p">
<div class="logo"><img src="../logo.png"></div>
<div class="cd"><div class="n">__C__</div><div class="l">__L__</div><div class="a">__A__</div></div>
<div class="as"><div class="a">ASSEMBLEA</div><div class="b">GENERALE DEL COMPARTO</div></div>
<div class="blk"></div><div class="ph"></div>
<div class="tx"><div class="tag">__TAG__</div><h1>__H__</h1><div class="sub">__SUB__</div></div>
<div class="dots">__DOTS__<span>__STEP__ DI 9</span></div>
<div class="ok"><span><i>✓</i>RETRIBUITA</span><span><i>✓</i>AUTORIZZATA</span><span><i>✓</i>IN ORARIO DI SERVIZIO</span></div>
<div class="ft"><div class="a"><small>AZIENDA OSPEDALE-UNIVERSITÀ DI PADOVA</small>Lunedì 7 dicembre</div>
<div class="b"><b>7:30 → 13:00 · Aula Magna</b><br>Per tutto il personale · anche su Google Meet</div></div>
</div></body></html>'''

STILI = {"A": TA, "B": TB, "C": TC}
for st, T in STILI.items():
    d = os.path.join(QUI, "html", st); os.makedirs(d, exist_ok=True)
    for it in ITEMS:
        s = T.replace("../img/", "../../img/").replace('src="../logo.png"', 'src="../../logo.png"')
        dots = "".join(f'<i class="{"on" if k <= it["step"] else ""}"></i>' for k in range(1, 10))
        lungo = len(it["h"]) > 62
        corto = it["c"] in ("OGGI", "7.12")
        for a, b in [("__N__", str(it["n"])), ("__POSB__", it["posb"]), ("__POS__", it["pos"] if "/" in it["pos"] else it["pos"] + "/cover"),
                     ("__C__", it["c"]), ("__L__", it["l"]), ("__A__", it["a"]), ("__TAG__", it["tag"]), ("__H__", it["h"]), ("__SUB__", it["sub"]),
                     ("__DOTS__", dots), ("__STEP__", str(it["step"])), ("__NS__", "150" if corto else "230"), ("__NSB__", "70" if corto else "128"),
                     ("__HS__", "76" if lungo else "84"), ("__HSB__", "66" if lungo else "74")]:
            s = s.replace(a, b)
        s = s.replace('<div class="a">ALL’ASSEMBLEA</div>', f'<div class="a">{it["a"]}</div>')
        if not it["step"]:
            s = s.replace('<div class="dots">', '<div class="dots" style="display:none">')
        open(os.path.join(d, it["f"] + ".html"), "w").write(s)
print(len(ITEMS) * len(STILI), "volantini")
