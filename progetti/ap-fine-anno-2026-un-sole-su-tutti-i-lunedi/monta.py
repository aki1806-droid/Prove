"""«Un sole su tutti i lunedì», 1/1/2027, Achille Pagliaro, voce Achille-1. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
# frasi della voce: (inizio, fine, silenzio prima di dirla nel video)
FRASI = [(0, 1.61, 1.8), (2.28, 5.02, .7), (6.34, 8.40, 1.5), (8.94, 11.89, .9),
         (12.42, 13.10, 1.6), (13.55, 16.21, .5), (16.76, 17.31, 1.7), (17.76, 19.79, .5), (20.28, 20.79, 1.7), (21.14, 22.26, .5), (22.67, 24.43, .5), (24.86, 25.38, 1.5), (25.68, 27.76, .5),
         (28.22, 28.94, 2.0), (29.35, 32.23, .5), (32.72, 33.58, .6), (34.09, 34.69, 1.7), (35.19, 35.60, .55), (36.08, 37.11, .7),
         (37.57, 39.67, 2.0), (40.12, 42.48, .6), (42.95, 43.80, 1.8), (44.11, 44.76, .5), (45.39, 46.62, 1.0), (47.16, 47.83, .7), (48.31, 49.38, .8), (49.70, 50.93, .5),
         (51.42, 54.01, 1.7), (54.35, 58.19, .6), (58.63, 59.75, .8), (60.22, 61.79, 1.8), (62.27, 63.01, .8), (63.45, 65.0, 2.2)]
VOCE, t = [], 0
for a, b, g in FRASI: t += g; VOCE.append((max(0, round(a - .1, 2)), round(b + .14, 2), round(t - (.1 if a else 0), 2))); t += b - a
D = round(t + 4.5); T = lambda i, p=.5: round(VOCE[i][2] - p, 2)
M = lambda x: round(VOCE[28][2] + x - VOCE[28][0] - .35, 2)  # tempo del video di una parola della frase 28
SCENE = [dict(t=0, clip='s1', z=(1, 1.04)), dict(t=T(2), clip='s2', z=(1, 1.03)), dict(t=T(4, .8), clip='s3', z=(1, 1.03)), dict(t=T(6, .8), clip='s4', z=(1, 1.03)), dict(t=T(8, .8), clip='s5', z=(1, 1.03)),
         dict(t=T(11, .7), clip='s6', z=(1, 1.03)), dict(t=T(13, .8), clip='s7', z=(1, 1.03)), dict(t=T(16, .8), clip='s8', z=(1, 1.03)), dict(t=T(19, .9), clip='s9', z=(1, 1.03)),
         dict(t=T(21, .9), clip='s10', z=(1, 1.04)), dict(t=T(25), img='s9', z=(1.35, 1.6), c=(.45, .75)), dict(t=T(27, .8), img='s11', z=(1.0, 1.06), c=(.5, .45)), dict(t=M(56.32), img='s11', z=(2.1, 2.25), diss=.12, c=(.24, .42)), dict(t=M(57.08), img='s11', z=(2.1, 2.25), diss=.12, c=(.66, .42)),
         dict(t=M(57.82), img='s11', z=(2.1, 2.25), diss=.12, c=(.26, .70)), dict(t=T(29, .3), img='s11', z=(1.25, 1.0), diss=.5, c=(.5, .45)), dict(t=T(30, .9), clip='s12', z=(1, 1.03))]
TESTI = [dict(s='Un sole\nsu tutti i lunedì', px=128, it=True, w=500, y=130, da=1.0, a=T(2, 1.0)), dict(s='Buon 2027', px=176, it=True, w=500, y=120, da=T(32, 0)), dict(s='Achille Pagliaro', px=84, w=600, y=350, da=T(32, -1.6), col=(246, 214, 150))]
F = Film(Q, D, SCENE, TESTI)
if __name__ == '__main__': F.main(VOCE, 'm.mp3', os.environ.get('VOL', "0.7"), 'Un_sole_su_tutti_i_lunedi')
