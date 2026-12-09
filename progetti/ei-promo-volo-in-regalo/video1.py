# Video 1 «La domanda»: un solo sentiero, tre soste.
import json, os, subprocess

def costruisci(m):
    W, H, V, P, LAV = m.W, m.H, m.V, m.P, m.LAV
    T = json.load(open(P('voce', 'v1-tempi.json')))
    D = 0.4
    # tagli (secondi) e scene
    tagli = [0, 2.6, 6.7, 8.9, 10.7, 13.5, 19.2, 21.3, 23.5, 29.6, 34.1, 38.9, 47.0, 51.4]
    L = [b - a for a, b in zip(tagli, tagli[1:])]
    dur = [l + D for l in L[:-1]] + [L[-1]]
    cy = (m.TOP + H - m.BOT) / 2
    cov_alt = 620 if V else 520

    def ov(nome, f):
        img = m.tela(); f(img); return m.png(img, nome)

    sc = []
    # 0 gancio
    sc.append(m.scena(0, dur[0], ('tinta',), ov('o0.png', lambda i: m.citazione(i, ['Come facciamo a non perderci', 'mentre andiamo?'] if V else ['Come facciamo a non perderci mentre andiamo?'], cy, 84))))
    # 1 partenza sul sentiero
    sc.append(m.scena(1, dur[1], ('clip', 'sentiero', 0, 0.6), ov('o1.png', lambda i: m.etichetta(i, 'TAPPA 1 · LE RADICI'))))
    # 2 prima sosta: Il Volo delle Radici sul muretto, scaldata dalla lanterna
    def sosta(i, n, etich=None):
        def f(img):
            if etich: m.etichetta(img, etich)
            c = m.copertina(n, cov_alt); m.incolla_copertina(img, c, W / 2, cy + (60 if V else 40))
        return f
    fondo2 = m.fermo('sentiero', 4.2, os.path.join(LAV, 'fondo2.png'), scuro=0.6, sfoca=5, fy=0.7)
    sc.append(m.scena(2, dur[2], ('img', fondo2), ov('o2.png', sosta(2, 0, 'TAPPA 1 · LE RADICI'))))
    # 3 finestra con la pioggia, 4 la piccola mano che gira la pagina
    sc.append(m.scena(3, dur[3], ('clip', 'finestra', 0.3, 0.5)))
    sc.append(m.scena(4, dur[4], ('clip', 'mano', 0.2, 0.55)))
    # 5 la domanda del figlio, solo la frase
    q = ['Papà, hai scritto di dove veniamo.', 'Ma come facciamo a non perderci', 'mentre andiamo?'] if V else \
        ['Papà, hai scritto di dove veniamo.', 'Ma come facciamo a non perderci mentre andiamo?']
    sc.append(m.scena(5, dur[5], ('tinta',), ov('o5.png', lambda i: m.citazione(i, q, cy, 70 if V else 76))))
    # 6 il sentiero riprende, 7 seconda sosta: Mappe Silenziose
    sc.append(m.scena(6, dur[6], ('clip', 'sentiero', 4.3, 0.6), ov('o6.png', lambda i: m.etichetta(i, 'TAPPA 2 · LA ROTTA'))))
    fondo7 = m.fermo('sentiero', 8.8, os.path.join(LAV, 'fondo7.png'), scuro=0.6, sfoca=5, fy=0.7)
    sc.append(m.scena(7, dur[7], ('img', fondo7), ov('o7.png', sosta(7, 1, 'TAPPA 2 · LA ROTTA'))))
    # 8 il giardino all'alba
    sc.append(m.scena(8, dur[8], ('clip', 'giardino', 0.2, 0.5), ov('o8.png', lambda i: m.etichetta(i, "TAPPA 3 · L'EREDITÀ"))))
    # 9 terza sosta: Eredità Invisibili tra i sassi, e la frase del libro
    def f9(img):
        if V:
            m.citazione(img, ['Credevo di essere il maestro.', 'Poi ho guardato davvero.'], m.TOP + 170, 72)
            c = m.copertina(2, 560); m.incolla_copertina(img, c, W / 2, cy + 170)
        else:
            m.citazione(img, ['Credevo di essere il maestro. Poi ho guardato davvero.'], m.TOP + 70, 70)
            c = m.copertina(2, 560); m.incolla_copertina(img, c, W / 2, cy + 70)
    sc.append(m.scena(9, dur[9], ('clip', 'sassi', 0.3, 0.6, 'eq=brightness=-0.06'), ov('o9.png', f9)))
    # 10 le tre copertine in fila sul muretto, la lanterna al centro
    fondo10 = m.fermo('sentiero', 2.0, os.path.join(LAV, 'fondo10.png'), scuro=0.55, sfoca=6, fy=0.75)
    sc.append(m.scena(10, dur[10], ('img', fondo10), ov('o10.png', lambda i: m.tre_copertine(i, cy + 40, 440 if V else 470, regalo=False, bagliore=True))))
    # 11 cartello dell'offerta, la camera torna indietro lungo il sentiero
    sc.append(m.scena(11, dur[11], ('clip', 'sentiero', 1.0, 0.6, 'reverse,eq=brightness=-0.22:saturation=0.8,gblur=sigma=4'), ov('o11.png', m.cartello_offerta)))
    # 12 chiusura comune
    sc.append(m.scena(12, dur[12], ('tinta',), ov('o12.png', m.chiusura)))

    # sottotitoli (spenti dove la stessa frase è già a schermo)
    spenti = [(13.5, 19.2), (29.6, 34.1), (47.0, 60)]
    bl = m.blocchi_sottotitoli(T['parole'], spenti)
    out_dir = P('output', 'promo'); os.makedirs(out_dir, exist_ok=True)
    if V: m.srt(m.blocchi_sottotitoli(T['parole'], []), os.path.join(out_dir, 'promo_1.srt'))
    subs = [(a, b, m.png_sottotitolo(t, j)) for j, (a, b, t) in enumerate(bl)]

    # audio: voce (-16), pianoforte dopo la domanda, passi e vento all'inizio; livello finale -14
    tot = tagli[-1]
    mix = os.path.join(LAV, 'mix.wav')
    fc = ("[0:a]apad=whole_dur=%.2f[v];" % tot +
          "[1:a]loudnorm=I=-34:TP=-8,atrim=0:%.2f,afade=t=in:d=2.5,afade=t=out:st=%.2f:d=3.5,adelay=19000|19000,apad=whole_dur=%.2f[mu];" % (tot - 19.0, tot - 19.0 - 3.6, tot) +
          "[2:a]loudnorm=I=-36:TP=-9,atrim=0:11,afade=t=in:d=1.2,afade=t=out:st=9.4:d=1.6,adelay=2400|2400,apad=whole_dur=%.2f[sf];" % tot +
          "[v][mu][sf]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,volume=0.7dB,alimiter=limit=0.84:level=disabled[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voce', 'v1-montata.wav'), '-i', P('audio', 'piano_v1.mp3'), '-i', P('audio', 'ghiaia_vento.mp3'),
                    '-filter_complex', fc, '-map', '[a]', '-ar', '48000', '-ac', '2', mix], check=True)
    out = os.path.join(out_dir, f'promo_1_{m.FMT}.mp4')
    m.unisci(sc, dur, D, subs, mix, out)
    print('scritto', out)
