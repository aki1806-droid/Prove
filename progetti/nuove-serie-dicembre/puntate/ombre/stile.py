"""Stile comune delle puntate del Teatro d'ombre (lo stesso del pilota, piloti/ombre/monta.py).
Ogni puntata importa da qui font, colori, cartigli a festoni, il telo che si spegne fra i quadri e la chiusura,
e scrive solo la propria regia. Narratrice Serena con atempo 1,06; chiusura Achille con atempo 1,12."""
import os, sys
QO = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, QO + '../../piloti')
from comune import *

F = QO + 'font/'
SC_ = lambda s: ImageFont.truetype(F + 'IMFeENsc28P.ttf', s)
FELL = lambda s: ImageFont.truetype(F + 'IMFeENrm28P.ttf', s)
FELL_I = lambda s: ImageFont.truetype(F + 'IMFeENit28P.ttf', s)
NERO, AMBRA, AMBRA_C, CREMA, BRACE = (16, 9, 4), (255, 178, 74), (255, 214, 150), (255, 238, 205), (226, 92, 30)


def banda(righe, larg=None, pad=(54, 26), a=232):
    """cartiglio di carta nera ritagliata, con il bordo a festoni: si legge su qualunque punto del telo"""
    c = pila(righe, gap=-8)
    w = larg or c.width + 2 * pad[0]; h = c.height + 2 * pad[1]
    im = Image.new('RGBA', (w, h + 28), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle((0, 14, w, h + 14), fill=NERO + (a,))
    r = 14
    for x in range(r, w, 2 * r):
        d.ellipse((x - r, 0, x + r, 28), fill=NERO + (a,)); d.ellipse((x - r, h, x + r, h + 28), fill=NERO + (a,))
    d.rectangle((10, 24, w - 10, h + 4), outline=AMBRA + (150,), width=2)
    im.alpha_composite(c, (int((w - c.width) / 2), 14 + pad[1])); return im


def scritta(s, f, col=AMBRA_C): return testo(s, f, col, alone=(0, 0, 0))


def reel(R, SC, DUR, T_ACH, nome):
    rv = Reel(R, SC, DUR, T_ACH, nome, musica_db=-17, sfx_db=-16, flash=(10, 5, 0), alone=(255, 200, 120),
              logo=logo_su_carta(200, fondo=(250, 236, 206), bordo=None),
              logo_pos=lambda t: (14, 14) if SC[1][0] <= t < SC[-1][0] else None)

    def telo(fr, t):
        """il telo si spegne negli ultimi 0,35 s di ogni quadro e si riaccende nei primi 0,45 del successivo"""
        for a, b, c in SC[1:]:
            if a - 0.35 <= t < a: k = (t - (a - 0.35)) / 0.35
            elif a <= t < a + 0.45: k = 1 - (t - a) / 0.45
            else: continue
            fr.alpha_composite(Image.new('RGBA', (W, H), NERO + (int(215 * k),)))
    rv.extra.append(telo)
    return rv


def titolo(el, n, nome, t=0.4):
    """S1: cartiglio in basso con la serie, il numero e il titolo della parabola"""
    el(banda([testo(f'TEATRO D’OMBRE · {n}', SC_(46), AMBRA), testo(nome, FELL_I(104 if len(nome) < 16 else 84), CREMA)], larg=900),
       540, 1730, t, ing='srotola')


def contatti():
    righe = [testo('CISL FP · Sanità AOUP Padova', SC_(40), AMBRA)]
    for n, t in CONTATTI: righe.append(testo(f'{n}  ·  {t}', FELL(48), CREMA))
    righe.append(testo(MAIL, FELL(46), AMBRA_C))
    return banda(righe, larg=1000, pad=(40, 30))


def chiusura(el, T, morale, t_morale, frase, parola, t_frase, finale=False):
    """la parte di Achille: la morale scritta a sinistra mentre parla, poi la frase in un cartiglio e i contatti"""
    n = 56   # la morale sta a sinistra dell'avatar: si rimpicciolisce finché non entra in 600 px
    while n > 40 and max(FELL_I(n).getlength(s) for s, _ in morale) > 600: n -= 2
    for i, (s, dt) in enumerate(morale):
        im = scritta(s, FELL_I(n)); el(im, max(330, im.width // 2 + 36), 1070 + i * 75, t_morale + dt, ing='scrivi')
    p = 96 if len(parola) < 12 else 70
    while p > 50 and SC_(p).getlength(parola) > 900: p -= 4
    b = banda([testo(frase, FELL_I(70), CREMA), testo(parola, SC_(p), AMBRA)], larg=700)
    if b.width < max(c.width for c in [testo(parola, SC_(p), AMBRA), testo(frase, FELL_I(70), CREMA)]) + 108:
        b = banda([testo(frase, FELL_I(70), CREMA), testo(parola, SC_(p), AMBRA)])
    el(b, max(360, b.width // 2 + 30), 380, t_frase, ing='slam')
    el(contatti(), 540, 800, t_frase + 1.9, ing='srotola')
    el(scritta('Teatro d’ombre · ' + ('fine' if finale else 'continua'), FELL_I(40), AMBRA), 330, 1070 + len(morale) * 75 + 20,
       t_frase + 3.0, ing='scrivi')
    el(logo_su_carta(170, fondo=(250, 236, 206), bordo=None), 980, 110, T + 0.1)
    el(testo(MOTTO, FELL_I(36), CREMA, alone=(0, 0, 0)), 430, 110, T + 0.2)


def fondo_fine(rv, clip='6', ss=4):
    def f():
        M = rv.M
        run('ffmpeg', '-v', 'error', '-y', '-ss', ss, '-i', rv.L + f'clip/{clip}.mp4', '-frames:v', 1, '-vf',
            'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'ff.png')
        b = Image.open(M + 'ff.png').convert('RGB').filter(ImageFilter.GaussianBlur(10))
        Image.blend(b, Image.new('RGB', (W, H), (60, 30, 8)), 0.30).save(M + 'fondo_fine.png')
    return f
