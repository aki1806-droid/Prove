"""Intervista completa 16:9 per YouTube: audio originale, capitoli, chi parla, sottotitoli parola per parola, onda, clip Higgsfield.
    python3 monta_completo.py [anteprima] [da=SEC] [a=SEC]  ->  output/Intervista_completa_16x9.mp4"""
import json, math, os, subprocess, sys
import numpy as np
from PIL import ImageFilter, ImageEnhance
from grafica import *
W, H, FPS = 1920, 1080, 30
ANTE = 'anteprima' in sys.argv
arg = lambda k, d: float(next((a.split('=')[1] for a in sys.argv if a.startswith(k + '=')), d))
AUDIO = P('audio', 'intervista.mp3')
dur = lambda p: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
DUR = dur(AUDIO); DA, A = arg('da', 0), arg('a', DUR)

# ---------- chi parla e capitoli ----------
INTERV = [(0, 17.5), (18.2, 32.5), (109.0, 122.0), (210.0, 211.9), (237.0, 251.5), (352.5, 363.5), (499.0, 515.9), (570.3, 572.8), (648.1, 685.8)]
parla_interv = lambda t: any(a <= t < b for a, b in INTERV)
CAP = [(0, 'Benvenuti', ['E_microfono'], None), (18.2, "L'ascolto, da infermiere", ['mano', 'ascolto'], None),
       (109.0, 'Mappe Silenziose', ['mappa', 'silenzio'], 1), (237.0, 'Eredità Invisibili', ['eredita', 'specchi'], 2),
       (352.5, 'La Parola Giusta', ['F_parole', 'turno', 'ascolto'], None), (499.0, 'Gli ebook', ['lettura', 'turno'], None),
       (570.3, 'Il consiglio', ['lettura', 'A_studio'], None), (648.1, 'Contatti', ['CONTATTI'], None)]
OGNI = 12.0
SCENE = []                                       # (inizio, fine, nome, capitolo)
for c, (t0, _, sf, _) in enumerate(CAP):
    t1 = CAP[c + 1][0] if c + 1 < len(CAP) else DUR
    n = max(1, round((t1 - t0) / OGNI));
    for j in range(n): SCENE.append((t0 + (t1 - t0) * j / n, t0 + (t1 - t0) * (j + 1) / n, sf[j % len(sf)], c))

# ---------- parole e correzioni ----------
TOK = []
for w in [w for s in json.load(open(P('lavoro', 'trascrizione.json'))) for w in s['words']]:
    x = w['w'].strip()
    if (x.startswith("'") or x.startswith('.')) and TOK: TOK[-1][0] += x; TOK[-1][2] = w['e']; continue
    TOK.append([x, w['s'], w['e']])
SOST = {'voti.': 'vuoti.', 'diflesso': 'riflesso', 'infermiera': 'infermiere', "l'ottanta": "l'80%", 'giusta.it': 'giusta.it'}
for i, tk in enumerate(TOK):
    l = tk[0].lower().strip(',?!')
    if tk[0] in SOST: tk[0] = SOST[tk[0]]
    elif l == 'infermiera': tk[0] = tk[0].replace('infermiera', 'infermiere')
    elif l == 'estare': tk[0] = 'stare'; TOK[i - 1][0] = 'a'
    elif l.startswith('silenzios') and TOK[i - 1][0].lower() == 'mappe': TOK[i - 1][0] = 'Mappe'; tk[0] = 'Silenzios' + tk[0][9:]
    elif l.startswith('invisibil') and TOK[i - 1][0].lower() == 'eredità': TOK[i - 1][0] = 'Eredità'; tk[0] = 'I' + tk[0][1:]
    elif l == 'giusta.it' and TOK[i - 1][0].lower() == 'parola':          # la parola giusta.it -> laparolagiusta.it
        tk[0] = 'laparolagiusta.it'; TOK[i - 1][0] = ''; TOK[i - 2][0] = ''
    elif l == 'official' and TOK[i - 1][0].lower() == 'giusta': TOK[i - 3][0], TOK[i - 2][0], TOK[i - 1][0], tk[0] = TOK[i - 3][0], 'La', 'Parola', 'Giusta Official'
    elif l == "dell'anima" and TOK[i - 1][0].lower() == 'cartografi': TOK[i - 1][0] = 'Cartografi'; tk[0] = "dell'Anima"
    elif l == 'chiocciola': tk[0] = '@'
    elif l == 'storytime': tk[0] = tk[0].replace('Storytime', 'StoryTime').replace('storytime', 'StoryTime')
    elif l == 'youtube': tk[0] = 'YouTube'
    elif l == 'tiktok': tk[0] = 'TikTok'
    elif l == 'instagram': tk[0] = 'Instagram'
TOK = [t for t in TOK if t[0]]
for i, tk in enumerate(TOK):                     # info @ laparolagiusta.it ; 391 12 710 18
    if tk[0] == '@': tk[0] = 'info@laparolagiusta.it'; TOK[i - 1][0] = ''; TOK[i + 1][0] = ''
    if tk[0] == '391': tk[0] = '391 127 1018'; TOK[i + 1][0] = TOK[i + 2][0] = ''; TOK[i + 3][0] = ''
TOK = [t for t in TOK if t[0]]
# pagine di sottotitolo: 2 righe da ~32 caratteri, a capo al cambio di voce e a fine frase
PAG, r = [], []
for i, tk in enumerate(TOK):
    r.append(tk)
    cambio = i + 1 < len(TOK) and parla_interv(TOK[i + 1][1]) != parla_interv(tk[1])
    if len(' '.join(x[0] for x in r)) >= 54 or (tk[0][-1] in '.?!' and len(' '.join(x[0] for x in r)) > 20) or cambio or \
       (i + 1 < len(TOK) and TOK[i + 1][1] - tk[2] > 1.2):
        PAG.append(r); r = []
if r: PAG.append(r)
FS = F('m8', 58); ASC, DISC = FS.getmetrics(); LW = 1080
def pagina_img(pg, t, col):
    ora = max([j for j, x in enumerate(pg) if x[1] <= t], default=-1)
    righe, cur, x = [[]], 0, 0
    for j, tk in enumerate(pg):
        w = FS.getlength(tk[0] + ' ')
        if x + w > LW and righe[-1]: righe.append([]); x = 0
        righe[-1].append((j, tk[0], x)); x += w
    im = Image.new('RGBA', (LW + 40, len(righe) * (ASC + DISC + 14) + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for k, rr in enumerate(righe):
        for j, s, x in rr:
            d.text((10 + x, 10 + ASC + k * (ASC + DISC + 14)), s, font=FS, anchor='ls', stroke_width=5, stroke_fill=NERO,
                   fill=AMBRA if j == ora else (col if j < ora else tuple(int(c * 0.72) for c in col)))
    return im

# ---------- audio e onda ----------
pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', AUDIO, '-f', 's16le', '-ac', '1', '-ar', '48000', '-'], capture_output=True).stdout, np.int16) / 32768
spf = 48000 // FPS
ENV = np.array([np.sqrt(np.mean(pcm[i * spf:(i + 1) * spf] ** 2)) for i in range(len(pcm) // spf)] + [0] * 60)
ENV = np.clip(ENV / (np.percentile(ENV[ENV > 0.003], 95) + 1e-6), 0, 1.15)
def onda(i, col, w=1040, h=150, n=49):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j in range(n):
        k = abs(j - n // 2); v = ENV[max(0, i - k)] * (1 - k / (n * 0.8)) * (0.75 + 0.25 * math.sin(j * 1.7 + i * 0.3))
        a = max(3, v * h / 2); x = 8 + j * (w - 16) / (n - 1)
        d.rounded_rectangle((x - 6, h / 2 - a, x + 6, h / 2 + a), 6, fill=col + (230,))
    return im

# ---------- pannello verticale a destra ----------
PW, PH = 540, 960; PX, PY = 1300, 60
MASK = Image.new('L', (PW, PH), 0); ImageDraw.Draw(MASK).rounded_rectangle((0, 0, PW - 1, PH - 1), 26, fill=255)
OMBRA = ombra(Image.new('RGBA', (PW, PH), (0, 0, 0, 255)), r=24, alfa=150)
def contatti(nv=6):
    im = Image.new('RGB', (PW, PH), NOTTE); d = ImageDraw.Draw(im)
    d.text((PW / 2, 120), 'Contatti', font=F('m9', 64), fill=AMBRA, anchor='mm')
    voci = [('Sito', 'laparolagiusta.it'), ('YouTube', 'La Parola Giusta Official'), ('TikTok', "Cartografi dell'Anima"),
            ('Instagram', 'La Parola Giusta Official'), ('Mail', 'info@laparolagiusta.it'), ('Telefono', '391 127 1018')]
    for k, (a, b) in enumerate(voci[:nv]):
        y = 250 + k * 118
        d.text((50, y), a, font=F('im', 30), fill=(170, 180, 205)); d.text((50, y + 40), b, font=F('m8', 36 if len(b) < 24 else 31), fill=BIANCO)
    return im
CONT = contatti()
TCONT = [658.0, 660.1, 663.1, 666.5, 674.0, 680.3]
CONTK = [contatti(k) for k in range(7)]
ORA = [0.0]
class Sorgente:
    def __init__(self, nome, durata):
        self.p = None; self.last = None; self.n = 0; self.durata = durata
        clip = P('clip', nome + '.mp4')
        if nome == 'CONTATTI': self.img = CONT; self.zoom = False
        elif os.path.exists(clip):
            k_ = max(1.0, min(durata / (2 * dur(clip)), 1.3))
            vf = (f'[0:v]scale={PW}:{PH}:force_original_aspect_ratio=increase,crop={PW}:{PH},fps={FPS},split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1,'
                  f'setpts={k_}*PTS,fps={FPS},tpad=stop_mode=clone:stop_duration={durata}')
            self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', clip, '-filter_complex', vf, '-t', f'{durata + 0.5}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE)
        else:
            im = Image.open(P('img', nome + '.png')).convert('RGB'); s = max(PW / im.width, PH / im.height) * 1.12
            self.img = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); self.zoom = True
        src = Image.open(P('img', nome + '.png')).convert('RGB') if nome != 'CONTATTI' else CONT
        self.sfondo = ImageEnhance.Brightness(src.resize((W, int(W * src.height / src.width))).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40))).enhance(0.32)
    def frame(self):
        if self.p:
            b = self.p.stdout.read(PW * PH * 3)
            if len(b) == PW * PH * 3: self.last = Image.frombuffer('RGB', (PW, PH), b).copy()
            return self.last.copy() if self.last else Image.new('RGB', (PW, PH))
        if not self.zoom: return CONTK[sum(ORA[0] >= x for x in TCONT)].copy()
        z = 1 + 0.11 * min(1, self.n / (self.durata * FPS)); self.n += 1
        w, h = PW * 1.12 / z, PH * 1.12 / z; cx, cy = self.img.width / 2, self.img.height / 2
        return self.img.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((PW, PH), Image.BILINEAR)
    def chiudi(self):
        if self.p: self.p.stdout.close(); self.p.wait()

ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def incolla(L, im, x, y, a=1.0, centro=False):
    if a <= 0.01: return
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    L.alpha_composite(im, (int(x - im.width / 2), int(y - im.height / 2)) if centro else (int(x), int(y)))
TESTATA = etichetta("RADIO STORYTIME · L'INTERVISTA", 30, fg=BIANCO, bg=ROSSO)
TITOLI = [etichetta(c[1].upper(), 64 if len(c[1]) < 20 else 54, rot=-1.5) for c in CAP]
NUM = [scritta(f'{k}/{len(CAP) - 1}' if k else '', F('m8', 34), (200, 205, 220)) for k in range(len(CAP))]
CHI = {True: etichetta('STORYTIME', 34, fg=BIANCO, bg=(60, 90, 160)), False: etichetta('ACHILLE PAGLIARO', 34)}
LIB = {k: ombra(copertina(k, 330), r=14) for k in (1, 2)}
XF = 0.6

def main():
    out = P('lavoro', 'muto_completo.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast' if ANTE else 'medium', '-crf', '21', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    aperte = {}
    for i in range(int(DA * FPS), int(A * FPS)):
        t = i / FPS; ORA[0] = t
        att = [j for j, s in enumerate(SCENE) if s[0] - (XF if j else 0) <= t < s[1]]
        for j in att:
            if j not in aperte: aperte[j] = Sorgente(SCENE[j][2], SCENE[j][1] - SCENE[j][0] + XF + 0.2)
        for j in [j for j in aperte if j not in att]: aperte.pop(j).chiudi()
        s0 = aperte[att[0]]; pan = s0.frame(); bg = s0.sfondo
        if len(att) > 1:
            x = ease((t - (SCENE[att[1]][0] - XF)) / XF); s1 = aperte[att[1]]
            pan = Image.blend(pan, s1.frame(), x); bg = Image.blend(bg, s1.sfondo, x)
        fr = bg.convert('RGBA')
        fr.alpha_composite(OMBRA, (PX - (OMBRA.width - PW) // 2, PY - (OMBRA.height - PH) // 2 + 10))
        pan = pan.convert('RGBA'); pan.putalpha(MASK); fr.alpha_composite(pan, (PX, PY))
        c = max(k for k in range(len(CAP)) if CAP[k][0] <= t); tc = t - CAP[c][0]
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        L.alpha_composite(TESTATA, (90, 70))
        incolla(L, TITOLI[c], 90, 140 - 30 * (1 - ease(tc / 0.4)), ease(tc / 0.4))
        if c: L.alpha_composite(NUM[c], (100 + TITOLI[c].width, 160))
        if CAP[c][3] is not None: incolla(L, LIB[CAP[c][3]], PX - 150, 680 + 40 * (1 - ease((tc - 0.8) / 0.5)), ease((tc - 0.8) / 0.5))
        iv = parla_interv(t + 0.1)
        L.alpha_composite(CHI[iv], (90, 300))
        pg = [p for p in PAG if p[0][1] - 0.1 <= t]
        if pg and t < pg[-1][-1][2] + 0.8:
            L.alpha_composite(pagina_img(pg[-1], t, (205, 220, 255) if parla_interv(pg[-1][0][1]) else BIANCO), (80, 410))
        L.alpha_composite(onda(i, (120, 160, 230) if iv else AMBRA), (90, 800))
        L.alpha_composite(scritta('Achille Pagliaro · scrittore', F('m8', 34), CREMA, stroke=4), (90, 975))
        if c == 0:                               # apertura: nome e libri
            a = 1 - ease((t - 6.6) / 0.6)
            incolla(L, scritta('Achille Pagliaro', F('m9', 96), BIANCO, stroke=6), 90, 470, ease((t - 0.3) / 0.6) * a)
            incolla(L, scritta('scrittore · ospite di Radio StoryTime', F('m8', 44), AMBRA, stroke=4), 95, 600, ease((t - 0.9) / 0.6) * a)
        fr.alpha_composite(L)
        f_ = min(1, (t - DA) / 0.4 if DA == 0 else 1, (DUR - t) / 1.0)
        if f_ < 1: fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr, max(f_, 0))
        enc.stdin.write(fr.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait()
    for s in aperte.values(): s.chiudi()
    fin = P('output', 'Intervista_completa_16x9.mp4' if (DA, A) == (0, DUR) else f'Intervista_prova_{int(DA)}_{int(A)}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-ss', f'{DA}', '-t', f'{A - DA}', '-i', AUDIO, '-map', '0:v', '-map', '1:a',
                    '-af', 'highpass=f=70,loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-shortest', fin], check=True)
    print('ok', fin)
if __name__ == '__main__': main()
