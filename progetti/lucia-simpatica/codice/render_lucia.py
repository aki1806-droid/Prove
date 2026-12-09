#!/usr/bin/env python3
"""
«I 5 metodi infallibili (che non funzionano)» — CISL FP Padova Rovigo
Video verticale 1080x1920, 30 fps, con Lucia (illustrazioni del kit).

Uso (dalla cartella progetti/lucia-simpatica):
    python3 codice/render_lucia.py --anteprima            # un fotogramma per scena in lavoro/anteprime/
    python3 codice/render_lucia.py --parte 1/4 --uscita lavoro/p1.mp4   # solo video, in parallelo
I tempi sono nel tempo FINALE (voce accelerata 1,15x con le due pause inserite: vedi tempi.json).
Motore costruito sugli helper di codice-di-riferimento/render_video_versione_cinematografica.py.
"""
import argparse, json, math, os, random, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KIT = os.path.join(BASE, "kit", "Kit-video-Lucia-variante-simpatica")
LAV = os.path.join(BASE, "lavoro")
A = lambda *p: os.path.join(KIT, "assets", *p)
IM = lambda n: os.path.join(KIT, "immagini", n)
W, H, FPS = 1080, 1920, 30

VERDE = (16, 62, 56); VERDE_2 = (22, 76, 66); LIME = (216, 230, 174)
CREMA = (247, 246, 240); AMBRA = (242, 184, 75); BIANCO = (255, 255, 255); NERO = (0, 0, 0)
ROSSO = (215, 38, 46); VERDE_OK = (47, 168, 79)

SERIF, BLACK, XBOLD, BOLD = "Lora-Variable.ttf", "Inter-Black.otf", "Inter-ExtraBold.otf", "Inter-Bold.otf"
_f = {}
def F(nome, size):
    k = (nome, size)
    if k not in _f:
        f = ImageFont.truetype(A("font", nome), size)
        if nome.startswith("Lora"):
            try: f.set_variation_by_axes([600])
            except Exception: pass
        _f[k] = f
    return _f[k]

# ---------------- easing ----------------
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def eo(t): t = cl(t); return 1 - (1 - t) ** 3
def eio(t): t = cl(t); return 3*t*t - 2*t*t*t
def eback(t, s=1.9): t = cl(t) - 1; return t*t*((s+1)*t + s) + 1
def pr(t, a, d): return cl((t - a) / d)

# ---------------- immagini: copertura 9:16 + Ken Burns ----------------
_cov = {}
EXTRA = 1.12
CLIPDIR = os.path.join(LAV, "clip")
CUR = {"scena": None, "t": 0.0}
# scene che riprendono la clip della scena precedente: (immagine, scena) -> secondi di partenza
OFFSET = {("07-la-svolta-allenamento.jpg", "s08"): -0.8, ("07-la-svolta-allenamento.jpg", "s09"): 4.23,
          ("11-finale-cta.jpg", "s14"): 6.87}
# la clip finale stacca su un primo piano a 4,5 s: si usano i primi 108 fotogrammi (campo largo)
PINGPONG = {"11-finale-cta": 108}
_cov, _clipf = {}, {}
def clip_frame(nome):
    """Fotogramma della clip animata (Heygen 2) al tempo della scena corrente, se la clip esiste."""
    base = nome[:-4]; d = os.path.join(CLIPDIR, base)
    if base not in _clipf:
        _clipf[base] = sorted(os.listdir(d)) if os.path.isdir(d) else []
    fr = _clipf[base]
    if not fr: return None
    ct = max(0.0, CUR["t"] + OFFSET.get((nome, CUR["scena"]), 0.0))
    if CUR["scena"] == "s01":   # campo largo lento, poi stacco veloce sul viso su «Lucia»
        t = CUR["t"]; ct = 0.25 * t if t < 4.15 else 1.04 + (5.6 - 1.04) * eo(pr(t, 4.15, 0.4))
    if base in PINGPONG:   # solo la parte buona della clip, avanti e indietro
        n = PINGPONG[base]; k = int(ct * 24) % (2*n - 2)
        if k >= n: k = 2*n - 2 - k
    else:
        k = min(len(fr) - 1, int(ct * 24))
    return os.path.join(d, fr[k])

def copertura(nome):
    """Immagine (o fotogramma della clip) ingrandita a coprire 1080x1920 con margine per zoom e carrellate."""
    src = clip_frame(nome) or IM(nome)
    if src not in _cov:
        if len(_cov) > 6: _cov.clear()
        im = Image.open(src).convert("RGBA")
        s = max(W / im.width, H / im.height) * EXTRA
        _cov[src] = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
    return _cov[src]

def kb(nome, z, cx=0.5, cy=0.5, dx=0, dy=0):
    """Inquadratura: z = zoom rispetto alla copertura minima (1 = minima), cx,cy = centro (0-1)."""
    big = copertura(nome); base = big.width / EXTRA  # larghezza alla copertura minima
    s = z * base / big.width
    cw, ch = W / s, H / s
    x0 = cl(cx * big.width - cw/2, 0, big.width - cw) + dx / s
    y0 = cl(cy * big.height - ch/2, 0, big.height - ch) + dy / s
    x0 = cl(x0, 0, big.width - cw); y0 = cl(y0, 0, big.height - ch)
    return big.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)

# ---------------- look ----------------
VIGN = None; GRANA = []
def _prep_look():
    global VIGN
    y, x = np.ogrid[:H, :W]
    r = np.sqrt(((x - W/2)/(W/2))**2 + ((y - H/2)/(H/2))**2)
    a = np.clip((r - 0.6) / 0.8, 0, 1) ** 1.6 * 150
    v = np.zeros((H, W, 4), np.uint8); v[..., 3] = a.astype(np.uint8)
    VIGN = Image.fromarray(v, "RGBA")
    rng = np.random.default_rng(1)
    for _ in range(6):
        g = rng.integers(0, 255, (H//2, W//2), dtype=np.uint8)
        q = np.zeros((H//2, W//2, 4), np.uint8); q[..., 0:3] = g[..., None]; q[..., 3] = 10
        GRANA.append(Image.fromarray(q, "RGBA").resize((W, H), Image.NEAREST))
def look(img, t, scuro=0.0):
    if VIGN is None: _prep_look()
    if scuro: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * scuro))))
    img.alpha_composite(VIGN)
    img.alpha_composite(GRANA[int(t * 24) % len(GRANA)])
    return img

_sf = {}
def sfuma_basso(img, da=0.62, forza=225, col=(6, 32, 29)):
    k = ("b", da, forza)
    if k not in _sf:
        g = np.clip((np.arange(H) - H*da) / (H*(1-da)), 0, 1) ** 1.1 * forza
        a = np.zeros((H, W, 4), np.uint8); a[..., 0:3] = col; a[..., 3] = g[:, None].astype(np.uint8)
        _sf[k] = Image.fromarray(a, "RGBA")
    img.alpha_composite(_sf[k])
def sfuma_alto(img, fino=0.3, forza=200, col=(6, 32, 29)):
    k = ("a", fino, forza)
    if k not in _sf:
        g = np.clip((H*fino - np.arange(H)) / (H*fino), 0, 1) ** 1.3 * forza
        a = np.zeros((H, W, 4), np.uint8); a[..., 0:3] = col; a[..., 3] = g[:, None].astype(np.uint8)
        _sf[k] = Image.fromarray(a, "RGBA")
    img.alpha_composite(_sf[k])

# ---------------- testo (dal motore di riferimento) ----------------
def incolla(img, L, x0, y0):
    cx0, cy0 = max(0, -x0), max(0, -y0)
    cx1, cy1 = min(L.width, W - x0), min(L.height, H - y0)
    if cx1 <= cx0 or cy1 <= cy0: return
    img.alpha_composite(L.crop((cx0, cy0, cx1, cy1)), (x0 + cx0, y0 + cy0))

def T(img, xy, s, f, col, alpha=1.0, scala=1.0, glow=0, ombra=True, anc="mm", track=0):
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
        S = Image.new("RGBA", (w, h), (0, 0, 0, 0)); scrivi(ImageDraw.Draw(S), (0, 0, 0, int(190*alpha)))
        S = S.filter(ImageFilter.GaussianBlur(10)); L.alpha_composite(S, (0, 6))
    if glow:
        G = Image.new("RGBA", (w, h), (0, 0, 0, 0)); scrivi(ImageDraw.Draw(G), col + (int(255*alpha*0.9),))
        G = G.filter(ImageFilter.GaussianBlur(glow)); L.alpha_composite(G); L.alpha_composite(G)
    scrivi(ImageDraw.Draw(L), col + (int(255*alpha),))
    incolla(img, L, x0, y0)

def righe_di(frase, f, maxw):
    d = ImageDraw.Draw(Image.new("L", (1, 1))); r, cur = [], []
    for w in frase.split():
        if d.textlength(" ".join(cur + [w]), font=f) > maxw and cur: r.append(cur); cur = [w]
        else: cur.append(w)
    r.append(cur); return r

def parole(img, y, frase, f, col, t, start, passo=0.1, glow=0, evidenzia=(), col_ev=AMBRA, maxw=960):
    d = ImageDraw.Draw(img); righe = righe_di(frase, f, maxw)
    k = 0; lh = int(f.size * 1.14); y0 = y - (len(righe) - 1) * lh / 2
    for r_i, r in enumerate(righe):
        larg = d.textlength(" ".join(r), font=f); x = W/2 - larg/2
        for w in r:
            p = eback(pr(t, start + k*passo, 0.4))
            c = col_ev if w.strip(".,:;!?«»()").lower() in evidenzia else col
            T(img, (x, y0 + r_i*lh + (1-cl(p))*36), w, f, c, alpha=cl(p), glow=glow, anc="lm")
            x += d.textlength(w + " ", font=f); k += 1

def rett(img, box, col, r=0, alpha=1.0, outline=None, w=0):
    if alpha <= 0.01: return
    x0, y0 = int(box[0]) - 2, int(box[1]) - 2
    ww, hh = int(box[2] - box[0]) + 5, int(box[3] - box[1]) + 5
    if ww <= 0 or hh <= 0: return
    L = Image.new("RGBA", (ww, hh), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((box[0]-x0, box[1]-y0, box[2]-x0, box[3]-y0), r, fill=col + (int(255*alpha),) if col else None,
                        outline=outline + (int(255*alpha),) if outline else None, width=w)
    incolla(img, L, x0, y0)

def vetro(img, box, r=36, alpha=1.0, tinta=(255, 255, 255), forza=0.14, bordo=LIME):
    if alpha <= 0.01: return
    x0, y0, x1, y1 = [int(v) for v in box]
    x0, y0 = max(0, x0), max(0, y0); x1, y1 = min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return
    reg = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(26))
    reg.alpha_composite(Image.new("RGBA", reg.size, (6, 32, 29, int(130*alpha))))
    m = Image.new("L", reg.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, reg.width-1, reg.height-1), r, fill=int(255*alpha))
    img.paste(reg, (x0, y0), m)
    L = Image.new("RGBA", (x1-x0+4, y1-y0+4), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((1, 1, x1-x0, y1-y0), r, fill=tinta + (int(255*forza*alpha),), outline=bordo + (int(160*alpha),), width=3)
    incolla(img, L, x0-1, y0-1)

def lampo(img, a, col=BIANCO):
    if a > 0.01: img.alpha_composite(Image.new("RGBA", (W, H), col + (int(255*cl(a)),)))

def sweep(img, t, start, dur=0.9, col=(255, 236, 190)):
    p = pr(t, start, dur)
    if p <= 0 or p >= 1: return
    L = Image.new("RGBA", (W//4, H//4), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x = (-600 + p * (W + 1200)) / 4
    d.polygon([(x, 0), (x + 55, 0), (x - 95, H/4), (x - 150, H/4)], fill=col + (80,))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(10)).resize((W, H), Image.BILINEAR))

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

def ruota_incolla(img, L, cx, cy, ang, scala=1.0, alpha=1.0):
    if alpha <= 0.01 or scala <= 0.02: return
    if scala != 1.0: L = L.resize((max(1, int(L.width*scala)), max(1, int(L.height*scala))), Image.BILINEAR)
    if ang: L = L.rotate(ang, Image.BICUBIC, expand=True)
    if alpha < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v*alpha)))
    incolla(img, L, int(cx - L.width/2), int(cy - L.height/2))

# ---------------- elementi ricorrenti ----------------
_ades = {}
def adesivo(img, testo, t, t0, cx=W/2, cy=300, size=68):
    """Adesivo crema con bordo verde, ruotato di -4°, entra con rimbalzo."""
    if testo not in _ades:
        f = F(BLACK, size); d = ImageDraw.Draw(Image.new("L", (1, 1)))
        lw = d.textlength(testo, font=f); w, h = int(lw + 90), int(size * 1.75)
        L = Image.new("RGBA", (w + 40, h + 40), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
        dd.rounded_rectangle((26, 30, w + 26, h + 30), 22, fill=(0, 0, 0, 110))
        L = L.filter(ImageFilter.GaussianBlur(8)); dd = ImageDraw.Draw(L)
        dd.rounded_rectangle((20, 20, w + 20, h + 20), 22, fill=CREMA + (255,), outline=VERDE + (255,), width=8)
        dd.text((20 + w/2, 20 + h/2), testo, font=f, fill=VERDE + (255,), anchor="mm")
        _ades[testo] = L
    p = eback(pr(t, t0, 0.45), 2.6)
    ruota_incolla(img, _ades[testo], cx, cy + (1-cl(p))*-60, -4, scala=0.4 + 0.6*p if p < 1 else 1.0, alpha=cl(p*1.5))

_timb = {}
def timbro_img(testo, col, size):
    k = (testo, col, size)
    if k not in _timb:
        f = F(BLACK, size); d = ImageDraw.Draw(Image.new("L", (1, 1)))
        lw = d.textlength(testo, font=f); w, h = int(lw + 110), int(size * 1.9)
        L = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
        c = col + (250,)
        dd.rounded_rectangle((10, 10, w + 10, h + 10), 26, fill=CREMA + (170,), outline=c, width=14)
        dd.rounded_rectangle((32, 32, w - 12, h - 12), 16, outline=c, width=5)
        dd.text((10 + w/2, 10 + h/2 + size*0.04), testo, font=f, fill=c, anchor="mm")
        # inchiostro irregolare: buchi casuali
        rng = np.random.default_rng(len(testo) + size)
        a = np.array(L.getchannel("A"), np.float32)
        noise = rng.random(a.shape)
        a[noise < 0.05] *= 0.4
        L.putalpha(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8)))
        _timb[k] = L
    return _timb[k]

def timbro(img, t, t0, testo="BOCCIATO", col=ROSSO, size=120, cx=W/2, cy=1030):
    if t < t0: return
    p = pr(t, t0, 0.15); s = 2.5 - 1.5 * eio(p)
    ruota_incolla(img, timbro_img(testo, col, size), cx, cy, 12, scala=s, alpha=0.35 + 0.65*p)
    # polvere d'inchiostro
    q = pr(t, t0 + 0.12, 0.6)
    if 0 < q < 1:
        rng = random.Random(int(t0 * 100))
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for _ in range(26):
            ang = rng.uniform(0, 2*math.pi); v = rng.uniform(180, 520); r0 = rng.uniform(4, 11)
            x = cx + math.cos(ang) * (220 + v*q); y = cy + math.sin(ang) * (110 + v*q*0.6)
            r = r0 * (1 - q)
            d.ellipse((x-r, y-r, x+r, y+r), fill=col + (int(220*(1-q)),))
        img.alpha_composite(L)

def frase(img, t, t0, testo, y=1420, size=74, col=CREMA, evid=(), passo=0.08):
    parole(img, y, testo, F(SERIF, size), col, t, t0, passo=passo, evidenzia=evid)

# ======================= SCENE (t locale, d durata) =======================
def s01(t, d):
    # zoom lento sulla fila, poi stacco veloce sul viso di Lucia
    img = kb("01-gancio-la-fila.jpg", 1.0, 0.5, 0.45)
    img = look(img, t, scuro=0.12 if t < 4.15 else 0)
    sfuma_alto(img, 0.42, 225)
    p = eo(pr(t, 0.05, 1.1)); n = int(round(792 * p))
    sc = 1.0 + 0.06 * math.sin(pr(t, 1.15, 0.5) * math.pi)
    a = 1 - pr(t, 3.9, 0.25)
    T(img, (W/2, 420), f"{n}", F(BLACK, 300), AMBRA, scala=sc, glow=26 if p >= 1 else 10, alpha=a)
    T(img, (W/2, 615), "POSTI", F(BLACK, 92), BIANCO, alpha=eo(pr(t, 1.1, 0.3)) * a, track=18)
    lampo(img, (1 - pr(t, 1.15, 0.3)) * 0.8 if t >= 1.15 else 0)
    # etichetta su Lucia
    e = eback(pr(t, 4.3, 0.4))
    if e > 0:
        rett(img, (W/2 - 330, 1180 - 60 + (1-cl(e))*40, W/2 + 330, 1180 + 60 + (1-cl(e))*40), AMBRA, r=60, alpha=cl(e))
        T(img, (W/2, 1180 + (1-cl(e))*40), "E POI C'È LUCIA  ↓", F(BLACK, 58), VERDE, alpha=cl(e), ombra=False)
    return scossa(img, t, [1.15, 4.25], 16)

def s02(t, d):
    # Lucia entra da destra con rimbalzo; lista 1-5 che si compone
    bg = Image.new("RGBA", (W, H), (40, 190, 180, 255))
    p = eback(pr(t, 0, 0.55), 1.4)
    fig = kb("00-personaggio-lucia.jpg", 1.0 + 0.02*math.sin(t*2.4), 0.5, 0.5)
    bg.alpha_composite(fig, (int((1 - p) * W * 0.9), 0)) if p < 1 else bg.alpha_composite(fig)
    img = look(bg, t)
    sfuma_alto(img, 0.3, 210); sfuma_basso(img, 0.6, 215)
    T(img, (W/2, 320), "IL PIANO DI LUCIA", F(BLACK, 82), CREMA, alpha=eo(pr(t, 0.3, 0.35)), track=4, glow=8)
    # lista vuota 1..5 a pennarello (cerchi + linee)
    for i in range(5):
        a = eback(pr(t, 1.6 + i*0.13, 0.35)); x = 180 + i*180; y = 1310
        if a <= 0: continue
        rett(img, (x - 70, y - 70, x + 70, y + 70), CREMA, r=70, alpha=cl(a), outline=VERDE, w=7)
        T(img, (x, y + 2), str(i+1), F(BLACK, 84), VERDE, alpha=cl(a), scala=0.6 + 0.4*cl(a), ombra=False)
        l = eo(pr(t, 1.95 + i*0.13, 0.35))
        if l > 0: rett(img, (x - 60, y + 92, x - 60 + 120*l, y + 102), AMBRA, r=5)
    T(img, (W/2, 1470), "metodi infallibili", F(SERIF, 64), LIME, alpha=eo(pr(t, 2.9, 0.4)))
    return img

def scena_metodo(nome_img, n, testo, punch, t, d, stamp_t, extra=None, kbf=None, timbro_size=120):
    img = kbf(t) if kbf else kb(nome_img, 1.0 + 0.08 * t / d, 0.5, 0.45)
    img = look(img, t)
    if extra: extra(img, t)
    sfuma_alto(img, 0.26, 190); sfuma_basso(img, 0.64, 230)
    adesivo(img, f"METODO N.{n}", t, 0.1)
    frase(img, t, 0.55, testo, y=1410, size=72)
    if punch: T(img, (W/2, 1545), punch[0], F(XBOLD, 46), LIME, alpha=eo(pr(t, punch[1], 0.35)))
    timbro(img, t, stamp_t, size=timbro_size, cy=1150)
    return scossa(img, t, [stamp_t], 24 if timbro_size > 130 else 18)

def s03(t, d):
    def polvere(img, t):
        rng = random.Random(3); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
        for i in range(60):
            x = (rng.uniform(300, 1000) + t * rng.uniform(-30, 40)) % W
            y = (rng.uniform(300, 1300) - t * rng.uniform(20, 70)) % H
            r = rng.uniform(1.5, 4.5); a = int(110 + 100 * math.sin(t*3 + i))
            dd.ellipse((x-r, y-r, x+r, y+r), fill=(255, 240, 210, max(0, a)))
        img.alpha_composite(L)
    kbf = lambda t: kb("02-metodo-fotocopia.jpg", 1.0 + 0.04 * eio(t / d), 0.45, 0.42)
    return scena_metodo(None, 1, "La fotocopia della fotocopia (del 2009)", ("non si legge più niente", 4.8), t, d, 6.9, polvere, kbf)

def s04(t, d):
    def kbf(t):
        j = 5 * math.sin(t * 63) if t > 5.5 else 0
        return kb("03-metodo-caffe.jpg", 1.06 + 0.05 * t / d, 0.5, 0.45, dx=j, dy=0.6*j*math.cos(t*37))
    def tazzine(img, t):
        n = int(1 + 13 * eio(pr(t, 1.6, 1.6)))
        if t > 1.5:
            vetro(img, (W - 300, 520, W - 60, 760), r=30, alpha=eo(pr(t, 1.5, 0.3)))
            T(img, (W - 180, 610), f"{n}", F(BLACK, 110), AMBRA, glow=12)
            T(img, (W - 180, 712), "CAFFÈ", F(XBOLD, 36), CREMA)
    return scena_metodo(None, 2, "Caffè n. 14 · ore 3:00", ("Lucia non sta studiando. Sta vibrando.", 3.9), t, d, 5.9, tazzine, kbf)

def s05(t, d):
    def kbf(t):
        z = 1.04 + 0.04 * t / d
        return kb("04-metodo-gruppo-chat.jpg", z, 0.52, 0.45)
    def notif(img, t):
        n = int(round(312 * eio(pr(t, 2.3, 1.5))))
        if t > 2.2:
            a = eback(pr(t, 2.2, 0.35)); s = 1 + 0.08 * math.sin(t * 18)
            rett(img, (W - 300, 520, W - 70, 680), ROSSO, r=80, alpha=cl(a))
            T(img, (W - 185, 600), f"{n}", F(BLACK, 92), BIANCO, scala=s, alpha=cl(a), ombra=False)
            T(img, (W - 185, 720), "vocali", F(XBOLD, 40), CREMA, alpha=cl(a))
    return scena_metodo(None, 3, "312 vocali da 7 minuti", ("nessuno ha capito la domanda", 4.7), t, d, 6.5, notif, kbf)

def s06(t, d):
    def scintille(img, t):
        rng = random.Random(6); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
        for i in range(22):
            x = rng.uniform(150, 950); y = rng.uniform(380, 1250)
            a = max(0.0, math.sin(t * rng.uniform(2, 5) + i)); r = 4 + 16 * a
            c = (255, 236, 160, int(230 * a))
            dd.line((x - r, y, x + r, y), fill=c, width=4); dd.line((x, y - r, x, y + r), fill=c, width=4)
        img.alpha_composite(L)
    def kbf(t):
        ang = 0
        im = kb("05-metodo-portafortuna.jpg", 1.08 + 0.05 * t / d, 0.5, 0.42)
        return im.rotate(ang, Image.BILINEAR, center=(W*0.62, H*0.25)) if ang else im
    return scena_metodo(None, 4, "Cornetto portafortuna", ("ottimo per il parcheggio", 3.2), t, d, 5.7, scintille, kbf)

def s07(t, d):
    kbf = lambda t: kb("06-metodo-tanto-crocette.jpg", 1.0, 0.5, 0.5)
    return scena_metodo(None, 5, "«Tanto è a crocette»", ("famose ultime parole", 3.3), t, d, 3.25, None, kbf, timbro_size=165)

def s08(t, d):
    if t < 0.8:
        return Image.new("RGBA", (W, H), (0, 0, 0, 255))
    tl = t - 0.8
    img = kb("07-la-svolta-allenamento.jpg", 1.0 + 0.06 * tl / d, 0.5, 0.45)
    img = look(img, t)
    lampo(img, (1 - pr(tl, 0, 0.5)) * 1.0)
    sfuma_alto(img, 0.22, 170); sfuma_basso(img, 0.6, 225)
    frase(img, tl, 0.3, "Poi Lucia ha scoperto l'unico metodo che funziona davvero.", y=1395, size=62)
    st = 4.4 - 0.8
    if tl >= st:
        p = eback(pr(tl, st, 0.35))
        T(img, (W/2, 330), "ALLENARSI.", F(BLACK, 150), AMBRA, alpha=cl(p), scala=0.6 + 0.4*p, glow=22)
    timbro(img, tl, st + 0.12, "PROMOSSO", VERDE_OK, 120, cy=1150)
    sweep(img, tl, st + 0.2)
    return scossa(img, tl, [st + 0.12], 22)

def s09(t, d):
    img = kb("07-la-svolta-allenamento.jpg", 1.0, 0.5, 0.5)
    img = look(img, t, scuro=0.25)
    sfuma_alto(img, 0.3, 200); sfuma_basso(img, 0.45, 235)
    logo(img, W/2, 290, 96, alpha=eo(pr(t, 0.1, 0.4)))
    vetro(img, (70, 760, W - 70, 1540), alpha=eo(pr(t, 2.5, 0.4)))
    p1 = eo(pr(t, 2.9, 1.0)); a1 = eo(pr(t, 2.8, 0.3))
    T(img, (300, 900), f"{int(round(24*p1))}", F(BLACK, 170), AMBRA, glow=16, alpha=a1)
    T(img, (300, 1030), "MODULI", F(BLACK, 54), CREMA, alpha=a1, track=6)
    p2 = eio(pr(t, 5.3, 1.3)); a2 = eo(pr(t, 5.2, 0.3))
    T(img, (760, 900), f"{int(round(430*p2))}", F(BLACK, 170), AMBRA, glow=16, alpha=a2)
    T(img, (760, 1030), "SIMULAZIONI", F(BLACK, 54), CREMA, alpha=a2, track=4)
    # icone play e PDF sotto i moduli
    if a1 > 0:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
        cx, cy = 230, 1110; dd.polygon([(cx-16, cy-20), (cx-16, cy+20), (cx+20, cy)], fill=LIME + (int(255*a1),)); img.alpha_composite(L)
        T(img, (330, 1110), "PDF", F(XBOLD, 34), LIME, alpha=a1, ombra=False)
    T(img, (760, 1110), "da 30 domande", F(XBOLD, 34), LIME, alpha=a2, ombra=False)
    # spunte verdi a cascata: risposte spiegate
    for i, s_ in enumerate(["videolezioni", "dispense", "risposte spiegate"]):
        a = eback(pr(t, 6.6 + i*0.35, 0.4))
        if a <= 0: continue
        y = 1220 + i * 98
        rett(img, (170, y - 34, 238, y + 34), VERDE_OK, r=34, alpha=cl(a))
        T(img, (204, y + 2), "✓", F(BLACK, 50), BIANCO, alpha=cl(a), ombra=False)
        T(img, (270, y), s_, F(XBOLD, 56), CREMA, alpha=cl(a), anc="lm")
    return img

def s10(t, d):
    gat = pr(t, 2.3, 1.2)
    img = kb("08-quando-vuoi-notturno.jpg", 1.0 + 0.04 * t / d + 0.45 * eio(gat), 0.5 - 0.03*eio(gat), 0.5 + 0.3*eio(gat))
    img = look(img, t)
    # luna che brilla (finestra in alto a destra)
    if gat < 0.5:
        L = Image.new("RGBA", (W//4, H//4), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
        g = 0.6 + 0.4 * math.sin(t * 3)
        dd.ellipse((W//4*0.8 - 22, H//4*0.36 - 22, W//4*0.8 + 22, H//4*0.36 + 22), fill=(255, 245, 200, int(120*g*(1-2*gat))))
        img.alpha_composite(L.filter(ImageFilter.GaussianBlur(8)).resize((W, H), Image.BILINEAR))
    sfuma_alto(img, 0.3, 200)
    T(img, (W/2, 320), "QUANDO VUOI", F(BLACK, 104), CREMA, alpha=eback(pr(t, 0.1, 0.4)), glow=8)
    T(img, (W/2, 440), "anche dopo il notturno", F(SERIF, 64), LIME, alpha=eo(pr(t, 0.9, 0.4)))
    e = eback(pr(t, 2.6, 0.35))
    if e > 0:
        rett(img, (W/2 - 270, 1430, W/2 + 270, 1520), CREMA, r=45, alpha=cl(e))
        T(img, (W/2, 1476), "*gatto non incluso", F(XBOLD, 46), VERDE, alpha=cl(e), ombra=False)
    return img

def s11(t, d):
    img = kb("09-in-tantissimi.jpg", 1.02 + 0.04 * t / d + 0.015*abs(math.sin(t*4)) * (1 - pr(t, 0, 1.5)), 0.5, 0.45)
    img = look(img, t)
    sfuma_alto(img, 0.3, 200)
    # coriandoli a spunta
    rng = random.Random(11); L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    f = F(BLACK, 44)
    dd = ImageDraw.Draw(L)
    for i in range(40):
        x = rng.uniform(40, W - 40) + 30 * math.sin(t * 2 + i); v = rng.uniform(280, 520)
        y = -80 + ((t * v + rng.uniform(0, H)) % (H + 160))
        c = [LIME, AMBRA, CREMA, VERDE_OK][i % 4]
        dd.text((x, y), "✓", font=f, fill=c + (230,), anchor="mm")
    img.alpha_composite(L)
    p = eback(pr(t, 0.1, 0.45))
    T(img, (W/2, 310), "IN TANTISSIMI", F(BLACK, 110), AMBRA, alpha=cl(p), scala=0.7 + 0.3*p, glow=14)
    T(img, (W/2, 430), "GIÀ ISCRITTI", F(BLACK, 80), CREMA, alpha=eo(pr(t, 0.45, 0.35)), track=6)
    return img

def s12(t, d):
    z = 1.0 + 0.10 * eio(t / d)
    img = kb("10-il-giorno-della-prova.jpg", 1.0 + 0.04 * t / d, 0.5, 0.5)
    # raggi di luce che si muovono dalle finestre
    L = Image.new("RGBA", (W//4, H//4), (0, 0, 0, 0)); dd = ImageDraw.Draw(L)
    for k in range(4):
        x = (W//4) * (0.2 + 0.2*k) + 20*math.sin(t*0.8 + k)
        dd.polygon([(x - 12, 0), (x + 12, 0), (x + 60, H//4), (x - 10, H//4)], fill=(255, 230, 160, 38))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR))
    img = look(img, t)
    sweep(img, t, 1.6, 1.4)
    return img

def s13(t, d):
    img = kb("11-finale-cta.jpg", 1.02 + 0.03 * t / d, 0.62, 0.5)
    img = look(img, t)
    a = eback(pr(t, 0.1, 0.5)); y = 330 - (1 - cl(a)) * 380
    rett(img, (70, y, 760, y + 420), CREMA, r=40, alpha=cl(a), outline=VERDE, w=6)
    T(img, (415, y + 120), "GRATIS", F(BLACK, 150), VERDE, alpha=cl(a), ombra=False)
    T(img, (415, y + 250), "per gli iscritti", F(BOLD, 48), VERDE, alpha=cl(a), ombra=False)
    T(img, (415, y + 325), "CISL FP Padova Rovigo", F(XBOLD, 52), VERDE, alpha=cl(a), ombra=False)
    b = eback(pr(t, 2.75, 0.5)); y2 = 800 - (1 - cl(b)) * 850
    if b > 0:
        rett(img, (70, y2, 760, y2 + 470), VERDE, r=40, alpha=cl(b) * 0.95, outline=AMBRA, w=6)
        T(img, (415, y2 + 115), "70 €", F(BLACK, 140), AMBRA, alpha=cl(b), glow=12)
        T(img, (415, y2 + 240), "per i non iscritti", F(BOLD, 48), CREMA, alpha=cl(b))
        T(img, (415, y2 + 310), "+ delega speciale", F(XBOLD, 50), CREMA, alpha=cl(b))
        T(img, (415, y2 + 390), "una tantum · senza rinnovi", F(XBOLD, 38), LIME, alpha=cl(b))
    sweep(img, t, 0.7)
    return img

_corn = None
def cornetto():
    global _corn
    if _corn is None:
        im = Image.open(IM("05-metodo-portafortuna.jpg")).convert("RGBA")
        c = im.crop((CORN_BOX)).resize((230, int(230 * (CORN_BOX[3]-CORN_BOX[1]) / (CORN_BOX[2]-CORN_BOX[0]))), Image.LANCZOS)
        m = Image.new("L", c.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, c.width-1, c.height-1), 30, fill=255)
        L = Image.new("RGBA", (c.width + 24, c.height + 24), (0, 0, 0, 0))
        ImageDraw.Draw(L).rounded_rectangle((0, 0, c.width + 23, c.height + 23), 40, fill=BIANCO + (255,))
        L.paste(c, (12, 12), m); _corn = L
    return _corn
CORN_BOX = (420, 850, 560, 1020)

def s14(t, d):
    img = kb("11-finale-cta.jpg", 1.05, 0.62, 0.5)
    img = look(img, t, scuro=0.1)
    sfuma_alto(img, 0.35, 215)
    parole(img, 300, "CI VUOLE UN MINUTO", F(BLACK, 80), CREMA, t, 0.05, passo=0.12, evidenzia=("minuto",))
    a = eback(pr(t, 0.3, 0.5)); s = 1 + 0.035 * math.sin(t * 5)
    if a > 0:
        q = IMG(A("qr", "qr-corso.png")); sz = int(330 * cl(a) * s); cx, cy = 400, 700
        rett(img, (cx - sz/2 - 24, cy - sz/2 - 24, cx + sz/2 + 24, cy + sz/2 + 24), BIANCO, r=30)
        img.alpha_composite(q.resize((sz, sz), Image.NEAREST), (int(cx - sz/2), int(cy - sz/2)))
    vetro(img, (30, 1060, 810, 1545), r=40, alpha=eo(pr(t, 1.3, 0.4)))
    c = eback(pr(t, 0.8, 0.5))
    rett(img, (50, 935, 790, 1035), AMBRA, r=50, alpha=cl(c))
    T(img, (420, 985), "bit.ly/corso-infermieri-cislfp", F(XBOLD, 40), VERDE, alpha=cl(c), ombra=False)
    # il cornetto vola in un angolo come adesivo
    k = eo(pr(t, 1.1, 0.6))
    if k > 0:
        x = W*0.5 + (W - 190 - W*0.5) * k; y = 1250 + (520 - 1250) * k
        ruota_incolla(img, cornetto(), x, y, 14 * k, scala=0.55 + 0.45*k)
    T(img, (420, 1110), "Il cornetto puoi tenerlo ;)", F(SERIF, 52), CREMA, alpha=eo(pr(t, 1.4, 0.4)))
    e = eo(pr(t, 2.3, 0.5))
    T(img, (420, 1200), "MA ISCRIVITI.", F(BLACK, 76), AMBRA, alpha=e, glow=12)
    f = eo(pr(t, 3.2, 0.5))
    logo(img, 420, 1350, 92, alpha=f)
    T(img, (420, 1480), "Poche promesse, molti fatti.", F(SERIF, 52), CREMA, alpha=f)
    sweep(img, t, 3.0)
    return img

FUNZ = {k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit() and len(k) == 3}

def carica_tempi():
    with open(os.path.join(BASE, "tempi.json"), encoding="utf-8") as f:
        return json.load(f)

def didascalia(img, s, tl, du):
    a = min(pr(tl, 0, 0.15), 1 - pr(tl, du - 0.15, 0.15))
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

def frame(TM, tg, didas=True):
    SC = TM["scene"]
    for i, sc in enumerate(SC):
        st, du = sc["inizio"], sc["durata"]
        if st <= tg < st + du or i == len(SC) - 1:
            tl = tg - st; CUR["scena"], CUR["t"] = sc["nome"], tl; img = FUNZ[sc["nome"]](tl, du)
            if i > 0 and tl < 0.2 and sc["nome"] != "s08" and sc["nome"] != "s01":
                p = SC[i-1]; CUR["scena"], CUR["t"] = p["nome"], p["durata"] - 0.001
                prev = FUNZ[p["nome"]](p["durata"] - 0.001, p["durata"]); CUR["scena"], CUR["t"] = sc["nome"], tl
                k = eio(tl / 0.2); z = 1 + 0.06 * k
                pv = prev.resize((int(W*z), int(H*z)), Image.BILINEAR).crop((int(W*(z-1)/2), int(H*(z-1)/2), int(W*(z-1)/2)+W, int(H*(z-1)/2)+H))
                img = Image.blend(pv, img, k)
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
    ap.add_argument("--istanti", help="secondi separati da virgola: salva quei fotogrammi in lavoro/anteprime/")
    ap.add_argument("--parte", help="es. 1/4: rende solo quella parte, senza audio")
    o = ap.parse_args()
    TM = carica_tempi(); durata = TM["durata"]
    out = os.path.join(LAV, "anteprime"); os.makedirs(out, exist_ok=True)
    if o.anteprima or o.istanti:
        ist = [float(x) for x in o.istanti.split(",")] if o.istanti else [sc["inizio"] + sc["durata"] * 0.85 for sc in TM["scene"]]
        for x in ist:
            frame(TM, x, not o.senza_didascalie).convert("RGB").save(os.path.join(out, f"t{x:06.2f}.jpg"), quality=82)
        print("Fotogrammi in", out); return
    n = int(round(durata * FPS))
    f0, f1 = 0, n
    if o.parte:
        k, tot = map(int, o.parte.split("/")); f0, f1 = n * (k-1) // tot, n * k // tot
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", o.uscita]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame(TM, f / FPS, not o.senza_didascalie).convert("RGB").tobytes())
        if f % 150 == 0: print(f"{f}/{f1}", file=sys.stderr, flush=True)
    p.stdin.close(); p.wait(); print("Fatto:", o.uscita)

if __name__ == "__main__":
    main()
