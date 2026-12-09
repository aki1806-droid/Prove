# Video 3 «Tre passi»: senza voce, la clessidra sempre dietro, cartelli tipografici a tempo di archi pizzicati.
import os, subprocess
from PIL import Image, ImageDraw, ImageFilter


def costruisci(m):
    W, H, V, P, LAV, S = m.W, m.H, m.V, m.P, m.LAV, m.S
    D = 0.4
    tagli = [0, 3, 8, 12, 17, 22, 27, 31, 35]
    L = [b - a for a, b in zip(tagli, tagli[1:])]
    dur = [l + D for l in L[:-1]] + [L[-1]]
    cy = (m.TOP + H - m.BOT) / 2
    G = os.path.join(P('pacchetto', 'materiali', 'grafiche'))

    def ov(nome, f):
        img = m.tela(); f(img); return m.png(img, nome)

    # la clessidra rallentata tre volte, sfocata e appena scurita dietro ai cartelli
    T0 = {0: 0, 3: 0.3, 8: 2.0, 12: 0.3, 17: 2.0, 22: 0.3, 27: 2.0}   # solo i primi 4 s (la clip poi zooma troppo), sotto le dissolvenze

    def fondo(T, nitida=False):
        t0 = T0[T]
        f = ('setpts=1.2*PTS' if nitida else 'setpts=3*PTS,gblur=sigma=7,eq=brightness=-0.06:saturation=0.9')
        return ('clip', 'clessidra', round(t0, 2), 0.5, f)

    def sposta(img, cx):
        # disegna centrato su W/2 e poi sposta la colonna a cx (per il 16:9)
        out = m.tela(); dx = int(cx - W / 2)
        if dx >= 0: out.alpha_composite(img, (dx, 0))
        else: out.alpha_composite(img, (0, 0), (-dx, 0))
        return out

    def cerchio(img, n, x, y, r):
        d = ImageDraw.Draw(img)
        d.ellipse((x - r, y - r, x + r, y + r), outline=m.ORO + (255,), width=max(3, int(4 * S)))
        d.text((x, y + r * 0.04), str(n), font=m.font('corsivo', r * 1.25 / S), fill=m.ORO, anchor='mm')

    def scheda(img, nome, cx, cy_, alt):
        c = Image.open(os.path.join(G, nome)).convert('RGBA'); c = c.resize((int(c.width * alt / c.height), alt), Image.LANCZOS)
        d = ImageDraw.Draw(c); d.rectangle((0, 0, c.width - 1, c.height - 1), outline=m.ORO + (200,), width=2)
        m.incolla_copertina(img, c, cx, cy_, bagliore=False)

    sc = []
    # 1 gancio: la clessidra a fuoco
    sc.append(m.scena(0, dur[0], fondo(0, nitida=True), ov('o0.png', lambda i: m.citazione(i, ['Oggi alle 20 si chiude.'], m.TOP + (230 if V else 120), 92))))

    # 2 tre libri, un solo cammino: le copertine entrano da sinistra una dopo l'altra
    alt2 = 430 if V else 420
    base2 = m.scena(1, dur[1], fondo(3), ov('o1.png', lambda i: m.righe_centrate(i, [('Tre libri.', 'corsivo', 92, m.CREMA, 0, 1.2), ('Un solo cammino.', 'corsivo', 92, m.CREMA, 0, 1.2)], m.TOP + (230 if V else 130))))
    cs = [m.copertina(k, alt2) for k in range(3)]; gap = int(alt2 * 0.12)
    x = (W - sum(c.width for c in cs) - 2 * gap) / 2; ycop = cy + (120 if V else 110); entra = []
    for k, c in enumerate(cs):
        img = m.tela(); m.incolla_copertina(img, c, x + c.width / 2, ycop, bagliore=True)
        entra.append((m.png(img, f'cop2_{k}.png'), int(x + c.width + 40), 0.5 + k * 0.9)); x += c.width + gap
    sc.append(animata(m, base2, dur[1], entra, os.path.join(LAV, 'scena01b.mp4')))

    # 3 resta Il Volo delle Radici, il bollino pulsa
    alt3 = 640 if V else 560; c3 = m.copertina(0, alt3); y3 = cy + (110 if V else 70)

    def f3(img):
        m.righe_centrate(img, [('La prima tappa è in regalo.', 'corsivo', 86, m.CREMA, 0, 1.2)], m.TOP + (200 if V else 95))
        m.incolla_copertina(img, c3, W / 2, y3)
    base3 = m.scena(2, dur[2], fondo(8), ov('o2.png', f3))
    r = int(alt3 * 0.17); b = Image.new('RGBA', (2 * r + 24, 2 * r + 24), (0, 0, 0, 0)); m.bollino(b, r + 12, r + 12, r)
    bp = os.path.join(LAV, 'bollino.png'); b.save(bp)
    bx, by = W / 2 + c3.width * 0.40, y3 - c3.height * 0.40
    sc.append(pulsa(m, base3, dur[2], bp, bx, by, os.path.join(LAV, 'scena02b.mp4')))

    # 4-6 i tre passi: cerchio d'oro con il numero, la frase, la scheda in piccolo
    passi = [(1, ['Prenota il posto', 'per il 22 dicembre'], 'pg_ig_2.jpg'),
             (2, ['Carica la foto del libro', 'o prenota una copia'], 'pg_ig_3.jpg'),
             (3, ['Il link per scaricare', "l'ebook arriva subito"], 'pg_ig_4.jpg')]
    for j, (n, righe, sch) in enumerate(passi):
        def fp(img, n=n, righe=righe, sch=sch):
            if V:
                cerchio(img, n, W / 2, m.TOP + 95, 62)
                m.righe_centrate(img, [(t, 'corsivo', 72, m.CREMA, 0, 1.2) for t in righe], m.TOP + 270)
                scheda(img, sch, W / 2, m.TOP + 400 + 330, 640)
            else:
                col = m.tela()
                cerchio(col, n, W / 2, cy - 170, 62)
                m.righe_centrate(col, [(t, 'corsivo', 74, m.CREMA, 0, 1.25) for t in righe], cy + 10)
                img.alpha_composite(sposta(col, W * 0.33))
                scheda(img, sch, W * 0.70, cy - 10, 640)
        sc.append(m.scena(3 + j, dur[3 + j], fondo(tagli[3 + j]), ov(f'o{3 + j}.png', fp)))

    # 7 cartello dell'offerta, 8 chiusura comune
    sc.append(m.scena(6, dur[6], fondo(27), ov('o6.png', lambda i: m.cartello_offerta(i, 'FINO A STASERA ALLE 20'))))
    sc.append(m.scena(7, dur[7], ('tinta',), ov('o7.png', m.chiusura)))

    # «CHIUDE ALLE 20», fisso in basso dal secondo 3 alla fine
    def conto(img):
        d = ImageDraw.Draw(img); f = m.font('jost', 34, 500); testo = 'CHIUDE ALLE 20'
        larg = sum(d.textlength(c, font=f) for c in testo) + 6 * S * (len(testo) - 1)
        y = H - m.BOT - (40 * S if V else 10); h = 64 * S
        x0, x1 = W / 2 - larg / 2 - 34 * S, W / 2 + larg / 2 + 34 * S
        d.rounded_rectangle((x0, y - h, x1, y), radius=int(h / 2), fill=m.NOTTE + (190,), outline=m.ORO + (255,), width=max(2, int(3 * S)))
        m.spaziato(d, (W / 2, y - h / 2 - 22 * S), testo, f, m.ORO, 6 * S)
    subs = [(3.0, 35.0, ov('conto.png', conto))]

    # musica: archi pizzicati fino a 31, sfumano entro 33, gli ultimi due secondi in silenzio. Livello -14 LUFS
    tot = tagli[-1]; mix = os.path.join(LAV, 'mix.wav')
    fc = ("[0:a]atrim=0:33,afade=t=in:d=0.3,afade=t=out:st=31:d=2,apad=whole_dur=%.2f,"
          "loudnorm=I=-14:TP=-1.5:LRA=11,volume=-0.5dB,alimiter=limit=0.84:level=disabled[a]" % tot)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('audio', 'pizzicato_v3.mp3'), '-filter_complex', fc, '-map', '[a]',
                    '-ar', '48000', '-ac', '2', mix], check=True)
    out_dir = P('output', 'promo'); os.makedirs(out_dir, exist_ok=True)
    out = os.path.join(out_dir, f'promo_3_{m.FMT}.mp4')
    m.unisci(sc, dur, D, subs, mix, out)
    print('scritto', out)


def animata(m, base, dur, entra, out):
    """sopra a una scena già fatta fa entrare da sinistra dei PNG a tutto quadro: (png, bordo destro, istante)"""
    args = ['-i', base]; fc = []; prev = '[0:v]'
    for k, (p, xr, a) in enumerate(entra):
        args += ['-loop', '1', '-t', str(dur), '-i', p]
        e = f"min(max((t-{a})/0.8,0),1)"
        fc.append(f"{prev}[{k + 1}:v]overlay=x='-{xr}*pow(1-{e},3)':y=0:eval=frame[o{k}]"); prev = f'[o{k}]'
    fc[-1] = fc[-1].rsplit('[', 1)[0] + '[v]'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', ';'.join(fc), '-map', '[v]', '-t', str(dur),
                    '-r', str(m.FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], check=True)
    return out


def pulsa(m, base, dur, png, cx, cy, out):
    """il bollino che pulsa piano sopra la copertina"""
    fc = (f"[1:v]format=rgba,scale=w='trunc(iw*(1+0.07*sin(2*PI*t*1.4))/2)*2':h=-2:eval=frame,fade=in:st=0.3:d=0.4:alpha=1[b];"
          f"[0:v][b]overlay=x='{cx:.0f}-w/2':y='{cy:.0f}-h/2':eval=frame[v]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', base, '-loop', '1', '-t', str(dur), '-i', png, '-filter_complex', fc, '-map', '[v]',
                    '-t', str(dur), '-r', str(m.FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], check=True)
    return out
