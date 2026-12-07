"""Trailer 4 «Ti voglio bene, papà» (EI 22/12). Regia: pacchetto/A_trailer/trailer_4_ti_voglio_bene_papa/scene.md.
Una confessione: i primi venti secondi a schermo nero, solo voce e testo; la luce arriva con la frase del bambino.
Il più nudo dei sei: nessun effetto, solo il pianoforte dalla scena 3."""
from motore import Trailer, libro_png, L

CALDO = 'eq=saturation=0.7:brightness=-0.03'
tr = Trailer(4, 'Ti voglio bene, papà', 'Dopo che hai urlato.',
             {1: [1], 2: [2], 3: [3], 4: [4], 5: [5], 6: [6], 7: [7], 8: [8, 9], 9: [10], 10: [11], 11: [12], 12: [13],
              13: [14]}, coda=3.5, grade=CALDO)


@tr.scena(1)
def _(s):
    # nero, una sola riga piccola in basso
    s.base(s.nero())
    s.testo(['Una frase che nessuno ti dice mai.'], s.g0 + 0.6, y=1420, corpo=44, ombra=False)


@tr.scena(2)
def _(s):
    # ancora nero: le tre condizioni compaiono una alla volta e restano
    s.base(s.nero())
    s.testo(['dopo che hai urlato'], s.w('urlato') - 0.3, y=820, corpo=60, ombra=False, fout=0.3)
    s.testo(['dopo che hai perso la pazienza'], s.w('perso') - 0.3, y=960, corpo=60, ombra=False, fout=0.3)
    s.testo(['dopo che sei stato la versione peggiore di te stesso'], s.w('versione') - 0.6, y=1130, corpo=60,
            ombra=False, fout=0.3)


@tr.scena(3)
def _(s):
    # il nero si apre: lama di luce da una porta socchiusa
    s.base(s.clip('t4_03'))
    s.testo(['Ti voglio bene, papà.'], 0.15, y=1250, corsivo=True, corpo=78)


@tr.scena(4)
def _(s):
    s.base(s.clip('t4_04'))
    s.testo(['Senza condizioni. Senza clausole in piccolo.'], s.w('condizioni') - 0.5, y=1250)


@tr.scena(5)
def _(s):
    s.base(s.clip('t4_05'))


@tr.scena(6)
def _(s):
    q = (s.L + 1.0) / 3
    s.seq([(s.clip(n, dur=q), q) for n in ('t4_06a', 't4_06b', 't4_06c2')], xfade=0.5)
    s.testo(['Avevo alzato la voce.'], s.w('alzato') - 0.4, y=600)


@tr.scena(7)
def _(s):
    # i piedi piccoli arrivano accanto a quelli dell'adulto
    s.base(s.clip('t4_073', a=1.2))


@tr.scena(8)
def _(s):
    # la mano piccola sul ginocchio: fermo, a lungo
    c = s.clip('t4_08', dur=3.5)
    f = s.fermo(s.clip('t4_08', a=3.4, dur=0.2), s.L - 3.5)
    s.seq([(c, 3.5), (f, s.L - 3.5)])
    s.testo(["L'ha detto perché era vero."], s.capo(9) - 0.2, y=600)


@tr.scena(9)
def _(s):
    s.base(s.clip('t4_09'))
    s.testo(['Un amore che si meritava.'], s.capo(10) + 1.4, y=600)


@tr.scena(10)
def _(s):
    s.base(s.clip('t4_102'))
    s.testo(['Un padre stanco e imperfetto.'], s.w('stanco') - 0.5, y=600)


@tr.scena(11)
def _(s):
    lib = libro_png(L + 't4/libro.png', x=450, y=660, h=460, rot=0, buio=0.3, caldo=0.25)
    # fotogramma fermo (quello su cui è calibrato il libro) e spinta lenta su tutto, libro compreso
    c = s.clip('t4_11', a=3.0, dur=0.2, vel=1.0, sopra=lib)
    f = s.fermo(c, s.L)
    Wd, Hd = (1080, 1920) if s.fmt == '9x16' else (1920, 1080)
    z = f"(1+0.06*t/{s.L})"
    s.fc.append(f"[{f}]scale=w='trunc({Wd}*{z}/2)*2':h='trunc({Hd}*{z}/2)*2':eval=frame,crop={Wd}:{Hd},noise=alls=5:allf=t,setsar=1,format=yuv420p[spinta]")
    s.base('spinta')
    s.testo(['Eredità Invisibili · su Amazon e in libreria'], s.w('eredità') - 0.3, y=1400, corpo=54)


@tr.scena(12)
def _(s):
    s.evento()


@tr.scena(13)
def _(s):
    s.chiusura("In quelle quattro parole c'è tutto ciò che devo ancora imparare.")


# prima nota di pianoforte con la luce (scena 3)
tr.musica = [dict(file='t4_piano.wav', da=tr.G(tr.INI[3]) + 0.1, loop=True, fin=0.3)]

if __name__ == '__main__':
    tr.main()
