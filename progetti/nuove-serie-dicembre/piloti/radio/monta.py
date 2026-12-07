"""Radio Notte, pilota: «Sintonia». Reel 9:16 per l'AOUP (funziona anche solo audio).
python3 voci.py                         -> lavoro/audio/narr.wav e musica_raw.wav (prima di tutto)
python3 monta.py                        -> output/Radio_Notte_01_Sintonia_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: speaker Andy M, Elsa Rossana, Dario Leonardo (presa unica ciascuno, a velocità naturale);
chiusura Achille nuovo 1 con atempo 1,12, audio dell'avatar caricato già accelerato.
Il radiodramma si legge anche senza audio: sottotitoli con il nome di chi parla e le didascalie dei rumori."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from comune import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
F = R + 'font/'
DISP = lambda s: ImageFont.truetype(F + 'Tektur-Medium.ttf', s)
CORS = lambda s: ImageFont.truetype(F + 'InstrumentSerif-Italic.ttf', s)
SANS = lambda s: ImageFont.truetype(F + 'WorkSans-Regular.ttf', s)
SANS_B = lambda s: ImageFont.truetype(F + 'WorkSans-Bold.ttf', s)
AMBRA, AMBRA_C, BIANCO, GRIGIO = (255, 172, 56), (255, 214, 150), (246, 242, 234), (178, 186, 200)
VOCI = {'SPEAKER': AMBRA, 'ELSA': (140, 196, 255), 'DARIO': (150, 228, 170)}

T_ACH = 49.0
DUR = 59.7
SC = [(0, 8.2, '1'), (8.2, 16.4, '2'), (16.4, 26.4, '3'), (26.4, 32.2, '4'), (32.2, 39.0, '5'), (39.0, 48.6, '6'), (48.6, DUR, 'fine')]


def a_capo(s, f, larg):
    righe, r = [], ''
    for p in s.split():
        if r and f.getlength(r + ' ' + p) > larg: righe.append(r); r = p
        else: r = (r + ' ' + p).strip()
    return righe + [r]


def riquadro(c, pad=(40, 26), a=200, bordo=None):
    im = Image.new('RGBA', (c.width + 2 * pad[0], c.height + 2 * pad[1]), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=22, fill=(8, 10, 18, a), outline=(bordo + (200,)) if bordo else None, width=3)
    im.alpha_composite(c, pad); return im


def battuta(chi, s):
    """sottotitolo: nome di chi parla in colore, poi la battuta"""
    col = VOCI[chi]
    righe = [testo(chi, SANS_B(36), col)] + [testo(r, SANS(54), BIANCO) for r in a_capo(s, SANS(54), 880)]
    return riquadro(pila(righe, gap=-6, allinea='l'), bordo=col)


def rumore(s): return testo(f'[ {s} ]', CORS(56), GRIGIO, alone=(0, 0, 0))


def insegna(s, n=120, col=AMBRA): return testo(s, DISP(n), col, alone=(120, 50, 0))


rv = Reel(R, SC, DUR, T_ACH, 'Radio_Notte_01_Sintonia_9x16.mp4', musica_db=-24, sfx_db=-22, flash=(255, 190, 110), alone=(255, 200, 140),
          logo=logo_su_carta(180, fondo=(250, 244, 230), bordo=None), logo_pos=lambda t: (W - 200, 14) if t < 48.6 else None)
el = rv.el
S = lambda chi, s, a, b, y=1560: el(battuta(chi, s), 540, y, a, b, ing='fade')

# testata fissa: la radio è accesa per tutto il radiodramma
el(riquadro(pila([testo('RADIO NOTTE', DISP(54), AMBRA), testo('02:10 · la frequenza di chi è sveglio per lavoro', SANS(30), AMBRA_C)], gap=0),
            pad=(30, 16), a=170), 430, 110, 1.7, 48.6, ing='scrivi')

# S1 0 - 8.2  sintonia
el(rumore('fruscio · manopola che gira'), 540, 1180, 0.1, 1.7)
el(insegna('02:10', 220), 540, 620, 2.0, 4.0, ing='pop')
el(insegna('RADIO NOTTE', 130), 540, 620, 4.0, 8.2, ing='slam')
el(testo('Puntata 1 · Sintonia', CORS(70), AMBRA_C, alone=(0, 0, 0)), 540, 760, 4.6, 8.2, ing='scrivi')
S('SPEAKER', 'Sono le due e dieci. Questa è Radio Notte,', 1.6, 5.2)
S('SPEAKER', 'la frequenza di chi è sveglio per lavoro.', 5.2, 8.1)
# S2 8.2 - 16.4  Elsa al carrello
el(rumore('bip lontano di un monitor'), 540, 1340, 8.3, 9.8)
S('ELSA', '(sottovoce) Il letto dodici dorme. Il nove ha chiamato due volte.', 9.0, 13.3)
S('ELSA', 'E io ho ancora il caffè delle undici sul carrello.', 13.3, 16.3)
# S3 16.4 - 26.4  la chat
el(rumore('passi'), 540, 1340, 16.4, 17.5)
S('DARIO', 'Elsa, hanno scritto in chat. Domani ti chiedono di rientrare.', 17.4, 21.8)
el(insegna('RIENTRO DOMANI?', 96, (255, 120, 90)), 540, 600, 20.0, 26.4, ing='slam')
S('ELSA', 'Domani è il mio riposo.', 21.9, 23.7)
S('DARIO', 'Lo so. Hanno scritto lo stesso.', 23.8, 26.3)
# S4 26.4 - 32.2  il silenzio
el(rumore('fruscio · silenzio'), 540, 1340, 26.5, 27.9)
S('ELSA', 'Ogni volta dico di sì. E ogni volta penso che sia l’ultima.', 27.8, 32.1)
# S5 32.2 - 39.0  lo speaker
S('SPEAKER', 'A chi ci ascolta dai reparti ricordiamo che una domanda si può fare.', 32.5, 36.6)
el(insegna('UNA DOMANDA', 118), 540, 560, 35.0, 39.0, ing='slam')
el(insegna('SI PUÒ FARE', 118, AMBRA_C), 540, 700, 35.6, 39.0, ing='slam')
S('SPEAKER', 'Anche alle due e dieci.', 36.6, 38.9)
# S6 39.0 - 48.6  scriviamolo
S('ELSA', 'Dario… tu sai chi chiamare, domattina?', 39.2, 42.8)
S('DARIO', 'Sì. Ma intanto scriviamolo.', 43.0, 45.5)
el(rumore('musica'), 540, 1340, 45.3, 46.5)
el(insegna('RADIO NOTTE', 130), 540, 1420, 45.8, 48.6, ing='slam')
el(testo('Continua.', CORS(110), AMBRA_C, alone=(0, 0, 0)), 540, 1580, 46.6, 48.6, ing='scrivi')
# FINE 48.6 - DUR  Achille
el(insegna('RADIO NOTTE', 64), 300, 110, 48.7)
el(testo(MOTTO, CORS(40), AMBRA_C, alone=(0, 0, 0)), 330, 190, 48.9)
el(riquadro(pila([testo('Non si risponde da soli', CORS(76), BIANCO), testo('alle due di notte.', CORS(76), BIANCO)], gap=-8), a=170),
   540, 420, T_ACH + 5.1, ing='scrivi')
el(insegna('SCRIVICI: TI RISPONDIAMO', 66), 540, 620, T_ACH + 7.4, ing='slam')


def contatti():
    righe = [testo('CISL FP · Sanità AOUP Padova', DISP(38), AMBRA)]
    for n, t in CONTATTI: righe.append(testo(f'{n}  ·  {t}', SANS(46), BIANCO))
    righe.append(testo(MAIL, SANS_B(46), AMBRA_C))
    return riquadro(pila(righe, gap=4), pad=(44, 28), bordo=AMBRA)
el(contatti(), 540, 900, T_ACH + 9.1, ing='srotola')
el(logo_su_carta(170, fondo=(250, 244, 230), bordo=None), 980, 110, 48.7)


def fondo_fine():
    M = rv.M
    run('ffmpeg', '-v', 'error', '-y', '-ss', 5, '-i', rv.L + 'clip/1.mp4', '-frames:v', 1, '-vf',
        'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'f1.png')
    b = Image.open(M + 'f1.png').convert('RGB').filter(ImageFilter.GaussianBlur(12))
    Image.blend(b, Image.new('RGB', (W, H), (6, 8, 16)), 0.35).save(M + 'fondo_fine.png')
rv.fondo_fine = fondo_fine

if __name__ == '__main__':
    rv.main(sfx='audio/static.mp3')
