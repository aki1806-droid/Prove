"""Atlante delle terre di corsia, tavola VII: «Lo Stretto dei Permessi» (i permessi). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Atlante_07_Stretto_dei_Permessi_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (Tommaso Eramo, chiusura Achille nuovo 1) con atempo 1,12; tempi già divisi per 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 35.7
DUR = 46.9
SC = [(0, 4.85, '1'), (4.85, 11.5, '2'), (11.5, 17.9, '3'), (17.9, 24.9, '4'), (24.9, 29.8, '5'), (29.8, 35.5, '6'), (35.5, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Atlante_07_Stretto_dei_Permessi_9x16.mp4')
el = rv.el

# S1 0 - 4.85  «Tavola settima: lo Stretto dei Permessi.»
titolo(el, 7, 'Lo Stretto', 'dei Permessi', 2.1, 3.35, 3.75)
# S2 4.85 - 11.5  un passaggio fra due coste
el(nota([testo('Un passaggio stretto', FELL_I(56), INK), testo('fra due coste', FELL_I(56), INK)], 21, larg=820),
   540, 300, 4.95, ing='srotola')
el(nota([testo('il lavoro', FELL_I(56), INK)], 23, pad=(34, 12), inclin=-3), 270, 1000, 6.95, ing='vola')
el(nota([testo('la vita', FELL_I(56), VERDE)], 24, pad=(34, 12), inclin=3), 810, 1000, 8.25, ing='vola')
el(nota([testo('Prima o poi,', FELL_I(58), INK), testo('CI PASSANO TUTTI', SC_(62), ROSSO)], 22, pad=(44, 16)), 540, 1410, 9.55, ing='slam')
# S3 11.5 - 17.9  cosa bisogna sapere
el(nota([testo('Per attraversarlo', FELL_I(56), INK), testo('BISOGNA SAPERE', SC_(60), ROSSO)], 31, larg=800), 540, 820, 11.6)
legenda(el, 'Legenda:', [('quale permesso spetta', 13.05), ('per quanti giorni', 14.4), ('con quale preavviso', 15.4),
                         ('con quali documenti', 16.55)], 12.5, y=1100)
# S4 17.9 - 24.9  le correnti
el(nota([testo('Le correnti trascinano via', FELL_I(56), INK)], 40, larg=860), 540, 270, 18.0, ing='srotola')
el(nota([testo('CHI NON LO CONOSCE', SC_(64), ROSSO)], 41, pad=(44, 14)), 540, 440, 19.2, ing='slam')
for i, (s, t, g) in enumerate([('un permesso nella forma sbagliata', 20.3, -4), ('un giorno perso', 22.35, 3),
                               ('un diritto mai usato', 23.35, -2)]):
    el(nota([testo(s, FELL_I(58), INK)], 42 + i, pad=(40, 16), inclin=g, bordo=False), 540 + (i - 1) * 40, 1350 + i * 175, t, ing='vola')
# S5 24.9 - 29.8  chi passa senza urti
el(nota([testo('Chi passa senza urti…', MANO(80), VERDE)], 50, larg=820), 540, 250, 25.0, ing='srotola')
el(nota([testo('ha letto la carta', FELL_I(58), INK), testo('prima di partire', FELL_I(66), ROSSO)], 51, larg=820), 540, 460, 26.05, ing='slideL')
el(nota([testo('sa cosa chiedere,', FELL_I(58), INK), testo('e come.', FELL_I(66), VERDE)], 52, larg=820), 540, 690, 27.95, ing='slideR')
# S6 29.8 - 35.5  nota del cartografo
el(testo('Nota del cartografo', MANO(84), ROSSO), 560, 330, 29.9, ing='scrivi')
el(testo('Uno stretto', FELL_I(80), INK), 540, 520, 31.3, ing='scrivi')
el(testo('non è un muro.', FELL_I(80), INK), 540, 615, 32.0, ing='scrivi')
el(testo('È un passaggio,', FELL_I(92), VERDE), 540, 800, 32.95, ing='scrivi')
el(testo('per chi conosce le correnti.', FELL_I(70), VERDE), 540, 905, 34.0, ing='scrivi')
# FINE 35.5 - DUR  Achille
chiusura(el, T_ACH, 'Vediamolo insieme.', 'quale permesso ti spetta, e come chiederlo', T_ACH + 6.1)
rv.fondo_fine = fondo_fine(rv, '6', 3)

if __name__ == '__main__':
    rv.main()
