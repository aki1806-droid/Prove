"""Grafiche e clip di EI_11 (non c'era un pacchetto): python3 grafiche11.py
Scrive in pacchetti/EI_11_*/grafiche/ S01A S02A S03A S04A S05A S05B e in clip_animate/ C1_titolo.mp4 e C2_citazione.mp4,
nello stile dei pacchetti EI_01–10 (blu notte #032B54→#152740, oro #C39951, crema #F6F3EA, Playfair Display)."""
import glob, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
D = '/home/user/Prove/progetti/strumenti/ei-capitoli/font/'; P = glob.glob('/home/user/Prove/progetti/ei-capitoli/pacchetti/EI_11_*')[0]
G = P + '/grafiche/'; W, H = 1920, 1080; ORO = (195, 153, 81); CREMA = (246, 243, 234); INK = (28, 33, 44); NAVY = (3, 43, 84)
f = lambda n, s: ImageFont.truetype(D + {'b': 'playfair-display-latin-700-normal.woff', 'i': 'playfair-display-latin-600-italic.woff', 'r': 'playfair-display-latin-400-italic.woff'}[n], s)
CAP, TIT, QUOTE = 'CAPITOLO XVI', 'Amare senza condizioni', 'Il loro amore non ha un termometro.'
FINALE = "L’amore senza condizioni non è un traguardo. È il punto di partenza che avevamo dimenticato."
rng = np.random.default_rng(11)
def nuvole():
    z = np.zeros((H, W), np.float32)
    for s, a in ((8, .5), (16, .3), (32, .2)):
        n = rng.random((H // (W // s) + 2, s + 2)).astype(np.float32)
        z += a * np.array(Image.fromarray(n).resize((W, H), Image.BICUBIC))
    z = (z - z.min()) / (z.max() - z.min())
    base = np.array([18, 34, 56], np.float32); alto = np.array([34, 52, 78], np.float32)
    return base + (alto - base) * z[..., None] ** 1.6
def stelle(img, n=220, seed=0):
    r = np.random.default_rng(seed); g = ImageDraw.Draw(img)
    for _ in range(n):
        x, y, s = r.integers(0, W), r.integers(0, H), r.random()
        c = tuple(int(v * (.35 + .65 * s)) for v in (230, 205, 150)); g.ellipse((x, y, x + 1 + 2 * s, y + 1 + 2 * s), fill=c)
    return img
SFONDO = nuvole()
def spaziato(g, xy, t, font, fill, sp, anchor='mm'):
    w = sum(g.textlength(c, font=font) for c in t) + sp * (len(t) - 1); x = xy[0] - w / 2 if anchor == 'mm' else xy[0]
    for c in t: g.text((x, xy[1]), c, font=font, fill=fill, anchor='lm'); x += g.textlength(c, font=font) + sp
def filetto(g, cx, y, w=110):
    g.line((cx - w / 2, y, cx + w / 2, y), fill=ORO, width=2); g.ellipse((cx - 4, y - 4, cx + 4, y + 4), fill=ORO)
def a_capo(g, t, font, maxw):
    r, l = [], ''
    for p in t.split():
        if g.textlength((l + ' ' + p).strip(), font=font) > maxw: r.append(l); l = p
        else: l = (l + ' ' + p).strip()
    return r + [l]
def titolo(alpha=1.0, dy=0.0, polvere=0):
    im = Image.fromarray(SFONDO.astype(np.uint8)); stelle(im, seed=polvere)
    t = Image.new('RGBA', (W, H)); g = ImageDraw.Draw(t)
    spaziato(g, (W / 2, 272), 'EREDITÀ INVISIBILI', f('b', 30), ORO, 7); filetto(g, W / 2, 320)
    spaziato(g, (W / 2, 412), CAP, f('b', 40), ORO, 4)
    g.text((W / 2, 615), TIT, font=f('i', 118), fill=CREMA, anchor='mm'); g.text((W / 2, 930), 'Achille Pagliaro', font=f('i', 38), fill=ORO, anchor='mm')
    if alpha < 1 or dy: t = t.transform(t.size, Image.AFFINE, (1, 0, 0, 0, 1, -dy)); t.putalpha(t.getchannel('A').point(lambda v: int(v * alpha)))
    return Image.alpha_composite(im.convert('RGBA'), t).convert('RGB')
def carta(testo_q, n_car=None):
    a = np.full((H, W, 3), (243, 240, 231), np.float32) + rng.normal(0, 2.2, (H, W, 1)); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
    g = ImageDraw.Draw(im)
    for o in (60, 72): g.rectangle((o, o, W - o, H - o), outline=(214, 190, 140), width=2)
    g.text((W / 2, 262), '“', font=f('b', 190), fill=ORO, anchor='mm')
    fq = f('i', 84); righe = a_capo(g, testo_q, fq, 1400); y0 = 560 - (len(righe) - 1) * 60
    k = len(testo_q) if n_car is None else n_car
    for i, r in enumerate(righe):
        g.text((W / 2 - g.textlength(r, font=fq) / 2, y0 + i * 120), r[:max(0, k)], font=fq, fill=INK, anchor='lm'); k -= len(r) + 1
    filetto(g, W / 2, 780, 160); spaziato(g, (W / 2, 834), 'Eredità Invisibili · ' + TIT, f('b', 25), NAVY, 2)
    return im
def etichette(g):
    g.text((80, 80), 'EREDITÀ INVISIBILI', font=f('b', 25), fill=ORO, anchor='lm'); g.text((1840, 80), CAP, font=f('b', 25), fill=ORO, anchor='rm')
def chiusura():
    b = Image.open(P + '/img/e11c.jpg').convert('RGB').filter(ImageFilter.GaussianBlur(22))
    im = Image.blend(b, Image.new('RGB', (W, H), (12, 12, 16)), .72); g = ImageDraw.Draw(im); etichette(g)
    fq = f('i', 76); r = a_capo(g, FINALE, fq, 1500); y0 = 470 - (len(r) - 1) * 52
    for i, l in enumerate(r): g.text((W / 2, y0 + i * 104), l, font=fq, fill=CREMA, anchor='mm')
    filetto(g, W / 2, y0 + len(r) * 104 + 10, 200); return im
def cartello():
    im = Image.fromarray((np.full((H, W, 3), (16, 32, 56), np.float32) + 6 * (SFONDO - SFONDO.mean()) / SFONDO.std()).clip(0, 255).astype(np.uint8)); stelle(im, 140, 5)
    g = ImageDraw.Draw(im); spaziato(g, (W / 2, 418), 'EREDITÀ INVISIBILI', f('b', 72), (226, 196, 140), 14); filetto(g, W / 2, 488, 300)
    g.text((W / 2, 588), 'Achille Pagliaro', font=f('i', 58), fill=CREMA, anchor='mm')
    g.text((W / 2, 790), 'Credevo di crescerli. Mi stavano ricrescendo.', font=f('i', 40), fill=(214, 182, 120), anchor='mm'); return im
def etichettato(img):
    im = Image.open(img).convert('RGB'); g = ImageDraw.Draw(im); etichette(g); g.line((80, 968, 150, 968), fill=ORO, width=2)
    g.text((170, 970), TIT, font=f('i', 35), fill=CREMA, anchor='lm'); return im
def clip(nome, frames):
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-',
                          '-c:v', 'libx264', '-crf', '14', '-pix_fmt', 'yuv420p', f'{P}/clip_animate/{nome}'], stdin=subprocess.PIPE)
    for fr in frames: p.stdin.write(fr.tobytes())
    p.stdin.close(); p.wait()
titolo().save(G + 'S01A.jpg', quality=95)
etichettato(P + '/img/e11a.jpg').save(G + 'S02A.jpg', quality=95); etichettato(P + '/img/e11b.jpg').save(G + 'S03A.jpg', quality=95)
carta(QUOTE).save(G + 'S04A.jpg', quality=95); chiusura().save(G + 'S05A.jpg', quality=95); cartello().save(G + 'S05B.jpg', quality=95)
e = lambda x: x * x * (3 - 2 * x)
clip('C1_titolo.mp4', (titolo(e(min(1, max(0, (i - 20) / 90))), -40 * (1 - e(min(1, max(0, (i - 20) / 90)))), polvere=i // 6) for i in range(180)))
fine = carta(QUOTE); n = len(QUOTE)
clip('C2_citazione.mp4', (carta(QUOTE, int(n * min(1, max(0, (i - 12) / 120)))) if i < 132 else fine for i in range(180)))
print('ok')
