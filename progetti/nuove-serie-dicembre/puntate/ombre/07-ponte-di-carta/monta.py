"""Teatro d'ombre, puntata 7: «Il ponte di carta» (i diritti messi per iscritto). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Ombre_07_Il_ponte_di_carta_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratrice Serena con atempo 1,06, chiusura Achille nuovo 1 con atempo 1,12; tempi già divisi.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 34.9
DUR = 45.6
SC = [(0, 5.40, '1'), (5.40, 12.11, '2'), (12.11, 18.30, '3'), (18.30, 24.04, '4'), (24.04, 29.85, '5'), (29.85, 34.6, '6'), (34.6, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Ombre_07_Il_ponte_di_carta_9x16.mp4')
el = rv.el

# S1 0 - 5.40  «C'era un fiume largo fra il reparto e gli uffici…»
titolo(el, 7, 'Il ponte di carta')
# S2 5.40 - 12.11
el(banda([testo('Ogni richiesta', FELL_I(62), CREMA), testo('partiva a voce', FELL_I(62), CREMA)]), 540, 330, 5.45, ing='srotola')
el(banda([testo('E a metà del fiume,', FELL_I(56), CREMA)]), 540, 1480, 8.7, ing='scrivi')
el(banda([testo('LA CORRENTE SE LA PORTAVA VIA', SC_(50), BRACE)]), 540, 1660, 9.95, ing='slam')
# S3 12.11 - 18.30
el(banda([testo('Era stanca di gridare', FELL_I(62), CREMA)]), 540, 330, 12.15, ing='srotola')
el(banda([testo('Prese un foglio,', FELL_I(58), CREMA), testo('scrisse la sua richiesta', FELL_I(58), AMBRA_C)]), 540, 1480, 14.25, ing='scrivi')
el(banda([testo('e lo posò sull’acqua.', FELL_I(56), AMBRA)]), 540, 1735, 16.7, ing='scrivi')
# S4 18.30 - 24.04
el(banda([testo('Il foglio', FELL_I(62), CREMA), testo('NON AFFONDÒ', SC_(80), AMBRA)]), 540, 330, 18.35, ing='slam')
el(banda([testo('Ne aggiunse un altro, poi un altro ancora,', FELL_I(48), CREMA)]), 540, 1470, 19.9, ing='scrivi')
el(banda([testo('CON LA DATA E LA FIRMA', SC_(56), AMBRA)]), 540, 1680, 22.25, ing='slam')
# S5 24.04 - 29.85
el(banda([testo('Foglio dopo foglio', FELL_I(62), CREMA), testo('nacque un ponte', FELL_I(66), AMBRA)]), 540, 330, 24.1, ing='srotola')
el(banda([testo('E su quel ponte cominciarono', FELL_I(56), CREMA), testo('a passare anche gli altri.', FELL_I(56), CREMA)]), 540, 1540, 26.55, ing='scrivi')
# S6 29.85 - 34.6  la morale
el(banda([testo('Le parole dette,', FELL_I(64), CREMA), testo('le porta via il fiume.', FELL_I(64), AMBRA_C),
          testo('Quelle scritte restano.', FELL_I(74), AMBRA)], larg=980, pad=(40, 30)), 540, 1560, 29.9, ing='srotola')
# FINE 34.6 - DUR  Achille
chiusura(el, T_ACH, [('Una richiesta scritta', 0), ('pesa più di cento dette', 1.1), ('in corridoio.', 2.0)], T_ACH + 3.3,
         'Scriviamola', 'INSIEME', T_ACH + 6.9)
rv.fondo_fine = fondo_fine(rv, '6', 4)

if __name__ == '__main__':
    rv.main()
