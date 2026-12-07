"""Atlante delle terre di corsia, tavola V: «Il Deserto dell'Organico» (le carenze di personale). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Atlante_05_Deserto_dell_Organico_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (Tommaso Eramo, chiusura Achille nuovo 1) con atempo 1,12; tempi già divisi per 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 37.0
DUR = 48.1
SC = [(0, 4.85, '1'), (4.85, 12.35, '2'), (12.35, 18.05, '3'), (18.05, 24.6, '4'), (24.6, 29.9, '5'), (29.9, 36.7, '6'), (36.7, DUR, 'fine')]
SABBIA = (60, 36, 10)

rv = reel(R, SC, DUR, T_ACH, 'Atlante_05_Deserto_dell_Organico_9x16.mp4')
el = rv.el

# S1 0 - 4.85  «Tavola quinta: il Deserto dell'Organico.»
titolo(el, 5, 'Il Deserto', 'dell’Organico', 2.1, 3.3, 3.75, col2=ROSSO)
# S2 4.85 - 12.35  sulla carta i reparti sono pieni
el(nota([testo('Sulla carta i reparti', FELL_I(56), INK), testo('sono pieni di nomi', FELL_I(56), INK)], 21, larg=880),
   540, 330, 5.0, ing='srotola')
el(chiaro('Ma certe zone sono deserto.', FELL_I(60), alone=SABBIA), 540, 1180, 8.75, ing='scrivi')
el(nota([testo('TROPPI LETTI,', SC_(62), INK), testo('POCHE MANI', SC_(70), ROSSO)], 22, pad=(44, 16)), 540, 1410, 10.45, ing='slam')
# S3 12.35 - 18.05  la rotta passa per i numeri
el(nota([testo('Qui la rotta passa', FELL_I(56), INK), testo('PER I NUMERI', SC_(60), ROSSO)], 31, larg=800), 540, 820, 12.45)
legenda(el, 'Legenda:', [('quanti in turno', 14.05), ('quanti mancano', 14.95), ('chi copre le assenze', 15.75),
                         ('e per quanto tempo', 16.9)], 13.5, y=1100)
# S4 18.05 - 24.6  i miraggi
el(nota([testo('E i miraggi…', FELL_I(60), INK)], 40, larg=700), 540, 270, 18.15, ing='srotola')
el(nota([testo('SONO TANTI', SC_(70), ROSSO)], 41, pad=(44, 14)), 540, 440, 18.7, ing='slam')
for i, (s, t, g) in enumerate([('una sostituzione che arriva domani', 19.5, -4), ('un rinforzo promesso', 21.15, 3),
                               ('un’emergenza che diventa abitudine', 22.45, -2)]):
    el(nota([testo(s, FELL_I(56), INK)], 42 + i, pad=(40, 16), inclin=g, bordo=False), 540 + (i - 1) * 30, 1350 + i * 175, t, ing='vola')
# S5 24.6 - 29.9  le carovane
el(nota([testo('Le carovane…', MANO(80), VERDE)], 50, larg=820), 540, 250, 24.7, ing='srotola')
el(nota([testo('non lo fanno', FELL_I(58), INK), testo('da sole', FELL_I(66), ROSSO)], 51, larg=820), 540, 460, 26.0, ing='slideL')
el(nota([testo('segnalano, scrivono,', FELL_I(58), INK), testo('chiedono insieme.', FELL_I(66), VERDE)], 52, larg=820), 540, 690, 27.3, ing='slideR')
# S6 29.9 - 36.7  nota del cartografo
el(testo('Nota del cartografo', MANO(84), ROSSO), 560, 330, 30.0, ing='scrivi')
el(testo('Un deserto non si attraversa', FELL_I(66), INK), 540, 520, 31.25, ing='scrivi')
el(testo('contando le proprie forze.', FELL_I(66), INK), 540, 615, 32.7, ing='scrivi')
el(testo('Si attraversa contando', FELL_I(80), VERDE), 540, 800, 34.25, ing='scrivi')
el(testo('chi cammina con te.', FELL_I(86), VERDE), 540, 905, 35.35, ing='scrivi')
# FINE 36.7 - DUR  Achille
chiusura(el, T_ACH, 'Mettiamolo per iscritto.', 'le carenze si segnalano insieme', T_ACH + 5.1)
rv.fondo_fine = fondo_fine(rv, '6', 3)

if __name__ == '__main__':
    rv.main()
