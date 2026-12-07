"""Opera buffa in tre minuti, pilota: «La Traviata del turno di notte». Reel 9:16 per l'AOUP.
python3 voci.py                         -> lavoro/audio/narr.wav e musica_raw.wav (prima di tutto)
python3 monta.py                        -> output/Opera_01_La_Traviata_del_turno_di_notte_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Recitativo: Dade M (crp9JXf4ooIgqN7mGOp9), eleven_v4, velocità naturale. Aria e coro cantati con ElevenLabs Music.
Chiusura Achille nuovo 1 con atempo 1,12, audio dell'avatar caricato già accelerato.
I sopratitoli riportano il libretto come a teatro, con il nome di chi canta."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from comune import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
F = R + 'font/'


def CIN(s, peso=700):
    f = ImageFont.truetype(F + 'Cinzel.ttf', s); f.set_variation_by_axes([peso]); return f


def COR(s, peso=500):
    f = ImageFont.truetype(F + 'CormorantGaramond.ttf', s); f.set_variation_by_axes([peso]); return f


def COR_I(s, peso=500):
    f = ImageFont.truetype(F + 'CormorantGaramond-Italic.ttf', s); f.set_variation_by_axes([peso]); return f


ORO, ORO_C, CREMA, ROSSO, NERO = (226, 182, 92), (246, 222, 160), (250, 242, 226), (150, 20, 30), (12, 8, 6)

T_ACH = 68.6
DUR = 80.0
SC = [(0, 8.4, '1'), (8.4, 15.8, '2'), (15.8, 23.0, '3'), (23.0, 38.4, '4'), (38.4, 48.8, '5'), (48.8, 59.6, '7'),
      (59.6, 68.6, '6'), (68.6, DUR, 'fine')]


def fascia(c, pad=(46, 22), a=215):
    """fascia nera con filo d'oro: la si legge su qualunque punto del palco"""
    im = Image.new('RGBA', (c.width + 2 * pad[0], c.height + 2 * pad[1]), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, im.width - 1, im.height - 1), fill=NERO + (a,))
    d.rectangle((8, 8, im.width - 9, im.height - 9), outline=ORO + (200,), width=2)
    im.alpha_composite(c, pad); return im


def a_capo(s, f, larg):
    righe, r = [], ''
    for p in s.split():
        if r and f.getlength(r + ' ' + p) > larg: righe.append(r); r = p
        else: r = (r + ' ' + p).strip()
    return righe + [r]


def sopratitolo(chi, s):
    f = COR_I(62, 600)
    righe = ([testo(chi, CIN(30), ORO)] if chi else []) + [testo(r, f, CREMA) for r in a_capo(s, f, 860)]
    return fascia(pila(righe, gap=2))


def oro(s, n, f=None): return testo(s, (f or CIN)(n), ORO_C, alone=(60, 20, 0))


rv = Reel(R, SC, DUR, T_ACH, 'Opera_01_La_Traviata_del_turno_di_notte_9x16.mp4', musica_db=-12, sfx_db=-60, flash=(20, 0, 0),
          alone=(255, 220, 170), logo=logo_su_carta(180, fondo=(250, 242, 226), bordo=None),
          logo_pos=lambda t: (W - 204, 18) if t < 68.6 else None)
el = rv.el
S = lambda chi, s, a, b, y=1640: el(sopratitolo(chi, s), 540, y, a, b, ing='fade')

# S1 0 - 8.4  sipario e recitativo
el(oro('LA TRAVIATA', 104), 540, 330, 0.3, 8.3, ing='slam')
el(oro('del turno di notte', 76, lambda s: COR_I(s, 600)), 540, 450, 0.9, 8.3, ing='scrivi')
el(fascia(testo('Opera buffa in tre minuti', CIN(32), ORO), pad=(30, 12)), 540, 560, 1.6, 8.3, ing='fade')
S('RECITATIVO', 'Atto unico.', 0.85, 2.05)
S('RECITATIVO', 'Una corsia, le tre di notte.', 2.05, 4.45)
S('RECITATIVO', 'Violetta, infermiera, al suo quarto turno di fila.', 4.45, 8.3)
# ARIA 8.4 - 38.4
el(fascia(testo('ARIA DI VIOLETTA', CIN(40), ORO), pad=(30, 12)), 540, 300, 8.6, 15.7, ing='srotola')
S('VIOLETTA', 'Ancora un turno, ancora un’ora,', 8.8, 16.3)
S('VIOLETTA', 'il cuor mi dice: resta ancora!', 16.3, 23.3)
S('VIOLETTA', 'Ma il corpo mio, che più non sente,', 23.3, 30.6)
S('VIOLETTA', 'sussurra piano: basta, niente!', 30.6, 37.6)
el(oro('BASTA.', 150), 540, 420, 33.9, 38.3, ing='slam')
# CORO 38.4 - 59.6
el(fascia(testo('CORO DEI COLLEGHI', CIN(40), ORO), pad=(30, 12)), 540, 300, 38.6, 48.7, ing='srotola')
S('CORO', 'Violetta, ascolta il nostro canto:', 38.9, 43.9)
S('CORO', 'non devi farcela da sola tanto!', 43.9, 48.9)
S('CORO', 'Il riposo è un diritto, non un favore:', 48.9, 53.8)
S('CORO', 'chiedilo insieme, con tutto il cuore!', 53.8, 59.5)
el(oro('IL RIPOSO', 120), 540, 330, 49.6, 59.5, ing='slam')
el(oro('È UN DIRITTO', 96), 540, 460, 50.4, 59.5, ing='slam')
el(fascia(testo('non un favore', COR_I(64, 600), CREMA), pad=(34, 10)), 540, 580, 52.2, 59.5, ing='fade')
# FINALE 59.6 - 68.6
S('VIOLETTA', 'Insieme… insieme… lo chiederò!', 61.0, 66.4)
el(oro('INSIEME', 150), 540, 380, 61.0, 68.5, ing='slam')
el(oro('SIPARIO', 90), 540, 1640, 66.5, 68.5, ing='pop')
# FINE 68.6 - DUR  Achille
el(fascia(pila([testo('Nella lirica l’eroina', COR_I(58, 600), CREMA), testo('muore all’ultimo atto.', COR_I(58, 600), CREMA)], gap=-4)),
   430, 330, T_ACH + 3.5, ing='scrivi')
el(oro('In corsia no.', 104, lambda s: COR_I(s, 700)), 430, 510, T_ACH + 6.0, ing='slam')


def contatti():
    righe = [testo('CISL FP · Sanità AOUP Padova', CIN(34), ORO)]
    for n, t in CONTATTI:      # numeri in Cinzel: il Cormorant ha le cifre «antiche» e 1018 si legge 1o18
        a, b = testo(f'{n}  ·  ', COR(50, 600), CREMA), testo(t, CIN(40, 600), CREMA)
        r = Image.new('RGBA', (a.width + b.width, max(a.height, b.height)), (0, 0, 0, 0))
        r.alpha_composite(a, (0, (r.height - a.height) // 2)); r.alpha_composite(b, (a.width, (r.height - b.height) // 2 + 3)); righe.append(r)
    righe.append(testo(MAIL, COR(50, 700), ORO_C))
    return fascia(pila(righe, gap=2), pad=(44, 24))
el(fascia(testo('IL RIPOSO SI DIFENDE INSIEME', CIN(40), ORO_C), pad=(30, 14)), 540, 625, T_ACH + 7.4, ing='srotola')
el(contatti(), 540, 940, T_ACH + 8.6, ing='srotola')
el(testo(MOTTO, COR_I(40, 600), CREMA, alone=(0, 0, 0)), 430, 120, T_ACH + 0.2)
el(logo_su_carta(170, fondo=(250, 242, 226), bordo=None), 980, 110, T_ACH + 0.1)


def fondo_fine():
    M = rv.M
    run('ffmpeg', '-v', 'error', '-y', '-ss', 7.5, '-i', rv.L + 'clip/6.mp4', '-frames:v', 1, '-vf',
        'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'f6.png')
    b = Image.open(M + 'f6.png').convert('RGB').filter(ImageFilter.GaussianBlur(12))
    Image.blend(b, Image.new('RGB', (W, H), (40, 6, 8)), 0.35).save(M + 'fondo_fine.png')
rv.fondo_fine = fondo_fine

if __name__ == '__main__':
    rv.main(sfx='audio/muto.wav')
