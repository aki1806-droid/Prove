"""Schede «finestra_NN_dicembre.jpg» del Calendario dell'Avvento: rifà la pillola verde in fondo con la mail AOUP.
    python3 finestre_aoup.py <cartella delle schede>   (originali in <cartella>/originali/)"""
import glob, os, shutil, subprocess, sys
import numpy as np
from PIL import Image
FONT = '/home/user/Prove/progetti/strumenti/chicedomani/font/montserrat-latin-800-normal.woff2'
TESTO = 'Iscriviti · 391 127 1018 · cisl.fp@aopd.veneto.it'
D = sys.argv[1]; os.makedirs(f'{D}/originali', exist_ok=True)


def pillola(im):
    a = np.array(im).astype(int)[1600:]
    g = (a[:, :, 1] - a[:, :, 0] > 40) & (a[:, :, 1] - a[:, :, 2] > 20)
    ys, xs = np.where(g)
    return xs.min(), ys.min() + 1600, xs.max(), ys.max() + 1600


def rendi(w, h, col, out):
    js = f"""const {{chromium}}=require('playwright');const fs=require('fs');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:200}}}});
await p.setContent(`<html><head><style>@font-face{{font-family:M;src:url(data:font/woff2;base64,${{fs.readFileSync('{FONT}').toString('base64')}})}}
body{{margin:0;background:transparent}}div{{width:{w}px;height:{h}px;border-radius:{h // 2}px;background:rgb{col};color:#fff;font-family:M;font-size:{round(h * 0.6)}px;
display:flex;align-items:center;justify-content:center;white-space:nowrap}}</style></head><body><div>{TESTO}</div></body></html>`);
await p.evaluate(()=>document.fonts.ready);await p.locator('div').screenshot({{path:'{out}',omitBackground:true}});await b.close();}})();"""
    subprocess.run(['node', '-e', js], check=True, cwd='/tmp')


for f in sorted(glob.glob(f'{D}/finestra_*_dicembre.jpg')):
    orig = f'{D}/originali/{os.path.basename(f)}'
    if not os.path.exists(orig):
        shutil.copy(f, orig)
    im = Image.open(orig).convert('RGB')
    x0, y0, x1, y1 = pillola(im)
    col = tuple(int(v) for v in np.median(np.array(im)[y0 + 3:y0 + 6, x0 + 30:x1 - 30].reshape(-1, 3), axis=0))
    png = '/tmp/pillola_aoup.png'
    rendi(x1 - x0 + 1, y1 - y0 + 1, col, png)
    p = Image.open(png).convert('RGBA')
    # la nuova pillola ha la stessa misura e forma: copre la vecchia da sola
    im.paste(p, (x0, y0), p)
    im.save(f, quality=95)
    print(os.path.basename(f), (x0, y0, x1, y1), col)
