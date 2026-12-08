"""Noir di corsia, fascicolo 8: «Un fascicolo di troppo». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Noir_08_Un_fascicolo_di_troppo_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (flow in ../voci.txt); tempi = parole ElevenLabs / 1,12.
Fonte: d.lgs. 165/2001, art. 55-bis (termine a difesa, assistenza di un rappresentante sindacale)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 35.87
DUR = 45.99
SC = [(0, 5.62, '1'), (5.62, 11.97, '2'), (11.97, 18.65, '3'), (18.65, 24.72, '4'), (24.72, 31.97, '5'), (31.97, 35.7, '6'), (35.7, DUR, 'fine')]
N = Noir(R, SC, DUR, T_ACH, 'Noir_08_Un_fascicolo_di_troppo_9x16.mp4')
el = N.el

# S1 la busta
N.apertura(8, ['Un fascicolo', 'di troppo'], 2.0)
el(bianco('Una busta chiusa, come se scottasse.', CORS(46)), 540, 1080, 3.4, ing='scrivi')
# S2 la contestazione
el(timbro('CONTESTAZIONE DISCIPLINARE', 52, -4), 540, 330, 6.0, ing='slam')
el(scheda([testo('Poche righe,', CORS(50), NERO), testo('un fatto, una data.', MAC_B(42), NERO)], 2, inclin=2), 540, 1500, 7.6, ing='vola')
el(bianco('E la paura di aver già perso.', CORS(52)), 540, 1740, 10.2, ing='scrivi')
# S3 non è una condanna
el(bianco('Fanno rumore,', GLOOCK(80)), 540, 290, 13.6, ing='slam')
el(bianco('ma non sono una condanna.', CORS(56)), 540, 410, 14.5, ing='scrivi')
el(scheda([testo('L’inizio di un procedimento,', CORS(48), NERO), testo('con le sue regole.', MAC_B(42), NERO)], 3), 540, 1600, 16.0, ing='srotola')
# S4 l'indizio
el(timbro('L’INDIZIO', 70, -4), 540, 330, 18.75, ing='slam')
el(bianco('era nella legge', CORS(50)), 540, 490, 19.3, ing='scrivi')
el(scheda([testo('un termine', GLOOCK(64), NERO), testo('per difendersi', CORS(50), NERO)], 5, inclin=-2, pad=(40, 16)), 540, 1360, 20.2, ing='vola')
el(scheda([testo('con un rappresentante', CORS(46), NERO), testo('sindacale', GLOOCK(64), ROSSO)], 6, inclin=1, pad=(40, 16)), 540, 1620, 23.0, ing='vola')
# S5 la regola
N.regola('OTTAVA', 24.82, [testo('A una contestazione', CORS(52), NERO), testo('non si risponde d’istinto.', GLOOCK(56), ROSSO)], 26.4)
el(scheda([testo('SI LEGGE · SI CONTA IL TEMPO · SI CHIEDE AIUTO', MAC_B(28), NERO)], 9, inclin=1), 540, 1800, 29.1, ing='vola')
# S6 non più sola
el(bianco('Non era più sola', GLOOCK(72)), 540, 300, 34.2, ing='scrivi')
el(bianco('a leggerla.', CORS(60)), 540, 420, 34.8, ing='scrivi')
# FINE Achille
N.chiusura('Non rispondere', 'DA SOLA O DA SOLO', T_ACH + 5.7, 'PORTACELA SUBITO', T_ACH + 8.3)
N.fondo_fine('1', 4)

if __name__ == '__main__':
    N.main()
