"""Atlante delle terre di corsia, tavola VI: «Il Porto delle Ferie» (programmare le ferie). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Atlante_06_Porto_delle_Ferie_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (Tommaso Eramo, chiusura Achille nuovo 1) con atempo 1,12; tempi già divisi per 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 34.5
DUR = 44.7
SC = [(0, 4.6, '1'), (4.6, 10.3, '2'), (10.3, 16.6, '3'), (16.6, 22.95, '4'), (22.95, 29.0, '5'), (29.0, 34.3, '6'), (34.3, DUR, 'fine')]
ABISSO = (10, 30, 50)

rv = reel(R, SC, DUR, T_ACH, 'Atlante_06_Porto_delle_Ferie_9x16.mp4')
el = rv.el

# S1 0 - 4.6  «Tavola sesta: il Porto delle Ferie.»
titolo(el, 6, 'Il Porto', 'delle Ferie', 2.1, 3.4, 3.65)
# S2 4.6 - 10.3  il porto più desiderato
el(nota([testo('Il porto più desiderato', FELL_I(56), INK), testo('della carta', FELL_I(56), INK)], 21, larg=880),
   540, 330, 4.75, ing='srotola')
el(nota([testo('Tutti ci vogliono attraccare…', FELL_I(56), INK)], 23, pad=(40, 14), inclin=-2, bordo=False), 540, 1220, 6.85, ing='vola')
el(nota([testo('e quasi tutti', FELL_I(58), INK), testo('NEGLI STESSI GIORNI', SC_(62), ROSSO)], 22, pad=(44, 16)), 540, 1410, 8.4, ing='slam')
# S3 10.3 - 16.6  la rotta si traccia per tempo
el(nota([testo('La rotta si traccia', FELL_I(56), INK), testo('PER TEMPO', SC_(64), ROSSO)], 31, larg=800), 540, 820, 10.4)
legenda(el, 'Legenda:', [('il piano ferie', 11.95), ('le richieste per iscritto', 12.75), ('le date, prima del pieno', 14.05)], 11.4, y=1100)
# S4 16.6 - 22.95  chi arriva all'ultimo
el(nota([testo('Chi arriva all’ultimo', FELL_I(56), INK)], 40, larg=820), 540, 270, 16.7, ing='srotola')
el(nota([testo('TROVA IL PORTO CHIUSO', SC_(62), ROSSO)], 41, pad=(44, 14)), 540, 440, 18.1, ing='slam')
for i, (s, t, g) in enumerate([('una richiesta fatta a voce', 18.8, -4), ('un piano già deciso', 20.15, 3),
                               ('un’estate che scivola via', 21.4, -2)]):
    el(nota([testo(s, FELL_I(58), INK)], 42 + i, pad=(40, 16), inclin=g, bordo=False), 540 + (i - 1) * 40, 1350 + i * 175, t, ing='vola')
# S5 22.95 - 29.0  chi attracca davvero
el(nota([testo('Chi attracca davvero…', MANO(80), VERDE)], 50, larg=820), 540, 250, 23.05, ing='srotola')
el(nota([testo('ha chiesto per tempo,', FELL_I(58), INK), testo('per iscritto', FELL_I(66), ROSSO)], 51, larg=820), 540, 460, 24.0, ing='slideL')
el(nota([testo('le ferie sono un diritto,', FELL_I(58), INK), testo('non un premio.', FELL_I(66), VERDE)], 52, larg=820), 540, 690, 26.1, ing='slideR')
# S6 29.0 - 34.3  nota del cartografo
el(testo('Nota del cartografo', MANO(84), ROSSO), 560, 330, 29.1, ing='scrivi')
el(testo('Il porto c’è', FELL_I(80), INK), 540, 520, 30.3, ing='scrivi')
el(testo('per tutti.', FELL_I(80), INK), 540, 615, 31.1, ing='scrivi')
el(testo('Ma le banchine si prenotano', FELL_I(70), VERDE), 540, 800, 31.95, ing='scrivi')
el(testo('prima di salpare.', FELL_I(86), VERDE), 540, 905, 33.15, ing='scrivi')
# FINE 34.3 - DUR  Achille
chiusura(el, T_ACH, 'Guardiamo insieme.', 'piano ferie e richieste, per tempo', T_ACH + 5.6)
rv.fondo_fine = fondo_fine(rv, '6', 3)

if __name__ == '__main__':
    rv.main()
