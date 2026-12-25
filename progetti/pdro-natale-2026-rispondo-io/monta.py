"""«Rispondo io», 25/12/2026, auguri e grazie di Achille ai delegati CISL FP Padova Rovigo, voce Achille-1. python3 monta.py prepara | anteprima t.. | (niente) | audio
lavoro/ e' un collegamento a /dev/shm (disco quasi pieno)."""
import os, sys, json
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film, ease
SCENE = [dict(t=0, clip='s1', z=(1, 1.04)), dict(t=6.0, clip='s2', z=(1, 1.03)), dict(t=12.6, clip='s3', z=(1, 1.04)), dict(t=18.8, clip='s4', z=(1, 1.05)), dict(t=26.8, clip='s3', da=2.4, z=(1.35, 1.45), c=(.75, .2)),
         dict(t=30.5, clip='s5', z=(1, 1.04)), dict(t=37.4, clip='s6', z=(1, 1.05)), dict(t=44.5, clip='s7', z=(1, 1.03)), dict(t=47.9, clip='s8', z=(1, 1.03)), dict(t=51.6, clip='s9', z=(1, 1.04)),
         dict(t=54.1, clip='s10', z=(1, 1.03)), dict(t=59.3, clip='s11', z=(1, 1.05)), dict(t=66.1, clip='s12', z=(1, 1.04)), dict(t=72.9, clip='s13', z=(1, 1.04)), dict(t=77.4, clip='s14', z=(1, 1.05)),
         dict(t=83.4, img='s16', z=(1.75, 1.5), c=(.5, .38)), dict(t=87.2, clip='s15', z=(1, 1.04)), dict(t=92.4, clip='s16', z=(1, 1.04)), dict(t=99.5, clip='s17', z=(1, 1.06)), dict(t=107.3, clip='s1', z=(1.12, 1.22), c=(.35, .85)),
         dict(t=112.5, clip='s18', z=(1, 1.03), c=(.5, .7))]
TESTI = [dict(s='Rispondo io', px=176, it=True, w=500, y=205, da=.9, a=5.4, velo=.35), dict(s='Buon Natale', px=172, it=True, w=500, y=200, da=118.6), dict(s='ai miei delegati', px=96, it=True, w=500, y=400, da=119.7),
         dict(logo=1, y=620, da=121.4, largo=400)]
NEVE = lambda t: .7 * ease((t - 113.5) / 3)
# voce.mp3 = v1 (83 s) + v2 (passaggio «Oggi, però, è Natale» rifatto, -1,5 dB). Tagli: nome, da, a (nel grezzo), pausa prima
S = [("telefono", 0.05, 2.98, 2.6), ("a cena", 3.40, 4.05, .9), ("domenica", 4.37, 5.22, .6), ("mentre", 5.57, 7.82, .7), ("altra parte", 8.62, 11.16, 2.0), ("lettera", 11.6, 13.1, .9), ("turno", 13.43, 15.0, .7), ("torto", 15.33, 17.08, .7),
     ("e prima", 17.41, 19.94, 1.1), ("scusa", 20.24, 21.92, .7), ("guardi piatto", 22.58, 23.7, 2.3), ("guardi chi", 24.03, 25.3, 1.0), ("ti alzi", 25.62, 27.55, 1.3), ("rispondo io", 27.86, 28.75, 1.0), ("nessuno", 29.33, 31.29, 3.2),
     ("piatto", 31.67, 33.1, .9), ("carte", 33.3, 36.11, .9), ("chilometri", 36.36, 38.09, .8), ("porte", 38.35, 39.95, .8), ("e quelle", 40.2, 41.9, .7), ("perso", 42.22, 44.33, 1.3), ("tornato", 44.54, 46.25, .7), ("io lo so", 46.66, 47.53, 2.6),
     ("dopo turno", 47.84, 51.21, 1.3), ("qualcuno", 51.43, 54.66, 1.0), ("forse", 54.98, 56.84, 1.2), ("te lo dico", 57.17, 58.33, 2.2), ("grazie", 58.62, 59.34, 1.0), ("a te", 59.56, 60.35, 1.0), ("a chi", 60.53, 63.81, 1.0), ("vincono", 64.18, 66.28, 2.6),
     ("rispondono", 66.48, 67.94, 1.0), ("natale", 88.75, 90.93, 2.1), ("seduto", 91.62, 92.57, .9), ("figlio", 93.08, 94.82, .8), ("se squilla", 95.24, 96.75, 1.2), ("lascialo", 97.13, 98.2, 1.0),
     ("una volta", 76.34, 77.23, 1.9), ("rispondo", 77.47, 78.36, .6), ("buon natale", 78.72, 80.78, 3.0)]
VOCE, _t = [], 0
for _n, a, b, g in S: _t += g; VOCE.append((a, b, round(_t, 2))); _t += b - a
F = Film(Q, 127, SCENE, TESTI, neve=NEVE, logo='logo.webp'); F.vetro = (110, -60, 970, 1010)  # neve solo oltre la finestra
if __name__ == '__main__': F.main(VOCE, 'm.mp3', os.environ.get('VOL', '0.75*(1-0.45*clip((t-116)/3,0,1))'), 'Rispondo_io')
