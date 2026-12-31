"""«Un martedì qualunque», 31/12/2026, Achille Pagliaro, la sua voce. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
O = (246, 214, 150)
SCENE = [dict(t=0, clip='s1', z=(1, 1.04)), dict(t=6.6, img='s2', z=(1.0, 1.12), c=(.5, .6)), dict(t=13.3, clip='s3', z=(1, 1.03)), dict(t=19.8, clip='s4', z=(1, 1.05)), dict(t=28.8, clip='s5', z=(1.25, 1.28), c=(.5, 1)),
         dict(t=34.1, img='s5', z=(1.9, 2.15), c=(.47, .42)), dict(t=39.0, clip='s6', z=(1, 1.05)), dict(t=47.2, clip='s7', z=(1, 1.04)), dict(t=57.7, img='s2', z=(1.6, 1.4), c=(.45, .8)),
         dict(t=63.5, clip='s8', z=(1, 1.05)), dict(t=71.0, clip='s9', z=(1, 1.03))]
TESTI = [dict(s='Un martedì\nqualunque', px=156, it=True, w=500, y=130, da=.9, a=6.0), dict(s='Buon 2027', px=170, it=True, w=500, y=140, da=72.4), dict(s='Achille Pagliaro', px=84, w=600, y=350, col=O, da=73.8)]
VOCE = [(0, 4.12, 1.6), (5.0, 7.08, 7.0), (7.45, 10.3, 9.6), (11.13, 13.5, 14.0), (14.44, 16.05, 17.6), (16.6, 17.25, 20.2), (17.77, 19.67, 21.6), (20.02, 23.55, 23.9), (24.42, 28.27, 29.4), (29.08, 31.78, 34.7),
        (32.66, 35.97, 39.6), (36.42, 38.42, 43.8), (39.23, 41.26, 47.8), (41.68, 46.84, 50.6), (47.63, 51.77, 58.3), (52.35, 53.89, 64.2), (54.49, 57.3, 67.0)]
F = Film(Q, 80, SCENE, TESTI)
if __name__ == '__main__': F.main(VOCE, 'm.mp3', os.environ.get('VOL', "0.7"), 'Un_martedi_qualunque')
