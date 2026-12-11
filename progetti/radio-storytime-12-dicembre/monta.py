"""Video promo radio StoryTime, 9:16 1080×1920: clip Higgsfield + grafica PIL + voce ElevenLabs + musica.
    python3 monta.py [anteprima] [oggi]  ->  output/Promo_radio_StoryTime[_oggi].mp4"""
import json, math, subprocess, sys
import numpy as np
from grafica import *
W, H, FPS = 1080, 1920, 30
ANTE = 'anteprima' in sys.argv
OGGI = 'oggi' in sys.argv   # variante «oggi sono in radio» per sabato mattina
SUF = '_oggi' if OGGI else ''
VOCE = P('voce', 'oggi-grezzo.mp3' if OGGI else 'voce-grezzo.mp3')
INTRO, CODA = 0.3, 2.6
dur = lambda p: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
PAROLE = json.load(open(P('voce', 'parole_oggi.json' if OGGI else 'parole.json')))
def T(parola, dopo=0.0):
    return INTRO + next(w['start'] for w in PAROLE if w['text'].strip('.,:!?«»').lower() == parola.lower() and w['start'] >= dopo)
DUR = INTRO + dur(VOCE) + CODA
TAG = [w for w in PAROLE if w['text'].startswith('[')]
CAMBI = [INTRO + w['start'] for w in PAROLE if w['text'] in ('[warmly]', '[thoughtfully]', '[clearly]')]
SC = [0] + CAMBI + [DUR]          # 5 scene
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
k = lambda t, t0, d=0.35: ease((t - t0) / d)
def pop(t, t0, d=0.3):
    x = (t - t0) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return ease(x / 0.6) * 1.12 if x < 0.6 else 1.12 - 0.12 * ease((x - 0.6) / 0.4)
def incolla(L, im, cx, cy, s=1.0):
    if s <= 0.01: return
    w, h = max(2, int(im.width * s)), max(2, int(im.height * s))
    L.alpha_composite(im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im, (int(cx - w / 2), int(cy - h / 2)))

# sottotitoli dalle parole
PS, salta = [], False
for w in PAROLE:
    x = dict(w); x['text'] = {'dodici': '12', 'dieci': '10'}.get(x['text'], x['text'])
    if x['text'] == 'canale' and x['start'] > 20: x['text'] = 'canaleitalia.it/radio,'; salta = True; PS.append(x); continue
    if salta:
        PS[-1]['end'] = x['end']; salta = not x['text'].endswith(','); continue
    PS.append(x)
SUB, r, t0 = [], [], None
for w in PS:
    if w['text'].startswith('['): continue
    if not r: t0 = w['start']
    r.append(w['text'])
    if len(' '.join(r)) > 24 or w['text'][-1] in '.,:!?':
        SUB.append((INTRO + t0, INTRO + w['end'] + 0.15, ' '.join(r))); r = []
if r: SUB.append((INTRO + t0, DUR, ' '.join(r)))
def sottotitolo(L, t):
    for a, b, s in SUB:
        if a <= t < b:
            im = scritta(s, F('m9', 50), BIANCO, stroke=7); L.alpha_composite(im, (int(W / 2 - im.width / 2), 1630)); return

def gradiente(c1, c2):
    a = np.linspace(0, 1, H)[:, None, None]
    return Image.fromarray((np.array(c1)[None, None] * (1 - a) + np.array(c2)[None, None] * a).repeat(W, 1).astype(np.uint8), 'RGB')
G = gradiente((30, 40, 72), (8, 10, 20))

class Clip:
    def __init__(self, src, durata):
        k_ = max(1.0, min(durata / dur(src), 1.7))
        vf = f'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setpts={k_}*PTS,fps={FPS},tpad=stop_mode=clone:stop_duration={durata}'
        self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', src, '-vf', vf, '-t', f'{durata + 0.5}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                  stdout=subprocess.PIPE); self.last = None
    def frame(self):
        b = self.p.stdout.read(W * H * 3)
        if len(b) == W * H * 3: self.last = Image.frombuffer('RGB', (W, H), b).copy()
        return self.last.copy() if self.last else Image.new('RGB', (W, H))
    def chiudi(self): self.p.stdout.close(); self.p.wait()

VELO = Image.new('RGBA', (W, H), (0, 0, 0, 0))
_v = np.zeros((H, W, 4), np.uint8); _v[..., 3] = (np.clip((np.arange(H) - 1250) / 500, 0, 1) * 170).astype(np.uint8)[:, None]
VELO = Image.fromarray(_v, 'RGBA')
LIB = [ombra(copertina(j, 440, 320), r=14) for j in range(3)]
ONAIR = on_air(40)
PASSI = [('1', 'Vai su', 'canaleitalia.it/radio', 'canale'), ('2', 'Clicca su', '«Ascolta Radio StoryTime»', 'ascolta'),
         ('3', 'Scegli la regione', 'Lombardia', 'regione'), ('4', 'Premi', 'Play', 'play')]
def passo(n, a, b):
    im = Image.new('RGBA', (900, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 899, 149), 28, fill=(255, 255, 255, 245))
    d.ellipse((24, 25, 124, 125), fill=ROSSO + (255,)); d.text((74, 75), n, font=F('m9', 56), fill=BIANCO, anchor='mm')
    d.text((156, 48), a, font=F('im', 32), fill=(90, 96, 110), anchor='lm'); d.text((156, 100), b, font=F('m9', 46 if len(b) < 24 else 40), fill=NOTTE, anchor='lm')
    return im
PASSI_IM = [passo(n, a, b) for n, a, b, _ in PASSI]

def main():
    out = P('lavoro', f'video_muto{SUF}.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast' if ANTE else 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    cA, cB = Clip(P('clip', 'C_mattina.mp4' if OGGI else 'A_studio.mp4'), SC[1] - SC[0]), Clip(P('clip', 'D_ascolto.mp4' if OGGI else 'B_dialogo.mp4'), SC[3] - SC[2])
    tSab, tRad = T('sabato'), T('radio!'.strip('!'), 2.5)
    tLib = [T('Volo'), T('Mappe'), T('Eredità')]; tCom = T("l'importanza"); tPar = T('parole')
    tOre = T('dieci'); tPassi = [T('canale', 20), T('Ascolta', 20), T('regione', 20), T('play', 20)]
    for i in range(int(DUR * FPS)):
        t = i / FPS; sc = max(j for j in range(5) if SC[j] <= t)
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if sc == 0:
            fondo = cA.frame(); L.alpha_composite(VELO)
            incolla(L, etichetta('OGGI · SABATO 12/12' if OGGI else 'SABATO 12 DICEMBRE', 70, rot=-3), W / 2, 1180, pop(t, tSab))
            incolla(L, etichetta('IN RADIO', 110, fg=BIANCO, bg=ROSSO, rot=2, padx=44), W / 2, 1380, pop(t, tRad))
        elif sc == 1:
            fondo = G.copy()
            incolla(L, etichetta('RADIO CANALE ITALIA', 56, rot=-2), W / 2, 330, pop(t, SC[1] + 0.2))
            incolla(L, etichetta('STORYTIME', 80, fg=BIANCO, bg=ROSSO, rot=2), W / 2, 470, pop(t, SC[1] + 1.6))
            incolla(L, scritta('i miei libri', F('m9', 64), CREMA), W / 2, 640, k(t, T('libri:'.strip(':')) - 0.1))
            for j, (im, tt) in enumerate(zip(LIB, tLib)):
                incolla(L, im, W / 2 + (j - 1) * 340, 1000 + (40 if j == 1 else 0) + 8 * math.sin(t * 2 + j), pop(t, tt - 0.1, 0.4) * 0.92)
        elif sc == 2:
            fondo = cB.frame(); L.alpha_composite(VELO)
            incolla(L, etichetta("L'IMPORTANZA DELLA", 56, rot=-2), W / 2, 1200, pop(t, tCom))
            incolla(L, etichetta('COMUNICAZIONE', 92, fg=BIANCO, bg=ROSSO, rot=2), W / 2, 1340, pop(t, tCom + 0.5))
            incolla(L, etichetta('le parole giuste', 46, fg=NOTTE, bg=CREMA, rot=-1), W / 2, 1480, pop(t, tPar))
        elif sc == 3:
            fondo = G.copy()
            incolla(L, etichetta('OGGI, SABATO 12/12' if OGGI else 'SABATO 12/12', 52, rot=-2), W / 2, 300, pop(t, SC[3] + 0.1))
            incolla(L, etichetta('DALLE 10 ALLE 24', 76, fg=BIANCO, bg=ROSSO, rot=2), W / 2, 430, pop(t, tOre))
            for j, (im, tt) in enumerate(zip(PASSI_IM, tPassi)):
                incolla(L, ombra(im, r=10), W / 2, 680 + j * 200, pop(t, tt - 0.15))
        else:
            fondo = G.copy()
            incolla(L, onde(860, 300, fase=t * 5), W / 2, 640, k(t, SC[4]))
            incolla(L, scritta('Accendi la radio' if OGGI else 'Ti aspetto', F('m9', 96 if OGGI else 110), BIANCO), W / 2, 930, pop(t, SC[4] + 0.1))
            incolla(L, scritta('ti aspetto!' if OGGI else 'in ascolto', F('m9', 110), AMBRA), W / 2, 1060, pop(t, SC[4] + 0.5))
            incolla(L, scritta('Achille Pagliaro', F('m9', 60), CREMA), W / 2, 1260, k(t, SC[4] + 1.0, 0.5))
            incolla(L, scritta(('StoryTime · Radio Canale Italia · oggi, 10–24' if OGGI else 'StoryTime · Radio Canale Italia · sabato 12/12, 10–24'), F('im', 34), (200, 205, 220)), W / 2, 1340, k(t, SC[4] + 1.3, 0.5))
        L.alpha_composite(ONAIR, (50, 60))
        sottotitolo(L, t)
        fr = fondo.convert('RGBA'); fr.alpha_composite(L)
        f_ = min(1, t / 0.3, (DUR - t) / 0.6)
        if f_ < 1: fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr, max(f_, 0))
        enc.stdin.write(fr.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); cA.chiudi(); cB.chiudi()
    # audio: voce + musica sotto (ducking) e -14 LUFS
    fin = P('output', f'Promo_radio_StoryTime{SUF}.mp4')
    fc = (f'[1:a]aresample=48000,adelay={int(INTRO * 1000)}:all=1,apad,asplit=2[v][k];'
          f'[2:a]aresample=48000,atrim=0:{DUR},volume=0.30,afade=t=in:d=0.8,afade=t=out:st={DUR - 2.2}:d=2.2[m];'
          '[m][k]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md];'
          f'[v][md]amix=inputs=2:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-i', VOCE, '-stream_loop', '-1', '-i',
                    P('..', 'strumenti', 'oggetti', 'suoni', 'musica.mp3'), '-filter_complex', fc, '-map', '0:v', '-map', '[out]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{DUR}', fin], check=True)
    print('ok', fin, round(DUR, 1))
if __name__ == '__main__': main()
