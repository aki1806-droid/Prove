#!/usr/bin/env python3
"""
«La ricetta del concorso» — CISL FP Padova Rovigo
Video verticale 1080x1920, 30 fps: programma di cucina in plastilina con Chef Rita (clip Heygen 2 delle immagini del kit).

Uso (dalla cartella progetti/ricetta-concorso):
    python3 codice/render_ricetta.py --anteprima                 # un fotogramma per scena in lavoro/anteprime/
    python3 codice/render_ricetta.py --istanti 1.0,14.9          # fotogrammi scelti
    python3 codice/render_ricetta.py --parte 1/4 --uscita lavoro/p1.mp4   # solo video, in parallelo
I tempi sono nel tempo FINALE (voce 1,15x con la pausa inserita: vedi tempi.json).
Motore derivato da lucia-simpatica/codice/render_lucia.py.
"""
import argparse, json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(BASE, "kit")
LAV = os.path.join(BASE, "lavoro")
A = lambda *p: os.path.join(KIT, "assets", *p)
IM = lambda n: os.path.join(KIT, "immagini", n)
W, H, FPS = 1080, 1920, 30

CREMA = (255, 244, 220); TEAL = (42, 157, 143); CIOCC = (59, 42, 32); POMO = (231, 111, 81)
SALVIA = (95, 173, 86); ORO = (244, 201, 93); BIANCO = (255, 255, 255); NERO = (0, 0, 0)
CALDO = (52, 30, 18)

POP, BLACK, XBOLD = "Poppins-Bold.ttf", "Inter-Black.otf", "Inter-ExtraBold.otf"
_f = {}
def F(nome, size):
    k = (nome, size)
    if k not in _f: _f[k] = ImageFont.truetype(A("font", nome), size)
    return _f[k]

# ---------------- easing ----------------
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
def eio(t): t = cl(t); return 3*t*t - 2*t*t*t
def eback(t, s=1.9): t = cl(t) - 1; return t*t*((s+1)*t + s) + 1
def pr(t, a, d): return cl((t - a) / d)
def q12(t): return math.floor(t * 12) / 12          # passo stop-motion: 12 posizioni al secondo
def rimbalzo(p):                                       # scala 0,6 -> 1,08 -> 1
    if p <= 0: return 0.0
    if p < 0.6: return 0.6 + 0.48 * eo(p / 0.6)
    return 1.08 - 0.08 * eio((p - 0.6) / 0.4)

# ---------------- clip e inquadrature ----------------
EXTRA = 1.12
CLIPDIR = os.path.join(LAV, "clip")
CUR = {"scena": None, "t": 0.0}
OFFSET = {("01-benvenuti", "s02"): 8.1, ("08-simulazioni", "s09"): 0.0, ("12-buon-appetito", "s14"): 7.05}
PINGPONG = {"12-buon-appetito": 192}
_cov, _clipf = {}, {}
def clip_frame(base):
    d = os.path.join(CLIPDIR, base)
    if base not in _clipf: _clipf[base] = sorted(os.listdir(d)) if os.path.isdir(d) else []
    fr = _clipf[base]
    if not fr: return None
    ct = max(0.0, q12(CUR["t"]) + OFFSET.get((base, CUR["scena"]), 0.0))
    if base in PINGPONG:
        n = PINGPONG[base]; k = int(ct * 24) % (2*n - 2)
        if k >= n: k = 2*n - 2 - k
    else:
        k = min(len(fr) - 1, int(ct * 24))
    return os.path.join(d, fr[k])

def copertura(base):
    src = clip_frame(base) or IM(base + ".jpg")
    if src not in _cov:
        if len(_cov) > 6: _cov.clear()
        im = Image.open(src).convert("RGBA")
        s = max(W / im.width, H / im.height) * EXTRA
        _cov[src] = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
    return _cov[src]

def kb(base, z, cx=0.5, cy=0.5, dx=0, dy=0):
    """Inquadratura con tremolio stop-motion di 1-2 px che cambia 12 volte al secondo."""
    big = copertura(base); s = z * (big.width / EXTRA) / big.width
    rng = random.Random(int(q12(CUR["t"]) * 12) * 7 + hash(base) % 97)
    dx += rng.uniform(-2, 2); dy += rng.uniform(-2, 2)
    cw, ch = W / s, H / s
    x0 = cl(cx * big.width - cw/2 + dx / s, 0, big.width - cw)
    y0 = cl(cy * big.height - ch/2 + dy / s, 0, big.height - ch)
    return big.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)

# ---------------- look ----------------
VIGN = None
def look(img, t, scuro=0.0, vign=110):
    global VIGN
    if VIGN is None:
        y, x = np.ogrid[:H, :W]
        r = np.sqrt(((x - W/2)/(W/2))**2 + ((y - H/2)/(H/2))**2)
        v = np.zeros((H, W, 4), np.uint8); v[..., 0:3] = CALDO
        v[..., 3] = (np.clip((r - 0.65) / 0.8, 0, 1) ** 1.6 * 255).astype(np.uint8)
        VIGN = Image.fromarray(v, "RGBA")
    if scuro: img.alpha_composite(Image.new("RGBA", (W, H), (20, 10, 6, int(255 * scuro))))
    v = VIGN if vign >= 255 else VIGN.copy()
    if vign < 255: v.putalpha(VIGN.getchannel("A").point(lambda a: a * vign // 255))
    img.alpha_composite(v)
    return img

_sf = {}
def sfuma(img, alto=True, quota=0.28, forza=170, col=(40, 24, 14)):
    k = (alto, quota, forza)
    if k not in _sf:
        y = np.arange(H)
        g = np.clip((H*quota - y) / (H*quota), 0, 1) if alto else np.clip((y - H*quota) / (H*(1-quota)), 0, 1)
        a = np.zeros((H, W, 4), np.uint8); a[..., 0:3] = col; a[..., 3] = (g ** 1.2 * forza)[:, None].astype(np.uint8)
        _sf[k] = Image.fromarray(a, "RGBA")
    img.alpha_composite(_sf[k])

# ---------------- disegno ----------------
def incolla(img, L, x0, y0):
    cx0, cy0 = max(0, -x0), max(0, -y0)
    cx1, cy1 = min(L.width, W - x0), min(L.height, H - y0)
    if cx1 <= cx0 or cy1 <= cy0: return
    img.alpha_composite(L.crop((cx0, cy0, cx1, cy1)), (x0 + cx0, y0 + cy0))

def ruota_incolla(img, L, cx, cy, ang, scala=1.0, alpha=1.0):
    if alpha <= 0.01 or scala <= 0.02: return
    if scala != 1.0: L = L.resize((max(1, int(L.width*scala)), max(1, int(L.height*scala))), Image.BILINEAR)
    if ang: L = L.rotate(ang, Image.BICUBIC, expand=True)
    if alpha < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v*alpha)))
    incolla(img, L, int(cx - L.width/2), int(cy - L.height/2))

def T(img, xy, s, f, col, alpha=1.0, ombra=True, anc="mm", glow=0):
    if alpha <= 0.01 or not s: return
    tmp = ImageDraw.Draw(Image.new("L", (1, 1))); bx = tmp.textbbox(xy, s, font=f, anchor=anc)
    m = max(30, glow * 3) + 10; x0, y0 = int(bx[0]) - m, int(bx[1]) - m
    w, h = int(bx[2] - bx[0]) + 2*m, int(bx[3] - bx[1]) + 2*m
    loc = (xy[0] - x0, xy[1] - y0); L = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if ombra:
        S = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(S).text(loc, s, font=f, fill=(0, 0, 0, int(170*alpha)), anchor=anc)
        L.alpha_composite(S.filter(ImageFilter.GaussianBlur(8)), (0, 5))
    if glow:
        G = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(G).text(loc, s, font=f, fill=col + (int(230*alpha),), anchor=anc)
        G = G.filter(ImageFilter.GaussianBlur(glow)); L.alpha_composite(G); L.alpha_composite(G)
    ImageDraw.Draw(L).text(loc, s, font=f, fill=col + (int(255*alpha),), anchor=anc)
    incolla(img, L, x0, y0)

def rett(img, box, col, r=0, alpha=1.0, outline=None, w=0):
    if alpha <= 0.01: return
    x0, y0 = int(box[0]) - 2, int(box[1]) - 2
    L = Image.new("RGBA", (int(box[2]-box[0]) + 5, int(box[3]-box[1]) + 5), (0, 0, 0, 0))
    ImageDraw.Draw(L).rounded_rectangle((2, 2, box[2]-box[0]+2, box[3]-box[1]+2), r, fill=col + (int(255*alpha),) if col else None,
                                         outline=outline + (int(255*alpha),) if outline else None, width=w)
    incolla(img, L, x0, y0)

def lampo(img, a, col=(255, 246, 225)):
    if a > 0.01: img.alpha_composite(Image.new("RGBA", (W, H), col + (int(255*cl(a)),)))

def scossa(img, t, istanti, forza=8, dur=0.2):
    dx = dy = 0
    for s in istanti:
        if 0 <= t - s < dur:
            k = (1 - (t - s)/dur) * forza; dx += k * math.sin((t - s)*95); dy += k * math.cos((t - s)*71)
    if dx or dy:
        z = Image.new("RGBA", (W, H), (0, 0, 0, 255)); z.alpha_composite(img, (int(dx), int(dy))); return z
    return img

_imgs = {}
def IMG(path):
    if path not in _imgs: _imgs[path] = Image.open(path).convert("RGBA")
    return _imgs[path]

def logo(img, cx, cy, h, alpha=1.0):
    lg = IMG(A("logo", "logo-cisl-fp-padova-rovigo.png"))
    w = int(lg.width * h / lg.height); l = lg.resize((w, h), Image.LANCZOS); p = int(h * 0.24)
    rett(img, (cx - w/2 - p, cy - h/2 - p, cx + w/2 + p, cy + h/2 + p), BIANCO, r=int(h*0.28), alpha=alpha)
    if alpha < 1: l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(l, (int(cx - w/2), int(cy - h/2)))

# ---------------- cartellino da programma TV ----------------
def tratteggio(d, box, r, col, w=6, dash=22, gap=13):
    x0, y0, x1, y1 = box
    for (a, b, fisso, oriz) in [(x0 + r, x1 - r, y0, True), (x0 + r, x1 - r, y1, True), (y0 + r, y1 - r, x0, False), (y0 + r, y1 - r, x1, False)]:
        p = a
        while p < b:
            q = min(b, p + dash)
            d.line((p, fisso, q, fisso) if oriz else (fisso, p, fisso, q), fill=col, width=w); p = q + gap
    for (cx, cy, st) in [(x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90)]:
        d.arc((cx - r, cy - r, cx + r, cy + r), st + 15, st + 75, fill=col, width=w)

_card = {}
def card_img(righe, pad=(54, 30), sfondo=CREMA, bordo=TEAL, r=34, larg=None):
    """righe: lista di (testo, font, colore). Carta crema, bordo tratteggiato verde acqua, ombra morbida."""
    k = (tuple((s, f.path, f.size, c) for s, f, c in righe), sfondo, bordo, larg)
    if k in _card: return _card[k]
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    hs = [int(f.size * 1.22) for _, f, _ in righe]
    w = larg or int(max(d0.textlength(s, font=f) for s, f, _ in righe) + 2*pad[0])
    h = int(sum(hs) + 2*pad[1])
    L = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((34, 40, w + 34, h + 40), r, fill=(40, 20, 10, 120))
    L = L.filter(ImageFilter.GaussianBlur(9)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((30, 30, w + 30, h + 30), r, fill=sfondo + (255,))
    tratteggio(d, (44, 44, w + 16, h + 16), r - 12, bordo + (255,))
    y = 30 + pad[1]
    for (s, f, c), hh in zip(righe, hs):
        d.text((30 + w/2, y + hh/2), s, font=f, fill=c + (255,), anchor="mm"); y += hh
    _card[k] = L
    return L

def cartellino(img, t, t0, righe, cx, cy, ang=-3, alpha=1.0, uscita=None, **kw):
    p = pr(t, t0, 0.42)
    if p <= 0: return
    a = alpha * cl(p * 2.5)
    if uscita is not None: a *= 1 - pr(t, uscita, 0.25)
    ruota_incolla(img, card_img(righe, **kw), cx, cy, ang, scala=rimbalzo(p), alpha=a)

def C(testo, size=72, col=CIOCC, font=POP): return (testo, F(font, size), col)

# ---------------- timbro ----------------
_timb = {}
def timbro_img(testo, col, size):
    k = (testo, col, size)
    if k not in _timb:
        f = F(BLACK, size); lw = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(testo, font=f)
        w, h = int(lw + 110), int(size * 1.9)
        L = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); dd = ImageDraw.Draw(L); c = col + (245,)
        dd.rounded_rectangle((10, 10, w + 10, h + 10), 26, fill=CREMA + (150,), outline=c, width=14)
        dd.rounded_rectangle((32, 32, w - 12, h - 12), 16, outline=c, width=5)
        dd.text((10 + w/2, 10 + h/2 + size*0.04), testo, font=f, fill=c, anchor="mm")
        a = np.array(L.getchannel("A"), np.float32); a[np.random.default_rng(len(testo)).random(a.shape) < 0.05] *= 0.4
        L.putalpha(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))); _timb[k] = L
    return _timb[k]

def timbro(img, t, t0, testo, col=POMO, size=110, cx=W/2, cy=1080, ang=10):
    """Scala 2 -> 1 in 4 fotogrammi, poi briciole di plastilina."""
    if t < t0: return
    p = pr(t, t0, 4 / FPS); ruota_incolla(img, timbro_img(testo, col, size), cx, cy, ang, scala=2 - eio(p), alpha=0.4 + 0.6*p)
    q = pr(t, t0 + 0.1, 0.55)
    if 0 < q < 1:
        rng = random.Random(int(t0 * 100)); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for _ in range(22):
            ang_ = rng.uniform(0, 2*math.pi); v = rng.uniform(160, 460); r = rng.uniform(5, 12) * (1 - q)
            x = cx + math.cos(ang_) * (240 + v*q); y = cy + math.sin(ang_) * (110 + v*q*0.6) + 200*q*q
            d.ellipse((x-r, y-r, x+r, y+r), fill=col + (int(230*(1-q)),))
        img.alpha_composite(L)

# ---------------- particelle ----------------
def vapore(img, t, x0, x1, y0, n=18, seed=1, col=(255, 255, 255), forza=120, sale=260):
    rng = random.Random(seed); L = Image.new("RGBA", (W//2, H//2), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        ph = (t * rng.uniform(0.35, 0.6) + rng.random()) % 1.0
        x = rng.uniform(x0, x1) + 40 * math.sin(ph * 5 + i); y = y0 - ph * sale * rng.uniform(0.8, 1.3)
        r = (18 + 40 * ph) * rng.uniform(0.7, 1.2); a = int(forza * math.sin(ph * math.pi))
        d.ellipse(((x-r)/2, (y-r)/2, (x+r)/2, (y+r)/2), fill=col + (a,))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(9)).resize((W, H), Image.BILINEAR))

def scintille(img, t, box, n=22, seed=6, col=(255, 236, 160)):
    rng = random.Random(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        x = rng.uniform(box[0], box[2]); y = rng.uniform(box[1], box[3])
        a = max(0.0, math.sin(t * rng.uniform(2, 5) + i)); r = 4 + 18 * a; c = col + (int(240 * a),)
        d.line((x - r, y, x + r, y), fill=c, width=5); d.line((x, y - r, x, y + r), fill=c, width=5)
    img.alpha_composite(L)

def coriandoli(img, t, t0, n=46, seed=3):
    """Palline e vermicelli di plastilina che cadono, a scatti di 12 al secondo."""
    if t < t0: return
    tq = q12(t - t0); rng = random.Random(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        x = rng.uniform(30, W - 30) + 25 * math.sin(tq * 2 + i); v = rng.uniform(380, 640)
        y = -60 + tq * v - rng.uniform(0, 500)
        if y < -60 or y > H: continue
        c = [TEAL, POMO, ORO, SALVIA, CREMA][i % 5] + (255,); r = rng.uniform(9, 15)
        if i % 3: d.ellipse((x - r, y - r, x + r, y + r), fill=c)
        else:
            a = tq * 4 + i; dx, dy = 22 * math.cos(a), 22 * math.sin(a)
            d.line((x - dx, y - dy, x + dx, y + dy), fill=c, width=12)
    img.alpha_composite(L)

def cuori(img, t, n=16, seed=11):
    rng = random.Random(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        ph = (q12(t) * rng.uniform(0.25, 0.45) + rng.random()) % 1.0
        x = rng.uniform(80, W - 80) + 30 * math.sin(ph * 6 + i); y = 1500 - ph * 1200; s = rng.uniform(16, 28)
        a = int(240 * math.sin(ph * math.pi)); c = TEAL + (a,)
        d.ellipse((x - s, y - s*0.6, x, y + s*0.4), fill=c); d.ellipse((x, y - s*0.6, x + s, y + s*0.4), fill=c)
        d.polygon([(x - s*0.95, y), (x + s*0.95, y), (x, y + s*1.1)], fill=c)
    img.alpha_composite(L)

def luci_studio(img, t, accese):
    """Fari dello studio in alto che si accendono uno alla volta."""
    L = Image.new("RGBA", (W//2, H//2), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i, x in enumerate([140, 400, 680, 940]):
        a = pr(t, accese[i], 0.12)
        if a <= 0: continue
        fl = 0.85 + 0.15 * math.sin(t * 9 + i)
        d.ellipse(((x - 70)/2, (150 - 70)/2, (x + 70)/2, (150 + 70)/2), fill=(255, 240, 200, int(210 * a * fl)))
        d.polygon([(x/2 - 30, 75), (x/2 + 30, 75), (x/2 + 150, 520), (x/2 - 150, 520)], fill=(255, 236, 190, int(36 * a)))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR))

def sipario(img, p):
    if p <= 0: return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); w = int(W/2 * eio(p)) + 2
    for lato in (0, 1):
        x0 = 0 if lato == 0 else W - w
        d.rectangle((x0, 0, x0 + w, H), fill=(28, 120, 108, 255))
        for k in range(8):
            xx = x0 + (k + 0.5) * w / 8
            d.line((xx, 0, xx, H), fill=(18, 92, 82, 255), width=max(2, w // 22))
    img.alpha_composite(L)

# ======================= SCENE (t locale, d durata) =======================
def s01(t, d):
    img = kb("01-benvenuti", 1.0 + 0.05 * q12(t) / d, 0.5, 0.45)
    img = look(img, t, scuro=0.18 * (1 - pr(t, 0, 1.2)))
    luci_studio(img, t, [0.05, 0.3, 0.55, 0.8])
    sfuma(img, True, 0.32, 160)
    # cartellino del programma che cade dall'alto e rimbalza
    p = pr(t, 0.2, 0.55); y = -260 + (470 + 260) * eback(p, 2.2)
    if p > 0:
        ruota_incolla(img, card_img([C("LA RICETTA", 96), C("DEL CONCORSO", 96, TEAL)], r=60, pad=(70, 40)), W/2, y, -3 + 3*math.sin(t*1.7)*(1 - pr(t, 1, 2)))
    # 792 posti
    a = pr(t, 5.0, 0.4)
    if a > 0:
        n = int(round(792 * eo(pr(t, 5.05, 0.8))))
        cartellino(img, t, 5.0, [C(f"{n} posti", 88), C("Azienda Zero", 52, TEAL)], W/2, 820, ang=3)
    return img

def s02(t, d):
    img = kb("01-benvenuti", 1.06 + 0.06 * eio(q12(t) / d), 0.5 + 0.04 * eio(q12(t) / d), 0.5)
    img = look(img, t)
    luci_studio(img, 10, [0, 0, 0, 0]); sfuma(img, True, 0.3, 160)
    cartellino(img, t, 0.15, [C("Partiamo", 80), C("dagli errori…", 80, POMO)], W/2, 470, ang=-4 + 1.5*math.sin(t*2.2))
    return img

def scena_errore(base, n, titolo, stamp, stamp_t, t, d, extra=None, kbf=None, scuro=0.0, stamp_size=110, stamp_cy=1180):
    img = kbf(t) if kbf else kb(base, 1.0 + 0.06 * q12(t) / d, 0.5, 0.45)
    img = look(img, t, scuro=scuro)
    if extra: extra(img, t)
    sfuma(img, True, 0.3, 170)
    cartellino(img, t, 0.05, [C(f"ERRORE N. {n}", 50, POMO), C(titolo[0], 66), C(titolo[1], 66)], W/2, 440, ang=-3 if n % 2 else 3)
    timbro(img, t, stamp_t, stamp, size=stamp_size, cy=stamp_cy)
    return scossa(img, t, [stamp_t], 8)

def s03(t, d):
    def extra(img, t): vapore(img, t, 150, 520, 900, n=16, seed=3, forza=110)
    return scena_errore("02-minestrone-fotocopie", 1, ("Minestrone", "di fotocopie"), "INDIGESTO", 4.0, t, d, extra)

def s04(t, d):
    def extra(img, t):
        vapore(img, t, 350, 520, 780, n=8, seed=4, forza=80, sale=180)
        # contatore delle tazzine: 1, 2 ... 7
        ist = [(2.8, 1), (3.22, 2), (3.74, 7)]
        n = 0; t_last = None
        for (s, v) in ist:
            if t >= s: n, t_last = v, s
        if n:
            k = int(3 + 4 * eo(pr(t, 3.74, 0.3))) if n == 7 and t < 4.04 else n
            cartellino(img, t, 2.8, [C("tazzine", 40, TEAL)], W - 210, 760, ang=4, larg=280)
            p = pr(t, t_last, 0.25)
            ruota_incolla(img, card_img([C(f"{k}", 120, CIOCC)], larg=280, pad=(10, 0)), W - 210, 900, 4, scala=rimbalzo(max(0.6, p)))
            T(img, (W - 120, 820 - 60 * p), "+1", F(POP, 56), SALVIA, alpha=1 - p)
    def kbf(t):
        j = 4 * math.sin(q12(t) * 60) * pr(t, 3.5, 1.0)
        return kb("03-caffe-notturno", 1.04 + 0.05 * q12(t) / d, 0.5, 0.45, dx=j)
    return scena_errore("03-caffe-notturno", 2, ("Caffè ristretto", "dopo il notturno"), "LA CUOCA DORME", 4.6, t, d, extra, kbf, stamp_cy=980,
                        scuro=0.3 * pr(t, 4.4, 0.8), stamp_size=86)

def s05(t, d):
    boom = 3.06
    def kbf(t):
        v = 2 + 10 * pr(t, 0.5, 2.5) if t < boom else 0
        j = v * math.sin(q12(t) * 77); k = v * math.cos(q12(t) * 53)
        return kb("04-frullato-vocali", 1.04 + 0.05 * q12(t) / d, 0.5, 0.45, dx=j, dy=k)
    def extra(img, t):
        lampo(img, (1 - pr(t, boom, 0.35)) * 0.9 if t >= boom else 0)
        if t >= boom:   # schizzi colorati
            q = pr(t, boom, 0.8); rng = random.Random(5); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
            for i in range(34):
                a = rng.uniform(0, 2*math.pi); v = rng.uniform(300, 900); r = rng.uniform(10, 26) * (1 - 0.6*q)
                x = 380 + math.cos(a) * v * eo(q); y = 950 + math.sin(a) * v * eo(q) + 300 * q * q
                dd.ellipse((x-r, y-r, x+r, y+r), fill=[TEAL, POMO, ORO, (150, 110, 200)][i % 4] + (int(255 * (1 - q)),))
            img.alpha_composite(L)
    img = scena_errore("04-frullato-vocali", 3, ("Frullato di vocali", "e appunti sparsi"), "ESPLOSO", boom + 0.08, t, d, extra, kbf)
    return scossa(img, t, [boom], 16, 0.3)

def s06(t, d):
    img = kb("05-non-e-colpa-tua", 1.02 + 0.1 * eio(q12(t) / d), 0.42, 0.45)
    img = look(img, t, scuro=0.08)
    L = Image.new("RGBA", (W//4, H//4), (0, 0, 0, 0))     # luce calda che entra
    ImageDraw.Draw(L).ellipse((W//4*0.1, H//4*0.2, W//4*0.9, H//4*0.7), fill=(255, 200, 130, 40))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(30)).resize((W, H), Image.BILINEAR))
    sfuma(img, True, 0.3, 170)
    cartellino(img, t, 0.12, [C("Non è colpa", 70), C("della cuoca.", 70)], W/2, 430, ang=-2)
    cartellino(img, t, 1.56, [C("È la ricetta.", 84, POMO)], W/2, 640, ang=3)
    return img

def s07(t, d):
    img = kb("06-ingrediente-segreto", 1.0 + 0.06 * q12(t) / d, 0.5, 0.45)
    img = look(img, t)
    # raggi dorati dal barattolo
    a = eo(pr(t, 0.1, 0.6)); L = Image.new("RGBA", (W//4, H//4), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
    cx, cy = W//4 * 0.42, H//4 * 0.55
    for k in range(10):
        ang = k * math.pi / 5 + t * 0.4
        dd.polygon([(cx, cy), (cx + 420*math.cos(ang - 0.08), cy + 420*math.sin(ang - 0.08)), (cx + 420*math.cos(ang + 0.08), cy + 420*math.sin(ang + 0.08))],
                   fill=ORO + (int(50 * a),))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR))
    lampo(img, (1 - pr(t, 0.15, 0.4)) * 0.6 if t > 0.15 else 0, (255, 236, 170))
    scintille(img, t, (150, 700, 950, 1300), n=26, seed=7)
    sfuma(img, True, 0.3, 170)
    cartellino(img, t, 0.2, [C("L'INGREDIENTE", 78, CIOCC), C("SEGRETO", 96, (200, 140, 20))], W/2, 380, ang=-3, sfondo=(255, 238, 190), bordo=(214, 160, 40))
    b = eo(pr(t, 1.5, 0.45))
    if b > 0:
        cartellino(img, t, 1.45, [C("il corso di preparazione", 46, TEAL)], W/2, 590, ang=2)
        logo(img, W/2, 720, 84, alpha=b)
    return scossa(img, t, [0.2], 6)

def lista(img, tg):
    """Lista della spesa sul ricettario (scene 8 e 9): voci con spunta e contatori."""
    a = eo(pr(tg, 33.35, 0.4))
    if a <= 0: return
    x0, y0, x1, y1 = 70, 240, W - 70, 290 + 520 * eo(pr(tg, 33.35, 0.6))
    rett(img, (x0 + 8, y0 + 12, x1 + 8, y1 + 12), (40, 20, 10), r=30, alpha=0.35 * a)
    rett(img, (x0, y0, x1, y1), CREMA, r=30, alpha=a)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    tratteggio(d, (x0 + 14, y0 + 14, x1 - 14, y1 - 14), 20, TEAL + (int(255*a),))
    for k in range(5):     # righe del quaderno
        yy = y0 + 170 + k * 100
        if yy < y1 - 30: d.line((x0 + 50, yy, x1 - 50, yy), fill=(214, 196, 160, int(255*a)), width=3)
    img.alpha_composite(L)
    T(img, (W/2, y0 + 80), "LA LISTA DELLA SPESA", F(POP, 50), POMO, alpha=a, ombra=False)
    n24 = int(round(24 * eo(pr(tg, 33.45, 0.9)))); n430 = int(round(430 * eio(pr(tg, 36.95, 1.3))))
    voci = [(33.45, f"{n24} moduli di videolezioni", 34.7), (34.9, "24 dispense", 36.0),
            (36.95, f"{n430} simulazioni da 30 domande", 38.3), (38.6, "risposte spiegate", 39.6)]
    for i, (st, s, ok) in enumerate(voci):
        e = eo(pr(tg, st, 0.3))
        if e <= 0: continue
        yy = y0 + 160 + i * 100
        T(img, (x0 + 70 + (1 - e) * 30, yy - 8), s, F(POP, 44), CIOCC, alpha=e, ombra=False, anc="lb")
        c = pr(tg, ok, 0.2)
        if c > 0:
            cx_, cy_ = x1 - 95, yy - 32; s_ = rimbalzo(c)
            rett(img, (cx_ - 34*s_, cy_ - 34*s_, cx_ + 34*s_, cy_ + 34*s_), SALVIA, r=int(34*s_))
            T(img, (cx_, cy_ + 2), "✓", F(BLACK, int(48 * s_) + 1), BIANCO, ombra=False)

def s08(t, d):
    img = kb("07-ventiquattro-moduli", 1.0 + 0.04 * q12(t) / d, 0.5, 0.25)
    img = look(img, t)
    lista(img, 33.3 + t)
    return img

def s09(t, d):
    img = kb("08-simulazioni", 1.0 + 0.04 * q12(t) / d, 0.5, 0.25)
    img = look(img, t)
    tg = 36.85 + t
    lista(img, tg)
    for i, (s, st) in enumerate([("Sbagli", 40.3), ("Assaggi", 40.9), ("Correggi", 41.52)]):
        cartellino(img, tg, st, [C(s, 60, [POMO, (200, 140, 20), SALVIA][i])], 210 + i * 330, 1430, ang=[-5, 3, -2][i])
    return img

def s10(t, d):
    img = kb("09-quando-vuoi", 1.02 + 0.05 * q12(t) / d, 0.5, 0.5)
    img = look(img, t)
    scintille(img, t, (640, 500, 1000, 800), n=12, seed=10, col=(255, 250, 220))
    vapore(img, t, 330, 420, 1020, n=8, seed=9, forza=90, sale=200)
    sfuma(img, True, 0.3, 170)
    cartellino(img, t, 0.1, [C("Quando vuoi.", 84)], W/2, 380, ang=-3)
    cartellino(img, t, 1.5, [C("anche alle 3 di notte,", 52, TEAL), C("dopo il turno", 52, TEAL)], W/2, 570, ang=2)
    return img

def s11(t, d):
    img = kb("10-in-tantissimi", 1.04 - 0.04 * eio(q12(t) / d), 0.5, 0.35 + 0.25 * eio(q12(t) / d))
    img = look(img, t)
    cuori(img, t)
    sfuma(img, True, 0.3, 170)
    cartellino(img, t, 0.1, [C("In cucina", 64), C("siete già", 64), C("IN TANTISSIMI", 84, TEAL)], W/2, 470, ang=-3)
    return img

def s12(t, d):
    img = kb("11-piatto-pronto", 1.0 + 0.06 * q12(t) / d, 0.5, 0.55)
    img = look(img, t)
    # raggio di luce sul piatto quando si alza la campana
    a = eo(pr(t, 0.6, 0.6)); L = Image.new("RGBA", (W//4, H//4), (0, 0, 0, 0))
    ImageDraw.Draw(L).polygon([(W//8 - 30, 0), (W//8 + 30, 0), (W//8 + 110, H//4*0.75), (W//8 - 110, H//4*0.75)], fill=(255, 240, 200, int(60 * a)))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR))
    coriandoli(img, t, 0.9, n=36, seed=12)
    sfuma(img, True, 0.3, 170)
    cartellino(img, t, 0.15, [C("Il giorno della prova:", 56), C("piatto pronto!", 76, SALVIA)], W/2, 430, ang=-3)
    cartellino(img, t, 2.74, [C("E anche tu.", 90, POMO)], W/2, 680, ang=4)
    return img

def s13(t, d):
    img = kb("12-buon-appetito", 1.02, 0.5, 0.3)
    img = look(img, t, scuro=0.05)
    sfuma(img, True, 0.4, 190)
    a = eback(pr(t, 0.13, 0.5)); x = -300 + (285 + 300) * a
    if a > 0:
        ruota_incolla(img, card_img([C("GRATIS", 92, SALVIA), C("per gli iscritti", 38), C("CISL FP", 42, TEAL), C("Padova Rovigo", 42, TEAL)], larg=470, pad=(20, 28)), x, 520, -3)
    b = eback(pr(t, 2.95, 0.5)); x2 = W + 300 - (W + 300 - 795) * b
    if b > 0:
        ruota_incolla(img, card_img([C("70 €", 92, POMO), C("per i non iscritti", 38), C("+ delega", 42, CIOCC), C("speciale*", 42, CIOCC)], larg=470, pad=(20, 28)), x2, 520, 3)
    cartellino(img, t, 5.59, [C("*una volta sola, senza rinnovi", 44, TEAL)], W/2, 830, ang=-2)
    return img

def s14(t, d):
    img = kb("12-buon-appetito", 1.02, 0.5, 0.55)
    img = look(img, t, scuro=0.12)
    sfuma(img, True, 0.45, 200)
    cartellino(img, t, 0.1, [C("Prenota in 1 minuto", 70)], W/2, 330, ang=-2)
    a = eback(pr(t, 0.25, 0.5)); s = 1 + 0.04 * math.sin(t * 2 * math.pi * 1.0)
    if a > 0:
        qr = IMG(A("qr", "qr-corso.png")); sz = int(380 * cl(a) * s); cx, cy = W/2, 690
        rett(img, (cx - sz/2 - 30, cy - sz/2 - 30, cx + sz/2 + 30, cy + sz/2 + 30), CREMA, r=34, outline=TEAL, w=6)
        img.alpha_composite(qr.resize((sz, sz), Image.NEAREST), (int(cx - sz/2), int(cy - sz/2)))
    c = eback(pr(t, 0.7, 0.45))
    if c > 0:
        rett(img, (W/2 - 400, 950, W/2 + 400, 1040), TEAL, r=45, alpha=cl(c))
        T(img, (W/2, 995), "bit.ly/corso-infermieri-cislfp", F(XBOLD, 44), BIANCO, alpha=cl(c), ombra=False)
    cartellino(img, t, 2.0, [C("Buon appetito…", 64, CIOCC), C("e buono studio!", 64, POMO)], W/2, 1200, ang=-3)
    f = eo(pr(t, 4.05, 0.5))
    if f > 0:
        logo(img, W/2, 1390, 88, alpha=f)
        T(img, (W/2, 1510), "Poche promesse, molti fatti.", F(POP, 48), CREMA, alpha=eo(pr(t, 5.8, 0.4)))
    coriandoli(img, t, 1.95, n=50, seed=14)
    sipario(img, pr(t, d - 0.85, 0.85))
    return img

FUNZ = {k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit() and len(k) == 3}

def didascalia(img, s, tl, du):
    a = min(pr(tl, 0, 0.12), 1 - pr(tl, du - 0.12, 0.12))
    if a <= 0 or not s: return
    f = F(XBOLD, 44); d = ImageDraw.Draw(img); righe, cur = [], ""
    for w in s.split():
        if d.textlength((cur + " " + w).strip(), font=f) <= 940: cur = (cur + " " + w).strip()
        else: righe.append(cur); cur = w
    righe.append(cur)
    L = Image.new("RGBA", (W, 160), (0, 0, 0, int(140 * a))); img.alpha_composite(L, (0, 1600))
    y0 = 1680 - (len(righe) - 1) * 28
    for i, r in enumerate(righe): T(img, (W/2, y0 + i*56), r, f, BIANCO, alpha=a, ombra=False)

def frame(TM, tg, didas=True):
    SC = TM["scene"]
    for i, sc in enumerate(SC):
        st, du = sc["inizio"], sc["durata"]
        if st <= tg < st + du or i == len(SC) - 1:
            tl = tg - st; CUR["scena"], CUR["t"] = sc["nome"], tl; img = FUNZ[sc["nome"]](tl, du)
            if i > 0 and tl < 0.2 and sc["nome"] not in ("s09",):
                p = SC[i-1]; CUR["scena"], CUR["t"] = p["nome"], p["durata"] - 0.001
                prev = FUNZ[p["nome"]](p["durata"] - 0.001, p["durata"]); CUR["scena"], CUR["t"] = sc["nome"], tl
                k = eio(tl / 0.2)
                # "macchia di plastilina" che si allarga e scopre la scena dopo
                m = Image.new("L", (W//4, H//4), 0); r = k * 700 / 4
                ImageDraw.Draw(m).ellipse((W//8 - r, H//8 - r*1.1, W//8 + r, H//8 + r*1.1), fill=255)
                m = m.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)
                prev.paste(img, (0, 0), m); img = prev
            break
    if didas:
        for c in TM["didascalie"]:
            if c["da"] <= tg < c["a"]:
                didascalia(img, c["testo"], tg - c["da"], c["a"] - c["da"]); break
    return img

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--uscita", default=os.path.join(LAV, "video-solo.mp4"))
    ap.add_argument("--anteprima", action="store_true"); ap.add_argument("--senza-didascalie", action="store_true")
    ap.add_argument("--istanti"); ap.add_argument("--parte")
    o = ap.parse_args()
    TM = json.load(open(os.path.join(BASE, "tempi.json"), encoding="utf-8")); durata = TM["durata"]
    out = os.path.join(LAV, "anteprime"); os.makedirs(out, exist_ok=True)
    if o.anteprima or o.istanti:
        ist = [float(x) for x in o.istanti.split(",")] if o.istanti else [sc["inizio"] + sc["durata"] * 0.85 for sc in TM["scene"]]
        for x in ist: frame(TM, x, not o.senza_didascalie).convert("RGB").save(os.path.join(out, f"t{x:06.2f}.jpg"), quality=82)
        print("Fotogrammi in", out); return
    n = int(round(durata * FPS)); f0, f1 = 0, n
    if o.parte:
        k, tot = map(int, o.parte.split("/")); f0, f1 = n * (k-1) // tot, n * k // tot
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", o.uscita]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame(TM, f / FPS, not o.senza_didascalie).convert("RGB").tobytes())
        if f % 150 == 0: print(f"{f}/{f1}", file=sys.stderr, flush=True)
    p.stdin.close(); p.wait(); print("Fatto:", o.uscita)

if __name__ == "__main__":
    main()
