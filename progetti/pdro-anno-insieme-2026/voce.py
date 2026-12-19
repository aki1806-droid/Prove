"""Voce «Luca» (Higgsfield, elevenlabs_v4), un paragrafo per traccia.
    python3 voce.py  ->  scarica voce/rNN.mp3, toglie i silenzi, atempo 1,05, voce/vNN.wav 48 kHz"""
import os, json, subprocess, urllib.request
QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
BASE = 'https://d8j0ntlcm91z4.cloudfront.net/user_3BK3b7ywrSzzUcjd5Qlokkg0IK5/'
ATEMPO = 1.05
SR = 'silenceremove=start_periods=1:start_threshold=-45dB:start_silence=0.03'
g = json.load(open(P('generazioni.json')))['voce']
nomi = {l.split('_', 3)[3][:-4]: l for l in open(P('voce_file.txt')).read().split()} if os.path.exists(P('voce_file.txt')) else {}
tot = 0
for i in sorted(g, key=int):
    r = P('voce', f'r{int(i):02d}.mp3'); v = P('voce', f'v{int(i):02d}.wav')
    if not os.path.exists(r):
        urllib.request.urlretrieve(BASE + nomi[g[i]], r)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', r, '-af',
                    f'{SR},areverse,{SR},areverse,atempo={ATEMPO},afade=t=in:d=0.02',
                    '-ar', '48000', '-ac', '1', v], check=True)
    d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v]))
    tot += d; print(i, round(d, 2))
print('totale', round(tot, 1))
