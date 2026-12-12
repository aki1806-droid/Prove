"""Carosello di citazioni dall'intervista (1080x1350, Instagram e Facebook): frasi vere di Achille, immagini ChatGPT.
    python3 carosello.py  ->  output/Carosello_intervista_1..8.jpg"""
import numpy as np
from grafica import *
W, H = 1080, 1350
CIT = [('mano', 'Quando le persone soffrono hanno una necessità assoluta: quella di essere ascoltate.'),
       ('ascolto', 'Non è tanto importante dire la cosa giusta, ma esserci. Essere presenti.'),
       ('mappa', 'Ognuno di noi ha la sua mappa interiore, e deve ricercarla.'),
       ('eredita', 'Erano loro che stavano insegnando a me.'),
       ('silenzio', 'Non esiste la parola giusta: tutte le parole sono giuste, tutti i silenzi sono giusti.'),
       ('lettura', "Non c'è bisogno di accademia: c'è bisogno di essere predisposti ad ascoltare.")]
TEMA = {'mano': 'sul lavoro di infermiere', 'ascolto': 'sul lavoro di infermiere', 'mappa': 'su «Mappe Silenziose»',
        'eredita': 'sui figli, in «Eredità Invisibili»', 'silenzio': 'su «La Parola Giusta»', 'lettura': 'il consiglio'}
def fondo(nome, buio=(0.25, 0.92)):
    im = Image.open(P('img', nome + '.png')).convert('RGB'); s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H)).convert('RGBA')
    a = np.zeros((H, W, 4), np.uint8); y = np.arange(H) / H
    a[..., 3] = (np.clip(buio[0] + (buio[1] - buio[0]) * np.clip((y - 0.25) / 0.6, 0, 1), 0, 1) * 255).astype(np.uint8)[:, None]
    im.alpha_composite(Image.fromarray(a, 'RGBA')); return im
def a_capo(testo, f, larg):
    righe, r = [], ''
    for p in testo.split():
        if f.getlength((r + ' ' + p).strip()) > larg and r: righe.append(r); r = p
        else: r = (r + ' ' + p).strip()
    return righe + [r]
def centra(im, el, y): im.alpha_composite(el, (int(W / 2 - el.width / 2), int(y)))
TEST = etichetta("RADIO STORYTIME · L'INTERVISTA", 30, fg=BIANCO, bg=ROSSO)
N = len(CIT) + 2
def numero(im, k): im.alpha_composite(scritta(f'{k}/{N}', F('m8', 30), (220, 220, 230), stroke=3), (W - 110, 60))

def copertina_slide():
    im = fondo('E_microfono', (0.2, 0.9)); centra(im, TEST, 70)
    centra(im, scritta('6 frasi', F('m9', 150), AMBRA, stroke=8), 760)
    centra(im, scritta("dall'intervista", F('m9', 92), BIANCO, stroke=7), 930)
    centra(im, scritta('Achille Pagliaro a Radio StoryTime', F('m8', 42), CREMA, stroke=4), 1070)
    centra(im, scritta('scorri  »', F('m8', 38), BIANCO, stroke=4), 1200); numero(im, 1); return im
def citazione(k, nome, frase):
    im = fondo(nome); centra(im, TEST, 70); numero(im, k)
    f = F('m8', 68 if len(frase) < 70 else 60); righe = a_capo(frase, f, 900)
    asc, disc = f.getmetrics(); lh = asc + disc + 8; y0 = 1150 - len(righe) * lh
    im.alpha_composite(scritta('“', F('m9', 220), AMBRA), (70, y0 - 230))
    d = ImageDraw.Draw(im)
    for j, r in enumerate(righe): d.text((90, y0 + j * lh + asc), r, font=f, fill=BIANCO, anchor='ls', stroke_width=4, stroke_fill=NERO)
    d.text((90, 1215), '— Achille Pagliaro', font=F('m9', 42), fill=AMBRA, anchor='ls', stroke_width=3, stroke_fill=NERO)
    d.text((92, 1265), TEMA[nome], font=F('im', 32), fill=CREMA, anchor='ls', stroke_width=2, stroke_fill=NERO)
    return im
def chiusura():
    im = Image.new('RGBA', (W, H), NOTTE + (255,)); centra(im, TEST, 70); numero(im, N)
    for j in range(3): im.alpha_composite(ombra(copertina(j, 400, 280), r=14), (int(W / 2 + (j - 1) * 320 - 168), 230 + (30 if j == 1 else 0) - 28))
    centra(im, scritta('Achille Pagliaro', F('m9', 84), BIANCO), 780)
    centra(im, scritta('laparolagiusta.it', F('m9', 60), AMBRA), 900)
    centra(im, scritta('Quale frase ti è rimasta dentro?', F('m8', 44), CREMA), 1060)
    centra(im, scritta('Scrivila nei commenti', F('im', 38), (200, 205, 220)), 1130)
    return im
if __name__ == '__main__':
    import os; os.makedirs(P('output'), exist_ok=True)
    sl = [copertina_slide()] + [citazione(k + 2, n, f) for k, (n, f) in enumerate(CIT)] + [chiusura()]
    for k, s in enumerate(sl, 1): s.convert('RGB').save(P('output', f'Carosello_intervista_{k}.jpg'), quality=92)
    prov = Image.new('RGB', (270 * 4, 338 * 2))
    for k, s in enumerate(sl): prov.paste(s.convert('RGB').resize((270, 338)), ((k % 4) * 270, (k // 4) * 338))
    prov.save(P('lavoro', 'check_carosello.jpg')); print('ok', len(sl))
