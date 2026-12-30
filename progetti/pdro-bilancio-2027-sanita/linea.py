"""«Una linea sola»: legge di bilancio 2027 e sanita pubblica. Un tracciato cardiaco disegna tutto senza staccarsi. Tutto in codice, 9:16.
python3 linea.py anteprima t.. | (niente) = tutto | audio musica"""
import os, sys, math, re, subprocess, wave
from multiprocessing import Pool
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
import tab
from tab import T, A, FINE, TARGA, FT, ease, DUR
cv2.setNumThreads(1)
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a); TMP = '/dev/shm/lin/lavoro'; W, H, FPS = 1080, 1920, 30
VE, VS, RO, OR, CE, CARTA, PELLE, MENTA = (0, 126, 74), (0, 60, 37), (206, 16, 48), (244, 190, 66), (150, 208, 222), (251, 248, 239), (240, 196, 160), (178, 222, 196)
BASE, PASSO = 1455, 1500
molla = lambda u: 0 if u <= 0 else 1 - math.exp(-7 * u) * math.cos(11 * u)
# ================= tratto unico =================
class Via:
    def __init__(s): s.p = [(0., 0.)]
    def L(s, *q): s.p += [(float(x), float(y)) for x, y in q]; return s
    def C(s, a, b, c, n=40):
        p = np.array([s.p[-1], a, b, c], float); t = np.linspace(0, 1, n)[1:, None]; s.p += [tuple(v) for v in (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t * t * p[2] + t ** 3 * p[3]]; return s
    def R(s, cx, cy, r, a, b, ry=None, n=90): s.p += [(cx + r * math.cos(math.radians(v)), cy + (ry or r) * math.sin(math.radians(v))) for v in np.linspace(a, b, n)]; return s
    def S(s, *q):                                           # curva morbida per i punti
        p = [s.p[-1]] + list(q); p = np.array([p[0]] + p + [p[-1]], float)
        for i in range(1, len(p) - 2):
            t = np.linspace(0, 1, 22)[1:, None]; a, b, c, d = p[i - 1:i + 3]; s.p += [tuple(v) for v in .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3)]
        return s
def cuore(): return Via().L((540, 0)).C((330, -150), (150, -300), (190, -450)).C((225, -590), (480, -610), (540, -430)).C((600, -610), (855, -590), (890, -450)).C((930, -300), (750, -150), (540, 0)).L((1080, 0))
def sette(): return Via().L((430, 0), (620, -450), (330, -450), (330, -590), (790, -590), (790, -470), (580, 0), (1080, 0))
def moneta(): return Via().L((540, 0)).R(540, -290, 290, 90, -72).L((540, -290)).L((540 + 290 * math.cos(math.radians(18)), -290 - 290 * math.sin(math.radians(18)))).R(540, -290, 290, -18, -270, n=130).L((1080, 0))
def maiale(): return Via().L((330, 0), (325, -110)).S((235, -190), (205, -300), (250, -420), (380, -505), (540, -525), (640, -505)).S((665, -590), (735, -560), (745, -465)).S((790, -420), (800, -390)).L((875, -385), (875, -270), (800, -262)).S((770, -190), (725, -120)).L((720, 0), (625, 0), (620, -85)).S((520, -68), (430, -85)).L((425, 0), (1080, 0))
def ambulanza(): return Via().L((120, 0), (120, -85), (120, -450), (430, -450), (445, -515), (545, -515), (560, -450), (690, -450)).S((790, -430), (850, -330), (880, -250)).S((940, -230), (965, -190)).L((965, -85), (870, -85)).R(790, -80, 80, 0, -540).L((400, -85)).R(300, -80, 80, 0, -540).L((120, -85), (120, 0), (1080, 0))
def orologio(): return Via().L((540, 0)).R(540, -290, 290, 90, -270, n=140).L((1080, 0))
def letto(): return Via().L((130, 0), (130, -430), (180, -430), (180, -190)).S((230, -265), (330, -275), (385, -205)).S((430, -300), (560, -345), (720, -320), (850, -270), (890, -200)).L((890, -300), (945, -300), (945, 0), (1080, 0))
def ponte(): return Via().L((90, 0), (90, -360)).S((190, -200), (330, -130), (470, -200), (570, -360)).L((570, 0), (90, 0), (660, 0), (660, -400), (760, -400), (760, -540), (900, -540), (900, -400), (1010, -400), (1010, 0), (1080, 0))
def culla(): return Via().L((110, 0)).S((160, -40), (185, -105)).S((340, -20), (540, 0), (740, -20), (895, -105)).L((800, -190), (850, -400), (230, -400)).S((215, -540), (330, -610), (450, -560), (490, -400)).L((230, -400), (280, -190), (800, -190), (895, -105)).S((925, -40), (970, 0)).L((1080, 0))
def scala(): return Via().L((150, 0), (150, -150), (410, -150), (410, -300), (670, -300), (670, -450), (930, -450), (930, 0), (1080, 0))
def clessidra(): return Via().L((350, 0), (350, -45), (385, -45)).C((385, -220), (520, -240), (522, -310)).C((520, -380), (385, -400), (385, -575)).L((350, -575), (350, -620), (730, -620), (730, -575), (695, -575)).C((695, -400), (560, -380), (558, -310)).C((560, -240), (695, -220), (695, -45)).L((730, -45), (730, 0), (1080, 0))
def discesa(): return Via().L((70, 0), (70, -480), (310, -480), (310, -320), (550, -320), (550, -160), (790, -160), (790, 0), (1080, 0))
def piatto(): return Via().L((165, 0), (165, -330)).S((95, -390), (90, -450)).L((90, -560), (90, -430), (140, -410), (152, -560), (165, -410), (178, -560), (190, -410), (240, -430), (240, -560), (240, -450)).S((235, -390), (190, -330)).L((190, 0), (540, 0)).R(540, -275, 255, 90, -270, ry=275, n=130).L((880, 0), (880, -570)).S((960, -500), (965, -350), (915, -280)).L((915, 0), (1080, 0))
def contratto(): return Via().L((290, 0), (290, -600), (680, -600), (790, -490), (680, -490), (680, -600), (790, -490), (790, 0), (1080, 0))
def piatta(): return Via().L((1080, 0))
PERS = (205, 375, 705, 875)
def tavolo():
    v = Via().L((100, 0), (100, -210))
    for i, c in enumerate(PERS): v.L((c - 78, -210)).S((c - 66, -300), (c - 22, -330)).R(c, -392, 58, 110, 430, n=50).S((c + 66, -300), (c + 78, -210))
    return v.L((980, -210), (980, 0), (1080, 0))
def fumetto(): return Via().L((300, 0), (390, -130), (260, -130)).S((180, -160), (160, -240)).L((160, -430)).S((180, -510), (260, -540)).L((820, -540)).S((900, -510), (920, -430)).L((920, -240)).S((900, -160), (820, -130)).L((500, -130), (300, 0), (1080, 0))
# ================= colori che riempiono (dietro la linea) =================
def disco(cx, cy, r, a=0, b=360, ry=None, fetta=False): p = [(cx + r * math.cos(math.radians(v)), cy + (ry or r) * math.sin(math.radians(v))) for v in np.linspace(a, b, 60)]; return p + ([(cx, cy)] if fetta else [])
def sposta(p, dx, dy): return [(x + dx, y + dy) for x, y in p]
def cresce(p, k, c=None): c = c or np.mean(p, 0); return [(c[0] + (x - c[0]) * k, c[1] + (y - c[1]) * k) for x, y in p]
croce = lambda x, y, r: [(x - r / 3, y - r), (x + r / 3, y - r), (x + r / 3, y - r / 3), (x + r, y - r / 3), (x + r, y + r / 3), (x + r / 3, y + r / 3), (x + r / 3, y + r), (x - r / 3, y + r), (x - r / 3, y + r / 3), (x - r, y + r / 3), (x - r, y - r / 3), (x - r / 3, y - r / 3)]
rett = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
def forma(f): return f().p
SF = (16, 14)                                              # fuori registro, come una stampa
F = {}                                                     # nome -> (u dal completamento, t assoluto) -> [(colore, poligono)]
def reg(n): return lambda f: F.setdefault(n, f)
@reg('cuore')
def _(u, t): k = molla(u) * (1 + .045 * max(0, math.sin(t * 2 * math.pi * 1.15)) ** 8); return [(RO, sposta(cresce(forma(cuore)[1:-1], k, (540, -300)), *SF))]
@reg('sette')
def _(u, t): return [(OR, sposta(cresce(forma(sette)[1:-1], molla(u)), *SF))]
@reg('moneta')
def _(u, t): k = molla(u); o = 46 * ease((t - T(2, 4.6)) / .5) + 6 * math.sin(t * 2.4) * ease((t - T(2, 5)) / .6); return [(OR, sposta(cresce(disco(540, -290, 290, -18, 288, fetta=True), k, (540, -290)), *SF)), (RO, sposta(cresce(disco(540, -290, 290, -72, -18, fetta=True), k, (540, -290)), 16 + o, 14 - o))]
@reg('maiale')
def _(u, t):
    o = [((246, 178, 176), sposta(cresce(forma(maiale)[2:-2], molla(u), (540, -290)), *SF)), (VS, disco(745, -400, 12))]
    for j in range(6):
        q = (u - .5 - j * .55) / .75
        if 0 < q < 1: o.insert(0, (OR, disco(480, -760 + 250 * q * q, 44)))
    return o + [(VS, rett(420, -505, 545, -495))]
@reg('ambulanza')
def _(u, t):
    k = molla(u); l = int(t * 5) % 2; g = [(MENTA, sposta(rett(120, -230, 965, -85), *SF)), (CE, sposta([(690, -400), (775, -390), (840, -260), (690, -260)], 6, 4)), (RO, cresce(croce(390, -325, 82), k)), (RO if l else OR, sposta(rett(440, -515, 550, -450), 5, 3)), (VS, disco(790, -80, 32)), (VS, disco(300, -80, 32))]
    for i in range(3): x = 60 - (t * 260 + i * 60) % 130; g.append((MENTA, rett(x - 60, -330 + i * 90, x + 10, -322 + i * 90)))
    return g if u > 0 else []
@reg('orologio')
def _(u, t):
    k = molla(u); o = [(MENTA, sposta(cresce(disco(540, -290, 290), k), *SF))]; h = (t - T(4, 1)) * 1.6
    for j in range(12): a = j * math.pi / 6; o.append((VS, disco(540 + 235 * math.cos(a), -290 + 235 * math.sin(a), 13 if j % 3 == 0 else 7)))
    for a, l, w, c in ((h / 12 - 1.2, 135, 13, VS), (h - 1.57, 200, 9, RO)):
        d = np.array([math.cos(a), math.sin(a)]); n = np.array([-d[1], d[0]]) * w; b = np.array([540, -290.]); o.append((c, [b - n, b + n, b + n * .5 + d * l, b - n * .5 + d * l]))
    return o + [(VS, disco(540, -290, 24))] if u > 0 else []
@reg('letto')
def _(u, t):
    k = molla(u); r = 7 * math.sin(t * 2.2); m = [q for q in forma(letto) if 380 <= q[0] <= 890 and q[1] <= -200 and q[1] > -346]; m = [(x, y + r * math.sin((x - 380) / 510 * math.pi)) for x, y in m]
    return [(OR, cresce(disco(800, -560, 80), k)), (CARTA, disco(765, -585, 70)), (MENTA, sposta(m + [(890, -110), (380, -110)], *SF)), (PELLE, disco(300, -245, 50)), (OR, sposta(rett(180, -110, 890, -60), 8, 8))] if u > 0 else []
@reg('ponte')
def _(u, t):
    o = [(MENTA, sposta(rett(660, -400, 1010, 0), *SF)), (RO, croce(830, -470, 44)), (VE, rett(790, -130, 880, 0))]; o += [(OR, rett(x, y, x + 46, y + 56)) for x in (690, 935) for y in (-340, -240)]
    q = [(90, 60)] + [(x, 34 + 9 * math.sin(x / 26 + t * 3)) for x in range(90, 640, 10)] + [(640, 110), (90, 110)]; o.append((CE, q))
    for j in range(5):
        x = 100 + ((t - T(5, 2)) * 85 - j * 112)
        if 100 < x < 800: b = abs(math.sin(t * 7 + j)) * 7; c = (VE, RO, OR, VE, (60, 120, 190))[j]; o += [(c, [(x - 17, -b), (x + 17, -b), (x + 13, -62 - b), (x - 13, -62 - b)]), (PELLE, disco(x, -82 - b, 19))]
    return o if u > 0 else []
@reg('culla')
def _(u, t):
    r = 8 * math.sin(t * 1.9); o = [(PELLE, disco(345 + r, -430, 62)), (MENTA, sposta([(230, -400), (850, -400), (800, -190), (280, -190)], *SF)), (OR, sposta([(480, -400), (850, -400), (835, -330), (490, -335)], r, 0))]
    for j, (x, y) in enumerate(((640, -610), (800, -520), (930, -640))): s = 26 + 8 * math.sin(t * 3 + j * 2); o.append((OR, [(x + (s if i % 2 == 0 else s * .4) * math.cos(i * math.pi / 5 - 1.57), y + (s if i % 2 == 0 else s * .4) * math.sin(i * math.pi / 5 - 1.57)) for i in range(10)]))
    return o if u > 0 else []
@reg('scala')
def _(u, t): return [(c, sposta(rett(x, -h * molla(t - q), x + 260, 0), *SF)) for x, h, q, c in ((150, 150, T(6, 6.2), MENTA), (410, 300, T(6, 7.9), (104, 190, 144)), (670, 450, T(6, 9.3), VE)) if t > q]
@reg('clessidra')
def _(u, t):
    q = min(max((t - T(7, .6)) / 5.2, 0), 1); wd = lambda y: 18 + 150 * min(abs(y + 310) / 230, 1) ** 1.5; a = -310 - 215 * (1 - q); s = [(540 - wd(y), y) for y in np.linspace(a, -310, 20)] + [(540 + wd(y), y) for y in np.linspace(-310, a, 20)]
    b = -52 - 165 * q; g = [(540 - wd(y) * min(1, .25 + q + (y + 52 + 165) / 165 * .5), y) for y in np.linspace(b, -52, 20)] + [(540 + wd(y) * min(1, .25 + q + (y + 52 + 165) / 165 * .5), y) for y in np.linspace(-52, b, 20)]
    return ([(OR, s), (OR, g)] + ([(OR, rett(536, -312, 544, -52))] if q < 1 else [])) if u > 0 else []
@reg('discesa')
def _(u, t):
    o = [(c, sposta(rett(x, -h * molla(t - q), x + 240, 0), *SF)) for x, h, q, c in ((70, 480, T(7, 6.0), RO), (310, 320, T(7, 8.3), OR), (550, 160, T(7, 10.0), MENTA)) if t > q]; k = molla(t - T(7, 12.2))
    if t > T(7, 12.2): o += [(OR, disco(925, -190 * k, 72))] + [(OR, [(925 + r * math.cos(a + d), -190 * k + r * math.sin(a + d)) for r, d in ((92, -.09), (128 + 8 * math.sin(t * 4 + j), 0), (92, .09))]) for j in range(10) for a in [j * math.pi / 5 + t * .4]]
    return o
@reg('piatto')
def _(u, t): k = molla(u); return [((255, 255, 255), sposta(cresce(disco(540, -275, 255, ry=275), k), *SF)), ((242, 226, 214), cresce(disco(540, -275, 185, ry=200), k)), (RO, cresce(disco(530, -285, 118), k)), (OR, cresce(disco(500, -315, 46), k)), (VE, cresce(disco(585, -235, 34), k))] if u > 0 else []
@reg('contratto')
def _(u, t): return [((255, 255, 255), sposta([(290, 0), (290, -600), (680, -600), (790, -490), (790, 0)], *SF))] + [((206, 206, 198), rett(345, -400 + j * 52, 345 + w * ease((u - j * .1) / .4), -386 + j * 52)) for j, w in enumerate((385, 340, 385, 300, 370)) if u > j * .1] if u > 0 else []
@reg('tavolo')
def _(u, t):
    C = (VE, OR, RO, (60, 120, 190)); o = [(MENTA, sposta(rett(100, -210, 980, 0), *SF))]
    for j, c in enumerate(PERS): k = molla(u - j * .12); o += [(PELLE, sposta(cresce(disco(c, -392, 58), k), 8, 6)), (C[j], sposta([(c - 78, -210), (c - 60, -210 - 95 * k), (c - 20, -210 - 118 * k), (c + 20, -210 - 118 * k), (c + 60, -210 - 95 * k), (c + 78, -210)], 8, 6))]
    b = 1 + .05 * math.sin(t * 5); return o + [((222, 238, 226), cresce(rett(474, -430, 606, -210), b, (540, -210))), (VE, cresce(rett(490, -412, 590, -232), b, (540, -210)))] if u > 0 else []
@reg('fumetto')
def _(u, t): return [(MENTA, sposta(cresce([q for q in forma(fumetto)[2:-1]], molla(u), (540, -330)), *SF))] + [(VE, disco(400 + j * 140, -335 - 22 * max(0, math.sin(t * 5 - j * .9)), 34)) for j in range(3)] if u > 0 else []
@reg('piatta')
def _(u, t): return []
# scritte dentro i disegni: (testo, x, y, corpo, colore, quando)
D = {'moneta': [('€', 440, -260, 250, VS, 0), ('15%', 704, -436, 76, (255, 255, 255), 0)], 'scala': [('+1', 280, -75, 96, VS, T(6, 6.3)), ('+2', 540, -150, 130, VS, T(6, 8.0)), ('+3', 800, -225, 170, (255, 255, 255), T(6, 9.4)), ('1° figlio', 280, 45, 46, VS, T(6, 6.3)), ('2° figlio', 540, 45, 46, VS, T(6, 8.0)), ('dal 3°', 800, 45, 46, VS, T(6, 9.4))],
     'discesa': [('9', 190, -250, 230, (255, 255, 255), T(7, 6.2)), ('6', 430, -165, 200, VS, T(7, 8.5)), ('3', 670, -82, 140, VS, T(7, 10.2)), ('0', 925, -40, 0, VS, 0), ('2027', 190, 48, 60, VS, T(7, 6.0)), ('2028', 430, 48, 60, VS, T(7, 8.3)), ('2029', 670, 48, 60, VS, T(7, 10.0)), ('2030', 925, 48, 60, VS, T(7, 12.2))],
     'contratto': [('CONTRATTO', 480, -500, 76, VS, 0)], 'tavolo': [('TU', 540, -322, 84, (255, 255, 255), 0)], 'letto': [('z', 420, -400, 80, VE, 0), ('z', 490, -480, 110, VE, .3), ('z', 580, -580, 140, VE, .6)], 'sette': []}
# ================= tappe: nome, disegno, arrivo, durata del tratto, numero, comma, testi =================
S_ = [('piatta', piatta, .3, .8, 0, '', [(.7, ['1Legge', '1di bilancio 2027']), (T(1, 2.0), ['1Legge', '1di bilancio 2027', '3Centinaia di pagine'])]),
      ('cuore', cuore, T(1, 3.5), 1.7, 0, '', [(T(1, 3.7), ['2Se lavori nella', '1sanità pubblica'])]), ('sette', sette, T(1, 6.5), 1.1, 0, '', [(T(1, 6.3), ['2Le cose che ti toccano', '1davvero sono sette'])]),
      ('moneta', moneta, T(2, -.4), 2.3, 1, '291', [(T(2, -.5), ['1Salario accessorio']), (T(2, 4.0), ['1Salario accessorio', '2Tasse al 15% su 800 euro']), (T(2, 8.2), ['1Salario accessorio', '2Reddito fino a 50.000 euro'])]),
      ('maiale', maiale, T(2, 11.0), 2.0, 1, '291', [(T(2, 11.0), ['2Risparmi', '4da 64 a 144 €', '2l’anno']), (T(2, 15.4), ['2Risparmi', '4da 64 a 144 €', '3È una conferma, non un aumento'])]),
      ('ambulanza', ambulanza, T(3, -.4), 2.6, 2, '347', [(T(3, -.5), ['1Pronto soccorso']), (T(3, 4.3), ['1Pronto soccorso', '4+266 milioni', '2l’anno per il comparto']), (T(3, 8.0), ['1Quanto a testa?', '2Lo decidono i contratti'])]),
      ('orologio', orologio, T(4, -.4), 1.7, 3, '345', [(T(4, -.5), ['1Prestazioni', '1aggiuntive']), (T(4, 4.0), ['1Prestazioni aggiuntive', '4fino a +87 milioni', '2nel 2027']), (T(4, 8.2), ['1Le Regioni possono', '5Non devono'])]),
      ('letto', letto, T(4, 10.3), 1.6, 3, '345', [(T(4, 10.4), ['1I riposi', '2non si toccano'])]),
      ('ponte', ponte, T(5, -.3), 2.6, 4, '356', [(T(5, -.4), ['1Precari']), (T(5, 1.9), ['1Precari', '2Stabilizzazioni', '2e concorsi riservati']), (T(5, 5.0), ['1Precari', '2Prorogati fino al', '431.12.2027']), (T(5, 8.4), ['1Vale anche per gli', '2operatori socio sanitari'])]),
      ('culla', culla, T(6, -.3), 2.6, 5, '267', [(T(6, -.4), ['1Famiglia']), (T(6, 2.0), ['1Famiglia', '2Congedo parentale all’80%', '4più lungo'])]),
      ('scala', scala, T(6, 5.2), 1.2, 5, '267', [(T(6, 5.3), ['1Mesi in più']), (T(6, 10.4), ['1Mesi in più', '2se la maternità finisce', '4dopo il 31.12.2026'])]),
      ('clessidra', clessidra, T(7, -.3), 2.2, 6, '207', [(T(7, -.4), ['1Liquidazione']), (T(7, 2.4), ['1Liquidazione', '2Pensione per limiti di età'])]),
      ('discesa', discesa, T(7, 5.7), 1.2, 6, '207', [(T(7, 5.7), ['1Mesi di attesa']), (T(7, 12.2), ['1Mesi di attesa', '4dal 2030 nessuno'])]),
      ('piatto', piatto, T(8, .2), 2.7, 7, '340', [(T(8, -.4), ['5Quella che', '5non ci piace']), (T(8, 2.9), ['5Mensa', '5e buoni pasto']), (T(8, 5.3), ['5Mensa e buoni pasto', '2Dal 1° marzo le regole', '2dei contratti non valgono più']), (T(8, 8.5), ['5Mensa e buoni pasto', '2Decide ogni azienda', '2con le risorse che ha'])]),
      ('contratto', contratto, T(8, 11.4), 1.6, 7, '340', [(T(8, 11.6), ['1Non spariscono', '1da soli']), (T(8, 14.1), ['1Ma un diritto', '2scritto nel contratto']), (T(8, 15.9), ['1Ma un diritto', '2diventa una scelta'])]),
      ('piatta', piatta, T(8, 18.0), 3.0, 7, '340', [(T(8, 18.1), ['2Per la CISL FP è', '5un’invasione', '5di campo'])]),
      ('tavolo', tavolo, T(9, -.5), 2.4, 0, '', [(T(9, 1.4), ['1Conta chi si siede', '1a quel tavolo'])]),
      ('fumetto', fumetto, T(9, 4.1), 1.4, 0, '', [(T(9, 4.4), ['1Hai un dubbio?', '2Busta paga']), (T(9, 5.5), ['1Hai un dubbio?', '2Busta paga, contratto']), (T(9, 6.9), ['1Hai un dubbio?', '2Busta paga, contratto, mensa']), (T(9, 7.9), ['4Scrivici'])]),
      ('piatta', piatta, TARGA + .1, 1.5, 0, '', [])]
STAMPO = T(8, 16.3)
def battito(x, k=1): return [(x - 95, 0), (x - 70, -26 * k), (x - 45, 0), (x - 22, 0), (x - 10, 34 * k), (x + 14, -250 * k), (x + 38, 92 * k), (x + 52, 0), (x + 90, 0), (x + 120, -44 * k), (x + 150, 0)]
def costruisci():
    pts, key, bat, tr = [(-1300., 0.)], [], [], 0
    pts += [(-700., 0.)] + battito(-420)
    def lung(p): p = np.array(p); return float(np.hypot(*np.diff(p, axis=0).T).sum())
    key.append((-1., lung([(-1300, 0), (-1000, 0)])))
    for i, (n, f, t, d, *_r) in enumerate(S_):
        x = i * PASSO
        if n == 'piatta' and i == 0: loc = [(0, 0)] + battito(330, .8) + battito(760, 1.1) + [(1080, 0)]
        elif n == 'piatta' and i == len(S_) - 1: loc = [(0, 0)] + battito(250, .7) + battito(560, .9) + battito(870, .7) + [(1080, 0)]
        else: loc = f().p
        pts.append((x, 0.)); key.append((t, lung(pts))); pts += [(x + a, b) for a, b in loc]; key.append((t + d, lung(pts)))
        if i + 1 < len(S_) and S_[i + 1][0] != 'piatta' and i != 13 and n != 'piatta' or i in (0, 15): pts += [(x + a, b) for a, b in battito(1080 + (PASSO - 1080) / 2, .9 if i < 12 else .55)]
        if i == 17: pts += [(x + a, b) for a, b in battito(1290, .9)]
    p = np.array(pts); se = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); n = int(se[-1] / 5); s = np.linspace(0, se[-1], n); q = np.stack([np.interp(s, se, p[:, 0]), np.interp(s, se, p[:, 1])], 1); return q, s, key
Pt, Sl, KEY = costruisci()
def penna(t):
    """lunghezza disegnata: il tratto fra una tappa e l'altra si percorre in ~1 s prima dell'arrivo"""
    for i in range(0, len(KEY) - 1):
        (a, sa), (b, sb) = KEY[i], KEY[i + 1]
        if t < b or i == len(KEY) - 2:
            tratto = i % 2 == 1
            if tratto: q = min(max((t - a) / (b - a), 0), 1); return sa + (sb - sa) * (q * .35 + .65 * ease(q))
            g = max(a, b - 1.15); q = min(max((t - g) / max(b - g, .01), 0), 1); return sa + (sb - sa) * (q * .5 + .5 * ease(q))
    return KEY[-1][1]
def camera(t):
    x = 0.
    for i in range(1, len(S_)): b = S_[i][2]; x += PASSO * ease((t - (b - 1.05)) / 1.25)
    return x
def rossa(x): return 12.75 * PASSO < x < 15.9 * PASSO
_c = {}
def testo(s, px, col, f='BarlowCondensed-ExtraBold.ttf'):
    k = (s, px, col, f)
    if k not in _c: ft = FT(px, f); b = ft.getbbox(s); im = Image.new('RGBA', (b[2] + 8, int(px * 1.25)), (*col, 0)); ImageDraw.Draw(im).text((2, 0), s, font=ft, fill=(*col, 255)); _c[k] = im
    return _c[k]
ST = {'1': (118, VS), '2': (72, VS), '3': (58, (70, 104, 86)), '4': (132, VE), '5': (118, RO)}
def righe(L, blocco, x0, t, t0, t1):
    y = 1370 - 640 - 24; R = []
    for r in blocco:
        px, col = ST[r[0]]; s = r[1:]; im = testo(s, px, col)
        while im.width > 960: px -= 3; im = testo(s, px, col)
        R.append((im, int(px * 1.06)))
    alt = sum(h for _, h in R); y = 290 + max(0, (480 - alt) // 2)
    for j, (im, h) in enumerate(R):
        k = 1 - (1 - min(max((t - t0 - j * .09) / .38, 0), 1)) ** 3; v = 1 - ease((t - t1 + .16) / .16) if t1 < 900 else 1
        if k > 0 and v > 0:
            dy = int((1 - k) * h); c = im.crop((0, 0, im.width, max(1, min(im.height, h - dy + 8))))
            if v < 1: c = c.copy(); c.putalpha(c.getchannel('A').point(lambda a: int(a * v)))
            X = int(x0 + 60)
            if X < W and X + c.width > 0: L.paste(c, (X, y + dy), c)
        y += h
def griglia(cx, r):
    col = np.array(CARTA) * (1 - r) + np.array((253, 238, 234)) * r; a = np.empty((H, W, 3), np.float32); a[:] = col; g1 = np.array((226, 238, 226)) * (1 - r) + np.array((248, 216, 210)) * r; g2 = np.array((196, 222, 204)) * (1 - r) + np.array((240, 178, 172)) * r
    for st, g, w in ((36, g1, 1), (180, g2, 2)):
        o = -cx % st
        for x in np.arange(o, W, st): x = int(x); a[:, x:x + w] = g
        for y in range(BASE % st, H, st): a[y:y + w] = g
    return a
def fr(t):
    global BASE; BASE = 1455 + int(300 * ease((t - TARGA) / .7)); cx = camera(t) ; r = ease((t - T(8, -1.0)) / .8) * ease((T(9, -.4) - t) / .8); B = np.uint8(np.clip(griglia(cx, r), 0, 255)).copy(); s = penna(t); n = int(np.searchsorted(Sl, s))
    vis = [i for i in range(len(S_)) if -1200 < i * PASSO - cx < W + 100]
    M = lambda p, i: np.int32((np.array(p, float) + (i * PASSO - cx, BASE)) * 16)
    for i in vis:                                            # colori
        nome, f, ta, d, *_ = S_[i]
        for c, p in F[nome](t - ta - d * .72, t):
            if len(p) > 2: cv2.fillPoly(B, [M(p, i)], tuple(int(v) for v in c), cv2.LINE_AA, 4)
    # la linea, con un tremolio leggero come una mano vera
    b = int(t * 7) % 4; idx = np.arange(max(0, np.searchsorted(Sl, 0)), n + 1); q = Pt[:n + 1]; m = (q[:, 0] > cx - 200) & (q[:, 0] < cx + W + 200); ii = np.nonzero(m)[0]
    if len(ii) > 1:
        a, z = ii[0], ii[-1] + 1; p = q[a:z].copy(); j = np.arange(a, z); p[:, 0] += 1.5 * np.sin(j * .21 + b * 1.9) ; p[:, 1] += 1.5 * np.sin(j * .17 + b * 2.7 + 1); w = (p - (cx, -BASE)); w = np.int32(w * 16); red = np.array([rossa(v) for v in p[:, 0]]); st = 0
        for k in range(1, len(red) + 1):
            if k == len(red) or red[k] != red[st]:
                cv2.polylines(B, [w[st:min(k + 1, len(red))]], False, RO if red[st] else VS, 13, cv2.LINE_AA, 4); st = k
        tip = w[-1]; col = RO if red[-1] else VE; K = B.copy(); cv2.circle(K, tuple(int(v) for v in tip), int((46 + 10 * math.sin(t * 9)) * 16), col, -1, cv2.LINE_AA, 4); B = cv2.addWeighted(K, .22, B, .78, 0); cv2.circle(B, tuple(int(v) for v in tip), 19 * 16, col, -1, cv2.LINE_AA, 4); cv2.circle(B, tuple(int(v) for v in tip), 7 * 16, (255, 255, 255), -1, cv2.LINE_AA, 4)
    L = Image.fromarray(B)
    for i in vis:
        nome, f, ta, d, num, com, tx = S_[i]; x0 = i * PASSO - cx; u = t - ta - d * .75
        for s_, x, y, px, c, q in D.get(nome, []):
            if px and (u > q if q < 2 else t > q):
                k = molla(u - q if q < 2 else t - q); im = testo(s_, px, c); z = max(.05, k); im = im.resize((max(1, int(im.width * z)), max(1, int(im.height * z))), Image.LANCZOS) if abs(z - 1) > .01 else im; dy = 8 * math.sin(t * 2 + x) if s_ == 'z' else 0; L.paste(im, (int(x0 + x - im.width / 2), int(BASE + y + dy - im.height * .5)), im)
        for j, (t0, bl) in enumerate(tx):
            t1 = tx[j + 1][0] if j + 1 < len(tx) else 999
            if t0 <= t < t1:
                prev = tx[j - 1][1] if j else []             # le righe gia presenti non si rianimano
                fermo = len([1 for a, b_ in zip(prev, bl) if a == b_]); stab = bl[:fermo] == prev[:fermo] and fermo
                if stab: righe_misto(L, bl, fermo, x0, t, t0)
                else: righe(L, bl, x0, t, t0, 999)
        if com and t > ta - .3 and nome not in ('scala', 'discesa'): im = testo('Comma ' + com, 48, RO if rossa(i * PASSO + 500) else (70, 104, 86), 'BarlowCondensed-Bold.ttf'); L.paste(im, (int(x0 + 60), BASE + 122), im)
        elif com and t > ta: im = testo('Comma ' + com, 48, (70, 104, 86), 'BarlowCondensed-Bold.ttf'); L.paste(im, (int(x0 + 60), BASE + 122), im)
        if nome == 'contratto' and t > STAMPO:
            k = 1 + 1.6 * (1 - ease((t - STAMPO) / .14)); g = Image.new('RGBA', (700, 190), (0, 0, 0, 0)); e = ImageDraw.Draw(g); e.rounded_rectangle((8, 8, 692, 182), 18, fill=(255, 246, 244, 235), outline=(*RO, 255), width=11); e.text((350, 92), 'Scelta dell’azienda', font=FT(98), fill=(*RO, 255), anchor='mm'); g = g.resize((int(640 * k), int(174 * k)), Image.LANCZOS).rotate(9, expand=True, resample=Image.BICUBIC); L.paste(g, (int(x0 + 540 - g.width / 2), int(BASE - 230 - g.height / 2)), g)
    # testata: logo e battiti contati
    d = ImageDraw.Draw(L); num = max([S_[i][4] for i in range(len(S_)) if t >= S_[i][2] - .4] or [0]); fine = t > TARGA - .2
    if not fine and num:
        for j in range(7):
            x, y = 96 + j * 74, 176; on = j < num; c = RO if j == 6 else VE; e = 27 + (5 * math.exp(-4 * (t - T(num + 1, -.5))) if j == num - 1 and t > T(num + 1, -.5) else 0); d.ellipse((x - e, y - e, x + e, y + e), fill=c if on else CARTA, outline=c if on else (176, 200, 184), width=4); f = FT(38); d.text((x, y - 2), str(j + 1), font=f, fill=(255, 255, 255) if on else (150, 176, 160), anchor='mm')
    if t < TARGA + .6:
        if 'lo' not in _c: l = Image.open(P('logo.png')).convert('RGBA'); _c['lo'] = l.resize((230, round(l.height * 230 / l.width)), Image.LANCZOS)
        l = _c['lo']; L.paste(l, (W - 60 - l.width, 176 - l.height // 2), l)
    if t > TARGA:
        q = min((t - TARGA) / .7, 1); y = int(1960 - (1960 - 320) * (1 - (1 - q) ** 3)); im, sh = tab.targa(); L.paste((90, 110, 98), (0, y - 40), sh.point(lambda v: v // 2)); L.paste(im, (40, y), im)
    G = np.asarray(L).astype(np.float32)
    if t > TARGA: G[180:530] = G[180:530]
    u = t - STAMPO - .12
    if 0 < u < .5: G = cv2.warpAffine(G, np.float32([[1, 0, 9 * math.exp(-9 * u) * math.sin(u * 70)], [0, 1, 9 * math.exp(-9 * u) * math.cos(u * 60)]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
    if 'gr' not in _c: g = np.random.default_rng(3); _c['gr'] = [cv2.GaussianBlur(g.normal(0, 5, (H, W)).astype(np.float32), (0, 0), .8)[..., None] for _ in range(3)]
    G += _c['gr'][int(t * 7) % 3]; v = ease((FINE - t) / .8); return np.uint8(np.clip(G * v + np.array(CARTA, np.float32) * (1 - v), 0, 255))
def righe_misto(L, bl, fermo, x0, t, t0):
    """le prime «fermo» righe restano, le nuove entrano; il blocco scivola dalla vecchia alla nuova altezza"""
    R = []
    for r in bl:
        px, col = ST[r[0]]; s = r[1:]; im = testo(s, px, col)
        while im.width > 960: px -= 3; im = testo(s, px, col)
        R.append((im, int(px * 1.06)))
    alt = sum(h for _, h in R); va = sum(h for _, h in R[:fermo]); k = ease((t - t0) / .35); y = 290 + max(0, 480 - va) / 2 * (1 - k) + max(0, 480 - alt) / 2 * k
    for j, (im, h) in enumerate(R):
        q = 1 if j < fermo else 1 - (1 - min(max((t - t0 - .1 - (j - fermo) * .09) / .38, 0), 1)) ** 3
        if q > 0: dy = int((1 - q) * h); c = im.crop((0, 0, im.width, max(1, min(im.height, h - dy + 8)))); L.paste(c, (int(x0 + 60), int(y) + dy), c)
        y += h
def pezzo(a):
    i, da, b = a; o = f'{TMP}/p_{i:02d}.mp4'; p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-threads', '1', o], stdin=subprocess.PIPE)
    for n in range(da, b): p.stdin.write(fr(n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; return o
def suoni():
    """un bip morbido a ogni picco del tracciato, il tono fisso quando la linea si appiattisce, il timbro"""
    sr = 48000; x = np.zeros(int(sr * (FINE + 1))); ts = np.arange(0, FINE, 1 / 120); yp = np.interp([penna(t) for t in ts], Sl, Pt[:, 1]); xp = np.interp([penna(t) for t in ts], Sl, Pt[:, 0])
    picchi = [float(a) for a in Pt[1:-1, 0][(Pt[1:-1, 1] < -120) & (Pt[1:-1, 1] < Pt[:-2, 1]) & (Pt[1:-1, 1] <= Pt[2:, 1])] if (a % PASSO) > 1080 or a < 1080 or a > (len(S_) - 1) * PASSO]
    def nota(t, f, d, v): n = int(sr * d); q = np.arange(n) / sr; a = int(sr * t); e = np.minimum(q * 120, 1) * np.minimum((d - q) * 60, 1); x[a:a + n] += v * e * (np.sin(2 * np.pi * f * q) + .25 * np.sin(4 * np.pi * f * q))
    nb = []
    for p in picchi:
        w = np.nonzero(xp >= p)[0]
        if len(w) and (not nb or ts[w[0]] - nb[-1] > .1): nb.append(float(ts[w[0]])); nota(nb[-1], 880, .12, .16)
    print('battiti', [round(b, 1) for b in nb]); nota(T(8, 21.45), 784, .8, .10)
    n = int(sr * .4); q = np.arange(n) / sr; a = int(sr * (STAMPO + .1)); x[a:a + n] += .5 * np.exp(-q * 16) * (np.sin(2 * np.pi * 75 * q) + .3 * np.random.default_rng(1).normal(0, 1, n) * np.exp(-q * 50))
    o = f'{TMP}/suoni.wav'; f = wave.open(o, 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(np.int16(np.clip(x, -1, 1) * 32000).tobytes()); f.close(); return o
def audio(mus, vol=.85):
    a, b = T(8, 17.9), T(9, -.7); buco = f"volume='if(between(t,{a:.2f},{b:.2f}),0,if(between(t,{a - .8:.2f},{a:.2f}),({a:.2f}-t)/.8,if(between(t,{b:.2f},{b + 1.2:.2f}),(t-{b:.2f})/1.2,1)))':eval=frame"
    f = [f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.03,adelay={int(A[j + 1] * 1000)}:all=1[b{j}]' for j in range(9)]; f.append(''.join(f'[b{j}]' for j in range(9)) + f'amix=inputs=9:normalize=0:duration=longest,loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,apad,atrim=0:{FINE},asplit=2[v][s1]')
    f += [f'[9:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{FINE},volume={vol},{buco},afade=t=in:d=1.5,afade=t=out:st={FINE - 3}:d=3[m0]', '[m0][s1]sidechaincompress=threshold=0.02:ratio=4:attack=100:release=900[m]', '[10:a]aformat=channel_layouts=stereo[k]', '[v][m][k]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.8:level=disabled[o]']
    o = P('output', 'Video_bilancio_2027_una_linea_sola.mp4'); I = sum((['-i', P('voce', f'v{j}.mp3')] for j in range(1, 10)), []); subprocess.run(['ffmpeg', '-v', 'error', '-y', *I, '-stream_loop', '-1', '-i', mus, '-i', suoni(), '-i', f'{TMP}/muto.mp4', '-filter_complex', ';'.join(f), '-map', '11:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-t', str(FINE), o], check=True)
    r = subprocess.run(['ffmpeg', '-i', o, '-vn', '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(o, os.path.getsize(o) // 10**6, 'MB', re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1], re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1])
if __name__ == '__main__':
    a = sys.argv[1:]
    if a and a[0] == 'anteprima':
        for t in map(float, a[1:]): Image.fromarray(fr(t)).resize((540, 960), Image.LANCZOS).save(f'{TMP}/a_{t:06.2f}.jpg', quality=88)
    elif a and a[0] == 'audio': audio(a[1])
    else:
        N = int(FINE * FPS); k = 32; st = [round(N * i / k) for i in range(k + 1)]
        with Pool(4) as p: out = p.map(pezzo, [(i, st[i], st[i + 1]) for i in range(k)], 1)
        open(f'{TMP}/l.txt', 'w').write(''.join(f"file '{o}'\n" for o in out)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{TMP}/l.txt', '-c', 'copy', f'{TMP}/muto.mp4'], check=True)
