#!/usr/bin/env python3
"""
Motore comune dei video-kit verticali 1080x1920 (Meteo, Pianeta, Giada e successivi).
Ogni progetto ha il suo codice/render_*.py che importa questo modulo, imposta P (progetto) e definisce le scene.

Tempi: la voce HeyGen (lavoro/voce_heygen.json, con i tempi di ogni carattere) viene accelerata di ATEMPO
e ritardata di RITARDO; PAUSE = {indice_blocco: secondi} aggiunge silenzio prima di quel blocco.
tp("frase") restituisce l'istante FINALE in cui la voce comincia a dire quella frase.
"""
import argparse, json, math, os, random, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
BIANCO, NERO = (255, 255, 255), (0, 0, 0)

class Progetto:
    def __init__(self, base, atempo=1.15, ritardo=0.4, pause=None, coda=1.6, extra=1.10, jitter=0.0, q=None):
        self.base = base; self.kit = os.path.join(base, "kit"); self.lav = os.path.join(base, "lavoro")
        self.atempo, self.ritardo, self.pause, self.coda = atempo, ritardo, pause or {}, coda
        self.extra, self.jitter, self.q = extra, jitter, q            # q: passo a scatti (12 = stop motion), None = fluido
        v = json.load(open(os.path.join(self.lav, "voce_heygen.json"), encoding="utf-8"))
        self.blocchi = v["blocchi"]; self.car = v["caratteri"]; self.durata_grezza = v["durata"]
        self.testo = "".join(c["text"] for c in self.car)
        # punti di taglio della voce: a metà del silenzio prima di ogni blocco con pausa
        self.tagli = []
        for i, sec in sorted(self.pause.items()):
            a = self.blocchi[i - 1]["a"]; b = self.blocchi[i]["da"]
            self.tagli.append(((a + b) / 2, sec))
        self.durata = round(self.fin(self.blocchi[-1]["a"]) + coda, 2)
    def fin(self, traw):
        return self.ritardo + traw / self.atempo + sum(s for (c, s) in self.tagli if traw >= c)
    def tp(self, frase, occ=0, fine=False):
        i = -1
        for _ in range(occ + 1):
            i = self.testo.find(frase, i + 1)
            if i < 0: raise KeyError(f"frase non trovata nella voce: {frase!r}")
        c = self.car[i + len(frase) - 1] if fine else self.car[i]
        return round(self.fin(c["end_time"] if fine else c["start_time"]), 3)
    def blocco(self, k):
        b = self.blocchi[k]; return self.fin(b["da"]), self.fin(b["a"])

P = None
def usa(progetto):
    global P; P = progetto

A = lambda *p: os.path.join(P.kit, "assets", *p)
IM = lambda n: os.path.join(P.kit, "immagini", n)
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
def qt(t): return math.floor(t * P.q) / P.q if P.q else t
def rimbalzo(p):                                       # scala 0,6 -> 1,08 -> 1
    if p <= 0: return 0.0
    if p < 0.6: return 0.6 + 0.48 * eo(p / 0.6)
    return 1.08 - 0.08 * eio((p - 0.6) / 0.4)

# ---------------- clip e inquadrature ----------------
CUR = {"scena": None, "t": 0.0}
OFFSET, PINGPONG, VELOC = {}, {}, {}       # (clip, scena) -> secondi; clip -> n fotogrammi; clip -> velocità
_cov, _clipf = {}, {}
def clip_frame(base):
    d = os.path.join(P.lav, "clip", base)
    if base not in _clipf: _clipf[base] = sorted(os.listdir(d)) if os.path.isdir(d) else []
    fr = _clipf[base]
    if not fr: return None
    ct = max(0.0, qt(CUR["t"]) * VELOC.get(base, 1.0) + OFFSET.get((base, CUR["scena"]), 0.0))
    n = len(fr); k = int(ct * 24)
    if base in PINGPONG or k >= n:            # oltre la fine: avanti e indietro, mai fermo
        m = PINGPONG.get(base, n); k = k % (2*m - 2)
        if k >= m: k = 2*m - 2 - k
    return os.path.join(d, fr[min(n - 1, k)])

def copertura(base):
    src = clip_frame(base) or IM(base + ".jpg")
    if src not in _cov:
        if len(_cov) > 6: _cov.clear()
        im = Image.open(src).convert("RGBA")
        s = max(W / im.width, H / im.height) * P.extra
        _cov[src] = im.resize((int(im.width * s), int(im.height * s)), Image.BILINEAR)
    return _cov[src]

def kb(base, z=1.0, cx=0.5, cy=0.5, dx=0, dy=0):
    """Inquadratura a copertura (mai deformata): z>=1 ingrandisce, cx/cy centro relativo."""
    big = copertura(base); s = z * (big.width / P.extra) / big.width
    if P.jitter:
        rng = random.Random(int(qt(CUR["t"]) * 12) * 7 + hash(base) % 97)
        dx += rng.uniform(-P.jitter, P.jitter); dy += rng.uniform(-P.jitter, P.jitter)
    cw, ch = W / s, H / s
    x0 = cl(cx * big.width - cw/2 + dx / s, 0, big.width - cw)
    y0 = cl(cy * big.height - ch/2 + dy / s, 0, big.height - ch)
    return big.transform((W, H), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch), Image.BILINEAR)

# ---------------- look ----------------
_vg = {}
def vignetta(img, col=(10, 10, 20), forza=110, r0=0.65):
    k = (col, forza, r0)
    if k not in _vg:
        y, x = np.ogrid[:H, :W]
        r = np.sqrt(((x - W/2)/(W/2))**2 + ((y - H/2)/(H/2))**2)
        v = np.zeros((H, W, 4), np.uint8); v[..., 0:3] = col
        v[..., 3] = (np.clip((r - r0) / 0.8, 0, 1) ** 1.6 * forza).astype(np.uint8)
        _vg[k] = Image.fromarray(v, "RGBA")
    img.alpha_composite(_vg[k])

def velo(img, col, a):
    if a > 0.004: img.alpha_composite(Image.new("RGBA", (W, H), col + (int(255 * cl(a)),)))

def satura(img, k):
    """k<1 desatura, k>1 satura."""
    if abs(k - 1) < 0.01: return img
    from PIL import ImageEnhance
    return ImageEnhance.Color(img.convert("RGB")).enhance(k).convert("RGBA")

_sf = {}
def sfuma(img, alto=True, quota=0.28, forza=170, col=(10, 14, 30)):
    k = (alto, quota, forza, col)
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

def ruota_incolla(img, L, cx, cy, ang=0, scala=1.0, alpha=1.0):
    if alpha <= 0.01 or scala <= 0.02: return
    if scala != 1.0: L = L.resize((max(1, int(L.width*scala)), max(1, int(L.height*scala))), Image.BILINEAR)
    if ang: L = L.rotate(ang, Image.BICUBIC, expand=True)
    if alpha < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v*alpha)))
    incolla(img, L, int(cx - L.width/2), int(cy - L.height/2))

def T(img, xy, s, f, col, alpha=1.0, ombra=True, anc="mm", glow=0, contorno=0, col_c=NERO):
    if alpha <= 0.01 or not s: return
    tmp = ImageDraw.Draw(Image.new("L", (1, 1))); bx = tmp.textbbox(xy, s, font=f, anchor=anc, stroke_width=contorno)
    m = max(30, glow * 3) + 10; x0, y0 = int(bx[0]) - m, int(bx[1]) - m
    w, h = int(bx[2] - bx[0]) + 2*m, int(bx[3] - bx[1]) + 2*m
    loc = (xy[0] - x0, xy[1] - y0); L = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if ombra:
        S = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(S).text(loc, s, font=f, fill=(0, 0, 0, int(170*alpha)), anchor=anc, stroke_width=contorno)
        L.alpha_composite(S.filter(ImageFilter.GaussianBlur(8)), (0, 5))
    if glow:
        G = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(G).text(loc, s, font=f, fill=col + (int(230*alpha),), anchor=anc)
        G = G.filter(ImageFilter.GaussianBlur(glow)); L.alpha_composite(G); L.alpha_composite(G)
    ImageDraw.Draw(L).text(loc, s, font=f, fill=col + (int(255*alpha),), anchor=anc,
                           stroke_width=contorno, stroke_fill=col_c + (int(255*alpha),))
    incolla(img, L, x0, y0)

def rett(img, box, col, r=0, alpha=1.0, outline=None, w=0):
    if alpha <= 0.01: return
    x0, y0 = int(box[0]) - 2 - w, int(box[1]) - 2 - w
    L = Image.new("RGBA", (int(box[2]-box[0]) + 5 + 2*w, int(box[3]-box[1]) + 5 + 2*w), (0, 0, 0, 0))
    ImageDraw.Draw(L).rounded_rectangle((2 + w, 2 + w, box[2]-box[0]+2+w, box[3]-box[1]+2+w), r, fill=col + (int(255*alpha),) if col else None,
                                         outline=outline + (int(255*alpha),) if outline else None, width=w)
    incolla(img, L, x0, y0)

def lampo(img, a, col=(255, 250, 235)): velo(img, col, a)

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

def logo(img, cx, cy, h, alpha=1.0, fondo=BIANCO):
    lg = IMG(A("logo", "logo-cisl-fp-padova-rovigo.png"))
    w = int(lg.width * h / lg.height); l = lg.resize((w, h), Image.LANCZOS); p = int(h * 0.24)
    if fondo: rett(img, (cx - w/2 - p, cy - h/2 - p, cx + w/2 + p, cy + h/2 + p), fondo, r=int(h*0.28), alpha=alpha)
    if alpha < 1: l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(l, (int(cx - w/2), int(cy - h/2)))

def qr(img, cx, cy, sz, alpha=1.0, cornice=BIANCO, bordo=None, r=30):
    if alpha <= 0.01 or sz < 4: return
    q = IMG(A("qr", "qr-corso.png")).resize((int(sz), int(sz)), Image.NEAREST)
    rett(img, (cx - sz/2 - 26, cy - sz/2 - 26, cx + sz/2 + 26, cy + sz/2 + 26), cornice, r=r, alpha=alpha, outline=bordo, w=6 if bordo else 0)
    if alpha < 1: q.putalpha(q.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(q, (int(cx - sz/2), int(cy - sz/2)))

def conta(t, t0, d, n, f=eo): return int(round(n * f(pr(t, t0, d))))

# ---------------- particelle generiche ----------------
def scintille(img, t, box, n=22, seed=6, col=(255, 236, 160), dim=18):
    rng = random.Random(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        x = rng.uniform(box[0], box[2]); y = rng.uniform(box[1], box[3])
        a = max(0.0, math.sin(t * rng.uniform(2, 5) + i)); r = 4 + dim * a; c = col + (int(240 * a),)
        d.line((x - r, y, x + r, y), fill=c, width=5); d.line((x, y - r, x, y + r), fill=c, width=5)
    img.alpha_composite(L)

def stelle(img, t, box, n=40, seed=2, col=(255, 255, 240)):
    rng = random.Random(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        x = rng.uniform(box[0], box[2]); y = rng.uniform(box[1], box[3]); a = 0.35 + 0.65 * max(0, math.sin(t * rng.uniform(1.5, 4) + i * 1.7))
        r = rng.uniform(1.5, 4) * (0.7 + 0.5 * a); d.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * a),))
    img.alpha_composite(L)

def pioggia(img, t, n=140, seed=4, col=(200, 215, 235), alfa=120, ang=0.18, vel=2200, lung=46):
    rng = random.Random(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        x0 = rng.uniform(-200, W + 100); ph = (t * vel / H + rng.random()) % 1.0; y = ph * (H + 200) - 100
        x = x0 + y * ang; d.line((x, y, x + lung * ang, y + lung), fill=col + (alfa,), width=3)
    img.alpha_composite(L)

def fogli(img, t, t0=0.0, n=16, seed=8, col=(250, 250, 245), area=(0, W), y0=-120, vel=(200, 340), dim=(46, 70)):
    """Fogli che cadono ondeggiando."""
    if t < t0: return
    tt = t - t0; rng = random.Random(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i in range(n):
        v = rng.uniform(*vel); x = rng.uniform(*area) + 60 * math.sin(tt * rng.uniform(1.2, 2.4) + i)
        y = y0 + ((tt * v + rng.uniform(0, H)) % (H + 240)) - 120 if t0 == 0 else y0 + tt * v - rng.uniform(0, 600)
        if y < -100 or y > H + 100: continue
        w = rng.uniform(*dim); h = w * 1.3; ang = 30 * math.sin(tt * rng.uniform(1.5, 3) + i)
        f = Image.new("RGBA", (int(w) + 4, int(h) + 4), (0, 0, 0, 0)); fd = ImageDraw.Draw(f)
        fd.rectangle((2, 2, w + 1, h + 1), fill=col + (240,), outline=(170, 170, 170, 200), width=2)
        for k in range(4): fd.line((8, 12 + k * h / 5, w - 6, 12 + k * h / 5), fill=(150, 150, 160, 180), width=2)
        f = f.rotate(ang, Image.BICUBIC, expand=True); L.alpha_composite(f, (int(x - f.width/2), int(y - f.height/2)))
    img.alpha_composite(L)

def raggi(img, t, cx, cy, a, col=(255, 220, 120), n=12, lung=1500, larg=0.07, vel=0.25):
    if a <= 0.01: return
    L = Image.new("RGBA", (W//4, H//4), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = (cx/4, cy/4); R = lung / 4
    for k in range(n):
        g = k * 2 * math.pi / n + t * vel
        d.polygon([c, (c[0] + R*math.cos(g - larg), c[1] + R*math.sin(g - larg)), (c[0] + R*math.cos(g + larg), c[1] + R*math.sin(g + larg))], fill=col + (int(70 * a),))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(5)).resize((W, H), Image.BILINEAR))

def alone(img, cx, cy, r, col, a):
    if a <= 0.01: return
    L = Image.new("RGBA", (W//4, H//4), (0, 0, 0, 0))
    ImageDraw.Draw(L).ellipse(((cx - r)/4, (cy - r)/4, (cx + r)/4, (cy + r)/4), fill=col + (int(255 * cl(a)),))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(r / 10)).resize((W, H), Image.BILINEAR))

def iride(img, p, cx=W/2, cy=H/2, col=NERO):
    """Chiusura a iride: p 0 -> aperto, 1 -> chiuso."""
    if p <= 0: return
    r = (1 - eio(p)) * math.hypot(W, H) * 0.6
    m = Image.new("L", (W//2, H//2), 255); ImageDraw.Draw(m).ellipse(((cx - r)/2, (cy - r)/2, (cx + r)/2, (cy + r)/2), fill=0)
    L = Image.new("RGBA", (W, H), col + (255,)); L.putalpha(m.resize((W, H), Image.BILINEAR)); img.alpha_composite(L)

# ---------------- didascalie ----------------
STILE_DID = {"font": "Inter-ExtraBold.otf", "size": 44, "fondo": (0, 0, 0), "alfa": 140, "col": BIANCO}
def didascalia(img, s, tl, du):
    a = min(pr(tl, 0, 0.12), 1 - pr(tl, du - 0.12, 0.12))
    if a <= 0 or not s: return
    st = STILE_DID; f = F(st["font"], st["size"]); d = ImageDraw.Draw(img); righe, cur = [], ""
    for w in s.split():
        if d.textlength((cur + " " + w).strip(), font=f) <= 940: cur = (cur + " " + w).strip()
        else: righe.append(cur); cur = w
    righe.append(cur)
    L = Image.new("RGBA", (W, 160), st["fondo"] + (int(st["alfa"] * a),)); img.alpha_composite(L, (0, 1600))
    y0 = 1680 - (len(righe) - 1) * 28
    for i, r in enumerate(righe): T(img, (W/2, y0 + i*56), r, f, st["col"], alpha=a, ombra=False)

def costruisci_didascalie(lista):
    """lista: (frase_della_voce, testo_mostrato). Fine = inizio della successiva (o fine del blocco + 0,3)."""
    out = []
    for i, (anc, testo) in enumerate(lista):
        da = P.tp(anc)
        k = max(j for j, b in enumerate(P.blocchi) if P.fin(b["da"]) <= da + 0.01)
        fine_b = P.blocco(k)[1] + 0.35
        a = min(P.tp(lista[i+1][0]) - 0.1, fine_b) if i + 1 < len(lista) else P.durata - 0.2
        out.append({"da": round(max(0, da - 0.08), 2), "a": round(a, 2), "testo": testo})
    return out

# ---------------- montaggio delle scene ----------------
SCENE, DIDAS, FUNZ = [], [], {}
TRANS = {"tipo": "dissolvenza", "dur": 0.25}      # "dissolvenza", "iride", "tendina", "nessuna"
SENZA_TRANS = set()

def transizione(prev, img, k, tipo):
    if tipo == "iride":
        m = Image.new("L", (W//4, H//4), 0); r = k * 1150 / 4
        ImageDraw.Draw(m).ellipse((W//8 - r, H//8 - r, W//8 + r, H//8 + r), fill=255)
        prev.paste(img, (0, 0), m.filter(ImageFilter.GaussianBlur(3)).resize((W, H), Image.BILINEAR)); return prev
    if tipo == "tendina":
        x = int(W * k); m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).polygon([(0, 0), (x + 300, 0), (x, H), (0, H)], fill=255)
        prev.paste(img, (0, 0), m); return prev
    return Image.blend(prev, img, k)

def frame(tg, didas=True):
    for i, sc in enumerate(SCENE):
        st, du = sc["inizio"], sc["durata"]
        if st <= tg < st + du or i == len(SCENE) - 1:
            tl = tg - st; CUR["scena"], CUR["t"] = sc["nome"], tl; img = FUNZ[sc["nome"]](tl, du)
            dt = TRANS["dur"]
            if i > 0 and tl < dt and sc["nome"] not in SENZA_TRANS and TRANS["tipo"] != "nessuna":
                p = SCENE[i-1]; CUR["scena"], CUR["t"] = p["nome"], p["durata"] + tl
                prev = FUNZ[p["nome"]](p["durata"] + tl, p["durata"]); CUR["scena"], CUR["t"] = sc["nome"], tl
                img = transizione(prev.convert("RGBA"), img.convert("RGBA"), eio(tl / dt), sc.get("trans", TRANS["tipo"]))
            break
    if didas:
        for c in DIDAS:
            if c["da"] <= tg < c["a"]:
                didascalia(img, c["testo"], tg - c["da"], c["a"] - c["da"]); break
    return img

def scene_da_inizi(inizi):
    """inizi: lista (nome, istante). Le durate arrivano fino alla scena dopo; l'ultima fino a P.durata."""
    out = []
    for i, (n, t0) in enumerate(inizi):
        t1 = inizi[i+1][1] if i + 1 < len(inizi) else P.durata
        out.append({"nome": n, "inizio": round(t0, 3), "durata": round(t1 - t0, 3)})
    return out

def main(funz):
    FUNZ.update(funz)
    ap = argparse.ArgumentParser()
    ap.add_argument("--uscita", default=os.path.join(P.lav, "video-solo.mp4"))
    ap.add_argument("--anteprima", action="store_true"); ap.add_argument("--senza-didascalie", action="store_true")
    ap.add_argument("--istanti"); ap.add_argument("--parte"); ap.add_argument("--tempi", action="store_true")
    o = ap.parse_args()
    if o.tempi:
        json.dump({"durata": P.durata, "atempo": P.atempo, "ritardo": P.ritardo, "tagli_voce": P.tagli,
                   "scene": SCENE, "didascalie": DIDAS}, open(os.path.join(P.base, "tempi.json"), "w"), ensure_ascii=False, indent=1)
        for s in SCENE: print(s["nome"], s["inizio"], s["durata"])
        print("durata", P.durata); return
    out = os.path.join(P.lav, "anteprime"); os.makedirs(out, exist_ok=True)
    if o.anteprima or o.istanti:
        ist = [float(x) for x in o.istanti.split(",")] if o.istanti else [sc["inizio"] + sc["durata"] * 0.8 for sc in SCENE]
        for x in ist: frame(x, not o.senza_didascalie).convert("RGB").save(os.path.join(out, f"t{x:06.2f}.jpg"), quality=82)
        print("Fotogrammi in", out); return
    n = int(round(P.durata * FPS)); f0, f1 = 0, n
    if o.parte:
        k, tot = map(int, o.parte.split("/")); f0, f1 = n * (k-1) // tot, n * k // tot
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", o.uscita]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        p.stdin.write(frame(f / FPS, not o.senza_didascalie).convert("RGB").tobytes())
        if f % 150 == 0: print(f"{f}/{f1}", file=sys.stderr, flush=True)
    p.stdin.close(); p.wait(); print("Fatto:", o.uscita)
