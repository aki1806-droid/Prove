#!/usr/bin/env python3
"""
«Il meteo del concorso» — CISL FP Padova Rovigo. Video verticale 1080x1920, 30 fps.
Diorama in miniatura con Tommaso (clip HeyGen delle immagini del kit) e grafica da previsioni del tempo.

Uso (dalla cartella progetti/meteo-concorso):
    python3 codice/render_meteo.py --tempi                     # scrive tempi.json e stampa le scene
    python3 codice/render_meteo.py --anteprima                 # un fotogramma per scena in lavoro/anteprime/
    python3 codice/render_meteo.py --parte 1/4 --uscita lavoro/p1.mp4
Motore comune: strumenti-kit/motore_kit.py. Voce «Luca» (HeyGen) a 1,15x, 0,5 s di respiro prima della schiarita.
"""
import math, os, random, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
from motore_kit import *
import motore_kit as M
from PIL import Image, ImageDraw, ImageFilter

P = Progetto(BASE, atempo=1.15, ritardo=0.4, pause={6: 0.5}, coda=1.6)
usa(P)
tp = P.tp

AZZ, NOTTE, SOLE, ALL = (79, 163, 224), (29, 53, 87), (255, 201, 60), (242, 140, 40)
POP, XB, BL = "Poppins-Bold.ttf", "Inter-ExtraBold.otf", "Inter-Black.otf"
M.STILE_DID.update({"fondo": (15, 26, 46), "alfa": 150})
M.TRANS.update({"tipo": "tendina", "dur": 0.28})

# ---------------- icone meteo ----------------
_ic = {}
def icona(tipo, s):
    k = (tipo, s)
    if k in _ic: return _ic[k]
    L = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = s / 2
    def nuvola(cx, cy, r, col=(255, 255, 255, 255), om=(200, 214, 230, 255)):
        for (dx, dy, rr) in [(-0.55, 0.15, 0.5), (0.0, -0.15, 0.7), (0.55, 0.12, 0.52)]:
            d.ellipse((cx + dx*r - rr*r, cy + dy*r - rr*r + 6, cx + dx*r + rr*r, cy + dy*r + rr*r + 6), fill=om)
        for (dx, dy, rr) in [(-0.55, 0.15, 0.5), (0.0, -0.15, 0.7), (0.55, 0.12, 0.52)]:
            d.ellipse((cx + dx*r - rr*r, cy + dy*r - rr*r, cx + dx*r + rr*r, cy + dy*r + rr*r), fill=col)
        d.rounded_rectangle((cx - 1.0*r, cy, cx + 1.0*r, cy + 0.62*r), int(0.3*r), fill=col)
    if tipo == "sole":
        for i in range(10):
            g = i * math.pi / 5
            d.polygon([(c + 0.30*s*math.cos(g - 0.17), c + 0.30*s*math.sin(g - 0.17)), (c + 0.48*s*math.cos(g), c + 0.48*s*math.sin(g)),
                       (c + 0.30*s*math.cos(g + 0.17), c + 0.30*s*math.sin(g + 0.17))], fill=SOLE + (255,))
        d.ellipse((c - 0.28*s, c - 0.28*s, c + 0.28*s, c + 0.28*s), fill=SOLE + (255,), outline=(240, 160, 30, 255), width=max(2, s//40))
    elif tipo == "nuvola": nuvola(c, c, 0.36*s)
    elif tipo == "fogli":
        nuvola(c, c - 0.1*s, 0.34*s, (245, 245, 240, 255))
        for i in range(3):
            x = c - 0.25*s + i * 0.25*s; y = c + 0.25*s + (i % 2) * 0.06*s
            d.rectangle((x - 0.06*s, y, x + 0.06*s, y + 0.16*s), fill=(255, 255, 255, 255), outline=(120, 130, 150, 255), width=2)
    elif tipo == "temporale":
        nuvola(c, c - 0.12*s, 0.36*s, (120, 128, 150, 255), (80, 86, 110, 255))
        d.polygon([(c + 0.02*s, c + 0.05*s), (c - 0.14*s, c + 0.3*s), (c, c + 0.3*s), (c - 0.08*s, c + 0.48*s), (c + 0.16*s, c + 0.2*s), (c + 0.02*s, c + 0.2*s), (c + 0.1*s, c + 0.05*s)],
                  fill=SOLE + (255,))
    elif tipo == "grandine":
        nuvola(c, c - 0.12*s, 0.36*s, (190, 196, 214, 255))
        for i, col in enumerate([(160, 120, 220), (90, 190, 170), (250, 170, 80)]):
            x = c - 0.22*s + i * 0.22*s; y = c + 0.28*s
            d.rounded_rectangle((x - 0.08*s, y - 0.055*s, x + 0.08*s, y + 0.055*s), int(0.04*s), fill=col + (255,))
    elif tipo == "luna":
        d.ellipse((c - 0.3*s, c - 0.3*s, c + 0.3*s, c + 0.3*s), fill=(255, 236, 170, 255))
        d.ellipse((c - 0.12*s, c - 0.38*s, c + 0.42*s, c + 0.18*s), fill=(0, 0, 0, 0))
    _ic[k] = L
    return L

def pop_icona(img, t, t0, tipo, cx, cy, s, ang=0):
    p = pr(t, t0, 0.35)
    if p > 0: ruota_incolla(img, icona(tipo, s), cx, cy + 4*math.sin(t*3 + cx), ang, scala=rimbalzo(p), alpha=cl(p*3))

# ---------------- cartelli da previsioni ----------------
_card = {}
def card_img(righe, stile="bianco", pad=(50, 26), larg=None, ic=None):
    k = (tuple(righe), stile, pad, larg, ic)
    if k in _card: return _card[k]
    fondo, bordo, def_col = {"bianco": (BIANCO, AZZ, NOTTE), "blu": (NOTTE, SOLE, BIANCO), "giallo": ((255, 243, 196), SOLE, NOTTE),
                             "arancio": (ALL, BIANCO, BIANCO)}[stile]
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    fs = [(s, F(f, sz), col or def_col) for (s, sz, col, f) in righe]
    hs = [int(f.size * 1.2) for _, f, _ in fs]; isz = int(sum(hs) * 0.95) if ic else 0
    w = larg or int(max(d0.textlength(s, font=f) for s, f, _ in fs) + 2*pad[0] + (isz + 20 if ic else 0))
    h = int(sum(hs) + 2*pad[1])
    L = Image.new("RGBA", (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((34, 42, w + 34, h + 42), 34, fill=(10, 20, 40, 110))
    L = L.filter(ImageFilter.GaussianBlur(10)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((30, 30, w + 30, h + 30), 34, fill=fondo + (250,), outline=bordo + (255,), width=7)
    x_txt = 30 + (w + (isz + 20 if ic else 0)) / 2
    if ic: L.alpha_composite(icona(ic, isz), (30 + pad[0] - 6, int(30 + h/2 - isz/2)))
    y = 30 + pad[1]
    for (s, f, c), hh in zip(fs, hs):
        d.text((x_txt, y + hh/2), s, font=f, fill=c + (255,), anchor="mm"); y += hh
    _card[k] = L
    return L

def R(s, sz=64, col=None, f=POP): return (s, sz, col, f)

def cartello(img, t, t0, righe, cx, cy, ang=0, uscita=None, **kw):
    p = pr(t, t0, 0.42)
    if p <= 0: return
    a = cl(p * 2.5) * (1 - pr(t, uscita, 0.25) if uscita is not None else 1)
    ruota_incolla(img, card_img(righe, **kw), cx, cy, ang, scala=rimbalzo(p), alpha=a)

def barra_tg(img, t, t0, testo, sopra=None, y=1440, uscita=None):
    """Sottopancia da telegiornale meteo che scorre da sinistra."""
    p = eo(pr(t, t0, 0.45))
    if p <= 0: return
    a = 1 - (pr(t, uscita, 0.3) if uscita is not None else 0)
    f = F(POP, 50); w = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(testo, font=f) + 120
    x1 = -w + (w + 40) * p
    rett(img, (x1 - 20, y - 52, x1 + w, y + 52), NOTTE, r=18, alpha=0.94 * a)
    rett(img, (x1 - 20, y - 52, x1 + 26, y + 52), SOLE, r=10, alpha=a)
    T(img, (x1 + 60, y), testo, f, BIANCO, alpha=a, ombra=False, anc="lm")
    if sopra:
        fs = F(XB, 34); ws = ImageDraw.Draw(Image.new("L", (1, 1))).textlength(sopra, font=fs) + 60
        rett(img, (x1 - 20, y - 104, x1 + ws, y - 54), AZZ, r=12, alpha=a)
        T(img, (x1 + 30, y - 79), sopra, fs, BIANCO, alpha=a, ombra=False, anc="lm")

_b = {}
def bollino_img(testo, size=62, col=ALL):
    k = (testo, size, col)
    if k not in _b:
        righe = testo.split("\n"); f = F(BL, size); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
        w = int(max(d0.textlength(r, font=f) for r in righe) + 150); h = int(len(righe) * size * 1.15 + 70)
        L = Image.new("RGBA", (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.rounded_rectangle((15, 15, w + 15, h + 15), 40, fill=col + (250,), outline=BIANCO + (255,), width=10)
        # triangolo di allerta
        cx, cy, r = 15 + 62, 15 + h/2, 34
        d.polygon([(cx, cy - r), (cx + r*1.1, cy + r*0.8), (cx - r*1.1, cy + r*0.8)], fill=BIANCO + (255,))
        d.text((cx, cy + 6), "!", font=F(BL, 44), fill=col + (255,), anchor="mm")
        for i, r_ in enumerate(righe):
            d.text((15 + w/2 + 40, 15 + 35 + (i + 0.5) * size * 1.15), r_, font=f, fill=BIANCO + (255,), anchor="mm")
        _b[k] = L
    return _b[k]

def bollino(img, t, t0, testo, cx=W/2, cy=1180, ang=-4, size=62, lampeggia=False):
    """Scala 2 -> 1 in 4 fotogrammi (poi la scena scuote lo schermo con scossa())."""
    if t < t0: return
    p = pr(t, t0, 4 / FPS); a = 0.4 + 0.6*p
    if lampeggia and t > t0 + 0.4: a *= 0.75 + 0.25 * (1 if int((t - t0) * 4) % 2 else 0)
    ruota_incolla(img, bollino_img(testo, size), cx, cy, ang, scala=2 - eio(p), alpha=a)

def bip(img, t, t0, cx, cy):
    """Cerchio che si allarga, come un segnale radar sulla mappa."""
    for k in range(2):
        q = pr(t, t0 + k*0.18, 0.7)
        if 0 < q < 1:
            r = 20 + 120*q; L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(L).ellipse((cx - r, cy - r, cx + r, cy + r), outline=BIANCO + (int(220*(1 - q)),), width=6); img.alpha_composite(L)

def bolle(img, t, t0, n=26, seed=5):
    """Grandine di bolle-vocali che cadono e rimbalzano."""
    if t < t0: return
    tt = t - t0; rng = random.Random(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    cols = [(160, 120, 220), (90, 190, 170), (250, 170, 80), (110, 160, 230), (240, 120, 150)]
    for i in range(n):
        st = rng.uniform(0, 2.2); x = rng.uniform(60, W - 60); v = rng.uniform(900, 1300); suolo = rng.uniform(1250, 1500)
        u = tt - st
        if u < 0: continue
        y = -80 + v * u
        if y > suolo:                                  # rimbalzo smorzato
            u2 = u - (suolo + 80) / v; y = suolo - abs(math.sin(u2 * 6)) * 160 * math.exp(-u2 * 2.2)
        w_, h_ = 74, 50; c = cols[i % 5]
        d.rounded_rectangle((x - w_/2, y - h_/2, x + w_/2, y + h_/2), 22, fill=c + (235,))
        d.polygon([(x - 14, y + h_/2 - 4), (x - 2, y + h_/2 - 4), (x - 18, y + h_/2 + 16)], fill=c + (235,))
        d.polygon([(x - 8, y - 11), (x - 8, y + 11), (x + 12, y)], fill=BIANCO + (240,))
    img.alpha_composite(L)

def termometro(img, t, t0, liv, cx=130, y0=330, y1=900):
    a = eo(pr(t, t0, 0.4))
    if a <= 0: return
    rett(img, (cx - 46, y0 - 30, cx + 46, y1 + 70), BIANCO, r=46, alpha=0.95*a, outline=AZZ, w=6)
    h = (y1 - y0) * liv
    rett(img, (cx - 18, y1 - h, cx + 18, y1 + 10), (232, 80, 60), r=18, alpha=a)
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(L).ellipse((cx - 38, y1 - 8, cx + 38, y1 + 68), fill=(232, 80, 60, int(255*a)))
    img.alpha_composite(L)
    for k in range(6):
        yy = y0 + k * (y1 - y0) / 6; ImageDraw.Draw(img).line((cx + 22, yy, cx + 38, yy), fill=NOTTE + (int(200*a),), width=4)

def freccia_vento(img, t, t0, cx, cy):
    a = eo(pr(t, t0, 0.4))
    if a <= 0: return
    L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for k in range(3):
        ph = (t * 0.9 + k / 3) % 1.0; x = cx - 260 + 520 * ph; y = cy + (k - 1) * 46
        al = int(255 * a * math.sin(ph * math.pi))
        d.line((x - 120, y, x + 40, y), fill=BIANCO + (al,), width=10)
        d.polygon([(x + 40, y - 22), (x + 80, y), (x + 40, y + 22)], fill=BIANCO + (al,))
    img.alpha_composite(L)

# ======================= SCENE =======================
OFFSET[("01-studio-meteo", "s02")] = 6.3
def s01(t, d):
    img = kb("01-studio-meteo", 1.0 + 0.03 * t / d, 0.5, 0.5)
    vignetta(img, NOTTE, 90); sfuma(img, True, 0.26, 130, NOTTE)
    # sigla: tre icone che scorrono, poi il titolo
    for i, (tp_, x) in enumerate([("sole", 220), ("nuvola", 540), ("temporale", 860)]):
        if t < tp("Zona") - 0.05: pop_icona(img, t, 0.1 + i*0.12, tp_, x, 300 - 500 * eio(pr(t, tp("Zona") - 0.35, 0.3)), 150)
    cartello(img, t, 0.55, [R("IL METEO", 92, NOTTE), R("DEL CONCORSO", 76, AZZ)], W/2, 520, ang=-2, pad=(64, 30), uscita=tp("Zona") - 0.35)
    barra_tg(img, t, tp("Zona") - 0.1, "Zona: Azienda Zero", sopra="BOLLETTINO DI OGGI")
    if t >= tp("Posti") - 0.1:
        n = conta(t, tp("Posti"), 1.2, 792)
        cartello(img, t, tp("Posti") - 0.1, [R(f"{n} posti", 84, NOTTE), R("disponibili", 44, AZZ)], W/2, 1160, ang=2, ic="sole")
    return img

def s02(t, d):
    img = kb("01-studio-meteo", 1.03, 0.5, 0.5)
    vignetta(img, NOTTE, 90); sfuma(img, True, 0.26, 130, NOTTE)
    cartello(img, t, 0.05, [R("Situazione", 66), R("dei candidati", 66, AZZ)], W/2, 1180, ang=-2)
    for i, (tp_, x, y) in enumerate([("fogli", 690, 760), ("temporale", 880, 900), ("grandine", 760, 1040)]):
        pop_icona(img, t, 0.35 + i * 0.3, tp_, x, y, 130); bip(img, t, 0.35 + i * 0.3, x, y)
    return img

def fallimento(base, t, d, titolo, ic, stamp, t_stamp, extra=None, kbz=None, scuro=0.0):
    img = kbz(t) if kbz else kb(base, 1.0 + 0.05 * t / d, 0.5, 0.48)
    velo(img, (12, 18, 34), scuro); vignetta(img, NOTTE, 100); sfuma(img, True, 0.26, 140, NOTTE)
    if extra: extra(img, t)
    cartello(img, t, 0.05, titolo, W/2, 400, ang=-2, ic=ic)
    bollino(img, t, t_stamp, stamp, cy=1300)
    return scossa(img, t, [t_stamp + 4 / FPS], 8, 6 / FPS)

def s03(t, d):
    t0 = SC["s03"]
    def extra(img, t): fogli(img, t, 0, n=14, seed=3, area=(0, W))
    return fallimento("02-nuvole-fotocopie", t, d, [R("Nuvole", 64), R("di fotocopie", 64, AZZ)], "fogli",
                      "FOGLI FINO\nA DOMENICA", tp("domenica") - t0 - 0.2, extra)

def s04(t, d):
    t0 = SC["s04"]; fl = [0.9, 1.05, 2.6, 2.7, 3.4]
    def extra(img, t):
        pioggia(img, t, n=120, col=(120, 90, 60), alfa=110)
        for f in fl:
            if 0 <= t - f < 0.12: lampo(img, 0.55 * (1 - (t - f) / 0.12), (230, 235, 255))
    def kbz(t):
        j = sum(6 * math.sin((t - f) * 90) for f in fl if 0 <= t - f < 0.2)
        return kb("03-temporale-caffe", 1.0 + 0.05 * t / d, 0.5, 0.5, dx=j)
    return fallimento("03-temporale-caffe", t, d, [R("Temporali di caffè", 60), R("dopo il turno", 60, AZZ)], "temporale",
                      "VISIBILITÀ\nSUL LIBRO: 0", tp("Visibilità") - t0 + 0.1, extra, kbz)

def s05(t, d):
    t0 = SC["s05"]
    def extra(img, t): bolle(img, t, 0.3)
    return fallimento("04-grandine-vocali", t, d, [R("Grandinate", 64), R("di vocali", 64, AZZ)], "grandine",
                      "ALLERTA ANSIA:\nARANCIONE", tp("Allerta") - t0, extra)

def s06(t, d):
    t0 = SC["s06"]
    img = kb("05-allerta-ansia", 1.0 + 0.04 * eio(t / d), 0.5, 0.5)
    img = satura(img, 0.8); vignetta(img, NOTTE, 120); sfuma(img, True, 0.26, 140, NOTTE)
    cartello(img, t, 0.1, [R("Non è colpa tua", 64), R("se piove.", 64, AZZ)], W/2, 420, ang=-2)
    cartello(img, t, tp("Ti serve") - t0, [R("Ti serve solo un", 50, BIANCO), R("ombrello migliore.", 56, SOLE)], W/2, 640, ang=2, stile="blu")
    return img

def s07(t, d):
    t0 = SC["s07"]
    img = kb("06-schiarita", 1.0 + 0.05 * t / d, 0.5, 0.48)
    k = eo(pr(t, 0.0, 1.2)); img = satura(img, 1.0 + 0.25 * k)
    velo(img, (255, 214, 140), 0.10 * k)
    raggi(img, t, 760, 560, k, col=(255, 226, 140))
    lampo(img, (1 - pr(t, 0.05, 0.6)) * 0.55 if t > 0.05 else 0, (255, 244, 210))
    scintille(img, t, (500, 300, 1040, 900), n=16, seed=7)
    sfuma(img, True, 0.24, 110, NOTTE)
    cartello(img, t, 0.15, [R("SCHIARITA", 84, NOTTE), R("IN ARRIVO", 70, (230, 150, 20))], W/2, 400, ang=-2, stile="giallo", ic="sole")
    b = eo(pr(t, tp("il corso") - t0, 0.45))
    if b > 0:
        cartello(img, t, tp("il corso") - t0, [R("il corso di preparazione", 46, NOTTE)], W/2, 650, ang=1)
        logo(img, W/2, 800, 90, alpha=b)
    return img

def legenda(img, t, voci, x0=70, y0=260, larg=W - 140):
    """Legenda meteo con soli e contatori: voci = (istante, testo, icona)."""
    a = eo(pr(t, voci[0][0] - 0.2, 0.4))
    if a <= 0: return
    n = sum(1 for v in voci if t >= v[0] - 0.2)
    y1 = y0 + 110 + n * 118
    rett(img, (x0 + 6, y0 + 10, x0 + larg + 6, y1 + 10), (10, 20, 40), r=30, alpha=0.3 * a)
    rett(img, (x0, y0, x0 + larg, y1), BIANCO, r=30, alpha=0.96 * a, outline=AZZ, w=7)
    rett(img, (x0, y0, x0 + larg, y0 + 86), NOTTE, r=30, alpha=a)
    T(img, (x0 + larg/2, y0 + 44), "LEGENDA", F(POP, 46), SOLE, alpha=a, ombra=False)
    for i, (st, s, ic) in enumerate(voci):
        e = eo(pr(t, st, 0.3))
        if e <= 0: continue
        yy = y0 + 160 + i * 118
        ruota_incolla(img, icona(ic, 92), x0 + 80, yy, 0, scala=rimbalzo(pr(t, st, 0.35)))
        T(img, (x0 + 150 + (1 - e) * 30, yy), s(t), F(POP, 48), NOTTE, alpha=e, ombra=False, anc="lm")

def s08(t, d):
    t0 = SC["s08"]
    img = kb("07-ventiquattro-soli", 1.0 + 0.04 * t / d, 0.5, 0.55)
    vignetta(img, NOTTE, 80)
    a, b = tp("Ventiquattro") - t0, tp("ognuno") - t0
    legenda(img, t, [(a, lambda t: f"{conta(t, a, 1.1, 24)} moduli di videolezioni", "sole"),
                     (b, lambda t: f"{conta(t, b, 0.8, 24)} dispense", "sole")])
    return img

def s09(t, d):
    t0 = SC["s09"]
    img = kb("08-vento-a-favore", 1.0 + 0.05 * t / d, 0.5, 0.5)
    vignetta(img, NOTTE, 80); sfuma(img, True, 0.26, 120, NOTTE)
    n = conta(t, 0.1, 1.4, 430, eio)
    cartello(img, t, 0.05, [R(f"{n} simulazioni", 70), R("da 30 domande", 52, AZZ)], W/2, 400, ang=-2)
    cartello(img, t, tp("con le risposte") - t0, [R("con le risposte spiegate", 44, BIANCO)], W/2, 600, ang=2, stile="blu")
    v = tp("Vento a favore") - t0
    freccia_vento(img, t, v, W/2, 1220)
    barra_tg(img, t, v, "ogni errore ti spinge avanti", sopra="VENTO A FAVORE")
    return img

def s10(t, d):
    t0 = SC["s10"]
    img = kb("09-cielo-sereno-notte", 1.0 + 0.04 * t / d, 0.5, 0.5)
    stelle(img, t, (0, 120, W, 700), n=40); vignetta(img, (5, 10, 30), 120); sfuma(img, True, 0.24, 110, NOTTE)
    cartello(img, t, 0.1, [R("Cielo sereno", 66), R("quando vuoi tu", 56, AZZ)], W/2, 400, ang=-2, ic="luna")
    cartello(img, t, tp("anche di notte") - t0, [R("Anche dopo il turno.", 50, SOLE)], W/2, 620, ang=2, stile="blu")
    return img

def s11(t, d):
    t0 = SC["s11"]
    img = kb("10-folla-al-sole", 1.04 - 0.04 * eio(t / d), 0.5, 0.45)
    vignetta(img, NOTTE, 80); sfuma(img, True, 0.26, 120, NOTTE)
    termometro(img, t, 0.0, 0.15 + 0.8 * eio(pr(t, 0.2, d - 0.4)), cx=120, y0=360, y1=880)
    cartello(img, t, 0.1, [R("Temperature", 54, NOTTE), R("in aumento", 54, (232, 80, 60))], W/2 + 60, 400, ang=-2)
    cartello(img, t, tp("in tantissimi") - t0, [R("In tantissimi", 60, SOLE), R("si stanno già preparando", 44, BIANCO)], W/2 + 60, 620, ang=2, stile="blu")
    return img

def s12(t, d):
    t0 = SC["s12"]
    img = kb("11-previsione-prova", 1.0 + 0.08 * eio(t / d), 0.5, 0.55)
    vignetta(img, NOTTE, 70); sfuma(img, True, 0.26, 110, NOTTE)
    cartello(img, t, 0.1, [R("PREVISIONE", 50, AZZ), R("Giorno della prova:", 58)], W/2, 380, ang=-2)
    s = tp("sereno. Su") - t0
    cartello(img, t, s, [R("SERENO", 92, NOTTE)], W/2, 600, ang=2, stile="giallo", ic="sole")
    raggi(img, t, W/2, 600, eo(pr(t, s, 0.6)) * 0.6, col=(255, 226, 140))
    cartello(img, t, tp("Su di te") - t0, [R("Su di te.", 60, SOLE)], W/2, 790, ang=-3, stile="blu")
    return img

def prezzo(img, t, t0, righe, cx, cy, ang, stile, larg=470):
    """Cartellino che sale dalla barra in basso, stile telegiornale."""
    p = eback(pr(t, t0, 0.5))
    if p <= 0: return
    ruota_incolla(img, card_img(righe, stile=stile, larg=larg, pad=(20, 26)), cx, H + 300 - (H + 300 - cy) * p, ang)

def s13(t, d):
    t0 = SC["s13"]
    img = kb("12-chiusura", 1.02, 0.5, 0.55)
    vignetta(img, NOTTE, 90); sfuma(img, True, 0.36, 170, NOTTE)
    prezzo(img, t, 0.1, [R("GRATIS", 92, (20, 140, 90)), R("per gli iscritti", 38), R("CISL FP", 42, AZZ), R("Padova Rovigo", 42, AZZ)], 285, 520, -3, "bianco")
    prezzo(img, t, tp("Settanta") - t0, [R("70 €", 92, ALL), R("per i non iscritti", 38), R("+ delega", 42), R("speciale*", 42)], 795, 520, 3, "bianco")
    cartello(img, t, tp("una volta sola") - t0, [R("*una volta sola, senza rinnovi", 42, BIANCO)], W/2, 840, ang=-1, stile="blu")
    return img

def s14(t, d):
    t0 = SC["s14"]
    z = 1.02 - 0.03 * eio(pr(t, d - 2.2, 2.2))                   # chiusura con movimento all'indietro
    img = kb("12-chiusura", max(1.0, z), 0.5, 0.0)
    vignetta(img, NOTTE, 100); sfuma(img, True, 0.42, 190, NOTTE)
    cartello(img, t, 0.05, [R("Richiedilo in 1 minuto", 60)], W/2, 240, ang=-2)
    a = eback(pr(t, 0.25, 0.5)); s = 1 + 0.04 * math.sin(t * 2 * math.pi * 1.0)
    qr(img, W/2, 515, 310 * cl(a) * s, alpha=cl(a), bordo=AZZ)
    c = eback(pr(t, 0.7, 0.45))
    if c > 0:
        rett(img, (W/2 - 400, 732, W/2 + 400, 818), NOTTE, r=43, alpha=cl(c))
        T(img, (W/2, 775), "bit.ly/corso-infermieri-cislfp", F(XB, 44), BIANCO, alpha=cl(c), ombra=False)
    barra_tg(img, t, tp("linea a te") - t0 - 0.2, "Linea a te!", sopra="DAL METEO DEL CONCORSO È TUTTO", y=1200)
    f = eo(pr(t, tp("CISL FP Padova Rovigo. Poche") - t0 - 0.1, 0.5))
    if f > 0:
        logo(img, W/2, 1370, 88, alpha=f)
        T(img, (W/2, 1495), "Poche promesse, molti fatti.", F(POP, 50), BIANCO, alpha=eo(pr(t, tp("Poche") - t0, 0.4)))
    velo(img, NOTTE, pr(t, d - 0.6, 0.6))
    return img

# ---------------- tempi ----------------
def b(k): return P.blocco(k)[0] - 0.15
inizi = [("s01", 0), ("s02", b(1)), ("s03", b(2)), ("s04", b(3)), ("s05", b(4)), ("s06", b(5)), ("s07", b(6)),
         ("s08", b(7)), ("s09", tp("Quattrocentotrenta") - 0.15), ("s10", b(8)), ("s11", b(9)), ("s12", b(10)),
         ("s13", b(11)), ("s14", b(12))]
M.SCENE[:] = scene_da_inizi(inizi)
SC = {s["nome"]: s["inizio"] for s in M.SCENE}
M.SENZA_TRANS.update({"s02", "s14"})
VELOC["01-studio-meteo"] = 0.55
OFFSET[("01-studio-meteo", "s02")] = SC["s02"] * 0.55
OFFSET[("12-chiusura", "s14")] = SC["s14"] - SC["s13"]
M.DIDAS[:] = costruisci_didascalie([
    ("Buonasera", "Buonasera e benvenuti al meteo del concorso."),
    ("Zona", "Zona: Azienda Zero. Posti disponibili: 792."),
    ("Ma vediamo", "Ma vediamo la situazione dei candidati."),
    ("Sulla pianura", "Sulla pianura, nuvole di fotocopie."),
    ("Precipitazioni", "Precipitazioni di fogli fino a domenica."),
    ("Nella notte", "Nella notte, temporali di caffè dopo il turno."),
    ("Visibilità", "Visibilità sul libro: zero."),
    ("E da tutte", "E da tutte le chat, grandinate di vocali."),
    ("Allerta", "Allerta ansia: arancione."),
    ("Non è colpa", "Non è colpa tua se piove."),
    ("Ti serve", "Ti serve solo un ombrello migliore."),
    ("Ed ecco", "Ed ecco la schiarita:"),
    ("il corso", "il corso di preparazione della CISL FP Padova Rovigo!"),
    ("Ventiquattro", "24 moduli di videolezioni, ognuno con la sua dispensa."),
    ("Quattrocentotrenta", "430 simulazioni da 30 domande, con le risposte spiegate."),
    ("Vento a favore", "Vento a favore: ogni errore ti spinge avanti."),
    ("Cielo sereno", "Cielo sereno quando vuoi tu:"),
    ("anche di notte", "anche di notte, dopo il turno."),
    ("Temperature", "Temperature in aumento:"),
    ("in tantissimi", "in tantissimi si stanno già preparando."),
    ("Previsione", "Previsione per il giorno della prova:"),
    ("sereno. Su", "sereno. Su di te."),
    ("Gratis", "Gratis per gli iscritti CISL FP Padova Rovigo."),
    ("Settanta", "70 euro per tutti gli altri, con la delega speciale:"),
    ("una volta sola", "una volta sola, senza rinnovi."),
    ("Ci vuole", "Ci vuole un minuto per richiederlo."),
    ("Dal meteo", "Dal meteo del concorso è tutto: linea a te!"),
    ("CISL FP Padova Rovigo. Poche", "CISL FP Padova Rovigo."),
    ("Poche", "Poche promesse, molti fatti."),
])

if __name__ == "__main__":
    main({k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit() and len(k) == 3})
