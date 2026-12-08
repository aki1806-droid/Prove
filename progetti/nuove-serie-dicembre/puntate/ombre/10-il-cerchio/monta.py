"""Teatro d'ombre, puntata 10: «Il cerchio» (finale: nessuno resta fuori). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Ombre_10_Il_cerchio_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratrice Serena con atempo 1,06, chiusura Achille nuovo 1 con atempo 1,12; tempi già divisi.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 33.7
DUR = 44.4
SC = [(0, 5.09, '1'), (5.09, 10.40, '2'), (10.40, 16.36, '3'), (16.36, 22.70, '4'), (22.70, 29.02, '5'), (29.02, 33.4, '6'), (33.4, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Ombre_10_Il_cerchio_9x16.mp4')
el = rv.el

# S1 0 - 5.09  «C'era una piazza, la sera…»
titolo(el, 10, 'Il cerchio')
# S2 5.09 - 10.40
el(banda([testo('Arrivò la donna', FELL_I(60), CREMA), testo('con la lanterna,', FELL_I(60), AMBRA_C)]), 540, 330, 5.15, ing='srotola')
el(banda([testo('il guardiano con le chiavi,', FELL_I(54), CREMA)]), 540, 1480, 6.85, ing='scrivi')
el(banda([testo('le tessitrici con il loro filo.', FELL_I(54), AMBRA_C)]), 540, 1685, 8.35, ing='scrivi')
# S3 10.40 - 16.36
el(banda([testo('E poi chi aveva contato', FELL_I(60), CREMA), testo('le sue ore,', FELL_I(60), AMBRA_C)]), 540, 330, 10.45, ing='srotola')
el(banda([testo('chi aveva cercato i gradini,', FELL_I(54), CREMA)]), 540, 1480, 12.5, ing='scrivi')
el(banda([testo('chi aveva costruito un ponte di carta.', FELL_I(48), AMBRA_C)]), 540, 1685, 14.0, ing='scrivi')
# S4 16.36 - 22.70
el(banda([testo('Ognuno aveva fatto', FELL_I(60), CREMA), testo('un pezzo di strada da solo', FELL_I(58), CREMA)]), 540, 330, 16.4, ing='srotola')
el(banda([testo('Ma nessuno, da solo,', FELL_I(56), CREMA)]), 540, 1480, 19.4, ing='scrivi')
el(banda([testo('ERA ARRIVATO FINO IN FONDO', SC_(48), BRACE)]), 540, 1685, 20.9, ing='slam')
# S5 22.70 - 29.02
el(banda([testo('Si presero per mano', FELL_I(60), CREMA), testo('e formarono un cerchio', FELL_I(64), AMBRA)]), 540, 330, 22.75, ing='srotola')
el(banda([testo('E ogni volta che arrivava qualcuno,', FELL_I(48), CREMA)]), 540, 1500, 25.55, ing='scrivi')
el(banda([testo('IL CERCHIO SI ALLARGAVA', SC_(54), AMBRA)]), 540, 1685, 27.4, ing='slam')
# S6 29.02 - 33.4  la morale
el(banda([testo('In un cerchio', FELL_I(64), CREMA), testo('non c’è un primo né un ultimo.', FELL_I(60), AMBRA_C),
          testo('E nessuno resta fuori.', FELL_I(74), AMBRA)], larg=980, pad=(40, 30)), 540, 1620, 29.1, ing='srotola')
# FINE 33.4 - DUR  Achille
chiusura(el, T_ACH, [('Ogni storia di questo teatro', 0), ('è anche la tua.', 1.45)], T_ACH + 3.1,
         'Entra nel cerchio:', 'NESSUNO RESTA FUORI', T_ACH + 5.75, finale=True)
rv.fondo_fine = fondo_fine(rv, '6', 4)

if __name__ == '__main__':
    rv.main()
