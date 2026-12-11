"""Immagini dei post del 12/12: carosello 1080×1350 (4 slide) e quadrata 1080×1080 per Facebook.
    python3 post_immagini.py  ->  output/Carosello_radio_1..4.png, output/Quadrata_radio_1080.png"""
import numpy as np
from grafica import *

def riempi(nome, W, H, ay=0.5):
    im = Image.open(P('img', nome)).convert('RGB')
    s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x, y = (im.width - W) // 2, int((im.height - H) * ay)
    return im.crop((x, y, x + W, y + H)).convert('RGBA')

def velo(W, H, da, a, alfa=235, col=NOTTE):
    g = np.clip((np.arange(H) - da) / max(a - da, 1), 0, 1)
    v = np.zeros((H, W, 4), np.uint8); v[..., :3] = col; v[..., 3] = (g * alfa).astype(np.uint8)[:, None]
    return Image.fromarray(v, 'RGBA')

def sfondo(W, H):
    a = np.linspace(0, 1, H)[:, None, None]
    return Image.fromarray((np.array((30, 40, 72))[None, None] * (1 - a) + np.array((8, 10, 20))[None, None] * a)
                           .repeat(W, 1).astype(np.uint8), 'RGB').convert('RGBA')

def centra(L, im, cx, y): L.alpha_composite(im, (int(cx - im.width / 2), int(y)))

def numero(L, n, tot=4):
    centra(L, scritta(f'{n}/{tot}', F('i', 28), (200, 205, 220)), L.width - 70, 40)

W, H = 1080, 1350
def slide1():
    L = riempi('E_microfono.png', W, H, 0.6); L.alpha_composite(velo(W, H, 300, 0, 200))
    L.alpha_composite(on_air(40), (50, 50)); numero(L, 1)
    centra(L, etichetta('OGGI · SABATO 12/12', 60, rot=-2), W / 2, 150)
    centra(L, scritta('Sono', F('m9', 150), BIANCO, stroke=4, sf=NOTTE), W / 2, 290)
    centra(L, scritta('in radio', F('m9', 150), AMBRA, stroke=4, sf=NOTTE), W / 2, 450)
    centra(L, scritta('StoryTime · Radio Canale Italia', F('i', 44), CREMA, stroke=3, sf=NOTTE), W / 2, 640)
    L.alpha_composite(velo(W, H, 1150, 1350, 150))
    centra(L, etichetta('DALLE 10 ALLE 24', 64, fg=BIANCO, bg=ROSSO, rot=2), W / 2, 1150)
    return L

def slide2():
    L = sfondo(W, H); L.alpha_composite(on_air(40), (50, 50)); numero(L, 2)
    centra(L, scritta('Ti racconto', F('m9', 84), BIANCO), W / 2, 170)
    centra(L, scritta('i miei libri', F('m9', 84), AMBRA), W / 2, 280)
    nomi = [('Il Volo', 'delle Radici'), ('Mappe', 'Silenziose'), ('Eredità', 'Invisibili')]
    for j in range(3):
        b = ombra(copertina(j, 470, 300), r=14); cx = W / 2 + (j - 1) * 340
        centra(L, b, cx, 470 + (40 if j == 1 else 0))
        for k, t in enumerate(nomi[j]):
            centra(L, scritta(t, F('m8', 38), CREMA), cx, 1040 + (40 if j == 1 else 0) + k * 50)
    centra(L, scritta('Achille Pagliaro', F('im', 36), (200, 205, 220)), W / 2, 1230)
    return L

def slide3():
    L = riempi('F_parole.png', W, H, 0.4); L.alpha_composite(velo(W, H, 600, 1000, 240))
    L.alpha_composite(on_air(40), (50, 50)); numero(L, 3)
    centra(L, etichetta("E PARLO DELL'IMPORTANZA DELLA", 40, rot=-2), W / 2, 830)
    centra(L, etichetta('COMUNICAZIONE', 84, fg=BIANCO, bg=ROSSO, rot=1), W / 2, 920)
    centra(L, scritta('Perché le parole giuste', F('m9', 60), BIANCO), W / 2, 1100)
    centra(L, scritta('avvicinano le persone.', F('m9', 60), AMBRA), W / 2, 1180)
    return L

def slide4():
    L = sfondo(W, H); L.alpha_composite(on_air(40), (50, 50)); numero(L, 4)
    centra(L, scritta('Come ascoltarmi', F('m9', 84), BIANCO), W / 2, 150)
    centra(L, etichetta('OGGI DALLE 10 ALLE 24', 48, rot=-1), W / 2, 280)
    PASSI = [('1', 'Vai su', 'canaleitalia.it/radio'), ('2', 'Clicca su', '«Ascolta Radio StoryTime»'),
             ('3', 'Scegli la regione', 'Lombardia'), ('4', 'Premi', 'Play')]
    for i, (n, a, b) in enumerate(PASSI):
        c = Image.new('RGBA', (920, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
        d.rounded_rectangle((0, 0, 919, 149), 28, fill=(255, 255, 255, 245))
        d.ellipse((24, 25, 124, 125), fill=ROSSO + (255,)); d.text((74, 75), n, font=F('m9', 56), fill=BIANCO, anchor='mm')
        d.text((156, 48), a, font=F('im', 32), fill=(90, 96, 110), anchor='lm')
        d.text((156, 100), b, font=F('m9', 46 if len(b) < 24 else 40), fill=NOTTE, anchor='lm')
        centra(L, ombra(c, r=10), W / 2, 400 + i * 185)
    centra(L, scritta('gli interventi sono in ordine alfabetico', F('im', 32), (200, 205, 220)), W / 2, 1150)
    centra(L, scritta('Accendi la radio: ti aspetto!', F('m9', 54), AMBRA), W / 2, 1220)
    return L

def quadrata():
    S = 1080; L = riempi('F_parole.png', S, S, 0.5); L.alpha_composite(velo(S, S, 250, 700, 240))
    L.alpha_composite(on_air(36), (44, 44))
    centra(L, scritta('Le parole giuste', F('m9', 92), BIANCO), S / 2, 560)
    centra(L, scritta('avvicinano le persone.', F('m9', 72), AMBRA), S / 2, 675)
    centra(L, etichetta('OGGI IN RADIO · DALLE 10 ALLE 24', 40, fg=BIANCO, bg=ROSSO, rot=-1), S / 2, 800)
    centra(L, scritta('StoryTime su canaleitalia.it/radio · regione Lombardia', F('i', 32), CREMA), S / 2, 920)
    centra(L, scritta('Achille Pagliaro', F('im', 30), (200, 205, 220)), S / 2, 985)
    return L

for i, f in enumerate([slide1, slide2, slide3, slide4], 1):
    f().convert('RGB').save(P('output', f'Carosello_radio_{i}.jpg'), quality=92)
quadrata().convert('RGB').save(P('output', 'Quadrata_radio_1080.jpg'), quality=92)
print('ok')
