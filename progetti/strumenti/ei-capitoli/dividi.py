"""Divide la voce di un capitolo nelle 5 scene: python3 dividi.py NN [NN ...]
Trascrive lavoro/voce/NN.mp3 con faster-whisper, trova la prima parola di ogni scena (voce_testi/0K_narratore.txt)
e taglia a metà del silenzio che la precede. Scrive lavoro/voce/NN_s1..5.wav (grezzo, 48 kHz) e NN_whisper.json,
e stampa somiglianza testo/trascrizione per scena."""
import sys, os, json, re, glob, subprocess, difflib, numpy as np
from faster_whisper import WhisperModel
M = lambda: WhisperModel('medium', device='cpu', compute_type='int8')
V = '/home/user/Prove/progetti/ei-capitoli/lavoro/voce/'; PK = '/home/user/Prove/progetti/ei-capitoli/pacchetti/'
norm = lambda s: re.sub(r"[^a-zàèéìòù ]", ' ', re.sub(r'\[[^\]]*\]', ' ', s.lower())).split()
for n in sys.argv[1:]:
    pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', f'{V}{n}.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
    if os.path.exists(f'{V}{n}_whisper.json'): W = json.load(open(f'{V}{n}_whisper.json'))
    else:
        seg, _ = M().transcribe(a, language='it', word_timestamps=True, beam_size=5)
        W = [(w.word.strip(), w.start, w.end) for s in seg for w in s.words]
        json.dump(W, open(f'{V}{n}_whisper.json', 'w'), ensure_ascii=False)
    hyp = [norm(w[0]) for w in W]; flat = []; idx = []
    for i, h in enumerate(hyp):
        for t in h: flat.append(t); idx.append(i)
    refs = [norm(open(f).read()) for f in sorted(glob.glob(f'{PK}EI_{n}_*/voce_testi/*.txt'))]
    allref = sum(refs, []); sm = difflib.SequenceMatcher(None, allref, flat, autojunk=False)
    amap = {}
    for blk in sm.get_matching_blocks():
        for k in range(blk.size): amap[blk.a + k] = blk.b + k
    cuts = []; pos = 0
    for r in refs[1:]:
        pos += len(refs[len(cuts)]); k = next(k for k in range(pos, pos + 8) if k in amap); j = max(0, amap[k] - (k - pos))
        wi = idx[j]; cuts.append((W[wi - 1][2] + W[wi][1]) / 2)
    edges = [0] + cuts + [len(a) / 16000]
    for k in range(5):
        s0, s1 = edges[k], edges[k + 1]
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{V}{n}.mp3', '-ss', f'{s0:.3f}', '-to', f'{s1:.3f}', '-ar', '48000', '-ac', '1', f'{V}{n}_s{k+1}.wav'], check=True)
        hw = [t for i, w in enumerate(W) if s0 <= w[1] < s1 for t in norm(w[0])]
        print(n, k + 1, f'{s0:6.2f}-{s1:6.2f}', round(difflib.SequenceMatcher(None, refs[k], hw).ratio(), 3),
              [x for x in difflib.ndiff(refs[k], hw) if x[0] in '+-'][:8], flush=True)
