"""Film di sala EI 22/12 (brief_sala.md): python3 sala.py 02 14
1920x1080, 25 fps, 2 s di nero in testa, dissolvenza al nero e 4 s di nero in coda, nessuna voce.
Cartelli esattamente da regia.md, EB Garamond (maiuscole >= 54 px), 4 s + 0,4 s a parola, dissolvenze di 1 s,
margine del 10 per cento, al massimo tre righe. Clip in lavoro/clip/s_NN.mp4 (Heygen account 1, vedi ID.md).
Uscite in output/sala/: _muto.mp4 (senza audio), _piano.mp4, _alta.mp4 (muto ad alto bitrate per il proiettore);
per il 14 anche _ciclo.mp4 (il cerchio immobile, si ripete senza stacco)."""
import os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = '/home/user/Prove/progetti/ei-22dic-trailer-e-sala/'
L = R + 'lavoro/'
S = L + 'sala/'
OUT = R + 'output/sala/'
FD = '/home/user/Prove/progetti/strumenti/eredita/font/eb/'
W, H, FPS = 1920, 1080, 25
TESTO = (238, 242, 244)
XF = 2.0                      # dissolvenza fra le immagini
TESTA, AL_NERO, CODA = 2.0, 2.0, 4.0
TEMA = L + 'musica/sala_tema.wav'

def run(c): subprocess.run(c, check=True)

def lettura(t):
    return 4 + 0.4 * len(t.replace('\n', ' ').split())

# clip: (nome, inizio nella sorgente, fine nella sorgente, durata sullo schermo)
# cartelli: (inizio nel contenuto, testo)  — il contenuto comincia dopo i 2 s di nero
FILM = {
    '02': dict(nome='la_mattina', durata=100,
        clip=[('s_02', 0, 10, 18), ('s_01', 0, 10, 14), ('s_03', 0, 10, 14), ('s_04', 0, 10, 16),
              ('s_05', 0, 10, 14), ('s_06', 0, 10, 14), ('s_07', 0, 10, 16)],
        cartelli=[(3.0, "«C'è una mattina che porto con me come si porta una pietra liscia in tasca, da toccare nei momenti di smarrimento.»"),
                  (19.0, "«Il caffè si raffreddava nella tazza.»"),
                  (30.5, "«Le briciole della colazione disegnavano una costellazione sul tavolo.»"),
                  (56.5, "«Li guardavo.»"),
                  (84.0, "«Mentre credevo di crescerli, mi stavano ricrescendo.»")],
        # pianoforte: entra sul secondo cartello, si ferma un secondo prima dell'ultima frase
        piano=dict(da=19.0, a=83.0, sorgente=0.0)),
    '14': dict(nome='in_entrambe_le_direzioni', durata=150,
        clip=[('s_08', 0, 10, 16), ('s_09', 0, 6.5, 12), ('s_10', 0, 10, 16), ('s_11', 0, 10, 16), ('s_12', 0, 10, 18)],
        ciclo=('s_13', 1.5),     # il cerchio dall'alto, rallentato di 1,5 e messo in ciclo fino alla fine
        cartelli=[(3.0, "«Torno al giardino.»"),
                  (16.0, "«Le eredità invisibili non si tramandano una volta sola.»"),
                  (27.0, "«Si offrono ogni giorno, da loro a me, da me a loro, in quella direzione doppia che è la sola direzione in cui l'amore sa muoversi davvero.»"),
                  (47.0, "«E io, ancora, sto imparando a tenerle.»"),
                  (74.0, "Adesso tocca a te. Porta il tuo sasso.")],
        resta_ultimo=True,       # l'ultimo cartello resta mentre il posto vuoto aspetta
        piano=dict(da=0.5, a=None, sorgente=0.0)),   # il tema intero, poi riprende da capo fino alla fine
}

# ---------- cartelli ----------
def cartello_png(testo, dest):
    """testo centrato, al massimo 3 righe dentro il margine del 10 %, maiuscole >= 54 px"""
    larg = int(W * 0.8)
    for corpo in range(90, 81, -1):
        f = ImageFont.truetype(FD + 'EBG-Regular.ttf', corpo)
        b = f.getbbox('H'); cap = b[3] - b[1]
        # a capo bilanciato: si prova il numero minimo di righe e si distribuiscono le parole
        parole = testo.split()
        for nr in (1, 2, 3):
            righe = bilancia(parole, nr, f, larg)
            if righe: break
        if righe: break
    assert righe and cap >= 54, (testo, corpo, cap)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lh = int(corpo * 1.3); y0 = H // 2 - lh * len(righe) // 2
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); d = ImageDraw.Draw(im)
    for n, r in enumerate(righe):
        ds.text((W // 2, y0 + n * lh), r, font=f, fill=(0, 0, 0, 230), anchor='ma')
        d.text((W // 2, y0 + n * lh), r, font=f, fill=TESTO + (255,), anchor='ma')
    sh = sh.filter(ImageFilter.GaussianBlur(14)); sh.alpha_composite(im)
    assert y0 >= H * 0.1 and y0 + lh * len(righe) <= H * 0.9
    sh.save(dest)
    return corpo, cap, len(righe)

def bilancia(parole, nr, f, larg):
    """divide le parole in nr righe il più possibile uguali, tutte entro larg; None se non entra"""
    import itertools
    n = len(parole)
    if nr == 1:
        r = ' '.join(parole); return [r] if f.getlength(r) <= larg else None
    best = None
    for tagli in itertools.combinations(range(1, n), nr - 1):
        idx = (0,) + tagli + (n,)
        righe = [' '.join(parole[idx[i]:idx[i + 1]]) for i in range(nr)]
        lun = [f.getlength(r) for r in righe]
        if max(lun) > larg: continue
        score = max(lun) - min(lun)
        if best is None or score < best[0]: best = (score, righe)
    return best[1] if best else None

# ---------- clip ----------
def lenta(nome, a, b, dur):
    """clip 1890x1080 → 1920x1080 a 25 fps, porzione a–b della sorgente allungata a dur secondi"""
    os.makedirs(S + 'clip', exist_ok=True)
    out = S + f'clip/{nome}_{a}_{b}_{dur}.mp4'
    if os.path.exists(out): return out
    v = dur / (b - a)
    g = (f"trim=start={a}:end={b},setpts=(PTS-STARTPTS)*{v:.5f},scale=1920:-2,crop=1920:1080,setsar=1,"
         f"minterpolate=fps={FPS}:mi_mode=blend,trim=duration={dur},setpts=PTS-STARTPTS,"
         f"eq=saturation=0.88")   # colori poco saturi, come nel brief
    run(['ffmpeg', '-v', 'error', '-y', '-i', L + f'clip/{nome}.mp4', '-vf', g, '-an', '-c:v', 'libx264', '-crf', '14', '-preset', 'medium',
         '-pix_fmt', 'yuv420p', '-r', str(FPS), out + '.tmp.mp4'])
    os.rename(out + '.tmp.mp4', out)
    return out

def ciclo(nome, vel, periodi=1):
    """il cerchio: rallentato di vel, poi gli ultimi 3 s dissolti nei primi 3 → un periodo che si ripete senza stacco"""
    src = L + f'clip/{nome}.mp4'
    d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
    lento = lenta(nome, 0, round(d - 0.1, 2), round((d - 0.1) * vel, 2))
    D = round((d - 0.1) * vel, 2); X = 3.0; P = round(D - X, 2)
    per = S + f'clip/{nome}_periodo.mp4'
    if not os.path.exists(per):
        # periodo = [X, D) con, sopra gli ultimi X secondi, i primi X in dissolvenza: alla fine del periodo si torna all'inizio senza stacco
        fc = (f"[0:v]split[a][b];[a]trim=start={X},setpts=PTS-STARTPTS[corpo];[b]trim=duration={X},setpts=PTS-STARTPTS+{P - X}/TB,"
              f"format=yuva420p,fade=in:st={P - X}:d={X}:alpha=1[testa];[corpo][testa]overlay=eof_action=pass,format=yuv420p,trim=duration={P}[o]")
        run(['ffmpeg', '-v', 'error', '-y', '-i', lento, '-filter_complex', fc, '-map', '[o]', '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', '-r', str(FPS), per])
    return per, P

def film(nn):
    c = FILM[nn]; os.makedirs(OUT, exist_ok=True); os.makedirs(S, exist_ok=True)
    nome = f"sala_{nn}_{c['nome']}"
    contenuto = c['durata'] - TESTA - CODA          # immagine, compresa la dissolvenza al nero
    pezzi = [lenta(n, a, b, d) for n, a, b, d in c['clip']]
    durate = [d for *_, d in c['clip']]
    if 'ciclo' in c:
        per, P = ciclo(*c['ciclo'])
        fatto = sum(durate) - XF * (len(durate) - 1)
        serve = contenuto - fatto + XF
        reps = int(serve // P) + 1
        lst = S + f'{nn}_ciclo.txt'; open(lst, 'w').write(f"file '{per}'\n" * reps)
        cic = S + f'{nn}_coda.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-t', str(serve), '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', cic])
        pezzi.append(cic); durate.append(serve)
        # file a parte per la regia: il cerchio in ciclo, circa due minuti
        lst2 = S + f'{nn}_ciclo2.txt'; open(lst2, 'w').write(f"file '{per}'\n" * max(1, int(120 // P)))
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst2, '-c', 'copy', '-an', '-map_metadata', '-1',
             '-metadata', f'title={nome} ciclo', '-metadata', 'artist=Achille Pagliaro', OUT + nome + '_ciclo.mp4'])
    # catena di dissolvenze
    ins = []; fc = []
    for p in pezzi: ins += ['-i', p]
    cur, t = '[0:v]', durate[0]
    for i in range(1, len(pezzi)):
        fc.append(f"{cur}[{i}:v]xfade=transition=fade:duration={XF}:offset={t - XF:.3f}[x{i}]"); cur = f'[x{i}]'; t += durate[i] - XF
    assert abs(t - contenuto) < 0.05 or t > contenuto, (t, contenuto)
    # cartelli
    k0 = len(pezzi)
    for j, (a, testo) in enumerate(c['cartelli']):
        p = S + f'{nn}_c{j + 1}.png'; corpo, cap, nr = cartello_png(testo, p)
        dur = lettura(testo)
        b = (contenuto - AL_NERO - 0.5) if (c.get('resta_ultimo') and j == len(c['cartelli']) - 1) else a + dur
        print(f'  cartello {j + 1}: {a:.1f}–{b:.1f} s, corpo {corpo}, maiuscole {cap} px, {nr} righe')
        ins += ['-loop', '1', '-framerate', str(FPS), '-t', str(contenuto), '-i', p]
        fc.append(f"[{k0 + j}:v]format=rgba,fade=in:st={a}:d=1:alpha=1,fade=out:st={b - 1:.3f}:d=1:alpha=1[c{j}]")
        fc.append(f"{cur}[c{j}]overlay=0:0:format=auto[t{j}]"); cur = f'[t{j}]'
    # controllo: almeno tre secondi di sola immagine fra un cartello e l'altro
    for (a1, t1), (a2, _) in zip(c['cartelli'], c['cartelli'][1:]):
        assert a2 - (a1 + lettura(t1)) >= 3, (a1, a2)
    fc.append(f"{cur}trim=duration={contenuto},setpts=PTS-STARTPTS,fade=out:st={contenuto - AL_NERO}:d={AL_NERO},"
              f"tpad=start_duration={TESTA}:stop_duration={CODA}:color=black,format=yuv420p[v]")
    alta = OUT + nome + '_alta.mp4'
    meta = ['-map_metadata', '-1', '-metadata', f'title={nome}', '-metadata', 'artist=Achille Pagliaro']
    run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-an', '-r', str(FPS),
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '10', '-tune', 'film', '-pix_fmt', 'yuv420p', '-movflags', '+faststart'] + meta + [alta])
    muto = OUT + nome + '_muto.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', alta, '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart'] + meta + [muto])
    # versione con il pianoforte
    pi = c['piano']; da = TESTA + pi['da']; tot = c['durata']
    a_ = TESTA + pi['a'] if pi['a'] else TESTA + contenuto - 0.2
    td = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', TEMA], capture_output=True, text=True).stdout)
    lung = a_ - da
    if lung <= td - pi['sorgente']:
        af = f"[1:a]atrim=start={pi['sorgente']}:duration={lung},asetpts=PTS-STARTPTS"
    else:
        # il tema intero, poi riprende da capo dissolvendosi, fino alla fine dell'immagine
        af = (f"[1:a]asplit[m1][m2];[m2]atrim=duration={lung - td + 6},asetpts=PTS-STARTPTS[m2b];"
              f"[m1][m2b]acrossfade=d=6:c1=tri:c2=tri")
    af += (f",aresample=48000,aformat=channel_layouts=stereo,afade=in:d=2.5,afade=out:st={lung - 3:.3f}:d=3,"
           f"adelay={int(da * 1000)}|{int(da * 1000)},apad,atrim=duration={tot},loudnorm=I=-20:TP=-2[a]")
    run(['ffmpeg', '-v', 'error', '-y', '-i', muto, '-i', TEMA, '-filter_complex', af, '-map', '0:v', '-map', '[a]', '-c:v', 'copy',
         '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart'] + meta + [OUT + nome + '_piano.mp4'])
    print('fatto', nome)

if __name__ == '__main__':
    for nn in sys.argv[1:] or ['02', '14']:
        film(nn)
