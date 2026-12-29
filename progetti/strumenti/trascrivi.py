"""python3 trascrivi.py audio out.json: testo a video e tempi delle parole in out.json (faster-whisper small, in locale, gratis)."""
import sys,json,subprocess,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3)
a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',sys.argv[1],'-ar','16000','-ac','1','-f','f32le','-']),np.float32)
s,_=m.transcribe(a,language='it',beam_size=2,word_timestamps=True); W=[]
for x in s:
    print(round(x.start,2),round(x.end,2),x.text,flush=True); W+=[(round(w.start,2),round(w.end,2),w.word.strip()) for w in x.words]
json.dump(W,open(sys.argv[2],'w'),ensure_ascii=False)
