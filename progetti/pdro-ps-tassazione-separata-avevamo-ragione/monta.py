"""Montaggio «Riavvolgiamo il nastro» · arretrati PS/SUEM, tassazione separata (9:16, 1080x1920, 30 fps).
    python3 monta.py            -> PDRO_PS_Tassazione_Separata_Avevamo_Ragione.mp4
Voci: audio/scena_NN.wav (Luca Ward 1-8, Achille 9 con atempo 1,12), tempi in audio/parole.json (scegli_take.py).
Avatar Heygen 2 cardigan beige (avatar/achille.webm), scontornato a testa e spalle, in basso a destra, senza cornice."""
import difflib, json, os, re, subprocess, unicodedata
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
M = 'montaggio'; os.makedirs(M, exist_ok=True)
FPS = 30; XF = 0.25
MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
P = json.load(open('audio/parole.json'))


def run(*a):
    subprocess.run(a, check=True)


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


VOCE = {n: dur(f'audio/scena_{n}.wav') for n in P}
LEAD = {'01': 0.3, '02': 0.4, '03': 0.3, '04': 0.3, '05': 1.7, '06': 0.3, '07': 0.3, '08': 0.4, '09': 0.4}
TAIL = {'09': 2.0}
# segmenti: (tipo, sorgente, durata | None = il resto della scena, opzioni)
SEG = {
    '01': [('clip', 'C1_avevamo_ragione', 3.6), ('foto', 'ps_notte', 2.2, '▶ PLAY', 'DIC 2026'), ('img', 'S01B', None)],
    '02': [('clip', 'C2_rewind', 3.4), ('img', 'S02B', None)],
    '03': [('clip', 'C3_schiacciati', 4.0), ('img', 'S03B', None)],
    '04': [('foto', 'e_uff', 2.0, '▶▶ FF', 'MAG–NOV'), ('img', 'S04A', 4.2), ('img', 'S04B', None)],
    '05': [('clip', 'C4_timbro_confermato', 3.2), ('img', 'S05A', 3.0), ('img', 'S05B', None)],
    '06': [('clip', 'C5_conguaglio', 3.6), ('img', 'S06A', 3.6), ('img', 'S06B', None)],
    '07': [('foto', 'n_consegne', 2.2, '▶ PLAY', 'DIC 2026'), ('img', 'S07A', None)],
    '08': [('img', 'S08A', None)],
    '09': [('img', 'S09A_mail2', None)],
}
SC = sorted(SEG)
L = {n: LEAD[n] + VOCE[n] + TAIL.get(n, 0.45) for n in SC}
T0 = {}; t = 0
for n in SC:
    T0[n] = t; t += L[n]
TOT = t
print('scene', {n: round(L[n], 2) for n in SC}, 'totale', round(TOT, 2))


def norm(s):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


def tempi(n):
    """parole del testo pulito con i tempi (allineate alla trascrizione, buchi interpolati), relativi all'inizio voce"""
    txt = open(f'sottotitoli_senza_tag/{n}.txt').read().split()
    W = P[n]['parole']; tw = [None] * len(txt)
    for b in difflib.SequenceMatcher(None, [norm(x) for x in txt], [norm(w[0]) for w in W], autojunk=False).get_matching_blocks():
        for k in range(b.size):
            tw[b.a + k] = (W[b.b + k][1], W[b.b + k][2])
    fine = VOCE[n]; i = 0
    while i < len(tw):
        if tw[i]:
            i += 1; continue
        j = i
        while j < len(tw) and not tw[j]:
            j += 1
        a = tw[i - 1][1] if i else 0.0; b = tw[j][0] if j < len(tw) else fine
        for k in range(i, j):
            x = a + (b - a) * (k - i) / (j - i); y = a + (b - a) * (k - i + 1) / (j - i); tw[k] = (x, y)
        i = j
    return list(zip(txt, tw))


def parola(n, w, k=1):
    """istante globale della k-esima parola w nella scena n"""
    c = 0
    for x, (a, b) in tempi(n):
        if norm(x) == norm(w):
            c += 1
            if c == k:
                return T0[n] + LEAD[n] + a
    raise SystemExit(f'{n}: parola {w} non trovata')


# ---------------------------------------------------------------- 1) segmenti
LOGO = f'{M}/logo_box.png'
if not os.path.exists(LOGO):
    run('ffmpeg', '-v', 'error', '-y', '-i', 'grafiche/S01A.jpg', '-vf', 'crop=236:136:44:60', LOGO)


def seg_file(n, i):
    return f'{M}/s{n}_{i}.mp4'


RIFAI = not os.path.exists(f'{M}/scena_09_provinciale.mp4')   # cancella montaggio/scena_*.mp4 per rifare segmenti e scene
ENC = ['-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
for n in (SC if RIFAI else []):
    S = SEG[n]; fissi = sum(s[2] for s in S if s[2]); resto = L[n] - fissi + XF * (len(S) - 1)
    for i, s in enumerate(S):
        d = s[2] or resto; out = seg_file(n, i)
        if s[0] == 'clip':
            run('ffmpeg', '-v', 'error', '-y', '-i', f'allegati/clip_animate/{s[1]}.mp4', '-vf',
                f'fps={FPS},tpad=stop_mode=clone:stop_duration=10,trim=0:{d:.3f},setpts=PTS-STARTPTS', *ENC, out)
        elif s[0] == 'foto':
            ff = s[3].startswith('▶▶')
            vf = (f"{'setpts=PTS/1.8,' if ff else ''}fps={FPS},trim=0:{d:.3f},setpts=PTS-STARTPTS,"
                  "eq=saturation=1.12:contrast=1.04,rgbashift=rh=-5:bh=5,noise=alls=10:allf=t,"
                  "drawgrid=w=iw:h=4:t=1:c=black@0.16,vignette=PI/5,"
                  f"drawtext=fontfile={MONO}:text='{s[3]}':fontsize=46:fontcolor=white:x=62:y=232:shadowx=2:shadowy=2,"
                  f"drawtext=fontfile={MONO}:text='{s[4]}':fontsize=46:fontcolor=white:x=1018-tw:y=232:shadowx=2:shadowy=2,"
                  "drawbox=x=60:y=300:w=960:h=5:color=white@0.85:t=fill[v];movie=" + LOGO + "[l];[v][l]overlay=44:60")
            run('ffmpeg', '-v', 'error', '-y', '-ss', '0.4', '-i', f'clip_ai/{s[1]}.mp4', '-filter_complex', vf, '-an', *ENC, out)
        else:
            N = int(round(d * FPS)) + 1
            extra = ''
            if s[1] == 'S07A':   # spunte: le tre schede si accendono una alla volta, a tempo con la voce
                t1, t2, t3 = [parola('07', w) - T0['07'] - (L['07'] - d) for w in ('Tieni', 'Controlla', 'se')]
                for (y0, y1), tt in zip(((756, 946), (972, 1164), (1188, 1380)), (t1, t2, t3)):
                    extra += f",drawbox=x=60:y={y0}:w=960:h={y1 - y0}:color=0x080c1a@0.72:t=fill:enable='lt(t,{tt:.2f})'"
            if s[1] == 'S08A':   # ● REC che lampeggia
                extra += (",drawbox=x=56:y=238:w=40:h=36:color=0x00703a:t=fill"
                          ",drawbox=x=62:y=244:w=26:h=26:color=0xe3172b:t=fill:enable='lt(mod(t,1),0.5)'")
            vf = (f'scale=1620:2880:flags=lanczos,zoompan=z=\'1+0.045*on/{N}\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\''
                  f':d=1:s=1080x1920:fps={FPS}{extra}')
            run('ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', f'grafiche/{s[1]}.jpg',
                '-vf', vf, *ENC, out)

# ---------------------------------------------------------------- 2) scene (dissolvenze brevi dentro la scena)
# due versioni: AOUP (chiusura con l'avatar di Achille e tutte e due le mail) e provinciale (senza avatar, scheda originale)
VERSIONI = {'aoup': 'S09A_mail2', 'provinciale': 'S09A'}
for n in (SC if RIFAI else []):
    S = SEG[n]; ins = sum([['-i', seg_file(n, i)] for i in range(len(S))], []); fil = []; acc = '0:v'; off = 0
    for i in range(1, len(S)):
        off += dur(seg_file(n, i - 1)) - XF
        fil.append(f'[{acc}][{i}:v]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{i}]'); acc = f'x{i}'
    if n == '09':   # AOUP: avatar a testa e spalle, in basso a destra, taglio fuori quadro in basso, niente cornice
        run('ffmpeg', '-v', 'error', '-y', '-i', seg_file(n, 0), '-c:v', 'libvpx-vp9', '-i', 'avatar/achille.webm', '-filter_complex',
            f'[1:v]crop=1080:960:0:40,scale=520:-2,fps={FPS},tpad=stop_mode=clone:stop_duration=6,'
            f'setpts=PTS-STARTPTS+{LEAD[n]}/TB,format=yuva420p[av];[0:v][av]overlay=x=W-w:y=H-h:eof_action=repeat[v]',
            '-map', '[v]', '-t', f'{L[n]:.3f}', *ENC, f'{M}/scena_09_aoup.mp4')
        N = int(round(L[n] * FPS)) + 1
        run('ffmpeg', '-v', 'error', '-y', '-loop', '1', '-framerate', str(FPS), '-t', f'{L[n]:.3f}', '-i', 'grafiche/S09A.jpg', '-vf',
            f"scale=1620:2880:flags=lanczos,zoompan=z='1+0.045*on/{N}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps={FPS}",
            *ENC, f'{M}/scena_09_provinciale.mp4')
        continue
    if not fil:
        fil.append('[0:v]null[x0]'); acc = 'x0'
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fil), '-map', f'[{acc}]', '-t', f'{L[n]:.3f}', *ENC, f'{M}/scena_{n}.mp4')

# ---------------------------------------------------------------- 3) sottotitoli (ASS)
def ts(x):
    return f'{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}'


def sottotitoli(V):
    ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 0', '',
           '[V4+ Styles]', 'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, '
           'Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
           'Style: S,PDROSub,50,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,5,1,2,90,90,110,1',
           'Style: S9,PDROSub,42,&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,0,0,0,0,100,100,0,0,1,4,1,1,48,560,90,1',
           '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
    for n in SC:
        w = tempi(n); base = T0[n] + LEAD[n]; blocchi = []; cur = []
        for x, tt in w:
            cur.append((x, tt))
            testo = ' '.join(c[0] for c in cur)
            if len(testo) >= 30 or (re.search(r'[.?!:]$', x) and len(testo) >= 12) or (x.endswith(',') and len(testo) >= 22):
                blocchi.append(cur); cur = []
        if cur:
            blocchi.append(cur)
        for j, b in enumerate(blocchi):
            a = base + b[0][1][0]; e = base + (blocchi[j + 1][0][1][0] if j + 1 < len(blocchi) else b[-1][1][1] + 0.35)
            st = 'S9' if (n == '09' and V == 'aoup') else 'S'
            ass.append(f"Dialogue: 0,{ts(a)},{ts(e - 0.02)},{st},,0,0,0,,{' '.join(c[0] for c in b)}")
    open(f'{M}/sub_{V}.ass', 'w').write('\n'.join(ass) + '\n')


os.makedirs(f'{M}/font', exist_ok=True)
FT = f'{M}/font/Montserrat-ExtraBold.ttf'
if not os.path.exists(FT):
    from fontTools.ttLib import TTFont
    f = TTFont('../strumenti/leggende/font/montserrat-latin-800-normal.woff2'); f.flavor = None; f.save(FT)
tagli = [T0[n] for n in SC[1:]]

# ---------------------------------------------------------------- 4) video intero: scene, disturbo VHS sui tagli, sottotitoli
for V in VERSIONI:
    sottotitoli(V)
    files = [f'{M}/scena_{n}.mp4' if n != '09' else f'{M}/scena_09_{V}.mp4' for n in SC]
    cin = sum([['-i', f] for f in files], [])
    cf = ';'.join(f'[{i}:v]setsar=1,format=yuv420p,setrange=tv[c{i}]' for i in range(len(SC))) + ';' + ''.join(f'[c{i}]' for i in range(len(SC))) + f'concat=n={len(SC)}:v=1:a=0[v]'
    en = '+'.join(f'between(t,{x:.3f},{x + 0.17:.3f})' for x in tagli)
    vf = (f"[v]rgbashift=rh=-16:bh=16:gv=4:enable='{en}',noise=alls=55:allf=t:enable='{en}',"
          + ','.join(f"drawbox=x=0:y='mod(t*5190+{k * 311},1800)':w=1080:h=90:color=white@0.22:t=fill:enable='between(t,{x:.3f},{x + 0.17:.3f})'"
                     for k, x in enumerate(tagli))
          + f",subtitles={M}/sub_{V}.ass:fontsdir={M}/font[o]")
    run('ffmpeg', '-v', 'error', '-y', *cin, '-filter_complex', cf + ';' + vf, '-map', '[o]', *ENC, f'{M}/video_{V}.mp4')

# ---------------------------------------------------------------- 5) audio: voci, musica sotto, effetti VHS
ev = [('glitch', x - 0.05, 0.5) for x in tagli]
ev += [('clunk', T0['01'] + 1.0, 0.5), ('timbro', T0['01'] + 1.85, 0.55),
       ('rewind', T0['02'] + 0.05, 0.45), ('clunk', T0['02'] + 3.1, 0.6), ('pop', T0['03'] + 2.43, 0.5),
       ('ff', T0['04'] + 0.0, 0.45), ('timbro', T0['05'] + 1.42, 0.8), ('pop', T0['06'] + 0.15, 0.35),
       ('clunk', T0['08'] + 0.05, 0.5), ('clunk', T0['09'] + 0.05, 0.4)]
ev += [('pop', parola('07', w) - 0.05, 0.5) for w in ('Tieni', 'Controlla', 'se')]
ins = []; fil = []; nomi = []
for j, n in enumerate(SC):
    ins += ['-i', f'audio/scena_{n}.wav']; d = int((T0[n] + LEAD[n]) * 1000)
    fil.append(f'[{j}:a]aresample=48000,adelay={d}|{d},pan=stereo|c0=c0|c1=c0[v{j}]'); nomi.append(f'v{j}')
k = len(SC); ins += ['-i', 'suoni/musica.mp3']
fine_voce = T0['09'] + LEAD['09'] + VOCE['09']
fil.append(f"[{k}:a]aresample=48000,atrim=0:{TOT:.2f},volume='if(lt(t,0.35),0.5,if(lt(t,{fine_voce:.2f}),0.13,0.32))':eval=frame,"
           f"afade=t=out:st={TOT - 1.6:.2f}:d=1.6[m]"); nomi.append('m')
for i, (s, x, v) in enumerate(ev):
    ins += ['-i', f'suoni/{s}.mp3']; d = int(max(x, 0) * 1000)
    fil.append(f'[{k + 1 + i}:a]aresample=48000,volume={v},adelay={d}|{d}[e{i}]'); nomi.append(f'e{i}')
fil.append(''.join(f'[{x}]' for x in nomi) + f'amix=inputs={len(nomi)}:normalize=0:duration=longest,atrim=0:{TOT:.3f},'
           'loudnorm=I=-15:TP=-1.5:LRA=11[a]')
run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fil), '-map', '[a]', '-ar', '48000', f'{M}/audio.wav')
for V in VERSIONI:
    OUT = f'PDRO_PS_Tassazione_Separata_Avevamo_Ragione_{V.upper()}.mp4'
    run('ffmpeg', '-v', 'error', '-y', '-i', f'{M}/video_{V}.mp4', '-i', f'{M}/audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
        '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT)
    print(OUT, round(TOT, 2), 's')
