"""Stile comune delle puntate del Libro pop-up (lo stesso del pilota, piloti/popup/monta.py).
Cartoncini colorati che saltano su con un «pop», linguette, regola da ricordare e chiusura di Achille con i contatti AOUP.
Ogni puntata scrive solo la propria regia in SLUG/monta.py. Voci: maestra Lea e Achille nuovo 1, tutte e due con atempo 1,12;
i tempi si prendono dalle parole di ElevenLabs divisi per 1,12. Avatar via API (webm 1920x1072)."""
import os, sys
QP = os.path.dirname(os.path.abspath(__file__)) + '/'
sys.path.insert(0, QP + '../../piloti')
from comune import *

F = QP + '../../piloti/popup/font/'
TIT = lambda s: ImageFont.truetype(F + 'BricolageGrotesque-Bold.ttf', s)
LORA = lambda s: ImageFont.truetype(F + 'Lora-Regular.ttf', s)
LORA_I = lambda s: ImageFont.truetype(F + 'Lora-Italic.ttf', s)
MANO = lambda s: ImageFont.truetype(F + 'NothingYouCouldDo-Regular.ttf', s)
INK, BLU, ROSSO, VERDE, ARANCIO, GIALLO = (40, 36, 48), (36, 92, 170), (206, 52, 48), (46, 140, 84), (232, 120, 30), (250, 206, 70)
ROSA, MENTA = (244, 150, 150), (150, 210, 140)
BIANCO = (252, 249, 240)


def cartoncino(righe, col=BIANCO, seed=1, larg=None, pad=(44, 20), inclin=0):
    """cartoncino colorato con l'ombra netta del sole: è il materiale del libro"""
    return ruota(su_carta(pila(righe, gap=-6), seed, pad=pad, larg=larg, fondo=col, macchia=col, bruciato=col, frast=1), inclin)


def linguetta(s, col, seed, inclin=0, n=54, testo_col=BIANCO):
    return cartoncino([testo(s, TIT(n), testo_col)], col=col, seed=seed, pad=(36, 12), inclin=inclin)


class Libro:
    """il reel di una puntata: tiene il conto dei «pop» per l'audio"""
    def __init__(self, R, SC, DUR, T_ACH, nome):
        self.POP = []
        self.rv = Reel(R, SC, DUR, T_ACH, nome, musica_db=-22, sfx_db=-12, flash=(255, 250, 235), alone=(255, 255, 255),
                       logo=logo_su_carta(190, fondo=BIANCO, bordo=None), logo_pos=lambda t: (W - 214, 18) if SC[1][0] <= t < SC[-1][0] else None)
        self.rv.AV = dict(crop='crop=ih:ih:440:0', h=760)     # l'avatar via API esce 1920x1072
        self.el = self.rv.el; self.T = T_ACH

    def pop(self, img, cx, cy, t, t_out=None, ing='pop'):
        self.POP.append(t); self.el(img, cx, cy, t, t_out, ing=ing)

    def apertura(self, n, titolo, t_tit=1.3):
        """S1: la linguetta della serie e il cartoncino «Pagina N · titolo»"""
        self.el(linguetta('IL LIBRO POP-UP', ARANCIO, 1, -3, 46), 540, 140, 0.15, ing='vola')
        f = 118 if len(titolo) <= 14 else 96 if len(titolo) <= 18 else 80
        self.pop(cartoncino([testo(f'Pagina {n}', LORA_I(60), BLU), testo(titolo, TIT(f), INK)], seed=2, pad=(56, 18)), 540, 390, t_tit)

    def regola(self, t_ling, righe, t_reg, seed=21):
        """S6: la regola da ricordare"""
        self.pop(linguetta('REGOLA DA RICORDARE', BLU, 20, 0, 48), 540, 230, t_ling)
        self.pop(cartoncino(righe, seed=seed, pad=(60, 24)), 540, 540, t_reg)

    def chiusura(self, frase, parola, t1, scritta, t2, finale=False):
        """FINE: la frase in alto a sinistra, i contatti, il motto. L'avatar sta in basso a destra."""
        el, T = self.el, self.T
        el(cartoncino([testo(frase, LORA_I(54), INK), testo(parola, TIT(88 if len(parola) < 14 else 64), ROSSO)], seed=22, inclin=-2), 420, 330, t1, ing='slam')
        el(testo(scritta, MANO(52), INK, alone=(255, 255, 255)), 480, 520, t2, ing='scrivi')
        el(contatti(), 540, 800, t1 + 1.6, ing='pop')
        el(testo(MOTTO, LORA_I(38), INK, alone=(255, 255, 255)), 520, 1010, t1 + 2.2)
        el(testo('Il Libro pop-up · ' + ('fine' if finale else 'continua'), LORA_I(40), BLU, alone=(255, 255, 255)), 330, 1090, t1 + 2.8, ing='scrivi')
        el(logo_su_carta(170, fondo=BIANCO, bordo=None), 980, 110, T + 0.1)

    def fondo_fine(self, clip='6', ss=6):
        rv = self.rv
        def f():
            M = rv.M
            run('ffmpeg', '-v', 'error', '-y', '-ss', ss, '-i', rv.L + f'clip/{clip}.mp4', '-frames:v', 1, '-vf',
                'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'ff.png')
            b = Image.open(M + 'ff.png').convert('RGB').filter(ImageFilter.GaussianBlur(14))
            Image.blend(b, Image.new('RGB', (W, H), (250, 240, 220)), 0.3).save(M + 'fondo_fine.png')
        rv.fondo_fine = f

    def main(self):
        rv = self.rv
        def pop_audio():
            run('ffmpeg', '-v', 'error', '-y', '-i', rv.L + 'audio/pop.mp3', '-af', 'volume=-14dB', '-ar', 48000, rv.L + 'audio/pop_q.wav')
            return [('audio/pop_q.wav', t) for t in self.POP]
        rv.main(voci_extra=pop_audio() if 'anteprima' not in sys.argv and 'prova' not in sys.argv else ())


def contatti():
    p = carta(940, 330, 23, fondo=BIANCO, macchia=BIANCO, bruciato=BIANCO, frast=1); d = ImageDraw.Draw(p)
    for i, (n, t) in enumerate(CONTATTI):
        d.text((80, 80 + i * 84), n, font=LORA(52), fill=INK); d.text((940 - 40, 82 + i * 84), t, font=TIT(52), fill=BLU, anchor='ra')
    d.line([(90, 252), (900, 252)], fill=ARANCIO, width=4)
    d.text((470, 300), MAIL, font=TIT(50), fill=ROSSO, anchor='mm'); return p
