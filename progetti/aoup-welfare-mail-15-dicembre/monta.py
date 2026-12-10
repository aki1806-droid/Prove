"""Montaggio «La mail che vale 350 euro» (AOUP, 15/12/2026), 9:16.
    python3 monta.py [anteprima]  ->  output/Welfare_mail_15dic.mp4
Fondo per scena (tinta, immagine o clip Higgsfield) + grafica PIL + avatar Aki (webm) nelle scene 1 e 9, poi audio."""
import math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
W, H, FPS = 1080, 1920, 30
ANTE = 'anteprima' in sys.argv
os.makedirs(P('output'), exist_ok=True); LAV = P('lavoro'); os.makedirs(LAV, exist_ok=True)
SUONI = P('..', 'strumenti', 'oggetti', 'suoni')

# ---------- tempi: una traccia voce per scena, piccola pausa fra le scene ----------
GAP, INTRO, CODA = 0.35, 0.4, 1.6
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
SC = []; t = INTRO
for i in range(1, 10):
    d = dur(P('voce', f's{i}.wav')); SC.append((t, t + d)); t += d + GAP
DUR = SC[-1][1] + CODA
# ogni scena visiva copre dall'inizio della sua voce (meno metà pausa) all'inizio della successiva
VIS = [(0 if i == 0 else SC[i][0] - GAP / 2, SC[i + 1][0] - GAP / 2 if i < 8 else DUR) for i in range(9)]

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
    s = 'WELFARE 2026 · AOUP'; f = F('m9', 26); w = d.textlength(s, font=f); yc = 48 + LOGO.height / 2
    d.rounded_rectangle((W - 60 - w - 36, yc - 25, W - 60, yc + 25), 25, fill=NERO + (230,))
    d.text((W - 60 - w - 18, yc), s, font=f, fill=GIALLO, anchor='lm')
    # barra di avanzamento
    yb = 48 + LOGO.height + 18
    d.rounded_rectangle((40, yb, W - 40, yb + 10), 5, fill=(255, 255, 255, 90))
    d.rounded_rectangle((40, yb, 40 + (W - 80) * min(t / DUR, 1), yb + 10), 5, fill=GIALLO + (255,))

# ---------- sottotitoli: il parlato, senza tag ----------
PARLATO = [
    'Ciao, sono Achille, della CISL FP. Martedì 15 dicembre controlla la posta: sta per arrivarti una mail che vale 350 euro.',
    'Te la manda assistenza@welfare.it, con oggetto: «Partenza piano welfare 2026». Non la trovi? Guarda nella posta indesiderata, o nello spam.',
    'Con quella mail ti registri e vedi il tuo credito: 350 euro in buoni acquisto digitali DoubleYou, nella app e sul portale, dal computer o dal cellulare.',
    'E non devi spenderli tutti in una volta: il credito si usa a scalare, in uno o più acquisti.',
    'Nei negozi della tua città, oppure online, con le gift card dei marchi più noti.',
    'Hai tempo fino al 30 novembre 2027.',
    'Nella busta paga di dicembre li vedrai solo in modo figurativo: il tuo netto non cambia, e non fanno reddito.',
    'Per qualunque problema c\'è l\'assistenza sulla piattaforma, sempre attiva, e il numero dedicato: 02 30457035, dal lunedì al venerdì, dalle 9 alle 13 e dalle 14:30 alle 18.',
    'Un risultato degli accordi sindacali firmati in Regione. E per ogni dubbio, noi della CISL FP ci siamo.',
]
def pezzi_sub():
    out = []
    for (a, b), s in zip(SC, PARLATO):
        pz, r = [], ''
        for p in s.split():
            q = (r + ' ' + p).strip()
            if len(q) > 30 and r: pz.append(r); r = p
            else: r = q
            if r.endswith(('.', ',', ':', '?')) and len(r) > 16: pz.append(r); r = ''
        if r: pz.append(r)
        tot = sum(len(x) + 4 for x in pz); tt = a
        for x in pz:
            d = (b - a) * (len(x) + 4) / tot; out.append((tt, tt + d, x)); tt += d
    return out
SUB = pezzi_sub()
def sottotitolo(layer, t, avatar=False):
    for a, b, s in SUB:
        if a <= t < b:
            f = F('m9', 46); im = scritta(s, f, BIANCO, stroke=7, sf=NERO)
            if avatar: layer.alpha_composite(im, (50, 1450))
            else: layer.alpha_composite(im, (int(W / 2 - im.width / 2), 1640))
            return

# ---------- fondi ----------
def gradiente(c1, c2):
    a = np.linspace(0, 1, H)[:, None, None]
    g = (np.array(c1)[None, None] * (1 - a) + np.array(c2)[None, None] * a).repeat(W, 1)
    return Image.fromarray(g.astype(np.uint8), 'RGB')
G_VERDE, G_BLU, G_NOTTE = gradiente((0, 96, 48), (0, 36, 22)), gradiente((30, 64, 150), (10, 20, 60)), gradiente((26, 30, 48), (8, 10, 18))

class Clip:
    """Clip a 1080x1920, rallentata fino a `durata` se serve, poi fermo immagine."""
    def __init__(self, src, durata, extra=''):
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

def ken(img_path, t, t0, t1, z0=1.0, z1=1.12):
    im = Image.open(img_path).convert('RGB').resize((W, H), Image.LANCZOS) if not hasattr(ken, img_path) else getattr(ken, img_path)
    setattr(ken, img_path, im)
    z = z0 + (z1 - z0) * min(max((t - t0) / (t1 - t0), 0), 1)
    w, h = int(W / z), int(H / z); x, y = (W - w) // 2, (H - h) // 2
    return im.crop((x, y, x + w, y + h)).resize((W, H), Image.BILINEAR)

# ---------- avatar (webm con alfa), scontornato a testa e spalle in basso a destra ----------
class Avatar:
    def __init__(self, src, t_in, durata, scala=1.0):
        self.ok = os.path.exists(src)
        if not self.ok: return
        self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-c:v', 'libvpx-vp9', '-ss', f'{t_in}', '-i', src, '-t', f'{durata + 0.5}',
                                   '-vf', f'fps={FPS}', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], stdout=subprocess.PIPE)
        self.box = None; self.scala = scala; self.last = None
    def frame(self):
        if not self.ok: return None
        buf = self.p.stdout.read(1920 * 1080 * 4)
        if len(buf) == 1920 * 1080 * 4:
            im = Image.frombuffer('RGBA', (1920, 1080), buf).copy()
            if self.box is None:
                bb = im.getchannel('A').point(lambda v: 255 if v > 128 else 0).getbbox() or (600, 0, 1320, 1080)
                cx = (bb[0] + bb[2]) // 2; half = 430
                self.box = (cx - half, max(0, bb[1] - 30), cx + half, 1080)
            c = im.crop(self.box); s = 1100 / c.height * self.scala
            c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
            # sfuma il taglio in basso
            a = np.array(c.getchannel('A')).astype(float); n = 120
            a[-n:] *= np.linspace(1, 0, n)[:, None]; c.putalpha(Image.fromarray(a.astype(np.uint8)))
            # alone chiaro leggero
            al = c.getchannel('A').filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.35))
            g = Image.new('RGBA', c.size, (255, 255, 255, 0)); g.putalpha(al); g.alpha_composite(c)
            self.last = g
        return self.last
    def chiudi(self):
        if self.ok: self.p.stdout.close(); self.p.wait()

def metti_avatar(layer, av, t, t0):
    fr = av.frame()
    if fr is None: return
    e = k(t, t0, 0.5)
    layer.alpha_composite(fr, (W - fr.width + 150 + int(300 * (1 - e)), H - fr.height + 40))

# ---------- oggetti disegnati una volta ----------
def telefono(w=520, h=1000):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 70, fill=(18, 18, 22, 255))
    d.rounded_rectangle((16, 16, w - 17, h - 17), 58, fill=(236, 240, 246, 255))
    d.rounded_rectangle((w / 2 - 70, 34, w / 2 + 70, 66), 16, fill=(18, 18, 22, 255))
    d.text((60, 110), '9:41', font=F('i', 30), fill=NERO)
    d.text((w / 2, 230), 'Martedì', font=F('im', 34), fill=GRIGIO, anchor='mm')
    d.text((w / 2, 300), '15 dicembre', font=F('m9', 56), fill=NERO, anchor='mm')
    return im

def notifica(w=600):
    im = Image.new('RGBA', (w, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 189), 34, fill=(255, 255, 255, 250))
    d.rounded_rectangle((26, 30, 96, 100), 18, fill=VERDE + (255,))
    d.rectangle((40, 50, 82, 80), outline=BIANCO, width=4); d.line((40, 50, 61, 68, 82, 50), fill=BIANCO, width=4)
    d.text((116, 32), 'Posta · adesso', font=F('im', 24), fill=GRIGIO)
    d.text((116, 66), 'Partenza piano welfare 2026', font=F('i', 28), fill=NERO)
    d.text((116, 108), 'assistenza@welfare.it', font=F('im', 26), fill=(60, 66, 76))
    d.text((26, 146), '1 nuovo messaggio', font=F('i', 24), fill=VERDE)
    return im

def busta_mail():
    w, h = 900, 620
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=(255, 255, 255, 255))
    d.rounded_rectangle((0, 0, w - 1, 110), 30, fill=(240, 243, 247, 255)); d.rectangle((0, 80, w - 1, 110), fill=(240, 243, 247, 255))
    for i, c in enumerate([(237, 95, 86), (245, 190, 79), (98, 197, 84)]): d.ellipse((30 + i * 40, 40, 56 + i * 40, 66), fill=c)
    d.text((40, 150), 'Da', font=F('im', 34), fill=GRIGIO)
    d.text((40, 196), 'assistenza@welfare.it', font=F('m9', 52), fill=VERDE)
    d.line((40, 290, w - 40, 290), fill=(226, 230, 236), width=3)
    d.text((40, 320), 'Oggetto', font=F('im', 34), fill=GRIGIO)
    d.text((40, 366), 'Partenza piano', font=F('m9', 56), fill=NERO)
    d.text((40, 436), 'welfare 2026', font=F('m9', 56), fill=NERO)
    d.rounded_rectangle((40, 530, 330, 590), 30, fill=GIALLO + (255,)); d.text((185, 560), 'Registrati', font=F('m9', 30), fill=NERO, anchor='mm')
    return im

def cartella_spam():
    w, h = 760, 400
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=(255, 255, 255, 255))
    righe = [('Posta in arrivo', NERO), ('Posta indesiderata', ROSSO), ('Spam', ROSSO)]
    for i, (s, c) in enumerate(righe):
        y = 40 + i * 120
        d.rounded_rectangle((30, y, w - 30, y + 96), 20, fill=((255, 236, 236) if c == ROSSO else (244, 246, 249)) + (255,))
        d.text((70, y + 48), s, font=F('m9', 44), fill=c, anchor='lm')
    return im

def lente(r=150):
    im = Image.new('RGBA', (2 * r + 140, 2 * r + 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((10, 10, 2 * r + 10, 2 * r + 10), outline=GIALLO + (255,), width=26)
    d.line((2 * r - 20, 2 * r - 20, 2 * r + 120, 2 * r + 120), fill=GIALLO + (255,), width=40)
    return im

def tessera(valore):
    w, h = 820, 480
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 40, fill=VERDE + (245,))
    d.text((50, 50), 'I tuoi buoni acquisto', font=F('i', 40), fill=BIANCO)
    d.text((50, 110), 'DoubleYou · digitali', font=F('im', 34), fill=(200, 235, 210))
    d.text((w - 50, 300), f'{valore:,.2f} €'.replace(',', 'X').replace('.', ',').replace('X', '.'), font=F('m9', 130), fill=BIANCO, anchor='rm')
    d.rounded_rectangle((50, 400, w - 50, 424), 12, fill=(255, 255, 255, 70))
    d.rounded_rectangle((50, 400, 50 + (w - 100) * valore / 350, 424), 12, fill=GIALLO + (255,))
    return im

def busta_paga(t, t0):
    w, h = 900, 980
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 24, fill=(252, 250, 244, 255))
    d.text((50, 50), 'BUSTA PAGA', font=F('m9', 60), fill=NERO); d.text((50, 125), 'Dicembre 2026', font=F('i', 40), fill=GRIGIO)
    d.line((50, 200, w - 50, 200), fill=(210, 205, 195), width=3)
    voci = [('Stipendio', '. . . . . .'), ('Welfare 350,00 €', ''), ('Trattenute', '. . . . . .')]
    for i, (a, b) in enumerate(voci):
        y = 250 + i * 110; c = VERDE if i == 1 else (90, 96, 104)
        d.text((50, y), a, font=F('m9' if i == 1 else 'i', 44), fill=c); d.text((w - 50, y + 6), b, font=F('i', 38), fill=c, anchor='ra')
    d.line((50, 600, w - 50, 600), fill=(210, 205, 195), width=3)
    d.text((50, 640), 'NETTO', font=F('m9', 60), fill=NERO); d.text((w - 50, 646), 'non cambia', font=F('m9', 56), fill=VERDE, anchor='ra')
    d.rounded_rectangle((50, 780, w - 50, 920), 20, fill=(236, 244, 238, 255))
    d.text((80, 800), 'Non fa reddito.', font=F('m9', 40), fill=VERDE_S)
    d.text((80, 856), 'Lo trovi anche nella CU 2027', font=F('im', 34), fill=VERDE_S)
    return im

def timbro():
    s = scritta('FIGURATIVO', F('m9', 86), ROSSO, pad=0)
    im = Image.new('RGBA', (s.width + 70, s.height + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((4, 4, im.width - 5, im.height - 5), 16, outline=ROSSO + (255,), width=10)
    im.alpha_composite(s, (35, 30)); return im.rotate(12, expand=True, resample=Image.BICUBIC)

def clessidra(frac, t):
    w, h = 420, 640
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 40), 14, fill=(200, 160, 90, 255)); d.rounded_rectangle((0, h - 41, w - 1, h - 1), 14, fill=(200, 160, 90, 255))
    top = [(40, 50), (w - 40, 50), (w / 2 + 18, h / 2), (w / 2 - 18, h / 2)]
    bot = [(w / 2 - 18, h / 2), (w / 2 + 18, h / 2), (w - 40, h - 50), (40, h - 50)]
    d.polygon(top, outline=(255, 255, 255, 200), fill=(255, 255, 255, 40)); d.polygon(bot, outline=(255, 255, 255, 200), fill=(255, 255, 255, 40))
    # sabbia: sopra cala, sotto cresce
    yt = 50 + (h / 2 - 50) * frac
    if frac < 1:
        xl = 40 + (w / 2 - 18 - 40) * (yt - 50) / (h / 2 - 50)
        d.polygon([(xl, yt), (w - xl, yt), (w / 2 + 18, h / 2), (w / 2 - 18, h / 2)], fill=GIALLO + (255,))
    yb = h - 50 - (h / 2 - 70) * frac
    xl = w / 2 - 18 - (w / 2 - 18 - 40) * (yb - h / 2) / (h / 2 - 50)
    d.polygon([(xl, yb), (w - xl, yb), (w - 40, h - 50), (40, h - 50)], fill=GIALLO + (255,))
    if frac < 1: d.line((w / 2, h / 2, w / 2, yb), fill=GIALLO + (255,), width=6)
    return im

def cuffia():
    im = Image.new('RGBA', (380, 380), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 379, 379), fill=BIANCO + (255,))
    d.arc((80, 70, 300, 290), 180, 360, fill=VERDE + (255,), width=26)
    d.rounded_rectangle((62, 170, 122, 270), 24, fill=VERDE + (255,)); d.rounded_rectangle((258, 170, 318, 270), 24, fill=VERDE + (255,))
    d.arc((150, 200, 300, 320), 20, 110, fill=VERDE + (255,), width=12); d.ellipse((150, 290, 190, 330), fill=VERDE + (255,))
    return im

def scheda_contatti():
    w, h = 640, 700
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 30, fill=(255, 255, 255, 250))
    d.text((40, 40), 'PER OGNI DUBBIO', font=F('m9', 40), fill=VERDE)
    d.text((40, 96), 'CISL FP · AOUP Padova', font=F('im', 30), fill=GRIGIO)
    for i, (n, num) in enumerate([('Achille Pagliaro', '391 127 1018'), ('Giovanna Vullo', '389 928 5301')]):
        y = 170 + i * 180
        d.text((40, y), n, font=F('i', 36), fill=(80, 88, 96)); d.text((40, y + 50), num, font=F('m9', 74), fill=NERO)
    d.line((40, 540, w - 40, 540), fill=(225, 228, 232), width=3)
    d.text((40, 580), 'cisl.fp@aopd.veneto.it', font=F('m9', 42), fill=VERDE)
    return im

TEL, NOTIF, MAIL, SPAM, LENTE = telefono(), notifica(), busta_mail(), cartella_spam(), lente()
TIMBRO, CUFFIA, CONTATTI = timbro(), cuffia(), scheda_contatti()

# ---------- scene ----------
def s1(t, a, b, fondo, L, av):
    fondo.paste(G_NOTTE)
    vib = 6 * math.sin(t * 70) if a + 1.0 < t < a + 2.0 else 0
    incolla(L, ombra(TEL), 330 + vib, 840, 0.9 + 0.1 * k(t, a, 0.6))
    incolla(L, ombra(NOTIF), 330, 860, pop(t, a + 1.0) * 0.82)
    tm = a + 3.2
    incolla(L, etichetta('MARTEDÌ 15/12', 54, rot=-4), 330, 1170, pop(t, tm))
    t350 = a + (8.1 - 2.0) * (b - a) / 8.7  # «TRECENTOCINQUANTA» verso la fine
    incolla(L, etichetta('350 €', 120, fg=BIANCO, bg=VERDE, rot=4, padx=40), 330, 1330, pop(t, t350))
    metti_avatar(L, av, t, a)
    sottotitolo(L, t, avatar=True)

def s2(t, a, b, fondo, L):
    fondo.paste(G_BLU)
    m = (b - a) * 0.58
    if t < a + m:
        incolla(L, ombra(MAIL), W / 2, 820, pop(t, a, 0.4) * 0.98)
        incolla(L, etichetta('ATTENZIONE AL MITTENTE', 40, rot=-3), W / 2, 380, pop(t, a + 0.5))
    else:
        incolla(L, ombra(SPAM), W / 2, 820, pop(t, a + m, 0.4))
        incolla(L, etichetta('NON LA TROVI?', 58, rot=-3), W / 2, 420, pop(t, a + m + 0.2))
        incolla(L, LENTE, 330 + 12 * math.sin((t - a) * 2.2), 1010 + 10 * math.cos((t - a) * 2.2), k(t, a + m + 0.6) * 0.85)
    sottotitolo(L, t)

def s3(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame())
    L.alpha_composite(Image.new('RGBA', (W, 560), (0, 0, 0, 0)), (0, 0))
    v = 350 * ease((t - a - 1.2) / 3.0)
    incolla(L, ombra(tessera(max(v, 0))), W / 2, 1180, pop(t, a + 0.6, 0.45) * 0.9)
    incolla(L, etichetta('APP · PORTALE · PC · CELLULARE', 34, rot=-2), W / 2, 1480, pop(t, a + 5.0))
    sottotitolo(L, t)

def s4(t, a, b, fondo, L):
    fondo.paste(G_VERDE)
    incolla(L, etichetta('SI USA A SCALARE', 62, rot=-3), W / 2, 360, pop(t, a))
    passi = [(0, 350, ''), (0.25, 270, 'spesa'), (0.5, 190, 'libri'), (0.72, 95, 'regali')]
    val, lab = 350, []
    for fr, v, s in passi:
        if t >= a + fr * (b - a): val = v; lab.append((s, a + fr * (b - a)))
    d = ImageDraw.Draw(L)
    x0, x1, y0, y1 = 300, 780, 520, 1460
    d.rounded_rectangle((x0 - 12, y0 - 12, x1 + 12, y1 + 12), 40, outline=BIANCO + (255,), width=10)
    hh = (y1 - y0) * val / 350
    d.rounded_rectangle((x0, y1 - hh, x1, y1), 30, fill=GIALLO + (255,))
    d.text((W / 2, y1 - hh / 2 if hh > 140 else y1 - hh - 70), f'{val} €', font=F('m9', 100), fill=NERO if hh > 140 else BIANCO, anchor='mm')
    for i, (s, ts) in enumerate([x for x in lab if x[0]]):
        incolla(L, etichetta('− ' + s, 40, fg=BIANCO, bg=NERO, rot=3 if i % 2 else -3), 200 if i % 2 == 0 else 890, 700 + i * 220, pop(t, ts))
    sottotitolo(L, t)

def s5(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame())
    incolla(L, etichetta('NEGOZI DELLA TUA CITTÀ', 50, rot=-3), W / 2, 420, pop(t, a + 0.2))
    incolla(L, etichetta('ONLINE · GIFT CARD', 50, fg=BIANCO, bg=VERDE, rot=3), W / 2, 600, pop(t, a + (b - a) * 0.45))
    sottotitolo(L, t)

def s6(t, a, b, fondo, L):
    fondo.paste(G_NOTTE)
    incolla(L, clessidra(min((t - a) / (b - a + 0.3), 1), t), W / 2, 800, pop(t, a, 0.4))
    incolla(L, etichetta('HAI TEMPO FINO AL', 44, fg=BIANCO, bg=VERDE, rot=-2), W / 2, 1210, pop(t, a + 0.3))
    incolla(L, etichetta('30 NOVEMBRE 2027', 76, rot=2), W / 2, 1350, pop(t, a + 0.9))
    sottotitolo(L, t)

def s7(t, a, b, fondo, L):
    fondo.paste(G_BLU)
    incolla(L, ombra(busta_paga(t, a)), W / 2, 880, pop(t, a, 0.4) * 0.95)
    incolla(L, TIMBRO, 790, 775, 0.55 * max(0.0, 2.2 - 1.2 * ease((t - a - 1.3) / 0.25)) if t >= a + 1.3 else 0, alfa=1.0)
    sottotitolo(L, t)

def s8(t, a, b, fondo, L):
    fondo.paste(G_VERDE)
    incolla(L, CUFFIA, W / 2, 470, pop(t, a) * (1 + 0.03 * math.sin(t * 6)))
    incolla(L, etichetta('ASSISTENZA SEMPRE ATTIVA', 40, fg=BIANCO, bg=NERO, rot=-2), W / 2, 740, pop(t, a + 0.6))
    incolla(L, etichetta('02 3045 7035', 96, rot=2), W / 2, 930, pop(t, a + (b - a) * 0.3))
    incolla(L, etichetta('lun–ven · 9–13 · 14:30–18', 44, fg=NERO, bg=BIANCO, rot=0), W / 2, 1110, pop(t, a + (b - a) * 0.62))
    incolla(L, etichetta('e sulla piattaforma', 38, fg=BIANCO, bg=VERDE_S, rot=0), W / 2, 1230, pop(t, a + 1.2))
    sottotitolo(L, t)

def s9(t, a, b, fondo, L, av):
    fondo.paste(G_VERDE)
    incolla(L, etichetta('ACCORDI SINDACALI', 50, rot=-3), 340, 330, pop(t, a + 0.2))
    incolla(L, etichetta('FIRMATI IN REGIONE', 50, fg=BIANCO, bg=NERO, rot=2), 340, 450, pop(t, a + 0.6))
    incolla(L, ombra(CONTATTI), 360, 900, pop(t, a + (b - a) * 0.5, 0.4) * 0.92)
    metti_avatar(L, av, t, a)
    sottotitolo(L, t, avatar=True)

# ---------- render ----------
def main():
    out = P('lavoro', 'video_muto.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast' if ANTE else 'medium', '-crf', '20', '-pix_fmt', 'yuv420p', out],
                           stdin=subprocess.PIPE)
    av_src = P('avatar', 'avatar.webm'); d1 = dur(P('voce', 's1.wav'))
    av1 = Avatar(av_src, 0, VIS[0][1] - SC[0][0]); av9 = Avatar(av_src, d1 + 0.6, VIS[8][1] - SC[8][0])
    c3 = Clip(P('clip', 's3.mp4'), VIS[2][1] - VIS[2][0], 'eq=brightness=-0.06'); c5 = Clip(P('clip', 's5.mp4'), VIS[4][1] - VIS[4][0], 'eq=brightness=-0.06')
    n = int(DUR * FPS)
    for i in range(n):
        t = i / FPS
        sc = next(j for j, (x, y) in enumerate(VIS) if x <= t < y) if t < VIS[-1][1] else 8
        a, b = SC[sc]
        fondo = Image.new('RGB', (W, H)); L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if sc == 0:
            if t >= a: s1(t, a, b, fondo, L, av1)
            else: fondo.paste(G_NOTTE); incolla(L, ombra(TEL), 330, 840, 0.9)
        elif sc == 1: s2(t, a, b, fondo, L)
        elif sc == 2: s3(t, a, b, fondo, L, c3)
        elif sc == 3: s4(t, a, b, fondo, L)
        elif sc == 4: s5(t, a, b, fondo, L, c5)
        elif sc == 5: s6(t, a, b, fondo, L)
        elif sc == 6: s7(t, a, b, fondo, L)
        elif sc == 7: s8(t, a, b, fondo, L)
        else: s9(t, a, b, fondo, L, av9)
        testata(L, t)
        fr = fondo.convert('RGBA'); fr.alpha_composite(L)
        # dissolvenza nera all'inizio e alla fine
        f_ = min(1, t / 0.3, (DUR - t) / 0.6)
        if f_ < 1: fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr, max(f_, 0))
        enc.stdin.write(fr.convert('RGB').tobytes())
        if i % 300 == 0: print(f'{t:5.1f}/{DUR:.1f}', flush=True)
    enc.stdin.close(); enc.wait()
    for x in (av1, av9, c3, c5): x.chiudi()
    import json; json.dump({'scene': SC, 'durata': DUR}, open(P('lavoro', 'tempi.json'), 'w'))
    print('ok', out, DUR)

if __name__ == '__main__':
    main()
