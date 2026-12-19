"""Montaggio «Nidi aziendali: la Regione annuncia 900 mila euro» (provinciale, tutta la sanità; voce «Luca» su Higgsfield, senza avatar).
    python3 voce.py
    python3 monta.py prepara                 -> clip solo in avanti + fermo con zoom lento (lavoro/avN_16x9.mp4, avN_9x16.mp4)
    python3 monta.py 16x9 anteprima [scene]  -> fotogrammi chiave in lavoro/ante_*.jpg
    python3 monta.py 16x9 | 9x16             -> lavoro/muto_<formato>.mp4 (scene in parallelo)
    python3 mixa.py 16x9 | 9x16              -> output/...
16:9: voci s0..s7; reel 9:16: voci q1..q7. Niente avatar, niente sottotitoli (regola del 16/12)."""
import json, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
os.makedirs(P('lavoro'), exist_ok=True); os.makedirs(P('output'), exist_ok=True)
FMT = next((a for a in sys.argv[1:] if a in ('16x9', '9x16')), '16x9')
ANTE = 'anteprima' in sys.argv
W, H = (1920, 1080) if FMT == '16x9' else (1080, 1920)
FPS = 30
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))

# ---------------- testi della voce (per i tempi in proporzione ai caratteri) ----------------
VOCE16 = [l.split('. ', 1)[1].replace('[AVATAR] ', '') for l in open(P('COPIONE.md')).read().split('## Video 16:9')[1].split('## Reel')[0].strip().split('\n') if l[:2].rstrip('.').isdigit()]
VOCE9 = [l.split('. ', 1)[1] for l in open(P('COPIONE.md')).read().split('## Reel 9:16')[1].split('## Immagini')[0].strip().split('\n') if l[:2].rstrip('.').isdigit()]
if FMT == '16x9':
    VOCI = [P('voce', f's{i}.wav') for i in range(8)]; TESTI = VOCE16; CLIP_DI = list(range(8))
    GAP, INTRO, CODA = 0.7, 0.5, 4.5
else:
    VOCI = [P('voce', f'q{i}.wav') for i in range(1, 8)]; TESTI = VOCE9; CLIP_DI = [0, 1, 2, 3, 5, 6, 7]
    GAP, INTRO, CODA = 0.45, 0.4, 4.0
N = len(VOCI)
SC = []; t = INTRO
for v in VOCI:
    d = dur(v); SC.append((t, t + d)); t += d + GAP
DUR = SC[-1][1] + CODA
VIS = [(0 if i == 0 else SC[i][0] - GAP / 2, SC[i + 1][0] - GAP / 2 if i < N - 1 else DUR) for i in range(N)]
def quando(i, frammento, dopo=0.0):
    """istante (assoluto) in cui cade `frammento` nel parlato della scena i (0-based)"""
    v = TESTI[i]; p = v.find(frammento)
    if p < 0: raise ValueError(f'{i}: {frammento}')
    a, b = SC[i]; return a + (b - a) * p / len(v) + dopo

# ---------------- grafica ----------------
FD = P('..', 'ccnl-sanita-firma-2027', 'lavoro', 'font')
_c = {}
def F(k, px):
    key = (k, int(px))
    if key not in _c:
        _c[key] = ImageFont.truetype({'m8': f'{FD}/m800.ttf', 'm9': f'{FD}/m900.ttf', 'i': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                                      'im': '/usr/share/fonts/opentype/inter/Inter-Medium.otf', 'dj': '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'}[k], int(px))
    return _c[key]
VERDE, VERDE_S, GIALLO, BIANCO, NERO, ROSSO = (0, 122, 58), (0, 70, 38), (255, 204, 0), (255, 255, 255), (20, 22, 26), (214, 4, 43)
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def k(t, t0, d=0.35): return ease((t - t0) / d)

def incolla(L, im, x, y, a=1.0, dx=0, dy=0):
    if a <= 0.01: return
    if a < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    L.alpha_composite(im, (int(x + dx * (1 - a)), int(y + dy * (1 - a))))

def scritta(testo, f, fill, pad=0):
    bb = ImageDraw.Draw(Image.new('RGBA', (1, 1))).textbbox((0, 0), testo, font=f)
    im = Image.new('RGBA', (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), testo, font=f, fill=fill); return im

def a_capo(testo, f, maxw):
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1))); righe, r = [], ''
    for p in testo.split():
        q = (r + ' ' + p).strip()
        if d.textlength(q, font=f) > maxw and r: righe.append(r); r = p
        else: r = q
    return righe + [r]

def blocco(testo, f, fill, maxw, inter=1.12):
    righe = a_capo(testo, f, maxw); h = int(f.size * inter)
    im = Image.new('RGBA', (int(maxw), h * len(righe) + int(f.size * 0.3)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, r in enumerate(righe): d.text((0, j * h), r, font=f, fill=fill)
    bb = im.getbbox(); return im.crop((0, 0, bb[2], bb[3])) if bb else im

def chip(testo, px, fg=NERO, bg=GIALLO, padx=24, pady=12):
    s = scritta(testo, F('m9', px), fg)
    im = Image.new('RGBA', (s.width + 2 * padx, s.height + 2 * pady), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), min(im.height // 2, 22), fill=bg + (255,))
    im.alpha_composite(s, (padx, pady)); return im

def riga(segno, testo, colore, larg, px=40):
    """scheda bianca con un bollino colorato (segno) e il testo"""
    f = F('i', px); tb = blocco(testo, f, NERO, larg - 150)
    h = max(tb.height + 44, 96)
    im = Image.new('RGBA', (larg, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, larg - 1, h - 1), 22, fill=(255, 255, 255, 245))
    fs = F('dj' if not segno.lstrip('+−').isdigit() else 'm9', 34 if len(segno) < 3 else 28)
    bw = max(60, int(d.textlength(segno, font=fs)) + 24)
    d.rounded_rectangle((18, h / 2 - 30, 18 + bw, h / 2 + 30), 16, fill=colore + (255,))
    d.text((18 + bw / 2, h / 2), segno, font=fs, fill=BIANCO, anchor='mm')
    im.alpha_composite(tb, (bw + 42, (h - tb.height) // 2)); return im

# velo scuro per leggere sopra le clip
def velo_img():
    if FMT == '16x9':
        x = np.linspace(0, 1, W)[None, :]; a = np.clip(1.25 - x * 1.6, 0, 1) * 225
        a = np.repeat(a, H, 0)
    else:
        y = np.linspace(0, 1, H)[:, None]; a = (0.55 + 0.35 * np.clip(1 - abs(y - 0.55) * 2.2, 0, 1)) * 200
        a = np.repeat(a, W, 1)
    v = Image.new('RGBA', (W, H), (0, 28, 14, 255)); v.putalpha(Image.fromarray(a.astype(np.uint8), 'L')); return v
VELO = velo_img()

_LG = Image.open(P('..', 'pdro-mobilitazione-schiavonia-14-dicembre', 'allegati', 'logo_cisl_fp_pdro.png')).convert('RGBA')
LW = 230 if FMT == '16x9' else 260
_LG = _LG.resize((LW, round(LW * _LG.height / _LG.width)), Image.LANCZOS)
LOGO = Image.new('RGBA', (_LG.width + 36, _LG.height + 24), (0, 0, 0, 0))
ImageDraw.Draw(LOGO).rounded_rectangle((0, 0, LOGO.width - 1, LOGO.height - 1), 16, fill=(255, 255, 255, 240))
LOGO.alpha_composite(_LG, (18, 12))
TESTATA = chip('SANITÀ PADOVA ROVIGO · NIDI AZIENDALI', 24 if FMT == '16x9' else 26, fg=GIALLO, bg=NERO)
def testata(L, t):
    m = 40
    L.alpha_composite(LOGO, (m, m))
    L.alpha_composite(TESTATA, (W - m - TESTATA.width, m + (LOGO.height - TESTATA.height) // 2))
    d = ImageDraw.Draw(L); yb = m + LOGO.height + 16
    d.rounded_rectangle((m, yb, W - m, yb + 8), 4, fill=(255, 255, 255, 90))
    d.rounded_rectangle((m, yb, m + (W - 2 * m) * min(t / DUR, 1), yb + 8), 4, fill=GIALLO + (255,))

# ---------------- clip e avatar ----------------
def prepara():
    """clip solo in avanti (mai avanti e indietro: Achille, 18/12), rallentata 1,5x; poi l'ultimo fotogramma resta fermo.
    Su tutta la durata una lenta spinta in avanti (zoom 1,00 -> 1,10), così il fermo immagine non si nota."""
    L = 36   # secondi: più lunga della scena più lunga
    for f, (w, h) in (('16x9', (1920, 1080)), ('9x16', (1080, 1920))):
        for c in range(8):
            out = P('lavoro', f'av{c}_{f}.mp4')
            if os.path.exists(out): continue
            W2, H2 = w * 3 // 2, h * 3 // 2
            vf = (f'[0:v:0]scale={W2}:{H2}:force_original_aspect_ratio=increase,crop={W2}:{H2},setpts=1.5*PTS,fps={FPS},'
                  f'tpad=stop_mode=clone:stop_duration={L},trim=duration={L},'
                  f"zoompan=z='1+0.10*on/({L}*{FPS})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={w}x{h}:fps={FPS},"
                  'eq=brightness=-0.04:saturation=1.05')
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('clip', f'c{c}.mp4'), '-filter_complex', vf, '-an',
                            '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], check=True)
            print(out)

class Flusso:
    def __init__(self, args, w, h, mode='RGB', vf=None):
        self.w, self.h, self.mode = w, h, mode; n = 4 if mode == 'RGBA' else 3
        self.n = w * h * n
        cmd = ['ffmpeg', '-v', 'quiet', *args] + (['-vf', vf] if vf else []) + ['-f', 'rawvideo', '-pix_fmt', 'rgba' if n == 4 else 'rgb24', '-']
        self.p = subprocess.Popen(cmd, stdout=subprocess.PIPE); self.last = None
    def frame(self):
        b = self.p.stdout.read(self.n)
        if len(b) == self.n: self.last = Image.frombuffer(self.mode, (self.w, self.h), b).copy()
        return self.last
    def chiudi(self):
        try: self.p.kill()
        except Exception: pass

def clip_flusso(c, inizio):
    return Flusso(['-ss', f'{inizio:.2f}', '-i', P('lavoro', f'av{c}_{FMT}.mp4')], W, H)

# ---------------- contenuti delle scene ----------------
X0 = 100 if FMT == '16x9' else 60
LARG = 1000 if FMT == '16x9' else 960
Y0 = 222 if FMT == '16x9' else 520
NTOT = 6 if FMT == '16x9' else 5

def titolo(L, t, a, n, tema):
    """chip «n/N» e tema in alto a sinistra della colonna"""
    if n: incolla(L, chip(f'{n}/{NTOT}', 30, fg=BIANCO, bg=VERDE), X0, Y0, k(t, a - 0.3), dx=-40)
    incolla(L, chip(tema, 30), X0 + (110 if n else 0), Y0, k(t, a - 0.2), dx=-40)

def colonna(L, t, i, voci, y):
    for fr, im in voci:
        t0 = quando(i, fr, -0.15) if isinstance(fr, str) else fr
        incolla(L, im, X0, y, k(t, t0), dy=30); y += im.height + (18 if FMT == '16x9' else 22)
    return y

def numero(L, t, t0, valore, fmt, x, y, px, colore=GIALLO, durata=1.2):
    n = valore * ease((t - t0) / durata)
    incolla(L, scritta(fmt(n), F('m9', px), colore), x, y, k(t, t0, 0.25))

it = lambda n: f'{int(round(n)):,}'.replace(',', '.')
euro = lambda n: f'{it(n)} €'
GRANDE = 150 if FMT == '16x9' else 170

def scena(i, t, L):
    a, b = SC[i]
    return (SCENE16 if FMT == '16x9' else SCENE9)[i](t, L, i, a, b)

TERR = [('AOUP', [('Achille Pagliaro', '391 127 1018'), ('Giovanna Vullo', '389 928 5301')]),
        ('IOV', [('Fabio Turato', '335 686 5715')]),
        ('ULSS 6', [('Fabio Turato', '335 686 5715'), ('Brenda Bergo', '339 313 5967'),
                    ('Emiliano Bedon', '346 743 0752'), ('Alessandro Piovan', '335 746 9671')]),
        ('ULSS 5', [('Carlo Cogo', '335 109 9506')])]

def contatti():
    """delegati di tutti i territori (metodo/REFERENTI-CISL-FP.md) e la mail provinciale"""
    due = FMT == '16x9'
    w = 1500 if due else 960; per = 2 if due else 1; rh = 56 if due else 54
    righe = [(lab, pp[j:j + per]) for lab, pp in TERR for j in range(0, len(pp), per)]
    h = 84 + 24 + rh * len(righe) + 10 * (len(TERR) - 1) + 24 + 96
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=(255, 255, 255, 250))
    d.rounded_rectangle((0, 0, w - 1, 84), 28, fill=VERDE + (255,)); d.rectangle((0, 50, w - 1, 84), fill=VERDE + (255,))
    d.text((32, 42), 'IL TUO DELEGATO CISL FP DI RIFERIMENTO', font=F('m9', 32 if due else 30), fill=BIANCO, anchor='lm')
    y = 84 + 24; prec = None; lw = 170 if due else 150
    for lab, pp in righe:
        if prec and lab != prec: y += 10
        if lab != prec:
            d.rounded_rectangle((24, y + 6, 24 + lw - 20, y + rh - 6), 14, fill=GIALLO + (255,))
            d.text((24 + (lw - 20) / 2, y + rh / 2), lab, font=F('m9', 28), fill=NERO, anchor='mm')
        cw = (w - lw - 40) / per
        for c, (n, num) in enumerate(pp):
            x = 24 + lw + c * cw
            d.text((x, y + rh / 2), n, font=F('i', 32), fill=(70, 78, 86), anchor='lm')
            d.text((x + cw - 24, y + rh / 2), num, font=F('m9', 34), fill=NERO, anchor='rm')
        prec = lab; y += rh
    d.rounded_rectangle((24, h - 100, w - 24, h - 24), 18, fill=VERDE_S + (255,))
    d.text((w / 2, h - 62), 'fp.padova.rovigo@cisl.it', font=F('m9', 40), fill=BIANCO, anchor='mm')
    return im
CONTATTI = None

def callout(testo):
    f = F('m9', 40 if FMT == '16x9' else 44); tb = blocco(testo, f, NERO, LARG - 60)
    im = Image.new('RGBA', (tb.width + 56, tb.height + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 20, fill=GIALLO + (255,))
    im.alpha_composite(tb, (28, 20)); return im

def territori(L, t, i, x, y, fr_list, px=34):
    """quattro chip dei territori che entrano uno dopo l'altro"""
    for (fr, nome) in fr_list:
        c = chip(nome, px, fg=BIANCO, bg=VERDE)
        incolla(L, c, x, y, k(t, quando(i, fr, -0.15)), dy=30); x += c.width + 16

# --- 16:9 ---
def s0(t, L, i, a, b):
    incolla(L, chip('CISL FP PADOVA ROVIGO · SANITÀ', 28, fg=BIANCO, bg=VERDE), X0, 210, k(t, a - 0.3), dx=-40)
    numero(L, t, a, 900000, euro, X0, 280, 170, durata=1.6)
    incolla(L, scritta('per i nidi di chi lavora in sanità', F('m9', 54), BIANCO), X0 + 6, 480, k(t, quando(i, 'per i nidi', -0.2)), dx=-40)
    incolla(L, callout('Voucher per le rette dell’asilo nido, per tutto il personale delle aziende sanitarie'), X0, 580,
            k(t, quando(i, 'La Regione', -0.2)), dy=30)
    territori(L, t, i, X0, 770, [('Azienda Ospedale', 'AOUP'), ('IOV', 'IOV'), ('ULSS sei', 'ULSS 6 EUGANEA'), ('ULSS cinque', 'ULSS 5 POLESANA')])

def s1(t, L, i, a, b):
    titolo(L, t, a, 1, 'LO STANZIAMENTO DELLA REGIONE')
    numero(L, t, a, 750000, euro, X0, Y0 + 80, GRANDE)
    incolla(L, scritta('per il triennio 2027-2029', F('i', 40), BIANCO), X0 + 6, Y0 + 90 + GRANDE, k(t, a + 0.6))
    colonna(L, t, i, [('più centocinquantamila', riga('+', '150.000 € con la prima variazione di bilancio', VERDE, LARG, 38)),
                      ('E nuovi asili', riga('+', 'Nuovi asili nido nelle strutture sanitarie', VERDE, LARG, 38)),
                      ('I criteri', riga('→', 'Criteri definiti dalla Giunta regionale', VERDE_S, LARG, 38))], Y0 + 330)

def s2(t, L, i, a, b):
    titolo(L, t, a, 2, 'DA DOVE NASCE')
    incolla(L, scritta('Camposampiero e Cittadella', F('m9', 60), BIANCO), X0, Y0 + 90, k(t, quando(i, 'Camposampiero', -0.2)), dx=-30)
    incolla(L, riga('40+', 'famiglie coinvolte', ROSSO, 560, 40), X0, Y0 + 190, k(t, quando(i, 'più di quaranta', -0.2)), dy=30)
    t0 = quando(i, 'quattrocentoventisette', -0.3)
    incolla(L, scritta('427 €', F('m9', 120), BIANCO), X0, Y0 + 330, k(t, t0), dx=-30)
    w1 = scritta('427 €', F('m9', 120), BIANCO).width; fr_ = scritta('›', F('m9', 120), GIALLO)
    incolla(L, fr_, X0 + w1 + 40, Y0 + 330, k(t, quando(i, 'a seicentocinquanta', -0.4)))
    incolla(L, scritta('650 €', F('m9', 120), ROSSO), X0 + w1 + 80 + fr_.width, Y0 + 330, k(t, quando(i, 'a seicentocinquanta', -0.2)), dx=30)
    incolla(L, scritta('retta mensile', F('i', 36), BIANCO), X0 + 6, Y0 + 470, k(t, t0 + 0.4))
    incolla(L, callout('+223 € al mese: oltre +52%'), X0, Y0 + 560, k(t, quando(i, 'Duecentoventitré', -0.2)), dy=30)

def s3(t, L, i, a, b):
    titolo(L, t, a, 3, 'LA CISL FP IN CAMPO')
    incolla(L, scritta('Non siamo rimasti a guardare.', F('m9', 62), BIANCO), X0, Y0 + 90, k(t, a), dx=-30)
    colonna(L, t, i, [('Il sette dicembre', riga('7/12', 'Nota all’Azienda ULSS 6', VERDE, LARG, 38)),
                      ('Il sedici dicembre', riga('16/12', 'Incontro con l’ULSS 6: utenze del nido a carico dell’Azienda', VERDE, LARG, 38)),
                      ('E già nel', riga('2022', '1.000 firme per un nido a Schiavonia', VERDE_S, LARG, 38))], Y0 + 230)

def s4(t, L, i, a, b):
    titolo(L, t, a, 4, 'ULSS 6 · DIPENDENTI FINO A 40 ANNI')
    numero(L, t, quando(i, 'più di settecentocinquanta', -0.3), 750, lambda n: f'{int(round(n))}+', X0, Y0 + 80, GRANDE)
    incolla(L, scritta('comparto e dirigenza medica', F('i', 40), BIANCO), X0 + 6, Y0 + 90 + GRANDE, k(t, quando(i, 'più di settecentocinquanta', 0.4)))
    y = Y0 + 330
    for j, (fr, n, lab) in enumerate((('Trecentosessantacinque', '365', 'Alta Padovana'), ('centonovantacinque', '195', 'Bassa Padovana'),
                                      ('novantacinque a Piove', '95', 'Piove di Sacco'), ('cento nei', '100', 'Distretti Padova'))):
        incolla(L, riga(n, lab, VERDE, 490, 38), X0 + (j % 2) * 510, y + (j // 2) * 116, k(t, quando(i, fr, -0.15)), dy=30)
    incolla(L, callout('Famiglie giovani, figli piccoli, turni che non si fermano'), X0, y + 250, k(t, quando(i, 'Famiglie giovani', -0.2)), dy=30)

def s5(t, L, i, a, b):
    titolo(L, t, a, 5, 'COSA CHIEDIAMO ADESSO')
    colonna(L, t, i, [('Tempi rapidi', riga('1', 'Voucher già sulle rette di gennaio 2027', VERDE, LARG, 40)),
                      ('Nuovi nidi', riga('2', 'Nuovi nidi a Piove di Sacco e a Schiavonia', VERDE, LARG, 40)),
                      ('E tavoli', riga('3', 'Tavoli con tutte le aziende: AOUP, IOV, ULSS 6, ULSS 5', VERDE, LARG, 40)),
                      ('perché il voucher', callout('Il voucher deve arrivare davvero a chi lavora, in ogni ospedale e distretto'))], Y0 + 100)

def s6(t, L, i, a, b):
    titolo(L, t, a, 6, 'UN GRANDE RISULTATO')
    incolla(L, blocco('Un grande risultato per le famiglie.', F('m9', 76), BIANCO, LARG), X0, Y0 + 90, k(t, a), dx=-30)
    incolla(L, riga('✓', 'Grazie al presidente Stefani, alla Regione e all’ULSS 6', VERDE, LARG, 38), X0, Y0 + 300,
            k(t, quando(i, 'Grazie', -0.2)), dy=30)
    incolla(L, callout('Ora certezze e tempi rapidi: il personale è al centro'), X0, Y0 + 430, k(t, quando(i, 'Ora servono', -0.2)), dy=30)

def s7(t, L, i, a, b):
    global CONTATTI
    if CONTATTI is None: CONTATTI = contatti()
    incolla(L, scritta('CISL FP Padova Rovigo', F('m9', 70), BIANCO), X0, 210, k(t, a), dx=-40)
    territori(L, t, i, X0, 310, [('Azienda Ospedale', 'AOUP'), ('IOV', 'IOV'), ("nell'ULSS sei", 'ULSS 6'), ("nell'ULSS cinque", 'ULSS 5')], 30)
    tc = quando(i, 'Per qualsiasi', -0.3)
    if t >= tc: incolla(L, CONTATTI, X0, 400, k(t, tc, 0.5), dy=40)
SCENE16 = [s0, s1, s2, s3, s4, s5, s6, s7]

# --- reel 9:16 ---
def r_gen(tema, n, grande, sotto, callout_t):
    def f(t, L, i, a, b):
        titolo(L, t, a, n, tema)
        y = Y0 + 110
        if grande: g = blocco(grande, F('m9', 110), GIALLO, LARG); incolla(L, g, X0, y, k(t, a + 0.1), dy=30); y += g.height + 40
        if sotto: s_ = blocco(sotto, F('i', 52), BIANCO, LARG); incolla(L, s_, X0, y, k(t, a + 0.5), dy=30); y += s_.height + 40
        if callout_t: incolla(L, callout(callout_t), X0, y + 20, k(t, a + (b - a) * 0.45), dy=30)
    return f
def r1(t, L, i, a, b):
    incolla(L, chip('CISL FP PADOVA ROVIGO · SANITÀ', 30, fg=BIANCO, bg=VERDE), X0, Y0 + 100, k(t, a - 0.3))
    numero(L, t, a, 900000, euro, X0, Y0 + 190, 150, durata=1.4)
    incolla(L, blocco('per i nidi di chi lavora in sanità', F('m9', 72), BIANCO, LARG), X0, Y0 + 380, k(t, quando(i, 'per i nidi', -0.2)), dy=30)
    incolla(L, callout('Lo annuncia la Regione Veneto'), X0, Y0 + 600, k(t, quando(i, 'Lo annuncia', -0.2)), dy=30)
def r7(t, L, i, a, b):
    global CONTATTI
    if CONTATTI is None: CONTATTI = contatti()
    incolla(L, blocco('CISL FP Padova Rovigo, in tutta la sanità', F('m9', 76), BIANCO, LARG), X0, Y0 - 140, k(t, a), dy=30)
    incolla(L, CONTATTI, X0, Y0 + 120, k(t, quando(i, 'I contatti', -0.6), 0.5), dy=40)
SCENE9 = [r1,
          r_gen('IL VOUCHER', 1, 'RETTE DEL NIDO PER TUTTO IL PERSONALE', 'AOUP, IOV, ULSS 6 e ULSS 5', None),
          r_gen('DA DOVE NASCE', 2, '650 € AL MESE', 'prima erano 427 €: a Camposampiero e Cittadella', '+52% di retta'),
          r_gen('LA CISL FP', 3, 'LE FAMIGLIE AL TAVOLO', 'con l’ULSS 6', 'E la Regione ha risposto'),
          r_gen('COSA CHIEDIAMO', 4, 'VOUCHER DA GENNAIO 2027', 'e nuovi nidi a Piove di Sacco e Schiavonia', None),
          r_gen('UN GRANDE RISULTATO', 5, 'PER LE FAMIGLIE', None, 'Ora certezze e tempi rapidi'),
          r7]

# ---------------- render ----------------
def disegna(i, t, fondo, L):
    fondo.alpha_composite(VELO); scena(i, t, L); testata(L, t)

def rendi_scena(i):
    x, y = VIS[i]; n = int(round((y - x) * FPS))
    out = P('lavoro', f'pz_{FMT}_{i}.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    clip = clip_flusso(CLIP_DI[i], 0)
    for f in range(n):
        t = x + f / FPS
        fondo = clip.frame().convert('RGBA'); L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        disegna(i, t, fondo, L)
        fondo.alpha_composite(L)
        g = min(1, t / 0.4, (DUR - t) / 0.8)
        if g < 1: fondo = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fondo, max(g, 0))
        enc.stdin.write(fondo.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); clip.chiudi()
    return out

def _alfa(im, a):
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return im

def anteprima(scene):
    for i in scene:
        a, b = SC[i]
        c = clip_flusso(CLIP_DI[i], 1.0); bg = c.frame(); c.chiudi()
        for j, fr in enumerate((0.3, 0.65, 0.97)):
            t = a + (b - a) * fr
            fondo = bg.convert('RGBA'); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); disegna(i, t, fondo, L)
            fondo.alpha_composite(L)
            s = 0.4 if FMT == '16x9' else 0.4
            fondo.convert('RGB').resize((int(W * s), int(H * s))).save(P('lavoro', f'ante_{FMT}_{i}_{j}.jpg'), quality=80)
    print('anteprime in lavoro/')

if __name__ == '__main__':
    if 'prepara' in sys.argv: prepara(); sys.exit()
    if ANTE:
        anteprima([int(x) for x in sys.argv[1:] if x.isdigit()] or list(range(N))); sys.exit()
    with Pool(4) as p: pezzi = p.map(rendi_scena, range(N))
    lista = P('lavoro', f'lista_{FMT}.txt'); open(lista, 'w').write(''.join(f"file '{x}'\n" for x in pezzi))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy', P('lavoro', f'muto_{FMT}.mp4')], check=True)
    json.dump({'scene': SC, 'durata': DUR, 'voci': VOCI}, open(P('lavoro', f'tempi_{FMT}.json'), 'w'))
    print('ok', DUR)
