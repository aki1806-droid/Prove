"""Teatro d'ombre, puntata 4: «Il pozzo delle ore» (il tempo di lavoro in più). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Ombre_04_Il_pozzo_delle_ore_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratrice Serena con atempo 1,06, chiusura Achille nuovo 1 con atempo 1,12; tempi già divisi.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 35.8
DUR = 45.6
SC = [(0, 5.77, '1'), (5.77, 12.28, '2'), (12.28, 17.19, '3'), (17.19, 24.66, '4'), (24.66, 30.92, '5'), (30.92, 35.5, '6'), (35.5, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Ombre_04_Il_pozzo_delle_ore_9x16.mp4')
el = rv.el

# S1 0 - 5.77  «C'era un pozzo nel cortile di un grande ospedale…»
titolo(el, 4, 'Il pozzo delle ore')
# S2 5.77 - 12.28
el(banda([testo('Non monete:', FELL_I(62), CREMA), testo('MINUTI', SC_(90), AMBRA)]), 540, 330, 5.85, ing='srotola')
el(banda([testo('Dieci prima del turno, venti dopo,', FELL_I(52), CREMA)]), 540, 1480, 7.7, ing='scrivi')
el(banda([testo('un’ora intera quando mancava qualcuno.', FELL_I(48), AMBRA)]), 540, 1660, 10.0, ing='scrivi')
# S3 12.28 - 17.19
el(banda([testo('Il pozzo', FELL_I(62), CREMA), testo('non si riempiva mai', FELL_I(62), CREMA)]), 540, 1540, 12.35, ing='srotola')
el(banda([testo('NESSUNO TENEVA IL CONTO', SC_(60), BRACE)]), 540, 1790, 14.25, ing='slam')
# S4 17.19 - 24.66
el(banda([testo('Una sera si sporse sul bordo', FELL_I(54), CREMA)]), 540, 1440, 17.3, ing='srotola')
el(banda([testo('e sentì l’eco delle ore perdute:', FELL_I(52), AMBRA_C)]), 540, 1615, 20.0, ing='scrivi')
el(banda([testo('CENE · LETTURE · SONNI', SC_(60), AMBRA)]), 540, 1780, 22.4, ing='slam')
# S5 24.66 - 30.92
el(banda([testo('Il giorno dopo', FELL_I(60), CREMA), testo('cominciò a scriverle', FELL_I(60), CREMA)]), 540, 330, 24.75, ing='srotola')
el(banda([testo('UNA PER UNA', SC_(80), AMBRA)]), 540, 1480, 26.55, ing='slam')
el(banda([testo('E altri, accanto a lei, facevano lo stesso.', FELL_I(46), CREMA)]), 540, 1665, 27.5, ing='scrivi')
# S6 30.92 - 35.5  la morale
el(banda([testo('Il tempo dato al lavoro', FELL_I(64), CREMA), testo('non è un regalo nel pozzo.', FELL_I(64), AMBRA_C),
          testo('È tempo che si conta.', FELL_I(74), AMBRA)], larg=980, pad=(40, 30)), 540, 1560, 31.0, ing='srotola')
# FINE 35.5 - DUR  Achille
chiusura(el, T_ACH, [('Ogni minuto in più', 0), ('ha un valore.', 1.0)], T_ACH + 3.0,
         'Il tempo dato', 'SI CONTA', T_ACH + 4.9)
rv.fondo_fine = fondo_fine(rv, '6', 4)

if __name__ == '__main__':
    rv.main()
