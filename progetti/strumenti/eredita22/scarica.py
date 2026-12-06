"""python3 scarica.py indice=url ... → salva nelle cartelle immagini/ dei progetti (indici di immagini.json)."""
import json, subprocess, sys
from PIL import Image
J = json.load(open('/home/user/Prove/progetti/strumenti/eredita22/immagini.json'))['jobs']
for a in sys.argv[1:]:
    i, u = a.split('=', 1); out = '/home/user/Prove/progetti/' + J[int(i)]['out']
    subprocess.run(['curl', '-sS', '-o', out, u], check=True); print(i, out.split('/')[-1], Image.open(out).size)
