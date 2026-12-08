"""Teatro d'ombre, puntata 9: «Il seme» (i colleghi appena arrivati). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Ombre_09_Il_seme_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratrice Serena con atempo 1,06, chiusura Achille nuovo 1 con atempo 1,12; tempi già divisi.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 34.2
DUR = 45.2
SC = [(0, 5.09, '1'), (5.09, 11.36, '2'), (11.36, 16.57, '3'), (16.57, 22.74, '4'), (22.74, 29.60, '5'), (29.60, 33.9, '6'), (33.9, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Ombre_09_Il_seme_9x16.mp4')
el = rv.el

# S1 0 - 5.09  «C'era un giardino grande e affollato…»
titolo(el, 9, 'Il seme')
# S2 5.09 - 11.36
el(banda([testo('Era piccolo,', FELL_I(62), CREMA), testo('non conosceva il terreno', FELL_I(58), CREMA)]), 540, 330, 5.15, ing='srotola')
el(banda([testo('non sapeva dove fosse il sole', FELL_I(54), CREMA)]), 540, 1480, 7.75, ing='scrivi')
el(banda([testo('né quando arrivasse la pioggia.', FELL_I(54), AMBRA_C)]), 540, 1660, 9.4, ing='scrivi')
# S3 11.36 - 16.57
el(banda([testo('Le piante più grandi', FELL_I(60), CREMA), testo('erano occupate a crescere', FELL_I(58), CREMA)]), 540, 330, 11.4, ing='srotola')
el(banda([testo('NESSUNO AVEVA TEMPO', SC_(60), BRACE), testo('di spiegargli niente.', FELL_I(56), CREMA)]), 540, 1560, 14.0, ing='slam')
# S4 16.57 - 22.74
el(banda([testo('Il seme provò', FELL_I(62), CREMA), testo('a fare da solo', FELL_I(66), AMBRA_C)]), 540, 330, 16.6, ing='srotola')
el(banda([testo('Ma le radici non trovavano', FELL_I(54), CREMA), testo('la strada,', FELL_I(54), CREMA)]), 540, 1480, 18.9, ing='scrivi')
el(banda([testo('E COMINCIÒ A SECCARE', SC_(56), BRACE)]), 540, 1715, 21.05, ing='slam')
# S5 22.74 - 29.60
el(banda([testo('Poi una pianta vicina', FELL_I(60), CREMA), testo('abbassò un ramo', FELL_I(66), AMBRA)]), 540, 330, 22.8, ing='srotola')
el(banda([testo('gli fece ombra', FELL_I(56), CREMA), testo('nelle ore più calde,', FELL_I(56), CREMA)]), 540, 1540, 25.3, ing='scrivi')
el(banda([testo('e gli mostrò dove scendeva l’acqua.', FELL_I(50), AMBRA_C)]), 540, 1750, 27.3, ing='scrivi')
# S6 29.60 - 33.9  la morale
el(banda([testo('Ogni giardino che dura', FELL_I(64), CREMA), testo('ha qualcuno che si ricorda', FELL_I(64), AMBRA_C),
          testo('com’era essere un seme.', FELL_I(74), AMBRA)], larg=980, pad=(40, 30)), 540, 1580, 29.65, ing='srotola')
# FINE 33.9 - DUR  Achille
chiusura(el, T_ACH, [('Se sei appena arrivato,', 0), ('o se accogli chi arriva,', 1.35)], T_ACH + 3.2,
         'Non siete', 'SOLI', T_ACH + 6.0)
rv.fondo_fine = fondo_fine(rv, '6', 4)

if __name__ == '__main__':
    rv.main()
