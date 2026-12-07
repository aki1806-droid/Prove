"""Film di sala EI 22/12, 01 e 03–13 (brief_sala.md): python3 sala2.py 03 04 …   (python3 sala2.py prova = solo controlli)
Stesse regole di sala.py (02 e 14, già approvati e non toccati): 1920x1080, 25 fps, 2 s di nero in testa, dissolvenza al nero
e 4 s di nero in coda, nessuna voce. In più:
- i cartelli si leggono direttamente da regia.md (testo esatto) e qui si danno solo i tempi;
- corsivo per le frasi dette dai bambini (brief);
- dissolvenza fra le immagini per film (06: 4 s, «mai uno stacco netto»);
- clip al contrario (13: il fortino che si ricompone), finestra della sorgente per escludere fotogrammi;
- nero iniziale in più (12: «schermo nero per cinque secondi»);
- 01: il contenuto si chiude su se stesso (_ciclo.mp4, senza stacco) e il pianoforte è una nota tenuta ogni 20 s;
- pianoforte a segmenti (13: si interrompe sul vento e riprende quando il film torna indietro).
Clip in lavoro/clip/saNNx.mp4 (HeyGen connettore, account 1, ID in ID.md); musica in lavoro/musica/sala_NN*.wav (catalogo HeyGen)."""
import os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from sala import R, L, S, OUT, FD, W, H, FPS, TESTO, lettura, bilancia, run

PAC = R + 'pacchetto/B_video_sala/'
TESTA, AL_NERO, CODA = 2.0, 2.0, 4.0
MU = L + 'musica/'

def dur(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)

def cartelli_regia(nn):
    d = [x for x in os.listdir(PAC) if x.startswith(f'sala_{nn}_')][0]
    t = open(PAC + d + '/regia.md').read()
    return d, [r[1] for r in re.findall(r'^\| (\d+) \| (.+?) \| (.+?) \|$', t, re.M)]

# clip: (nome, inizio, fine nella sorgente, durata sullo schermo[, 'inv'])  — l'ultima si adatta al contenuto
# tempi: inizio di ogni cartello nel contenuto; corsivo: numeri (da 1) dei cartelli detti dai bambini
# piano: segmenti (file, da, a nel contenuto, sorgente, fin, fout)
FILM = {
    '01': dict(durata=240, xf=3.0,
        clip=[('sa01a', 0, 15, 24), ('sa01c', 0, 15, 24), ('sa01b', 0, 10, 16), ('sa01a', 0, 15, 24), ('sa01c', 0, 15, 24),
              ('sa01d', 0, 10, 16), ('sa01a', 0, 15, 24), ('sa01c', 0, 15, 24), ('sa01b', 0, 10, 16), ('sa01a', 0, 15, 24),
              ('sa01c', 0, 15, 24), ('sa01d', 0, 10, 16), ('sa01a', 0, 15, 14)],
        tempi=[10, 40, 75, 115, 150, 190], ciclo=True,
        note=20.0),                     # una sola nota tenuta ogni 20 secondi
    '03': dict(durata=90,
        clip=[('sa03a', 0, 10, 14), ('sa03b', 0, 10, 18), ('sa03c', 0, 10, 22), ('sa03d', 0, 15, 36)],
        tempi=[3, 13, 31, 52, 66], corsivo=[1],
        # ostinato che si dirada fino a fermarsi sull'ultimo cartello
        piano=[('sala_03.wav', 0.5, 68, 0, 2.5, 8)]),
    '04': dict(durata=90,
        clip=[('sa04a', 0, 10, 18), ('sa04b', 0, 15, 26), ('sa04c', 0, 15, 26), ('sa04d', 0, 10, 20)],
        tempi=[3, 12.5, 24.5, 46],
        piano=[('sala_04.wav', 1, 82, 0, 3, 4)]),
    '05': dict(durata=80,
        clip=[('sa05a', 0, 10, 18), ('sa05b', 0, 10, 18), ('sa05c', 0, 10, 18), ('sa05d', 0, 10, 26)],
        tempi=[3, 33, 50, 61],
        # onde lente; sull'ultimo cartello resta una sola nota (lunga dissolvenza)
        piano=[('sala_05.wav', 0.5, 71, 0, 2.5, 9)]),
    '06': dict(durata=100, xf=4.0,
        clip=[('sa06a', 0, 10, 20), ('sa06b', 0, 10, 22), ('sa06c', 0, 10, 22), ('sa06d', 0, 10, 22), ('sa06e', 0, 15, 24)],
        tempi=[4, 16, 32, 48, 72],
        piano=[('sala_06.wav', 2, 92, 0, 3, 4)]),
    '07': dict(durata=90,
        clip=[('sa07a', 0, 30, 36), ('sa07b', 0, 10, 16), ('sa07c', 0, 10, 16), ('sa07d', 0, 10, 22)],
        tempi=[3, 37, 49, 63, 76],
        piano=[('sala_07.wav', 1, 80, 0, 2.5, 5)]),
    '08': dict(durata=90,
        clip=[('sa08a', 0, 10, 20), ('sa08b', 0, 10, 20), ('sa08c', 0, 10, 22), ('sa08d', 0, 15, 28)],
        tempi=[4, 24, 56, 69], corsivo=[1],
        piano=[('sala_08.wav', 1, 82, 0, 3, 3)]),        # ambient sospeso, non chiude
    '09': dict(durata=80,
        clip=[('sa09a', 0, 10, 18), ('sa09b', 0, 10, 18), ('sa09c', 0, 10, 18), ('sa09d', 0, 10, 26)],
        tempi=[18, 32, 50, 61],
        piano=[('sala_09.wav', 0.5, 72, 0, 1.5, 4)]),
    '10': dict(durata=80,
        clip=[('sa10a', 0, 10, 18), ('sa10b', 0, 10, 18), ('sa10c', 0, 10, 18), ('sa10d', 0, 11, 26)],   # 10d: dopo 11 s la testa si gira
        tempi=[34, 44, 55, 66],
        piano=[('sala_10.wav', 0.5, 72, 0, 3, 4)]),
    '11': dict(durata=90,
        clip=[('sa11a', 0, 10, 22), ('sa11b_s', 0, 9, 44), ('sa11b_s', 9, 15, 22)],   # 11b rifatta: berretti, padre di spalle; salto 0–9, abbraccio 9–15
        tempi=[4, 21, 36, 63, 73], corsivo=[2],
        piano=[('sala_11.wav', 10, 75, 0, 3, 2)]),        # la scala sale e arriva sull'abbraccio
    '12': dict(durata=70, nero=5.0,
        clip=[('sa12a', 0, 10, 14), ('sa12b', 0, 10, 16), ('sa12c', 0, 10, 16), ('sa12d', 0, 10, 19)],
        tempi=[14, 26, 47], corsivo=[1],
        piano=[('sala_12.wav', 26, 57, 0, 1.5, 3)]),      # silenzio fino alla mano sul ginocchio, poi un tema breve
    '13': dict(durata=80,
        clip=[('sa13a', 0, 10, 18), ('sa13b', 0, 10, 18), ('sa13c', 0, 10, 18), ('sa13b', 0, 10, 26, 'inv')],
        tempi=[3, 38, 52, 63.8], corsivo=[2],
        piano=[('sala_13a.wav', 0.5, 17, 0, 2, 1.2),       # si interrompe sul vento
               ('sala_13b.wav', 48.5, 72, 0, 2.5, 3)]),    # riprende, più luminoso, quando il film torna indietro
}

def cartello_png(testo, dest, corsivo=False):
    """come sala.py, con il corsivo per le frasi dei bambini; maiuscole >= 54 px, al più 3 righe, margine 10 %"""
    larg = int(W * 0.8)
    righe = None
    for corpo in range(90, 79, -1):
        f = ImageFont.truetype(FD + ('EBG-Italic.ttf' if corsivo else 'EBG-Regular.ttf'), corpo)
        b = f.getbbox('H'); cap = b[3] - b[1]
        if cap < 54: break
        for nr in (1, 2, 3):
            righe = bilancia(testo.split(), nr, f, larg)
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

def lenta(nome, a, b, d, inv=False):
    os.makedirs(S + 'clip', exist_ok=True)
    out = S + f'clip/{nome}_{a}_{b}_{d}{"_inv" if inv else ""}.mp4'
    if os.path.exists(out): return out
    v = d / (b - a)
    g = (f"trim=start={a}:end={b},setpts=PTS-STARTPTS," + ("reverse," if inv else "") +
         f"setpts=(PTS-STARTPTS)*{v:.5f},scale=1920:-2,crop=1920:1080,setsar=1,"
         f"minterpolate=fps={FPS}:mi_mode=blend,trim=duration={d},setpts=PTS-STARTPTS,eq=saturation=0.88")
    run(['ffmpeg', '-v', 'error', '-y', '-i', L + f'clip/{nome}.mp4', '-vf', g, '-an', '-c:v', 'libx264', '-crf', '14',
         '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS), out + '.tmp.mp4'])
    os.rename(out + '.tmp.mp4', out)
    return out

def piano_lungo(f, serve):
    """il brano ripetuto su se stesso con dissolvenze incrociate di 4 s finché copre `serve` secondi"""
    src = MU + f; td = dur(src)
    if td >= serve: return src
    n = int((serve - 4) // (td - 4)) + 1
    out = S + f'{f[:-4]}_x{n}.wav'
    if not os.path.exists(out):
        ins = sum((['-i', src] for _ in range(n)), [])
        passi, cur = [], '[0:a]'
        for i in range(1, n):
            passi.append(f'{cur}[{i}:a]acrossfade=d=4:c1=tri:c2=tri[m{i}]'); cur = f'[m{i}]'
        fc = ';'.join(passi) + f';{cur}anull[o]'
        run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', fc, '-map', '[o]', out])
    return out

def piano_traccia(c, testa, tot, cont):
    """traccia stereo 48 kHz lunga tot secondi con i segmenti di pianoforte"""
    ins, fc, lab = [], [], []
    if 'note' in c:
        seg = [('sala_01_nota.wav', t, t + 6.4, 0, 0.02, 1.5) for t in [6 + c['note'] * k for k in range(100)] if t + 6.4 < cont - 3]
    else:
        seg = c['piano']
    for i, (f, da, a, s0, fi, fo) in enumerate(seg):
        src = MU + f if 'note' in c else piano_lungo(f, s0 + (a - da))
        ins += ['-i', src]; L_ = a - da; ms = int((testa + da) * 1000)
        fc.append(f"[{i}:a]atrim=start={s0}:duration={L_},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                  f"afade=in:d={fi},afade=out:st={max(0, L_ - fo):.3f}:d={fo},adelay={ms}|{ms},apad,atrim=duration={tot}[s{i}]")
        lab.append(f'[s{i}]')
    norm = 'volume=-3dB,alimiter=limit=0.8' if 'note' in c else 'loudnorm=I=-20:TP=-2'
    fc.append(''.join(lab) + f"amix=inputs={len(lab)}:duration=first:normalize=0,{norm},atrim=duration={tot}[a]")
    return ins, ';'.join(fc)

def piano(c):
    return c.get('piano', [])  # 01 usa le note, non i segmenti

def controlla(nn):
    c = FILM[nn]; d, testi = cartelli_regia(nn)
    testa = TESTA + c.get('nero', 0); cont = c['durata'] - testa - CODA; xf = c.get('xf', 2.0)
    assert len(testi) == len(c['tempi']), (nn, len(testi))
    tot = sum(x[3] for x in c['clip'][:-1]) - xf * (len(c['clip']) - 1)
    ultima = cont - tot
    assert abs(ultima - c['clip'][-1][3]) < 3, (nn, ultima, c['clip'][-1][3])
    fine = [a + lettura(t) for a, t in zip(c['tempi'], testi)]
    for (a1, f1), a2 in zip(zip(c['tempi'], fine), c['tempi'][1:]):
        assert a2 - f1 >= 3 - 1e-6, (nn, 'meno di 3 s fra cartelli', a1, a2)
    assert fine[-1] <= cont - AL_NERO + 0.05, (nn, 'ultimo cartello oltre la dissolvenza', fine[-1], cont - AL_NERO)
    for f, da, a, *_ in piano(c): assert 0 <= da < a <= cont, (nn, f, da, a)
    return d, testi, testa, cont, xf, ultima

def film(nn):
    c = FILM[nn]; d, testi, testa, cont, xf, ultima = controlla(nn)
    os.makedirs(OUT, exist_ok=True); os.makedirs(S, exist_ok=True)
    nome = d
    clip = [list(x) for x in c['clip']]
    k = clip[-1]; k[2] = round(k[1] + (k[2] - k[1]) * ultima / k[3], 2); k[3] = round(ultima, 2)   # l'ultima si adatta
    assert k[2] <= dur(L + f'clip/{k[0]}.mp4') + 0.01, (nn, k)
    pezzi = [lenta(x[0], x[1], x[2], x[3], len(x) > 4) for x in clip]
    durate = [x[3] for x in clip]
    ins = []; fc = []
    for p in pezzi: ins += ['-i', p]
    cur, t = '[0:v]', durate[0]
    for i in range(1, len(pezzi)):
        fc.append(f"{cur}[{i}:v]xfade=transition=fade:duration={xf}:offset={t - xf:.3f}[x{i}]"); cur = f'[x{i}]'; t += durate[i] - xf
    k0 = len(pezzi)
    for j, (a, testo) in enumerate(zip(c['tempi'], testi)):
        p = S + f'{nn}_c{j + 1}.png'; corpo, cap, nr = cartello_png(testo, p, (j + 1) in c.get('corsivo', []))
        b = a + lettura(testo)
        print(f'  cartello {j + 1}: {a:.1f}–{b:.1f} s, corpo {corpo}, maiuscole {cap} px, {nr} righe'
              + (', corsivo' if (j + 1) in c.get('corsivo', []) else ''), flush=True)
        ins += ['-loop', '1', '-framerate', str(FPS), '-t', str(cont), '-i', p]
        fc.append(f"[{k0 + j}:v]format=rgba,fade=in:st={a}:d=1:alpha=1,fade=out:st={b - 1:.3f}:d=1:alpha=1[c{j}]")
        fc.append(f"{cur}[c{j}]overlay=0:0:format=auto[t{j}]"); cur = f'[t{j}]'
    fc.append(f"{cur}trim=duration={cont},setpts=PTS-STARTPTS,format=yuv420p[v]")
    contenuto = S + f'{nn}_contenuto.mp4'
    run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[v]', '-an', '-r', str(FPS),
         '-c:v', 'libx264', '-preset', 'slow', '-crf', '10', '-tune', 'film', '-pix_fmt', 'yuv420p', contenuto])
    meta = ['-map_metadata', '-1', '-metadata', f'title={nome}', '-metadata', 'artist=Achille Pagliaro']
    alta = OUT + nome + '_alta.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', contenuto, '-vf',
         f"fade=out:st={cont - AL_NERO}:d={AL_NERO},tpad=start_duration={testa}:stop_duration={CODA}:color=black,format=yuv420p",
         '-an', '-r', str(FPS), '-c:v', 'libx264', '-preset', 'slow', '-crf', '10', '-tune', 'film', '-pix_fmt', 'yuv420p',
         '-movflags', '+faststart'] + meta + [alta])
    muto = OUT + nome + '_muto.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', alta, '-an', '-c:v', 'libx264', '-preset', 'slow', '-crf', '18', '-pix_fmt', 'yuv420p',
         '-movflags', '+faststart'] + meta + [muto])
    tot = c['durata']
    ai, af = piano_traccia(c, testa, tot, cont)
    af = re.sub(r'\[(\d+):a\]', lambda m: f'[{int(m.group(1)) + 1}:a]', af)   # l'ingresso 0 è il video
    run(['ffmpeg', '-v', 'error', '-y', '-i', muto] + ai + ['-filter_complex', af, '-map', '0:v', '-map', '[a]',
         '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart'] + meta + [OUT + nome + '_piano.mp4'])
    if c.get('ciclo'):
        # il contenuto senza nero, chiuso su se stesso: gli ultimi X secondi dissolvono nei primi X
        X = 3.0; P = round(cont - X, 3)
        fcc = (f"[0:v]split[a][b];[a]trim=start={X},setpts=PTS-STARTPTS[corpo];[b]trim=duration={X},setpts=PTS-STARTPTS+{P - X}/TB,"
               f"format=yuva420p,fade=in:st={P - X}:d={X}:alpha=1[testa];[corpo][testa]overlay=eof_action=pass,format=yuv420p,trim=duration={P}[o]")
        run(['ffmpeg', '-v', 'error', '-y', '-i', contenuto, '-filter_complex', fcc, '-map', '[o]', '-r', str(FPS), '-c:v', 'libx264',
             '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', '-movflags', '+faststart'] + meta + [OUT + nome + '_ciclo.mp4'])
    print('fatto', nome, flush=True)

if __name__ == '__main__':
    a = sys.argv[1:]
    if a == ['prova']:
        for nn in FILM:
            d, testi, testa, cont, xf, ultima = controlla(nn)
            for j, t in enumerate(testi):
                cartello_png(t, S + f'{nn}_c{j + 1}.png', (j + 1) in FILM[nn].get('corsivo', []))
            print(nn, d, 'contenuto', cont, 'ultima clip', round(ultima, 2), 'ok')
    else:
        for nn in a: film(nn)
