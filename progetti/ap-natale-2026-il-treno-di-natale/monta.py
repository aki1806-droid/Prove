"""«Il treno di Natale», 25/12/2026, Achille Pagliaro scrittore, voce Luca. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
O = (246, 214, 150)
SCENE = [dict(t=0, clip='s1', z=(1, 1.03)), dict(t=6.3, clip='s3', z=(1, 1.03)), dict(t=11.0, clip='s2', z=(1, 1.02)), dict(t=14.7, clip='s4', z=(1, 1.03)), dict(t=19.4, img='s5', z=(1.02, 1.20), c=(.72, .32)),
         dict(t=25.5, clip='s6', z=(1, 1.04)), dict(t=32.3, clip='s7', z=(1, 1.03)), dict(t=37.7, clip='s21', z=(1.25, 1.22), c=(.1, .5)), dict(t=43.9, clip='s8', z=(1, 1.02)), dict(t=48.4, clip='s21', da=2.4, z=(1.34, 1.42), c=(.36, .22)),
         dict(t=50.9, clip='s9', da=1.5, z=(1, 1.03)), dict(t=56.4, img='s10', z=(1.0, 1.10), c=(.5, .4)), dict(t=60.6, clip='s10', z=(1.10, 1.06), c=(.5, .5)), dict(t=67.2, clip='s11', z=(1, 1.03)), dict(t=72.2, clip='s12', z=(1, 1.04)),
         dict(t=76.9, clip='s13', z=(1, 1.05)), dict(t=84.5, clip='s14', z=(1, 1.03)), dict(t=88.8, clip='s15', z=(1, 1.05)), dict(t=96.0, clip='s16', z=(1, 1.04)), dict(t=100.4, clip='s17', z=(1, 1.03)),
         dict(t=105.8, clip='s18', z=(1, 1.04)), dict(t=112.9, clip='s19', z=(1, 1.05)), dict(t=120.2, clip='s20', z=(1, 1.02))]
TESTI = [dict(s='Il treno\ndi Natale', px=164, it=True, w=500, y=250, da=.9, a=6.0), dict(s='Scendi.', px=170, it=True, w=500, y=1440, da=117.0, a=119.7, su=.6),
         dict(s='Buon Natale', px=164, it=True, w=500, y=330, da=121.4), dict(s='Achille Pagliaro', px=84, w=500, y=560, col=O, da=122.6)]
VOCE = [(0, 5.35, 2.6), (5.95, 10.35, 9.0), (11.2, 15.4, 14.9), (16.0, 20.6, 19.6), (21.6, 26.75, 25.9), (27.05, 32.7, 31.2), (33.65, 39.6, 38.1), (39.88, 43.6, 44.3), (44.0, 50.95, 48.5),
        (51.95, 55.6, 56.9), (55.85, 60.0, 60.8), (60.2, 66.0, 65.3), (66.85, 71.05, 72.5), (71.25, 75.2, 76.9), (75.55, 78.55, 81.3), (78.75, 82.2, 84.7), (82.5, 85.45, 88.9), (86.45, 89.05, 93.2),
        (89.35, 93.3, 96.1), (93.65, 97.95, 100.5), (98.85, 106.15, 106.4), (106.8, 108.1, 114.6), (108.55, 109.45, 117.2), (109.98, 111.09, 121.6)]
F = Film(Q, 127, SCENE, TESTI)
if __name__ == '__main__': F.main(VOCE, 'm2.mp3', os.environ.get('VOL', '0.75'), 'Il_treno_di_Natale')
