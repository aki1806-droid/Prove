"""Cinque pannelli A3 orizzontali per la presentazione di Eredità Invisibili (22/12/2026). python3 crea.py -> output/"""
import os, subprocess
from PIL import Image
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a)
# frasi testuali del libro: regia.md di sala 02 e 14, ei-r04 (p. 85). (testo, corpo pt, larghezza mm, alto mm)
PAN = [('Mentre credevo<br>di crescerli,<br>mi stavano<br>ricrescendo.', 58, 150, 74), ('Torno<br>al giardino.', 88, 190, 40),
       ('Non era la diga<br>che crollava.<br>Era il fiume<br>che tornava.', 66, 220, 30), ('E io, ancora,<br>sto imparando<br>a tenerle.', 58, 150, 92),
       ('Le eredità invisibili<br>non si tramandano<br>una volta sola.', 60, 215, 34)]
for i in range(5):
    im = Image.open(P('img', f'p{i}.png')).convert('RGB'); w, h = im.size; nw = round(h * 420 / 297)
    im = im.crop((w - nw, 0, w, h)).point([round(255 * (v / 255) ** .84) for v in range(256)] * 3)   # taglio a sinistra, toni medi più chiari per la stampa
    im.save(P('lavoro', f'f{i}.jpg'), quality=95, subsampling=0)
pg = ''.join(f'<section style="background-image:url(lavoro/f{i}.jpg)"><i class="v"></i><p style="font-size:{c}pt;width:{l}mm;top:{a}mm">{t}</p><footer>Eredità Invisibili<span>Achille Pagliaro</span></footer></section>' for i, (t, c, l, a) in enumerate(PAN))
open(P('pannelli.html'), 'w').write(f'''<!doctype html><meta charset="utf-8"><title>Eredità Invisibili, cinque pannelli A3</title><style>
@font-face{{font-family:C;font-weight:300 700;src:url("font/CormorantGaramond[wght].ttf")}}@page{{size:420mm 297mm;margin:0}}*{{margin:0;padding:0;box-sizing:border-box}}
section{{position:relative;width:420mm;height:297mm;background-size:cover;overflow:hidden;page-break-after:always;color:#F3F6F8;font-family:C}}section:last-child{{page-break-after:auto}}
.v{{position:absolute;inset:0;background:linear-gradient(90deg,rgba(9,21,33,.5),rgba(9,21,33,.22) 34%,rgba(9,21,33,0) 52%)}}
p{{position:absolute;left:24mm;line-height:1.1;font-weight:600;white-space:nowrap}}footer{{position:absolute;left:24mm;bottom:20mm;font-size:25pt;font-weight:600;line-height:1.25}}footer span{{display:block;font-size:19pt;font-weight:500}}</style>{pg}''')
open(P('lavoro', 'r.js'), 'w').write('''const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage();await p.goto('file://%s');await p.evaluate(()=>document.fonts.ready);
await p.pdf({path:'%s',width:'420mm',height:'297mm',printBackground:true,preferCSSPageSize:true});await b.close()})()''' % (P('pannelli.html'), P('output', 'Eredita_Invisibili_5_pannelli_A3.pdf')))
subprocess.run(['node', P('lavoro', 'r.js')], check=True)
# versione per la copisteria: tutto immagine a 300 dpi, nessun carattere da incorporare
subprocess.run(['pdftoppm', '-r', '300', '-jpeg', '-jpegopt', 'quality=94', P('output', 'Eredita_Invisibili_5_pannelli_A3.pdf'), P('output', 'pannello')], check=True, stderr=subprocess.DEVNULL)
g = [Image.open(P('output', f'pannello-{i}.jpg')).convert('RGB').resize((4961, 3508)) for i in range(1, 6)]
g[0].save(P('output', 'Eredita_Invisibili_5_pannelli_A3.pdf'), save_all=True, append_images=g[1:], resolution=300, quality=94)
