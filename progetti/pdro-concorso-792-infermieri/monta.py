"""Montaggio «Concorso 792 infermieri» (9:16, 1080x1920, 30 fps): versione da 60 s (8 scene) e corta (scene 1, 3, 7, 8).
    python3 monta.py 60 | 20     -> output/concorso-792-60s.mp4 (o 20s), .srt
Voce: Luca Ward, take 1 (audio/voce_take1.mp3) con i tempi parola di ElevenLabs (audio/tempi.json).
Grafiche: grafica/scene.html disegnata fotogramma per fotogramma da grafica/rendi.js; videoclip Heygen 2 in clip_ai/."""
import json, os, re, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
V = sys.argv[1] if len(sys.argv) > 1 else '60'
M = 'montaggio'; os.makedirs(M, exist_ok=True); os.makedirs('output', exist_ok=True)
FPS = 30; XF = 0.35
TM = json.load(open('audio/tempi.json')); W = TM['parole']; A = TM['ancore']


def run(*a):
    subprocess.run(a, check=True)


CLIP = {2: 'reparto', 4: 'studio', 6: 'alba', 7: 'corridoio'}
# scena: segmenti di voce (secondi nella take), attacco prima della voce, coda dopo
if V == '60':
    SC = [(1, [(0.0, 1.84)], 1.0, 1.66), (2, [(1.84, 7.48)], 0.2, 0.4), (3, [(7.48, 13.0)], 0.2, 1.0), (4, [(13.0, 21.95)], 0.2, 0.5),
          (5, [(21.95, 27.56)], 0.2, 1.0), (6, [(27.56, 34.68)], 0.2, 0.5), (7, [(34.68, 43.8)], 0.2, 0.6), (8, [(43.8, 50.4)], 0.3, 3.5)]
else:   # corta: nella scena 7 resta «Per questo abbiamo aperto un gruppo Telegram, gratuito,» + «Bando, scadenza, date delle prove, risposte ai dubbi.»
    SC = [(1, [(0.0, 1.84)], 0.5, 0.5), (3, [(7.48, 13.0)], 0.2, 0.4), (7, [(34.68, 37.72), (40.15, 43.8)], 0.2, 0.4), (8, [(43.8, 50.4)], 0.3, 1.0)]


def rel(segs, x):
    """istante x della take -> secondi dall'inizio della voce della scena (segmenti concatenati)"""
    acc = 0
    for a, b in segs:
        if a <= x <= b:
            return acc + x - a
        acc += b - a
    return None


L = []; G = []; g = 0
for i, (n, segs, lead, tail) in enumerate(SC):
    d = lead + sum(b - a for a, b in segs) + tail; L.append(d); G.append(g); g += d - XF
TOT = g + XF
print('scene', [round(x, 2) for x in L], 'totale', round(TOT, 2))

# ---------------------------------------------------------------- 1) grafiche
spec = []
for i, (n, segs, lead, tail) in enumerate(SC):
    z = []
    if n == 1:
        z = [lead + 1.3]
    elif n == 3:
        z = [lead + rel(segs, 9.24), 0.13]
    elif str(n) in A:
        z = [lead + rel(segs, x) for x in A[str(n)] if rel(segs, x) is not None]
    spec.append({'key': f'{V}_{n}', 'n': n, 'dur': round(L[i], 3), 'z': [round(x, 3) for x in z], 'alpha': n in CLIP})
json.dump(spec, open(f'{M}/spec_{V}.json', 'w'), indent=1)
run('node', 'grafica/rendi.js', f'{M}/spec_{V}.json')

# ---------------------------------------------------------------- 2) scene: videoclip rallentato sotto la grafica trasparente
ENC = ['-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
for i, (n, segs, lead, tail) in enumerate(SC):
    out = f'{M}/scena_{V}_{n}.mp4'
    if n in CLIP:
        k = max(L[i] / 6.0, 1.0)
        run('ffmpeg', '-v', 'error', '-y', '-i', f'clip_ai/{CLIP[n]}.mp4', '-i', f'{M}/g_{V}_{n}.mov', '-filter_complex',
            f'[0:v]setpts=PTS*{k:.4f},fps={FPS},tpad=stop_mode=clone:stop_duration=5,trim=0:{L[i]:.3f},setpts=PTS-STARTPTS,'
            f'eq=saturation=1.05,format=yuv420p[b];[1:v]format=yuva444p10le[o];[b][o]overlay=0:0:eof_action=repeat,format=yuv420p[v]',
            '-map', '[v]', '-t', f'{L[i]:.3f}', *ENC, out)
    else:
        run('ffmpeg', '-v', 'error', '-y', '-i', f'{M}/g_{V}_{n}.mp4', '-vf', f'fps={FPS},setsar=1', '-t', f'{L[i]:.3f}', *ENC, out)

# ---------------------------------------------------------------- 3) sottotitoli (al massimo due righe)
def ts(x, srt=False):
    h, m, s = int(x // 3600), int(x % 3600 // 60), x % 60
    return f'{h:02d}:{m:02d}:{s:06.3f}'.replace('.', ',') if srt else f'{h}:{m:02d}:{s:05.2f}'


righe = []
for i, (n, segs, lead, tail) in enumerate(SC):
    base = G[i] + lead
    ww = [(w, base + rel(segs, a), base + rel(segs, a) + (b - a), b) for w, a, b in W if rel(segs, a) is not None and rel(segs, b - 0.001) is not None]
    fini = [sb for _, sb in segs[:-1]]   # dove la voce è stata tagliata si va sempre a capo
    cur = []
    for w in ww:
        cur.append(w); testo = ' '.join(x[0] for x in cur)
        if len(testo) >= 40 or (re.search(r'[.?!:]$', w[0]) and len(testo) >= 14) or any(abs(w[3] - f) < 0.08 for f in fini):
            righe.append(cur); cur = []
    if cur:
        righe.append(cur)
sub = []
for j, r in enumerate(righe):
    a = r[0][1]; e = min(r[-1][2] + 0.4, righe[j + 1][0][1] - 0.02) if j + 1 < len(righe) else r[-1][2] + 0.6
    sub.append((a, e, ' '.join(x[0] for x in r)))
open(f'output/concorso-792-{V}s.srt', 'w').write(''.join(f'{k + 1}\n{ts(a, 1)} --> {ts(e, 1)}\n{t}\n\n' for k, (a, e, t) in enumerate(sub)))
os.makedirs(f'{M}/font', exist_ok=True)
ass = ['[Script Info]', 'ScriptType: v4.00+', 'PlayResX: 1080', 'PlayResY: 1920', 'WrapStyle: 0', '', '[V4+ Styles]',
       'Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, '
       'ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding',
       'Style: S,Poppins,64,&H00FFFFFF,&H00FFFFFF,&H00101010,&H80000000,-1,0,0,0,100,100,0,0,1,5,2,2,100,100,190,1',
       '', '[Events]', 'Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text']
ass += [f'Dialogue: 0,{ts(a)},{ts(e)},S,,0,0,0,,{t}' for a, e, t in sub]
open(f'{M}/sub_{V}.ass', 'w').write('\n'.join(ass) + '\n')

# ---------------------------------------------------------------- 4) video: dissolvenze morbide tra le scene, sottotitoli
ins = sum([['-i', f'{M}/scena_{V}_{n}.mp4'] for n, *_ in SC], []); fil = []; acc = '0:v'
for i in range(1, len(SC)):
    fil.append(f'[{acc}][{i}:v]xfade=transition=fade:duration={XF}:offset={G[i]:.3f}[x{i}]'); acc = f'x{i}'
fil.append(f'[{acc}]subtitles={M}/sub_{V}.ass:fontsdir={M}/font[v]')
run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fil), '-map', '[v]', *ENC, f'{M}/video_{V}.mp4')

# ---------------------------------------------------------------- 5) audio: voce, musica bassa, effetti
ins = ['-i', 'audio/voce_take1.mp3']; fil = []; nomi = []; k = 0
for i, (n, segs, lead, tail) in enumerate(SC):
    off = G[i] + lead
    for a, b in segs:
        d = int(off * 1000)
        fil.append(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aresample=48000,afade=t=in:d=0.02,afade=t=out:st={b - a - 0.04:.3f}:d=0.04,'
                   f'adelay={d}|{d},pan=stereo|c0=c0|c1=c0[v{k}]'); nomi.append(f'v{k}'); k += 1; off += b - a
ins += ['-i', 'suoni/musica.mp3']
fine_voce = G[-1] + SC[-1][2] + sum(b - a for a, b in SC[-1][1])
fil.append(f"[1:a]aresample=48000,atrim=0:{TOT:.2f},volume='if(lt(t,0.9),0.42,if(lt(t,{fine_voce:.2f}),0.11,0.3))':eval=frame,"
           f"afade=t=in:d=0.4,afade=t=out:st={TOT - 1.8:.2f}:d=1.8[m]"); nomi.append('m')
ev = [('colpo', G[0] + SC[0][2] + 1.3, 0.5)]
for i, (n, segs, lead, tail) in enumerate(SC):
    if n == 7:
        ev += [('pop', G[i] + lead + rel(segs, x) - 0.03, 0.45) for x in A['7'] if rel(segs, x) is not None]
    if i:
        ev.append(('whoosh', G[i] - 0.25, 0.18))
for j, (s, x, v) in enumerate(ev):
    ins += ['-i', f'suoni/{s}.mp3']; d = int(max(x, 0) * 1000)
    fil.append(f'[{2 + j}:a]aresample=48000,volume={v},adelay={d}|{d}[e{j}]'); nomi.append(f'e{j}')
fil.append(''.join(f'[{x}]' for x in nomi) + f'amix=inputs={len(nomi)}:normalize=0:duration=longest,atrim=0:{TOT:.3f},loudnorm=I=-15:TP=-1.5:LRA=11[a]')
run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fil), '-map', '[a]', '-ar', '48000', f'{M}/audio_{V}.wav')
OUT = f'output/concorso-792-{V}s.mp4'
run('ffmpeg', '-v', 'error', '-y', '-i', f'{M}/video_{V}.mp4', '-i', f'{M}/audio_{V}.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', OUT)
print(OUT, round(TOT, 2), 's')
