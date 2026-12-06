"""Tempi delle parole della voce narrante, senza crediti: faster-whisper (modello small, locale) sulla traccia già
accelerata, poi allineamento parola per parola con il testo del copione (difflib), così le ancore sono le parole
esatte del copione anche dove il riconoscimento sbaglia.
    python3 allinea.py <progetto> <n>      -> audio/narratore.wav, audio/achille.wav, audio/parole.json (con ep.off)"""
import difflib, json, os, re, subprocess, sys, unicodedata
D = os.path.abspath(sys.argv[1]); N = sys.argv[2]; OFF = 0.8; ATEMPO = 1.12
QUI = os.path.dirname(os.path.abspath(__file__))
C = {e['n']: e for e in json.load(open(f'{QUI}/../../pdro-leggende-di-corsia/copioni.json'))}[N]


def norm(s):
    return re.sub('[^a-z0-9]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())


a = f'{D}/audio'
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{a}/narratore_grezzo.mp3', '-af', f'atempo={ATEMPO}', '-ar', '48000', '-ac', '1', f'{a}/narratore.wav'], check=True)
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{a}/achille_grezzo.mp3', '-af', f'silenceremove=start_periods=1:start_threshold=-50dB,atempo={ATEMPO}',
                '-ar', '48000', '-ac', '1', f'{a}/achille.wav'], check=True)
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{a}/achille.wav', '-c:a', 'libmp3lame', '-b:a', '192k', f'{a}/achille_avatar.mp3'], check=True)
from faster_whisper import WhisperModel  # noqa: E402
m = WhisperModel('small', device='cpu', compute_type='int8')
import numpy as np  # noqa: E402
pcm = np.frombuffer(subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', f'{a}/narratore.wav', '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True, check=True).stdout, np.float32)
seg, _ = m.transcribe(pcm, language='it', word_timestamps=True, condition_on_previous_text=False)
W = [(w.word.strip(), w.start, w.end) for s in seg for w in s.words]
copione = ' '.join(C['scene']).split()
cw = [norm(x) for x in copione]; ww = [norm(x[0]) for x in W]
T = [None] * len(copione)
for b in difflib.SequenceMatcher(None, cw, ww, autojunk=False).get_matching_blocks():
    for k in range(b.size):
        T[b.a + k] = W[b.b + k][1:]
# parole non riconosciute: distribuite per lunghezza tra le vicine riconosciute (in coda fino alla fine della voce)
fine = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{a}/narratore.wav'], capture_output=True, text=True).stdout)
sd = subprocess.run(['ffmpeg', '-nostdin', '-i', f'{a}/narratore.wav', '-af', 'silencedetect=n=-40dB:d=0.3', '-f', 'null', '-'], capture_output=True, text=True).stderr
st = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', sd)]
if st and st[-1] > fine - 2: fine = st[-1]
i = 0
while i < len(T):
    if T[i] is not None:
        i += 1; continue
    j = i
    while j < len(T) and T[j] is None:
        j += 1
    t0 = T[i - 1][1] if i else 0.0
    t1 = T[j][0] if j < len(T) else fine
    L = [len(copione[k]) + 1 for k in range(i, j)]; tot = sum(L); acc = 0
    for k in range(i, j):
        a0 = t0 + (t1 - t0) * acc / tot; acc += L[k - i]; T[k] = (a0, t0 + (t1 - t0) * acc / tot)
    i = j
P = [{'w': w.strip('.,:;!?«»"'), 'a': round(t[0] + OFF, 3), 'b': round(t[1] + OFF, 3)} for w, t in zip(copione, T)]
json.dump(P, open(f'{a}/parole.json', 'w'), ensure_ascii=False)
ok = sum(1 for b in difflib.SequenceMatcher(None, cw, ww, autojunk=False).get_matching_blocks() for _ in range(b.size))
print(os.path.basename(D), f'{ok}/{len(copione)} parole allineate', P[-1]['b'])
