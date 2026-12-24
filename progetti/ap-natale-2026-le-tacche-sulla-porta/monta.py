"""«Le tacche sulla porta», Natale 2026, Achille Pagliaro scrittore, voce sua. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
O = (246, 214, 150)
SCENE = [dict(t=0, img='s1', z=(1, 1.10)), dict(t=8.2, img='m1', z=(2.0, 1.8), c=(.78, .33)), dict(t=11.3, clip='m1', z=(1, 1.03)), dict(t=17.5, clip='s4', z=(1, 1.04)), dict(t=20.6, clip='s5', z=(1, 1.03)),
         dict(t=24.4, clip='s6', z=(1, 1.03)), dict(t=26.9, clip='s7', z=(1, 1.03)), dict(t=29.9, img='s8', z=(1.03, 1.16), c=(.5, .5)), dict(t=34.7, img='s9', z=(1.22, 1.08), c=(.5, .2)), dict(t=38.0, img='s10', z=(1.02, 1.12), c=(.6, .35)),
         dict(t=43.9, img='s11', z=(1.02, 1.12), c=(.5, .6)), dict(t=47.2, img='s12', z=(1.25, 1.06), c=(.55, .8)), dict(t=52.3, img='s13', z=(1.14, 1.03), c=(.4, .5)), dict(t=56.8, clip='s14', z=(1, 1.03)), dict(t=64.2, img='s15', z=(1.05, 1.30), c=(.7, .3)),
         dict(t=69.2, clip='s16', z=(1, 1.02)), dict(t=73.5, img='s17', z=(1.02, 1.12), c=(.45, .35)), dict(t=77.9, img='s18', z=(1.02, 1.13), c=(.6, .3)), dict(t=83.4, img='s19', z=(1.02, 1.10), c=(.5, .3)), dict(t=87.1, img='s20', z=(1.02, 1.12), c=(.7, .3)),
         dict(t=90.4, clip='s21', z=(1, 1.04)), dict(t=93.4, clip='s22', z=(1, 1.03)), dict(t=97.8, img='s23', z=(1.03, 1.16)), dict(t=103.6, img='s24', z=(1.02, 1.14), c=(.5, .3)), dict(t=109.0, clip='s25', z=(1, 1.05), c=(.5, .5))]
TESTI = [dict(s='Le tacche\nsulla porta', px=150, it=True, w=500, y=1380, da=1.0, a=7.2), dict(s='Abbraccia.', px=170, it=True, w=500, y=1330, da=113.0, a=115.8, su=.6),
         dict(s='Buon Natale', px=164, it=True, w=500, y=1300, da=116.4), dict(s='Achille Pagliaro', px=84, w=500, y=1530, col=O, da=117.6)]
VOCE = [(0, 5.6, 2.4), (6.2, 11.85, 8.6), (12.1, 14.1, 14.9), (14.4, 16.4, 17.8), (16.7, 19.5, 20.9), (19.8, 23.45, 24.8), (24.2, 27.3, 30.3), (27.8, 30.2, 35.0), (30.55, 35.6, 38.4), (35.85, 37.95, 44.3),
        (38.4, 41.15, 47.8), (41.7, 44.9, 52.8), (45.3, 51.85, 57.2), (52.1, 54.05, 64.6), (54.35, 58.6, 67.3), (59.1, 62.5, 74.0), (62.75, 67.6, 78.2), (67.9, 70.85, 83.7), (71.15, 76.3, 87.5), (76.6, 79.35, 93.8),
        (79.7, 84.5, 98.3), (84.75, 88.75, 104.0), (89.1, 91.9, 109.4), (92.15, 93.0, 113.0), (93.25, 94.2, 116.4)]
F = Film(Q, 121, SCENE, TESTI)
if __name__ == '__main__': F.main(VOCE, 'm.mp3', "if(lt(t,8),0.95-0.045*t,if(lt(t,66),0.6,if(lt(t,68),0.6-0.15*(t-66),if(lt(t,72),0.3,if(lt(t,75),0.3+0.1*(t-72),min(0.9,0.6+0.05*max(0,t-109)))))))", 'Le_tacche_sulla_porta')
