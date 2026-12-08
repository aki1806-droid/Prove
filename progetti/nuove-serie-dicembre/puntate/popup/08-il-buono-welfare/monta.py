"""Il Libro pop-up, puntata 8: «Il buono welfare» (350 euro, LR 26/2024). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Libro_popup_08_Il_buono_welfare_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Fonte: discorso dell'assemblea del 7/12/2026 (welfare regionale LR 26/2024, accantonamento aziendale per il PTA, DoubleYou).
Voci eleven_v4: Lea flow vaWjzb9Ujxn3h76TLLjT, Achille flow NKQN0mat58uHDWy4cqnl; tempi = parole ElevenLabs / 1,12."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 46.3
DUR = 55.85
SC = [(0, 5.26, '1'), (5.26, 15.9, '2'), (15.9, 24.9, '3'), (24.9, 30.54, '4'), (30.54, 40.37, '5'), (40.37, 46.0, '6'), (46.0, DUR, 'fine')]
L = Libro(R, SC, DUR, T_ACH, 'Libro_popup_08_Il_buono_welfare_9x16.mp4')
el, pop = L.el, L.pop

# S1 «Apriamo il libro. Pagina otto: il buono welfare da trecentocinquanta euro.»
L.apertura(8, 'Il buono welfare', 1.6)
el(cartoncino([testo('da 350 euro', TIT(84), ROSSO)], seed=3, inclin=2), 560, 650, 3.5, ing='slideR')
# S2 da dove arriva
pop(linguetta('DA DOVE ARRIVA', BLU, 4, 2, 50), 520, 250, 5.4)
pop(cartoncino([testo('legge regionale', LORA_I(52), INK), testo('26 del 2024', TIT(96), BLU)], seed=5, pad=(56, 12), inclin=-2), 540, 1450, 7.1)
pop(cartoncino([testo('350 € a testa', TIT(80), ROSSO), testo('2025 · 2026 · 2027', LORA_I(54), INK)], seed=6, inclin=2, larg=880), 540, 1720, 10.1)
# S3 chi lo riceve
el(linguetta('TIRA LA LINGUETTA', ROSSO, 7, -2, 44), 360, 250, 16.0, 17.3, ing='slideL')
pop(cartoncino([testo('la Regione lo paga a', LORA_I(50), INK), testo('sanitari e sociosanitari', TIT(62), BLU)], seed=8, inclin=2, larg=920), 540, 480, 17.3)
pop(cartoncino([testo('tecnici, amministrativi e professionali:', LORA_I(44), INK), testo('ottenuto qui, in Azienda', TIT(64), VERDE)], seed=9, inclin=-2, larg=940), 540, 1660, 20.4)
# S4 la piattaforma
pop(linguetta('LA NOVITÀ', ARANCIO, 10, -2, 54), 520, 250, 25.7)
pop(cartoncino([testo('il buono 2026', LORA_I(54), INK), testo('cambia piattaforma', TIT(70), INK)], seed=11, inclin=2), 540, 480, 26.6)
pop(cartoncino([testo('DoubleYou', TIT(110), BLU)], seed=12, pad=(60, 16), inclin=-2), 540, 1660, 29.6, ing='slam')
# S5 i buoni non usati
pop(linguetta('UNA PIEGA CHE FA MALE', ROSSO, 13, 2, 48), 520, 250, 31.5)
pop(cartoncino([testo('nel 2025, circa', LORA_I(52), INK), testo('185.000 €', TIT(120), ROSSO), testo('di buoni non usati', LORA_I(52), INK)], seed=14, pad=(56, 12), inclin=-2), 540, 520, 34.5)
pop(cartoncino([testo('non vanno persi,', LORA_I(52), INK), testo('ma è meglio usarli', TIT(70), VERDE)], seed=15, inclin=2), 540, 1660, 38.1)
# S6 la regola
L.regola(41.8, [testo('Il buono', LORA(56), INK), testo('si attiva,', TIT(100), BLU),
                testo('non si dimentica.', LORA_I(64), ROSSO)], 43.2)
# FINE Achille
L.chiusura('Hai dubbi sul buono?', 'SCRIVICI', T_ACH + 3.1, 'te le giriamo noi', T_ACH + 6.8)
L.fondo_fine('6', 6)

if __name__ == '__main__':
    L.main()
