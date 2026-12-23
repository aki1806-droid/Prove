"""Voce Luca, musica (anno insieme, m3) almeno 18 dB sotto, un colpo sul 22 del calendario."""
import re, subprocess
from monta import P, DUR
MUS = P('..', 'pdro-anno-insieme-2026', 'musica', 'm3.wav'); TIM = P('..', 'strumenti', 'oggetti', 'suoni', 'timbro.mp3')
f = [f'[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=48000,apad,atrim=0:{DUR}[v]',
     f'[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{DUR},loudnorm=I=-35:TP=-9:LRA=7,aresample=48000,afade=t=in:d=0.8,afade=t=out:st={DUR - 2.5}:d=2.5[m]',
     '[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.35,asplit[a][b];[a]adelay=46900:all=1[x];[b]adelay=90000:all=1[y]']
ing = ['-i', P('voce', 'luca.mp3'), '-i', MUS, '-i', TIM]
o = P('output', 'Part_time_2027_ULSS6_9x16.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ing, '-i', P('lavoro', 'muto.mp4'), '-filter_complex', ';'.join(f) + ';[v][m][x][y]amix=inputs=4:normalize=0:duration=first,alimiter=limit=0.8:level=disabled[o]', '-map', '3:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(DUR), o], check=True)
r = subprocess.run(['ffmpeg', '-i', o, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
print(o, re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1], re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1])
