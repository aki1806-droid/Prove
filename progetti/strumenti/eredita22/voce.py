"""Voce finita di un video: python3 voce.py progetto take
Dal grezzo ElevenLabs (audio/takeN.mp3) e dai tempi per parola (audio/takeN_parole.json):
le pause più lunghe di 0,9 s si accorciano a 0,9 s (come il silenceremove del brief, ma senza perdere le pause
prima delle frasi chiave), poi atempo 1,12 e loudnorm I=-16 TP=-1.5 → audio/voce.wav e audio/parole.json (tempi finali)."""
import json, subprocess, sys
P = '/home/user/Prove/progetti/' + sys.argv[1] + '/audio/'; T = sys.argv[2]; AT = 1.12; MAXP = 0.9
W = [w for w in json.load(open(f'{P}take{T}_parole.json')) if w['type'] == 'word' and not w['text'].startswith('[') and not w['text'].endswith(']')]
# segmenti da tenere: [inizio, fine] nel grezzo
seg = [[max(0, W[0]['start'] - 0.15), None]]; shift = [] ; tolto = 0
for a, b in zip(W, W[1:]):
    gap = b['start'] - a['end']
    if gap > MAXP:
        cut0 = a['end'] + MAXP / 2; cut1 = b['start'] - MAXP / 2
        seg[-1][1] = cut0; seg.append([cut1, None])
seg[-1][1] = W[-1]['end'] + 0.6
# tempi finali delle parole
out = []; acc = 0
for s0, s1 in seg:
    for w in W:
        if s0 <= w['start'] < s1:
            out.append({'w': w['text'], 's': round((acc + w['start'] - s0) / AT, 3), 'e': round((acc + min(w['end'], s1) - s0) / AT, 3)})
    acc += s1 - s0
flt = ''.join(f'[0:a]atrim={s0:.3f}:{s1:.3f},asetpts=PTS-STARTPTS[a{i}];' for i, (s0, s1) in enumerate(seg))
flt += ''.join(f'[a{i}]' for i in range(len(seg))) + f'concat=n={len(seg)}:v=0:a=1,atempo={AT},loudnorm=I=-16:TP=-1.5:LRA=11[o]'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{P}take{T}.mp3', '-filter_complex', flt, '-map', '[o]', '-ar', '48000', '-ac', '2', f'{P}voce.wav'], check=True)
json.dump(out, open(f'{P}parole.json', 'w'), ensure_ascii=False, indent=0)
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{P}voce.wav'], capture_output=True, text=True).stdout)
print(sys.argv[1], 'take', T, 'tagli', len(seg) - 1, 'durata', round(d, 2), 'ultima parola', out[-1])
