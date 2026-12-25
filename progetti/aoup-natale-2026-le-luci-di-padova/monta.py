"""«Le luci di Padova», 25/12/2026, auguri ai lavoratori dell'Azienda Ospedale-Universita' di Padova, voce Achille-1. python3 monta.py prepara | anteprima t.. | (niente) | audio
lavoro/, img/ e clip/ sono collegamenti a /dev/shm (disco quasi pieno); si riscaricano con scarica_gen.py da generazioni.json."""
import os, sys
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'strumenti'))
from cinema import Film, ease
# tagli della voce: nome, da, a (nel grezzo), pausa prima
S = [("luci", .1, 3.32, 2.2), ("cucina", 4.78, 7.98, 2.4), ("marzo", 8.9, 11.78, .8), ("guizza", 13.1, 16.65, 1.9), ("anca", 17.52, 18.6, .8), ("voce", 19.06, 20.28, .7), ("prato", 21.28, 25.5, 2.0), ("nata", 26.38, 28.9, .9), ("portello", 29.9, 32.08, 2.0),
     ("anno", 32.7, 34.88, .9), ("sedia", 35.75, 38.0, 2.2), ("anche", 38.93, 43.45, 1.0), ("noi", 43.9, 44.75, .7), ("nessuno", 45.82, 48.9, 2.7), ("forse", 49.48, 51.2, 1.0), ("voi", 52.05, 53.55, 2.2), ("operato", 54.2, 55.15, 1.0),
     ("pavimento", 55.42, 57.5, .7), ("esame", 57.97, 59.1, 1.0), ("agenda", 59.38, 61.12, .8), ("letto", 61.48, 62.75, 1.0), ("riparato", 63.1, 65.0, 1.0), ("studiato", 65.25, 68.45, 1.0), ("turno", 69.45, 74.12, 2.4), ("citta", 74.8, 75.86, .9),
     ("quelle", 76.8, 77.6, 2.4), ("accese", 78.18, 79.58, .9), ("natale", 80.68, 84.5, 2.8), ("cisl", 84.83, 86.0, .8)]
VOCE, T, _t = [], {}, 0
for _n, a, b, g in S: _t += g; T[_n] = round(_t, 2); VOCE.append((a, b, T[_n])); _t += b - a
FINE = round(_t + 7)
s = lambda n, d=-.6: round(T[n] + d, 2)
SCENE = [dict(t=0, clip='s1', z=(1, 1.03)), dict(t=s('cucina', -.8), clip='s2', z=(1, 1.10), c=(.5, .4)), dict(t=s('guizza', -.9), clip='s4', z=(1, 1.03)), dict(t=s('anca', -.4), img='s4', z=(2.0, 2.2), c=(.2, .84)), dict(t=s('voce', -.3), clip='s4', r=1.5, z=(1.45, 1.55), c=(.5, .12)),
         dict(t=s('prato', -.8), clip='s5', z=(1, 1.04)), dict(t=s('nata', -.5), clip='s6', z=(1, 1.04)), dict(t=s('portello', -.8), clip='s7', z=(1, 1.04)), dict(t=s('sedia', -.8), clip='s8', z=(1, 1.03)), dict(t=s('anche', -.5), clip='s9', z=(1, 1.06)),
         dict(t=s('nessuno', -.8), img='s2', z=(1.75, 1.9), c=(.52, .36)), dict(t=s('nessuno', 2.0), img='s5', z=(1.8, 1.95), c=(.3, .33)), dict(t=s('forse', .6), img='s7', z=(1.8, 1.95), c=(.5, .4)),
         dict(t=s('voi', -.7), clip='s10', z=(1, 1.04)), dict(t=s('pavimento', -.4), clip='s11', z=(1, 1.03)), dict(t=s('esame', -.5), clip='s12', z=(1, 1.04)), dict(t=s('agenda', -.4), clip='s13', z=(1, 1.04)), dict(t=s('letto', -.5), clip='s14', z=(1, 1.03)),
         dict(t=s('riparato', -.5), clip='s15', z=(1, 1.04)), dict(t=s('studiato', -.5), clip='s16', z=(1, 1.04)), dict(t=s('turno', -.9), clip='s17', z=(1, 1.06), c=(.5, .3)), dict(t=s('quelle', -1.3), img='s18', z=(1.9, 1.5), c=(.62, .72)), dict(t=s('natale', -1.5), img='s18', z=(1.0, 1.08), c=(.5, .75))]  # la clip s18 ha il fumo che esce dai campanili: non usata
TESTI = [dict(s='Le luci\ndi Padova', px=176, it=True, w=500, y=190, da=.9, a=6.2), dict(s='Buon Natale', px=172, it=True, w=500, y=130, da=T['natale'] - .1), dict(s='a chi lavora\nnell’Azienda Ospedale\nUniversità di Padova', px=84, it=True, w=500, y=325, da=T['natale'] + .9),
         dict(logo=1, y=665, da=T['cisl'] - .1, largo=360)]
NEVE = lambda t: .75 * ease((t - T['quelle'] + .8) / 3)
F = Film(Q, FINE, SCENE, TESTI, neve=NEVE, logo='logo.webp')
if __name__ == '__main__':
    F.main(VOCE, 'm.mp3', os.environ.get('VOL', '0.75'), 'Le_luci_di_Padova')
