"""Trascrive con faster-whisper e scrive parole.json + trascr.log: python3 parole.py file.wav out_dir"""
import sys, json
from faster_whisper import WhisperModel
import subprocess, numpy as np
raw = subprocess.run(['ffmpeg','-loglevel','error','-i',sys.argv[1],'-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout
audio = np.frombuffer(raw, np.float32)
m = WhisperModel('small', device='cpu', compute_type='int8')
segs, _ = m.transcribe(audio, language='it', word_timestamps=True)
w = [(x.word.strip(), round(x.start, 2), round(x.end, 2)) for s in segs for x in s.words]
json.dump(w, open(sys.argv[2] + '/parole.json', 'w'), ensure_ascii=False)
open(sys.argv[2] + '/trascr.log', 'w').write(' '.join(f'{a}@{b}' for a, b, c in w))
