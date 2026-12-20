"""Audio di «2026. Un anno insieme»: voce Luca per paragrafo + tre musiche del catalogo HeyGen in dissolvenza
(calma -> crescita -> finale), abbassate sotto la voce e libere nelle pause e tra i capitoli; poi -14 LUFS.
    python3 mixa.py   (dopo monta.py)   ->  output/Anno_insieme_2026.mp4"""
import json, os, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
T = json.load(open(P('lavoro', 'tempi.json'))); SC, DUR, VOCI = T['scene'], T['durata'], T['voci']

X = 6.0                                   # dissolvenza tra le musiche
A2 = 138.0                                # la crescita entra con la primavera piena
A3 = DUR - 89.0                           # il finale termina con il video
A2b = A2 + 180.0 - X                     # m2 dura 180 s: poi riprende la calma (m1b) fino al finale
M = [('m1.wav', 0.0, A2 + X, 0.30), ('m2.wav', A2, A2b + X, 0.30), ('m1b.wav', A2b, A3 + X, 0.30), ('m3.wav', A3, DUR, 0.36)]
for f, a, b, vol in M:
    lung = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', P('musica', f)]))
    assert b - a <= lung + 0.01, f'{f}: servono {b - a:.1f} s, ne ha {lung:.1f}'

ing, filtri, voci = ['-i', P('lavoro', 'muto.mp4')], [], []
n = 1
for (a, b), v in zip(SC, VOCI):
    ing += ['-i', v]
    filtri.append(f'[{n}:a]aresample=48000,adelay={int(a * 1000)}:all=1[v{n}]'); voci.append(f'[v{n}]'); n += 1
mus = []
for j, (f, a, b, vol) in enumerate(M):
    ing += ['-i', P('musica', f)]; L = b - a
    fin = 3.5 if j == len(M) - 1 else X
    fi = 3.0 if j == 0 else X
    filtri.append(f'[{n}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{L:.3f},asetpts=PTS-STARTPTS,volume={vol},'
                  f'afade=t=in:d={fi},afade=t=out:st={L - fin:.3f}:d={fin},adelay={int(a * 1000)}:all=1[m{j}]'); mus.append(f'[m{j}]'); n += 1
filtri.append(f'{"".join(voci)}amix=inputs={len(voci)}:normalize=0,aformat=channel_layouts=stereo,asplit=2[voce][chiave]')
filtri.append(f'{"".join(mus)}amix=inputs={len(mus)}:normalize=0,atrim=0:{DUR:.3f}[mus]')
filtri.append('[mus][chiave]sidechaincompress=threshold=0.025:ratio=7:attack=30:release=600[musd]')
filtri.append(f'[voce][musd]amix=inputs=2:normalize=0,atrim=0:{DUR:.3f},loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89[out]')
os.makedirs(P('output'), exist_ok=True); out = P('output', 'Anno_insieme_2026.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ing, '-filter_complex', ';'.join(filtri), '-map', '0:v', '-map', '[out]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{DUR:.3f}', out], check=True)
print(out)
