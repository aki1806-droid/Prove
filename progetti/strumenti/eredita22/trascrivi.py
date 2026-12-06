"""Trascrive le prove di voce con faster-whisper e le confronta col testo: python3 trascrivi.py progetto ..."""
import sys, json, re, subprocess, difflib, numpy as np
from faster_whisper import WhisperModel
M = WhisperModel('medium', device='cpu', compute_type='int8')
P = '/home/user/Prove/progetti/'
norm = lambda s: re.sub(r"[^a-zàèéìòù' ]", ' ', s.lower()).split()
for p in sys.argv[1:]:
    ref = norm(open(P + p + '/pacchetto/voce.txt').read())
    for t in (1, 2):
        pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{P}{p}/audio/take{t}.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
        a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
        seg, _ = M.transcribe(a, language='it', word_timestamps=True, beam_size=5)
        W = [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in seg for w in s.words]
        hyp = norm(' '.join(w[0] for w in W))
        r = difflib.SequenceMatcher(None, ref, hyp).ratio()
        json.dump(W, open(f'{P}{p}/audio/take{t}_whisper.json', 'w'), ensure_ascii=False)
        diff = [x for x in difflib.ndiff(ref, hyp) if x[0] in '+-']
        print(p, t, round(r, 3), diff[:12], flush=True)
