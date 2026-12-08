"""Noir di corsia, fascicolo 3: «Il mistero dei minuti di vestizione». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Noir_03_Il_mistero_dei_minuti_di_vestizione_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (flow in ../voci.txt); tempi = parole ElevenLabs / 1,12.
Fonte: discorso dell'assemblea del 7/12/2026 (ipotesi di CCNL: fino a 10 minuti di vestizione nell'orario se risultano dalle timbrature)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 41.66
DUR = 52.05
SC = [(0, 7.19, '1'), (7.19, 15.44, '2'), (15.44, 23.58, '3'), (23.58, 31.69, '4'), (31.69, 36.97, '5'), (36.97, 41.5, '6'), (41.5, DUR, 'fine')]
N = Noir(R, SC, DUR, T_ACH, 'Noir_03_Il_mistero_dei_minuti_di_vestizione_9x16.mp4')
el = N.el

# S1 il cliente
N.apertura(3, ['Il mistero dei', 'minuti di vestizione'], 2.6)
# S2 il caso
el(scheda([testo('IL CASO:', MAC_B(46), NERO), testo('dieci minuti al giorno.', CORS(58), NERO)], 2, inclin=2), 440, 330, 9.4, ing='vola')
el(bianco('prima e dopo il turno', CORS(56)), 540, 540, 11.9, ing='scrivi')
el(timbro('NON RISULTAVANO', 64, -5), 540, 1600, 13.6, ing='slam')
# S3 due conti
el(bianco('Dieci minuti…', GLOOCK(100)), 540, 300, 16.8, ing='slam')
for i, (s, t) in enumerate([('per ogni turno,', 17.45), ('per ogni collega,', 18.4), ('per un anno intero.', 19.4)]):
    el(scheda([testo(s, MAC(46), NERO)], 4 + i, inclin=(-2, 1, -1)[i], pad=(36, 14)), 540, 1380 + i * 140, t, ing='vola')
el(timbro('ERA TEMPO DI VITA', 56, 3), 540, 1820, 22.1, ing='slam')
# S4 l'indizio
el(timbro('L’INDIZIO', 70, -4), 540, 330, 23.7, ing='slam')
el(bianco('nel nuovo contratto, ancora un’ipotesi', CORS(44)), 540, 500, 24.6, ing='scrivi')
el(scheda([testo('fino a 10 minuti', GLOOCK(84), ROSSO), testo('per vestizione e svestizione', CORS(50), NERO),
           testo('dentro l’orario,', CORS(50), NERO), testo('se risultano dalle timbrature', MAC(38), NERO)], 7, larg=940), 540, 1560, 26.6, ing='srotola')
# S5 la regola
N.regola('TERZA', 31.8, [testo('Il tempo che non timbri,', CORS(58), NERO), testo('per gli altri', CORS(58), NERO),
                         testo('non l’hai mai lavorato.', GLOOCK(70), ROSSO)], 33.3)
# S6 l'uscita nella pioggia
el(bianco('Passò dal marcatempo.', CORS(60)), 540, 300, 38.2, ing='scrivi')
el(bianco('Prima di cambiarsi, questa volta.', GLOOCK(58)), 540, 420, 39.6, ing='scrivi')
# FINE Achille
N.chiusura('Vestirsi', 'È GIÀ LAVORO', T_ACH + 3.3, 'NON PER ORDINE DI SERVIZIO', T_ACH + 7.2)
N.fondo_fine('1', 4)

if __name__ == '__main__':
    N.main()
