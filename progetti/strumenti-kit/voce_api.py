"""Voce HeyGen fatta con la chiave API (heygen_api.py voce ...): converte <uscita>.json (word_timestamps) e voce_testo.txt
nello stesso formato della create_speech del connettore, letto da motore_kit.py.

    python3 voce_api.py progetto            legge lavoro/voce_api.json e lavoro/voce_testo.txt
                                            scrive lavoro/voce_heygen.wav e lavoro/voce_heygen.json
I paragrafi del testo (separati da una riga vuota) diventano i blocchi; i caratteri prendono il tempo della loro parola.
"""
import json, subprocess, sys

p = sys.argv[1]; lav = f'{p}/lavoro'
d = json.load(open(f'{lav}/voce_api.json'))
parole = [w for w in d['word_timestamps'] if w['word'] not in ('<start>', '<end>')]
paragrafi = [x.split() for x in open(f'{lav}/voce_testo.txt').read().strip().split('\n\n')]
subprocess.run(['curl', '-sS', '-o', f'{lav}/voce_api.mp3', d['audio_url']], check=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{lav}/voce_api.mp3', '-ar', '44100', f'{lav}/voce_heygen.wav'], check=True)

car, blocchi, k = [], [], 0
for i, toks in enumerate(paragrafi):
    if i: car += [{'text': '\n', 'start_time': car[-1]['end_time'], 'end_time': car[-1]['end_time']}] * 2
    vere = []
    for j, t in enumerate(toks):
        w = parole[k]; k += 1
        if w['word'].strip() != t.strip():
            sys.exit(f'disallineato: testo «{t}» contro voce «{w["word"]}» (paragrafo {i})')
        if j: car.append({'text': ' ', 'start_time': car[-1]['end_time'], 'end_time': w['start']})
        n = len(t); du = (w['end'] - w['start']) / max(1, n)
        car += [{'text': c, 'start_time': round(w['start'] + q * du, 3), 'end_time': round(w['start'] + (q + 1) * du, 3)}
                for q, c in enumerate(t)]
        if t != '[pause]': vere.append(w)
    blocchi.append({'testo': ' '.join(toks), 'da': round(vere[0]['start'], 3), 'a': round(vere[-1]['end'], 3)})
if k != len(parole): sys.exit(f'parole avanzate: {len(parole) - k}')
json.dump({'durata': d['duration'], 'blocchi': blocchi, 'caratteri': car}, open(f'{lav}/voce_heygen.json', 'w'), ensure_ascii=False)
for b in blocchi: print(f"{b['da']:6.2f} {b['a']:6.2f}  {b['testo'][:60]}")
print('durata', d['duration'])
