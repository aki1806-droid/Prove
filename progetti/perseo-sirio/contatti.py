"""Porta il volantino grezzo a 2048x3072 e scrive i contatti provinciali nella fascia verde in basso.
    python3 contatti.py  -> img/Volantino_Perseo_Sirio_CISL_FP.png (+ .jpg)"""
import os
from PIL import Image, ImageDraw, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__))
INTER = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
INTERB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
GIALLO, BIANCO, VERDE = (255, 214, 0), (255, 255, 255), (8, 68, 38)

im = Image.open(f'{QUI}/img/volantino_grezzo.png').convert('RGB').resize((2048, 3072), Image.LANCZOS)
d = ImageDraw.Draw(im)
Y0 = 2842                      # inizio della fascia verde lasciata vuota (1418 x 2 = 2836)
d.rectangle([0, Y0, 2048, 3072], fill=VERDE)
d.rectangle([0, Y0, 2048, Y0 + 8], fill=GIALLO)

RIGHE = [
    (INTERB, 40, GIALLO, 'Prima di decidere, chiedi a noi  ·  fp.padova.rovigo@cisl.it'),
    (INTER, 31, BIANCO, 'AOUP Padova: Achille 391 127 1018  ·  Giovanna Vullo 389 928 5301  ·  ULSS 5 Polesana: Carlo Cogo 335 109 9506'),
    (INTER, 31, BIANCO, 'ULSS 6 Euganea e IOV: Fabio Turato 335 686 5715  ·  Brenda Bergo 339 313 5967'),
    (INTER, 31, BIANCO, 'ULSS 6 Euganea: Emiliano Bedon 346 743 0752  ·  Alessandro Piovan 335 746 9671'),
]
y = Y0 + 26
for f, s, col, t in RIGHE:
    fo = ImageFont.truetype(f, s)
    w = d.textlength(t, font=fo)
    d.text(((2048 - w) / 2, y), t, font=fo, fill=col)
    y += s + (20 if s > 35 else 12)
print('ultima riga finisce a', y, 'su 3072')
out = f'{QUI}/img/Volantino_Perseo_Sirio_CISL_FP'
im.save(out + '.png'); im.save(out + '.jpg', quality=92)
print(out)
