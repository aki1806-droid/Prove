"""Teatro d'ombre, pilota: «La lanterna». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Ombre_01_La_lanterna_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratrice Serena con atempo 1,06 (passo da racconto della buonanotte), chiusura Achille nuovo 1 con atempo 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale.
Fra un quadro e l'altro il telo si spegne e si riaccende (funzione `telo`)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from comune import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
F = R + 'font/'
SC_ = lambda s: ImageFont.truetype(F + 'IMFeENsc28P.ttf', s)
FELL = lambda s: ImageFont.truetype(F + 'IMFeENrm28P.ttf', s)
FELL_I = lambda s: ImageFont.truetype(F + 'IMFeENit28P.ttf', s)
NERO, AMBRA, AMBRA_C, CREMA, BRACE = (16, 9, 4), (255, 178, 74), (255, 214, 150), (255, 238, 205), (226, 92, 30)

T_ACH = 42.9
DUR = 54.25
SC = [(0, 5.45, '1'), (5.45, 13.1, '2'), (13.1, 21.1, '3'), (21.1, 30.15, '4'), (30.15, 37.65, '5'), (37.65, 42.6, '6'), (42.6, DUR, 'fine')]


def banda(righe, larg=None, pad=(54, 26), a=232):
    """Cartiglio di carta nera ritagliata, con il bordo a festoni: si legge su qualunque punto del telo."""
    c = pila(righe, gap=-8)
    w = larg or c.width + 2 * pad[0]; h = c.height + 2 * pad[1]
    im = Image.new('RGBA', (w, h + 28), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 14, w, h + 14), fill=NERO + (a,))
    r = 14
    for x in range(r, w, 2 * r):                                  # festoni sopra e sotto
        d.ellipse((x - r, 0, x + r, 28), fill=NERO + (a,)); d.ellipse((x - r, h, x + r, h + 28), fill=NERO + (a,))
    d.rectangle((10, 24, w - 10, h + 4), outline=AMBRA + (150,), width=2)
    im.alpha_composite(c, (int((w - c.width) / 2), 14 + pad[1])); return im


def scritta(s, f, col=AMBRA_C): return testo(s, f, col, alone=(0, 0, 0))


rv = Reel(R, SC, DUR, T_ACH, 'Ombre_01_La_lanterna_9x16.mp4', musica_db=-17, sfx_db=-16, flash=(10, 5, 0), alone=(255, 200, 120),
          logo=logo_su_carta(200, fondo=(250, 236, 206), bordo=None), logo_pos=lambda t: (14, 14) if 5.45 <= t < 42.6 else None)
el = rv.el


def telo(fr, t):
    """il telo si spegne negli ultimi 0,35 s di ogni quadro e si riaccende nei primi 0,45 del successivo"""
    for a, b, c in SC[1:]:
        if a - 0.35 <= t < a: k = (t - (a - 0.35)) / 0.35
        elif a <= t < a + 0.45: k = 1 - (t - a) / 0.45
        else: continue
        fr.alpha_composite(Image.new('RGBA', (W, H), NERO + (int(215 * k),)))
rv.extra.append(telo)

# S1 0 - 5.45  «C'era una donna che ogni notte attraversava un grande palazzo con una lanterna in mano.»
el(banda([testo('TEATRO D’OMBRE', SC_(46), AMBRA), testo('La lanterna', FELL_I(118), CREMA)], larg=760), 540, 1730, 0.4, ing='srotola')
# S2 5.45 - 13.1
el(banda([testo('Stanza dopo stanza', FELL_I(70), CREMA), testo('portava luce a chi non dormiva', FELL_I(50), AMBRA_C)]), 540, 330, 5.6, ing='srotola')
el(banda([testo('Nessuno vedeva il suo volto:', FELL_I(54), CREMA)]), 540, 1390, 8.95, ing='scrivi')
el(banda([testo('vedevano solo la luce arrivare.', FELL_I(54), AMBRA)]), 540, 1540, 10.85, ing='scrivi')
# S3 13.1 - 21.1
el(banda([testo('Una notte la lanterna', FELL_I(60), CREMA), testo('cominciò a tremare', FELL_I(60), CREMA)]), 540, 300, 13.2, ing='srotola')
el(banda([testo('L’olio stava finendo.', FELL_I(64), BRACE)]), 540, 1600, 15.95, ing='pop')
el(banda([testo('…la voce si perse', FELL_I(56), AMBRA_C), testo('nei corridoi vuoti', FELL_I(56), AMBRA_C)]), 540, 1780, 18.65, ing='fade')
# S4 21.1 - 30.15
el(banda([testo('Allora fece una cosa', FELL_I(56), CREMA), testo('che non aveva mai fatto:', FELL_I(56), CREMA)]), 540, 300, 21.2, ing='srotola')
el(banda([testo('BUSSÒ', SC_(96), AMBRA)]), 300, 1560, 24.05, ing='slam')
el(banda([testo('Dietro c’era un’altra lanterna.', FELL_I(52), CREMA)]), 540, 1720, 25.95, ing='scrivi')
el(banda([testo('E dietro quella, un’altra ancora.', FELL_I(52), AMBRA)]), 540, 1840, 28.05, ing='scrivi')
# S5 30.15 - 37.65
el(banda([testo('Nessuna aveva abbastanza olio', FELL_I(56), CREMA), testo('da sola.', FELL_I(56), CREMA)]), 540, 330, 30.3, ing='srotola')
el(banda([testo('Ma insieme potevano chiederlo', FELL_I(58), AMBRA)]), 540, 1560, 34.45, ing='scrivi')
el(banda([testo('E FARSI SENTIRE', SC_(80), CREMA)]), 540, 1720, 36.4, ing='slam')
# S6 37.65 - 42.6  la morale
el(banda([testo('Da allora, in quel palazzo,', FELL_I(56), AMBRA_C), testo('le lanterne non si spengono più', FELL_I(64), CREMA),
          testo('una alla volta.', FELL_I(80), AMBRA)], larg=980, pad=(40, 30)), 540, 470, 37.8, ing='srotola')
# FINE 42.6 - DUR  Achille
el(banda([testo('Non restare solo:', FELL_I(78), CREMA), testo('BUSSA.', SC_(110), AMBRA)], larg=640), 340, 380, T_ACH + 7.95, ing='slam')


def contatti():
    righe = [testo('CISL FP · Sanità AOUP Padova', SC_(40), AMBRA)]
    for n, t in CONTATTI:
        righe.append(testo(f'{n}  ·  {t}', FELL(48), CREMA))
    righe.append(testo(MAIL, FELL(46), AMBRA_C))
    return banda(righe, larg=1000, pad=(40, 30))
el(contatti(), 540, 760, T_ACH + 9.85, ing='srotola')
el(scritta('Chi porta luce agli altri', FELL_I(56)), 330, 1010, T_ACH + 3.3, ing='scrivi')
el(scritta('ha bisogno di qualcuno.', FELL_I(56)), 330, 1085, T_ACH + 5.75, ing='scrivi')
el(logo_su_carta(170, fondo=(250, 236, 206), bordo=None), 980, 110, 42.7)
el(testo(MOTTO, FELL_I(36), CREMA, alone=(0, 0, 0)), 430, 110, T_ACH + 0.2)


def fondo_fine():
    M = rv.M
    run('ffmpeg', '-v', 'error', '-y', '-ss', 4, '-i', rv.L + 'clip/6.mp4', '-frames:v', 1, '-vf',
        'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'f6.png')
    b = Image.open(M + 'f6.png').convert('RGB').filter(ImageFilter.GaussianBlur(10))
    b = Image.blend(b, Image.new('RGB', (W, H), (60, 30, 8)), 0.30).convert('RGBA')
    Image.alpha_composite(b, Image.new('RGBA', (W, H), (0, 0, 0, 0))).convert('RGB').save(M + 'fondo_fine.png')
rv.fondo_fine = fondo_fine

if __name__ == '__main__':
    rv.main()
