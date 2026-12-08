"""Il Libro pop-up, puntata 3: «La graduatoria» (DEP, progressioni economiche). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Libro_popup_03_La_graduatoria_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Fonte: discorso dell'assemblea del 7/12/2026, slide 30-33 (preintese DEP 2025 e 2026).
Voci eleven_v4: Lea flow iAq2ILJ05anffUDCO5kX, Achille flow Ljr5SzLuLf8q43ZG0XdU; tempi = parole ElevenLabs / 1,12."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 41.0
DUR = 50.35
SC = [(0, 6.26, '1'), (6.26, 11.97, '2'), (11.97, 18.58, '3'), (18.58, 28.12, '4'), (28.12, 34.44, '5'), (34.44, 40.7, '6'), (40.7, DUR, 'fine')]
L = Libro(R, SC, DUR, T_ACH, 'Libro_popup_03_La_graduatoria_9x16.mp4')
el, pop = L.el, L.pop

# S1 «Apriamo il libro. Pagina tre: la graduatoria delle progressioni economiche, i DEP.»
L.apertura(3, 'La graduatoria', 1.6)
el(cartoncino([testo('delle progressioni economiche', LORA_I(48), INK)], seed=3, inclin=2), 560, 640, 3.3, ing='slideR')
pop(linguetta('i DEP', ROSSO, 4, -3, 64), 540, 1700, 5.0)
# S2 la domanda non c'è
pop(linguetta('PRIMA SORPRESA', BLU, 5, 2, 46), 520, 250, 6.4)
pop(cartoncino([testo('la domanda', LORA_I(60), INK), testo('NON C’È', TIT(130), ROSSO)], seed=6, pad=(56, 12), inclin=-2), 540, 480, 8.2, ing='slam')
pop(cartoncino([testo('si partecipa d’ufficio', TIT(60), INK), testo('in automatico', LORA_I(54), VERDE)], seed=7, inclin=1, larg=880), 540, 1680, 10.0)
# S3 il punteggio
pop(linguetta('IL PUNTEGGIO SU 100', VERDE, 8, -2, 50), 520, 250, 13.1)
pop(cartoncino([testo('60', TIT(150), BLU), testo('valutazione', LORA_I(52), INK)], seed=9, pad=(50, 10), inclin=-3), 330, 1600, 14.9)
pop(cartoncino([testo('40', TIT(150), VERDE), testo('esperienza', LORA_I(52), INK)], seed=10, pad=(50, 10), inclin=3), 760, 1640, 16.8)
# S4 il 10% riservato
el(linguetta('TIRA LA LINGUETTA', ROSSO, 11, -2, 44), 360, 250, 18.7, 20.0, ing='slideL')
pop(cartoncino([testo('10%', TIT(150), ROSSO), testo('delle risorse è riservato', LORA_I(50), INK)], seed=12, pad=(56, 12), inclin=2), 540, 470, 20.0)
pop(cartoncino([testo('a chi aspetta da più tempo', TIT(52), INK)], seed=13, inclin=-1, larg=900), 540, 1500, 22.3)
pop(cartoncino([testo('10 anni', TIT(80), BLU), testo('senza progressioni', LORA_I(46), INK)], seed=14, inclin=-2), 300, 1730, 24.0)
pop(cartoncino([testo('o 20', TIT(80), BLU), testo('con al massimo 2', LORA_I(46), INK)], seed=15, inclin=3), 790, 1760, 26.0)
# S5 30 giorni per il ricorso
pop(linguetta('LA DATA DA SEGNARE', ARANCIO, 16, 2, 50), 520, 250, 28.8)
pop(cartoncino([testo('dalla pubblicazione', LORA_I(52), INK), testo('30 giorni', TIT(130), ROSSO)], seed=17, pad=(56, 12), inclin=-2), 540, 480, 30.1)
pop(cartoncino([testo('per fare ricorso', TIT(70), INK)], seed=18, inclin=2), 540, 1680, 33.4, ing='slam')
# S6 la regola
L.regola(35.6, [testo('Quando esce la graduatoria,', LORA(52), INK), testo('cerca subito', TIT(100), BLU),
                testo('il tuo nome.', LORA_I(60), ROSSO)], 37.3)
# FINE Achille
L.chiusura('Se non ti torna, portacela', 'ENTRO 30 GIORNI', T_ACH + 3.1, 'la guardiamo insieme', T_ACH + 6.4)
L.fondo_fine('6', 6)

if __name__ == '__main__':
    L.main()
