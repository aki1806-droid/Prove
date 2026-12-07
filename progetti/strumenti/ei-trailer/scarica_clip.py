"""Attende e scarica le clip HeyGen (text_to_video) elencate nei json: python3 scarica_clip.py <dir> t2.json t3.json ...
Ogni clip finisce in <dir>/<nome>.mp4. Ripete finché tutte sono completate o fallite."""
import sys, os, json, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from heygen_api import chiama, scarica_url
D = sys.argv[1]
todo = {}
for f in sys.argv[2:]: todo.update(json.load(open(os.path.join(D, f))))
todo = {k: v for k, v in todo.items() if not os.path.exists(os.path.join(D, k + '.mp4'))}
while todo:
    for k, v in list(todo.items()):
        try: d = chiama('GET', f'/v3/models/videos/{v}')
        except Exception as e: print(k, 'errore', e, flush=True); continue
        if d['status'] == 'completed':
            scarica_url(d['video_url'], os.path.join(D, k + '.mp4')); print('scaricata', k, d.get('duration'), flush=True); del todo[k]
        elif d['status'] in ('failed', 'cancelled'):
            print('FALLITA', k, v, d.get('failure_message'), flush=True); del todo[k]
    if todo: time.sleep(30)
print('FINE', flush=True)
