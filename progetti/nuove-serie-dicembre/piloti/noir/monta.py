"""Noir di corsia, pilota: «La donna che non prese le ferie». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Noir_01_La_donna_che_non_prese_le_ferie_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratore Roberto (32vqZVYOe7sQVGys0soJ) e chiusura Achille nuovo 1, tutte e due con atempo 1,12.
L'audio dell'avatar è stato caricato già accelerato. Bianco e nero; l'unico colore è il rosso dei timbri.
La pioggia è un rumore generato con ffmpeg, sotto tutto il racconto."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from comune import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
F = R + 'font/'
GLOOCK = lambda s: ImageFont.truetype(F + 'Gloock-Regular.ttf', s)
MAC = lambda s: ImageFont.truetype(F + 'IBMPlexMono-Regular.ttf', s)
MAC_B = lambda s: ImageFont.truetype(F + 'IBMPlexMono-Bold.ttf', s)
CORS = lambda s: ImageFont.truetype(F + 'IBMPlexSerif-Italic.ttf', s)
BIANCO, NERO, ROSSO, CARTA_C = (240, 238, 232), (20, 20, 20), (196, 28, 32), (228, 224, 212)

T_ACH = 39.2
DUR = 49.3
SC = [(0, 6.1, '1'), (6.1, 14.65, '2'), (14.65, 21.2, '3'), (21.2, 28.45, '4'), (28.45, 33.8, '5'), (33.8, 39.0, '6'), (39.0, DUR, 'fine')]


def bianco(s, f, col=BIANCO): return testo(s, f, col, alone=(0, 0, 0))


def scheda(righe, seed, larg=None, inclin=0, pad=(46, 22)):
    """cartoncino d'archivio battuto a macchina"""
    return ruota(su_carta(pila(righe, gap=-6, allinea='l'), seed, pad=pad, larg=larg, fondo=CARTA_C, macchia=(200, 196, 184),
                          bruciato=(120, 116, 108), frast=3), inclin)


def timbro(s, n=64, inclin=-6):
    t = testo(s, MAC_B(n), ROSSO)
    im = Image.new('RGBA', (t.width + 40, t.height + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((4, 4, im.width - 5, im.height - 5), fill=CARTA_C + (235,), outline=ROSSO + (255,), width=6); im.alpha_composite(t, (20, 8))
    return ruota(im, inclin)


rv = Reel(R, SC, DUR, T_ACH, 'Noir_01_La_donna_che_non_prese_le_ferie_9x16.mp4', musica_db=-19, sfx_db=-14, flash=(255, 255, 255),
          alone=(255, 255, 255), logo=logo_su_carta(180, fondo=CARTA_C, bordo=None), logo_pos=lambda t: (W - 204, 18) if t >= 6.1 else None)
el = rv.el

# S1 0 - 6.1  pioggia su Padova
el(bianco('NOIR', GLOOCK(190)), 540, 330, 0.3, ing='slam')
el(bianco('DI CORSIA', GLOOCK(96)), 540, 470, 0.7, ing='slam')
el(scheda([testo('FASCICOLO N. 1', MAC_B(40), NERO), testo('La donna che non', CORS(54), NERO), testo('prese le ferie', CORS(54), NERO)], 1, inclin=-2),
   540, 1620, 2.3, ing='vola')
# S2 6.1 - 14.65  il problema
el(scheda([testo('IL PROBLEMA:', MAC_B(46), NERO), testo('le ferie.', CORS(70), NERO)], 2, inclin=2), 380, 330, 7.85, ing='vola')
el(bianco('Non le prendeva da mesi.', CORS(58)), 540, 560, 9.3, ing='scrivi')
el(timbro('IL BUCO HA SEMPRE', 50, -5), 540, 1560, 12.5, ing='slam')
el(timbro('IL SUO NOME', 76, -5), 540, 1690, 13.5, ing='slam')
# S3 14.65 - 21.2  il caso
el(bianco('Nessun colpevole in vista.', CORS(60)), 540, 300, 16.35, ing='scrivi')
el(scheda([testo('Solo un sistema che funziona…', MAC(42), NERO)], 3), 540, 1560, 18.2, ing='srotola')
el(timbro('…FINCHÉ QUALCUNO NON SI ROMPE', 44, 3), 540, 1720, 19.5, ing='slam')
# S4 21.2 - 28.45  per iscritto?
el(bianco('Per iscritto?', GLOOCK(110)), 600, 1240, 22.95, ing='slam')
for i, (s, t) in enumerate([('sempre a voce,', 25.15), ('sempre in corridoio,', 26.35), ('sempre all’ultimo.', 27.45)]):
    el(scheda([testo(s, MAC(46), NERO)], 4 + i, inclin=(-2, 1, -1)[i], pad=(36, 14)), 540, 1450 + i * 140, t, ing='vola')
# S5 28.45 - 33.8  la prima regola
el(timbro('PRIMA REGOLA DEL MESTIERE', 46, -3), 540, 330, 29.2, ing='slam')
el(scheda([testo('Quello che non è scritto,', CORS(60), NERO), testo('per gli altri', CORS(60), NERO), testo('non è mai successo.', GLOOCK(74), ROSSO)],
          8, larg=940), 540, 1560, 30.45, ing='srotola')
# S6 33.8 - 39.0  l'uscita nella pioggia
el(bianco('Non era la soluzione.', CORS(62)), 540, 300, 35.9, ing='scrivi')
el(bianco('Era l’inizio delle indagini.', GLOOCK(70)), 540, 420, 37.2, ing='scrivi')
# FINE 39.0 - DUR  Achille
el(scheda([testo('Le ferie non si conquistano', CORS(52), NERO), testo('in corridoio.', GLOOCK(80), NERO)], 9, inclin=-2), 470, 330, T_ACH + 3.2, ing='vola')


def contatti():
    righe = [testo('CISL FP · SANITÀ AOUP PADOVA', MAC_B(36), NERO)]
    for n, t in CONTATTI: righe.append(testo(f'{n} · {t}', MAC(42), NERO))
    righe.append(testo(MAIL, MAC_B(42), ROSSO))
    return scheda(righe, 10, larg=960, pad=(50, 26))
el(contatti(), 540, 740, T_ACH + 5.6, ing='srotola')
el(timbro('APRIAMO IL FASCICOLO INSIEME', 46, -4), 540, 990, T_ACH + 7.3, ing='slam')
el(bianco(MOTTO, CORS(38)), 470, 120, 39.1)
el(logo_su_carta(170, fondo=CARTA_C, bordo=None), 980, 110, 39.1)


def fondo_fine():
    M = rv.M
    run('ffmpeg', '-v', 'error', '-y', '-ss', 4, '-i', rv.L + 'clip/1.mp4', '-frames:v', 1, '-vf',
        'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920,hue=s=0', M + 'f1.png')
    b = Image.open(M + 'f1.png').convert('RGB').filter(ImageFilter.GaussianBlur(10))
    Image.blend(b, Image.new('RGB', (W, H), (10, 10, 10)), 0.25).save(M + 'fondo_fine.png')
rv.fondo_fine = fondo_fine

if __name__ == '__main__':
    if 'anteprima' not in sys.argv and 'prova' not in sys.argv:
        rv.fondo = (lambda f: (lambda: f(colore='hue=s=0,eq=contrast=1.08')))(rv.fondo)   # tutto in bianco e nero
    rv.main(sfx='audio/pagina.wav', voci_extra=[('audio/pioggia.wav', 0.0)])
