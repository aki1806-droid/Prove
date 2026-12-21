"""Voce Luca + musica (catalogo HeyGen, 0f3594b1) abbassata sotto la voce + effetti leggeri, -14 LUFS.  python3 mixa.py 16x9|9x16"""
import json, os, subprocess, sys
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a); F = sys.argv[1]
T = json.load(open(P('lavoro', f'tempi_{F}.json'))); SC, D = T['scene'], T['durata']; S = P('..', 'strumenti', 'oggetti', 'suoni')
ing, f = ['-i', P('lavoro', f'muto_{F}.mp4')], []
for i, (a, b) in enumerate(SC): ing += ['-i', P('voce', f'v{i:02d}.wav')]; f.append(f'[{i+1}:a]aresample=48000,adelay={int(a*1000)}:all=1[v{i}]')
n = len(SC) + 1; ing += ['-i', P('musica', 'm2.wav')]
fx = [('riser.mp3', SC[3][0] - 1.6, .22), ('timbro.mp3', SC[2][0] + 6.3, .3), ('timbro.mp3', SC[7][0] + 4.3, .3), ('timbro.mp3', SC[10][0] + 4.5, .35)]
for j, (x, t, v) in enumerate(fx): ing += ['-i', f'{S}/{x}']; f.append(f'[{n+1+j}:a]aresample=48000,volume={v},adelay={int(t*1000)}:all=1[e{j}]')
f.append(''.join(f'[v{i}]' for i in range(len(SC))) + f'amix=inputs={len(SC)}:normalize=0,apad,atrim=0:{D},asplit=2[vo][ch]')
f.append(f'[{n}:a]aresample=48000,atrim=0:{D},volume=0.32,afade=t=in:d=1,afade=t=out:st={D-3}:d=3[m]'); f.append('[m][ch]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md]')
f.append('[vo][md]' + ''.join(f'[e{j}]' for j in range(len(fx))) + f'amix=inputs={2+len(fx)}:normalize=0,apad,atrim=0:{D},loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89[o]')
o = P('output', f'Colpa_grave_due_binari_{F}.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ing, '-filter_complex', ';'.join(f), '-map', '0:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', str(D), o], check=True); print(o)
