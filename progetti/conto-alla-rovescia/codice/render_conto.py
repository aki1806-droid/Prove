#!/usr/bin/env python3
"""
«Il conto alla rovescia» — CISL FP Padova Rovigo. Video verticale 1080x1920, 30 fps.
Thriller freddo da trailer: Elena (clip HeyGen delle immagini del kit), titoli Inter Black spaziati con bagliore bianco,
orari e contatori in cifre digitali sottili (sette segmenti disegnati), acciaio #9FB4C7, accento caldo #F4A259 dalla
scena 6, bande nere da cinema che si aprono alla scena 6, grana, fughe di luce.

Uso (dalla cartella progetti/conto-alla-rovescia):
    python3 codice/render_conto.py --tempi | --anteprima | --parte 1/4 --uscita lavoro/p1.mp4
Motore comune: strumenti-kit/motore_kit.py + cinema_kit.py. Voce «Luca» (HeyGen, chiave API) a 1,15x,
0,5 s di respiro prima del corso.
"""
import math, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
from motore_kit import *
import motore_kit as M
from cinema_kit import titolo, grana, luce, nero, tremolio, bande
from PIL import Image, ImageDraw, ImageFilter

P = Progetto(BASE, atempo=1.15, ritardo=0.4, pause={6: 0.5}, coda=1.6)
usa(P)
tp = P.tp

ACCIAIO, CALDO, INK = (159, 180, 199), (244, 162, 89), (8, 10, 14)
IB, XB = "Inter-Black.otf", "Inter-ExtraBold.otf"
M.STILE_DID.update({"fondo": (0, 0, 0), "alfa": 150})
M.TRANS.update({"tipo": "dissolvenza", "dur": 0.2})
NERO4 = 4 / FPS
BANDA = 200

def trailer(img, t, t0, testo, cx, cy, size=80, col=BIANCO, **kw):
    """Titolo da trailer: maiuscolo, spaziatura ampia che si allarga, bagliore bianco."""
    kw = {"spaz0": 8, "spaz1": 18, "dur_spaz": 3.0, "glow": 7, "d_in": 0.45, **kw}
    titolo(img, t, t0, testo, cx, cy, size, col, IB, **kw)

# ---------------- cifre digitali sottili (sette segmenti) ----------------
SEG = {"0": "abcdef", "1": "bc", "2": "abged", "3": "abgcd", "4": "fgbc", "5": "afgcd", "6": "afgedc", "7": "abc",
       "8": "abcdefg", "9": "abcdfg"}
_dg = {}
def digitale_img(s, h=150, col=BIANCO, glow=6):
    k = (s, h, col, glow)
    if k in _dg: return _dg[k]
    w = h * 0.5; sp = h * 0.18; st = max(4, int(h * 0.055)); g = h * 0.06
    larg = sum((h * 0.16 if c in ":." else (w * 1.6 if c == " " else w)) + sp for c in s)
    m = 30 + glow * 3; L = Image.new("RGBA", (int(larg + 2 * m), int(h + 2 * m)), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    x = m; y0 = m; y1 = m + h / 2; y2 = m + h
    for c in s:
        if c in ":.":
            r = st * 0.9
            pts = [(x + h * 0.08, y0 + h * 0.3), (x + h * 0.08, y0 + h * 0.7)] if c == ":" else [(x + h * 0.08, y2 - r)]
            for px, py in pts: d.ellipse((px - r, py - r, px + r, py + r), fill=col + (255,))
            x += h * 0.16 + sp; continue
        if c == " ": x += w * 1.6 + sp; continue
        if c == "-":
            d.line((x + g, y1, x + w - g, y1), fill=col + (255,), width=st); x += w + sp; continue
        segs = {"a": (x + g, y0, x + w - g, y0), "d": (x + g, y2, x + w - g, y2), "g": (x + g, y1, x + w - g, y1),
                "f": (x, y0 + g, x, y1 - g), "e": (x, y1 + g, x, y2 - g), "b": (x + w, y0 + g, x + w, y1 - g),
                "c": (x + w, y1 + g, x + w, y2 - g)}
        for sg in SEG.get(c, ""):
            a = segs[sg]; d.line(a, fill=col + (255,), width=st)
            for px, py in (a[:2], a[2:]): d.ellipse((px - st / 2, py - st / 2, px + st / 2, py + st / 2), fill=col + (255,))
        x += w + sp
    if glow:
        G = L.filter(ImageFilter.GaussianBlur(glow)); out = Image.new("RGBA", L.size, (0, 0, 0, 0))
        out.alpha_composite(G); out.alpha_composite(G); out.alpha_composite(L); L = out
    _dg[k] = L
    return L

def digitale(img, t, t0, s, cx, cy, h=150, col=BIANCO, uscita=None, d_in=0.3):
    if t < t0: return
    a = eo(pr(t, t0, d_in)) * (1 - pr(t, uscita, 0.25) if uscita is not None else 1)
    if a <= 0.01: return
    L = digitale_img(s, h, col)
    if a < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    incolla(img, L, int(cx - L.width / 2), int(cy - L.height / 2))

def contatore(img, t, t0, numero, etichetta, cx, cy, h=130, col=BIANCO, sotto=None, uscita=None):
    """Cifre digitali + etichetta da trailer, con un filo sottile."""
    if t < t0: return
    a = eo(pr(t, t0, 0.35)) * (1 - pr(t, uscita, 0.25) if uscita is not None else 1)
    if a <= 0.01: return
    digitale(img, t, t0, numero, cx, cy, h, col, uscita)
    rett(img, (cx - 100, cy + h * 0.68, cx + 100, cy + h * 0.68 + 3), ACCIAIO, alpha=a)
    titolo(img, t, t0 + 0.1, etichetta, cx, cy + h * 0.68 + 46, 34, BIANCO, IB, spaz0=4, spaz1=7, glow=4, alpha=a, maxw=480)
    if sotto: titolo(img, t, t0 + 0.2, sotto, cx, cy + h * 0.68 + 96, 32, ACCIAIO, XB, spaz0=1, spaz1=3, alpha=a, maxw=480)

def freddo(img, t, sat=0.8, blu=0.08):
    img = satura(img, sat); velo(img, (20, 40, 70), blu); vignetta(img, (2, 4, 8), 150); grana(img, t, 16); return img

def inizio_nero(img, t):
    if t < NERO4: nero(img, 1.0)
    return img

def fuga(img, t, dur=0.7, col=(255, 160, 80)):
    luce(img, 0.6 * (1 - pr(t, 0, dur)), -0.25 + 1.5 * pr(t, 0, dur), col)

def chiuse(img): bande(img, 0.0, BANDA); return img

# ======================= SCENE =======================
def s01(t, d):
    img = kb("01-orologio", 1.0 + 0.06 * t / d, 0.5, 0.5)
    img = freddo(img, t, 0.75, 0.1)
    nero(img, 1 - pr(t, 0.0, 0.8))
    trailer(img, t, 0.4, "IL CONTO", W / 2, 330, 104)
    trailer(img, t, 0.7, "ALLA ROVESCIA", W / 2, 450, 104)
    s = tp("Settecentonovantadue") - 0.1
    contatore(img, t, s, f"{conta(t, s, 1.3, 792, eio)}", "POSTI · AZIENDA ZERO", W / 2, 1250, 150)
    return chiuse(img)

def s02(t, d):
    t0 = SC["s02"]
    img = kb("01-orologio", 1.06 + 0.10 * eio(t / d), 0.5, 0.52)          # spinta in avanti nel corridoio
    img = freddo(img, t, 0.75, 0.1)
    trailer(img, t, 0.1, "È GIÀ PARTITO.", W / 2, 1300, 76, uscita=tp("E ogni notte") - t0 - 0.2)
    trailer(img, t, tp("il tempo scorre") - t0, "IL TEMPO SCORRE", W / 2, 1300, 70, col=ACCIAIO)
    return chiuse(img)

def s03(t, d):
    t0 = SC["s03"]
    img = kb("02-fotocopie", 1.0 + 0.05 * t / d, 0.5, 0.5)
    img = freddo(img, t)
    alone(img, 1010, 300, 150, (255, 235, 200), 0.18 + 0.08 * math.sin(t * 31) * (math.sin(t * 7) > 0))  # lampada che vibra
    digitale(img, t, 0.2, "02:00", W / 2, 330, 150)
    trailer(img, t, tp("La mattina") - t0, "LA MATTINA", W / 2, 1300, 62, col=ACCIAIO)
    trailer(img, t, tp("La mattina") - t0 + 0.25, "NON RICORDI NIENTE.", W / 2, 1395, 62, col=ACCIAIO)
    return chiuse(inizio_nero(img, t))

def s04(t, d):
    t0 = SC["s04"]
    img = kb("03-caffe-notturno", 1.0 + 0.05 * t / d, 0.5, 0.5)
    img = freddo(img, t)
    # fuoco che si perde e torna
    k = max(0.0, math.sin(math.pi * pr(t, 0.8, 2.0)))
    if k > 0.05: img = Image.blend(img, img.filter(ImageFilter.GaussianBlur(7)), 0.85 * k)
    digitale(img, t, 0.2, "07:15", W / 2, 320, 140)
    trailer(img, t, 0.5, "FINE TURNO", W / 2, 450, 46, col=ACCIAIO)
    return chiuse(inizio_nero(img, t))

def s05(t, d):
    t0 = SC["s05"]
    dx, dy = tremolio(t, 3)
    img = kb("04-notifiche", 1.02 + 0.04 * t / d, 0.5, 0.5, dx, dy)
    img = freddo(img, t, 0.85, 0.06)
    alone(img, 600, 920, 170, (160, 210, 255), 0.2 + 0.15 * max(0, math.sin(t * 8)))   # luce del telefono che pulsa
    n = 127 if t > 0.9 else conta(t, 0.15, 0.75, 127, eio)
    digitale(img, t, 0.15, f"{n}", W / 2, 320, 140)
    trailer(img, t, 0.3, "MESSAGGI NON LETTI", W / 2, 450, 46, col=ACCIAIO)
    trailer(img, t, tp("Nessuna strada") - t0, "NESSUNA STRADA.", W / 2, 1330, 70)
    return chiuse(inizio_nero(img, t))

def s06(t, d):
    t0 = SC["s06"]
    img = kb("05-il-fondo", 1.0 + 0.02 * eio(t / d), 0.5, 0.5)
    img = satura(img, 0.6); velo(img, (10, 18, 32), 0.12); vignetta(img, (2, 4, 8), 170); grana(img, t, 16)
    scintille(img, t, (560, 500, 1000, 1000), n=18, seed=9, col=(200, 215, 235), dim=4)       # polvere nel controluce
    trailer(img, t, 0.25, "NON TI MANCA LA VOLONTÀ.", W / 2, 330, 58)
    trailer(img, t, tp("Ti manca un metodo") - t0, "TI MANCA UN METODO.", W / 2, 430, 66, col=CALDO)
    bande(img, pr(t, d * 0.35, d * 0.6), BANDA)                                   # le bande si aprono
    return img

def s07(t, d):
    t0 = SC["s07"]
    img = kb("06-la-scoperta", 1.0 + 0.06 * t / d, 0.5, 0.5)
    k = eo(pr(t, 0.0, 1.2)); img = satura(img, 0.65 + 0.5 * k)
    velo(img, (255, 160, 80), 0.09 * k); vignetta(img, (8, 6, 4), 120); grana(img, t, 16)
    alone(img, 540, 1000, 300, (255, 200, 140), 0.25 * k)                       # luce calda che sale sul viso
    lampo(img, (1 - pr(t, 0.05, 0.8)) * 0.45 if t > 0.05 else 0, (255, 230, 200))
    fuga(img, t, 1.0)
    trailer(img, t, 0.3, "IL CORSO DI PREPARAZIONE", W / 2, 1270, 50)
    trailer(img, t, 0.55, "CISL FP PADOVA ROVIGO", W / 2, 1350, 50, col=CALDO)
    a = eo(pr(t, 0.9, 0.4))
    if a > 0: logo(img, W / 2, 1480, 90, alpha=a)
    return img

def s08(t, d):
    t0 = SC["s08"]
    img = kb("07-moduli", 1.0 + 0.07 * t / d, 0.5 + 0.03 * t / d, 0.55)            # macro lenta sulle mani
    img = freddo(img, t, 0.95, 0.04); fuga(img, t); sfuma(img, False, 0.6, 150, (4, 6, 10))
    a, b = tp("Ventiquattro") - t0, tp("ognuno") - t0
    contatore(img, t, a, f"{conta(t, a, 1.1, 24, eio):02d}", "MODULI", 290, 1270, 120, sotto="DI VIDEOLEZIONI")
    contatore(img, t, b, f"{conta(t, b, 0.8, 24, eio):02d}", "DISPENSE", 790, 1270, 120, CALDO, sotto="UNA PER MODULO")
    return img

def s09(t, d):
    t0 = SC["s09"]
    img = kb("08-simulazioni", 1.0 + 0.06 * t / d, 0.5, 0.55)
    img = freddo(img, t, 0.95, 0.04); fuga(img, t, 0.5, (190, 210, 235)); sfuma(img, False, 0.6, 150, (4, 6, 10))
    og = tp("Ogni errore") - t0
    contatore(img, t, 0.05, f"{conta(t, 0.1, 1.4, 430, eio):03d}", "SIMULAZIONI DA 30 DOMANDE", W / 2, 1240, 140,
              sotto="RISPOSTE SPIEGATE", uscita=og - 0.25)
    trailer(img, t, og, "OGNI ERRORE", W / 2, 1300, 64)
    trailer(img, t, og + 0.4, "UN PASSO AVANTI.", W / 2, 1400, 64, col=CALDO)
    return img

def s10(t, d):
    t0 = SC["s10"]
    img = kb("09-alba-dopo-turno", 1.0 + 0.05 * t / d, 0.5, 0.5)
    img = freddo(img, t, 1.0, 0.02); fuga(img, t, 0.8, (255, 180, 110))
    alone(img, 880, 560, 240, (255, 200, 150), 0.2 + 0.06 * math.sin(t * 2))      # flare del sole
    trailer(img, t, 0.1, "QUANDO VUOI.", W / 2, 1280, 76)
    trailer(img, t, tp("Anche all'alba") - t0, "ANCHE DOPO IL TURNO.", W / 2, 1380, 58, col=CALDO)
    return img

def s11(t, d):
    t0 = SC["s11"]
    img = kb("10-insieme", 1.08, 0.4 + 0.2 * eio(t / d), 0.5)                     # carrellata lenta sui volti
    img = freddo(img, t, 1.0, 0.03); fuga(img, t)
    trailer(img, t, 0.1, "IN TANTISSIMI", W / 2, 320, 70)
    trailer(img, t, tp("hanno già") - t0, "HANNO GIÀ COMINCIATO", W / 2, 420, 58, col=CALDO)
    return img

def s12(t, d):
    t0 = SC["s12"]
    img = kb("11-il-corridoio", 1.0 + 0.10 * eio(t / d), 0.5, 0.5)                # camminata in avanti
    img = freddo(img, t, 1.0, 0.04)
    zero = tp("tu sarai") - t0
    if t >= zero:                                                                  # la luce esplode
        lampo(img, 0.6 * (1 - pr(t, zero, 0.6)), (255, 236, 210))
        alone(img, W / 2, 1300, 420, (255, 190, 120), 0.35 * pr(t, zero, 0.5))
    rest = max(0.0, zero - t); sec = int(math.ceil(rest - 1e-6))
    digitale(img, t, 0.05, f"00:{sec:02d}", W / 2, 300, 150, CALDO if sec == 0 else BIANCO)
    trailer(img, t, zero, "SARAI PRONTA.", W / 2, 1330, 96, col=CALDO, d_in=0.25)
    return img

def s13(t, d):
    t0 = SC["s13"]
    img = kb("12-pronta", 1.02, 0.5, 0.56)
    img = freddo(img, t, 0.95, 0.03); fuga(img, t, 0.6); sfuma(img, False, 0.6, 210, (4, 6, 10))
    trailer(img, t, 0.05, "GRATIS", 270, 1330, 78, col=CALDO, spaz0=2, spaz1=6, maxw=440)
    titolo(img, t, 0.2, "ISCRITTI", 270, 1410, 32, BIANCO, IB, spaz0=4, spaz1=7, glow=4)
    titolo(img, t, 0.3, "CISL FP PADOVA ROVIGO", 270, 1458, 28, ACCIAIO, XB, spaz0=1, spaz1=3, maxw=440)
    s = tp("Settanta") - t0
    digitale(img, t, s, "70", 765, 1330, 100, CALDO)
    trailer(img, t, s, "€", 905, 1332, 70, col=CALDO, spaz0=0, spaz1=0)
    titolo(img, t, s + 0.15, "NON ISCRITTI", 810, 1410, 32, BIANCO, IB, spaz0=4, spaz1=7, glow=4)
    titolo(img, t, s + 0.25, "+ DELEGA SPECIALE UNA TANTUM", 810, 1458, 28, ACCIAIO, XB, spaz0=1, spaz1=3, maxw=440)
    return img

def s14(t, d):
    t0 = SC["s14"]
    img = kb("12-pronta", 1.10 - 0.08 * eio(t / d), 0.5, 0.56)                    # chiusura all'indietro
    img = freddo(img, t, 0.95, 0.03); sfuma(img, False, 0.55, 220, (4, 6, 10))
    digitale(img, t, 0.1, "1:00", W / 2, 300, 120, uscita=tp("E il momento") - t0 - 0.2)
    titolo(img, t, 0.2, "CI VUOLE UN MINUTO", W / 2, 420, 40, ACCIAIO, IB, spaz0=5, spaz1=9, glow=4,
           uscita=tp("E il momento") - t0 - 0.2)
    m = tp("E il momento") - t0
    trailer(img, t, m, "IL MOMENTO GIUSTO", W / 2, 300, 62)
    trailer(img, t, m + 0.35, "È ADESSO.", W / 2, 400, 84, col=CALDO)
    a = eo(pr(t, 0.5, 0.6)); s = 1 + 0.035 * math.sin(t * 2 * math.pi * 1.0)     # QR con bagliore che pulsa
    if a > 0:
        alone(img, 290, 1310, 230, CALDO, 0.35 * a * (0.7 + 0.3 * math.sin(t * 6.28)))
        qr(img, 290, 1310, 250 * s, alpha=a, cornice=BIANCO, r=18)
    c = eo(pr(t, 0.8, 0.5))
    if c > 0:
        rett(img, (520, 1320, 1025, 1376), INK, r=8, alpha=0.85 * c, outline=CALDO, w=2)
        T(img, (772, 1348), "bit.ly/corso-infermieri-cislfp", F(XB, 29), BIANCO, alpha=c, ombra=False)
    f = eo(pr(t, tp("CISL FP Padova Rovigo. Poche") - t0 - 0.1, 0.4))
    if f > 0: logo(img, W / 2, 1500, 84, alpha=f)
    nero(img, pr(t, d - 0.7, 0.7))
    return img

# ---------------- tempi ----------------
def b(k): return P.blocco(k)[0] - 0.15
inizi = [("s01", 0), ("s02", tp("Il conto alla rovescia") - 0.15), ("s03", b(2)), ("s04", b(3)), ("s05", b(4)),
         ("s06", b(5)), ("s07", b(6)), ("s08", b(7)), ("s09", tp("Quattrocentotrenta") - 0.15), ("s10", b(8)),
         ("s11", b(9)), ("s12", b(10)), ("s13", b(11)), ("s14", b(12))]
M.SCENE[:] = scene_da_inizi(inizi)
SC = {s["nome"]: s["inizio"] for s in M.SCENE}
M.SENZA_TRANS.update({"s03", "s04", "s05", "s07"})
VELOC["01-orologio"] = 0.7
OFFSET[("01-orologio", "s02")] = SC["s02"] * 0.7
OFFSET[("12-pronta", "s14")] = SC["s14"] - SC["s13"]
M.DIDAS[:] = costruisci_didascalie([
    ("Settecentonovantadue", "792 posti. Azienda Zero."),
    ("Il conto alla rovescia", "Il conto alla rovescia è già partito."),
    ("E ogni notte", "E ogni notte, il tempo scorre più veloce."),
    ("Fotocopie", "Fotocopie fino alle due."),
    ("La mattina", "La mattina non ricordi niente."),
    ("Il caffè", "Il caffè dopo il notturno."),
    ("Gli occhi", "Gli occhi che si chiudono sul libro."),
    ("Cento messaggi", "Cento messaggi. Mille consigli."),
    ("Nessuna strada", "Nessuna strada."),
    ("Non ti manca", "Non ti manca la volontà. Ti manca un metodo."),
    ("Il corso", "Il corso di preparazione della CISL FP Padova Rovigo."),
    ("Ventiquattro", "24 moduli di videolezioni, ognuno con la sua dispensa."),
    ("Quattrocentotrenta", "430 simulazioni da 30 domande, con le risposte spiegate."),
    ("Ogni errore", "Ogni errore diventa un passo avanti."),
    ("Quando vuoi", "Quando vuoi. Anche all'alba, dopo il turno."),
    ("E non sei", "E non sei sola: in tantissimi hanno già cominciato."),
    ("Quando il conto", "Quando il conto arriverà a zero…"),
    ("tu sarai", "…tu sarai pronta."),
    ("Gratis", "Gratis per gli iscritti CISL FP Padova Rovigo."),
    ("Settanta", "70 euro per tutti gli altri, con la delega speciale:"),
    ("una volta sola", "una volta sola, senza rinnovi."),
    ("Ci vuole", "Ci vuole un minuto."),
    ("E il momento", "E il momento giusto è adesso."),
    ("CISL FP Padova Rovigo. Poche", "CISL FP Padova Rovigo."),
    ("Poche", "Poche promesse, molti fatti."),
])

if __name__ == "__main__":
    main({k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit() and len(k) == 3})
