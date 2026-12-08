"""Il Libro pop-up, puntata 6: «L'aggressione» (le tutele dell'art. 34). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Libro_popup_06_L_aggressione_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Fonte: discorso dell'assemblea del 7/12/2026 (ipotesi CCNL Sanità 2025-2027, art. 34).
Voci eleven_v4: Lea flow a48VwbEiLfUuKaZurNAo, Achille flow Q5dU1Lzqt2oPaR6jykKB; tempi = parole ElevenLabs / 1,12."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 40.6
DUR = 50.8
SC = [(0, 4.69, '1'), (4.69, 11.97, '2'), (11.97, 19.47, '3'), (19.47, 27.69, '4'), (27.69, 34.37, '5'), (34.37, 40.3, '6'), (40.3, DUR, 'fine')]
L = Libro(R, SC, DUR, T_ACH, 'Libro_popup_06_L_aggressione_9x16.mp4')
el, pop = L.el, L.pop

# S1 «Apriamo il libro. Pagina sei: l'aggressione, e i primi passi.»
L.apertura(6, 'L’aggressione', 1.6)
el(cartoncino([testo('e i primi passi', LORA_I(54), INK)], seed=3, inclin=2), 560, 640, 3.6, ing='slideR')
# S2 l'Azienda ti difende
pop(linguetta('NUOVO CONTRATTO · IPOTESI', BLU, 4, 2, 44), 520, 250, 6.4)
pop(cartoncino([testo('Se ti aggrediscono,', LORA_I(56), INK), testo('l’Azienda', TIT(96), INK), testo('ti difende', TIT(110), ROSSO)], seed=5, pad=(56, 14), inclin=-2), 540, 1600, 9.3)
# S3 avvocato e parte civile
pop(linguetta('LA DIFESA', VERDE, 6, -2, 54), 520, 250, 12.1)
pop(cartoncino([testo('avvocato pagato', TIT(80), BLU), testo('per tutti i gradi di giudizio', LORA_I(48), INK), testo('consulenti compresi', LORA_I(48), INK)], seed=7, inclin=2, larg=920), 540, 500, 12.4)
pop(cartoncino([testo('l’Azienda può costituirsi', LORA_I(50), INK), testo('parte civile', TIT(90), ROSSO), testo('accanto a te', LORA_I(50), INK)], seed=8, inclin=-2), 540, 1640, 16.3)
# S4 supporto psicologico e ferie solidali
el(linguetta('TIRA LA LINGUETTA', ROSSO, 9, -2, 44), 360, 250, 19.6, 21.0, ing='slideL')
pop(cartoncino([testo('supporto psicologico', TIT(66), BLU), testo('garantito', TIT(66), BLU), testo('salvo tua diversa scelta', LORA_I(46), INK)], seed=10, inclin=2, larg=900), 540, 500, 21.0)
pop(cartoncino([testo('30 giorni', TIT(120), ROSSO), testo('di ferie solidali dei colleghi', LORA_I(48), INK)], seed=11, pad=(56, 12), inclin=-2), 540, 1650, 24.9)
# S5 vanno chieste subito
pop(linguetta('ATTENZIONE · ULTIMA PIEGA', ROSSO, 12, 2, 46), 520, 250, 27.8)
pop(cartoncino([testo('queste tutele', LORA_I(54), INK), testo('non arrivano da sole', TIT(66), INK)], seed=13, inclin=-2, larg=900), 540, 480, 29.8)
pop(cartoncino([testo('vanno chieste', TIT(80), BLU), testo('SUBITO', TIT(120), ROSSO)], seed=14, inclin=2, pad=(56, 12)), 540, 1650, 31.9, ing='slam')
# S6 la regola
L.regola(35.8, [testo('Dopo un’aggressione,', LORA(56), INK), testo('non restare', TIT(100), BLU),
                testo('da solo.', LORA_I(64), ROSSO)], 37.3)
# FINE Achille
L.chiusura('Se succede a te o a un collega', 'CHIAMACI', T_ACH + 3.3, 'quel giorno stesso', T_ACH + 5.1)
L.fondo_fine('6', 6)

if __name__ == '__main__':
    L.main()
