"""Noir di corsia, fascicolo 7: «Il bando che nessuno lesse». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Noir_07_Il_bando_che_nessuno_lesse_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (flow in ../voci.txt); tempi = parole ElevenLabs / 1,12.
Nessun dato specifico: regola generale sui bandi (scadenza e allegati)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 34.17
DUR = 44.01
SC = [(0, 6.62, '1'), (6.62, 10.97, '2'), (10.97, 17.02, '3'), (17.02, 23.9, '4'), (23.9, 30.43, '5'), (30.43, 34.0, '6'), (34.0, DUR, 'fine')]
N = Noir(R, SC, DUR, T_ACH, 'Noir_07_Il_bando_che_nessuno_lesse_9x16.mp4')
el = N.el

# S1 il ritardo
N.apertura(7, ['Il bando che', 'nessuno lesse'], 2.0)
el(bianco('La faccia di chi ha perso un treno.', CORS(48)), 540, 1080, 5.5, ing='scrivi')
# S2 il bando
el(bianco('Un bando.', GLOOCK(96)), 540, 300, 6.8, ing='slam')
el(bianco('Quello che aspettava da anni.', CORS(54)), 540, 430, 7.7, ing='scrivi')
el(timbro('SCADUTO DA DUE GIORNI', 58, -4), 540, 1700, 9.5, ing='slam')
# S3 nessuno l'aveva detto
el(scheda([testo('Pubblicato,', CORS(52), NERO), testo('tutto regolare.', MAC_B(44), NERO)], 2, inclin=2), 540, 330, 12.5, ing='vola')
el(scheda([testo('Nessuno glielo aveva detto,', CORS(48), NERO), testo('e lui non era andato a cercarlo.', MAC(36), ROSSO)], 3), 540, 1560, 13.9, ing='srotola')
# S4 l'indizio
el(timbro('L’INDIZIO', 70, -4), 540, 330, 17.1, ing='slam')
el(bianco('in fondo alla pagina, in piccolo', CORS(46)), 540, 490, 17.6, ing='scrivi')
for i, (righe, t) in enumerate([([testo('data di scadenza', GLOOCK(60), NERO)], 19.7),
                                ([testo('documenti da allegare', GLOOCK(54), NERO)], 20.6),
                                ([testo('Due righe che valgono', CORS(46), NERO), testo('un posto.', GLOOCK(64), ROSSO)], 22.1)]):
    el(scheda(righe, 5 + i, inclin=(-2, 1, -1)[i], pad=(40, 16)), 540, (1300, 1480, 1690)[i], t, ing='vola')
# S5 la regola
N.regola('SETTIMA', 24.0, [testo('I bandi', CORS(58), NERO), testo('non ti cercano.', GLOOCK(80), ROSSO)], 25.6)
el(scheda([testo('LEGGI FINO ALL’ULTIMA RIGA', MAC_B(40), NERO)], 9, inclin=1), 540, 1800, 28.9, ing='vola')
# S6 il prossimo
el(bianco('Il prossimo bando', CORS(60)), 540, 300, 31.6, ing='scrivi')
el(bianco('l’avrebbe visto per primo.', GLOOCK(64)), 540, 420, 32.5, ing='scrivi')
# FINE Achille
N.chiusura('Quando esce un bando', 'LO SCRIVIAMO', T_ACH + 4.5, 'NON PERDERE LA SCADENZA', T_ACH + 7.6)
N.fondo_fine('1', 4)

if __name__ == '__main__':
    N.main()
