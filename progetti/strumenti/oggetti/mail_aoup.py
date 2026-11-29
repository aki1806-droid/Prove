"""Nei frame finali dei pacchetti PDRO sostituisce fp.padova.rovigo@cisl.it con la mail AOUP cisl.fp@aopd.veneto.it.
Trova da solo la riga della mail (testo verde scuro) nella scheda contatti a sinistra (x < 760, y 900-1700), la copre con
il bianco della scheda e scrive la nuova mail con la stessa altezza.   python3 mail_aoup.py <frame.jpg> [...]
L'originale va in grafiche/originali/."""
import os, shutil, subprocess, sys, tempfile
import numpy as np
from PIL import Image, ImageDraw
QUI = os.path.dirname(os.path.abspath(__file__))
FONT = '/home/user/Prove/progetti/strumenti/chicedomani/font/montserrat-latin-800-normal.woff2'
for f in sys.argv[1:]:
    orig = os.path.join(os.path.dirname(f), 'originali', os.path.basename(f))
    os.makedirs(os.path.dirname(orig), exist_ok=True)
    if not os.path.exists(orig):
        shutil.copy(f, orig)
    im = Image.open(orig).convert('RGB'); a = np.asarray(im).astype(int)
    reg = a[900:1700, 40:760]
    verde = (reg[:, :, 1] - reg[:, :, 0] > 35) & (reg[:, :, 1] - reg[:, :, 2] > 10) & (reg[:, :, 1] < 160)
    righe = np.where(verde.sum(1) > 4)[0]
    # gruppi di righe contigue: la mail è il gruppo verde più in basso dentro la scheda bianca
    gruppi, st = [], righe[0]
    for p, q in zip(righe, righe[1:]):
        if q - p > 3: gruppi.append((st, p)); st = q
    gruppi.append((st, righe[-1]))
    cand = [g for g in gruppi if 25 < g[1] - g[0] < 80 and reg[g[0]:g[1], :, :].mean() > 150]
    y0, y1 = cand[-1]; cols = np.where(verde[y0:y1 + 1].any(0))[0]; x0, x1 = cols.min(), cols.max()
    Y0, Y1, X0, X1 = 900 + y0, 900 + y1, 40 + x0, 40 + x1
    col = tuple(int(c) for c in np.median(a[Y0:Y1 + 1, X0:X1 + 1][verde[y0:y1 + 1, x0:x1 + 1]], 0))
    bianco = tuple(int(c) for c in np.median(a[Y1 + 8:Y1 + 20, X0:X0 + 300].reshape(-1, 3), 0))
    ImageDraw.Draw(im).rectangle((X0 - 6, Y0 - 6, X1 + 8, Y1 + 8), fill=bianco)
    h = Y1 - Y0
    tmp = tempfile.mktemp(suffix='.png')
    js = f"""const {{chromium}}=require('playwright');const fs=require('fs');(async()=>{{const b=await chromium.launch();const p=await b.newPage();
await p.setContent(`<html><head><style>@font-face{{font-family:M;src:url(data:font/woff2;base64,${{fs.readFileSync('{FONT}').toString('base64')}})}}
body{{margin:0;background:transparent}}span{{font-family:M;font-size:{int(h * 1.32)}px;color:rgb{col};line-height:1;display:inline-block;padding:4px 2px}}</style></head>
<body><span>cisl.fp@aopd.veneto.it</span></body></html>`);await p.evaluate(()=>document.fonts.ready);
await (await p.$('span')).screenshot({{path:'{tmp}',omitBackground:true}});await b.close()}})()"""
    subprocess.run(['node', '-e', js], check=True)
    t = Image.open(tmp); bb = t.getchannel('A').getbbox(); t = t.crop(bb)
    if t.width > (760 - X0 - 20): t = t.resize((760 - X0 - 20, round(t.height * (760 - X0 - 20) / t.width)))
    im.paste(t, (X0, Y1 - t.height + 2), t); im.save(f, quality=95); os.remove(tmp)
    print(os.path.basename(f), 'mail sostituita in', (X0, Y0, X1, Y1), 'colore', col)
