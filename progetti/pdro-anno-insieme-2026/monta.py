"""Montaggio «2026. Un anno insieme» (Consiglio Generale CISL FP Padova Rovigo; voce «Luca» su Higgsfield, senza avatar).
    python3 voce.py
    python3 monta.py scarica                 -> clip/cNN.mp4 dalle generazioni Higgsfield
    python3 monta.py prepara                 -> lavoro/avNN.mp4: clip solo in avanti (1,5x più lenta), poi fermo con zoom lento
    python3 monta.py anteprima [t1 t2 ...]   -> lavoro/ante_<t>.jpg (fotogrammi a quegli istanti, in secondi)
    python3 monta.py                         -> lavoro/muto.mp4 + lavoro/tempi.json
    python3 mixa.py                          -> output/Anno_insieme_2026.mp4
Foto vere solo con zoom e spostamenti (nessuna animazione IA dei volti), niente nomi in sovrimpressione, niente sottotitoli.
Le clip non vanno mai avanti e indietro (Achille, 18/12)."""
import glob, json, math, os, subprocess, sys
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
for d in ('lavoro', 'output', 'clip'): os.makedirs(P(d), exist_ok=True)
W, H, FPS = 1920, 1080, 30
IMG = P('materiale', 'immagini')
def dur(p): return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
ALTRI = os.path.join(QUI, '..')  # grafiche dei corsi, dagli altri progetti del repository
EXTRA = {
    'pv_scala': os.path.join(ALTRI, 'pdro-corso-progressioni-verticali', 'img', 'pv_scala.png'),
    'pv_studio': os.path.join(ALTRI, 'pdro-corso-progressioni-verticali', 'img', 'pv_studio.png'),
    'pv_carriera': os.path.join(ALTRI, 'pdro-corso-progressioni-verticali', 'grafiche', 'S02A.png'),
    'inf_volantino': os.path.join(ALTRI, 'pdro-trailer-corso-infermieri-v4', 'materiali', 'volantino-corso-1080x1350.png'),
    'inf_12900': os.path.join(ALTRI, 'pdro-trailer-corso-infermieri-v4', 'materiali', 'post-12900-domande-1080x1350.png'),
    'inf_studio': os.path.join(ALTRI, 'pdro-trailer-corso-infermieri-v4', 'materiali', 'foto', 'studio.jpg'),
}
def foto(k):
    if k in EXTRA: return EXTRA[k]
    g = sorted(glob.glob(os.path.join(IMG, f'*_post{k}.jpg')))
    if not g: raise FileNotFoundError(k)
    return g[0]

# ---------------- clip ----------------
BASE = 'https://d8j0ntlcm91z4.cloudfront.net/user_3BK3b7ywrSzzUcjd5Qlokkg0IK5/'
def scarica():
    import urllib.request
    for l in open(P('clip_file.txt')):
        if not l.strip(): continue
        n, f = l.split(); out = P('clip', f'c{int(n):02d}.mp4')
        if not os.path.exists(out): urllib.request.urlretrieve(BASE + f, out); print(out)

def prepara():
    """clip solo in avanti, rallentata 1,5x; poi l'ultimo fotogramma resta fermo con una spinta lentissima (1,00 -> 1,10)."""
    L = 30
    for c in range(14):
        src, out = P('clip', f'c{c:02d}.mp4'), P('lavoro', f'av{c:02d}.mp4')
        if not os.path.exists(src) or os.path.exists(out): continue
        W2, H2 = W * 3 // 2, H * 3 // 2
        vf = (f'[0:v:0]scale={W2}:{H2}:force_original_aspect_ratio=increase,crop={W2}:{H2},setpts=1.5*PTS,fps={FPS},'
              f'tpad=stop_mode=clone:stop_duration={L},trim=duration={L},'
              f"zoompan=z='1+0.10*on/({L}*{FPS})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},"
              'eq=brightness=-0.03:saturation=1.04')
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', src, '-filter_complex', vf, '-an',
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'fast', '-pix_fmt', 'yuv420p', out], check=True)
        print(out)

class Flusso:
    def __init__(self, path, inizio):
        self.n = W * H * 3
        self.p = subprocess.Popen(['ffmpeg', '-v', 'quiet', '-ss', f'{max(inizio, 0):.3f}', '-i', path, '-f', 'rawvideo',
                                   '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE); self.last = None
    def frame(self):
        b = self.p.stdout.read(self.n)
        if len(b) == self.n: self.last = Image.frombuffer('RGB', (W, H), b).copy()
        return self.last if self.last is not None else Image.new('RGB', (W, H))
    def chiudi(self):
        try: self.p.kill()
        except Exception: pass

# ---------------- grafica di base ----------------
FD = P('lavoro', 'font')
_c = {}
def F(k, px):
    key = (k, int(px))
    if key not in _c:
        if k in ('serif', 'serifl', 'mano'):
            f = ImageFont.truetype(f'{FD}/{"Caveat" if k == "mano" else "Fraunces"}.ttf', int(px))
            try: f.set_variation_by_axes([144, 620, 50, 0] if k == 'serif' else ([72, 420, 100, 0] if k == 'serifl' else [700]))
            except Exception: pass
        else:
            f = ImageFont.truetype({'m8': f'{FD}/m800.ttf', 'm9': f'{FD}/m900.ttf', 'i': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                                    'im': '/usr/share/fonts/opentype/inter/Inter-Medium.otf'}[k], int(px))
        _c[key] = f
    return _c[key]
VERDE, VERDE_S, ROSSO, BIANCO, CREMA, NERO = (0, 99, 59), (2, 40, 23), (214, 4, 43), (255, 255, 255), (246, 240, 226), (16, 18, 20)
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def k(t, t0, d=0.5): return ease((t - t0) / d)

def scritta(testo, f, fill, ombra=True, track=0):
    d0 = ImageDraw.Draw(Image.new('RGBA', (1, 1)))
    if track:
        larg = sum(d0.textlength(c, font=f) + track for c in testo) - track
    else:
        larg = d0.textlength(testo, font=f)
    asc, disc = f.getmetrics(); pad = 30
    im = Image.new('RGBA', (int(larg) + 2 * pad, asc + disc + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if track:
        x = pad
        for c in testo: d.text((x, pad), c, font=f, fill=fill); x += d0.textlength(c, font=f) + track
    else:
        d.text((pad, pad), testo, font=f, fill=fill)
    if ombra:
        a = im.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v: int(v * 0.85))
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); sh.putalpha(a)
        base = Image.new('RGBA', im.size, (0, 0, 0, 0)); base.alpha_composite(sh, (0, 4)); base.alpha_composite(im); im = base
    return im.crop(im.getbbox())

def alfa(im, a):
    if a >= 0.999: return im
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * max(a, 0)))); return im

def incolla(L, im, x, y, a=1.0, dx=0, dy=0, centro=False):
    if a <= 0.01 or im is None: return
    if centro: x, y = x - im.width / 2, y - im.height / 2
    L.alpha_composite(alfa(im, a), (int(x + dx * (1 - a)), int(y + dy * (1 - a))))

# pagina d'album: verde CISL profondo, vignettatura e grana di carta
def pagina():
    y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x - W * 0.42) / W) ** 2 + ((y - H * 0.45) / H) ** 2)
    t = np.clip(r / 0.75, 0, 1)[..., None]
    c0, c1 = np.array([8, 78, 46]), np.array([2, 22, 13])
    a = c0 * (1 - t) + c1 * t
    rng = np.random.default_rng(7); a += rng.normal(0, 5, (H, W, 1))
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGB').convert('RGBA')
PAGINA = pagina()

_sfoc = {}
def sfocata(f):
    """la foto ingrandita e sfocata, scura, come fondo della pagina"""
    if f not in _sfoc:
        im = ImageOps.fit(Image.open(f).convert('RGB'), (W // 4, H // 4)).filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR)
        im = Image.blend(im, Image.new('RGB', (W, H), (2, 30, 17)), 0.62).convert('RGBA')
        _sfoc[f] = im
    return _sfoc[f]

# ---------------- cornici ----------------
STILI = ['polaroid', 'pellicola', 'verde', 'diario']
def cornice(f, stile, maxw, maxh, didascalia=None):
    ph = Image.open(f).convert('RGB')
    if stile == 'polaroid': b, bb = 26, 110
    elif stile == 'pellicola': b, bb = 70, 70
    elif stile == 'verde': b, bb = 22, 22
    else: b, bb = 44, 44
    s = min((maxw - 2 * b) / ph.width, (maxh - b - bb) / ph.height); s = min(s, 2.4)
    ph = ph.resize((int(ph.width * s), int(ph.height * s)), Image.LANCZOS)
    w, h = ph.width + 2 * b, ph.height + b + bb
    if stile == 'pellicola': w, h = ph.width + 40, ph.height + 2 * b
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if stile == 'polaroid':
        d.rectangle((0, 0, w, h), fill=(250, 248, 242, 255)); im.paste(ph, (b, b))
        if didascalia:
            tx = scritta(didascalia, F('mano', 54), (40, 40, 48), ombra=False)
            if tx.width > w - 40: tx = tx.resize((w - 40, int(tx.height * (w - 40) / tx.width)))
            im.alpha_composite(tx, ((w - tx.width) // 2, b + ph.height + (bb - tx.height) // 2))
    elif stile == 'pellicola':
        d.rectangle((0, 0, w, h), fill=(14, 14, 16, 255)); im.paste(ph, (20, b))
        for x in range(18, w - 30, 52):
            d.rounded_rectangle((x, 20, x + 30, 48), 5, fill=(235, 230, 215, 255))
            d.rounded_rectangle((x, h - 48, x + 30, h - 20), 5, fill=(235, 230, 215, 255))
    elif stile == 'verde':
        d.rectangle((0, 0, w, h), fill=VERDE + (255,)); d.rectangle((9, 9, w - 10, h - 10), outline=(255, 255, 255, 230), width=3)
        im.paste(ph, (b, b)); d.rectangle((b, h - b - 10, b + 140, h - b - 4), fill=ROSSO + (255,))
    else:
        d.rectangle((0, 0, w, h), fill=CREMA + (255,))
        for yy in range(16, h, 38): d.line((0, yy, w, yy), fill=(205, 215, 230, 255), width=1)
        im.paste(ph, (b, b))
        nastro = Image.new('RGBA', (150, 46), (232, 220, 170, 190))
        for (x, y, a) in ((-30, 4, 35), (w - 120, 4, -35)):
            r = nastro.rotate(a, expand=True, resample=Image.BICUBIC); im.alpha_composite(r, (max(x, 0), max(y - 20, 0)))
    # ombra morbida
    pad = 40; out = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    sh = Image.new('L', out.size, 0); ImageDraw.Draw(sh).rectangle((pad + 6, pad + 14, pad + w + 6, pad + h + 14), fill=150)
    sh = sh.filter(ImageFilter.GaussianBlur(16))
    o2 = Image.new('RGBA', out.size, (0, 0, 0, 0)); o2.putalpha(sh); o2.alpha_composite(im, (pad, pad)); return o2

# ---------------- il piano: blocchi in ordine ----------------
PAR = json.load(open(P('paragrafi.json')))
TESTI = [p['testo'] for p in PAR]
# ordine di lettura: il capitolo «Crescere» (31-35) dopo Novembre, le AFT (30) dopo la sanità privata
ORDINE = list(range(0, 24)) + [31, 32, 33, 34, 35] + [24, 30] + list(range(25, 30))
assert sorted(ORDINE) == list(range(len(PAR)))
VOCI = [P('voce', f'v{i:02d}.wav') for i in ORDINE]
CAPITOLI = {  # prima del paragrafo n: (clip, etichetta, titolo, sottotitolo)
    3: (1, 'GENNAIO — FEBBRAIO', 'Inverno', 'Ci siamo'),
    6: (3, 'MARZO — MAGGIO', 'Primavera', 'Formarsi, mobilitarsi'),
    13: (5, 'GIUGNO — AGOSTO', 'Estate', 'Non ci fermiamo'),
    17: (8, 'SETTEMBRE — OTTOBRE', 'Autunno', 'Basta violenza, costruiamo rispetto'),
    21: (9, 'NOVEMBRE', 'Novembre', 'Ascoltare per cambiare'),
    31: (14, 'AGOSTO — DICEMBRE', 'Crescere', 'La formazione che apre le porte'),
    24: (10, 'DICEMBRE', 'Dicembre', 'In piazza per la sanità pubblica'),
}
# eventi per paragrafo: (frammento del parlato | frazione, azione, argomenti...)
EV = {
    0: [(0.0, 'nero'), ('Con qualcuno', 'clip', 0)],
    2: [(0.0, 'titolo2026')],
    3: [(0.0, 'album'), (0.0, 'foto', '131_1', '10 GENNAIO · SCHIAVONIA'),
        ('Pochi giorni', 'foto', '129_1', '12 GENNAIO · OSPEDALI AL LIMITE'), ('Il nodo', 'foto', '129_2', None)],
    4: [(0.0, 'foto', '126_1', '19 GENNAIO · VESTIZIONE'), ('cinque euro', 'num', 5.5, '{:.1f} €', "lorde l'ora: irricevibile")],
    5: [(0.0, 'clip', 2), ('A febbraio', 'album'), ('A febbraio', 'foto', '124_1', '17 FEBBRAIO · FORMAZIONE DELEGATI'),
        ('delegati del pubblico', 'foto', '124_2', None), ('per ripartire', 'foto', '124_4', None)],
    6: [(0.0, 'clip', 4)],
    7: [(0.0, 'album'), (0.0, 'foto', '116_1', '11 MARZO · PIANO FORMATIVO NAZIONALE')],
    8: [(0.0, 'foto', '111_1', '20 MARZO · NON SOLO OGGI MA OGNI GIORNO'), ('Una sala piena', 'foto', '111_2', None),
        ('accanto a noi', 'foto', '111_3', None), ('Perché il rispetto', 'foto', '111_4', None), ('Vale ogni', 'foto', '111_5', None)],
    9: [(0.0, 'foto', '102_1', '14 APRILE · DIRITTI SINDACALI'), ('il diritto di sciopero', 'foto', '097_1', None),
        ('Perfino la busta', 'foto', '101_1', '15 APRILE · LA BUSTA PAGA')],
    10: [(0.0, 'foto', '100_2', '17 APRILE · SCIOPERO A ROMA'), ('trecentomila', 'num', 300000, None, 'lavoratori senza contratto'),
         ('A fine aprile', 'foto', '094_1', '27 APRILE · MARGHERA'), ('E lì torniamo', 'foto', '090_1', '1° MAGGIO · LAVORO DIGNITOSO'),
         ('per il lavoro dignitoso', 'foto', '090_2', None)],
    11: [(0.0, 'foto', '089_1', 'MAGGIO · RSU OPSA, RUBANO'), ('centosettantotto', 'num', 178, None, 'voti alla CISL FP'),
         ('il cinquantasei', 'num', 56, '{}%', 'maggioranza assoluta'), ('sette seggi', 'num', 7, '{} su 12', 'seggi alla CISL FP')],
    12: [(0.0, 'foto', '084_1', '12 MAGGIO · ULSS 6'), ('duecentoquaranta', 'num', 240, None, 'operatori che mancano'),
         ('noi siamo di nuovo', 'foto', '082_1', 'MAGGIO · FORMAZIONE CONTINUA'), ('A formarci', 'foto', '079_1', None)],
    14: [(0.0, 'album'), (0.0, 'foto', '076_1', '11 GIUGNO · LA CASSETTA DEGLI ATTREZZI'),
         ('A luglio', 'foto', '067_1', '21 LUGLIO · FUNZIONI LOCALI'), ('Ad agosto', 'foto', '055_1', 'AGOSTO · FUNZIONI CENTRALI')],
    15: [(0.0, 'foto', '066_1', '5 AGOSTO · ALLARME SERVIZI'), ("L'undici agosto", 'foto', '058_1', '11 AGOSTO · PREFETTURA DI PADOVA'),
         ('quaranta lavoratrici', 'num', 40, None, 'lavoratrici e lavoratori'), ('circa seicento', 'num', 600, None, 'anziani fragili'),
         ('Noi restiamo', 'foto', '058_2', None), ('Con loro', 'clip', 6)],
    16: [(0.0, 'album'), (0.0, 'foto', '053_1', 'FINE AGOSTO · ULSS 5 ROVIGO')],
    17: [(0.0, 'clip', 7), (0.05, 'ora')],
    18: [(0.0, 'album'), (0.0, 'mappa', '17 SETTEMBRE · 6 OSPEDALI IN UN GIORNO'), ('Banchetti', 'foto', '048_1', None),
         ('la violenza non cura', 'foto', '047_1', None), ('Nel duemilaventicinque', 'foto', '046_1', None),
         ('centotrenta', 'num', 130, None, 'episodi di violenza nel 2025'), ('Sono colleghi', 'foto', '048_3', None)],
    19: [(0.0, 'foto', '043_1', '22 SETTEMBRE · ADRIA'), ('poi Trecenta', 'foto', '038_1', '25 SETTEMBRE · TRECENTA'),
         ('E siamo in piazza', 'foto', '044_1', 'SETTEMBRE · POLIZIA LOCALE')],
    20: [(0.0, 'foto', '036_1', '29 SETTEMBRE · CONSIGLIO GENERALE'), ('di come cambia', 'foto', '036_2', None),
         ('A ottobre', 'foto', '025_1', '22 OTTOBRE · ULSS 5 IN PREFETTURA'),
         ('almeno cinquanta', 'num', 50, None, 'operatori socio sanitari che mancano'),
         ('A Vicenza', 'foto', '023_1', '27 OTTOBRE · VICENZA'), ('sul Patto', 'foto', '023_2', None),
         ('E a fine ottobre', 'foto', '019_1', '27–28 OTTOBRE · RSU E FUNZIONI LOCALI')],
    22: [(0.0, 'album'), (0.0, 'foto', '015_1', '24 NOVEMBRE · SENTIRSI PER SENTIRE'), ('Il ventiquattro', 'foto', '012_1', None),
         ('Perché per fermare', 'foto', '012_2', None), ('Anche dentro', 'foto', '012_3', None)],
    23: [(0.0, 'foto', '009_1', '25 NOVEMBRE · NESSUNA SCUSA'), ('E prepariamo', 'foto', '007_1', '4 DICEMBRE · CHI CURA CHI CURA?')],
    24: [(0.0, 'album'), (0.0, 'foto', '006_1', '1 DICEMBRE · SANITÀ PRIVATA'), ('Perché i contratti', 'foto', '006_2', None),
         ('Subito', 'foto', '006_3', None)],
    30: [(0.0, 'foto', '003_1', '12 DICEMBRE · AFT, 300 SENZA CERTEZZE'),
         ('oltre trecento', 'num', 300, None, 'lavoratrici e lavoratori senza certezze')],
    31: [(0.0, 'album'), (0.0, 'foto', 'pv_scala', None)],
    32: [(0.0, 'foto', 'pv_carriera', '18 OTTOBRE · PROGRESSIONI VERTICALI'), ('Si segue', 'foto', 'pv_studio', None)],
    33: [(0.0, 'foto', '056_1', '19 AGOSTO · CONCORSO OSS AZIENDA ZERO')],
    34: [(0.0, 'foto', 'inf_volantino', '3 DICEMBRE · CONCORSO INFERMIERI'),
         ('settecentonovantadue', 'num', 792, None, 'posti da infermiere'), ('Ventiquattro', 'num', 24, None, 'moduli'),
         ('centonovantacinque', 'num', 195, None, 'video lezioni'), ('quattrocentotrenta', 'num', 430, None, "simulazioni d'esame"),
         ('Gratuito', 'foto', 'inf_12900', None)],
    35: [(0.0, 'clip', 14)],
    25: [(0.0, 'foto', '005_1', '14 DICEMBRE · SCHIAVONIA'), ('Trecento posti', 'num', 300, None, 'posti di lavoro persi in quattro anni'),
         ('centocinquanta', 'num', 150, None, 'infermieri che mancano'), ('e cento', 'num', 100, None, 'operatori socio sanitari che mancano'),
         ('Basta promesse', 'foto', '002_1', None)],
    26: [(0.0, 'foto', '006_4', None), ("L'anno era", 'clip', 12)],
    27: [(0.0, 'mosaico')],
    28: [(0.0, 'clip', 13), ('Il duemilaventisette', 'sigillo')],
    29: [(0.0, 'finale')],
}
MESI = ['GEN', 'FEB', 'MAR', 'APR', 'MAG', 'GIU', 'LUG', 'AGO', 'SET', 'OTT', 'NOV', 'DIC']
MESE_N = {m: i for i, m in enumerate(['GENNAIO', 'FEBBRAIO', 'MARZO', 'APRILE', 'MAGGIO', 'GIUGNO', 'LUGLIO', 'AGOSTO', 'SETTEMBRE', 'OTTOBRE', 'NOVEMBRE', 'DICEMBRE'])}
def pos_data(etichetta):
    """posizione 0..1 sull'anno dalla data dell'etichetta («17 SETTEMBRE · ...»)"""
    pz = etichetta.split('·')[0].replace('°', '').split()
    import re
    g = next((int(re.match(r'\d+', x).group()) for x in pz if re.match(r'\d+', x)), 15 if 'FINE' not in pz else 28)
    m = next(MESE_N[x] for x in pz if x in MESE_N)
    return (m + (g - 1) / 30.5) / 12

# ---------------- tempi ----------------
GAP, CAP, INTRO = 0.75, 5.2, 4.0
SC, BLOCCHI, t = {}, [], INTRO
for i, v in zip(ORDINE, VOCI):
    if i in CAPITOLI: BLOCCHI.append(('cap', i, t, t + CAP)); t += CAP
    d = dur(v); SC[i] = (t, t + d); BLOCCHI.append(('voce', i, t, t + d)); t += d + GAP
    if i == 2: t += 4.5           # il titolo resta
    if i == 26: BLOCCHI.append(('pausa', 11, t, t + 4.2)); t += 4.2
DUR = t + 9.0                     # scritta finale
def quando(i, fr):
    if isinstance(fr, (int, float)): a, b = SC[i]; return a + (b - a) * fr
    v = TESTI[i]; p = v.find(fr)
    if p < 0: raise ValueError(f'{i}: {fr}')
    a, b = SC[i]; return a + (b - a) * p / len(v) - 0.15

# eventi assoluti
EVENTI = []
for i, evs in EV.items():
    for e in evs: EVENTI.append((quando(i, e[0]), e[1], e[2:], i))
for tipo, i, a, b in BLOCCHI:
    if tipo == 'cap':
        c, et, ti, so = CAPITOLI[i]; EVENTI.append((a, 'clip', (c,), i)); EVENTI.append((a, 'capitolo', (et, ti, so), i))
    if tipo == 'pausa': EVENTI.append((a, 'clip', (11,), i))
EVENTI.sort(key=lambda e: e[0])

# fondo: sequenza di (t, tipo, arg)
FONDI = [(0.0, 'nero', None)]
for t0, tipo, arg, i in EVENTI:
    if tipo == 'nero': FONDI.append((t0, 'nero', None))
    elif tipo == 'clip': FONDI.append((t0, 'clip', arg[0]))
    elif tipo == 'album': FONDI.append((t0, 'album', None))
    elif tipo in ('mosaico', 'finale'): FONDI.append((t0, tipo, None))
# fondi uguali consecutivi si fondono
_f = []
for f in FONDI:
    if _f and _f[-1][1:] == f[1:]: continue
    if _f and abs(_f[-1][0] - f[0]) < 1e-6: _f[-1] = f; continue
    _f.append(f)
FONDI = _f
FOTO = [(t0, arg[0], arg[1]) for t0, tipo, arg, i in EVENTI if tipo == 'foto']
DATE = [(t0, arg[1]) for t0, a1, arg in [(e[0], e[1], e[2]) for e in EVENTI] if a1 == 'foto' and arg[1]]
DATE += [(e[0], e[2][0]) for e in EVENTI if e[1] == 'mappa']
DATE.sort()
NUMERI = [(e[0], e[2]) for e in EVENTI if e[1] == 'num']
CAPS = [(e[0], e[2]) for e in EVENTI if e[1] == 'capitolo']

def fondo_a(t):
    j = max(n for n, f in enumerate(FONDI) if f[0] <= t + 1e-9); return j, FONDI[j]
def fine_fondo(j): return FONDI[j + 1][0] if j + 1 < len(FONDI) else DUR

# ---------------- elementi ----------------
_cards = {}
def card(n):
    if n not in _cards:
        t0, k_, et = FOTO[n]
        stile = STILI[n % len(STILI)]
        nume = any(t0 - 0.2 <= tn <= fine_foto(n) for tn, _ in NUMERI) or mappa_attiva(t0)
        mw, mh = (980, 700) if nume else (1240, 760)
        if k_ in EXTRA or k_ == '056_1': mh = 880   # i corsi: grafiche alte, più grandi
        did = et.split('·')[0].strip().title() if (et and stile == 'polaroid') else None
        c = cornice(foto(k_), stile, mw, mh, did)
        ang = [-3.2, 2.4, -1.6, 3.0, -2.2, 1.4][n % 6]
        _cards[n] = (c.rotate(ang, expand=True, resample=Image.BICUBIC), nume)
    return _cards[n]
def fine_foto(n):
    t0 = FOTO[n][0]; nx = [f[0] for f in FOTO[n + 1:]]
    fs = [f[0] for f in FONDI if f[0] > t0 + 0.01 and f[1] != 'album']
    return min(nx[:1] + fs[:1] + [DUR])
def mappa_attiva(t):
    m = [e for e in EVENTI if e[1] == 'mappa']
    return any(e[0] - 0.1 <= t <= SC[e[3]][1] for e in m)

def disegna_foto(L, t, x0lim):
    """pila d'album: la foto nuova entra scivolando e ruotando; le due precedenti restano sotto, più scure"""
    vis = [n for n, f in enumerate(FOTO) if f[0] <= t and t < fine_foto(n) + 1.2]
    # solo quelle dello stesso tratto d'album
    jf, f = fondo_a(t)
    if f[1] != 'album': return None
    vis = [n for n in vis if FOTO[n][0] >= f[0] - 0.01][-3:]
    for r, n in enumerate(vis):
        c, nume = card(n); t0 = FOTO[n][0]; age = len(vis) - 1 - r
        a = k(t, t0, 0.7)
        cx = (700 if nume else 900) + [0, -60, 50][n % 3] - age * 40
        cy = 500 + [0, 20, -15][n % 3] + age * 18
        s = 1.0 + 0.045 * min((t - t0) / 6, 1) - 0.06 * age
        im = c.resize((int(c.width * s), int(c.height * s)), Image.BILINEAR) if abs(s - 1) > 0.003 else c
        if age:
            dark = Image.new('RGBA', im.size, (0, 15, 8, 0)); dark.putalpha(im.getchannel('A').point(lambda v: int(v * 0.35 * age)))
            im = im.copy(); im.alpha_composite(dark)
        dx = 420 if n % 2 == 0 else -420
        incolla(L, im, cx + dx * (1 - a) * 0.6, cy + 60 * (1 - a), min(1, a * 1.4), centro=True)
    return vis[-1] if vis else None

def disegna_numero(L, t):
    att = [(t0, a) for t0, a in NUMERI if t0 <= t]
    if not att: return
    t0, (val, fmt, lab) = att[-1]
    # resta fino al numero successivo o a un cambio di fondo
    nxt = [x for x, _ in NUMERI if x > t0] + [f[0] for f in FONDI if f[0] > t0] + [f[0] for f in FOTO if f[0] > t0 + 0.3]
    fine = min(nxt) if nxt else DUR
    if t > fine + 0.4: return
    p = ease((t - t0) / 1.3); v = val * p
    if isinstance(val, float): txt = (fmt or '{}').format(v).replace('.', ',')
    else:
        iv = int(round(v)); txt = (fmt or '{}').format(f'{iv:,}'.replace(',', '.'))
    a = k(t, t0, 0.4) * (1 - k(t, fine, 0.4))
    x = 1310
    big = scritta(txt, F('m9', 150), BIANCO)
    if big.width > 540: big = scritta(txt, F('m9', int(150 * 540 / big.width)), BIANCO)
    incolla(L, big, x, 360, a, dy=40)
    lb = blocco(lab, F('i', 44), (225, 240, 230), 540)
    incolla(L, lb, x + 8, 360 + big.height + 18, a, dy=40)
    d = ImageDraw.Draw(L); d.rectangle((x + 8, 340, x + 8 + int(120 * a), 348), fill=ROSSO + (int(255 * a),))

def blocco(testo, f, fill, maxw):
    d = ImageDraw.Draw(Image.new('RGBA', (1, 1))); righe, r = [], ''
    for p in testo.split():
        q = (r + ' ' + p).strip()
        if d.textlength(q, font=f) > maxw and r: righe.append(r); r = p
        else: r = q
    righe.append(r)
    ims = [scritta(x, f, fill) for x in righe]; h = int(f.size * 1.2)
    out = Image.new('RGBA', (max(i.width for i in ims), h * (len(ims) - 1) + ims[-1].height), (0, 0, 0, 0))
    for j, im in enumerate(ims): out.alpha_composite(im, (0, j * h))
    return out

# linea del tempo in basso
def disegna_linea(L, t, mostra=1.0, pos_forzata=None):
    if mostra <= 0.01: return
    d = ImageDraw.Draw(L); x0, x1, y = 160, W - 160, 1000
    al = int(255 * mostra)
    d.line((x0, y, x1, y), fill=(255, 255, 255, int(110 * mostra)), width=3)
    for j, m in enumerate(MESI):
        x = x0 + (x1 - x0) * (j + 0.5) / 12
        d.line((x0 + (x1 - x0) * j / 12, y - 8, x0 + (x1 - x0) * j / 12, y + 8), fill=(255, 255, 255, int(90 * mostra)), width=2)
        tx = scritta(m, F('m8', 22), (255, 255, 255), ombra=False)
        incolla(L, tx, x, y + 30, 0.75 * mostra, centro=True)
    if pos_forzata is not None: p = pos_forzata
    else:
        prima = [(t0, e) for t0, e in DATE if t0 <= t]
        if not prima: return
        t0, e = prima[-1]; p1 = pos_data(e)
        p0 = pos_data(prima[-2][1]) if len(prima) > 1 else 0.0
        p = p0 + (p1 - p0) * ease((t - t0) / 1.2)
    x = x0 + (x1 - x0) * p
    d.line((x0, y, x, y), fill=ROSSO + (al,), width=5)
    r = 11 + 3 * math.sin(t * 4)
    d.ellipse((x - r - 8, y - r - 8, x + r + 8, y + r + 8), fill=ROSSO + (int(70 * mostra),))
    d.ellipse((x - r, y - r, x + r, y + r), fill=ROSSO + (al,), outline=(255, 255, 255, al), width=3)

def disegna_data(L, t):
    prima = [(t0, e) for t0, e in DATE if t0 <= t]
    if not prima: return
    t0, e = prima[-1]
    jf, f = fondo_a(t)
    if f[1] != 'album' or t0 < f[0] - 0.01: return
    a = k(t, t0, 0.5)
    giorno, testo = [s.strip() for s in e.split('·', 1)]
    g = scritta(giorno, F('m9', 50), BIANCO); tt = scritta(testo, F('m8', 34), (230, 245, 235))
    w = max(g.width, tt.width) + 70; h = g.height + tt.height + 50
    box = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(box)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 18, fill=(0, 40, 22, 215))
    d.rectangle((0, 18, 10, h - 18), fill=ROSSO + (255,))
    box.alpha_composite(g, (34, 16)); box.alpha_composite(tt, (36, 20 + g.height))
    incolla(L, box, 110, 790, a, dx=-60)

# mappa delle sedi (17 settembre)
CITTA = [('Monselice', 11.75, 45.24), ('Rovigo', 11.79, 45.07), ('Padova', 11.88, 45.41),
         ('Camposampiero', 11.93, 45.57), ('Cittadella', 11.78, 45.65), ('Piove di Sacco', 12.03, 45.30)]
def disegna_mappa(L, t):
    m = [e for e in EVENTI if e[1] == 'mappa']
    if not m: return
    t0, _, _, i = m[0]
    fine = quando(i, 'Banchetti')
    if not (t0 - 0.1 <= t <= fine + 0.6): return
    a = k(t, t0, 0.6) * (1 - k(t, fine, 0.5))
    X0, Y0, SX, SY = 1060, 110, 1400, 1250    # proiezione semplice
    lon0, lat1 = 11.62, 45.72
    pt = lambda lo, la: (X0 + (lo - lon0) * SX, Y0 + (lat1 - la) * SY)
    d = ImageDraw.Draw(L)
    # fiumi stilizzati e confine provincia: solo un tratto leggero
    pp = [pt(11.62, 45.70), pt(12.15, 45.66), pt(12.20, 45.25), pt(12.10, 45.03), pt(11.62, 45.03), pt(11.60, 45.35)]
    d.polygon(pp, outline=(255, 255, 255, int(150 * a)), fill=(255, 255, 255, int(22 * a)), width=3)
    att = []
    for nome, lo, la in CITTA:
        tc = quando(i, nome); x, y = pt(lo, la); b = k(t, tc, 0.35) * a
        d.ellipse((x - 9, y - 9, x + 9, y + 9), fill=(255, 255, 255, int(110 * a)))
        if b <= 0.01: continue
        att.append((x, y))
        r = 14 + 26 * (1 - b)
        d.ellipse((x - r, y - r, x + r, y + r), outline=ROSSO + (int(200 * b),), width=4)
        d.ellipse((x - 11, y - 11, x + 11, y + 11), fill=ROSSO + (int(255 * b),), outline=(255, 255, 255, int(255 * b)), width=3)
        nm = scritta(nome, F('m8', 34), BIANCO)
        incolla(L, nm, x + 22 if x + 22 + nm.width < W - 30 else x - 22 - nm.width, y - 26, b)
    if len(att) > 1:
        d.line(att, fill=(255, 255, 255, int(90 * a)), width=2)
    n = sum(1 for nome, _, _ in CITTA if t >= quando(i, nome))
    if n:
        big = scritta(str(n), F('m9', 170), BIANCO); incolla(L, big, 160, 230, a)
        incolla(L, blocco('ospedali in un giorno solo', F('i', 46), (225, 240, 230), 640), 170, 230 + big.height + 10, a)

def disegna_capitolo(L, t):
    att = [(t0, a) for t0, a in CAPS if t0 <= t <= t0 + CAP + 0.2]
    if not att: return
    t0, (et, ti, so) = att[-1]
    out = 1 - k(t, t0 + CAP - 0.9, 0.7)
    a1, a2, a3 = k(t, t0 + 0.3, 0.8), k(t, t0 + 0.7, 0.9), k(t, t0 + 1.4, 0.9)
    e = scritta(et, F('m8', 34), (235, 245, 238), track=6)
    tt = scritta(ti, F('serif', 190), BIANCO)
    s = scritta(so, F('serifl', 70), (240, 240, 235))
    y = 330
    incolla(L, e, 160, y, a1 * out, dy=20)
    incolla(L, tt, 150, y + 60, a2 * out, dy=40)
    d = ImageDraw.Draw(L); d.rectangle((166, y + 70 + tt.height, 166 + int(260 * a3), y + 78 + tt.height), fill=ROSSO + (int(255 * out),))
    incolla(L, s, 158, y + 100 + tt.height, a3 * out, dy=20)

def disegna_ora(L, t):
    m = [e for e in EVENTI if e[1] == 'ora']
    if not m: return
    t0 = m[0][0]; fine = SC[m[0][3]][1]
    if not (t0 <= t <= fine + 0.5): return
    a = k(t, t0, 0.8) * (1 - k(t, fine - 0.3, 0.6))
    incolla(L, scritta('ore 6:40', F('serif', 150), BIANCO), 160, 760, a, dy=30)

LOGO = None
def logo(dim):
    global LOGO
    if LOGO is None:
        im = Image.open(foto('060_1')).convert('RGBA'); w, h = im.size; r = min(w, h)
        im = im.crop(((w - r) // 2, (h - r) // 2, (w + r) // 2, (h + r) // 2))
        m = Image.new('L', im.size, 0); ImageDraw.Draw(m).ellipse((4, 4, r - 4, r - 4), fill=255); im.putalpha(m); LOGO = im
    return LOGO.resize((dim, dim), Image.LANCZOS)

def disegna_titolo2026(L, t):
    m = [e for e in EVENTI if e[1] == 'titolo2026']
    t0 = m[0][0]; fine = BLOCCHI[[b[1] for b in BLOCCHI].index(3)][2] if any(b[0] == 'cap' and b[1] == 3 for b in BLOCCHI) else t0 + 6
    if not (t0 - 0.1 <= t <= fine + 0.2): return
    a = k(t, t0, 0.9) * (1 - k(t, fine - 0.8, 0.7))
    tt = scritta('2026', F('serif', 260), BIANCO); s = scritta('Un anno insieme', F('serifl', 96), BIANCO)
    incolla(L, tt, W / 2, 420, a, dy=40, centro=True)
    incolla(L, s, W / 2, 600, k(t, t0 + 0.6, 0.9) * (1 - k(t, fine - 0.8, 0.7)), dy=30, centro=True)
    incolla(L, logo(210), W / 2, 800, k(t, t0 + 1.2, 0.9) * (1 - k(t, fine - 0.8, 0.7)), centro=True)

# mosaico finale: la linea del tempo si riavvolge e le foto dell'anno riempiono lo schermo, poi si raccolgono nel logo
MOS = []
def mosaico_foto():
    if not MOS:
        ks = [k_ for _, k_, _ in FOTO]
        seen = []
        for x in ks:
            if x not in seen: seen.append(x)
        MOS.extend(seen)
    return MOS
_tiles = {}
def tile(k_, w, h):
    key = (k_, w, h)
    if key not in _tiles: _tiles[key] = ImageOps.fit(Image.open(foto(k_)).convert('RGB'), (w, h)).convert('RGBA')
    return _tiles[key]
def disegna_mosaico(L, t, fondo):
    m = [e for e in EVENTI if e[1] == 'mosaico'][0]; t0 = m[0]; i = m[3]; fine = SC[i][1] + GAP
    if not (t0 <= t <= fine): return False
    ks = mosaico_foto(); cols, rows = 8, 6; tw, th = W // cols, H // rows
    n = cols * rows; fr = (t - t0) / (fine - t0)
    vis = int(n * min(fr / 0.7, 1))
    ordine = sorted(range(n), key=lambda j: (j * 37) % n)
    for q in range(vis):
        j = ordine[q]; cx, cy = j % cols, j // cols
        im = tile(ks[(len(ks) - 1 - q) % len(ks)], tw - 6, th - 6)
        fondo.alpha_composite(im, (cx * tw + 3, cy * th + 3))
    # verso la fine il mosaico si scurisce e compare il logo
    z = k(t, fine - 2.6, 2.0)
    if z > 0:
        v = Image.new('RGBA', (W, H), (2, 30, 17, int(235 * z))); fondo.alpha_composite(v)
        incolla(L, logo(int(260 + 60 * z)), W / 2, H / 2 - 20, z, centro=True)
    disegna_linea(L, t, 1 - k(t, fine - 1.5, 0.8), pos_forzata=1 - ease(fr / 0.85))
    return True

def disegna_sigillo(L, t):
    m = [e for e in EVENTI if e[1] == 'sigillo']
    if not m: return
    t0 = m[0][0]; i = m[0][3]; fine = SC[i][1] + GAP
    if not (t0 <= t <= fine + 0.3): return
    a = k(t, t0, 0.8)
    incolla(L, scritta('2027', F('serif', 220), BIANCO), W / 2, 470, a, dy=30, centro=True)

def disegna_finale(L, t, fondo):
    m = [e for e in EVENTI if e[1] == 'finale']; t0 = m[0][0]
    if t < t0: return
    a = k(t, t0, 0.9)
    tt = scritta("Grazie a chi c'era.", F('serif', 120), BIANCO)
    incolla(L, tt, W / 2, 380, a, dy=30, centro=True)
    t2 = SC[ORDINE[-1]][1] + 0.6
    s = scritta('Il 2027 lo costruiamo insieme', F('serifl', 78), (235, 245, 238))
    incolla(L, s, W / 2, 530, k(t, t2, 1.0), dy=24, centro=True)
    d = ImageDraw.Draw(L); b = k(t, t2 + 0.4, 0.8)
    d.rectangle((W / 2 - 160 * b, 600, W / 2 + 160 * b, 607), fill=ROSSO + (int(255 * b),))
    incolla(L, logo(190), W / 2, 790, k(t, t2 + 0.8, 1.0), centro=True)
    incolla(L, scritta('CISL FP PADOVA ROVIGO', F('m8', 30), BIANCO, track=5), W / 2, 920, k(t, t2 + 1.2, 1.0), centro=True)

# ---------------- render ----------------
def sfondo_album(t):
    n = [j for j, f in enumerate(FOTO) if f[0] <= t]
    jf, f = fondo_a(t)
    n = [j for j in n if FOTO[j][0] >= f[0] - 0.01]
    base = PAGINA.copy()
    if n:
        j = n[-1]; a = k(t, FOTO[j][0], 1.0)
        cur = sfocata(foto(FOTO[j][1]))
        if len(n) > 1 and a < 1: prev = sfocata(foto(FOTO[n[-2]][1])); bl = Image.blend(prev, cur, a)
        else: bl = cur
        base = Image.blend(base, bl, 0.55 * (a if len(n) == 1 else 1))
    return base

def fotogramma(t, clip_img, jforza=None):
    jf, f = fondo_a(t) if jforza is None else (jforza, FONDI[jforza])
    tipo = f[1]
    if tipo == 'clip': fondo = clip_img.convert('RGBA')
    elif tipo == 'album': fondo = sfondo_album(t)
    elif tipo in ('mosaico', 'finale'): fondo = PAGINA.copy() if tipo == 'mosaico' else Image.blend(PAGINA, Image.new('RGBA', (W, H), (0, 0, 0, 255)), 0.35)
    else: fondo = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if tipo == 'clip':   # velo leggero a sinistra per i titoli
        fondo.alpha_composite(VELO)
    if tipo == 'mosaico': disegna_mosaico(L, t, fondo)
    elif tipo == 'finale': disegna_finale(L, t, fondo)
    else:
        if tipo == 'album':
            disegna_mappa(L, t); disegna_foto(L, t, 0); disegna_numero(L, t); disegna_data(L, t)
        disegna_capitolo(L, t); disegna_ora(L, t); disegna_titolo2026(L, t); disegna_sigillo(L, t)
        # linea del tempo: dall'inverno a dicembre, non nei titoli di capitolo né in apertura
        in_cap = any(t0 <= t <= t0 + CAP for t0, _ in CAPS)
        mostra = 0 if (t < CAPS[0][0] + CAP - 0.5) else (0.35 if in_cap or tipo == 'clip' else 1)
        if tipo != 'nero': disegna_linea(L, t, mostra)
    fondo.alpha_composite(L)
    return fondo

def velo():
    x = np.linspace(0, 1, W)[None, :]; a = np.clip(1.1 - x * 1.5, 0, 1) * 150
    a = np.repeat(a, H, 0); y = np.linspace(0, 1, H)[:, None]; a = np.maximum(a, np.clip((y - 0.8) * 5, 0, 1) * 170)
    v = Image.new('RGBA', (W, H), (0, 20, 10, 255)); v.putalpha(Image.fromarray(a.astype(np.uint8), 'L')); return v
VELO = velo()

def pezzi():
    """tratti tra un cambio di fondo e l'altro, spezzati a ~12 s per il lavoro in parallelo"""
    out = []
    for j, f in enumerate(FONDI):
        a, b = f[0], fine_fondo(j)
        n = max(1, int((b - a) // 12))
        for q in range(n): out.append((j, a + (b - a) * q / n, a + (b - a) * (q + 1) / n))
    return out

def clip_inizio(j):
    """da dove parte la clip del fondo j: se la stessa clip c'era già prima (fondo interrotto), prosegue"""
    return FONDI[j][0]

def rendi(pz):
    idx, (j, a, b) = pz
    f0 = round(a * FPS); f1 = round(b * FPS)
    out = P('lavoro', f'pz{idx:03d}.mp4')
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    f = FONDI[j]; cl = Flusso(P('lavoro', f'av{f[2]:02d}.mp4'), f0 / FPS - clip_inizio(j)) if f[1] == 'clip' else None
    # dissolvenza dal fondo precedente (0,7 s)
    prev = None
    if j > 0 and abs(f0 / FPS - f[0]) < 0.05:
        tp = f[0] - 1 / FPS; jp, fp = fondo_a(tp)
        cp = Flusso(P('lavoro', f'av{fp[2]:02d}.mp4'), tp - clip_inizio(jp)) if fp[1] == 'clip' else None
        prev = fotogramma(tp, cp.frame() if cp else None).convert('RGB')
        if cp: cp.chiudi()
    for fr in range(f0, f1):
        t = fr / FPS
        im = fotogramma(max(t, f[0]), cl.frame() if cl else None, j).convert('RGB')
        if prev is not None and t - f[0] < 0.7: im = Image.blend(prev, im, ease((t - f[0]) / 0.7))
        g = min(1, (DUR - t) / 1.5)
        if g < 1: im = Image.blend(Image.new('RGB', (W, H)), im, max(g, 0))
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait()
    if cl: cl.chiudi()
    return out

def anteprima(tt):
    for t in tt:
        jf, f = fondo_a(t)
        cl = Flusso(P('lavoro', f'av{f[2]:02d}.mp4'), t - clip_inizio(jf)) if f[1] == 'clip' else None
        im = fotogramma(t, cl.frame() if cl else None).convert('RGB')
        if cl: cl.chiudi()
        im.resize((960, 540)).save(P('lavoro', f'ante_{t:06.1f}.jpg'), quality=82)
    print('anteprime in lavoro/')

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['scarica']: scarica(); sys.exit()
    if a[:1] == ['prepara']: prepara(); sys.exit()
    if a[:1] == ['tempi']:
        for b in BLOCCHI: print(b)
        print('durata', DUR); sys.exit()
    if a[:1] == ['anteprima']: anteprima([float(x) for x in a[1:]]); sys.exit()
    PZ = list(enumerate(pezzi()))
    with Pool(4) as p: fatti = p.map(rendi, PZ)
    lista = P('lavoro', 'lista.txt'); open(lista, 'w').write(''.join(f"file '{x}'\n" for x in fatti))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy', P('lavoro', 'muto.mp4')], check=True)
    json.dump({'scene': [SC[i] for i in ORDINE], 'durata': DUR, 'voci': VOCI, 'capitoli': [c[0] for c in CAPS]}, open(P('lavoro', 'tempi.json'), 'w'))
    print('ok', DUR)
