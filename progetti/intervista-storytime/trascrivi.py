"""Trascrizione locale (faster-whisper) dell'intervista, con i tempi parola per parola -> lavoro/trascrizione.json"""
import json, subprocess, sys
import numpy as np
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1] if len(sys.argv) > 1 else 'small', device='cpu', compute_type='int8')
pcm = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'audio/intervista.mp3', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True, check=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768
segs, info = m.transcribe(audio, language='it', word_timestamps=True, vad_filter=True)
out = []
for s in segs:
    out.append({'start': s.start, 'end': s.end, 'text': s.text.strip(),
                'words': [{'w': w.word, 's': w.start, 'e': w.end} for w in s.words]})
    print(f'{s.start:7.1f} {s.text.strip()}', flush=True)
json.dump(out, open('lavoro/trascrizione.json', 'w'), ensure_ascii=False)
