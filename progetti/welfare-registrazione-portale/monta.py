"""Montaggio «Welfare 2026: registrati e usa i tuoi 350 euro», PROVINCIALE, senza avatar (voce Luca su Higgsfield), 9:16.
    python3 voce.py; python3 monta.py [anteprima]; python3 mixa.py  ->  output/Welfare_registrazione_provinciale.mp4
Dieci scene: cinque su clip Higgsfield (1 e 10 Seedance, 4, 6, 8 Grok) e cinque su tinta, tutte con grafica PIL."""
import math, os, subprocess, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
W, H, FPS = 1080, 1920, 30
ANTE = 'anteprima' in sys.argv
os.makedirs(P('output'), exist_ok=True); os.makedirs(P('lavoro'), exist_ok=True)
N = 10
GAP, INTRO, CODA = 0.35, 0.4, 4.5
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
SC = []; t = INTRO
for i in range(1, N + 1):
    d = dur(P('voce', f's{i}.wav')); SC.append((t, t + d)); t += d + GAP
DUR = SC[-1][1] + CODA
T350 = SC[0][0] + 6.4
VIS = [(0 if i == 0 else SC[i][0] - GAP / 2, SC[i + 1][0] - GAP / 2 if i < N - 1 else DUR) for i in range(N)]


# ---------- font ----------
FD = P('lavoro', 'font'); os.makedirs(FD, exist_ok=True)
def _mont(w):
    p = f'{FD}/m{w}.ttf'
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont
        f = TTFont(P('..', 'strumenti', 'leggende', 'font', f'montserrat-latin-{w}-normal.woff2')); f.flavor = None; f.save(p)
    return p
_cache = {}
def F(k, px):
    key = (k, int(px))
    if key not in _cache:
        path = {'m8': _mont('800'), 'm9': _mont('900'), 'i': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                'im': '/usr/share/fonts/opentype/inter/Inter-Medium.otf'}[k]
        _cache[key] = ImageFont.truetype(path, int(px))
    return _cache[key]

VERDE, VERDE_S, GIALLO, BIANCO, NERO = (0, 122, 58), (0, 70, 38), (255, 204, 0), (255, 255, 255), (20, 22, 26)
BLU, BLU_S, ROSSO, GRIGIO = (27, 58, 140), (12, 26, 70), (214, 40, 40), (120, 128, 138)

ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def k(t, t0, d=0.35): return ease((t - t0) / d)
def pop(t, t0, d=0.3):
    x = (t - t0) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return ease(x / 0.6) * 1.12 if x < 0.6 else 1.12 - 0.12 * ease((x - 0.6) / 0.4)

def incolla(layer, im, cx, cy, s=1.0, alfa=1.0):
    if s <= 0.01 or alfa <= 0.01: return
    w, h = max(2, int(im.width * s)), max(2, int(im.height * s))
    t = im.resize((w, h), Image.LANCZOS) if (w, h) != im.size else im
    if alfa < 1: t = t.copy(); t.putalpha(t.getchannel('A').point(lambda v: int(v * alfa)))
    layer.alpha_composite(t, (int(cx - w / 2), int(cy - h / 2)))

def scritta(testo, f, fill, stroke=0, sf=NERO, pad=10):
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    bb = d0.textbbox((0, 0), testo, font=f, stroke_width=stroke)
    im = Image.new('RGBA', (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), testo, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf)
    return im

def etichetta(testo, px, fg=NERO, bg=GIALLO, rot=-3, padx=34, pady=18):
    s = scritta(testo, F('m9', px), fg, pad=0)
    im = Image.new('RGBA', (s.width + 2 * padx, s.height + 2 * pady), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 14, fill=bg + (255,))
    im.alpha_composite(s, (padx, pady))
    return im.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else im

def ombra(im, r=18, alfa=110, off=(0, 14)):
    o = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0))
    m = im.getchannel('A').point(lambda v: alfa if v > 10 else 0)
    o.paste((0, 0, 0, 255), (2 * r + off[0], 2 * r + off[1]), m)
    o = o.filter(ImageFilter.GaussianBlur(r)); o.alpha_composite(im, (2 * r, 2 * r)); return o

# ---------- testata fissa ----------
_LG = Image.open(P('..', 'pdro-mobilitazione-schiavonia-14-dicembre', 'allegati', 'logo_cisl_fp_pdro.png')).convert('RGBA')
_LG = _LG.resize((280, round(280 * _LG.height / _LG.width)), Image.LANCZOS)
LOGO = Image.new('RGBA', (_LG.width + 40, _LG.height + 28), (0, 0, 0, 0))
ImageDraw.Draw(LOGO).rounded_rectangle((0, 0, LOGO.width - 1, LOGO.height - 1), 18, fill=(255, 255, 255, 240))
LOGO.alpha_composite(_LG, (20, 14))

def testata(layer, t):
    layer.alpha_composite(LOGO, (40, 48))
    d = ImageDraw.Draw(layer)
    s = 'WELFARE 2026 · PADOVA ROVIGO'; f = F('m9', 26); w = d.textlength(s, font=f); yc = 48 + LOGO.height / 2
    d.rounded_rectangle((W - 60 - w - 36, yc - 25, W - 60, yc + 25), 25, fill=NERO + (230,))
    d.text((W - 60 - w - 18, yc), s, font=f, fill=GIALLO, anchor='lm')
    # barra di avanzamento
    yb = 48 + LOGO.height + 18
    d.rounded_rectangle((40, yb, W - 40, yb + 10), 5, fill=(255, 255, 255, 90))
    d.rounded_rectangle((40, yb, 40 + (W - 80) * min(t / DUR, 1), yb + 10), 5, fill=GIALLO + (255,))


# ---------- sottotitoli ----------
PARLATO = [
    'Fine turno. Sul telefono arriva una mail: «Partenza piano welfare 2026». Dentro ci sono 350 euro per te. Ecco come prenderli, passo dopo passo.',
    'Apri il portale: sssregioneveneto.welfare.it. Senza www davanti. La prima volta, clicca su «Registrati al Welfare Aziendale».',
    'Ti servono due cose. Una mail attiva, ma non Libero, Inwind o Virgilio. E il tuo cellulare, per il codice di sicurezza.',
    'Compila il modulo: nome, cognome, data di nascita e codice fiscale. Poi la mail e la password, ciascuna scritta due volte.',
    'Spunta «Non sono un robot», accetta i consensi, e premi «Registrati».',
    'Ora conferma la mail con il link che ti arriva: se non la trovi, guarda nello spam. Torna al portale, aggiungi il numero di cellulare, ed entra con mail, password e il codice che ricevi per SMS. Quel codice non va mai dato a nessuno.',
    'Sei dentro! A sinistra vedi «I miei crediti». Apri «Buoni acquisto», scegli il buono e l\'importo, e premi «Ordina ora». Poi «Completa ordine», ed «Effettua ordine». Il tuo buono lo ritrovi in «Ordini».',
    'Spesa, libri, regali, in negozio o online: hai tempo fino al 30 novembre 2027.',
    'Ti sei bloccato? In alto a destra c\'è il pulsante «Assistenza». Password dimenticata? Clicca «Non ricordi le credenziali?». La risposta arriva alla mail che hai indicato.',
    'E se ti serve una mano, ci siamo noi. Chiama il tuo delegato CISL FP: trovi i numeri qui sotto.',
]
def pezzi_sub():
    out = []
    for (a, b), s in zip(SC, PARLATO):
        pz, r = [], ''
        for p in s.split():
            q = (r + ' ' + p).strip()
            if len(q) > 30 and r: pz.append(r); r = p
            else: r = q
            if r.endswith(('.', ',', ':', '?', '!', '»')) and len(r) > 16: pz.append(r); r = ''
        if r: pz.append(r)
        tot = sum(len(x) + 4 for x in pz); tt = a
        for x in pz:
            d = (b - a) * (len(x) + 4) / tot; out.append((tt, tt + d, x)); tt += d
    return out
SUB = pezzi_sub()
def sottotitolo(layer, t):
    for a, b, s in SUB:
        if a <= t < b:
            im = scritta(s, F('m9', 46), BIANCO, stroke=7, sf=NERO)
            layer.alpha_composite(im, (int(W / 2 - im.width / 2), 1650)); return

# ---------- fondi ----------
def gradiente(c1, c2):
    a = np.linspace(0, 1, H)[:, None, None]
    g = (np.array(c1)[None, None] * (1 - a) + np.array(c2)[None, None] * a).repeat(W, 1)
    return Image.fromarray(g.astype(np.uint8), 'RGB')
G_VERDE, G_BLU, G_NOTTE = gradiente((0, 96, 48), (0, 36, 22)), gradiente((30, 64, 150), (10, 20, 60)), gradiente((26, 30, 48), (8, 10, 18))

class Clip:
    """Clip a 1080x1920, rallentata fino a `durata` (al massimo 1,6 volte), poi fermo immagine."""
    def __init__(self, src, durata, extra='eq=brightness=-0.05'):
        k_ = max(1.0, min(durata / dur(src), 1.6))
        vf = (f'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setpts={k_}*PTS,fps={FPS},'
              f'tpad=stop_mode=clone:stop_duration={durata}' + (',' + extra if extra else ''))
        self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-i', src, '-vf', vf, '-t', f'{durata + 0.5}', '-f', 'rawvideo',
                                   '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); self.last = None
    def frame(self):
        buf = self.p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: self.last = Image.frombuffer('RGB', (W, H), buf).copy()
        return self.last.copy() if self.last else Image.new('RGB', (W, H), NERO)
    def chiudi(self): self.p.stdout.close(); self.p.wait()

def velo(L, y0, y1, a=150):
    """fascia scura sfumata per far leggere le scritte sopra le clip"""
    g = np.zeros((y1 - y0, 1), np.uint8); n = y1 - y0
    for y in range(n): g[y, 0] = int(a * min(1, y / 120, (n - y) / 120))
    m = Image.fromarray(g.repeat(W, 1), 'L'); v = Image.new('RGBA', (W, n), (0, 0, 0, 255)); v.putalpha(m)
    L.alpha_composite(v, (0, y0))

def scheda(w, h, fill=(255, 255, 255, 250), r=30):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); ImageDraw.Draw(im).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=fill); return im

def spunta(d, x, y, s, c=VERDE, w=10):
    d.line((x, y + s * 0.5, x + s * 0.38, y + s * 0.85, x + s, y + s * 0.1), fill=c + (255,), width=w, joint='curve')

def mano(x, y, s=1.0):
    """puntatore a mano stilizzato: cerchio con anello"""
    im = Image.new('RGBA', (120, 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((30, 30, 90, 90), fill=(255, 255, 255, 235), outline=NERO + (255,), width=6)
    d.ellipse((50, 50, 70, 70), fill=NERO + (255,)); return im

# ---------- oggetti ----------
def notifica(w=640):
    im = scheda(w, 200, r=34); d = ImageDraw.Draw(im)
    d.rounded_rectangle((26, 30, 96, 100), 18, fill=VERDE + (255,))
    d.rectangle((40, 50, 82, 80), outline=BIANCO, width=4); d.line((40, 50, 61, 68, 82, 50), fill=BIANCO, width=4)
    d.text((116, 30), 'Posta · adesso', font=F('im', 24), fill=GRIGIO)
    d.text((116, 64), 'Partenza piano welfare 2026', font=F('i', 30), fill=NERO)
    d.text((116, 108), 'Il tuo credito welfare è attivo', font=F('im', 26), fill=(60, 66, 76))
    d.text((26, 154), '1 nuovo messaggio', font=F('i', 24), fill=VERDE)
    return im

URL = 'sssregioneveneto.welfare.it'
def browser(n_car, bottone=0.0, premuto=False):
    w, h = 960, 900
    im = scheda(w, h, r=30); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 120), 30, fill=(236, 240, 246, 255)); d.rectangle((0, 90, w - 1, 120), fill=(236, 240, 246, 255))
    for i, c in enumerate([(237, 95, 86), (245, 190, 79), (98, 197, 84)]): d.ellipse((28 + i * 38, 46, 52 + i * 38, 70), fill=c)
    d.rounded_rectangle((150, 30, w - 30, 92), 31, fill=(255, 255, 255, 255), outline=(200, 206, 214), width=3)
    s = URL[:n_car]; d.text((190, 61), s, font=F('i', 36), fill=NERO, anchor='lm')
    if n_car < len(URL) or (int(n_car * 3) % 2 == 0): 
        x = 190 + d.textlength(s, font=F('i', 36)); d.line((x + 4, 40, x + 4, 82), fill=BLU + (255,), width=4)
    d.text((w / 2, 230), 'Welfare Aziendale', font=F('m9', 60), fill=BLU_S, anchor='mm')
    d.text((w / 2, 300), 'Servizio Sanitario Regionale', font=F('im', 34), fill=GRIGIO, anchor='mm')
    for i, lab in enumerate(['Email', 'Password']):
        y = 380 + i * 120
        d.rounded_rectangle((120, y, w - 120, y + 90), 18, fill=(246, 248, 251, 255), outline=(214, 219, 226), width=3)
        d.text((150, y + 45), lab, font=F('im', 32), fill=(150, 156, 166), anchor='lm')
    if bottone > 0:
        sc = 0.96 if premuto else 1.0
        bw, bh = 740 * sc, 110 * sc; cx, cy = w / 2, 720
        d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 55, fill=GIALLO + (int(255 * bottone),))
        d.text((cx, cy), 'Registrati al Welfare Aziendale', font=F('m9', int(38 * sc)), fill=NERO + (int(255 * bottone),), anchor='mm')
    return im

def carta_mail():
    im = scheda(880, 420); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 50, 200, 160), 16, fill=VERDE + (255,)); d.line((40, 52, 120, 115, 200, 52), fill=BIANCO, width=8)
    d.text((240, 60), 'Una mail attiva', font=F('m9', 54), fill=NERO)
    d.text((240, 130), 'personale o di lavoro', font=F('im', 36), fill=GRIGIO)
    for i, s in enumerate(['@libero', '@inwind', '@virgilio']):
        x = 40 + i * 275; d.rounded_rectangle((x, 250, x + 250, 340), 20, fill=(255, 236, 236, 255))
        d.text((x + 125, 295), s, font=F('m9', 38), fill=ROSSO, anchor='mm'); d.line((x + 18, 295, x + 232, 295), fill=ROSSO, width=6)
    d.text((440, 385), 'non vanno bene', font=F('i', 30), fill=ROSSO, anchor='mm')
    return im

def carta_cell():
    im = scheda(880, 300); d = ImageDraw.Draw(im)
    d.rounded_rectangle((70, 40, 170, 230), 20, fill=NERO + (255,)); d.rounded_rectangle((82, 60, 158, 200), 8, fill=(120, 200, 150, 255))
    d.text((240, 60), 'Il tuo cellulare', font=F('m9', 54), fill=NERO)
    d.text((240, 140), 'per il codice di sicurezza', font=F('im', 36), fill=GRIGIO)
    d.rounded_rectangle((240, 200, 560, 262), 31, fill=(232, 244, 236, 255)); d.text((400, 231), 'SMS · OTP', font=F('m9', 32), fill=VERDE, anchor='mm')
    return im

CAMPI = [('Nome', 'Maria'), ('Cognome', 'Rossi'), ('Data di nascita', '12/04/1980'), ('Codice fiscale', 'RSSMRA80D52G224X'),
         ('Email', 'maria.rossi@…'), ('Ripeti email', 'maria.rossi@…'), ('Password', '••••••••••'), ('Ripeti password', '••••••••••')]
def modulo(frac):
    w, h = 900, 1180
    im = scheda(w, h); d = ImageDraw.Draw(im)
    d.text((50, 40), 'Registrazione', font=F('m9', 52), fill=BLU_S)
    n = frac * len(CAMPI)
    for i, (lab, val) in enumerate(CAMPI):
        y = 130 + i * 128 + (20 if i >= 4 else 0)
        if i == 4: d.line((50, y - 18, w - 50, y - 18), fill=(225, 228, 232), width=3)
        d.text((50, y), lab, font=F('i', 28), fill=GRIGIO)
        on = n > i
        d.rounded_rectangle((50, y + 40, w - 50, y + 110), 14, fill=(246, 248, 251, 255), outline=(VERDE if on else (214, 219, 226)), width=4 if on else 3)
        if on:
            k_ = min(1, n - i); v = val[:max(1, int(len(val) * k_))]
            d.text((76, y + 75), v, font=F('i', 34), fill=NERO, anchor='lm')
            if k_ >= 1: spunta(d, w - 110, y + 55, 40, w=7)
    return im

def robot(t, a):
    w, h = 900, 760
    im = scheda(w, h); d = ImageDraw.Draw(im)
    c1, c2, c3, bt = a + 0.5, a + 1.9, a + 2.5, a + 3.7
    d.rounded_rectangle((50, 50, w - 50, 210), 16, fill=(248, 249, 250, 255), outline=(212, 216, 222), width=3)
    d.rounded_rectangle((90, 95, 160, 165), 8, fill=BIANCO + (255,), outline=(150, 156, 166), width=4)
    if t > c1: spunta(d, 98, 104, 54, w=9)
    d.text((190, 130), 'Non sono un robot', font=F('i', 40), fill=NERO, anchor='lm')
    for i, (s, tc) in enumerate([('Accetto il trattamento dei dati', c2), ('Accetto le condizioni del servizio', c3)]):
        y = 270 + i * 110
        d.rounded_rectangle((60, y, 120, y + 60), 10, fill=(VERDE if t > tc else BIANCO) + (255,), outline=(150, 156, 166), width=4)
        if t > tc: spunta(d, 70, y + 10, 40, c=BIANCO, w=7)
        d.text((150, y + 30), s, font=F('i', 34), fill=(60, 66, 76), anchor='lm')
    pr = bt <= t < bt + 0.25; sc = 0.95 if pr else 1.0
    cx, cy, bw, bh = w / 2, 620, 560 * sc, 120 * sc
    d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 60, fill=(VERDE if t > bt else BLU) + (255,))
    d.text((cx, cy), 'Fatto!' if t > bt + 0.25 else 'Registrati', font=F('m9', 50), fill=BIANCO, anchor='mm')
    return im

def passo(n, testo, sotto, c=VERDE):
    w = 900; im = scheda(w, 190, r=28); d = ImageDraw.Draw(im)
    d.ellipse((30, 35, 150, 155), fill=c + (255,)); d.text((90, 95), str(n), font=F('m9', 66), fill=BIANCO, anchor='mm')
    d.text((180, 52), testo, font=F('m9', 46), fill=NERO); d.text((180, 118), sotto, font=F('im', 32), fill=GRIGIO)
    return im

def lucchetto():
    im = Image.new('RGBA', (220, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.arc((40, 10, 180, 150), 180, 360, fill=GIALLO + (255,), width=26); d.rectangle((40, 80, 66, 120), fill=GIALLO + (255,)); d.rectangle((154, 80, 180, 120), fill=GIALLO + (255,))
    d.rounded_rectangle((10, 110, 210, 255), 26, fill=GIALLO + (255,)); d.ellipse((92, 150, 128, 186), fill=NERO + (255,)); d.rectangle((103, 175, 117, 220), fill=NERO + (255,))
    return im

PERCORSO = ['I miei crediti', 'Buoni acquisto', 'Buono e importo', 'Ordina ora', 'Completa ordine', 'Effettua ordine', 'Ordini']
def percorso(n_on):
    w, h = 900, 1180
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, s in enumerate(PERCORSO):
        y = 20 + i * 165; on = i < n_on; cur = i == n_on - 1
        if i: d.line((w / 2, y - 55, w / 2, y), fill=(GIALLO if on else (255, 255, 255, 90)), width=10)
        f = (GIALLO + (255,)) if cur else ((255, 255, 255, 250) if on else (255, 255, 255, 60))
        d.rounded_rectangle((90, y, w - 90, y + 110), 55, fill=f)
        d.text((w / 2, y + 55), s, font=F('m9', 46),
               fill=NERO if on else (255, 255, 255, 200), anchor='mm')
    return im

def clessidra(frac):
    w, h = 300, 460
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 30), 12, fill=(200, 160, 90, 255)); d.rounded_rectangle((0, h - 31, w - 1, h - 1), 12, fill=(200, 160, 90, 255))
    d.polygon([(30, 38), (w - 30, 38), (w / 2 + 14, h / 2), (w / 2 - 14, h / 2)], outline=(255, 255, 255, 220), fill=(255, 255, 255, 50))
    d.polygon([(w / 2 - 14, h / 2), (w / 2 + 14, h / 2), (w - 30, h - 38), (30, h - 38)], outline=(255, 255, 255, 220), fill=(255, 255, 255, 50))
    yt = 38 + (h / 2 - 38) * frac
    if frac < 1:
        xl = 30 + (w / 2 - 14 - 30) * (yt - 38) / (h / 2 - 38); d.polygon([(xl, yt), (w - xl, yt), (w / 2 + 14, h / 2), (w / 2 - 14, h / 2)], fill=GIALLO + (255,))
    yb = h - 38 - (h / 2 - 60) * frac; xl = w / 2 - 14 - (w / 2 - 14 - 30) * (yb - h / 2) / (h / 2 - 38)
    d.polygon([(xl, yb), (w - xl, yb), (w - 30, h - 38), (30, h - 38)], fill=GIALLO + (255,))
    if frac < 1: d.line((w / 2, h / 2, w / 2, yb), fill=GIALLO + (255,), width=5)
    return im

def pagina_login(t, a):
    w, h = 960, 820
    im = scheda(w, h, r=30); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 140), 30, fill=(236, 240, 246, 255)); d.rectangle((0, 110, w - 1, 140), fill=(236, 240, 246, 255))
    d.text((40, 70), 'Welfare SSR', font=F('m9', 44), fill=BLU_S, anchor='lm')
    pul = 1 + 0.06 * math.sin((t - a) * 7) if t > a + 0.8 else 1
    bw, bh = 300 * pul, 80 * pul; cx, cy = w - 200, 70
    d.rounded_rectangle((cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2), 40, fill=(GIALLO if t > a + 0.8 else BLU) + (255,))
    d.text((cx, cy), 'Assistenza', font=F('m9', 38), fill=NERO if t > a + 0.8 else BIANCO, anchor='mm')
    for i, lab in enumerate(['Email', 'Password']):
        y = 220 + i * 120
        d.rounded_rectangle((120, y, w - 120, y + 90), 18, fill=(246, 248, 251, 255), outline=(214, 219, 226), width=3)
        d.text((150, y + 45), lab, font=F('im', 32), fill=(150, 156, 166), anchor='lm')
    d.rounded_rectangle((120, 470, w - 120, 570), 50, fill=BLU + (255,)); d.text((w / 2, 520), 'Accedi', font=F('m9', 42), fill=BIANCO, anchor='mm')
    on = t > a + 4.6
    d.text((w / 2, 650), 'Non ricordi le credenziali?', font=F('i', 38), fill=(VERDE if on else BLU), anchor='mm')
    if on: tw = d.textlength('Non ricordi le credenziali?', font=F('i', 38)); d.line((w / 2 - tw / 2, 678, w / 2 + tw / 2, 678), fill=VERDE + (255,), width=5)
    return im

TERRITORI = [  # metodo/REFERENTI-CISL-FP.md
    ('AOUP Padova', [('Achille Pagliaro', '391 127 1018'), ('Giovanna Vullo', '389 928 5301')], 'cisl.fp@aopd.veneto.it'),
    ('ULSS 6 Euganea', [('Fabio Turato', '335 686 5715'), ('Brenda Bergo', '339 313 5967'),
                        ('Emiliano Bedon', '346 743 0752'), ('Alessandro Piovan', '335 746 9671')], None),
    ('ULSS 5 Polesana', [('Carlo Cogo', '335 109 9506')], None),
    ('IOV', [('Fabio Turato', '335 686 5715')], None),
]
def scheda_contatti():
    w, h = 960, 945
    im = scheda(w, h); d = ImageDraw.Draw(im)
    d.text((44, 36), 'IL TUO DELEGATO CISL FP', font=F('m9', 44), fill=VERDE)
    y = 112
    for nome, persone, mail in TERRITORI:
        d.rounded_rectangle((30, y, w - 30, y + 50), 14, fill=(232, 244, 236, 255))
        d.text((50, y + 25), nome, font=F('m9', 32), fill=VERDE_S, anchor='lm'); y += 62
        for n, num in persone:
            d.text((50, y + 22), n, font=F('i', 32), fill=(70, 78, 86), anchor='lm')
            d.text((w - 50, y + 22), num, font=F('m9', 38), fill=NERO, anchor='rm'); y += 50
        if mail: d.text((50, y + 20), mail, font=F('m9', 32), fill=VERDE, anchor='lm'); y += 50
        y += 14
    d.line((44, y + 4, w - 44, y + 4), fill=(225, 228, 232), width=3)
    d.text((w / 2, y + 50), 'fp.padova.rovigo@cisl.it', font=F('m9', 40), fill=VERDE, anchor='mm')
    return im

NOTIF, CMAIL, CCELL, LUCC, CONTATTI = notifica(), carta_mail(), carta_cell(), lucchetto(), scheda_contatti()
PASSI6 = [passo(1, 'Conferma la mail', 'con il link · guarda nello spam'), passo(2, 'Aggiungi il cellulare', 'sulla pagina di accesso'),
          passo(3, 'Entra con il codice', 'mail + password + SMS')]
_cache_mod = {}

# ---------- scene ----------
def s1(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 160, 820, 120)
    incolla(L, ombra(NOTIF), W / 2, 420, pop(t, a + 0.9) * 0.95)
    incolla(L, etichetta('350 €', 140, fg=BIANCO, bg=VERDE, rot=4, padx=40), W / 2, 680, pop(t, T350))
    if t > a + 8.6:
        velo(L, 1150, 1600, 140)
        incolla(L, etichetta('COME PRENDERLI', 56, rot=-3), W / 2, 1330, pop(t, a + 8.6))
        incolla(L, etichetta('PASSO DOPO PASSO', 44, fg=BIANCO, bg=NERO, rot=2), W / 2, 1460, pop(t, a + 9.1))
    sottotitolo(L, t)

def s2(t, a, b, fondo, L):
    fondo.paste(G_BLU)
    n = int(len(URL) * min(1, max(0, (t - a - 0.4) / 2.6))); n = n if n < len(URL) else len(URL)
    tb = a + 6.6
    br = browser(n, bottone=k(t, tb, 0.3), premuto=tb + 1.6 <= t < tb + 1.9)
    incolla(L, ombra(br), W / 2, 900, pop(t, a, 0.4) * 0.98)
    incolla(L, etichetta('PASSO 1 · IL PORTALE', 44, fg=BIANCO, bg=NERO, rot=-2), W / 2, 330, pop(t, a + 0.2))
    if a + 3.3 < t:
        x = etichetta('SENZA  www', 50, fg=BIANCO, bg=ROSSO, rot=4); incolla(L, x, W / 2, 1440, pop(t, a + 3.3))
    if t > tb + 0.8: incolla(L, mano(0, 0), 900 + 40 * (1 - k(t, tb + 0.8, 0.8)), 1180 + 60 * (1 - k(t, tb + 0.8, 0.8)), 1.3)
    sottotitolo(L, t)

def s3(t, a, b, fondo, L):
    fondo.paste(G_VERDE)
    incolla(L, etichetta('TI SERVONO DUE COSE', 58, rot=-3), W / 2, 330, pop(t, a))
    incolla(L, ombra(CMAIL), W / 2, 700, pop(t, a + 0.9, 0.4))
    incolla(L, ombra(CCELL), W / 2, 1160, pop(t, a + (b - a) * 0.66, 0.4))
    sottotitolo(L, t)

def s4(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame())
    fr = min(1, max(0, (t - a - 0.3) / (b - a - 0.8)))
    key = round(fr * 80)
    if key not in _cache_mod: _cache_mod[key] = ombra(modulo(key / 80))
    incolla(L, _cache_mod[key], W / 2, 1010, pop(t, a, 0.4) * 0.92)
    incolla(L, etichetta('PASSO 2 · IL MODULO', 44, fg=BIANCO, bg=NERO, rot=-2), W / 2, 330, pop(t, a + 0.2))
    sottotitolo(L, t)

def s5(t, a, b, fondo, L):
    fondo.paste(G_BLU)
    incolla(L, etichetta('PASSO 3 · CONFERMA', 44, fg=BIANCO, bg=NERO, rot=-2), W / 2, 380, pop(t, a))
    incolla(L, ombra(robot(t, a)), W / 2, 920, pop(t, a, 0.4))
    sottotitolo(L, t)

def s6(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 220, 1250, 170)
    incolla(L, etichetta('PASSO 4 · ATTIVA L\'ACCESSO', 44, fg=BIANCO, bg=NERO, rot=-2), W / 2, 330, pop(t, a))
    tt = [a + 0.2, a + 6.0, a + 7.6]
    for i, (p, t0) in enumerate(zip(PASSI6, tt)): incolla(L, ombra(p), W / 2, 560 + i * 230, pop(t, t0, 0.35))
    tl = a + 11.9
    if t > tl:
        velo(L, 1180, 1620, 200)
        incolla(L, LUCC, W / 2, 1300, pop(t, tl) * 0.75)
        incolla(L, etichetta('IL CODICE NON SI DÀ A NESSUNO', 42, fg=BIANCO, bg=ROSSO, rot=-2), W / 2, 1510, pop(t, tl + 0.3))
    sottotitolo(L, t)

def s7(t, a, b, fondo, L):
    fondo.paste(G_VERDE)
    incolla(L, etichetta('PASSO 5 · USA IL CREDITO', 44, fg=NERO, bg=GIALLO, rot=-2), W / 2, 290, pop(t, a))
    tempi = [0.9, 2.4, 4.0, 5.4, 7.3, 8.8, 11.4]
    n_on = sum(1 for x in tempi if t > a + x)
    incolla(L, percorso(n_on), W / 2, 1000)
    sottotitolo(L, t)

def s8(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 160, 700, 140); velo(L, 1000, 1620, 170)
    incolla(L, etichetta('SPESA · LIBRI · REGALI', 50, rot=-3), W / 2, 330, pop(t, a + 0.1))
    incolla(L, etichetta('IN NEGOZIO O ONLINE', 46, fg=BIANCO, bg=VERDE, rot=2), W / 2, 500, pop(t, a + 1.6))
    incolla(L, clessidra(min(1, (t - a) / (b - a + 0.3))), 230, 1300, pop(t, a + 2.6, 0.4) * 0.8)
    incolla(L, etichetta('FINO AL', 40, fg=BIANCO, bg=NERO, rot=-2), 690, 1180, pop(t, a + 3.0))
    incolla(L, etichetta('30 NOVEMBRE', 60, rot=2), 690, 1310, pop(t, a + 3.4))
    incolla(L, etichetta('2027', 80, rot=-2), 690, 1450, pop(t, a + 4.2))
    sottotitolo(L, t)

def s9(t, a, b, fondo, L):
    fondo.paste(G_NOTTE)
    incolla(L, etichetta('TI SEI BLOCCATO?', 58, rot=-3), W / 2, 330, pop(t, a))
    incolla(L, ombra(pagina_login(t, a)), W / 2, 880, pop(t, a + 0.3, 0.4) * 0.98)
    if t > a + 0.8: incolla(L, mano(0, 0), 900, 650 + 12 * math.sin((t - a) * 4), 1.1)
    if t > a + 7.6:
        incolla(L, etichetta('RISPOSTA ALLA STESSA MAIL', 42, fg=BIANCO, bg=VERDE, rot=2), W / 2, 1450, pop(t, a + 7.6))
    sottotitolo(L, t)

def s10(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame())
    tc = a + 2.3
    if t < tc + 0.3: incolla(L, etichetta('CI SIAMO NOI', 70, rot=-3), W / 2, 420, pop(t, a + 0.3))
    if t > tc:
        v = Image.new('RGBA', (W, H), (0, 40, 20, int(200 * k(t, tc, 0.5)))); L.alpha_composite(v)
        incolla(L, ombra(CONTATTI), W / 2, 1020, pop(t, tc, 0.4) * 0.98)
        incolla(L, etichetta('CHIAMA IL TUO DELEGATO', 44, rot=-2), W / 2, 300, pop(t, tc + 0.3))
    sottotitolo(L, t)

# ---------- render ----------
def main():
    out = P('lavoro', 'video_muto.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast' if ANTE else 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out],
                           stdin=subprocess.PIPE)
    clip = {i: Clip(P('clip', f's{i}.mp4'), VIS[i - 1][1] - VIS[i - 1][0]) for i in (1, 4, 6, 8, 10)}
    scene = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7, 8: s8, 9: s9, 10: s10}
    for fi in range(int(DUR * FPS)):
        t = fi / FPS
        sc = next((j for j, (x, y) in enumerate(VIS) if x <= t < y), N - 1) + 1
        a, b = SC[sc - 1]
        fondo = Image.new('RGB', (W, H)); L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if sc in clip: scene[sc](t, a, b, fondo, L, clip[sc])
        else: scene[sc](t, a, b, fondo, L)
        testata(L, t)
        fr = fondo.convert('RGBA'); fr.alpha_composite(L)
        f_ = min(1, t / 0.3, (DUR - t) / 0.6)
        if f_ < 1: fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr, max(f_, 0))
        enc.stdin.write(fr.convert('RGB').tobytes())
        if fi % 300 == 0: print(f'{t:5.1f}/{DUR:.1f}', flush=True)
    enc.stdin.close(); enc.wait()
    for c in clip.values(): c.chiudi()
    json.dump({'scene': SC, 'durata': DUR, 't350': T350}, open(P('lavoro', 'tempi.json'), 'w'))
    print('ok', out, DUR)

if __name__ == '__main__':
    main()
