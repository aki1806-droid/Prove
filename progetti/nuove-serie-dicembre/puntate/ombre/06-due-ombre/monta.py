"""Teatro d'ombre, puntata 6: «Le due ombre» (la stanchezza che ti segue a casa). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Ombre_06_Le_due_ombre_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratrice Serena con atempo 1,06, chiusura Achille nuovo 1 con atempo 1,12; tempi già divisi.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 35.0
DUR = 46.6
SC = [(0, 4.53, '1'), (4.53, 11.45, '2'), (11.45, 17.43, '3'), (17.43, 23.77, '4'), (23.77, 29.36, '5'), (29.36, 34.7, '6'), (34.7, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Ombre_06_Le_due_ombre_9x16.mp4')
el = rv.el

# S1 0 - 4.53  «C'era un uomo che ogni sera tornava a casa con due ombre invece di una.»
titolo(el, 6, 'Le due ombre')
# S2 4.53 - 11.45
el(banda([testo('La prima era la sua.', FELL_I(62), CREMA)]), 540, 330, 4.6, ing='srotola')
el(banda([testo('La seconda: più lunga,', FELL_I(58), CREMA), testo('più pesante', FELL_I(58), AMBRA_C)]), 540, 1480, 6.45, ing='scrivi')
el(banda([testo('L’AVEVA SEGUITO FUORI DAL REPARTO', SC_(46), BRACE)]), 540, 1700, 9.4, ing='slam')
# S3 11.45 - 17.43
el(banda([testo('A tavola', FELL_I(62), CREMA), testo('gli toglieva la voce', FELL_I(62), AMBRA)]), 540, 330, 11.5, ing='srotola')
el(banda([testo('Nel letto', FELL_I(62), CREMA), testo('gli toglieva il sonno', FELL_I(62), AMBRA)]), 540, 1540, 14.6, ing='srotola')
# S4 17.43 - 23.77
el(banda([testo('Chi gli voleva bene', FELL_I(60), CREMA), testo('la vedeva, e non capiva', FELL_I(60), CREMA)]), 540, 330, 17.5, ing='srotola')
el(banda([testo('Lui la vedeva, e taceva:', FELL_I(56), CREMA)]), 540, 1480, 20.15, ing='scrivi')
el(banda([testo('pensava che fosse normale.', FELL_I(58), AMBRA)]), 540, 1650, 22.1, ing='scrivi')
# S5 23.77 - 29.36
el(banda([testo('Una sera', FELL_I(60), CREMA), testo('ne parlò con un collega', FELL_I(60), CREMA)]), 540, 330, 23.85, ing='srotola')
el(banda([testo('Anche lui, la sera,', FELL_I(58), CREMA)]), 540, 1480, 25.6, ing='scrivi')
el(banda([testo('TORNAVA CON DUE OMBRE', SC_(58), AMBRA)]), 540, 1650, 28.0, ing='slam')
# S6 29.36 - 34.7  la morale
el(banda([testo('La stanchezza detta ad alta voce', FELL_I(58), CREMA), testo('pesa la metà.', FELL_I(70), AMBRA_C),
          testo('Chiamata per nome, si può cambiare.', FELL_I(60), AMBRA)], larg=980, pad=(40, 30)), 540, 1560, 29.45, ing='srotola')
# FINE 34.7 - DUR  Achille
chiusura(el, T_ACH, [('Se il lavoro ti segue a casa,', 0), ('non è una debolezza.', 1.7)], T_ACH + 3.2,
         'Carichi e turni:', 'PARLIAMONE', T_ACH + 6.2)
rv.fondo_fine = fondo_fine(rv, '6', 4)

if __name__ == '__main__':
    rv.main()
