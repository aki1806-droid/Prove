# Posa le copertine vere sui piatti della bilancia a due piatti, seguendo i piatti fotogramma per fotogramma.
# Uso: python3 clip/componi_bilancia.py   (legge clip/bilancia_due_inclina.mp4 e clip/bilancia_due_pari.mp4)
import os, subprocess, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(QUI)
COP = os.path.join(BASE, 'pacchetto', 'materiali', 'copertine')
LAV = os.path.join(BASE, 'montaggio_bilancia'); os.makedirs(LAV, exist_ok=True)
FPS = 30
ORO, NOTTE, CREMA = (195, 154, 78), (11, 27, 51), (255, 252, 246)


def fotogrammi(src, rev=False):
    d = os.path.join(LAV, os.path.basename(src)[:-4] + ('_rev' if rev else ''))
    os.makedirs(d, exist_ok=True)
    if not os.listdir(d):
        vf = f'fps={FPS}' + (',reverse' if rev else '')
        subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', vf, os.path.join(d, 'f%04d.png')], check=True)
    return d, sorted(os.listdir(d))


def segui(d, nomi, piatti):
    """piatti: [(x, y, w, h)] riquadri del bordo dei piatti nel primo fotogramma. Cerca in verticale (±160) e poco in orizzontale."""
    g = lambda n: np.asarray(Image.open(os.path.join(d, n)).convert('L'), dtype=np.float32)
    f0 = g(nomi[0]); mod = [f0[y:y + h, x:x + w] for x, y, w, h in piatti]
    pos = [[(x, y)] for x, y, w, h in piatti]
    for n in nomi[1:]:
        f = g(n)
        for k, (x0, y0, w, h) in enumerate(piatti):
            px, py = pos[k][-1]; best = None
            for dy in range(-14, 15, 1):
                for dx in range(-6, 7, 2):
                    x, y = px + dx, py + dy
                    e = float(np.mean((f[y:y + h, x:x + w] - mod[k]) ** 2))
                    if best is None or e < best[0]: best = (e, x, y)
            pos[k].append((best[1], best[2]))
    # liscia
    out = []
    for p in pos:
        a = np.array(p, dtype=np.float32); k = 5
        pad = np.pad(a, ((k, k), (0, 0)), mode='edge'); s = np.array([pad[i:i + 2 * k + 1].mean(0) for i in range(len(a))])
        out.append(s)
    return out


def copertina(i, alt, regalo=False):
    nome = ('1_il_volo_delle_radici.png', '2_mappe_silenziose.png', '3_eredita_invisibili.png')[i]
    c = Image.open(os.path.join(COP, nome)).convert('RGBA'); c = c.resize((int(c.width * alt / c.height), alt), Image.LANCZOS)
    if regalo:
        r = int(alt * 0.2); d = ImageDraw.Draw(c); x, y = int(c.width * 0.80), int(alt * 0.12)
        from PIL import ImageFont
        f = ImageFont.truetype(os.path.join(BASE, 'font', 'Jost[wght].ttf'), int(r * 0.36))
        try: f.set_variation_by_axes([500])
        except Exception: pass
        d.ellipse((x - r, y - r, x + r, y + r), fill=ORO + (255,), outline=CREMA + (255,), width=max(2, int(r * 0.05)))
        d.text((x, y - r * 0.2), 'IN', font=f, fill=NOTTE, anchor='mm'); d.text((x, y + r * 0.22), 'REGALO', font=f, fill=NOTTE, anchor='mm')
    return c


def posa(img, c, cx, base_y, alpha=1.0, inclina=0.0):
    """copertina in piedi sul piatto, appena inclinata all'indietro: il bordo basso tocca base_y"""
    if inclina: c = c.rotate(inclina, resample=Image.BICUBIC, expand=True)
    if alpha < 1:
        a = c.getchannel('A').point(lambda v: int(v * alpha)); c = c.copy(); c.putalpha(a)
    x, y = int(cx - c.width / 2), int(base_y - c.height)
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((x - 10, base_y - 14, x + c.width + 10, base_y + 10), fill=(0, 0, 0, int(150 * alpha)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
    img.alpha_composite(c, (x, y))


def componi(src, out, rev, piatti, cop, arrivi):
    """cop: per ogni piatto (indice copertina o None, regalo); arrivi: per ogni piatto l'istante in cui la copertina si posa (None = già lì)"""
    d, nomi = fotogrammi(src, rev)
    tr = segui(d, nomi, piatti)
    alt = int(piatti[0][2] * 1.05)
    cs = [copertina(i, alt, rg) if i is not None else None for i, rg in cop]
    od = d + '_comp'; os.makedirs(od, exist_ok=True)
    for j, n in enumerate(nomi):
        t = j / FPS; img = Image.open(os.path.join(d, n)).convert('RGBA')
        for k, c in enumerate(cs):
            if c is None: continue
            x0, y0, w, h = piatti[k]; dx, dy = tr[k][j] - tr[k][0]
            cx = x0 + w / 2 + dx; base = y0 + h * 0.35 + dy
            a = arrivi[k]
            if a is None: posa(img, c, cx, base)
            elif t >= a - 0.5:
                p = min(1, max(0, (t - (a - 0.5)) / 0.5)); e = 1 - (1 - p) ** 3
                posa(img, c, cx, base - (1 - e) * 90, alpha=min(1, p * 1.6))
        img.convert('RGB').save(os.path.join(od, n))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(od, 'f%04d.png'), '-c:v', 'libx264', '-crf', '15',
                    '-pix_fmt', 'yuv420p', out], check=True)
    json.dump({'piatti': [t.tolist() for t in tr]}, open(out[:-4] + '_traccia.json', 'w'))
    print('scritto', out)


if __name__ == '__main__':
    import sys
    PIATTI = json.loads(sys.argv[1]) if len(sys.argv) > 1 else None
    C = os.path.join(QUI)
    # la bilancia scende dalla parte di Eredità Invisibili
    componi(os.path.join(C, 'bilancia_due_inclina.mp4'), os.path.join(C, 'bil_eredita.mp4'), False, PIATTI, [(2, False), (None, False)], [0.6, None])
    # all'indietro: si posa Il Volo delle Radici e la bilancia torna in pari
    componi(os.path.join(C, 'bilancia_due_inclina.mp4'), os.path.join(C, 'bil_ritorno.mp4'), True, PIATTI_R if False else PIATTI, [(2, False), (0, True)], [None, 0.6])
    # in pari, ferma
    componi(os.path.join(C, 'bilancia_due_pari.mp4'), os.path.join(C, 'bil_pari.mp4'), False, PIATTI, [(2, False), (0, True)], [None, None])
