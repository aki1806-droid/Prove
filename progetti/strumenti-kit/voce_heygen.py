"""Scarica una voce HeyGen con timestamp e ne ricava i blocchi (paragrafi): python3 voce_heygen.py risultato.json progetto"""
import json, sys, subprocess
r = json.loads(json.load(open(sys.argv[1]))[0]['text'].split('}After')[0] + '}') if False else None
t = json.load(open(sys.argv[1]))[0]['text']
d = json.JSONDecoder().raw_decode(t)[0]
p = sys.argv[2]
subprocess.run(['curl', '-sS', '-o', f'{p}/lavoro/voce_heygen.wav', d['audio_url']], check=True)
ch = d['original_characters']; s = ''.join(c['text'] for c in ch)
blocchi, i = [], 0
for par in s.split('\n\n'):
    j = i + len(par); cs = [c for c in ch[i:j] if c['text'].strip()]
    blocchi.append({'testo': par.strip(), 'da': round(cs[0]['start_time'], 3), 'a': round(cs[-1]['end_time'], 3)})
    i = j + 2
json.dump({'durata': d['duration'], 'blocchi': blocchi, 'caratteri': ch}, open(f'{p}/lavoro/voce_heygen.json', 'w'), ensure_ascii=False)
for b in blocchi: print(f"{b['da']:6.2f} {b['a']:6.2f}  {b['testo'][:60]}")
print('durata', d['duration'])
