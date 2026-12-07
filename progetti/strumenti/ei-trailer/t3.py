"""Trailer 3 «Stringi il pugno» (EI 22/12). Regia: pacchetto/A_trailer/trailer_3_stringi_il_pugno/scene.md.
Un trailer che si fa con il corpo: solo mani su blu notte, un cronometro discreto in basso dal pugno all'«Adesso apri»."""
from motore import Trailer, libro_png, L, FD

tr = Trailer(3, 'Stringi il pugno', 'Stringi un pugno. Adesso.',
             {1: [1], 2: [2], 3: [3], 4: [4], 5: [5], 6: [6], 7: [7], 8: [8], 9: [9], 10: [10], 11: [11], 12: [12, 13], 13: [14],
              14: [15], 15: [16]}, grade='eq=saturation=0.8')
# cronometro: 0:00 all'inizio della scena 2, oltre 1:00 alla scena 8, fermo alla scena 11
C0 = tr.G(tr.INI[2]) + 0.3
C8 = tr.G(tr.INI[8]) + 0.3
CSTOP = tr.G(tr.cap(11)[0])
RATE = 62.0 / (C8 - C0)


def crono(s):
    """drawtext del cronometro nel tempo della scena; si ferma a CSTOP"""
    inizio = tr.G(tr.INI[s.k]) - s.g0          # tempo video all'inizio della scena
    v = f"{RATE:.5f}*(min(t+{inizio:.3f}\\,{CSTOP:.3f})-{C0:.3f})"
    fs, y = (54, 1430) if s.fmt == '9x16' else (44, 960)
    x = '(w-tw)/2' if s.fmt == '9x16' else '560-tw/2'
    s.filtro(f"drawtext=fontfile={FD}EBG-Medium.ttf:fontsize={fs}:fontcolor=0x98A2A5:shadowcolor=black@0.6:shadowx=2:shadowy=2:"
             f"text='%{{eif\\:floor(max(0\\,{v})/60)\\:d}}\\:%{{eif\\:mod(floor(max(0\\,{v}))\\,60)\\:d\\:2}}':x={x}:y={y}"
             + (":enable='gte(t,0.3)'" if s.k == 2 else ''))


DRONE = dict(vol=0.28, loop=True)


@tr.scena(1)
def _(s):
    s.base(s.clip('t3_01'))


@tr.scena(2)
def _(s):
    s.base(s.clip('t3_02')); crono(s)
    s.testo(['Stringi un pugno. Adesso.'], s.w('stringi') - 0.2, y=600)


@tr.scena(3)
def _(s):
    s.base(s.clip('t3_03')); crono(s)


@tr.scena(4)
def _(s):
    s.base(s.clip('t3_04')); crono(s)
    s.testo(['Tieni.'], s.w('tieni') - 0.2, y=600, corpo=84)


@tr.scena(5)
def _(s):
    s.base(s.clip('t3_05')); crono(s)
    s.sfx('t3_drone.mp3', **DRONE)
    s.testo(['Non è una posizione in cui vivere.'], s.w('posizione') - 0.9, y=600)


@tr.scena(6)
def _(s):
    # il pugno in dissolvenza su altre mani chiuse
    q = (s.L - 2.0) / 4 + 0.75
    pezzi = [(s.clip('t3_05', a=6.0, dur=2.0), 2.0)]
    for n in ('t3_06a', 't3_06b', 't3_06c', 't3_06d'):
        pezzi.append((s.clip(n, dur=q), q))
    s.seq(pezzi, xfade=0.75); crono(s)
    s.sfx('t3_drone.mp3', **DRONE)
    s.testo(['Viviamo a pugno chiuso.'], s.w('viviamo') - 0.3, y=600)


@tr.scena(7)
def _(s):
    # due cartelli, uno dopo l'altro, le parole che si stringono fino a toccarsi
    s.base(s.blu()); crono(s)
    s.sfx('t3_drone.mp3', **DRONE)
    s.testo(['Non voglio perderti.'], 0.2, y=900, corpo=76, ombra=False)
    s.testo(['Ci tengo.'], s.w('tengo') - 0.5, y=1000, corpo=76, ombra=False)


@tr.scena(8)
def _(s):
    s.base(s.clip('t3_08')); crono(s)
    s.sfx('t3_drone.mp3', **DRONE)
    s.testo(['Tieni ancora.'], 0.2, y=600, corpo=84)


@tr.scena(9)
def _(s):
    s.base(s.clip('t3_09')); crono(s)
    s.sfx('t3_drone.mp3', **DRONE)
    s.testo(["Nemmeno l'amore. Soprattutto l'amore."], s.w('nemmeno') - 0.3, y=600)


@tr.scena(10)
def _(s):
    s.base(s.clip('t3_10')); crono(s)
    s.sfx('t3_drone.mp3', **DRONE)
    s.testo(['Solo il segno delle unghie sul palmo.'], s.w('segno') - 0.8, y=600)


@tr.scena(11)
def _(s):
    # il cronometro si ferma; silenzio totale per due secondi
    c = s.clip('t3_04', a=4.0, dur=1.0, vel=1.0)
    s.base(s.fermo(c, s.L)); crono(s)
    s.testo(['Adesso apri.'], 0.2, y=600, corpo=84)


@tr.scena(12)
def _(s):
    t = s.capo(13) - 0.3
    a = s.clip('t3_12a', dur=t)
    b = s.clip('t3_12b', dur=s.L - t + 0.8)
    s.seq([(a, t), (b, s.L - t + 0.8)], xfade=0.8)
    s.testo(['Una mano che può finalmente toccare.'], s.w('toccare') - 1.6, y=520)


@tr.scena(13)
def _(s):
    lib = libro_png(L + 't3/libro.png', x=470, y=560, h=520, rot=-3, buio=0.25, caldo=0.2)
    s.base(s.clip('t3_13', sopra=lib))
    s.testo(['Eredità Invisibili · su Amazon e in libreria'], s.w('scritto') - 0.3, y=400, corpo=54)


@tr.scena(14)
def _(s):
    s.evento()


@tr.scena(15)
def _(s):
    s.chiusura('Un dito alla volta. Un giorno alla volta. Un lasciar andare alla volta.')


# il pianoforte entra quando la mano si apre (scena 12)
tr.musica = [dict(file='t3_piano.wav', da=tr.G(tr.INI[12]) + 0.4, loop=True, fin=2.0)]

if __name__ == '__main__':
    tr.main()
