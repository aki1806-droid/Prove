"""Immagini e GIF della mail SendFox «Guida domanda concorso 792» (riuso delle immagini del tutorial, nessun costo)."""
import subprocess, urllib.request, io, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = 'mailimg'; os.makedirs(OUT, exist_ok=True)
SRC = '../pdro-bando-792-tutorial/media/img/'
PDF = '../pdro-bando-792-tutorial/guida/guida-aggiornata.pdf'
SP = '/tmp/claude-0/s/782035574644/scratchpad/'
M8, M9 = '../pdro-cartellino-fine-anno/lavoro/font/m800.ttf', '../pdro-cartellino-fine-anno/lavoro/font/m900.ttf'
SCURO, GIALLO, ROSSO = (6, 51, 26), (255, 210, 0), (214, 4, 43)
f = lambda p, s: ImageFont.truetype(p, s)
def cover(im, W, H, cx=.5, cy=.5):
    s = max(W / im.width, H / im.height); im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im2.width - W) * cx); y = int((im2.height - H) * cy); return im2.crop((x, y, x + W, y + H))
ap = lambda n: Image.open(SRC + f'img{n}.png').convert('RGB')

# HERO 600x380: tre foto in dissolvenza, bollino «792 POSTI» che pulsa
W, H = 600, 380
foto = [cover(ap(n), W, H, .5, .4) for n in (8, 1, 4)]
def scritte(a, sc):
    a = a.copy(); d = ImageDraw.Draw(a, 'RGBA')
    for y in range(160): d.line([(0, H - 160 + y), (W, H - 160 + y)], fill=SCURO + (int(240 * (y / 160) ** 1.3),))
    bw, bh = int(190 * sc), int(78 * sc); x0, y0 = W - 30 - (190 + bw) // 2, 196 + (78 - bh) // 2
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 40, fill=GIALLO)
    ft = f(M9, int(34 * sc)); tw = d.textlength('792 POSTI', font=ft)
    d.text((x0 + (bw - tw) / 2, y0 + bh / 2), '792 POSTI', font=ft, fill=SCURO, anchor='lm')
    d.text((30, H - 82), 'CONCORSO INFERMIERI · AZIENDA ZERO', font=f(M8, 15), fill=(155, 225, 93))
    d.text((30, H - 60), 'La domanda, passo passo', font=f(M9, 32), fill='white')
    return a
fr, dur = [], []
for k, im in enumerate(foto):
    for sc in (1.0, 1.07, 1.0, 1.07, 1.0): fr.append(scritte(im, sc)); dur.append(380)
    nx = foto[(k + 1) % 3]
    for t in (.25, .5, .75): fr.append(scritte(Image.blend(im, nx, t), 1.0)); dur.append(90)
pal = fr[0].quantize(colors=160, method=Image.MEDIANCUT)
q = [x.quantize(palette=pal, dither=Image.NONE) for x in fr]
q[0].save(f'{OUT}/hero.gif', save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=True)

# Copertina della guida con ombra
subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '60', '-png', PDF, SP + 'cop792'], check=True)
cop = Image.open(SP + 'cop792-01.png').convert('RGB'); cop = cop.resize((220, round(cop.height * 220 / cop.width)), Image.LANCZOS)
bg = Image.new('RGB', (cop.width + 30, cop.height + 30), SCURO)
sh = Image.new('L', bg.size, 0); ImageDraw.Draw(sh).rectangle([18, 20, cop.width + 18, cop.height + 22], fill=150)
bg.paste((0, 20, 10), mask=sh.filter(ImageFilter.GaussianBlur(8))); bg.paste(cop, (12, 10)); bg.save(f'{OUT}/copertina.png')

# Capitoli 240x160
for n, src in (('cap1', 3), ('cap2', 5), ('cap3', 7)):
    cover(ap(src), 240, 160).save(f'{OUT}/{n}.jpg', quality=86)

def play(im):
    d = ImageDraw.Draw(im, 'RGBA'); cx, cy = im.width / 2, im.height / 2
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(200, 16, 46, 235))
    d.polygon([(cx - 9, cy - 15), (cx - 9, cy + 15), (cx + 16, cy)], fill='white'); return im
# Video tutorial: anteprima animata dal video, con play
v = '../pdro-bando-792-tutorial/media/output/Tutorial_792_infermieri_16x9.mp4'
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '30', '-t', '2.4', '-i', v, '-vf', 'fps=8,scale=280:158', SP + 'v792_%02d.png'], check=True)
fr = [play(Image.open(SP + f'v792_{i:02d}.png').convert('RGB')) for i in range(1, 20) if os.path.exists(SP + f'v792_{i:02d}.png')]
p = [x.convert('P', palette=Image.ADAPTIVE, colors=128) for x in fr]
p[0].save(f'{OUT}/video.gif', save_all=True, append_images=p[1:], duration=125, loop=0, optimize=True)
# Corso: foto con bollino GRATIS
c = cover(ap(4), 280, 158); d = ImageDraw.Draw(c)
d.rounded_rectangle([170, 12, 268, 44], 16, fill=ROSSO); d.text((219, 28), 'GRATIS', font=f(M9, 17), fill='white', anchor='mm')
c.save(f'{OUT}/corso.jpg', quality=88)
for x in sorted(os.listdir(OUT)): print(x, os.path.getsize(f'{OUT}/{x}') // 1024, 'KB')
