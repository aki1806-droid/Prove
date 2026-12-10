"""Montaggio delle due varianti per il presidio ULSS 6 di Schiavonia (14/12/2026).
    python3 monta.py A|B   ->  output/Schiavonia_14dic_<A|B>.mp4
Ogni fotogramma: fondo (clip HeyGen preparata con ffmpeg, o tinta) + grafica disegnata con PIL. Poi audio a parte."""
import json, math, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
V = sys.argv[1].upper(); W, H, FPS = 1080, 1920, 30
LAV = P('montaggio_' + V); os.makedirs(LAV, exist_ok=True); os.makedirs(P('output'), exist_ok=True)
T = json.load(open(P('voce', f'{V}-tempi.json'))); B = T['blocchi']; DUR = T['durata']

# ---------- font ----------
FD = P('montaggio_font'); os.makedirs(FD, exist_ok=True)
def _mont(w):
    p = f'{FD}/m{w}.ttf'
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont
        f = TTFont(P('..', 'strumenti', 'leggende', 'font', f'montserrat-latin-{w}-normal.woff2')); f.flavor = None; f.save(p)
    return p
PROMO = P('..', 'ei-promo-volo-in-regalo', 'font')
def F(k, px, peso=None):
    path = {'m8': _mont('800'), 'm9': _mont('900'), 'cors': f'{PROMO}/CormorantGaramond-Italic[wght].ttf',
            'corm': f'{PROMO}/CormorantGaramond[wght].ttf', 'jost': f'{PROMO}/Jost[wght].ttf'}[k]
    f = ImageFont.truetype(path, int(px))
    if peso:
        try: f.set_variation_by_axes([peso])
        except Exception: pass
    return f

ROSSO, GIALLO, VERDE, ANTR, BIANCO = (214, 40, 40), (255, 204, 0), (0, 122, 58), (24, 27, 32), (255, 255, 255)
INCH, CARTA = (34, 44, 70), (250, 244, 230)
LOGO = Image.open(P('..', 'pdro-mobilitazione-schiavonia-14-dicembre', 'allegati', 'logo_cisl_fp_pdro.png')).convert('RGBA')
LOGO = LOGO.resize((300, int(300 * LOGO.height / LOGO.width)), Image.LANCZOS)
LOGO_B = Image.new('RGBA', (LOGO.width + 36, LOGO.height + 24), (255, 255, 255, 235)); LOGO_B.alpha_composite(LOGO, (18, 12))
CONTATTI = [('Fabio Turato', '335 686 5715'), ('Brenda Bergo', '339 313 5967'),
            ('Emiliano Bedon', '346 743 0752'), ('Alessandro Piovan', '335 746 9671')]
MAIL = 'fp.padova.rovigo@cisl.it'

ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def pop(t, t0, d=0.25):            # 0..1 con piccolo rimbalzo
    x = (t - t0) / d
    if x <= 0: return 0
    if x >= 1: return 1
    return 1 + 0.18 * math.sin(math.pi * x) if x > 0.6 else ease(x / 0.6) * 1.1

def testo_c(d, y, s, f, fill, stroke=0, sf=(0, 0, 0), x=W / 2):
    d.text((x, y), s, font=f, fill=fill, anchor='ma', stroke_width=stroke, stroke_fill=sf)

def a_capo(d, s, f, larg):
    righe, r = [], ''
    for p in s.split():
        q = (r + ' ' + p).strip()
        if d.textlength(q, font=f) > larg and r: righe.append(r); r = p
        else: r = q
    return righe + [r]

def scala_testo(layer, testo, f, fill, cx, cy, k, stroke=0, sf=(0, 0, 0)):
    """Disegna testo centrato in (cx, cy) scalato di k (per i pop)."""
    if k <= 0.01: return
    tmp = Image.new('RGBA', (W, 700), (0, 0, 0, 0)); dd = ImageDraw.Draw(tmp)
    dd.text((W / 2, 350), testo, font=f, fill=fill, anchor='mm', stroke_width=stroke, stroke_fill=sf)
    bb = tmp.getbbox()
    if not bb: return
    tmp = tmp.crop(bb); w, h = int(tmp.width * k), int(tmp.height * k)
    if w < 2 or h < 2: return
    tmp = tmp.resize((w, h), Image.LANCZOS); layer.alpha_composite(tmp, (int(cx - w / 2), int(cy - h / 2)))

# ---------- sottotitoli (fascia bassa) ----------
def blocchi_sub(testi):
    """testi: per ogni blocco voce la frase pulita -> lista (t0, t1, riga) a pezzi di ~34 caratteri, tempo ∝ caratteri."""
    out = []
    for (a, b), s in zip(B, testi):
        if not s: continue
        pezzi, r = [], ''
        for p in s.split():
            q = (r + ' ' + p).strip()
            if len(q) > 34 and r: pezzi.append(r); r = p
            else: r = q
            if r.endswith(('.', ',', ':', '?')) and len(r) > 18: pezzi.append(r); r = ''
        if r: pezzi.append(r)
        tot = sum(len(x) for x in pezzi); t = a
        for x in pezzi:
            d = (b - a) * len(x) / tot; out.append((t, t + d, x)); t += d
    return out

def disegna_sub(layer, subs, t, y=1500):
    for a, b, s in subs:
        if a <= t < b:
            d = ImageDraw.Draw(layer); f = F('m9', 50)
            testo_c(d, y, s, f, BIANCO, stroke=7)
            return

# ---------- fondi: clip preparate da ffmpeg ----------
def prepara(nome, durata, extra='', velocita=None):
    """Porta la clip a 1080x1920, 30 fps, lunga `durata` (rallentata se serve, poi fermo immagine)."""
    src = P('clip', nome + '.mp4')
    dsrc = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))
    k = velocita or max(1.0, min(durata / dsrc, 2.2))
    vf = (f'scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setpts={k}*PTS,fps={FPS},'
          f'tpad=stop_mode=clone:stop_duration={durata}' + (',' + extra if extra else ''))
    return ['ffmpeg', '-v', 'quiet', '-i', src, '-vf', vf, '-t', f'{durata}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-']

class Fondo:
    def __init__(self, cmd): self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE); self.last = None
    def frame(self):
        buf = self.p.stdout.read(W * H * 3)
        if len(buf) == W * H * 3: self.last = Image.frombuffer('RGB', (W, H), buf).copy()
        return self.last.copy() if self.last else Image.new('RGB', (W, H), ANTR)
    def chiudi(self): self.p.stdout.close(); self.p.wait()

def tinta(c): return lambda: Image.new('RGB', (W, H), c)

SCURO = 'eq=brightness=-0.18:saturation=0.75,gblur=sigma=2'
MOLTO_SCURO = 'eq=brightness=-0.30:saturation=0.6,gblur=sigma=10'
SFOCATO_CALDO = 'gblur=sigma=14,eq=brightness=-0.05:saturation=0.9'

# ---------- elementi ricorrenti ----------
def logo(layer): layer.alpha_composite(LOGO_B, (40, 70))

def pillola(layer, t, testo='PRESIDIO · LUN 14/12'):
    d = ImageDraw.Draw(layer); f = F('m9', 34); w = d.textlength(testo, font=f) + 80
    x, y = W - w - 40, 92
    d.rounded_rectangle((x, y, x + w, y + 62), 31, fill=ROSSO + (240,))
    if int(t * 2) % 2 == 0: d.ellipse((x + 22, y + 22, x + 40, y + 40), fill=BIANCO)
    d.text((x + 54, y + 31), testo, font=f, fill=BIANCO, anchor='lm')

def nastro(layer, y, h=70, off=0.0, alfa=255):
    """Nastro di segnalazione giallo e nero, inclinato e in movimento."""
    band = Image.new('RGBA', (W + 400, h), GIALLO + (alfa,)); d = ImageDraw.Draw(band)
    passo = 90; o = int(off) % passo
    for x in range(-passo * 2 + o, W + 400, passo):
        d.polygon([(x, h), (x + 45, 0), (x + 90, 0), (x + 45, h)], fill=(20, 20, 20, alfa))
    band = band.rotate(-4, expand=True, resample=Image.BICUBIC)
    layer.alpha_composite(band, (-200, int(y - band.height / 2)))

def scheda_finale(layer, t, chiaro=False):
    d = ImageDraw.Draw(layer)
    x0, x1, y0 = 60, 1020, 1060
    d.rounded_rectangle((x0, y0, x1, y0 + 560), 28, fill=(255, 255, 255, 245))
    d.rounded_rectangle((x0, y0, x1, y0 + 100), 28, fill=VERDE + (255,)); d.rectangle((x0, y0 + 60, x1, y0 + 100), fill=VERDE)
    d.text((W / 2, y0 + 50), 'PER INFORMAZIONI · ULSS 6 EUGANEA', font=F('m9', 38), fill=BIANCO, anchor='mm')
    for i, (n, num) in enumerate(CONTATTI):
        x = x0 + 40 + (i % 2) * 470; y = y0 + 140 + (i // 2) * 150
        d.text((x, y), n, font=F('m8', 32), fill=(80, 88, 96)); d.text((x, y + 44), num, font=F('m9', 52), fill=ANTR)
    d.line((x0 + 40, y0 + 450, x1 - 40, y0 + 450), fill=(205, 208, 212), width=3)
    d.text((W / 2, y0 + 505), MAIL, font=F('m8', 44), fill=(1, 86, 45), anchor='mm')


# =====================================================================================
#  A · CONTO ALLA ROVESCIA
# =====================================================================================
def scene_A():
    b = B; fine = DUR
    SUB = blocchi_sub([
        'Trecento. Sono i posti di lavoro persi in quattro anni all\'ULSS 6 Euganea.',
        'Centocinquanta. Gli infermieri che mancano. Almeno.',
        'Cento. Gli operatori socio sanitari che mancano. E poi medici, tecnici, amministrativi.',
        'Ferie rinviate. Riposi saltati. Il telefono che suona di nuovo.',
        'La disponibilità del personale non può essere la soluzione. Servono assunzioni.',
        'Lunedì 14 dicembre, dalle 12:30 alle 14:30, davanti all\'ospedale di Schiavonia. Partecipiamo tutti.'])
    tagli = [0, b[1][0] - 0.45, b[2][0] - 0.45, b[3][0] - 0.5, b[4][0] - 0.4, b[5][0] - 0.5, b[5][1] + 0.25, fine]

    def numero(n, sotto1, sotto2, t0, tl):
        def g(layer, t):
            d = ImageDraw.Draw(layer)
            x = ease((t - t0 + 0.35) / 0.35); val = int(n * x)
            scala_testo(layer, str(val), F('m9', 400), BIANCO, W / 2, 760, pop(t, t0 - 0.35, 0.4), stroke=4, sf=(0, 0, 0))
            k2 = ease((t - t0 - 0.25) / 0.3)
            if k2 > 0:
                y = 1030 + 30 * (1 - k2)
                d.rectangle((100, y - 8, 980, y + 92), fill=ROSSO + (int(235 * k2),))
                d.text((W / 2, y + 42), sotto1, font=F('m9', 58), fill=BIANCO + (int(255 * k2),), anchor='mm')
            k3 = ease((t - t0 - 0.7) / 0.3)
            if k3 > 0 and sotto2:
                d.text((W / 2, 1160), sotto2, font=F('m8', 46), fill=GIALLO + (int(255 * k3),), anchor='ma')
            disegna_sub(layer, SUB, t + tl)
        return g

    def scena0(layer, t):        # 300
        numero(300, 'POSTI DI LAVORO PERSI', 'in 4 anni · ULSS 6 Euganea', b[0][0], 0)(layer, t)
    def scena1(layer, t):
        numero(150, 'INFERMIERI MANCANO', 'almeno', b[1][0], 0)(layer, t)
    def scena2(layer, t):
        numero(100, 'OPERATORI SOCIO SANITARI', 'mancano', b[2][0], 0)(layer, t)
        d = ImageDraw.Draw(layer); t1 = b[2][0] + (13.36 - 10.04) / 1.04
        for i, s in enumerate(['+ MEDICI', '+ TECNICI', '+ AMMINISTRATIVI']):
            k = pop(t, t1 + i * 0.55, 0.25)
            if k > 0: scala_testo(layer, s, F('m9', 54), GIALLO, W / 2, 1270 + i * 78, k, stroke=5)
    def scena3(layer, t):        # telefono
        t0 = b[3][0]; righe = [('FERIE RINVIATE', 0), ('RIPOSI SALTATI', (18.08 - 16.64) / 1.04),
                                ('IL TELEFONO SUONA', (19.36 - 16.64) / 1.04), ('DI NUOVO.', (20.4 - 16.64) / 1.04)]
        for i, (s, dt) in enumerate(righe):
            k = pop(t, t0 + dt - 0.1, 0.22)
            if k > 0:
                f = F('m9', 84 if i < 2 else 72); c = BIANCO if i != 1 else GIALLO
                scala_testo(layer, s, f, c, W / 2, 520 + i * 120, k, stroke=8)
        if t > t0 + 0.2: d = ImageDraw.Draw(layer); d.line((150, 520 + 40, 150 + 780 * ease((t - t0 - 0.2) / 0.3), 520 + 10), fill=ROSSO, width=12)
        disegna_sub(layer, SUB, t)
    def scena4(layer, t):        # servono assunzioni
        nastro(layer, 360, off=t * 120); nastro(layer, 1640, off=-t * 120)
        d = ImageDraw.Draw(layer); t0 = b[4][0]; f = F('m8', 62)
        righe = ['La disponibilità', 'del personale', 'non può essere', 'la soluzione.']
        for i, s in enumerate(righe):
            k = ease((t - t0 - i * 0.45) / 0.3)
            if k > 0: d.text((W / 2, 560 + i * 86 + 20 * (1 - k)), s, font=f, fill=BIANCO + (int(255 * k),), anchor='ma')
        t1 = t0 + (24.88 - 21.32) / 1.04
        k = pop(t, t1 - 0.05, 0.3)
        if k > 0:
            scala_testo(layer, 'SERVONO', F('m9', 120), GIALLO, W / 2, 1060, k, stroke=6)
            scala_testo(layer, 'ASSUNZIONI.', F('m9', 132), ROSSO, W / 2, 1200, k, stroke=8, sf=BIANCO)
        disegna_sub(layer, SUB, t)
    def scena5(layer, t):        # appuntamento
        d = ImageDraw.Draw(layer); t0 = b[5][0]
        k = ease((t - t0 + 0.3) / 0.4)
        d.rounded_rectangle((90, 470 + 60 * (1 - k), 990, 1330 + 60 * (1 - k)), 30, fill=(255, 255, 255, int(245 * k)))
        if k > 0.3:
            yy = 470 + 60 * (1 - k)
            d.rounded_rectangle((90, yy, 990, yy + 150), 30, fill=ROSSO); d.rectangle((90, yy + 100, 990, yy + 150), fill=ROSSO)
            d.text((W / 2, yy + 78), 'LUNEDÌ', font=F('m9', 80), fill=BIANCO, anchor='mm')
            d.text((W / 2, yy + 300), '14', font=F('m9', 250), fill=ANTR, anchor='mm')
            d.text((W / 2, yy + 470), 'DICEMBRE', font=F('m9', 84), fill=ANTR, anchor='mm')
            k2 = ease((t - t0 - (28.08 - 26.4) / 1.04) / 0.3)
            d.text((W / 2, yy + 590), '12:30 – 14:30', font=F('m9', 78), fill=ROSSO + (int(255 * k2),), anchor='mm')
            k3 = ease((t - t0 - (30.53 - 26.4) / 1.04) / 0.3)
            d.text((W / 2, yy + 700), 'OSPEDALE DI SCHIAVONIA', font=F('m9', 56), fill=(1, 86, 45, int(255 * k3)), anchor='mm')
        k4 = pop(t, t0 + (32.4 - 26.4) / 1.04, 0.3)
        if k4 > 0: scala_testo(layer, 'PARTECIPIAMO TUTTI!', F('m9', 74), GIALLO, W / 2, 1450, k4, stroke=8)
    def scena6(layer, t):        # chiusura
        nastro(layer, 400, off=t * 80)
        scala_testo(layer, 'PARTECIPIAMO', F('m9', 110), BIANCO, W / 2, 620, 1, stroke=6)
        scala_testo(layer, 'TUTTI!', F('m9', 150), GIALLO, W / 2, 770, 1, stroke=7)
        d = ImageDraw.Draw(layer)
        d.text((W / 2, 900), 'Lun 14/12 · 12:30–14:30 · Ospedale di Schiavonia', font=F('m8', 40), fill=BIANCO, anchor='mm')
        scheda_finale(layer, t)

    fondi = [
        lambda d: prepara('A_orologio', d, SCURO, velocita=1.0),
        lambda d: prepara('A_orologio', d, MOLTO_SCURO + ',hflip', velocita=1.2),
        lambda d: prepara('A_orologio', d, MOLTO_SCURO, velocita=0.9),
        lambda d: prepara('A_telefono', d, 'eq=brightness=-0.12:saturation=0.85'),
        None,
        lambda d: prepara('A_orologio', d, 'gblur=sigma=18,eq=brightness=-0.25'),
        None,
    ]
    disegni = [scena0, scena1, scena2, scena3, scena4, scena5, scena6]
    flash = [tagli[1], tagli[2], tagli[3], tagli[4], tagli[5]]
    return tagli, fondi, disegni, flash


# =====================================================================================
#  B · LETTERA AI CITTADINI
# =====================================================================================
def foglio(layer, righe, t, t0s, y0=560, h=None, titolo=None, spunte=False):
    """Un foglio di carta con righe scritte a mano, lettera per lettera, a partire dai tempi t0s."""
    d = ImageDraw.Draw(layer); f = F('cors', 66, 500)
    hh = h or (180 + len(righe) * 96)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((96, y0 + 14, 996, y0 + hh + 14), 10, fill=(0, 0, 0, 110))
    layer.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)))
    d.rounded_rectangle((90, y0, 990, y0 + hh), 10, fill=CARTA + (250,))
    for i in range(len(righe) + 1):
        y = y0 + 130 + i * 96; d.line((140, y, 940, y), fill=(206, 196, 176), width=2)
    d.line((180, y0 + 20, 180, y0 + hh - 20), fill=(222, 150, 150), width=2)
    for i, (s, ts) in enumerate(zip(righe, t0s)):
        n = int(max(0, (t - ts)) * 26)
        if n <= 0: continue
        x = 210
        if s.startswith('~'): s = s[1:]; x = 270
        elif spunte and i > 0:
            k = ease((t - ts) / 0.3); d.line((200, y0 + 100 + i * 96, 220, y0 + 118 + i * 96), fill=VERDE, width=7)
            d.line((220, y0 + 118 + i * 96, 252, y0 + 80 + i * 96), fill=VERDE, width=7); x = 270
        d.text((x, y0 + 122 + i * 96), s[:n], font=f, fill=INCH, anchor='ls')

def scene_B():
    b = B; fine = DUR
    SUB = blocchi_sub([
        '', 'Quando entri in un ospedale o in un servizio dell\'ULSS 6, trovi qualcuno che si prende cura di te. '
            'Magari è stato richiamato dal suo giorno di riposo. Magari ha rinviato le ferie.',
        '', 'Se ricevi ancora cure di qualità, è grazie a chi lavora. Ma la disponibilità del personale non può essere la soluzione.',
        '', 'Difendere chi cura significa difendere la tua salute. Lunedì 14 dicembre, dalle 12:30 alle 14:30, '
            'siamo davanti all\'ospedale di Schiavonia. Vieni anche tu.'])
    mezzo1 = b[1][0] + (8.96 - 3.04)     # «Magari è stato richiamato…»
    tagli = [0, b[1][0] - 0.5, mezzo1 - 0.2, b[2][0] - 0.5, b[3][0] - 0.5, b[4][0] - 0.5, b[5][0] - 0.5, b[5][1] + 0.4, fine]

    def s0(layer, t):
        foglio(layer, ['Cara cittadina,', 'caro cittadino,'], t, [b[0][0] - 0.1, b[0][0] + 1.0], y0=640)
    def s1(layer, t): disegna_sub(layer, SUB, t)
    def s2(layer, t): disegna_sub(layer, SUB, t)
    def s3(layer, t):
        t0 = b[2][0]
        foglio(layer, ['in quattro anni', '300 posti di lavoro persi.', 'Mancano almeno', '150 infermieri e', '100 operatori socio sanitari,',
                       'oltre a medici, tecnici', 'e amministrativi.'], t,
               [t0, t0 + 1.0, t0 + 3.4, t0 + 4.3, t0 + 5.6, t0 + 7.8, t0 + 9.0], y0=380)
    def s4(layer, t):
        d = ImageDraw.Draw(layer); t1 = b[3][0] + (28.72 - 24.96)
        k = ease((t - t1) / 0.5)
        if k > 0:
            d.rounded_rectangle((80, 560, 1000, 960), 24, fill=(250, 244, 230, int(232 * k)))
            for i, s in enumerate(['«La disponibilità del personale', 'non può essere', 'la soluzione.»']):
                d.text((W / 2, 650 + i * 100), s, font=F('cors', 74, 600), fill=INCH + (int(255 * k),), anchor='mm')
        disegna_sub(layer, SUB, t)
    def s5(layer, t):
        t0 = b[4][0]
        foglio(layer, ['Per questo chiediamo:', 'un piano straordinario', '~di assunzioni', 'organici adeguati',
                       'il rispetto di ferie e riposi', 'impegni con tempi certi'], t,
               [t0, t0 + 1.2, t0 + 2.2, t0 + 3.3, t0 + 4.6, t0 + 6.5], y0=440, spunte=True)
    def s6(layer, t):
        d = ImageDraw.Draw(layer); t1 = b[5][0] + (45.03 - 41.36)
        k = ease((t - t1 + 0.2) / 0.4)
        if k > 0:
            y = 1040 + 40 * (1 - k)
            d.rounded_rectangle((90, y, 990, y + 330), 26, fill=(255, 255, 255, int(242 * k)))
            d.text((W / 2, y + 70), 'LUNEDÌ 14 DICEMBRE', font=F('m9', 64), fill=(1, 86, 45, int(255 * k)), anchor='mm')
            d.text((W / 2, y + 160), '12:30 – 14:30', font=F('m9', 74), fill=ANTR + (int(255 * k),), anchor='mm')
            d.text((W / 2, y + 255), 'davanti all\'Ospedale di Schiavonia', font=F('cors', 58, 600), fill=INCH + (int(255 * k),), anchor='mm')
        else:
            disegna_sub(layer, SUB, t)
        t2 = b[5][0] + (51.73 - 41.36)
        k2 = pop(t, t2, 0.35)
        if k2 > 0: scala_testo(layer, 'Vieni anche tu.', F('cors', 110, 700), BIANCO, W / 2, 1480, k2, stroke=3, sf=(40, 30, 20))
    def s7(layer, t):
        d = ImageDraw.Draw(layer)
        d.text((W / 2, 560), 'Difendere chi cura significa', font=F('cors', 84, 600), fill=BIANCO, anchor='mm')
        d.text((W / 2, 670), 'difendere la tua salute.', font=F('cors', 84, 600), fill=BIANCO, anchor='mm')
        d.text((W / 2, 830), 'Lun 14/12 · 12:30–14:30 · Ospedale di Schiavonia', font=F('m8', 38), fill=GIALLO, anchor='mm')
        scheda_finale(layer, t)

    fondi = [
        lambda d: prepara('B_scrivania', d, 'eq=brightness=-0.04'),
        lambda d: prepara('B_mani', d),
        lambda d: prepara('B_postazione', d),
        lambda d: prepara('B_scrivania', d, SFOCATO_CALDO, velocita=1.6),
        lambda d: prepara('B_mani', d, 'gblur=sigma=6,eq=brightness=-0.1', velocita=1.5),
        lambda d: prepara('B_postazione', d, SFOCATO_CALDO, velocita=1.6),
        lambda d: prepara('B_piazza', d),
        lambda d: prepara('B_piazza', d, 'gblur=sigma=16,eq=brightness=-0.22', velocita=1.8),
    ]
    return tagli, fondi, [s0, s1, s2, s3, s4, s5, s6, s7], []


# =====================================================================================
tagli, fondi, disegni, flash = scene_A() if V == 'A' else scene_B()
muto = P(LAV, 'video_muto.mp4')
out = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                        '-i', '-', '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', muto],
                       stdin=subprocess.PIPE)
N = int(round(DUR * FPS)); sc = -1; fondo = None
for i in range(N):
    t = i / FPS
    k = max(j for j in range(len(tagli) - 1) if tagli[j] <= t)
    if k != sc:
        if fondo: fondo.chiudi()
        sc = k; durs = tagli[k + 1] - tagli[k] + 0.1
        fondo = Fondo(fondi[k](durs)) if fondi[k] else None
        print('scena', k, round(tagli[k], 2), flush=True)
    img = fondo.frame() if fondo else Image.new('RGB', (W, H), ANTR)
    if fondo is None and V == 'A':      # fondo antracite con vignetta rossa che pulsa
        a = 0.5 + 0.5 * math.sin(t * 5)
        g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse((-200, 500, W + 200, 1500), fill=(160, 20, 20, int(70 + 50 * a)))
        img = Image.alpha_composite(img.convert('RGBA'), g.filter(ImageFilter.GaussianBlur(120))).convert('RGB')
    layer = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    disegni[k](layer, t); logo(layer)
    if V == 'A': pillola(layer, t)
    fr = Image.alpha_composite(img.convert('RGBA'), layer)
    # dissolvenza al nero breve ai tagli per B, flash bianco per A
    for tf in flash:
        if 0 <= t - tf < 0.1:
            fr = Image.blend(fr, Image.new('RGBA', (W, H), (255, 255, 255, 255)), 0.85 - (t - tf) * 8)
    if V == 'B':
        for tf in tagli[1:-1]:
            dd = abs(t - tf)
            if dd < 0.25: fr = Image.blend(fr, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 0.75 * (1 - dd / 0.25))
        if t < 0.6: fr = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fr, t / 0.6)
    out.stdin.write(fr.convert('RGB').tobytes())
if fondo: fondo.chiudi()
out.stdin.close(); out.wait()
print('muto', muto)
