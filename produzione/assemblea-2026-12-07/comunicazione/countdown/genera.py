#!/usr/bin/env python3
"""Serie countdown dell'assemblea del 7/12: scrive html/NN.html, uno per giorno."""
import os
QUI = os.path.dirname(os.path.abspath(__file__))
# (file, giorno di pubblicazione, conto, etichetta, punto, titolo, sottotitolo, posizione immagine)
V = [
 ("1-dom-29-nov", "−8", "GIORNI", "PUNTO 1 · NUOVO CCNL SANITÀ 2025-2027", "Non l’hai letto tutto?<br><em>Tranquillo. Noi sì.</em>", "Il nuovo contratto, pagina per pagina: cosa cambia in busta paga e nei diritti.", "50% 8%"),
 ("2-lun-30-nov", "−7", "GIORNI", "PUNTO 2 · ACCORDI DECENTRATI AOUP 2026", "A Roma si firma.<br><em>A Padova si decide.</em>", "Produttività, progetti, differenziali: gli accordi aziendali 2026, firma per firma.", "50% 0%"),
 ("3-mar-01-dic", "−6", "GIORNI", "PUNTO 3 · SISTEMA DEGLI INCARICHI", "«Tanto lo fai già»<br><em>non è un incarico.</em>", "Chi fa cosa, con quali regole e con quale riconoscimento.", "50% 0%"),
 ("4-mer-02-dic", "−5", "GIORNI", "PUNTO 4 · WELFARE REGIONE VENETO", "350 euro ti aspettano.<br><em>Sai dove sono?</em>", "Il welfare regionale: come si usa e cosa cambia dal 2026.", "50% 0%"),
 ("5-gio-03-dic", "−4", "GIORNI", "PUNTO 5 · VERTENZE LEGALI", "Il panino in corridoio<br><em>non è una mensa.</em>", "Buono pasto, festivo infrasettimanale, indennità di ferie: tre vertenze, una già vinta.", "50% 0%"),
 ("6-ven-04-dic", "−3", "GIORNI", "PUNTO 6 · INCENTIVI FUNZIONI TECNICHE", "Più grande la gara,<br><em>più piccolo l’incentivo?</em>", "Succede con la tabella proposta dall’Azienda. La nostra proposta dice altro.", "50% 0%"),
 ("7-sab-05-dic", "−2", "GIORNI", "PUNTI 7 E 8 · OCCUPAZIONE E BENESSERE", "Indovina chi copre<br><em>il turno scoperto.</em>", "Andamenti occupazionali, retention e benessere organizzativo: i numeri, non le impressioni.", "50% 0%"),
 ("8-dom-06-dic", "−1", "GIORNO", "PUNTO 9 · SITUAZIONE PREVIDENZIALE", "Alla pensione ci pensi domani?<br><em>Perfetto: domani.</em>", "La previdenza spiegata semplice, con esempi pratici. Domani, in Aula Magna.", "50% 0%"),
 ("9-lun-07-dic", "OGGI", "7 DICEMBRE", "PUNTO 10 · LE TUE DOMANDE", "Oggi.<br><em>Il tuo posto è ancora libero.</em>", "Dalle 7:30 alle 13:00, in Aula Magna. Vieni quando il turno te lo permette.", "50% 100%/auto 170%"),
]
T = '''<!doctype html><html lang="it"><head><meta charset="utf-8"><style>
@font-face{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Medium.otf);font-weight:500}
@font-face{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Bold.otf);font-weight:700}
@font-face{font-family:I;src:url(file:///usr/share/fonts/opentype/inter/Inter-Black.otf);font-weight:900}
@font-face{font-family:D;src:url(file:///usr/share/fonts/opentype/inter/InterDisplay-Black.otf);font-weight:900}
@font-face{font-family:D;src:url(file:///usr/share/fonts/opentype/inter/InterDisplay-Light.otf);font-weight:300}
*{margin:0;padding:0;box-sizing:border-box}
body{width:1080px;height:1350px;font-family:I;background:#041F12;color:#fff;overflow:hidden}
.p{position:relative;width:1080px;height:1350px;overflow:hidden}
.bg{position:absolute;inset:0;background:url(../img/__N__.jpg) __POS__ no-repeat;background-color:#041F12}
.sh{position:absolute;inset:0;background:linear-gradient(180deg,rgba(4,31,18,.72) 0%,rgba(4,31,18,.25) 20%,rgba(4,31,18,0) 30%,rgba(4,31,18,0) 40%,rgba(4,31,18,.88) 60%,#041F12 78%)}
.vg{position:absolute;inset:0;background:radial-gradient(ellipse 80% 62% at 50% 34%,rgba(0,0,0,0) 55%,rgba(0,0,0,.5) 100%)}
.glow{position:absolute;left:50%;top:-80px;width:900px;height:900px;transform:translateX(-50%);mix-blend-mode:screen;filter:blur(14px);
 background:conic-gradient(from 180deg at 50% 0%,rgba(255,214,10,0) 160deg,rgba(255,232,150,.16) 172deg,rgba(255,244,200,.24) 180deg,rgba(255,232,150,.16) 188deg,rgba(255,214,10,0) 200deg)}
.logo{position:absolute;left:54px;top:50px;background:#fff;border-radius:14px;padding:9px 15px}.logo img{height:50px;display:block}
.cd{position:absolute;right:50px;top:26px;text-align:right}
.cd .n{font-family:D;font-weight:900;font-size:__NS__px;line-height:.9;letter-spacing:-.05em;
 background:linear-gradient(180deg,#FFF6C9 0%,#FFE45C 40%,#FFD60A 65%,#E9A800 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
 filter:drop-shadow(0 0 22px rgba(255,214,10,.5)) drop-shadow(0 6px 0 rgba(0,0,0,.35))}
.cd .l{margin-top:6px;font-weight:900;font-size:25px;letter-spacing:.42em;margin-right:-.42em;color:#fff;text-shadow:0 0 14px rgba(255,214,10,.6)}
.cd .a{margin-top:4px;font-weight:700;font-size:15px;letter-spacing:.3em;margin-right:-.3em;color:#D9E8DE}
.tx{position:absolute;left:54px;right:54px;bottom:292px}
.tag{display:inline-block;background:#FFD60A;color:#06381F;font-weight:900;font-size:21px;letter-spacing:.16em;padding:10px 18px;border-radius:8px;box-shadow:0 0 30px rgba(255,214,10,.35)}
h1{margin-top:22px;font-family:D;font-weight:900;font-size:__HS__px;line-height:.98;letter-spacing:-.04em;text-shadow:0 4px 24px rgba(0,0,0,.6)}
h1 em{font-style:normal;text-shadow:none;filter:drop-shadow(0 4px 14px rgba(0,0,0,.55));background:linear-gradient(180deg,#FFF1A8,#FFD60A 55%,#F0B400);-webkit-background-clip:text;background-clip:text;color:transparent}
.sub{margin-top:18px;font-size:28px;line-height:1.3;font-weight:500;color:#E4F1E8;max-width:900px}
.dots{position:absolute;left:54px;bottom:244px;display:flex;gap:9px;align-items:center}
.dots i{width:44px;height:7px;border-radius:4px;background:rgba(255,255,255,.2)}
.dots i.on{background:#FFD60A;box-shadow:0 0 12px rgba(255,214,10,.7)}
.dots span{margin-left:10px;font-size:15px;font-weight:700;letter-spacing:.22em;color:#9FB5A8}
.ft{position:absolute;left:0;right:0;bottom:0;height:140px;background:linear-gradient(115deg,#FFE45C,#FFD60A 45%,#F2B800);color:#06381F;display:flex;align-items:center;justify-content:space-between;padding:0 54px;box-shadow:0 -20px 50px rgba(255,214,10,.16)}
.ft .a{font-family:D;font-weight:900;font-size:40px;line-height:.98;letter-spacing:-.03em}
.ft .a small{display:block;font-family:I;font-weight:900;font-size:16px;letter-spacing:.24em;margin-bottom:7px}
.ft .b{text-align:right;font-weight:700;font-size:20px;line-height:1.35}
.ft .b b{font-weight:900;font-size:25px}
.as{position:absolute;left:54px;top:132px}
.as .a{font-family:D;font-weight:900;font-size:92px;line-height:.9;letter-spacing:-.04em;
 background:linear-gradient(180deg,#FFF6C9 0%,#FFE45C 40%,#FFD60A 65%,#E9A800 100%);-webkit-background-clip:text;background-clip:text;color:transparent;
 filter:drop-shadow(0 0 20px rgba(255,214,10,.45)) drop-shadow(0 5px 0 rgba(0,0,0,.4))}
.as .b{margin-top:8px;font-weight:900;font-size:21px;letter-spacing:.34em;color:#fff;text-shadow:0 0 12px rgba(0,0,0,.8),0 0 14px rgba(255,214,10,.5)}
.ok{position:absolute;left:0;right:0;bottom:140px;height:74px;background:#06381F;border-top:4px solid #FFD60A;display:flex;align-items:center;justify-content:space-between;padding:0 54px;box-shadow:0 -14px 40px rgba(0,0,0,.45)}
.ok span{display:flex;align-items:center;gap:12px;font-weight:900;font-size:25px;letter-spacing:.1em;color:#fff;white-space:nowrap}
.ok span i{font-style:normal;width:36px;height:36px;border-radius:50%;background:#FFD60A;color:#06381F;display:grid;place-items:center;font-size:23px;box-shadow:0 0 16px rgba(255,214,10,.6)}
</style></head><body><div class="p">
<div class="bg"></div><div class="glow"></div><div class="vg"></div><div class="sh"></div>
<div class="logo"><img src="../logo.png"></div>
<div class="cd"><div class="n">__C__</div><div class="l">__L__</div><div class="a">ALL’ASSEMBLEA</div></div>
<div class="as"><div class="a">ASSEMBLEA</div><div class="b">GENERALE DEL COMPARTO</div></div>
<div class="tx"><div class="tag">__TAG__</div><h1>__H__</h1><div class="sub">__SUB__</div></div>
<div class="dots">__DOTS__<span>__STEP__ DI 9</span></div>
<div class="ok"><span><i>✓</i>RETRIBUITA</span><span><i>✓</i>AUTORIZZATA</span><span><i>✓</i>IN ORARIO DI SERVIZIO</span></div>
<div class="ft"><div class="a"><small>AZIENDA OSPEDALE-UNIVERSITÀ DI PADOVA</small>Lunedì 7 dicembre</div>
<div class="b"><b>7:30 → 13:00 · Aula Magna</b><br>Per tutto il personale · anche su Google Meet</div></div>
</div></body></html>'''
os.makedirs(os.path.join(QUI, "html"), exist_ok=True)
for i, (f, c, l, tag, h, sub, pos) in enumerate(V, 1):
    s = T
    dots = "".join(f'<i class="{"on" if k <= i else ""}"></i>' for k in range(1, 10))
    for a, b in [("__N__", str(i)), ("__POS__", pos if "/" in pos else pos + "/cover"), ("__C__", c), ("__L__", l), ("__TAG__", tag), ("__H__", h), ("__SUB__", sub),
                 ("__DOTS__", dots), ("__STEP__", str(i)), ("__NS__", "150" if c == "OGGI" else "230"), ("__HS__", "76" if len(h) > 62 else "84")]:
        s = s.replace(a, b)
    if c == "OGGI":
        s = s.replace('<div class="a">ALL’ASSEMBLEA</div>', '<div class="a">È IL GIORNO</div>')
    open(os.path.join(QUI, "html", f + ".html"), "w").write(s)
print(len(V), "volantini")
