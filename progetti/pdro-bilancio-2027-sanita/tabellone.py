"""«Il tabellone»: legge di bilancio 2027 e sanita pubblica. Tabellone a palette tutto in codice, voce Luca (gia fatta), 9:16.
python3 tab.py anteprima t.. | (niente) = tutto | audio"""
import os, sys, math, re, subprocess, wave
from bisect import bisect_right
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
cv2.setNumThreads(1)
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a); TMP = '/dev/shm/tab/lavoro'; W, H, FPS = 1080, 1920, 30
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(max(x, 0), 1))
DUR = [10.14, 17.74, 11.68, 12.85, 10.71, 15.26, 14.86, 21.58, 12.85]; PAU = [2.0, 1.5, 1.4, 1.4, 1.4, 1.4, 1.4, 1.7, 1.6]
A, _t = {}, 0
for i, (d, p) in enumerate(zip(DUR, PAU)): _t += p; A[i + 1] = _t; _t += d
T = lambda n, x: A[n] + x
FINE = round(_t + 8.0)
VERDE, VSC, ROSSO, CREMA, NERO, ORO = (0, 99, 59), (0, 52, 32), (200, 10, 44), (246, 239, 222), (24, 27, 28), (232, 178, 60)
FT = lambda px, f='BarlowCondensed-Bold.ttf': ImageFont.truetype(P('font', f), px)
# ================= contenuti: righe di testo (15 colonne x 6) =================
def pag(t, *r): return (t, list(r) + [''] * (6 - len(r)))
# prefisso colore: v: verde, r: rosso, c: crema
TX = [pag(.9, 'c:PARTENZE 2027', '', '', ''), pag(T(1, 0) - .3, 'v:LEGGE', 'v:DI BILANCIO', '', 'È IN GAZZETTA'), pag(T(1, 2.0), 'v:LEGGE', 'v:DI BILANCIO', '', 'CENTINAIA', 'DI PAGINE'),
      pag(T(1, 3.8), 'SE LAVORI', 'NELLA', 'v:SANITÀ', 'v:PUBBLICA'), pag(T(1, 6.0), 'LE COSE CHE', 'TI TOCCANO', 'DAVVERO', '', 'r:SONO SETTE'),
      pag(T(2, -.9), 'v:SALARIO', 'v:ACCESSORIO'), pag(T(2, 4.0), 'v:SALARIO', 'v:ACCESSORIO', '', 'TASSE AL 15%', 'SU 800 EURO'), pag(T(2, 8.2), 'v:SALARIO', 'v:ACCESSORIO', '', 'REDDITO FINO', 'A 50.000 EURO'),
      pag(T(2, 11.0), 'v:RISPARMI', '', 'c:DA 64 A 144', 'EURO L’ANNO'), pag(T(2, 15.3), 'v:RISPARMI', '', 'c:DA 64 A 144', 'EURO L’ANNO', '', 'r:CONFERMATO'),
      pag(T(3, -.9), 'v:PRONTO SOCCORSO'), pag(T(3, 4.4), 'v:PRONTO SOCCORSO', '', 'c:+266 MILIONI', 'OGNI ANNO', 'PER IL COMPARTO'), pag(T(3, 8.0), 'v:QUANTO A TESTA?', '', 'LO DECIDONO', 'r:I CONTRATTI'),
      pag(T(4, -.9), 'v:PRESTAZIONI', 'v:AGGIUNTIVE'), pag(T(4, 4.0), 'v:PRESTAZIONI', 'v:AGGIUNTIVE', '', 'c:FINO A +87', 'c:MILIONI', 'NEL 2027'), pag(T(4, 8.2), 'v:LE REGIONI', '', 'c:POSSONO', '', 'r:NON DEVONO'), pag(T(4, 10.5), 'v:I RIPOSI', '', 'NON SI', 'TOCCANO'),
      pag(T(5, -.9), 'v:PRECARI'), pag(T(5, 1.9), 'v:PRECARI', '', 'STABILIZZAZIONI', 'E CONCORSI', 'RISERVATI'), pag(T(5, 5.0), 'v:PRECARI', '', 'PROROGATI', 'FINO AL', 'c:31.12.2027'), pag(T(5, 8.4), 'v:PRECARI', '', 'ANCHE PER GLI', 'OPERATORI', 'SOCIO SANITARI'),
      pag(T(6, -.9), 'v:FAMIGLIA'), pag(T(6, 2.0), 'v:FAMIGLIA', '', 'CONGEDO', 'PARENTALE', 'c:ALL’80%', 'PIÙ LUNGO'), pag(T(6, 5.7), 'v:FIGLIO    MESI', '', 'PRIMO        +1'), pag(T(6, 7.6), 'v:FIGLIO    MESI', '', 'PRIMO        +1', 'SECONDO      +2'), pag(T(6, 9.0), 'v:FIGLIO    MESI', '', 'PRIMO        +1', 'SECONDO      +2', 'DAL TERZO    +3'),
      pag(T(6, 10.4), 'v:SE LA MATERNITÀ', 'v:FINISCE', '', 'DOPO IL', 'c:31.12.2026'),
      pag(T(7, -.9), 'v:LIQUIDAZIONE'), pag(T(7, 2.4), 'v:LIQUIDAZIONE', '', 'PENSIONE', 'PER LIMITI', 'DI ETÀ'), pag(T(7, 6.0), 'v:ANNO     ATTESA', '', '2027     9 MESI'), pag(T(7, 8.3), 'v:ANNO     ATTESA', '', '2027     9 MESI', '2028     6 MESI'), pag(T(7, 10.0), 'v:ANNO     ATTESA', '', '2027     9 MESI', '2028     6 MESI', '2029     3 MESI'), pag(T(7, 12.2), 'v:ANNO     ATTESA', '', '2027     9 MESI', '2028     6 MESI', '2029     3 MESI', 'c:2030    NESSUNA'),
      pag(T(8, -1.1), 'r:QUELLA CHE', 'r:NON CI PIACE'), pag(T(8, 2.9), 'r:MENSA E', 'r:BUONI PASTO'), pag(T(8, 5.3), 'r:MENSA E', 'r:BUONI PASTO', '', 'DAL 1° MARZO', 'c:CAMBIO BINARIO'), pag(T(8, 8.5), 'r:CAMBIO BINARIO', '', 'DAL CONTRATTO', '', 'c:ALL’AZIENDA'),
      pag(T(8, 11.6), 'NON SPARISCONO', 'DA SOLI'), pag(T(8, 14.1), 'MA UN DIRITTO', 'DEL CONTRATTO'), pag(T(8, 15.9), 'MA UN DIRITTO', 'DEL CONTRATTO', '', 'r:DIVENTA', 'r:UNA SCELTA', 'r:DELL’AZIENDA'), pag(T(8, 18.0), 'v:CISL FP', '', 'r:INVASIONE', 'r:DI CAMPO'),
      pag(T(9, -.9), ''), pag(T(9, 1.5), 'v:CONTA', '', 'CHI SI SIEDE', 'A QUEL TAVOLO'), pag(T(9, 4.4), 'v:HAI UN DUBBIO?', '', 'BUSTA PAGA'), pag(T(9, 5.5), 'v:HAI UN DUBBIO?', '', 'BUSTA PAGA', 'CONTRATTO'), pag(T(9, 6.9), 'v:HAI UN DUBBIO?', '', 'BUSTA PAGA', 'CONTRATTO', 'MENSA'), pag(T(9, 7.9), 'r:SCRIVICI')]
TARGA = T(9, 9.0)                                       # da qui la targa con logo e contatti
CM = [(0, ''), (T(2, .6), 'COMMA 291'), (T(3, .6), 'COMMA 347'), (T(4, .6), 'COMMA 345'), (T(5, .6), 'COMMA 356'), (T(6, .6), 'COMMA 267'), (T(7, .6), 'COMMA 207'), (T(8, .3), 'COMMA 340'), (T(9, -.6), '')]
# ================= mosaico: disegni 36 x 24 di palette colorate =================
MC, MR, MP = 36, 24, 28
def quadro(): im = Image.new('RGB', (MC, MR), NERO); return im, ImageDraw.Draw(im)
def cifre(s, px, col, bg=NERO, dy=0):
    im = Image.new('RGB', (MC, MR), bg); m = Image.new('L', (MC * 8, MR * 8)); d = ImageDraw.Draw(m); f = FT(px * 8, 'BarlowCondensed-ExtraBold.ttf'); b = d.textbbox((0, 0), s, font=f); d.text((MC * 4 - (b[0] + b[2]) / 2, MR * 4 - (b[1] + b[3]) / 2 + dy * 8), s, font=f, fill=255)
    a = np.asarray(m.resize((MC, MR), Image.BOX)) > 120; x = np.asarray(im).copy(); x[a] = col; return Image.fromarray(x)
def moneta(k):
    im, d = quadro(); d.ellipse((4, 2, 23, 21), fill=ORO); d.ellipse((6, 4, 21, 19), fill=CREMA); o = min(k, 7)
    d.pieslice((4, 2, 23, 21), -72, -18, fill=NERO); q = Image.new('RGB', (MC, MR), (1, 2, 3)); ImageDraw.Draw(q).pieslice((4 + o, 2 - o // 2, 23 + o, 21 - o // 2), -72, -18, fill=ROSSO); a = np.asarray(q); x = np.asarray(im).copy(); m = (a != (1, 2, 3)).any(-1); x[m] = a[m]; return Image.fromarray(x)
def ambulanza(k):
    im, d = quadro(); d.rectangle((0, 21, 35, 21), fill=CREMA); [d.point(((3 + 6 * j - k * 2) % 36, 22), fill=ORO) for j in range(6)]; x = min(-20 + k * 2, 5)
    d.rectangle((x, 7, x + 16, 18), fill=CREMA); d.polygon([(x + 17, 10), (x + 21, 10), (x + 24, 14), (x + 24, 18), (x + 17, 18)], fill=CREMA); d.rectangle((x + 18, 11, x + 20, 13), fill=(120, 170, 180)); d.rectangle((x, 14, x + 24, 15), fill=VERDE)
    d.rectangle((x + 7, 8, x + 8, 13), fill=ROSSO); d.rectangle((x + 5, 10, x + 10, 11), fill=ROSSO); d.rectangle((x + 13, 5, x + 15, 6), fill=ROSSO if k % 2 else ORO)
    for w in (x + 4, x + 19): d.rectangle((w - 1, 18, w + 2, 21), fill=(95, 100, 102)); d.rectangle((w, 19, w + 1, 20), fill=CREMA)
    return im
def orologio(k):
    im, d = quadro(); d.ellipse((7, 1, 28, 22), fill=VERDE); d.ellipse((9, 3, 26, 20), fill=CREMA); a = -math.pi / 2 + k * math.pi / 6; d.line((17.5, 11.5, 17.5 + 7 * math.cos(a), 11.5 + 7 * math.sin(a)), fill=ROSSO, width=2); a = -math.pi / 2 + k * math.pi / 72; d.line((17.5, 11.5, 17.5 + 4 * math.cos(a), 11.5 + 4 * math.sin(a)), fill=NERO, width=2); return im
def notte(k):
    im, d = quadro(); d.ellipse((25, 1, 33, 9), fill=ORO); d.ellipse((22, 0, 30, 8), fill=NERO); d.rectangle((3, 11, 4, 21), fill=CREMA); d.rectangle((3, 17, 31, 19), fill=CREMA); d.rectangle((30, 15, 31, 21), fill=CREMA); d.rectangle((11, 14, 29, 17), fill=VERDE); d.ellipse((6, 12, 10, 16), fill=(222, 170, 130))
    for j in range(min(k % 4, 3)): x, y = 12 + j * 4, 9 - j * 3; d.line((x, y, x + 2, y), fill=CREMA); d.point((x + 1, y + 1), fill=CREMA); d.line((x, y + 2, x + 2, y + 2), fill=CREMA)
    return im
def omino(d, x, y, col, k=0): d.rectangle((x, y, x + 1, y + 1), fill=(222, 170, 130)); d.rectangle((x, y + 2, x + 1, y + 5), fill=col); d.point((x + (k % 2), y + 6), fill=CREMA); d.point((x + 1 - (k % 2) * 1, y + 6), fill=CREMA)
def ponte(k):
    im, d = quadro(); d.rectangle((0, 17, 6, 23), fill=VERDE); d.rectangle((28, 17, 35, 23), fill=VERDE); n = min(k * 2, 21); d.rectangle((7, 17, 7 + n, 17), fill=ORO)
    d.rectangle((29, 5, 35, 16), fill=CREMA); d.rectangle((31, 11, 33, 16), fill=ORO); d.rectangle((31, 7, 31, 8), fill=ORO); d.rectangle((33, 7, 33, 8), fill=ORO); [d.point((x, 21 + (x + k) % 2), fill=(70, 130, 140)) for x in range(7, 28)]
    for j in range(4):
        x = min(k - 3 - j * 4, 27)
        if 0 <= x < 27: omino(d, x, 10, (CREMA, VERDE)[j % 2] if j % 2 else (0, 140, 85), k + j)
    return im
def culla(k):
    im, d = quadro(); o = (0, 1, 0, -1)[k % 4]; d.arc((7 + o, 11, 28 + o, 23), 25, 155, fill=ORO, width=1); d.rectangle((9 + o, 11, 26 + o, 18), fill=CREMA); [d.rectangle((x + o, 13, x + o, 17), fill=(150, 140, 118)) for x in range(11, 26, 3)]; d.rectangle((13 + o, 9, 25 + o, 11), fill=VERDE); d.ellipse((9 + o, 7, 13 + o, 11), fill=(222, 170, 130))
    for j, (x, y) in enumerate(((8, 3), (17, 1), (26, 4))): d.point((x, y), fill=ORO); [d.point(q, fill=ORO) for q in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))] if (k + j) % 3 else None
    return im
def clessidre(k, n):
    im, d = quadro()
    for j, (x, h) in enumerate(((3, 20), (15, 14), (26, 8))):
        if j >= n: continue
        w = h // 2 - 1 if h > 8 else 4; y = 22 - h; d.rectangle((x, y, x + w, y), fill=CREMA); d.rectangle((x, 22, x + w, 22), fill=CREMA); c = x + w / 2; m = 22 - h / 2
        d.polygon([(x + 1, y + 1), (x + w - 1, y + 1), (c, m)], fill=(80, 90, 92)); d.polygon([(x + 1, 21), (x + w - 1, 21), (c, m)], fill=(80, 90, 92)); q = min(k / 14, 1); s = (h / 2 - 1) * (1 - q); r = (w / 2 - 1) * (1 - q)
        if s >= 1: d.polygon([(c - r, m - s), (c + r, m - s), (c, m)], fill=ORO)
        g = (h / 2 - 1) * q * .7; o = min((1 - q) * w / 3, (w - 2) / 2); d.rectangle((x + 1 + o, 21 - g, x + w - 1 - o, 21), fill=ORO) if q > .05 else None
    return im
def sole(k):
    im, d = quadro(); d.rectangle((0, 20, 35, 23), fill=VERDE); r = min(3 + k, 9); y = max(20 - k * 2, 12)
    for a in range(12):
        q = a * math.pi / 6 + (k % 2) * .26; d.line((17.5 + (r + 2) * math.cos(q), y + (r + 2) * math.sin(q), 17.5 + (r + 5) * math.cos(q), y + (r + 5) * math.sin(q)), fill=ORO)
    d.ellipse((17.5 - r, y - r, 17.5 + r, y + r), fill=ORO); d.rectangle((0, 20, 35, 23), fill=VERDE); return im
def piatto(k):
    im, d = quadro(); d.ellipse((8, 2, 27, 21), fill=CREMA); d.ellipse((11, 5, 24, 18), fill=(214, 204, 180)); d.ellipse((13, 7, 22, 16), fill=ROSSO); d.ellipse((15, 9, 19, 12), fill=ORO); d.rectangle((3, 3, 3, 21), fill=CREMA); d.rectangle((2, 3, 5, 8), fill=CREMA); d.point([(3, 3), (3, 4), (3, 5)], fill=NERO); d.rectangle((31, 3, 32, 13), fill=CREMA); d.rectangle((31, 14, 31, 21), fill=CREMA); return im
def binari(k):
    im, d = quadro(); d.line((0, 18, 12, 18), fill=CREMA); d.line((12, 18, 35, 18), fill=VERDE); d.line((12, 18, 22, 7), fill=ROSSO, width=1); d.line((22, 7, 35, 7), fill=ROSSO); [d.point((x, 19), fill=(120, 112, 95)) for x in range(0, 36, 2)]; [d.point((x, 8), fill=(120, 112, 95)) for x in range(23, 36, 2)]
    x = -9 + k * 2; y = 14 if x < 9 else max(14 - (x - 9), 3); d.rectangle((x, y, x + 8, y + 3), fill=ORO); d.point([(x + 2, y + 1), (x + 4, y + 1), (x + 6, y + 1)], fill=NERO); return im
def tavolo(k):
    im, d = quadro(); d.ellipse((7, 11, 28, 20), fill=ORO); d.ellipse((9, 12, 26, 18), fill=CREMA); C = (VERDE, CREMA, (0, 140, 85), ROSSO)
    for j, (x, y) in enumerate(((5, 5), (11, 3), (17, 2), (23, 3), (29, 5), (2, 12), (32, 12))):
        if k > j: omino(d, x, y, C[j % 4])
    if k >= 8 and k % 4 < 2: d.rectangle((16, 19, 19, 23), fill=VERDE)
    else: d.rectangle((16, 19, 19, 19), fill=VERDE); d.rectangle((16, 19, 16, 23), fill=VERDE); d.rectangle((19, 19, 19, 23), fill=VERDE)
    return im
def fumetto(k):
    im, d = quadro(); d.rounded_rectangle((4, 3, 31, 16), 3, fill=VERDE); d.polygon([(9, 16), (15, 16), (9, 21)], fill=VERDE); [d.rectangle((10 + j * 6, 9, 12 + j * 6, 11), fill=CREMA) for j in range(k % 4)]; return im
def cuore(k):
    im = Image.new('RGB', (MC, MR), VERDE); d = ImageDraw.Draw(im); o = k % 2; d.ellipse((8 - o, 3 - o, 18, 13), fill=CREMA); d.ellipse((17, 3 - o, 27 + o, 13), fill=CREMA); d.polygon([(8 - o, 10), (27 + o, 10), (17.5, 21 + o)], fill=CREMA); return im
def rumore(k): r = np.random.default_rng(k); return Image.fromarray(np.uint8(np.array([NERO, VERDE, CREMA, VSC, NERO, ROSSO])[r.integers(0, 6, (MR, MC))]))
L_ = lambda f, a, b, passo=.5, k0=0: [(a + i * passo, f(k0 + i)) for i in range(max(1, int((b - a) / passo)))]
MO = [(.5, rumore(1)), (.85, rumore(2)), (1.2, cifre('2027', 19, CREMA, VERDE)), (T(1, 2.0), rumore(5)), (T(1, 2.5), rumore(6)), (T(1, 3.0), rumore(7)), (T(1, 3.7), cuore(0)), (T(1, 4.7), cuore(1)), (T(1, 5.2), cuore(0)), (T(1, 7.4), cifre('7', 26, CREMA, ROSSO))]
MO += [(T(2, -1.0), cifre('1', 26, CREMA, VERDE)), (T(2, .9), moneta(0))] + L_(lambda k: moneta(k), T(2, 4.4), T(2, 8.4), .5, 1) + [(T(2, 11.9), cifre('64', 24, ORO)), (T(2, 13.0), cifre('144', 23, ORO)), (T(2, 15.5), cifre('OK', 23, CREMA, VERDE))]
MO += [(T(3, -1.0), cifre('2', 26, CREMA, VERDE))] + L_(ambulanza, T(3, .9), T(3, 11.6), .28)
MO += [(T(4, -1.0), cifre('3', 26, CREMA, VERDE))] + L_(orologio, T(4, .9), T(4, 10.3), .4) + L_(notte, T(4, 10.5), T(4, 13.0), .55)
MO += [(T(5, -1.0), cifre('4', 26, CREMA, VERDE))] + L_(ponte, T(5, .9), T(5, 11), .33)
MO += [(T(6, -1.0), cifre('5', 26, CREMA, VERDE))] + L_(culla, T(6, .9), T(6, 5.6), .42) + [(T(6, 6.2), cifre('+1', 24, CREMA)), (T(6, 7.9), cifre('+2', 24, CREMA)), (T(6, 9.3), cifre('+3', 24, CREMA))] + L_(culla, T(6, 10.6), T(6, 15.4), .42)
MO += [(T(7, -1.0), cifre('6', 26, CREMA, VERDE))] + L_(lambda k: clessidre(k, 3), T(7, 1.0), T(7, 12.3), .7) + L_(sole, T(7, 12.4), T(7, 15.2), .35)
CADE = T(8, 14.2)                                         # le palette del piatto si staccano
MO += [(T(8, -1.2), cifre('7', 26, CREMA, ROSSO)), (T(8, 2.9), piatto(0))] + L_(binari, T(8, 6.0), T(8, 11.4), .26) + [(T(8, 11.6), piatto(0)), (T(9, -1.2), rumore(9))]
MO += L_(tavolo, T(9, -.7), T(9, 4.2), .42) + L_(fumetto, T(9, 4.4), TARGA + .6, .4)
MO.sort(key=lambda q: q[0])
# ================= palette =================
_c = {}
def lastra(w, h, col, seme=0):
    k = ('l', w, h, col, seme)
    if k not in _c:
        r = np.random.default_rng(seme + w); y = np.linspace(0, 1, h)[:, None, None]; b = np.float32(col) * (1.10 - .22 * (y % .5) * 2 + np.where(y < .5, .04, -.06)) + r.normal(0, 1.6, (h, w, 1)) + 5
        b[:2] += 26; b[h // 2:h // 2 + 1] += 22; b[-2:] *= .6; b[:, :1] *= .7; b[:, -1:] *= .7; _c[k] = np.uint8(np.clip(b, 0, 255))
    return _c[k]
STILE = {'k': (NERO, CREMA), 'v': (VERDE, (255, 255, 255)), 'r': (ROSSO, (255, 255, 255)), 'c': (CREMA, VSC), 'p': (NERO, ORO)}
def carta(gl, w, h):                                     # gl = (carattere, stile) oppure colore pieno
    k = ('g', gl, w, h)
    if k in _c: return _c[k]
    if isinstance(gl[0], str):
        ch, st = gl; bg, fg = STILE[st]; b = Image.fromarray(lastra(w, h, bg)); d = ImageDraw.Draw(b)
        if ch != ' ':
            f = FT(int(h * .80)); m = 'À' if ch in 'ÀÈÙÌÒ' else ch; bb = d.textbbox((0, 0), ch, font=f); z = d.textbbox((0, 0), 'H', font=f); q = Image.new('L', (w * 2, h)); ImageDraw.Draw(q).text((w - (bb[0] + bb[2]) / 2, h / 2 - (z[1] + z[3]) / 2 + (h * .05 if m == 'À' else 0)), ch, font=f, fill=255)
            lw = bb[2] - bb[0]
            if lw > w - 8: q = q.resize((int(w * 2 * (w - 8) / lw), h), Image.LANCZOS)
            q = q.crop((q.width // 2 - w // 2, 0, q.width // 2 - w // 2 + w, h)); b.paste(Image.new('RGB', b.size, fg), (0, 0), q)
        r = np.asarray(b).copy()
    else: r = lastra(w, h, tuple(int(x) for x in gl)).copy()
    e = 5 if h > 60 else 2
    for (yy, xx) in ((0, 0), (0, 1), (1, 0), (1, 1)):
        for i in range(e): n = e - i; s = slice(0, n) if not xx else slice(w - n, w); r[i if not yy else h - 1 - i, s] = (9, 11, 11)
    m = h // 2; r[m - (2 if h > 60 else 1):m + (1 if h > 60 else 0)] = (7, 8, 8); _c[k] = r; return r
def disegna(B, x, y, w, h, a, b, q):
    if q >= 1 or a == b and q > 1: B[y:y + h, x:x + w] = carta(b, w, h); return
    ca, cb, m = carta(a, w, h), carta(b, w, h), h // 2; B[y:y + m, x:x + w] = cb[:m]; B[y + m:y + h, x:x + w] = ca[m:]; c = math.cos(math.pi * q)
    if c > 0:
        n = max(1, int(m * c)); s = cv2.resize(ca[:m], (w, n), interpolation=cv2.INTER_AREA).astype(np.float32) * (.45 + .55 * c); B[y + m - n:y + m, x:x + w] = np.uint8(s); B[y:y + m - n, x:x + w] = np.uint8(B[y:y + m - n, x:x + w] * .55)
    else:
        n = max(1, int(m * -c)); s = np.clip(cv2.resize(cb[m:], (w, n), interpolation=cv2.INTER_AREA).astype(np.float32) * (1.25 + .25 * c), 0, 255); lo = B[y + m:y + h, x:x + w]; B[y + m:y + h, x:x + w] = np.uint8(lo * .6); B[y + m:y + m + n, x:x + w] = np.uint8(s)
# ================= eventi di ogni cella: (inizio, durata, da, a) =================
ALF = 'ABCDEFGHILMNOPRSTUVZ0123456789'
X0, TY, CW, CHH, CP, RP = 32, 906, 64, 110, 68, 118; MX, MY = 36, 206; KX, KY, KW, KH = 548, 1648, 46, 74
def costruisci():
    r = np.random.default_rng(7); C = []; ck = []
    def cella(x, y, w, h, seq, ritardo, giri):
        ev, cur, lib = [], (' ', 'k'), 0
        for t, g in seq:
            if g == cur: continue
            s = max(t + ritardo + r.uniform(0, .05), lib); n = giri + int(r.integers(0, 3)) if giri else 0
            for i in range(n + 1):
                nx = g if i == n else (ALF[r.integers(len(ALF))], g[1] if i > n / 2 else cur[1]); du = .075 if i < n else .11; ev.append((s, du, cur, nx)); ck.append((s + du, .5 if w > 50 else .28)); cur = nx; s += du
            lib = s
        C.append((x, y, w, h, [e[0] for e in ev], ev))
    for rr in range(6):
        for cc in range(15):
            seq = []
            for t, righe in TX:
                s = righe[rr]; st = 'k'
                if len(s) > 1 and s[1] == ':': st, s = s[0], s[2:]
                assert len(s) <= 15, s
                ch = s.ljust(15)[cc]; seq.append((t, (ch, st if st != 'k' and s else 'k')))
            cella(X0 + cc * CP, TY + rr * RP, CW, CHH, seq, cc * .022 + rr * .05, 2)
    for cc in range(9): cella(KX + cc * 50, KY, KW, KH, [(t, (s.ljust(9)[cc], 'p')) for t, s in CM], cc * .03, 2)
    quad = [(t, np.asarray(q)) for t, q in MO]; tot = []
    for y in range(MR):
        for x in range(MC):
            ev, cur, lib = [], tuple(NERO), 0; gr = (x * .011 + y * .016)
            for j, (t, q) in enumerate(quad):
                g = tuple(int(v) for v in q[y, x])
                if g == cur: continue
                pieno = j == 0 or quad[j][0] - quad[j - 1][0] > .8 or j + 1 < len(quad) and False
                s = max(t + (gr if pieno else r.uniform(0, .05)), lib); ev.append((s, .15, cur, g)); ck.append((s + .15, .10)); cur = g; lib = s + .15
            C.append((MX + x * MP, MY + y * MP, MP - 2, MP - 2, [e[0] for e in ev], ev))
    return C, ck
def base():
    r = np.random.default_rng(1); g = np.linspace(1.2, .75, H)[:, None, None]; b = np.float32(np.full((H, W, 3), (30, 34, 34))) * g + cv2.GaussianBlur(r.normal(0, 14, (H, W)).astype(np.float32), (0, 0), sigmaX=22, sigmaY=.6)[..., None] * 1.6
    im = Image.fromarray(np.uint8(np.clip(b, 0, 255))); d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in ((22, 192, 1058, 890), (22, 894, 1058, 1624), (538, 1634, 1058, 1736)): d.rounded_rectangle((x0 - 3, y0 - 3, x1 + 3, y1 + 3), 10, fill=(66, 72, 72)); d.rounded_rectangle((x0, y0, x1, y1), 8, fill=(8, 10, 10))
    d.rounded_rectangle((22, 44, 1058, 178), 14, fill=(210, 206, 194)); d.rounded_rectangle((27, 49, 1053, 173), 11, fill=VERDE); d.text((60, 52), 'Legge di bilancio 2027', font=FT(64), fill=(255, 255, 255)); d.text((62, 124), 'Sanità pubblica', font=FT(36, 'Barlow-SemiBold.ttf'), fill=(200, 232, 214))
    for x in (40, 1040):
        for y in (62, 160): d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(150, 150, 140))
    for x in (12, 1068):
        for y in (300, 700, 1000, 1500, 1800): d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(86, 92, 92))
    return np.asarray(im).copy()
def lampade(B, t):
    n = sum(t >= T(j, -1.0) for j in range(2, 9))
    k = ('la', n, int(t * 3) % 2 if n == 7 and t < T(9, -1) else 2, t >= T(9, -1))
    if k not in _c:
        im = Image.new('RGB', (516 * 2, 110 * 2), (30, 33, 33)); g = Image.new('RGB', im.size); d, e = ImageDraw.Draw(im), ImageDraw.Draw(g)
        for j in range(7):
            x, y = 62 + j * 142, 110; on = j < n; col = ROSSO if j == 6 else (0, 150, 88); col = col if on else (44, 50, 50)
            if on and j == 6 and k[2] == 1: col = (255, 60, 80)
            d.ellipse((x - 54, y - 54, x + 54, y + 54), fill=(96, 102, 100)); d.ellipse((x - 47, y - 47, x + 47, y + 47), fill=col); e.ellipse((x - 47, y - 47, x + 47, y + 47), fill=col if on else 0); d.text((x, y - 3), str(j + 1), font=FT(74), fill=(255, 255, 255) if on else (112, 120, 118), anchor='mm')
        a = np.float32(im) + np.float32(g.filter(ImageFilter.GaussianBlur(18))) * .55; _c[k] = np.asarray(Image.fromarray(np.uint8(np.clip(a, 0, 255))).resize((516, 110), Image.LANCZOS))
    B[1630:1740, 14:530] = _c[k]
def oro(B, t):                                           # orologio da stazione nell'insegna
    im = Image.new('RGB', (240, 240), VERDE); d = ImageDraw.Draw(im); d.ellipse((4, 4, 236, 236), fill=(30, 34, 34)); d.ellipse((14, 14, 226, 226), fill=(250, 248, 240))
    for j in range(12): a = j * math.pi / 6; d.line((120 + 84 * math.sin(a), 120 - 84 * math.cos(a), 120 + 98 * math.sin(a), 120 - 98 * math.cos(a)), fill=(30, 34, 34), width=8)
    for a, l, w, c in ((math.pi * 2 * (8 + t / 3600) / 12, 56, 13, (30, 34, 34)), (math.pi * 2 * (t / 3600), 84, 9, (30, 34, 34)), (math.pi * 2 * (int(t) + ease((t % 1) / .18) - 1) / 60, 88, 4, ROSSO)): d.line((120, 120, 120 + l * math.sin(a), 120 - l * math.cos(a)), fill=c, width=w)
    d.ellipse((111, 111, 129, 129), fill=ROSSO); B[53:169, 922:1038] = np.asarray(im.resize((116, 116), Image.LANCZOS))
def targa():
    if 'ta' not in _c:
        h = 1180; im = Image.new('RGBA', (1000, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle((0, 0, 999, h - 1), 26, fill=(186, 184, 172)); d.rounded_rectangle((7, 7, 992, h - 8), 21, fill=(250, 247, 238)); l = Image.open(P('logo.png')).convert('RGBA'); w = 500; l = l.resize((w, round(l.height * w / l.width)), Image.LANCZOS); d.rounded_rectangle((7, 7, 992, l.height + 74), 21, fill=(255, 255, 255)); im.alpha_composite(l, (250, 40)); y = l.height + 74
        d.rectangle((7, y, 992, y + 96), fill=VERDE); d.text((500, y + 46), 'Al tuo fianco, ogni giorno', font=FT(66), fill=(255, 255, 255), anchor='mm'); y += 122
        for z, r in (('AOUP', ('Achille  391 127 1018', 'Giovanna  389 928 5301')), ('ULSS 6', ('Fabio Turato  335 686 5715', 'Brenda Bergo  339 313 5967', 'Emiliano Bedon  346 743 0752', 'Alessandro Piovan  335 746 9671')), ('ULSS 5', ('Carlo Cogo  335 109 9506',)), ('IOV', ('Fabio Turato  335 686 5715',))):
            d.rounded_rectangle((48, y + 4, 258, y + 60), 8, fill=VERDE); d.text((153, y + 31), z, font=FT(46), fill=(255, 255, 255), anchor='mm')
            for q in r: d.text((292, y + 2), q, font=FT(50), fill=VSC); y += 57
            y += 14
        d.rectangle((7, y, 992, y + 74), fill=ROSSO); d.text((500, y + 36), 'fp.padova.rovigo@cisl.it', font=FT(52), fill=(255, 255, 255), anchor='mm'); d.text((500, y + 104), 'Fonte: legge 30 dicembre 2026, n. 242, articolo 1', font=FT(32, 'Barlow-Medium.ttf'), fill=(70, 80, 74), anchor='mm'); print('targa fino a', y + 125, 'di', h) if y + 125 > h - 8 else None
        for x in (30, 970):
            for yy in (30, h - 30): d.ellipse((x - 8, yy - 8, x + 8, yy + 8), fill=(150, 150, 140))
        s = Image.new('L', (1080, h + 80)); ImageDraw.Draw(s).rounded_rectangle((40, 46, 1040, h + 46), 26, fill=170); s = s.filter(ImageFilter.GaussianBlur(16)); _c['ta'] = im, s
    return _c['ta']
class Motore:
    def __init__(s): s.C, s.ck = costruisci(); s.B = base(); s.st = [None] * len(s.C); s.pz = None
    def tavola(s, t):
        B = s.B
        for i, (x, y, w, h, tt, ev) in enumerate(s.C):
            j = bisect_right(tt, t) - 1
            if j < 0: k = (-1, 1)
            else: e = ev[j]; k = (j, min((t - e[0]) / e[1], 1))
            if k == s.st[i]: continue
            s.st[i] = k
            if j < 0: disegna(B, x, y, w, h, (' ', 'k') if w > 30 else NERO, (' ', 'k') if w > 30 else NERO, 1)
            else: disegna(B, x, y, w, h, e[2], e[3], k[1])
        lampade(B, t); oro(B, t); return B
def cadute(F, t):
    """le palette chiare del piatto si staccano e cadono; dietro restano i buchi neri"""
    if not CADE <= t < T(9, -1.15): return
    if 'cd' not in _c:
        r = np.random.default_rng(5); q = np.asarray(piatto(0)); _c['cd'] = [(x, y, tuple(int(v) for v in q[y, x]), r.uniform(0, 1.9) * (.35 + .65 * (1 - y / MR)), r.uniform(-130, 130), r.uniform(-260, 40), r.uniform(-560, 560)) for y in range(MR) for x in range(MC) if tuple(q[y, x]) != NERO]
    for x, y, col, d, vx, vy, w in _c['cd']:
        u = t - CADE - d
        if u <= 0: continue
        px, py = MX + x * MP, MY + y * MP; F[py:py + MP - 2, px:px + MP - 2] = (5, 6, 6)
    for x, y, col, d, vx, vy, w in _c['cd']:
        u = t - CADE - d
        if u <= 0: continue
        cx, cy = MX + x * MP + 13 + vx * u, MY + y * MP + 13 + vy * u + 1500 * u * u
        if cy > H + 40: continue
        k = abs(math.cos(math.radians(w * u * 1.7))) * .85 + .15; b = cv2.boxPoints(((cx, cy), (27, 27 * k), w * u)); cv2.fillConvexPoly(F, np.int32(b * 16), tuple(int(v * (.55 + .45 * k)) for v in col), cv2.LINE_AA, 4)
SCOSSE = [(t, .0 if i == 0 else 1.0) for i, (t, _) in enumerate(TX) if any(abs(t - T(j, -.9)) < .25 for j in range(2, 10))] + [(CADE, 1.6), (TARGA + .55, 2.0)]
def fr(m, t):
    B = m.tavola(t); F = B.copy(); cadute(F, t)
    if t > TARGA:
        q = (t - TARGA) / .6; y = 1960 - (1960 - 430) * (1 - (1 - min(q, 1)) ** 3) if q < 1 else 430 + 14 * math.exp(-5 * (q - 1)) * math.sin(18 * (q - 1)); im, s = targa(); y = int(y); L = Image.fromarray(F)
        if y < H: L.paste((0, 0, 0), (0, y - 40), s); L.paste(im, (40, y), im)
        F = np.asarray(L)
    # luce: due fari caldi in alto, accensione, luce rossa per la settima
    if 'lu' not in _c:
        yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32); a = lambda cx, cy, sx, sy: np.exp(-((xx * 4 - cx) / sx) ** 2 - ((yy * 4 - cy) / sy) ** 2); _c['lu'] = [cv2.resize(z, (W, H)) for z in (.74 + .36 * a(300, 350, 620, 900) + .30 * a(800, 1100, 640, 800), 1 - .55 * a(540, 960, 760, 1150))]
    lu, bo = _c['lu']; on = ease((t - .15) / .1) * .35 + ease((t - .45) / .08) * .65 - .5 * (0.28 < t < .36); on = max(on, .05) * ease((FINE - t) / .9); r = ease((t - T(8, -1.1)) / .5) * ease((T(9, -1.0) - t) / .6)
    if r > 0 and t < T(8, .8): on *= 1 - .45 * (math.sin(t * 47) > .55) * r
    G = F.astype(np.float32) * (lu * on)[..., None]
    if r > 0: G[..., 0] *= 1 + .10 * r; G[..., 1:] *= 1 - .20 * r; G += (bo * r * 40)[..., None] * np.float32([1, .05, .12])
    # macchina da presa: respiro lento e colpetti a ogni cascata
    sx = sy = 0
    for a, k in SCOSSE:
        u = t - a
        if 0 < u < .9: z = k * math.exp(-5 * u) * 7; sx += z * math.sin(u * 61); sy += z * math.cos(u * 53)
    j = max(i for i in range(0, 10) if i == 0 or t >= T(i, -1)); z0 = t - (T(j, -1) if j else 0); z = 1.004 + .024 * ease(z0 / 14) + (.38 * (1 - ease((t - .5) / 2.6)) if t < 3.2 else 0); fx, fy = W / 2, (560 if j % 2 else 1240)
    if t < 3.2: fy = 560
    M = np.float32([[z, 0, fx - fx * z + sx], [0, z, fy - fy * z + sy]]); G = cv2.warpAffine(np.clip(G, 0, 255), M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    b = cv2.resize(G, (W // 8, H // 8), interpolation=cv2.INTER_AREA); b = cv2.resize(cv2.GaussianBlur(np.clip(b - 150, 0, 255), (0, 0), 5), (W, H)); G += b * .45
    if 'gr' not in _c: _c['gr'] = [np.random.default_rng(i).normal(0, 2.0, (H, W, 1)).astype(np.float32) for i in range(3)]
    return np.uint8(np.clip(G + _c['gr'][int(t * FPS) % 3], 0, 255))
def pezzo(a):
    i, da, b = a; o = f'{TMP}/p_{i:02d}.mp4'; m = Motore(); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '1', o], stdin=subprocess.PIPE)
    for n in range(da, b): p.stdin.write(fr(m, n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; return o
def suoni():
    from scipy.signal import butter, sosfilt
    sr = 48000; r = np.random.default_rng(2); x = np.zeros(int(sr * (FINE + 1))); K = []
    for i in range(14):
        n = int(sr * .045); q = np.arange(n) / sr; f = r.uniform(1500, 3100); y = sosfilt(butter(2, [700, 6500], 'band', fs=sr, output='sos'), r.normal(0, 1, n)) * np.exp(-q * 190) + .5 * np.sin(2 * np.pi * f * q) * np.exp(-q * 230) + .55 * np.sin(2 * np.pi * r.uniform(170, 260) * q) * np.exp(-q * 95); K.append(y / np.abs(y).max())
    _, ck = costruisci(); ck.sort(); T0 = np.array([c[0] for c in ck]); den = np.searchsorted(T0, T0 + .05) - np.searchsorted(T0, T0 - .05)
    for (t, v), d in zip(ck, den):
        if t > TARGA + .4: continue
        y = K[r.integers(14)]; a = int(sr * t); x[a:a + len(y)] += y * v * .20 / max(d, 1) ** .55 * r.uniform(.6, 1.2)
    def colpo(t, f, d, v): n = int(sr * d); q = np.arange(n) / sr; a = int(sr * t); x[a:a + n] += v * (np.sin(2 * np.pi * f * q * (1 - .25 * q / d)) + .25 * r.normal(0, 1, n) * np.exp(-q * 40)) * np.exp(-q * 7 / d)
    for t in (.17, .45): colpo(t, 95, .25, .22)
    colpo(TARGA + .55, 62, .5, .5); colpo(CADE, 70, .4, .25)
    for i in range(170): t = CADE + .55 + r.beta(2, 2.6) * 2.2; y = K[r.integers(14)]; a = int(sr * t); x[a:a + len(y)] += y * r.uniform(.02, .07)
    e = np.zeros_like(x)                                 # eco della stazione
    for dl, g in ((.043, .22), (.071, .17), (.113, .12), (.167, .08), (.241, .05)): k = int(sr * dl); e[k:] += x[:-k] * g
    e = sosfilt(butter(1, 2600, 'low', fs=sr, output='sos'), e); x = np.tanh((x + e) * 1.1); o = f'{TMP}/suoni.wav'; f = wave.open(o, 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(np.int16(np.clip(x, -1, 1) * 32000).tobytes()); f.close(); return o
def annuncio():                                          # din-don-dan della stazione all'inizio
    sr = 48000; x = np.zeros(int(sr * 3)); 
    for t, f in ((0, 659.3), (.38, 523.3), (.76, 392.0)): n = int(sr * 1.5); q = np.arange(n) / sr; a = int(sr * t); x[a:a + n] += (np.sin(2 * np.pi * f * q) + .35 * np.sin(4 * np.pi * f * q) + .12 * np.sin(6 * np.pi * f * q)) * np.exp(-q * 3.2) * np.minimum(q * 200, 1) * .13
    o = f'{TMP}/dindon.wav'; f = wave.open(o, 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(np.int16(x * 32000).tobytes()); f.close(); return o
def audio(mus, vol=.24):
    f = [f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,adelay={int(A[j + 1] * 1000)}:all=1[b{j}]' for j in range(9)]; f.append(''.join(f'[b{j}]' for j in range(9)) + f'amix=inputs=9:normalize=0:duration=longest,loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,apad,atrim=0:{FINE},asplit=3[v][s1][s2]')
    f += [f'[9:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{FINE},volume={vol},afade=t=in:d=1.5,afade=t=out:st={FINE - 3}:d=3[m0]', '[m0][s1]sidechaincompress=threshold=0.02:ratio=4:attack=100:release=900[m]', '[10:a]aformat=channel_layouts=stereo[k0]', '[k0][s2]sidechaincompress=threshold=0.012:ratio=6:attack=15:release=250[k]', '[11:a]aformat=channel_layouts=stereo,adelay=350:all=1[dd]', '[v][m][k][dd]amix=inputs=4:normalize=0:duration=first,alimiter=limit=0.8:level=disabled[o]']
    o = P('output', 'Video_bilancio_2027_tabellone.mp4'); I = sum((['-i', P('voce', f'v{j}.mp3')] for j in range(1, 10)), []); subprocess.run(['ffmpeg', '-v', 'error', '-y', *I, '-stream_loop', '-1', '-i', mus, '-i', suoni(), '-i', annuncio(), '-i', f'{TMP}/muto.mp4', '-filter_complex', ';'.join(f), '-map', '12:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-t', str(FINE), o], check=True)
    r = subprocess.run(['ffmpeg', '-i', o, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(o, os.path.getsize(o) // 10**6, 'MB', re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1], re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1])
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'anteprima':
        m = Motore()
        for t in map(float, a[1:]): Image.fromarray(fr(m, t)).resize((540, 960), Image.LANCZOS).save(f'{TMP}/a_{t:06.2f}.jpg', quality=88)
    elif a and a[0] == 'audio': audio(a[1])
    else:
        N = int(FINE * FPS); k = 32; st = [round(N * i / k) for i in range(k + 1)]
        with Pool(4) as p: out = p.map(pezzo, [(i, st[i], st[i + 1]) for i in range(k)], 1)
        open(f'{TMP}/l.txt', 'w').write(''.join(f"file '{o}'\n" for o in out)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/l.txt', '-c', 'copy', f'{TMP}/muto.mp4'], check=True)
