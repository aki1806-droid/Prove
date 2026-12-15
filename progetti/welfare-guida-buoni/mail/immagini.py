"""Immagini e GIF animate per la mail SendFox della guida (tutto locale, nessun costo)."""
import subprocess, urllib.request, io, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
OUT = 'mailimg'; os.makedirs(OUT, exist_ok=True)
SP = '/tmp/claude-0/s/782035574644/scratchpad/'
M8, M9 = SP + 'mont800.ttf', SP + 'mont900.ttf'
VERDE, SCURO, GIALLO = (0, 122, 58), (6, 51, 26), (255, 210, 0)
f = lambda p, s: ImageFont.truetype(p, s)

def cover(im, W, H, z=1.0, cx=.5, cy=.5):
    s = max(W / im.width, H / im.height) * z
    im2 = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    x = int((im2.width - W) * cx); y = int((im2.height - H) * cy)
    return im2.crop((x, y, x + W, y + H))

def salva_gif(frames, nome, ms, colori=128):
    pal = [fr.convert('P', palette=Image.ADAPTIVE, colors=colori) for fr in frames]
    pal[0].save(f'{OUT}/{nome}', save_all=True, append_images=pal[1:], duration=ms, loop=0, optimize=True)
    print(nome, os.path.getsize(f'{OUT}/{nome}') // 1024, 'KB')

# 1. HERO animato 600x380: tre foto in dissolvenza, fascia verde e bollino "350 €" che pulsa
W, H = 600, 380
foto = [cover(Image.open(f'guida/{n}.jpg').convert('RGB'), W, H, 1.0, .5, .35) for n in ('f0', 'f2', 'f4')]
def scritte(a, sc):
    a = a.copy(); d = ImageDraw.Draw(a, 'RGBA')
    for y in range(150):
        d.line([(0, H - 150 + y), (W, H - 150 + y)], fill=SCURO + (int(235 * (y / 150) ** 1.3),))
    bw, bh = int(170 * sc), int(70 * sc); x0, y0 = W - 30 - (170 + bw) // 2, 26 + (70 - bh) // 2
    d.rounded_rectangle([x0, y0, x0 + bw, y0 + bh], 40, fill=GIALLO)
    ft = f(M9, int(40 * sc)); tw = d.textlength('350 €', font=ft)
    d.text((x0 + (bw - tw) / 2, y0 + bh / 2), '350 €', font=ft, fill=SCURO, anchor='lm')
    d.text((30, H - 78), 'BUONI WELFARE 2026', font=f(M8, 16), fill=(155, 225, 93))
    d.text((30, H - 56), 'La guida, passo passo', font=f(M9, 32), fill='white')
    return a
fr, dur = [], []
for k, im in enumerate(foto):
    for sc in (1.0, 1.08, 1.0, 1.08, 1.0):
        fr.append(scritte(im, sc)); dur.append(380)
    nx = foto[(k + 1) % 3]
    for t in (.25, .5, .75):
        fr.append(scritte(Image.blend(im, nx, t), 1.0)); dur.append(90)
pal = fr[0].quantize(colors=160, method=Image.MEDIANCUT)
q = [x.quantize(palette=pal, dither=Image.NONE) for x in fr]
q[0].save(f'{OUT}/hero.gif', save_all=True, append_images=q[1:], duration=dur, loop=0, optimize=True)
print('hero.gif', os.path.getsize(f'{OUT}/hero.gif') // 1024, 'KB')

# 2. Copertina della guida (pagina 1 del PDF), con ombra
subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '60', '-png', 'guida/Guida_buoni_welfare_2026.pdf', SP + 'cop'], check=True)
cop = Image.open(SP + 'cop-1.png').convert('RGB'); cop = cop.resize((220, round(cop.height * 220 / cop.width)), Image.LANCZOS)
bg = Image.new('RGB', (cop.width + 30, cop.height + 30), (6, 51, 26))
sh = Image.new('L', bg.size, 0); ImageDraw.Draw(sh).rectangle([18, 20, cop.width + 18, cop.height + 22], fill=150)
bg.paste((0, 20, 10), mask=sh.filter(ImageFilter.GaussianBlur(8))); bg.paste(cop, (12, 10)); bg.save(f'{OUT}/copertina.png')

# 3. Foto dei tre capitoli 240x160
for n, src, cy in (('cap1', 'f1', .5), ('cap2', 'f3', .5), ('cap3', 'f6', .35)):
    cover(Image.open(f'guida/{src}.jpg').convert('RGB'), 240, 160, 1, .5, cy).save(f'{OUT}/{n}.jpg', quality=86)

def play(im):
    d = ImageDraw.Draw(im, 'RGBA'); cx, cy = im.width / 2, im.height / 2
    d.ellipse([cx - 30, cy - 30, cx + 30, cy + 30], fill=(200, 16, 46, 235))
    d.polygon([(cx - 9, cy - 15), (cx - 9, cy + 15), (cx + 16, cy)], fill='white'); return im

# 4. Video 1: miniatura YouTube con pulsante play
yt = Image.open(io.BytesIO(urllib.request.urlopen('https://i.ytimg.com/vi/BgcO0BhCL_s/hqdefault.jpg').read())).convert('RGB')
play(cover(yt, 280, 158, 1.0)).save(f'{OUT}/video1.jpg', quality=88)

# 5. Video 2: anteprima animata dal video (2,4 s) con pulsante play
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '20', '-t', '2.4', '-i', 'output/Guida_buoni_welfare_provinciale.mp4',
                '-vf', 'fps=8,crop=1080:608:0:560,scale=280:158', SP + 'v2_%02d.png'], check=True)
fr = [play(Image.open(SP + f'v2_{i:02d}.png').convert('RGB')) for i in range(1, 20) if os.path.exists(SP + f'v2_{i:02d}.png')]
salva_gif(fr, 'video2.gif', 125)

# 6. Squadra dei delegati, fascia 600x220
cover(Image.open('guida/squadra.jpg').convert('RGB'), 600, 220, 1, .5, .25).save(f'{OUT}/squadra.jpg', quality=85)
