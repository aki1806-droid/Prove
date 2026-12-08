"""Noir di corsia, fascicolo 2: «Il caso del cedolino scomparso». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Noir_02_Il_caso_del_cedolino_scomparso_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (flow in ../voci.txt); tempi = parole ElevenLabs / 1,12. Fonte: discorso dell'assemblea del 7/12/2026 (cedolino, indennità in ferie)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 38.66
DUR = 48.65
SC = [(0, 7.69, '1'), (7.69, 14.37, '2'), (14.37, 20.87, '3'), (20.87, 28.08, '4'), (28.08, 33.62, '5'), (33.62, 38.5, '6'), (38.5, DUR, 'fine')]
N = Noir(R, SC, DUR, T_ACH, 'Noir_02_Il_caso_del_cedolino_scomparso_9x16.mp4')
el = N.el

# S1 il cliente
N.apertura(2, ['Il caso del', 'cedolino scomparso'], 2.3)
# S2 il problema
el(scheda([testo('IL PROBLEMA:', MAC_B(46), NERO), testo('mancava qualcosa.', CORS(64), NERO)], 2, inclin=2), 420, 330, 8.2, ing='vola')
el(bianco('I conti non tornavano.', CORS(58)), 540, 560, 12.9, ing='scrivi')
# S3 riga per riga
el(bianco('Riga per riga.', GLOOCK(100)), 540, 300, 15.2, ing='slam')
for i, (s, t) in enumerate([('un nome,', 18.8), ('un codice,', 19.4), ('una cifra.', 20.15)]):
    el(scheda([testo(s, MAC(48), NERO)], 4 + i, inclin=(-2, 1, -1)[i], pad=(36, 14)), 540, 1450 + i * 140, t, ing='vola')
# S4 l'indizio
el(timbro('L’INDIZIO', 70, -4), 540, 330, 21.0, ing='slam')
el(bianco('Nessuno se n’era accorto.', CORS(56)), 540, 520, 26.4, ing='scrivi')
el(scheda([testo('nei mesi di ferie', CORS(56), NERO), testo('l’indennità di turno', CORS(56), NERO), testo('calava.', GLOOCK(84), ROSSO)], 7, larg=900),
   540, 1560, 22.0, ing='srotola')
# S5 la regola
N.regola('SECONDA', 28.2, [testo('Il cedolino non si guarda,', CORS(58), NERO), testo('si confronta.', GLOOCK(80), ROSSO),
                           testo('Mese con mese.', CORS(52), NERO)], 29.6)
# S6 l'uscita nella pioggia
el(bianco('Adesso sapeva', CORS(62)), 540, 300, 36.6, ing='scrivi')
el(bianco('cosa cercare.', GLOOCK(80)), 540, 420, 37.2, ing='scrivi')
# FINE Achille
N.chiusura('Il cedolino', 'SI CONTROLLA', T_ACH + 3.2, 'VOCE PER VOCE', T_ACH + 7.2)
N.fondo_fine('1', 4)

if __name__ == '__main__':
    N.main()
