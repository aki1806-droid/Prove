"""Reel «Quanti arretrati ti spettano?» 9:16, 30 fps. Voce ElevenLabs eleven_v4 (Luca Ward), app vera registrata a 390 px.
   python3 monta.py prepara        clip in fotogrammi (solo in avanti)
   python3 monta.py anteprima t..  fotogrammi di prova in lavoro/
   python3 monta.py                lavoro/muto.mp4  (poi mixa.py)"""
import os, sys, json, glob, math, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a)
W, H, FPS, DUR = 1080, 1920, 30, 46.2
V, VM, VS, R, B, CH = (0, 99, 58), (14, 129, 80), (0, 48, 30), (216, 0, 39), (255, 255, 255), (214, 236, 224)
TAGLI = [(15.33, .30), (15.90, .40)]                      # silenzi aggiunti attorno a «E tu?» (tempo originale, secondi)
nt = lambda t: t + sum(d for a, d in TAGLI if t > a)
S = dict(s1=0, inf=4.55, oss=11.22, tu=15.5, a1=17.2, a2=19.8, a3=21.85, a4=24.1, a5=26.55, b1=28.87, s6=32.05, s7=37.45, fine=40.8)
ORD = list(S); FINE = {k: (S[ORD[i + 1]] if i + 1 < len(ORD) else DUR) for i, k in enumerate(ORD)}
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
_f = {}
def F(px, w=800):
    if (px, w) not in _f:
        f = ImageFont.truetype(P('font', 'next.ttf'), px); f.set_variation_by_axes([w]); _f[px, w] = f
    return _f[px, w]
_d = ImageDraw.Draw(Image.new('L', (1, 1)))
def testo(righe, px, col=B, w=800, inter=1.04, al='c', maxw=960):
    f = F(px, w); h = int(px * inter); im = Image.new('RGBA', (maxw, h * len(righe) + int(px * .3)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, r in enumerate(righe):
        l = d.textlength(r, font=f); assert l <= maxw, (r, l)
        d.text(((maxw - l) / 2 if al == 'c' else 0, i * h), r, font=f, fill=col)
    return im
def metti(L, im, x, y, a=1.0):
    if a <= .01: return
    if a < .995: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    L.paste(im, (int(round(x)), int(round(y))), im)
def titolo(L, im, y, p): metti(L, im, (W - im.width) // 2, y + 30 * (1 - p), p)
# --- fondo: cerchio verde medio, arco bianco e rosso, onde
_c = {}
def cerchio(r):
    k = ('c', r)
    if k not in _c:
        s = 2; n = (2 * r + 120) * s; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n // 2
        d.ellipse([c - r * s, c - r * s, c + r * s, c + r * s], fill=VM)
        q = (r + 34) * s; d.arc([c - q, c - q, c + q, c + q], -80, 62, fill=B, width=22 * s); d.arc([c - q, c - q, c + q, c + q], 100, 190, fill=R, width=22 * s)
        _c[k] = im.resize((n // s, n // s), Image.LANCZOS)
    return _c[k]
def onde(L, t, y0=1700):
    k = 'onde'
    if k not in _c:
        s = 2; w = W + 240; im = Image.new('RGBA', (w * s, 420 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        f = lambda x, o: 70 + o + 46 * math.sin(x / 210 + .6) + 14 * math.sin(x / 95)
        for o, col in ((0, VM), (44, R), (70, B)): d.polygon([(0, 420 * s)] + [(x * s, f(x, o) * s) for x in range(0, w + 1, 4)] + [(w * s, 420 * s)], fill=col)
        _c[k] = im.resize((w, 420), Image.LANCZOS)
    L.paste(_c[k], (int(-120 + 90 * math.sin(t * .55)), y0), _c[k])
def base(): return Image.new('RGB', (W, H), V)
def img(nome, w):
    k = (nome, w)
    if k not in _c: im = Image.open(P('foto', nome + '.webp')).convert('RGBA'); _c[k] = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    return _c[k]
def T(k, *a, **q):
    if k not in _c: _c[k] = testo(*a, **q)
    return _c[k]
# --- clip
def prepara():
    for k in ('s1', 's6', 's7'):
        if not os.path.exists(P('clip', k + '.mp4')): print('manca', k); continue
        o = P('lavoro', k); os.makedirs(o, exist_ok=True); [os.remove(f) for f in glob.glob(o + '/*.png') + glob.glob(o + '/*.jpg')]
        d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', P('clip', k + '.mp4')]).split()[0])
        need = (S['inf'] if k == 's1' else FINE[k] - S[k]); r = min(max(need / d, 1), 1.5) if k == 's1' else 1.5   # s6 e s7: solo la parte iniziale, dove il foglio resta illeggibile e le persone sono cinque
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P('clip', k + '.mp4'), '-vf', f'setpts={r}*PTS,' + ('minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,' if r > 1.2 else 'fps=30,') + f'scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,unsharp=5:5:0.4', '-t', str(2.0 if k == 's7' else need + .1), '-q:v', '2', o + '/%04d.jpg'], check=True)
        print(k, round(d, 2), 'rallentata', round(r, 2), len(glob.glob(o + '/*.jpg')))
def clip(k, dt):
    ff = _c.setdefault('n' + k, sorted(glob.glob(P('lavoro', k, '*.jpg')))); i = int(dt * FPS); im = Image.open(ff[min(i, len(ff) - 1)]).convert('RGB')
    e = dt - len(ff) / FPS
    if e > 0: z = 1 + (.035 if k == 's7' else .02) * e; w, h = W / z, H / z; im = im.resize((W, H), Image.BICUBIC, box=((W - w) / 2, (H - h) / 2, (W + w) / 2, (H + h) / 2))
    return im
def scontorna(im):
    """toglie il fondo verde pieno: solo la zona collegata ai bordi, cosi' i bordini verdi della divisa restano"""
    from scipy import ndimage as nd
    a = np.asarray(im).astype(np.float32); bg = np.median(np.concatenate([a[:250, :60].reshape(-1, 3), a[:250, -60:].reshape(-1, 3)]), 0); d = np.sqrt(((a - bg) ** 2).sum(2))
    lab, n = nd.label(d < 34); vivi = set(np.unique(np.concatenate([lab[0], lab[:, 0], lab[:, -1]]))) - {0}; fondo = np.isin(lab, list(vivi)); fondo = nd.binary_dilation(fondo, iterations=2)
    al = np.where(fondo, np.clip((d - 16) / 34, 0, 1), 1.0); al = nd.gaussian_filter(al, .8)
    m = Image.fromarray(np.uint8(al * 255)); o = im.convert('RGBA'); o.putalpha(m); return o
# --- telefono con la registrazione vera
TW, TY = 858, 470
_m = Image.new('L', (TW * 2, 1540 * 2), 0); ImageDraw.Draw(_m).rounded_rectangle([0, 0, TW * 2, 3300], 92, fill=255); _m = _m.resize((TW, 1540), Image.LANCZOS)
TOC = {k: json.load(open(P('app', k + '.json'))) for k in ('a1', 'a2', 'a3', 'a4', 'a5', 'b1') if os.path.exists(P('app', k + '.json'))}
BOX = {k: json.load(open(P('app', k + '_box.json'))) for k in ('a4', 'a5') if os.path.exists(P('app', k + '_box.json'))}
def telefono(L, k, dt, dy=0):
    ff = _c.setdefault('n' + k, sorted(glob.glob(P('app', k, '*.jpg')))); s = Image.open(ff[min(int(dt * FPS), len(ff) - 1)]).convert('RGBA'); d = ImageDraw.Draw(s, 'RGBA')
    def anello(b, t0, t1):
        p = ease((dt - t0) / .25)
        if dt < t0 or dt > t1: return
        x0, y0, x1, y1 = [v * 2.2 for v in b]; g = 10 * (1 - p); d.rounded_rectangle([x0 - 10 - g, y0 - 8 - g, x1 + 10 + g, y1 + 8 + g], 22, outline=R + (int(255 * p),), width=9)
    if k == 'a4': anello(BOX[k][0], .72, 1.38); anello(BOX[k][1], 1.38, 9)
    if k == 'a5': anello(BOX[k][0], .7, 9)
    for t0, x, y in TOC.get(k, []):
        q = dt - t0
        if -.18 < q < .42:
            o = Image.new('RGBA', s.size, (0, 0, 0, 0)); e = ImageDraw.Draw(o); r = 40 + max(q, 0) * 90; a = int(150 * min(1, (q + .18) / .15) * (1 - max(q, 0) / .42)); x *= 2.2; y *= 2.2
            e.ellipse([x - r, y - r, x + r, y + r], fill=R + (a,), outline=B + (min(255, a + 60),), width=6); s.alpha_composite(o)
    x = (W - TW) // 2; y = TY + dy
    dd = ImageDraw.Draw(L); dd.rounded_rectangle([x - 14, y - 14, x + TW + 14, H + 200], 106, fill=VS); L.paste(s.convert('RGB'), (x, int(y)), _m)
def euro(n): return f'{int(round(n)):,}'.replace(',', '.') + ' €'
def persona(L, nome, chi, v, t, t0, conta):
    dt = t - t0; p = ease(dt / .5); c = cerchio(430); metti(L, c, (W - c.width) / 2, 1230 - c.height / 2)
    im = img(nome, 900); z = 60 * (1 - p); metti(L, im, 90 + (120 * (1 - p)), H - im.height + 130, p); onde(L, t)
    titolo(L, T(nome, [chi], 66), 262, p)
    q = ease((t - conta) / 1.0) if t > conta else 0
    if t > conta - .15: titolo(L, testo([euro(v * q)], 205), 330, ease((t - conta + .15) / .25)); titolo(L, T('lordi', ['lordi (stima)'], 58), 566, ease((t - conta) / .3))
    titolo(L, T('nota', ['Stima a tempo pieno da gennaio 2025,', 'pagamento a febbraio 2027'], 36, CH, 600, 1.2), 650, p)
def velo(L, h=760, forza=.93):
    k = ('velo', h)
    if k not in _c: _c[k] = Image.fromarray(np.uint8(np.repeat((np.clip(1.25 - np.arange(h) / h * 1.25, 0, 1) ** .8 * 255 * forza)[:, None], W, 1)))
    L.paste(Image.new('RGB', (W, h), V), (0, 0), _c[k])
SFOC = None
def scena(t):
    k = [q for q in ORD if S[q] <= t + 1e-6][-1]; dt = t - S[k]; L = base()
    if k == 's1':
        g = ease((t + .25) / .7); r = cerchio(450); m = r.resize((max(2, int(r.width * g)),) * 2, Image.BILINEAR); metti(L, m, W / 2 - m.width / 2, 1200 - m.height / 2)
        metti(L, scontorna(clip('s1', dt)), 0, 105); onde(L, t)
        titolo(L, T('t1', ['Quanti arretrati', 'ti spettano?'], 124), 262, max(.35, ease((t + .3) / .5)))
    elif k == 'inf': persona(L, 'inf', 'Infermiere', 2841, t, S[k], 5.1)
    elif k == 'oss': persona(L, 'oss', 'Operatore socio-sanitario', 2168, t, S[k], 11.65)
    elif k == 'tu':
        c = cerchio(430); z = .75 + .25 * ease(dt / .5); m = c.resize((int(c.width * z),) * 2, Image.BILINEAR); metti(L, m, W / 2 - m.width / 2, 900 - m.height / 2)
        titolo(L, T('etu', ['E tu?'], 330), 700, ease(dt / .3)); onde(L, t)
    elif k in ('a1', 'a2', 'a3', 'a4', 'a5', 'b1'):
        c = cerchio(560); metti(L, c, W / 2 - c.width / 2, 1250 - c.height / 2)
        tit = {'a1': ['Il calcolatore', 'gratuito'], 'a2': ['1. Area', 'e profilo'], 'a3': ['2. I tuoi', 'mesi'], 'a4': ['3. La tua', 'cifra'], 'a5': ['3. La tua', 'cifra'], 'b1': ['Da dove viene', 'ogni euro']}[k]
        tit = [' '.join(tit)]; telefono(L, k, dt, 700 * (1 - ease(dt / .5)) if k == 'a1' else 0)
        titolo(L, T(tit[0], tit, 92 if len(tit[0]) < 20 else 78), 300, 1 if k == 'a5' else ease(dt / .3))
    elif k == 's6':
        im = clip('s6', dt)
        if 'mf' not in _c: m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(0, 640), (520, 560), (640, 1010), (430, 1180), (330, 1230), (0, 1010)], fill=255); ImageDraw.Draw(m).polygon([(230, 1480), (860, 1330), (1000, 1480), (560, 1740), (330, 1740)], fill=255); _c['mf'] = m.filter(ImageFilter.GaussianBlur(45))
        L = Image.composite(im.filter(ImageFilter.GaussianBlur(9)), im, _c['mf']); velo(L); titolo(L, T('t6', ['È una stima,', 'non un cedolino'], 112), 262, ease(dt / .35))
    elif k == 's7':
        L = clip('s7', dt); velo(L, 700); titolo(L, T('t7', ['Compila il modulo,', 'ti arriva via mail'], 102), 262, ease(dt / .35))
    else:
        c = cerchio(345); metti(L, c, W / 2 - c.width / 2, 900 - c.height / 2); p = ease(dt / .4)
        titolo(L, T('link', ['Link nel post'], 138), 285, p)
        l = img('logo', 560); q = ease((dt - .3) / .45); card = Image.new('RGBA', (680, l.height + 110), (0, 0, 0, 0)); ImageDraw.Draw(card).rounded_rectangle([0, 0, 679, card.height - 1], 36, fill=B); card.alpha_composite(l, (60, 55)); metti(L, card, 200, 900 - card.height / 2 + 40 * (1 - q), q)
        titolo(L, T('cisl', ['CISL FP Padova Rovigo'], 74), 1322, q); titolo(L, T('firma', ['Cifre stimate. Firma definitiva', 'del contratto prevista il 4 gennaio 2027'], 38, B, 600, 1.2), 1440, q); onde(L, t)
    sottotitolo(L, t); return L
# --- sottotitoli: (righe, prima parola, ultima parola) sugli indici di parole.json
PAR = json.load(open(P('parole.json')))
SOT = [('Quanti arretrati ti spettano,', 4), ('con il nuovo contratto della sanità?', 6), ('Un infermiere a tempo pieno|da gennaio 2025', 8), ('può arrivare a circa|2.800 euro lordi.', 7), ('Gli operatori socio sanitari,', 4), ('a quasi 2.200.', 3), (None, 2),
       ('Abbiamo preparato|un calcolatore gratuito.', 5), ('Scegli area e profilo.', 4), ('Segni i mesi in cui|hai lavorato.', 7), ('E leggi il lordo,|il netto indicativo', 7), ('e lo stipendio dal 2027.', 5), ('Tocchi un mese,', 3), ('e vedi da dove viene ogni euro.', 7), ('È una stima, non un cedolino.', 6), ('Ma quando il cedolino arriva,', 5), ('sai cosa controllare.', 3), ('Compila il modulo:', 3), ('il calcolatore|ti arriva via mail.', 6), (None, 4)]
SUB = []; i = 0
for s, n in SOT:
    if s: SUB.append((s.split('|'), nt(PAR[i][1]), nt(PAR[i + n - 1][2])))
    i += n
assert i == len(PAR), (i, len(PAR))
def sottotitolo(L, t):
    for j, (r, a, b) in enumerate(SUB):
        f = min([b + .35] + [x[1] - .02 for x in SUB[j + 1:j + 2]] + [v for v in S.values() if v > a + .3])
        if a - .04 <= t < f:
            k = ('sub', j)
            if k not in _c:
                fo = F(54, 700); w = max(_d.textlength(x, font=fo) for x in r); assert w < 960; h = 68 * len(r); im = Image.new('RGBA', (int(w) + 72, h + 44), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], 24, fill=VS + (238,))
                for q, x in enumerate(r): d.text(((im.width - d.textlength(x, font=fo)) / 2, 18 + q * 68), x, font=fo, fill=B)
                _c[k] = im
            im = _c[k]; metti(L, im, (W - im.width) / 2, 1510 - im.height); return
def pezzo(a):
    i, da, a_ = a; o = P('lavoro', f'p{i}.mp4'); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '17', '-pix_fmt', 'yuv420p', '-threads', '2', o], stdin=subprocess.PIPE)
    for n in range(da, a_): p.stdin.write(scena(n / FPS).tobytes())
    p.stdin.close(); p.wait(); return o
if __name__ == '__main__':
    if 'prepara' in sys.argv: prepara()
    elif 'anteprima' in sys.argv:
        for t in map(float, sys.argv[2:]): scena(t).resize((540, 960), Image.LANCZOS).save(P('lavoro', f'ant_{t:05.2f}.jpg'), quality=90)
    else:
        N = int(DUR * FPS); n = os.cpu_count(); st = [round(N * i / (n * 3)) for i in range(n * 3 + 1)]
        with Pool(n) as po: out = po.map(pezzo, [(i, st[i], st[i + 1]) for i in range(n * 3)], 1)
        open(P('lavoro', 'l.txt'), 'w').write(''.join(f"file '{o}'\n" for o in out)); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('lavoro', 'l.txt'), '-c', 'copy', P('lavoro', 'muto.mp4')], check=True); print('fatto', N)
