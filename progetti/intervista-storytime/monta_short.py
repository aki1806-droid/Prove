"""Short verticali 9:16 dall'intervista: voce vera di Achille, sottotitoli parola per parola, onda della voce, clip Higgsfield.
    python3 monta_short.py NOME [anteprima]   (NOME: esserci, mappe, eredita, parola, consiglio, trailer)  ->  output/Short_NOME.mp4"""
import json, math, os, subprocess, sys
import numpy as np
from grafica import *
W, H, FPS = 1080, 1920, 30
NOME = sys.argv[1]; ANTE = 'anteprima' in sys.argv
PIANO = json.load(open(P('lavoro', 'piano.json')))[NOME]
PAR = [w for s in json.load(open(P('lavoro', 'trascrizione.json'))) for w in s['words']]
INTRO, PAUSA, CODA, PAD = 0.6, 0.35, 3.8, 0.12
os.makedirs(P('output'), exist_ok=True)
dur = lambda p: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

# ---------- tagli: tempi nel video e parole ----------
PEZZI, t = [], INTRO
for p in PIANO['pezzi']:
    a = max(p['s'] - PAD, PAR[p['a'] - 1]['e'] if p['a'] else 0); b = min(p['e'] + PAD, PAR[p['b'] + 1]['s'] if p['b'] + 1 < len(PAR) else p['e'] + PAD)
    PEZZI.append((a, b, t)); t += (b - a) + PAUSA
VOCE_FINE = t - PAUSA; DUR = VOCE_FINE + CODA
TOK = []
for (a, b, t0), p in zip(PEZZI, PIANO['pezzi']):
    for w in PAR[p['a']:p['b'] + 1]:
        x = w['w'].strip()
        if x.startswith("'") and TOK: TOK[-1][0] += x; TOK[-1][2] = t0 + w['e'] - a; continue
        TOK.append([x, t0 + w['s'] - a, t0 + w['e'] - a])
    TOK[-1].append('fine')                       # fine pezzo: il sottotitolo va a capo
# correzioni degli errori di trascrizione
for i, tk in enumerate(TOK):
    s = tk[0]; l = s.lower().strip('.,?!')
    if l == 'voti': tk[0] = s.replace('voti', 'vuoti')
    elif l == 'estare': tk[0] = 'stare'; TOK[i - 1][0] = 'a'
    elif l == 'diflesso': tk[0] = 'riflesso'
    elif l in ('silenziosi', 'silenziose') and TOK[i - 1][0].lower() == 'mappe': tk[0] = 'Silenziose'; TOK[i - 1][0] = 'Mappe'
    elif l == "l'ottanta": tk[0] = "l'80%"
    elif l == 'infermiera': tk[0] = s.replace('infermiera', 'infermiere')
    elif l == 'invisibili' and TOK[i - 1][0].lower() == 'eredità': tk[0] = 'Invisibili'; TOK[i - 1][0] = 'Eredità'
# righe di sottotitolo (max ~20 caratteri, si va a capo alla punteggiatura e a fine pezzo)
RIGHE, r = [], []
for tk in TOK:
    r.append(tk)
    if len(' '.join(x[0] for x in r)) >= 17 or tk[0][-1] in '.,?!' or len(tk) > 3:
        RIGHE.append(r); r = []
if r: RIGHE.append(r)
FS = F('m9', 78); ASC, DISC = FS.getmetrics()
def parola_img(testo, col, st=8):
    w = int(ImageDraw.Draw(Image.new('RGBA', (1, 1))).textlength(testo, font=FS)) + 2 * st + 4
    im = Image.new('RGBA', (w, ASC + DISC + 2 * st), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((st + 2, st + ASC), testo, font=FS, fill=col, anchor='ls', stroke_width=st, stroke_fill=NERO); return im
def riga_img(r, t):
    """Riga di sottotitolo: la parola detta ora in ambra, le altre in bianco, tutte sulla stessa linea di base."""
    ora = max([j for j, x in enumerate(r) if x[1] <= t], default=-1)
    parti = [parola_img(x[0], AMBRA if j == ora else BIANCO) for j, x in enumerate(r)]
    sp = 2; w = sum(p.width for p in parti) - sp * (len(parti) - 1); im = Image.new('RGBA', (w, parti[0].height), (0, 0, 0, 0)); x = 0
    for p in parti: im.alpha_composite(p, (x, 0)); x += p.width - sp
    return im

# ---------- audio: voce montata, onda ----------
def audio():
    voce = P('lavoro', f'voce_{NOME}.wav')
    ins = []; fc = []
    for i, (a, b, t0) in enumerate(PEZZI):
        fc.append(f'[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b - a - 0.04}:d=0.04,adelay={int(t0 * 1000)}:all=1[p{i}]')
    fc.append(''.join(f'[p{i}]' for i in range(len(PEZZI))) + f'amix=inputs={len(PEZZI)}:normalize=0,highpass=f=80,acompressor=threshold=0.1:ratio=2.5:attack=10:release=200,apad,atrim=0:{DUR}[v]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('audio', 'intervista.mp3'), '-filter_complex', ';'.join(fc), '-map', '[v]', '-ac', '1', '-ar', '48000', voce], check=True)
    return voce
VOCE = audio()
pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', VOCE, '-f', 's16le', '-ac', '1', '-ar', '48000', '-'], capture_output=True).stdout, np.int16) / 32768
spf = 48000 // FPS
ENV = np.array([np.sqrt(np.mean(pcm[i * spf:(i + 1) * spf] ** 2)) if (i + 1) * spf <= len(pcm) else 0 for i in range(int(DUR * FPS) + 2)])
ENV = np.clip(ENV / (np.percentile(ENV[ENV > 0.003], 95) + 1e-6), 0, 1.15)
def onda(i, w=820, h=170, n=33):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j in range(n):
        k = abs(j - n // 2); v = ENV[max(0, i - k)] * (1 - k / (n * 0.75)) * (0.75 + 0.25 * math.sin(j * 1.7 + i * 0.3))
        a = max(4, v * h / 2); x = 8 + j * (w - 16) / (n - 1)
        d.rounded_rectangle((x - 7, h / 2 - a, x + 7, h / 2 + a), 7, fill=AMBRA + (235,))
    return im

# ---------- sfondi: clip Higgsfield (andata e ritorno) o immagine con zoom lento ----------
class Sorgente:
    def __init__(self, nome, durata):
        clip = P('clip', nome + '.mp4'); self.last = None; self.img = None
        if os.path.exists(clip):
            k_ = max(1.0, min(durata / (2 * dur(clip)), 1.35))
            vf = (f'[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps={FPS},split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1,'
                  f'setpts={k_}*PTS,fps={FPS},tpad=stop_mode=clone:stop_duration={durata}')
            self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', clip, '-filter_complex', vf, '-t', f'{durata + 0.5}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        else:
            im = Image.open(P('img', nome + '.png')).convert('RGB'); s = max(W / im.width, H / im.height) * 1.12
            self.img = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); self.p = None; self.n = 0; self.durata = durata
    def frame(self):
        if self.p:
            b = self.p.stdout.read(W * H * 3)
            if len(b) == W * H * 3: self.last = Image.frombuffer('RGB', (W, H), b).copy()
            return self.last.copy() if self.last else Image.new('RGB', (W, H))
        z = 1 + 0.11 * min(1, self.n / (self.durata * FPS)); self.n += 1
        w, h = W * 1.12 / z, H * 1.12 / z; cx, cy = self.img.width / 2, self.img.height / 2
        return self.img.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((W, H), Image.BILINEAR)
    def chiudi(self):
        if self.p: self.p.stdout.close(); self.p.wait()
SF = PIANO['sfondi']; XF = 0.5
CONF = ([0] + [t0 - 0.1 for _, _, t0 in PEZZI[1:]] if len(SF) == len(PEZZI) else [VOCE_FINE * j / len(SF) for j in range(len(SF))]) + [DUR]

_v = np.zeros((H, W, 4), np.uint8)
_v[..., 3] = np.maximum(np.clip((np.arange(H) - 820) / 520, 0, 1) * 215, np.clip((420 - np.arange(H)) / 420, 0, 1) * 150).astype(np.uint8)[:, None]
VELO = Image.fromarray(_v, 'RGBA')
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def pop(t, t0, d=0.35):
    x = (t - t0) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return ease(x / 0.6) * 1.1 if x < 0.6 else 1.1 - 0.1 * ease((x - 0.6) / 0.4)
def incolla(L, im, cx, cy, s=1.0, a=1.0):
    if s <= 0.01 or a <= 0.01: return
    w, h = max(2, int(im.width * s)), max(2, int(im.height * s))
    im = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    L.alpha_composite(im, (int(cx - w / 2), int(cy - h / 2)))

TESTATA = etichetta("RADIO STORYTIME · L'INTERVISTA", 34, fg=BIANCO, bg=ROSSO)
T1, T2 = PIANO['titolo']
TIT = etichetta(T1, 84 if len(T1) < 14 else 70, rot=-2); SOTT = scritta(T2, F('m8', 46), BIANCO, stroke=6)
NOMEIM = scritta('Achille Pagliaro · scrittore', F('m8', 40), CREMA, stroke=5)
LIBRO = ombra(copertina(PIANO['libro'], 560), r=16) if 'libro' in PIANO else None
LIBRI3 = [ombra(copertina(j, 380, 270), r=12) for j in range(3)]

def main():
    out = P('lavoro', f'muto_{NOME}.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast' if ANTE else 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    aperte = {}
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        att = [j for j in range(len(SF)) if CONF[j] - (XF if j else 0) <= t < CONF[j + 1]]
        for j in att:
            if j not in aperte: aperte[j] = Sorgente(SF[j], CONF[j + 1] - CONF[j] + XF + 0.2)
        for j in [j for j in aperte if j not in att]: aperte.pop(j).chiudi()
        fondo = aperte[att[0]].frame()
        if len(att) > 1: fondo = Image.blend(fondo, aperte[att[1]].frame(), ease((t - (CONF[att[1]] - XF)) / XF))
        fondo = fondo.convert('RGBA'); fondo.alpha_composite(VELO)
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        fin = t >= VOCE_FINE + 0.2
        if not fin:
            L.alpha_composite(TESTATA, (int(W / 2 - TESTATA.width / 2), 120))
            # titolo grande all'inizio, poi piccolo in alto
            big = 1 - ease((t - 3.2) / 0.5)
            if big > 0: incolla(L, TIT, W / 2, 620, pop(t, 0.15) * (0.6 + 0.4 * big), big); incolla(L, SOTT, W / 2, 760, 1, min(1, ease((t - 0.6) / 0.4)) * big)
            if big < 1: incolla(L, TIT, W / 2, 285, 0.62, 1 - big)
            # sottotitolo
            pr = [r for r in RIGHE if r[0][1] - 0.05 <= t]
            rc = pr[-1] if pr and t < pr[-1][-1][2] + 0.6 else None
            if rc:
                im = riga_img(rc, t); s = min(1, (W - 80) / im.width)
                incolla(L, im, W / 2, 1210, s * (0.94 + 0.06 * ease((t - rc[0][1]) / 0.15)))
            incolla(L, onda(i), W / 2, 1420)
            incolla(L, NOMEIM, W / 2, 1545)
        else:
            tf = t - VOCE_FINE - 0.2
            incolla(L, TESTATA, W / 2, 140, 1, ease(tf / 0.4))
            if LIBRO:
                incolla(L, LIBRO, W / 2, 680, pop(t, VOCE_FINE + 0.3, 0.5))
                yy = 1110
            else:
                for j in range(3): incolla(L, LIBRI3[j], W / 2 + (j - 1) * 300, 620 + (30 if j == 1 else 0), pop(t, VOCE_FINE + 0.3 + j * 0.15, 0.45))
                yy = 960
            incolla(L, scritta('Achille Pagliaro', F('m9', 86), BIANCO, stroke=6), W / 2, yy, pop(t, VOCE_FINE + 0.8))
            incolla(L, scritta('laparolagiusta.it', F('m9', 62), AMBRA, stroke=5), W / 2, yy + 120, pop(t, VOCE_FINE + 1.2))
            incolla(L, scritta('Seguimi per altre storie', F('m8', 44), CREMA, stroke=5), W / 2, yy + 220, 1, ease((tf - 1.4) / 0.5))
        fondo.alpha_composite(L)
        f_ = min(1, t / 0.25, (DUR - t) / 0.6)
        if f_ < 1: fondo = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fondo, max(f_, 0))
        enc.stdin.write(fondo.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait()
    for s in aperte.values(): s.chiudi()
    fin = P('output', f'Short_{NOME}.mp4')
    fc = (f'[0:a]aresample=48000,asplit=2[v][k];'
          f'[1:a]aresample=48000,atrim=0:{DUR},volume=0.16,afade=t=in:d=1.0,afade=t=out:st={DUR - 2.5}:d=2.5[m];'
          '[m][k]sidechaincompress=threshold=0.02:ratio=5:attack=20:release=400[md];'
          f'[v][md]amix=inputs=2:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', VOCE, '-stream_loop', '-1', '-i', P('..', 'strumenti', 'oggetti', 'suoni', 'musica.mp3'), '-i', out,
                    '-filter_complex', fc, '-map', '2:v', '-map', '[out]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{DUR}', fin], check=True)
    print('ok', fin, round(DUR, 1))
if __name__ == '__main__': main()
