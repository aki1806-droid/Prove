#!/usr/bin/env python3
"""Volantini 4:5 (1080x1350) per i post + una storia 9:16. Riusa la grafica di render_ps."""
import sys
from PIL import Image, ImageDraw
import render_ps as R
from render_ps import TX, BLK, XB, ROSSO, VERDE, ORO, BIANCO, NAVY, BLU, GRIGIO

def base(nome, w=1080, h=1350, scuro=0.62, cy=0.5):
    im = R.BG[nome]; s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s) + 1, int(im.height * s) + 1), Image.LANCZOS)
    y0 = int((im.height - h) * cy); x0 = (im.width - w) // 2
    im = im.crop((x0, y0, x0 + w, y0 + h)).point(lambda v: int(v * (1 - scuro)))
    return im.convert("RGBA")

OFF = 0   # spostamento verso il basso dei contenuti, per lasciare spazio al logo in alto a sinistra
def metti(fr, L, cx, cy): fr.alpha_composite(L, (int(cx - L.width / 2), int(cy + OFF - L.height / 2)))
def riq(fr, box, col=NAVY, alpha=215, bordo=None, r=34):
    P = Image.new("RGBA", fr.size, (0, 0, 0, 0)); d = ImageDraw.Draw(P)
    box = (box[0], box[1] + OFF, box[2], box[3] + OFF)
    d.rounded_rectangle(box, r, fill=col + (alpha,), outline=(bordo + (255,)) if bordo else None, width=4 if bordo else 0)
    fr.alpha_composite(P)

def piede(fr, y=None):
    """Logo sempre in alto a sinistra (Achille, 15/12/2026), come nel video."""
    R.logo_angolo(fr)

def timbro(fr, cx, cy, testo="RAGIONE ✓", size=120):
    R._timb.pop(testo, None); R.timbro(fr, 99, 0, testo, cx, cy + OFF, ORO, size)

def v1():
    fr = base("b4_monitor", scuro=0.7)
    R.ecg(fr, 1.3, 1030 + OFF, VERDE, 1.0, 60, 5)
    metti(fr, TX("INDENNITÀ DI PRONTO SOCCORSO", BLK, 56, ROSSO, glow=ROSSO, maxw=980), 540, 150)
    metti(fr, TX("L'Agenzia delle Entrate", XB, 56, BIANCO), 540, 270)
    metti(fr, TX("ci ha dato", XB, 56, BIANCO), 540, 340)
    timbro(fr, 540, 505, size=105)
    riq(fr, (60, 690, 1020, 950), bordo=ORO)
    metti(fr, TX("TASSAZIONE SEPARATA", BLK, 76, ORO, glow=ORO, maxw=820), 540, 760)
    metti(fr, TX("per l'indennità erogata ad aprile–maggio 2026", XB, 36, BIANCO, maxw=880), 540, 840)
    metti(fr, TX("(DGR 83/2026) · arretrati di anni precedenti", XB, 32, GRIGIO, maxw=880), 540, 895)
    metti(fr, TX("Il risultato di sinergia e competenza", XB, 40, BIANCO, maxw=980), 540, 1100)
    piede(fr, 1240)
    return fr

def v2():
    fr = base("b3_cedolino", scuro=0.72)
    metti(fr, TX("COSA CAMBIA IN BUSTA PAGA", BLK, 62, BIANCO, maxw=980), 540, 110)
    riq(fr, (60, 180, 1020, 430), bordo=ORO)
    metti(fr, TX("Non si somma al reddito di quest'anno:", XB, 40, BIANCO, maxw=900), 540, 245)
    metti(fr, TX("si tassa A PARTE, con un'aliquota", XB, 40, BIANCO, maxw=900), 540, 305)
    metti(fr, TX("calcolata sui due anni precedenti", XB, 40, ORO, maxw=900), 540, 365)
    metti(fr, TX("AZIENDE DEL VENETO · CEDOLINO DI DICEMBRE 2026", BLK, 40, VERDE, glow=VERDE, maxw=980), 540, 500)
    riq(fr, (40, 560, 1040, 1120), (250, 250, 245), 245)
    for k, (_, cod, desc) in enumerate(R.VOCI):
        y = 640 + k * 130
        metti(fr, TX(cod, BLK, 54, ROSSO, ombra=False), 170, y)
        metti(fr, TX(desc, XB, 29, NAVY, ombra=False, maxw=700), 640, y)
        if k < 3: ImageDraw.Draw(fr).line((80, y + 65 + OFF, 1000, y + 65 + OFF), fill=(200, 200, 200, 255), width=2)
    metti(fr, TX("Non trovi le voci? Chiedi al tuo delegato", XB, 36, BIANCO, maxw=980), 540, 1155)
    piede(fr, 1268)
    return fr

def v3():
    fr = base("b5_alba", scuro=0.5, cy=0.35)
    metti(fr, TX("NON È ARRIVATO PER CASO", BLK, 70, BIANCO, maxw=980), 540, 110)
    metti(fr, TX("SINERGIA + COMPETENZA", BLK, 60, ORO, glow=ORO, maxw=980), 540, 200)
    riq(fr, (60, 280, 1020, 560), bordo=ROSSO)
    metti(fr, TX("GRAZIE", BLK, 96, BIANCO, glow=ROSSO), 540, 350)
    metti(fr, TX("ai delegati CISL FP del", XB, 40, BIANCO), 540, 430)
    metti(fr, TX("PRONTO SOCCORSO e del SUEM 118", BLK, 46, ROSSO, maxw=900), 540, 495)
    riq(fr, (40, 600, 1040, 1165), NAVY, 230)
    metti(fr, TX("Per qualsiasi dubbio contatta il tuo delegato di riferimento", XB, 32, ORO, ombra=False, maxw=940), 540, 650)
    y = 715
    for ter, r1, r2 in R.DELEG:
        metti(fr, TX(ter, BLK, 38, ROSSO, ombra=False), 540, y)
        metti(fr, TX(r1, XB, 29, BIANCO, ombra=False, maxw=940), 540, y + 46)
        if r2: metti(fr, TX(r2, XB, 29, BIANCO, ombra=False, maxw=940), 540, y + 86)
        y += 130 if r2 else 95
    piede(fr, 1268)
    return fr

def storia():
    fr = base("b1_ambulanza", 1080, 1920, scuro=0.62)
    R.sirena(fr, 0.1, 0.4)
    metti(fr, TX("CODICE ROSSO", BLK, 120, ROSSO, glow=ROSSO), 540, 330)
    metti(fr, TX("…ma è una BUONA NOTIZIA", XB, 54, VERDE), 540, 450)
    riq(fr, (70, 580, 1010, 1300), bordo=ORO)
    metti(fr, TX("Indennità di pronto soccorso", XB, 50, BIANCO), 540, 660)
    metti(fr, TX("aprile–maggio 2026", XB, 44, GRIGIO), 540, 730)
    timbro(fr, 540, 900, size=120)
    metti(fr, TX("TASSAZIONE SEPARATA", BLK, 72, ORO, glow=ORO, maxw=800), 540, 1080)
    metti(fr, TX("L'Agenzia delle Entrate ci ha dato ragione", XB, 38, BIANCO, maxw=880), 540, 1180)
    metti(fr, TX("Grazie ai delegati PS e SUEM 118", BLK, 50, BIANCO, maxw=960), 540, 1450)
    piede(fr, 1700)
    return fr

if __name__ == "__main__":
    for n, f, off in (("volantino-1-ragione", v1, 140), ("volantino-2-busta-paga", v2, 140), ("volantino-3-grazie", v3, 130), ("storia-9x16", storia, 0)):
        OFF = off
        f().convert("RGB").save(f"volantini/{n}.png", optimize=True); print(n)
