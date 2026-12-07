"""Atlante delle terre di corsia, tavola IX: «L'Arcipelago della Formazione» (corsi, ECM, formazione in orario). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Atlante_09_Arcipelago_della_Formazione_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (Tommaso Eramo, chiusura Achille nuovo 1) con atempo 1,12; tempi già divisi per 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 34.0
DUR = 44.6
SC = [(0, 4.75, '1'), (4.75, 10.35, '2'), (10.35, 15.95, '3'), (15.95, 22.3, '4'), (22.3, 28.05, '5'), (28.05, 33.8, '6'), (33.8, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Atlante_09_Arcipelago_della_Formazione_9x16.mp4')
el = rv.el

# S1 0 - 4.75  «Tavola nona: l'Arcipelago della Formazione.»
titolo(el, 9, "L'Arcipelago", 'della Formazione', 2.0, 2.95, 3.6, col2=VERDE)
# S2 4.75 - 10.35  tante isole sparse
el(nota([testo('Tante isole sparse', FELL_I(58), INK)], 21, larg=820), 540, 330, 4.9, ing='srotola')
el(nota([testo('una per ogni corso', FELL_I(56), INK)], 22, pad=(40, 14), inclin=-2, bordo=False), 540, 1230, 6.6, ing='vola')
el(nota([testo('OGNI AGGIORNAMENTO', SC_(52), INK)], 23, pad=(40, 14)), 540, 1410, 7.8, ing='slam')
el(nota([testo('OGNI CREDITO DA RACCOGLIERE', SC_(50), ROSSO)], 24, pad=(40, 14)), 540, 1570, 8.9, ing='slam')
# S3 10.35 - 15.95  per navigarlo
el(nota([testo('Per navigarlo', FELL_I(56), INK), testo('BISOGNA SAPERE', SC_(60), ROSSO)], 31, larg=800), 540, 820, 10.45)
legenda(el, 'Legenda:', [('quali corsi sono obbligatori', 11.95), ('quali si fanno in orario', 13.55),
                         ('e chi li paga', 15.1)], 11.4, y=1100)
# S4 15.95 - 22.3  chi naviga a caso
el(nota([testo('Chi naviga a caso', FELL_I(58), INK)], 40, larg=760), 540, 270, 16.05, ing='srotola')
el(nota([testo('SPRECA IL VIAGGIO', SC_(64), ROSSO)], 41, pad=(44, 14)), 540, 440, 17.0, ing='slam')
for i, (s, t, g) in enumerate([('un corso fatto nel tempo libero', 18.15, -4), ('crediti che mancano', 19.8, 3),
                               ('un’occasione che non torna', 20.9, -2)]):
    el(nota([testo(s, FELL_I(56), INK)], 42 + i, pad=(40, 16), inclin=g, bordo=False), 540 + (i - 1) * 30, 1350 + i * 175, t, ing='vola')
# S5 22.3 - 28.05  chi lo esplora bene
el(nota([testo('Chi lo esplora bene', MANO(74), VERDE), testo('sceglie le isole giuste', MANO(74), VERDE)], 50, larg=860), 540, 345, 22.45, ing='srotola')
el(nota([testo('e sa che la formazione è', FELL_I(58), INK)], 51, larg=820), 540, 560, 24.8, ing='slideL')
el(nota([testo('un diritto,', FELL_I(66), VERDE), testo('oltre che un dovere.', FELL_I(60), ROSSO)], 52, larg=820),
   540, 735, 26.2, ing='slideR')
# S6 28.05 - 33.8  nota del cartografo
el(testo('Nota del cartografo', MANO(84), ROSSO), 560, 330, 28.15, ing='scrivi')
el(testo('Ogni isola che visiti', FELL_I(80), INK), 540, 520, 29.4, ing='scrivi')
el(testo('allarga la carta.', FELL_I(72), INK), 540, 615, 30.6, ing='scrivi')
el(testo('E chi la allarga,', FELL_I(70), VERDE), 540, 800, 31.7, ing='scrivi')
el(testo('poi la sa leggere.', FELL_I(80), VERDE), 540, 905, 32.7, ing='scrivi')
# FINE 33.8 - DUR  Achille
chiusura(el, T_ACH, 'Scrivici.', 'guardiamo insieme la tua rotta', T_ACH + 6.0)
rv.fondo_fine = fondo_fine(rv, '6', 3)

if __name__ == '__main__':
    rv.main()
