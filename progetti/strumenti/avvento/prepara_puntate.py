"""Dopo voci e trascrizioni: parole, testi senza tag, file del montaggio e passo «voce» di os.py, per ogni puntata.
    python3 prepara_puntate.py <file risultato di creative_get_flow_run_status con le trascrizioni> NN [NN ...]"""
import glob, json, os, re, shutil, subprocess, sys
from PIL import Image
r = json.load(open(sys.argv[1]))
Q = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(os.path.dirname(Q))
SERIE = os.environ.get('SERIE', 'pdro-avvento')   # SERIE=pdro-feste per le storie delle Feste
for n in sys.argv[2:]:
    d = glob.glob(f'{P}/{SERIE}-{n}-*')[0]
    ses = dict(l.split()[:2] for l in open(f'{d}/audio/sessioni.txt') if len(l.split()) >= 2)
    t = next(x for x in r['transcripts'] if ses['narratore'] in x['source']['url'])
    w = t['words']; json.dump({'words': w}, open(f'{d}/audio/parole_raw.json', 'w'), ensure_ascii=False)
    keep = [x for x in w if x.get('type') == 'word' and not re.match(r'^\[|^[a-z]+\]$', x['text'])]
    json.dump({'words': keep}, open(f'{d}/audio/parole_grezzo.json', 'w'), ensure_ascii=False)
    os.makedirs(f'{d}/voce_testi_tag', exist_ok=True); nw = 0
    for f in sorted(glob.glob(f'{d}/voce_testi/0*_narratore.txt')):
        tg = f'{d}/voce_testi_tag/' + os.path.basename(f)
        if not os.path.exists(tg): shutil.copy(f, tg)
        s = re.sub(r'  +', ' ', re.sub(r'\[[^\]]*\]\s*', '', open(tg).read())).strip()
        open(f, 'w').write(s + '\n'); nw += len([x for x in s.split() if any(c.isalnum() for c in x)])
    b = json.load(open(f'{d}/blocchi.json'))
    for s in b['scene']: s['tipo'] = 'GRAFICA'
    json.dump(b, open(f'{d}/blocchi.json', 'w'), ensure_ascii=False, indent=1)
    Image.new('RGBA', (10, 10), (0, 0, 0, 0)).save(f'{d}/logo_card.png')
    os.makedirs(f'{d}/avatar', exist_ok=True); os.makedirs(f'{d}/suoni', exist_ok=True)
    json.dump({'card': [700, 1760], 'motto': [0, 1920]}, open(f'{d}/avatar/zona.json', 'w'))
    fa = b['scene'][-1]['frame'][0]; shutil.copy(f'{d}/grafiche/{fa}.jpg', f'{d}/grafiche/{fa}_av.jpg')
    shutil.copy(f'{P}/pdro-avvento-00-lanterna-di-jack/suoni/musica.mp3', f'{d}/suoni/')
    for f in glob.glob(f'{Q}/suoni/*.mp3'): shutil.copy(f, f'{d}/suoni/')
    print(os.path.basename(d), 'parole', len(keep), 'testo', nw, 'OK' if len(keep) == nw else 'DIVERSE!')
    subprocess.run(['python3', f'{P}/strumenti/oggetti/os.py', d, 'voce'], check=True)
