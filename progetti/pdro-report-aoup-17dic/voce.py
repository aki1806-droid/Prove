"""Voce «Achille-1» (Higgsfield, elevenlabs_v4): toglie i silenzi in testa e in coda, atempo 1,08, wav 48 kHz.
    python3 voce.py  ->  voce/s0..s8.wav (video 16:9) e voce/q1..q8.wav (reel)"""
import os, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
ATEMPO = 1.08
SR = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03'
for src, dst in [(f'r{i}', f's{i}') for i in range(9)] + [(f'q{i}r', f'q{i}') for i in range(1, 9)]:
    if not os.path.exists(P('voce', src + '.mp3')): continue
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voce', src + '.mp3'), '-af',
                    f'{SR},areverse,{SR},areverse,atempo={ATEMPO},afade=t=in:d=0.02',
                    '-ar', '48000', '-ac', '1', P('voce', dst + '.wav')], check=True)
    print(dst, subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0',
                                        P('voce', dst + '.wav')]).decode().strip())
