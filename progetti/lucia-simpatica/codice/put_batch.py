"""PUT delle illustrazioni di Lucia su Heygen 2: python3 put_batch.py batch_id. Scrive asset.json."""
import json, glob, subprocess, sys
B = sys.argv[1]; PK = '/home/user/Prove/progetti/lucia-simpatica/kit/Kit-video-Lucia-variante-simpatica/immagini/'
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
    nome = f['filename'].split('_', 1)[1]; path = PK + nome
    h = sum([['-H', f'{k}: {v}'] for k, v in it['upload_headers'].items()], [])
    code = subprocess.run(['curl', '-sS', '-o', '/dev/null', '-w', '%{http_code}', '-X', 'PUT', *h, '--data-binary', '@' + path, it['upload_url']], capture_output=True, text=True).stdout
    out[nome] = it['asset_id']; print(nome, code, it['asset_id'])
json.dump(out, open('/home/user/Prove/progetti/lucia-simpatica/asset.json', 'w'), indent=1)
