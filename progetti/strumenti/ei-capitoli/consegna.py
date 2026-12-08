"""Carica su HeyGen (account 1, chiave API dal proxy) i video finiti dei capitoli: python3 consegna.py
Scrive lavoro/asset.tsv (riprende da dove si è fermato). Link: https://resource2.heygen.ai/video/<asset>/original.mp4"""
import os, glob, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from heygen_api import asset
C = '/home/user/Prove/progetti/ei-capitoli/'; TSV = C + 'lavoro/asset.tsv'
fatti = dict(l.rstrip('\n').split('\t') for l in open(TSV)) if os.path.exists(TSV) else {}
for f in sorted(glob.glob(C + 'output/EI_*.mp4')):
    b = os.path.basename(f)[:-4]
    if b in fatti: continue
    a = asset(f); fatti[b] = a
    with open(TSV, 'a') as t: t.write(f'{b}\t{a}\n')
    print(b, a, flush=True)
print('FINE', len(fatti))
