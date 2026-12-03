"""python3 -I scarica.py <risposta creative_get_flow_run_status salvata> : scarica ogni generazione nel file di sessioni.json;
salva anche i tempi parola della voce (audio/<nome>.parole.json)"""
import json, os, subprocess, sys
D = os.path.dirname(os.path.abspath(__file__)); S = json.load(open(f'{D}/sessioni.json'))['file']
G = json.load(open(sys.argv[1]))
words = {m['generation_id']: m.get('words') for m in G.get('media', [])}
for g in G['generations']:
    if g.get('status') != 'completed':
        print('non pronto', g['id']); continue
    sid = g['content_url'].split('content_generation/')[1].split('/')[0]
    if sid in S:
        out = f'{D}/{S[sid]}'
        subprocess.run(['curl', '-s', '-o', out, g['content_url']], check=True)
        if words.get(g['id']):
            json.dump(words[g['id']], open(out.rsplit('.', 1)[0] + '.parole.json', 'w'), ensure_ascii=False)
        print(S[sid], g.get('duration_secs'))
