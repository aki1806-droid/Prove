"""Schermata finale della versione provinciale: titolo del pacchetto (S09A) e referenti di tutti i territori
(metodo/REFERENTI-CISL-FP.md).   python3 crea_referenti.py  ->  grafiche/S09A_referenti.jpg"""
import os
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont, ImageFilter
T = 'montaggio/font'; os.makedirs(T, exist_ok=True)
for w in ('800', '900'):
    if not os.path.exists(f'{T}/m{w}.ttf'):
        f = TTFont(f'../strumenti/leggende/font/montserrat-latin-{w}-normal.woff2'); f.flavor = None; f.save(f'{T}/m{w}.ttf')
F = lambda s, w='800': ImageFont.truetype(f'{T}/m{w}.ttf', s)
im = Image.open('grafiche/S09A.jpg').convert('RGB')
low = im.crop((0, 700, 1080, 1920)).filter(ImageFilter.GaussianBlur(40))
im.paste(Image.blend(low, Image.new('RGB', low.size, (8, 12, 26)), 0.55), (0, 700))
d = ImageDraw.Draw(im)
VERDE = (0, 122, 58); SCURO = (1, 86, 45); NERO = (20, 24, 32); GRIGIO = (80, 88, 96); BIANCO = (252, 251, 246); GIALLO = (255, 204, 0)
x0, x1 = 48, 1032; y = 730; COL = 470
d.rounded_rectangle((x0, y, x1, y + 72), 14, fill=VERDE); d.text((x0 + 26, y + 16), 'PER INFORMAZIONI · I TUOI REFERENTI', font=F(34), fill='white'); y += 90


def persona(x, y, nome, num):
    d.text((x, y + 9), nome, font=F(23), fill=GRIGIO); d.text((x + d.textlength(nome, font=F(23)) + 10, y), num, font=F(34), fill=NERO)


def blocco(y, titolo, righe, extra=None):
    h = 64 + len(righe) * 54 + (46 if extra else 0) + 12
    d.rounded_rectangle((x0, y, x1, y + h), 16, fill=BIANCO); d.text((x0 + 26, y + 18), titolo, font=F(30, '900'), fill=SCURO)
    yy = y + 66
    for r in righe:
        for k, (nome, num) in enumerate(r):
            persona(x0 + 26 + k * COL, yy, nome, num)
        yy += 54
    if extra:
        d.text((x0 + 26, yy + 2), extra, font=F(30), fill=SCURO)
    return y + h + 18


y = blocco(y, 'AOUP PADOVA', [[('Achille Pagliaro', '391 127 1018')], [('Giovanna Vullo', '389 928 5301')]], 'cisl.fp@aopd.veneto.it')
y = blocco(y, 'ULSS 6 EUGANEA', [[('Fabio Turato', '335 686 5715'), ('Brenda Bergo', '339 313 5967')],
                                 [('Emiliano Bedon', '346 743 0752'), ('Alessandro Piovan', '335 746 9671')]])
w2 = (x1 - x0 - 18) // 2
for i, (t, n, num) in enumerate((('ULSS 5 POLESANA', 'Carlo Cogo', '335 109 9506'), ('IOV', 'Fabio Turato', '335 686 5715'))):
    a = x0 + i * (w2 + 18); d.rounded_rectangle((a, y, a + w2, y + 140), 16, fill=BIANCO)
    d.text((a + 26, y + 18), t, font=F(30, '900'), fill=SCURO); d.text((a + 26, y + 64), n, font=F(23), fill=GRIGIO)
    d.text((a + 26, y + 92), num, font=F(34), fill=NERO)
y += 162
d.rounded_rectangle((x0, y, x0 + 380, y + 60), 30, fill=VERDE); d.text((x0 + 28, y + 13), 'ISCRIVITI A CISL FP', font=F(30), fill='white')
d.text((x0 + 412, y + 13), 'fp.padova.rovigo@cisl.it', font=F(33), fill=GIALLO)
print('fine pannello', y + 60)
im.save('grafiche/S09A_referenti.jpg', quality=94)
