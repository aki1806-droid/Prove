#!/usr/bin/env python3
"""
«Per chi lo fai» — CISL FP Padova Rovigo. Video verticale 1080x1920, 30 fps.
Dramma intimo su pellicola 35 mm: Marta (clip HeyGen delle immagini del kit), titoli piccoli in Lora Italic bianco caldo,
solo dissolvenze, grana costante, fughe di luce, accento caldo #E9A15A per prezzi e QR.

Uso (dalla cartella progetti/per-chi-lo-fai):
    python3 codice/render_perchi.py --tempi | --anteprima | --parte 1/4 --uscita lavoro/p1.mp4
Motore comune: strumenti-kit/motore_kit.py + cinema_kit.py. Voce «Luca» (HeyGen, chiave API) a 1,15x,
0,5 s di respiro prima del corso. Il kit chiede le cifre in «Inter sottile», che non c'è: si usa Lora Regular.
"""
import math, os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
from motore_kit import *
import motore_kit as M
from cinema_kit import titolo, grana, luce, nero, tremolio
from PIL import Image, ImageDraw

P = Progetto(BASE, atempo=1.15, ritardo=0.4, pause={6: 0.5}, coda=1.6)
usa(P)
tp = P.tp

CALDO, ACCENTO, INK = (255, 246, 233), (233, 161, 90), (14, 11, 9)
LI, LR, XB = "Lora-Italic.ttf", "Lora-Regular.ttf", "Inter-ExtraBold.otf"
M.STILE_DID.update({"fondo": (8, 6, 4), "alfa": 140})
M.TRANS.update({"tipo": "dissolvenza", "dur": 0.45})
NERO4 = 4 / FPS

def scritta(img, t, t0, testo, cx, cy, size=66, col=CALDO, **kw):
    """Titolo da film d'autore: Lora Italic, piccolo, dissolvenza lenta e spaziatura che si allarga."""
    kw = {"spaz0": 0, "spaz1": 4, "dur_spaz": 3.0, "glow": 6, "d_in": 0.6, **kw}
    titolo(img, t, t0, testo, cx, cy, size, col, LI, **kw)

def cifra(img, t, t0, numero, etichetta, cx, cy, size=150, col=CALDO, sotto=None, uscita=None, size_sotto=40):
    """Contatore sobrio: cifra in Lora, filo sottile, etichetta in maiuscoletto distanziato."""
    if t < t0: return
    a = eo(pr(t, t0, 0.5)) * (1 - pr(t, uscita, 0.35) if uscita is not None else 1)
    if a <= 0.01: return
    T(img, (cx, cy), numero, F(LR, size), col, alpha=a, glow=8)
    rett(img, (cx - 90, cy + size * 0.62, cx + 90, cy + size * 0.62 + 3), ACCENTO, alpha=a)
    titolo(img, t, t0 + 0.1, etichetta, cx, cy + size * 0.62 + 50, 34, CALDO, XB, spaz0=3, spaz1=6, d_in=0.5, alpha=a)
    if sotto: titolo(img, t, t0 + 0.25, sotto, cx, cy + size * 0.62 + 104, size_sotto, CALDO, LI, spaz0=0, spaz1=2, d_in=0.5, alpha=a)

def pellicola(img, t, sat=0.95, caldo=0.06):
    img = satura(img, sat); velo(img, (255, 170, 90), caldo); vignetta(img, (12, 8, 4), 130); grana(img, t, 18); return img

def inizio_nero(img, t):
    if t < NERO4: nero(img, 1.0)
    return img

def fuga(img, t, dur=1.0, col=(255, 150, 70)):
    luce(img, 0.6 * (1 - pr(t, 0, dur)), -0.25 + 1.5 * pr(t, 0, dur), col)

# ======================= SCENE =======================
def s01(t, d):
    img = kb("01-alba-in-cucina", 1.0 + 0.03 * t / d, 0.5, 0.5)
    img = pellicola(img, t)
    alone(img, 140, 330, 260, (255, 214, 150), 0.15 + 0.2 * pr(t, 0, d))          # luce dell'alba che cresce
    nero(img, 1 - pr(t, 0.0, 1.0))
    scritta(img, t, 0.6, "Per chi lo fai?", W / 2, 330, 92, uscita=tp("Settecentonovantadue") - 0.4)
    s = tp("Settecentonovantadue") - 0.1
    cifra(img, t, s, f"{conta(t, s, 1.4, 792, eio)}", "POSTI · AZIENDA ZERO", W / 2, 300, 140)
    scritta(img, t, tp("per chi lo fai") - 0.05, "Per chi lo fai?", W / 2, 1420, 78)
    return img

def s02(t, d):
    t0 = SC["s02"]
    img = kb("01-alba-in-cucina", 1.03 + 0.02 * t / d, 0.5, 0.5)
    img = pellicola(img, t)
    # il fuoco passa dalla figlia a Marta: sfocatura che si sposta dal basso all'alto
    from PIL import ImageFilter
    k = eio(pr(t, 0.3, 1.2)); sf = img.filter(ImageFilter.GaussianBlur(5))
    m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m)
    dm.rectangle((0, 0, W, int(H * 0.45)), fill=int(255 * (1 - k))); dm.rectangle((0, int(H * 0.5), W, H), fill=int(255 * k))
    img.paste(sf, (0, 0), m.filter(ImageFilter.GaussianBlur(60)))
    return img

def s03(t, d):
    img = kb("02-pullman-di-notte", 1.0 + 0.05 * t / d, 0.5, 0.5)
    img = pellicola(img, t, 0.9, 0.03)
    for i in range(3):                                                         # luci della città che scorrono sul vetro
        x = (W + 300) * (1 - ((t * 0.35 + i * 0.37) % 1.0)) - 150
        alone(img, x, 520 + 180 * i, 90, [(255, 190, 120), (170, 200, 255), (255, 150, 90)][i], 0.35)
    return inizio_nero(img, t)

def s04(t, d):
    img = kb("03-turno-di-notte", 1.0 + 0.05 * t / d, 0.5, 0.5)
    img = pellicola(img, t, 0.85, 0.02)
    alone(img, 330 + 80 * math.sin(t * 0.8), 1450, 150, (255, 240, 200), 0.25)   # torcia che si muove piano
    titolo(img, t, 0.5, "03:00", W / 2, 320, 120, CALDO, LR, spaz0=4, spaz1=14, dur_spaz=3, glow=8, d_in=0.6)
    return inizio_nero(img, t)

def s05(t, d):
    dx, dy = tremolio(t, 3)
    j = 5 * math.sin(t * 29) * (math.sin(t * 3.1) > 0.4)                     # piccoli scatti sui dettagli
    img = kb("04-casa-caos", 1.02 + 0.05 * t / d, 0.5, 0.5, dx + j, dy)
    img = pellicola(img, t, 0.9, 0.04)
    alone(img, 760, 1320, 70, (190, 220, 255), 0.3 * (math.sin(t * 6) > 0))       # notifiche sul telefono
    return inizio_nero(img, t)

def s06(t, d):
    t0 = SC["s06"]
    img = kb("05-in-macchina", 1.0 + 0.02 * eio(t / d), 0.5, 0.5)
    img = satura(img, 0.6); velo(img, (10, 16, 28), 0.15); vignetta(img, (4, 6, 10), 170); grana(img, t, 18)
    pioggia(img, t, n=70, seed=4, col=(200, 215, 235), alfa=70, ang=0.05, vel=500, lung=30)
    scritta(img, t, 0.3, "Una sera ha pensato", W / 2, 330, 70)
    scritta(img, t, 0.6, "di lasciar perdere.", W / 2, 420, 70)
    return img

def s07(t, d):
    t0 = SC["s07"]
    img = kb("06-la-figlia", 1.0 + 0.06 * t / d, 0.5, 0.5)
    k = eo(pr(t, 0.0, 1.4)); img = satura(img, 0.7 + 0.45 * k)
    velo(img, (255, 180, 100), 0.10 * k); vignetta(img, (12, 8, 4), 120); grana(img, t, 18)
    alone(img, 760, 1050, 260, (255, 220, 170), 0.22 * k)                      # luce del portatile sui volti
    lampo(img, (1 - pr(t, 0.05, 1.0)) * 0.4 if t > 0.05 else 0, (255, 236, 210))
    fuga(img, t, 1.4)
    scritta(img, t, tp("Doveva fare meglio") - t0, "Doveva fare meglio.", W / 2, 330, 80, uscita=tp("Il corso") - t0 - 0.3)
    c = tp("Il corso") - t0
    scritta(img, t, c, "Il corso di preparazione", W / 2, 1260, 66)
    scritta(img, t, c + 0.3, "CISL FP Padova Rovigo", W / 2, 1345, 66, ACCENTO)
    a = eo(pr(t, c + 0.7, 0.6))
    if a > 0: logo(img, W / 2, 1480, 90, alpha=a)
    return img

def s08(t, d):
    t0 = SC["s08"]
    img = kb("07-a-piccoli-passi", 1.0 + 0.07 * t / d, 0.5 + 0.03 * t / d, 0.56)  # macro sulle mani
    img = pellicola(img, t); fuga(img, t)
    sfuma(img, False, 0.55, 150, (10, 7, 4))
    a, b = tp("Ventiquattro") - t0, tp("ognuno") - t0
    cifra(img, t, a, f"{conta(t, a, 1.2, 24, eio)}", "MODULI", 290, 1250, 130, sotto="di videolezioni")
    cifra(img, t, b, f"{conta(t, b, 0.9, 24, eio)}", "DISPENSE", 790, 1250, 130, ACCENTO, sotto="una per modulo")
    return img

def s09(t, d):
    t0 = SC["s09"]
    img = kb("08-in-pausa", 1.0 + 0.06 * t / d, 0.5, 0.52)
    img = pellicola(img, t); fuga(img, t)
    sfuma(img, False, 0.52, 200, (10, 7, 4))
    m = tp("Mezz'ora") - t0
    cifra(img, t, 0.05, f"{conta(t, 0.1, 1.5, 430, eio)}", "SIMULAZIONI DA 30 DOMANDE", W / 2, 1230, 140,
          sotto="con le risposte spiegate", uscita=m - 0.3)
    scritta(img, t, m, "Mezz'ora alla volta,", W / 2, 1320, 70)
    scritta(img, t, m + 0.5, "quando poteva.", W / 2, 1410, 70, ACCENTO)
    return img

def s10(t, d):
    img = kb("09-balcone-di-notte", 1.0 + 0.05 * t / d, 0.5, 0.5)
    img = pellicola(img, t, 0.95, 0.03); fuga(img, t, 0.9, (255, 170, 90))
    stelle(img, t, (0, 470, W, 860), n=26, seed=5, col=(255, 220, 170))      # luci della città che respirano
    scritta(img, t, 0.15, "Anche di notte,", W / 2, 300, 76)
    scritta(img, t, 0.55, "dopo il turno.", W / 2, 390, 76, ACCENTO)
    return img

def s11(t, d):
    img = kb("10-colleghe", 1.08, 0.4 + 0.2 * eio(t / d), 0.5)                 # carrellata sui sorrisi
    img = pellicola(img, t); fuga(img, t)
    scritta(img, t, 0.15, "In tantissimi", W / 2, 300, 76)
    scritta(img, t, 0.5, "si stanno preparando", W / 2, 390, 76, ACCENTO)
    return img

def s12(t, d):
    t0 = SC["s12"]
    img = kb("11-la-mattina-della-prova", 1.0 + 0.06 * eio(t / d), 0.5, 0.56)
    img = pellicola(img, t, 1.0, 0.07); fuga(img, t, 1.0, (255, 200, 120))
    sfuma(img, False, 0.55, 210, (10, 7, 4))
    p = tp("Pronta") - t0
    scritta(img, t, 0.15, "La mattina della prova:", W / 2, 1460, 60, uscita=p - 0.3)
    scritta(img, t, p, "pronta.", W / 2, 1460, 110, ACCENTO, spaz1=12, glow=10)
    return img

def s13(t, d):
    t0 = SC["s13"]
    img = kb("12-per-chi-lo-fai", 1.02, 0.5, 0.56)
    img = pellicola(img, t); sfuma(img, False, 0.6, 200, (10, 7, 4))
    cifra(img, t, 0.05, "Gratis", "ISCRITTI", 265, 1385, 100, sotto="CISL FP Padova Rovigo", size_sotto=33)
    cifra(img, t, tp("Settanta") - t0, "70 €", "NON ISCRITTI", 815, 1385, 100, ACCENTO, sotto="+ delega speciale una tantum", size_sotto=33)
    return img

def s14(t, d):
    t0 = SC["s14"]
    img = kb("12-per-chi-lo-fai", 1.10 - 0.08 * eio(t / d), 0.5, 0.56)          # chiusura all'indietro
    img = pellicola(img, t); sfuma(img, False, 0.55, 210, (10, 7, 4))
    scritta(img, t, 0.2, "E tu, per chi lo fai?", W / 2, 300, 92)
    io = tp("Inizia oggi") - t0
    a = eo(pr(t, io, 0.8)); s = 1 + 0.03 * math.sin(t * 2 * math.pi * 0.9)        # QR che pulsa piano
    if a > 0: qr(img, 290, 1330, 250 * s, alpha=a, cornice=CALDO, bordo=ACCENTO, r=22)
    scritta(img, t, io, "Inizia oggi:", 760, 1250, 66)
    scritta(img, t, io + 0.4, "ci vuole un minuto.", 760, 1330, 54, ACCENTO)
    c = eo(pr(t, io + 0.6, 0.6))
    if c > 0:
        rett(img, (520, 1395, 1010, 1450), INK, r=10, alpha=0.8 * c, outline=ACCENTO, w=2)
        T(img, (765, 1422), "bit.ly/corso-infermieri-cislfp", F(XB, 28), CALDO, alpha=c, ombra=False)
    f = eo(pr(t, tp("CISL FP Padova Rovigo. Poche") - t0 - 0.1, 0.6))
    if f > 0: logo(img, W / 2, 1520, 80, alpha=f)
    nero(img, pr(t, d - 0.9, 0.9))
    return img

# ---------------- tempi ----------------
def b(k): return P.blocco(k)[0] - 0.15
inizi = [("s01", 0), ("s02", b(1)), ("s03", b(2)), ("s04", b(3)), ("s05", b(4)), ("s06", tp("Una sera") - 0.2),
         ("s07", b(5)), ("s08", b(7)), ("s09", tp("Quattrocentotrenta") - 0.15), ("s10", b(8)), ("s11", b(9)),
         ("s12", b(10)), ("s13", b(11)), ("s14", b(12))]
M.SCENE[:] = scene_da_inizi(inizi)
SC = {s["nome"]: s["inizio"] for s in M.SCENE}
M.SENZA_TRANS.update({"s03", "s04", "s05"})
VELOC["01-alba-in-cucina"] = 0.55
OFFSET[("01-alba-in-cucina", "s02")] = SC["s02"] * 0.55
OFFSET[("12-per-chi-lo-fai", "s14")] = SC["s14"] - SC["s13"]
M.DIDAS[:] = costruisci_didascalie([
    ("Settecentonovantadue", "792 posti da infermiere con Azienda Zero."),
    ("E una domanda", "E una domanda sola: per chi lo fai?"),
    ("Marta", "Marta lo sa. Lo fa per sé. E per chi l'aspetta a casa."),
    ("Ma studiare", "Ma studiare tra un turno e l'altro…"),
    ("sono fotocopie", "…sono fotocopie lette sul pullman di notte."),
    ("Sono notti", "Sono notti in reparto, e mattine senza forze."),
    ("Sono chat", "Sono chat piene di consigli, e un tempo che non basta mai."),
    ("Una sera", "Una sera ha pensato di lasciar perdere."),
    ("Poi ha capito", "Poi ha capito che non doveva fare di più. Doveva fare meglio."),
    ("Il corso", "Il corso di preparazione della CISL FP Padova Rovigo."),
    ("Ventiquattro", "24 moduli di videolezioni, ognuno con la sua dispensa."),
    ("Quattrocentotrenta", "430 simulazioni da 30 domande, con le risposte spiegate."),
    ("Mezz'ora", "Mezz'ora alla volta, quando poteva."),
    ("Anche di notte", "Anche di notte, dopo il turno."),
    ("E non era", "E non era sola: in tantissimi si stavano preparando con lei."),
    ("La mattina", "La mattina della prova è uscita di casa tranquilla."),
    ("Pronta", "Pronta."),
    ("Gratis", "Gratis per gli iscritti CISL FP Padova Rovigo."),
    ("Settanta", "70 euro per tutti gli altri, con la delega speciale:"),
    ("una volta sola", "una volta sola, senza rinnovi."),
    ("E tu", "E tu, per chi lo fai?"),
    ("Inizia oggi", "Inizia oggi: ci vuole un minuto."),
    ("CISL FP Padova Rovigo. Poche", "CISL FP Padova Rovigo."),
    ("Poche", "Poche promesse, molti fatti."),
])

if __name__ == "__main__":
    main({k: v for k, v in globals().items() if k[0] == "s" and k[1:3].isdigit() and len(k) == 3})
