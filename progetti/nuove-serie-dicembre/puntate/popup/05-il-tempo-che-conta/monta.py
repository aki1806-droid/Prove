"""Il Libro pop-up, puntata 5: «Il tempo che conta» (vestizione, consegne, turni, riposo). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Libro_popup_05_Il_tempo_che_conta_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Fonte: discorso dell'assemblea del 7/12/2026 (ipotesi CCNL Sanità 2025-2027, orario di lavoro).
Voci eleven_v4: Lea flow jlWSEZVaS6wfSGmG0Eaj, Achille flow Kv42UdV37UUwNy9o44sq; tempi = parole ElevenLabs / 1,12."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 41.3
DUR = 52.35
SC = [(0, 5.76, '1'), (5.76, 14.26, '2'), (14.26, 20.62, '3'), (20.62, 27.76, '4'), (27.76, 35.4, '5'), (35.4, 41.0, '6'), (41.0, DUR, 'fine')]
L = Libro(R, SC, DUR, T_ACH, 'Libro_popup_05_Il_tempo_che_conta_9x16.mp4')
el, pop = L.el, L.pop

# S1 «Apriamo il libro. Pagina cinque: l'orario, e il tempo che prima non contava.»
L.apertura(5, 'Il tempo che conta', 1.6)
el(cartoncino([testo('il tempo che prima', LORA_I(52), INK), testo('non contava', LORA_I(52), INK)], seed=3, inclin=2), 560, 660, 3.7, ing='slideR')
# S2 vestizione
pop(linguetta('LO SPOGLIATOIO', BLU, 4, 2, 50), 520, 250, 6.3)
pop(linguetta('NUOVO CONTRATTO · IPOTESI', VERDE, 5, -2, 40), 540, 1460, 7.5)
pop(cartoncino([testo('fino a', LORA_I(52), INK), testo('10 minuti', TIT(120), ROSSO), testo('per vestirsi e svestirsi', LORA_I(48), INK)], seed=6, pad=(56, 12), inclin=-2), 540, 1690, 9.9)
pop(cartoncino([testo('se risultano dalle timbrature', TIT(46), BLU)], seed=7, inclin=1, larg=900), 540, 470, 13.2)
# S3 consegne
pop(linguetta('LE CONSEGNE', ARANCIO, 8, -2, 54), 520, 250, 15.1)
pop(cartoncino([testo('fino a', LORA_I(52), INK), testo('15 minuti', TIT(120), ROSSO)], seed=9, pad=(56, 12), inclin=2), 540, 470, 16.4)
pop(cartoncino([testo('nei reparti aperti 24 ore', TIT(52), INK), testo('salvo accordi migliori', LORA_I(50), VERDE)], seed=10, inclin=-1, larg=900), 540, 1690, 18.2)
# S4 turni
el(linguetta('TIRA LA LINGUETTA', ROSSO, 11, -2, 44), 360, 250, 20.7, 22.2, ing='slideL')
pop(cartoncino([testo('i turni pubblicati', LORA_I(52), INK), testo('entro il 20', TIT(110), BLU), testo('del mese prima', LORA_I(52), INK)], seed=12, pad=(56, 12), inclin=2), 540, 520, 22.3)
pop(cartoncino([testo('mai più di', LORA_I(52), INK), testo('12 ore di fila', TIT(90), ROSSO)], seed=13, inclin=-2), 540, 1680, 25.1, ing='slam')
# S5 riposo
pop(linguetta('IN FONDO · IL RIPOSO', VERDE, 14, 2, 50), 520, 250, 28.6)
pop(cartoncino([testo('11 ore', TIT(140), BLU), testo('fra un turno e l’altro', LORA_I(52), INK)], seed=15, pad=(56, 12), inclin=-2), 540, 480, 29.5)
pop(cartoncino([testo('saltano per una riunione o un corso?', LORA_I(44), INK), testo('si recuperano subito', TIT(64), ROSSO)], seed=16, inclin=2, larg=920), 540, 1690, 31.6)
# S6 la regola
L.regola(36.9, [testo('Anche il tempo', LORA(56), INK), testo('per cambiarsi', TIT(96), BLU),
                testo('è lavoro.', LORA_I(64), ROSSO)], 38.4)
# FINE Achille
L.chiusura('Quei minuti si possono alzare', 'QUI, IN AZIENDA', T_ACH + 5.0, 'è una delle nostre richieste', T_ACH + 7.8)
L.fondo_fine('6', 6)

if __name__ == '__main__':
    L.main()
