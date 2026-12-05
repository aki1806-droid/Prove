"""Apertura della mobilitazione (chiesta da Achille il 5/12): allarme rosso, nastro giallo, scritte che sbattono a tempo
con la voce. Disegnata fotogramma per fotogramma con PIL.
    python3 apertura.py durata t_14dicembre t_cislfp t_piazza t_schiavonia out.mp4
Fa anche montaggio/presidio_on.png e presidio_off.png, l'etichetta fissa «● PRESIDIO · 14/12» per il resto del video."""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__)); os.chdir(D)
W, H, FPS = 1080, 1920, 30
F = lambda s, w='900': ImageFont.truetype(f'montaggio/font/m{w}.ttf', s)
ROSSO = (227, 23, 43); GIALLO = (255, 204, 0); BIANCO = (255, 255, 255); FONDO = (30, 26, 26); NERO = (16, 16, 18)

# etichetta fissa per il resto del video (lampeggia il pallino)
for stato in ('on', 'off'):
    im = Image.new('RGBA', (360, 58), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, 359, 57), 29, fill=ROSSO + (255,))
    if stato == 'on':
        d.ellipse((20, 18, 42, 40), fill=BIANCO)
    d.text((56, 12), 'PRESIDIO · 14/12', font=F(30), fill=BIANCO)
    im.save(f'montaggio/presidio_{stato}.png')
if len(sys.argv) < 7:
    sys.exit()
T, t1, t2, t3, t4 = map(float, sys.argv[1:6]); OUT = sys.argv[6]


def nastro(h):
    im = Image.new('RGB', (W + 2 * h, h), GIALLO); d = ImageDraw.Draw(im)
    for x in range(-h, W + 2 * h, 80):
        d.polygon([(x, h), (x + 40, h), (x + 40 + h, 0), (x + h, 0)], fill=NERO)
    return im


NASTRO = nastro(64)
logo = Image.open('grafiche/S02B.jpg').crop((44, 56, 276, 196))
righe = [  # (inizio, testo, dimensione, colore testo, fondo, y)
    (t1, '14 DICEMBRE', 128, ROSSO, None, 620),
    (t2, 'LA CISL FP', 112, BIANCO, None, 850),
    (t3, 'SCENDE IN PIAZZA', 88, NERO, GIALLO, 1010),
    (t4, 'OSPEDALE DI SCHIAVONIA', 58, BIANCO, ROSSO, 1210),
]
random.seed(7)
ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
for i in range(int(round(T * FPS))):
    t = i / FPS
    im = Image.new('RGB', (W, H), FONDO); d = ImageDraw.Draw(im, 'RGBA')
    # allarme: alone rosso che pulsa dai bordi
    a = int(70 + 60 * (0.5 + 0.5 * math.sin(t * 2 * math.pi / 0.8)))
    for k in range(40):
        d.rectangle((k * 4, k * 4, W - 1 - k * 4, H - 1 - k * 4), outline=ROSSO + (max(0, int(a * (1 - k / 40) ** 2)),), width=4)
    # nastri che scorrono
    off = int(t * 140) % 80
    im.paste(NASTRO.crop((off, 0, off + W, 64)), (0, 230)); im.paste(NASTRO.crop((80 - off, 0, 80 - off + W, 64)), (0, H - 64))
    im.paste(logo, (44, 56))
    scossa = 0
    for (a0, testo, s, col, fondo, y) in righe:
        if t < a0:
            continue
        p = min(1.0, (t - a0) / 0.14); z = 1.0 + 0.45 * (1 - p) ** 2
        if t - a0 < 0.25:
            scossa = max(scossa, 14 * (1 - (t - a0) / 0.25))
        f = F(int(s * z)); bw = d.textlength(testo, font=f); bh = int(s * z)
        x = (W - bw) / 2; yy = y - (bh - s) / 2
        if fondo:
            d.rectangle((x - 26, yy - 10, x + bw + 26, yy + bh + 14), fill=fondo)
        d.text((x, yy), testo, font=f, fill=col)
    if scossa:
        im = im.transform(im.size, Image.AFFINE, (1, 0, random.uniform(-scossa, scossa), 0, 1, random.uniform(-scossa, scossa)), fillcolor=FONDO)
    # lampo rosso di due fotogrammi a ogni scritta
    if any(0 <= t - r[0] < 2 / FPS for r in righe):
        im = Image.blend(im, Image.new('RGB', (W, H), ROSSO), 0.35)
    ff.stdin.write(im.tobytes())
ff.stdin.close(); ff.wait()
print(OUT)
