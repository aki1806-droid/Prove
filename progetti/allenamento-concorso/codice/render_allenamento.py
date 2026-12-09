#!/usr/bin/env python3
"""
«L'allenamento» — CISL FP Padova Rovigo. Video verticale 1080x1920, 30 fps.
Film sportivo fotorealistico: Davide (clip HeyGen delle immagini del kit), titoli Inter Black inclinati con ombra netta,
contatori da tabellone, grana di pellicola, fughe di luce, barre di velocità nei tagli del montaggio.

Uso (dalla cartella progetti/allenamento-concorso):
    python3 codice/render_allenamento.py --tempi | --anteprima | --parte 1/4 --uscita lavoro/p1.mp4
Motore comune: strumenti-kit/motore_kit.py + cinema_kit.py. Voce «Luca» (HeyGen, chiave API) a 1,15x,
0,5 s di respiro prima del corso (la svolta).
"""
import math, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
from motore_kit import *
import motore_kit as M
from cinema_kit import titolo, grana, luce, barre, nero, tremolio
from PIL import Image, ImageDraw

P = Progetto(BASE, atempo=1.15, ritardo=0.4, pause={6: 0.5}, coda=1.6)
usa(P)
tp = P.tp

ARANCIO, TEAL, INK = (255, 122, 26), (24, 169, 153), (12, 12, 14)
XB, IB = "Inter-ExtraBold.otf", "Inter-Black.otf"
M.STILE_DID.update({"fondo": (0, 0, 0), "alfa": 150})
M.TRANS.update({"tipo": "dissolvenza", "dur": 0.2})
NERO4 = 4 / FPS          # taglio a nero di 4 fotogrammi fra i momenti difficili

def sport(img, t, t0, testo, cx, cy, size=92, col=BIANCO, **kw):
    """Titolo sportivo: maiuscolo, inclinato, ombra netta, spaziatura che si allarga piano."""
    titolo(img, t, t0, testo, cx, cy, size, col, IB, spaz0=0, spaz1=6, incl=0.16, ombra=max(5, size // 12), **kw)

def tabellone(img, t, t0, numero, etichetta, cx, cy, col=ARANCIO, size=150, larg=None, uscita=None, sotto=None):
    """Contatore da tabellone: pannello nero, filo colorato in alto, numero grande, etichetta bianca."""
    if t < t0: return
    a = eo(pr(t, t0, 0.3)) * (1 - pr(t, uscita, 0.25) if uscita is not None else 1)
    if a <= 0.01: return
    fN, fE = F(IB, size), F(XB, 40); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    righe = [etichetta] + ([sotto] if sotto else [])
    w = larg or int(max(d0.textlength(numero, font=fN), max(d0.textlength(r, font=fE) for r in righe)) + 80)
    h = int(size * 1.05 + 52 * len(righe) + 40)
    x0, y0 = cx - w / 2, cy - h / 2
    rett(img, (x0, y0, x0 + w, y0 + h), INK, r=14, alpha=0.86 * a)
    rett(img, (x0, y0, x0 + w, y0 + 10), col, r=4, alpha=a)
    T(img, (cx, y0 + 18 + size * 0.55), numero, fN, col, alpha=a, ombra=False)
    for i, r in enumerate(righe):
        T(img, (cx, y0 + size * 1.05 + 40 + i * 52), r, fE, BIANCO if i == 0 else (205, 205, 205), alpha=a, ombra=False)

def cine(img, t, sat=1.05, vig=120):
    img = satura(img, sat); vignetta(img, (6, 8, 12), vig); grana(img, t); return img

def inizio_nero(img, t):
    if t < NERO4: nero(img, 1.0)
    return img

def taglio(img, t, col=ARANCIO):
    """Passaggio del montaggio: barre di velocità e una fuga di luce."""
    barre(img, t, 0.0, 0.3, col)
    luce(img, 0.7 * (1 - pr(t, 0, 0.55)), -0.2 + 1.5 * pr(t, 0, 0.55))

# ======================= SCENE =======================
def s01(t, d):
    dx, dy = tremolio(t, 2.5)
    img = kb("01-corsa-all-alba", 1.0 + 0.05 * t / d, 0.5 - 0.02 * t / d, 0.5, dx, dy)
    img = cine(img, t, 1.08)
    alone(img, 120, 1180, 300, (255, 186, 110), 0.22 + 0.08 * math.sin(t * 2.3))   # flare del sole basso
    nero(img, 1 - pr(t, 0.0, 0.6))
    sport(img, t, 0.5, "L'ALLENAMENTO", W / 2, 330, 118)
    s = tp("Settecentonovantadue") - 0.1
    tabellone(img, t, s, f"{conta(t, s, 1.2, 792, eio)}", "POSTI · AZIENDA ZERO", W / 2, 1300)
    return img

def s02(t, d):
    t0 = SC["s02"]
    img = kb("01-corsa-all-alba", 1.05 + 0.04 * t / d, 0.48, 0.5)
    img = cine(img, t, 1.0)
    sport(img, t, 0.05, "NON È UNA GARA DI FORTUNA.", W / 2, 1260, 66, uscita=tp("Davide") - t0 - 0.3)
    sport(img, t, tp("È una gara") - t0, "È UNA GARA DI PREPARAZIONE.", W / 2, 1360, 66, ARANCIO, uscita=tp("Davide") - t0 - 0.3)
    # sottopancia del protagonista
    s = tp("Davide") - t0
    if t >= s:
        a = eo(pr(t, s, 0.35)); x = 70 - 40 * (1 - a)
        rett(img, (x, 1255, x + 12, 1325), ARANCIO, alpha=a)
        T(img, (x + 34, 1290), "DAVIDE", F(IB, 64), BIANCO, alpha=a, anc="lm")
    return img

def s03(t, d):
    t0 = SC["s03"]
    dx, dy = tremolio(t, 3)
    j = 9 * math.sin(t * 38) * (1 - pr(t, 0.1, 0.35))             # scatto dei fogli che crollano
    img = kb("02-armadietto", 1.02 + 0.05 * t / d, 0.5, 0.5, dx + j, dy + j * 0.5)
    img = cine(img, t, 0.9)
    fogli(img, t, 0, n=10, seed=3, col=(245, 245, 240))
    sport(img, t, tp("Fiato corto") - t0, "FIATO CORTO.", W / 2, 1330, 88, ARANCIO)
    return inizio_nero(img, t)

def s04(t, d):
    t0 = SC["s04"]
    img = kb("03-panchina-notturno", 1.0 + 0.05 * t / d, 0.5, 0.55)
    img = cine(img, t, 0.85)
    sf = 0.10 * (math.sin(t * 37) > 0.55) + 0.06 * (math.sin(t * 13 + 1) > 0.8)  # neon che sfarfalla
    velo(img, (0, 10, 16), sf)
    sport(img, t, tp("Gambe pesanti") - t0, "GAMBE PESANTI.", W / 2, 1360, 88, ARANCIO)
    return inizio_nero(img, t)

def s05(t, d):
    t0 = SC["s05"]
    dx, dy = tremolio(t, 4)
    img = kb("04-troppe-voci", 1.02 + 0.04 * t / d, 0.5, 0.5, dx, dy)
    img = cine(img, t, 0.9)
    alone(img, 640, 900, 160, (170, 220, 255), 0.18 + 0.1 * math.sin(t * 9))   # luce del telefono
    sport(img, t, tp("Nessuna direzione") - t0, "NESSUNA DIREZIONE.", W / 2, 330, 80, ARANCIO)
    return inizio_nero(img, t)

def s06(t, d):
    t0 = SC["s06"]
    img = kb("05-sulle-scale", 1.0 + 0.02 * eio(t / d), 0.5, 0.5)
    img = satura(img, 0.55); velo(img, (8, 14, 26), 0.15); vignetta(img, (4, 6, 10), 170); grana(img, t)
    sport(img, t, 0.2, "IL TALENTO C'ERA.", W / 2, 1290, 74)
    sport(img, t, tp("Mancava") - t0, "MANCAVA L'ALLENATORE.", W / 2, 1400, 74, ARANCIO)
    return img

def s07(t, d):
    t0 = SC["s07"]
    img = kb("06-la-decisione", 1.0 + 0.06 * t / d, 0.5, 0.5)
    k = eo(pr(t, 0.0, 1.0)); img = satura(img, 0.6 + 0.6 * k)
    velo(img, (255, 170, 80), 0.10 * k); vignetta(img, (8, 6, 4), 110); grana(img, t)
    alone(img, 520, 880, 260, (255, 214, 150), 0.25 * k)                         # luce del tablet sul viso
    lampo(img, (1 - pr(t, 0.05, 0.7)) * 0.55 if t > 0.05 else 0, (255, 236, 205))
    luce(img, 0.8 * (1 - pr(t, 0, 0.9)), -0.2 + 1.5 * pr(t, 0, 0.9))
    sport(img, t, 0.25, "IL CORSO DI PREPARAZIONE", W / 2, 1230, 64)
    sport(img, t, 0.55, "CISL FP PADOVA ROVIGO", W / 2, 1320, 64, ARANCIO)
    a = eo(pr(t, 0.9, 0.4))
    if a > 0: logo(img, W / 2, 1470, 92, alpha=a)
    return img

def s08(t, d):
    t0 = SC["s08"]
    img = kb("07-programma", 1.0 + 0.06 * t / d, 0.48 + 0.04 * t / d, 0.5)
    img = cine(img, t, 1.1); taglio(img, t)
    a, b = tp("Ventiquattro") - t0, tp("ognuno") - t0
    tabellone(img, t, a, f"{conta(t, a, 1.1, 24, eio)}", "MODULI", 290, 1290, sotto="di videolezioni", larg=440)
    tabellone(img, t, b, f"{conta(t, b, 0.8, 24, eio)}", "DISPENSE", 790, 1290, TEAL, sotto="una per modulo", larg=440)
    return img

def s09(t, d):
    t0 = SC["s09"]
    img = kb("08-simulazioni", 1.0 + 0.06 * t / d, 0.5, 0.5)
    img = cine(img, t, 1.1); taglio(img, t, TEAL)
    sb = tp("Sbagli") - t0
    tabellone(img, t, 0.05, f"{conta(t, 0.1, 1.4, 430, eio)}", "SIMULAZIONI DA 30 DOMANDE", W / 2, 1250,
              sotto="con le risposte spiegate", uscita=sb - 0.25)
    # cronometro da gara in alto a destra
    if 0.3 < t < sb:
        a = eo(pr(t, 0.3, 0.3)) * (1 - pr(t, sb - 0.25, 0.25)); s = t - 0.3
        rett(img, (760, 250, 1010, 330), INK, r=10, alpha=0.8 * a)
        T(img, (885, 291), f"{int(s // 60):02d}:{int(s % 60):02d}.{int(s * 100) % 100:02d}", F(IB, 46), TEAL, alpha=a, ombra=False)
    sport(img, t, sb, "SBAGLI IN ALLENAMENTO,", W / 2, 1270, 66)
    sport(img, t, tp("non in gara") - t0, "NON IN GARA.", W / 2, 1380, 96, ARANCIO)
    return img

def s10(t, d):
    t0 = SC["s10"]
    dx, dy = tremolio(t, 3, 9, 7)                                                # camera a mano sulle scale
    img = kb("09-scale-all-alba", 1.03 + 0.05 * t / d, 0.5, 0.5, dx, dy)
    img = cine(img, t, 1.08); taglio(img, t)
    alone(img, 200, 1350, 260, (255, 200, 130), 0.2 + 0.25 * pr(t, d - 1.2, 1.0))   # la porta che si apre sulla luce
    sport(img, t, 0.1, "QUANDO VUOI.", W / 2, 1270, 96)
    sport(img, t, tp("Anche all'alba") - t0, "ANCHE ALL'ALBA, DOPO IL TURNO.", W / 2, 1390, 54, ARANCIO)
    return img

def s11(t, d):
    t0 = SC["s11"]
    img = kb("10-la-squadra", 1.08, 0.38 + 0.24 * eio(t / d), 0.5)               # carrellata laterale
    img = cine(img, t, 1.1); taglio(img, t, TEAL)
    sport(img, t, 0.1, "IN SQUADRA SI CORRE MEGLIO", W / 2, 300, 62)
    sport(img, t, tp("siete già") - t0, "SIETE GIÀ IN TANTISSIMI", W / 2, 400, 62, ARANCIO)
    return img

def s12(t, d):
    t0 = SC["s12"]
    img = kb("11-entra-in-campo", 1.0 + 0.07 * eio(t / d), 0.5, 0.55)
    img = cine(img, t, 1.12); taglio(img, t)
    alone(img, 540, 1500, 340, (255, 190, 110), 0.25 + 0.1 * math.sin(t * 3))   # flare dal basso
    pr_ = tp("Pronto") - t0
    sport(img, t, 0.1, "IL GIORNO DELLA PROVA:", W / 2, 1250, 62, uscita=pr_ - 0.45)
    sport(img, t, tp("entra in campo") - t0, "ENTRA IN CAMPO.", W / 2, 1350, 84, ARANCIO, uscita=pr_ - 0.45)
    if t >= pr_: lampo(img, 0.3 * (1 - pr(t, pr_, 0.35)), (255, 240, 220))
    sport(img, t, pr_, "PRONTO.", W / 2, 1330, 170, ARANCIO, d_in=0.15)
    return img

def s13(t, d):
    t0 = SC["s13"]
    img = kb("12-pronto", 1.02, 0.5, 0.5)
    img = cine(img, t, 1.08); taglio(img, t, TEAL)
    tabellone(img, t, 0.05, "GRATIS", "per gli iscritti", 290, 1270, TEAL, size=104, sotto="CISL FP Padova Rovigo", larg=470)
    tabellone(img, t, tp("Settanta") - t0, "70 €", "per i non iscritti", 790, 1270, size=104, sotto="+ delega speciale*", larg=470)
    s = tp("una volta sola") - t0
    if t >= s:
        a = eo(pr(t, s, 0.3)); rett(img, (190, 1460, 890, 1520), ARANCIO, r=8, alpha=a)
        T(img, (W / 2, 1490), "*una volta sola, senza rinnovi", F(XB, 36), INK, alpha=a, ombra=False)
    return img

def s14(t, d):
    t0 = SC["s14"]
    img = kb("12-pronto", 1.12 - 0.10 * eio(t / d), 0.5, 0.46)                   # chiusura all'indietro
    img = cine(img, t, 1.08); taglio(img, t)
    ina = tp("Inizia adesso") - t0
    tabellone(img, t, 0.1, "1:00", "IL PRIMO ALLENAMENTO", W / 2, 1270, size=140, uscita=ina - 0.2)
    if t >= ina:
        a = eback(pr(t, ina, 0.5)); s = 1 + 0.04 * math.sin(t * 2 * math.pi * 1.0)       # QR che pulsa a tempo
        qr(img, 280, 1260, 270 * cl(a) * s, alpha=cl(a), cornice=BIANCO, r=18)
    sport(img, t, ina, "INIZIA", 760, 1170, 104, ARANCIO)
    sport(img, t, ina + 0.15, "ADESSO.", 760, 1280, 104)
    c = eo(pr(t, ina + 0.3, 0.4))
    if c > 0:
        rett(img, (500, 1365, 1030, 1425), INK, r=8, alpha=0.85 * c)
        T(img, (765, 1395), "bit.ly/corso-infermieri-cislfp", F(XB, 31), BIANCO, alpha=c, ombra=False)
    f = eo(pr(t, tp("CISL FP Padova Rovigo. Poche") - t0 - 0.1, 0.4))
    if f > 0: logo(img, W / 2, 1500, 84, alpha=f)
    nero(img, pr(t, d - 0.6, 0.6))
    return img

# ---------------- tempi ----------------
def b(k): return P.blocco(k)[0] - 0.15
inizi = [("s01", 0), ("s02", tp("Non è una gara") - 0.15), ("s03", b(2)), ("s04", b(3)), ("s05", b(4)), ("s06", b(5)),
         ("s07", b(6)), ("s08", b(7)), ("s09", tp("Quattrocentotrenta") - 0.15), ("s10", b(8)), ("s11", b(9)),
         ("s12", b(10)), ("s13", b(11)), ("s14", b(12))]
M.SCENE[:] = scene_da_inizi(inizi)
SC = {s["nome"]: s["inizio"] for s in M.SCENE}
M.SENZA_TRANS.update({"s03", "s04", "s05", "s07"})
VELOC["01-corsa-all-alba"] = 0.8
OFFSET[("01-corsa-all-alba", "s02")] = SC["s02"] * 0.8
OFFSET[("12-pronto", "s14")] = SC["s14"] - SC["s13"]
M.DIDAS[:] = costruisci_didascalie([
    ("Settecentonovantadue", "792 posti. Azienda Zero."),
    ("Non è una gara", "Non è una gara di fortuna."),
    ("È una gara", "È una gara di preparazione."),
    ("Davide", "Davide lo sa. Ma all'inizio si allena male."),
    ("Le fotocopie", "Le fotocopie: tante, disordinate. Fiato corto."),
    ("Il notturno", "Il notturno, il caffè, il libro aperto. Gambe pesanti."),
    ("I vocali", "I vocali, i gruppi, le voci di tutti. Nessuna direzione."),
    ("Il talento", "Il talento c'era. Mancava l'allenatore."),
    ("Il corso", "Il corso di preparazione della CISL FP Padova Rovigo."),
    ("Ventiquattro", "24 moduli di videolezioni, ognuno con la sua dispensa."),
    ("Quattrocentotrenta", "430 simulazioni da 30 domande, con le risposte spiegate."),
    ("Sbagli", "Sbagli in allenamento, non in gara."),
    ("Ti alleni", "Ti alleni quando vuoi. Anche all'alba, dopo il turno."),
    ("E in squadra", "E in squadra si corre meglio: siete già in tantissimi."),
    ("Il giorno", "Il giorno della prova, entra in campo."),
    ("Pronto", "Pronto."),
    ("Gratis", "Gratis per gli iscritti CISL FP Padova Rovigo."),
    ("Settanta", "70 euro per tutti gli altri, con la delega speciale:"),
    ("una volta sola", "una volta sola, senza rinnovi."),
    ("Il primo", "Il primo allenamento dura un minuto."),
    ("Inizia adesso", "Inizia adesso."),
    ("CISL FP Padova Rovigo. Poche", "CISL FP Padova Rovigo."),
    ("Poche", "Poche promesse, molti fatti."),
])

if __name__ == "__main__":
    main({k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit() and len(k) == 3})
