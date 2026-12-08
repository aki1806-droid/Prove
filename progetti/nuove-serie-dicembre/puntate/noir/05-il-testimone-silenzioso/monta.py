"""Noir di corsia, fascicolo 5: «Il testimone silenzioso». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Noir_05_Il_testimone_silenzioso_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (flow in ../voci.txt); tempi = parole ElevenLabs / 1,12.
Fonte: discorso dell'assemblea del 7/12/2026 (ipotesi di CCNL, art. 34: tutela legale, supporto psicologico, ferie solidali)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 39.23
DUR = 50.92
SC = [(0, 7.76, '1'), (7.76, 13.62, '2'), (13.62, 20.22, '3'), (20.22, 28.9, '4'), (28.9, 33.97, '5'), (33.97, 39.1, '6'), (39.1, DUR, 'fine')]
N = Noir(R, SC, DUR, T_ACH, 'Noir_05_Il_testimone_silenzioso_9x16.mp4')
el = N.el

# S1 il testimone
N.apertura(5, ['Il testimone', 'silenzioso'], 2.0)
el(timbro('NON PARLAVA', 60, -4), 600, 1080, 6.8, ing='slam')
# S2 la spinta
el(scheda([testo('Un collega', CORS(52), NERO), testo('spinto contro il muro.', MAC_B(42), NERO)], 2, inclin=2), 540, 330, 8.5, ing='vola')
el(bianco('«Niente di grave.»', CORS(62)), 540, 1500, 10.86, ing='scrivi')
el(timbro('LASCIA STARE', 64, 4), 540, 1700, 12.6, ing='slam')
# S3 i silenzi
el(bianco('Le aggressioni spariscono', CORS(56)), 540, 290, 14.1, ing='scrivi')
el(scheda([testo('non nei verbali,', MAC(44), NERO), testo('nei silenzi.', GLOOCK(84), ROSSO)], 3), 540, 1500, 15.6, ing='srotola')
el(timbro('SE NESSUNO SCRIVE, NON È SUCCESSO', 44, -3), 540, 1760, 17.7, ing='slam')
# S4 l'indizio
el(timbro('L’INDIZIO', 70, -4), 540, 330, 20.3, ing='slam')
el(bianco('art. 34 del nuovo contratto, ancora un’ipotesi', CORS(42)), 540, 500, 21.0, ing='scrivi')
for i, (righe, t) in enumerate([([testo('avvocato pagato', GLOOCK(62), NERO)], 24.45),
                                ([testo('supporto psicologico', GLOOCK(56), NERO)], 25.6),
                                ([testo('30 giorni di ferie solidali', CORS(48), NERO), testo('dei colleghi', MAC_B(40), NERO)], 26.57)]):
    el(scheda(righe, 5 + i, inclin=(-2, 1, -1)[i], pad=(40, 16)), 540, (1300, 1480, 1690)[i], t, ing='vola')
# S5 la regola
N.regola('QUINTA', 29.0, [testo('Ogni aggressione', CORS(58), NERO), testo('si segnala.', GLOOCK(84), ROSSO)], 30.5)
el(scheda([testo('ANCHE QUELLA CHE SEMBRA NIENTE', MAC_B(38), NERO)], 9, inclin=1), 540, 1800, 32.3, ing='vola')
# S6 si alza
el(bianco('Fuori pioveva ancora.', CORS(58)), 540, 300, 35.4, ing='scrivi')
el(bianco('Aveva deciso di parlare.', GLOOCK(66)), 540, 420, 37.1, ing='scrivi')
# FINE Achille
N.chiusura('Le tutele', 'VANNO CHIESTE SUBITO', T_ACH + 3.4, 'CHIAMACI QUEL GIORNO STESSO', T_ACH + 9.2)
N.fondo_fine('1', 4)

if __name__ == '__main__':
    N.main()
