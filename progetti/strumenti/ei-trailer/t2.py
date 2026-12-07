"""Trailer 2 «Poi passa» (EI 22/12). Regia: pacchetto/A_trailer/trailer_2_poi_passa/scene.md.
Un solo luogo, la fila alla cassa vista dal carrello; le tre battute compaiono a schermo nel silenzio;
il pianoforte entra soltanto sul sorriso dell'uomo."""
from motore import Trailer, libro_png, L

FREDDO = 'eq=saturation=0.5:brightness=-0.04:contrast=1.04,colorbalance=bs=0.12:bm=0.06:rs=-0.06:rm=-0.03'
CALDO = 'eq=saturation=0.6:brightness=-0.02'
tr = Trailer(2, 'Poi passa', 'Papà, perché quel signore ha una faccia triste?',
             {1: [1], 2: [2], 3: [3], 4: [4, 5], 5: [6], 6: [7], 7: [8], 8: [9], 9: [10, 11], 10: [12, 13], 11: [14], 12: [15],
              13: [16], 14: [17]}, grade=FREDDO)
BIP = 't2_beep.mp3'


def bip(s, da, a, passo=1.7, vol=0.22):
    t = da
    while t < a:
        s.sfx(BIP, at=t, vol=vol, d=0.3); t += passo


@tr.scena(1)
def _(s):
    s.base(s.clip('t2_01'))
    s.amb('t2_01', at=s.g0, vol=0.22); bip(s, s.g0 + 0.8, s.D)


@tr.scena(2)
def _(s):
    s.base(s.clip('t2_02')); s.amb('t2_02', vol=0.2); bip(s, 0.5, s.D, 2.1)


@tr.scena(3)
def _(s):
    s.base(s.clip('t2_03')); s.amb('t2_03', vol=0.2); bip(s, 0.9, s.D, 1.9)


@tr.scena(4)
def _(s):
    # carrello che avanza; sulla frase del grande il bip si ferma e resta solo la frase su blu notte
    t5 = s.capo(5) - 0.35
    a = s.clip('t2_01', a=2.0, dur=t5)
    b = s.blu(s.L - t5)
    s.seq([a, b])
    s.amb('t2_01', a=2.0, d=t5, vol=0.2); bip(s, 0.4, t5 - 0.6, 1.8)
    s.testo(['Papà, perché quel signore ha una faccia triste?'], t5 + 0.3, s.D + 0.5, y=960, corsivo=True, corpo=76, fade=0.6)


@tr.scena(5)
def _(s):
    # la spalla grigia comincia a ruotare: stacco prima che si veda il volto
    s.base(s.clip('t2_05', a=0.0, b=1.9))


@tr.scena(6)
def _(s):
    s.base(s.clip('t2_06')); s.amb('t2_06', vol=0.12)
    s.testo(['Non si dicono queste cose.'], s.w('dicono') - 0.35)


@tr.scena(7)
def _(s):
    # l'uomo di tre quarti da dietro: si intuisce la guancia che si solleva (solo i primi secondi, prima del profilo)
    t = s.w('sorriso', 2) - 2.5
    a = s.clip('t2_03', a=3.0, dur=t, grade=FREDDO)
    b = s.clip('t2_07', a=0.0, b=3.0, dur=s.L - t, grade=CALDO)
    s.seq([a, b])
    s.amb('t2_03', a=3.0, d=t, vol=0.08)
    s.testo(['Lo ha guardato davvero.'], s.w('davvero') - 0.6, t + 1.0)


@tr.scena(8)
def _(s):
    s.base(s.blu())
    s.testo(['Ha ragione, sa.', 'Oggi sono un po\' triste.'], s.w('ragione') - 0.4, s.D + 0.5, y=960, corpo=74, fade=0.6)


@tr.scena(9)
def _(s):
    # le gambe piccole smettono di dondolare (fermo immagine), poi la frase a schermo
    t11 = s.capo(11) - 0.3
    c = s.clip('t2_02', a=2.0, dur=2.6, vel=1.6, grade=CALDO)
    s.base(s.fermo(c, s.L))
    s.testo(["Anch'io a volte sono triste. Poi passa."], t11, s.D + 0.5, corsivo=True, corpo=72)


@tr.scena(10)
def _(s):
    s.base(s.clip('t2_10', grade=CALDO)); s.amb('t2_10', vol=0.12)
    s.testo(['La verità è la gentilezza più profonda.'], s.w('verità') - 0.3)


@tr.scena(11)
def _(s):
    s.base(s.clip('t2_11')); s.amb('t2_11', vol=0.15); bip(s, 1.0, s.D - 1, 2.4, 0.15)
    s.testo(['Il coraggio di ascoltare.'], s.w('coraggio') - 0.3)


@tr.scena(12)
def _(s):
    lib = libro_png(L + 't2/libro.png', x=320, y=700, h=600, rot=-7, buio=0.3, caldo=0.18)
    s.base(s.clip('t2_12', sopra=lib, grade=CALDO)); s.amb('t2_12', vol=0.1)
    s.testo(['Eredità Invisibili · su Amazon e in libreria'], s.w('scritto') - 0.3, y=470, corpo=54)


@tr.scena(13)
def _(s):
    s.evento()


@tr.scena(14)
def _(s):
    s.chiusura('Poi passa.')


# il pianoforte entra sul sorriso dell'uomo (scena 7)
tr.musica = [dict(file='t2_piano.wav', da=tr.G(tr.parola('sorriso', 2)) - 0.3, loop=False, fin=3.0)]

if __name__ == '__main__':
    tr.main()
