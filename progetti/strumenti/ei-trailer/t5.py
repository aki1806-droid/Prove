"""Trailer 5 «Domani ne facciamo uno più bello» (EI 22/12). Regia: pacchetto/A_trailer/trailer_5_*/scene.md.
Costruzione e vento: il fortino cresce, il vento lo disfa (il pianoforte si ferma), sull'ultima frase il vento scorre
al contrario. Schermo diviso in apertura, parole una alla volta nella scena 11."""
from PIL import Image, ImageDraw, ImageFilter
from motore import Trailer, libro_png, L, F, DIM, TESTO

CALDO = 'eq=saturation=0.85:brightness=-0.02'
tr = Trailer(5, 'Domani ne facciamo uno più bello', 'Il fortino è durato due giorni.',
             {1: [1], 2: [2, 3, 4], 3: [5], 4: [6], 5: [7, 8], 6: [9], 7: [10], 8: [11], 9: [12], 10: [13], 11: [14],
              12: [15], 13: [16], 14: [17]}, grade=CALDO)


def dopo(s, p, i, fine=False):
    """la parola p, prima occorrenza dal capoverso i in poi (tempo della scena)"""
    t0 = tr.CAP[i - 1]['inizio'] - 0.05
    h = [w for w in tr._hits(p) if w[1] >= t0][0]
    return s.rel(h[2] if fine else tr.snap(h[1]))


@tr.scena(1)
def _(s):
    # schermo diviso: a sinistra il ramo fermo, a destra le mani che lo trasformano
    a = s.clip('t5_01a')
    b = s.clip('t5_01b')
    if s.fmt == '9x16':
        s.fc.append(f"[{a}]crop=538:1920:300:0[sx];[{b}]crop=538:1920:240:0[dx];"
                    f"[sx]pad=542:1920:0:0:color=0x091521[sx2];[sx2][dx]hstack,setsar=1[split]")
    else:
        # in 16:9 la clip sta a destra (608 px da x=1182): metà sinistra dal ramo, metà destra dalle mani
        s.fc.append(f"[{b}]crop=302:1080:1488:0[dx];[{a}]drawbox=x=1484:y=0:w=4:h=1080:color=0x091521:t=fill[sx];"
                    f"[sx][dx]overlay=1488:0,setsar=1[split]")
    s.base('split')
    s.testo(['Infinite possibilità.'], s.w('possibilità') - 0.4, y=560, corpo=64)
    s.testo(['Una sola funzione.'], s.w('funzione') - 0.4, y=1380, corpo=64)


@tr.scena(2)
def _(s):
    # tre stacchi brevi: il ramo piantato, la foglia posata, i sassi in fila
    t3, t4 = s.capo(3) - 0.2, s.capo(4) - 0.2
    s.seq([(s.clip('t5_02a', dur=t3), t3), (s.clip('t5_02b', dur=t4 - t3), t4 - t3), (s.clip('t5_02c', dur=s.L - t4), s.L - t4)])
    s.testo(['Un muro.'], s.w('muro') - 0.3, t3, y=600)
    s.testo(['Un mattone magico.'], s.w('mattone') - 0.3, t4, y=600)


@tr.scena(3)
def _(s):
    # il fortino finito; il sole gira veloce: giorno, notte, giorno
    s.base(s.clip('t5_03', vel=s.L / 9.9, dur=s.L))
    s.testo(['Il fortino è durato due giorni.'], 0.3, y=600)


@tr.scena(4)
def _(s):
    # il vento in rallentatore; il pianoforte si ferma, restano i sassi
    s.base(s.clip('t5_04'))
    s.sfx('t5_vento.mp3', vol=0.32, d=s.D, loop=True)
    s.testo(['I sassi sono rimasti lì, soli.'], s.w('soli') - 1.6, y=600)


@tr.scena(5)
def _(s):
    # le scarpe piccole davanti ai resti, la camera sale fino alle mani. Silenzio.
    s.base(s.clip('t5_05'))


@tr.scena(6)
def _(s):
    # fermo: la frase, poi due secondi senza voce
    c = s.clip('t5_05', a=7.6, dur=0.3, vel=1.0)
    s.base(s.fermo(c, s.L))


@tr.scena(7)
def _(s):
    s.base(s.blu())
    s.testo(['Bene. Domani ne facciamo uno più bello.'], 0.2, s.D + 0.5, y=960, corpo=74, corsivo=True, fade=0.6)


@tr.scena(8)
def _(s):
    s.base(s.clip('t5_08'))
    s.testo(['Solo il futuro.'], dopo(s, 'futuro', 11) - 0.3, y=600)


@tr.scena(9)
def _(s):
    # il vento al contrario: le foglie tornano, il fortino si ricompone
    s.base(s.clip('t5_04', inverti=True))
    s.testo(['La libertà dal passato.'], s.w('libertà') - 0.3, y=520, corpo=58)
    s.testo(['La fiducia nel futuro.'], dopo(s, 'fiducia', 12) - 0.3, y=620, corpo=58, ombra=False)
    s.testo(['Il coraggio di ricominciare.'], dopo(s, 'coraggio', 12) - 0.3, y=720, corpo=58, ombra=False)


@tr.scena(10)
def _(s):
    s.base(s.clip('t5_10', a=4.0))  # 1–3 s: una ciocca di capelli lunghi a destra, esclusa
    s.testo(['Giocare è il contrario di avere paura.'], dopo(s, 'paura', 13) - 1.4, y=600)


def parole_una_alla_volta(s, frase, tempi, y=600, corpo=66):
    """una sovrimpressione per parola, ciascuna entra sul suo tempo e resta; velatura sotto tutta la riga"""
    Wd, Hd = DIM[s.fmt]
    if s.fmt == '16x9': y, corpo, cx, larg = int(y * 1080 / 1920), int(corpo * 0.86), 560, 900
    else: cx, larg = 540, 960
    f = F(corpo, 'Italic')
    parole = frase.split()
    righe, riga = [], []
    for p in parole:
        if f.getlength(' '.join(riga + [p])) <= larg: riga.append(p)
        else: righe.append(riga); riga = [p]
    righe.append(riga)
    lh = int(corpo * 1.32); y0 = y - lh * len(righe) // 2
    # velatura
    larghezza = max(f.getlength(' '.join(r)) for r in righe)
    v = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    ImageDraw.Draw(v).rounded_rectangle((cx - larghezza / 2 - 40, y0 - 30, cx + larghezza / 2 + 40, y0 + lh * len(righe) + 10),
                                        radius=60, fill=(5, 10, 18, 120))
    s.immagine(v.filter(ImageFilter.GaussianBlur(22)), tempi[0] - 0.3, s.D, fade=0.4, fout=0.5)
    k = 0
    for n, r in enumerate(righe):
        x = cx - f.getlength(' '.join(r)) / 2
        for j, p in enumerate(r):
            px = x + f.getlength(' '.join(r[:j]) + (' ' if j else ''))
            im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
            sh = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
            ImageDraw.Draw(sh).text((px + 2, y0 + n * lh + 3), p, font=f, fill=(0, 0, 0, 200))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(4)))
            ImageDraw.Draw(im).text((px, y0 + n * lh), p, font=f, fill=TESTO + (255,))
            s.immagine(im, tempi[k] - 0.05, s.D, fade=0.25, fout=0.5)
            k += 1


@tr.scena(11)
def _(s):
    # il fortino intero al tramonto; le parole compaiono una alla volta insieme alla voce
    s.base(s.clip('t5_11'))
    frase = 'Bene. Domani ne facciamo uno più bello.'
    tempi, da = [], tr.CAP[13]['inizio']
    for p in ('bene', 'domani', 'ne', 'facciamo', 'uno', 'più', 'bello'):
        h = [w for w in tr._hits(p) if w[1] >= da][0]
        tempi.append(s.rel(h[1])); da = h[1]
    parole_una_alla_volta(s, frase, tempi, y=600)


@tr.scena(12)
def _(s):
    lib = libro_png(L + 't5/libro.png', x=330, y=880, h=520, rot=4, buio=0.3, caldo=0.25)
    s.base(s.clip('t5_12', sopra=lib))
    s.testo(['Eredità Invisibili · su Amazon e in libreria'], s.w('eredità') - 0.3, y=470, corpo=54)


@tr.scena(13)
def _(s):
    s.evento()


@tr.scena(14)
def _(s):
    s.chiusura('Un ramo. Una foglia. Due mani piccole. Il mondo intero.')


# pianoforte: entra con le mani al lavoro (scena 2), si ferma col vento (scena 4), rientra luminoso su «Bene» (scena 7)
tr.musica = [dict(file='t5_piano.wav', da=tr.G(tr.INI[2]) + 0.5, a=tr.G(tr.INI[4]) + 1.2, loop=False, fin=2.0, fout=1.8,
                  sale=False),
             dict(file='t5_piano.wav', da=tr.G(tr.INI[7]) + 0.2, src=20.0, loop=True, fin=0.4)]

if __name__ == '__main__':
    tr.main()
