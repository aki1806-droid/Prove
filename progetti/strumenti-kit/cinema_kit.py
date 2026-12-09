#!/usr/bin/env python3
"""
Grafica «da film» comune ai video-kit fotorealistici (L'allenamento, Per chi lo fai, Il conto alla rovescia).
Si importa DOPO motore_kit (usa F, W, H, FPS, incolla, pr, eo, eio, cl).

- titolo(): scritta da trailer che compare in dissolvenza mentre la spaziatura si allarga piano;
  facoltativi l'inclinazione (titoli sportivi), l'ombra netta e il bagliore.
- grana(): grana di pellicola costante (8 strati che si alternano a 24 al secondo).
- luce(): fuga di luce calda che attraversa lo schermo nei passaggi.
- barre(): barre di velocità brevi nei tagli del montaggio.
- bande(): bande nere da cinema, con apertura.
- nero(): taglio a nero.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from motore_kit import F, W, H, FPS, incolla, pr, eo, eio, cl, NERO, BIANCO

_tit = {}
def titolo_img(testo, font, size, col, spaz=0.0, incl=0.0, ombra=0, glow=0, col_ombra=NERO):
    k = (testo, font, size, col, round(spaz * 2) / 2, incl, ombra, glow, col_ombra)
    if k in _tit: return _tit[k]
    if len(_tit) > 400: _tit.clear()
    f = F(font, size); d0 = ImageDraw.Draw(Image.new("L", (1, 1)))
    larg = [d0.textlength(c, font=f) for c in testo]
    tw = sum(larg) + spaz * (len(testo) - 1); asc, disc = f.getmetrics()
    m = 20 + ombra + glow * 3 + int(abs(incl) * (asc + disc))
    w, h = int(tw + 2 * m), int(asc + disc + 2 * m)
    def scrivi(col_):
        L = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = m
        for c, lw in zip(testo, larg):
            d.text((x, m), c, font=f, fill=col_ + (255,)); x += lw + spaz
        return L
    L = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    if glow:
        G = scrivi(col).filter(ImageFilter.GaussianBlur(glow)); L.alpha_composite(G); L.alpha_composite(G)
    if ombra: L.alpha_composite(scrivi(col_ombra), (ombra, ombra))
    L.alpha_composite(scrivi(col))
    if incl:   # inclinazione verso destra, come nei titoli sportivi
        L = L.transform(L.size, Image.AFFINE, (1, incl, -incl * h / 2, 0, 1, 0), Image.BICUBIC)
    _tit[k] = L
    return L

def titolo(img, t, t0, testo, cx, cy, size=90, col=BIANCO, font="Inter-Black.otf", spaz0=0, spaz1=10, dur_spaz=2.5,
           incl=0.0, ombra=0, glow=0, uscita=None, d_in=0.35, alpha=1.0, maxw=990):
    """Trailer: dissolvenza in d_in, spaziatura da spaz0 a spaz1 in dur_spaz. Uscita facoltativa in dissolvenza.
    Il corpo si riduce da solo finché la scritta, a spaziatura piena, sta in maxw pixel."""
    if t < t0: return
    size = misura(testo, font, size, spaz1, incl, ombra, glow, maxw)
    a = eo(pr(t, t0, d_in)) * alpha
    if uscita is not None: a *= 1 - pr(t, uscita, 0.25)
    if a <= 0.01: return
    sp = spaz0 + (spaz1 - spaz0) * eo(pr(t, t0, dur_spaz))
    L = titolo_img(testo, font, size, col, sp, incl, ombra, glow)
    if a < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * a)))
    incolla(img, L, int(cx - L.width / 2), int(cy - L.height / 2))

_mis = {}
def misura(testo, font, size, spaz, incl, ombra, glow, maxw):
    k = (testo, font, size, spaz, incl, ombra, glow, maxw)
    if k not in _mis:
        sz = size
        while sz > 20:
            L = titolo_img(testo, font, sz, BIANCO, spaz, incl, ombra, glow)
            m = 20 + ombra + glow * 3 + int(abs(incl) * L.height)
            if L.width - 2 * m <= maxw: break
            sz -= 3
        _mis[k] = sz
    return _mis[k]

_gr = []
def grana(img, t, forza=16, seed=11):
    if not _gr:
        rng = np.random.default_rng(seed)
        for _ in range(8):
            n = rng.normal(128, 60, (H // 2, W // 2)).clip(0, 255).astype(np.uint8)
            a = np.full((H // 2, W // 2), forza, np.uint8)
            L = Image.merge("RGBA", [Image.fromarray(n)] * 3 + [Image.fromarray(a)]).resize((W, H), Image.BILINEAR)
            _gr.append(L)
    img.alpha_composite(_gr[int(t * 24) % 8])

_lk = {}
def luce(img, a, x=0.0, col=(255, 140, 50), y=0.35):
    """Fuga di luce: macchia calda e morbida; x da -0.3 a 1.3 la fa attraversare lo schermo."""
    if a <= 0.01: return
    k = (round(x, 2), col, y)
    if k not in _lk:
        if len(_lk) > 60: _lk.clear()
        L = Image.new("RGBA", (W // 8, H // 8), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        cx, cy = x * W / 8, y * H / 8
        d.ellipse((cx - 70, cy - 150, cx + 70, cy + 150), fill=col + (200,))
        d.ellipse((cx - 30, cy - 90, cx + 30, cy + 90), fill=(255, 230, 190, 230))
        _lk[k] = L.filter(ImageFilter.GaussianBlur(22)).resize((W, H), Image.BILINEAR)
    L = _lk[k]
    if a < 1: L = L.copy(); L.putalpha(L.getchannel("A").point(lambda v: int(v * cl(a))))
    img.alpha_composite(L)

def barre(img, t, t0=0.0, dur=0.3, col=(255, 122, 26), n=9, seed=3):
    """Barre di velocità orizzontali che sfrecciano per `dur` secondi."""
    p = pr(t, t0, dur)
    if p <= 0 or p >= 1: return
    rng = random.Random(seed); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for i in range(n):
        y = rng.uniform(150, H - 400); lung = rng.uniform(300, 900); h = rng.uniform(4, 16)
        x = -lung + (W + 2 * lung) * eio(p) * rng.uniform(0.8, 1.3)
        c = (col if i % 3 else BIANCO) + (int(200 * (1 - p)),)
        d.rectangle((x, y, x + lung, y + h), fill=c)
    img.alpha_composite(L)

def bande(img, apertura=0.0, alto=230):
    """Bande nere da cinema in alto e in basso (apertura 0 = piene, 1 = sparite). In verticale un vero 2,39:1
    lascerebbe 450 px di immagine: si tengono bande di `alto` px che danno lo stesso effetto."""
    hb = alto * (1 - eio(apertura))
    if hb < 1: return
    d = ImageDraw.Draw(img); d.rectangle((0, 0, W, hb), fill=NERO + (255,)); d.rectangle((0, H - hb, W, H), fill=NERO + (255,))

def nero(img, a=1.0):
    if a > 0.004: img.alpha_composite(Image.new("RGBA", (W, H), (0, 0, 0, int(255 * cl(a)))))

def tremolio(t, forza=4.0, f1=23, f2=17):
    return forza * math.sin(t * f1) + 0.6 * forza * math.sin(t * f2 + 1.3), forza * 0.7 * math.cos(t * f1 * 0.8 + 0.4)
