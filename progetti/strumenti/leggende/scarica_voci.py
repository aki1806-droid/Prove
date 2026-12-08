"""Scarica le voci (narratore e Achille) dal risultato di creative_get_flow_run_status salvato su file.
    python3 scarica_voci.py <risultato.json> ...  -> pdro-leggende-NN-*/audio/narratore_grezzo.mp3, achille_grezzo.mp3"""
import glob, json, os, subprocess, sys
QUI = os.path.dirname(os.path.abspath(__file__)); PR = os.path.dirname(os.path.dirname(QUI))
S = json.load(open(f'{PR}/pdro-leggende-di-corsia/voci_sessioni.json'))
M = {}
for n, v in S.items():
    for chi in ('narr', 'ach'):
        for s in v.get(chi, []): M[s] = (n, chi)
for f in sys.argv[1:]:
    r = json.load(open(f))
    if isinstance(r, list): r = json.loads(r[0]['text'])
    for g in r['generations']:
        u = g.get('content_url')
        if g['status'] != 'completed' or not u: print('non pronta', g['id'], g['status']); continue
        s = u.split('/content_generation/')[1].split('/')[0]
        if s not in M or int(M[s][0]) < 16: continue
        n, chi = M[s]; d = glob.glob(f'{PR}/pdro-leggende-{n}-*')[0]
        dest = f"{d}/audio/{'narratore' if chi == 'narr' else 'achille'}_grezzo.mp3"
        if not os.path.exists(dest):
            subprocess.run(['curl', '-sfL', '-o', dest, u.split('?')[0] + '?' + u.split('?')[1]], check=True)
        print(n, chi, g.get('duration_secs'))
