"""python3 verifica.py CARTELLA : durata, loudness e foglio di controllo (9 fotogrammi) del video in CARTELLA/output/"""
import glob, re, subprocess, sys
from PIL import Image
O = glob.glob(sys.argv[1] + '/output/*.mp4')[0]
d = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', O], capture_output=True, text=True).stdout)
s = subprocess.run(['ffmpeg', '-i', O, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
i = re.findall(r'I:\s+(-?[\d.]+) LUFS', s)[-1]; p = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', s)[-1]
print(f'{O}\n{d:.1f} s, {i} LUFS, picco {p} dBFS')
ts = [d * k / 9 + 1.5 for k in range(9)]; o = Image.new('RGB', (240 * 9, 427)); tmp = sys.argv[1] + '/lavoro/_f.png'
for k, t in enumerate(ts):
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', O, '-frames:v', '1', '-vf', 'scale=240:427', tmp])
    o.paste(Image.open(tmp), (240 * k, 0))
o.save(sys.argv[1] + '/lavoro/controllo.jpg'); print(sys.argv[1] + '/lavoro/controllo.jpg')
