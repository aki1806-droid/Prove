"""Noir di corsia, fascicolo 6: «Il tredicesimo armadietto». Reel 9:16 per l'AOUP.
python3 monta.py                        -> output/Noir_06_Il_tredicesimo_armadietto_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Voci eleven_v4 (flow in ../voci.txt); tempi = parole ElevenLabs / 1,12.
Fonte: d.lgs. 81/2008 (rappresentanti dei lavoratori per la sicurezza)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from stile import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
T_ACH = 41.66
DUR = 52.35
SC = [(0, 8.73, '1'), (8.73, 14.88, '2'), (14.88, 22.83, '3'), (22.83, 30.26, '4'), (30.26, 36.4, '5'), (36.4, 41.5, '6'), (41.5, DUR, 'fine')]
N = Noir(R, SC, DUR, T_ACH, 'Noir_06_Il_tredicesimo_armadietto_9x16.mp4')
el = N.el

# S1 lo spogliatoio
N.apertura(6, ['Il tredicesimo', 'armadietto'], 2.0)
el(bianco('Una chiave che non apriva niente.', CORS(50)), 540, 1080, 7.2, ing='scrivi')
# S2 l'armadietto
el(timbro('ARMADIETTO 13', 66, -4), 560, 320, 9.3, ing='slam')
el(bianco('Non si chiudeva da mesi.', CORS(58)), 540, 470, 10.4, ing='scrivi')
el(scheda([testo('Dentro, ogni notte:', CORS(48), NERO), testo('borsa e telefono', MAC_B(44), NERO)], 2, inclin=2), 540, 1620, 12.8, ing='vola')
# S3 il guasto
el(bianco('Nessun ladro, per ora.', GLOOCK(70)), 540, 300, 15.0, ing='slam')
for i, (righe, t) in enumerate([([testo('serratura rotta', GLOOCK(60), NERO)], 17.1),
                                ([testo('lampada spenta', GLOOCK(60), NERO)], 18.3),
                                ([testo('segnalazione a voce', CORS(50), NERO), testo('mai arrivata', MAC_B(44), ROSSO)], 19.6)]):
    el(scheda(righe, 3 + i, inclin=(-2, 1, -1)[i], pad=(40, 16)), 540, (1300, 1480, 1690)[i], t, ing='vola')
# S4 l'indizio
el(timbro('L’INDIZIO', 70, -4), 540, 330, 22.9, ing='slam')
el(scheda([testo('In ogni azienda', CORS(50), NERO), testo('i rappresentanti dei lavoratori', MAC_B(36), NERO), testo('per la sicurezza', GLOOCK(64), ROSSO)], 6), 540, 1450, 25.0, ing='srotola')
el(bianco('Anche lo spazio in cui ti cambi.', CORS(50)), 540, 1760, 27.5, ing='scrivi')
# S5 la regola
N.regola('SESTA', 30.4, [testo('Un guasto segnalato a voce', CORS(50), NERO), testo('è un guasto che resta.', GLOOCK(64), ROSSO)], 31.9)
el(scheda([testo('SI SCRIVE, CON LA DATA', MAC_B(44), NERO)], 9, inclin=1), 540, 1800, 34.6, ing='vola')
# S6 l'uscita
el(bianco('Domani la segnalazione', CORS(58)), 540, 300, 38.8, ing='scrivi')
el(bianco('sarebbe partita per iscritto.', GLOOCK(60)), 540, 420, 40.5, ing='scrivi')
# FINE Achille
N.chiusura('Anche lo spogliatoio', 'È UN POSTO DI LAVORO', T_ACH + 4.6, 'SEGNALALO PER ISCRITTO', T_ACH + 7.3)
N.fondo_fine('1', 4)

if __name__ == '__main__':
    N.main()
