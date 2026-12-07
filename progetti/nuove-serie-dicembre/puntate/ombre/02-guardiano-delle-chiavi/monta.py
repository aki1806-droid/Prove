"""Teatro d'ombre, puntata 2: «Il guardiano delle chiavi» (responsabilità senza riconoscimento). Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Ombre_02_Il_guardiano_delle_chiavi_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4: narratrice Serena con atempo 1,06, chiusura Achille nuovo 1 con atempo 1,12; tempi già divisi.
L'audio dell'avatar è stato caricato già accelerato: il webm va a velocità normale."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 34.8
DUR = 46.2
SC = [(0, 4.0, '1'), (4.0, 10.45, '2'), (10.45, 17.17, '3'), (17.17, 24.42, '4'), (24.42, 30.36, '5'), (30.36, 34.5, '6'), (34.5, DUR, 'fine')]

rv = reel(R, SC, DUR, T_ACH, 'Ombre_02_Il_guardiano_delle_chiavi_9x16.mp4')
el = rv.el

# S1 0 - 4.0  «C'era un uomo che custodiva tutte le chiavi di una grande casa.»
titolo(el, 2, 'Il guardiano delle chiavi')
# S2 4.0 - 10.45
el(banda([testo('Sapeva quale porta', FELL_I(66), CREMA), testo('apriva ogni chiave', FELL_I(66), CREMA)]), 540, 330, 4.15, ing='srotola')
el(banda([testo('Se mancava lui,', FELL_I(58), CREMA)]), 540, 1480, 7.7, ing='scrivi')
el(banda([testo('la casa restava chiusa.', FELL_I(58), AMBRA)]), 540, 1630, 8.7, ing='scrivi')
# S3 10.45 - 17.17
el(banda([testo('Ogni anno il mazzo', FELL_I(62), CREMA), testo('diventava più pesante', FELL_I(62), CREMA)]), 540, 300, 10.55, ing='srotola')
el(banda([testo('Nessuno chiese quanto pesasse', FELL_I(54), AMBRA_C)]), 540, 1500, 13.2, ing='fade')
el(banda([testo('NÉ GLI DISSE GRAZIE', SC_(72), BRACE)]), 540, 1680, 15.55, ing='slam')
# S4 17.17 - 24.42
el(banda([testo('Una sera lo posò sul tavolo', FELL_I(58), CREMA), testo('e lo guardò bene', FELL_I(58), CREMA)]), 540, 300, 17.3, ing='srotola')
el(banda([testo('Ogni chiave, un compito.', FELL_I(56), CREMA)]), 540, 1480, 20.1, ing='scrivi')
el(banda([testo('Il suo nome…', FELL_I(60), AMBRA)]), 540, 1630, 22.1, ing='scrivi')
el(banda([testo('da nessuna parte.', FELL_I(64), BRACE)]), 540, 1780, 23.0, ing='pop')
# S5 24.42 - 30.36
el(banda([testo('Chiese che quel peso fosse', FELL_I(60), CREMA)]), 540, 330, 26.5, ing='srotola')
for i, (s, t) in enumerate([('SCRITTO', 27.85), ('RICONOSCIUTO', 28.5), ('E DIVISO', 29.36)]):
    el(banda([testo(s, SC_(80), AMBRA if i < 2 else CREMA)]), 540, 1420 + i * 168, t, ing='slam')
# S6 30.36 - 34.5  la morale
el(banda([testo('Da quel giorno,', FELL_I(56), AMBRA_C), testo('chi porta le chiavi', FELL_I(66), CREMA),
          testo('ha anche un nome sulla porta.', FELL_I(66), AMBRA)], larg=980, pad=(40, 30)), 540, 1560, 30.45, ing='srotola')
# FINE 34.5 - DUR  Achille
chiusura(el, T_ACH, [('Le responsabilità che nessuno vede', 0), ('si possono far vedere.', 2.2)], T_ACH + 3.3,
         'Chiedere riconoscimento', 'NON È UN CAPRICCIO', T_ACH + 8.2)
rv.fondo_fine = fondo_fine(rv, '6', 4)

if __name__ == '__main__':
    rv.main()
