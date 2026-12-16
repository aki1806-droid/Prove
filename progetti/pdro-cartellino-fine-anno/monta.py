"""Montaggio «Fine anno: controlla il cartellino», PROVINCIALE, senza avatar (voce Luca su Higgsfield), 9:16.
    python3 voce.py; python3 monta.py [anteprima 1 2 ...]; python3 mixa.py  ->  output/Cartellino_fine_anno_provinciale.mp4
Otto scene: sette su clip Higgsfield (1 e 7 Seedance, 2-5 Grok; scena 8 sulla clip 7) e la 6 su tinta, grafica PIL.
Le animazioni partono dove la parola cade nel parlato (posizione proporzionale nel testo della scena)."""
import math, os, subprocess, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
W, H, FPS = 1080, 1920, 30
ANTE = 'anteprima' in sys.argv
os.makedirs(P('output'), exist_ok=True); os.makedirs(P('lavoro'), exist_ok=True)
N = 8
GAP, INTRO, CODA = 0.4, 0.4, 5.0
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
SC = []; t = INTRO
for i in range(1, N + 1):
    d = dur(P('voce', f's{i}.wav')); SC.append((t, t + d)); t += d + GAP
DUR = SC[-1][1] + CODA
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
    s = 'FINE ANNO · CARTELLINO'; f = F('m9', 26); w = d.textlength(s, font=f); yc = 48 + LOGO.height / 2
    d.rounded_rectangle((W - 60 - w - 36, yc - 25, W - 60, yc + 25), 25, fill=NERO + (230,))
    d.text((W - 60 - w - 18, yc), s, font=f, fill=GIALLO, anchor='lm')
    # barra di avanzamento
    yb = 48 + LOGO.height + 18
    d.rounded_rectangle((40, yb, W - 40, yb + 10), 5, fill=(255, 255, 255, 90))
    d.rounded_rectangle((40, yb, 40 + (W - 80) * min(t / DUR, 1), yb + 10), 5, fill=GIALLO + (255,))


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


VOCE = [
    "Fine anno. Prima di brindare, c'è una cosa da controllare: il tuo cartellino.",
    "Perché basta un debito orario, anche di un solo minuto, per bloccare il pagamento del conguaglio della produttività.",
    "Un minuto. Una timbratura dimenticata, un'uscita registrata male, un permesso mai inserito. E il premio resta fermo.",
    "Allora, tre controlli da fare subito. Primo: il saldo delle ore. Deve essere a zero, o in positivo.",
    "Secondo: le timbrature. Cerca quelle mancanti, quelle doppie, e quelle con l'orario sbagliato.",
    "Terzo: i giustificativi. Ferie, permessi, formazione, recuperi. Devono esserci tutti.",
    "Qualcosa non torna? Chiedi subito la correzione al tuo coordinatore, prima che l'anno si chiuda.",
    "Un minuto di attenzione oggi vale il tuo premio domani. Per qualsiasi dubbio, contatta il tuo delegato CISL FP di riferimento.",
]
SCRITTO = list(VOCE)
def quando(i, frammento, dopo=0.0):
    """istante in cui cade `frammento` nel parlato della scena i (1..14), in proporzione ai caratteri"""
    v = VOCE[i - 1]; p = v.find(frammento)
    if p < 0: raise ValueError(f'{i}: {frammento}')
    a, b = SC[i - 1]; return a + (b - a) * p / len(v) + dopo

def pezzi_sub():
    out = []
    for (a, b), s in zip(SC, SCRITTO):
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
            layer.alpha_composite(im, (int(W / 2 - im.width / 2), 1660)); return

G_GIALLO = gradiente((255, 214, 40), (230, 160, 0))

# ---------- oggetti ----------
def riga(n, testo, sotto, c=VERDE, w=900, num_fg=BIANCO, h=190):
    im = scheda(w, h, r=28); d = ImageDraw.Draw(im)
    d.ellipse((30, h / 2 - 60, 150, h / 2 + 60), fill=c + (255,)); d.text((90, h / 2), str(n), font=F('m9', 60), fill=num_fg, anchor='mm')
    d.text((180, h / 2 - 8), testo, font=F('m9', 46), fill=NERO, anchor='ls'); d.text((180, h / 2 + 14), sotto, font=F('im', 32), fill=GRIGIO, anchor='lt')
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

ROSSO_C = (214, 4, 43)
def controllo(n, titolo, sotto, on, c=VERDE):
    im = riga(n, titolo, sotto, c=c)
    if on:
        d = ImageDraw.Draw(im); d.ellipse((790, 55, 870, 135), fill=VERDE + (255,)); spunta(d, 805, 72, 50, c=BIANCO, w=9)
    return im

def cartellino(n_on):
    """estratto di cartellino stilizzato: giorni con entrata/uscita, una riga mancante"""
    w, h = 940, 760
    im = scheda(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 130), 30, fill=VERDE + (255,)); d.rectangle((0, 100, w - 1, 130), fill=VERDE + (255,))
    d.text((44, 65), 'Il tuo cartellino · dicembre', font=F('m9', 46), fill=BIANCO, anchor='lm')
    for j, s in enumerate(['giorno', 'entrata', 'uscita', '']):
        d.text((60 + j * 240, 170), s, font=F('i', 28), fill=GRIGIO, anchor='lm')
    righe = [('lun 15', '07:00', '14:12', 'ok'), ('mar 16', '07:02', '—', 'manca'), ('mer 17', '13:58', '21:05', 'ok'),
             ('gio 18', '07:00 07:01', '14:00', 'doppia'), ('ven 19', 'ferie', '', 'giust')]
    for j, (g, e, u, st) in enumerate(righe):
        y = 210 + j * 100; on = j < n_on
        bad = st in ('manca', 'doppia') and on
        d.rounded_rectangle((30, y, w - 30, y + 84), 16, fill=((252, 227, 232, 255) if bad else (244, 247, 245, 255)))
        d.text((60, y + 42), g, font=F('m9', 36), fill=NERO, anchor='lm')
        d.text((300, y + 42), e, font=F('i', 36), fill=NERO, anchor='lm')
        d.text((540, y + 42), u, font=F('i', 36), fill=(ROSSO_C if (st == 'manca' and on) else NERO), anchor='lm')
        lab = {'manca': 'MANCA', 'doppia': 'DOPPIA', 'giust': 'OK', 'ok': 'OK'}[st]
        if on:
            c = ROSSO_C if bad else VERDE
            tw = d.textlength(lab, font=F('m9', 30))
            d.rounded_rectangle((w - 70 - tw - 30, y + 20, w - 70, y + 64), 22, fill=c + (255,))
            d.text((w - 70 - tw / 2 - 15, y + 42), lab, font=F('m9', 30), fill=BIANCO, anchor='mm')
    return im

def saldo(t, t0):
    w, h = 900, 380
    im = scheda(w, h); d = ImageDraw.Draw(im)
    d.text((w / 2, 70), 'SALDO ORE A FINE ANNO', font=F('m9', 42), fill=VERDE_S, anchor='mm')
    x = max(0, min(1, (t - t0) / 1.4))
    v = -1 + x  # da -1 minuto a 0
    val = '− 0 h 01 min' if v < -0.01 else '0 h 00 min'
    c = ROSSO_C if v < -0.01 else VERDE
    d.text((w / 2, 190), val, font=F('m9', 110), fill=c, anchor='mm')
    d.rounded_rectangle((110, 285, w - 110, 345), 30, fill=(c if v >= -0.01 else (252, 227, 232)) + (255,) if False else ((232, 244, 236, 255) if v >= -0.01 else (252, 227, 232, 255)))
    d.text((w / 2, 315), 'zero o in positivo: tutto a posto' if v >= -0.01 else 'debito: conguaglio bloccato', font=F('m9', 34), fill=c, anchor='mm')
    return im

GIUST = ['Ferie', 'Permessi', 'Formazione', 'Recuperi']
def lista_giust(n_on):
    w, h = 860, 560
    im = scheda(w, h); d = ImageDraw.Draw(im)
    for j, s in enumerate(GIUST):
        y = 50 + j * 125; on = j < n_on
        d.rounded_rectangle((40, y, 130, y + 90), 18, fill=(VERDE if on else (220, 226, 222)) + (255,))
        if on: spunta(d, 58, y + 20, 52, c=BIANCO, w=10)
        d.text((170, y + 45), s, font=F('m9', 60), fill=NERO if on else (175, 182, 178), anchor='lm')
    return im

CONTATTI = scheda_contatti()
G_CISL = gradiente((0, 110, 62), (0, 40, 24))

# ---------- scene ----------
def s1(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 160, 820, 140)
    incolla(L, etichetta('FINE ANNO', 96, fg=BIANCO, bg=VERDE, rot=-3, padx=44), W / 2, 420, pop(t, a + 0.1))
    incolla(L, etichetta('CONTROLLA IL CARTELLINO', 54, rot=2), W / 2, 610, pop(t, quando(1, 'il tuo cartellino', -0.3)))
    sottotitolo(L, t)

def s2(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 300, 1180, 160)
    incolla(L, etichetta('−1 MINUTO', 130, fg=BIANCO, bg=ROSSO_C, rot=-4, padx=50), W / 2, 520, pop(t, quando(2, 'un solo minuto', -0.3)))
    incolla(L, etichetta('=', 90, fg=BIANCO, bg=NERO, rot=0), W / 2, 720, pop(t, quando(2, 'per bloccare', -0.2)))
    incolla(L, etichetta('CONGUAGLIO PRODUTTIVITÀ', 50, fg=NERO, bg=BIANCO, rot=2), W / 2, 880, pop(t, quando(2, 'il pagamento', -0.2)))
    incolla(L, etichetta('BLOCCATO', 86, fg=BIANCO, bg=ROSSO_C, rot=-2), W / 2, 1040, pop(t, quando(2, 'conguaglio', 0.4)))
    sottotitolo(L, t)

def s3(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 200, 1300, 140)
    incolla(L, etichetta('BASTA UN MINUTO', 64, rot=-3), W / 2, 330, pop(t, a))
    for j, (s, f) in enumerate([('timbratura dimenticata', 'Una timbratura'), ('uscita registrata male', "un'uscita"), ('permesso mai inserito', 'un permesso')]):
        incolla(L, etichetta(s.upper(), 44, fg=NERO, bg=BIANCO, rot=(2 if j % 2 else -2)), W / 2, 560 + j * 150, pop(t, quando(3, f, -0.2)))
    if t > quando(3, 'E il premio'):
        incolla(L, etichetta('E IL PREMIO RESTA FERMO', 52, fg=BIANCO, bg=ROSSO_C, rot=-2), W / 2, 1120, pop(t, quando(3, 'E il premio', -0.2)))
    sottotitolo(L, t)

def s4(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 200, 1600, 150)
    incolla(L, etichetta('3 CONTROLLI', 76, fg=BIANCO, bg=VERDE, rot=-3), W / 2, 330, pop(t, a))
    incolla(L, ombra(controllo(1, 'Saldo ore', 'a zero o in positivo', False)), W / 2, 560, pop(t, quando(4, 'Primo', -0.2), 0.35))
    t0 = quando(4, 'Deve essere', -0.4)
    if t > quando(4, 'il saldo', -0.2): incolla(L, ombra(saldo(t, t0)), W / 2, 980, pop(t, quando(4, 'il saldo', -0.2), 0.4))
    sottotitolo(L, t)

def s5(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 200, 1600, 160)
    incolla(L, ombra(controllo(2, 'Timbrature', 'mancanti, doppie, sbagliate', False)), W / 2, 380, pop(t, a, 0.35))
    fr = ['Cerca', 'quelle mancanti', 'quelle doppie', "con l'orario"]
    n_on = 1 + sum(1 for f in fr if t > quando(5, f, -0.1))
    incolla(L, ombra(cartellino(n_on)), W / 2, 960, pop(t, a + 0.4, 0.4) * 0.98)
    sottotitolo(L, t)

def s6(t, a, b, fondo, L):
    fondo.paste(G_CISL)
    incolla(L, ombra(controllo(3, 'Giustificativi', 'devono esserci tutti', t > quando(6, 'Devono'))), W / 2, 380, pop(t, a, 0.35))
    n_on = sum(1 for g in ['Ferie', 'permessi', 'formazione', 'recuperi'] if t > quando(6, g, -0.1))
    incolla(L, ombra(lista_giust(n_on)), W / 2, 900, pop(t, a + 0.3, 0.4))
    sottotitolo(L, t)

def s7(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 200, 900, 150)
    incolla(L, etichetta('QUALCOSA NON TORNA?', 56, rot=-3), W / 2, 330, pop(t, a))
    incolla(L, etichetta('CHIEDI LA CORREZIONE', 56, fg=BIANCO, bg=VERDE, rot=2), W / 2, 510, pop(t, quando(7, 'Chiedi', -0.2)))
    incolla(L, etichetta('PRIMA DEL 31 DICEMBRE', 54, fg=BIANCO, bg=ROSSO_C, rot=-2), W / 2, 690, pop(t, quando(7, "prima che", -0.2)))
    sottotitolo(L, t)

def s8(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame())
    tc = quando(8, 'Per qualsiasi')
    if t < tc + 0.3:
        velo(L, 200, 760, 130)
        incolla(L, etichetta('1 MINUTO OGGI', 70, fg=BIANCO, bg=VERDE, rot=-3), W / 2, 380, pop(t, a))
        incolla(L, etichetta('= IL TUO PREMIO DOMANI', 52, rot=2), W / 2, 560, pop(t, quando(8, 'vale', -0.2)))
    if t > tc:
        v = Image.new('RGBA', (W, H), (0, 40, 20, int(200 * k(t, tc, 0.5)))); L.alpha_composite(v)
        incolla(L, ombra(CONTATTI), W / 2, 1000, pop(t, tc, 0.4) * 0.98)
        incolla(L, etichetta('DUBBI? CHIAMA IL TUO DELEGATO', 42, rot=-2), W / 2, 300, pop(t, tc + 0.3))
    if t < tc: sottotitolo(L, t)

# ---------- render ----------
CLIPS = {1: 1, 2: 2, 3: 3, 4: 4, 5: 5, 7: 6, 8: 7}
def main():
    out = P('lavoro', 'video_muto.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast' if ANTE else 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out],
                           stdin=subprocess.PIPE)
    scene = {i: globals()[f's{i}'] for i in range(1, N + 1)}
    clip = {}
    solo = [int(x) for x in sys.argv[2:]] if ANTE else None   # anteprima: python3 monta.py anteprima 2 5 → fotogrammi chiave
    if solo:
        for i in solo:
            a, b = SC[i - 1]
            for j, fr in enumerate((0.25, 0.55, 0.9)):
                t = a + (b - a) * fr
                fondo = Image.new('RGB', (W, H)); L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
                if i in CLIPS:
                    c = Clip(P('clip', f'c{CLIPS[i]}.mp4'), 6); fondo.paste(c.frame()); c.chiudi()
                    class _F:  # clip ferma per l'anteprima
                        def frame(s, im=fondo.copy()): return im.copy()
                    scene[i](t, a, b, fondo, L, _F())
                else: scene[i](t, a, b, fondo, L)
                testata(L, t); fr_ = fondo.convert('RGBA'); fr_.alpha_composite(L)
                fr_.convert('RGB').resize((540, 960)).save(P('lavoro', f'ante_s{i}_{j}.jpg'))
        enc.stdin.close(); enc.wait(); return
    for i in CLIPS: clip[i] = Clip(P('clip', f'c{CLIPS[i]}.mp4'), VIS[i - 1][1] - VIS[i - 1][0])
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
    json.dump({'scene': SC, 'durata': DUR}, open(P('lavoro', 'tempi.json'), 'w'))
    print('ok', out, DUR)

if __name__ == '__main__':
    main()
