"""Consegna dei film di sala 01, 03–13 e sala_tutti_muto: copie d'invio < 30 MB (versione _piano, più il ciclo dell'01)
e caricamento su HeyGen (account 1) di muto, piano e alta; sopra i 195 MB si carica una copia ricompressa a 190 MB.
Scrive gli asset in lavoro/asset_sala.tsv (riprende da dove si è fermato). python3 sala_consegna.py"""
import os, glob, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from heygen_api import asset

P = '/home/user/Prove/progetti/ei-22dic-trailer-e-sala/'
OUT, INV, TSV = P + 'output/sala/', P + 'output/invio/', P + 'lavoro/asset_sala.tsv'
C = os.path.dirname(os.path.abspath(__file__)) + '/compressa.py'
fatti = dict(l.rstrip('\n').split('\t') for l in open(TSV)) if os.path.exists(TSV) else {}

film = [f for n in [1] + list(range(3, 14)) for f in glob.glob(f'{OUT}sala_{n:02d}_*_piano.mp4')]
for f in film + [glob.glob(OUT + 'sala_01_*_ciclo.mp4')[0]]:
    d = INV + os.path.basename(f)[:-4] + '_invio.mp4'
    if not os.path.exists(d):
        subprocess.run(['python3', C, f, d, '25'], check=True)

carica = []
for f in sorted(glob.glob(OUT + 'sala_*.mp4')):
    b = os.path.basename(f)
    if b.startswith(('sala_02_', 'sala_14_')) or '195' in b: continue   # 02 e 14 già caricati
    carica.append(f)
for f in carica:
    b = os.path.basename(f)[:-4]
    if b in fatti: continue
    src = f
    if os.path.getsize(f) > 195 * 2**20:
        src = f[:-4] + '195.mp4'
        if not os.path.exists(src):
            subprocess.run(['python3', C, f, src, '190'], check=True)
    a = asset(src)
    fatti[b] = a
    with open(TSV, 'a') as t: t.write(f'{b}\t{a}\n')
print('FINE consegna', len(fatti))
