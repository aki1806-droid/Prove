"""Trailer 6 «Sarò felice quando» (EI 22/12). Regia: pacchetto/A_trailer/trailer_6_*/scene.md.
Costruito sul suono: un elenco di «quando» che si accumula in silenzio (agenda, calendario che scorre), poi stacco al nero;
il cucchiaio sul barattolo diventa il ritmo, la risata del bambino, il pianoforte che entra dopo. Si chiude con la risata."""
from PIL import Image, ImageDraw
from motore import Trailer, libro_png, L, F, DIM, TESTO, ARG, ORO

tr = Trailer(6, 'Sarò felice quando', 'Sarò felice quando', {k: [k] for k in range(1, 15)}, grade='eq=saturation=0.85')
TESTA = 'Sarò felice quando'
QUANDO = ['quando avrò risolto quel problema', 'quando avrò ottenuto quel risultato', 'quando la vita si sarà sistemata']


def dopo(s, p, i, fine=False):
    t0 = tr.CAP[i - 1]['inizio'] - 0.05
    h = [w for w in tr._hits(p) if w[1] >= t0][0]
    return s.rel(h[2] if fine else tr.snap(h[1]))


# ---------- l'elenco che si accumula ----------
def schema(fmt):
    """intestazione e righe: (testo, y, corpo, alfa)"""
    if fmt == '9x16': cx, hy, hc, y, passo, c0, ymax = 540, 330, 76, 470, 100, 52, 1470
    else: cx, hy, hc, y, passo, c0, ymax = 960, 100, 64, 200, 64, 44, 1000
    righe = [(q, y + k * passo, c0, 1.0) for k, q in enumerate(QUANDO)]
    # poi sempre più fitti, fino a riempire lo schermo
    yy, k, p, c, a = y + 3 * passo, 0, passo * 0.85, c0 * 0.92, 0.8
    while yy <= ymax:
        righe.append((QUANDO[k % 3], yy, int(c), a))
        yy += p; k += 1; p = max(passo * 0.42, p * 0.9); c = max(c0 * 0.6, c * 0.95); a = max(0.3, a * 0.92)
    return cx, (TESTA, hy, hc), righe


def riga_png(fmt, testo, y, corpo, alfa=1.0, corsivo=False):
    Wd, Hd = DIM[fmt]
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    cx = schema(fmt)[0]
    ImageDraw.Draw(im).text((cx, y), testo, font=F(corpo, 'Italic' if corsivo else 'Regular'), fill=TESTO + (int(255 * alfa),), anchor='ma')
    return im


def lista_png(fmt, n=None):
    """intestazione + le prime n righe (tutte se None)"""
    cx, (t, hy, hc), righe = schema(fmt)
    im = riga_png(fmt, t, hy, hc, corsivo=True)
    for r in righe[:n]: im.alpha_composite(riga_png(fmt, *r))
    return im


def agenda_png(fmt):
    """le righe diventano caselle: un riquadro per riga e l'ora a sinistra"""
    Wd, Hd = DIM[fmt]
    cx, _, righe = schema(fmt)
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    mezza = 470 if fmt == '9x16' else 620
    for k, (_, y, c, a) in enumerate(righe):
        h = c * 1.25
        d.rounded_rectangle((cx - mezza, y - c * 0.18, cx + mezza, y - c * 0.18 + h), radius=8, outline=ARG + (int(150 * a),), width=2)
        d.text((cx - mezza + 14, y + c * 0.1), f'{8 + k % 12}:00', font=F(max(18, int(c * 0.45))), fill=ARG + (int(200 * a),))
    return im


MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto', 'settembre', 'ottobre', 'novembre',
        'dicembre']


def calendario_png(fmt, path):
    """i dodici mesi uno sotto l'altro, da far scorrere veloce"""
    Wd, _ = DIM[fmt]
    cw, rh, tit = (140, 108, 96) if fmt == '9x16' else (120, 62, 72)
    blocco = tit + 50 + 6 * rh + 40
    H = blocco * 12 + 400
    im = Image.new('RGB', (Wd, H), (9, 21, 33)); d = ImageDraw.Draw(im)
    x0 = Wd // 2 - 7 * cw // 2
    import datetime
    for m in range(12):
        y = 200 + m * blocco
        d.text((Wd // 2, y), MESI[m], font=F(int(tit * 0.7), 'Italic'), fill=ORO, anchor='ma')
        for j, g in enumerate('LMMGVSD'):
            d.text((x0 + j * cw + cw // 2, y + tit), g, font=F(int(rh * 0.32)), fill=ARG, anchor='ma')
        primo = datetime.date(2027, m + 1, 1).weekday()
        giorni = ((datetime.date(2027 + (m == 11), (m + 1) % 12 + 1, 1) - datetime.date(2027, m + 1, 1)).days)
        for g in range(giorni):
            c, r = (primo + g) % 7, (primo + g) // 7
            xx, yy = x0 + c * cw, y + tit + 50 + r * rh
            d.rectangle((xx + 3, yy + 3, xx + cw - 3, yy + rh - 3), outline=(60, 76, 92), width=2)
            d.text((xx + 12, yy + 8), str(g + 1), font=F(int(rh * 0.3)), fill=TESTO)
    im.save(path)
    return H


@tr.scena(1)
def _(s):
    # la frase da sola, con un cursore che lampeggia dopo «quando». Silenzio.
    s.base(s.blu())
    cx, (t, hy, hc), _ = schema(s.fmt)
    s.immagine(riga_png(s.fmt, t, hy, hc, corsivo=True), s.g0 + 0.1, s.D, fade=0.4, fout=0.04)
    x = cx + F(hc, 'Italic').getlength(t) / 2 + 14
    s.filtro(f"drawbox=x={x:.0f}:y={hy + hc * 0.18:.0f}:w=4:h={hc * 0.8:.0f}:color=0xEEF2F4:t=fill:"
             f"enable='gte(t,{s.g0 + 0.5})*lt(mod(t,1.0),0.55)'")


@tr.scena(2)
def _(s):
    # sotto la frase si impilano i «quando», uno per riga, sempre più fitti
    s.base(s.blu())
    cx, (t, hy, hc), righe = schema(s.fmt)
    s.immagine(riga_png(s.fmt, t, hy, hc, corsivo=True), 0, s.D, fade=0.04, fout=0.04)
    tempi = [dopo(s, 'quando', 2), s.w('ottenuto') - 0.45, s.w('vita') - 0.55]
    fine3 = s.w('sistemata') + 0.6
    passo = max(0.12, (s.L - 0.2 - fine3) / max(1, len(righe) - 3))
    for k, r in enumerate(righe):
        da = tempi[k] if k < 3 else fine3 + (k - 3) * passo
        s.immagine(riga_png(s.fmt, *r), da, s.D, fade=0.3 if k < 3 else 0.12, fout=0.04)


@tr.scena(3)
def _(s):
    # le righe diventano le caselle di un'agenda, poi un calendario che scorre veloce
    tc = s.w('costruisce') - 0.3
    b = s.blu(tc + 0.6)
    p = L + f't6/tmp_cal_{s.fmt}.png'
    Wd, Hd = DIM[s.fmt]
    H = calendario_png(s.fmt, p)
    dur = s.L - tc
    s.ins.extend(['-loop', '1', '-framerate', '30', '-t', str(dur), '-i', p]); i = s.ins.count('-i') - 1
    v = (H - Hd) / dur
    s.fc.append(f"[{i}:v]crop={Wd}:{Hd}:0:'min({H - Hd},t*{v:.1f})',format=yuv420p,setsar=1,trim=duration={dur},setpts=PTS-STARTPTS[cal]")
    s.seq([(b, tc + 0.6), ('cal', dur)], xfade=0.6)
    s.pieno = True
    s.immagine(lista_png(s.fmt), 0, tc + 0.6, fade=0.04, fout=0.6)
    s.immagine(agenda_png(s.fmt), 0.5, tc + 0.6, fade=0.8, fout=0.6)
    s.testo(['Abbiamo fatto della gioia un progetto.'], s.w('progetto') - 1.4, y=960, corpo=70)


@tr.scena(4)
def _(s):
    # una porta si apre su un'altra porta, che si apre su un'altra porta
    s.base(s.clip('t6_04'))
    s.testo(["Dietro c'è un altro quando."], s.w('dietro') - 0.3, y=1250)


@tr.scena(5)
def _(s):
    # stacco secco: tutto il testo cade via, nero
    n = s.nero()
    p = L + f't6/tmp_lista_{s.fmt}.png'
    lista_png(s.fmt).save(p)
    s.ins.extend(['-loop', '1', '-framerate', '30', '-t', str(s.D), '-i', p]); i = s.ins.count('-i') - 1
    s.fc.append(f"[{i}:v]format=rgba[lp];[{n}][lp]overlay=0:'if(lt(t,0.3),0,(t-0.3)*(t-0.3)*5200)':eval=frame:format=auto,"
                f"format=yuv420p[cade]")
    s.base('cade')


@tr.scena(6)
def _(s):
    s.base(s.clip('t6_06', grade='eq=saturation=0.45:brightness=-0.02'))
    s.testo(['Un pomeriggio qualunque.'], s.w('pomeriggio') - 0.4, y=1250)


@tr.scena(7)
def _(s):
    # a terra il cucchiaio e il barattolo; la mano piccola batte: si sente solo quel ritmo
    t = 4.5
    s.seq([s.clip('t6_07', a=0.3, dur=t), s.clip('t6_072', a=0.3, dur=s.L - t)])
    s.amb('t6_072', a=0.3, at=t, vol=2.5)


@tr.scena(8)
def _(s):
    # il battito si ferma, mezzo secondo di silenzio, poi la risata
    r = tr.parola('riso')
    fb = s.rel(min(a for a, b in tr.SIL if a > r))   # fine vera di «riso»: whisper allunga la parola sulla pausa
    tl = fb + 0.5
    s.seq([s.clip('t6_072', a=2.0, dur=tl, specchio=True), s.clip('t6_09a', a=0.0, dur=s.L - tl)])
    s.amb('t6_072', a=2.0, at=0, d=fb, vol=2.5)
    s.amb('t6_09a', a=0.4, at=tl, d=s.D - tl, vol=0.8)


@tr.scena(9)
def _(s):
    # le spalle piccole che sobbalzano da dietro, le gambe che scalciano; entra il pianoforte
    t = s.L * 0.5
    s.seq([s.clip('t6_09a', a=2.4, dur=t), s.clip('t6_09b2', dur=s.L - t)])
    s.amb('t6_09a', a=3.0, d=6.0, vol=0.3)
    s.testo(['Una risata. Piena, rotonda.'], s.w('risata') - 0.3, y=600)


@tr.scena(10)
def _(s):
    # un adulto di spalle sulla soglia; un punto interrogativo che si dissolve
    s.base(s.clip('t6_10'))
    s.testo(['?'], 0.3, 3.2, y=960, corpo=260, ombra=False, fade=0.4, fout=2.2)
    s.testo(['Ho cercato il motivo.'], s.w('cercato') - 0.4, y=1300)


@tr.scena(11)
def _(s):
    # tre dettagli in luce calda: il caffè, il sole sul muro, il cucchiaio sul barattolo
    q = (s.L + 1.0) / 3
    s.seq([(s.clip(n, dur=q), q) for n in ('t6_11a', 't6_11b', 't6_11c')], xfade=0.5)
    # le tre frasi si aggiungono una sotto l'altra e restano
    s.testo(['Per il caffè.'], dopo(s, 'caffè', 11) - 0.3, y=480, corpo=60)
    s.testo(['Per il sole.'], dopo(s, 'sole', 11) - 0.3, y=570, corpo=60)
    s.testo(['Per un cucchiaio su un barattolo vuoto.'], dopo(s, 'cucchiaio', 11) - 0.5, y=660, corpo=60)


@tr.scena(12)
def _(s):
    lib = libro_png(L + 't6/libro.png', x=343, y=820, h=560, rot=8, buio=0.3, caldo=0.25)
    s.base(s.clip('t6_12', sopra=lib))
    s.testo(['Eredità Invisibili · su Amazon e in libreria'], s.w('heredità') - 0.3, y=470, corpo=54)  # whisper: «Heredità»


@tr.scena(13)
def _(s):
    s.evento()


@tr.scena(14)
def _(s):
    s.chiusura("Forse un giorno smetterò di saperlo anch'io.")
    # sotto, lontana, torna la risata; negli ultimi due secondi niente musica
    s.amb('t6_09a', a=1.0, at=max(0.5, s.D - 3.6), d=3.2, vol=0.18)


# il pianoforte entra con la risata (scena 9) e tace negli ultimi due secondi
tr.musica = [dict(file='t6_piano.wav', da=tr.G(tr.INI[9]) + 0.4, a=tr.TOT - 2.0, loop=True, fin=1.5, fout=1.8, sale=False)]

if __name__ == '__main__':
    tr.main()
