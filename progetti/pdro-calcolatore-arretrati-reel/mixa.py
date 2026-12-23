"""Voce Luca con i due silenzi attorno a «E tu?», musica (catalogo HeyGen 0f3594b1) almeno 18 dB sotto la voce, -14 LUFS."""
import os, subprocess, re
from monta import P, TAGLI, DUR
f = []; pt = [0] + [a for a, _ in TAGLI] + [None]
for i in range(len(pt) - 1):
    fine = f':end={pt[i+1]}' if pt[i + 1] else ''; pad = f',apad=pad_dur={TAGLI[i][1]}' if i < len(TAGLI) else ''
    f.append(f'[0:a]aresample=48000,aformat=channel_layouts=stereo,atrim=start={pt[i]}{fine},asetpts=PTS-STARTPTS,afade=t=in:d=0.01{pad}[v{i}]')
f.append(''.join(f'[v{i}]' for i in range(len(pt) - 1)) + f'concat=n={len(pt)-1}:v=0:a=1,loudnorm=I=-14.5:TP=-1.5:LRA=11,aresample=48000,apad,atrim=0:{DUR}[vo]')
f.append(f'[1:a]aresample=48000,atrim=0:{DUR},loudnorm=I=-36:TP=-9:LRA=7,aresample=48000,afade=t=in:d=0.8,afade=t=out:st={DUR-2.5}:d=2.5[m]')
def r(mp, out, extra=()): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('voce', 'luca.mp3'), '-i', P('musica', 'm2.wav'), *extra, '-filter_complex', ';'.join(f + mp[0]), *mp[1], out], check=True)
r((['[m]anullsink'], ['-map', '[vo]']), P('lavoro', 'solo_voce.wav')); r((['[vo]anullsink'], ['-map', '[m]']), P('lavoro', 'solo_musica.wav'))
lu = lambda x: float(re.findall(r'I:\s+(-?[\d.]+) LUFS', subprocess.run(['ffmpeg', '-i', P('lavoro', x), '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr)[-1])
print('voce', lu('solo_voce.wav'), 'musica', lu('solo_musica.wav'))
if os.path.exists(P('lavoro', 'muto.mp4')):
    o = P('output', 'Calcolatore_arretrati_reel_9x16.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('lavoro', 'muto.mp4'), '-i', P('lavoro', 'solo_voce.wav'), '-i', P('lavoro', 'solo_musica.wav'), '-filter_complex', '[1:a][2:a]amix=inputs=2:normalize=0,alimiter=limit=0.8:level=disabled[o]', '-map', '0:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', str(DUR), o], check=True); print(o)
