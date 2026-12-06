"""Trailer del corso infermieri (v4, 24 moduli): audio, versione 9:16 e 16:9, ganci A/B/C, 4 clip per le storie.
    python3 monta.py      (dopo grafica/rendi.js: montaggio/v_a.mp4, v_b.mp4, v_c.mp4)
Voce: «Roberto - Deep Italian Male Narrator» (libreria ElevenLabs, licenza commerciale), take 2, a 2,2 s dall'inizio.
La voce sta anche da sola in output/voce.wav, sulla stessa linea del tempo, per poterla sostituire con uno speaker."""
import os, subprocess
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
O = 'output'; M = 'montaggio'; OFF = 2.2; TOT = 95.0
V = lambda x: x + OFF


def run(*a):
    subprocess.run(a, check=True)


# ---------------------------------------------------------------- 1) video 9:16 muto
open(f'{M}/parti.txt', 'w').write("file 'v_a.mp4'\nfile 'v_b.mp4'\nfile 'v_c.mp4'\n")
if not os.path.exists(f'{M}/video_9x16.mp4'):   # già corretto a tratti (fix scene 6 e 9): non rifarlo
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{M}/parti.txt', '-c', 'copy', f'{M}/video_9x16.mp4')

# ---------------------------------------------------------------- 2) voce separata
run('ffmpeg', '-v', 'error', '-y', '-i', 'audio/voce_take2.mp3', '-af', f'adelay={int(OFF * 1000)}|{int(OFF * 1000)},apad,atrim=0:{TOT}',
    '-ar', '48000', '-ac', '1', f'{O}/voce.wav')

# ---------------------------------------------------------------- 3) effetti e musica
ev = [('battito', x, 0.9) for x in (0.15, 1.45, 2.75, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 9.9)]   # silenzio da 10,4 a «Sotto»
ev += [('beep', 0.7, 0.35), ('hit', V(8.74), 0.9),
       ('whoosh', 13.05, 0.9), ('hit', 13.25, 0.7),
       ('tick', V(21.68), 0.6), ('hit', V(21.68) + 0.6, 0.6), ('timbro', V(21.68) + 0.72, 0.8),
       ('tick', V(23.5), 0.55), ('hit', V(23.5) + 0.9, 0.5),
       ('tick', V(28.86), 0.4), ('hit', V(34.02), 0.55), ('hit', V(37.36), 0.45),
       ('whoosh', 41.7, 0.6), ('carta', V(41.58), 0.6), ('carta', V(44.1), 0.6), ('carta', V(45.4), 0.45), ('carta', V(46.1), 0.45),
       ('tick', V(48.08), 0.6), ('hit', V(48.08) + 0.8, 0.6), ('tick', V(50.34), 0.6), ('hit', V(50.34) + 0.9, 0.9),
       ('ding', 55.0, 0.7), ('coriandoli', 56.3, 0.6), ('hit', 57.3, 0.8), ('timbro', 57.4, 0.7),
       ('whoosh', 64.75, 0.6), ('whoosh', 64.95, 0.5), ('hit', V(65.48), 0.8),
       ('whoosh', 74.25, 0.6), ('beep', 74.5, 0.3), ('beep', 76.5, 0.3), ('battito', 81.2, 0.9), ('battito', 82.5, 0.8)]
ins = ['-i', f'{O}/voce.wav', '-i', 'suoni/musica.mp3']
fil = ['[0:a]aresample=48000,pan=stereo|c0=c0|c1=c0,volume=1.0[v]',
       # la musica parte 4,8 s avanti: la sua esplosione cade sul whip pan (13,2 s)
       f"[1:a]aresample=48000,atrim=start=4.8,asetpts=PTS-STARTPTS,atrim=0:{TOT},"
       f"volume='if(lt(t,10.4),0.42,if(lt(t,10.95),0.12,if(lt(t,13.2),0.3,if(lt(t,{V(80.7):.2f}),0.2,0.55))))':eval=frame,"
       f"afade=t=out:st={TOT - 3:.1f}:d=3[m]"]
nomi = ['v', 'm']
for i, (s, t, v) in enumerate(ev):
    ins += ['-i', f'suoni/{s}.mp3']; d = int(t * 1000)
    fil.append(f'[{2 + i}:a]aresample=48000,volume={v},adelay={d}|{d}[e{i}]'); nomi.append(f'e{i}')
fil.append(''.join(f'[{x}]' for x in nomi) + f'amix=inputs={len(nomi)}:normalize=0:duration=longest,atrim=0:{TOT},loudnorm=I=-14:TP=-1.5:LRA=11[a]')
run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fil), '-map', '[a]', '-ar', '48000', f'{M}/audio.wav')

# ---------------------------------------------------------------- 4) trailer 9:16 e 16:9
run('ffmpeg', '-v', 'error', '-y', '-i', f'{M}/video_9x16.mp4', '-i', f'{M}/audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
    '-c:a', 'aac', '-b:a', '192k', '-t', str(TOT), '-movflags', '+faststart', f'{O}/trailer-corso-9x16.mp4')
run('ffmpeg', '-v', 'error', '-y', '-i', f'{O}/trailer-corso-9x16.mp4', '-filter_complex',
    '[0:v]split[a][b];[a]scale=1920:-2,crop=1920:1080,boxblur=30:3,eq=brightness=-0.18[f];[b]scale=-2:1080[c];[f][c]overlay=(W-w)/2:0,setsar=1[v]',
    '-map', '[v]', '-map', '0:a', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'copy', '-movflags', '+faststart', f'{O}/trailer-corso-16x9.mp4')

# ---------------------------------------------------------------- 5) ganci A, B, C (primi secondi alternativi)
for k, d in (('A', 6.0), ('B', 5.2), ('C', 5.6)):
    if not os.path.exists(f'{M}/g_{k}.mp4'):
        run('node', 'grafica/rendi.js', f'{M}/g_{k}.mp4', '0', str(d), k)
    run('ffmpeg', '-v', 'error', '-y', '-i', f'{M}/g_{k}.mp4', '-i', f'audio/gancio_{k}.mp3', '-i', 'suoni/battito.mp3', '-i', 'suoni/battito.mp3', '-i', 'suoni/musica.mp3',
        '-filter_complex', '[1:a]adelay=300|300,aresample=48000[v];[2:a]volume=0.9[b1];[3:a]adelay=2600|2600,volume=0.9[b2];'
        f'[4:a]atrim=start=4.8,asetpts=PTS-STARTPTS,volume=0.35,afade=t=out:st={d - 1}:d=1[m];'
        f'[v][b1][b2][m]amix=inputs=4:normalize=0:duration=longest,atrim=0:{d},loudnorm=I=-14:TP=-1.5[a]',
        '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', str(d), '-movflags', '+faststart', f'{O}/gancio-{k}.mp4')

# ---------------------------------------------------------------- 6) quattro clip da 15 s per le storie (tagli fra una frase e l'altra)
for nome, a in (('i-numeri', 21.0), ('8-nuovi-moduli', 29.6), ('i-casi-clinici', 41.6), ('quanto-costa', 64.6)):
    run('ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-i', f'{O}/trailer-corso-9x16.mp4', '-t', '15',
        '-vf', 'fade=t=in:d=0.3,fade=t=out:st=14.6:d=0.4', '-af', 'afade=t=in:d=0.3,afade=t=out:st=14.4:d=0.6',
        '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', f'{O}/storia-{nome}.mp4')
print('fatto')
