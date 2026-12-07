"""sala_tutti_muto.mp4: i 14 film di sala in ordine (versioni _muto), separati da 5 s di nero, per le prove.
python3 sala_tutti.py"""
import glob, subprocess, os

OUT = '/home/user/Prove/progetti/ei-22dic-trailer-e-sala/output/sala/'
film = [glob.glob(f'{OUT}sala_{n:02d}_*_muto.mp4') for n in range(1, 15)]
assert all(len(f) == 1 for f in film), film
film = [f[0] for f in film]

args, fc, parti = [], [], []
for i, f in enumerate(film):
    args += ['-i', f]
    fc.append(f'[{i}:v]fps=25,scale=1920:1080,setsar=1,format=yuv420p[v{i}]')
    parti.append(f'[v{i}]')
    if i < len(film) - 1:
        fc.append(f'color=black:s=1920x1080:r=25:d=5,format=yuv420p,setsar=1[n{i}]')
        parti.append(f'[n{i}]')
fc.append(''.join(parti) + f'concat=n={len(parti)}:v=1:a=0[v]')
dst = OUT + 'sala_tutti_muto.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', ';'.join(fc), '-map', '[v]',
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-an',
                '-movflags', '+faststart', dst], check=True)
d = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dst],
                   capture_output=True, text=True).stdout.strip()
print(dst, d, 's', round(os.path.getsize(dst) / 2**20), 'MB')
