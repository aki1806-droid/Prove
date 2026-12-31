"""«Le prime impronte», 1/1/2027, CISL FP per i lavoratori AOUP, voce Luca. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
SCENE = [dict(t=0, clip='s1', z=(1, 1.06)), dict(t=11.9, clip='s2', z=(1, 1.03)), dict(t=18.7, clip='s3', z=(1, 1.03)), dict(t=24.5, img='s4', z=(1.0, 1.08), c=(.5, .4)), dict(t=27.6, clip='s5', z=(1, 1.03)),
         dict(t=31.0, img='s6', z=(1.08, 1.0), c=(.4, .4)), dict(t=33.7, img='s7', z=(1.0, 1.08), c=(.5, .4)), dict(t=36.6, clip='s8', z=(1, 1.04)), dict(t=41.6, clip='s9', z=(1, 1.03)), dict(t=45.6, clip='s10', z=(1, 1.03)),
         dict(t=49.6, clip='s11', z=(1, 1.03)), dict(t=55.2, img='s12', z=(1.0, 1.15), c=(.5, .5)), dict(t=61.4, img='s13', z=(2.0, 1.8), c=(.2, .85)), dict(t=65.1, clip='s13', z=(1, 1.03)), dict(t=72.0, clip='s14', z=(1, 1.03)),
         dict(t=79.4, img='s2', z=(1.45, 1.25), c=(.35, .95)), dict(t=86.2, img='s1', z=(1.1, 1.0), c=(.5, .5))]
TESTI = [dict(s='Le prime\nimpronte', px=172, it=True, w=500, y=130, da=.9, a=10.8), dict(s='Buon 2027', px=176, it=True, w=500, y=100, da=87.4), dict(logo=1, y=340, da=89.6, largo=330)]
VOCE = [(0, 2.79, 1.6), (3.23, 5.97, 5.4), (6.43, 8.44, 8.7), (9.28, 12.04, 12.6), (12.89, 13.77, 16.6), (14.57, 15.97, 19.2), (16.25, 18.92, 20.9), (19.46, 21.09, 24.9), (21.38, 23.51, 27.9), (23.99, 25.56, 31.4), (25.91, 27.31, 34.2),
        (27.7, 30.67, 37.0), (31.29, 32.56, 42.1), (33.03, 34.46, 46.1), (34.87, 38.56, 50.0), (39.21, 41.15, 55.6), (41.45, 44.03, 57.9), (44.6, 45.83, 61.8), (46.09, 47.32, 63.3), (47.78, 53.1, 65.4),
        (53.69, 57.15, 72.6), (57.47, 58.63, 76.7), (59.29, 62.35, 80.0), (62.64, 64.31, 83.6), (65.14, 70.1, 87.6)]
F = Film(Q, 96, SCENE, TESTI, neve=lambda t: .4 * (1 - min(1, max(0, (t - 11.5) / 1.2))), logo='logo.webp')
if __name__ == '__main__': F.main(VOCE, 'm.mp3', os.environ.get('VOL', "0.7"), 'Le_prime_impronte')
