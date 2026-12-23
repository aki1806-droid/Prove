"""«La cena è servita», comma 340, 9:16 a 30 fps. python3 monta.py prepara | anteprima t.. | (niente) = lavoro/muto.mp4"""
import os, sys, glob, math, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a)
W, H, FPS, DUR = 1080, 1920, 30, 64.32
V, VM, VS, R, B, CH, RC = (0, 99, 58), (14, 129, 80), (0, 34, 22), (216, 0, 39), (255, 255, 255), (214, 236, 224), (255, 120, 130)
S = dict(s1=0.0, s2=2.47, s3=7.25, c340=12.29, piatti=17.6, s4=22.49, s5=25.85, s6=32.95, s7=37.73, s8=44.57, s9=52.02, fine=58.07)
ORD = list(S); FINE = {k: (S[ORD[i + 1]] if i + 1 < len(ORD) else DUR) for i, k in enumerate(ORD)}
CLIP = ('s1', 's2', 's4', 's7', 's9')
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
_c = {}
def F(px, w=800):
    k = ('f', px, w)
    if k not in _c: _c[k] = ImageFont.truetype(P('font', 'next.ttf'), px); _c[k].set_variation_by_axes([w])
    return _c[k]
def testo(righe, px, col=B, w=800, inter=1.06):
    k = ('t', tuple(righe), px, col, w)
    if k not in _c:
        f = F(px, w); h = int(px * inter); im = Image.new('RGBA', (980, h * len(righe) + int(px * .3)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        for i, r in enumerate(righe):
            l = d.textlength(r, font=f); assert l <= 980, (r, l)
            d.text(((980 - l) / 2, i * h), r, font=f, fill=col)
        _c[k] = im
    return _c[k]
def metti(L, im, x, y, a=1.0):
    if a <= .01: return
    if a < .995: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    L.paste(im, (int(round(x)), int(round(y))), im)
def tit(L, righe, px, y, t, t0, col=B, w=800, inter=1.06):
    if t >= t0: p = ease((t - t0) / .4); metti(L, testo(righe, px, col, w, inter), 50, y + 30 * (1 - p), p)
def velo(L, h=820, forza=.8):
    k = ('v', h, forza)
    if k not in _c: _c[k] = Image.fromarray(np.uint8(np.repeat((np.clip(1.3 - np.arange(h) / h * 1.3, 0, 1) * 255 * forza)[:, None], W, 1)))
    L.paste(Image.new('RGB', (W, h), VS), (0, 0), _c[k])
def foto(k, dt, z0=1.0, z1=1.10, cy=.6):
    n = ('i', k)
    if n not in _c:
        im = Image.open(P('img', k + '.png')).convert('RGB'); s = max(W * 1.15 / im.width, H * 1.15 / im.height); _c[n] = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
    im = _c[n]; z = z0 + (z1 - z0) * dt / (FINE[k] - S[k]); w = min(im.width, im.height * W / H) / z; h = w * H / W
    x, y = (im.width - w) / 2, (im.height - h) * cy; return im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))
def prepara(quali):
    for k in quali:
        if not os.path.exists(P('clip', k + '.mp4')): print('manca', k); continue
        o = P('lavoro', k); os.makedirs(o, exist_ok=True); [os.remove(f) for f in glob.glob(o + '/*.jpg')]
        d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', P('clip', k + '.mp4')]).split()[0])
        r = min(max((FINE[k] - S[k]) / d, 1), 1.5)
        # s4: Grok ha fatto uscire il foglio; al contrario (un verso solo) il contratto entra nel tritacarte
        rov = 'trim=0:2.4,reverse,setpts=PTS-STARTPTS,' if k == 's4' else ''; r = 1.5 if k == 's4' else r
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('clip', k + '.mp4'), '-vf', rov + f'setpts={r}*PTS,' + ('minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,' if r > 1.15 else 'fps=30,') + 'scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,unsharp=5:5:0.4', '-t', str(FINE[k] - S[k] + .1), '-q:v', '2', o + '/%04d.jpg'], check=True)
        print(k, round(d, 2), 'x', round(r, 2), len(glob.glob(o + '/*.jpg')))
def clip(k, dt):
    ff = _c.setdefault(('n', k), sorted(glob.glob(P('lavoro', k, '*.jpg'))))
    if not ff: return foto(k, dt)
    return Image.open(ff[min(int(dt * FPS), len(ff) - 1)]).convert('RGB')
def fondo(t):
    if 'fondo' not in _c:
        y, x = np.mgrid[0:H, 0:W]; g = np.clip(1 - np.hypot((x - 540) / 900, (y - 900) / 1200), 0, 1)[..., None]; _c['fondo'] = Image.fromarray(np.uint8(np.array(VS) * (1 - g) + np.array(V) * g))
    return _c['fondo'].copy()
def onde(L, t):
    if 'onde' not in _c:
        w = W + 240; im = Image.new('RGBA', (w * 2, 840), (0, 0, 0, 0)); d = ImageDraw.Draw(im); f = lambda x, o: 70 + o + 46 * math.sin(x / 210 + .6) + 14 * math.sin(x / 95)
        for o, c in ((0, VM), (44, R), (70, B)): d.polygon([(0, 840)] + [(x * 2, f(x, o) * 2) for x in range(0, w + 1, 4)] + [(w * 2, 840)], fill=c)
        _c['onde'] = im.resize((w, 420), Image.LANCZOS)
    L.paste(_c['onde'], (int(-120 + 90 * math.sin(t * .55)), 1720), _c['onde'])
def piatto(tipo):
    k = ('p', tipo)
    if k not in _c:
        n = 840; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.ellipse([30, 50, 830, 838], fill=(0, 18, 12, 130)); d.ellipse([20, 20, 820, 820], fill=(244, 246, 243)); d.ellipse([130, 130, 710, 710], fill=(228, 233, 229)); d.ellipse([142, 142, 698, 698], fill=(250, 251, 249))
        if tipo == 0:
            d.ellipse([200, 200, 560, 560], fill=(232, 178, 74)); d.ellipse([260, 250, 500, 490], fill=R); d.ellipse([470, 420, 660, 610], fill=VM); d.ellipse([430, 520, 560, 650], fill=(26, 160, 100))
        elif tipo == 1: d.pieslice([200, 200, 640, 640], 90, 270, fill=(232, 178, 74)); d.ellipse([240, 330, 390, 480], fill=R)
        elif tipo == 2: d.ellipse([370, 370, 470, 470], fill=(206, 150, 82))
        _c[k] = im.resize((400, 400), Image.LANCZOS)
    return _c[k]
REC = [('AOUP', ['Achille 391 127 1018 · Giovanna Vullo 389 928 5301', 'cisl.fp@aopd.veneto.it']), ('ULSS 6', ['Fabio Turato 335 686 5715 · Brenda Bergo 339 313 5967', 'Emiliano Bedon 346 743 0752 · Alessandro Piovan 335 746 9671']), ('ULSS 5', ['Carlo Cogo 335 109 9506']), ('IOV', ['Fabio Turato 335 686 5715'])]
def contatti(L, t, t0):
    y = 1010
    for i, (terr, righe) in enumerate(REC):
        p = ease((t - t0 - i * .12) / .35); im = Image.new('RGBA', (980, 34 + 42 * len(righe)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 6, 150, 60], 27, fill=R); d.text((75, 33), terr, font=F(32, 800), fill=B, anchor='mm')
        for j, r in enumerate(righe):
            px = 29
            while d.textlength(r, font=F(px, 600)) > 808: px -= 1
            d.text((168, 33 + j * 42), r, font=F(px, 600), fill=B, anchor='lm')
        metti(L, im, 50, y + 24 * (1 - p), p); y += im.height + 16
    tit(L, ['fp.padova.rovigo@cisl.it'], 46, y + 14, t, t0 + .5)
euro = lambda v: f'{v:.2f} €'.replace('.', ',')
def scena(t):
    k = [q for q in ORD if S[q] <= t + 1e-6][-1]; dt = t - S[k]
    if k == 's1': L = clip(k, dt); velo(L); tit(L, ['Ore 3.', 'Arriva la cena.'], 118, 270, t, -.3)
    elif k == 's2':
        L = clip(k, dt); velo(L)
        if t < 5.87: tit(L, ['La cena', 'è servita'], 150, 250, t, 2.56)
        else: tit(L, ['Il piatto', 'è vuoto'], 150, 250, t, 5.92)
    elif k == 's3': L = foto(k, dt, 1.0, 1.16, .75)
    elif k == 'c340':
        L = fondo(t); tit(L, ['Non è una battuta.'], 92, 330, t, 12.38); tit(L, ['Legge di bilancio 2027'], 62, 640, t, 14.07, CH, 700); tit(L, ['comma'], 110, 730, t, 15.8); p = ease((t - 16.05) / .35)
        if t > 16.05:
            z = 1.35 - .35 * p; im = testo(['340'], 420); m = im.resize((int(im.width * z), int(im.height * z)), Image.BILINEAR); metti(L, m, 540 - m.width / 2, 1060 - m.height / 2, p); q = ease((t - 16.48) / .4)
            if q > 0: ImageDraw.Draw(L).rectangle([540 - 330 * q, 1330, 540 + 330 * q, 1350], fill=R)
        onde(L, t)
    elif k == 'piatti':
        L = fondo(t); tit(L, ['Mensa e buoni pasto:'], 78, 260, t, 18.23); tit(L, ['decide ogni azienda,'], 92, 360, t, 19.77); tit(L, ['per conto suo'], 92, 464, t, 21.41)
        for i, tp in enumerate((0, 3, 1, 2, 3, 0)):
            p = ease((dt - .35 - i * .32) / .4); m = piatto(tp); z = .7 + .3 * p; n = m.resize((int(400 * z),) * 2, Image.BILINEAR) if p < 1 else m
            metti(L, n, (300 if i % 2 == 0 else 780) - n.width / 2, 830 + (i // 2) * 375 - n.height / 2, p)
    elif k == 's4': L = clip(k, dt); velo(L); tit(L, ['Le regole del contratto'], 72, 235, t, 22.63, CH, 700); tit(L, ['smettono di valere'], 98, 325, t, 24.27, RC)
    elif k == 's5':
        L = foto(k, dt, 1.0, 1.12, .8); velo(L, 1000, .7)
        if t < 30.59: tit(L, [euro(5.16 * ease((t - 26.82) / .9))], 230, 270, t, 26.72); tit(L, ['il buono pasto'], 66, 540, t, 26.72, CH, 700); tit(L, ['Le vecchie 10.000 lire'], 74, 640, t, 28.89)
        else: tit(L, ['1,16 €'], 230, 270, t, 30.7, RC); tit(L, ['li metti già tu'], 96, 550, t, 31.56)
    elif k == 's6': L = foto(k, dt, 1.0, 1.10, .7); velo(L); tit(L, ['Un diritto.'], 150, 260, t, 33.05); tit(L, ['Non un favore.'], 120, 440, t, 36.48)
    elif k == 's7':
        L = clip(k, dt); velo(L, 1050, .92)
        if t < 41.53: tit(L, ['La CISL FP', 'risponde'], 130, 270, t, 37.88)
        else: tit(L, ['«Una vera e propria', 'invasione di campo»'], 94, 270, t, 41.58)
        tit(L, ['Roberto Chierchia', 'segretario generale CISL FP'], 48, 580, t, 41.9, CH, 700, 1.25)
    elif k == 's8':
        L = foto(k, dt, 1.0, 1.12, .8); velo(L, 1000, .75)
        if t < 47.86: tit(L, ['Non è ancora', 'definitiva'], 140, 260, t, 44.74)
        else: tit(L, ['Cambiate', 'quella norma'], 140, 260, t, 48.06); tit(L, ['Adesso.'], 140, 560, t, 49.85, RC)
    elif k == 's9':
        L = clip(k, dt); velo(L, 760, .7)
        if t < 55.88: tit(L, ['Chi cura'], 130, 230, t, 52.12); tit(L, ['chiede rispetto'], 122, 370, t, 54.21)
        else: tit(L, ['La CISL', 'non ci sta'], 160, 210, t, 55.95)
    else:
        L = fondo(t); p = ease(dt / .4)
        if 'logo' not in _c:
            l = Image.open(P('logo.webp')).convert('RGBA'); l = l.resize((500, round(l.height * 500 / l.width)), Image.LANCZOS); c = Image.new('RGBA', (600, l.height + 90), (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle([0, 0, 599, c.height - 1], 36, fill=B); c.alpha_composite(l, (50, 45)); _c['logo'] = c
        l = _c['logo']; metti(L, l, 240, 470 - l.height / 2, p); tit(L, ['La CISL non ci sta.'], 98, 700, t, S[k] + .1); tit(L, ['Parlane con il tuo delegato'], 58, 850, t, S[k] + .3, CH, 700); contatti(L, t, S[k] + .5); onde(L, t)
    return L
def pezzo(a):
    i, da, a_ = a; o = P('lavoro', f'p{i}.mp4'); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '2', o], stdin=subprocess.PIPE)
    for n in range(da, a_): p.stdin.write(scena(n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; return o
if __name__ == '__main__':
    if 'prepara' in sys.argv: prepara(sys.argv[2:] or CLIP)
    elif 'anteprima' in sys.argv:
        for t in map(float, sys.argv[2:]): scena(t).resize((432, 768), Image.LANCZOS).save(P('lavoro', f'ant_{t:05.2f}.jpg'), quality=90)
    else:
        N = int(DUR * FPS); n = os.cpu_count(); st = [round(N * i / (n * 3)) for i in range(n * 3 + 1)]
        with Pool(n) as po: out = po.map(pezzo, [(i, st[i], st[i + 1]) for i in range(n * 3)], 1)
        open(P('lavoro', 'l.txt'), 'w').write(''.join(f"file '{o}'\n" for o in out)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('lavoro', 'l.txt'), '-c', 'copy', P('lavoro', 'muto.mp4')], check=True); print('fatto', N)
