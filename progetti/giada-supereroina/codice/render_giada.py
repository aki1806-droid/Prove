#!/usr/bin/env python3
"""
«Giada: le origini di un'eroina» — CISL FP Padova Rovigo. Video verticale 1080x1920, 30 fps.
Fumetto pop art con Giada (clip HeyGen delle immagini del kit): retinatura, riquadri gialli, onomatopee a stella, timbri.

Uso (dalla cartella progetti/giada-supereroina):
    python3 codice/render_giada.py --tempi | --anteprima | --parte 1/4 --uscita lavoro/p1.mp4
Motore comune: strumenti-kit/motore_kit.py. Voce «Luca» (HeyGen) a 1,15x, 0,5 s di respiro prima della fonte del potere.
"""
import math, os, random, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
from motore_kit import *
import motore_kit as M
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

P = Progetto(BASE, atempo=1.15, ritardo=0.4, pause={6: 0.5}, coda=1.6)
usa(P)
tp = P.tp

TEAL, GIALLO, ARANCIO, INK = (26, 158, 143), (255, 210, 63), (255, 107, 53), (17, 17, 17)
ROSSO = (222, 58, 30)
BG, XB, IB = "Bangers-Regular.ttf", "Inter-ExtraBold.otf", "Inter-Black.otf"
M.STILE_DID.update({"fondo": INK, "alfa": 165})
M.TRANS.update({"tipo": "tendina", "dur": 0.25})

# ---------------- look da fumetto ----------------
_ret = {}
def retinatura(img, forza=1.0):
    """Puntini di retino che crescono verso i bordi, più la cornice nera della vignetta."""
    if "r" not in _ret:
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); passo = 22
        for y in range(0, H + passo, passo):
            for x in range((y // passo % 2) * passo // 2, W + passo, passo):
                dx, dy = (x - W/2) / (W/2), (y - H/2) / (H/2); r = math.hypot(dx * 0.9, dy)
                rr = 7.5 * cl((r - 0.62) / 0.5)
                if rr > 0.6: d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=INK + (90,))
        d.rectangle((0, 0, W - 1, H - 1), outline=INK + (255,), width=12)
        _ret["r"] = L
    L = _ret["r"]
    if forza < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * forza)))
    img.alpha_composite(L)
    return img

def look(img, sat=1.12):
    img = satura(img, sat); retinatura(img); return img

_box = {}
def didabox_img(righe, fondo=GIALLO, pad=(40, 22), bordo=6):
    """Riquadro didascalia da fumetto: fondo pieno, bordo nero, ombra piena sfalsata. righe: (testo, font, size, colore)."""
    k = (tuple(righe), fondo, pad)
    if k in _box: return _box[k]
    d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    fs = [(s, F(f, sz), c) for (s, f, sz, c) in righe]; hs = [int(f.size * 1.15) for _, f, _ in fs]
    w = int(max(d0.textlength(s, font=f) for s, f, _ in fs) + 2 * pad[0]); h = int(sum(hs) + 2 * pad[1])
    L = Image.new("RGBA", (w + 24, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rectangle((12, 12, w + 12, h + 12), fill=INK + (255,))
    d.rectangle((0, 0, w, h), fill=fondo + (255,), outline=INK + (255,), width=bordo)
    y = pad[1]
    for (s, f, c), hh in zip(fs, hs):
        d.text((w / 2, y + hh / 2), s, font=f, fill=c + (255,), anchor="mm"); y += hh
    _box[k] = L
    return L

def R(s, sz=64, col=INK, f=BG): return (s, f, sz, col)

def box(img, t, t0, righe, cx, cy, ang=0, uscita=None, **kw):
    p = pr(t, t0, 0.38)
    if p <= 0: return
    a = cl(p * 3) * (1 - pr(t, uscita, 0.25) if uscita is not None else 1)
    ruota_incolla(img, didabox_img(righe, **kw), cx, cy, ang, scala=rimbalzo(p), alpha=a)

_st = {}
def stella_img(testo, size=120, fondo=GIALLO, col=ARANCIO, punte=14, seed=1):
    k = (testo, size, fondo, col, punte)
    if k in _st: return _st[k]
    f = F(BG, size); d0 = ImageDraw.Draw(Image.new("L", (1, 1))); tw = d0.textlength(testo, font=f)
    rx, ry = tw * 0.5 + 90, size * 0.55 + 80; Wl, Hl = int(2 * rx + 40), int(2 * ry + 40)
    L = Image.new("RGBA", (Wl, Hl), (0, 0, 0, 0)); d = ImageDraw.Draw(L); rng = random.Random(seed)
    cx, cy = Wl / 2, Hl / 2; pts = []
    for i in range(punte * 2):
        a = math.pi * i / punte + rng.uniform(-0.08, 0.08); k_ = 1.0 if i % 2 == 0 else 0.68 + rng.uniform(-0.05, 0.05)
        pts.append((cx + math.cos(a) * rx * k_, cy + math.sin(a) * ry * k_))
    d.polygon([(x + 8, y + 8) for x, y in pts], fill=INK + (255,))
    d.polygon(pts, fill=fondo + (255,), outline=INK + (255,)); d.line(pts + [pts[0]], fill=INK + (255,), width=7)
    d.text((cx + 5, cy + 5), testo, font=f, fill=INK + (255,), anchor="mm")
    d.text((cx, cy), testo, font=f, fill=col + (255,), anchor="mm", stroke_width=5, stroke_fill=INK + (255,))
    _st[k] = L
    return L

def onomatopea(img, t, t0, testo, cx, cy, ang=-8, dur=None, **kw):
    p = pr(t, t0, 0.22)
    if p <= 0: return
    a = 1.0 if dur is None else 1 - pr(t, t0 + dur, 0.2)
    if a <= 0: return
    tr = 4 * math.sin((t - t0) * 40) * (1 - pr(t, t0, 0.5))
    ruota_incolla(img, stella_img(testo, **kw), cx, cy, ang + tr, scala=rimbalzo(p) * (1 + 0.03 * math.sin(t * 9)), alpha=a)

_tim = {}
def timbro_img(testo, size=104):
    if testo not in _tim:
        righe = testo.split("\n"); f = F(BG, size); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
        w = int(max(d0.textlength(r, font=f) for r in righe) + 90); h = int(len(righe) * size * 1.0 + 50)
        L = Image.new("RGBA", (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L); c = ROSSO + (245,)
        d.rectangle((10, 10, w + 10, h + 10), outline=c, width=12); d.rectangle((26, 26, w - 6, h - 6), outline=c, width=4)
        for i, r in enumerate(righe): d.text((10 + w / 2, 10 + 25 + (i + 0.5) * size), r, font=f, fill=c, anchor="mm")
        a = np.array(L.getchannel("A"), np.float32); a[np.random.default_rng(len(testo)).random(a.shape) < 0.08] *= 0.3
        L.putalpha(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))); _tim[testo] = L
    return _tim[testo]

def timbro(img, t, t0, testo, cx=W / 2, cy=1300, ang=-11):
    """Scala 2 -> 1 in 4 fotogrammi; poi la scena scuote lo schermo di 8 px per 6 fotogrammi."""
    if t < t0: return
    p = pr(t, t0, 4 / FPS); ruota_incolla(img, timbro_img(testo), cx, cy, ang, scala=2 - eio(p), alpha=0.4 + 0.6 * p)

def cattivo(img, t, t0, nome, cx=W / 2, cy=300, ang=-2):
    """Cartiglio del cattivo: nero con lettere gialle."""
    box(img, t, t0, [R("ENTRA IN SCENA", 34, ARANCIO), R(nome, 76, GIALLO)], cx, cy, ang, fondo=INK, pad=(36, 16))

def linee_velocita(img, t, cx, cy, a, n=40, seed=5):
    if a <= 0: return
    rng = random.Random(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        ang = rng.uniform(0, 2 * math.pi) + t * 0.2; r0 = rng.uniform(520, 700); r1 = r0 + rng.uniform(300, 700)
        d.line((cx + math.cos(ang) * r0, cy + math.sin(ang) * r0, cx + math.cos(ang) * r1, cy + math.sin(ang) * r1),
               fill=(255, 255, 255, int(150 * a)), width=rng.randint(3, 8))
    img.alpha_composite(L)

# ======================= SCENE =======================
def s01(t, d):
    img = kb("01-citta-792", 1.0 + 0.04 * t / d, 0.5, 0.5); look(img)
    # copertina dell'albo: testata che si apre (cerniera a sinistra) e lascia la vignetta
    ap = eio(pr(t, 1.9, 0.55))
    if ap < 1:
        L = Image.new("RGBA", (W, 560), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        d.rectangle((0, 0, W, 470), fill=TEAL + (255,)); d.rectangle((0, 462, W, 476), fill=INK + (255,))
        T(L, (W / 2 - 40, 210), "GIADA", F(BG, 230), GIALLO, ombra=False, contorno=8, col_c=INK)
        T(L, (W / 2 - 40, 380), "LE ORIGINI", F(BG, 96), BIANCO, ombra=False, contorno=5, col_c=INK)
        d.ellipse((W - 210, 40, W - 40, 210), fill=GIALLO + (255,), outline=INK + (255,), width=6)
        T(L, (W - 125, 128), "N.1", F(BG, 70), INK, ombra=False)
        ent = eo(pr(t, 0.0, 0.45)); w = max(1, int(W * (1 - ap)))
        L = L.resize((w, 560), Image.BILINEAR)
        if ap > 0: velo(L, (0, 0, 0), 0.0); L.alpha_composite(Image.new("RGBA", L.size, (0, 0, 0, int(140 * ap))))
        img.alpha_composite(L, (0, int(-560 * (1 - ent))))
    s = tp("settecentonovantadue") - 0.15
    if t >= s:
        n = conta(t, s, 1.1, 792)
        box(img, t, s, [R(f"{n} POSTI", 96), R("AZIENDA ZERO", 50, TEAL)], W / 2, 1300, ang=-3)
    return img

def s02(t, d):
    t0 = SC["s02"]
    img = kb("01-citta-792", 1.04 + 0.02 * t / d, 0.5, 0.5); look(img)
    linee_velocita(img, t, W / 2, 560, 0.6 * eo(pr(t, 0.1, 0.4)))
    box(img, t, 0.1, [R("MA OGNI EROINA", 70), R("HA I SUOI NEMICI…", 70, ROSSO)], W / 2, 1300, ang=-2)
    return img

def fallimento(base, t, d, nome, ono, ono_xy, t_ono, stamp, t_stamp, extra=None, kbz=None, pos=(W / 2, 1300), cy_nome=300):
    img = kbz(t) if kbz else kb(base, 1.0 + 0.05 * t / d, 0.5, 0.5)
    look(img)
    if extra: extra(img, t)
    cattivo(img, t, 0.05, nome, cy=cy_nome)
    onomatopea(img, t, t_ono, ono, *ono_xy, dur=t_stamp - t_ono - 0.05)
    timbro(img, t, t_stamp, stamp, *pos)
    return scossa(img, t, [t_stamp + 4 / FPS], 8, 6 / FPS)

def s03(t, d):
    t0 = SC["s03"]
    def extra(img, t): fogli(img, t, 0, n=12, seed=3, col=(252, 252, 248))
    def kbz(t):
        j = 10 * math.sin(t * 31) * (1 - pr(t, 0.0, 0.35))
        return kb("02-mostro-fotocopie", 1.02 + 0.05 * t / d, 0.5, 0.5, dx=j, dy=j * 0.6)
    return fallimento("02-mostro-fotocopie", t, d, "IL MOSTRO DELLE FOTOCOPIE", "SBAM!", (250, 760), 0.3,
                      "SCONFITTA", tp("Sconfitta", 0) - t0, extra, kbz, cy_nome=600)

def s04(t, d):
    t0 = SC["s04"]
    def extra(img, t): alone(img, 930, 150, 150, (220, 235, 255), 0.25 + 0.15 * math.sin(t * 6))
    return fallimento("03-notte-infinita", t, d, "LA NOTTE INFINITA", "SLURP!", (830, 1020), tp("armata") - t0 + 0.3,
                      "SCONFITTA", tp("Sconfitta", 1) - t0, extra)

def s05(t, d):
    t0 = SC["s05"]
    def kbz(t):
        j = 4 * math.sin(t * 43) + 3 * math.sin(t * 29)
        return kb("04-sciame-vocali", 1.03 + 0.04 * t / d, 0.5, 0.5, dx=j, dy=j * 0.5)
    return fallimento("04-sciame-vocali", t, d, "LO SCIAME DEI VOCALI", "BZZZ!", (820, 1060), 0.35,
                      "SCONFITTA.\nDI NUOVO.", tp("Sconfitta", 2) - t0, kbz=kbz)

def s06(t, d):
    t0 = SC["s06"]
    img = kb("05-eroina-a-terra", 1.0 + 0.025 * eio(t / d), 0.5, 0.5)
    img = satura(img, 0.6); velo(img, (10, 18, 34), 0.12); retinatura(img)
    pioggia(img, t, n=120, seed=4, alfa=110)
    box(img, t, 0.15, [R("Il problema non era l'eroina.", 50, INK, XB)], W / 2, 320, ang=-1, fondo=BIANCO, pad=(30, 16))
    box(img, t, tp("Le mancava") - t0, [R("LE MANCAVA SOLO", 60), R("L'ALLENAMENTO GIUSTO", 66, TEAL)], W / 2, 500, ang=2)
    return img

def s07(t, d):
    t0 = SC["s07"]
    img = kb("06-fonte-del-potere", 1.0 + 0.06 * t / d, 0.5, 0.5)
    k = eo(pr(t, 0.0, 0.9)); img = satura(img, 0.6 + 0.75 * k)
    velo(img, (255, 214, 120), 0.10 * k); retinatura(img)
    lampo(img, (1 - pr(t, 0.05, 0.6)) * 0.6 if t > 0.05 else 0, (255, 250, 220))
    scintille(img, t, (60, 1050, W - 60, 1550), n=26, seed=7, col=(190, 255, 240), dim=14)
    p = pr(t, 0.15, 0.35)
    if p > 0: ruota_incolla(img, stella_img("LA FONTE DEL POTERE!", 86, GIALLO, TEAL, punte=18, seed=4), W / 2, 330, -3, scala=rimbalzo(p))
    b = tp("il corso") - t0
    box(img, t, b, [R("IL CORSO DI PREPARAZIONE", 52), R("CISL FP PADOVA ROVIGO", 52, TEAL)], W / 2, 1250, ang=2, fondo=BIANCO)
    a = eo(pr(t, b + 0.3, 0.4))
    if a > 0: logo(img, W / 2, 1440, 96, alpha=a)
    return img

def s08(t, d):
    t0 = SC["s08"]
    img = kb("07-allenamento-moduli", 1.0 + 0.05 * t / d, 0.5, 0.5); look(img)
    a, b = tp("Ventiquattro") - t0, tp("ognuno") - t0
    box(img, t, a, [R(f"{conta(t, a, 1.1, 24, eio)} MODULI", 92), R("DI VIDEOLEZIONI", 54, TEAL)], W / 2 - 150, 1220, ang=-3)
    box(img, t, b, [R(f"{conta(t, b, 0.8, 24, eio)} DISPENSE", 80, INK)], W / 2 + 170, 1430, ang=3, fondo=BIANCO)
    return img

def s09(t, d):
    t0 = SC["s09"]
    img = kb("08-simulazioni", 1.0 + 0.05 * t / d, 0.5, 0.5); look(img)
    box(img, t, 0.05, [R(f"{conta(t, 0.1, 1.4, 430, eio)} SIMULAZIONI", 88), R("DA 30 DOMANDE", 56, TEAL)], W / 2, 1230, ang=-2)
    box(img, t, tp("con le risposte") - t0, [R("con le risposte spiegate", 46, INK, XB)], W / 2, 1420, ang=2, fondo=BIANCO, pad=(28, 14))
    for i, (ph, xy, w) in enumerate([("Ogni errore", (830, 860), "POW!"), ("un colpo", (230, 1000), "BAM!"), ("messo a segno", (840, 1040), "POW!")]):
        s = tp(ph) - t0
        onomatopea(img, t, s, w, *xy, ang=[-10, 8, -6][i], dur=0.75, size=96, fondo=[GIALLO, ARANCIO, GIALLO][i],
                   col=[ARANCIO, GIALLO, ROSSO][i], seed=10 + i)
    return img

def s10(t, d):
    t0 = SC["s10"]
    img = kb("09-tetto-di-notte", 1.0 + 0.04 * t / d, 0.5, 0.5); look(img)
    stelle(img, t, (0, 60, W, 520), n=30, seed=3)
    box(img, t, 0.1, [R("SI ALLENA QUANDO VUOLE.", 62)], W / 2, 1300, ang=-2)
    box(img, t, tp("Anche di notte") - t0, [R("Anche di notte, dopo il turno.", 46, INK, XB)], W / 2, 1450, ang=2, fondo=BIANCO, pad=(28, 14))
    return img

def s11(t, d):
    t0 = SC["s11"]
    img = kb("10-squadra", 1.02, 0.5, 0.75 - 0.5 * eio(t / d)); look(img)
    box(img, t, 0.1, [R("E NON È SOLA:", 60, INK)], W / 2, 230, ang=-2, fondo=BIANCO, pad=(30, 12))
    box(img, t, tp("in tantissimi") - t0, [R("IN TANTISSIMI HANNO GIÀ", 54), R("INDOSSATO IL MANTELLO", 58, TEAL)], W / 2, 380, ang=2)
    return img

def s12(t, d):
    t0 = SC["s12"]
    img = kb("11-porte-della-prova", 1.0 + 0.08 * eio(t / d), 0.5, 0.5); look(img)
    raggi(img, t, W / 2, 900, eo(pr(t, 0.3, 1.2)) * 0.45, col=(255, 230, 150), n=12)
    box(img, t, 0.1, [R("IL GIORNO DELLA PROVA.", 64)], W / 2, 300, ang=-2)
    p = pr(t, tp("E lei") - t0, 0.25)
    if p > 0: ruota_incolla(img, stella_img("È PRONTA!", 120, ARANCIO, GIALLO, seed=6), W / 2, 520, 5, scala=rimbalzo(p))
    return img

def s13(t, d):
    t0 = SC["s13"]
    img = kb("12-chiusura", 1.02, 0.5, 0.5); look(img)
    box(img, t, 0.05, [R("GRATIS", 110, TEAL), R("per gli iscritti", 40, INK, XB), R("CISL FP Padova Rovigo", 40, INK, XB)], 300, 1180, ang=-4)
    box(img, t, tp("Settanta") - t0, [R("70 €", 110, ROSSO), R("per i non iscritti", 40, INK, XB), R("+ delega speciale*", 40, INK, XB)],
        780, 1330, ang=4, fondo=BIANCO)
    box(img, t, tp("una volta sola") - t0, [R("*una volta sola, senza rinnovi", 38, BIANCO, XB)], W / 2, 1515, ang=-1, fondo=TEAL, pad=(24, 10))
    return img

_pag = {}
def pagina_gialla():
    if "p" not in _pag:
        L = Image.new("RGBA", (W, H), GIALLO + (255,)); d = ImageDraw.Draw(L); passo = 26
        for y in range(0, H + passo, passo):
            for x in range((y // passo % 2) * passo // 2, W + passo, passo):
                r = 3 + 5 * (y / H); d.ellipse((x - r, y - r, x + r, y + r), fill=(240, 170, 40, 255))
        _pag["p"] = L
    return _pag["p"].copy()

def s14(t, d):
    t0 = SC["s14"]
    full = kb("12-chiusura", 1.02, 0.5, 0.5); full = satura(full, 1.12)
    # la vignetta si stringe nel riquadro in alto: il resto della pagina diventa retino giallo
    k = eio(pr(t, 0.05, 0.55)); bx = (0 + 70 * k, 0 + 150 * k, W - 70 * k, H - (H - 900) * k)
    img = pagina_gialla()
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rectangle(bx, fill=255)
    sp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); sp.paste(full, (0, int(-250 * k))); img.paste(sp, (0, 0), m)
    ImageDraw.Draw(img).rectangle(bx, outline=INK + (255,), width=12)
    ImageDraw.Draw(img).rectangle((0, 0, W - 1, H - 1), outline=INK + (255,), width=12)
    p = pr(t, tp("Il prossimo") - t0 - 0.1, 0.3)
    if p > 0: ruota_incolla(img, stella_img("IL PROSSIMO NUMERO SEI TU!", 66, BIANCO, ARANCIO, punte=20, seed=8), W / 2, 905, -3, scala=rimbalzo(p))
    a = eback(pr(t, 0.45, 0.5)); s = 1 + 0.04 * math.sin(t * 2 * math.pi * 1.0)
    if a > 0:
        rett(img, (122 + 10, 1060 + 10, 122 + 300 + 10, 1060 + 300 + 10), INK, alpha=cl(a))
        qr(img, 122 + 150, 1210, 290 * cl(a) * s, alpha=cl(a), cornice=BIANCO, bordo=INK, r=0)
    c = eo(pr(t, 0.7, 0.4))
    if c > 0:
        box(img, t, 0.7, [R("RICHIEDILO", 60), R("IN 1 MINUTO", 60, TEAL)], 740, 1130, ang=3, fondo=BIANCO, pad=(30, 12))
        rett(img, (470, 1262, 1010, 1336), INK, r=8, alpha=c)
        T(img, (740, 1299), "bit.ly/corso-infermieri-cislfp", F(XB, 33), GIALLO, alpha=c, ombra=False)
    f = eo(pr(t, tp("CISL FP Padova Rovigo. Poche") - t0 - 0.1, 0.4))
    if f > 0: logo(img, W / 2, 1460, 92, alpha=f)
    # l'albo si chiude: la copertina rientra da destra
    q = eio(pr(t, d - 0.7, 0.7))
    if q > 0:
        x = int(W * (1 - q)); rett(img, (x, 0, W, H), TEAL, alpha=1.0)
        if x < W: ImageDraw.Draw(img).rectangle((x, 0, x + 14, H), fill=INK + (255,))
    return img

# ---------------- tempi ----------------
def b(k): return P.blocco(k)[0] - 0.15
inizi = [("s01", 0), ("s02", b(1)), ("s03", b(2)), ("s04", b(3)), ("s05", b(4)), ("s06", b(5)), ("s07", b(6)),
         ("s08", b(7)), ("s09", tp("Quattrocentotrenta") - 0.15), ("s10", b(8)), ("s11", b(9)), ("s12", b(10)),
         ("s13", b(11)), ("s14", b(12))]
M.SCENE[:] = scene_da_inizi(inizi)
SC = {s["nome"]: s["inizio"] for s in M.SCENE}
M.SENZA_TRANS.update({"s02", "s14"})
VELOC["01-citta-792"] = 0.6
OFFSET[("01-citta-792", "s02")] = SC["s02"] * 0.6
OFFSET[("12-chiusura", "s14")] = SC["s14"] - SC["s13"]
M.DIDAS[:] = costruisci_didascalie([
    ("In una", "In una città con 792 posti da infermiere, Azienda Zero…"),
    ("un'eroina", "…un'eroina si prepara."),
    ("Ma ogni", "Ma ogni eroina ha i suoi nemici."),
    ("Il Mostro", "Il Mostro delle Fotocopie! Sconfitta."),
    ("La Notte", "La Notte Infinita, armata di caffè. Sconfitta."),
    ("Lo Sciame", "Lo Sciame dei Vocali! Sconfitta. Di nuovo."),
    ("Il problema", "Il problema non era l'eroina."),
    ("Le mancava", "Le mancava solo l'allenamento giusto."),
    ("Poi trovò", "Poi trovò la fonte del suo potere:"),
    ("il corso", "il corso di preparazione della CISL FP Padova Rovigo!"),
    ("Ventiquattro", "24 moduli di videolezioni, ognuno con la sua dispensa."),
    ("Quattrocentotrenta", "430 simulazioni da 30 domande, con le risposte spiegate."),
    ("Ogni errore", "Ogni errore, un colpo in più messo a segno."),
    ("Si allena", "Si allena quando vuole."),
    ("Anche di notte", "Anche di notte, dopo il turno."),
    ("E non è", "E non è sola: in tantissimi hanno già indossato il mantello."),
    ("Il giorno", "Il giorno della prova arriva."),
    ("E lei", "E lei è pronta."),
    ("Gratis", "Gratis per gli iscritti CISL FP Padova Rovigo."),
    ("Settanta", "70 euro per tutti gli altri, con la delega speciale:"),
    ("una volta sola", "una volta sola, senza rinnovi."),
    ("Ogni eroina inizia", "Ogni eroina inizia con un minuto."),
    ("Il prossimo", "Il prossimo numero sei tu."),
    ("CISL FP Padova Rovigo. Poche", "CISL FP Padova Rovigo."),
    ("Poche", "Poche promesse, molti fatti."),
])

if __name__ == "__main__":
    main({k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit() and len(k) == 3})
