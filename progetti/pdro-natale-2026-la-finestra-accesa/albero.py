"""python3 albero.py [prova]: dalla facciata s10 costruisce l'albero di finestre che si accende una a una -> lavoro/c9.mp4 (scena finale)"""
import os, sys, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFilter
Q = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
A = Image.open(Q + '/img/s10.png').convert('RGB'); w, h = A.size
RIGHE = [(1004, 1108, [762]), (1141, 1241, [666, 765, 859]), (1271, 1363, [573, 666, 765, 858, 947]), (1389, 1485, [469, 568, 666, 765, 861, 951, 1045]),
         (1511, 1617, [349, 458, 562, 665, 765, 860, 958, 1060, 1171]), (1667, 1771, [242, 350, 459, 562, 665, 765, 861, 960, 1064, 1171, 1284]),
         (1810, 1912, [665, 765, 862]), (1949, 2049, [664, 765, 863]), (2086, 2190, [664, 764, 866]), (2224, 2338, [764])]
SPENTE = [(1810, 1912, [350, 458, 563, 960, 1063]), (1949, 2049, [457, 563, 959])]
def masc(b, f): m = Image.new('L', (b[2] - b[0], b[3] - b[1]), 0); ImageDraw.Draw(m).rectangle([f, f, m.width - f, m.height - f], fill=255); return m.filter(ImageFilter.GaussianBlur(f / 2.2))
B = A.copy(); buia = A.crop((1125, 1796, 1221, 1926))
for a, b, xs in SPENTE:
    for x in xs: r = (x - 54, a - 16, x + 54, b + 16); B.paste(buia.resize((108, r[3] - r[1])), r[:2], masc(r, 9))
r = (190, 1650, 294, 1788); B.paste(A.crop(r).transpose(Image.FLIP_LEFT_RIGHT), (1232, 1650), masc(r, 10))
ON = np.asarray(B.resize((W, H), Image.LANCZOS), np.float32); k = W / w; kh = H / h
lum = ON @ np.float32([.3, .5, .2]); lit = np.zeros((H, W), np.float32)
F = [(x * k, (a + b) / 2 * kh, i) for i, (a, b, xs) in enumerate(RIGHE) for x in xs]
D = np.asarray(buia.resize((round(108 * k), round(136 * kh)), Image.LANCZOS)); OFF = Image.fromarray(np.uint8(ON))
for x, y, i in F: d = Image.fromarray(D); OFF.paste(d, (round(x - d.width / 2), round(y - d.height / 2)), masc((0, 0, d.width, d.height), 6))
OFF = np.asarray(OFF, np.float32); l = (OFF @ np.float32([.3, .5, .2]))[..., None]; caldo = np.clip((OFF[..., :1] - OFF[..., 2:]) / 14 + 1.2, 0, 1); OFF = OFF * (1 - caldo) + l * np.float32([.42, .56, .86]) * .62 * caldo
yy, xx = np.mgrid[0:H:4, 0:W:4].astype(np.float32); G = np.stack([np.exp(-(((xx - x) / 34) ** 2 + ((yy - y) / 36) ** 2) / 2) for x, y, i in F]); lont = np.exp(-(np.abs(yy - 1250) / 900) ** 2) * 1e-4; G = G + lont; G /= G.sum(0)
r = np.random.default_rng(24); centro = min(range(len(F)), key=lambda j: abs(F[j][0] - 540) + abs(F[j][1] - 1250)); T = np.zeros(len(F))
for j, (x, y, i) in enumerate(F): T[j] = -5 if j == centro else 4.1 if i == 0 else 1.0 + (9 - i) / 9 * 2.4 + r.uniform(-.25, .35)
def quadro(t):
    a = np.clip((t - T) / .55, 0, 1); a = a * a * (3 - 2 * a) * (1 + .035 * np.sin(t * 2.1 + np.arange(len(F)) * 1.7) - .035)
    M = np.asarray(Image.fromarray(np.tensordot(a.astype(np.float32), G, 1)).resize((W, H), Image.BICUBIC))[..., None]
    return np.uint8(np.clip(OFF * (1 - M) + ON * M, 0, 255))
if 'prova' in sys.argv:
    S = Image.new('RGB', (2160, 960)); [S.paste(Image.fromarray(quadro(t)).resize((540, 960), Image.LANCZOS), (540 * n, 0)) for n, t in enumerate((.3, 2, 3.2, 6))]; S.save(sys.argv[-1], quality=90)
else:
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-pix_fmt', 'yuv420p', Q + '/lavoro/c9.mp4'], stdin=subprocess.PIPE)
    [p.stdin.write(quadro(n / 30).tobytes()) for n in range(480)]; p.stdin.close(); assert p.wait() == 0
