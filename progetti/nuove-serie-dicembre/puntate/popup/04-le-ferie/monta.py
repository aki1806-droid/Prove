"""Il Libro pop-up, puntata 4: «Le ferie» (chi decide e quando). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Libro_popup_04_Le_ferie_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Fonte: discorso dell'assemblea del 7/12/2026 (ipotesi CCNL 2025-2027, accordo AOUP 15/4/2026, DL 144/2026 conv. L. 174/2026).
Voci eleven_v4: Lea flow nrblfdmtpRJ8cJSAgDQQ, Achille flow AGGiE9SelLXt2km1KGNc; tempi = parole ElevenLabs / 1,12."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 46.6
DUR = 57.8
SC = [(0, 5.04, '1'), (5.04, 14.85, '2'), (14.85, 23.47, '3'), (23.47, 31.58, '4'), (31.58, 39.29, '5'), (39.29, 46.3, '6'), (46.3, DUR, 'fine')]
L = Libro(R, SC, DUR, T_ACH, 'Libro_popup_04_Le_ferie_9x16.mp4')
el, pop = L.el, L.pop

# S1 «Apriamo il libro. Pagina quattro: le ferie, chi decide e quando.»
L.apertura(4, 'Le ferie', 1.6)
el(cartoncino([testo('chi decide e quando', LORA_I(54), INK)], seed=3, inclin=2), 560, 640, 3.2, ing='slideR')
# S2 28 o 32 giorni dal 2027
pop(linguetta('NUOVO CONTRATTO · DAL 2027', BLU, 4, 2, 44), 520, 250, 6.7)
pop(cartoncino([testo('28 giorni', TIT(130), ROSSO), testo('se lavori su 5 giorni', LORA_I(52), INK)], seed=5, pad=(56, 12), inclin=-2), 540, 480, 9.2)
pop(cartoncino([testo('32 giorni', TIT(110), BLU), testo('se lavori su 6', LORA_I(52), INK)], seed=6, pad=(56, 12), inclin=2), 540, 1640, 12.6)
# S3 l'estate
pop(linguetta('D’ESTATE', ARANCIO, 7, -2, 54), 520, 250, 15.0)
pop(cartoncino([testo('15 giorni di fila', TIT(84), ROSSO), testo('fra giugno e settembre', LORA_I(52), INK)], seed=8, inclin=-2, larg=900), 540, 480, 15.6)
pop(cartoncino([testo('in Azienda, accordo 2026:', LORA_I(48), INK), testo('già 3 settimane', TIT(80), VERDE)], seed=9, inclin=2, larg=900), 540, 1640, 19.8)
# S4 la risposta entro 15 giorni
el(linguetta('TIRA LA LINGUETTA', ROSSO, 10, -2, 44), 360, 250, 23.6, 25.0, ing='slideL')
pop(cartoncino([testo('risposta entro', LORA_I(56), INK), testo('15 giorni', TIT(130), ROSSO)], seed=11, pad=(56, 12), inclin=2), 540, 470, 27.5)
pop(cartoncino([testo('Non il silenzio:', LORA_I(52), INK), testo('una risposta.', TIT(76), BLU)], seed=12, inclin=-2), 540, 1650, 29.2, ing='slam')
# S5 le ferie si possono perdere
pop(linguetta('ATTENZIONE · ULTIMA PIEGA', ROSSO, 13, 2, 46), 520, 250, 31.7)
pop(cartoncino([testo('con la nuova legge', LORA_I(52), INK), testo('le ferie non fatte', TIT(70), INK), testo('si possono perdere', TIT(70), ROSSO)], seed=14, inclin=-2, larg=900), 540, 520, 33.6)
pop(cartoncino([testo('tocca all’Azienda', TIT(62), BLU), testo('farle fare davvero', LORA_I(50), INK)], seed=15, inclin=2), 540, 1660, 37.1)
# S6 la regola
L.regola(40.8, [testo('Le ferie si chiedono', LORA(56), INK), testo('per tempo', TIT(100), BLU),
                testo('e la risposta si pretende.', LORA_I(56), ROSSO)], 42.2)
# FINE Achille
L.chiusura('Hai ferie arretrate?', 'DILLO A NOI', T_ACH + 3.1, 'le ferie sono un diritto, non un favore', T_ACH + 7.0)
L.fondo_fine('6', 6)

if __name__ == '__main__':
    L.main()
