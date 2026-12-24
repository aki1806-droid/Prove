"""«Neve di carta», Natale 2026, Achille Pagliaro scrittore, voce sua. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
O = (246, 214, 150)
SCENE = [dict(t=0, clip='s1', z=(1, 1.02)), dict(t=4.7, clip='s2', z=(1, 1.10), c=(.45, .35)), dict(t=14.5, clip='s3', z=(1, 1.05)), dict(t=22.7, clip='s4', z=(1.02, 1.0)), dict(t=26.8, clip='s5', z=(1, 1.10)),
         dict(t=36.0, clip='s6', z=(1, 1.05)), dict(t=43.9, clip='s7', z=(1, 1.06)), dict(t=51.8, clip='s8', z=(1, 1.02)), dict(t=56.4, col=((4, 8, 22), (18, 32, 70))), dict(t=62.2, img='s2', z=(1.35, 1.6), c=(.42, .17)), dict(t=68.6, clip='s8', da=1.6, z=(1, 1.03))]
TESTI = [dict(s='Neve di carta', px=158, it=True, w=500, y=1500, da=.8, a=4.4), dict(s='Noi la chiamiamo\nneve.', px=112, it=True, w=500, y=1430, da=33.6, a=35.9),
         dict(s='Dillo tu.', px=190, it=True, w=500, y=790, da=59.5, a=62.1, su=.6), dict(s='Buon Natale', px=164, it=True, w=500, y=330, da=69.9), dict(s='Achille Pagliaro', px=84, w=500, y=570, col=O, da=71.4)]
VOCE = [(0, 2.4, 1.8), (3.0, 5.15, 5.2), (5.65, 8.4, 8.0), (9.0, 11.6, 11.4), (12.67, 14.85, 15.0), (15.32, 20.15, 17.9), (20.53, 23.9, 23.1), (24.26, 27.4, 27.2), (27.63, 28.7, 30.7), (29.79, 31.7, 33.6), (32.27, 38.7, 37.0), (39.0, 42.4, 44.4), (42.6, 45.85, 48.2), (46.46, 49.8, 52.6), (50.12, 51.5, 57.0), (52.07, 52.95, 59.6), (53.55, 56.3, 62.9), (56.5, 58.25, 66.2), (58.75, 59.71, 69.9)]
F = Film(Q, 76, SCENE, TESTI, neve=lambda t: 1 if 56 < t < 62.8 else .45 if t > 68 else .3 if 33 < t < 36.5 else 0)
if __name__ == '__main__': F.main(VOCE, 'm.mp3', "if(lt(t,56.5),0.20+0.10*max(0,1-t/2.5),if(lt(t,59),0.20-0.076*(t-56.5),if(lt(t,61),0.01,if(lt(t,63),0.01+0.095*(t-61),if(lt(t,71),0.20,min(0.7,0.20+0.2*(t-71)))))))", 'Neve_di_carta')
