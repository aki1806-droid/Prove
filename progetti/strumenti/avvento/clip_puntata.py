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


def statica(img, L):
    """niente clip: la grafica ferma con un lento avvicinamento"""
    return ['-loop', '1', '-framerate', '30', '-t', f'{L:.3f}', '-i', img], (f"[0:v]scale=1080:1920,setsar=1,zoompan=z='min(1.0+0.00025*on,1.04)':"
            f"x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,trim=0:{L:.3f},setpts=PTS-STARTPTS")


def pezzo(f, L):
    c = f'{D}/clip_ai/{f}.mp4'
    if os.path.exists(c):
        return ['-i', c], f'[0:v]{stira(c, L)}'
    return statica(f'{D}/grafiche/{f}.jpg', L)


for i in range(4):
    sid = f'S{i + 1:02d}'; d = T[i]['durata'] + XF; L = d + 0.1
    out = f'{D}/clip2/{sid}.mp4'; fr = B['scene'][i]['frame']
    tr = f'{D}/clip_ai/{sid}.mp4'          # clip di passaggio da A a B (la porticina, la fiammella da un nome all'altro)
    if os.path.exists(tr) or len(fr) == 1:
        ins, fl = (['-i', tr], f'[0:v]{stira(tr, L)}') if os.path.exists(tr) else pezzo(fr[0], L)
        ff(*ins, '-filter_complex', fl + ',format=yuv420p[v]', '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '16', out)
    else:   # due frame: metà e metà, dissolvenza
        la = L / 2 + XF / 2; lb = L - la + XF
        ia, fa = pezzo(fr[0], la); ib, fb = pezzo(fr[1], lb)
        fb = fb.replace('[0:v]', '[1:v]')
        ff(*ia, *ib, '-filter_complex', f'{fa}[a];{fb}[b];[a][b]xfade=transition=fade:duration={XF}:offset={la - XF:.3f},format=yuv420p[v]',
           '-map', '[v]', '-an', '-c:v', 'libx264', '-crf', '16', out)
    B['scene'][i]['tipo'] = 'CLIP'
B['scene'][4]['tipo'] = 'GRAFICA'
json.dump(B, open(f'{D}/blocchi.json', 'w'), ensure_ascii=False, indent=1)

# overlay: trasparenti, salvo S02A dove logo, etichetta, lucine, didascalia e frase restano fissi sopra la clip
vuoto = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
for s in B['scene'][:4]:
    for f in s['frame']:
        vuoto.save(f'{D}/overlay_clip/{f}.png')
fr = Image.open(f'{D}/grafiche/' + B['scene'][1]['frame'][0] + '.jpg').convert('RGB'); a = np.array(fr).astype(int)
bianco = ((a[:, 150:930] > 228).all(2)).sum(1)
ycap = next((y for y in range(700, 1750) if bianco[y] > 180), 1920 + 70)   # senza didascalia: solo la testata resta fissa
al = np.zeros(1920)
al[:175] = 1; al[175:215] = np.linspace(1, 0, 40)
y0 = ycap - 70
if y0 < 1900: al[y0:y0 + 45] = np.linspace(0, 1, 45); al[y0 + 45:] = 1
m = (np.repeat(al[:, None], 1080, 1) * 255).astype(np.uint8)
o = fr.convert('RGBA'); o.putalpha(Image.fromarray(m)); o.save(f'{D}/overlay_clip/' + B['scene'][1]['frame'][0] + '.png')

# effetti: porticina e campanellino sulla finestra che si apre, soffio sulla lanterna, clic e campanellino sul palazzo
d1 = T[0]['durata']; d4 = T[3]['durata'] + XF
ev = [['porticina', 'S01', round(d1 * 0.45, 2), 0.7], ['campanellino', 'S01', round(d1 * 0.7, 2), 0.5],
      ['fiamma', 'S03', 0.25, 0.6], ['clic', 'S04', round(d4 / 2, 2), 0.6], ['campanellino', 'S04', round(d4 / 2 + 0.15, 2), 0.35],
      ['campanellino', 'S05', 0.2, 0.3]]
json.dump(ev, open(f'{D}/suoni/eventi.json', 'w'))
for f in ('S01A', 'S02A', 'S03A', 'S04A'):
    B['scene']  # (le scene CLIP non usano tagli)
print(os.path.basename(D), 'ycap', ycap, [round(t['durata'], 2) for t in T])
