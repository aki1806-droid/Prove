"""Part-time 2027 ULSS 6 Euganea, 9:16 a 30 fps, voce Luca. python3 monta.py prepara | anteprima t.. | (niente) = lavoro/muto.mp4"""
import os, sys, glob, math, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a)
W, H, FPS, DUR = 1080, 1920, 30, 69.5
V, VM, VS, R, B, CH, RC = (0, 99, 58), (14, 129, 80), (0, 34, 22), (216, 0, 39), (255, 255, 255), (214, 236, 224), (255, 120, 130)
S = dict(s1=0, band=4.6, prof=15.65, s2=25.6, s3=29.85, opp=35.65, s4=41.0, cal=45.75, s5=49.6, s6=58.6, fine=63.2)
ORD = list(S); FINE = {k: (S[ORD[i + 1]] if i + 1 < len(ORD) else DUR) for i, k in enumerate(ORD)}
CLIP = ('s1', 's2', 's3', 's6')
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
def riquadro(w, h, col=B, r=36, ombra=True):
    k = ('r', w, h, col, r)
    if k not in _c:
        im = Image.new('RGBA', ((w + 30) * 2, (h + 34) * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        if ombra: d.rounded_rectangle([16, 28, (w + 14) * 2, (h + 14) * 2], r * 2, fill=(0, 18, 12, 90))
        d.rounded_rectangle([0, 0, w * 2, h * 2], r * 2, fill=col); _c[k] = im.resize((w + 30, h + 34), Image.LANCZOS)
    return _c[k]
def scritta(L, s, px, x, y, a, col=B, w=800, anc='l', maxw=980):
    if a <= .01: return
    while _m.textlength(s, font=F(px, w)) > maxw: px -= 1
    l = int(_m.textlength(s, font=F(px, w))) + 6; k = ('s', s, px, col, w)
    if k not in _c: im = Image.new('RGBA', (l, int(px * 1.35)), (0, 0, 0, 0)); ImageDraw.Draw(im).text((0, 0), s, font=F(px, w), fill=col); _c[k] = im
    metti(L, _c[k], x - (l if anc == 'r' else l / 2 if anc == 'm' else 0), y, a)
_m = ImageDraw.Draw(Image.new('L', (1, 1)))
PROF = [('Infermieri', 71, 15.86), ('Operatori socio sanitari', 36, 18.1), ('Ostetriche', 4, 21.3), ('Educatori', 4, 22.16), ('Logopedisti', 3, 22.98), ('Assistenti sociali', 7, 23.92), ('Altri profili', 7, 24.94)]
CONT = [('Fabio Turato', '335 686 5715'), ('Brenda Bergo', '339 313 5967'), ('Emiliano Bedon', '346 743 0752'), ('Alessandro Piovan', '335 746 9671')]
def logo(L, y, p):
    if 'logo' not in _c:
        l = Image.open(P('logo.webp')).convert('RGBA'); l = l.resize((440, round(l.height * 440 / l.width)), Image.LANCZOS); c = Image.new('RGBA', (530, l.height + 76), (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle([0, 0, 529, c.height - 1], 34, fill=B); c.alpha_composite(l, (45, 38)); _c['logo'] = c
    metti(L, _c['logo'], 275, y, p)
def scena(t):
    k = [q for q in ORD if S[q] <= t + 1e-6][-1]; dt = t - S[k]; e = lambda t0, d=.4: ease((t - t0) / d)
    if k == 's1':
        L = clip(k, dt); velo(L, 900, .95); n = str(round(152 * max(.3, e(0, 1.0)))); tit(L, [n], 330, 190, t, -.4); tit(L, ['posti di part-time'], 88, 535, t, -.2); p = e(2.4); metti(L, riquadro(900, 150), 90, 1380 + 40 * (1 - p), p); scritta(L, 'Uno potrebbe essere il tuo', 64, 540, 1412, p, V, anc='m')
    elif k == 'band':
        L = fondo(t); tit(L, ['ULSS 6 Euganea'], 104, 235, t, 4.75); tit(L, ['Bando part-time 2027'], 70, 360, t, 6.5, CH, 700)
        d = ImageDraw.Draw(L)
        for i in range(152):
            r, c = divmod(i, 16); x = 540 + (c - 7.5) * 58; y = 560 + r * 58; ros = i >= 132; t0 = 12.9 + (i - 132) * .03 if ros else 8.7 + i * .007; p = e(t0, .3); q = 20 * p
            d.ellipse([x - 20, y - 20, x + 20, y + 20], fill=(0, 70, 42))
            if p > 0: d.ellipse([x - q, y - q, x + q, y + q], fill=R if ros else B)
        a = e(8.96); scritta(L, '132', 190, 75, 1190, a); scritta(L, 'sanitari', 62, 465, 1215, a); scritta(L, 'e sociali', 62, 465, 1290, a)
        a = e(12.9); scritta(L, '20', 190, 75, 1420, a, RC); scritta(L, 'tecnici', 62, 465, 1445, a); scritta(L, 'e amministrativi', 62, 465, 1520, a); onde(L, t)
    elif k == 'prof':
        L = fondo(t); tit(L, ['I 132 posti sanitari', 'e sociali'], 78, 225, t, 15.65)
        for i, (n, v, t0) in enumerate(PROF):
            p = e(t0, .7); y = 470 + i * 172
            if p <= 0: continue
            scritta(L, n, 56, 60, y, min(1, p * 2), B, 700); scritta(L, str(round(v * p)), 92, 1020, y - 14, min(1, p * 2), anc='r'); d = ImageDraw.Draw(L); d.rounded_rectangle([60, y + 84, 860, y + 114], 15, fill=(0, 70, 42)); w = 800 * v / 71 * p; d.rounded_rectangle([60, y + 84, 60 + max(w, 30), y + 114], 15, fill=R if i == 0 else B)
        onde(L, t)
    elif k == 's2':
        L = clip(k, dt); p = e(26.6); metti(L, riquadro(900, 330), 90, 1240 + 40 * (1 - p), p); scritta(L, '24 o 30 ore', 142, 540, 1255, p, V, anc='m'); scritta(L, 'a settimana', 76, 540, 1435, e(28.5), R, anc='m')
    elif k == 's3':
        L = clip(k, dt); tit(L, ['Puoi fare domanda se hai'], 70, 225, t, 30.0, V, 700); tit(L, ['tempo indeterminato'], 86, 325, t, 31.4, V); tit(L, ['tempo pieno'], 86, 425, t, 32.9, V); tit(L, ['prova superata'], 86, 525, t, 34.0, V)
    elif k == 'opp':
        L = fondo(t); tit(L, ['Oppure'], 150, 330, t, 35.75); p = e(36.4); metti(L, riquadro(900, 620), 90, 610 + 40 * (1 - p), p)
        tit(L, ['Hai già un part-time', 'che scade nel'], 74, 680, t, 36.7, V); a = e(38.3); scritta(L, '2026', 140, 325, 935, a, R, anc='m'); a = e(39.4); scritta(L, 'o', 80, 540, 975, a, V, anc='m'); scritta(L, '2027', 140, 755, 935, a, R, anc='m')
        tit(L, ['Escluso chi ha un part-time', 'che scade dal 2028 in poi'], 56, 1300, t, 40.0, CH, 700, 1.2); onde(L, t)
    elif k == 's4': L = foto(k, dt, 1.0, 1.10, .8); velo(L, 900, .6); tit(L, ['Solo online'], 150, 240, t, 41.9); tit(L, ['con SPID o CIE'], 104, 425, t, 43.1, CH)
    elif k == 'cal':
        L = fondo(t); tit(L, ["C'è tempo fino a"], 88, 255, t, 45.9); p = e(46.3); y = 430 + 50 * (1 - p); metti(L, riquadro(720, 800, B, 44), 180, y, p); metti(L, riquadro(720, 170, R, 44, False), 180, y, p)
        a = e(46.5); scritta(L, 'GENNAIO 2027', 74, 540, 468, a, anc='m'); scritta(L, 'venerdì', 76, 540, 640, e(46.8), V, 700, 'm'); scritta(L, '22', 430, 540, 660, e(47.2), VS, anc='m'); scritta(L, 'ore 24', 80, 540, 1105, e(48.4), R, anc='m')
        tit(L, ['Codice bando 105047'], 78, 1340, t, 47.4); onde(L, t)
    elif k == 's5':
        L = foto(k, dt, 1.0, 1.08, .9); velo(L, 1100, .55); tit(L, ['3 consigli'], 140, 220, t, 49.75)
        for i, (r, t0) in enumerate(((['Controlla i requisiti', 'che danno punteggio'], 51.0), (['Allega tutti', 'i documenti'], 53.2), (['Conserva la ricevuta', 'e il codice domanda'], 55.8))):
            p = e(t0); y = 450 + i * 205 + 30 * (1 - p); metti(L, riquadro(130, 130, R, 65, False), 80, y, p); scritta(L, str(i + 1), 88, 145, y + 8, p, anc='m')
            for j, x in enumerate(r): scritta(L, x, 68, 250, y - 14 + j * 76, p)
    elif k == 's6': L = clip(k, dt); velo(L, 900, .75); tit(L, ['Hai un dubbio?'], 128, 240, t, 58.8); tit(L, ['Chiedi al tuo delegato', 'prima di inviare'], 80, 420, t, 60.0, CH)
    else:
        L = fondo(t); logo(L, 215, e(63.2)); tit(L, ['Part-time ULSS 6: domande', 'entro il 22 gennaio 2027'], 70, 545, t, 63.4); tit(L, ['Codice bando 105047'], 56, 715, t, 63.6, CH, 700)
        p = e(63.8); metti(L, riquadro(960, 640), 60, 850 + 30 * (1 - p), p)
        for i, (n, x) in enumerate(CONT): a = e(64.0 + i * .12); scritta(L, n, 48, 105, 898 + i * 118, a, VS, 700); scritta(L, x, 56, 975, 892 + i * 118, a, V, anc='r')
        a = e(64.6); scritta(L, 'fp.padova.rovigo@cisl.it', 56, 540, 1385, a, R, anc='m'); onde(L, t)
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
