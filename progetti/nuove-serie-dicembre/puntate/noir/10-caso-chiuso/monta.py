"""Noir di corsia, fascicolo 10: «Caso chiuso». Reel 9:16 per l'AOUP, ultima puntata.
python3 monta.py                        -> output/Noir_10_Caso_chiuso_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (flow in ../voci.txt); tempi = parole ElevenLabs / 1,12.
Puntata di chiusura: riprende i temi dei fascicoli precedenti, nessun dato nuovo."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 39.23
DUR = 48.92
SC = [(0, 8.22, '1'), (8.22, 16.51, '2'), (16.51, 22.72, '3'), (22.72, 28.58, '4'), (28.58, 34.9, '5'), (34.9, 39.1, '6'), (39.1, DUR, 'fine')]
N = Noir(R, SC, DUR, T_ACH, 'Noir_10_Caso_chiuso_9x16.mp4')
el = N.el

# S1 l'alba
N.apertura(10, ['Caso chiuso'], 2.0)
el(bianco('Nove fascicoli, uno sopra l’altro.', CORS(48)), 540, 1080, 6.1, ing='scrivi')
# S2 i casi
for i, (p, t) in enumerate([('FERIE', 8.3), ('CEDOLINI', 8.9), ('TURNI', 9.6), ('AGGRESSIONI', 10.1), ('BANDI', 11.1)]):
    el(timbro(p, 56, (-4, 3, -2, 4, -3)[i]), (330, 750, 330, 750, 540)[i], (300, 400, 500, 600, 700)[i], t, ing='slam')
el(scheda([testo('Sempre lo stesso finale:', CORS(48), NERO), testo('qualcuno che pensava', MAC(40), NERO), testo('di essere solo.', GLOOCK(64), ROSSO)], 2), 540, 1560, 12.8, ing='srotola')
# S3 la confessione
el(bianco('Non ho mai risolto', CORS(58)), 540, 290, 17.7, ing='scrivi')
el(bianco('un caso da solo.', GLOOCK(76)), 540, 410, 18.4, ing='scrivi')
el(scheda([testo('Dietro di me, sempre qualcuno', CORS(46), NERO), testo('che sapeva dove cercare.', MAC_B(38), NERO)], 3, inclin=2), 540, 1650, 19.8, ing='vola')
# S4 l'indizio
el(timbro('L’INDIZIO', 70, -4), 540, 330, 22.8, ing='slam')
el(bianco('alla fine, sempre lo stesso', CORS(48)), 540, 490, 23.4, ing='scrivi')
el(scheda([testo('le carte.', GLOOCK(90), NERO)], 5, inclin=-2, pad=(50, 20)), 540, 1380, 25.4, ing='vola')
el(scheda([testo('Quello che è scritto', CORS(48), NERO), testo('si può difendere.', GLOOCK(64), ROSSO)], 6, inclin=1, pad=(40, 16)), 540, 1640, 26.4, ing='vola')
# S5 l'ultima regola
N.regola('ULTIMA', 28.7, [testo('Un detective da solo', CORS(52), NERO), testo('è solo un uomo con un cappello.', MAC_B(34), NERO)], 30.2)
el(scheda([testo('Una squadra è un’indagine.', GLOOCK(56), ROSSO)], 9, inclin=1), 540, 1800, 33.1, ing='vola')
# S6 fuori è giorno
el(bianco('Fuori era giorno.', CORS(62)), 540, 300, 36.7, ing='scrivi')
el(timbro('CASO CHIUSO', 80, -4), 540, 460, 38.2, ing='slam')
# FINE Achille
N.chiusura('Nessuno indaga', 'DA SOLO', T_ACH + 3.6, 'LE SEGUIAMO INSIEME', T_ACH + 6.1, finale=True)
N.fondo_fine('1', 4)

if __name__ == '__main__':
    N.main()
