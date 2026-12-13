"""Voci di «CISL FP Pictures · Stagione 2» (solo AOUP, dicembre 2026). Scelte di Achille (13/12): HeyGen come passante
(eleven_v4) sul CONNETTORE dell'account 1. Una traccia Luca Ward per trailer (S1-S5) e una traccia comune con le
chiusure di Achille (S6), blocchi uniti da <break time="1.6s"/>. Dopo la create_speech del connettore, «scarica» rifà
la stessa richiesta sull'API (risponde dalla cache, pochi centesimi) e salva il json con i tempi parola per parola.
    python3 voci.py testi            -> <nome>-testo.txt (testi presi da SCRIPT.md)
    python3 voci.py scarica NOME     -> <nome>.json, <nome>-grezzo.mp3
    python3 voci.py taglia N         -> audio/ del trailer N
"""
import json, os, re, sys
QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(QUI)); sys.path.insert(0, os.path.join(os.path.dirname(QUI), 'chicedomani'))
from voci import blocchi, scrivi, PR  # noqa: E402
WARD, ACHILLE = 'e4bd8d8a357f41a99502309874733c16', '9b851842ce54449fb9ff501751ca0271'
PROG = 'cisl-fp-pictures-stagione-2'
T = {1: 't01-il-colpo-degli-arretrati', 2: 't02-agente-in-reperibilita', 3: 't03-naufraghi-della-notte', 4: 't04-l-arringa'}
B = ' <break time="1.6s"/> '


def copioni():
    s = open(f'{PR}/{PROG}/SCRIPT.md').read()
    out = {}
    for n, corpo in re.findall(r'^## (\d+) ·.*?\n(.*?)(?=^## |\Z)', s, re.S | re.M):
        out[int(n)] = re.findall(r'^- \*\*S\d [^*]+:\*\* (.+)$', corpo, re.M)
    return out


def tracce():
    c = copioni()
    t = {f'ward-p2-{n}': c[n][:5] for n in T}
    t['achille-p2a'] = [c[n][5] for n in T]
    return t


if __name__ == '__main__':
    cosa = sys.argv[1]
    if cosa == 'testi':
        for nome, tt in tracce().items():
            assert len(tt) in (4, 5), (nome, len(tt))
            open(f'{QUI}/{nome}-testo.txt', 'w').write(B.join(tt)); print(nome, len(B.join(tt)))
    elif cosa == 'scarica':
        from heygen_api import voce
        nome = sys.argv[2]; voce(ACHILLE if nome.startswith('achille') else WARD, f'{QUI}/{nome}-testo.txt', f'{QUI}/{nome}')
    else:
        n = int(sys.argv[2])
        w = [b for b in blocchi(f'ward-p2-{n}', QUI) if b]
        assert len(w) == 5, len(w)
        ach = [b for b in blocchi('achille-p2a', QUI) if b][n - 1]
        scrivi(f'{PROG}/{T[n]}', [(f'{QUI}/ward-p2-{n}-grezzo.mp3', b, 'narratore') for b in w]
               + [(f'{QUI}/achille-p2a-grezzo.mp3', ach, 'achille')])
