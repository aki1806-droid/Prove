#!/usr/bin/env python3
"""Reel 9:16 «Tassazione separata dell'indennità di pronto soccorso» (voce v4, ~104 s) — grafiche animate, niente avatar.
Uso: python3 codice/render_ps.py [t0 t1]  (dalla cartella del progetto). Scrive lavoro/video-solo.mp4."""
import sys, math, random, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = 105.0
ROSSO = (232, 45, 58); VERDE = (61, 220, 132); ORO = (255, 196, 61); BIANCO = (255, 255, 255)
NAVY = (8, 16, 34); BLU = (64, 140, 255); GRIGIO = (200, 210, 225)
_f = {}
def F(n, s):
    k = (n, s)
    if k not in _f: _f[k] = ImageFont.truetype("kit/" + n, s)
    return _f[k]
BLK, XB = "Inter-Black.otf", "Inter-ExtraBold.otf"

def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def pr(t, a, d): return cl((t - a) / d) if d > 0 else float(t >= a)
def eo(x): return 1 - (1 - x) ** 3
def eio(x): return 3 * x * x - 2 * x * x * x
def molla(x):  # rimbalzo
    if x <= 0: return 0.0
    if x >= 1: return 1.0
    return 1 - math.exp(-6 * x) * math.cos(10 * x)

# ---------------- sfondi -----------------
def carica(n):
    im = Image.open(f"img/{n}.png").convert("RGB")
    s = 1.2 * max(W / im.width, H / im.height)
    return im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
BG = {k: carica(k) for k in ["b1_ambulanza", "b2_corridoio", "b3_cedolino", "b4_monitor", "b5_alba", "b6_documenti", "b7_interno118", "b8_calcolatrice", "b9_ingresso_alba"]}

def sfondo(nome, p, z0=1.0, z1=1.12, dx=0.0, scuro=0.55):
    im = BG[nome]; z = z0 + (z1 - z0) * p
    cw, ch = im.width / 1.2 / z * 1.0, im.height / 1.2 / z
    cw, ch = W * (im.width / (1.2 * W)) / z, H * (im.height / (1.2 * H)) / z
    cw = min(cw, im.width); ch = min(ch, im.height)
    cx = im.width / 2 + dx * p * (im.width - cw) / 2; cy = im.height / 2
    box = (int(cx - cw / 2), int(cy - ch / 2), int(cx + cw / 2), int(cy + ch / 2))
    fr = im.crop(box).resize((W, H), Image.BILINEAR)
    a = np.asarray(fr).astype(np.float32) * (1 - scuro)
    # vignetta
    a *= VIGN[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
yy, xx = np.mgrid[0:H, 0:W]
VIGN = (1 - 0.55 * (((xx - W / 2) / (W * 0.75)) ** 2 + ((yy - H / 2) / (H * 0.7)) ** 2)).clip(0.25, 1).astype(np.float32)

# ---------------- testo -----------------
def testo_img(t, font, size, col, ombra=True, glow=None, spaz=0):
    f = F(font, size); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    tw = d0.textlength(t, font=f) + spaz * max(0, len(t) - 1); asc, desc = f.getmetrics()
    m = 40; L = Image.new("RGBA", (int(tw + 2 * m), asc + desc + 2 * m), (0, 0, 0, 0))
    def scrivi(img, c):
        d = ImageDraw.Draw(img); x = m
        for ch in t:
            d.text((x, m), ch, font=f, fill=c); x += d.textlength(ch, font=f) + spaz
    if glow:
        G = Image.new("RGBA", L.size, (0, 0, 0, 0)); scrivi(G, glow + (230,)); G = G.filter(ImageFilter.GaussianBlur(18))
        L = Image.alpha_composite(L, G); L = Image.alpha_composite(L, G)
    if ombra:
        S = Image.new("RGBA", L.size, (0, 0, 0, 0)); scrivi(S, (0, 0, 0, 200)); S = S.filter(ImageFilter.GaussianBlur(6))
        L = Image.alpha_composite(L, S)
    T = Image.new("RGBA", L.size, (0, 0, 0, 0)); scrivi(T, col + (255,))
    return Image.alpha_composite(L, T)
_cache = {}
def TX(t, font, size, col, ombra=True, glow=None, spaz=0, maxw=1000):
    k = (t, font, size, col, ombra, glow, spaz)
    if k not in _cache:
        while True:
            im = testo_img(t, font, size, col, ombra, glow, spaz)
            if im.width - 80 <= maxw or size < 20: break
            size = int(size * 0.94); k2 = k
        _cache[k] = im
    return _cache[k]

def incolla(fr, L, cx, cy, a=1.0, s=1.0, rot=0.0):
    if a <= 0.01: return
    if s != 1.0: L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.BILINEAR)
    if rot: L = L.rotate(rot, resample=Image.BICUBIC, expand=True)
    if a < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    fr.alpha_composite(L, (int(cx - L.width / 2), int(cy - L.height / 2)))

def scritta(fr, t, t0, testo, cy, size=80, col=BIANCO, font=BLK, glow=None, uscita=None, dy=60, cx=W / 2, spaz=0):
    p = eo(pr(t, t0, 0.45)); a = p
    if uscita is not None: a *= 1 - pr(t, uscita, 0.3)
    incolla(fr, TX(testo, font, size, col, glow=glow, spaz=spaz), cx, cy + dy * (1 - p), a)

def pannello(fr, x0, y0, x1, y1, a, col=(8, 16, 34), alpha=200, r=36, bordo=None):
    if a <= 0: return
    P = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    d.rounded_rectangle((x0, y0, x1, y1), r, fill=col + (int(alpha * a),),
                        outline=(bordo + (int(255 * a),)) if bordo else None, width=4 if bordo else 0)
    fr.alpha_composite(P)

# ---------------- elementi grafici -----------------
def ecg(fr, t, y, col=VERDE, avanz=1.0, ampi=140, larg=6):
    """Tracciato ECG che scorre; avanz 0..1 = quanta parte dello schermo è disegnata."""
    d = ImageDraw.Draw(fr); pts = []
    n = int(W * avanz)
    for x in range(0, max(2, n), 4):
        ph = ((x + t * 420) % 360) / 360
        v = 0
        if 0.40 < ph < 0.44: v = -0.25 * math.sin((ph - 0.40) / 0.04 * math.pi)
        elif 0.47 < ph < 0.49: v = 0.3 * (ph - 0.47) / 0.02
        elif 0.49 < ph < 0.52: v = 0.3 - 1.6 * (ph - 0.49) / 0.03
        elif 0.52 < ph < 0.55: v = -1.3 + 1.3 * (ph - 0.52) / 0.03
        elif 0.62 < ph < 0.70: v = -0.3 * math.sin((ph - 0.62) / 0.08 * math.pi)
        pts.append((x, y + v * ampi))
    if len(pts) > 1:
        G = Image.new("RGBA", fr.size, (0, 0, 0, 0)); dg = ImageDraw.Draw(G)
        dg.line(pts, fill=col + (200,), width=larg * 4); G = G.filter(ImageFilter.GaussianBlur(14))
        fr.alpha_composite(G); ImageDraw.Draw(fr).line(pts, fill=col + (255,), width=larg)
        x, yv = pts[-1]; ImageDraw.Draw(fr).ellipse((x - 12, yv - 12, x + 12, yv + 12), fill=BIANCO + (255,))

def sirena(fr, t, forza=0.5):
    """Lampeggio rosso/blu ai lati."""
    ph = (t * 2.2) % 1
    for lato, col, on in ((0, ROSSO, ph < 0.5), (1, BLU, ph >= 0.5)):
        if not on: continue
        a = forza * math.sin((ph % 0.5) / 0.5 * math.pi)
        x = 0 if lato == 0 else W
        G = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(G)
        d.ellipse((x - 520, 300, x + 520, 1620), fill=col + (int(170 * a),))
        fr.alpha_composite(G.filter(ImageFilter.GaussianBlur(120)))

_timb = {}
def timbro(fr, t, t0, testo, cx, cy, col=ORO, size=150):
    if t < t0: return
    if testo not in _timb:
        f = F(BLK, size); d0 = ImageDraw.Draw(Image.new("L", (1, 1))); tw = d0.textlength(testo, font=f)
        w, h = int(tw + 140), int(size * 1.6)
        L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.rounded_rectangle((10, 10, w - 10, h - 10), 30, outline=col + (255,), width=16)
        d.text((70, h / 2 - size * 0.62), testo, font=f, fill=col + (255,))
        # grana del timbro
        rnd = np.random.default_rng(4); A = np.asarray(L.getchannel("A")).astype(np.float32)
        A *= (rnd.random(A.shape) > 0.12); L.putalpha(Image.fromarray(A.astype(np.uint8)))
        _timb[testo] = L
    p = pr(t, t0, 0.22); s = 2.4 - 1.4 * eo(p)
    incolla(fr, _timb[testo], cx, cy, a=min(1, p * 2), s=s, rot=-8)

def flash(fr, a, col=BIANCO):
    if a <= 0: return
    fr.alpha_composite(Image.new("RGBA", fr.size, col + (int(255 * cl(a)),)))

def tremolio(t, t0, forza=18):
    if t < t0 or t > t0 + 0.35: return 0, 0
    k = 1 - (t - t0) / 0.35
    return int(forza * k * math.sin(t * 90)), int(forza * k * math.cos(t * 77))

GRANA = [Image.fromarray(np.random.default_rng(i).integers(0, 255, (H // 2, W // 2), dtype=np.uint8)).resize((W, H)) for i in range(6)]
def grana(fr, t, forza=14):
    g = GRANA[int(t * 24) % 6]; L = Image.new("RGBA", (W, H), (128, 128, 128, 0)); L.putalpha(g.point(lambda v: forza if v > 128 else 0))
    fr.alpha_composite(L)

# ---------------- montaggio (voce v4, ~103 s) -----------------
LOGO = Image.open("kit/logo-cisl-fp-padova-rovigo.png").convert("RGBA")
DELEG = [("AOUP Padova", "Achille 391 127 1018 · Giovanna 389 928 5301", "cisl.fp@aopd.veneto.it"),
         ("ULSS 6 Euganea", "Fabio Turato 335 686 5715 · Brenda Bergo 339 313 5967", "Emiliano Bedon 346 743 0752 · Alessandro Piovan 335 746 9671"),
         ("ULSS 5 Polesana", "Carlo Cogo 335 109 9506", None),
         ("IOV", "Fabio Turato 335 686 5715", None)]
# voci del cedolino nell'ordine in cui la voce le nomina (arretrati, recupero, imponibile, ritenuta)
VOCI = [(62.86, "25565", "ARR.AP.INDENNITA' PRONTO SOCCORSO"), (63.72, "45565", "REC.INDENNITA' PRONTO SOCCORSO"),
        (67.04, "97300", "(IMP. A.P.) IMPONIBILE IRPEF TASSAZ.SEP."), (68.0, "79900", "(RIT. A.P.) IRPEF NETTA/TASSAZ.SEPARATA")]
SHIFT = 0.44   # dopo l'inserto «aziende del Veneto» la voce è più avanti di 0,44 s
TAGLI = [0, 4.0, 12.0, 18.1, 24.6, 35.8, 41.9, 54.0, 68.9, 72.84, 80.04, 84.74, 91.64, 96.34, DUR]

_LOGO_ANG = None
def logo_angolo(fr):
    """Logo CISL FP Padova Rovigo, sempre in alto a sinistra, su targhetta bianca."""
    global _LOGO_ANG
    if _LOGO_ANG is None:
        L = LOGO.resize((int(LOGO.width * 1.05), int(LOGO.height * 1.05)), Image.LANCZOS)
        T = Image.new("RGBA", (L.width + 36, L.height + 24), (0, 0, 0, 0))
        ImageDraw.Draw(T).rounded_rectangle((0, 0, T.width - 1, T.height - 1), 22, fill=(255, 255, 255, 240))
        T.alpha_composite(L, (18, 12)); _LOGO_ANG = T
    fr.alpha_composite(_LOGO_ANG, (40, 44))

def scena(t):
    for i in range(len(TAGLI) - 1):
        if t < TAGLI[i + 1]: return i, t - TAGLI[i], TAGLI[i + 1] - TAGLI[i]
    return len(TAGLI) - 2, 0, 1

def punto_domanda(fr, t, t0, cx, cy, col=ORO, size=420):
    if t < t0: return
    s = 0.4 + 0.6 * molla(pr(t, t0, 0.7)); oscilla = 6 * math.sin((t - t0) * 2.5)
    incolla(fr, TX("?", BLK, size, col, glow=col), cx, cy, min(1, pr(t, t0, 0.2) * 3), s, oscilla)

def frame(t):
    i, tl, dur = scena(t); p = tl / dur
    t_vero = t
    if i >= 9: t = t - SHIFT   # le scene dopo l'inserto usano i tempi della voce originale
    if i == 0:   # CODICE ROSSO
        fr = sfondo("b4_monitor", p, 1.15, 1.0, scuro=0.7).convert("RGBA")
        ecg(fr, t, 1240, ROSSO if t < 1.5 else VERDE, avanz=eo(pr(t, 0, 1.4)))
        sirena(fr, t, 0.55 * (1 - pr(t, 1.5, 0.6)))
        scritta(fr, t, 0.05, "CODICE", 620, 150, BIANCO, spaz=10)
        scritta(fr, t, 0.25, "ROSSO", 790, 210, ROSSO, glow=ROSSO, spaz=8)
        scritta(fr, t, 1.45, "…ma questa volta è una", 1450, 56, BIANCO, XB)
        scritta(fr, t, 2.75, "BUONA NOTIZIA", 1560, 104, VERDE, glow=VERDE)
    elif i == 1:  # l'indennità
        fr = sfondo("b1_ambulanza", p, 1.0, 1.12, dx=0.3, scuro=0.6).convert("RGBA")
        sirena(fr, t, 0.3)
        pannello(fr, 70, 420, 1010, 840, eo(pr(tl, 0.1, 0.4)), bordo=ROSSO)
        scritta(fr, t, 4.1, "L'INDENNITÀ DI", 510, 70, BIANCO)
        scritta(fr, t, 5.4, "PRONTO SOCCORSO", 630, 82, ROSSO, glow=ROSSO)
        scritta(fr, t, 7.5, "pagata ad aprile–maggio 2026", 745, 50, GRIGIO, XB)
        pannello(fr, 170, 1080, 910, 1500, eo(pr(t, 9.9, 0.4)), alpha=215, bordo=ORO)
        scritta(fr, t, 10.0, "delibera regionale", 1170, 56, GRIGIO, XB)
        scritta(fr, t, 10.5, "DGR 83/2026", 1310, 104, ORO, glow=ORO)
        scritta(fr, t, 10.9, "Regione Veneto", 1430, 46, BIANCO, XB, dy=20)
    elif i == 2:  # la domanda
        fr = sfondo("b8_calcolatrice", p, 1.0, 1.14, dx=-0.2, scuro=0.6).convert("RGBA")
        scritta(fr, t, 12.05, "SU QUELLE SOMME", 380, 84, BIANCO)
        scritta(fr, t, 13.3, "una domanda precisa", 480, 52, GRIGIO, XB)
        punto_domanda(fr, t, 13.6, W / 2, 820)
        pannello(fr, 80, 1150, 1000, 1660, eo(pr(t, 14.5, 0.4)), alpha=215)
        scritta(fr, t, 14.6, "TASSATE INSIEME", 1240, 76, BIANCO)
        scritta(fr, t, 15.3, "allo stipendio di quest'anno", 1340, 50, GRIGIO, XB)
        scritta(fr, t, 17.15, "OPPURE NO?", 1500, 110, ROSSO, glow=ROSSO)
    elif i == 3:  # l'interpello
        fr = sfondo("b6_documenti", p, 1.0, 1.12, dx=0.25, scuro=0.58).convert("RGBA")
        a = eo(pr(t, 18.15, 0.4))
        pannello(fr, 110, 330, 970, 1250, a, alpha=215)
        scritta(fr, t, 18.2, "REGIONE VENETO", 450, 78, BIANCO)
        scritta(fr, t, 19.95, "↓  INTERPELLO  ↓", 610, 64, ORO, glow=ORO, dy=30)
        scritta(fr, t, 20.6, "AGENZIA DELLE", 780, 78, BIANCO)
        scritta(fr, t, 20.9, "ENTRATE", 900, 104, BIANCO)
        if t > 21.4: ecg(fr, t, 1100, ORO, avanz=eo(pr(t, 21.4, 1.0)), ampi=70, larg=5)
        scritta(fr, t, 22.3, "una domanda ufficiale", 1450, 54, GRIGIO, XB)
        scritta(fr, t, 23.5, "NERO SU BIANCO", 1560, 96, BIANCO, glow=ORO)
    elif i == 4:  # ci ha dato ragione + arretrati
        dx, dy = tremolio(t, 27.12)
        fr = sfondo("b4_monitor", p, 1.05, 1.16, scuro=0.75).convert("RGBA")
        scritta(fr, t, 24.7, "LA RISPOSTA È ARRIVATA", 330 + dy, 64, GRIGIO, XB)
        scritta(fr, t, 26.0, "L'AGENZIA CI HA DATO", 470 + dy, 66, BIANCO, XB)
        timbro(fr, t, 27.05, "RAGIONE ✓", W / 2 + dx, 650 + dy, ORO, 140)
        flash(fr, 0.6 * (1 - pr(t, 27.12, 0.25)) * (t >= 27.12), ORO)
        pannello(fr, 90, 960, 990, 1640, eo(pr(t, 28.0, 0.4)), alpha=210, bordo=ORO)
        scritta(fr, t, 28.1, "QUELLE SOMME SONO", 1050, 60, GRIGIO, XB)
        scritta(fr, t, 29.45, "ARRETRATI", 1170, 120, ORO, glow=ORO)
        scritta(fr, t, 30.4, "riferiti ad anni precedenti", 1310, 52, BIANCO, XB)
        scritta(fr, t, 32.6, "per contratti collettivi", 1420, 48, GRIGIO, XB)
        scritta(fr, t, 33.6, "arrivati dopo", 1500, 48, GRIGIO, XB)
    elif i == 5:  # tassazione separata
        fr = sfondo("b6_documenti", p, 1.15, 1.02, dx=-0.3, scuro=0.7).convert("RGBA")
        scritta(fr, t, 35.9, "e per gli arretrati la legge prevede la", 560, 44, GRIGIO, XB)
        incolla(fr, TX("TASSAZIONE", BLK, 120, ORO, glow=ORO), W / 2, 760, min(1, pr(t, 36.7, 0.15) * 2), 0.6 + 0.4 * molla(pr(t, 36.7, 0.6)))
        incolla(fr, TX("SEPARATA", BLK, 120, ORO, glow=ORO), W / 2, 900, min(1, pr(t, 37.1, 0.15) * 2), 0.6 + 0.4 * molla(pr(t, 37.1, 0.6)))
        pannello(fr, 140, 1120, 940, 1420, eo(pr(t, 38.1, 0.4)), alpha=215)
        scritta(fr, t, 38.15, "ARTICOLO 17", 1210, 84, BIANCO)
        scritta(fr, t, 39.5, "Testo unico delle imposte sui redditi", 1320, 38, GRIGIO, XB, dy=20)
        if t > 39.8: ecg(fr, t, 1640, VERDE, avanz=eo(pr(t, 39.8, 1.2)), ampi=80, larg=5)
    elif i == 6:  # cosa vuol dire
        fr = sfondo("b2_corridoio", p, 1.0, 1.1, scuro=0.62).convert("RGBA")
        scritta(fr, t, 42.0, "COSA VUOL DIRE?", 360, 84, BIANCO)
        scritta(fr, t, 43.2, "in parole semplici", 450, 46, GRIGIO, XB)
        base = 1400; a = eo(pr(t, 44.9, 0.5))
        d = ImageDraw.Draw(fr)
        scritta(fr, t, 44.95, "non si somma al reddito di quest'anno", 560, 46, BIANCO, XB)
        scritta(fr, t, 47.85, "e non lo fa salire di scaglione", 630, 46, ORO, XB)
        if a > 0:
            h1 = 440 * a
            d.rounded_rectangle((170, base - h1, 470, base), 24, fill=(90, 110, 150, 230))
            # tacche degli scaglioni
            for k in range(1, 4):
                yk = base - k * 140
                if yk > base - h1: d.line((180, yk, 460, yk), fill=(255, 255, 255, 90), width=3)
            incolla(fr, TX("REDDITO 2026", XB, 40, BIANCO), 320, base + 60, a)
            s = eio(pr(t, 49.2, 0.9))
            bx0 = 170 + s * 440; by1 = base - h1 - 10 + s * (h1 + 10)
            d.rounded_rectangle((bx0, by1 - 220, bx0 + 300, by1), 24, fill=ROSSO + (240,))
            incolla(fr, TX("INDENNITÀ", BLK, 40, BIANCO, ombra=False), bx0 + 150, by1 - 135, a)
            incolla(fr, TX("PS", BLK, 52, BIANCO, ombra=False), bx0 + 150, by1 - 75, a)
            if s > 0.95: incolla(fr, TX("A PARTE", BLK, 50, ORO), 760, base + 60, eo(pr(t, 50.0, 0.3)))
        pannello(fr, 80, 1590, 1000, 1790, eo(pr(t, 50.8, 0.4)), alpha=215, bordo=ORO)
        scritta(fr, t, 50.9, "aliquota calcolata sul reddito dei", 1645, 44, BIANCO, XB, dy=20)
        scritta(fr, t, 52.6, "DUE ANNI PRECEDENTI", 1730, 62, ORO, dy=20)
    elif i == 7:  # busta paga
        fr = sfondo("b3_cedolino", p, 1.05, 1.18, scuro=0.7).convert("RGBA")
        scritta(fr, t, 54.1, "E IN BUSTA PAGA?", 270, 66, GRIGIO, XB)
        scritta(fr, t, 56.3, "IN TUTTE LE AZIENDE", 380, 76, BIANCO)
        scritta(fr, t, 57.2, "DEL VENETO", 480, 86, ORO, glow=ORO)
        scritta(fr, t, 58.1, "nel cedolino di", 580, 46, GRIGIO, XB)
        scritta(fr, t, 58.9, "DICEMBRE 2026", 670, 84, VERDE, glow=VERDE)
        pannello(fr, 50, 780, 1030, 1660, eo(pr(t, 60.2, 0.4)), col=(250, 250, 245), alpha=240)
        incolla(fr, TX("CERCA QUESTE VOCI", BLK, 50, NAVY, ombra=False), W / 2, 860, eo(pr(t, 60.3, 0.4)))
        for k, (t0, cod, desc) in enumerate(VOCI):
            y = 980 + k * 165; a = eo(pr(t, t0, 0.35))
            if a <= 0: continue
            dx = 60 * (1 - a)
            incolla(fr, TX(cod, BLK, 58, ROSSO, ombra=False), 190 + dx, y, a)
            incolla(fr, TX(desc, XB, 30, NAVY, ombra=False, maxw=680), 650 + dx, y, a)
            d = ImageDraw.Draw(fr); d.line((90, y + 70, 990, y + 70), fill=(200, 200, 200, int(255 * a)), width=2)
        if t > 65.4:  # etichetta «tassazione separata» sulle ultime due
            incolla(fr, TX("TASSAZIONE SEPARATA", BLK, 40, ORO), W / 2, 1730, eo(pr(t, 65.4, 0.4)))
    elif i == 8:  # non trovi le voci?
        fr = sfondo("b2_corridoio", p, 1.15, 1.0, dx=0.4, scuro=0.68).convert("RGBA")
        scritta(fr, t, 69.05, "NON TROVI", 640, 96, BIANCO)
        scritta(fr, t, 69.55, "LE VOCI?", 780, 130, ORO, glow=ORO)
        pannello(fr, 110, 1080, 970, 1400, eo(pr(t, 70.3, 0.4)), alpha=215, bordo=VERDE)
        scritta(fr, t, 70.35, "CHIEDI AL TUO", 1180, 70, BIANCO)
        scritta(fr, t, 70.85, "DELEGATO", 1300, 96, VERDE, glow=VERDE)
        scritta(fr, t, 71.45, "di verificarle con te", 1500, 50, GRIGIO, XB)
    elif i == 9:  # lavoro di squadra
        fr = sfondo("b5_alba", p, 1.0, 1.12, scuro=0.45).convert("RGBA")
        scritta(fr, t, 72.5, "NON È ARRIVATO", 500, 92, BIANCO)
        scritta(fr, t, 74.35, "PER CASO", 620, 120, ORO, glow=ORO)
        pannello(fr, 90, 1140, 990, 1640, eo(pr(t, 75.4, 0.4)), alpha=200)
        scritta(fr, t, 75.5, "un grande", 1210, 50, GRIGIO, XB)
        scritta(fr, t, 76.25, "LAVORO DI SQUADRA", 1310, 76, BIANCO)
        scritta(fr, t, 77.5, "SINERGIA", 1440, 84, VERDE, glow=VERDE)
        scritta(fr, t, 78.2, "+", 1515, 50, BIANCO, dy=10)
        scritta(fr, t, 78.65, "COMPETENZA", 1580, 84, ORO, glow=ORO)
    elif i == 10:  # grazie
        fr = sfondo("b1_ambulanza", p, 1.12, 1.0, dx=-0.3, scuro=0.62).convert("RGBA")
        sirena(fr, t, 0.4)
        scritta(fr, t, 79.7, "GRAZIE", 520, 200, BIANCO, glow=ROSSO, spaz=6)
        pannello(fr, 70, 760, 1010, 1420, eo(pr(t, 80.3, 0.4)), alpha=215, bordo=ROSSO)
        scritta(fr, t, 80.4, "ai delegati CISL FP", 850, 58, BIANCO, XB)
        scritta(fr, t, 81.8, "PRONTO SOCCORSO", 1000, 88, ROSSO, glow=ROSSO)
        scritta(fr, t, 82.6, "+", 1095, 52, BIANCO, dy=10)
        scritta(fr, t, 83.15, "SUEM 118", 1210, 120, BLU, glow=BLU)
        ecg(fr, t, 1650, VERDE, avanz=eo(pr(t, 79.6, 1.5)), ampi=90, larg=5)
    elif i == 11:  # in prima linea
        fr = sfondo("b7_interno118", p, 1.0, 1.14, scuro=0.6).convert("RGBA")
        sirena(fr, t, 0.25)
        scritta(fr, t, 84.4, "OGNI GIORNO", 420, 70, GRIGIO, XB)
        scritta(fr, t, 85.8, "IN PRIMA LINEA", 540, 100, BIANCO, glow=BLU)
        scritta(fr, t, 86.5, "accanto ai pazienti", 650, 52, BIANCO, XB)
        pannello(fr, 90, 1220, 990, 1640, eo(pr(t, 87.9, 0.4)), alpha=215, bordo=ORO)
        scritta(fr, t, 88.0, "e questa volta", 1300, 52, GRIGIO, XB)
        scritta(fr, t, 89.0, "IN PRIMA LINEA", 1410, 84, ORO, glow=ORO)
        scritta(fr, t, 89.85, "anche per i colleghi", 1530, 60, BIANCO, XB)
    elif i == 12:  # le regole
        fr = sfondo("b9_ingresso_alba", p, 1.0, 1.12, dx=-0.3, scuro=0.5).convert("RGBA")
        scritta(fr, t, 91.3, "quando si conoscono", 560, 54, GRIGIO, XB)
        scritta(fr, t, 92.45, "LE REGOLE", 680, 110, BIANCO)
        scritta(fr, t, 93.2, "e si lavora", 810, 54, GRIGIO, XB)
        scritta(fr, t, 93.6, "INSIEME", 930, 110, VERDE, glow=VERDE)
        pannello(fr, 120, 1260, 960, 1500, eo(pr(t, 94.4, 0.4)), alpha=215, bordo=ORO)
        scritta(fr, t, 94.5, "I RISULTATI", 1340, 80, BIANCO, dy=30)
        scritta(fr, t, 95.05, "ARRIVANO", 1430, 80, ORO, glow=ORO, dy=30)
    else:  # chiusura
        fr = Image.new("RGBA", (W, H), NAVY + (255,))
        ecg(fr, t, 300, VERDE, avanz=1.0, ampi=45, larg=4)
        L = LOGO.resize((LOGO.width * 2, LOGO.height * 2), Image.LANCZOS)
        pannello(fr, W / 2 - 300, 360, W / 2 + 300, 660, eo(pr(t, 96.0, 0.4)), col=BIANCO, alpha=255)
        incolla(fr, L, W / 2, 510, eo(pr(t, 96.1, 0.4)))
        scritta(fr, t, 96.0, "Per qualsiasi dubbio contatta", 750, 48, BIANCO, XB, dy=25)
        scritta(fr, t, 97.6, "il tuo delegato di riferimento", 820, 48, ORO, XB, dy=25)
        y = 950
        for k, (ter, r1, r2) in enumerate(DELEG):
            a = eo(pr(t, 98.2 + k * 0.45, 0.4))
            incolla(fr, TX(ter, BLK, 46, ROSSO, ombra=False), W / 2, y, a)
            incolla(fr, TX(r1, XB, 33, BIANCO, ombra=False, maxw=960), W / 2, y + 58, a)
            if r2: incolla(fr, TX(r2, XB, 33, BIANCO, ombra=False, maxw=960), W / 2, y + 106, a)
            y += 200 if r2 else 155
        scritta(fr, t, 101.55, "AL TUO FIANCO", 1760, 80, VERDE, glow=VERDE, dy=30)
    logo_angolo(fr)
    grana(fr, t)
    for c in TAGLI[1:-1]:
        if abs(t_vero - c) < 0.12: flash(fr, 1 - abs(t_vero - c) / 0.12 * 1.0, (0, 0, 0))
    flash(fr, 1 - pr(t_vero, 0, 0.25), (0, 0, 0)); flash(fr, pr(t_vero, DUR - 0.6, 0.6), (0, 0, 0))
    return fr.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "foto":
        for tt in sys.argv[2:]:
            frame(float(tt)).save(f"lavoro/foto/f_{float(tt):05.1f}.jpg", quality=85)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "lavoro/video-solo.mp4"],
                         stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for k in range(n):
        p.stdin.write(frame(k / FPS).tobytes())
        if k % 300 == 0: print(k, "/", n, flush=True)
    p.stdin.close(); p.wait()
