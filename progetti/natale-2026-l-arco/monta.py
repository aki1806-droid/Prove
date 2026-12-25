"""«L'arco», 25/12/2026: auguri di Achille alla sua collega, voce Achille-1. python3 monta.py prepara | anteprima t.. | (niente) | audio
lavoro/, img/ e clip/ stanno in /dev/shm; si riscaricano con scarica_gen.py da generazioni.json. Il nome per il finale sta in voce/nome.txt (non nel repository, che e' pubblico)."""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film, ease
# tagli della voce: nome, da, a (nel grezzo), pausa prima
S = [("padova", 0, 2.04, 2.6), ("sotto", 2.66, 5.86, .9), ("arco", 6.74, 8.66, 2.0), ("due", 9.2, 12.0, .9), ("appoggiano", 12.46, 14.22, .9), ("secoli", 14.55, 16.2, .8), ("tu", 17.04, 19.33, 2.4),
     ("buoni", 20.08, 22.37, 2.2), ("storti", 22.7, 25.16, .8), ("telefono", 25.57, 27.3, .9), ("porta", 27.57, 29.06, .8), ("riunione", 29.33, 32.54, .8), ("niente", 33.31, 34.91, 2.0), ("sedia", 35.27, 38.0, 1.1),
     ("bravo", 38.75, 41.02, 2.4), ("bravi", 41.28, 43.3, .8), ("parla", 43.96, 46.06, 2.0), ("peso", 46.26, 49.38, .7), ("si", 49.82, 50.39, 1.0), ("visto", 50.68, 51.98, .8), ("forse", 52.54, 54.55, 1.1),
     ("inverni", 55.34, 59.71, 2.4), ("leggero", 59.95, 61.68, 1.0), ("sola", 61.96, 64.85, .8), ("meta", 65.4, 68.3, 2.2), ("mezzo", 68.5, 70.86, .9), ("nulla", 71.12, 72.12, 1.0),
     ("grazie", 72.87, 74.0, 2.8), ("spalla", 74.2, 75.13, .9), ("silenzi", 75.25, 76.24, .7), ("anni", 76.36, 79.37, .8), ("natale", 79.79, 80.92, 1.8)]
VOCE, T, _t = [], {}, 0
for _n, a, b, g in S: _t += g; T[_n] = round(_t, 2); VOCE.append((a, b, T[_n])); _t += b - a
FINE = round(_t + 6.5)
s = lambda n, d=-.6: round(T[n] + d, 2)
SCENE = [dict(t=0, clip='s1', z=(1, 1.03)), dict(t=s('sotto'), clip='s2', z=(1, 1.03)), dict(t=s('arco', -.9), clip='s3', z=(1, 1.05), c=(.5, .3)), dict(t=s('appoggiano', -.5), clip='s4', z=(1, 1.05)),
         dict(t=s('tu', -1.0), clip='s5', z=(1, 1.06), c=(.5, .6)), dict(t=s('storti', -.5), img='s6', z=(1.05, 1.16), c=(.5, .6)), dict(t=s('porta', -.5), clip='s7', r=.66, z=(1, 1.03)), dict(t=s('riunione', -.4), clip='s8', z=(1, 1.03)),
         dict(t=s('niente', -.9), clip='s9', z=(1, 1.04)), dict(t=s('sedia', 2.2), clip='s10', z=(1, 1.03)), dict(t=s('bravo', -.8), clip='s11', z=(1, 1.03)), dict(t=s('bravi', -.4), clip='s12', z=(1, 1.02)), dict(t=s('parla', -.7), img='s11', z=(1.5, 1.6), c=(.5, .5)), dict(t=s('peso', -.4), img='s12', z=(1.35, 1.5), c=(.3, .45)),
         dict(t=s('visto', -.4), img='s10', z=(1.7, 1.85), c=(.7, .6)), dict(t=s('inverni', -.9), clip='s13', z=(1, 1.04)), dict(t=s('leggero', -.6), clip='s14', z=(1, 1.05)), dict(t=s('meta', -.9), img='s3', z=(1.25, 1.4), c=(.5, .28)),
         dict(t=s('mezzo', -.5), clip='s15', z=(1, 1.05)), dict(t=s('grazie', -1.4), img='s5', z=(1.5, 1.7), c=(.5, .55)), dict(t=s('anni', -.7), clip='s16', z=(1.0, 1.0))]
_f = os.path.join(Q, 'voce', 'nome.txt'); NOME = open(_f).read().strip() if os.path.exists(_f) else ''
TESTI = [dict(s='L’arco', px=230, it=True, w=500, y=1290, da=.9, a=T['sotto'] - .4), dict(s='Buon Natale' + (',\n' + NOME if NOME else ''), px=150, it=True, w=500, y=350, da=T['natale'] - .1)]
NEVE = lambda t: 0
F = Film(Q, FINE, SCENE, TESTI, neve=NEVE)
if __name__ == '__main__':
    F.main(VOCE, 'm.mp3', os.environ.get('VOL', '0.75'), 'L_arco')
