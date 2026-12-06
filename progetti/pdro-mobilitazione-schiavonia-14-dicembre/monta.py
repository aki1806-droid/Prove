"""Montaggio «Il turno che non finisce» · presidio ULSS 6 Euganea, 14 dicembre 2026, Schiavonia (9:16, 1080x1920, 30 fps).
    python3 crea_contatti.py && python3 monta.py   ->  PDRO_Mobilitazione_Schiavonia_14_dicembre_ULSS6.mp4
Voce: take migliore per scena in audio/scena_NN.wav (scegli_take.py),
voce «Luca Ward» (tVdVcJPudubxmTmAw4tE), atempo 1,04; mezzo secondo di silenzio dopo «trecento».
Foto animate Heygen 2 in clip_ai/ (corsia, presidio). Chiusura con i delegati ULSS 6 (grafiche/S10A_ulss6.jpg).
Tagli secchi, flash bianco di tre fotogrammi sul bip del badge. Nessun avatar."""
import difflib, json, os, re, subprocess, unicodedata
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
M = 'montaggio'; os.makedirs(M, exist_ok=True)
FPS = 30; AT = 1.04; GAP3 = (4.66, 0.5)          # scena 3: pausa dopo «trecento» (istante nella take, durata)
P = json.load(open('audio/parole.json')); SC = sorted(P)
ENC = ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS)]


def run(*a):
    subprocess.run(a, check=True)


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


def sc(n, x):
    """istante della take originale -> secondi dall'inizio della voce elaborata"""
    return x / AT + (GAP3[1] if n == "03" and x >= GAP3[0] - 0.03 else 0)


# ---------------------------------------------------------------- 0) voci elaborate
for n in SC:
    out = f'{M}/voce_{n}.wav'
    if os.path.exists(out):
        continue
    if n == '03':
        a = GAP3[0]
        run('ffmpeg', '-v', 'error', '-y', '-i', f'audio/scena_{n}.wav', '-filter_complex',
            f'[0:a]atrim=0:{a},afade=t=out:st={a - 0.04}:d=0.04[a];[0:a]atrim={a},asetpts=PTS-STARTPTS[b];'
            f'aevalsrc=0:d={GAP3[1] * AT}:s=44100[g];[a][g][b]concat=n=3:v=0:a=1,aresample=48000,atempo={AT}[o]',
            '-map', '[o]', '-ac', '1', out)
    else:
        run('ffmpeg', '-v', 'error', '-y', '-i', f'audio/scena_{n}.wav', '-af', f'aresample=48000,atempo={AT}', '-ac', '1', out)
VOCE = {n: dur(f'{M}/voce_{n}.wav') for n in SC}
LEAD = {n: 0.25 for n in SC}; LEAD['01'] = 0.5; LEAD['00'] = 0.35
TAIL = {n: 0.35 for n in SC}; TAIL['10'] = 2.6; TAIL['00'] = 0.25
L = {n: LEAD[n] + VOCE[n] + TAIL[n] for n in SC}
T0 = {}; t = 0
for n in SC:
    T0[n] = t; t += L[n]
TOT = t
print('scene', {n: round(L[n], 2) for n in SC}, 'totale', round(TOT, 2))


def norm(s):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


def tempi(n):
    """parole del testo pulito con i tempi (allineati alla trascrizione, buchi interpolati), relativi all'inizio voce elaborata"""
    txt = open(f'sottotitoli_senza_tag/{n}.txt').read().split()
    W = P[n]['parole']; tw = [None] * len(txt)
    for b in difflib.SequenceMatcher(None, [norm(x) for x in txt], [norm(w[0]) for w in W], autojunk=False).get_matching_blocks():
        for k in range(b.size):
            tw[b.a + k] = (sc(n, W[b.b + k][1]), sc(n, W[b.b + k][2]))
    i = 0
    while i < len(tw):
        if tw[i]:
            i += 1; continue
        j = i
        while j < len(tw) and not tw[j]:
            j += 1
        a = tw[i - 1][1] if i else 0.0; b = tw[j][0] if j < len(tw) else VOCE[n]
        for k in range(i, j):
            tw[k] = (a + (b - a) * (k - i) / (j - i), a + (b - a) * (k - i + 1) / (j - i))
        i = j
    return list(zip(txt, tw))


def w(n, x, k=1):
    """istante (nella scena) della k-esima parola della take uguale a x"""
    c = 0
    for p, a, b in P[n]['parole']:
        if norm(p) == norm(x):
            c += 1
            if c == k:
                return LEAD[n] + sc(n, a)
    raise SystemExit(f'{n}: parola {x} non trovata')


# ---------------------------------------------------------------- 1) regia: (inizio nella scena, tipo, sorgente, opzioni)
def img(src, z0=1.0, z1=1.05, cy=960, rev=None):
    return ('img', src, dict(z0=z0, z1=z1, cy=cy, rev=rev or []))


def bg(f, y):
    import cv2
    b, g, r = cv2.imread(f'grafiche/{f}.jpg')[y, 20:60].mean(0)
    return f'0x{int(r):02x}{int(g):02x}{int(b):02x}'


# spunte e figure: riquadri del colore dello sfondo che spariscono a tempo con la voce (coordinate nel frame 1080x1920)
PILLS = [(1074, 1146), (1184, 1256), (1294, 1366), (1404, 1476)]
REV2 = [(36, y0, 1008, y1 - y0, bg('S02B', y0), w('02', p)) for (y0, y1), p in zip(PILLS, ('Ferie', 'richiami', 'spostamenti', 'prestazioni'))]
CARDS = [(552, 732), (778, 964), (1010, 1196), (1242, 1428)]
REV7A = [(60, y0, 960, y1 - y0, bg('S07A', y0), w('07', p)) for (y0, y1), p in zip(CARDS, ('piano', 'organici', 'Basta', 'rispetto'))]
T7B = w('07', 'tutela') - 0.25
REV7B = [(60, y0, 960, y1 - y0, bg('S07B', y0), w('07', p) - T7B) for (y0, y1), p in zip(CARDS[:3], ('tutela', 'conciliazione', 'impegni'))]
WAVE4 = [(150, 852, 790, 312, '0x222327', w('04', '150')), (274, 1412, 534, 312, '0x242529', w('04', '100'))]   # tendine

REG = {
    '00': [(0, 'apertura', '', {})],   # apertura chiesta da Achille il 5/12 (apertura.py)
    '01': [(0, 'clip', 'C1_cartellino', {}), (w('01', 'Poi'), 'foto', 'corsia', dict(ss=0.0)),
           (w('01', 'Per'), *img('S01A', 1.0, 1.06))],
    '02': [(0, *img('S02B', 1.0, 1.04, rev=REV2)), (w('02', 'usate'), 'clip', 'C2_telefono', {})],
    '03': [(0, 'clip', 'C3_trecento', {}), (3.6, *img('S03A', 1.0, 1.07))],
    '04': [(0, *img('S04A', 1.0, 1.04, rev=WAVE4)), (w('04', 'E', 2), *img('S04A', 1.06, 1.1, cy=1100))],
    '05': [(0, 'clip', 'C4_servizi', dict(lento=2.0)), (w('05', 'riabilitazione'), *img('S05A', 1.0, 1.04)),
           (w('05', 'tutta') - 0.3, *img('S05A', 1.1, 1.14, cy=640))],
    '06': [(0, 'foto', 'corsia', dict(ss=3.1)), (w('06', 'Oggi') - 0.05, *img('S06A', 1.08, 1.0)),
           (w('06', 'Se'), *img('S06B', 1.0, 1.04, cy=700)), (w('06', 'Ma'), *img('S06B', 1.05, 1.08, cy=1150))],
    '07': [(0, *img('S07A', 1.0, 1.04, rev=REV7A)), (T7B, *img('S07B', 1.0, 1.04, rev=REV7B))],
    '08': [(0, *img('S08A', 1.0, 1.05)), (w('08', 'perché'), 'foto', 'presidio', dict(ss=0.0)),
           (w('08', 'sicurezza'), *img('S08A', 1.08, 1.12, cy=1000))],
    '09': [(0, 'clip', 'C5_appuntamento', {}), (4.0, *img('S09A', 1.0, 1.04)),
           (w('09', 'Medici'), *img('S09A', 1.05, 1.08, cy=1060)), (w('09', 'Ci') - 0.1, *img('S09A', 1.04, 1.0))],
    '10': [(0, *img('S10A_ulss6', 1.04, 1.07, cy=960)), (w('10', 'Difendiamo'), 'foto', 'presidio', dict(ss=3.1)),
           (w('10', '14') - 0.1, *img('S10A_ulss6', 1.0, 1.05))],
}

LOGO = f'{M}/logo_box.png'
if not os.path.exists(LOGO):
    run('ffmpeg', '-v', 'error', '-y', '-i', 'grafiche/S02B.jpg', '-vf', 'crop=232:140:44:56', LOGO)


def segmento(out, d, tipo, src, o):
    if tipo == 'apertura':
        run('python3', 'apertura.py', f'{d:.3f}', *[f'{w("00", x):.3f}' for x in ('14', 'personale', 'scende', 'Ecco')], out)
    elif tipo == 'clip':
        k = o.get('lento', 1.0)
        run('ffmpeg', '-v', 'error', '-y', '-i', f'allegati/clip_animate/{src}.mp4', '-vf',
            f'setpts=PTS*{k},fps={FPS},tpad=stop_mode=clone:stop_duration=20,trim=0:{d:.3f},setpts=PTS-STARTPTS,setsar=1', *ENC, out)
    elif tipo == 'foto':
        k = max(1.0, (d + o['ss']) / 6.4)
        vf = (f'[0:v]setpts=PTS*{k:.3f},fps={FPS},trim=start={o["ss"]}:duration={d:.3f},setpts=PTS-STARTPTS,'
              f'eq=saturation=0.9:brightness=-0.05,vignette=PI/4,setsar=1[v];movie={LOGO}[l];[v][l]overlay=44:56')
        run('ffmpeg', '-v', 'error', '-y', '-i', f'clip_ai/{src}.mp4', '-filter_complex', vf, '-an', *ENC, out)
    else:
        N = int(round(d * FPS)) + 1
        rev = ''.join(f",drawbox=x={x}:y={y}:w={ww}:h={h}:color={c}:t=fill:enable='lt(t,{tt:.3f})'" for x, y, ww, h, c, tt in o['rev'][:4]
                      if not (src == 'S04A'))
        base = f'fps={FPS},scale=in_range=pc:out_range=tv,format=yuv420p'
        if src == 'S04A' and o['rev']:   # figure a ondate: maschera che scopre le colonne da sinistra a destra in 0,9 s
            vuoto = ''.join(f",drawbox=x={x}:y={y}:w={ww}:h={h}:color={c}:t=fill" for x, y, ww, h, c, tt in o['rev'])
            cond = '+'.join(f'between(Y,{y},{y + h})*between(X,{x}+{ww}*clip((T-{tt:.3f})/0.9,0,1),{x + ww})' for x, y, ww, h, c, tt in o['rev'])
            base += f",split[a][b];[b]null{vuoto},format=gbrp[bb];[a]format=gbrp[aa];[aa][bb]blend=all_expr='if({cond},B,A)',format=yuv420p"
        z0, z1, cy = o['z0'], o['z1'], o['cy']
        vf = (f'{base}{rev},scale=2160:3840:flags=lanczos,'
              f"zoompan=z='{z0}+({z1}-{z0})*on/{N}':x='iw/2-(iw/zoom/2)':y='min(max({cy}*2-(ih/zoom/2),0),ih-ih/zoom)'"
              f':d=1:s=1080x1920:fps={FPS},setsar=1')
        run('ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', f'grafiche/{src}.jpg',
            '-filter_complex', vf, *ENC, out)


for n in SC:
    out = f'{M}/scena_{n}.mp4'
    if os.path.exists(out):   # cancella montaggio/scena_NN.mp4 per rifare quella scena
        continue
    R = REG[n]; parti = []
    for i, (a, tipo, src, o) in enumerate(R):
        b = R[i + 1][0] if i + 1 < len(R) else L[n]
        f = f'{M}/s{n}_{i}.mp4'; segmento(f, b - a, tipo, src, o); parti.append(f)
    ins = sum([['-i', f] for f in parti], [])
    fc = ''.join(f'[{i}:v]' for i in range(len(parti))) + f'concat=n={len(parti)}:v=1:a=0[v]'
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-t', f'{L[n]:.3f}', *ENC, out)
    for f in parti:
        os.remove(f)


# ---------------------------------------------------------------- 2) sottotitoli: fascia bassa, sopra il nastro giallo
def ts(x):
    return f'{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}'


ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 0', '',
       '[V4+ Styles]', 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, '
       'Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: S,PDROSub,54,&H00FFFFFF,&H00FFFFFF,&H00000000,&H78000000,0,0,0,0,100,100,0,0,1,6,2,2,80,80,150,1',
       '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
for n in SC:
    base = T0[n] + LEAD[n]; blocchi = []; cur = []
    for x, tt in tempi(n):
        cur.append((x, tt)); testo = ' '.join(c[0] for c in cur)
        if len(testo) >= 28 or (re.search(r'[.?!:»]$', x) and len(testo) >= 10) or (x.endswith(',') and len(testo) >= 20):
            blocchi.append(cur); cur = []
    if cur:
        blocchi.append(cur)
    for j, b in enumerate(blocchi):
        a = base + b[0][1][0]; e = base + (blocchi[j + 1][0][1][0] if j + 1 < len(blocchi) else b[-1][1][1] + 0.3)
        ass.append(f"Dialogue: 0,{ts(a)},{ts(e - 0.02)},S,,0,0,0,,{' '.join(c[0] for c in b)}")
open(f'{M}/sub.ass', 'w').write('\n'.join(ass) + '\n')

# ---------------------------------------------------------------- 3) video intero: tagli secchi, flash sul badge, sottotitoli
FLASH = T0['01'] + 0.2
cin = sum([['-i', f'{M}/scena_{n}.mp4'] for n in SC], [])
cin += ['-loop', '1', '-i', f'{M}/presidio_on.png', '-loop', '1', '-i', f'{M}/presidio_off.png']; P0 = T0['01']; k0 = len(SC)
cf = (';'.join(f'[{i}:v]setsar=1,format=yuv420p,setrange=tv[c{i}]' for i in range(len(SC))) + ';'
      + ''.join(f'[c{i}]' for i in range(len(SC))) + f'concat=n={len(SC)}:v=1:a=0[v];'
      f"[{k0}:v]format=rgba[pon];[{k0 + 1}:v]format=rgba[poff];"   # etichetta fissa «● PRESIDIO · 14/12», pallino che lampeggia
      f"[v][pon]overlay=48:212:shortest=1:enable='gte(t,{P0:.3f})*lt(mod(t,1),0.6)'[v1];"
      f"[v1][poff]overlay=48:212:shortest=1:enable='gte(t,{P0:.3f})*gte(mod(t,1),0.6)'[v2];"
      f"[v2]drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:enable='between(t,{FLASH},{FLASH + 0.09})',"
      f'subtitles={M}/sub.ass:fontsdir={M}/font[o]')
run('ffmpeg', '-v', 'error', '-y', *cin, '-filter_complex', cf, '-map', '[o]', *ENC, f'{M}/video.mp4')

# ---------------------------------------------------------------- 4) audio: voce, musica a -20 dB, effetti
T = lambda n, x: T0[n] + x
ev = [('apertura_2', max(0, T0['01'] - 5.0), 0.85)] + [('hit', T('00', w('00', x)), 0.5) for x in ('14', 'personale', 'scende', 'Ecco')]
ev += [('badge', FLASH - 0.05, 0.9), ('timbro', T('01', 2.75), 0.7), ('hit', T('01', w('01', 'diventata') - 0.18), 0.35)]
c2 = T('02', w('02', 'usate'))
ev += [('pop', T('02', r[5]) - 0.03, 0.45) for r in REV2]
ev += [('notifica', c2 + x, 0.6) for x in (0.75, 1.55, 2.35)] + [('pop', c2 + 3.15, 0.5)]
ev += [('hit', T('03', w('03', '300')), 0.6), ('pop', T('04', w('04', '150')), 0.45), ('pop', T('04', w('04', '100')), 0.45),
       ('whoosh', T('05', 0) - 0.15, 0.3), ('timbro', T('05', w('05', 'tutta')), 0.55), ('pop', T('06', w('06', 'Oggi')), 0.6)]
ev += [('pop', T('07', r[5]) - 0.03, 0.5) for r in REV7A] + [('pop', T('07', T7B + r[5]) - 0.03, 0.5) for r in REV7B]
ev += [('whoosh', T('09', 0) - 0.15, 0.35), ('timbro', T('09', 1.3), 0.5), ('whoosh', T('10', 0) - 0.15, 0.3)]
ins = []; fil = []; nomi = []
for j, n in enumerate(SC):
    ins += ['-i', f'{M}/voce_{n}.wav']; d = int((T0[n] + LEAD[n]) * 1000)
    fil.append(f'[{j}:a]aresample=48000,adelay={d}|{d},pan=stereo|c0=c0|c1=c0[v{j}]')
fil.append(''.join(f'[v{j}]' for j in range(len(SC))) + f'amix=inputs={len(SC)}:normalize=0:duration=longest,asplit=2[vo][vk]'); nomi.append('vo')
k = len(SC); ins += ['-i', 'suoni/musica.mp3']
# la musica si apre nel tema corale verso 1:05: lo si fa cadere sull'inizio della scena 7
mt = max(0.9, min(1.0, 65.0 / T0['07']))
fine_voce = T0['10'] + LEAD['10'] + VOCE['10']
fil.append(f"[{k}:a]aresample=48000,atempo={mt:.4f},atrim=0:{TOT:.2f},"
           f"volume='if(lt(t,{fine_voce:.2f}),0.26,0.26+0.3*min(1,(t-{fine_voce:.2f})/1.6))':eval=frame,"
           f"afade=t=out:st={TOT - 0.7:.2f}:d=0.7[m0];"
           # più presente nelle pause, sotto la voce scende da sola (circa -20 dB)
           "[m0][vk]sidechaincompress=threshold=0.012:ratio=6:attack=15:release=350[m]"); nomi.append('m')
for i, (s, x, v) in enumerate(ev):
    ins += ['-i', f'suoni/{s}.mp3']; d = int(max(x, 0) * 1000)
    fil.append(f'[{k + 1 + i}:a]aresample=48000,volume={v},adelay={d}|{d}[e{i}]'); nomi.append(f'e{i}')
fil.append(''.join(f'[{x}]' for x in nomi) + f'amix=inputs={len(nomi)}:normalize=0:duration=longest,atrim=0:{TOT:.3f},'
           'loudnorm=I=-15:TP=-1.5:LRA=11[a]')
run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fil), '-map', '[a]', '-ar', '48000', f'{M}/audio.wav')
OUT = 'PDRO_Mobilitazione_Schiavonia_14_dicembre_ULSS6.mp4'
run('ffmpeg', '-v', 'error', '-y', '-i', f'{M}/video.mp4', '-i', f'{M}/audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT)
print(OUT, round(TOT, 2), 's', 'musica atempo', round(mt, 3))
