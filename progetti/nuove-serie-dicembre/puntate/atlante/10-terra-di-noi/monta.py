"""Atlante delle terre di corsia, tavola X: «La Terra di Noi» (finale: la mappa intera, insieme). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Atlante_10_Terra_di_Noi_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (Tommaso Eramo, chiusura Achille nuovo 1) con atempo 1,12; tempi già divisi per 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 32.5
DUR = 42.8
SC = [(0, 4.35, '1'), (4.35, 10.2, '2'), (10.2, 17.4, '3'), (17.4, 22.05, '4'), (22.05, 27.35, '5'), (27.35, 32.3, '6'), (32.3, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Atlante_10_Terra_di_Noi_9x16.mp4')
el = rv.el

# S1 0 - 4.35  «Tavola decima: la Terra di Noi.»
titolo(el, 10, 'La Terra', 'di Noi', 2.0, 3.15, 3.6, col2=VERDE)
# S2 4.35 - 10.2  l'ultima tavola
el(nota([testo('L’ultima tavola', FELL_I(58), INK), testo('dell’atlante', FELL_I(58), INK)], 21, larg=760), 540, 330, 4.5, ing='srotola')
el(nota([testo('non un’isola, né un porto', FELL_I(56), INK)], 22, pad=(40, 14), inclin=-2, bordo=False), 540, 1260, 6.15, ing='vola')
el(nota([testo('LA CARTA INTERA', SC_(60), ROSSO)], 23, pad=(40, 14)), 540, 1440, 7.95, ing='slam')
el(nota([testo('vista dall’alto', FELL_I(56), INK)], 24, pad=(40, 14), inclin=2, bordo=False), 540, 1600, 9.0, ing='vola')
# S3 10.2 - 17.4  le terre attraversate
legenda(el, 'Le terre attraversate:', [('il Mare delle Notti', 10.25), ('i Monti del Turno Doppio', 11.4),
                                       ('il Porto delle Ferie', 12.8), ('la Foresta dei Moduli', 13.95)], 10.3, y=980)
el(nota([testo('ogni terra che abbiamo attraversato', FELL_I(52), VERDE)], 35, pad=(40, 14), bordo=False), 540, 1760, 15.35, ing='fade')
# S4 17.4 - 22.05  da soli / insieme
el(nota([testo('Da soli,', FELL_I(58), INK), testo('ogni terra sembra', FELL_I(58), INK)], 40, larg=780), 540, 345, 17.5, ing='srotola')
el(nota([testo('UN CONFINE', SC_(70), ROSSO)], 41, pad=(44, 14)), 540, 545, 19.05, ing='slam')
el(nota([testo('INSIEME', SC_(84), VERDE)], 42, pad=(50, 16)), 540, 1420, 19.9, ing='slam')
el(nota([testo('diventano un paese solo', FELL_I(60), INK)], 43, pad=(40, 16), inclin=-2), 540, 1590, 20.6, ing='vola')
# S5 22.05 - 27.35  la Terra di Noi
el(nota([testo('La Terra di Noi', MANO(80), VERDE), testo('non si trova su nessuna mappa', FELL_I(54), INK)], 50, larg=880), 540, 345, 22.15, ing='srotola')
el(nota([testo('la disegna chi decide', FELL_I(58), INK)], 51, larg=820), 540, 560, 24.65, ing='slideL')
el(nota([testo('di camminare', FELL_I(62), VERDE), testo('con gli altri.', FELL_I(66), ROSSO)], 52, larg=820), 540, 735, 25.85, ing='slideR')
# S6 27.35 - 32.3  nota del cartografo
el(testo('Nota del cartografo', MANO(84), ROSSO), 560, 330, 27.45, ing='scrivi')
el(testo('Questo atlante', FELL_I(80), INK), 540, 520, 28.7, ing='scrivi')
el(testo('non finisce qui.', FELL_I(72), INK), 540, 615, 29.3, ing='scrivi')
el(testo('Ogni carta la completa', FELL_I(70), VERDE), 540, 800, 30.4, ing='scrivi')
el(testo('chi la usa.', FELL_I(84), VERDE), 540, 905, 31.65, ing='scrivi')
# FINE 32.3 - DUR  Achille
chiusura(el, T_ACH, 'La disegniamo con te.', 'ogni terra si attraversa meglio insieme', T_ACH + 6.0, finale=True)
rv.fondo_fine = fondo_fine(rv, '1', 3)

if __name__ == '__main__':
    rv.main()
