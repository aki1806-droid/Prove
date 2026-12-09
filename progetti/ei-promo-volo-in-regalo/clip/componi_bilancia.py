# Posa le copertine vere sui piatti della bilancia a due piatti (clip Heygen 2), seguendo i piatti con
# posizioni misurate a mano ogni secondo e interpolate. Il bordo anteriore del piatto ripassa davanti alla copertina.
# Uso: python3 clip/componi_bilancia.py  → clip/bil_eredita.mp4, clip/bil_ritorno.mp4, clip/bil_pari.mp4
import os, subprocess, shutil
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__)); BASE = os.path.dirname(QUI)
COP = os.path.join(BASE, 'pacchetto', 'materiali', 'copertine')
LAV = os.path.join(BASE, 'montaggio_bilancia'); os.makedirs(LAV, exist_ok=True)
FPS = 30; DUR = 6.575
ORO, NOTTE, CREMA = (195, 154, 78), (11, 27, 51), (255, 252, 246)

# bilancia_due_inclina.mp4, misure sul fotogramma 1080×1620: per ogni secondo, per ogni piatto (x sinistro, x destro, y bordo alto, y bordo davanti)
KF_T = [0, 1, 2, 3, 4, 5, 6, 6.5]
KF_L = [(200, 460, 968, 990), (195, 460, 970, 995), (187, 460, 985, 1012), (178, 460, 1004, 1032),
        (167, 462, 1025, 1052), (157, 460, 1035, 1063), (147, 458, 1040, 1072), (145, 458, 1041, 1073)]
KF_R = [(623, 878, 970, 992), (625, 885, 963, 990), (625, 893, 953, 978), (628, 905, 935, 960),
        (630, 918, 925, 950), (630, 930, 918, 945), (633, 940, 920, 947), (635, 943, 922, 949)]
PARI = [(200, 460, 968, 990), (623, 878, 970, 992)]   # bilancia_due_pari.mp4: ferma


def interp(kf, t):
    a = np.array(kf, dtype=float); return [float(np.interp(t, KF_T, a[:, i])) for i in range(4)]


def copertina(i, alt, regalo=False):
    nome = ('1_il_volo_delle_radici.png', '2_mappe_silenziose.png', '3_eredita_invisibili.png')[i]
    c = Image.open(os.path.join(COP, nome)).convert('RGBA'); c = c.resize((int(c.width * alt / c.height), alt), Image.LANCZOS)
    if regalo:
        r = int(alt * 0.19); d = ImageDraw.Draw(c); x, y = int(c.width * 0.78), int(alt * 0.13)
        f = ImageFont.truetype(os.path.join(BASE, 'font', 'Jost[wght].ttf'), max(8, int(r * 0.36)))
        try: f.set_variation_by_axes([500])
        except Exception: pass
        d.ellipse((x - r, y - r, x + r, y + r), fill=ORO + (255,), outline=CREMA + (255,), width=max(1, int(r * 0.06)))
        d.text((x, y - r * 0.2), 'IN', font=f, fill=NOTTE, anchor='mm'); d.text((x, y + r * 0.22), 'REGALO', font=f, fill=NOTTE, anchor='mm')
    return c


def posa(img, orig, piatto, c_src, alpha=1.0, alza=0.0):
    xl, xr, top, front = piatto; w = xr - xl; cy = (top + front) / 2; cx = (xl + xr) / 2
    alt = int(w * 0.80); c = c_src.resize((int(c_src.width * alt / c_src.height), alt), Image.LANCZOS)
    if alpha < 1:
        c = c.copy(); c.putalpha(c.getchannel('A').point(lambda v: int(v * alpha)))
    base = cy + (front - top) * 0.35 - alza
    x, y = int(cx - c.width / 2), int(base - c.height)
    # ombra calda sul fondo del piatto
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0))
    ImageDraw.Draw(sh).ellipse((x - 6, base - 10, x + c.width + 6, base + 6), fill=(30, 15, 0, int(140 * alpha)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    img.alpha_composite(c, (x, y))
    # il bordo davanti del piatto torna sopra alla copertina
    if alza < 2:
        m = Image.new('L', img.size, 0); d = ImageDraw.Draw(m)
        d.chord((xl, top, xr, front), 0, 180, fill=255)                       # metà davanti del bordo
        d.ellipse((xl + w * 0.06, cy, xr - w * 0.06, front + (front - top) * 1.6), fill=255)   # pancia del piatto
        d.rectangle((xl, cy - 1, xr, cy + 1), fill=0)
        m = m.filter(ImageFilter.GaussianBlur(1.2))
        img.paste(orig, (0, 0), m)


def componi(src, out, rev, piatti_t, cop, arrivi):
    d = os.path.join(LAV, os.path.basename(out)[:-4]); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    vf = f'fps={FPS}' + (',reverse' if rev else '')
    subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', vf, os.path.join(d, 'f%04d.png')], check=True)
    nomi = sorted(os.listdir(d)); cs = [copertina(i, 600, rg) if i is not None else None for i, rg in cop]
    for j, n in enumerate(nomi):
        t = j / FPS; ts = DUR - t if rev else t   # istante nella clip originale
        orig = Image.open(os.path.join(d, n)).convert('RGBA'); img = orig.copy()
        for k, c in enumerate(cs):
            if c is None: continue
            p = piatti_t(k, ts); a = arrivi[k]
            if a is None: posa(img, orig, p, c)
            elif t >= a - 0.55:
                q = min(1, max(0, (t - (a - 0.55)) / 0.55)); e = 1 - (1 - q) ** 3
                posa(img, orig, p, c, alpha=min(1, q * 1.8), alza=(1 - e) * 120)
        img.convert('RGB').save(os.path.join(d, n))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-i', os.path.join(d, 'f%04d.png'), '-c:v', 'libx264',
                    '-crf', '14', '-pix_fmt', 'yuv420p', out], check=True)
    shutil.rmtree(d)
    print('scritto', out)


if __name__ == '__main__':
    inclina = lambda k, t: interp(KF_L if k == 0 else KF_R, t)
    ferma = lambda k, t: PARI[k]
    src_i = os.path.join(QUI, 'bilancia_due_inclina.mp4'); src_p = os.path.join(QUI, 'bilancia_due_pari.mp4')
    # Eredità Invisibili si posa sul piatto di sinistra, che poi scende
    componi(src_i, os.path.join(QUI, 'bil_eredita.mp4'), False, inclina, [(2, False), (None, False)], [0.7, None])
    # la stessa clip al contrario: si posa Il Volo delle Radici con il bollino e la bilancia torna in pari
    componi(src_i, os.path.join(QUI, 'bil_ritorno.mp4'), True, inclina, [(2, False), (0, True)], [None, 0.6])
    # in pari, ferma, con le due copertine
    componi(src_p, os.path.join(QUI, 'bil_pari.mp4'), False, ferma, [(2, False), (0, True)], [None, None])
