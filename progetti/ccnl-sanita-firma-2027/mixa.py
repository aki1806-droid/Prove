"""Audio di «CCNL Sanità 2025-2027: la firma definitiva» (provinciale, voce Luca su Higgsfield): voce per scena + musica (abbassata sotto la voce) + effetti, poi -14 LUFS.
    python3 mixa.py  ->  output/CCNL_Sanita_firma_provinciale.mp4   (dopo monta.py)"""
import json, os, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
SU = P('..', 'strumenti', 'oggetti', 'suoni')
T = json.load(open(P('lavoro', 'tempi.json'))); SC, DUR = T['scene'], T['durata']

ing, filtri, voci = ['-i', P('lavoro', 'video_muto.mp4')], [], []
for i, (a, b) in enumerate(SC, 1):
    ing += ['-i', P('voce', f's{i}.wav')]
    filtri.append(f'[{i}:a]aresample=48000,adelay={int(a * 1000)}:all=1[v{i}]'); voci.append(f'[v{i}]')
n = len(SC) + 1
ing += ['-stream_loop', '-1', '-i', f'{SU}/musica.mp3']; m = n; n += 1
# un colpo sui cambi di «strada» e sugli avvisi, la notifica sui pagamenti
effetti = [('timbro.mp3', SC[0][0] + (SC[0][1] - SC[0][0]) * 0.62, 0.5),   # firma definitiva
           ('notifica.mp3', SC[1][0] + 0.9, 0.45), ('notifica.mp3', SC[1][1] - 0.4, 0.45),
           ('notifica.mp3', SC[2][0] + 0.8, 0.5),   # arretrati
           ('riser.mp3', max(0, SC[4][0] - 2.0), 0.35), ('timbro.mp3', SC[4][0] + 0.1, 0.5),   # non è un caso
           ('timbro.mp3', SC[6][0] + (SC[6][1] - SC[6][0]) * 0.35, 0.5)]   # 30 anni
fx = []
for j, (f, t, vol) in enumerate(effetti):
    ing += ['-i', f'{SU}/{f}']
    filtri.append(f'[{n}:a]aresample=48000,volume={vol},adelay={int(t * 1000)}:all=1[e{j}]'); fx.append(f'[e{j}]'); n += 1
filtri.append(f'{"".join(voci)}amix=inputs={len(voci)}:normalize=0,asplit=2[voce][chiave]')
filtri.append(f'[{m}:a]aresample=48000,atrim=0:{DUR},volume=0.28,afade=t=in:d=0.8,afade=t=out:st={DUR - 2.5}:d=2.5[mus]')
filtri.append('[mus][chiave]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[musd]')
filtri.append(f'[voce][musd]{"".join(fx)}amix=inputs={2 + len(fx)}:normalize=0,atrim=0:{DUR},'
              'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89[out]')
out = P('output', 'CCNL_Sanita_firma_provinciale.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ing, '-filter_complex', ';'.join(filtri), '-map', '0:v', '-map', '[out]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{DUR}', out], check=True)
print(out)
