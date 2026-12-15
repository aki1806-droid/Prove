"""Scarica le voci ElevenLabs da file di stato e le abbina ai segmenti (per inizio del testo)."""
import json, os, re, subprocess, sys
prog = os.path.dirname(os.path.abspath(__file__))
seg = json.load(open(os.path.join(prog, 'voce_segmenti.json')))
norm = lambda s: re.sub(r'\W+', '', s.lower())[:120]
out = os.path.join(prog, 'audio'); os.makedirs(out, exist_ok=True)
for f in sys.argv[1:]:
    d = json.load(open(f))
    for m in d.get('media', []):
        if m['kind'] != 'audio': continue
        p = norm(m['prompt'])
        k = [s['id'] for s in seg if norm(s['testo'])[:60] == p[:60]]
        if len(k) != 1:
            k = [s['id'] for s in seg if norm(s['testo'])[20:60] == p[20:60]]
        assert len(k) == 1, m['prompt'][:80]
        i = k[0]
        subprocess.run(['curl', '-sSf', '-o', f'{out}/v{i:02d}.mp3', m['master_url']], check=True)
        json.dump({'durata': m['duration_secs'], 'parole': m['words'], 'generation_id': m['generation_id']},
                  open(f'{out}/v{i:02d}.json', 'w'), ensure_ascii=False)
        print(i, round(m['duration_secs'], 1))
