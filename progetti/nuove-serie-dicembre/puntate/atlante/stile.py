"""Stile comune delle puntate dell'Atlante delle terre di corsia (lo stesso del pilota, piloti/atlante/monta.py).
Ogni puntata importa da qui font, colori, fogli di carta e la chiusura con i contatti, e scrive solo la propria regia."""
import os, sys
QA = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, QA + '../../piloti')
from comune import *

F = QA + 'font/'
SC_ = lambda s: ImageFont.truetype(F + 'IMFeENsc28P.ttf', s)
FELL = lambda s: ImageFont.truetype(F + 'IMFeENrm28P.ttf', s)
FELL_I = lambda s: ImageFont.truetype(F + 'IMFeENit28P.ttf', s)
MANO = lambda s: ImageFont.truetype(F + 'LaBelleAurore.ttf', s)
SEPPIA, INK, ROSSO, VERDE, MARE, CARTA_C = (92, 60, 32), (44, 32, 22), (156, 46, 32), (62, 110, 64), (34, 72, 104), (236, 222, 188)
CREMA = (250, 240, 214)
ROMANI = {1: 'I', 2: 'II', 3: 'III', 4: 'IV', 5: 'V', 6: 'VI', 7: 'VII', 8: 'VIII', 9: 'IX', 10: 'X'}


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


def chiaro(s, f, col=CREMA, alone=(40, 20, 5)): return testo(s, f, col, alone=alone)


def legenda(el, titolo, voci, t_tit, y=1240, seed=32):
    """«Legenda:» e voci numerate col bollo rosso, una per parola chiave [(testo, istante)]"""
    el(nota([testo(titolo, FELL_I(52), SEPPIA)], seed, larg=900, bordo=False), 540, y, t_tit, ing='srotola')
    for i, (s, t) in enumerate(voci):
        el(nota([voce_legenda(str(i + 1), s)], seed + 1 + i, larg=900, pad=(40, 6), bordo=False), 540, y + 150 + i * 128, t, ing='slideL')


def contatti():
    p = foglio(940, 330, 61); d = ImageDraw.Draw(p)
    for i, (n, t) in enumerate(CONTATTI):
        d.text((90, 80 + i * 86), n, font=FELL_I(62), fill=INK); d.text((940 - 30, 84 + i * 86), t, font=SC_(56), fill=ROSSO, anchor='ra')
    d.line([(100, 262), (910, 262)], fill=SEPPIA, width=3)
    d.text((504, 310), MAIL, font=FELL(58), fill=MARE, anchor='mm'); return p


def chiusura(el, T, frase, sotto, t_frase, finale=False):
    """la parte di Achille: frase a mano, contatti, riga di sotto, serie, motto"""
    el(testo(frase, MANO(92), ROSSO), 540, 380, t_frase, ing='scrivi')
    el(contatti(), 540, 700, t_frase + 1.5, ing='srotola')
    el(testo(sotto, FELL_I(48), INK), 540, 935, t_frase + 2.1, ing='scrivi')
    el(testo('Atlante delle terre di corsia · ' + ('fine' if finale else 'continua'), FELL_I(44), SEPPIA), 540, 1030, t_frase + 3.6, ing='scrivi')
    el(testo(MOTTO, FELL_I(36), INK), 720, 110, T - 0.2)


def reel(R, SC, DUR, T_ACH, nome):
    return Reel(R, SC, DUR, T_ACH, nome, musica_db=-20, sfx_db=-10, flash=(255, 242, 214),
                logo=logo_su_carta(210, fondo=CARTA_C, bordo=None), logo_pos=lambda t: (12, 12) if t >= SC[1][0] else None)


def fondo_fine(rv, clip='6', ss=3):
    def f():
        M = rv.M
        run('ffmpeg', '-v', 'error', '-y', '-ss', ss, '-i', rv.L + f'clip/{clip}.mp4', '-frames:v', 1, '-vf',
            'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'ff.png')
        b = Image.open(M + 'ff.png').convert('RGB').filter(ImageFilter.GaussianBlur(14))
        b = Image.blend(b, Image.new('RGB', (W, H), CARTA_C), 0.45).convert('RGBA')
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
        for y in range(H): dg.line([(0, y), (W, y)], fill=(40, 26, 12, int(150 * max(0, (y / H - 0.55) / 0.45) ** 1.4)))
        Image.alpha_composite(b, g).convert('RGB').save(M + 'fondo_fine.png')
    return f


def titolo(el, n, riga1, riga2, t_tav, t1, t2, col2=MARE):
    """S1: foglio srotolato con serie, tavola e nome della terra (due righe)"""
    el(foglio(960, 470, 10 + n), 540, 315, 0.1, ing='srotola')
    el(testo('ATLANTE DELLE TERRE DI CORSIA', SC_(40), SEPPIA), 540, 175, 0.3, ing='scrivi')
    el(testo(f'— Tavola {ROMANI[n]} —', FELL_I(50), ROSSO), 540, 240, t_tav, ing='scrivi')
    el(testo(riga1, FELL_I(110), INK), 540, 350, t1, ing='scrivi')
    el(testo(riga2, FELL_I(88), col2), 540, 455, t2, ing='scrivi')
