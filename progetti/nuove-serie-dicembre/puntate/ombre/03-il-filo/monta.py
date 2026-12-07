"""Teatro d'ombre, puntata 3: «Il filo» (la solidarietà fra colleghi). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Ombre_03_Il_filo_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratrice Serena con atempo 1,06, chiusura Achille nuovo 1 con atempo 1,12; tempi già divisi.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 36.5
DUR = 46.2
SC = [(0, 5.79, '1'), (5.79, 11.83, '2'), (11.83, 18.49, '3'), (18.49, 24.58, '4'), (24.58, 31.0, '5'), (31.0, 36.2, '6'), (36.2, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Ombre_03_Il_filo_9x16.mp4')
el = rv.el

# S1 0 - 5.79  «C'erano due tessitrici… una di giorno e una di notte.»
titolo(el, 3, 'Il filo')
# S2 5.79 - 11.83
el(banda([testo('Non si vedevano', FELL_I(66), CREMA), testo('quasi mai', FELL_I(66), CREMA)]), 540, 330, 5.95, ing='srotola')
el(banda([testo('Si lasciavano soltanto il filo,', FELL_I(54), CREMA)]), 540, 1480, 8.6, ing='scrivi')
el(banda([testo('annodato dove l’altra l’aveva lasciato.', FELL_I(48), AMBRA)]), 540, 1630, 9.5, ing='scrivi')
# S3 11.83 - 18.49
el(banda([testo('Un giorno', FELL_I(62), CREMA), testo('il filo si spezzò', FELL_I(66), BRACE)]), 540, 300, 11.95, ing='srotola')
el(banda([testo('Ognuna pensò che fosse', FELL_I(54), CREMA), testo('colpa dell’altra', FELL_I(54), CREMA)]), 540, 1500, 14.15, ing='fade')
el(banda([testo('IL TELAIO RIMASE FERMO', SC_(64), BRACE)]), 540, 1700, 16.4, ing='slam')
# S4 18.49 - 24.58
el(banda([testo('Poi trovò un biglietto', FELL_I(60), CREMA), testo('legato al nodo', FELL_I(60), CREMA)]), 540, 300, 18.6, ing='srotola')
el(banda([testo('«Anche io sono stanca.', FELL_I(60), AMBRA_C)]), 540, 1500, 21.6, ing='scrivi')
el(banda([testo('Riprendiamo insieme?»', FELL_I(66), AMBRA)]), 540, 1660, 23.2, ing='scrivi')
# S5 24.58 - 31.0
el(banda([testo('Si aspettarono al cambio', FELL_I(60), CREMA)]), 540, 330, 25.6, ing='srotola')
el(banda([testo('A QUATTRO MANI', SC_(80), AMBRA)]), 540, 1480, 28.05, ing='slam')
el(banda([testo('e la tela tornò a crescere.', FELL_I(56), CREMA)]), 540, 1650, 29.1, ing='scrivi')
# S6 31.0 - 36.2  la morale
el(banda([testo('Un filo si spezza', FELL_I(66), CREMA), testo('da solo.', FELL_I(66), AMBRA_C),
          testo('Ma si riannoda solo in due.', FELL_I(72), AMBRA)], larg=980, pad=(40, 30)), 540, 1560, 31.1, ing='srotola')
# FINE 36.2 - DUR  Achille
chiusura(el, T_ACH, [('Fra un turno e l’altro', 0), ('c’è sempre un collega con te.', 1.0)], T_ACH + 3.1,
         'Il filo,', 'TENIAMOLO INSIEME', T_ACH + 6.5)
rv.fondo_fine = fondo_fine(rv, '6', 4)

if __name__ == '__main__':
    rv.main()
