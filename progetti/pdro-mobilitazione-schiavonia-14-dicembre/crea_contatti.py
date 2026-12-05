"""Scheda contatti della chiusura per la sola ULSS 6 Euganea (metodo/REFERENTI-CISL-FP.md): al posto della scheda del
pacchetto (Achille e Giovanna, referenti AOUP) i quattro delegati ULSS 6 e la mail provinciale.
    python3 crea_contatti.py  ->  grafiche/S10A_ulss6.jpg  (e i font PDROSub per i sottotitoli)"""
import os
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
T = 'montaggio/font'; os.makedirs(T, exist_ok=True)
for w in ('800', '900'):
    p = f'{T}/m{w}.ttf'
    if not os.path.exists(p):
        f = TTFont(f'../strumenti/leggende/font/montserrat-latin-{w}-normal.woff2'); f.flavor = None
        for n in f['name'].names:   # nome di famiglia che libass riconosce senza ambiguità
            if n.nameID in (1, 4, 16):
                n.string = f'PDROSub{w}' if w == '900' else 'PDROSub'
        f.save(p)
F = lambda s, w='800': ImageFont.truetype(f'{T}/m{w}.ttf', s)
im = Image.open('grafiche/S10A.jpg').convert('RGB'); d = ImageDraw.Draw(im)
VERDE = (0, 122, 58); SCURO = (1, 86, 45); NERO = (20, 24, 32); GRIGIO = (80, 88, 96); BIANCO = (255, 255, 255)
x0, x1, y0, y1 = 60, 1020, 894, 1494
d.rectangle((x0, y0, x1, y1), fill=BIANCO)
d.rectangle((x0, y0, x1, y0 + 96), fill=VERDE)
d.text((x0 + 30, y0 + 26), 'PER INFORMAZIONI · ULSS 6 EUGANEA', font=F(40, '900'), fill='white')
P = [('Fabio Turato', '335 686 5715'), ('Brenda Bergo', '339 313 5967'),
     ('Emiliano Bedon', '346 743 0752'), ('Alessandro Piovan', '335 746 9671')]
for i, (nome, num) in enumerate(P):
    x = x0 + 30 + (i % 2) * 480; y = y0 + 130 + (i // 2) * 140
    d.text((x, y), nome, font=F(32), fill=GRIGIO); d.text((x, y + 44), num, font=F(52, '900'), fill=NERO)
d.line((x0 + 30, y0 + 418, x1 - 30, y0 + 418), fill=(205, 208, 212), width=3)
d.text((x0 + 30, y0 + 452), 'fp.padova.rovigo@cisl.it', font=F(46), fill=SCURO)
im.save('grafiche/S10A_ulss6.jpg', quality=94)
print('ok')
