"""Pause minime ai capoversi di voce.txt (nessun atempo): python3 pause.py <voce.txt> <presa.mp3> <whisper.json> <uscita.wav>
0.6 s a ogni riga vuota, 1.2 s prima delle frasi dei bambini (FRASI), poi loudnorm I=-16 TP=-1.5.
Scrive anche <uscita>.parole.json con i tempi spostati."""
import sys, json, re, subprocess, numpy as np
voce, presa, wj, out = sys.argv[1:5]
FRASI = ['facciamo che', 'va bene. ma io']
norm = lambda s: re.sub(r"[^a-zàèéìòù0-9 ]", ' ', s.lower().replace("'", ' ')).split()
W = json.load(open(wj))
wn = [' '.join(norm(w[0])) for w in W]
# indice di parola (whisper) che apre ogni capoverso o frase dei bambini
testo = open(voce).read()
paras = [p.strip() for p in testo.split('\n\n') if p.strip()]
starts = []
for p in paras[1:]:
    starts.append((norm(p)[:3], 0.6))
low = testo.lower()
for f in FRASI:
    starts.append((norm(f)[:3], 1.2))
flat = ' '.join(wn).split()
# mappa parola-token -> indice W
tok2w = [];
for i, w in enumerate(wn):
    for _ in w.split(): tok2w.append(i)
punti = {}
for key, dur in starts:
    for j in range(len(flat) - len(key) + 1):
        if flat[j:j+len(key)] == key and tok2w[j] > 0:
            i = tok2w[j]; punti[i] = max(punti.get(i, 0), dur); break
    else:
        print('NON TROVATO', key)
SR = 48000
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', presa, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
a = np.frombuffer(pcm, np.float32).copy()
env = np.convolve(np.abs(a), np.ones(480) / 480, 'same')
pezzi, pos, shift, mappa = [], 0, 0.0, []
for i in sorted(punti):
    t0, t1 = W[i-1][2], W[i][1]
    # punto più silenzioso nel varco (allargato di 80 ms)
    s0, s1 = int((t0 - 0.08) * SR), int((t1 + 0.08) * SR)
    c = s0 + int(np.argmin(env[s0:s1])) if s1 > s0 else int(t0 * SR)
    gap = max(t1 - t0, 0)
    add = max(punti[i] - gap, 0)
    pezzi += [a[pos:c], np.zeros(int(add * SR), np.float32)]
    mappa.append((c / SR, add)); pos = c
pezzi.append(a[pos:])
y = np.concatenate(pezzi)
def sposta(t):
    return t + sum(d for c, d in mappa if c <= t)
json.dump([(w[0], round(sposta(w[1]), 3), round(sposta(w[2]), 3)) for w in W], open(out + '.parole.json', 'w'), ensure_ascii=False)
tmp = out + '.tmp.wav'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', tmp], input=y.tobytes(), check=True)
m = subprocess.run(['ffmpeg', '-hide_banner', '-nostdin', '-i', tmp, '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(m[m.rfind('{'):])
af = f"loudnorm=I=-16:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true"
subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-y', '-i', tmp, '-af', af, '-ar', '48000', out], check=True)
subprocess.run(['rm', '-f', tmp])
print('pause', len(mappa), 'aggiunti', round(sum(d for _, d in mappa), 2), 's; durata', round(len(y) / SR, 2))
