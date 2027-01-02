"""Montaggio di una puntata delle «Leggende di corsia» (9:16, 1080x1920, 25 fps).
    python3 monta.py <progetto> [prova]
Il progetto ha: clip_ai/S01..S05.mp4 (Heygen 2 image_to_video), audio/narratore.wav e audio/achille.wav (eleven_v4,
atempo 1,12), audio/parole.json (tempi globali, voce spostata di ep.off), avatar/achille.webm (Heygen 2, crema, webm 9:16),
grafica/ep.json e grafica/regia.json. Esce PDRO_Leggende_NN_<Titolo>.mp4 nella cartella del progetto.
Struttura: scene 1-5 = clip animate con le parole chiave sopra; scena 6 = tavola delle differenze a schermo pieno;
scena 7 = chiusura di Achille con i contatti AOUP e l'avatar scontornato a testa e spalle, senza cornice."""
import json, os, re, subprocess, sys, unicodedata
QUI = os.path.dirname(os.path.abspath(__file__))
D = os.path.abspath(sys.argv[1]); PROVA = len(sys.argv) > 2
XF = 0.6
ep = json.load(open(f'{D}/grafica/ep.json')); R = json.load(open(f'{D}/grafica/regia.json'))
P = json.load(open(f'{D}/audio/parole.json')); M = f'{D}/montaggio'; os.makedirs(M, exist_ok=True)


def run(*a):
    subprocess.run(a, check=True)


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def norm(s):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


def T(w):
    if isinstance(w, (int, float)):
        return float(w)
    m = re.match(r'^([^#$+-]+)(?:#(\d+))?(\$)?([+-][\d.]+)?$', w); k = 0
    for p in P:
        if norm(p['w']) == norm(m[1]):
            k += 1
            if k == int(m[2] or 1):
                return (p['b'] if m[3] else p['a']) + float(m[4] or 0)
    raise SystemExit('parola non trovata: ' + w)


B = [T(w) for w in R['bordi']]                      # inizio delle scene 2..6
FINE_RACC = P[-1]['b'] + R['coda_racconto']         # fine della scena 6
ACH = dur(f'{D}/audio/achille.wav'); L7 = 0.4 + ACH + R['coda_achille']
# lunghezze dei pezzi: ogni dissolvenza è centrata sul bordo
bordi = [0] + B + [FINE_RACC]
lun = []
for i in range(6):
    a, b = bordi[i], bordi[i + 1]
    lun.append(b - a + (XF / 2 if i > 0 else 0) + XF / 2)
lun.append(L7 + XF / 2)
print('scene', [round(x, 2) for x in bordi], 'chiusura', round(L7, 2))


def rendi(nome, scena, durata, usc):
    json.dump(scena, open(f'{M}/{nome}.json', 'w'), ensure_ascii=False)
    if PROVA:
        run('node', f'{QUI}/rendi.mjs', D, f'{M}/{nome}.json', '0', f'{M}/prova', ','.join(str(x) for x in scena.get('prova', [1])))
    elif not os.path.exists(usc):
        run('node', f'{QUI}/rendi.mjs', D, f'{M}/{nome}.json', f'{durata:.2f}', usc)


# 1) grafiche
rendi('racconto', {'inizio': 0, 'el': R['racconto'], 'prova': R.get('prova', [1.5, 4, 8.5, 13, 18.5, 22, 27, 33, 37.5, 41.5, 45])},
      B[4] + 0.5, f'{M}/racconto.mov')
i6 = B[4] - XF / 2
rendi('differenze', {'inizio': i6, 'el': [{'k': 'testata'}, {'k': 'differenze', 'righe': next(c for c in json.load(open(f'{D}/../pdro-leggende-di-corsia/copioni.json')) if c['n'] == ep['n'])['diff'], **R['differenze']}],
                     'prova': [2, 6, 10, 13]}, lun[5], f'{M}/differenze.mp4')
rendi('chiusura', {'inizio': 1e6, 'el': [{'k': 'testata'}, {'k': 'chiusura', **R['chiusura']}], 'prova': [0.5, 3]}, lun[6], f'{M}/chiusura.mp4')
if PROVA:
    sys.exit()

# 2) fondo delle scene 1-5: clip rallentate fino alla lunghezza del pezzo, con un velo scuro in basso e la vignettatura
ins, fil = [], []
for i in range(5):
    # solo in avanti, al massimo 1,5 volte più lenta; il poco che manca resta fermo sull'ultimo fotogramma
    c = f'{D}/clip_ai/S{i + 1:02d}.mp4'; k = min(max(lun[i] / dur(c), 1.0), 1.5)
    print(f'S{i + 1:02d} x{k:.2f}, fermo finale {max(0, lun[i] - dur(c) * k):.2f} s')
    ins += ['-i', c]
    fil.append(f'[{i}:v]setpts=PTS*{k:.4f},fps=25,tpad=stop_mode=clone:stop_duration=4,scale=1098:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,'
               f'eq=contrast=1.04:saturation=1.06,vignette=PI/5,trim=0:{lun[i]:.3f},setpts=PTS-STARTPTS,format=yuv420p[p{i}]')
ins += ['-i', f'{M}/differenze.mp4']; fil.append('[5:v]fps=25,setsar=1,format=yuv420p[p5]')
# chiusura: avatar a testa e spalle (righe 100-900 del webm), in basso a destra, taglio sul bordo inferiore, niente cornice
ins += ['-i', f'{M}/chiusura.mp4', '-c:v', 'libvpx-vp9', '-i', f'{D}/avatar/achille.webm']
fil.append(f'[7:v]crop=1080:800:0:100,fps=25,tpad=stop_mode=clone:stop_duration=4,setpts=PTS-STARTPTS+{XF / 2 + 0.4:.2f}/TB,format=yuva420p[av];'
           f'[6:v]fps=25,setsar=1[ch];[ch][av]overlay=302:1120:eof_action=pass,format=yuv420p[p6]')
acc, off = 'p0', 0
for i in range(1, 7):
    off += lun[i - 1] - XF
    fil.append(f'[{acc}][p{i}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]'); acc = f'x{i}'
TOT = off + lun[6]
fil.append(f'[{acc}]format=yuv420p[v]')
run('ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fil), '-map', '[v]', '-t', f'{TOT:.3f}',
    '-c:v', 'libx264', '-crf', '15', '-preset', 'medium', f'{M}/fondo.mp4')
# 3) parole del racconto sopra il fondo
run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{M}/fondo.mp4', '-i', f'{M}/racconto.mov', '-filter_complex',
    '[1:v]format=yuva444p10le[o];[0:v][o]overlay=0:0:eof_action=pass,format=yuv420p[v]', '-map', '[v]',
    '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', f'{M}/video.mp4')

# 4) audio: voce, Achille, musica bassa, effetti sulle parole
S = f'{QUI}/suoni'
t7 = TOT - lun[6] + XF / 2          # inizio scena 7 (fine della dissolvenza)
if 'suoni' in R:
    ev = [tuple(e) for e in R['suoni']] + [('scintilla', t7 + 0.1, 0.4)]
else:  # puntata 01, regia scritta a mano
    ev = [('boom', 0.25, 0.55), ('vento', 0.0, 0.32), ('scintilla', T('voci') - 0.1, 0.5), ('etereo', T('arretrati') - 0.2, 0.35),
      ('whoosh', B[0] - 0.4, 0.4), ('whoosh', B[1] - 0.4, 0.4), ('drone', B[2] - 0.3, 0.55), ('vento', B[2], 0.28),
      ('pagina', T('arretrati#2'), 0.5), ('boom', B[3] - 0.2, 0.45), ('colpo', T('pifferaio'), 0.35), ('colpo', T('noi'), 0.35),
      ('colpo', T('lui'), 0.35), ('colpo', T('noi#2'), 0.35), ('colpo', T('quando'), 0.35), ('boom', T('restiamo'), 0.6),
      ('scintilla', t7 + 0.1, 0.4)]
ins = ['-i', f'{D}/audio/narratore.wav', '-i', f'{D}/audio/achille.wav', '-stream_loop', '-1', '-i', f'{S}/musica.mp3']
fil = [f'[0:a]adelay={int(ep["off"] * 1000)}|{int(ep["off"] * 1000)},aresample=48000,pan=stereo|c0=c0|c1=c0[n]',
       f'[1:a]adelay={int((t7 + 0.4) * 1000)}|{int((t7 + 0.4) * 1000)},aresample=48000,pan=stereo|c0=c0|c1=c0[a]',
       # musica: più alta nell'attacco e nella coda, bassa sotto la voce
       f"[2:a]atrim=0:{TOT:.2f},volume='if(lt(t,0.8),0.55,if(lt(t,{FINE_RACC - 0.3:.2f}),0.16,if(lt(t,{t7 + 0.3:.2f}),0.4,0.12)))':eval=frame,"
       f'afade=t=out:st={TOT - 2:.2f}:d=2[m]']
nomi = ['n', 'a', 'm']
for j, (s, t, v) in enumerate(ev):
    ins += ['-i', f'{S}/{s}.mp3']; d = int(max(t, 0) * 1000)
    fil.append(f'[{3 + j}:a]volume={v},adelay={d}|{d}[e{j}]'); nomi.append(f'e{j}')
fil.append(''.join(f'[{x}]' for x in nomi) + f'amix=inputs={len(nomi)}:normalize=0:duration=longest,atrim=0:{TOT:.3f},'
           'loudnorm=I=-16:TP=-1.5:LRA=11[aout]')
run('ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fil), '-map', '[aout]', '-ar', '48000', f'{M}/audio.wav')
nome = f'PDRO_Leggende_{ep["n"]}_' + re.sub(r'[^A-Za-z0-9]+', '-', unicodedata.normalize('NFD', ep['titolo']).encode('ascii', 'ignore').decode()).strip('-')
run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{M}/video.mp4', '-i', f'{M}/audio.wav', '-map', '0:v', '-map', '1:a',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', f'{D}/{nome}.mp4')
print(nome, round(TOT, 2), 's')
