"""Montaggio 16:9 del tutorial «792 posti da infermiere: come fare la domanda» (provinciale, voce di Achille ElevenLabs).
    python3 monta.py prepara              -> clip a ping-pong 1920x1080 in media/lavoro
    python3 monta.py anteprima 3 10 22    -> fotogrammi chiave in media/lavoro/ante_*.jpg
    python3 monta.py rendi [n_processi]   -> un mp4 muto per pezzo, in parallelo
    python3 mixa.py                       -> output finale con voce, musica, effetti; sottotitoli .srt
Le animazioni partono sulla parola: i tempi vengono da audio/vNN.json (tempi delle parole di ElevenLabs)."""
import json, os, re, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
M = lambda *a: P('media', *a)
W, H, FPS = 1920, 1080, 30
LAV = M('lavoro'); os.makedirs(LAV, exist_ok=True)

# ---------------- tempi ----------------
SEG = json.load(open(P('voce_segmenti.json')))
VJ = {i: json.load(open(P('audio', f'v{i:02d}.json'))) for i in range(28)}
norm = lambda s: re.sub(r'[^0-9a-zà-ü]', '', s.lower())
TOK = {i: [(norm(w['text']), w['start'], w['end']) for w in VJ[i]['parole'] if w.get('type', 'word') == 'word' and norm(w['text'])] for i in VJ}
def tw(i, frase, dopo=0.0):
    """istante (tempo voce della sezione i) in cui inizia `frase`"""
    q = [norm(x) for x in frase.split() if norm(x)]; T = TOK[i]
    for k in range(len(T) - len(q) + 1):
        if all(T[k + j][0] == q[j] for j in range(len(q))): return T[k][1] + dopo
    raise ValueError(f'sezione {i}: «{frase}» non trovata')

BUMP = {3: (1, 'CERCA', 'il concorso dei 792 posti', 2), 5: (2, 'ACCEDI', 'con SPID o carta d\'identità', 3),
        6: (3, 'COMPILA', 'le schede della domanda', 4), 20: (4, 'ALLEGA', 'solo i documenti del tuo caso', 5),
        21: (5, 'PAGA', 'il contributo di 15 €', 6), 22: (6, 'INVIA', 'e salva la ricevuta', 7)}
BUMP_D = 3.0
PEZZI = []; t = 0.0
for i in range(28):
    if i in BUMP: PEZZI.append(dict(tipo='bump', sez=i, t0=t, dur=BUMP_D)); t += BUMP_D
    lead = 0.6 if i == 0 else 0.25; tail = 6.0 if i == 27 else 0.55
    d = VJ[i]['durata'] + lead + tail
    PEZZI.append(dict(tipo='sez', sez=i, t0=t, dur=d, lead=lead, voce=t + lead)); t += d
DUR = t
for n, p in enumerate(PEZZI): p['n'] = n

# ---------------- grafica di base ----------------
FD = os.path.join(LAV, 'font'); os.makedirs(FD, exist_ok=True)
def _mont(w):
    p = f'{FD}/m{w}.ttf'
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont
        f = TTFont(P('..', 'strumenti', 'leggende', 'font', f'montserrat-latin-{w}-normal.woff2')); f.flavor = None; f.save(p)
    return p
_fc = {}
def F(k, px):
    key = (k, int(px))
    if key not in _fc:
        path = {'m8': _mont('800'), 'm9': _mont('900'), 'i': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                'im': '/usr/share/fonts/opentype/inter/Inter-Medium.otf', 'is': '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'}[k]
        if not os.path.exists(path): path = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
        _fc[key] = ImageFont.truetype(path, int(px))
    return _fc[key]

VERDE, VERDE_S, VERDE_C, GIALLO, BIANCO, NERO = (0, 122, 58), (0, 58, 32), (220, 242, 228), (255, 204, 0), (255, 255, 255), (20, 24, 22)
ROSSO, GRIGIO = (210, 40, 40), (96, 106, 100)
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def k(t, t0, d=0.4): return ease((t - t0) / d)
def pop(t, t0, d=0.32):
    x = (t - t0) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return ease(x / 0.6) * 1.08 if x < 0.6 else 1.08 - 0.08 * ease((x - 0.6) / 0.4)

def incolla(L, im, x, y, alfa=1.0, s=1.0, centro=False):
    if alfa <= 0.01 or s <= 0.01: return
    if s != 1: im = im.resize((max(2, int(im.width * s)), max(2, int(im.height * s))), Image.LANCZOS)
    if alfa < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * alfa)))
    if centro: x, y = x - im.width / 2, y - im.height / 2
    L.alpha_composite(im, (int(x), int(y)))

def a_capo(testo, f, maxw):
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1))); righe, r = [], ''
    for p in testo.split():
        q = (r + ' ' + p).strip()
        if d.textlength(q, font=f) > maxw and r: righe.append(r); r = p
        else: r = q
    if r: righe.append(r)
    return righe

def testo_im(testo, f, fill, maxw=4000, inter=1.15, stroke=0, sf=NERO):
    righe = a_capo(testo, f, maxw); asc, disc = f.getmetrics(); lh = int((asc + disc) * inter)
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1))); w = int(max(d0.textlength(r, font=f) for r in righe)) + 2 * stroke + 4
    im = Image.new('RGBA', (w, lh * len(righe) + 2 * stroke + 4), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, r in enumerate(righe): d.text((stroke + 2, stroke + 2 + j * lh), r, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf)
    return im

def chip(testo, px, fg=NERO, bg=GIALLO, padx=22, pady=10, r=None):
    s = testo_im(testo, F('m9', px), fg)
    im = Image.new('RGBA', (s.width + 2 * padx, s.height + 2 * pady - 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r or im.height // 2, fill=bg + (255,))
    im.alpha_composite(s, (padx, pady - 2)); return im

def ombra(im, r=22, alfa=120, off=(0, 16)):
    o = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0))
    m = im.getchannel('A').point(lambda v: alfa if v > 10 else 0)
    o.paste((0, 0, 0, 255), (2 * r + off[0], 2 * r + off[1]), m)
    o = o.filter(ImageFilter.GaussianBlur(r)); o.alpha_composite(im, (2 * r, 2 * r)); return o

def gradiente(c1, c2, orizz=False):
    if orizz:
        a = np.linspace(0, 1, W)[None, :, None]; g = (np.array(c1) * (1 - a) + np.array(c2) * a).repeat(H, 0)
    else:
        a = np.linspace(0, 1, H)[:, None, None]; g = (np.array(c1) * (1 - a) + np.array(c2) * a).repeat(W, 1)
    return Image.fromarray(g.astype(np.uint8), 'RGB')
_FONDO = None
def fondo_verde():
    global _FONDO
    if _FONDO is None:
        g = gradiente((0, 92, 46), (0, 40, 24)).convert('RGBA'); d = ImageDraw.Draw(g)
        for j in range(14): d.ellipse((1500 - j * 90, -500 - j * 40, 2600 + j * 30, 700 + j * 60), outline=(255, 255, 255, 6), width=2)
        _FONDO = g.convert('RGB')
    return _FONDO.copy()

def velo_sx(L, a=215, fino=1150):
    g = np.zeros((1, W), np.uint8)
    for x in range(W): g[0, x] = int(a * max(0, min(1, (fino - x) / 500)))
    m = Image.fromarray(g.repeat(H, 0), 'L'); v = Image.new('RGBA', (W, H), (0, 30, 16, 255)); v.putalpha(m); L.alpha_composite(v)

# logo e testata
_LG = Image.open(P('..', 'pdro-mobilitazione-schiavonia-14-dicembre', 'allegati', 'logo_cisl_fp_pdro.png')).convert('RGBA')
_LG = _LG.resize((170, round(170 * _LG.height / _LG.width)), Image.LANCZOS)
LOGO = Image.new('RGBA', (_LG.width + 28, _LG.height + 18), (0, 0, 0, 0))
ImageDraw.Draw(LOGO).rounded_rectangle((0, 0, LOGO.width - 1, LOGO.height - 1), 14, fill=(255, 255, 255, 245))
LOGO.alpha_composite(_LG, (14, 9))
TAPPE = ['CERCA', 'ACCEDI', 'COMPILA', 'ALLEGA', 'PAGA', 'INVIA']
def tappa_di(i): return 1 if i in (3, 4) else 2 if i == 5 else 3 if 6 <= i <= 19 else 4 if i == 20 else 5 if i == 21 else 6 if 22 <= i <= 24 else (7 if i == 25 else 0)
def testata(L, t, sez, chip_tappe=True):
    L.alpha_composite(LOGO, (40, 24))
    d = ImageDraw.Draw(L)
    if chip_tappe:
        tp = tappa_di(sez); x = W - 40; f = F('m9', 19)
        for j in range(6, 0, -1):
            s = f'{j} {TAPPE[j - 1]}'; w = d.textlength(s, font=f) + 32; x -= w
            if j == tp: d.rounded_rectangle((x, 34, x + w, 74), 20, fill=GIALLO + (255,)); c = NERO
            elif j < tp: d.rounded_rectangle((x, 34, x + w, 74), 20, fill=VERDE + (255,)); c = BIANCO
            else: d.rounded_rectangle((x, 34, x + w, 74), 20, fill=(0, 0, 0, 90), outline=(255, 255, 255, 70), width=2); c = (255, 255, 255, 170)
            d.text((x + w / 2, 54), s, font=f, fill=c, anchor='mm'); x -= 10
    d.rounded_rectangle((40, H - 14, W - 40, H - 8), 3, fill=(255, 255, 255, 50))
    d.rounded_rectangle((40, H - 14, 40 + (W - 80) * min(t / DUR, 1), H - 8), 3, fill=GIALLO + (255,))

# ---------------- media ----------------
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
def prepara():
    for c in range(1, 9):
        src, out = M('clip', f'c{c}.mp4'), os.path.join(LAV, f'pp{c}.mp4')
        if os.path.exists(out) or not os.path.exists(src): continue
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex',
                        f'[0:v]scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setpts=1.3*PTS,fps={FPS},split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[o]',
                        '-map', '[o]', '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', out], check=True)
        print('ok', out)

class Flusso:
    def __init__(self, args, w, h, mode='RGB'):
        self.w, self.h, self.mode = w, h, mode; self.n = w * h * (4 if mode == 'RGBA' else 3)
        self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', *args, '-f', 'rawvideo', '-pix_fmt', mode.lower().replace('rgb', 'rgb24') if mode == 'RGB' else 'rgba', '-'],
                                  stdout=subprocess.PIPE); self.last = None
    def frame(self):
        if self.p:
            b = self.p.stdout.read(self.n)
            if len(b) == self.n: self.last = Image.frombuffer(self.mode, (self.w, self.h), b).copy()
            else: self.chiudi()
        return self.last
    def chiudi(self):
        if self.p: self.p.stdout.close(); self.p.kill(); self.p.wait(); self.p = None

def clip_flusso(c, inizio=0.0):
    return Flusso(['-stream_loop', '-1', '-ss', f'{inizio:.2f}', '-i', os.path.join(LAV, f'pp{c}.mp4')], W, H)
AV_S = 0.92; AV_W, AV_H = int(1920 * AV_S) // 2 * 2, int(1080 * AV_S) // 2 * 2
def avatar_flusso(nome):
    return Flusso(['-c:v', 'libvpx-vp9', '-i', M('avatar', nome), '-vf', f'fps={FPS},scale={AV_W}:{AV_H}'], AV_W, AV_H, 'RGBA')
AV_X, AV_Y = 1530 - int(982 * AV_S), H - AV_H

_img = {}
def IMG(nome):
    if nome not in _img: _img[nome] = Image.open(nome).convert('RGB')
    return _img[nome]
SHOT = lambda n: M('pdf', f'im-{n:03d}.png')
PAG = lambda n: M('pdf', f'hp-{n:02d}.png')

# ---------------- riquadro a sinistra: schermata con zoom o pagina che scorre ----------------
CX, CY, CW, CH = 60, 142, 1040, 860
CORNICE = None
def cornice():
    global CORNICE
    if CORNICE is None:
        im = Image.new('RGBA', (CW, CH), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, CW - 1, CH - 1), 26, fill=(255, 255, 255, 255))
        CORNICE = ombra(im, 26, 140)
    return CORNICE
MASCHERA = Image.new('L', (CW, CH), 0); ImageDraw.Draw(MASCHERA).rounded_rectangle((0, 0, CW - 1, CH - 1), 26, fill=255)

def vista(src, cx, cy, z):
    """porzione di src (posizione normalizzata cx,cy; z=1 = tutta l'immagine) resa a CWxCH su bianco; ritorna immagine e funzione punto->schermo"""
    iw, ih = src.size; s = min(CW / iw, CH / ih) * z
    def off(c, lato, ilato):
        if ilato * s <= lato: return (lato - ilato * s) / 2
        return min(0, max(lato - ilato * s, lato / 2 - c * ilato * s))
    dx, dy = off(cx, CW, iw), off(cy, CH, ih)
    x0, y0 = max(0, -dx / s), max(0, -dy / s); x1, y1 = min(iw, (CW - dx) / s), min(ih, (CH - dy) / s)
    pez = src.crop((int(x0), int(y0), int(x1), int(y1))).resize((max(1, int((x1 - x0) * s)), max(1, int((y1 - y0) * s))), Image.BILINEAR)
    out = Image.new('RGB', (CW, CH), BIANCO); out.paste(pez, (int(dx + x0 * s), int(dy + y0 * s)))
    return out, (lambda nx, ny: (CX + dx + nx * iw * s, CY + dy + ny * ih * s))

def interp_fuoco(i, fuochi, t):
    """fuochi: [(frase o None, (cx, cy, z))] -> stato animato al tempo t"""
    stati = [(tw(i, f, -0.15) if f else -99, v) for f, v in fuochi]
    cur = stati[0][1]; tcambio = -99; prev = cur; idx = 0
    for j, (ts, v) in enumerate(stati):
        if t >= ts: prev, cur, tcambio, idx = cur, v, ts, j
    a = k(t, tcambio, 0.9)
    return tuple(p + (c - p) * a for p, c in zip(prev, cur)), tcambio, cur + (idx,)

def cursore(L, x, y, clic):
    d = ImageDraw.Draw(L)
    if 0 < clic < 1:
        r = 20 + 50 * clic; d.ellipse((x - r, y - r, x + r, y + r), outline=GIALLO + (int(255 * (1 - clic)),), width=6)
    pts = [(x, y), (x, y + 46), (x + 12, y + 35), (x + 22, y + 56), (x + 31, y + 52), (x + 21, y + 32), (x + 37, y + 32)]
    d.polygon([(a + 3, b + 4) for a, b in pts], fill=(0, 0, 0, 90)); d.polygon(pts, fill=BIANCO + (255,), outline=NERO + (255,), width=3)

def riquadro_shot(fondo, L, i, shot, fuochi, t):
    (cx, cy, z), tc, cur = interp_fuoco(i, fuochi, t)
    z *= 1 + 0.02 * np.sin(t * 0.4)
    im, pt = vista(IMG(SHOT(shot)), cx, cy, z)
    L.alpha_composite(cornice(), (CX - 52, CY - 52)); fr = Image.new('RGBA', (CW, CH)); fr.paste(im); L.paste(fr, (CX, CY), MASCHERA)
    if cur[3] > 0 and cur[2] > 1.4:   # c'è un punto da indicare
        x, y = pt(cur[0], cur[1]); a = k(t, tc + 0.3, 0.6)
        x0, y0 = CX + CW * 0.75, CY + CH + 40
        cursore(L, x0 + (x - x0) * a, y0 + (y - y0) * a, (t - tc - 0.9) / 0.7)
        if t > tc + 0.9:
            r = 44 + 6 * np.sin((t - tc) * 5); d = ImageDraw.Draw(L)
            d.ellipse((x - r, y - r, x + r, y + r), outline=GIALLO + (230,), width=7)

def riquadro_pagine(fondo, L, pagine, a, b, t):
    n = len(pagine); seg = (b - a) / n; j = min(n - 1, max(0, int((t - a) / seg)))
    def una(pg, u):
        src = IMG(PAG(pg)); iw, ih = src.size; y0, y1 = int(ih * 0.115), int(ih * 0.95)
        s = CW / iw; vis = CH / s; y = y0 + (y1 - y0 - vis) * ease(u)
        return src.crop((0, int(y), iw, int(y + vis))).resize((CW, CH), Image.BILINEAR)
    u = (t - a - j * seg) / seg
    im = una(pagine[j], max(0, u))
    if j > 0 and u * seg < 0.5: im = Image.blend(una(pagine[j - 1], 1), im, u * seg / 0.5)
    L.alpha_composite(cornice(), (CX - 52, CY - 52)); fr = Image.new('RGBA', (CW, CH)); fr.paste(im); L.paste(fr, (CX, CY), MASCHERA)

# ---------------- colonna a destra: titolo e schede ----------------
RX, RW = 1160, 710
_cache = {}
def cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]
def titolo_im(etich, titolo):
    def fa():
        e = chip(etich, 22); tt = testo_im(titolo, F('m9', 56), BIANCO, RW, 1.05)
        im = Image.new('RGBA', (RW, e.height + 16 + tt.height), (0, 0, 0, 0)); im.alpha_composite(e, (0, 0)); im.alpha_composite(tt, (0, e.height + 16)); return im
    return cached(('t', etich, titolo), fa)
def scheda_im(testo, attiva):
    def fa():
        tt = testo_im(testo, F('i', 33), NERO, RW - 120, 1.12); h = max(96, tt.height + 40)
        im = Image.new('RGBA', (RW, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, RW - 1, h - 1), 20, fill=(255, 255, 255, 250), outline=(GIALLO + (255,)) if attiva else None, width=5 if attiva else 0)
        d.ellipse((24, h / 2 - 24, 72, h / 2 + 24), fill=VERDE + (255,))
        d.line((36, h / 2, 45, h / 2 + 10, 61, h / 2 - 10), fill=BIANCO + (255,), width=6, joint='curve')
        im.alpha_composite(tt, (96, (h - tt.height) // 2)); return im
    return cached(('s', testo, attiva), fa)
def colonna(L, i, etich, titolo, schede, t, y0=128):
    ti = titolo_im(etich, titolo); incolla(L, ti, RX + 40 * (1 - k(t, -0.2)), y0, k(t, -0.2))
    y = y0 + ti.height + 30; tempi = [tw(i, f, -0.1) for _, f in schede]
    ultima = max([j for j, ts in enumerate(tempi) if t >= ts], default=-1)
    for j, ((s, _), ts) in enumerate(zip(schede, tempi)):
        if t < ts: break
        im = scheda_im(s, j == ultima and t < ts + 2.5); a = k(t, ts, 0.35)
        incolla(L, im, RX + 70 * (1 - a), y, a); y += im.height + 16

# ---------------- contenuti delle sezioni ----------------
STD = {
 3: dict(e='TAPPA 1 · CERCA', t='Trova il concorso', shot=11,
         f=[(None, (.5, .5, 1)), ('Nel campo', (.2, .34, 2.4)), ('e tocca', (.58, .46, 2.6)), ('Apri il titolo', (.3, .77, 2.0))],
         s=[('ConcorsiSmart › «Bandi e Avvisi»', 'Vai sul portale'), ('Ricerca: 792 › «Applica filtri»', 'Nel campo'),
            ('Nessun altro filtro', 'Non compilare'), ('Link diretto nella descrizione', 'oppure usa il link'), ('Titolo: 792 posti di infermiere', 'Apri il titolo')]),
 4: dict(e='TAPPA 1 · CERCA', t='Controlla la scheda', shot=16,
         f=[(None, (.5, .5, 1)), ('Il codice', (.22, .33, 2.4)), ('La scadenza', (.2, .6, 2.4)), ('In fondo', (.2, .93, 2.2)), ('Poi tocca', (.49, .70, 2.6))],
         s=[('Codice AZERO/2026/068/CON', 'Il codice'), ('Scadenza: 14/01/2027 ore 18:00', 'La scadenza'), ('Scarica il bando in PDF', 'scarica il bando'),
            ('«Presenta una domanda per questa procedura»', 'Poi tocca')]),
 5: dict(e='TAPPA 2 · ACCEDI', t='Entra con MyId', shot=20,
         f=[(None, (.5, .5, 1.7)), ('Tocca', (.62, .77, 2.6)), ('Una volta dentro', (.5, .5, 1.7))],
         s=[('«Accedi con MyId»: SPID o CIE', 'Tocca'), ('Accedi tu: mai password o codici a nessuno', 'Una regola'),
            ('Controlla nome, codice fiscale, e-mail', 'Una volta dentro'), ('Meglio uno schermo grande', 'Si può fare')]),
 6: dict(e='TAPPA 3 · COMPILA', t='Scheda 1 · CV e candidatura', shot=25,
         f=[(None, (.5, .5, 1.25)), ('Il curriculum è', (.13, .6, 2.0)), ('La candidatura è', (.5, .5, 1.25))],
         s=[('Curriculum = il tuo profilo generale', 'Il curriculum è'), ('Candidatura = la domanda per il 792', 'La candidatura è'),
            ('CV completo ≠ domanda inviata', 'Un curriculum completo'), ('Rileggi i campi già compilati', 'e rileggi')]),
 7: dict(e='TAPPA 3 · COMPILA', t='Scheda 2 · Anagrafica', pag=[7],
         s=[('Nome, cognome, codice fiscale', 'Controlla nome'), ('Comuni: scegli dal menu', 'Per comune'), ("Rileggi l'e-mail", "rileggi l'e-mail"), ('Solo i tuoi dati', 'E usa')]),
 8: dict(e='TAPPA 3 · COMPILA', t='Scheda 3 · Requisiti generici', pag=[8],
         s=[('Cittadinanza, diritti, procedimenti', 'Qui ci sono'), ('Una dichiarazione alla volta', 'Leggile'), ('Un «sì» può aprire nuovi campi', 'E ricontrolla')]),
 9: dict(e='TAPPA 3 · COMPILA', t='Scheda 4 · Requisiti specifici', pag=[9],
         s=[('Laurea in Infermieristica L/SNT1', 'Qui dichiari'), ("Iscrizione all'Ordine", "e l'iscrizione"), ('La laurea va anche nei titoli', 'Dichiarare di avere'),
            ('Titolo estero: serve il riconoscimento', 'Per un titolo')]),
 11: dict(e='TAPPA 3 · COMPILA', t='Scheda 6 · Riserve di posti', pag=[11],
          s=[('Solo se ne hai diritto', 'Selezionale solo'), ('Prepara il documento del bando', 'e prepara'), ('Riserva ≠ preferenza ≠ esonero', 'Non confondere')]),
 12: dict(e='TAPPA 3 · COMPILA', t='Scheda 7 · Titoli di preferenza', pag=[12],
          s=[('Contano solo a parità di punteggio', 'I titoli di preferenza'), ('Non danno punti in più', 'Non danno'), ('Nessuno? Casella di non dichiarazione', 'Se non ne hai')]),
 13: dict(e='TAPPA 3 · COMPILA', t='Scheda 8 · Ausili, tempi e DSA', pag=[13],
          s=[('Ausili o tempo in più: allega il certificato', 'Se hai bisogno'), ('Invalidità ≥ 80%: esonero dalla preselezione', "Con un'invalidità"),
             ('DSA: misura e certificazione', 'Per i DSA'), ('Documenti sanitari solo negli allegati', 'I documenti sanitari')]),
 14: dict(e='TAPPA 3 · COMPILA', t='Scheda 9 · Titoli e abilitazioni', shot=83,
          f=[(None, (.5, .5, 1)), ('Tocca', (.86, .05, 2.6)), ('scegli il tipo', (.3, .55, 1.6)), ('Indica ateneo', (.5, .5, 1))],
          s=[('Una voce per ogni titolo', 'Qui registri'), ('«Inserisci nuovo titolo»', 'Tocca'), ('Denominazione esatta, non la sigla', 'cerca la denominazione'),
             ('Ateneo, data e voto come sul certificato', 'Indica ateneo'), ('ECM? Vanno nella formazione', 'I corsi ECM')]),
 15: dict(e='TAPPA 3 · COMPILA', t='Scheda 10 · Servizi nella PA', shot=92,
          f=[(None, (.5, .5, 1)), ('Per ogni periodo', (.25, .08, 2.2)), ('La regola', (.5, .5, 1))],
          s=[('Ente, sede, profilo, contratto, date, orario', 'Per ogni periodo'), ('Cambia qualcosa? Nuovo periodo', "La regola d'oro"),
             ('Feb–ago 2024: tempo pieno', 'Esempio'), ('Da set 2024: part-time 75%', 'poi da settembre'), ('Due righe, non una media', 'Sono due righe')]),
 16: dict(e='TAPPA 3 · COMPILA', t='Scheda 11 · Altre esperienze PA', shot=101,
          f=[(None, (.5, .5, 1)), ('Se compare', (.5, .3, 1.5))],
          s=[('Tramite agenzia o cooperativa', 'Qui vanno'), ("Il datore di lavoro è l'agenzia", 'In quel caso'), ('«Date sovrapposte»? Cerca i doppioni', 'Se compare')]),
 17: dict(e='TAPPA 3 · COMPILA', t='Schede 12 e 13 · Privati e altro', pag=[17, 18],
          s=[('La sede dove lavoravi davvero', 'Per i datori'), ('Un periodo per ogni condizione', 'Anche qui'), ('«Altre esperienze»: solo se residuale', 'La scheda'),
             ('Dichiara il rapporto reale', 'Non spostare')]),
 18: dict(e='TAPPA 3 · COMPILA', t='Schede 14–16 · Pubblicazioni, docenze, formazione', pag=[19, 20, 21],
          s=[('Pubblicazioni: max 10, allegate', 'Pubblicazioni'), ('Docenze: solo ore effettive', 'Docenze'), ('Corsi: un evento alla volta', 'Corsi'),
             ('Partecipante ≠ relatore', 'Partecipante')]),
 19: dict(e='TAPPA 3 · COMPILA', t='Schede 17–21 · Altre sezioni', pag=[22, 23, 24, 25, 26],
          s=[('Spesso solo nel curriculum', 'Le schede'), ('Compila solo ciò che è vero', 'Se compaiono'), ("Inglese: la prova è all'orale", "Per l'inglese"),
             ('«Informazioni aggiuntive»: tutti i campi *', 'Le «Informazioni aggiuntive»')]),
 20: dict(e='TAPPA 4 · ALLEGA', t='Scheda 22 · Allegati', shot=180,
          f=[(None, (.5, .5, 1)), ('Apri la voce', (.09, .69, 2.6)), ('Il test', (.5, .5, 1))],
          s=[('Solo gli allegati del tuo caso', 'Non esiste'), ('Controlla il nome del file e aprilo', 'Poi controlla'), ('Leggibile, dritto, completo', 'deve essere'),
             ("Esci, rientra: il file c'è ancora?", 'Il test')]),
 21: dict(e='TAPPA 5 · PAGA', t='Scheda 23 · Pagamenti', pag=[28],
          s=[('15 € ad Azienda Zero, non rimborsabili', 'Il contributo'), ('Controlla procedura, codice, importo', 'Prima di pagare'),
             ('Mai da link arrivati per messaggio', 'non pagare mai'), ('Conserva la ricevuta', 'Scarica e conserva'), ('Pagare ≠ inviare', 'E attenzione')]),
 22: dict(e='TAPPA 6 · INVIA', t='Scheda 24 · Conferma e invio', shot=196,
          f=[(None, (.5, .5, 1)), ('Prima scarica', (.08, .19, 2.4)), ('Poi tocca', (.86, .9, 2.4)), ('Se leggi', (.2, .45, 2.2))],
          s=[("Scarica l'anteprima e controlla tutto", 'Prima scarica'), ('Avvisi? Correggi e salva', 'Se il portale'), ('«Conferma e invia», poi aspetta', 'Poi tocca'),
             ('«Non inviata» = sei ancora in bozza', 'Se leggi')]),
 23: dict(e='TAPPA 6 · INVIA', t='Scheda 25 · Ricevuta e codice', shot=205,
          f=[(None, (.5, .5, 1)), ('Ora verifica', (.32, .4, 2.0)), ('Conserva', (.2, .3, 1.5)), ('Da qui', (.5, .5, 1))],
          s=[('Stato: «Candidatura inviata»', 'Ora verifica'), ('Salva e-mail e PDF con il codice', 'Conserva'), ('Il codice personale resta privato', 'tienilo privato'),
             ('Niente mail? Spam o portale', 'Se la mail'), ('Avvisi sul sito di Azienda Zero', 'Da qui')]),
 24: dict(e='TAPPA 6 · INVIA', t='Scheda 26 · Riapertura e correzioni', pag=[31],
          s=[('Inviata → di nuovo in bozza', 'Prima della'), ('Dati e pagamento restano', 'i dati e il pagamento'), ('Correggi, nuovo riepilogo, invia', 'Correggi'),
             ('«Annulla invio» ≠ «Annulla domanda»', 'Non confondere'), ('Mai riaperta alla scadenza', 'E non lasciare')]),
}
STD[10] = dict(e='TAPPA 3 · COMPILA', t="Scheda 5 · Scelta dell'azienda", pag=[10],
               s=[('Una sola azienda', 'Scegli una sola'), ("Qualunque sede di quell'azienda", "L'assegnazione"), ('AOU Padova: non un reparto, non lo IOV', "Scegliere l'Azienda")])

def sez_std(i, t, fondo, L):
    c = STD[i]; a, b = -0.25, VJ[i]['durata'] + 0.55
    if 'shot' in c: riquadro_shot(fondo, L, i, c['shot'], c['f'], t)
    else: riquadro_pagine(fondo, L, c['pag'], a, b, t)
    colonna(L, i, c['e'], c['t'], c['s'], t)

# ---- 10: le due liste dell'azienda ----
PRIME = ['ULSS 3 Serenissima', 'ULSS 4 Veneto Orientale', 'ULSS 5 Polesana', 'ULSS 7 Pedemontana', 'ULSS 8 Berica', 'ULSS 9 Scaligera', 'AOU Padova', 'IOV']
SECONDE = ['ULSS 1 Dolomiti', 'ULSS 2 Marca Trevigiana', 'ULSS 6 Euganea', 'AOU Verona']
def lista(titolo, voci, evid, w, colore):
    def fa():
        f = F('i', 30); h = 90 + len(voci) * 58 + 20
        im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), 26, fill=(255, 255, 255, 250))
        d.rounded_rectangle((0, 0, w - 1, 74), 26, fill=colore + (255,)); d.rectangle((0, 50, w - 1, 74), fill=colore + (255,))
        d.text((28, 37), titolo, font=F('m9', 30), fill=BIANCO if colore != GIALLO else NERO, anchor='lm')
        for j, v in enumerate(voci):
            y = 96 + j * 58
            if v == evid: d.rounded_rectangle((14, y - 6, w - 14, y + 48), 14, fill=GIALLO + (255,))
            d.ellipse((30, y + 12, 48, y + 30), fill=colore + (255,) if v != evid else NERO + (255,))
            d.text((64, y + 21), v, font=f, fill=NERO, anchor='lm')
        return im
    return cached(('l', titolo, evid), fa)
def sez10(t, fondo, L):
    t2 = tw(10, 'Se la prima scelta', -0.3)
    if t < t2 + 0.4: sez_std(10, t, fondo, L)
    if t >= t2:
        a = k(t, t2, 0.5); v = Image.new('RGBA', (W, H), (0, 46, 24, int(235 * a))); L.alpha_composite(v)
        ev = t >= tw(10, 'Un esempio', -0.1)
        incolla(L, chip('PRIMA SCELTA TRA QUESTE? SERVE UNA SECONDA OPZIONE', 26), 100, 130, a)
        l1 = lista('PRIMA SCELTA', PRIME, 'AOU Padova' if ev else None, 620, VERDE); incolla(L, ombra(l1), 100 - 44, 210 - 44, a)
        t3 = tw(10, 'Puoi scegliere solo', -0.2)
        if t >= t3:
            b = k(t, t3, 0.5); d = ImageDraw.Draw(L); xa = 760 + 200 * b
            d.line((760, 470, xa, 470), fill=GIALLO + (255,), width=12)
            if b > 0.9: d.polygon([(xa + 30, 470), (xa - 6, 444), (xa - 6, 496)], fill=GIALLO + (255,))
            l2 = lista('SECONDA OPZIONE SOLO TRA', SECONDE, 'ULSS 6 Euganea' if ev else None, 620, (27, 58, 140)); incolla(L, ombra(l2), 1040 - 44 + 60 * (1 - b), 300 - 44, b)
        if ev: incolla(L, chip('ESEMPIO: PADOVA + ULSS 6 EUGANEA', 30), 1060, 700, k(t, tw(10, 'Un esempio'), 0.3))
        avv = [('Non è una seconda domanda', 'La seconda opzione'), ('Già di ruolo lì? Non puoi sceglierla', 'E ricorda'), ('Dopo la scadenza non si cambia', 'Dopo la scadenza')]
        x = 100
        for s, f in avv:
            ts = tw(10, f, -0.1)
            if t >= ts:
                im = chip(s, 26, fg=BIANCO, bg=ROSSO if 'scadenza' in s else NERO, r=18); incolla(L, im, x, 930 + 30 * (1 - k(t, ts)), k(t, ts)); x += im.width + 18

# ---- 1: prima di partire ----
def sez1(t, fondo, L):
    incolla(L, chip('PRIMA DI PARTIRE', 26), 100, 140, k(t, -0.2))
    incolla(L, testo_im('Due date da segnare', F('m9', 58), BIANCO), 100, 200, k(t, -0.1))
    for j, (big, small, f) in enumerate([('16 dicembre 2026', 'si aprono le domande', 'dal sedici'), ('14 gennaio 2027 · ore 18:00', 'scadenza: poi il sistema chiude', 'La scadenza')]):
        ts = tw(1, f, -0.1)
        if t >= ts:
            def fa(big=big, small=small, j=j):
                im = Image.new('RGBA', (820, 150), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                d.rounded_rectangle((0, 0, 819, 149), 24, fill=(GIALLO if j else BIANCO) + (255,))
                d.text((32, 30), big, font=F('m9', 46), fill=NERO); d.text((32, 96), small, font=F('is', 28), fill=(60, 60, 60)); return im
            incolla(L, ombra(cached(('d', j), fa)), 100 - 44 + 60 * (1 - k(t, ts)), 300 + j * 180 - 44, k(t, ts))
    incolla(L, testo_im('Tieni a portata di mano', F('m9', 44), GIALLO), 1010, 210, k(t, tw(1, 'Prima di cominciare', -0.2)))
    y = 290
    for s, f in [('SPID o carta d\'identità elettronica', 'lo SPID'), ('Laurea: ateneo, data, voto', 'i dati della laurea'),
                 ("Ordine: numero e data d'iscrizione", "i dati dell'iscrizione"), ('Periodi di lavoro con date precise', 'e i periodi')]:
        ts = tw(1, f, -0.1)
        if t >= ts:
            im = scheda_im(s, False); incolla(L, im, 1010 + 60 * (1 - k(t, ts)), y, k(t, ts))
        y += 116
    ts = tw(1, 'Il contributo', -0.1)
    if t >= ts:
        im = chip('CONTRIBUTO 15 € AD AZIENDA ZERO  ·  il corso CISL FP è un\'altra cosa', 30, fg=BIANCO, bg=VERDE_S, r=20, padx=34, pady=18)
        incolla(L, ombra(im), W / 2, 860, k(t, ts), centro=True)

# ---- 2: sei tappe ----
SOTTO = ['il concorso', 'con SPID', 'le schede', 'i documenti', '15 €', 'e ricevuta']
def sez2(t, fondo, L):
    incolla(L, chip('IL PERCORSO', 26), 100, 150, k(t, -0.2))
    incolla(L, testo_im('Sei tappe, dall\'inizio alla ricevuta', F('m9', 62), BIANCO), 100, 210, k(t, -0.1))
    d = ImageDraw.Draw(L); xs = [180 + j * 312 for j in range(6)]; y = 560
    tempi = [tw(2, f, -0.1) for f in ['Uno cerchi', 'Due accedi', 'Tre compili', 'Quattro alleghi', 'Cinque paghi', 'Sei invii']]
    for j in range(5):
        a = k(t, tempi[j + 1] - 0.3, 0.5)
        if a > 0: d.line((xs[j] + 100, y, xs[j] + 100 + (312 - 200) * a, y), fill=GIALLO + (255,), width=10)
    for j, x in enumerate(xs):
        on = t >= tempi[j]; s = pop(t, tempi[j]) if on else 0
        def fa(j=j, on=on):
            im = Image.new('RGBA', (200, 200), (0, 0, 0, 0)); dd = ImageDraw.Draw(im)
            dd.ellipse((0, 0, 199, 199), fill=(GIALLO if on else (255, 255, 255)) + (255 if on else 40,))
            dd.text((100, 100), str(j + 1), font=F('m9', 96), fill=NERO if on else (255, 255, 255, 120), anchor='mm'); return im
        incolla(L, cached(('c', j, on), fa), x, y, 1, max(s, 0.85 if not on else s), centro=True)
        a = k(t, tempi[j])
        incolla(L, testo_im(TAPPE[j], F('m9', 40), BIANCO if on else (255, 255, 255, 110)), x - d.textlength(TAPPE[j], font=F('m9', 40)) / 2, y + 120, max(a, 0.35))
        incolla(L, testo_im(SOTTO[j], F('is', 28), (220, 240, 228)), x - d.textlength(SOTTO[j], font=F('is', 28)) / 2, y + 172, a)
    ts = tw(2, 'Le schede da compilare', -0.1)
    if t >= ts: incolla(L, ombra(chip('26 SCHEDE · MOLTE SOLO PER ALCUNI CASI', 34, padx=34, pady=16)), W / 2, 920, k(t, ts), centro=True)

# ---- 25: checklist ----
CHECK = [('Procedura giusta: AZERO/2026/068/CON', 'Ho aperto'), ('Azienda e seconda opzione verificate', 'Ho verificato'),
         ('Requisiti, titoli, servizi, preferenze', 'Ho dichiarato'), ('Allegati caricati e 15 € pagati', 'Ho caricato'), ('Domanda inviata, riepilogo e codice salvati', 'La domanda risulta')]
def sez25(t, fondo, L):
    incolla(L, chip('CHECKLIST FINALE', 26), 140, 140, k(t, -0.2))
    incolla(L, testo_im('Ultimo controllo', F('m9', 64), BIANCO), 140, 200, k(t, -0.1))
    for j, (s, f) in enumerate(CHECK):
        ts = tw(25, f, -0.1); y = 320 + j * 112
        def fa(s=s, on=False):
            im = Image.new('RGBA', (1100, 96), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            d.rounded_rectangle((0, 0, 1099, 95), 20, fill=(255, 255, 255, 245)); d.rounded_rectangle((22, 18, 82, 78), 12, outline=VERDE + (255,), width=5)
            d.text((110, 48), s, font=F('i', 36), fill=NERO, anchor='lm'); return im
        incolla(L, cached(('k', s), fa), 140, y, max(0.45, k(t, ts - 0.4)))
        if t >= ts:
            d = ImageDraw.Draw(L); a = k(t, ts, 0.3)
            p = [(140 + 34, y + 50), (140 + 50, y + 68), (140 + 80, y + 26)]
            if a < 0.5: d.line((p[0], (p[0][0] + (p[1][0] - p[0][0]) * a * 2, p[0][1] + (p[1][1] - p[0][1]) * a * 2)), fill=VERDE + (255,), width=12)
            else: d.line((p[0], p[1], (p[1][0] + (p[2][0] - p[1][0]) * (a - 0.5) * 2, p[1][1] + (p[2][1] - p[1][1]) * (a - 0.5) * 2)), fill=VERDE + (255,), width=12, joint='curve')
    ts = tw(25, 'Se hai spuntato', -0.1)
    if t >= ts: incolla(L, ombra(chip('HAI FINITO!', 64, padx=44, pady=22)), 1560, 520, pop(t, ts), centro=True)
    ts = tw(25, 'Per problemi', -0.1)
    if t >= ts:
        im = chip('Tecnica: assistenza ConcorsiSmart  ·  Regole: Ufficio Concorsi Azienda Zero', 28, fg=BIANCO, bg=VERDE_S, r=18, padx=30, pady=16)
        incolla(L, im, 140, 900, k(t, ts))

# ---- 26: il corso ----
QR = Image.open(P('..', 'pdro-bando-792-volantino', 'qr-corso.png')).convert('RGBA')
def sez26(t, fondo, L, clip):
    fr = clip.frame()
    if fr: fondo.paste(fr)
    velo_sx(L, 230, 1300)
    incolla(L, chip('DA DOVE INIZIO A STUDIARE?', 26), 100, 140, k(t, -0.2))
    incolla(L, testo_im('Il corso online CISL FP per il concorso', F('m9', 60), BIANCO, 980, 1.05), 100, 200, k(t, tw(26, 'La CISL FP', -0.2)))
    for j, (n, s, f) in enumerate([('24', 'moduli', 'ventiquattro'), ('195', 'lezioni', 'centonovantacinque'), ('430', 'simulazioni', 'quattrocentotrenta'), ('12.900', 'domande spiegate', 'dodicimilanovecento')]):
        ts = tw(26, f, -0.1)
        if t >= ts:
            def fa(n=n, s=s):
                im = Image.new('RGBA', (470, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
                d.rounded_rectangle((0, 0, 469, 169), 24, fill=(255, 255, 255, 245)); d.text((30, 18), n, font=F('m9', 84), fill=VERDE); d.text((32, 118), s, font=F('is', 30), fill=GRIGIO); return im
            incolla(L, ombra(cached(('n', n), fa)), 100 + (j % 2) * 500 - 44, 380 + (j // 2) * 200 - 44, k(t, ts))
    ts = tw(26, 'Ed è gratuito', -0.1)
    if t >= ts: incolla(L, chip('GRATIS PER GLI ISCRITTI', 40, padx=34, pady=16), 100, 820, pop(t, ts))
    ts = tw(26, 'Inquadra', -0.2)
    if t >= ts:
        q = QR.resize((380, 380)); box = Image.new('RGBA', (440, 500), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
        d.rounded_rectangle((0, 0, 439, 499), 28, fill=(255, 255, 255, 255)); box.alpha_composite(q, (30, 30))
        d.text((220, 455), 'Chiedi l\'accesso', font=F('m9', 30), fill=NERO, anchor='mm')
        incolla(L, ombra(box), 1380, 560, pop(t, ts), centro=True)

# ---- 0 e 27: avatar ----
def sez0(t, fondo, L, clip, av):
    fr = clip.frame()
    if fr: fondo.paste(fr)
    velo_sx(L, 225, 1250)
    a = av.frame() if t >= 0 else av.last
    if a is None: a = av.frame()
    if a: L.alpha_composite(a, (AV_X, AV_Y))
    incolla(L, chip('CONCORSO AZIENDA ZERO', 26), 100, 170, k(t, -0.4))
    n = int(792 * ease((t + 0.3) / 2.2)); s = testo_im(str(max(n, 0)), F('m9', 250), GIALLO)
    incolla(L, s, 90, 230, k(t, -0.4))
    incolla(L, testo_im('POSTI DA INFERMIERE', F('m9', 74), BIANCO), 100, 520, k(t, 0.6))
    incolla(L, testo_im('Come fare la domanda, passo dopo passo', F('is', 40), (225, 245, 232)), 104, 620, k(t, 1.2))
    ts = tw(0, 'a tempo pieno', -0.1)
    incolla(L, chip('TEMPO PIENO E INDETERMINATO · TUTTO IL VENETO', 26, fg=BIANCO, bg=VERDE, r=16), 100, 720, k(t, ts))
    incolla(L, chip('SCADENZA 14 GENNAIO 2027 · ORE 18:00', 30, r=16, padx=28, pady=14), 100, 790, k(t, ts + 0.6))
    ts = tw(0, 'schermata dopo schermata', -0.1)
    if t >= ts: incolla(L, testo_im('Ti accompagno in tutte le 26 schede', F('i', 34), BIANCO), 104, 900, k(t, ts))

CONTATTI = [('AOUP Padova', [('Achille Pagliaro', '391 127 1018'), ('Giovanna Vullo', '389 928 5301')]),
            ('ULSS 6 Euganea e IOV', [('Fabio Turato', '335 686 5715'), ('Brenda Bergo', '339 313 5967'), ('Emiliano Bedon', '346 743 0752'), ('Alessandro Piovan', '335 746 9671')]),
            ('ULSS 5 Polesana', [('Carlo Cogo', '335 109 9506')])]
def tabellone():
    def fa():
        w, h = 860, 760; im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=(255, 255, 255, 250))
        d.rounded_rectangle((0, 0, w - 1, 96), 30, fill=VERDE + (255,)); d.rectangle((0, 60, w - 1, 96), fill=VERDE + (255,))
        d.text((36, 48), 'SCRIVICI SU WHATSAPP', font=F('m9', 40), fill=BIANCO, anchor='lm')
        y = 122
        for ter, pers in CONTATTI:
            d.text((36, y), ter.upper(), font=F('m9', 26), fill=VERDE); y += 42
            for j, (nn, num) in enumerate(pers):
                x = 36 + (j % 2) * 420
                d.text((x, y), nn, font=F('is', 28), fill=GRIGIO); d.text((x, y + 34), num, font=F('m9', 34), fill=NERO)
                if j % 2 == 1 or j == len(pers) - 1: y += 84
            y += 10
        d.rounded_rectangle((24, h - 86, w - 24, h - 24), 18, fill=GIALLO + (255,))
        d.text((w / 2, h - 55), 'fp.padova.rovigo@cisl.it', font=F('m9', 34), fill=NERO, anchor='mm'); return im
    return cached('tab', fa)
def sez27(t, fondo, L, clip, av):
    fr = clip.frame()
    if fr: fondo.paste(fr)
    velo_sx(L, 230, 1250)
    fine = VJ[27]['durata']
    a = av.frame() if t <= fine + 0.2 else av.last
    if a:
        al = 1 - k(t, fine + 0.6, 1.2)
        if al > 0: incolla(L, a, AV_X, AV_Y, al)
    tt = tw(27, 'Trovi i numeri', -0.2)
    if t < tt + 0.3:
        incolla(L, chip('HAI UN DUBBIO?', 28), 100, 200, k(t, -0.2) * (1 - k(t, tt)))
        incolla(L, testo_im('Scrivici: siamo qui per questo', F('m9', 64), BIANCO, 900, 1.05), 100, 270, k(t, 0) * (1 - k(t, tt)))
    if t >= tt: incolla(L, ombra(tabellone()), 100 - 44, 150 - 44 + 40 * (1 - k(t, tt)), k(t, tt, 0.5))
    ts = tw(27, 'Condividi', -0.1)
    if t >= ts and t < tw(27, 'CISL FP Padova', -0.2):
        incolla(L, chip('CONDIVIDI CON UN COLLEGA', 30, padx=28, pady=14), 100, 950, k(t, ts))
    ts = tw(27, 'CISL FP Padova', -0.2)
    if t >= ts: incolla(L, chip('CISL FP PADOVA ROVIGO · AL TUO FIANCO, PRIMA ANCORA DEL PRIMO GIORNO', 26, fg=BIANCO, bg=VERDE_S, r=16, padx=26, pady=14), 100, 950, k(t, ts))

# ---- intermezzo di tappa ----
def bump(i, t, fondo, L, clip):
    n, nome, sotto, _ = BUMP[i]
    fr = clip.frame()
    if fr: fondo.paste(fr)
    velo_sx(L, 200, 1200)
    incolla(L, chip(f'TAPPA {n} DI 6', 34, padx=28, pady=14), 110 - 60 * (1 - k(t, 0.1)), 330, k(t, 0.1))
    incolla(L, testo_im(nome, F('m9', 190), BIANCO), 96, 400, k(t, 0.35), s=0.9 + 0.1 * k(t, 0.35, 0.6))
    incolla(L, testo_im(sotto, F('is', 44), (230, 248, 236)), 110, 640, k(t, 0.8))

# ---------------- render ----------------
SPECIALI = {0: sez0, 1: sez1, 2: sez2, 10: sez10, 25: sez25, 26: sez26, 27: sez27}
CLIP_SEZ = {0: 1, 26: 4, 27: 8}
def disegna(p, tl, risorse):
    i = p['sez']; L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if p['tipo'] == 'bump':
        fondo = Image.new('RGB', (W, H)); bump(i, tl, fondo, L, risorse['clip']); chip_t = False; t_glob = p['t0'] + tl
    else:
        t = tl - p['lead']; t_glob = p['t0'] + tl; fondo = fondo_verde(); chip_t = i not in (0, 27)
        if i in (0, 27): SPECIALI[i](t, fondo, L, risorse['clip'], risorse['av'])
        elif i == 26: sez26(t, fondo, L, risorse['clip'])
        elif i in SPECIALI: SPECIALI[i](t, fondo, L)
        else: sez_std(i, t, fondo, L)
    testata(L, t_glob, i, chip_t)
    fr = fondo.convert('RGBA'); fr.alpha_composite(L)
    # dissolvenza d'ingresso dei pezzi
    a = min(1, tl / 0.25)
    if p['n'] == 0: a = min(1, tl / 0.6)
    if p['n'] == len(PEZZI) - 1: a = min(a, (p['dur'] - tl) / 1.0)
    if a < 1: fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr, max(a, 0))
    return fr.convert('RGB')

def risorse_di(p, ante=False):
    r = {}
    if p['tipo'] == 'bump': r['clip'] = clip_flusso(BUMP[p['sez']][3])
    elif p['sez'] in CLIP_SEZ: r['clip'] = clip_flusso(CLIP_SEZ[p['sez']])
    if p['tipo'] == 'sez' and p['sez'] in (0, 27): r['av'] = avatar_flusso('apertura.webm' if p['sez'] == 0 else 'chiusura.webm')
    return r

def rendi_pezzo(n):
    p = PEZZI[n]; out = os.path.join(LAV, f'pezzo_{n:02d}.mp4')
    nf = int(round(p['dur'] * FPS)); r = risorse_di(p)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    for fi in range(nf):
        tl = fi / FPS
        if p['tipo'] == 'sez' and p['sez'] in (0, 27) and tl < p['lead']:   # avatar fermo prima che parli
            if r['av'].last is None: r['av'].frame()
            r['av']._hold = True
        enc.stdin.write(disegna(p, tl, _Ferma(r, p, tl)).tobytes())
    enc.stdin.close(); enc.wait()
    for x in r.values(): x.chiudi()
    return n, nf

class _Ferma(dict):
    """l'avatar non avanza finché la voce non parte"""
    def __init__(s, r, p, tl):
        super().__init__(r)
        if 'av' in r and tl < p.get('lead', 0): s['av'] = _AvFermo(r['av'])
class _AvFermo:
    def __init__(s, av): s.av = av; s.last = av.last
    def frame(s): return s.av.last

def anteprima(sezioni):
    for i in sezioni:
        for p in [p for p in PEZZI if p['sez'] == i]:
            r = risorse_di(p)
            for j, fr in enumerate((0.15, 0.45, 0.8, 0.97)):
                tl = p['dur'] * fr
                for x in r.values():   # porta i flussi avanti di qualche fotogramma
                    for _ in range(3): x.frame()
                disegna(p, tl, r).resize((960, 540)).save(os.path.join(LAV, f'ante_{i:02d}_{p["tipo"]}_{j}.jpg'), quality=85)
            for x in r.values(): x.chiudi()

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'prepara': prepara()
    elif cmd == 'anteprima': anteprima([int(x) for x in sys.argv[2:]])
    elif cmd == 'rendi':
        np_ = int(sys.argv[2]) if len(sys.argv) > 2 else 4
        solo = [int(x) for x in sys.argv[3:]] or list(range(len(PEZZI)))
        ordine = sorted(solo, key=lambda n: -PEZZI[n]['dur'])
        with Pool(np_) as pool:
            for n, nf in pool.imap_unordered(rendi_pezzo, ordine): print('pezzo', n, nf, flush=True)
        json.dump({'pezzi': PEZZI, 'durata': DUR}, open(os.path.join(LAV, 'tempi.json'), 'w'), indent=1)
    elif cmd == 'tempi':
        print(f'{DUR:.1f} s, {len(PEZZI)} pezzi')
        json.dump({'pezzi': PEZZI, 'durata': DUR}, open(os.path.join(LAV, 'tempi.json'), 'w'), indent=1)
