"""«L'agenda nuova», 31/12/2026, Achille Pagliaro, la sua voce. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
O = (246, 214, 150)
SCENE = [dict(t=0, clip='s1', z=(1, 1.03)), dict(t=6.9, img='s1', z=(1.6, 1.8), c=(.42, .68)), dict(t=12.4, clip='s2', z=(1, 1.03)), dict(t=17.2, img='s3b', z=(1.0, 1.12), c=(.5, .42)), dict(t=23.4, clip='s4', z=(1, 1.05)),
         dict(t=32.0, clip='s5', z=(1, 1.06), c=(.45, .6)), dict(t=40.2, clip='s6', z=(1, 1.05)), dict(t=49.2, clip='s7', z=(1, 1.03)), dict(t=54.2, img='s7', z=(1.7, 1.9), c=(.64, .72)), dict(t=59.6, clip='s8', z=(1, 1.05)),
         dict(t=69.0, img='s7', z=(2.0, 2.3), c=(.36, .53)), dict(t=75.0, clip='s9', z=(1, 1.03))]
TESTI = [dict(s="L'agenda\nnuova", px=172, it=True, w=500, y=130, da=.9, a=6.4), dict(s='Buon 2027', px=170, it=True, w=500, y=110, da=79.0), dict(s='Achille Pagliaro', px=84, w=500, y=330, col=O, da=80.4)]
VOCE = [(0, 7.3, 2.2), (7.8, 8.68, 10.0), (9.05, 9.7, 11.1), (11.08, 13.3, 13.0), (14.13, 15.95, 17.8), (16.7, 18.42, 20.3), (19.45, 22.4, 24.0), (23.2, 25.55, 27.7), (26.55, 27.7, 32.6), (28.0, 28.75, 34.3), (29.62, 31.75, 37.0),
        (32.62, 34.35, 41.0), (34.95, 38.83, 43.7), (39.75, 41.13, 49.9), (41.55, 43.4, 52.0), (43.85, 44.68, 54.8), (45.2, 47.47, 56.2), (48.33, 50.61, 60.4), (51.18, 53.0, 63.4), (53.6, 54.2, 66.6),
        (55.05, 55.65, 69.6), (56.08, 56.72, 70.9), (56.95, 58.78, 72.0), (59.44, 62.25, 76.0)]
F = Film(Q, 85, SCENE, TESTI)
if __name__ == '__main__': F.main(VOCE, 'm.mp3', os.environ.get('VOL', "0.7"), 'L_agenda_nuova')
