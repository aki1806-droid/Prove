"""Monta un video dei capitoli: python3 monta.py NN [NN ...]
Sequenza del pacchetto: C1 + voce 1 → S01A (zoom lento) | foto A animata | foto B animata (dissolvenza 1 s) |
C2 → S04A (musica −3 dB) | S05A, 4 s di silenzio con la musica che sale, dissolvenza su S05B tenuto 5 s, nero.
Voce: lavoro/voce/NN_s1..5.wav (da dividi.py), bordi di silenzio tolti, respiro di RESP s tra le scene.
Musica: lavoro/musica/tema.wav (stessa per i dieci), −22 dB sotto la voce. Uscita: output/EI_NN_*.mp4, 1920×1080, 30 fps,
H.264 CRF 18, AAC 192k, −16 LUFS. Clip: lavoro/clip/eNNx.mp4 (Heygen 2, 24 fps, 1890×1080); FERME = foto che restano
immagini ferme con zoom lento invece della clip."""
import sys, json, glob, os, subprocess, numpy as np
C = '/home/user/Prove/progetti/ei-capitoli/'; PK = C + 'pacchetti/'; L = C + 'lavoro/'; OUT = C + 'output/'
TMP = L + 'tmp/'; os.makedirs(TMP, exist_ok=True); os.makedirs(OUT, exist_ok=True)
SR = 48000; RESP = 1.9; FPS = 30; XF = 1.0
FERME = {'e04b'}   # 04b: nella clip il volto del padre diventa nitido → foto ferma (approvata da Achille così com'è)
def run(*a): subprocess.run(a, check=True)
def dur(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
def leggi(f, ch):
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(pcm, np.float32).reshape(-1, ch)
def taglia(a, soglia=-42):
    e = 20 * np.log10(np.maximum(np.abs(a[:, 0]), 1e-9)); w = np.where(e > soglia)[0]
    return a[max(0, w[0] - int(.08 * SR)): w[-1] + int(.25 * SR)]
def fermo(img, d, z0, z1, out, sopra=None):
    n = int(round(d * FPS)); z = f"{z0}+({z1}-{z0})*on/{max(n - 1, 1)}"
    vf = f"scale=3840:2160,zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s=1920x1080:fps={FPS}"
    ins = ['-i', img] + (['-i', sopra] if sopra else [])
    fc = f"[0:v]{vf}[v]" + (";[v][1:v]overlay=0:0[v2]" if sopra else '')
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v2]' if sopra else '[v]', '-frames:v', str(n),
        '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out)
def animata(clip, d, out, sopra):
    """clip di 8 s rallentata (fusione di fotogrammi) e, se serve, avanti e indietro, fino a d secondi."""
    if d <= 8 * 2.0: f = max(1.0, d / 8 + .05); pp = False
    else: f = min(2.0, d / 16 + .05); pp = True
    base = f"[0:v]scale=1920:-2,crop=1920:1080,setpts=PTS-STARTPTS"
    if pp: base += ",split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[c];[c]"
    else: base += ",null[c];[c]"
    fc = base + f"setpts={f:.4f}*PTS,minterpolate=fps={FPS}:mi_mode=blend,trim=duration={d:.3f},setpts=PTS-STARTPTS[v];[v][1:v]overlay=0:0[o]"
    run('ffmpeg', '-v', 'error', '-y', '-i', clip, '-i', sopra, '-filter_complex', fc, '-map', '[o]', '-r', str(FPS),
        '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', out)
    assert abs(dur(out) - d) < .1, (out, dur(out), d)
def unisci(a, b, off, xf, out):
    run('ffmpeg', '-v', 'error', '-y', '-i', a, '-i', b, '-filter_complex', f'[0:v][1:v]xfade=transition=fade:duration={xf}:offset={off:.3f},format=yuv420p[v]',
        '-map', '[v]', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', out)
for n in sys.argv[1:]:
    d = glob.glob(f'{PK}EI_{n}_*')[0]; nome = os.path.basename(d); g = d + '/grafiche/'; T = f'{TMP}{n}_'
    V = [taglia(leggi(f'{L}voce/{n}_s{k}.wav', 1)) for k in range(1, 6)]; dv = [len(v) / SR for v in V]
    # tempi
    vs = [3.0]; e = [vs[0] + dv[0]]; b = [e[0] + RESP / 2]
    for k in (1, 2):
        vs.append(e[-1] + RESP); e.append(vs[-1] + dv[k]); b.append(e[-1] + RESP / 2)
    vs.append(b[2] + 2.0); e.append(vs[3] + dv[3]); b.append(e[3] + RESP / 2)           # scena 4 entra durante C2
    vs.append(e[3] + RESP); e.append(vs[4] + dv[4])
    x5 = e[4] + 4.0; FINE = x5 + 0.6 + 5.0 + 1.0                                           # silenzio, S05B 5 s, nero
    # segmenti video
    Ls = [b[0] + .5, b[1] - b[0] + 1, b[2] - b[1] + 1, b[3] - b[2] + 1, FINE - (b[3] - .5)]
    fermo(g + 'S01A.jpg', Ls[0] - 5, 1.0, 1.04, T + 's01a.mp4')
    unisci(f'{d}/clip_animate/C1_titolo.mp4', T + 's01a.mp4', 5.0, XF, T + 'g1.mp4')
    et = f'{L}etichette/{n}.png'
    for k, x, z in ((2, 'a', (1.0, 1.035)), (3, 'b', (1.035, 1.0))):
        ph = f'e{n}{x}'
        if ph in FERME: fermo(f'{d}/img/{ph}.jpg', Ls[k - 1], *z, T + f'g{k}.mp4', sopra=et)
        else: animata(f'{L}clip/{ph}.mp4', Ls[k - 1], T + f'g{k}.mp4', et)
    fermo(g + 'S04A.jpg', Ls[3] - 5, 1.0, 1.03, T + 's04a.mp4')
    unisci(f'{d}/clip_animate/C2_citazione.mp4', T + 's04a.mp4', 5.0, XF, T + 'g4.mp4')
    a5 = x5 - (b[3] - .5) + .6
    fermo(g + 'S05A.jpg', a5, 1.0, 1.02, T + 's05a.mp4'); fermo(g + 'S05B.jpg', FINE - x5 + .6, 1.0, 1.02, T + 's05b.mp4')
    unisci(T + 's05a.mp4', T + 's05b.mp4', a5 - 1.2, 1.2, T + 'g5x.mp4')
    run('ffmpeg', '-v', 'error', '-y', '-i', T + 'g5x.mp4', '-vf', f'fade=t=out:st={Ls[4] - 1.0:.3f}:d=1.0', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', T + 'g5.mp4')
    segs = [T + f'g{k}.mp4' for k in range(1, 6)]; Ls = [dur(s) for s in segs]
    fc = ''; prev = '[0:v]'; off = 0
    for k in range(1, 5):
        off += Ls[k - 1] - XF; fc += f'{prev}[{k}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{k}];'; prev = f'[x{k}]'
    run('ffmpeg', '-v', 'error', '-y', *sum([['-i', s] for s in segs], []), '-filter_complex', fc + f'{prev}null[v]',
        '-map', '[v]', '-c:v', 'libx264', '-crf', '14', '-preset', 'fast', '-pix_fmt', 'yuv420p', T + 'video.mp4')
    TV = dur(T + 'video.mp4')
    # audio
    N = int(TV * SR) + SR; voce = np.zeros(N, np.float32)
    for k in range(5): i = int(vs[k] * SR); voce[i:i + len(V[k])] += V[k][:, 0]
    mus = leggi(L + 'musica/tema.wav', 2)[:N]
    if len(mus) < N: mus = np.vstack([mus, np.zeros((N - len(mus), 2), np.float32)])
    rms = lambda x: 10 * np.log10(np.mean(x ** 2) + 1e-12)
    vparl = np.concatenate([v[:, 0] for v in V]); M = rms(vparl) - 22 - rms(mus[:int(60 * SR)].mean(1))
    t = np.arange(N) / SR
    pts = [(0, -60), (2.5, M + 6), (vs[0] - .3, M + 6), (vs[0] + .7, M), (b[2] - .5, M), (b[2] + .5, M - 3), (b[3] - .5, M - 3), (b[3] + .5, M),
           (e[4] + .2, M), (e[4] + 2.2, M + 10), (TV - 3.0, M + 10), (TV - .05, -60), (N / SR, -60)]
    env = 10 ** (np.interp(t, *zip(*pts)) / 20)
    mix = mus * env[:, None] + voce[:, None]; mix = mix[:int(TV * SR)]
    raw = T + 'mix.wav'; mix.astype(np.float32).tofile(T + 'mix.f32')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', T + 'mix.f32', raw)
    m = subprocess.run(['ffmpeg', '-i', raw, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(m[m.rindex('{'):])
    ln = f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
    out = f'{OUT}{nome}.mp4'
    run('ffmpeg', '-v', 'error', '-y', '-i', T + 'video.mp4', '-i', raw, '-map', '0:v', '-map', '1:a', '-af', ln + ',aresample=48000',
        '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', str(FPS), '-c:a', 'aac', '-b:a', '192k',
        '-metadata', f'title={json.load(open(d + "/blocchi.json"))["titolo"]}', '-metadata', 'artist=Achille Pagliaro', '-movflags', '+faststart', '-shortest', out)
    json.dump({'voce_inizi': vs, 'voce_fini': e, 'confini': b, 'silenzio_finale': x5, 'durata': dur(out), 'voce_scene': dv},
              open(f'{L}tempi_{n}.json', 'w'), indent=1)
    print(n, nome, 'durata', round(dur(out), 2), 'voce', [round(x, 1) for x in dv], flush=True)
