"""Noir di corsia, fascicolo 9: «Ombre sulla graduatoria». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Noir_09_Ombre_sulla_graduatoria_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (flow in ../voci.txt); tempi = parole ElevenLabs / 1,12.
Nessun dato specifico: regola generale sulle graduatorie (verifica del punteggio, richiesta di correzione nei termini del bando)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 34.58
DUR = 43.48
SC = [(0, 6.04, '1'), (6.04, 11.12, '2'), (11.12, 18.66, '3'), (18.66, 24.04, '4'), (24.04, 29.9, '5'), (29.9, 34.4, '6'), (34.4, DUR, 'fine')]
N = Noir(R, SC, DUR, T_ACH, 'Noir_09_Ombre_sulla_graduatoria_9x16.mp4')
el = N.el

# S1 la graduatoria
N.apertura(9, ['Ombre sulla', 'graduatoria'], 2.0)
el(timbro('TRE POSTI PIÙ IN BASSO', 52, -4), 600, 1080, 4.2, ing='slam')
# S2 il conto a casa
el(bianco('Era il suo.', GLOOCK(96)), 540, 300, 6.2, ing='slam')
el(scheda([testo('Aveva contato i punti a casa,', CORS(46), NERO), testo('due volte.', MAC_B(44), NERO)], 2, inclin=2), 540, 1500, 7.2, ing='vola')
el(timbro('IL RISULTATO NON ERA QUELLO', 46, 3), 540, 1720, 9.4, ing='slam')
# S3 gli errori
el(bianco('Nessun complotto,', GLOOCK(76)), 540, 290, 11.2, ing='slam')
el(bianco('probabilmente.', CORS(58)), 540, 410, 12.0, ing='scrivi')
for i, (righe, t) in enumerate([([testo('un titolo non contato', CORS(50), NERO)], 13.0),
                                ([testo('un servizio letto male', CORS(50), NERO)], 14.2)]):
    el(scheda(righe, 3 + i, inclin=(-2, 1)[i], pad=(40, 16)), 540, (1380, 1560)[i], t, ing='vola')
el(timbro('QUASI SEMPRE ERRORI', 58, -3), 540, 1760, 15.7, ing='slam')
# S4 l'indizio
el(timbro('L’INDIZIO', 70, -4), 540, 330, 18.8, ing='slam')
el(bianco('era nel bando', CORS(50)), 540, 490, 19.3, ing='scrivi')
el(scheda([testo('come si controlla', CORS(48), NERO), testo('la graduatoria', GLOOCK(60), NERO)], 5, inclin=-2, pad=(40, 16)), 540, 1360, 20.2, ing='vola')
el(scheda([testo('entro quando chiedere', CORS(46), NERO), testo('una correzione', GLOOCK(60), ROSSO)], 6, inclin=1, pad=(40, 16)), 540, 1620, 22.0, ing='vola')
# S5 la regola
N.regola('NONA', 24.14, [testo('Il punteggio non si accetta', CORS(48), NERO), testo('sulla fiducia.', GLOOCK(80), ROSSO)], 25.6)
el(scheda([testo('SI RIFÀ IL CONTO, TITOLO PER TITOLO', MAC_B(34), NERO)], 9, inclin=1), 540, 1800, 27.8, ing='vola')
# S6 le ombre
el(bianco('Le ombre', CORS(60)), 540, 300, 32.4, ing='scrivi')
el(bianco('si erano già accorciate.', GLOOCK(64)), 540, 420, 33.0, ing='scrivi')
# FINE Achille
N.chiusura('Se il punteggio non torna,', 'PORTACI I DOCUMENTI', T_ACH + 5.4, 'LO RICONTIAMO INSIEME', T_ACH + 6.8)
N.fondo_fine('1', 4)

if __name__ == '__main__':
    N.main()
