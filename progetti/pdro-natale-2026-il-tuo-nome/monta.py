"""«Il tuo nome», Natale 2026, CISL FP per tutto il pubblico impiego, voce di Achille. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
O = (246, 214, 150)
SCENE = [dict(t=0, clip='s1', z=(1, 1.06)), dict(t=9.5, clip='s2', z=(1, 1.04)), dict(t=14.2, clip='s3', z=(1, 1.04)), dict(t=19.1, clip='s4', z=(1, 1.04)), dict(t=24.0, clip='s5', z=(1, 1.03)),
         dict(t=29.5, img='s6', z=(1, 1.13), c=(.6, .42)), dict(t=35.2, clip='s7', z=(1, 1.14), c=(.5, .75)), dict(t=46.5, img='s1', z=(1.45, 1.7), c=(.36, .68)), dict(t=50.4, clip='s8', z=(1, 1.05), c=(.5, .4))]
TESTI = [dict(s='Il tuo nome', px=158, y=690, da=1.5, a=8.9), dict(s='Non sai\ncome si chiama.', px=112, it=True, y=230, da=36.0, a=40.0),
         dict(s='Buon Natale', px=172, y=150, da=51.0, velo=.55), dict(s='Il tuo nome,\nnoi lo conosciamo', px=94, it=True, y=345, col=O, da=54.2), dict(logo=1, y=690, da=58.3, largo=360)]
VOCE = [(0, 3.6, 2.0), (3.9, 6.6, 6.2), (7.3, 10.95, 10.3), (11.2, 15.15, 14.9), (15.38, 19.2, 19.8), (19.38, 23.9, 24.7), (24.08, 27.95, 30.2), (28.42, 29.95, 36.0), (30.26, 31.55, 38.2), (31.77, 33.2, 40.6), (33.36, 35.95, 42.6), (36.17, 39.2, 47.4), (39.32, 40.4, 51.0), (40.62, 41.45, 53.9), (41.68, 42.9, 55.1), (43.1, 45.4, 58.4)]
F = Film(Q, 66, SCENE, TESTI, neve=lambda t: .5 * min(1, max(0, (t - 50) / 3)), logo='logo.webp')
if __name__ == '__main__': F.main(VOCE, 'm.mp3', "if(lt(t,10),1.0-0.02*t,if(lt(t,28),0.8,if(lt(t,36),0.8-0.025*(t-28),if(lt(t,60),0.58,min(0.85,0.58+0.1*(t-60))))))", 'Il_tuo_nome')
