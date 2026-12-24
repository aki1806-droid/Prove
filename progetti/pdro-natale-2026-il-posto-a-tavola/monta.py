"""«Il posto a tavola», auguri di Natale 2026 CISL FP Padova Rovigo, voce Luca. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
O = (240, 205, 140)
SCENE = [dict(t=0, clip='s1', z=(1, 1.03)), dict(t=8.1, img='s1', z=(1.5, 1.85), c=(.47, .64)), dict(t=14.5, clip='s2', z=(1, 1.04)), dict(t=18.5, clip='s3', z=(1, 1.04)), dict(t=22.1, clip='s4', z=(1, 1.03)),
         dict(t=26.3, clip='s5', z=(1, 1.10)), dict(t=35.5, clip='s6', z=(1, 1.04)), dict(t=41.1, clip='s7', z=(1, 1.03)), dict(t=46.4, img='s8', z=(1.55, 1.3), c=(.5, .8)), dict(t=50.3, clip='s8', z=(1, 1.06), c=(.5, .6))]
TESTI = [dict(s='Il posto\na tavola', px=150, y=210, da=.9, a=7.6), dict(s='È Natale davvero.', px=104, it=True, y=1560, da=32.5, a=35.2),
         dict(s='Il posto più pieno\ndella tavola', px=104, it=True, y=250, da=53.1, a=57.0, velo=.35), dict(s='Buon Natale', px=168, y=190, da=57.9, velo=.45), dict(s="a chi c'è sempre", px=100, it=True, y=385, col=O, da=58.9), dict(logo=1, y=590, da=60.6, largo=360)]
VOCE = [(0, 4.85, 2.4), (5.42, 10.85, 8.7), (11.44, 14.4, 15.1), (14.6, 17.0, 19.0), (17.28, 20.3, 22.6), (20.5, 23.8, 26.9), (24.0, 27.95, 31.0), (28.76, 33.1, 36.1), (33.57, 37.4, 41.6), (38.17, 42.85, 46.9), (42.94, 45.45, 53.0), (46.0, 48.45, 58.0), (48.64, 51.0, 60.9)]
F = Film(Q, 67.5, SCENE, TESTI, neve=lambda t: .55 * min(1, max(0, (t - 52) / 4)), logo='logo.webp')
if __name__ == '__main__': F.main(VOCE, 'm.mp3', "if(lt(t,52),0.17+0.10*max(0,1-t/3),if(lt(t,58),0.17+0.05*(t-52)/6,if(lt(t,63),0.22,min(0.75,0.22+0.2*(t-63)))))", 'Il_posto_a_tavola')
