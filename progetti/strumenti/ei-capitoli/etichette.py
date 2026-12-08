"""Etichette dei frame S02A/S03A rifatte in trasparenza per le foto animate: python3 etichette.py
«EREDITÀ INVISIBILI» in alto a sinistra, il capitolo in alto a destra, filetto oro e titolo corsivo in basso a sinistra,
con le stesse posizioni del frame del pacchetto; sfumatura scura in basso (come nel frame) e leggera in alto.
Scrive lavoro/etichette/NN.png (1920×1080 RGBA)."""
import json, glob, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
D = os.path.dirname(os.path.abspath(__file__)); F = D + '/font/'
PK = '/home/user/Prove/progetti/ei-capitoli/pacchetti/'; OUT = '/home/user/Prove/progetti/ei-capitoli/lavoro/etichette/'
os.makedirs(OUT, exist_ok=True)
ORO = (195, 153, 81); CREMA = (246, 243, 234)
caps = ImageFont.truetype(F + 'playfair-display-latin-700-normal.woff', 25)
tit = ImageFont.truetype(F + 'playfair-display-latin-600-italic.woff', 35)
for d in sorted(glob.glob(PK + 'EI_*')):
    n = os.path.basename(d)[3:5]; b = json.load(open(d + '/blocchi.json'))
    a = np.zeros((1080, 1920), np.float32); y = np.arange(1080)
    a += np.clip((y - 760) / 320, 0, 1)[:, None] ** 1.3 * 0.55      # sfumatura in basso
    a += np.clip((170 - y) / 170, 0, 1)[:, None] ** 1.5 * 0.30      # velo in alto, per leggere le etichette
    im = Image.new('RGBA', (1920, 1080)); im.putalpha(Image.fromarray((a * 255).astype(np.uint8)))
    testo = Image.new('RGBA', (1920, 1080)); g = ImageDraw.Draw(testo)
    g.text((80, 80), 'EREDITÀ INVISIBILI', font=caps, fill=ORO, anchor='lm')
    g.text((1840, 80), b['capitolo'], font=caps, fill=ORO, anchor='rm')
    g.line((80, 968, 150, 968), fill=ORO, width=2)
    g.text((170, 970), b['titolo'].replace("'", '’'), font=tit, fill=CREMA, anchor='lm')
    ombra = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); ombra.putalpha(testo.getchannel('A').filter(ImageFilter.GaussianBlur(4)).point(lambda v: int(v * 0.6)))
    im = Image.alpha_composite(im, ombra); im = Image.alpha_composite(im, testo)
    im.save(f'{OUT}{n}.png'); print(n, b['capitolo'], b['titolo'])
