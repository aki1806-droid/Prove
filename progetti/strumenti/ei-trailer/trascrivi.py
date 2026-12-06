"""Trascrive le prese della voce con faster-whisper e le confronta con voce.txt.
python3 trascrivi.py voce.txt presa1.mp3 [presa2.mp3 ...]  → presaN_parole.json accanto all'mp3"""
import sys, json, re, subprocess, difflib, numpy as np
from faster_whisper import WhisperModel
M = WhisperModel('medium', device='cpu', compute_type='int8')
norm = lambda s: re.sub(r"[^a-zàèéìòù' ]", ' ', s.lower().replace("'", "' ")).split()
ref = norm(open(sys.argv[1]).read())
for f in sys.argv[2:]:
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f, '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    seg, _ = M.transcribe(a, language='it', word_timestamps=True, beam_size=5)
    W = [(w.word.strip(), round(w.start, 2), round(w.end, 2)) for s in seg for w in s.words]
    json.dump(W, open(f.rsplit('.', 1)[0] + '_parole.json', 'w'), ensure_ascii=False)
    hyp = norm(' '.join(w[0] for w in W))
    diff = [x for x in difflib.ndiff(ref, hyp) if x[0] in '+-']
    print(f, round(difflib.SequenceMatcher(None, ref, hyp).ratio(), 3), diff[:20], flush=True)
