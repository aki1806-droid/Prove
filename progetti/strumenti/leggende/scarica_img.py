"""Scarica le illustrazioni dai risultati di creative_get_flow_run_status salvati su file (JSON).
    python3 scarica_img.py <risultato.json> [...]   (mappa sessione -> puntata/scena in pdro-leggende-di-corsia/nodi_immagini.json)"""
import glob, json, os, subprocess, sys
from PIL import Image
QUI = os.path.dirname(os.path.abspath(__file__)); PR = os.path.dirname(os.path.dirname(QUI))
M = {v['sess']: k for k, v in json.load(open(f'{PR}/pdro-leggende-di-corsia/nodi_immagini.json')).items()}
fatte = 0; manca = []
for f in sys.argv[1:]:
    r = json.load(open(f))
    if isinstance(r, list): r = json.loads(r[0]['text'])
    for g in r['generations']:
        s = g['content_url'].split('/content_generation/')[1].split('/')[0] if g.get('content_url') else None
        if g['status'] != 'completed' or s not in M:
            manca.append((s, g['status'])); continue
        n, sc = M[s].split('/'); d = glob.glob(f'{PR}/pdro-leggende-{n}-*')[0]
        png = f'{d}/img/{sc}.png'
        if not os.path.exists(png):
            subprocess.run(['curl', '-sfo', png, g['content_url']], check=True)
        Image.open(png).convert('RGB').save(f'{d}/grafiche/{sc}.jpg', quality=92); fatte += 1
print('scaricate', fatte, 'non pronte', manca)
