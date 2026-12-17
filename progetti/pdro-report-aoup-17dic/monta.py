"""Montaggio «Report incontro sindacale AOUP, 17 dicembre 2026» (solo AOUP, voce Achille-1 su Higgsfield).
    python3 voce.py
    python3 monta.py prepara                 -> clip solo in avanti + fermo con zoom lento (lavoro/avN_16x9.mp4, avN_9x16.mp4)
    python3 monta.py 16x9 anteprima [scene]  -> fotogrammi chiave in lavoro/ante_*.jpg
    python3 monta.py 16x9 | 9x16             -> lavoro/muto_<formato>.mp4 (scene in parallelo)
    python3 mixa.py 16x9 | 9x16              -> output/...
16:9: avatar HeyGen 1 («Aki with a lapel microphone», webm) in apertura e chiusura, mai coperto dalle grafiche.
Reel 9:16: senza avatar, voci q1..q8. Niente sottotitoli (regola del 16/12)."""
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
    VOCI = [P('voce', f's{i}.wav') for i in range(9)]; TESTI = VOCE16; CLIP_DI = list(range(9))
    GAP, INTRO, CODA = 0.7, 0.5, 4.5
else:
    VOCI = [P('voce', f'q{i}.wav') for i in range(1, 9)]; TESTI = VOCE9; CLIP_DI = [0, 1, 2, 3, 4, 5, 7, 8]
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
TESTATA = chip('AOUP · INCONTRO SINDACALE 17/12', 24 if FMT == '16x9' else 26, fg=GIALLO, bg=NERO)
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
        for c in range(9):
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
AV_S = 0.92; AV_W, AV_H = int(1920 * AV_S) // 2 * 2, int(1080 * AV_S) // 2 * 2
AV_X, AV_Y = W - AV_W + 400, H - AV_H
def avatar_flusso(nome):
    return Flusso(['-c:v', 'libvpx-vp9', '-i', P('avatar', nome)], AV_W, AV_H, 'RGBA', vf=f'fps={FPS},scale={AV_W}:{AV_H}')

# ---------------- contenuti delle scene ----------------
X0 = 100 if FMT == '16x9' else 60
LARG = 1000 if FMT == '16x9' else 960
Y0 = 222 if FMT == '16x9' else 520

def titolo(L, t, a, n, tema):
    """chip «n · TEMA» in alto a sinistra della colonna"""
    if n: incolla(L, chip(f'{n}/7', 30, fg=BIANCO, bg=VERDE), X0, Y0, k(t, a - 0.3), dx=-40)
    incolla(L, chip(tema, 30), X0 + (110 if n else 0), Y0, k(t, a - 0.2), dx=-40)

def colonna(L, t, i, voci, y):
    """voci = [(frammento, oggetto)] che entrano sulla parola; ritorna la y finale"""
    for fr, im in voci:
        t0 = quando(i, fr, -0.15) if isinstance(fr, str) else fr
        incolla(L, im, X0, y, k(t, t0), dy=30); y += im.height + (18 if FMT == '16x9' else 22)
    return y

def numero(L, t, t0, valore, fmt, x, y, px, colore=GIALLO, durata=1.2):
    n = valore * ease((t - t0) / durata)
    s = fmt(n); incolla(L, scritta(s, F('m9', px), colore), x, y, k(t, t0, 0.25))

it = lambda n: f'{int(round(n)):,}'.replace(',', '.')
GRANDE = 150 if FMT == '16x9' else 170
TXT = 46 if FMT == '16x9' else 50

def scena(i, t, L):
    a, b = SC[i]
    if FMT == '16x9':
        if i == 0: return s_apertura(t, L, a)
        if i == 8: return s_chiusura(t, L, a, b)
        return SCENE16[i](t, L, i, a)
    return SCENE9[i](t, L, i, a, b)

def s_apertura(t, L, a):
    incolla(L, chip('CISL FP · AZIENDA OSPEDALE-UNIVERSITÀ PADOVA', 26, fg=BIANCO, bg=VERDE), X0, 210, k(t, a - 0.3), dx=-40)
    incolla(L, scritta('REPORT', F('m9', 120), BIANCO), X0, 280, k(t, a), dx=-40)
    incolla(L, scritta('17 DICEMBRE', F('m9', 120), GIALLO), X0, 410, k(t, a + 0.3), dx=-40)
    y = 590
    for fr, testo, c in (('cosa abbiamo chiesto', 'Cosa abbiamo chiesto', VERDE), ('cosa ci hanno', 'Cosa ci hanno risposto', NERO),
                         ('cosa resta', 'Cosa resta da fare', ROSSO)):
        im = riga('›', testo, c, 760, 40); incolla(L, im, X0, y, k(t, quando(0, fr, -0.2)), dy=30); y += im.height + 16

def s_chiusura(t, L, a, b):
    tc = quando(8, 'Io e Giovanna', -0.3)
    incolla(L, scritta('Dal reparto al tavolo.', F('m9', 74), BIANCO), X0, 230, k(t, a), dx=-40)
    incolla(L, scritta('E dal tavolo, a voi.', F('m9', 74), GIALLO), X0, 330, k(t, quando(8, 'e dal tavolo', -0.2)), dx=-40)
    incolla(L, blocco('La vostra voce è la forza della nostra azione.', F('i', 42), BIANCO, 900), X0, 460, k(t, quando(8, 'la vostra voce', -0.2)), dy=20)
    if t >= tc: incolla(L, contatti(), X0, 580, k(t, tc, 0.5), dy=40)

def contatti():
    w, h = (860, 400) if FMT == '16x9' else (960, 470)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 28, fill=(255, 255, 255, 250))
    d.rounded_rectangle((0, 0, w - 1, 84), 28, fill=VERDE + (255,)); d.rectangle((0, 50, w - 1, 84), fill=VERDE + (255,))
    d.text((32, 42), 'I TUOI DELEGATI CISL FP · AOUP', font=F('m9', 34), fill=BIANCO, anchor='lm')
    y = 120
    for n, num in (('Achille Pagliaro', '391 127 1018'), ('Giovanna Vullo', '389 928 5301')):
        d.text((32, y + 26), n, font=F('i', 38), fill=(70, 78, 86), anchor='lm')
        d.text((w - 32, y + 26), num, font=F('m9', 44), fill=NERO, anchor='rm'); y += 78
    d.rounded_rectangle((24, h - 110, w - 24, h - 28), 18, fill=GIALLO + (255,))
    d.text((w / 2, h - 69), 'cisl.fp@aopd.veneto.it', font=F('m9', 42), fill=NERO, anchor='mm')
    return im

def callout(testo):
    f = F('m9', 40 if FMT == '16x9' else 44); tb = blocco(testo, f, NERO, LARG - 60)
    im = Image.new('RGBA', (tb.width + 56, tb.height + 40), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 20, fill=GIALLO + (255,))
    im.alpha_composite(tb, (28, 20)); return im

# --- 16:9, scene 1..7 ---
def s1(t, L, i, a):
    titolo(L, t, a, 1, 'FABBISOGNO DEL PERSONALE')
    t0 = quando(i, 'seimilacinquecentoventi', -0.3)
    numero(L, t, t0, 6520, it, X0, Y0 + 80, GRANDE)
    incolla(L, scritta('posti in organico', F('i', 40), BIANCO), X0 + 6, Y0 + 80 + GRANDE + 10, k(t, t0 + 0.4))
    y = Y0 + 300
    righe_ = [('Più venticinque', riga('+25', 'OSS', VERDE, 480, 40)), ('più dieci', riga('+10', 'Riabilitazione', VERDE, 480, 40)),
              ('più cinque', riga('+5', 'Prevenzione', VERDE, 480, 40)), ('Ma meno quaranta', riga('−40', 'Infermieri: da 3.090 a 3.050', ROSSO, 480, 36))]
    for j, (fr, im) in enumerate(righe_):
        x = X0 + (j % 2) * 500; yy = y + (j // 2) * 116
        incolla(L, im, x, yy, k(t, quando(i, fr, -0.15)), dy=30)
    y += 250
    incolla(L, riga('≈', 'Margine di circa 300 assunzioni infermieristiche', VERDE_S, LARG, 38), X0, y, k(t, quando(i, "L'Azienda conferma", -0.1)), dy=30)
    incolla(L, callout('Bisogni di oggi, criteri di oggi: gli organici vanno aggiornati'), X0, y + 120, k(t, quando(i, 'Noi diciamo', -0.1)), dy=30)

def s2(t, L, i, a):
    titolo(L, t, a, 2, 'ASSUNZIONI E ATTRATTIVITÀ')
    t0 = quando(i, 'centoventi', -0.3)
    numero(L, t, t0, 120, lambda n: f'{int(round(n))} POSTI', X0, Y0 + 80, GRANDE)
    incolla(L, scritta("per l'AOUP dal concorso di Azienda Zero", F('i', 40), BIANCO), X0 + 6, Y0 + 90 + GRANDE, k(t, t0 + 0.4))
    colonna(L, t, i, [('Abbiamo chiesto', riga('?', 'Chiesto: tempo determinato subito, in attesa delle graduatorie', VERDE, LARG, 38)),
                      ("L'Azienda dice no", riga('✕', "Azienda: no, per i vincoli di spesa sul lavoro flessibile", ROSSO, LARG, 38)),
                      ('Ma formare', callout('Formarli qui e perderli prima di assumerli? Uno spreco'))], Y0 + 340)

def s3(t, L, i, a):
    titolo(L, t, a, 3, 'ONCOEMATOLOGIA PEDIATRICA')
    incolla(L, scritta('Trasferimento alla Salus Pueri', F('m9', 56), BIANCO), X0, Y0 + 90, k(t, a), dx=-30)
    t0 = quando(i, 'non avverrà', -0.2)
    incolla(L, chip('NON PRIMA DI FINE GENNAIO 2027', 48, padx=30, pady=18), X0, Y0 + 180, k(t, t0), dy=30)
    colonna(L, t, i, [('Gli accertamenti', riga('✓', 'Accertamenti tecnici: esito positivo', VERDE, LARG, 38)),
                      ('ci sarà un incontro', riga('✓', 'Incontro preventivo con il personale', VERDE, LARG, 38)),
                      ('le modalità', riga('✓', 'Modalità comunicate con congruo anticipo', VERDE, LARG, 38)),
                      ('Chiediamo', callout('Sicurezza, trasparenza, coinvolgimento'))], Y0 + 310)

def s4(t, L, i, a):
    titolo(L, t, a, 4, 'PSICHIATRIA · SPDC 1, 2 E 3')
    incolla(L, blocco('Riconoscimento economico del rischio professionale', F('m9', 60), BIANCO, LARG), X0, Y0 + 90, k(t, quando(i, 'Abbiamo sollecitato', -0.2)), dx=-30)
    colonna(L, t, i, [('sulle giornate', riga('→', 'In base alle giornate effettivamente lavorate', VERDE, LARG, 38)),
                      ("L'Azienda sta", riga('…', 'Azienda: valutazioni e stime avviate', NERO, LARG, 38)),
                      ('Il rischio esiste', callout("Il rischio c'è anche quando il turno finisce senza aggressioni"))], Y0 + 300)

def s5(t, L, i, a):
    titolo(L, t, a, 5, 'ISTAR 3 · TURNI DA 12 ORE')
    incolla(L, scritta('Una firma non basta.', F('m9', 72), BIANCO), X0, Y0 + 90, k(t, quando(i, 'Una firma', -0.2)), dx=-30)
    colonna(L, t, i, [('in modo informale', riga('!', 'Adesioni raccolte in modo informale, senza informazione completa', ROSSO, LARG, 38)),
                      ("L'Azienda precisa", riga('…', 'Azienda: fase esplorativa, incontrerà il personale', NERO, LARG, 38)),
                      ('Per noi', callout('Volontarietà libera e consapevole: vantaggi, criticità, ricadute'))], Y0 + 220)

def s6(t, L, i, a):
    titolo(L, t, a, 6, 'FORMAZIONE 2027')
    t0 = quando(i, 'centoquarantasette', -0.3)
    numero(L, t, t0, 147, lambda n: f'{int(round(n))} CORSI', X0, Y0 + 80, GRANDE)
    colonna(L, t, i, [('una nuova piattaforma', riga('+', 'Nuova piattaforma per i corsi', VERDE, LARG, 38)),
                      ('un nuovo regolamento', riga('+', 'Nuovo regolamento della formazione a distanza (FAD)', VERDE, LARG, 38)),
                      ('Si parte', riga('▶', 'Avvio verso fine gennaio', VERDE_S, LARG, 38)),
                      ('Chiediamo', callout('Pari opportunità a tutti i profili e ore riconosciute'))], Y0 + 280)

def s7(t, L, i, a):
    titolo(L, t, a, 7, 'WELFARE AZIENDALE')
    t0 = quando(i, 'trecentocinquanta', -0.3)
    numero(L, t, t0, 350, lambda n: f'{int(round(n))} €', X0, Y0 + 80, GRANDE + 20)
    incolla(L, scritta('voucher disponibile dal 15 dicembre', F('i', 40), BIANCO), X0 + 6, Y0 + 100 + GRANDE + 20, k(t, t0 + 0.4))
    colonna(L, t, i, [('sono rimasti', riga('!', "L'anno scorso: quasi 77.000 € inutilizzati", ROSSO, LARG, 38)),
                      ('centosei colleghi', riga('106', 'colleghi del comparto senza usarne un euro', ROSSO, LARG, 38)),
                      ('Controlla', callout('Controlla la mail aziendale e usali'))], Y0 + 360)
SCENE16 = {1: s1, 2: s2, 3: s3, 4: s4, 5: s5, 6: s6, 7: s7}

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
    incolla(L, chip('CISL FP · AOUP PADOVA', 32, fg=BIANCO, bg=VERDE), X0, Y0 + 100, k(t, a - 0.3))
    incolla(L, scritta('REPORT', F('m9', 150), BIANCO), X0, Y0 + 190, k(t, a))
    incolla(L, scritta('17 DICEMBRE', F('m9', 120), GIALLO), X0, Y0 + 360, k(t, a + 0.3))
    incolla(L, callout('Cosa abbiamo portato dai reparti al tavolo'), X0, Y0 + 560, k(t, quando(i, 'Ecco', -0.2)), dy=30)
def r8(t, L, i, a, b):
    incolla(L, blocco('Dal reparto al tavolo. E dal tavolo, a voi.', F('m9', 84), BIANCO, LARG), X0, Y0 + 100, k(t, a), dy=30)
    tc = quando(i, 'Continuate', -0.2)
    incolla(L, contatti(), X0, Y0 + 520, k(t, tc, 0.5), dy=40)
SCENE9 = [r1,
          r_gen('ORGANICI', 1, '−40 INFERMIERI', 'nella dotazione teorica: da 3.090 a 3.050', 'Criteri aggiornati ai carichi di oggi'),
          r_gen('ASSUNZIONI', 2, '120 POSTI', "per l'AOUP dal concorso di Azienda Zero", 'Assumere subito, per non perdere i neolaureati'),
          r_gen('ONCOEMATOLOGIA PEDIATRICA', 3, 'NON PRIMA DI FINE GENNAIO', 'il trasferimento alla Salus Pueri', 'Prima, un incontro con il personale'),
          r_gen('SPDC 1, 2 E 3', 4, 'RISCHIO DA RICONOSCERE', None, "Il rischio c'è anche senza aggressioni"),
          r_gen('ISTAR 3 · 12 ORE', 5, 'UNA FIRMA NON BASTA', None, 'Volontarietà libera e consapevole'),
          r_gen('WELFARE', 6, '350 € GIÀ DISPONIBILI', "l'anno scorso quasi 77.000 € inutilizzati", 'Non perderli: controlla la mail aziendale'),
          r8]

# ---------------- render ----------------
def disegna(i, t, fondo, L):
    fondo.alpha_composite(VELO); scena(i, t, L); testata(L, t)

def rendi_scena(i):
    x, y = VIS[i]; n = int(round((y - x) * FPS))
    out = P('lavoro', f'pz_{FMT}_{i}.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    clip = clip_flusso(CLIP_DI[i], 0)
    av = avatar_flusso({0: 'apertura.webm', 8: 'chiusura.webm'}[i]) if FMT == '16x9' and i in (0, 8) else None
    for f in range(n):
        t = x + f / FPS
        fondo = clip.frame().convert('RGBA'); L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        disegna(i, t, fondo, L)
        if av is not None:   # l'avatar parla con la sua voce: parte quando parte la voce della scena
            a, b = SC[i]
            fr = av.frame() if t >= a else (av.last or None)
            if t >= a and fr is not None:
                al = 1.0 if i == 0 else 1 - k(t, b + 0.5, 1.0)
                if al > 0: fondo.alpha_composite(fr if al >= 1 else _alfa(fr, al), (AV_X, AV_Y))
        fondo.alpha_composite(L)
        g = min(1, t / 0.4, (DUR - t) / 0.8)
        if g < 1: fondo = Image.blend(Image.new('RGBA', (W, H), (0, 0, 0, 255)), fondo, max(g, 0))
        enc.stdin.write(fondo.convert('RGB').tobytes())
    enc.stdin.close(); enc.wait(); clip.chiudi()
    if av: av.chiudi()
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
            if FMT == '16x9' and i in (0, 8):
                av = avatar_flusso({0: 'apertura.webm', 8: 'chiusura.webm'}[i]); fa = av.frame(); av.chiudi()
                fondo.alpha_composite(fa, (AV_X, AV_Y))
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
