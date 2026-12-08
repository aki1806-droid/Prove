"""Noir di corsia, fascicolo 4: «Delitto al cambio turno». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Noir_04_Delitto_al_cambio_turno_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (flow in ../voci.txt); tempi = parole ElevenLabs / 1,12.
Fonte: discorso dell'assemblea del 7/12/2026 (ipotesi di CCNL: turni entro il 20 del mese prima, 11 ore di riposo, massimo 12 ore)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 36.38
DUR = 46.5
SC = [(0, 6.04, '1'), (6.04, 12.33, '2'), (12.33, 17.51, '3'), (17.51, 26.16, '4'), (26.16, 31.78, '5'), (31.78, 36.2, '6'), (36.2, DUR, 'fine')]
N = Noir(R, SC, DUR, T_ACH, 'Noir_04_Delitto_al_cambio_turno_9x16.mp4')
el = N.el

# S1 il cliente
N.apertura(4, ['Delitto al', 'cambio turno'], 2.0)
# S2 il messaggio
el(scheda([testo('UN MESSAGGIO:', MAC_B(46), NERO), testo('domani, turno di notte.', CORS(58), NERO)], 2, inclin=2), 440, 330, 7.2, ing='vola')
el(bianco('L’aveva scoperto il giorno prima.', CORS(52)), 540, 540, 10.0, ing='scrivi')
el(timbro('NON ERA LA PRIMA VOLTA', 52, -5), 540, 1620, 11.0, ing='slam')
# S3 il colpevole
el(bianco('Il colpevole', GLOOCK(96)), 540, 280, 12.5, ing='slam')
el(bianco('non aveva un volto.', CORS(60)), 540, 410, 13.1, ing='scrivi')
el(scheda([testo('Solo un foglio dei turni', MAC(42), NERO), testo('che cambiava di continuo,', MAC(42), NERO)], 3), 540, 1540, 14.6, ing='srotola')
el(timbro('SENZA PREAVVISO', 60, 3), 540, 1740, 16.5, ing='slam')
# S4 l'indizio
el(timbro('L’INDIZIO', 70, -4), 540, 330, 17.6, ing='slam')
el(bianco('nel nuovo contratto, ancora un’ipotesi', CORS(44)), 540, 500, 18.6, ing='scrivi')
for i, (righe, t) in enumerate([([testo('turni pubblicati', CORS(48), NERO), testo('entro il 20 del mese prima', MAC_B(40), NERO)], 20.6),
                                ([testo('11 ore di riposo', GLOOCK(64), NERO)], 23.2),
                                ([testo('mai più di 12 ore di fila', GLOOCK(56), ROSSO)], 24.5)]):
    el(scheda(righe, 5 + i, inclin=(-2, 1, -1)[i], pad=(40, 16)), 540, (1330, 1560, 1730)[i], t, ing='vola')
# S5 la regola
N.regola('QUARTA', 26.3, [testo('Un cambio turno imposto', CORS(58), NERO), testo('si annota.', GLOOCK(84), ROSSO)], 27.7)
el(scheda([testo('DATA · ORA · CHI L’HA CHIESTO', MAC_B(40), NERO)], 9, inclin=1), 540, 1800, 30.05, ing='vola')
# S6 l'uscita nella pioggia
el(bianco('Il primo appunto', CORS(62)), 540, 300, 34.0, ing='scrivi')
el(bianco('di un lungo fascicolo.', GLOOCK(72)), 540, 420, 34.7, ing='scrivi')
# FINE Achille
N.chiusura('I turni si programmano,', 'NON SI IMPROVVISANO', T_ACH + 3.2, 'SE CAMBIANO ALL’ULTIMO, SCRIVICI', T_ACH + 7.8)
N.fondo_fine('1', 4)

if __name__ == '__main__':
    N.main()
