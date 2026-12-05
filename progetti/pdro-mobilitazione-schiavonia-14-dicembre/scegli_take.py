"""Sceglie la take migliore di ogni scena (somiglianza della trascrizione locale col testo pulito) e salva i tempi parola.
audio/scena_NN.wav (48 kHz mono, silenzi ai bordi tolti; Luca Ward) e audio/parole.json"""
import difflib, json, re, subprocess, unicodedata
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel('medium', device='cpu', compute_type='int8')
norm = lambda s: re.sub('[^a-z0-9 ]', '', unicodedata.normalize('NFD', s.lower()).encode('ascii', 'ignore').decode())
out = {}
FORZA = {'09': 1}   # voce Luca Ward, 5/12: la take 2 della 09 dice «Appuntamento il lunedì»
for n in [f'{i:02d}' for i in range(0, 11)]:
    testo = open(f'sottotitoli_senza_tag/{n}.txt').read().strip()
    best = None
    for t in (1, 2):
        w = f'audio/take/{n}_{t}.wav'
        af = 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'audio/take/{n}_{t}.mp3', '-af', af, '-ar', '48000', '-ac', '1', w], check=True)
        pcm = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', w, '-f', 'f32le', '-ac', '1', '-ar', '16000', '-'], capture_output=True).stdout, np.float32)
        seg, _ = m.transcribe(pcm, language='it', word_timestamps=True, condition_on_previous_text=False)
        W = [(x.word.strip(), round(x.start, 3), round(x.end, 3)) for s in seg for x in s.words]
        r = difflib.SequenceMatcher(None, norm(testo).split(), norm(' '.join(x[0] for x in W)).split()).ratio()
        print(n, t, round(r, 3), ' '.join(x[0] for x in W))
        if best is None or r > best[0] or FORZA.get(n) == t: best = (r, t, W)
        if FORZA.get(n) == t: break
    subprocess.run(['cp', f'audio/take/{n}_{best[1]}.wav', f'audio/scena_{n}.wav'])
    out[n] = {'take': best[1], 'ratio': round(best[0], 3), 'parole': best[2]}
json.dump(out, open('audio/parole.json', 'w'), ensure_ascii=False, indent=0)
