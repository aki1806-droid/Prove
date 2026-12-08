"""Stile comune dei fascicoli 2-10 del Noir di corsia (lo stesso del pilota, piloti/noir/monta.py).
Bianco e nero; l'unico colore è il rosso dei timbri. Schede d'archivio battute a macchina, timbri, pioggia sotto il racconto.
Ogni puntata scrive solo la propria regia in SLUG/monta.py. Voci: narratore Roberto e Achille nuovo 1, tutte e due con atempo 1,12;
i tempi si prendono dalle parole di ElevenLabs divisi per 1,12. Avatar via API (webm 1920x1072)."""
import os, sys
QN = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, QN + '../../piloti')
from comune import *

F = QN + '../../piloti/noir/font/'
GLOOCK = lambda s: ImageFont.truetype(F + 'Gloock-Regular.ttf', s)
MAC = lambda s: ImageFont.truetype(F + 'IBMPlexMono-Regular.ttf', s)
MAC_B = lambda s: ImageFont.truetype(F + 'IBMPlexMono-Bold.ttf', s)
CORS = lambda s: ImageFont.truetype(F + 'IBMPlexSerif-Italic.ttf', s)
BIANCO, NERO, ROSSO, CARTA_C = (240, 238, 232), (20, 20, 20), (196, 28, 32), (228, 224, 212)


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


def contatti():
    righe = [testo('CISL FP · SANITÀ AOUP PADOVA', MAC_B(36), NERO)]
    for n, t in CONTATTI: righe.append(testo(f'{n} · {t}', MAC(42), NERO))
    righe.append(testo(MAIL, MAC_B(42), ROSSO))
    return scheda(righe, 10, larg=960, pad=(50, 26))


class Noir:
    def __init__(self, R, SC, DUR, T_ACH, nome):
        self.rv = Reel(R, SC, DUR, T_ACH, nome, musica_db=-19, sfx_db=-14, flash=(255, 255, 255), alone=(255, 255, 255),
                       logo=logo_su_carta(180, fondo=CARTA_C, bordo=None), logo_pos=lambda t: (W - 204, 18) if SC[1][0] <= t < SC[-1][0] else None)
        self.rv.AV = dict(crop='crop=ih:ih:440:0', h=760)     # l'avatar via API esce 1920x1072
        self.el = self.rv.el; self.T = T_ACH; self.SC = SC

    def apertura(self, n, righe_titolo, t_sch=2.3):
        """S1: NOIR DI CORSIA e la scheda «FASCICOLO N. n» con il titolo"""
        el = self.el
        el(bianco('NOIR', GLOOCK(190)), 540, 330, 0.3, ing='slam')
        el(bianco('DI CORSIA', GLOOCK(96)), 540, 470, 0.7, ing='slam')
        f = 54 if max(map(len, righe_titolo)) <= 20 else 46
        el(scheda([testo(f'FASCICOLO N. {n}', MAC_B(40), NERO)] + [testo(r, CORS(f), NERO) for r in righe_titolo], 1, inclin=-2),
           540, 1620, t_sch, ing='vola')

    def regola(self, n_ord, t_tim, righe, t_sch, seed=8):
        """S5: la regola del mestiere"""
        self.el(timbro(f'{n_ord} REGOLA DEL MESTIERE', 46 if len(n_ord) <= 7 else 42, -3), 540, 330, t_tim, ing='slam')
        self.el(scheda(righe, seed, larg=940), 540, 1560, t_sch, ing='srotola')

    def chiusura(self, frase, parola, t1, tim, t2, finale=False):
        """FINE: la frase, i contatti, il timbro. L'avatar sta in basso a destra."""
        el, T = self.el, self.T
        el(scheda([testo(frase, CORS(52), NERO), testo(parola, GLOOCK(80 if len(parola) <= 14 else 60), NERO)], 9, inclin=-2), 470, 330, t1, ing='vola')
        el(contatti(), 540, 740, t1 + 1.6, ing='srotola')
        el(timbro(tim, 46 if len(tim) <= 20 else 40, -4), 540, 990, t2, ing='slam')
        el(bianco('Noir di corsia · ' + ('caso chiuso' if finale else 'continua'), CORS(40)), 330, 1100, t2 + 0.8, ing='scrivi')
        el(bianco(MOTTO, CORS(38)), 470, 120, T + 0.1)
        el(logo_su_carta(170, fondo=CARTA_C, bordo=None), 980, 110, T + 0.1)

    def fondo_fine(self, clip='1', ss=4):
        rv = self.rv
        def f():
            M = rv.M
            run('ffmpeg', '-v', 'error', '-y', '-ss', ss, '-i', rv.L + f'clip/{clip}.mp4', '-frames:v', 1, '-vf',
                'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920,hue=s=0', M + 'f1.png')
            b = Image.open(M + 'f1.png').convert('RGB').filter(ImageFilter.GaussianBlur(10))
            Image.blend(b, Image.new('RGB', (W, H), (10, 10, 10)), 0.25).save(M + 'fondo_fine.png')
        rv.fondo_fine = f

    def main(self):
        rv = self.rv
        if 'anteprima' not in sys.argv and 'prova' not in sys.argv:
            rv.fondo = (lambda f: (lambda: f(colore='hue=s=0,eq=contrast=1.08')))(rv.fondo)   # tutto in bianco e nero
        rv.main(sfx='audio/pagina.wav', voci_extra=[('audio/pioggia.wav', 0.0)])
