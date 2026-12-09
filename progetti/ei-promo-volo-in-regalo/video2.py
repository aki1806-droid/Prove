# Video 2 «Il carretto»: tutto gira intorno a una bilancia. Prima quella d'ottone al carretto, poi la bilancia a due piatti
# con le copertine vere (clip/componi_bilancia.py).
import json, os, subprocess
from PIL import Image


def costruisci(m):
    W, H, V, P, LAV = m.W, m.H, m.V, m.P, m.LAV
    T = json.load(open(P('voce', 'v2-tempi.json')))
    D = 0.4
    tagli = [0, 2.2, 5.6, 9.0, 15.4, 21.0, 27.6, 33.2, 38.6, 42.8, 47.4, 52.4, 57.0]
    L = [b - a for a, b in zip(tagli, tagli[1:])]
    dur = [l + D for l in L[:-1]] + [L[-1]]
    cy = (m.TOP + H - m.BOT) / 2
    TP = 'tpad=stop_mode=clone:stop_duration=1.5'
    FYB = 0.56   # nel 16:9 tiene i piatti della bilancia a due piatti al centro

    def ov(nome, f):
        img = m.tela(); f(img); return m.png(img, nome)

    def alto(righe, px=80):
        return lambda i: m.citazione(i, righe, m.TOP + (150 if V else 80) + len(righe) * 20, px)

    gancio = ['Pesare con onestà,', 'anche quando nessuno guarda.'] if V else ['Pesare con onestà, anche quando nessuno guarda.']
    sc = []
    # 0 gancio: il piatto che oscilla e si ferma
    sc.append(m.scena(0, dur[0], ('clip', 'bilancia_oscilla', 0, 0.5), ov('o0.png', alto(gancio, 78))))
    # 1 il carretto
    sc.append(m.scena(1, dur[1], ('clip', 'bilancia_oscilla', 2.2, 0.5), ov('o1.png', alto(['Il carretto della frutta.'], 80))))
    # 2 le mani che sistemano la frutta, 3 il fico sul piatto
    sc.append(m.scena(2, dur[2], ('clip', 'mani_cassetta', 0.3, 0.6)))
    sc.append(m.scena(3, dur[3], ('clip', 'fico_piatto', 0, 0.55, TP)))
    # 4 il piatto è sceso, l'ago fermo: la frase dell'integrità
    integ = ["L'integrità nel pesare sempre con onestà,", 'anche quando nessuno guardava.'] if V else \
        ["L'integrità nel pesare sempre con onestà,", 'anche quando nessuno guardava.']
    f4 = m.fermo('fico_piatto', 6.4, os.path.join(LAV, 'fondo4.png'), scuro=0.5, sfoca=4, fy=0.55)
    sc.append(m.scena(4, dur[4], ('img', f4), ov('o4.png', lambda i: m.citazione(i, integ, cy - (120 if V else 40), 66 if V else 70))))
    # 5 la strada si svuota, il lampione si accende (entra la musica)
    sc.append(m.scena(5, dur[5], ('clip', 'lampione', 0, 0.5, TP)))
    # 6 Il Volo delle Radici appoggiato sulla cassetta della frutta
    f6 = m.fermo('mani_cassetta', 0.2, os.path.join(LAV, 'fondo6.png'), scuro=0.55, sfoca=5, fy=0.75)

    def f6s(img):
        m.etichetta(img, 'TAPPA 1 · LE RADICI')
        c = m.copertina(0, 640 if V else 560); m.incolla_copertina(img, c, W / 2, cy + (60 if V else 40))
    sc.append(m.scena(6, dur[6], ('img', f6), ov('o6.png', f6s)))
    # 7 la bilancia a due piatti: si posa Eredità Invisibili, la bilancia scende da quella parte
    sc.append(m.scena(7, dur[7], ('clip', 'bil_eredita', 0, FYB), ov('o7.png', lambda i: m.etichetta(i, "TAPPA 3 · L'EREDITÀ"))))
    # 8 sull'altro piatto si posa Il Volo delle Radici con il bollino: torna in pari
    sc.append(m.scena(8, dur[8], ('clip', 'bil_ritorno', 0, FYB)))
    # 9 cartello dell'offerta sulla bilancia in pari, scurita
    f9 = m.fermo('bil_pari', 3.0, os.path.join(LAV, 'fondo9.png'), scuro=0.45, sfoca=7, fy=FYB)
    sc.append(m.scena(9, dur[9], ('img', f9), ov('o9.png', m.cartello_offerta)))
    # 10 la bilancia in pari, ferma, e la frase finale
    stav = ['Stavolta il peso in più', 'ce lo metto io.'] if V else ['Stavolta il peso in più ce lo metto io.']
    sc.append(m.scena(10, dur[10], ('clip', 'bil_pari', 0.5, FYB), ov('o10.png', alto(stav, 84))))
    # 11 chiusura comune
    sc.append(m.scena(11, dur[11], ('tinta',), ov('o11.png', m.chiusura)))

    # sottotitoli, spenti dove la frase è già a schermo
    spenti = [(15.4, 21.0), (47.4, 60)]
    bl = m.blocchi_sottotitoli(T['parole'], spenti)
    out_dir = P('output', 'promo'); os.makedirs(out_dir, exist_ok=True)
    if V:
        m.srt(m.blocchi_sottotitoli(T['parole'], []), os.path.join(out_dir, 'promo_2.srt'))
        # copertina del video: la bilancia appesa al carretto con la frase del gancio
        cop = m.fermo('bilancia_oscilla', 5.5, os.path.join(LAV, 'cop.png'), scuro=0.85, sfoca=0, fy=0.5)
        im = Image.open(cop).convert('RGBA'); alto(gancio, 82)(im); im.convert('RGB').save(os.path.join(out_dir, 'promo_2_copertina.jpg'), quality=92)
    subs = [(a, b, m.png_sottotitolo(t, j)) for j, (a, b, t) in enumerate(bl)]

    # audio: voce (-16); paese al tramonto fino alla frase dell'integrità, poi silenzio; musica dalla scena 5. Finale -14
    tot = tagli[-1]; mix = os.path.join(LAV, 'mix.wav'); mu0 = 21.0
    fc = ("[0:a]apad=whole_dur=%.2f[v];" % tot +
          "[1:a]loudnorm=I=-34:TP=-8,atrim=0:%.2f,afade=t=in:d=2.5,afade=t=out:st=%.2f:d=3.0,adelay=%d|%d,apad=whole_dur=%.2f[mu];"
          % (tot - mu0, tot - mu0 - 3.0, mu0 * 1000, mu0 * 1000, tot) +
          "[2:a]loudnorm=I=-33:TP=-9,atrim=0:15.4,afade=t=in:d=0.8,afade=t=out:st=14.2:d=1.2,apad=whole_dur=%.2f[sf];" % tot +
          "[v][mu][sf]amix=inputs=3:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11,volume=1.2dB,alimiter=limit=0.84:level=disabled[a]")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voce', 'v2-montata.wav'), '-i', P('audio', 'piano_cello_v2.mp3'),
                    '-i', P('audio', 'paese_tramonto.mp3'), '-filter_complex', fc, '-map', '[a]', '-ar', '48000', '-ac', '2', mix], check=True)
    out = os.path.join(out_dir, f'promo_2_{m.FMT}.mp4')
    m.unisci(sc, dur, D, subs, mix, out)
    print('scritto', out)
