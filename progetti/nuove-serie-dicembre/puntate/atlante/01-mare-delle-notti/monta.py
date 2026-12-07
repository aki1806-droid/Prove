"""Atlante delle terre di corsia, tavola I: «Il Mare delle Notti» (i turni notturni). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Atlante_01_Mare_delle_Notti_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (Tommaso Eramo, chiusura Achille nuovo 1) con atempo 1,12; tempi già divisi per 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 35.3
DUR = 46.4
SC = [(0, 4.4, '1'), (4.4, 11.3, '2'), (11.3, 17.35, '3'), (17.35, 24.3, '4'), (24.3, 29.5, '5'), (29.5, 35.0, '6'), (35.0, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Atlante_01_Mare_delle_Notti_9x16.mp4')
el = rv.el

# S1 0 - 4.4  «Atlante delle terre di corsia. Tavola prima: il Mare delle Notti.»
titolo(el, 1, 'Il Mare', 'delle Notti', 1.95, 3.15, 3.6)
# S2 4.4 - 11.3  il mare più vasto
el(nota([testo('IL MARE PIÙ VASTO', SC_(54), MARE), testo('della carta', FELL_I(48), INK)], 21, pad=(40, 14)), 540, 330, 4.55, ing='pop')
el(chiaro('…e lo attraversano in tanti', FELL_I(56)), 540, 520, 6.5, ing='scrivi')
el(nota([testo('Di giorno non lo vede nessuno:', FELL_I(54), INK), testo('si naviga quando', FELL_I(54), INK),
         testo('gli altri dormono.', FELL_I(66), MARE)], 22, larg=900), 540, 1060, 7.85, ing='slideR')
# S3 11.3 - 17.35  le regole della rotta
el(nota([testo('LA ROTTA', SC_(64), ROSSO), testo('ha le sue regole', FELL_I(52), INK)], 31, larg=760), 640, 820, 11.45)
legenda(el, 'Legenda:', [('quante notti di fila', 12.9), ('quanto riposo dopo lo smonto', 13.95), ('chi può restare a riva', 15.55)], 12.2, y=1150)
# S4 17.35 - 24.3  i pericoli che non si vedono
el(chiaro('I pericoli…', MANO(90)), 540, 250, 17.5, ing='scrivi')
el(nota([testo('NON SI VEDONO', SC_(70), ROSSO)], 41, pad=(44, 14)), 540, 400, 18.6, ing='slam')
for i, (s, t, g) in enumerate([('la stanchezza che si accumula', 19.6, -4), ('il sonno spezzato', 21.15, 3),
                               ('le notti aggiunte all’ultimo', 22.35, -2)]):
    el(nota([testo(s, FELL_I(58), INK)], 42 + i, pad=(40, 16), inclin=g, bordo=False), 540 + (i - 1) * 50, 1300 + i * 175, t, ing='vola')
# S5 24.3 - 29.5  chi non naufraga
el(chiaro('Chi lo attraversa per anni', FELL_I(58), alone=(10, 20, 50)), 540, 1230, 24.45, ing='scrivi')
el(chiaro('senza naufragare…', MANO(84), alone=(10, 20, 50)), 540, 1340, 25.4, ing='scrivi')
el(nota([testo('conosce le regole della rotta', FELL_I(58), INK), testo('e le fa rispettare.', FELL_I(66), ROSSO)], 51, larg=920),
   540, 1600, 26.45, ing='slideL')
# S6 29.5 - 35.0  nota del cartografo, a mano sulla carta bianca
el(testo('Nota del cartografo', MANO(84), ROSSO), 560, 330, 29.6, ing='scrivi')
el(testo('Il mare di notte', FELL_I(78), INK), 540, 520, 30.9, ing='scrivi')
el(testo('non è più grande.', FELL_I(78), INK), 540, 615, 31.9, ing='scrivi')
el(testo('È solo', FELL_I(92), MARE), 540, 800, 33.15, ing='scrivi')
el(testo('più solo.', FELL_I(92), MARE), 540, 910, 33.85, ing='scrivi')
# FINE 35.0 - DUR  Achille
chiusura(el, T_ACH, 'Non navigare da solo.', 'guardiamo insieme turni, riposi e regole', T_ACH + 5.0)
rv.fondo_fine = fondo_fine(rv, '6', 3)

if __name__ == '__main__':
    rv.main()
