"""PUT dei file di un create_asset_upload_batch di Heygen 2, letto dalla trascrizione: python3 put_batch.py batch_id
I percorsi locali si ricavano dal filename (ei22_pN_nome.png → progetto pN/immagini/nome.png). Scrive asset.json."""
import json, glob, subprocess, sys, os
B = sys.argv[1]; P = '/home/user/Prove/progetti/'
PR = {'p1': 'ei-p1-l-invito', 'p2': 'ei-p2-il-sasso-in-tasca', 'p3': 'ei-p3-domani'}
uses, res = {}, None
for p in glob.glob('/root/.claude/projects/*/*.jsonl'):
    for l in open(p):
        try: d = json.loads(l)
        except Exception: continue
        c = d.get('message', {}).get('content', []) if isinstance(d.get('message'), dict) else []
        if not isinstance(c, list): continue
        for x in c:
            if not isinstance(x, dict): continue
            if x.get('type') == 'tool_use' and x.get('name', '').endswith('create_asset_upload_batch'): uses[x['id']] = x['input']['files']
            if x.get('type') == 'tool_result' and x.get('tool_use_id') in uses:
                t = x['content'] if isinstance(x['content'], str) else ''.join(y.get('text', '') for y in x['content'])
                try: r = json.loads(t)
                except Exception: continue
                if r.get('batch_id') == B: res = (uses[x['tool_use_id']], r)
files, r = res
out = {}
for f, it in zip(files, r['items']):
    _, pn, nome = f['filename'].split('_', 2); path = f'{P}{PR[pn]}/immagini/{nome}'
    h = sum([['-H', f'{k}: {v}'] for k, v in it['upload_headers'].items()], [])
    code = subprocess.run(['curl', '-sS', '-o', '/dev/null', '-w', '%{http_code}', '-X', 'PUT', *h, '--data-binary', '@' + path, it['upload_url']], capture_output=True, text=True).stdout
    out[f['filename']] = it['asset_id']; print(f['filename'], code, it['asset_id'])
json.dump(out, open('asset.json', 'w'), indent=1)
