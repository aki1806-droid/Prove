#!/usr/bin/env python3
"""
Corso di preparazione al concorso infermieri - CISL FP Padova Rovigo
Motore del video promozionale verticale 1080x1920, 30 fps.

Sopra le clip cinematografiche (assets/clip/clip-0..7.mp4) disegna:
tipografia animata con bagliore, pannelli "vetro", contatori, lampi,
sweep di luce, scosse di camera, grana pellicola e vignettatura.

Uso (dalla cartella principale del kit):
    python3 codice/render_video.py --anteprima                  # 1 fotogramma per scena in esempio/
    python3 codice/render_video.py --voce audio/voce-luca-ward.mp3 --musica audio/musica.mp3
Opzioni: --uscita file.mp4  --senza-didascalie

I tempi delle scene stanno in brief/tempi.json (secondi, allineati alla voce).
Serve: Python 3 con Pillow e numpy, ffmpeg nel PATH.
"""
import argparse, json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = lambda *p: os.path.join(BASE, "assets", *p)
CACHE = os.path.join(BASE, ".cache-fotogrammi")
W, H, FPS = 1080, 1920, 30

VERDE = (16, 62, 56); VERDE_2 = (22, 76, 66); LIME = (216, 230, 174)
CREMA = (247, 246, 240); AMBRA = (242, 184, 75); BIANCO = (255, 255, 255); NERO = (0, 0, 0)

def F(nome, size):
    f = ImageFont.truetype(A("font", nome), size)
    if nome.startswith("Lora"):
        try: f.set_variation_by_axes([600])   # Lora SemiBold
        except Exception: pass
    return f
SERIF, BLACK, XBOLD, BOLD, MED = "Lora-Variable.ttf", "Inter-Black.otf", "Inter-ExtraBold.otf", "Inter-Bold.otf", "Inter-Medium.otf"

# ---------------- easing ----------------
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
def eio(t): t = cl(t); return 3*t*t - 2*t*t*t
def eback(t, s=1.9): t = cl(t) - 1; return t*t*((s+1)*t + s) + 1
def pr(t, a, d): return cl((t - a) / d)

# ---------------- clip ----------------
_frames = {}
def prepara_clip():
    os.makedirs(CACHE, exist_ok=True)
    for i in range(8):
        src = A("clip", f"clip-{i}.mp4"); dst = os.path.join(CACHE, f"c{i}")
        if not os.path.exists(src): continue
        if os.path.isdir(dst) and len(os.listdir(dst)) > 10: continue
        os.makedirs(dst, exist_ok=True)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-vf",
            f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H}",
            "-q:v", "3", os.path.join(dst, "%04d.jpg")], check=True)

def clip(i, t, durata_scena=None, velocita=None, zoom=0.05):
    """Fotogramma della clip i al tempo t della scena. Se la scena e' piu' lunga
    della clip la rallenta (slow motion) invece di ripeterla. Aggiunge un lento zoom."""
    d = os.path.join(CACHE, f"c{i}")
    if i not in _frames:
        _frames[i] = sorted(os.listdir(d)) if os.path.isdir(d) else []
    fr = _frames[i]
    if not fr:
        img = Image.new("RGBA", (W, H), VERDE + (255,)); return img
    n = len(fr); lung = n / FPS
    v = velocita if velocita else (min(1.0, lung / durata_scena) if durata_scena else 1.0)
    k = int(t * v * FPS)
    k = k % (2*n - 2) if n > 1 else 0
    if k >= n: k = 2*n - 2 - k          # ping-pong, mai salti
    img = Image.open(os.path.join(d, fr[k])).convert("RGBA")
    if zoom:
        z = 1 + zoom * (t / (durata_scena or lung))
        ww, hh = int(W*z), int(H*z)
        img = img.resize((ww, hh), Image.BILINEAR).crop(((ww-W)//2, (hh-H)//2, (ww-W)//2+W, (hh-H)//2+H))
    return img

# ---------------- look: colore, vignetta, grana ----------------
def _vignetta():
    y, x = np.ogrid[:H, :W]
    r = np.sqrt(((x - W/2)/(W/2))**2 + ((y - H/2)/(H/2))**2)
    a = np.clip((r - 0.55) / 0.75, 0, 1) ** 1.6 * 200
    v = np.zeros((H, W, 4), np.uint8); v[..., 3] = a.astype(np.uint8)
    return Image.fromarray(v, "RGBA")
VIGN = None
GRANA = []
def look(img, scuro=0.0, tinta=0.18, t=0.0):
    global VIGN, GRANA
    if VIGN is None:
        VIGN = _vignetta()
        rng = np.random.default_rng(1)
        for _ in range(6):
            g = rng.integers(0, 255, (H//2, W//2), dtype=np.uint8)
            a = np.zeros((H//2, W//2, 4), np.uint8); a[..., 0:3] = g[..., None]; a[..., 3] = 16
            GRANA.append(Image.fromarray(a, "RGBA").resize((W, H), Image.NEAREST))
    img.alpha_composite(Image.new("RGBA", (W, H), (10, 48, 44, int(255 * tinta))))
    if scuro: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * scuro))))
    img.alpha_composite(VIGN)
    img.alpha_composite(GRANA[int(t * 24) % len(GRANA)])
    return img

def sfuma_basso(img, da=0.45, forza=235, col=(6, 32, 29)):
    g = np.clip((np.arange(H) - H*da) / (H*(1-da)), 0, 1) ** 1.2 * forza
    a = np.zeros((H, W, 4), np.uint8); a[..., 0:3] = col; a[..., 3] = g[:, None].astype(np.uint8)
    img.alpha_composite(Image.fromarray(a, "RGBA"))

def sfuma_alto(img, fino=0.4, forza=220, col=(6, 32, 29)):
    g = np.clip((H*fino - np.arange(H)) / (H*fino), 0, 1) ** 1.3 * forza
    a = np.zeros((H, W, 4), np.uint8); a[..., 0:3] = col; a[..., 3] = g[:, None].astype(np.uint8)
    img.alpha_composite(Image.fromarray(a, "RGBA"))

# ---------------- testo ----------------
def T(img, xy, s, f, col, alpha=1.0, scala=1.0, glow=0, ombra=True, anc="mm", track=0):
    """Testo con ombra e bagliore, disegnato solo nel riquadro che occupa (veloce)."""
    if alpha <= 0.01 or not s: return
    ff = f.font_variant(size=max(6, int(f.size * scala)))
    if "Lora" in str(getattr(f, "path", "")):
        try: ff.set_variation_by_axes([600])
        except Exception: pass
    tmp = ImageDraw.Draw(Image.new("L", (1, 1)))
    if track:
        larg = sum(tmp.textlength(c, font=ff) for c in s) + track*(len(s)-1)
        bx = (xy[0] - larg/2, xy[1] - ff.size*0.75, xy[0] + larg/2, xy[1] + ff.size*0.75)
    else:
        bx = tmp.textbbox(xy, s, font=ff, anchor=anc)
    m = int(max(glow * 3, 30)) + 10
    x0, y0 = int(bx[0]) - m, int(bx[1]) - m
    w, h = int(bx[2] - bx[0]) + 2*m, int(bx[3] - bx[1]) + 2*m
    if w <= 0 or h <= 0: return
    loc = (xy[0] - x0, xy[1] - y0)
    def scrivi(dd, fill):
        if track:
            xx = loc[0] - larg/2
            for c in s:
                dd.text((xx, loc[1]), c, font=ff, fill=fill, anchor="l"+anc[1]); xx += dd.textlength(c, font=ff) + track
        else:
            dd.text(loc, s, font=ff, fill=fill, anchor=anc)
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if ombra:
        S = Image.new("RGBA", (w, h), (0, 0, 0, 0)); scrivi(ImageDraw.Draw(S), (0, 0, 0, int(170*alpha)))
        S = S.filter(ImageFilter.GaussianBlur(10))
        L.alpha_composite(S, (0, 6)) if h > 6 else None
    if glow:
        G = Image.new("RGBA", (w, h), (0, 0, 0, 0)); scrivi(ImageDraw.Draw(G), col + (int(255*alpha*0.9),))
        G = G.filter(ImageFilter.GaussianBlur(glow)); L.alpha_composite(G); L.alpha_composite(G)
    scrivi(ImageDraw.Draw(L), col + (int(255*alpha),))
    incolla(img, L, x0, y0)

def incolla(img, L, x0, y0):
    """alpha_composite che accetta anche coordinate fuori dallo schermo."""
    cx0, cy0 = max(0, -x0), max(0, -y0)
    cx1, cy1 = min(L.width, W - x0), min(L.height, H - y0)
    if cx1 <= cx0 or cy1 <= cy0: return
    img.alpha_composite(L.crop((cx0, cy0, cx1, cy1)), (x0 + cx0, y0 + cy0))

def parole(img, y, frase, f, col, t, start, passo=0.12, glow=0, evidenzia=(), col_ev=AMBRA, maxw=980):
    """Rivela una frase parola per parola (sale e si accende), va a capo da sola."""
    d = ImageDraw.Draw(img); ws = frase.split(); righe, cur = [], []
    for w in ws:
        if d.textlength(" ".join(cur + [w]), font=f) > maxw and cur: righe.append(cur); cur = [w]
        else: cur.append(w)
    righe.append(cur)
    k = 0; lh = int(f.size * 1.12)
    y0 = y - (len(righe) - 1) * lh / 2
    for r_i, r in enumerate(righe):
        larg = d.textlength(" ".join(r), font=f); x = W/2 - larg/2
        for w in r:
            p = eback(pr(t, start + k*passo, 0.45))
            c = col_ev if w.strip(".,:;!?").lower() in evidenzia else col
            T(img, (x, y0 + r_i*lh + (1-cl(p))*40), w, f, c, alpha=cl(p), glow=glow, anc="lm")
            x += d.textlength(w + " ", font=f); k += 1

def vetro(img, box, r=36, alpha=1.0, tinta=(255, 255, 255), forza=0.16, bordo=LIME):
    """Pannello in vetro smerigliato: sfoca lo sfondo sotto e aggiunge bordo luminoso."""
    if alpha <= 0.01: return
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return
    reg = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(28))
    m = Image.new("L", reg.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, reg.width-1, reg.height-1), r, fill=int(255*alpha))
    img.paste(reg, (x0, y0), m)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((x0, y0, x1, y1), r, fill=tinta + (int(255*forza*alpha),), outline=bordo + (int(150*alpha),), width=3)
    img.alpha_composite(L)

def rett(img, box, col, r=0, alpha=1.0, outline=None, w=0):
    if alpha <= 0.01: return
    x0, y0 = int(box[0]) - 2, int(box[1]) - 2
    ww, hh = int(box[2] - box[0]) + 5, int(box[3] - box[1]) + 5
    if ww <= 0 or hh <= 0: return
    L = Image.new("RGBA", (ww, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((box[0]-x0, box[1]-y0, box[2]-x0, box[3]-y0), r, fill=col + (int(255*alpha),) if col else None,
                        outline=outline + (int(255*alpha),) if outline else None, width=w)
    incolla(img, L, x0, y0)

def lampo(img, a, col=BIANCO):
    if a > 0.01: img.alpha_composite(Image.new("RGBA", (W, H), col + (int(255*cl(a)),)))

def sweep(img, t, start, dur=0.9, col=(255, 236, 190)):
    """Lama di luce diagonale che attraversa lo schermo."""
    p = pr(t, start, dur)
    if p <= 0 or p >= 1: return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x = -600 + p * (W + 1200)
    d.polygon([(x, 0), (x + 220, 0), (x - 380, H), (x - 600, H)], fill=col + (90,))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(40)))

def leak(img, t, forza=0.5):
    """Luce calda che respira da un angolo (light leak)."""
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cx = W * (0.9 + 0.1*math.sin(t*0.7)); cy = H * (0.1 + 0.05*math.cos(t*0.5))
    for k in range(6):
        rr = 700 - k*100
        d.ellipse((cx-rr, cy-rr, cx+rr, cy+rr), fill=(255, 170, 70, int(14*forza*(k+1))))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(80)))

def scossa(img, t, istanti, forza=18):
    dx = dy = 0
    for s in istanti:
        if 0 <= t - s < 0.35:
            k = (1 - (t - s)/0.35) * forza
            dx += k * math.sin((t - s)*90); dy += k * math.cos((t - s)*70)
    if dx or dy:
        z = Image.new("RGBA", (W, H), (0, 0, 0, 255)); z.alpha_composite(img, (int(dx), int(dy))); return z
    return img

_imgs = {}
def IMG(path):
    if path not in _imgs: _imgs[path] = Image.open(path).convert("RGBA")
    return _imgs[path]

def logo(img, cx, cy, h, alpha=1.0):
    lg = IMG(A("logo", "logo-cisl-fp-padova-rovigo.png"))
    w = int(lg.width * h / lg.height); l = lg.resize((w, h), Image.LANCZOS)
    p = int(h * 0.24)
    rett(img, (cx - w/2 - p, cy - h/2 - p, cx + w/2 + p, cy + h/2 + p), BIANCO, r=int(h*0.28), alpha=alpha)
    if alpha < 1: l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(l, (int(cx - w/2), int(cy - h/2)))

def didascalia(img, s, tl, du):
    a = min(pr(tl, 0, 0.2), 1 - pr(tl, du - 0.2, 0.2))
    if a <= 0 or not s: return
    f = F(BOLD, 38); d = ImageDraw.Draw(img)
    ws, righe, cur = s.split(), [], ""
    for w in ws:
        if d.textlength((cur + " " + w).strip(), font=f) <= 860: cur = (cur + " " + w).strip()
        else: righe.append(cur); cur = w
    righe.append(cur)
    y0 = 1640
    for i, r in enumerate(righe):
        lw = d.textlength(r, font=f)
        rett(img, (W/2 - lw/2 - 16, y0 + i*52 - 27, W/2 + lw/2 + 16, y0 + i*52 + 25), NERO, r=10, alpha=0.5*a)
        T(img, (W/2, y0 + i*52), r, f, BIANCO, alpha=a, ombra=False)

# ======================= SCENE =======================
def s1_numero(t, d):
    img = look(clip(0, t, d, velocita=0.7), scuro=0.35, t=t)
    p = eo(pr(t, 0.15, 1.5)); n = int(round(792 * p))
    sc = 1.0 + 0.05 * math.sin(pr(t, 1.65, 0.6) * math.pi)
    T(img, (W/2, 860), f"{n}", F(BLACK, 340), AMBRA, scala=sc, glow=28 if p >= 1 else 12)
    T(img, (W/2, 1090), "POSTI DA INFERMIERE", F(XBOLD, 62), BIANCO, alpha=eo(pr(t, 1.7, 0.4)), track=6)
    T(img, (W/2, 1180), "Concorso Azienda Zero", F(MED, 48), LIME, alpha=eo(pr(t, 2.1, 0.4)))
    parole(img, 1470, "Migliaia di candidati.", F(SERIF, 84), CREMA, t, 2.75)
    lampo(img, 1 - pr(t, 1.65, 0.3) if t >= 1.65 else 0)
    return scossa(img, t, [1.65])

def s2_graduatoria(t, d):
    img = look(clip(0, t + 3.5, d + 3.5, velocita=0.55), scuro=0.25, t=t)
    sfuma_basso(img, 0.15, 225)
    T(img, (W/2, 330), "GRADUATORIA", F(XBOLD, 58), LIME, alpha=eo(pr(t, 0, 0.35)), track=12)
    sal = eio(pr(t, 0.6, 1.9)); pos = 8 - 6 * sal
    vetro(img, (120, 400, W-120, 1380), alpha=eo(pr(t, 0, 0.4)))
    for i in range(9):
        y = 425 + i * 105; a = eo(pr(t, 0.1 + i*0.05, 0.35))
        rett(img, (160, y, W-160, y + 86), VERDE_2, r=18, alpha=0.85*a)
        T(img, (215, y + 43), f"{i+1}", F(XBOLD, 44), LIME, alpha=a, ombra=False)
        rett(img, (290, y + 32, 290 + 420 - (i*37) % 160, y + 54), CREMA, r=10, alpha=0.22*a)
    y = 425 + pos * 105; a = eo(pr(t, 0.5, 0.3))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).rounded_rectangle((140, y-10, W-140, y+106), 24, fill=AMBRA + (int(200*a),))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(24)))
    rett(img, (140, y - 10, W - 140, y + 106), AMBRA, r=24, alpha=a)
    T(img, (W/2, y + 48), "TU?", F(BLACK, 66), VERDE, alpha=a, ombra=False)
    parole(img, 1480, "Da che parte vuoi stare?", F(SERIF, 76), CREMA, t, 0.9, evidenzia=("parte",))
    return img

def s3_contrasto(t, d):
    meta = d * 0.42
    if t < meta:      # corridoio di notte
        img = look(clip(1, t, meta), scuro=0.15, tinta=0.25, t=t)
        sfuma_basso(img, 0.5, 220)
        parole(img, 1300, "Tra un turno e l'altro…", F(SERIF, 92), CREMA, t, 0.2)
        T(img, (W/2, 330), "03:12", F(BLACK, 110), AMBRA, alpha=eo(pr(t, 0.3, 0.4)), glow=18)
        return img
    tl = t - meta
    img = look(clip(2, tl, d - meta), scuro=0.25, t=t)
    sfuma_basso(img, 0.35, 235)
    a1 = eo(pr(tl, 0.0, 0.35))
    T(img, (W/2, 960), "Non si vince", F(SERIF, 100), CREMA, alpha=a1)
    T(img, (W/2, 1070), "leggendo.", F(SERIF, 100), CREMA, alpha=a1)
    b = eo(pr(tl, 1.2, 0.3))
    if b > 0: rett(img, (W/2 - 250, 1064, W/2 - 250 + 500*b, 1078), AMBRA, r=7)
    p = eback(pr(tl, 2.1, 0.5))
    T(img, (W/2, 1290), "SI VINCE", F(BLACK, 120), LIME, alpha=cl(p), scala=0.6 + 0.4*p, glow=14)
    T(img, (W/2, 1420), "ALLENANDOSI.", F(BLACK, 120), AMBRA, alpha=cl(p), scala=0.6 + 0.4*p, glow=22)
    lampo(img, (1 - pr(tl, 2.1, 0.25)) * 0.8 if tl >= 2.1 else 0)
    return scossa(img, tl, [2.1], 22)

def s4_rivela(t, d):
    base = clip(3, t, d * 2).filter(ImageFilter.GaussianBlur(14))
    img = look(base, scuro=0.45, t=t); leak(img, t, 0.8)
    w = eio(pr(t, 0, 0.6))
    rett(img, (0, 0, W, H*(1 - w)), CREMA)
    logo(img, W/2, 500, 150, alpha=eo(pr(t, 0.5, 0.5)))
    T(img, (W/2, 720), "presenta", F(MED, 46), LIME, alpha=eo(pr(t, 0.9, 0.4)))
    for i, r in enumerate(["Il corso di", "preparazione al", "concorso", "infermieri"]):
        p = eback(pr(t, 1.2 + i*0.22, 0.55))
        T(img, (W/2, 900 + i*132), r, F(SERIF, 122), AMBRA if i == 3 else CREMA, alpha=cl(p), scala=0.85 + 0.15*p, glow=16 if i == 3 else 0)
    T(img, (W/2, 1480), "AZIENDA ZERO · 2026", F(XBOLD, 44), LIME, alpha=eo(pr(t, 2.4, 0.4)), track=8)
    sweep(img, t, 2.0)
    return img

def s5_moduli(t, d):
    img = look(clip(3, t + 2.0, d + 2.0), scuro=0.15, t=t)
    sfuma_alto(img, 0.45, 230); sfuma_basso(img, 0.62, 230)
    p = eo(pr(t, 0.1, 1.2))
    T(img, (W/2, 330), f"{int(round(24*p))}", F(BLACK, 280), AMBRA, glow=20)
    T(img, (W/2, 520), "MODULI", F(BLACK, 96), BIANCO, alpha=eo(pr(t, 0.8, 0.35)), track=14)
    # nastro di schede che scorre (videolezione + PDF)
    off = -t * 160
    for i in range(12):
        x = 60 + i * 300 + off - 300 * (1 - eo(pr(t, 0.6, 0.8))) * 2
        a = eo(pr(t, 0.6, 0.5))
        vetro(img, (x, 1300, x + 270, 1540), r=28, alpha=a)
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
        cx, cy = x + 80, 1390
        dd.polygon([(cx-22, cy-30), (cx-22, cy+30), (cx+30, cy)], fill=LIME + (int(255*a),)); img.alpha_composite(L)
        T(img, (x + 190, 1390), "PDF", F(XBOLD, 40), CREMA, alpha=a, ombra=False)
        T(img, (x + 135, 1490), f"Modulo {i % 24 + 1}", F(BOLD, 30), LIME, alpha=a, ombra=False)
    parole(img, 650, "videolezioni + dispensa", F(BOLD, 56), CREMA, t, 1.4, evidenzia=("dispensa",), col_ev=LIME)
    return img

def s6_simulazioni(t, d):
    img = look(clip(4, t, d), scuro=0.1, t=t)
    sfuma_alto(img, 0.38, 230); sfuma_basso(img, 0.45, 240)
    p = eio(pr(t, 0.2, 2.6)); n = int(round(430 * p))
    T(img, (W/2, 300), f"{n}", F(BLACK, 270), AMBRA, glow=22)
    T(img, (W/2, 480), "SIMULAZIONI", F(BLACK, 86), BIANCO, track=8, alpha=eo(pr(t, 0.3, 0.3)))
    vetro(img, (70, 590, W - 70, 1190), alpha=eo(pr(t, 0.2, 0.4)))
    cols, s, g = 22, 34, 9
    x0 = (W - (cols*s + (cols-1)*g)) / 2
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
    for i in range(430):
        r, c = divmod(i, cols); x = x0 + c*(s+g); y = 620 + r*(s+g)
        dd.rounded_rectangle((x, y, x+s, y+s), 8, fill=(LIME + (240,)) if i < n else (CREMA + (40,)))
    img.alpha_composite(L)
    a = eback(pr(t, 2.4, 0.5))
    rett(img, (110, 1290, W-110, 1410), AMBRA, r=60, alpha=cl(a))
    T(img, (W/2, 1350), "30 domande · risposte spiegate", F(XBOLD, 46), VERDE, alpha=cl(a), ombra=False)
    return img

def s7_quando(t, d):
    img = look(clip(1, t + 2.5, d + 2.5, velocita=0.5), scuro=0.3, tinta=0.25, t=t)
    sfuma_basso(img, 0.3, 230)
    parole(img, 420, "Quando vuoi.", F(SERIF, 124), CREMA, t, 0.1)
    parole(img, 560, "Dove vuoi.", F(SERIF, 124), LIME, t, 0.6)
    cx, cy, R = W/2, 1060, 210; a = eo(pr(t, 0.8, 0.4))
    vetro(img, (cx-R-30, cy-R-30, cx+R+30, cy+R+30), r=R+30, alpha=a)
    ore = 19 + 8 * eio(pr(t, 0.8, 2.3))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
    dd.arc((cx-R, cy-R, cx+R, cy+R), -90, -90 + 360 * ((ore - 19) / 8), fill=AMBRA + (int(255*a),), width=14)
    for L_, ang, ww, cc in [(R*0.5, (ore % 12)/12*2*math.pi, 14, AMBRA), (R*0.75, (ore % 1)*2*math.pi, 8, CREMA)]:
        dd.line([(cx, cy), (cx + L_*math.sin(ang), cy - L_*math.cos(ang))], fill=cc + (int(255*a),), width=ww)
    img.alpha_composite(L)
    T(img, (W/2, 1370), f"{int(ore) % 24:02d}:00", F(BLACK, 100), AMBRA, alpha=a, glow=16)
    parole(img, 1500, "anche dopo il notturno", F(BOLD, 58), CREMA, t, 3.0, evidenzia=("notturno",))
    return img

def s8_tantissimi(t, d):
    img = look(clip(5, t, d), scuro=0.1, t=t)
    sfuma_alto(img, 0.33, 220); sfuma_basso(img, 0.6, 235)
    parole(img, 300, "In tantissimi", F(SERIF, 124), CREMA, t, 0.2, glow=0)
    parole(img, 430, "hanno già iniziato.", F(SERIF, 96), LIME, t, 0.6)
    b = eback(pr(t, 3.0, 0.5))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).rounded_rectangle((80, 1260, W-80, 1510), 30, fill=AMBRA + (int(170*cl(b)),))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(30)))
    rett(img, (80, 1260, W-80, 1510), AMBRA, r=30, alpha=cl(b))
    T(img, (W/2, 1340), "Ogni giorno qualcuno", F(XBOLD, 60), VERDE, alpha=cl(b), ombra=False)
    T(img, (W/2, 1430), "si allena al posto tuo.", F(XBOLD, 60), VERDE, alpha=cl(b), ombra=False)
    return scossa(img, t, [3.0], 10)

def s9_immagina(t, d):
    img = look(clip(6, t, d), scuro=0.1, tinta=0.12, t=t); leak(img, t, 0.7)
    sfuma_alto(img, 0.35, 210); sfuma_basso(img, 0.55, 225)
    parole(img, 330, "Immagina", F(SERIF, 132), CREMA, t, 0.1)
    parole(img, 460, "il giorno della prova.", F(SERIF, 84), LIME, t, 0.5)
    for i, (s_, st) in enumerate([("il tipo di domanda", 2.1), ("il ritmo", 3.9), ("la trappola", 4.9)]):
        a = eback(pr(t, st, 0.45))
        T(img, (W/2, 980 + i*90), "✔ " + s_ if False else s_, F(XBOLD, 60), BIANCO, alpha=cl(a), scala=0.8 + 0.2*a)
    T(img, (W/2, 1320), "Respiri.", F(SERIF, 104), CREMA, alpha=eo(pr(t, 5.9, 0.5)))
    T(img, (W/2, 1450), "Sai cosa fare.", F(BLACK, 98), AMBRA, alpha=eo(pr(t, 7.1, 0.4)), glow=18)
    return img

def s10_offerta(t, d):
    base = clip(7, t, d * 2).filter(ImageFilter.GaussianBlur(10))
    img = look(base, scuro=0.4, t=t)
    T(img, (W/2, 320), "COME ENTRARE", F(XBOLD, 56), LIME, track=12, alpha=eo(pr(t, 0, 0.35)))
    a = eback(pr(t, 0.3, 0.55)); y = 420 + (1 - cl(a)) * 90
    rett(img, (100, y, W-100, y + 460), CREMA, r=40, alpha=cl(a))
    T(img, (W/2, y + 135), "GRATIS", F(BLACK, 166), VERDE, alpha=cl(a), ombra=False)
    T(img, (W/2, y + 280), "per gli iscritti", F(BOLD, 52), VERDE, alpha=cl(a), ombra=False)
    T(img, (W/2, y + 355), "CISL FP Padova Rovigo", F(XBOLD, 58), VERDE, alpha=cl(a), ombra=False)
    b = eback(pr(t, d*0.42, 0.55)); y2 = 920 + (1 - cl(b)) * 90
    vetro(img, (100, y2, W-100, y2 + 480), r=40, alpha=cl(b), bordo=AMBRA, forza=0.1)
    T(img, (W/2, y2 + 125), "70 €", F(BLACK, 156), AMBRA, alpha=cl(b), glow=16)
    T(img, (W/2, y2 + 260), "per i non iscritti,", F(BOLD, 52), CREMA, alpha=cl(b))
    T(img, (W/2, y2 + 325), "con la delega speciale", F(BOLD, 52), CREMA, alpha=cl(b))
    T(img, (W/2, y2 + 405), "una tantum · nessun rinnovo", F(XBOLD, 44), LIME, alpha=cl(b))
    sweep(img, t, 0.9)
    return img

def s11_azione(t, d):
    img = look(clip(7, t, d), scuro=0.15, t=t)
    sfuma_alto(img, 0.3, 200); sfuma_basso(img, 0.32, 245)
    parole(img, 300, "Ci vuole un minuto.", F(SERIF, 108), CREMA, t, 0.1, evidenzia=("minuto.",))
    a = eback(pr(t, 0.7, 0.55)); s = 1 + 0.025 * math.sin(t * 5)
    if a > 0:
        q = IMG(A("immagini", "qr-corso.png")); sz = int(320 * cl(a) * s)
        if sz > 4:
            rett(img, (W/2 - sz/2 - 22, 680 - sz/2 - 22, W/2 + sz/2 + 22, 680 + sz/2 + 22), BIANCO, r=28)
            img.alpha_composite(q.resize((sz, sz), Image.NEAREST), (int(W/2 - sz/2), int(680 - sz/2)))
    c = eback(pr(t, 1.3, 0.5))
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).rounded_rectangle((80, 920, W-80, 1040), 60, fill=AMBRA + (int(180*cl(c)),))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(26)))
    rett(img, (80, 920, W-80, 1040), AMBRA, r=60, alpha=cl(c))
    T(img, (W/2, 980), "bit.ly/corso-infermieri-cislfp", F(XBOLD, 50), VERDE, alpha=cl(c), ombra=False)
    T(img, (W/2, 1140), "Il tuo posto in graduatoria", F(BOLD, 56), CREMA, alpha=eo(pr(t, 2.2, 0.5)))
    T(img, (W/2, 1220), "comincia adesso.", F(BLACK, 78), LIME, alpha=eo(pr(t, 2.6, 0.5)), glow=16)
    e = eo(pr(t, 4.8, 0.6))
    logo(img, W/2, 1380, 100, alpha=e)
    T(img, (W/2, 1510), "Poche promesse, molti fatti.", F(SERIF, 54), CREMA, alpha=e)
    sweep(img, t, 1.8)
    return img

FUNZ = {k: v for k, v in globals().items() if k.startswith("s") and k[1:2].isdigit()}

def carica_tempi():
    with open(os.path.join(BASE, "brief", "tempi.json"), encoding="utf-8") as f:
        return json.load(f)["scene"]

def frame(SC, tg, didas=True):
    for i, sc in enumerate(SC):
        st, du = sc["inizio"], sc["durata"]
        if st <= tg < st + du or i == len(SC) - 1:
            tl = tg - st; img = FUNZ[sc["nome"]](tl, du)
            if i > 0 and tl < 0.22:   # transizione: dissolvenza + piccolo zoom
                p = SC[i-1]; prev = FUNZ[p["nome"]](p["durata"] - 0.001, p["durata"])
                k = eio(tl / 0.22); z = 1 + 0.06 * k
                pv = prev.resize((int(W*z), int(H*z)), Image.BILINEAR).crop((int(W*(z-1)/2), int(H*(z-1)/2), int(W*(z-1)/2)+W, int(H*(z-1)/2)+H))
                img = Image.blend(pv, img, k)
            if didas: didascalia(img, sc.get("voce", ""), tl, du)
            return img

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--voce"); ap.add_argument("--musica")
    ap.add_argument("--uscita", default=os.path.join(BASE, "video-corso-infermieri-9x16.mp4"))
    ap.add_argument("--anteprima", action="store_true"); ap.add_argument("--senza-didascalie", action="store_true")
    ap.add_argument("--parte", help="es. 1/2: rende solo quella parte, senza audio (per lavorare in parallelo)")
    o = ap.parse_args()
    prepara_clip(); SC = carica_tempi(); durata = SC[-1]["inizio"] + SC[-1]["durata"]
    if o.anteprima:
        os.makedirs(os.path.join(BASE, "esempio"), exist_ok=True)
        for sc in SC:
            frame(SC, sc["inizio"] + sc["durata"] * 0.8, not o.senza_didascalie).convert("RGB").save(
                os.path.join(BASE, "esempio", f"{sc['nome']}.jpg"), quality=84)
        print("Fotogrammi in esempio/"); return
    if o.parte:
        k, tot = map(int, o.parte.split("/")); n = int(durata * FPS)
        f0, f1 = n * (k-1) // tot, n * k // tot
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
               "-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p", o.uscita]
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for f in range(f0, f1):
            p.stdin.write(frame(SC, f / FPS, not o.senza_didascalie).convert("RGB").tobytes())
        p.stdin.close(); p.wait(); print("Parte fatta:", o.uscita); return
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    au = [x for x in (o.voce, o.musica) if x]
    for x in au: cmd += ["-i", x]
    if len(au) == 2:
        cmd += ["-filter_complex", "[2:a]volume=0.16,afade=t=out:st=%.1f:d=2[m];[1:a][m]amix=inputs=2:duration=longest:normalize=0[a]" % (durata - 2), "-map", "0:v", "-map", "[a]"]
    elif au: cmd += ["-map", "0:v", "-map", "1:a"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast", "-crf", "22", "-pix_fmt", "yuv420p"]
    if au: cmd += ["-c:a", "aac", "-b:a", "160k", "-t", f"{durata:.2f}"]
    cmd += ["-movflags", "+faststart", o.uscita]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    n = int(durata * FPS)
    for f in range(n):
        p.stdin.write(frame(SC, f / FPS, not o.senza_didascalie).convert("RGB").tobytes())
        if f % 300 == 0: print(f"{f}/{n}", file=sys.stderr)
    p.stdin.close(); p.wait(); print("Fatto:", o.uscita)

if __name__ == "__main__":
    main()
