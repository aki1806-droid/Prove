"""Il Libro pop-up, puntata 2: «Il permesso» (visite, esami, malattie gravi). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Libro_popup_02_Il_permesso_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Fonte: discorso dell'assemblea del 7/12/2026, slide 17 (ipotesi CCNL Sanità 2025-2027, in attesa di firma definitiva).
Voci eleven_v4: Lea flow NjojYwT8SKIv6o0rdC0z, Achille flow blPkgxoDfWVpCZYsp1Xd; tempi = parole ElevenLabs / 1,12."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 41.7
DUR = 52.25
SC = [(0, 4.69, '1'), (4.69, 13.69, '2'), (13.69, 23.62, '3'), (23.62, 28.58, '4'), (28.58, 34.29, '5'), (34.29, 41.4, '6'), (41.4, DUR, 'fine')]
L = Libro(R, SC, DUR, T_ACH, 'Libro_popup_02_Il_permesso_9x16.mp4')
el, pop = L.el, L.pop

# S1 «Apriamo il libro. Pagina due: il permesso per visite ed esami.»
L.apertura(2, 'Il permesso', 1.6)
el(cartoncino([testo('per visite ed esami', LORA_I(54), INK)], seed=3, inclin=2), 560, 640, 3.2, ing='slideR')
# S2 18 ore l'anno
pop(linguetta('NUOVO CONTRATTO · IPOTESI', BLU, 4, 2, 46), 520, 250, 4.8)
pop(cartoncino([testo('18 ore', TIT(150), ROSSO), testo('l’anno', LORA_I(64), INK)], seed=5, pad=(60, 14), inclin=-2), 540, 470, 8.7)
for i, (s, t, c) in enumerate([('visite', 10.1, GIALLO), ('terapie', 10.6, ROSA), ('esami', 11.4, MENTA)]):
    pop(linguetta(s, c, 6 + i, (-3, 2, -2)[i], 54, INK), (250, 560, 860)[i], 1600, t)
pop(cartoncino([testo('il viaggio è compreso', TIT(58), VERDE)], seed=9, inclin=1), 540, 1770, 12.15)
# S3 altre 10 ore
el(linguetta('TIRA LA LINGUETTA', ROSSO, 10, -2, 44), 360, 250, 13.8, 15.4, ing='slideL')
pop(cartoncino([testo('altre', LORA_I(56), INK), testo('10 ore', TIT(140), ROSSO)], seed=11, pad=(56, 12), inclin=2), 540, 450, 15.4)
pop(cartoncino([testo('malattia oncologica', TIT(54), INK), testo('o invalidità dal 74%', TIT(54), BLU)], seed=12, larg=860), 540, 1560, 17.0)
pop(cartoncino([testo('anche per il genitore', LORA_I(48), INK), testo('di un figlio minorenne', LORA_I(48), INK)], seed=13, inclin=-1), 540, 1790, 20.9)
# S4 come si chiede
pop(linguetta('COME SI CHIEDE?', VERDE, 14, -2, 54), 520, 250, 23.7)
pop(cartoncino([testo('3 giorni', TIT(130), INK), testo('di preavviso', LORA_I(58), INK)], seed=15, pad=(56, 12), inclin=-2), 540, 470, 25.0)
pop(cartoncino([testo('24 ore', TIT(96), ROSSO), testo('se è urgente', LORA_I(52), INK)], seed=16, inclin=3), 560, 1650, 26.6)
# S5 a ore o a giornata
pop(linguetta('ULTIMA PIEGA', ARANCIO, 17, 2, 54), 520, 250, 28.7)
pop(cartoncino([testo('A ORE', TIT(90), VERDE), testo('l’accessorio non viene toccato', LORA_I(46), INK)], seed=18, larg=900), 540, 470, 30.3)
pop(cartoncino([testo('A GIORNATA INTERA', TIT(76), ROSSO), testo('sì.', MANO(80), INK)], seed=19, inclin=-2), 540, 1660, 32.7, ing='slam')
# S6 la regola
L.regola(35.6, [testo('Prima di chiedere il permesso,', LORA(52), INK), testo('scegli bene', TIT(100), BLU),
                testo('se a ore o a giornata.', LORA_I(60), ROSSO)], 37.3)
# FINE Achille
L.chiusura('Il nuovo contratto aspetta', 'LA FIRMA DEFINITIVA', T_ACH + 3.2, 'quando arriva, ti spieghiamo noi', T_ACH + 5.9)
L.fondo_fine('6', 6)

if __name__ == '__main__':
    L.main()
