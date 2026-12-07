"""Atlante delle terre di corsia, tavola VIII: «La Foresta dei Moduli» (domande e scadenze). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Atlante_08_Foresta_dei_Moduli_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (Tommaso Eramo, chiusura Achille nuovo 1) con atempo 1,12; tempi già divisi per 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 35.9
DUR = 46.0
SC = [(0, 4.8, '1'), (4.8, 11.8, '2'), (11.8, 17.6, '3'), (17.6, 23.45, '4'), (23.45, 29.3, '5'), (29.3, 35.7, '6'), (35.7, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Atlante_08_Foresta_dei_Moduli_9x16.mp4')
el = rv.el

# S1 0 - 4.8  «Tavola ottava: la Foresta dei Moduli.»
titolo(el, 8, 'La Foresta', 'dei Moduli', 2.1, 3.35, 3.8, col2=VERDE)
# S2 4.8 - 11.8  cresce ai margini di ogni reparto
el(nota([testo('Cresce ai margini', FELL_I(56), INK), testo('di ogni reparto', FELL_I(56), INK)], 21, larg=820),
   540, 330, 4.9, ing='srotola')
el(nota([testo('fitta e uguale ovunque', FELL_I(56), INK)], 23, pad=(40, 14), inclin=-2, bordo=False), 540, 1200, 6.7, ing='vola')
el(nota([testo('OGNI ALBERO È UN MODULO', SC_(52), INK)], 22, pad=(40, 14)), 540, 1400, 8.45, ing='slam')
el(nota([testo('OGNI SENTIERO, UNA SCADENZA', SC_(52), ROSSO)], 24, pad=(40, 14)), 540, 1560, 9.95, ing='slam')
# S3 11.8 - 17.6  per uscirne
el(nota([testo('Per uscirne', FELL_I(56), INK), testo('BISOGNA SAPERE', SC_(60), ROSSO)], 31, larg=800), 540, 820, 11.9)
legenda(el, 'Legenda:', [('quale modulo serve', 13.2), ('a chi va consegnato', 14.3), ('entro quando', 15.5),
                         ('con quali allegati', 16.3)], 12.7, y=1100)
# S4 17.6 - 23.45  ci si perde in fretta
el(nota([testo('Ci si perde', FELL_I(58), INK)], 40, larg=700), 540, 270, 17.7, ing='srotola')
el(nota([testo('IN FRETTA', SC_(70), ROSSO)], 41, pad=(44, 14)), 540, 440, 18.3, ing='slam')
for i, (s, t, g) in enumerate([('una firma mancante', 18.95, -4), ('un allegato dimenticato', 20.05, 3),
                               ('una scadenza scoperta il giorno dopo', 21.45, -2)]):
    el(nota([testo(s, FELL_I(56), INK)], 42 + i, pad=(40, 16), inclin=g, bordo=False), 540 + (i - 1) * 30, 1350 + i * 175, t, ing='vola')
# S5 23.45 - 29.3  chi non si perde
el(nota([testo('Chi la attraversa', MANO(74), VERDE), testo('senza perdersi…', MANO(74), VERDE)], 50, larg=820), 540, 300, 23.55, ing='srotola')
el(nota([testo('ha una bussola semplice:', FELL_I(58), INK)], 51, larg=820), 540, 500, 25.1, ing='slideL')
el(nota([testo('una copia di tutto,', FELL_I(60), ROSSO), testo('e qualcuno a cui chiedere.', FELL_I(60), VERDE)], 52, larg=860),
   540, 670, 26.55, ing='slideR')
# S6 29.3 - 35.7  nota del cartografo
el(testo('Nota del cartografo', MANO(84), ROSSO), 560, 330, 29.4, ing='scrivi')
el(testo('Nella foresta', FELL_I(80), INK), 540, 520, 30.75, ing='scrivi')
el(testo('non ci si perde per paura.', FELL_I(66), INK), 540, 615, 31.5, ing='scrivi')
el(testo('Ci si perde quando nessuno', FELL_I(70), VERDE), 540, 800, 33.05, ing='scrivi')
el(testo('ti ha dato la bussola.', FELL_I(80), VERDE), 540, 905, 34.35, ing='scrivi')
# FINE 35.7 - DUR  Achille
chiusura(el, T_ACH, 'Portalo da noi.', 'lo guardiamo insieme, prima della scadenza', T_ACH + 4.5)
rv.fondo_fine = fondo_fine(rv, '6', 3)

if __name__ == '__main__':
    rv.main()
