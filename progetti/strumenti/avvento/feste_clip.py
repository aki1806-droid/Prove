"""Storie delle Feste: le scene 1-7 diventano clip di scena (clip2/Sxx.mp4) che os.py monta così come sono.
Ogni frame dura una parte uguale della scena. Se c'è clip_ai/<frame>.mp4 (Heygen 2 image_to_video a camera fissa) il frame
si muove, e sopra resta ferma la grafica originale nella testata (logo, etichetta, lucine) e nella fascia del testo, così le
scritte non si deformano; gli altri frame hanno un lento avvicinamento. Scena 8 (Achille) resta GRAFICA.
    python3 feste_clip.py <cartella>"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
D = os.path.abspath(sys.argv[1]); XF = 0.35
T = json.load(open(f'{D}/audio/tempi.json')); B = json.load(open(f'{D}/blocchi.json'))
# dove comincia il testo da tenere fermo (frazione dell'altezza); «su» = testo in alto: si tiene ferma la parte sopra
FASCIA = {'01/S01A': .60, '01/S04A': .66, '02/S02A': .62, '03/S01A': .76, '03/S03A': .64, '03/S05A': .68, '04/S01A': .78,
          '04/S05A': .58, '05/S01A': .74, '06/S01A': .60, '06/S03A': .66, '07/S05B': .73, '08/S01A': .76, '08/S07A': .50,
          '09/S01A': .66, '10/S01A': .72, '10/S07A': ('su', .36)}
NN = os.path.basename(D).split('-')[2]
os.makedirs(f'{D}/clip2', exist_ok=True); os.makedirs(f'{D}/overlay_clip', exist_ok=True); os.makedirs(f'{D}/_fermi', exist_ok=True)
open(f'{D}/clip2/fisso', 'w').close()


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)


def ff(*a):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *a], check=True)


def fermo(f):
    """PNG con la grafica originale opaca solo su testata e fascia del testo"""
    fr = Image.open(f'{D}/grafiche/{f}.jpg').convert('RGB').resize((1080, 1920)); al = np.zeros(1920)
    al[:175] = 1; al[175:215] = np.linspace(1, 0, 40)
    z = FASCIA.get(f'{NN}/{f}', .6)
    if isinstance(z, tuple):
        y1 = int(z[1] * 1920); al[:y1] = 1; al[y1:y1 + 45] = np.linspace(1, 0, 45)
    else:
        y0 = int(z * 1920); al[y0 - 45:y0] = np.linspace(0, 1, 45); al[y0:] = 1
    o = fr.convert('RGBA'); o.putalpha(Image.fromarray((np.repeat(al[:, None], 1080, 1) * 255).astype(np.uint8)))
    p = f'{D}/_fermi/{f}.png'; o.save(p); return p


for i, s in enumerate(B['scene'][:-1]):
    sid = f'S{i + 1:02d}'; L = T[i]['durata'] + XF + 0.1; fr = s['frame']; n = len(fr)
    lun = [L / n + (XF / 2 if n > 1 else 0)] * n
    ins, fil = [], []
    for j, f in enumerate(fr):
        c = f'{D}/clip_ai/{f}.mp4'; k = len(ins) // 2 if False else None
        idx = sum(1 for x in ins if x == '-i')
        if os.path.exists(c):
            ins += ['-i', c, '-loop', '1', '-i', fermo(f)]
            kk = lun[j] / dur(c)
            fil.append(f'[{idx}:v]setpts=PTS*{max(kk, 1.0):.4f},scale=1098:1920:flags=lanczos,crop=1080:1920,setsar=1,fps=30[c{j}];'
                       f'[c{j}][{idx + 1}:v]overlay=0:0,trim=0:{lun[j]:.3f},setpts=PTS-STARTPTS,format=yuv420p[p{j}]')
        else:
            ins += ['-loop', '1', '-framerate', '30', '-t', f'{lun[j]:.3f}', '-i', f'{D}/grafiche/{f}.jpg']
            fil.append(f"[{idx}:v]scale=1080:1920,setsar=1,zoompan=z='min(1.0+0.00025*on,1.04)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
                       f":d=1:s=1080x1920:fps=30,trim=0:{lun[j]:.3f},setpts=PTS-STARTPTS,format=yuv420p[p{j}]")
    acc = 'p0'; off = 0
    for j in range(1, n):
        off += lun[j - 1] - XF; fil.append(f'[{acc}][p{j}]xfade=transition=fade:duration={XF}:offset={off:.3f}[x{j}]'); acc = f'x{j}'
    fil.append(f'[{acc}]format=yuv420p[v]')
    ff(*ins, '-filter_complex', ';'.join(fil), '-map', '[v]', '-an', '-t', f'{L:.3f}', '-c:v', 'libx264', '-crf', '16', f'{D}/clip2/{sid}.mp4')
    s['tipo'] = 'CLIP'
    vuoto = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    for f in fr:
        vuoto.save(f'{D}/overlay_clip/{f}.png')
B['scene'][-1]['tipo'] = 'GRAFICA'
json.dump(B, open(f'{D}/blocchi.json', 'w'), ensure_ascii=False, indent=1)
json.dump([['campanellino', 'S01', 0.3, 0.35], ['campanellino', 'S08', 0.2, 0.3]], open(f'{D}/suoni/eventi.json', 'w'))
print(os.path.basename(D), 'clip', sum(os.path.exists(f'{D}/clip_ai/{f}.mp4') for s in B['scene'] for f in s['frame']))
