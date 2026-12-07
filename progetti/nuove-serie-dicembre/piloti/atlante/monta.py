"""Atlante delle terre di corsia, pilota: «L'Isola del Part-time». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Atlante_03_Isola_del_Part-time_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg (grafica sopra le immagini fisse)
Voci eleven_v4 (narratore Tommaso Eramo, chiusura Achille nuovo 1) con atempo 1,12, tempi già divisi.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from comune import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
F = R + 'font/'
SC_ = lambda s: ImageFont.truetype(F + 'IMFeENsc28P.ttf', s)
FELL = lambda s: ImageFont.truetype(F + 'IMFeENrm28P.ttf', s)
FELL_I = lambda s: ImageFont.truetype(F + 'IMFeENit28P.ttf', s)
MANO = lambda s: ImageFont.truetype(F + 'LaBelleAurore.ttf', s)
SEPPIA, INK, ROSSO, VERDE, MARE, CARTA_C = (92, 60, 32), (44, 32, 22), (156, 46, 32), (62, 110, 64), (34, 72, 104), (236, 222, 188)
CREMA = (250, 240, 214)

T_ACH = 40.4
DUR = 51.2
SC = [(0, 4.8, '1'), (4.8, 12.3, '2'), (12.3, 20.2, '3'), (20.2, 27.25, '4'), (27.25, 33.55, '5'), (33.55, 40.1, '6'), (40.1, DUR, 'fine')]


def filetto(d, pad, w, h):
    d.rectangle((pad + 12, pad + 12, pad + w - 12, pad + h - 12), outline=SEPPIA + (255,), width=3)
    d.rectangle((pad + 20, pad + 20, pad + w - 20, pad + h - 20), outline=SEPPIA + (150,), width=1)


def foglio(w, h, seed, bordo=True, frast=4):
    return carta(w, h, seed, fondo=CARTA_C, macchia=(212, 190, 146), bruciato=(110, 74, 40), bordo=filetto if bordo else None, frast=frast)


def nota(righe, seed, larg=None, pad=(48, 22), inclin=0, bordo=True):
    return ruota(su_carta(pila(righe), seed, pad=pad, larg=larg, fondo=CARTA_C, macchia=(212, 190, 146), bruciato=(110, 74, 40),
                          bordo=filetto if bordo else None), inclin)


def bollo(n):
    im = Image.new('RGBA', (96, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 92, 92), fill=ROSSO + (255,)); d.ellipse((12, 12, 84, 84), outline=CREMA + (255,), width=2)
    d.text((48, 46), n, font=FELL(58), fill=CREMA, anchor='mm'); return im


def voce_legenda(n, s):
    t = testo(s, FELL_I(58), INK); b = bollo(n)
    im = Image.new('RGBA', (b.width + 20 + t.width, max(b.height, t.height)), (0, 0, 0, 0))
    im.alpha_composite(b, (0, int((im.height - b.height) / 2))); im.alpha_composite(t, (b.width + 20, int((im.height - t.height) / 2) - 4)); return im


rv = Reel(R, SC, DUR, T_ACH, 'Atlante_03_Isola_del_Part-time_9x16.mp4', musica_db=-20, sfx_db=-10, flash=(255, 242, 214),
          logo=logo_su_carta(210, fondo=CARTA_C, bordo=None), logo_pos=lambda t: (12, 12) if t >= 4.8 else None)
el = rv.el

# S1 0 - 4.8  «Atlante delle terre di corsia. Tavola terza: l'Isola del Part-time.»
el(foglio(960, 470, 11), 540, 315, 0.1, ing='srotola')
el(testo('ATLANTE DELLE TERRE DI CORSIA', SC_(40), SEPPIA), 540, 175, 0.3, ing='scrivi')
el(testo('— Tavola III —', FELL_I(50), ROSSO), 540, 240, 1.95, ing='scrivi')
el(testo('L’Isola', FELL_I(122), INK), 540, 350, 3.15, ing='scrivi')
el(testo('del Part-time', FELL_I(88), VERDE), 540, 455, 3.6, ing='scrivi')
# S2 4.8 - 12.3  dove si trova
el(testo('MARE DELLE NOTTI', SC_(58), CREMA, alone=(10, 20, 50)), 690, 470, 5.9, ing='scrivi')
el(testo('a ovest del Mare delle Notti', FELL_I(50), CREMA, alone=(40, 20, 5)), 400, 660, 4.9, ing='scrivi')
el(nota([testo('ISOLA DEL PART-TIME', SC_(48), VERDE)], 21, pad=(36, 12)), 470, 820, 4.9, ing='pop')
el(testo('…sembra vicinissima', MANO(84), CREMA, alone=(40, 20, 5)), 560, 1230, 7.85, ing='scrivi')
el(nota([testo('Molti la guardano dalla riva', FELL_I(56), INK), testo('per anni, senza sapere', FELL_I(56), INK),
         testo('come arrivarci.', FELL_I(56), INK)], 22, larg=880), 540, 1690, 8.9, ing='slideR')
# S3 12.3 - 20.2  la rotta
el(nota([testo('LA ROTTA ESISTE', SC_(64), ROSSO), testo('ma non è segnata sulle carte di tutti', FELL_I(48), INK)], 31, larg=920), 540, 560, 12.4)
el(nota([testo('Legenda: bisogna conoscere', FELL_I(52), SEPPIA)], 32, larg=900, bordo=False), 540, 1240, 15.45, ing='srotola')
for i, (s, t) in enumerate([('i bandi', 16.25), ('le scadenze', 16.9), ('i posti disponibili', 17.7), ('chi decide gli approdi', 18.9)]):
    el(nota([voce_legenda(str(i + 1), s)], 33 + i, larg=760, pad=(40, 6), bordo=False), 540, 1390 + i * 128, t, ing='slideL')
# S4 20.2 - 27.25  chi parte da solo
el(testo('I naviganti che partono da soli…', FELL_I(58), CREMA, alone=(20, 15, 10)), 540, 300, 20.3, ing='scrivi')
el(nota([testo('TORNANO INDIETRO', SC_(70), ROSSO)], 41, pad=(44, 14)), 540, 440, 22.1, ing='slam')
for i, (s, t, g) in enumerate([('una domanda incompleta', 23.25, -5), ('un termine scaduto', 24.4, 4), ('una motivazione mai scritta', 25.6, -3)]):
    el(nota([testo(s, FELL_I(60), INK)], 42 + i, pad=(40, 16), inclin=g, bordo=False), 540 + (i - 1) * 60, 1300 + i * 175, t, ing='vola')
# S5 27.25 - 33.55  chi ce la fa
el(testo('Quelli che arrivano…', MANO(86), CREMA, alone=(40, 20, 5)), 540, 1290, 27.35, ing='scrivi')
el(nota([testo('qualcuno ha guardato la carta', FELL_I(60), INK), testo('con loro prima di salpare.', FELL_I(60), INK)], 51, larg=900),
   540, 1580, 30.3, ing='slideL')
# S6 33.55 - 40.1  nota del cartografo, scritta a mano sulla carta bianca
el(testo('Nota del cartografo', MANO(84), ROSSO), 560, 330, 33.65, ing='scrivi')
el(testo('Un’isola non è lontana', FELL_I(78), INK), 540, 520, 35.0, ing='scrivi')
el(testo('quando la conosci.', FELL_I(78), INK), 540, 615, 36.0, ing='scrivi')
el(testo('È lontana', FELL_I(92), VERDE), 540, 800, 37.3, ing='scrivi')
el(testo('quando nessuno te la indica.', FELL_I(78), INK), 540, 905, 38.0, ing='scrivi')
# FINE 40.1 - DUR  Achille
el(testo('Non partire senza mappa.', MANO(92), ROSSO), 540, 380, 45.8, ing='scrivi')
def contatti():
    p = foglio(940, 330, 61); d = ImageDraw.Draw(p)
    for i, (n, t) in enumerate(CONTATTI):
        d.text((90, 80 + i * 86), n, font=FELL_I(62), fill=INK); d.text((940 - 30, 84 + i * 86), t, font=SC_(56), fill=ROSSO, anchor='ra')
    d.line([(100, 262), (910, 262)], fill=SEPPIA, width=3)
    d.text((504, 310), MAIL, font=FELL(58), fill=MARE, anchor='mm'); return p
el(contatti(), 540, 700, 47.3, ing='srotola')
el(testo('guardiamo insieme bandi, tempi e domanda', FELL_I(48), INK), 540, 935, 47.9, ing='scrivi')
el(testo('Atlante delle terre di corsia · continua', FELL_I(44), SEPPIA), 540, 1030, 49.6, ing='scrivi')
el(testo(MOTTO, FELL_I(36), INK), 720, 110, 49.9)


def fondo_fine():
    M = rv.M
    run('ffmpeg', '-v', 'error', '-y', '-ss', 3, '-i', rv.L + 'clip/6.mp4', '-frames:v', 1, '-vf',
        'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'f6.png')
    b = Image.open(M + 'f6.png').convert('RGB').filter(ImageFilter.GaussianBlur(14))
    b = Image.blend(b, Image.new('RGB', (W, H), CARTA_C), 0.35).convert('RGBA')
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    for y in range(H): dg.line([(0, y), (W, y)], fill=(40, 26, 12, int(150 * max(0, (y / H - 0.55) / 0.45) ** 1.4)))
    Image.alpha_composite(b, g).convert('RGB').save(M + 'fondo_fine.png')
rv.fondo_fine = fondo_fine

if __name__ == '__main__':
    rv.main()
