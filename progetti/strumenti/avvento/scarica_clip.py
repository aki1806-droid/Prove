"""Scarica clip (image_to_video) e avatar delle puntate, leggendo gli indirizzi dalle risposte di get_model_video nella
trascrizione della sessione e gli id da audio/sessioni.txt (righe «clip Sxx id» e «avatar_video id»).
    python3 scarica_clip.py NN [NN ...]"""
import glob, json, os, subprocess, sys
Q = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(os.path.dirname(Q))
SERIE = os.environ.get('SERIE', 'pdro-avvento')   # SERIE=pdro-feste per le storie delle Feste
url = {}
for p in glob.glob('/root/.claude/projects/-home-user/*.jsonl'):
    for l in open(p, errors='ignore'):
        if 'heygen-video-1' not in l: continue
        try: d = json.loads(l)
        except Exception: continue
        c = d.get('message', {}).get('content', []) if isinstance(d.get('message'), dict) else []
        for x in c if isinstance(c, list) else []:
            if isinstance(x, dict) and x.get('type') == 'tool_result':
                t = x['content'] if isinstance(x['content'], str) else ''.join(y.get('text', '') for y in x['content'] if isinstance(y, dict))
                try: j = json.loads(t)
                except Exception: continue
                if isinstance(j, dict) and j.get('video_url'): url[j['video_id']] = j['video_url']
for n in sys.argv[1:]:
    d = glob.glob(f'{P}/{SERIE}-{n}-*')[0]; os.makedirs(f'{d}/clip_ai', exist_ok=True); os.makedirs(f'{d}/avatar', exist_ok=True)
    for l in open(f'{d}/audio/sessioni.txt'):
        p = l.split()
        if p[0] == 'clip':
            if p[2] not in url: print(n, 'manca clip', p[1]); continue
            subprocess.run(['curl', '-s', '-o', f'{d}/clip_ai/{p[1]}.mp4', url[p[2]]], check=True)
        if p[0] == 'avatar_video':
            r = subprocess.run(['curl', '-s', '-o', f'{d}/avatar/avatar.webm', '-w', '%{http_code}',
                                f'https://resource2.heygen.ai/aws_pacific/avatar_tmp/b63428a9d8e94bf9a5d5ea6535eb7e3c/{p[1]}.webm'], capture_output=True, text=True)
            print(n, 'avatar', r.stdout)
    print(n, 'clip', len(glob.glob(f'{d}/clip_ai/*.mp4')))
