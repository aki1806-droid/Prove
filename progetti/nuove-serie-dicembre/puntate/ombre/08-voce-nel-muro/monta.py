"""Teatro d'ombre, puntata 8: «La voce nel muro» (segnalare le aggressioni). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Ombre_08_La_voce_nel_muro_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratrice Serena con atempo 1,06, chiusura Achille nuovo 1 con atempo 1,12; tempi già divisi.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 35.4
DUR = 46.6
SC = [(0, 5.62, '1'), (5.62, 12.26, '2'), (12.26, 18.45, '3'), (18.45, 23.81, '4'), (23.81, 29.98, '5'), (29.98, 35.1, '6'), (35.1, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Ombre_08_La_voce_nel_muro_9x16.mp4')
el = rv.el

# S1 0 - 5.62  «C'era un muro in fondo a un lungo corridoio…»
titolo(el, 8, 'La voce nel muro')
# S2 5.62 - 12.26
el(banda([testo('Era la voce di chi era stato', FELL_I(58), CREMA)]), 540, 330, 5.7, ing='srotola')
el(banda([testo('INSULTATO · SPINTO · MINACCIATO', SC_(48), BRACE)]), 540, 1480, 6.8, ing='slam')
el(banda([testo('e non l’aveva detto', FELL_I(58), CREMA), testo('a nessuno.', FELL_I(58), AMBRA)]), 540, 1680, 10.4, ing='scrivi')
# S3 12.26 - 18.45
el(banda([testo('Ogni volta che qualcuno', FELL_I(60), CREMA), testo('taceva', FELL_I(66), AMBRA_C)]), 540, 330, 12.3, ing='srotola')
el(banda([testo('la sua voce restava', FELL_I(56), CREMA), testo('chiusa nel muro.', FELL_I(56), CREMA)]), 540, 1480, 14.1, ing='scrivi')
el(banda([testo('E IL MURO DIVENTAVA PIÙ ALTO', SC_(48), BRACE)]), 540, 1720, 16.2, ing='slam')
# S4 18.45 - 23.81
el(banda([testo('Un giorno una donna', FELL_I(60), CREMA), testo('appoggiò la mano sulla pietra', FELL_I(56), CREMA)]), 540, 330, 18.5, ing='srotola')
el(banda([testo('e disse', FELL_I(58), CREMA), testo('AD ALTA VOCE', SC_(78), AMBRA)]), 540, 1480, 21.1, ing='slam')
el(banda([testo('quello che le era successo.', FELL_I(56), AMBRA_C)]), 540, 1710, 22.15, ing='scrivi')
# S5 23.81 - 29.98
el(banda([testo('Una pietra cadde', FELL_I(66), AMBRA)]), 540, 330, 23.85, ing='slam')
el(banda([testo('Poi parlò un’altra voce,', FELL_I(56), CREMA), testo('e un’altra ancora.', FELL_I(56), CREMA)]), 540, 1480, 25.2, ing='scrivi')
el(banda([testo('IL MURO COMINCIÒ AD APRIRSI', SC_(48), AMBRA)]), 540, 1720, 28.0, ing='slam')
# S6 29.98 - 35.1  la morale
el(banda([testo('Quello che non si dice,', FELL_I(64), CREMA), testo('resta nel muro.', FELL_I(64), AMBRA_C),
          testo('Quello che si segnala,', FELL_I(64), CREMA), testo('si può fermare.', FELL_I(74), AMBRA)], larg=980, pad=(40, 30)), 540, 1610, 30.05, ing='srotola')
# FINE 35.1 - DUR  Achille
chiusura(el, T_ACH, [('Un’aggressione non fa parte', 0), ('del lavoro.', 1.0), ('E non devi farlo da solo.', 4.0)], T_ACH + 3.1,
         'Si segnala,', 'SEMPRE', T_ACH + 5.4)
rv.fondo_fine = fondo_fine(rv, '6', 4)

if __name__ == '__main__':
    rv.main()
