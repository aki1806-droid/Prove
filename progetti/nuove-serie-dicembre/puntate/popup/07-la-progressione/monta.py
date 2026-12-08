"""Il Libro pop-up, puntata 7: «La progressione» (tra le aree, regolamento del 14/7/2026). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Libro_popup_07_La_progressione_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Fonte: discorso dell'assemblea del 7/12/2026 (regolamento progressioni tra le aree, 14/7/2026).
Voci eleven_v4: Lea flow H00Uc4IqJuUdB6l61qRh, Achille flow OtSkJmsidOW0Lm1SF5ru; tempi = parole ElevenLabs / 1,12."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 45.2
DUR = 54.3
SC = [(0, 7.19, '1'), (7.19, 16.71, '2'), (16.71, 24.83, '3'), (24.83, 32.28, '4'), (32.28, 38.83, '5'), (38.83, 44.9, '6'), (44.9, DUR, 'fine')]
L = Libro(R, SC, DUR, T_ACH, 'Libro_popup_07_La_progressione_9x16.mp4')
el, pop = L.el, L.pop

# S1 «Apriamo il libro. Pagina sette: la progressione tra le aree. Cioè salire di area, senza concorso.»
L.apertura(7, 'La progressione', 1.6)
el(cartoncino([testo('tra le aree', LORA_I(56), INK)], seed=3, inclin=2), 560, 640, 2.9, ing='slideR')
pop(cartoncino([testo('salire di area,', LORA_I(54), INK), testo('senza concorso', TIT(76), ROSSO)], seed=4, inclin=-2), 540, 1660, 4.3)
# S2 il regolamento
pop(linguetta('REGOLAMENTO · LUGLIO 2026', BLU, 5, 2, 44), 520, 250, 7.8)
pop(cartoncino([testo('20 posti', TIT(130), ROSSO), testo('per l’area superiore', LORA_I(52), INK)], seed=6, pad=(56, 12), inclin=-2), 540, 480, 10.6)
pop(cartoncino([testo('profili amministrativi e tecnici', TIT(48), INK), testo('con una selezione', LORA_I(50), VERDE)], seed=7, inclin=1, larg=920), 540, 1670, 13.5)
# S3 i requisiti
pop(linguetta('CHI PUÒ PROVARCI?', VERDE, 8, -2, 52), 520, 250, 16.8)
pop(cartoncino([testo('titolo dell’area superiore', LORA_I(48), INK), testo('+ 5 anni', TIT(100), BLU)], seed=9, pad=(50, 10), inclin=-2), 540, 1480, 18.4)
pop(cartoncino([testo('oppure titolo della tua area', LORA_I(48), INK), testo('+ 10 anni', TIT(100), ROSSO)], seed=10, pad=(50, 10), inclin=2), 540, 1740, 21.6)
# S4 punteggio
el(linguetta('TIRA LA LINGUETTA', ROSSO, 11, -2, 44), 360, 250, 25.0, 26.3, ing='slideL')
pop(cartoncino([testo('60', TIT(150), BLU), testo('le prove', LORA_I(52), INK)], seed=12, pad=(50, 10), inclin=-3), 330, 520, 27.2)
pop(cartoncino([testo('40', TIT(150), VERDE), testo('i titoli', LORA_I(52), INK)], seed=13, pad=(50, 10), inclin=3), 760, 560, 28.4)
pop(cartoncino([testo('chi vince non rifà', LORA_I(52), INK), testo('il periodo di prova', TIT(70), ROSSO)], seed=14, inclin=-1), 540, 1670, 29.8)
# S5 la scadenza
pop(linguetta('LA DATA DA CERCHIARE', ARANCIO, 15, 2, 50), 520, 250, 33.0)
pop(cartoncino([testo('requisiti in deroga', LORA_I(54), INK), testo('fino al', LORA_I(54), INK), testo('31 dicembre 2026', TIT(88), ROSSO)], seed=16, pad=(56, 12), inclin=-2), 540, 1640, 34.6, ing='slam')
# S6 la regola
L.regola(40.4, [testo('L’esperienza conta,', LORA(56), INK), testo('ma va fatta valere', TIT(80), BLU),
                testo('in tempo.', LORA_I(64), ROSSO)], 41.7)
# FINE Achille
L.chiusura('Vieni a controllarli', 'CON NOI', T_ACH + 4.7, 'prima della scadenza', T_ACH + 6.1)
L.fondo_fine('6', 6)

if __name__ == '__main__':
    L.main()
