"""Trascrive in locale (gratis) voce/vNN.wav per confrontarla col copione."""
import subprocess, numpy as np
from faster_whisper import WhisperModel
m=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=3)
for i in range(11):
    a=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',f'voce/v{i:02d}.wav','-ar','16000','-f','f32le','-']),np.float32)
    s,_=m.transcribe(a,language='it',beam_size=2); print(i,' '.join(x.text.strip() for x in s),flush=True)
