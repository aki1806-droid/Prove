import subprocess,json,numpy as np
from faster_whisper import WhisperModel
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','voce/achille.mp3','-ac','1','-ar','16000','-f','f32le','-'],capture_output=True).stdout,np.float32)
s,_=WhisperModel('small',compute_type='int8').transcribe(a,language='it',word_timestamps=True)
W=[(w.word.strip(),round(w.start,2),round(w.end,2)) for x in s for w in x.words]
json.dump(W,open('parole.json','w'),ensure_ascii=False); print(' '.join(f'{w}[{b}]' for w,b,e in W),W[-1])
