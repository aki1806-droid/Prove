"""Il Libro pop-up, pilota: «Il cedolino». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Libro_popup_01_Il_cedolino_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: maestra Lea (V4hbKpM9VBIJ9lKaWBjM) e chiusura Achille nuovo 1, tutte e due con atempo 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale.
Il pilota resta generale: nessun codice o importo vero, solo le parti del cedolino."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from comune import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
F = R + 'font/'
TIT = lambda s: ImageFont.truetype(F + 'BricolageGrotesque-Bold.ttf', s)
LORA = lambda s: ImageFont.truetype(F + 'Lora-Regular.ttf', s)
LORA_I = lambda s: ImageFont.truetype(F + 'Lora-Italic.ttf', s)
MANO = lambda s: ImageFont.truetype(F + 'NothingYouCouldDo-Regular.ttf', s)
INK, BLU, ROSSO, VERDE, ARANCIO, GIALLO = (40, 36, 48), (36, 92, 170), (206, 52, 48), (46, 140, 84), (232, 120, 30), (250, 206, 70)
BIANCO = (252, 249, 240)

T_ACH = 38.9
DUR = 48.8
SC = [(0, 3.35, '1'), (3.35, 13.05, '2'), (13.05, 18.65, '3'), (18.65, 25.95, '4'), (25.95, 32.5, '5'), (32.5, 38.7, '6'), (38.7, DUR, 'fine')]
POP = []   # istanti dei cartoncini che saltano su: ognuno ha il suo «pop»


def cartoncino(righe, col=BIANCO, seed=1, larg=None, pad=(44, 20), inclin=0):
    """cartoncino colorato con l'ombra netta del sole: è il materiale del libro"""
    return ruota(su_carta(pila(righe, gap=-6), seed, pad=pad, larg=larg, fondo=col, macchia=col, bruciato=col, frast=1), inclin)


def linguetta(s, col, seed, inclin=0, n=54, testo_col=BIANCO):
    return cartoncino([testo(s, TIT(n), testo_col)], col=col, seed=seed, pad=(36, 12), inclin=inclin)


def pop(img, cx, cy, t, t_out=None, ing='pop'):
    POP.append(t); el(img, cx, cy, t, t_out, ing=ing)


rv = Reel(R, SC, DUR, T_ACH, 'Libro_popup_01_Il_cedolino_9x16.mp4', musica_db=-22, sfx_db=-12, flash=(255, 250, 235), alone=(255, 255, 255),
          logo=logo_su_carta(190, fondo=BIANCO, bordo=None), logo_pos=lambda t: (W - 214, 18) if t >= 3.35 else None)
el = rv.el

# S1 0 - 3.35  «Apriamo il libro. Pagina uno: il cedolino.»
el(linguetta('IL LIBRO POP-UP', ARANCIO, 1, -3, 46), 540, 230, 0.15, ing='vola')
pop(cartoncino([testo('Pagina 1', LORA_I(60), BLU), testo('Il cedolino', TIT(118), INK)], seed=2, pad=(56, 18)), 540, 400, 1.3)
# S2 3.35 - 13.05  in alto: chi sei
pop(linguetta('IN ALTO · CHI SEI', BLU, 3, 2), 520, 250, 3.45)
for i, (s, t, c) in enumerate([('matricola', 5.29, GIALLO), ('qualifica', 6.07, (244, 150, 150)), ('inquadramento', 6.79, (150, 210, 140))]):
    pop(linguetta(s, c, 4 + i, (-3, 2, -2)[i], 50, INK), (300, 760, 470)[i], (1620, 1620, 1760)[i], t)
el(linguetta('TIRA LA LINGUETTA', ROSSO, 8, -2, 44), 360, 400, 8.14, 9.5, ing='slideL')
pop(cartoncino([testo('Se qui c’è un dato sbagliato,', LORA(48), INK), testo('anche il resto può esserlo.', TIT(54), ROSSO)], seed=9, larg=920),
    540, 410, 9.5)
# S3 13.05 - 18.65  al centro: le competenze
pop(linguetta('AL CENTRO · LE COMPETENZE', VERDE, 10, -2, 50), 520, 250, 13.15)
el(cartoncino([testo('tutto quello che ti viene pagato', LORA_I(50), INK)], seed=11), 540, 1640, 15.5, ing='slideR')
pop(linguetta('voce per voce', GIALLO, 12, 3, 60, INK), 600, 1790, 17.2)
# S4 18.65 - 25.95  accanto: le trattenute
pop(linguetta('ACCANTO · LE TRATTENUTE', ROSSO, 13, 2, 50), 540, 250, 18.75)
for i, (s, t) in enumerate([('tasse', 20.4), ('contributi', 21.1), ('altre voci', 21.9)]):
    pop(linguetta(s, BIANCO, 14 + i, (-3, 2, -1)[i], 50, ROSSO), (230, 560, 870)[i], 410, t)
pop(cartoncino([testo('ogni pezzo ha', LORA_I(50), INK), testo('un NOME e un CODICE', TIT(60), INK)], seed=17), 540, 1700, 23.46)
# S5 25.95 - 32.5  in fondo: il netto
pop(linguetta('IN FONDO · IL NETTO', ARANCIO, 18, -2), 520, 250, 26.0)
el(cartoncino([testo('la pagina che tutti guardano…', MANO(62), INK)], seed=24, inclin=2), 540, 420, 29.2, ing='srotola')
pop(cartoncino([testo('è l’ultima,', TIT(80), INK), testo('non la prima.', TIT(80), ROSSO)], seed=19, inclin=-2), 540, 1660, 30.54, ing='slam')
# S6 32.5 - 38.7  la regola
pop(linguetta('REGOLA DA RICORDARE', BLU, 20, 0, 48), 540, 230, 33.86)
pop(cartoncino([testo('Il cedolino si legge', LORA(58), INK), testo('DALL’ALTO', TIT(130), BLU), testo('non dal fondo.', LORA_I(64), ROSSO)],
               seed=21, pad=(60, 24)), 540, 520, 35.29)
# FINE 38.7 - DUR  Achille
el(cartoncino([testo('Una voce non ti torna?', LORA_I(56), INK), testo('PORTACELO.', TIT(96), ROSSO)], seed=22, inclin=-2), 400, 330, T_ACH + 3.3, ing='slam')
el(testo('lo apriamo insieme, pagina per pagina', MANO(56), INK, alone=(255, 255, 255)), 470, 520, T_ACH + 6.3, ing='scrivi')


def contatti():
    p = carta(940, 330, 23, fondo=BIANCO, macchia=BIANCO, bruciato=BIANCO, frast=1); d = ImageDraw.Draw(p)
    for i, (n, t) in enumerate(CONTATTI):
        d.text((80, 80 + i * 84), n, font=LORA(52), fill=INK); d.text((940 - 40, 82 + i * 84), t, font=TIT(52), fill=BLU, anchor='ra')
    d.line([(90, 252), (900, 252)], fill=ARANCIO, width=4)
    d.text((470, 300), MAIL, font=TIT(50), fill=ROSSO, anchor='mm'); return p
el(contatti(), 540, 800, T_ACH + 4.9, ing='pop')
el(testo(MOTTO, LORA_I(38), INK, alone=(255, 255, 255)), 520, 1010, T_ACH + 5.5)
el(logo_su_carta(170, fondo=BIANCO, bordo=None), 980, 110, 38.8)


def fondo_fine():
    M = rv.M
    run('ffmpeg', '-v', 'error', '-y', '-ss', 6, '-i', rv.L + 'clip/6.mp4', '-frames:v', 1, '-vf',
        'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'f6.png')
    b = Image.open(M + 'f6.png').convert('RGB').filter(ImageFilter.GaussianBlur(14))
    Image.blend(b, Image.new('RGB', (W, H), (250, 240, 220)), 0.3).save(M + 'fondo_fine.png')
rv.fondo_fine = fondo_fine


def pop_audio():
    run('ffmpeg', '-v', 'error', '-y', '-i', rv.L + 'audio/pop.mp3', '-af', 'volume=-14dB', '-ar', 48000, rv.L + 'audio/pop_q.wav')
    return [('audio/pop_q.wav', t) for t in POP]


if __name__ == '__main__':
    rv.main(voci_extra=pop_audio() if 'anteprima' not in sys.argv and 'prova' not in sys.argv else ())
