"""Audio del «Report incontro sindacale AOUP 17/12» (voce Achille-1 su Higgsfield): voce per scena + musica abbassata
sotto la voce + pochi effetti, poi -14 LUFS.   python3 mixa.py 16x9 | 9x16   (dopo monta.py dello stesso formato)
Nel 16:9 l'avatar parla con le stesse tracce s0 e s8: partono allo stesso istante, quindi il labiale resta allineato."""
import json, os, subprocess, sys
QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
FMT = sys.argv[1] if len(sys.argv) > 1 else '16x9'
SU = P('..', 'strumenti', 'oggetti', 'suoni')
T = json.load(open(P('lavoro', f'tempi_{FMT}.json'))); SC, DUR, VOCI = T['scene'], T['durata'], T['voci']

ing, filtri, voci = ['-i', P('lavoro', f'muto_{FMT}.mp4')], [], []
for i, ((a, b), v) in enumerate(zip(SC, VOCI), 1):
    ing += ['-i', v]
    filtri.append(f'[{i}:a]aresample=48000,adelay={int(a * 1000)}:all=1[v{i}]'); voci.append(f'[v{i}]')
n = len(SC) + 1
ing += ['-stream_loop', '-1', '-i', f'{SU}/musica.mp3']; m = n; n += 1
# notifica su ogni nuovo punto, riser prima della chiusura, timbro sui contatti
effetti = [('notifica.mp3', a + 0.05, 0.35) for a, b in SC[1:-1]]
effetti += [('riser.mp3', max(0, SC[-1][0] - 1.8), 0.3), ('timbro.mp3', SC[-1][1] - 0.6, 0.45)]
fx = []
for j, (f, t, vol) in enumerate(effetti):
    ing += ['-i', f'{SU}/{f}']
    filtri.append(f'[{n}:a]aresample=48000,volume={vol},adelay={int(t * 1000)}:all=1[e{j}]'); fx.append(f'[e{j}]'); n += 1
filtri.append(f'{"".join(voci)}amix=inputs={len(voci)}:normalize=0,asplit=2[voce][chiave]')
filtri.append(f'[{m}:a]aresample=48000,atrim=0:{DUR},volume=0.24,afade=t=in:d=0.8,afade=t=out:st={DUR - 2.5}:d=2.5[mus]')
filtri.append('[mus][chiave]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[musd]')
filtri.append(f'[voce][musd]{"".join(fx)}amix=inputs={2 + len(fx)}:normalize=0,atrim=0:{DUR},'
              'loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89[out]')
out = P('output', f'Report_AOUP_17dic_{FMT}.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ing, '-filter_complex', ';'.join(filtri), '-map', '0:v', '-map', '[out]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{DUR}', out], check=True)
print(out)
