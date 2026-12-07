"""python3 scarica_clip.py CARTELLA uuid1 ... uuid6 : scarica le clip image_to_video in CARTELLA/lavoro/clip/1..6.mp4
e fa il foglio di controllo CARTELLA/lavoro/clip.jpg (tre fotogrammi per clip)"""
import subprocess, sys, os
from PIL import Image
B = 'https://resource2.heygen.ai/videos/b1e903e0215f46368095e611a09c0d09/b1e903e0215f46368095e611a09c0d09/'
d = sys.argv[1] + '/lavoro/clip/'; os.makedirs(d, exist_ok=True)
for i, u in enumerate(sys.argv[2:], 1): subprocess.run(['curl', '-s', '-o', f'{d}{i}.mp4', B + u + '.mp4'], check=True)
n = len(sys.argv) - 2; o = Image.new('RGB', (216 * n, 384 * 3)); tmp = d + '_f.png'
for i in range(1, n + 1):
    for j, t in enumerate([0.5, 4, 7.5]):
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', f'{d}{i}.mp4', '-frames:v', '1', '-vf', 'scale=216:384', tmp])
        o.paste(Image.open(tmp), (216 * (i - 1), 384 * j))
os.remove(tmp); o.save(sys.argv[1] + '/lavoro/clip.jpg'); print(sys.argv[1] + '/lavoro/clip.jpg')
