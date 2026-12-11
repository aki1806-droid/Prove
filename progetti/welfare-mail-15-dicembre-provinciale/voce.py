"""Voce Luca (HeyGen passante, eleven_v4): taglia ogni grezzo tra la prima e l'ultima parola, atempo 1,06, wav 48 kHz.
    python3 voce.py  ->  voce/s1..s9.wav e lavoro/parole.json (istanti delle parole nel wav)"""
import json, os, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
ATEMPO = 1.06
os.makedirs(P('lavoro'), exist_ok=True); parole = {}
for i in range(1, 10):
    d = json.load(open(P('voce', f's{i}.json')))
    w = [x for x in d['word_timestamps'] if not x['word'].startswith(('<', '['))]
    a, b = max(0, w[0]['start'] - 0.05), w[-1]['end'] + 0.2
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voce', f's{i}-grezzo.mp3'), '-af',
                    f'atrim={a}:{b},asetpts=N/SR/TB,atempo={ATEMPO},afade=t=out:st={(b - a) / ATEMPO - 0.08}:d=0.08',
                    '-ar', '48000', '-ac', '1', P('voce', f's{i}.wav')], check=True)
    parole[i] = [(x['word'], (x['start'] - a) / ATEMPO) for x in w]
json.dump(parole, open(P('lavoro', 'parole.json'), 'w'), ensure_ascii=False)
print({k: round(v[-1][1], 1) for k, v in parole.items()})
