"""Teatro d'ombre, puntata 5: «La scala senza gradini» (la carriera bloccata). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Ombre_05_La_scala_senza_gradini_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratrice Serena con atempo 1,06, chiusura Achille nuovo 1 con atempo 1,12; tempi già divisi.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 35.2
DUR = 46.6
SC = [(0, 6.23, '1'), (6.23, 12.49, '2'), (12.49, 18.68, '3'), (18.68, 23.8, '4'), (23.8, 30.51, '5'), (30.51, 34.9, '6'), (34.9, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Ombre_05_La_scala_senza_gradini_9x16.mp4')
el = rv.el

# S1 0 - 6.23  «C'era una scala appoggiata al muro di un grande palazzo…»
titolo(el, 5, 'La scala senza gradini')
# S2 6.23 - 12.49
el(banda([testo('Chi arrivava giovane', FELL_I(60), CREMA), testo('la guardava con speranza', FELL_I(60), CREMA)]), 540, 330, 6.3, ing='srotola')
el(banda([testo('Studiava, imparava,', FELL_I(56), CREMA)]), 540, 1480, 9.0, ing='scrivi')
el(banda([testo('aspettava il proprio turno.', FELL_I(56), AMBRA)]), 540, 1650, 10.7, ing='scrivi')
# S3 12.49 - 18.68
el(banda([testo('Ma salendo, i gradini', FELL_I(58), CREMA), testo('erano lontani', FELL_I(58), CREMA)]), 540, 1430, 12.55, ing='srotola')
el(banda([testo('ALCUNI MANCAVANO', SC_(60), BRACE)]), 540, 1640, 15.5, ing='slam')
el(banda([testo('altri non si vedevano proprio.', FELL_I(50), AMBRA_C)]), 540, 1810, 16.8, ing='scrivi')
# S4 18.68 - 23.8
el(banda([testo('Ferma per anni', FELL_I(66), CREMA), testo('allo stesso punto', FELL_I(66), CREMA)]), 540, 300, 18.75, ing='srotola')
el(banda([testo('chiedendosi se il problema', FELL_I(56), CREMA), testo('fosse lei', FELL_I(66), AMBRA)]), 540, 1690, 21.6, ing='scrivi')
# S5 23.8 - 30.51
el(banda([testo('La guardò insieme', FELL_I(60), CREMA), testo('agli altri che aspettavano', FELL_I(60), CREMA)]), 540, 330, 23.85, ing='srotola')
el(banda([testo('Non mancava la forza.', FELL_I(58), CREMA)]), 540, 1480, 27.55, ing='scrivi')
el(banda([testo('MANCAVANO I GRADINI', SC_(66), AMBRA)]), 540, 1650, 29.1, ing='slam')
# S6 30.51 - 34.9  la morale
el(banda([testo('E i gradini, quando mancano,', FELL_I(62), CREMA), testo('si chiedono.', FELL_I(70), AMBRA_C),
          testo('Meglio se in tanti.', FELL_I(74), AMBRA)], larg=980, pad=(40, 30)), 540, 1560, 30.6, ing='srotola')
# FINE 34.9 - DUR  Achille
chiusura(el, T_ACH, [('Se la carriera è ferma,', 0), ('non è detto che dipenda da te.', 1.2)], T_ACH + 3.3,
         'Percorsi e progressioni:', 'GUARDIAMOLI INSIEME', T_ACH + 6.4)
rv.fondo_fine = fondo_fine(rv, '6', 4)

if __name__ == '__main__':
    rv.main()
