"""Atlante delle terre di corsia, tavola IV: «La Palude delle Graduatorie» (graduatorie e progressioni). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Atlante_04_Palude_delle_Graduatorie_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (Tommaso Eramo, chiusura Achille nuovo 1) con atempo 1,12; tempi già divisi per 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 37.0
DUR = 48.3
SC = [(0, 4.9, '1'), (4.9, 12.1, '2'), (12.1, 17.95, '3'), (17.95, 25.4, '4'), (25.4, 30.75, '5'), (30.75, 36.7, '6'), (36.7, DUR, 'fine')]
FANGO = (30, 36, 20)

rv = reel(R, SC, DUR, T_ACH, 'Atlante_04_Palude_delle_Graduatorie_9x16.mp4')
el = rv.el

# S1 0 - 4.9  «Tavola quarta: la Palude delle Graduatorie.»
titolo(el, 4, 'La Palude', 'delle Graduatorie', 2.1, 3.25, 3.9, col2=VERDE)
# S2 4.9 - 12.1  fra le pianure e le colline
el(nota([testo('fra le pianure del reparto', FELL_I(54), INK), testo('e le colline delle progressioni', FELL_I(54), VERDE)], 21, larg=920),
   540, 330, 5.7, ing='srotola')
el(chiaro('Da fuori sembra ferma…', FELL_I(60), alone=FANGO), 540, 1180, 8.55, ing='scrivi')
el(nota([testo('dentro,', FELL_I(58), INK), testo('OGNI PASSO CONTA', SC_(64), ROSSO)], 22, pad=(44, 16)), 540, 1400, 10.15, ing='slam')
# S3 12.1 - 17.95  cosa bisogna conoscere
el(nota([testo('Per attraversarla', FELL_I(56), INK), testo('BISOGNA CONOSCERE', SC_(58), ROSSO)], 31, larg=800), 540, 820, 12.2)
legenda(el, 'Legenda:', [('i punteggi', 13.95), ('i titoli che valgono', 14.6), ('i bandi aperti', 15.75), ('le date di chiusura', 16.6)], 13.4, y=1100)
# S4 17.95 - 25.4  chi va senza guida
el(nota([testo('Chi si avventura senza guida', FELL_I(56), INK)], 40, larg=860), 540, 270, 18.05, ing='srotola')
el(nota([testo('AFFONDA PIANO', SC_(70), ROSSO)], 41, pad=(44, 14)), 540, 440, 19.45, ing='slam')
for i, (s, t, g) in enumerate([('un titolo non dichiarato', 20.7, -4), ('un servizio dimenticato', 22.05, 3),
                               ('una graduatoria letta troppo tardi', 23.5, -2)]):
    el(nota([testo(s, FELL_I(58), INK)], 42 + i, pad=(40, 16), inclin=g, bordo=False), 540 + (i - 1) * 40, 1350 + i * 175, t, ing='vola')
# S5 25.4 - 30.75  chi ne esce asciutto
el(nota([testo('Chi ne esce asciutto…', MANO(80), VERDE)], 50, larg=820), 540, 250, 25.5, ing='srotola')
el(nota([testo('ha controllato ogni passo', FELL_I(58), INK), testo('prima di farlo', FELL_I(58), INK)], 51, larg=820), 540, 460, 26.7, ing='slideL')
el(nota([testo('e ha chiesto', FELL_I(58), INK), testo('quando non era sicuro.', FELL_I(66), ROSSO)], 52, larg=820), 540, 690, 28.75, ing='slideR')
# S6 30.75 - 36.7  nota del cartografo
el(testo('Nota del cartografo', MANO(84), ROSSO), 560, 330, 30.85, ing='scrivi')
el(testo('Nella palude', FELL_I(80), INK), 540, 520, 32.15, ing='scrivi')
el(testo('non vince il più veloce.', FELL_I(72), INK), 540, 615, 32.9, ing='scrivi')
el(testo('Vince chi sa', FELL_I(92), VERDE), 540, 800, 34.35, ing='scrivi')
el(testo('dove mettere i piedi.', FELL_I(80), VERDE), 540, 905, 35.2, ing='scrivi')
# FINE 36.7 - DUR  Achille
chiusura(el, T_ACH, 'Mai alla cieca.', 'controlliamo insieme titoli, punteggi e scadenze', T_ACH + 5.5)
rv.fondo_fine = fondo_fine(rv, '6', 3)

if __name__ == '__main__':
    rv.main()
