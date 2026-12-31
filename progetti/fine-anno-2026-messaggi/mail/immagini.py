"""Immagini e GIF delle due mail di fine anno (dalle immagini dei video: nessun costo). Sorgenti in /dev/shm/fa/{A,C}/img."""
import os, subprocess, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Q = os.path.dirname(os.path.abspath(__file__)); F = Q + '/../../pdro-natale-2026-il-tuo-nome/font/CormorantGaramond%s[wght].ttf'; S = '/dev/shm/fa/'; T = S + 'gif/'
ORO, BLU, CARTA = (246, 214, 150), (29, 42, 92), (247, 236, 212)
def ft(px, it=True, w=600):
    f = ImageFont.truetype(F % ('-Italic' if it else ''), px); f.set_variation_by_axes([w]); return f
def taglio(p, W, H, cx=.5, cy=.5, z=1.0):
    im = Image.open(S + p + '.png').convert('RGB'); s = max(W / im.width, H / im.height) * z; w, h = W / s, H / s
    x = min(max(im.width * cx - w / 2, 0), im.width - w); y = min(max(im.height * cy - h / 2, 0), im.height - h)
    return im.resize((W, H), Image.LANCZOS, box=(x, y, x + w, y + h))
def velo(im, y0, y1, a0, a1, col):
    m = Image.new('L', (1, im.height)); 
    for y in range(im.height): m.putpixel((0, y), int(a0 + (a1 - a0) * min(max((y - y0) / (y1 - y0), 0), 1)))
    im = im.copy(); im.paste(col, (0, 0), m.resize(im.size)); return im
def gif(nome, fr, col):
    """fr = [(immagine, durata s)]"""
    shutil.rmtree(T + nome, ignore_errors=True); os.makedirs(T + nome); L = ''
    for i, (f, d) in enumerate(fr): f.save(f'{T}{nome}/{i:03d}.png'); L += f"file '{i:03d}.png'\nduration {d}\n"
    open(f'{T}{nome}/l.txt', 'w').write(L + f"file '{len(fr) - 1:03d}.png'\n")
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-i', f'{T}{nome}/l.txt', '-fps_mode', 'vfr', '-lavfi', f'split[a][b];[a]palettegen=max_colors={col}:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4:diff_mode=rectangle', '-loop', '0', f'{Q}/img/{nome}.gif'], check=True)
    print(nome, len(fr), os.path.getsize(f'{Q}/img/{nome}.gif') // 1024, 'KB')
def conto():
    W, H = 560, 700; C = [('s1', .5, .46), ('s2', .6, .3), ('s3', .6, .3), ('s4', .5, .45), ('s5', .45, .68), ('s6', .4, .45), ('s7', .55, .5), ('s8', .5, .62), ('s9', .5, .58), ('s10', .5, .45)]
    fr = []; prima = None
    for k, (p, x, y) in enumerate(C):
        im = velo(taglio('A/img/' + p, W, H, x, y, 1.0), 460, 690, 0, 225, (2, 16, 11))
        if not k: im = velo(im, 0, 250, 205, 0, (2, 16, 11))
        d = ImageDraw.Draw(im); 
        if not k: d.text((W / 2, 92), 'Dieci secondi', font=ft(96, w=500), fill=(255, 250, 240), anchor='mm')
        d.text((W / 2, 612), str(10 - k), font=ft(150), fill=ORO, anchor='mm', features=['lnum'])
        if prima is not None: fr.append((Image.blend(prima, im, .5), .1))
        fr.append((im, 2.0 if not k else .85 if k < 8 else 1.3)); prima = im
    im = velo(taglio('A/img/s11', W, H, .5, .4), 470, 690, 0, 200, (2, 16, 11)); d = ImageDraw.Draw(im); d.text((W / 2, 618), 'Buon 2027', font=ft(118, w=500), fill=(255, 250, 240), anchor='mm', features=['lnum'])
    fr += [(Image.blend(prima, im, .5), .1), (im, 3.2)]; gif('conto', fr, 128)
def scrive(base, righe, nome, col, passi=11, dopo=3.4, vuoto=.7, intero_prima=True):
    """righe = [(testo, x, y, px)]: la scritta compare da sinistra come da una penna; il primo fotogramma e' intero"""
    W, H = base.size; tutto = base.copy(); fr = []
    M = []
    for t, x, y, px in righe:
        m = Image.new('L', (W, H)); ImageDraw.Draw(m).text((x, y), t, font=ft(px), fill=255, anchor='ls'); M.append(m)
    for m in M: tutto.paste(BLU, (0, 0), m)
    fr.append((tutto, 1.6)); fr.append((base, vuoto)); cur = base.copy()
    for m in M:
        a, _, b, _ = m.getbbox()
        for k in range(1, passi + 1):
            x = a - 20 + (b - a + 40) * k / passi; r = Image.new('L', (W, H)); ImageDraw.Draw(r).rectangle([0, 0, x, H], fill=255); r = r.filter(ImageFilter.GaussianBlur(7)); f = cur.copy(); f.paste(BLU, (0, 0), Image.composite(m, Image.new('L', (W, H)), r)); fr.append((f, .1))
        cur.paste(BLU, (0, 0), m)
    fr.append((cur, dopo)); gif(nome, fr, col)
def penna():
    b = Image.open(S + 'C/img/s5.png').convert('RGB'); W, H = 600, 740; s = W / b.width; y0 = int(590 / 1080 * b.width)
    b = b.crop((0, y0, b.width, y0 + int(H / s))).resize((W, H), Image.LANCZOS); b = velo(b, 455, 545, 0, 255, CARTA); f = ft(92); l = f.getlength('L’agenda nuova')
    scrive(b, [('L’agenda nuova', (W - l) / 2, 640, 92)], 'penna', 190, passi=16)
def riga():
    W, H = 600, 300; b = Image.new('RGB', (W, H), CARTA); d = ImageDraw.Draw(b)
    for y in (130, 230): d.line([(50, y), (550, y)], fill=(201, 180, 138), width=2)
    scrive(b, [('E alla fine', 70, 122, 84), ('lo scrivevi lo stesso.', 70, 222, 70)], 'riga', 48, passi=12)
def ferme():
    for n, p, x, y, z in [('d10', 'A/img/s1', .5, .5, 1), ('d9', 'A/img/s2', .6, .34, 1), ('d8', 'A/img/s3', .6, .27, 1), ('d7', 'A/img/s4', .5, .42, 1), ('d6', 'A/img/s5', .45, .68, 1.05), ('d5', 'A/img/s6', .5, .45, 1), ('d4', 'A/img/s7', .5, .45, 1), ('d3', 'A/img/s8', .45, .74, 1), ('d2', 'A/img/s9', .5, .56, 1)]:
        taglio(p, 560, 560, x, y, z).save(f'{Q}/img/{n}.jpg', quality=84)
    for n, p, W, H, x, y in [('uno', 'A/img/s10', 1000, 900, .5, .42), ('festa', 'A/img/s11', 1000, 760, .5, .5), ('inchiostro', 'C/img/s2', 1000, 860, .5, .42), ('poltrona', 'C/img/s4', 1000, 760, .5, .45), ('foglio', 'C/img/s7', 1000, 900, .5, .5), ('finestra', 'C/img/s8', 1000, 820, .5, .42)]:
        taglio(p, W, H, x, y).save(f'{Q}/img/{n}.jpg', quality=84)
    L = Image.open(S + 'logo.png'); o = Image.new('RGB', L.size, 'white'); o.paste(L, (0, 0), L); o.save(Q + '/img/logo.png')
if __name__ == '__main__':
    import sys
    from multiprocessing import Process
    P = [Process(target=globals()[f]) for f in (sys.argv[1:] or ['conto', 'penna', 'riga', 'ferme'])]; [p.start() for p in P]; [p.join() for p in P]
