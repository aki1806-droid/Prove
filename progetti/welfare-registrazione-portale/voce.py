"""Voce Luca (Higgsfield, elevenlabs_v4): toglie i silenzi in testa e in coda, atempo 1,08, wav 48 kHz.
    python3 voce.py  ->  voce/s1..s10.wav"""
import os, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
ATEMPO = 1.08
SR = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03'
for i in range(1, 11):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voce', f's{i}-grezzo.mp3'), '-af',
                    f'{SR},areverse,{SR},areverse,atempo={ATEMPO},afade=t=in:d=0.02',
                    '-ar', '48000', '-ac', '1', P('voce', f's{i}.wav')], check=True)
    print(i, subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                      P('voce', f's{i}.wav')]).decode().strip())
