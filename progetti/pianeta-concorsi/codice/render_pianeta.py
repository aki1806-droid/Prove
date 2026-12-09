#!/usr/bin/env python3
"""
«Il pianeta dei concorsi» — CISL FP Padova Rovigo. Video verticale 1080x1920, 30 fps.
Documentario naturalistico a gouache con Paolo (clip HeyGen delle immagini del kit), grafica da taccuino del naturalista.

Uso (dalla cartella progetti/pianeta-concorsi):
    python3 codice/render_pianeta.py --tempi | --anteprima | --parte 1/4 --uscita lavoro/p1.mp4
Motore comune: strumenti-kit/motore_kit.py. Voce «Luca» (HeyGen) a 1,15x, 0,5 s di respiro prima della sorgente.
"""
import math, os, random, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
from motore_kit import *
import motore_kit as M
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

P = Progetto(BASE, atempo=1.15, ritardo=0.4, pause={6: 0.5}, coda=1.8)
usa(P)
tp = P.tp

SALVIA, OCRA, AVORIO, MARRONE = (122, 158, 126), (212, 163, 115), (250, 243, 224), (92, 64, 51)
INCH = (150, 62, 40); SCURO = (34, 26, 18)
LB, LR, LI, LBI, XB = "Lora-Bold.ttf", "Lora-Regular.ttf", "Lora-Italic.ttf", "Lora-BoldItalic.ttf", "Inter-ExtraBold.otf"
M.STILE_DID.update({"fondo": (30, 22, 14), "alfa": 150})
M.TRANS.update({"tipo": "dissolvenza", "dur": 0.4})

# ---------------- carta del taccuino ----------------
_carta = {}
def carta(w, h, seed=1):
    k = (w, h)
    if k not in _carta:
        rng = np.random.default_rng(seed); a = np.zeros((h, w, 4), np.uint8)
        n = rng.normal(0, 6, (h, w)); base = np.array(AVORIO, np.float32)
        for c in range(3): a[..., c] = np.clip(base[c] + n - (2 if c == 2 else 0), 0, 255)
        a[..., 3] = 250; _carta[k] = Image.fromarray(a, "RGBA")
    return _carta[k].copy()

def matita(d, box, col=MARRONE, w=3, seed=2):
    """Riquadro doppio tracciato a matita, leggermente irregolare."""
    rng = random.Random(seed); x0, y0, x1, y1 = box
    for off, ww in [(0, w), (9, max(1, w - 1))]:
        pts = [(x0 + off, y0 + off), (x1 - off, y0 + off), (x1 - off, y1 - off), (x0 + off, y1 - off), (x0 + off, y0 + off)]
        for (a, b) in zip(pts, pts[1:]):
            d.line((a[0] + rng.uniform(-1.5, 1.5), a[1] + rng.uniform(-1.5, 1.5), b[0] + rng.uniform(-1.5, 1.5), b[1] + rng.uniform(-1.5, 1.5)),
                   fill=col + (200,), width=ww)

def foglia(d, cx, cy, s, col=SALVIA):
    d.ellipse((cx - s, cy - s*0.45, cx + s, cy + s*0.45), fill=col + (230,))
    d.line((cx - s*1.2, cy, cx + s*0.9, cy), fill=MARRONE + (200,), width=3)

_card = {}
def scheda_img(righe, pad=(52, 30), larg=None, etichetta=None, foglie=True):
    """righe: (testo, font, size, colore). Etichetta: piccola intestazione in corsivo sopra."""
    k = (tuple(righe), pad, larg, etichetta, foglie)
    if k in _card: return _card[k]
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    fs = [(s, F(f, sz), col) for (s, f, sz, col) in righe]
    hs = [int(f.size * 1.25) for _, f, _ in fs]
    w = larg or int(max(d0.textlength(s, font=f) for s, f, _ in fs) + 2*pad[0])
    h = int(sum(hs) + 2*pad[1])
    L = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle((36, 42, w + 36, h + 42), fill=(30, 20, 10, 110))
    L = L.filter(ImageFilter.GaussianBlur(10))
    L.alpha_composite(carta(w, h), (30, 30)); d = ImageDraw.Draw(L)
    matita(d, (40, 40, w + 20, h + 20), seed=len(righe) + w)
    if foglie: foglia(d, w + 4, 52, 20); foglia(d, 52, h + 10, 16, OCRA)
    y = 30 + pad[1]
    for (s, f, c), hh in zip(fs, hs):
        d.text((30 + w/2, y + hh/2), s, font=f, fill=c + (255,), anchor="mm"); y += hh
    if etichetta:
        fe = F(LI, 34); we = d0.textlength(etichetta, font=fe) + 40
        d.rectangle((30 + w/2 - we/2, 14, 30 + w/2 + we/2, 56), fill=MARRONE + (255,))
        d.text((30 + w/2, 35), etichetta, font=fe, fill=AVORIO + (255,), anchor="mm")
    _card[k] = L
    return L

def R(s, sz=60, col=MARRONE, f=LB): return (s, f, sz, col)

def scheda(img, t, t0, righe, cx, cy, ang=0, uscita=None, **kw):
    p = pr(t, t0, 0.42)
    if p <= 0: return
    a = cl(p * 2.5) * (1 - pr(t, uscita, 0.3) if uscita is not None else 1)
    ruota_incolla(img, scheda_img(righe, **kw), cx, cy, ang, scala=rimbalzo(p), alpha=a)

_tim = {}
def timbro_img(testo, size=56):
    if testo not in _tim:
        righe = testo.split("\n"); f = F(LB, size); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
        w = int(max(d0.textlength(r, font=f) for r in righe) + 150); h = int(len(righe) * size * 1.2 + 90)
        L = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = INCH + (240,)
        d.ellipse((10, 10, w + 10, h + 10), outline=c, width=10); d.ellipse((26, 26, w - 6, h - 6), outline=c, width=4)
        d.text((10 + w/2, 26 + 18), "ESITO", font=F(LI, 30), fill=c, anchor="mm")
        for i, r in enumerate(righe): d.text((10 + w/2, 10 + 52 + (i + 0.5) * size * 1.2), r, font=f, fill=c, anchor="mm")
        a = np.array(L.getchannel("A"), np.float32); a[np.random.default_rng(len(testo)).random(a.shape) < 0.07] *= 0.35
        L.putalpha(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))); _tim[testo] = L
    return _tim[testo]

def timbro(img, t, t0, testo, cx=W/2, cy=1250, ang=-8, size=56):
    """Scala 2 -> 1 in 4 fotogrammi; la scena poi scuote lo schermo di 8 px per 6 fotogrammi."""
    if t < t0: return
    p = pr(t, t0, 4 / FPS); ruota_incolla(img, timbro_img(testo, size), cx, cy, ang, scala=2 - eio(p), alpha=0.4 + 0.6*p)

def mirino(img, t, t0, cx, cy, r=330, fuoco=0.0):
    """Cannocchiale: tutto scuro fuori dal cerchio, reticolo e tacche; fuoco 0 -> sfocato, 1 -> nitido."""
    a = eo(pr(t, t0, 0.5))
    if a <= 0: return img
    if fuoco < 1:
        sf = img.filter(ImageFilter.GaussianBlur(10 * (1 - fuoco))); img = Image.blend(img, sf, 1.0)
    m = Image.new("L", (W//2, H//2), int(225 * a)); ImageDraw.Draw(m).ellipse(((cx - r)/2, (cy - r)/2, (cx + r)/2, (cy + r)/2), fill=0)
    L = Image.new("RGBA", (W, H), (12, 10, 6, 255)); L.putalpha(m.filter(ImageFilter.GaussianBlur(6)).resize((W, H), Image.BILINEAR))
    img.alpha_composite(L)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = (245, 240, 225, int(200 * a))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c, width=4)
    for s in (-1, 1):
        d.line((cx + s * r * 0.25, cy, cx + s * r * 0.92, cy), fill=c, width=3); d.line((cx, cy + s * r * 0.25, cx, cy + s * r * 0.92), fill=c, width=3)
    for k in range(-4, 5):
        if k: d.line((cx + k * r * 0.18, cy - 10, cx + k * r * 0.18, cy + 10), fill=c, width=2)
    img.alpha_composite(L)
    return img

def lucciole(img, t, box, n=18, seed=9):
    rng = random.Random(seed); L = Image.new("RGBA", (W//2, H//2), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        x = rng.uniform(box[0], box[2]) + 40 * math.sin(t * rng.uniform(0.3, 0.8) + i); y = rng.uniform(box[1], box[3]) + 30 * math.cos(t * rng.uniform(0.3, 0.7) + i)
        a = max(0, math.sin(t * rng.uniform(1.5, 3.5) + i * 2)); r = 6 + 6 * a
        d.ellipse(((x - r)/2, (y - r)/2, (x + r)/2, (y + r)/2), fill=(255, 236, 140, int(230 * a)))
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(2)).resize((W, H), Image.BILINEAR))

def taccuino(img, t, voci, x0=70, y0=250, larg=W - 140, titolo="TACCUINO DI CAMPO"):
    """Pagina del naturalista con le voci che compaiono: (istante, funzione_testo)."""
    a = eo(pr(t, voci[0][0] - 0.25, 0.4))
    if a <= 0: return
    n = sum(1 for v in voci if t >= v[0] - 0.2); h = 120 + n * 104
    pg = carta(larg, h); d = ImageDraw.Draw(pg)
    for k in range(n + 1): d.line((40, 112 + k * 104, larg - 40, 112 + k * 104), fill=(205, 190, 160, 255), width=2)
    matita(d, (8, 8, larg - 8, h - 8), seed=4)
    d.text((larg/2, 62), titolo, font=F(LBI, 44), fill=SALVIA + (255,), anchor="mm")
    if a < 1: pg.putalpha(pg.getchannel("A").point(lambda v: int(v * a)))
    rett(img, (x0 + 8, y0 + 12, x0 + larg + 8, y0 + h + 12), (30, 20, 10), alpha=0.3 * a)
    img.alpha_composite(pg, (x0, y0))
    for i, (st, s) in enumerate(voci):
        e = eo(pr(t, st, 0.35))
        if e <= 0: continue
        yy = y0 + 165 + i * 104
        T(img, (x0 + 60 + (1 - e) * 30, yy), s(t), F(LB, 50), MARRONE, alpha=e, ombra=False, anc="lm")
        # spunta a matita
        c = pr(t, st + 0.5, 0.3)
        if c > 0:
            L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(L); px, py = x0 + larg - 90, yy
            pts = [(px - 22, py), (px - 6, py + 18), (px + 26, py - 22)]; m = c * 2
            dd.line((pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * min(1, m), pts[0][1] + (pts[1][1] - pts[0][1]) * min(1, m))), fill=SALVIA + (255,), width=8)
            if m > 1: dd.line((pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * (m - 1), pts[1][1] + (pts[2][1] - pts[1][1]) * (m - 1))), fill=SALVIA + (255,), width=8)
            img.alpha_composite(L)

# ======================= SCENE =======================
def doc(img, scuro=0.0):
    velo(img, (20, 14, 8), scuro); vignetta(img, (40, 26, 10), 120); return img

def s01(t, d):
    img = kb("01-alba-savana", 1.0 + 0.04 * t / d, 0.5, 0.5)
    k = eo(pr(t, 0, 1.6)); doc(img, 0.35 * (1 - k)); sfuma(img, True, 0.28, 120, (40, 26, 10))
    a = eo(pr(t, 0.3, 0.9))
    if a > 0:
        T(img, (W/2, 330 - 20 * (1 - a)), "IL PIANETA", F(LB, 104), AVORIO, alpha=a)
        T(img, (W/2, 450 - 20 * (1 - a)), "DEI CONCORSI", F(LB, 82), AVORIO, alpha=a)
        ImageDraw.Draw(img).line((W/2 - 260 * a, 528, W/2 + 260 * a, 528), fill=OCRA + (int(255 * a),), width=4)
        T(img, (W/2, 580), "un documentario", F(LI, 44), AVORIO, alpha=eo(pr(t, 0.9, 0.6)))
    s = tp("settecentonovantadue") - 0.2
    if t >= s:
        n = conta(t, s, 1.2, 792)
        scheda(img, t, s, [R("Habitat: Azienda Zero", 44, SALVIA, LBI), R(f"{n} posti", 80)], W/2, 820, ang=-2)
    return img

def s02(t, d):
    t0 = SC["s02"]
    img = kb("01-alba-savana", 1.0 + 0.05 * (SC["s02"] + t) / (SC["s02"] + d), 0.5, 0.5)
    doc(img); f = eio(pr(t, 0.6, 0.9))
    img = mirino(img, t, 0.0, W/2, 1020, r=300, fuoco=f)
    scheda(img, t, 0.9, [R("Infermiere candidato", 54), R("specie rara", 44, SALVIA, LBI)], W/2, 470, ang=-2, etichetta="Scheda specie")
    if t > tp("Osserviamolo") - t0: T(img, (W/2, 1420), "shhh…", F(LI, 56), AVORIO, alpha=eo(pr(t, tp("Osserviamolo") - t0, 0.4)))
    return img

def fallimento(base, t, d, righe, etichetta, stamp, t_stamp, extra=None, kbz=None, scuro=0.0, pos=(W/2, 1250)):
    img = kbz(t) if kbz else kb(base, 1.0 + 0.05 * t / d, 0.5, 0.5)
    doc(img, scuro); sfuma(img, True, 0.26, 120, (40, 26, 10))
    if extra: extra(img, t)
    scheda(img, t, 0.05, righe, W/2, 420, ang=-2, etichetta=etichetta)
    timbro(img, t, t_stamp, stamp, cx=pos[0], cy=pos[1])
    return scossa(img, t, [t_stamp + 4 / FPS], 8, 6 / FPS)

def s03(t, d):
    t0 = SC["s03"]
    def extra(img, t): fogli(img, t, 0, n=10, seed=3, col=(252, 248, 236))
    def kbz(t):
        j = 5 * math.sin(t * 7) * pr(t, tp("Non reggono") - t0 - 0.6, 0.4)
        return kb("02-nido-fotocopie", 1.0 + 0.05 * t / d, 0.5, 0.5, dx=j)
    return fallimento("02-nido-fotocopie", t, d, [R("nidi di fotocopie", 60)], "Comportamento", "NON REGGONO",
                      tp("Non reggono") - t0, extra, kbz)

def s04(t, d):
    t0 = SC["s04"]
    def extra(img, t):
        lucciole(img, t, (60, 700, W - 60, 1500))
        ist = [(1.3, 1), (2.0, 2), (tp("Molto") - t0, 3), (tp("Troppo") - t0, 7)]
        n, tl = 0, 0
        for (s, v) in ist:
            if t >= s: n, tl = v, s
        if n:
            k = int(3 + 4 * eo(pr(t, tl, 0.3))) if n == 7 else n
            p = pr(t, tl, 0.3)
            ruota_incolla(img, scheda_img([R("tazze", 36, SALVIA, LBI), R(f"{k}", 96)], larg=220, pad=(10, 14), foglie=False), W - 170, 780, 4, scala=rimbalzo(max(0.6, p)))
    return fallimento("03-abbeveratoio-caffe", t, d, [R("caffè dopo il turno", 58)], "Abitudini notturne", "TROPPO",
                      tp("Troppo") - t0 + 0.05, extra)

def s05(t, d):
    t0 = SC["s05"]
    return fallimento("04-migrazione-vocali", t, d, [R("La grande migrazione", 58), R("dei vocali", 58, SALVIA)], "Fenomeno stagionale",
                      "HA PERSO\nGLI OCCHIALI", tp("Ha perso") - t0, pos=(W/2 + 120, 760))

def s06(t, d):
    t0 = SC["s06"]
    img = kb("05-sotto-albero", 1.0 + 0.04 * eio(t / d), 0.5, 0.5)
    img = satura(img, 0.85); doc(img, 0.05); sfuma(img, True, 0.26, 120, (40, 26, 10))
    scheda(img, t, 0.1, [R("Non è debolezza.", 64)], W/2, 400, ang=-2)
    scheda(img, t, tp("In natura") - t0, [R("In natura nessuno sopravvive", 40, MARRONE, LR), R("senza la fonte giusta.", 46, SALVIA, LBI)], W/2, 590, ang=2, foglie=False)
    return img

def s07(t, d):
    t0 = SC["s07"]
    img = kb("06-sorgente", 1.0 + 0.05 * t / d, 0.5, 0.5)
    k = eo(pr(t, 0.0, 1.2)); img = satura(img, 1.0 + 0.3 * k)
    velo(img, (255, 214, 150), 0.08 * k); doc(img)
    raggi(img, t, W/2, 300, k * 0.8, col=(255, 232, 170), n=10)
    lampo(img, (1 - pr(t, 0.05, 0.7)) * 0.5 if t > 0.05 else 0, (255, 246, 220))
    scintille(img, t, (100, 1100, W - 100, 1550), n=22, seed=7, col=(255, 250, 220), dim=12)
    sfuma(img, True, 0.24, 110, (40, 26, 10))
    scheda(img, t, 0.2, [R("La sorgente", 84)], W/2, 380, ang=-2, etichetta="Scoperta")
    b = eo(pr(t, tp("Il corso") - t0, 0.45))
    if b > 0:
        scheda(img, t, tp("Il corso") - t0, [R("il corso di preparazione", 44, SALVIA, LBI)], W/2, 580, ang=1, foglie=False)
        logo(img, W/2, 1460, 90, alpha=b)
    return img

def s08(t, d):
    t0 = SC["s08"]
    img = kb("07-guado-24", 1.0 + 0.04 * t / d, 0.5, 0.55); doc(img)
    a, b = tp("Ventiquattro") - t0, tp("ognuno") - t0
    taccuino(img, t, y0=1170, voci=[(a, lambda t: f"{conta(t, a, 1.1, 24)} moduli di videolezioni"), (b, lambda t: f"{conta(t, b, 0.8, 24)} dispense")])
    scheda(img, t, tp("un sasso") - t0, [R("un sasso alla volta", 46, SALVIA, LBI)], W/2, 300, ang=2, foglie=False)
    return img

def s09(t, d):
    t0 = SC["s09"]
    img = kb("08-allenamento", 1.0 + 0.05 * t / d, 0.5, 0.5); doc(img); sfuma(img, True, 0.26, 120, (40, 26, 10))
    n = conta(t, 0.1, 1.4, 430, eio)
    scheda(img, t, 0.05, [R(f"{n} simulazioni", 66), R("da 30 domande", 48, SALVIA, LBI)], W/2, 400, ang=-2)
    scheda(img, t, tp("con le risposte") - t0, [R("con le risposte spiegate", 40, MARRONE, LR)], W/2, 590, ang=2, foglie=False)
    for i, (w, ph) in enumerate([("Sbaglia", "Sbaglia"), ("impara", "impara"), ("riprova", "riprova")]):
        st = tp(ph) - t0
        p = pr(t, st, 0.35)
        if p > 0:
            ruota_incolla(img, scheda_img([R(w + ("," if i < 2 else "."), 50, [INCH, OCRA, SALVIA][i])], pad=(30, 14), foglie=False),
                          220 + i * 320, 1420, [-5, 3, -2][i], scala=rimbalzo(p))
    return img

def s10(t, d):
    t0 = SC["s10"]
    img = kb("09-notte-stellata", 1.0 + 0.04 * t / d, 0.5, 0.5)
    stelle(img, t, (0, 100, W, 760), n=46, seed=3); doc(img); sfuma(img, True, 0.24, 100, (10, 12, 30))
    alone(img, 400, 1330, 90, (255, 200, 110), 0.25 + 0.1 * math.sin(t * 5))
    scheda(img, t, 0.1, [R("Si nutre quando vuole.", 56)], W/2, 400, ang=-2)
    scheda(img, t, tp("Anche di notte") - t0, [R("Anche dopo il turno.", 50, SALVIA, LBI)], W/2, 580, ang=2, foglie=False)
    return img

def s11(t, d):
    t0 = SC["s11"]
    img = kb("10-branco", 1.04 - 0.04 * eio(t / d), 0.3 + 0.4 * eio(t / d), 0.5); doc(img); sfuma(img, True, 0.26, 120, (40, 26, 10))
    scheda(img, t, 0.1, [R("Non è più solo:", 54)], W/2, 380, ang=-2, foglie=False)
    scheda(img, t, tp("il branco") - t0, [R("il branco è già", 50, MARRONE, LR), R("numerosissimo", 64, SALVIA)], W/2, 570, ang=2)
    return img

def s12(t, d):
    t0 = SC["s12"]
    img = kb("11-la-meta", 1.0 + 0.07 * eio(t / d), 0.5, 0.5); doc(img); sfuma(img, True, 0.26, 110, (40, 26, 10))
    p = tp("È pronto") - t0
    raggi(img, t, 700, 760, eo(pr(t, 0.2, 1.2)) * 0.5, col=(255, 226, 150), n=10)
    scheda(img, t, 0.1, [R("All'alba della prova", 54), R("avanza con calma", 44, SALVIA, LBI)], W/2, 400, ang=-2)
    scheda(img, t, p, [R("È pronto.", 80, INCH)], W/2, 620, ang=3, foglie=False)
    return img

def etichetta_museo(righe, larg=440):
    return scheda_img(righe, larg=larg, pad=(18, 26), foglie=False)

def s13(t, d):
    t0 = SC["s13"]
    img = kb("12-chiusura", 1.02, 0.5, 0.5); doc(img); sfuma(img, True, 0.36, 150, (40, 26, 10))
    for (st, righe, cx, ang) in [(0.1, [R("N. 1", 30, OCRA, LI), R("GRATIS", 84, SALVIA), R("per gli iscritti", 36, MARRONE, LR), R("CISL FP", 40), R("Padova Rovigo", 40)], 285, -2),
                                 (tp("Settanta") - t0, [R("N. 2", 30, OCRA, LI), R("70 €", 84, INCH), R("per i non iscritti", 36, MARRONE, LR), R("+ delega", 40), R("speciale*", 40)], 795, 2)]:
        p = eo(pr(t, st, 0.5))
        if p > 0:      # compare come in una teca: dal buio, con un riflesso che passa
            ruota_incolla(img, etichetta_museo(righe), cx, 520 + 30 * (1 - p), ang, alpha=p)
            q = pr(t, st + 0.2, 0.6)
            if 0 < q < 1:
                L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); x = cx - 300 + 600 * q
                ImageDraw.Draw(L).polygon([(x - 30, 280), (x + 20, 280), (x - 60, 760), (x - 110, 760)], fill=(255, 255, 255, 70)); img.alpha_composite(L)
    scheda(img, t, tp("una volta sola") - t0, [R("*una volta sola, senza rinnovi", 40, MARRONE, LI)], W/2, 860, ang=-1, foglie=False)
    return img

def s14(t, d):
    t0 = SC["s14"]
    img = kb("12-chiusura", 1.02, 0.5, 0.5); doc(img); sfuma(img, True, 0.42, 170, (40, 26, 10))
    scheda(img, t, 0.05, [R("Unirsi al branco: 1 minuto", 52)], W/2, 250, ang=-2, foglie=False)
    a = eback(pr(t, 0.25, 0.5)); s = 1 + 0.04 * math.sin(t * 2 * math.pi * 0.9)
    qr(img, W/2, 530, 310 * cl(a) * s, alpha=cl(a), cornice=AVORIO, bordo=MARRONE, r=8)
    c = eback(pr(t, 0.7, 0.45))
    if c > 0:
        rett(img, (W/2 - 400, 750, W/2 + 400, 836), MARRONE, r=10, alpha=cl(c))
        T(img, (W/2, 793), "bit.ly/corso-infermieri-cislfp", F(XB, 44), AVORIO, alpha=cl(c), ombra=False)
    scheda(img, t, tp("aspetta solo te") - t0 - 0.3, [R("Il branco aspetta solo te", 50, SALVIA, LBI)], W/2, 885, ang=2, foglie=False)
    f = eo(pr(t, tp("CISL FP Padova Rovigo. Poche") - t0 - 0.1, 0.5))
    if f > 0:
        logo(img, W/2, 1400, 84, alpha=f)
        T(img, (W/2, 1520), "Poche promesse, molti fatti.", F(LBI, 52), AVORIO, alpha=eo(pr(t, tp("Poche") - t0, 0.4)))
    iride(img, pr(t, d - 1.0, 1.0), W/2, 1050, (12, 10, 6))
    return img

# ---------------- tempi ----------------
def b(k): return P.blocco(k)[0] - 0.15
inizi = [("s01", 0), ("s02", tp("E una specie") - 0.15), ("s03", b(2)), ("s04", b(3)), ("s05", b(4)), ("s06", b(5)), ("s07", b(6)),
         ("s08", b(7)), ("s09", tp("Quattrocentotrenta") - 0.15), ("s10", b(8)), ("s11", b(9)), ("s12", b(10)),
         ("s13", b(11)), ("s14", b(12))]
M.SCENE[:] = scene_da_inizi(inizi)
SC = {s["nome"]: s["inizio"] for s in M.SCENE}
M.SENZA_TRANS.update({"s02", "s14"})
OFFSET[("01-alba-savana", "s02")] = SC["s02"]
OFFSET[("12-chiusura", "s14")] = SC["s14"] - SC["s13"]
M.DIDAS[:] = costruisci_didascalie([
    ("Qui, nelle", "Qui, nelle pianure di Azienda Zero, 792 posti attendono."),
    ("E una specie", "E una specie rara si prepara: l'Infermiere candidato."),
    ("Osserviamolo", "Osserviamolo in silenzio."),
    ("Per istinto", "Per istinto costruisce nidi di fotocopie."),
    ("Non reggono", "Non reggono."),
    ("Nelle ore", "Nelle ore notturne, dopo il turno, si abbevera al caffè."),
    ("Molto", "Molto. Troppo."),
    ("Ed ecco la grande", "Ed ecco la grande migrazione dei vocali."),
    ("Ha perso", "Ha perso gli occhiali."),
    ("Non è debolezza", "Non è debolezza."),
    ("In natura", "In natura, nessuno sopravvive senza la fonte giusta."),
    ("Ed eccola", "Ed eccola: la sorgente."),
    ("Il corso", "Il corso di preparazione della CISL FP Padova Rovigo."),
    ("Ventiquattro", "24 moduli di videolezioni, ognuno con la sua dispensa:"),
    ("un sasso", "un sasso alla volta, il fiume si attraversa."),
    ("Quattrocentotrenta", "430 simulazioni da 30 domande, con le risposte spiegate."),
    ("Sbaglia", "Sbaglia, impara, riprova."),
    ("Si nutre", "Si nutre quando vuole."),
    ("Anche di notte", "Anche di notte, dopo il turno."),
    ("E non è più", "E non è più solo: il branco è già numerosissimo."),
    ("All'alba", "All'alba della prova, avanza con calma."),
    ("È pronto", "È pronto."),
    ("Gratis", "Gratis per gli iscritti CISL FP Padova Rovigo."),
    ("Settanta", "70 euro per tutti gli altri, con la delega speciale:"),
    ("una volta sola", "una volta sola, senza rinnovi."),
    ("Unirsi", "Unirsi al branco richiede un minuto."),
    ("Non spaventarlo", "Non spaventarlo: aspetta solo te."),
    ("CISL FP Padova Rovigo. Poche", "CISL FP Padova Rovigo."),
    ("Poche", "Poche promesse, molti fatti."),
])

if __name__ == "__main__":
    main({k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit() and len(k) == 3})
