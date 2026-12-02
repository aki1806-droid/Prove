"""Schermate dai documenti arrivati come scansione (senza testo dentro il PDF).

Qui le frasi non si possono cercare: fascia da ritagliare e righe da evidenziare
sono date a mano, come frazioni dell'altezza e della larghezza della pagina.

    python3 ritagli_scansioni.py
"""
import os
import subprocess
from PIL import Image, ImageDraw

QUI = os.path.dirname(os.path.abspath(__file__))
DOC = os.path.join(QUI, "..", "documenti", "novita-2-dicembre")
OUT = os.path.join(QUI, "schermate")
DPI = 220

# nome: (pdf, pagina, (y0, y1) della fascia, [(x0, y0, x1, y1) da evidenziare])
SCANSIONI = {
    "front-20": ("accordo-fascia-coordinatori-2026-11-18.pdf", 1, (0, 1), []),
    "front-21": ("accordo-minimi-sciopero-2026-11-20.pdf", 1, (0, 1), []),
    "coord-fasce": ("accordo-fascia-coordinatori-2026-11-18.pdf", 3, (0.062, 0.232),
                    [(0.125, 0.1265, 0.885, 0.185)]),
    "coord-1000": ("accordo-fascia-coordinatori-2026-11-18.pdf", 2, (0.838, 0.905),
                   [(0.125, 0.866, 0.885, 0.895)]),
    "sciopero-sostituzione": ("accordo-minimi-sciopero-2026-11-20.pdf", 11, (0.185, 0.375),
                              [(0.12, 0.2465, 0.885, 0.277)]),
    "sciopero-divieti": ("accordo-minimi-sciopero-2026-11-20.pdf", 13, (0.115, 0.245),
                         [(0.14, 0.176, 0.885, 0.225)]),
    "sciopero-periodi": ("accordo-minimi-sciopero-2026-11-20.pdf", 8, (0.672, 0.765),
                         [(0.14, 0.700, 0.75, 0.753)]),
    "sciopero-turno": ("accordo-minimi-sciopero-2026-11-20.pdf", 10, (0.485, 0.565),
                       [(0.12, 0.496, 0.885, 0.556)]),
    "fabbisogno-2026": ("piano-fabbisogno-tab-a-tab-b.pdf", 1, None, []),
    "dotazione-2026": ("piano-fabbisogno-tab-a-tab-b.pdf", 5, None, []),
}


def fai(nome, pdf, n, fascia, caselle):
    base = os.path.join(OUT, "_pagine", pdf[:-4] + f"-p{n}")
    if not os.path.exists(base + ".png"):
        os.makedirs(os.path.dirname(base), exist_ok=True)
        subprocess.run(["pdftoppm", "-png", "-r", str(DPI), "-f", str(n), "-l", str(n), "-singlefile",
                        os.path.join(DOC, pdf), base], check=True)
    img = Image.open(base + ".png").convert("RGBA")
    w, h = img.size
    velo = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(velo)
    for x0, y0, x1, y1 in caselle:
        d.rounded_rectangle([x0 * w, y0 * h, x1 * w, y1 * h], radius=8, fill=(255, 214, 10, 110))
    img = Image.alpha_composite(img, velo).convert("RGB")
    if fascia is None:  # tabelle scansionate di traverso: si raddrizzano e si tiene la tabella
        img = img.rotate(-90, expand=True)
        W, H = img.size
        img.crop((int(W * 0.04), int(H * 0.03), int(W * 0.97), int(H * 0.80))).save(os.path.join(OUT, nome + ".png"), optimize=True)
        print(" ", nome, "ruotata")
        return
    m = int(w * 0.068)
    img.crop((m, int(fascia[0] * h), w - m, int(fascia[1] * h))).save(os.path.join(OUT, nome + ".png"), optimize=True)
    print(" ", nome, img.size)


if __name__ == "__main__":
    for nome, v in SCANSIONI.items():
        fai(nome, *v)
