#!/usr/bin/env python3
"""Reel 9:16 «Tassazione separata dell'indennità di pronto soccorso» — grafiche animate, niente avatar.
Uso: python3 codice/render_ps.py [t0 t1]  (dalla cartella del progetto). Scrive lavoro/video-solo.mp4."""
import sys, math, random, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
DUR = 59.8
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
BG = {k: carica(k) for k in ["b1_ambulanza", "b2_corridoio", "b3_cedolino", "b4_monitor", "b5_alba"]}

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

# ---------------- montaggio -----------------
LOGO = Image.open("kit/logo-cisl-fp-padova-rovigo.png").convert("RGBA")
DELEG = [("AOUP Padova", "Achille 391 127 1018 · Giovanna 389 928 5301", "cisl.fp@aopd.veneto.it"),
         ("ULSS 6 Euganea", "Fabio Turato 335 686 5715 · Brenda Bergo 339 313 5967", "Emiliano Bedon 346 743 0752 · Alessandro Piovan 335 746 9671"),
         ("ULSS 5 Polesana", "Carlo Cogo 335 109 9506", None),
         ("IOV", "Fabio Turato 335 686 5715", None)]
VOCI = [("25565", "ARR.AP.INDENNITA' PRONTO SOCCORSO"), ("45565", "REC.INDENNITA' PRONTO SOCCORSO"),
        ("79900", "(RIT. A.P.) IRPEF NETTA/TASSAZ.SEPARATA"), ("97300", "(IMP. A.P.) IMPONIBILE IRPEF TASSAZ.SEP.")]
TAGLI = [0, 4.1, 12.9, 20.9, 28.6, 37.1, 43.6, 50.35, DUR]

def scena(t):
    for i in range(len(TAGLI) - 1):
        if t < TAGLI[i + 1]: return i, t - TAGLI[i], TAGLI[i + 1] - TAGLI[i]
    return len(TAGLI) - 2, 0, 1

def frame(t):
    i, tl, dur = scena(t); p = tl / dur
    if i == 0:   # CODICE ROSSO
        fr = sfondo("b4_monitor", p, 1.15, 1.0, scuro=0.7).convert("RGBA")
        ecg(fr, t, 1240, ROSSO if t < 1.5 else VERDE, avanz=eo(pr(t, 0, 1.4)))
        sirena(fr, t, 0.55 * (1 - pr(t, 1.5, 0.6)))
        scritta(fr, t, 0.05, "CODICE", 620, 150, BIANCO, spaz=10)
        scritta(fr, t, 0.25, "ROSSO", 790, 210, ROSSO, glow=ROSSO, spaz=8)
        scritta(fr, t, 1.55, "…ma questa volta è una", 1450, 56, BIANCO, XB)
        scritta(fr, t, 2.85, "BUONA NOTIZIA", 1560, 104, VERDE, glow=VERDE)
    elif i == 1:  # indennità + interpello
        fr = sfondo("b1_ambulanza", p, 1.0, 1.12, dx=0.3, scuro=0.6).convert("RGBA")
        sirena(fr, t, 0.35)
        pannello(fr, 70, 360, 1010, 760, eo(pr(tl, 0.1, 0.4)), bordo=ROSSO)
        scritta(fr, t, 4.3, "INDENNITÀ DI", 450, 70, BIANCO, uscita=None)
        scritta(fr, t, 4.5, "PRONTO SOCCORSO", 560, 82, ROSSO, glow=ROSSO)
        scritta(fr, t, 6.1, "pagata ad aprile–maggio 2026", 670, 50, GRIGIO, XB)
        # catena interpello
        a = eo(pr(t, 8.95, 0.4))
        pannello(fr, 120, 900, 960, 1680, a, alpha=215)
        scritta(fr, t, 9.0, "REGIONE VENETO", 1000, 74, BIANCO)
        scritta(fr, t, 10.0, "↓ interpello ↓", 1140, 58, ORO, XB, dy=30)
        scritta(fr, t, 11.2, "AGENZIA DELLE", 1290, 74, BIANCO)
        scritta(fr, t, 11.4, "ENTRATE", 1390, 96, BIANCO)
        if t > 11.9: ecg(fr, t, 1560, ORO, avanz=eo(pr(t, 11.9, 0.9)), ampi=70, larg=5)
    elif i == 2:  # ci ha dato ragione
        dx, dy = tremolio(t, 14.16)
        fr = sfondo("b4_monitor", p, 1.05, 1.15, scuro=0.75).convert("RGBA")
        scritta(fr, t, 13.0, "L'AGENZIA CI HA DATO", 470 + dy, 66, BIANCO, XB)
        timbro(fr, t, 14.1, "RAGIONE ✓", W / 2 + dx, 650 + dy, ORO, 140)
        flash(fr, 0.6 * (1 - pr(t, 14.16, 0.25)) * (t >= 14.16), ORO)
        pannello(fr, 90, 900, 990, 1640, eo(pr(t, 14.95, 0.4)), alpha=210, bordo=ORO)
        scritta(fr, t, 15.0, "sono ARRETRATI", 1010, 76, BIANCO)
        scritta(fr, t, 16.9, "riferiti ad anni precedenti", 1110, 52, GRIGIO, XB)
        scritta(fr, t, 18.6, "QUINDI", 1260, 56, ORO, XB)
        scritta(fr, t, 19.0, "TASSAZIONE", 1380, 110, ORO, glow=ORO)
        scritta(fr, t, 19.9, "SEPARATA", 1500, 110, ORO, glow=ORO)
        scritta(fr, t, 20.2, "art. 17, lett. b) TUIR", 1600, 40, GRIGIO, XB, dy=15)
    elif i == 3:  # cosa vuol dire
        fr = sfondo("b2_corridoio", p, 1.0, 1.1, scuro=0.62).convert("RGBA")
        scritta(fr, t, 21.1, "COSA VUOL DIRE?", 400, 84, BIANCO)
        # due colonne: reddito 2026 e indennità che si stacca
        base = 1480; a = eo(pr(t, 21.6, 0.5))
        d = ImageDraw.Draw(fr)
        if a > 0:
            h1 = 520 * a
            d.rounded_rectangle((170, base - h1, 470, base), 24, fill=(90, 110, 150, 230))
            incolla(fr, TX("REDDITO 2026", XB, 40, BIANCO), 320, base + 60, a)
            # blocco indennità: prima sopra la colonna, poi scivola a destra
            s = eio(pr(t, 23.9, 0.9))
            bx0 = 170 + s * 440; by1 = base - h1 - 10 + s * (h1 + 10)
            d.rounded_rectangle((bx0, by1 - 220, bx0 + 300, by1), 24, fill=ROSSO + (240,))
            incolla(fr, TX("INDENNITÀ", BLK, 40, BIANCO, ombra=False), bx0 + 150, by1 - 135, a)
            incolla(fr, TX("PS", BLK, 52, BIANCO, ombra=False), bx0 + 150, by1 - 75, a)
            if s > 0.95: incolla(fr, TX("A PARTE", BLK, 50, ORO), 760, base + 60, eo(pr(t, 24.7, 0.3)))
        scritta(fr, t, 21.7, "non si somma al reddito di quest'anno", 560, 46, BIANCO, XB)
        pannello(fr, 80, 1610, 1000, 1800, eo(pr(t, 25.0, 0.4)), alpha=215, bordo=ORO)
        scritta(fr, t, 25.1, "aliquota calcolata sui", 1665, 50, BIANCO, XB, dy=20)
        scritta(fr, t, 26.6, "DUE ANNI PRECEDENTI", 1745, 60, ORO, dy=20)
    elif i == 4:  # cedolino ULSS 6
        fr = sfondo("b3_cedolino", p, 1.05, 1.18, scuro=0.7).convert("RGBA")
        scritta(fr, t, 28.75, "ULSS 6 EUGANEA", 380, 84, BIANCO)
        scritta(fr, t, 30.9, "già nel cedolino di", 490, 52, GRIGIO, XB)
        scritta(fr, t, 31.5, "DICEMBRE 2026", 590, 92, VERDE, glow=VERDE)
        pannello(fr, 50, 760, 1030, 1640, eo(pr(t, 32.4, 0.4)), col=(250, 250, 245), alpha=240)
        incolla(fr, TX("CONTROLLA QUESTE VOCI", BLK, 46, NAVY, ombra=False), W / 2, 840, eo(pr(t, 32.5, 0.4)))
        for k, (cod, desc) in enumerate(VOCI):
            t0 = 33.0 + k * 0.85; y = 960 + k * 165; a = eo(pr(t, t0, 0.35))
            if a <= 0: continue
            dx = 60 * (1 - a)
            incolla(fr, TX(cod, BLK, 58, ROSSO, ombra=False), 190 + dx, y, a)
            incolla(fr, TX(desc, XB, 30, NAVY, ombra=False, maxw=680), 650 + dx, y, a)
            d = ImageDraw.Draw(fr); d.line((90, y + 70, 990, y + 70), fill=(200, 200, 200, int(255 * a)), width=2)
    elif i == 5:  # lavoro di squadra
        fr = sfondo("b5_alba", p, 1.0, 1.12, scuro=0.45).convert("RGBA")
        scritta(fr, t, 37.3, "NON È ARRIVATO", 500, 92, BIANCO)
        scritta(fr, t, 37.9, "PER CASO", 620, 120, ORO, glow=ORO)
        pannello(fr, 90, 1140, 990, 1640, eo(pr(t, 38.9, 0.4)), alpha=200)
        scritta(fr, t, 39.2, "un grande", 1210, 50, GRIGIO, XB)
        scritta(fr, t, 40.2, "LAVORO DI SQUADRA", 1310, 76, BIANCO)
        scritta(fr, t, 41.5, "SINERGIA", 1440, 84, VERDE, glow=VERDE)
        scritta(fr, t, 42.2, "+", 1515, 50, BIANCO, dy=10)
        scritta(fr, t, 42.6, "COMPETENZA", 1580, 84, ORO, glow=ORO)
    elif i == 6:  # grazie ai delegati
        fr = sfondo("b1_ambulanza", p, 1.12, 1.0, dx=-0.3, scuro=0.62).convert("RGBA")
        sirena(fr, t, 0.4)
        scritta(fr, t, 43.8, "GRAZIE", 520, 200, BIANCO, glow=ROSSO, spaz=6)
        pannello(fr, 70, 760, 1010, 1500, eo(pr(t, 44.3, 0.4)), alpha=215, bordo=ROSSO)
        scritta(fr, t, 44.4, "ai delegati CISL FP", 840, 58, BIANCO, XB)
        scritta(fr, t, 46.2, "PRONTO SOCCORSO", 980, 88, ROSSO, glow=ROSSO)
        scritta(fr, t, 47.1, "+", 1075, 52, BIANCO, dy=10)
        scritta(fr, t, 47.4, "SUEM 118", 1180, 120, BLU, glow=BLU)
        scritta(fr, t, 49.0, "in prima linea anche qui", 1370, 52, ORO, XB)
        ecg(fr, t, 1650, VERDE, avanz=eo(pr(t, 43.7, 1.5)), ampi=90, larg=5)
    else:  # chiusura
        fr = Image.new("RGBA", (W, H), NAVY + (255,))
        ecg(fr, t, 260, VERDE, avanz=1.0, ampi=60, larg=4)
        L = LOGO.resize((LOGO.width * 2, LOGO.height * 2), Image.LANCZOS)
        pannello(fr, W / 2 - 300, 390, W / 2 + 300, 690, eo(pr(t, 50.4, 0.4)), col=BIANCO, alpha=255)
        incolla(fr, L, W / 2, 540, eo(pr(t, 50.5, 0.4)))
        scritta(fr, t, 50.5, "Per qualsiasi dubbio contatta", 790, 48, BIANCO, XB, dy=25)
        scritta(fr, t, 50.8, "il tuo delegato di riferimento", 860, 48, ORO, XB, dy=25)
        y = 1000
        for k, (ter, r1, r2) in enumerate(DELEG):
            a = eo(pr(t, 51.4 + k * 0.5, 0.4))
            incolla(fr, TX(ter, BLK, 46, ROSSO, ombra=False), W / 2, y, a)
            incolla(fr, TX(r1, XB, 33, BIANCO, ombra=False, maxw=960), W / 2, y + 58, a)
            if r2: incolla(fr, TX(r2, XB, 33, BIANCO, ombra=False, maxw=960), W / 2, y + 106, a)
            y += 200 if r2 else 155
    grana(fr, t)
    # dissolvenze tra scene (0,2 s su nero)
    for c in TAGLI[1:-1]:
        if abs(t - c) < 0.12: flash(fr, 1 - abs(t - c) / 0.12 * 1.0, (0, 0, 0))
    flash(fr, 1 - pr(t, 0, 0.25), (0, 0, 0)); flash(fr, pr(t, DUR - 0.5, 0.5), (0, 0, 0))
    return fr.convert("RGB")

if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "foto":
        for tt in sys.argv[2:]:
            frame(float(tt)).save(f"lavoro/f_{float(tt):05.1f}.jpg", quality=85)
        sys.exit()
    p = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", "lavoro/video-solo.mp4"],
                         stdin=subprocess.PIPE)
    n = int(DUR * FPS)
    for k in range(n):
        p.stdin.write(frame(k / FPS).tobytes())
        if k % 150 == 0: print(k, "/", n, flush=True)
    p.stdin.close(); p.wait()
