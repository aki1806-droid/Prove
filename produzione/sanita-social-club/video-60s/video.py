#!/usr/bin/env python3
"""Sanità Social Club – video verticale da 60 secondi.

  python3 video.py anteprima   -> out/anteprima-scene.jpg (un fotogramma per scena)
  python3 video.py render      -> out/video-sanita-social-club-60s.mp4, versione sottotitolata, sottotitoli.srt

Le scene seguono la voce vera: i tagli e i tempi delle parole stanno in voce/parole.json.
"""
import sys, os, json, math, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
A = QUI + '/assets'
OUT = QUI + '/out'
os.makedirs(OUT + '/scene', exist_ok=True)
MODE = sys.argv[1] if len(sys.argv) > 1 else 'anteprima'

W, H, FPS = 1080, 1920, 30
GREEN, RED, WHITE, DARK, CREAM = (0, 100, 60), (214, 6, 43), (255, 255, 255), (0, 62, 38), (246, 243, 236)
LIT = (0, 128, 78)


def serif(size, w=800):
    f = ImageFont.truetype(A + '/font/Bitter[wght].ttf', size)
    f.set_variation_by_axes([w])
    return f


def sans(size, w='Medium'):
    return ImageFont.truetype(A + f'/font/Poppins-{w}.ttf', size)


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def fade(img, a):
    if a >= 1: return img
    r = img.copy()
    r.putalpha(r.getchannel('A').point(lambda v: int(v * max(0, a))))
    return r


def text_layer(s, f, fill, shadow=False):
    d0 = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    w = int(d0.textlength(s, font=f)) + 40
    h = int(f.size * 1.6)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((20, int(f.size * .15) + 4), s, font=f, fill=(0, 30, 18, 200))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    ImageDraw.Draw(im).text((20, int(f.size * .15)), s, font=f, fill=fill)
    return im


def put_c(base, layer, cy, dy=0):
    base.alpha_composite(layer, ((W - layer.width) // 2, int(cy - layer.height / 2 + dy)))


def beat_line(d, y, prog, color, width=10, amp=110, cx=.5):
    pts = []
    n = 400
    for i in range(int(n * max(0, min(1, prog))) + 1):
        x = i / n * W
        u = (x - W * cx) / 90
        yy = y
        if -1.6 < u < 1.6:
            yy = y - amp * (math.exp(-((u + .55) ** 2) * 14) - .75 * math.exp(-((u - .05) ** 2) * 18) + .35 * math.exp(-((u - .6) ** 2) * 22))
        pts.append((x, yy))
    if len(pts) > 1:
        d.line(pts, fill=color, width=width, joint='curve')


def rounded(img, r):
    m = Image.new('L', img.size, 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, img.width - 1, img.height - 1], r, fill=255)
    out = img.convert('RGBA')
    out.putalpha(m)
    return out


def veil(im, color, a):
    return Image.blend(im, Image.new('RGBA', im.size, color + (255,)), a)


# ---------- voce: tagli e tempi ----------
PAROLE = json.load(open(QUI + '/voce/parole.json'))
CUT = [0.10, 4.93, 10.62, 17.90, 20.31, 29.34, 38.62, 40.64, 44.23, 48.12]
LEAD = 0.25
PAD = [0.8, 0.7, 0.8, 1.0, 0.7, 0.7, 0.8, 0.9, 0.8]
CODA = 2.8
DUR = [round((LEAD + CUT[i + 1] - CUT[i] + PAD[i]) * FPS) / FPS for i in range(9)] + [CODA]
START = [sum(DUR[:i]) for i in range(10)]


def cue(scene, parola, n=1):
    """secondo, dentro la scena, in cui comincia l'n-esima occorrenza della parola"""
    k = 0
    for w in PAROLE:
        if CUT[scene] - .2 <= w['start'] < CUT[scene + 1] and w['text'].strip('.,:').lower() == parola.lower():
            k += 1
            if k == n:
                return LEAD + w['start'] - CUT[scene]
    raise KeyError(parola)


# ---------- videoclip ----------
class Clip:
    """fotogrammi 1080x1920 letti in ordine da un mp4, rallentato di k"""

    def __init__(self, path, k, crop=None):
        self.path, self.k, self.crop = path, k, crop
        self.p, self.i, self.last = None, -1, None

    def vf(self):
        w, h = self.crop or (W, H)
        return f"setpts={self.k}*PTS,minterpolate=fps={FPS}:mi_mode=blend,scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}"

    def frame(self, t):
        w, h = self.crop or (W, H)
        n = int(t * FPS)
        if MODE == 'anteprima':
            raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-ss', f'{min(t / self.k, 4.6):.2f}', '-i', self.path, '-frames:v', '1',
                                  '-vf', f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}", '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                 capture_output=True).stdout
            return Image.frombytes('RGB', (w, h), raw)
        if self.p is None:
            self.p = subprocess.Popen(['ffmpeg', '-loglevel', 'error', '-i', self.path, '-vf', self.vf(), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                                      stdout=subprocess.PIPE)
        while self.i < n:
            raw = self.p.stdout.read(w * h * 3)
            if len(raw) < w * h * 3: break
            self.last = Image.frombytes('RGB', (w, h), raw)
            self.i += 1
        return self.last


# ---------- icone a tratto ----------
def icon(name, size, color):
    S = size * 3
    im = Image.new('RGBA', (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = color + (255,)
    w = S // 16
    u = S / 100

    def L(pts): d.line([(x * u, y * u) for x, y in pts], fill=c, width=w, joint='curve')

    def dot(x, y, r): d.ellipse([(x - r) * u, (y - r) * u, (x + r) * u, (y + r) * u], fill=c)

    def cap(pts):
        for x, y in (pts[0], pts[-1]): dot(x, y, 100 * w / S / 2)

    if name == 'diritti':  # bilancia
        for p in ([(50, 16), (50, 84)], [(30, 84), (70, 84)], [(18, 28), (82, 28)]): L(p); cap(p)
        for cx in (18, 82):
            L([(cx, 28), (cx - 12, 54)]); L([(cx, 28), (cx + 12, 54)])
            d.arc([(cx - 13) * u, (41) * u, (cx + 13) * u, (67) * u], 0, 180, fill=c, width=w)
            cap([(cx - 12, 54), (cx + 12, 54)])
    elif name == 'numeri':  # calcolatrice
        d.rounded_rectangle([24 * u, 12 * u, 76 * u, 88 * u], 9 * u, outline=c, width=w)
        d.rounded_rectangle([34 * u, 22 * u, 66 * u, 38 * u], 3 * u, outline=c, width=w)
        for yy in (52, 64, 76):
            for xx in (36, 50, 64): dot(xx, yy, 3.6)
    elif name == 'notizie':  # megafono
        p = [(16, 42), (36, 42), (64, 22), (64, 78), (36, 58), (16, 58), (16, 42), (36, 42)]
        L(p)
        L([(26, 58), (32, 80)]); cap([(26, 58), (32, 80)])
        d.arc([58 * u, 34 * u, 84 * u, 66 * u], -55, 55, fill=c, width=w)
        d.arc([62 * u, 22 * u, 98 * u, 78 * u], -50, 50, fill=c, width=w)
    elif name == 'curiosita':  # lampadina
        d.arc([26 * u, 10 * u, 74 * u, 58 * u], 125, 55, fill=c, width=w)
        L([(36, 53), (40, 66), (60, 66), (64, 53)])
        for yy in (76, 86):
            p = [(41, yy), (59, yy)]; L(p); cap(p)
        L([(44, 40), (50, 32), (56, 40)])
    elif name == 'storie':  # libro aperto
        L([(50, 26), (50, 82)])
        L([(50, 26), (34, 18), (12, 20), (12, 76), (34, 74), (50, 82)])
        L([(50, 26), (66, 18), (88, 20), (88, 76), (66, 74), (50, 82)])
        for p in ([(22, 36), (40, 36)], [(22, 50), (40, 50)], [(60, 36), (78, 36)], [(60, 50), (78, 50)]): L(p); cap(p)
    elif name == 'comunita':  # tre colleghi
        for cx, cy, r in ((50, 30, 11), (22, 40, 8), (78, 40, 8)):
            d.ellipse([(cx - r) * u, (cy - r) * u, (cx + r) * u, (cy + r) * u], outline=c, width=w)
        d.arc([30 * u, 48 * u, 70 * u, 104 * u], 180, 360, fill=c, width=w)
        d.arc([4 * u, 54 * u, 40 * u, 100 * u], 180, 290, fill=c, width=w)
        d.arc([60 * u, 54 * u, 96 * u, 100 * u], 250, 360, fill=c, width=w)
    return im.resize((size, size), Image.LANCZOS)


VOCI = [('diritti', 'I tuoi diritti', 'spiegati semplice'),
        ('numeri', 'I numeri del contratto', 'senza giri di parole'),
        ('notizie', 'Notizie dalle trattative', 'prima che arrivino in reparto'),
        ('curiosita', 'Curiosità', 'quelle che nessuno ti racconta'),
        ('storie', 'Storie di corsia', 'per ridere e per pensare'),
        ('comunita', 'Comunità', 'colleghi che si riconoscono')]


def card(i, chiara, w=900, h=200):
    ic, tit, sub = VOCI[i]
    fg = GREEN if chiara else WHITE
    im = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0))
    if chiara:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).rounded_rectangle([20, 28, 20 + w, 28 + h], 36, fill=(0, 62, 38, 60))
        im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(12)))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, 20 + w, 20 + h], 36, fill=(WHITE if chiara else DARK) + (255,))
    d.rounded_rectangle([20, 20 + 44, 20 + 12, 20 + h - 44], 6, fill=RED + (255,))
    im.alpha_composite(icon(ic, 116, fg), (20 + 50, 20 + (h - 116) // 2))
    d.text((20 + 200, 20 + h / 2 - 66), tit, font=serif(54), fill=fg)
    d.text((20 + 202, 20 + h / 2 + 10), sub, font=sans(32, 'Regular'), fill=(DARK if chiara else (214, 232, 223)))
    return im


def tile(i, lit, w=430, h=250):
    ic, tit, _ = VOCI[i]
    tit = {0: 'Diritti', 1: 'Contratto', 2: 'Trattative'}.get(i, tit)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    col = tuple(int(DARK[k] + (LIT[k] - DARK[k]) * lit) for k in range(3))
    d.rounded_rectangle([0, 0, w - 1, h - 1], 36, fill=col + (255,), outline=(255, 255, 255, int(60 + 195 * lit)), width=4)
    im.alpha_composite(icon(ic, 112, WHITE), ((w - 112) // 2, 34))
    f = serif(44)
    d.text(((w - d.textlength(tit, font=f)) / 2, 160), tit, font=f, fill=WHITE)
    return im


CARDS_V = [card(i, False) for i in range(3)]
CARDS_C = [card(i, True, h=180) for i in range(3, 6)]

# ---------- simbolo e logo ----------
SIMB = Image.open(A + '/logo/01-simbolo-trasparente-bianco.png').convert('RGBA')
SIMB = SIMB.resize((round(SIMB.width * 520 / SIMB.height), 520), Image.LANCZOS)
_a = np.asarray(SIMB)
_red = (_a[..., 0] > 150) & (_a[..., 1] < 110) & (_a[..., 2] < 110)
S_WHITE = Image.fromarray(np.where(_red[..., None], 0, _a).astype('uint8'), 'RGBA')
S_RED = Image.fromarray(np.where(_red[..., None], _a, 0).astype('uint8'), 'RGBA')
LOGO = Image.open(A + '/logo/02-logo-verticale-verde.png').convert('RGB').crop((300, 320, 1490, 1660))
LOGO = LOGO.resize((round(LOGO.width * 800 / LOGO.height), 800), Image.LANCZOS).convert('RGBA')
NOME1 = text_layer('Sanità', serif(150), WHITE)
NOME2 = text_layer('S O C I A L   C L U B', sans(46, 'Medium'), WHITE)
FIRMA = text_layer('a cura di CISL FP Padova Rovigo AOUP', sans(44, 'Medium'), WHITE)

Gb = GREEN + (255,)

# ---------- scene ----------
CLIP1 = Clip(QUI + '/clip/corridoio.mp4', 1.30)
CLIP3 = Clip(QUI + '/clip/caffe.mp4', 1.55, crop=(900, 470))
F_ORA = sans(104, 'Bold')
ORA = [text_layer(s, F_ORA, WHITE, True) for s in ('05:59', '06:00')]
RIGA1 = [text_layer(s, serif(66, 700), WHITE, True) for s in ('C’è chi stacca dalla notte,', 'e chi comincia adesso.')]


def s1(t):
    fr = CLIP1.frame(t).convert('RGBA')
    im = veil(fr, DARK, .38)
    k = ease((t - .55) / .3)
    put_c(im, fade(ORA[0], 1 - k), 330, -k * 50)
    put_c(im, fade(ORA[1], k), 330, (1 - k) * 50)
    d = ImageDraw.Draw(im, 'RGBA')
    if k >= 1 and int(t * 2) % 2 == 0:
        d.ellipse([W / 2 - 215, 318, W / 2 - 191, 342], fill=RED + (255,))
    a = ease((t - cue(0, "C'è")) / .45)
    put_c(im, fade(RIGA1[0], a), 1130, (1 - a) * 30)
    a = ease((t - cue(0, 'e')) / .45)
    put_c(im, fade(RIGA1[1], a), 1230, (1 - a) * 30)
    return im


WORDS = [text_layer(w, serif(160), WHITE) for w in ('Turni.', 'Notti.', 'Festivi.')]
SUB2 = [text_layer(s, sans(50, 'Regular'), WHITE) for s in ('E poi a casa,', 'con la testa ancora in corsia.')]


def s2(t):
    im = Image.new('RGBA', (W, H), Gb)
    d = ImageDraw.Draw(im, 'RGBA')
    beat_line(d, 1010, ease(t / 1.8), RED + (255,))
    for i, (wl, p) in enumerate(zip(WORDS, ('Turni', 'Notti', 'Festivi'))):
        a = ease((t - cue(1, p)) / .35)
        put_c(im, fade(wl, a), 400 + i * 190, (1 - a) * 40)
    a = ease((t - cue(1, 'E')) / .45)
    put_c(im, fade(SUB2[0], a), 1190)
    a = ease((t - cue(1, 'con')) / .45)
    put_c(im, fade(SUB2[1], a), 1270)
    return im


_n = Image.open(A + '/immagini/chi-cura-merita-cura.png').convert('RGB').crop((247, 322, 649, 1036))
NURSE = _n.resize((int(W * 1.12), int(H * 1.12)), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 60, 2))
SUB3 = [text_layer(s, sans(50, 'Regular'), WHITE, True) for s in ('Si cura tutti.', 'E ci si dimentica di sé.')]
BIG3 = [text_layer(s, serif(138), WHITE, True) for s in ('Chi cura', 'merita cura.')]


def s3(t):
    z = 1.0 + .12 * (t / DUR[2])
    w, h = int(W * z), int(H * z)
    ph = NURSE.resize((w, h), Image.BILINEAR)
    im = ph.crop(((w - W) // 2, (h - H) // 2, (w - W) // 2 + W, (h - H) // 2 + H)).convert('RGBA')
    im = veil(im, DARK, .40)
    out = 1 - ease((t - cue(2, 'Noi') + .1) / .35)
    a = ease((t - cue(2, 'si')) / .45) * out
    put_c(im, fade(SUB3[0], a), 330)
    a = ease((t - cue(2, 'e')) / .45) * out
    put_c(im, fade(SUB3[1], a), 410)
    c = cue(2, 'chi', 2)
    a = ease((t - c) / .45)
    put_c(im, fade(BIG3[0], a), 340, (1 - a) * 40)
    a = ease((t - cue(2, 'meriti')) / .45)
    put_c(im, fade(BIG3[1], a), 500, (1 - a) * 40)
    d = ImageDraw.Draw(im, 'RGBA')
    beat_line(d, 690, ease((t - c - .3) / 1.2), RED + (255,), width=8, amp=70)
    return im


def simbolo(prog_w, prog_r):
    """la linea entra da sinistra, poi la «s», poi il fumetto"""
    im = Image.new('RGBA', SIMB.size, (0, 0, 0, 0))
    x = int(SIMB.width * prog_w)
    if x > 0:
        im.alpha_composite(S_WHITE.crop((0, 0, x, SIMB.height)))
    if prog_r > 0:
        k = .6 + .4 * prog_r
        r = S_RED.resize((int(SIMB.width * k), int(SIMB.height * k)), Image.LANCZOS)
        # il fumetto cresce attorno al suo centro
        cx, cy = SIMB.width * .88, SIMB.height * .19
        im.alpha_composite(fade(r, prog_r), (int(cx - cx * k), int(cy - cy * k)))
    return im


def s4(t):
    im = Image.new('RGBA', (W, H), Gb)
    put_c(im, simbolo(ease(t / 1.1) if t < 1.1 else 1, ease((t - 1.0) / .35)), 730)
    a = ease((t - cue(3, 'Sanità')) / .4)
    put_c(im, fade(NOME1, a), 1150, (1 - a) * 30)
    a = ease((t - cue(3, 'Social')) / .4)
    put_c(im, fade(NOME2, a), 1300)
    return im


T5 = text_layer('Qui trovi', serif(96), WHITE)


def s5(t):
    im = Image.new('RGBA', (W, H), Gb)
    put_c(im, fade(T5, ease(t / .4)), 340)
    for i, p in enumerate(('Qui', 'I', 'Le')):
        a = ease((t - cue(4, p) - (.25 if i == 0 else 0)) / .45)
        im.alpha_composite(fade(CARDS_V[i], a), (70 + int((1 - a) * 90), 450 + i * 260))
    d = ImageDraw.Draw(im, 'RGBA')
    beat_line(d, 1300, ease((t - 1) / 3), RED + (255,), width=7, amp=50, cx=.78)
    return im


def s6(t):
    im = Image.new('RGBA', (W, H), CREAM + (255,))
    cues = (cue(5, 'E'), cue(5, 'Le'), cue(5, 'Una'))
    for i, c in enumerate(cues):
        a = ease((t - c) / .45)
        im.alpha_composite(fade(CARDS_C[i], a), (70 + int((1 - a) * 90), 260 + i * 208))
    tc = cues[1] - .5
    a = ease((t - tc) / .6)
    if a > 0:
        fr = CLIP3.frame(max(0, t - tc))
        im.alpha_composite(fade(rounded(fr, 40), a), (90, 905 + int((1 - a) * 40)))
    return im


T7 = [text_layer(s, serif(88), WHITE) for s in ('Tutto questo.', 'E molto di più.')]


def s7(t):
    im = Image.new('RGBA', (W, H), Gb)
    put_c(im, fade(T7[0], ease((t - .1) / .35)), 320)
    c = cue(6, 'e')
    put_c(im, fade(T7[1], ease((t - c) / .35)), 430)
    for i in range(6):
        a = ease((t - .15 - i * .07) / .4)
        lit = ease((t - c + .1 - i * .16) / .3)
        x, y = (95, 555)[i % 2], 540 + (i // 2) * 280
        im.alpha_composite(fade(tile(i, lit), a), (x, y + int((1 - a) * 40)))
    return im


_g = Image.open(A + '/immagini/da-soli-si-lavora.png').convert('RGB').crop((0, 330, 896, 1034))
G_BG = veil(_g.resize((int(H * 896 / 704), H)).crop((int(H * 896 / 704 - W) // 2, 0, int(H * 896 / 704 - W) // 2 + W, H)).filter(ImageFilter.GaussianBlur(30)).convert('RGBA'), DARK, .62)
G_BIG = _g.resize((1060, int(1060 * 704 / 896)), Image.LANCZOS)
T8 = [text_layer(s, serif(100), WHITE, True) for s in ('Da soli si lavora.', 'Insieme si conta.')]


def s8(t):
    im = G_BG.copy()
    z = 1.0 + .06 * (t / DUR[7])
    w, h = int(960 * z), int(754 * z)
    ph = G_BIG.resize((w, h), Image.BILINEAR).crop(((w - 960) // 2, (h - 754) // 2, (w - 960) // 2 + 960, (h - 754) // 2 + 754))
    im.alpha_composite(rounded(ph, 44), (60, 620))
    a = ease((t - cue(7, 'da') + .1) / .4)
    put_c(im, fade(T8[0], a), 340, (1 - a) * 30)
    a = ease((t - cue(7, 'Insieme')) / .4)
    put_c(im, fade(T8[1], a), 475, (1 - a) * 30)
    d = ImageDraw.Draw(im, 'RGBA')
    d.rounded_rectangle([W / 2 - 60, 556, W / 2 + 60, 564], 4, fill=RED + (int(255 * a),))
    return im


BTN_T = text_layer('Segui la pagina', sans(60, 'Bold'), WHITE)
URL = text_layer('facebook.com/sanitasocialclub', sans(44, 'Medium'), WHITE)


def chiusura(t, a_btn, a_firma, t_btn=0):
    im = Image.new('RGBA', (W, H), Gb)
    a = ease(t / .5)
    put_c(im, fade(LOGO, a), 670)
    d = ImageDraw.Draw(im, 'RGBA')
    if a_btn > 0:
        k = 1 + .035 * math.sin(max(0, t_btn) * 2 * math.pi * 1.1)
        bw, bh = int(720 * k), int(150 * k)
        x0, y0 = (W - bw) // 2, 1210 - bh // 2
        d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], bh // 2, fill=RED + (int(255 * a_btn),))
        put_c(im, fade(BTN_T, a_btn), 1210 + 4)
        put_c(im, fade(URL, a_btn), 1350)
    if a_firma > 0:
        d.rounded_rectangle([W / 2 - 330, 1168, W / 2 + 330, 1171], 2, fill=(255, 255, 255, int(120 * a_firma)))
        put_c(im, fade(FIRMA, a_firma), 1230)
    return im


def s9(t):
    c = cue(8, 'Segui')
    return chiusura(t, ease((t - c + .15) / .45), 0, t - c)


def s10(t):
    return chiusura(9, 1 - ease(t / .4), ease((t - .35) / .5))


SCENE = [s1, s2, s3, s4, s5, s6, s7, s8, s9, s10]

# ---------- anteprima ----------
if MODE == 'anteprima':
    tk = [DUR[0] - 1, DUR[1] - .5, DUR[2] - .8, DUR[3] - .3, DUR[4] - .5, DUR[5] - .5, DUR[6] - .3, DUR[7] - .4, DUR[8] - .5, DUR[9] - .3]
    sheet = Image.new('RGB', (5 * 442 + 10, 2 * 808 + 10), 'white')
    dd = ImageDraw.Draw(sheet)
    for i, (f, t) in enumerate(zip(SCENE, tk)):
        fr = f(t).convert('RGB')
        fr.save(f'{OUT}/scene/scena-{i + 1:02d}.jpg', quality=90)
        x, y = 10 + (i % 5) * 442, 10 + (i // 5) * 808
        sheet.paste(fr.resize((432, 768), Image.LANCZOS), (x, y))
        dd.text((x + 4, y + 772), f'{i + 1}  ·  {START[i]:.1f}–{START[i] + DUR[i]:.1f} s', font=sans(24), fill=(0, 62, 38))
    sheet.save(f'{OUT}/anteprima-scene.jpg', quality=88)
    print('durata', sum(DUR), [round(x, 2) for x in DUR])
    sys.exit()

# ---------- render ----------
enc = ['-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
lst, prev = [], None
XF = 0.3
for i, (f, dur) in enumerate(zip(SCENE, DUR)):
    fin = f'{OUT}/scene/s{i + 1:02d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-framerate', str(FPS), '-i', '-'] + enc + [fin], stdin=subprocess.PIPE)
    for k in range(round(dur * FPS)):
        t = k / FPS
        fr = f(t).convert('RGB')
        if prev is not None and t < XF and i != 9:
            fr = Image.blend(prev, fr, ease(t / XF))
        p.stdin.write(fr.tobytes())
    prev = fr
    p.stdin.close()
    assert p.wait() == 0
    lst.append(f"file '{fin}'")
    print('scena', i + 1, 'ok', flush=True)
open(f'{OUT}/scene/list.txt', 'w').write('\n'.join(lst))
MUTO = f'{OUT}/scene/muto.mp4'
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/scene/list.txt', '-c', 'copy', MUTO])

# audio: voce + tappeto morbido + battito sintetico
total = sum(DUR)
sr = 44100
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', QUI + '/voce/grezzo.mp3', '-af', 'loudnorm=I=-16:TP=-1.5', '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True).stdout
v = np.frombuffer(raw, dtype='<f4')
t = np.arange(int(total * sr)) / sr
voce = np.zeros_like(t)
fd = int(.015 * sr)
for i in range(9):
    seg = v[int(CUT[i] * sr):int(CUT[i + 1] * sr)].copy()
    seg[:fd] *= np.linspace(0, 1, fd); seg[-fd:] *= np.linspace(1, 0, fd)
    o = int((START[i] + LEAD) * sr)
    voce[o:o + len(seg)] += seg
beat = np.zeros_like(t)
for b in np.arange(0.3, total - .2, 1.0):
    for off, amp in ((0, 1.0), (.22, .65)):
        tt = t - (b + off)
        m = (tt > 0) & (tt < .25)
        beat[m] += amp * np.sin(2 * np.pi * 58 * tt[m]) * np.exp(-tt[m] * 22)
pad = (np.sin(2 * np.pi * 110 * t) + .6 * np.sin(2 * np.pi * 164.8 * t) + .5 * np.sin(2 * np.pi * 220 * t)) * (0.6 + 0.4 * np.sin(2 * np.pi * t / 8))
env = np.minimum(1, np.minimum(t / 1.0, (total - t) / 2.2)).clip(0)
coda = np.where(t > START[9], 1.6, 1.0)  # nel silenzio finale resta solo il battito
mix = voce + (beat * .22 * coda + pad * .028) * env
mix = (mix / np.abs(mix).max() * .89 * 32767).astype('<i2')
with wave.open(f'{OUT}/scene/audio.wav', 'wb') as wv:
    wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes(mix.tobytes())
FIN = f'{OUT}/video-sanita-social-club-60s.mp4'
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', MUTO, '-i', f'{OUT}/scene/audio.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-ac', '2', '-movflags', '+faststart', FIN])


# sottotitoli
def ts(x, sep=','):
    h, m, s = int(x // 3600), int(x % 3600 // 60), x % 60
    return f'{h:02d}:{m:02d}:{s:06.3f}'.replace('.', sep)


righe, cur = [], []
for w in PAROLE:
    if w['text'].startswith('[') or w['text'].endswith(']') or w['start'] < 0.15: continue
    sc = max(i for i in range(9) if CUT[i] - .2 <= w['start'])
    g0, g1 = START[sc] + LEAD + w['start'] - CUT[sc], START[sc] + LEAD + w['end'] - CUT[sc]
    cur.append((w['text'], g0, g1))
    txt = ' '.join(x[0] for x in cur)
    if w['text'][-1] in '.:' or (w['text'][-1] == ',' and len(txt) > 14) or len(txt) > 24:
        righe.append((cur[0][1], min(cur[-1][2] + .25, total), txt)); cur = []
for i in range(len(righe) - 1):
    righe[i] = (righe[i][0], min(righe[i][1], righe[i + 1][0] - .02), righe[i][2])
with open(f'{OUT}/sottotitoli.srt', 'w') as f:
    for i, (a, b, x) in enumerate(righe):
        f.write(f"{i + 1}\n{ts(a)} --> {ts(b)}\n{x.replace(chr(39), '’')}\n\n")
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: S,Poppins Medium,66,&H00FFFFFF,&H00FFFFFF,&H00263E00,&H00263E00,0,0,0,0,100,100,0,0,3,20,0,2,70,70,390,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
for a, b, x in righe:
    ass += f"Dialogue: 0,{ts(a, '.')[1:-1]},{ts(b, '.')[1:-1]},S,,0,0,0,,{x.replace(chr(39), '’')}\n"
open(f'{OUT}/scene/sottotitoli.ass', 'w').write(ass)
subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', FIN, '-vf', f"subtitles={OUT}/scene/sottotitoli.ass:fontsdir={A}/font",
                       '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart',
                       f'{OUT}/video-sanita-social-club-60s-sottotitolata.mp4'])
print('fatto', total)
