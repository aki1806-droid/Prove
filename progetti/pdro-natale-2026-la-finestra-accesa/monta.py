"""«La finestra accesa», Natale 2026, CISL FP per tutta la sanità, voce Luca. python3 albero.py; python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film
O = (246, 214, 150)
S = [(0, 's1', 1.05), (7.4, 's2', 1.04), (15.2, 's3', 1.04), (23.2, 's4', 1.06), (31.0, 's5', 1.04), (38.1, 's6', 1.04), (45.4, 's7', 1.05), (52.2, 's8', 1.07), (60.6, 's9', 1.07), (70.4, 'albero', 1.05)]
SCENE = [dict(t=t, clip=n, z=(1, z)) for t, n, z in S]
TESTI = [dict(s='La finestra accesa', px=122, y=190, da=1.0, a=6.7), dict(s='Buon Natale', px=164, y=110, da=74.3), dict(s='a chi la tiene accesa', px=92, it=True, y=290, col=O, da=76.0), dict(logo=1, y=450, da=79.8, largo=270)]
VOCE = [(0, 3.85, 2.0), (4.72, 8.82, 7.9), (9.2, 11.52, 12.4), (12.33, 15.63, 15.8), (16.17, 19.33, 19.6), (20.26, 24.12, 23.9), (24.5, 26.2, 28.6), (26.98, 33.0, 31.6), (33.85, 36.7, 38.7), (37.03, 37.83, 42.1), (38.22, 39.3, 43.5),
        (40.09, 45.6, 46.0), (46.42, 49.9, 52.9), (50.32, 53.2, 57.0), (54.06, 59.62, 61.3), (60.02, 61.82, 67.6), (62.75, 64.6, 71.8), (64.88, 65.8, 74.3), (66.47, 68.98, 80.1)]
F = Film(Q, 86, SCENE, TESTI, neve=lambda t: .5 * min(1, max(0, (t - 70) / 3)), logo='logo.webp')
if __name__ == '__main__': F.main(VOCE, 'm.mp3', "if(lt(t,8),0.95,if(lt(t,50),0.72,if(lt(t,70),0.62,0.8)))", 'La_finestra_accesa')
