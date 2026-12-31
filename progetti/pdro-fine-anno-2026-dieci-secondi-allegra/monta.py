"""«Dieci secondi», versione allegra, 31/12/2026, CISL FP Padova Rovigo, voce Luca. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
# frasi della voce: (inizio, fine, silenzio prima di dirla nel video)
FRASI = [(0, 3.12, 1.4), (3.5, 4.56, .5), (5.36, 7.5, 1.0), (7.86, 9.54, .5),
         (10.0, 10.72, 1.2), (11.12, 13.36, .5), (13.62, 14.26, 1.1), (14.62, 17.36, .5), (17.72, 19.64, .5),
         (20.02, 20.6, 1.1), (20.97, 24.75, .5), (25.08, 25.79, 1.1), (26.16, 28.68, .5), (29.0, 29.6, 1.1), (29.93, 32.7, .5), (33.0, 34.17, .55),
         (34.5, 35.18, 1.2), (35.53, 38.33, .5), (38.66, 39.33, 1.1), (39.62, 41.26, .5), (41.45, 43.05, .5), (43.39, 43.82, 1.1), (44.18, 46.98, .5), (47.38, 47.86, .55), (48.2, 48.9, .45),
         (49.28, 49.86, 1.2), (50.17, 50.82, .5), (51.15, 51.72, .45), (52.12, 55.38, .7), (55.73, 57.71, .8),
         (58.07, 58.57, 1.3), (59.07, 59.4, .7), (59.86, 61.82, 1.5), (62.26, 63.27, .6), (63.61, 64.7, .8), (65.14, 67.29, .8), (67.64, 69.64, .4), (69.94, 71.95, .7), (72.28, 76.15, .9)]
VOCE, t = [], 0
for a, b, g in FRASI: t += g; VOCE.append((a, b, round(t, 2))); t += b - a
D = round(t + 4.2); T = lambda i, p=.45: round(VOCE[i][2] - p, 2)
SCENE = [dict(t=0, clip='s1', z=(1, 1.03)), dict(t=T(4), clip='s2', z=(1, 1.04)), dict(t=T(6), img='s3', z=(1.0, 1.12), c=(.5, .3)), dict(t=T(9), clip='s4', z=(1, 1.03)), dict(t=T(11), clip='s5', z=(1, 1.03)),
         dict(t=T(13), clip='s6', z=(1, 1.03)), dict(t=T(16), clip='s7', z=(1, 1.03)), dict(t=T(18), clip='s8', z=(1, 1.04)), dict(t=T(21), clip='s9', z=(1, 1.03)), dict(t=T(25), img='s10', z=(1.0, 1.08), c=(.5, .5)),
         dict(t=T(28), img='s7', z=(1.5, 1.7), c=(.45, .18)), dict(t=T(29), clip='s10', z=(1, 1.03)), dict(t=T(30), clip='s11', z=(1, 1.04)), dict(t=T(34), img='s1', z=(1.5, 1.7), c=(.45, .62)), dict(t=T(35), clip='s12', z=(1, 1.03))]
TESTI = [dict(s='Dieci\nsecondi', px=150, it=True, w=500, y=60, da=.9, a=T(4, 1.0)), dict(s='Buon 2027', px=176, it=True, w=500, y=120, da=T(38, 0)), dict(logo=1, y=360, da=T(38, -1.6), largo=330)]
VOCE = [(max(0, round(a - .08, 2)), b, round(q - (.08 if a else 0), 2)) for a, b, q in VOCE]; VOCE[31] = (58.9, 59.7, round(VOCE[31][2] + .2, 2))  # attacchi più larghi: la dissolvenza ammorbidiva la «t» di «Tu»
F = Film(Q, D, SCENE, TESTI, logo='logo.webp')
if __name__ == '__main__': F.main(VOCE, 'm.mp3', os.environ.get('VOL', "0.7"), 'Dieci_secondi_allegra')
