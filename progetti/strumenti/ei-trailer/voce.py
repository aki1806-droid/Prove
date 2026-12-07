"""Voce dei trailer EI 22/12: python3 voce.py <cartella_trailer> <presa.mp3> <presa_parole.json> <uscita_dir> ['{"Inizio capoverso": pausa}']
Nessuna accelerazione. Pause fra capoversi portate ad almeno 0,6 s, 1,2 s prima delle frasi dei bambini
(capoversi o frasi che cominciano con il minuscolo / dopo «ha detto:»). loudnorm I=-16 TP=-1.5.
Scrive voce.wav, parole.json (tempi nuovi) e capoversi.json (inizio/fine di ogni capoverso)."""
import sys, json, re, subprocess, difflib
D, MP3, PJ, OUT = sys.argv[1:5]
# facoltativo: json {inizio del capoverso: pausa minima prima di quel capoverso} per i silenzi chiesti dalle scene
EXTRA = json.loads(sys.argv[5]) if len(sys.argv) > 5 else {}
testo = open(D + '/voce.txt').read().strip()
caps = [c.strip() for c in re.split(r'\n\s*\n', testo)]
norm = lambda s: re.sub(r"[^a-zàèéìòù0-9 ]", ' ', s.lower().replace("'", ' ').replace('’', ' ')).split()
num = {'ventidue': '22', 'sedici': '16', 'trenta': '30'}
W = json.load(open(PJ))
hw, hidx = [], []
for i, w in enumerate(W):
    for t in norm(w[0]): hw.append(t); hidx.append(i)
rw, rcap = [], []
for k, c in enumerate(caps):
    for t in norm(c): rw.append(t); rcap.append(k)
# allineamento: per ogni capoverso la prima e l'ultima parola sentita
sm = difflib.SequenceMatcher(None, rw, hw, autojunk=False)
r2h = {}
for a, b, n in sm.get_matching_blocks():
    for j in range(n): r2h[a + j] = hidx[b + j]
def bordo(k, primo):
    idx = [i for i in range(len(rw)) if rcap[i] == k and i in r2h]
    return r2h[idx[0]] if primo else r2h[idx[-1]]
inizio = [W[bordo(k, True)][1] for k in range(len(caps))]
fine = [W[bordo(k, False)][2] for k in range(len(caps))]
# pause volute: 0,6 s fra capoversi, 1,2 s prima delle frasi dei bambini (capoverso minuscolo, o dopo «ha detto:»)
voluti = []  # (tempo indicativo nel grezzo, pausa minima)
for k in range(1, len(caps)):
    p = 1.2 if caps[k][0].islower() else 0.6
    for pre, v in EXTRA.items():
        if caps[k].startswith(pre): p = max(p, v)
    voluti.append(((fine[k - 1] + inizio[k]) / 2, p))
for k, c in enumerate(caps):
    m = re.search(r'ha detto: (\w+)', c)
    if m and m.end() < len(c):
        parola = norm(m.group(1))[0]
        ii = [i for i in range(len(rw)) if rcap[i] == k and rw[i] == parola and i in r2h]
        jj = [i for i in range(len(rw)) if rcap[i] == k and rw[i] == 'detto' and i in r2h]
        if ii and jj: voluti.append(((W[r2h[jj[-1]]][2] + W[r2h[ii[-1]]][1]) / 2, 1.2))
voluti.sort()
# silenzio vero attorno a ogni punto (energia a finestre di 10 ms sotto -42 dB): si taglia al suo centro
import numpy as np
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', MP3, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
x = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
e = np.sqrt(np.convolve(x * x, np.ones(160) / 160, 'same'))[::160]
# la soglia di -42 dB vale sul file finale: sul grezzo si sposta del guadagno che darà loudnorm
I = float(re.search(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-nostdin', '-i', MP3, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr.split('Summary')[-1]).group(1))
q = e < 10 ** ((-42 - (-16 - I)) / 20)
def silenzio(t):
    k = int(t * 100); corse = []; a = None
    for i in range(max(0, k - 70), min(len(q), k + 70) + 1):
        v = i < len(q) and q[i]
        if v and a is None: a = i
        if not v and a is not None: corse.append((a, i)); a = None
    if not corse: return 0.0, t
    a, b = max(corse, key=lambda r: (r[1] - r[0]) - 0.3 * min(abs(r[0] - k), abs(r[1] - k), 0 if r[0] <= k <= r[1] else 999))
    return (b - a) / 100, (a + b) / 200
tagli = []
for t, minimo in voluti:
    lung, centro = silenzio(t)
    tagli.append((centro, max(0, minimo - lung), lung))
tagli = [(t, a) for t, a, _ in tagli]
def monta(tagli):
    # montaggio dell'audio: pezzi del grezzo con silenzi inseriti
    SR = 44100
    filt, ins, prev, sposta = [], [], 0.0, []
    parti = []
    for t, add in tagli + [(None, 0)]:
        parti.append((prev, t, add)); prev = t
    cmd = ['ffmpeg', '-v', 'error', '-y', '-i', MP3]
    fc, lab = [], []
    for n, (a, b, add) in enumerate(parti):
        fc.append(f"[0:a]atrim=start={a}" + (f":end={b}" if b else '') + f",asetpts=PTS-STARTPTS,aresample={SR}[p{n}]"); lab.append(f'[p{n}]')
        if add > 0.005:
            fc.append(f"anullsrc=r={SR}:cl=mono,atrim=duration={add:.3f}[s{n}]"); lab.append(f'[s{n}]')
    fc.append(''.join(lab) + f"concat=n={len(lab)}:v=0:a=1,aformat=channel_layouts=mono,loudnorm=I=-16:TP=-1.5,aresample={SR}[o]")
    subprocess.run(cmd + ['-filter_complex', ';'.join(fc), '-map', '[o]', OUT + '/voce.wav'], check=True)
    return tagli

def pause_finali(tagli):
    """pausa vera (sotto -42 dB, file finale) attorno a ogni taglio, nella nuova scala dei tempi"""
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', OUT + '/voce.wav', '-af', 'silencedetect=n=-42dB:d=0.1', '-f', 'null', '-'], capture_output=True, text=True).stderr
    S = [(float(m.group(1)) - float(m.group(2)), float(m.group(1))) for m in re.finditer(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', r)]
    out = []
    for t, _ in tagli:
        tn = nuovo_t(t, tagli)
        best = max([b - a for a, b in S if a - 0.05 <= tn <= b + 0.05] or [0])
        out.append(best)
    return out

def nuovo_t(t, tagli):
    return t + sum(add for tt, add in tagli if t > tt) + sum(add / 2 for tt, add in tagli if abs(t - tt) < 1e-9)

minimi = {round(t, 3): m for t, m in voluti}
mins = [m for _, m in voluti]
for giro in range(4):
    monta(tagli)
    pf = pause_finali(tagli)
    manca = [max(0, m - p + 0.03) if p < m - 0.02 else 0 for m, p in zip(mins, pf)]
    print('giro', giro, [round(p, 2) for p in pf])
    if not any(manca): break
    tagli = [(t, add + d) for (t, add), d in zip(tagli, manca)]
def nuovo(t):
    return round(t + sum(add for tt, add in tagli if t > tt), 3)
json.dump([(w[0], nuovo(w[1]), nuovo(w[2])) for w in W], open(OUT + '/parole.json', 'w'), ensure_ascii=False)
json.dump([{'testo': c, 'inizio': nuovo(inizio[k]), 'fine': nuovo(fine[k])} for k, c in enumerate(caps)], open(OUT + '/capoversi.json', 'w'), ensure_ascii=False, indent=0)
print('tagli', [(round(t, 2), round(a, 2)) for t, a in tagli])
for k, c in enumerate(caps): print(k + 1, nuovo(inizio[k]), nuovo(fine[k]), c[:40])
