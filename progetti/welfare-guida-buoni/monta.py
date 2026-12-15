"""Montaggio «Buoni welfare 2026: come si usano», PROVINCIALE, senza avatar (voce Luca su Higgsfield), 9:16.
    python3 voce.py; python3 monta.py [anteprima]; python3 mixa.py  ->  output/Guida_buoni_welfare_provinciale.mp4
Quattordici scene: sei su clip Higgsfield (1 e 14 Seedance, 4, 8, 10, 13 Grok) e otto su tinta, tutte con grafica PIL.
Le animazioni partono dove la parola cade nel parlato (posizione proporzionale nel testo della scena)."""
import math, os, subprocess, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
W, H, FPS = 1080, 1920, 30
ANTE = 'anteprima' in sys.argv
os.makedirs(P('output'), exist_ok=True); os.makedirs(P('lavoro'), exist_ok=True)
N = 14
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
    s = 'GUIDA BUONI · WELFARE 2026'; f = F('m9', 26); w = d.textlength(s, font=f); yc = 48 + LOGO.height / 2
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


# ---------- parlato: VOCE per i tempi (come lo dice Luca), SCRITTO per i sottotitoli ----------
VOCE = [
    "Hai trecentocinquanta euro di welfare. Ma come si spendono, davvero? Ci sono tre strade: i buoni delle grandi catene, i negozi sotto casa con un'app, e gli acquisti online. Vediamole insieme.",
    "Entri da esse esse esse regione veneto, punto welfare, punto it. A sinistra c'è «I miei crediti», con il tuo saldo. In «Buoni acquisto» trovi il catalogo: centosettantasette buoni, tra spesa, carburante e shopping.",
    "Prima di ordinare, quattro regole. Si paga solo con il credito: niente carta. Un buono per ogni ordine. Il buono consegnato non si annulla. E il credito scade il trenta novembre duemilaventisette.",
    "Strada numero uno: i buoni delle catene. Scegli il marchio e il taglio, spunta «Sì» sulle condizioni, e premi «Ordina ora». Il voucher arriva in «Ordini», e per mail.",
    "Leggi sempre la scheda del buono: tipologia, validità, punti vendita e condizioni. Cambiano da marchio a marchio. Molte card vanno attivate entro un anno, molte non danno resto, e alcuni buoni vanno spesi tutti in una volta.",
    "Un trucco: i tagli da un euro. Se ti avanzano sette euro, prendi sette buoni da un euro, e non perdi niente.",
    "In negozio mostri o stampi il buono con il codice a barre. Online, inserisci il codice al momento del pagamento. Attenzione: i buoni Amazon non ci sono.",
    "Strada numero due: i negozi sotto casa. Il parrucchiere, il panificio, il bar, l'ottico. Qui si usa l'app WelfareFinder.",
    "Nel portale scegli WelfareFinder, buono da venticinque o da cinquanta euro, e ordini. Scarichi l'app WelfareFinder, non la versione Business, ti registri, premi «Riscatta» e inserisci il codice. Il credito nell'app dura cinque anni.",
    "In negozio cerchi l'attività, scrivi l'importo esatto e premi «Invia». Niente buoni da stampare, e niente resto.",
    "Il tuo negozio non c'è? Nell'app premi «Invita negozio»: per il negoziante è gratis, senza commissioni. Ma prima di convertire tutto, controlla che in zona ci siano negozi che ti interessano: il credito caricato non torna sul portale.",
    "Puoi comprare anche per i familiari previsti dalle regole fiscali. Un ordine ancora «In attesa» si annulla con un ticket. E se perdi il buono, lo ritrovi in «Ordini».",
    "Per l'assistenza: zero due, trenta quarantacinque, settanta trentacinque, dal lunedì al venerdì, chiamando dal cellulare registrato. Oppure apri un ticket dal pulsante «Assistenza».",
    "E per qualunque dubbio, ci siamo noi. Chiama il tuo delegato CISL FP: trovi i numeri qui sotto, e la guida completa nel post.",
]
SCRITTO = [
    "Hai 350 euro di welfare. Ma come si spendono, davvero? Ci sono tre strade: i buoni delle grandi catene, i negozi sotto casa con un'app, e gli acquisti online. Vediamole insieme.",
    "Entri da sssregioneveneto.welfare.it. A sinistra c'è «I miei crediti», con il tuo saldo. In «Buoni acquisto» trovi il catalogo: 177 buoni, tra spesa, carburante e shopping.",
    "Prima di ordinare, quattro regole. Si paga solo con il credito: niente carta. Un buono per ogni ordine. Il buono consegnato non si annulla. E il credito scade il 30 novembre 2027.",
    VOCE[3], VOCE[4],
    "Un trucco: i tagli da 1 euro. Se ti avanzano 7 euro, prendi 7 buoni da 1 euro, e non perdi niente.",
    VOCE[6], VOCE[7],
    "Nel portale scegli WelfareFinder, buono da 25 o da 50 euro, e ordini. Scarichi l'app WelfareFinder, non la versione Business, ti registri, premi «Riscatta» e inserisci il codice. Il credito nell'app dura 5 anni.",
    VOCE[9], VOCE[10], VOCE[11],
    "Per l'assistenza: 02 30457035, dal lunedì al venerdì, chiamando dal cellulare registrato. Oppure apri un ticket dal pulsante «Assistenza».",
    VOCE[13],
]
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

def portale(t, a):
    w, h = 960, 1040
    im = scheda(w, h, r=30); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 110), 30, fill=(236, 240, 246, 255)); d.rectangle((0, 80, w - 1, 110), fill=(236, 240, 246, 255))
    d.rounded_rectangle((30, 25, w - 30, 85), 30, fill=BIANCO + (255,), outline=(200, 206, 214), width=3)
    d.text((70, 55), 'sssregioneveneto.welfare.it', font=F('i', 34), fill=NERO, anchor='lm')
    on1, on2, on3 = t > quando(2, 'A sinistra'), t > quando(2, 'In «Buoni'), t > quando(2, 'centosettantasette')
    # colonna dei crediti
    d.rounded_rectangle((30, 140, 330, 520), 24, fill=((0, 122, 110, 255) if True else 0))
    d.ellipse((130, 170, 230, 270), fill=(255, 255, 255, 160))
    d.text((180, 310), 'I miei crediti', font=F('i', 30), fill=BIANCO, anchor='mm')
    d.text((180, 370), '€ 350,00', font=F('m9', 50), fill=GIALLO if on1 else BIANCO, anchor='mm')
    if on1: d.rounded_rectangle((22, 132, 338, 528), 28, outline=GIALLO + (255,), width=8)
    d.rounded_rectangle((30, 550, 330, 620), 16, fill=((255, 204, 0, 255) if on2 else (0, 92, 84, 255)))
    d.text((180, 585), 'BUONI ACQUISTO', font=F('m9', 28), fill=NERO if on2 else BIANCO, anchor='mm')
    for j, s in enumerate(['Portafoglio', 'Ordini', 'Familiari']):
        d.text((60, 670 + j * 60), s, font=F('i', 30), fill=GRIGIO, anchor='lm')
    # catalogo
    d.text((370, 170), 'Buoni acquisto', font=F('m9', 44), fill=BLU_S, anchor='lm')
    for j, s in enumerate(['WelfareFinder', 'Per tutti i giorni', 'Shopping']):
        x = 370 + [0, 205, 445][j]; tw = d.textlength(s, font=F('i', 24))
        d.rounded_rectangle((x, 220, x + tw + 30, 264), 22, fill=(232, 244, 236, 255)); d.text((x + 15, 242), s, font=F('i', 24), fill=VERDE_S, anchor='lm')
    col = [(0, 122, 58), (255, 204, 0), (214, 40, 40), (27, 58, 140), (240, 120, 30), (120, 60, 160), (0, 150, 170), (230, 70, 120), (90, 160, 60)]
    nt = 9 if not on2 else min(9, int((t - quando(2, 'In «Buoni')) * 8) + 1)
    for j in range(nt):
        x, y = 370 + (j % 3) * 190, 300 + (j // 3) * 190
        d.rounded_rectangle((x, y, x + 170, y + 170), 22, fill=col[j] + (255,))
        d.rounded_rectangle((x + 20, y + 120, x + 110, y + 140), 10, fill=(255, 255, 255, 200))
    if on3:
        d.rounded_rectangle((370, 890, w - 40, 1000), 26, fill=GIALLO + (255,))
        d.text(((370 + w - 40) / 2, 945), '177 BUONI', font=F('m9', 60), fill=NERO, anchor='mm')
    return im

REGOLE = [('Solo con il credito', 'niente carta', 'Si paga solo'), ('Un buono per ordine', 'un articolo nel carrello', 'Un buono per'),
          ('Consegnato? Non si annulla', 'leggi bene prima di ordinare', 'Il buono consegnato'), ('Scade il 30/11/2027', 'il credito sul portale', 'E il credito')]
REG_IM = [riga(i + 1, r[0], r[1], c=(ROSSO if i == 2 else (VERDE if i < 2 else (230, 160, 0))), num_fg=BIANCO) for i, r in enumerate(REGOLE)]

def tappe(voci, n_on, w=900, passo_y=165):
    h = passo_y * len(voci)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, s in enumerate(voci):
        y = 10 + i * passo_y; on = i < n_on; cur = i == n_on - 1
        if i: d.line((w / 2, y - 55, w / 2, y), fill=(GIALLO if on else (255, 255, 255, 90)), width=10)
        f = (GIALLO + (255,)) if cur else ((255, 255, 255, 250) if on else (255, 255, 255, 60))
        d.rounded_rectangle((60, y, w - 60, y + 110), 55, fill=f)
        d.text((w / 2, y + 55), s, font=F('m9', 44), fill=NERO if on else (255, 255, 255, 200), anchor='mm')
    return im

def scheda_buono(n_on):
    w, h = 920, 640
    im = scheda(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, 150), 30, fill=VERDE + (255,)); d.rectangle((0, 120, w - 1, 150), fill=VERDE + (255,))
    d.text((50, 75), 'La scheda del buono', font=F('m9', 52), fill=BIANCO, anchor='lm')
    for i, (lab, val) in enumerate([('Tipologia', 'come arriva'), ('Validità', 'quanto dura'), ('Punti vendita', 'dove si usa'), ('Condizioni', 'resto, attivazione…')]):
        y = 185 + i * 110; on = i < n_on
        d.rounded_rectangle((40, y, w - 40, y + 90), 18, fill=((255, 246, 204, 255) if on else (246, 248, 251, 255)))
        d.text((80, y + 45), lab, font=F('m9', 40), fill=NERO if on else (170, 176, 186), anchor='lm')
        d.text((w - 80, y + 45), val, font=F('im', 32), fill=GRIGIO if on else (200, 204, 210), anchor='rm')
        if on: spunta(d, 400, y + 25, 40, w=7)
    return im

def moneta():
    im = Image.new('RGBA', (170, 170), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse((5, 5, 165, 165), fill=(230, 160, 0, 255)); d.ellipse((20, 20, 150, 150), fill=GIALLO + (255,))
    d.text((85, 88), '1 €', font=F('m9', 54), fill=NERO, anchor='mm'); return im
MONETA = ombra(moneta(), r=10, alfa=90, off=(0, 8))

def telefono(contenuto, w=560, h=1000):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 70, fill=NERO + (255,))
    d.rounded_rectangle((22, 22, w - 23, h - 23), 52, fill=BIANCO + (255,))
    d.rounded_rectangle((w / 2 - 70, 40, w / 2 + 70, 70), 15, fill=NERO + (255,))
    im.alpha_composite(contenuto, ((w - contenuto.width) // 2, 100)); return im

def codice_barre():
    c = Image.new('RGBA', (480, 820), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.text((240, 40), 'Buono 50 €', font=F('m9', 50), fill=NERO, anchor='mm')
    d.text((240, 100), 'mostralo alla cassa', font=F('im', 30), fill=GRIGIO, anchor='mm')
    x = 30; import random; r = random.Random(7)
    while x < 450:
        bw = r.choice([4, 6, 10, 14]); d.rectangle((x, 170, x + bw, 470), fill=NERO + (255,)); x += bw + r.choice([4, 6, 9])
    d.text((240, 510), '8 032147 905531', font=F('i', 34), fill=NERO, anchor='mm')
    d.rounded_rectangle((30, 590, 450, 700), 24, fill=(232, 244, 236, 255))
    d.text((240, 625), 'CODICE ONLINE', font=F('i', 24), fill=VERDE, anchor='mm'); d.text((240, 668), 'WX7K-29QD-81', font=F('m9', 40), fill=NERO, anchor='mm')
    return c
TEL_BARRE = ombra(telefono(codice_barre()))

def app_paga(t, a):
    c = Image.new('RGBA', (500, 840), (0, 0, 0, 0)); d = ImageDraw.Draw(c)
    d.rounded_rectangle((0, 0, 500, 150), 26, fill=VERDE_S + (255,))
    d.text((30, 45), 'NEGOZIO', font=F('i', 24), fill=(160, 210, 180), anchor='lm'); d.text((30, 100), 'Panificio Rossi', font=F('m9', 44), fill=BIANCO, anchor='lm')
    t1, t2 = quando(10, 'scrivi'), quando(10, 'premi')
    cifra = '' if t < t1 else ('1' if t < t1 + 0.5 else '18')
    d.rounded_rectangle((20, 190, 480, 320), 26, fill=(241, 245, 242, 255))
    d.text((250, 255), f'€ {cifra or "0"}', font=F('m9', 80), fill=NERO if cifra else (190, 196, 200), anchor='mm')
    inv = t > t2; pr = t2 <= t < t2 + 0.25
    s = 0.95 if pr else 1
    d.rounded_rectangle((250 - 220 * s, 350, 250 + 220 * s, 350 + 100 * s), 50, fill=(VERDE if inv else GIALLO) + (255,))
    d.text((250, 400), 'Pagato ✓' if t > t2 + 0.3 and False else ('Inviato!' if t > t2 + 0.3 else 'Invia'), font=F('m9', 46), fill=BIANCO if inv else NERO, anchor='mm')
    for j, n in enumerate('123456789'):
        x, y = 60 + (j % 3) * 140, 490 + (j // 3) * 110
        d.rounded_rectangle((x - 55, y, x + 55, y + 90), 18, fill=(241, 245, 242, 255)); d.text((x, y + 45), n, font=F('m9', 42), fill=NERO, anchor='mm')
    return ombra(telefono(c, w=540, h=1000))

def invita():
    w = 900; im = scheda(w, 420, r=30); d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 40, 180, 180), 30, fill=(255, 246, 204, 255))
    d.polygon([(70, 110), (110, 70), (150, 110)], fill=(230, 160, 0, 255)); d.rectangle((80, 110, 140, 160), fill=(230, 160, 0, 255))
    d.text((220, 95), '«Invita negozio»', font=F('m9', 54), fill=NERO, anchor='lm')
    d.text((220, 155), 'nell\'app WelfareFinder', font=F('im', 34), fill=GRIGIO, anchor='lm')
    for j, s in enumerate(['GRATIS', 'ZERO COMMISSIONI']):
        x = 40 + j * 300; tw = d.textlength(s, font=F('m9', 40))
        d.rounded_rectangle((x, 260, x + tw + 60, 360), 50, fill=VERDE + (255,)); d.text((x + 30, 310), s, font=F('m9', 40), fill=BIANCO, anchor='lm')
    return im

INFO12 = [riga('+', 'Anche per i familiari', 'previsti dalle regole fiscali', c=VERDE), riga('?', '«In attesa»? Si annulla', 'con un ticket dal portale', c=BLU),
          riga('!', 'Buono perso?', 'lo ritrovi in «Ordini»', c=(230, 160, 0), num_fg=NERO)]

def numero_assistenza():
    w = 940; im = scheda(w, 520); d = ImageDraw.Draw(im)
    d.text((w / 2, 80), 'ASSISTENZA DEL PORTALE', font=F('m9', 40), fill=VERDE, anchor='mm')
    d.text((w / 2, 210), '02 30457035', font=F('m9', 120), fill=NERO, anchor='mm')
    d.text((w / 2, 320), 'lun–ven 9–13 · 14.30–18', font=F('i', 42), fill=(60, 66, 76), anchor='mm')
    d.rounded_rectangle((90, 380, w - 90, 470), 45, fill=(255, 246, 204, 255))
    d.text((w / 2, 425), 'dal cellulare registrato', font=F('m9', 40), fill=NERO, anchor='mm')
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

STRADE = [riga(1, 'Buoni delle catene', 'spesa, carburante, negozi', c=VERDE), riga(2, 'Negozi sotto casa', 'con l\'app WelfareFinder', c=(230, 160, 0), num_fg=NERO),
          riga(3, 'Online', 'con il codice del buono', c=BLU)]
CONTATTI, NUMERO, INVITA = scheda_contatti(), numero_assistenza(), invita()
_cache_p = {}

# ---------- scene ----------
def s1(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 160, 760, 120)
    incolla(L, etichetta('350 €', 150, fg=BIANCO, bg=VERDE, rot=4, padx=44), W / 2, 420, pop(t, quando(1, 'trecentocinquanta')))
    incolla(L, etichetta('COME SI SPENDONO?', 52, rot=-3), W / 2, 620, pop(t, quando(1, 'Ma come')))
    t0 = quando(1, 'Ci sono tre')
    if t > t0:
        velo(L, 820, 1630, 170)
        for j, (im, fr) in enumerate(zip(STRADE, ['i buoni', 'i negozi', 'e gli acquisti'])):
            incolla(L, ombra(im), W / 2, 950 + j * 220, pop(t, quando(1, fr, -0.2), 0.35))
    sottotitolo(L, t)

def s2(t, a, b, fondo, L):
    fondo.paste(G_BLU)
    key = (t > quando(2, 'A sinistra'), t > quando(2, 'In «Buoni'), min(9, int(max(0, t - quando(2, 'In «Buoni')) * 8) + 1), t > quando(2, 'centosettantasette'))
    if key not in _cache_p: _cache_p[key] = ombra(portale(t, a))
    incolla(L, _cache_p[key], W / 2, 960, pop(t, a, 0.4) * 0.98)
    incolla(L, etichetta('IL PORTALE', 46, fg=BIANCO, bg=NERO, rot=-2), W / 2, 330, pop(t, a + 0.2))
    if t > quando(2, 'centosettantasette'):
        incolla(L, etichetta('SPESA · CARBURANTE · SHOPPING', 40, rot=2), W / 2, 1540, pop(t, quando(2, 'tra spesa')))
    sottotitolo(L, t)

def s3(t, a, b, fondo, L):
    fondo.paste(G_VERDE)
    incolla(L, etichetta('4 REGOLE', 70, rot=-3), W / 2, 340, pop(t, a))
    for j, (im, r) in enumerate(zip(REG_IM, REGOLE)): incolla(L, ombra(im), W / 2, 590 + j * 240, pop(t, quando(3, r[2], -0.2), 0.35))
    sottotitolo(L, t)

def s4(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 200, 1620, 150)
    incolla(L, etichetta('STRADA 1', 60, fg=BIANCO, bg=VERDE, rot=-3), W / 2, 320, pop(t, a))
    incolla(L, etichetta('BUONI DELLE CATENE', 50, rot=2), W / 2, 460, pop(t, a + 0.5))
    fr = ['Scegli', 'spunta', 'premi', 'Il voucher']
    n_on = sum(1 for f in fr if t > quando(4, f, -0.1))
    incolla(L, tappe(['Marchio e taglio', 'Spunta «Sì»', 'ORDINA ORA', 'In «Ordini» + mail'], n_on), W / 2, 1020)
    sottotitolo(L, t)

def s5(t, a, b, fondo, L):
    fondo.paste(G_BLU)
    fr = ['tipologia', 'validità', 'punti vendita', 'condizioni']
    n_on = sum(1 for f in fr if t > quando(5, f, -0.1))
    t2 = quando(5, 'Molte card')
    y = 760 if t < t2 else 760 - 140 * k(t, t2, 0.5)
    incolla(L, ombra(scheda_buono(n_on)), W / 2, y, pop(t, a, 0.4) * 0.98)
    for j, (s, f, c) in enumerate([('ATTIVA ENTRO 1 ANNO', 'Molte card', GIALLO), ('SPESSO NIENTE RESTO', 'molte non', BIANCO), ('A VOLTE: TUTTO IN UNA VOLTA', 'e alcuni', GIALLO)]):
        incolla(L, etichetta(s, 44, fg=NERO, bg=c, rot=(-2 if j % 2 else 2)), W / 2, 1100 + j * 150, pop(t, quando(5, f, -0.1)))
    sottotitolo(L, t)

def s6(t, a, b, fondo, L):
    fondo.paste(G_GIALLO)
    incolla(L, etichetta('UN TRUCCO', 64, fg=BIANCO, bg=NERO, rot=-3), W / 2, 330, pop(t, a))
    incolla(L, etichetta('TAGLI DA 1 €', 60, fg=BIANCO, bg=VERDE, rot=2), W / 2, 500, pop(t, quando(6, 'i tagli')))
    tm = quando(6, 'prendi')
    for j in range(7):
        x = W / 2 + (j % 4 - 1.5) * 200 if j < 4 else W / 2 + (j - 4 - 1) * 200
        y = 860 if j < 4 else 1070
        incolla(L, MONETA, x, y, pop(t, tm + j * 0.18, 0.3))
    if t > quando(6, 'e non perdi'):
        incolla(L, etichetta('NON PERDI NIENTE', 56, rot=-2), W / 2, 1360, pop(t, quando(6, 'e non perdi')))
    sottotitolo(L, t)

def s7(t, a, b, fondo, L):
    fondo.paste(G_VERDE)
    incolla(L, etichetta('IN CASSA O ONLINE', 54, rot=-3), W / 2, 320, pop(t, a))
    ta = quando(7, 'Attenzione')
    incolla(L, TEL_BARRE, W / 2, 940, pop(t, a + 0.2, 0.4) * 0.92)
    if t > ta:
        v = Image.new('RGBA', (W, H), (40, 0, 0, int(150 * k(t, ta, 0.4)))); L.alpha_composite(v)
        incolla(L, etichetta('AMAZON', 110, fg=BIANCO, bg=ROSSO, rot=-4, padx=50), W / 2, 880, pop(t, quando(7, 'i buoni Amazon', -0.3)))
        incolla(L, etichetta('NON C\'È', 80, rot=3), W / 2, 1080, pop(t, quando(7, 'non ci sono', -0.2)))
    sottotitolo(L, t)

def s8(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 200, 620, 140)
    incolla(L, etichetta('STRADA 2', 60, fg=NERO, bg=GIALLO, rot=-3), W / 2, 320, pop(t, a))
    incolla(L, etichetta('NEGOZI SOTTO CASA', 50, fg=BIANCO, bg=VERDE, rot=2), W / 2, 460, pop(t, a + 0.5))
    pos = [(300, 820, -3), (780, 900, 3), (330, 1080, 2), (760, 1160, -2)]
    for (x, y, r), s in zip(pos, ['parrucchiere', 'panificio', 'bar', "l'ottico"]):
        incolla(L, etichetta(s.upper().replace("L'", ''), 40, fg=NERO, bg=BIANCO, rot=r), x, y, pop(t, quando(8, s, -0.1)))
    if t > quando(8, 'Qui si usa'):
        velo(L, 1250, 1630, 170)
        incolla(L, etichetta('APP WELFAREFINDER', 58, rot=-2), W / 2, 1420, pop(t, quando(8, 'Qui si usa')))
    sottotitolo(L, t)

def s9(t, a, b, fondo, L):
    fondo.paste(G_VERDE)
    incolla(L, etichetta('CARICARE IL CREDITO', 50, fg=BIANCO, bg=NERO, rot=-2), W / 2, 290, pop(t, a))
    fr = ['Nel portale', 'buono da', 'Scarichi', 'ti registri', 'premi']
    n_on = sum(1 for f in fr if t > quando(9, f, -0.1))
    incolla(L, tappe(['Portale: WelfareFinder', 'Buono 25 € o 50 €', 'Scarica l\'app', 'Registrati', '«Riscatta» + codice'], n_on, passo_y=160), W / 2, 830)
    if t > quando(9, 'non la versione') and t < quando(9, 'ti registri'):
        incolla(L, etichetta('NON LA VERSIONE «BUSINESS»', 44, fg=BIANCO, bg=ROSSO, rot=3), W / 2, 1480, pop(t, quando(9, 'non la versione')))
    if t > quando(9, 'Il credito'):
        incolla(L, etichetta('DURA 5 ANNI', 66, rot=-3), W / 2, 1480, pop(t, quando(9, 'cinque anni', -0.4)))
    sottotitolo(L, t)

def s10(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 180, 1620, 110)
    incolla(L, etichetta('PAGARE IN NEGOZIO', 50, fg=NERO, bg=GIALLO, rot=-2), W / 2, 300, pop(t, a))
    incolla(L, app_paga(t, a), W / 2, 930, pop(t, a + 0.2, 0.4) * 0.86)
    if t > quando(10, 'Niente'):
        incolla(L, etichetta('NIENTE STAMPA', 44, fg=BIANCO, bg=VERDE, rot=-3), 300, 1480, pop(t, quando(10, 'Niente')))
        incolla(L, etichetta('NIENTE RESTO', 44, fg=BIANCO, bg=VERDE, rot=3), 790, 1480, pop(t, quando(10, 'e niente resto')))
    sottotitolo(L, t)

def s11(t, a, b, fondo, L):
    fondo.paste(G_NOTTE)
    incolla(L, etichetta('IL TUO NEGOZIO NON C\'È?', 52, rot=-3), W / 2, 330, pop(t, a))
    incolla(L, ombra(INVITA), W / 2, 690, pop(t, quando(11, 'Nell\'app'), 0.4))
    tm = quando(11, 'Ma prima')
    if t > tm:
        incolla(L, etichetta('PRIMA CONTROLLA', 56, fg=BIANCO, bg=ROSSO, rot=2), W / 2, 1080, pop(t, tm))
        incolla(L, etichetta('I NEGOZI IN ZONA', 50, fg=NERO, bg=BIANCO, rot=-2), W / 2, 1220, pop(t, quando(11, 'che in zona')))
        if t > quando(11, 'il credito caricato'):
            incolla(L, etichetta('NON TORNA SUL PORTALE', 46, rot=2), W / 2, 1390, pop(t, quando(11, 'il credito caricato')))
    sottotitolo(L, t)

def s12(t, a, b, fondo, L):
    fondo.paste(G_BLU)
    incolla(L, etichetta('BUONO A SAPERSI', 58, rot=-3), W / 2, 340, pop(t, a))
    for j, (im, f) in enumerate(zip(INFO12, ['Puoi comprare', 'Un ordine', 'E se perdi'])):
        incolla(L, ombra(im), W / 2, 640 + j * 260, pop(t, quando(12, f, -0.2), 0.35))
    sottotitolo(L, t)

def s13(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame()); velo(L, 200, 1620, 140)
    incolla(L, etichetta('TI SERVE AIUTO?', 56, rot=-3), W / 2, 330, pop(t, a))
    incolla(L, ombra(NUMERO), W / 2, 760, pop(t, quando(13, 'zero due', -0.3), 0.4))
    if t > quando(13, 'Oppure'):
        incolla(L, etichetta('OPPURE UN TICKET', 50, fg=BIANCO, bg=VERDE, rot=2), W / 2, 1200, pop(t, quando(13, 'Oppure')))
        incolla(L, etichetta('PULSANTE «ASSISTENZA»', 44, fg=NERO, bg=BIANCO, rot=-2), W / 2, 1350, pop(t, quando(13, 'dal pulsante')))
    sottotitolo(L, t)

def s14(t, a, b, fondo, L, clip):
    fondo.paste(clip.frame())
    tc = quando(14, 'Chiama')
    if t < tc + 0.3: incolla(L, etichetta('CI SIAMO NOI', 76, rot=-3), W / 2, 420, pop(t, quando(14, 'ci siamo')))
    if t > tc:
        v = Image.new('RGBA', (W, H), (0, 40, 20, int(200 * k(t, tc, 0.5)))); L.alpha_composite(v)
        incolla(L, ombra(CONTATTI), W / 2, 1000, pop(t, tc, 0.4) * 0.98)
        incolla(L, etichetta('CHIAMA IL TUO DELEGATO', 44, rot=-2), W / 2, 300, pop(t, tc + 0.3))
        if t > quando(14, 'e la guida'):
            incolla(L, etichetta('GUIDA COMPLETA NEL POST', 42, fg=BIANCO, bg=NERO, rot=2), W / 2, 1560, pop(t, quando(14, 'e la guida')))
    if t < tc: sottotitolo(L, t)

# ---------- render ----------
CLIPS = (1, 4, 8, 10, 13, 14)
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
                    c = Clip(P('clip', f'c{i}.mp4'), 6); fondo.paste(c.frame()); c.chiudi()
                    class _F:  # clip ferma per l'anteprima
                        def frame(s, im=fondo.copy()): return im.copy()
                    scene[i](t, a, b, fondo, L, _F())
                else: scene[i](t, a, b, fondo, L)
                testata(L, t); fr_ = fondo.convert('RGBA'); fr_.alpha_composite(L)
                fr_.convert('RGB').resize((540, 960)).save(P('lavoro', f'ante_s{i}_{j}.jpg'))
        enc.stdin.close(); enc.wait(); return
    for i in CLIPS: clip[i] = Clip(P('clip', f'c{i}.mp4'), VIS[i - 1][1] - VIS[i - 1][0])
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
