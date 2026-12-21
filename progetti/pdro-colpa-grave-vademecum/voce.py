"""Voce «Luca» (Higgsfield, elevenlabs_v4): voce/rNN.mp3 -> voce/vNN.wav (silenzi ai bordi tolti, atempo 1,05, 48 kHz)."""
import os, json, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
SR = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03'; tot = 0
for i in range(11):
    r, v = P('voce', f'r{i:02d}.mp3'), P('voce', f'v{i:02d}.wav')
    subprocess.run(['ffmpeg','-v','error','-y','-i',r,'-af',f'{SR},areverse,{SR},areverse,atempo=1.05,afade=t=in:d=0.02','-ar','48000','-ac','1',v],check=True)
    d = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',v])); tot += d
    s = subprocess.run(['ffmpeg','-i',v,'-af','silencedetect=n=-38dB:d=0.28','-f','null','-'],capture_output=True,text=True).stderr
    import re
    print(i, round(d,2), [f'{float(a):.2f}-{float(b):.2f}' for a,b in zip(re.findall(r'silence_start: ([\d.]+)',s), re.findall(r'silence_end: ([\d.]+)',s))])
print('totale', round(tot,1))
