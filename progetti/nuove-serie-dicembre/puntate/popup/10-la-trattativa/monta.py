"""Il Libro pop-up, puntata 10 (ultima): «La trattativa». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Libro_popup_10_La_trattativa_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Fonte: discorso dell'assemblea del 7/12/2026, slide 22-31 (dodici intese dicembre 2025 - settembre 2026).
Voci eleven_v4: Lea flow lGkJPaaV19rBDWkYq6HC, Achille flow ZBhdX9TxYGClqk2RDZqr; tempi = parole ElevenLabs / 1,12."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 45.66
DUR = 54.65
SC = [(0, 5.83, '1'), (5.83, 13.9, '2'), (13.9, 22.19, '3'), (22.19, 30.12, '4'), (30.12, 38.4, '5'), (38.4, 45.36, '6'), (45.36, DUR, 'fine')]
L = Libro(R, SC, DUR, T_ACH, 'Libro_popup_10_La_trattativa_9x16.mp4')
el, pop = L.el, L.pop

# S1 «Apriamo il libro. Pagina dieci, l'ultima: la trattativa, come nasce un accordo.»
L.apertura(10, 'La trattativa', 1.6)
el(cartoncino([testo('come nasce un accordo', LORA_I(50), INK)], seed=3, inclin=2), 560, 640, 4.1, ing='slideR')
# S2 il tavolo
pop(linguetta('IL TAVOLO', BLU, 4, 2, 56), 520, 250, 6.3)
pop(cartoncino([testo('l’Azienda', TIT(80), BLU)], seed=5, inclin=-3), 300, 1380, 7.8)
pop(cartoncino([testo('i sindacati', TIT(80), ROSSO)], seed=6, inclin=3), 770, 1520, 9.4)
pop(cartoncino([testo('soldi · regole · impegni', LORA_I(54), INK)], seed=7, inclin=-1, larg=920), 540, 1760, 11.5)
# S3 la preintesa
el(linguetta('TIRA LA LINGUETTA', ROSSO, 8, -2, 44), 360, 250, 14.1, 15.6, ing='slideL')
pop(cartoncino([testo('si firma una', LORA_I(52), INK), testo('preintesa', TIT(96), BLU)], seed=9, inclin=2), 540, 480, 17.0)
pop(cartoncino([testo('efficace con il parere favorevole', LORA_I(44), INK), testo('del Collegio sindacale', TIT(60), ROSSO)], seed=10, inclin=-2, larg=940), 540, 1680, 18.3)
# S4 il conto di un anno
pop(linguetta('IL CONTO DI UN ANNO', VERDE, 11, -2, 48), 520, 250, 22.9)
pop(cartoncino([testo('da dicembre 2025 a settembre 2026', LORA_I(44), INK)], seed=12, inclin=2, larg=940), 540, 480, 24.4)
pop(cartoncino([testo('12', TIT(150), ROSSO), testo('intese firmate in Azienda', LORA_I(48), INK)], seed=13, pad=(56, 12), inclin=-2), 540, 1640, 27.7)
# S5 il sito
pop(linguetta('LA COSA PIÙ IMPORTANTE', ARANCIO, 14, 2, 44), 520, 250, 30.9)
pop(cartoncino([testo('ogni accordo è pubblicato', LORA_I(50), INK), testo('sul sito dell’Azienda', TIT(66), BLU)], seed=15, inclin=-2, larg=940), 540, 480, 33.4)
pop(cartoncino([testo('testo e firme', TIT(72), ROSSO)], seed=16, inclin=2), 540, 1560, 35.6)
pop(cartoncino([testo('Puoi controllarlo tu.', LORA_I(56), INK)], seed=17, inclin=-1), 540, 1770, 37.0)
# S6 la regola
L.regola(38.6, [testo('Un accordo vale', LORA(56), INK), testo('quando è scritto.', TIT(80), BLU),
                testo('E chi lo firma ci mette la faccia.', LORA_I(46), ROSSO)], 41.2)
# FINE Achille
L.chiusura('Al tavolo portiamo', 'QUELLO CHE CI DITE', T_ACH + 3.3, 'più siamo, più contiamo', T_ACH + 5.5, finale=True)
L.fondo_fine('6', 6)

if __name__ == '__main__':
    L.main()
