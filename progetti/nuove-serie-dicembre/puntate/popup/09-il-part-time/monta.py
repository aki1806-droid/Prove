"""Il Libro pop-up, puntata 9: «Il part-time» (accordo dell'8/9/2026). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Libro_popup_09_Il_part_time_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Fonte: discorso dell'assemblea del 7/12/2026 (accordo part-time 8/9/2026).
Voci eleven_v4: Lea flow 66bzCCFHlJFN4bllenEL, Achille flow YmruzkvFn2NTT44XCSoc; tempi = parole ElevenLabs / 1,12."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 46.45
DUR = 54.2
SC = [(0, 5.26, '1'), (5.26, 12.12, '2'), (12.12, 22.83, '3'), (22.83, 30.33, '4'), (30.33, 39.9, '5'), (39.9, 46.15, '6'), (46.15, DUR, 'fine')]
L = Libro(R, SC, DUR, T_ACH, 'Libro_popup_09_Il_part_time_9x16.mp4')
el, pop = L.el, L.pop

# S1 «Apriamo il libro. Pagina nove: il part-time, dalla domanda alla risposta.»
L.apertura(9, 'Il part-time', 1.6)
el(cartoncino([testo('dalla domanda alla risposta', LORA_I(50), INK)], seed=3, inclin=2), 560, 640, 3.2, ing='slideR')
# S2 l'accordo
pop(linguetta('ACCORDO · 8 SETTEMBRE 2026', BLU, 4, 2, 44), 520, 250, 5.8)
pop(cartoncino([testo('135 posti', TIT(130), ROSSO), testo('a part-time', LORA_I(56), INK)], seed=5, pad=(56, 12), inclin=-2), 540, 1500, 8.6)
pop(cartoncino([testo('per 4 anni', TIT(80), BLU)], seed=6, inclin=2), 540, 1760, 10.7)
# S3 come si dividono
pop(linguetta('COME SI DIVIDONO', VERDE, 7, -2, 52), 520, 250, 12.3)
pop(cartoncino([testo('76', TIT(120), BLU), testo('infermieri', LORA_I(48), INK)], seed=8, pad=(44, 10), inclin=-3), 540, 1340, 14.2)
pop(cartoncino([testo('19', TIT(110), VERDE), testo('OSS e OTAA', LORA_I(46), INK)], seed=9, pad=(44, 10), inclin=3), 290, 1660, 16.0)
pop(cartoncino([testo('40', TIT(110), ARANCIO), testo('altri profili', LORA_I(46), INK)], seed=10, pad=(44, 10), inclin=-2), 790, 1680, 20.9)
# S4 chi può partecipare
el(linguetta('TIRA LA LINGUETTA', ROSSO, 11, -2, 44), 360, 250, 23.0, 24.3, ing='slideL')
pop(cartoncino([testo('chi può partecipare', LORA_I(52), INK), testo('tempo indeterminato', TIT(70), BLU)], seed=12, inclin=2, larg=900), 540, 480, 24.3)
pop(cartoncino([testo('almeno 1 anno', TIT(90), ROSSO), testo('nel servizio sanitario nazionale', LORA_I(44), INK)], seed=13, inclin=-2, larg=920), 540, 1660, 27.4)
# S5 le date
pop(linguetta('LE DATE', ARANCIO, 14, 2, 56), 520, 250, 31.4)
pop(cartoncino([testo('bando', LORA_I(52), INK), testo('entro fine 2026', TIT(78), BLU)], seed=15, inclin=-2), 540, 480, 32.1)
pop(cartoncino([testo('graduatorie', LORA_I(52), INK), testo('entro marzo 2027', TIT(78), ROSSO)], seed=16, inclin=2), 540, 1500, 34.5)
pop(cartoncino([testo('poi circa +20 posti l’anno', TIT(52), VERDE)], seed=17, inclin=-1, larg=900), 540, 1760, 37.3)
# S6 la regola
L.regola(41.4, [testo('Il part-time', LORA(56), INK), testo('passa dal bando.', TIT(84), BLU),
                testo('Tienilo d’occhio.', LORA_I(64), ROSSO)], 42.9)
# FINE Achille
L.chiusura('Quando esce il bando,', 'TI AIUTIAMO', T_ACH + 3.2, 'a preparare la domanda', T_ACH + 4.9)
L.fondo_fine('6', 6)

if __name__ == '__main__':
    L.main()
