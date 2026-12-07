"""Atlante delle terre di corsia, tavola II: «I Monti del Turno Doppio» (i riposi fra un turno e l'altro). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Atlante_02_Monti_del_Turno_Doppio_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (Tommaso Eramo, chiusura Achille nuovo 1) con atempo 1,12; tempi già divisi per 1,12.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 35.8
DUR = 46.3
SC = [(0, 4.85, '1'), (4.85, 11.6, '2'), (11.6, 18.3, '3'), (18.3, 25.25, '4'), (25.25, 30.95, '5'), (30.95, 35.5, '6'), (35.5, DUR, 'fine')]
NEVE = (40, 30, 50)

rv = reel(R, SC, DUR, T_ACH, 'Atlante_02_Monti_del_Turno_Doppio_9x16.mp4')
el = rv.el

# S1 0 - 4.85  «Tavola seconda: i Monti del Turno Doppio.»
titolo(el, 2, 'I Monti', 'del Turno Doppio', 2.1, 3.25, 3.75, col2=ROSSO)
# S2 4.85 - 11.6  si alzano all'improvviso
el(nota([testo('SI ALZANO', SC_(60), ROSSO), testo('all’improvviso', FELL_I(52), INK)], 21, pad=(40, 14)), 540, 330, 5.35, ing='slam')
el(chiaro('alla fine di un turno…', FELL_I(58), alone=NEVE), 540, 530, 6.4, ing='scrivi')
el(nota([testo('«Puoi restare?»', FELL_I(84), INK)], 22, pad=(44, 16), inclin=-3), 540, 1180, 8.35, ing='pop')
el(chiaro('e la vetta sembra sempre a un passo', FELL_I(54), alone=NEVE), 540, 1400, 9.3, ing='scrivi')
# S3 11.6 - 18.3  il sentiero segnato
el(nota([testo('UN SENTIERO SEGNATO', SC_(56), VERDE), testo('il riposo fra un turno e l’altro', FELL_I(52), INK)], 31, larg=920), 540, 1180, 12.5)
el(nota([testo('Non è una gentilezza:', FELL_I(60), INK), testo('fa parte della rotta.', FELL_I(70), ROSSO)], 32, larg=900), 540, 1560, 15.8, ing='slideR')
# S4 18.3 - 25.25  chi sale senza fermarsi
el(chiaro('Chi sale senza fermarsi…', MANO(80)), 540, 250, 18.4, ing='scrivi')
el(nota([testo('PERDE IL FIATO', SC_(70), ROSSO)], 41, pad=(44, 14)), 540, 400, 19.65, ing='slam')
for i, (s, t, g) in enumerate([('un rientro troppo vicino', 20.6, -4), ('un riposo saltato', 22.05, 3),
                               ('una stanchezza che nessuno annota', 23.25, -2)]):
    el(nota([testo(s, FELL_I(58), INK)], 42 + i, pad=(40, 16), inclin=g, bordo=False), 540 + (i - 1) * 40, 1350 + i * 175, t, ing='vola')
# S5 25.25 - 30.95  chi torna a valle
el(nota([testo('Chi torna a valle intero', FELL_I(58), INK), testo('ha imparato una parola:', FELL_I(54), INK)], 50, larg=820), 540, 300, 25.35, ing='srotola')
el(nota([testo('FERMARSI.', SC_(84), VERDE)], 51, pad=(50, 16)), 540, 530, 27.9, ing='slam')
el(nota([testo('E sa dove è scritto', FELL_I(56), INK), testo('che può farlo.', FELL_I(66), ROSSO)], 52, larg=760), 540, 1620, 28.9, ing='slideL')
# S6 30.95 - 35.5  nota del cartografo
el(testo('Nota del cartografo', MANO(84), ROSSO), 560, 330, 31.05, ing='scrivi')
el(testo('Il riposo', FELL_I(84), INK), 540, 540, 32.3, ing='scrivi')
el(testo('non è la discesa.', FELL_I(78), INK), 540, 640, 33.0, ing='scrivi')
el(testo('È il sentiero.', FELL_I(98), VERDE), 540, 830, 34.15, ing='scrivi')
# FINE 35.5 - DUR  Achille
chiusura(el, T_ACH, 'Fermarsi è un diritto.', 'guardiamo insieme orari e riposi', T_ACH + 5.0)
rv.fondo_fine = fondo_fine(rv, '6', 3)

if __name__ == '__main__':
    rv.main()
