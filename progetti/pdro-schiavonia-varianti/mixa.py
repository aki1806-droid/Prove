"""Mix finale: voce + musica (abbassata sotto la voce) + effetti, poi unione al video muto.
Uso: python3 mixa.py A|B  ->  output/Schiavonia_14dic_<V>.mp4"""
import json, os, subprocess, sys

V = sys.argv[1].upper()
D = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(D, *a)
T = json.load(open(P('voce', f'{V}-tempi.json'))); B = T['blocchi']; DUR = T['durata']

if V == 'A':
    musica, mvol = 'musica_A.mp3', 0.30
    # (file, istante, volume): colpi sui tre numeri e su «SERVONO», vibrazione sul telefono
    sfx = [('sfx_impatto.mp3', B[0][0] - 0.05, 0.9), ('sfx_impatto.mp3', B[1][0] - 0.05, 0.8),
           ('sfx_impatto.mp3', B[2][0] - 0.05, 0.8), ('sfx_telefono.mp3', B[3][0] - 0.2, 0.7),
           ('sfx_impatto.mp3', B[4][0] + (24.88 - 21.32) / 1.04 - 0.05, 0.9)]
else:
    musica, mvol = 'musica_B.mp3', 0.26
    sfx = [('sfx_penna.mp3', B[0][0] - 0.1, 0.35), ('sfx_penna.mp3', B[2][0], 0.3), ('sfx_penna.mp3', B[4][0], 0.3)]

ins = ['-i', P('voce', f'{V}-montata.wav'), '-i', P('audio', musica)]
for f, _, _ in sfx: ins += ['-i', P('audio', f)]
fc = [f'[0:a]aresample=48000,asplit=2[v][vk]',
      f'[1:a]aresample=48000,atrim=0:{DUR:.2f},volume={mvol},afade=t=in:d=0.8,afade=t=out:st={DUR - 2.5:.2f}:d=2.5[m]',
      # la musica scende sotto la voce e risale nelle pause e nel finale
      '[m][vk]sidechaincompress=threshold=0.03:ratio=6:attack=30:release=500[md]']
mix = ['[v]', '[md]']
for i, (_, t0, vol) in enumerate(sfx):
    ms = int(t0 * 1000)
    fc.append(f'[{i + 2}:a]aresample=48000,volume={vol},adelay={ms}|{ms}[s{i}]'); mix.append(f'[s{i}]')
fc.append(''.join(mix) + f'amix=inputs={len(mix)}:normalize=0:duration=first,'
          'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89,aresample=48000[a]')
os.makedirs(P('output'), exist_ok=True)
audio = P(f'montaggio_{V}', 'mix.wav')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ac', '2', audio], check=True)
out = P('output', f'Schiavonia_14dic_{V}.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P(f'montaggio_{V}', 'video_muto.mp4'), '-i', audio, '-map', '0:v', '-map', '1:a',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
print(out)
