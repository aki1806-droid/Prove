#!/usr/bin/env python3
"""
«Infermieri: The Game» — CISL FP Padova Rovigo
Video verticale 1080x1920, 30 fps: videogioco arcade in pixel art con Sara e Marco (clip Heygen 2 delle immagini del kit).

Uso (dalla cartella progetti/infermieri-the-game):
    python3 codice/render_game.py --anteprima
    python3 codice/render_game.py --istanti 1.0,10.3
    python3 codice/render_game.py --parte 1/4 --uscita lavoro/p1.mp4
Tempi nel tempo FINALE (voce 1,08x con le pause inserite: vedi tempi.json).
Motore derivato da lucia-simpatica/codice/render_lucia.py.
"""
import argparse, json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(BASE, "kit", "Kit-video-Infermieri-The-Game")
LAV = os.path.join(BASE, "lavoro")
A = lambda *p: os.path.join(KIT, "assets", *p)
IM = lambda n: os.path.join(KIT, "immagini", n)
W, H, FPS = 1080, 1920, 30

VERDE = (16, 62, 56); VERDE2 = (22, 76, 66); LIME = (216, 230, 174); CREMA = (247, 246, 240); AMBRA = (242, 184, 75)
ROSSO = (226, 59, 59); PU = (95, 227, 107); BIANCO = (255, 255, 255); NERO = (0, 0, 0)

PS, BLACK, XBOLD = "PressStart2P-Regular.ttf", "Inter-Black.otf", "Inter-ExtraBold.otf"
_f = {}
def F(nome, size):
    k = (nome, size)
    if k not in _f: _f[k] = ImageFont.truetype(A("font", nome), size)
    return _f[k]

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
def eio(t): t = cl(t); return 3*t*t - 2*t*t*t
def eback(t, s=1.9): t = cl(t) - 1; return t*t*((s+1)*t + s) + 1
def pr(t, a, d): return cl((t - a) / d)
def blink(t, hz=2.5): return (t * hz) % 1 < 0.6

# ---------------- clip e inquadrature (pixel netti: nearest neighbor) ----------------
EXTRA = 1.12
CLIPDIR = os.path.join(LAV, "clip")
CUR = {"scena": None, "t": 0.0}
OFFSET = {("11-premi-start", "s13"): 7.35, ("11-premi-start", "s14"): 10.95}
PINGPONG = {"11-premi-start": 192, "07-level-up": 192}
_cov, _clipf = {}, {}
def clip_frame(base):
    d = os.path.join(CLIPDIR, base)
    if base not in _clipf: _clipf[base] = sorted(os.listdir(d)) if os.path.isdir(d) else []
    fr = _clipf[base]
    if not fr: return None
    ct = max(0.0, CUR["t"] + OFFSET.get((base, CUR["scena"]), 0.0))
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
        _cov[src] = im.resize((int(im.width * s), int(im.height * s)), Image.NEAREST)
    return _cov[src]

def kb(base, z, cx=0.5, cy=0.5, dx=0, dy=0):
    big = copertura(base); s = z / EXTRA
    cw, ch = W / s, H / s
    x0 = cl(cx * big.width - cw/2 + dx / s, 0, big.width - cw)
    y0 = cl(cy * big.height - ch/2 + dy / s, 0, big.height - ch)
    return big.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.NEAREST)

# ---------------- CRT ----------------
SCAN = VIGN = None
def crt(img, t):
    global SCAN, VIGN
    if SCAN is None:
        a = np.zeros((H, W, 4), np.uint8); a[1::4, :, 3] = 20; a[2::4, :, 3] = 20     # righe al ~7%
        SCAN = Image.fromarray(a, "RGBA")
        y, x = np.ogrid[:H, :W]; r = np.sqrt(((x - W/2)/(W/2))**2 + ((y - H/2)/(H/2))**2)
        v = np.zeros((H, W, 4), np.uint8); v[..., 3] = (np.clip((r - 0.7) / 0.7, 0, 1) ** 1.5 * 200).astype(np.uint8)
        VIGN = Image.fromarray(v, "RGBA")
    img.alpha_composite(SCAN); img.alpha_composite(VIGN)
    if (int(t * 30) % 7) == 0: img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 5)))   # sfarfallio
    return img

def crt_on(img, p):
    """Accensione: una riga bianca che si apre in verticale."""
    if p >= 1: return img
    out = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    if p < 0.35:
        w = int(W * eo(p / 0.35)); hh = 6
        ImageDraw.Draw(out).rectangle((W/2 - w/2, H/2 - hh, W/2 + w/2, H/2 + hh), fill=BIANCO + (255,))
        return out
    q = eo((p - 0.35) / 0.65); hh = max(8, int(H * q))
    sq = img.resize((W, hh), Image.NEAREST); out.alpha_composite(sq, (0, H//2 - hh//2))
    out.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(200 * (1 - q)))))
    return out

def crt_off(img, p):
    """Spegnimento: l'immagine si schiaccia in una riga, poi in un punto."""
    if p <= 0: return img
    out = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    if p < 0.55:
        q = eio(p / 0.55); hh = max(6, int(H * (1 - q)))
        sq = img.resize((W, hh), Image.NEAREST)
        sq.alpha_composite(Image.new("RGBA", sq.size, (255, 255, 255, int(230 * q))))
        out.alpha_composite(sq, (0, H//2 - hh//2))
    elif p < 0.9:
        q = eio((p - 0.55) / 0.35); w = max(8, int(W * (1 - q)))
        ImageDraw.Draw(out).rectangle((W/2 - w/2, H/2 - 4, W/2 + w/2, H/2 + 4), fill=BIANCO + (255,))
    else:
        r = 10 * (1 - (p - 0.9) / 0.1); ImageDraw.Draw(out).ellipse((W/2 - r, H/2 - r, W/2 + r, H/2 + r), fill=BIANCO + (255,))
    return out

# ---------------- disegno pixel ----------------
def incolla(img, L, x0, y0):
    cx0, cy0 = max(0, -x0), max(0, -y0)
    cx1, cy1 = min(L.width, W - x0), min(L.height, H - y0)
    if cx1 <= cx0 or cy1 <= cy0: return
    img.alpha_composite(L.crop((cx0, cy0, cx1, cy1)), (x0 + cx0, y0 + cy0))

def PT(img, xy, s, size, col, alpha=1.0, anc="m", n=None, ombra=4, scala=1.0):
    """Scritta Press Start 2P con ombra netta di 4 px. n = lettere visibili (macchina da scrivere). anc: l, m, r."""
    if alpha <= 0.01 or not s: return
    f = F(PS, size); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    w = d0.textlength(s, font=f); vis = s if n is None else s[:max(0, int(n))]
    if not vis: return
    x = xy[0] - (w/2 if anc == "m" else (w if anc == "r" else 0)); y = xy[1] - size/2
    L = Image.new("RGBA", (int(w) + ombra + 8, size + ombra + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if ombra: d.text((4 + ombra, 4 + ombra), vis, font=f, fill=(0, 0, 0, int(255 * alpha)))
    d.text((4, 4), vis, font=f, fill=col + (int(255 * alpha),))
    if scala != 1.0:
        L = L.resize((max(1, int(L.width * scala)), max(1, int(L.height * scala))), Image.NEAREST)
        incolla(img, L, int(xy[0] - L.width/2), int(xy[1] - L.height/2)); return
    incolla(img, L, int(x) - 4, int(y) - 4)

def scrivi(t, t0, s, cps=26): return (t - t0) * cps if t >= t0 else -1     # lettere visibili

def box(img, b, col=VERDE, alpha=0.88, bordo=LIME, w=6):
    if alpha <= 0.01: return
    L = Image.new("RGBA", (int(b[2]-b[0]) + 1, int(b[3]-b[1]) + 1), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle((0, 0, L.width - 1, L.height - 1), fill=col + (int(255*alpha),))
    if bordo:
        for k in range(w): d.rectangle((k, k, L.width - 1 - k, L.height - 1 - k), outline=bordo + (int(255*alpha),))
        d.rectangle((w + 6, w + 6, L.width - 7 - w, L.height - 7 - w), outline=(0, 0, 0, int(120*alpha)), width=4)
    incolla(img, L, int(b[0]), int(b[1]))

CUORE = ["0110110", "1111111", "1111111", "0111110", "0011100", "0001000"]
FRECCIA = ["1111111", "0111110", "0011100", "0001000"]
PLAY = ["1000", "1100", "1110", "1111", "1110", "1100", "1000"]
SPUNTA = ["0000001", "0000011", "1000110", "1101100", "0111000", "0010000"]
LUNA = ["00111", "01110", "11100", "11100", "11100", "01110", "00111"]
def sprite(img, mappa, cx, cy, px, col, alpha=1.0, ombra=True):
    h = len(mappa); w = len(mappa[0])
    L = Image.new("RGBA", (w*px + 6, h*px + 6), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for j, riga in enumerate(mappa):
        for i, c in enumerate(riga):
            if c == "1":
                if ombra: d.rectangle((i*px + 4, j*px + 4, i*px + px + 3, j*px + px + 3), fill=(0, 0, 0, int(255*alpha)))
                d.rectangle((i*px, j*px, i*px + px - 1, j*px + px - 1), fill=col + (int(255*alpha),))
    incolla(img, L, int(cx - w*px/2), int(cy - h*px/2))

def barra(img, x, y, w, h, frac, col, alpha=1.0, etichetta=None):
    box(img, (x, y, x + w, y + h), NERO, alpha * 0.9, LIME, 4)
    n = 16; seg = (w - 20) / n
    for i in range(int(n * cl(frac) + 0.0001)):
        ImageDraw.Draw(img).rectangle((x + 10 + i*seg, y + 10, x + 10 + (i+1)*seg - 4, y + h - 10), fill=col + (int(255*alpha),))
    if etichetta: PT(img, (x, y - 26), etichetta, 24, CREMA, alpha, anc="l")

def lampo(img, a, col=BIANCO):
    if a > 0.01: img.alpha_composite(Image.new("RGBA", (W, H), col + (int(255*cl(a)),)))

def scossa(img, t, istanti, forza=18, dur=0.35):
    dx = dy = 0
    for s in istanti:
        if 0 <= t - s < dur:
            k = (1 - (t - s)/dur) * forza; dx += k * math.sin((t - s)*90); dy += k * math.cos((t - s)*70)
    if dx or dy:
        z = Image.new("RGBA", (W, H), (0, 0, 0, 255)); z.alpha_composite(img, (int(dx) // 4 * 4, int(dy) // 4 * 4)); return z
    return img

def desatura(img, k):
    if k <= 0: return img
    g = ImageOps.grayscale(img.convert("RGB")).convert("RGBA")
    g = Image.blend(g, Image.new("RGBA", (W, H), (40, 20, 20, 255)), 0.25)
    return Image.blend(img, g, cl(k))

_imgs = {}
def IMG(path):
    if path not in _imgs: _imgs[path] = Image.open(path).convert("RGBA")
    return _imgs[path]

def logo(img, cx, cy, h, alpha=1.0):
    lg = IMG(A("logo", "logo-cisl-fp-padova-rovigo.png"))
    w = int(lg.width * h / lg.height); l = lg.resize((w, h), Image.LANCZOS); p = int(h * 0.24)
    box(img, (cx - w/2 - p, cy - h/2 - p, cx + w/2 + p, cy + h/2 + p), BIANCO, alpha, LIME, 6)
    if alpha < 1: l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(l, (int(cx - w/2), int(cy - h/2)))

def hud(img, t, cuori=3, punti=0, alpha=1.0):
    for i in range(3):
        sprite(img, CUORE, 70 + i*70, 290, 8, ROSSO if i < cuori else (70, 70, 70), alpha)
    PT(img, (W - 50, 280), "SCORE", 24, LIME, alpha, anc="r")
    PT(img, (W - 50, 318), f"{int(punti):06d}", 32, CREMA, alpha, anc="r")

def game_over(img, t, t0):
    """GAME OVER rosso lampeggiante, schermo grigio e scossa."""
    if t < t0: return img
    img = desatura(img, eo(pr(t, t0, 0.25)) * 0.85)
    if blink(t - t0, 3) or t - t0 < 0.4:
        p = eback(pr(t, t0, 0.3))
        PT(img, (W/2, 900), "GAME", 96, ROSSO, scala=0.5 + 0.5*cl(p), ombra=8)
        PT(img, (W/2, 1020), "OVER", 96, ROSSO, scala=0.5 + 0.5*cl(p), ombra=8)
    return scossa(img, t, [t0], 20)

def livello(img, t, n, r1, r2=None):
    a = eo(pr(t, 0.05, 0.25))
    box(img, (60, 380, W - 60, 560 if r2 else 500), VERDE, 0.85 * a)
    PT(img, (W/2, 430), f"LIVELLO {n}", 48, AMBRA, a, n=scrivi(t, 0.1, f"LIVELLO {n}"))
    PT(img, (W/2, 480), r1, 32, CREMA, a, n=scrivi(t, 0.4, r1, 34))
    if r2: PT(img, (W/2, 520), r2, 32, CREMA, a, n=scrivi(t, 0.4 + len(r1)/34, r2, 34))

def pioggia(img, t, col=(120, 200, 180), n=60, seed=5, v=700):
    rng = random.Random(seed); d = ImageDraw.Draw(img)
    for i in range(n):
        x = int(rng.uniform(0, W) // 8 * 8); y = int((rng.uniform(0, H) + t * v * rng.uniform(0.6, 1.3)) % H) // 8 * 8
        d.rectangle((x, y, x + 7, y + 23), fill=col + (110,))

def monete(img, t, t0, cx=W/2, cy=1150, n=26, seed=7):
    if t < t0: return
    q = t - t0; rng = random.Random(seed); d = ImageDraw.Draw(img)
    for i in range(n):
        vx = rng.uniform(-520, 520); vy = rng.uniform(-1500, -800); tt = q - rng.uniform(0, 0.4)
        if tt < 0: continue
        x = cx + vx * tt; y = cy + vy * tt + 1600 * tt * tt
        if y > H: continue
        x, y = int(x) // 4 * 4, int(y) // 4 * 4; w = 14 * abs(math.cos(tt * 8 + i)) + 4
        d.rectangle((x - w, y - 18, x + w, y + 18), fill=AMBRA + (255,)); d.rectangle((x - w/3, y - 10, x + w/3, y + 10), fill=(255, 230, 150, 255))

def bolle(img, t, box_, n=14, seed=4):
    rng = random.Random(seed); d = ImageDraw.Draw(img)
    for i in range(n):
        ph = (t * rng.uniform(0.5, 0.9) + rng.random()) % 1.0
        x = rng.uniform(box_[0], box_[2]); y = box_[3] - ph * (box_[3] - box_[1]); r = int(8 + 14 * ph) // 4 * 4
        if ph > 0.92: d.rectangle((x - r - 8, y - 4, x + r + 8, y + 4), fill=LIME + (160,))
        else: d.rectangle((x - r, y - r, x + r, y + r), outline=LIME + (200,), width=4)

def stelline(img, t, box_, n=16, seed=8, col=(255, 240, 180)):
    rng = random.Random(seed); d = ImageDraw.Draw(img)
    for i in range(n):
        x = int(rng.uniform(box_[0], box_[2])) // 4 * 4; y = int(rng.uniform(box_[1], box_[3])) // 4 * 4
        a = max(0.0, math.sin(t * rng.uniform(2, 5) + i))
        if a > 0.3:
            s = 4 + int(8 * a) // 4 * 4; c = col + (int(255 * a),)
            d.rectangle((x - s, y - 2, x + s, y + 2), fill=c); d.rectangle((x - 2, y - s, x + 2, y + s), fill=c)

# ======================= SCENE =======================
def s01(t, d):
    img = kb("01-titolo-la-coda", 1.0 + 0.06 * t / d, 0.5, 0.5)
    img = crt(img, t)
    hud(img, t, 3, 0, eo(pr(t, 0.5, 0.2)))
    p = pr(t, 0.45, 0.6); y = -200 + (480 + 200) * eback(p, 2.4)
    if p > 0:
        box(img, (60, y - 130, W - 60, y + 120), VERDE, 0.9)
        PT(img, (W/2, y - 50), "INFERMIERI:", 64, CREMA)
        PT(img, (W/2, y + 50), "THE GAME", 96, AMBRA, ombra=6)
    n = int(round(792 * eo(pr(t, 1.7, 0.8))))
    a = eo(pr(t, 1.65, 0.2))
    if a > 0:
        box(img, (240, 700, W - 240, 800), NERO, 0.75 * a, AMBRA, 4)
        PT(img, (W/2, 752), f"POSTI {n:03d}", 48, AMBRA, a)
    s1 = "GIOCATORI IN CODA:"
    if t > 3.3:
        PT(img, (W/2, 880), s1, 32, CREMA, n=scrivi(t, 3.35, s1, 30))
        PT(img, (W/2, 940), "MIGLIAIA", 48, ROSSO, scala=0.6 + 0.4 * eback(pr(t, 4.4, 0.3)) if t > 4.4 else 0.01, alpha=1 if t > 4.4 else 0)
    return crt_on(img, pr(t, 0, 0.45))

def s02(t, d):
    img = kb("00-selezione-personaggi", 1.0, 0.5, 0.5)
    img = crt(img, t)
    hud(img, t, 3, 0)
    s = "SCEGLI IL TUO"; PT(img, (W/2, 430), s, 48, CREMA, n=scrivi(t, 0.05, s, 30))
    PT(img, (W/2, 500), "INFERMIERE", 64, AMBRA, n=scrivi(t, 0.4, "INFERMIERE", 22))
    for x, lab in [(370, "P1 SARA"), (720, "P2 MARCO")]:
        PT(img, (x, 650), lab, 32, LIME, eo(pr(t, 0.6, 0.2)))
    sel = 370 if t < 0.95 else 720
    if t > 0.4 and blink(t, 4):
        sprite(img, FRECCIA, sel, 590 + 6 * math.sin(t * 12), 8, AMBRA)
    if t > 1.3:
        PT(img, (W/2, 1150), "SELECTED!", 48, PU, scala=0.6 + 0.4 * eback(pr(t, 1.3, 0.25)))
    return img

def s03(t, d):
    go = 2.83
    img = kb("02-livello-1-fotocopie", 1.06, 0.42 + 0.12 * t / d, 0.5)
    img = crt(img, t); hud(img, t, 3, 1200 * pr(t, 0.5, 2))
    livello(img, t, 1, "IL LABIRINTO", "DELLE FOTOCOPIE")
    return game_over(img, t, go)

def s04(t, d):
    go = 4.77
    img = kb("03-livello-2-notte-infinita", 1.02 + 0.05 * t / d, 0.5, 0.5)
    img = crt(img, t); hud(img, t, 3, 1200 + 600 * pr(t, 0.5, 3))
    livello(img, t, 2, "LA NOTTE INFINITA")
    en = eo(pr(t, 2.3, 0.5)) * (1 - eio(pr(t, 3.8, 0.9)))
    if t > 2.2: barra(img, 240, 680, 600, 64, en, PU if en > 0.35 else ROSSO, etichetta="ENERGIA")
    return game_over(img, t, go)

def s05(t, d):
    go = 2.4
    img = kb("04-livello-3-palude-vocali", 1.02 + 0.05 * t / d, 0.5, 0.55)
    img = crt(img, t); hud(img, t, 3, 1800 + 400 * pr(t, 0.3, 2))
    bolle(img, t, (60, 1100, W - 60, 1500))
    livello(img, t, 3, "LA PALUDE DEI VOCALI")
    n = int(312 * eio(pr(t, 0.6, 1.6)))
    if t > 0.6:
        box(img, (W - 330, 640, W - 70, 760), ROSSO, 0.95, CREMA, 4)
        PT(img, (W - 200, 700), f"{n:03d}", 48, BIANCO)
        PT(img, (W - 200, 800), "VOCALI", 24, CREMA)
    return game_over(img, t, go)

def s06(t, d):
    img = kb("05-game-over", 1.0 + 0.06 * t / d, 0.5, 0.5)
    img = desatura(img, 0.35)
    pioggia(img, t)
    img = crt(img, t)
    spenti = [0.2, 0.5, 0.85]
    for i in range(3):
        on = t < spenti[i]; f = pr(t, spenti[i], 0.2)
        if not on and blink(t - spenti[i], 8) and f < 1: on = True
        sprite(img, CUORE, 360 + i*180, 450, 20, ROSSO if on else (60, 60, 60))
    if t > 1.5:
        PT(img, (W/2, 700), "CONTINUE?", 64, AMBRA)
        k = 9 - int((t - 1.6) / 0.8) if t > 1.6 else 9
        PT(img, (W/2, 830), str(max(6, k)), 96, CREMA, ombra=6)
    if t > 3.1:
        s = "PROBLEMA: EQUIPAGGIAMENTO"; PT(img, (W/2, 1000), s, 32, LIME, n=scrivi(t, 3.15, s, 30))
    return img

def s07(t, d):
    img = kb("06-power-up", 1.0 + 0.05 * t / d, 0.5, 0.5)
    img = crt(img, t)
    monete(img, t, 0.15)
    hud(img, t, 3, 2200 + 5000 * eo(pr(t, 0.3, 1.2)))
    if 0.12 <= t < 0.12 + 2/30: lampo(img, 1.0)
    p = eback(pr(t, 0.12, 0.35))
    if p > 0 and (t < 1.2 or blink(t, 3)): PT(img, (W/2, 460), "POWER-UP!", 96, PU, scala=0.5 + 0.5*cl(p), ombra=8)
    b = eo(pr(t, 1.32, 0.5))
    if b > 0:
        logo(img, W/2, 760 - 60 * b, 96, alpha=b)
        s = "IL CORSO DI PREPARAZIONE"; PT(img, (W/2, 600 - 60 * b), s, 32, CREMA, b, n=scrivi(t, 1.32, s, 36))
    return scossa(img, t, [0.12], 22)

def s08(t, d):
    img = kb("07-level-up", 1.0 + 0.04 * t / d, 0.5, 0.5)
    img = crt(img, t)
    stelline(img, t, (80, 600, W - 80, 1500))
    sc = 7200 + 24 * 50 * eo(pr(t, 0.1, 1.0)) + 430 * 40 * eio(pr(t, 3.32, 1.3))
    hud(img, t, 3, sc)
    if blink(t, 2): PT(img, (W/2, 420), "LEVEL UP!", 64, PU, ombra=6)
    a1 = eo(pr(t, 0.1, 0.2)); n1 = int(round(24 * eo(pr(t, 0.1, 1.0))))
    if a1 > 0:
        box(img, (70, 500, 520, 760), NERO, 0.8 * a1, LIME, 4)
        PT(img, (295, 590), f"{n1:02d}", 96, AMBRA, a1, ombra=6); PT(img, (295, 700), "LIVELLI", 32, CREMA, a1)
    a2 = eo(pr(t, 3.32, 0.2)); n2 = int(round(430 * eio(pr(t, 3.32, 1.3))))
    if a2 > 0:
        box(img, (560, 500, W - 70, 760), NERO, 0.8 * a2, LIME, 4)
        PT(img, (W - 295, 590), f"{n2:03d}", 96, AMBRA, a2, ombra=6); PT(img, (W - 295, 700), "SIMULAZIONI", 24, CREMA, a2)
    if t > 0.9: PT(img, (295, 800), "+ DISPENSE", 24, LIME, eo(pr(t, 2.0, 0.3)))
    if t > 3.9: PT(img, (W - 295, 800), "DA 30 DOMANDE", 24, LIME, eo(pr(t, 4.0, 0.3)))
    if t > 5.7:
        box(img, (70, 1200, W - 70, 1360), VERDE, 0.88)
        s1, s2 = "OGNI ERRORE =", "MOSSA GIUSTA"
        PT(img, (W/2, 1250), s1, 40, CREMA, n=scrivi(t, 5.76, s1, 30))
        PT(img, (W/2, 1315), s2, 40, PU, n=scrivi(t, 5.76 + len(s1)/30, s2, 30))
    return img

def s09(t, d):
    img = kb("08-quando-vuoi-notte", 1.02 + 0.05 * t / d, 0.5, 0.5)
    img = crt(img, t)
    stelline(img, t, (80, 260, W - 80, 700), n=10, seed=9)
    hud(img, t, 3, 24400)
    box(img, (60, 380, W - 60, 560), VERDE, 0.85)
    sprite(img, LUNA, 130, 470, 10, AMBRA)
    s1, s2 = "SI GIOCA", "QUANDO VUOI"
    PT(img, (W/2 + 40, 430), s1, 40, CREMA, n=scrivi(t, 0.05, s1, 30))
    PT(img, (W/2 + 40, 500), s2, 40, AMBRA, n=scrivi(t, 0.35, s2, 30))
    if t > 1.15:
        s3 = "ANCHE DOPO IL NOTTURNO"; box(img, (100, 600, W - 100, 680), NERO, 0.75, LIME, 4)
        PT(img, (W/2, 642), s3, 32, LIME, n=scrivi(t, 1.17, s3, 32))
    return img

def s10(t, d):
    img = kb("09-multigiocatore", 1.06, 0.42 + 0.14 * t / d, 0.5)
    img = crt(img, t); hud(img, t, 3, 24400 + 9000 * pr(t, 1.5, 1.5))
    box(img, (60, 380, W - 60, 560), VERDE, 0.85)
    PT(img, (W/2, 430), "MODALITÀ", 48, AMBRA, n=scrivi(t, 0.04, "MODALITÀ", 24))
    PT(img, (W/2, 505), "MULTIGIOCATORE", 48, CREMA, n=scrivi(t, 0.35, "MULTIGIOCATORE", 30))
    if t > 1.5:
        PT(img, (W/2, 640), "IN TANTISSIMI", 40, PU, scala=0.6 + 0.4 * eback(pr(t, 1.52, 0.3)))
        PT(img, (W/2, 705), "GIÀ IN PARTITA", 32, CREMA, eo(pr(t, 1.8, 0.2)))
    for i, s in enumerate(["P3", "P4", "P5", "P6"]):
        a = pr(t, 1.6 + i * 0.3, 0.1)
        if a > 0:
            x = 210 + i * 220; box(img, (x - 80, 780, x + 80, 860), NERO, 0.8, PU, 4)
            PT(img, (x, 822), s, 32, PU)
    return img

def s11(t, d):
    img = kb("10-boss-finale", 1.0 + 0.08 * eio(t / d), 0.5, 0.55, dx=10 * math.sin(t * 3))
    # luce dorata dietro Sara e Marco
    L = Image.new("RGBA", (W // 8, H // 8), (0, 0, 0, 0))
    ImageDraw.Draw(L).ellipse((W // 8 * 0.2, H // 8 * 0.62, W // 8 * 0.8, H // 8 * 0.95), fill=AMBRA + (int(90 * eo(pr(t, 2.0, 0.6))),))
    img.alpha_composite(L.resize((W, H), Image.NEAREST).filter(ImageFilter.GaussianBlur(30)))
    img = crt(img, t)
    a = eo(pr(t, 0.08, 0.2))
    PT(img, (70, 290), "BOSS: LA PROVA", 32, ROSSO, a, anc="l")
    barra(img, 70, 320, W - 140, 56, 1.0 - 0.0 * t, ROSSO, a)
    if t > 1.84:
        PT(img, (W/2, 1080), "STAVOLTA", 48, CREMA, n=scrivi(t, 1.84, "STAVOLTA", 24))
    if t > 2.22:
        PT(img, (W/2, 1190), "SEI PRONTO", 96, AMBRA, scala=0.5 + 0.5 * eback(pr(t, 2.24, 0.3)), ombra=8)
    return scossa(img, t, [0.1, 2.24], 14)

# --- cabinato finale: lo schermo vuoto va da x 30 a 1060 e da y 130 a 1138 ---
SCHERMO = (40, 140, 1050, 1130)
def cabinato(t):
    img = kb("11-premi-start", 1.0, 0.5, 0.5)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(L).rectangle(SCHERMO, fill=(10, 36, 32, 120))
    img.alpha_composite(L)
    return img

def carta(img, t, t0, cx, cy, fronte, w=440, h=600):
    """Carta pixel che si gira: retro verde a scacchi, poi fronte."""
    if t < t0 - 0.3: fase = 0.0
    else: fase = pr(t, t0, 0.45)
    sx = abs(math.cos(fase * math.pi)); retro = fase < 0.5
    ww = max(4, int(w * sx))
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if retro:
        d.rectangle((0, 0, w - 1, h - 1), fill=VERDE2 + (255,))
        for j in range(0, h, 40):
            for i in range(0, w, 40):
                if (i + j) // 40 % 2: d.rectangle((i, j, i + 39, j + 39), fill=VERDE + (255,))
        for k in range(8): d.rectangle((k, k, w - 1 - k, h - 1 - k), outline=AMBRA + (255,))
        PT(L, (w/2, h/2), "?", 96, AMBRA)
    else:
        d.rectangle((0, 0, w - 1, h - 1), fill=CREMA + (255,))
        for k in range(8): d.rectangle((k, k, w - 1 - k, h - 1 - k), outline=fronte[0] + (255,))
        y = 110
        for (s, size, col) in fronte[1]:
            PT(L, (w/2, y), s, size, col, ombra=0); y += size + 34
    L = L.resize((ww, h), Image.NEAREST)
    incolla(img, L, int(cx - ww/2), int(cy - h/2))

def s12(t, d):
    img = cabinato(t)
    PT(img, (W/2, 270), "SCEGLI LA TUA CARTA", 32, LIME, n=scrivi(t, 0.0, "SCEGLI LA TUA CARTA", 40))
    carta(img, t, 0.07, 300, 650, ((47, 140, 60), [("GRATIS", 48, (47, 140, 60)), ("ISCRITTI", 24, VERDE), ("CISL FP", 32, VERDE),
                                                   ("PADOVA", 24, VERDE), ("ROVIGO", 24, VERDE)]))
    carta(img, t, 2.79, 780, 650, ((200, 120, 20), [("70 €", 64, (200, 120, 20)), ("NON ISCRITTI", 24, VERDE), ("+ DELEGA", 32, VERDE),
                                                    ("SPECIALE", 32, VERDE), ("UNA TANTUM", 24, VERDE)]))
    if t > 5.5:
        s = "UNA VOLTA SOLA · SENZA RINNOVI"
        PT(img, (W/2, 1030), s, 24, AMBRA, n=scrivi(t, 5.59, s, 34))
    return crt(img, t)

def s13(t, d):
    img = cabinato(t)
    s1 = "NIENTE GETTONI"; PT(img, (W/2, 270), s1, 40, CREMA, n=scrivi(t, 0.04, s1, 28))
    if t > 1.0: PT(img, (W/2, 330), "CI VUOLE 1 MINUTO", 32, LIME, n=scrivi(t, 1.02, "CI VUOLE 1 MINUTO", 30))
    a = eback(pr(t, 0.3, 0.4))
    if a > 0:
        q = IMG(A("qr", "qr-corso.png")); sz = int(400 * cl(a)) // 4 * 4; cx, cy = W/2, 640
        if sz > 8:
            box(img, (cx - sz/2 - 24, cy - sz/2 - 24, cx + sz/2 + 24, cy + sz/2 + 24), BIANCO, 1.0, AMBRA if blink(t, 2) else LIME, 8)
            img.alpha_composite(q.resize((sz, sz), Image.NEAREST), (int(cx - sz/2), int(cy - sz/2)))
    c = eo(pr(t, 0.6, 0.3))
    if c > 0:
        box(img, (W/2 - 420, 900, W/2 + 420, 980), AMBRA, c, None)
        f = F(XBOLD, 42); dd = ImageDraw.Draw(img)
        dd.text((W/2, 940), "bit.ly/corso-infermieri-cislfp", font=f, fill=VERDE + (int(255 * c),), anchor="mm")
    if t > 2.1 and blink(t, 2.5):
        PT(img, (W/2 - 40, 1060), "PREMI START", 48, PU, ombra=6)
        sprite(img, PLAY, W/2 + 300, 1060, 8, PU)
    return crt(img, t)

def s14(t, d):
    img = cabinato(t)
    a = eo(pr(t, 0.15, 0.4))
    logo(img, W/2, 520, 120, alpha=a)
    if t > 1.85:
        PT(img, (W/2, 780), "POCHE PROMESSE,", 40, CREMA, n=scrivi(t, 1.88, "POCHE PROMESSE,", 26))
        PT(img, (W/2, 850), "MOLTI FATTI.", 48, AMBRA, n=scrivi(t, 2.6, "MOLTI FATTI.", 20))
    if t > 3.4 and blink(t, 2): PT(img, (W/2, 1020), "GAME COMPLETE", 32, PU)
    img = crt(img, t)
    return crt_off(img, pr(t, d - 0.85, 0.8))

FUNZ = {k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit() and len(k) == 3}

def didascalia(img, s, tl, du):
    a = min(pr(tl, 0, 0.1), 1 - pr(tl, du - 0.1, 0.1))
    if a <= 0 or not s: return
    f = F(XBOLD, 44); d = ImageDraw.Draw(img); righe, cur = [], ""
    for w in s.split():
        if d.textlength((cur + " " + w).strip(), font=f) <= 940: cur = (cur + " " + w).strip()
        else: righe.append(cur); cur = w
    righe.append(cur)
    img.alpha_composite(Image.new("RGBA", (W, 160), (0, 0, 0, int(140 * a))), (0, 1600))
    y0 = 1680 - (len(righe) - 1) * 28
    for i, r in enumerate(righe): d.text((W/2, y0 + i*56), r, font=f, fill=BIANCO + (int(255*a),), anchor="mm")

def frame(TM, tg, didas=True):
    SC = TM["scene"]
    for i, sc in enumerate(SC):
        st, du = sc["inizio"], sc["durata"]
        if st <= tg < st + du or i == len(SC) - 1:
            tl = tg - st; CUR["scena"], CUR["t"] = sc["nome"], tl; img = FUNZ[sc["nome"]](tl, du)
            if i > 0 and tl < 0.17 and sc["nome"] not in ("s13", "s14"):
                # passaggio a "pixel che si sciolgono": mosaico sempre più fine
                k = tl / 0.17; blocco = int(64 * (1 - k)) // 8 * 8
                if blocco >= 8:
                    img = img.resize((W // blocco, H // blocco), Image.NEAREST).resize((W, H), Image.NEAREST)
            break
    if didas and tg < TM["durata"] - 0.9:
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
