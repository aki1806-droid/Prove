"""Livello di neve per la serie «La lanterna di Jack»: 12 s in loop perfetto, 1080x1920, con alfa (mov qtrle).
    python3 neve.py <uscita.mov>"""
import subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
W, H, FPS, T = 1080, 1920, 30, 12
N = FPS * T
rng = np.random.default_rng(7)
K = 150
x0 = rng.uniform(0, W, K); y0 = rng.uniform(0, H, K)
r = rng.choice([1.6, 2.2, 3.0, 4.2, 5.6], K, p=[.3, .3, .2, .13, .07])
giri = np.maximum(1, np.round(r / 2.2)).astype(int)          # quante volte cade dall'alto in basso nei 12 s: le grandi più veloci
amp = rng.uniform(6, 26, K); fase = rng.uniform(0, 2 * np.pi, K); osc = rng.integers(1, 4, K)
alfa = np.clip(90 + r * 28, 0, 230)
p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                      '-c:v', 'qtrle', '-pix_fmt', 'argb', sys.argv[1]], stdin=subprocess.PIPE)
for f in range(N):
    u = f / N
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    y = (y0 + u * giri * (H + 40)) % (H + 40) - 20
    x = x0 + amp * np.sin(2 * np.pi * osc * u + fase)
    for i in range(K):
        dr.ellipse((x[i] - r[i], y[i] - r[i], x[i] + r[i], y[i] + r[i]), fill=(255, 255, 255, int(alfa[i])))
    im = im.filter(ImageFilter.GaussianBlur(1.1))
    p.stdin.write(im.tobytes())
p.stdin.close(); p.wait()
