"""«La lanterna di Jack», puntate giornaliere: dalle clip animate (clip_ai/, Heygen 2 image_to_video) alle clip di scena
che os.py monta (clip2/Sxx.mp4 alla durata esatta della scena), più gli overlay e gli effetti sonori.
  scena 1  porticina che si apre (clip S01, da S01A a S01B)        scena 3  lanterna che si accende (S03A)
  scena 2  il personaggio (S02A): logo e didascalia rimessi fissi   scena 4  lista dei nomi (S04A) poi palazzo (S04B)
    python3 clip_puntata.py <cartella puntata>"""
import json, os, subprocess, sys
import numpy as np
from PIL import Image
D = os.path.abspath(sys.argv[1]); XF = 0.35
T = json.load(open(f'{D}/audio/tempi.json')); B = json.load(open(f'{D}/blocchi.json'))
os.makedirs(f'{D}/clip2', exist_ok=True); os.makedirs(f'{D}/overlay_clip', exist_ok=True)
open(f'{D}/clip2/fisso', 'w').close()
COVER = 'scale=1098:1920:flags=lanczos,crop=1080:1920,setsar=1,fps=30'


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)


def ff(*a):
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *a], check=True)


def stira(src, L):
    """porta la clip a L secondi (rallentandola o accelerandola) e a 1080x1920"""
    k = L / dur(src)
    return f'setpts=PTS*{k:.4f},{COVER},trim=0:{L:.3f},setpts=PTS-STARTPTS'


for i in range(4):
    sid = f'S{i + 1:02d}'; d = T[i]['durata'] + XF; L = d + 0.1
    out = f'{D}/clip2/{sid}.mp4'
    if i < 3 or not os.path.exists(f'{D}/clip_ai/S04B.mp4'):
        src = f'{D}/clip_ai/' + ('S01' if i == 0 else f'{sid}A') + '.mp4'
        ff('-i', src, '-vf', stira(src, L) + ',format=yuv420p', '-an', '-c:v', 'libx264', '-crf', '16', out)
    else:   # lista dei nomi, poi il palazzo con «DOMANI»: metà e metà, dissolvenza
        a, b = f'{D}/clip_ai/S04A.mp4', f'{D}/clip_ai/S04B.mp4'; la = L / 2 + XF / 2; lb = L - la + XF
        ff('-i', a, '-i', b, '-filter_complex', f'[0:v]{stira(a, la)}[a];[1:v]{stira(b, lb)}[b];'
           f'[a][b]xfade=transition=fade:duration={XF}:offset={la - XF:.3f},format=yuv420p[v]', '-map', '[v]', '-an',
           '-c:v', 'libx264', '-crf', '16', out)
    B['scene'][i]['tipo'] = 'CLIP'
B['scene'][4]['tipo'] = 'GRAFICA'
json.dump(B, open(f'{D}/blocchi.json', 'w'), ensure_ascii=False, indent=1)

# overlay: trasparenti, salvo S02A dove logo, etichetta, lucine, didascalia e frase restano fissi sopra la clip
vuoto = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
for s in B['scene'][:4]:
    for f in s['frame']:
        vuoto.save(f'{D}/overlay_clip/{f}.png')
fr = Image.open(f'{D}/grafiche/S02A.jpg').convert('RGB'); a = np.array(fr).astype(int)
bianco = ((a[:, 150:930] > 228).all(2)).sum(1)
ycap = next((y for y in range(700, 1750) if bianco[y] > 180), 1450)
al = np.zeros(1920)
al[:175] = 1; al[175:215] = np.linspace(1, 0, 40)
y0 = ycap - 70; al[y0:y0 + 45] = np.linspace(0, 1, 45); al[y0 + 45:] = 1
m = (np.repeat(al[:, None], 1080, 1) * 255).astype(np.uint8)
o = fr.convert('RGBA'); o.putalpha(Image.fromarray(m)); o.save(f'{D}/overlay_clip/S02A.png')

# effetti: porticina e campanellino sulla finestra che si apre, soffio sulla lanterna, clic e campanellino sul palazzo
d1 = T[0]['durata']; d4 = T[3]['durata'] + XF
ev = [['porticina', 'S01', round(d1 * 0.45, 2), 0.7], ['campanellino', 'S01', round(d1 * 0.7, 2), 0.5],
      ['fiamma', 'S03', 0.25, 0.6], ['clic', 'S04', round(d4 / 2, 2), 0.6], ['campanellino', 'S04', round(d4 / 2 + 0.15, 2), 0.35],
      ['campanellino', 'S05', 0.2, 0.3]]
json.dump(ev, open(f'{D}/suoni/eventi.json', 'w'))
for f in ('S01A', 'S02A', 'S03A', 'S04A'):
    B['scene']  # (le scene CLIP non usano tagli)
print(os.path.basename(D), 'ycap', ycap, [round(t['durata'], 2) for t in T])
