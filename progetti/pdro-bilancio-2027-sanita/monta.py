"""Legge di bilancio 2027 e sanita pubblica: libro pop-up, voce Luca, 9:16. Clip solo in avanti, poi ferme con zoom lento.
python3 monta.py prepara | anteprima t.. | (niente) = tutto | audio"""
import os, sys, math, re, subprocess
from multiprocessing import Pool
import numpy as np, av
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join('/dev/shm/bil' if a[0] == 'lavoro' else Q, *a)
FMT = '16x9' if '16x9' in sys.argv else '9x16'; O = FMT == '16x9'; W, H = (1920, 1080) if O else (1080, 1920); FPS = 30
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(max(x, 0), 1))
V, VS, R, CARTA, FONDO = (0, 99, 59), (0, 58, 36), (200, 10, 44), (246, 239, 222), (18, 48, 33)
# --- voce: capitolo, durata, pausa prima (un file per capitolo: voce/vN.mp3)
VO = [('1', 10.14, 1.2), ('2', 17.74, 1.1), ('3', 11.68, 1.1), ('4', 12.85, 1.1), ('5', 10.71, 1.1), ('6', 15.26, 1.1), ('7', 14.86, 1.1), ('8', 21.58, 1.4), ('9', 12.85, 1.2)]
A, VOCE, _t = {}, [], 0
for n, dd, p in VO: _t += p; A[n] = _t; VOCE.append((int(n), 0, dd, _t)); _t += dd
z = T = lambda n, x: round(A[n] + x, 2)
FINE = round(_t + 7.0); DISS, PAG = .7, .95
S = lambda t, **k: dict(t=round(t, 2), **k)
SC = [S(0, clip='s1', z=(1, 1.02)), S(T('1', 6.0) - .3, img='s2', z=(1.3, 1.48), c=(.5, .72)),
      S(T('2', 0) - .95, clip='s3', z=(1, 1.04), pag=1), S(T('2', 11.1) - .4, img='u3', z=(1.12, 1.26), c=(.66, .52)),
      S(T('3', 0) - .95, clip='s4', z=(1, 1.03), pag=1), S(T('3', 8.2) - .4, img='s4', z=(1.35, 1.5), c=(.42, .60)),
      S(T('4', 0) - .95, clip='s5', z=(1, 1.04), pag=1), S(T('4', 10.5) - .4, img='s5', z=(1.55, 1.68), c=(.80, .58)),
      S(T('5', 0) - .95, clip='s6', z=(1, 1.03), pag=1), S(T('5', 7.8) - .4, img='s6', z=(1.35, 1.45), c=(.42, .60)),
      S(T('6', 0) - .95, clip='s7', z=(1, 1.04), pag=1), S(T('6', 10.5) - .4, img='s7', z=(1.4, 1.55), c=(.5, .50)),
      S(T('7', 0) - .95, clip='s8', z=(1, 1.03), pag=1), S(T('7', 6.2) - .4, img='s8', z=(1.45, 1.6), c=(.25, .58)), S(T('7', 12.3) - .4, img='u8', z=(1.02, 1.14), c=(.66, .48)),
      S(T('8', 0) - 1.1, clip='s9', z=(1, 1.05), pag=1), S(T('8', 11.7) - .4, img='u9', z=(1.12, 1.22), c=(.72, .50)), S(T('8', 18.1) - .4, img='u9', z=(1.3, 1.38), c=(.26, .58)),
      S(T('9', 0) - 1.0, clip='s10', z=(1, 1.06), pag=1)]
# --- testi su strisce di carta
G = lambda da, a, *r, **k: dict(da=da, a=a, r=r, **k)
def comma(n, x, a): return G(z(n, .9), z(n, a), (z(n, 1.0), x, 40, 'c'), basso=1, fondo=1800)
GR = [G(.5, z('1', 5.6), (.6, 'Legge di bilancio 2027', 104, 'v'), (z('1', 4.2), 'Se lavori nella sanità pubblica', 66, 'c')),
      G(z('1', 6.0), z('1', 10.0), (z('1', 6.3), 'Le cose che ti toccano davvero', 66, 'c'), (z('1', 7.7), 'Sono sette', 120, 'r')),
      G(z('2', 0), z('2', 10.9), (z('2', .1), '1. Salario accessorio', 92, 'v'), (z('2', 4.2), 'Tasse al 15% su 800 euro', 80, 'c'), (z('2', 7.8), 'Reddito fino a 50.000 euro', 58, 'c')),
      G(z('2', 11.1), z('2', 17.8), (z('2', 11.2), 'Risparmi da 64 a 144 euro l’anno', 80, 'c'), (z('2', 15.5), 'È una conferma, non un aumento', 62, 'r')), comma('2', 'Comma 291', 17.8),
      G(z('3', 0), z('3', 7.9), (z('3', .1), '2. Pronto soccorso', 92, 'v'), (z('3', 4.7), '+266 milioni l’anno', 104, 'c'), (z('3', 5.2), 'per l’indennità del comparto', 58, 'c')),
      G(z('3', 8.1), z('3', 11.8), (z('3', 8.2), 'Quanto a testa?', 80, 'c'), (z('3', 10.0), 'Lo decidono i contratti', 72, 'r')), comma('3', 'Comma 347', 11.8),
      G(z('4', 0), z('4', 8.2), (z('4', .1), '3. Prestazioni aggiuntive', 92, 'v'), (z('4', 4.3), 'Fino a +87 milioni nel 2027', 84, 'c'), (z('4', 5.9), 'per il personale sanitario del comparto', 54, 'c')),
      G(z('4', 8.4), z('4', 12.9), (z('4', 8.45), 'Le Regioni possono, non devono', 72, 'r'), (z('4', 10.7), 'I riposi non si toccano', 80, 'c')), comma('4', 'Comma 345', 12.9),
      G(z('5', 0), z('5', 10.8), (z('5', .1), '4. Precari', 92, 'v'), (z('5', 2.0), 'Stabilizzazioni e concorsi riservati', 64, 'c'), (z('5', 5.4), 'Fino al 31 dicembre 2027', 84, 'r'), (z('5', 8.8), 'Anche per gli operatori socio sanitari', 56, 'c')), comma('5', 'Comma 356', 10.8),
      G(z('6', 0), z('6', 5.7), (z('6', .1), '5. Famiglia', 92, 'v'), (z('6', 2.2), 'Congedo parentale all’80%', 80, 'c'), (z('6', 4.9), 'Più lungo', 72, 'r')),
      G(z('6', 5.8), z('6', 10.4), (z('6', 5.9), 'Primo figlio: +1 mese', 76, 'c'), (z('6', 7.8), 'Secondo figlio: +2 mesi', 76, 'c'), (z('6', 9.2), 'Dal terzo: +3 mesi', 76, 'c')),
      G(z('6', 10.5), z('6', 15.4), (z('6', 10.6), 'Se la maternità finisce', 66, 'c'), (z('6', 12.6), 'dopo il 31 dicembre 2026', 80, 'r')), comma('6', 'Comma 267', 15.4),
      G(z('7', 0), z('7', 6.1), (z('7', .1), '6. Liquidazione', 92, 'v'), (z('7', 2.6), 'Pensione per limiti di età', 66, 'c'), (z('7', 4.5), 'Si aspetta sempre meno', 72, 'c')),
      G(z('7', 6.2), z('7', 12.2), (z('7', 6.4), '2027: 9 mesi', 88, 'c'), (z('7', 8.6), '2028: 6 mesi', 88, 'c'), (z('7', 10.3), '2029: 3 mesi', 88, 'c')),
      G(z('7', 12.4), z('7', 15.0), (z('7', 12.5), 'Dal 2030', 84, 'c'), (z('7', 13.1), 'Nessuna attesa', 116, 'v')), comma('7', 'Comma 207', 15.0),
      G(z('8', .6), z('8', 5.4), (z('8', .7), '7. Quella che non ci piace', 88, 'r'), (z('8', 3.2), 'Mensa e buoni pasto', 88, 'c')),
      G(z('8', 5.5), z('8', 11.6), (z('8', 5.6), 'Dal 1° marzo 2027', 92, 'r'), (z('8', 6.4), 'Non valgono più le regole dei contratti', 58, 'c'), (z('8', 8.8), 'Decide ogni azienda', 80, 'c')),
      G(z('8', 11.7), z('8', 18.0), (z('8', 11.8), 'I buoni pasto non spariscono da soli', 60, 'c'), (z('8', 14.3), 'Ma un diritto del contratto', 72, 'c'), (z('8', 16.1), 'diventa una scelta dell’azienda', 72, 'r')),
      G(z('8', 18.1), z('8', 21.6), (z('8', 18.3), 'CISL FP:', 72, 'v'), (z('8', 20.0), '«Invasione di campo»', 104, 'r')), comma('8', 'Comma 340', 21.6),
      G(z('9', .2), z('9', 3.5), (z('9', 1.8), 'Conta chi si siede\na quel tavolo', 104, 'v')),
      G(z('9', 3.7), z('9', 8.0), (z('9', 4.6), 'Busta paga', 76, 'c'), (z('9', 5.7), 'Contratto a termine', 76, 'c'), (z('9', 7.1), 'Mensa', 76, 'c')),
      G(z('9', 8.9), 1e9, (z('9', 9.0), '', 0, 'logo'), (z('9', 10.7), 'Al tuo fianco, ogni giorno', 76, 'v')),
      G(z('9', 8.0), 1e9, (z('9', 8.0), 'AOUP: Achille 391 127 1018\nGiovanna 389 928 5301', 46, 'c'), (z('9', 8.3), 'ULSS 6: Fabio Turato 335 686 5715\nBrenda Bergo 339 313 5967\nEmiliano Bedon 346 743 0752\nAlessandro Piovan 335 746 9671', 46, 'c'),
        (z('9', 8.6), 'ULSS 5: Carlo Cogo 335 109 9506', 46, 'c'), (z('9', 8.9), 'IOV: Fabio Turato 335 686 5715', 46, 'c'), (z('9', 9.2), 'fp.padova.rovigo@cisl.it', 50, 'v'), (z('9', 13.0), 'Fonte: legge 30 dicembre 2026, n. 242, articolo 1', 34, 'c'), basso=1, fondo=1870)]
_c = {}
def F(k, px):
    if (k, px) not in _c:
        f = P('font', {'x': 'BarlowCondensed-Bold.ttf', 'n': 'Barlow-SemiBold.ttf', 't': 'CormorantGaramond-Italic[wght].ttf'}[k]); _c[k, px] = ImageFont.truetype(f, px)
        if k == 't': _c[k, px].set_variation_by_axes([600])
    return _c[k, px]
def grana(w, h, s=5):
    r = np.random.default_rng(w * 7 + h); n = r.normal(0, s, (h, w)); m = np.asarray(Image.fromarray(np.uint8(r.random((h // 6 + 2, w // 6 + 2)) * 255)).resize((w, h), Image.BICUBIC), float); return (n + (m - 128) / 22)[..., None]
MAXW = 980
def striscia(t, px, st):
    k = ('s', t, px, st)
    if k in _c: return _c[k]
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    if st == 'logo':
        l = Image.open(P('logo.png')).convert('RGBA'); w = 430; l = l.resize((w, round(l.height * w / l.width)), Image.LANCZOS); w2, h2 = w + 90, l.height + 60; col = (255, 255, 255)
    else:
        rr = t.split('\n'); f = F('t' if st == 'titolo' else 'n' if st == 'nota' else 'x', px)
        while max(d0.textlength(x, font=f) for x in rr) > MAXW - (70 if st not in ('titolo', 'nota') else 0): px -= 2; f = F('t' if st == 'titolo' else 'n' if st == 'nota' else 'x', px)
        lh = int(px * (.92 if st == 'titolo' else 1.12)); tw = int(max(d0.textlength(x, font=f) for x in rr))
        if st in ('titolo', 'nota'):
            im = Image.new('RGBA', (tw + 80, lh * len(rr) + 90), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            for j, x in enumerate(rr): d.text((40, 30 + j * lh), x, font=f, fill=CARTA)
            o = Image.new('RGBA', im.size, (6, 24, 15, 0)); o.putalpha(im.getchannel('A').filter(ImageFilter.GaussianBlur(12)).point(lambda v: min(255, int(v * 1.9)))); o.alpha_composite(im); _c[k] = o, 34; return _c[k]
        w2, h2 = tw + 64, lh * len(rr) + int(px * .30); col = {'v': V, 'r': R}.get(st, CARTA)
    M = 34; r = np.random.default_rng(len(t) * 31 + px); im = Image.new('RGBA', (w2 + 2 * M, h2 + 2 * M), (0, 0, 0, 0)); ma = Image.new('L', im.size); n = max(6, w2 // 26)
    su = [(M + w2 * i / n, M + r.uniform(-2.2, 2.2)) for i in range(n + 1)]; giu = [(M + w2 * i / n, M + h2 + r.uniform(-2.2, 2.2)) for i in range(n, -1, -1)]; ImageDraw.Draw(ma).polygon(su + giu, fill=255); ma = ma.filter(ImageFilter.GaussianBlur(.7))
    om = Image.new('L', im.size); om.paste(ma, (5, 9)); om = om.filter(ImageFilter.GaussianBlur(10)).point(lambda v: int(v * .55)); im = Image.new('RGBA', im.size, (0, 14, 8, 0)); im.putalpha(om)
    c = Image.fromarray(np.uint8(np.clip(np.float32(np.full((im.height, im.width, 3), col)) + grana(im.width, im.height, 3.5), 0, 255))).convert('RGBA'); c.putalpha(ma); im.alpha_composite(c); d = ImageDraw.Draw(im)
    if st == 'logo': im.alpha_composite(l, (M + 45, M + 30))
    else:
        ink = (255, 255, 255) if st in 'vr' else VS
        for j, x in enumerate(rr): d.text((M + 32, M + int(px * .10) + j * lh), x, font=f, fill=ink)
    _c[k] = im, M; return _c[k]
K = 1.12 if O else 1                                     # corpi piu' grandi in orizzontale
def testi(L, t):
    for g in GR:
        if not g['da'] - .1 <= t < g['a'] + .4: continue
        E = [(x, striscia(x[1], int(x[2] * K), x[3])) for x in g['r']]; gap = 14
        if g.get('griglia'):
            righe, riga, w = [], [], 0
            for e in E:
                q = e[1][0].width - 2 * e[1][1]
                if riga and w + q > 900: righe.append(riga); riga, w = [], 0
                riga.append(e); w += q + 24
            righe.append(riga)
        else: righe = [[e] for e in E]
        hh = [max(e[1][0].height - 2 * e[1][1] for e in r) for r in righe]; tot = sum(hh) + gap * (len(hh) - 1)
        if O:
            alto = [h for h in GR if h is not g and h.get('basso') != g.get('basso') and h['da'] < g['a'] and g['da'] < h['a']]
            y = (H - tot) / 2 if not alto else (H / 2 + 50 if g.get('basso') else H / 2 - 20 - tot)
        else: y = g.get('fondo', 1735) - tot if g.get('basso') else 130
        n = 0
        for r, h in zip(righe, hh):
            x = 110 if O else (W - sum(e[1][0].width - 2 * e[1][1] for e in r) - 24 * (len(r) - 1)) / 2
            for e, (im, M) in r:
                n += 1; p = ease((t - e[0]) / .45) * ease((g['a'] + .35 - t) / .35)
                if p > .01:
                    c = im; rot = (0 if e[3] in ('titolo', 'nota', 'logo') else (-.9, .7, -.5, .8, -.7)[n % 5]) + 3.5 * (1 - ease((t - e[0]) / .6)) * (e[3] not in ('titolo', 'nota'))
                    if e[3] == 'barrato' and t > e[4]:
                        c = im.copy(); q = ease((t - e[4]) / .4); ImageDraw.Draw(c).line((M + 10, c.height * .56, M + 10 + (c.width - 2 * M - 20) * q, c.height * .46), fill=R, width=13)
                    if abs(rot) > .05: c = c.rotate(rot, Image.BICUBIC)
                    if p < .995: c = c.copy(); c.putalpha(c.getchannel('A').point(lambda v: int(v * p)))
                    L.paste(c, (int(x - M), int(y - M + 34 * (1 - ease((t - e[0]) / .5)))), c)
                x += im.width - 2 * M + 24
            y += h + gap
_r = {}
fine = lambda i: SC[i + 1]['t'] if i + 1 < len(SC) else FINE
def cmd(i):
    c = SC[i]; f = P('clip', c['clip'] + '.mp4'); need = fine(i) - c['t'] + PAG; r = c.get('r') or min(max(need / 5.0, 1), 1.5)
    run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f'setpts={r}*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,unsharp=5:5:0.4', '-t', str(need + .1), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-g', '15', '-threads', '1', P('lavoro', f'c{i}.mp4')])
def scena(i, t):
    c = SC[i]; dt = max(0, t - c['t']); u = dt / (fine(i) + PAG - c['t'])
    if 'clip' in c:
        n = int(dt * FPS); r = _r.get(i)
        if r is None or n < r[1]: r = _r[i] = [av.open(P('lavoro', f'c{i}.mp4')).decode(video=0), -1, None]
        while r[1] < n:
            try: r[2] = next(r[0]).to_image(); r[1] += 1
            except StopIteration: break
        im = r[2]
    else:
        if i not in _r: _r[i] = Image.open(P('img', c['img'] + '.png')).convert('RGB')
        im = _r[i]
    z0, z1 = c['z']; zz = z0 + (z1 - z0) * u; cx, cy = c.get('c', (.5, .5)); pw = 900 if O else W; w = min(im.width, im.height * pw / H) / zz; h = w * H / pw
    if O and 'c' not in c: cy = .52
    x = max(min(im.width * cx - w / 2, im.width - w), 0); y = max(min(im.height * cy - h / 2, im.height - h), 0)
    return im.resize((pw, H), Image.BICUBIC, box=(x, y, min(x + w, im.width), min(y + h, im.height)))
def lato(t):
    """16:9: 1 = quadro a destra con le scritte a sinistra, 0 = quadro al centro"""
    if 'iv' not in _c:
        I = []
        for g in sorted(GR, key=lambda g: g['da']):
            if I and g['da'] - I[-1][1] < 3.2: I[-1][1] = max(I[-1][1], g['a'])
            else: I.append([g['da'], g['a']])
        I[0][0] = -9; _c['iv'] = I
    return max(ease((t - a + 1.0) / 1.0) * ease((b + 1.1 - t) / 1.0) for a, b in _c['iv'])
def pagina(a, b, q):
    """gira la pagina da destra a sinistra: a sinistra la scena vecchia, in mezzo il foglio curvo, a destra la nuova"""
    p = ease(q); w = 60 + 900 * math.sin(math.pi * p) ** .8; e = W + 130 - (W + 330) * p
    if 'uu' not in _c: _c['uu'] = (np.arange(W)[None, :] + 170 * (np.arange(H)[:, None] / H - .5)).astype(np.float32); _c['gr'] = grana(W, H, 3).astype(np.float32)
    u = _c['uu']; A_, B_ = np.asarray(a, np.float32), np.asarray(b, np.float32); k = np.clip((u - (e - w)) / w, 0, 1)
    f = np.float32([246, 234, 208]) * (.50 + .50 * np.sin(np.pi * (.10 + .55 * k ** 1.3)) - .28 * np.clip((k - .88) / .12, 0, 1) ** 2)[..., None] + _c['gr']
    oa = 1 - .55 * np.exp(-np.clip(e - w - u, 0, None) / 60); ob = 1 - .6 * np.exp(-np.clip(u - e, 0, None) / 90)
    o = np.where((u < e - w)[..., None], A_ * oa[..., None], np.where((u > e)[..., None], B_ * ob[..., None], f))
    return Image.fromarray(np.uint8(np.clip(o, 0, 255)))
def fr(t):
    i = max(j for j, c in enumerate(SC) if c['t'] <= t + 1e-6); L = scena(i, t); d = t - SC[i]['t']
    if i and SC[i].get('pag'):
        if d < PAG: L = pagina(scena(i - 1, t), L, d / PAG)
    elif i and d < DISS: L = Image.blend(scena(i - 1, t), L, ease(d / DISS))
    if O:
        if 'fo' not in _c:
            g = np.linspace(1.25, .8, H)[:, None, None]; _c['fo'] = Image.fromarray(np.uint8(np.clip(np.float32(np.full((H, W, 3), FONDO)) * g + grana(W, H, 3), 0, 255))); m = np.clip(np.arange(900) / 230, 0, 1); _c['sf'] = m * m * (3 - 2 * m)
        q = lato(t); m = _c['sf']; m = m * (q + (1 - q) * m[::-1]); B = _c['fo'].copy(); B.paste(L, (round(510 + 510 * q), 0), Image.fromarray(np.uint8(np.repeat(m[None] * 255, H, 0)))); L = B
    testi(L, t); b = ease(t / .8) * ease((FINE - t) / 1.0)
    return L if b > .999 else Image.blend(Image.new('RGB', (W, H), (8, 24, 16)), L, b)
def pezzo(a):
    i, da, b = a; o = P('lavoro', f'p_{FMT}_{i}.mp4'); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-threads', '1', o], stdin=subprocess.PIPE)
    for n in range(da, b): p.stdin.write(fr(n / FPS).tobytes())
    p.stdin.close(); assert p.wait() == 0; _r.clear(); return o
def run(c): subprocess.run(c, check=True)
def fruscio():
    from scipy.signal import butter, sosfilt
    import wave
    sr = 48000; x = np.zeros(int(sr * FINE)); r = np.random.default_rng(3)
    for c in SC:
        if not c.get('pag'): continue
        n = int(sr * 1.0); q = np.arange(n) / n; y = sosfilt(butter(2, [900, 7500], 'band', fs=sr, output='sos'), r.normal(0, 1, n)) * (np.exp(-((q - .38) / .17) ** 2) + .5 * np.exp(-((q - .82) / .045) ** 2)) * (1 + .5 * np.sin(2 * np.pi * 23 * q + 5 * q * q))
        k = int(sr * c['t']); x[k:k + n] += y * (.075 if c['clip'] != 's9' else .13)
    o = P('lavoro', 'fruscio.wav'); f = wave.open(o, 'wb'); f.setnchannels(1); f.setsampwidth(2); f.setframerate(sr); f.writeframes(np.int16(np.clip(x, -1, 1) * 32767).tobytes()); f.close(); return o
def audio():
    mu = P('lavoro', f'muto_{FMT}.mp4'); f = []
    for j, (g, a, b, q) in enumerate(VOCE): f.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b - a - .1}:d=0.1,adelay={int(q * 1000)}:all=1[b{j}]')
    n = len(VOCE); f.append(''.join(f'[b{j}]' for j in range(n)) + f'amix=inputs={n}:normalize=0:duration=longest,loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,apad,atrim=0:{FINE},asplit[v][sc]')
    f.append(f"[9:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{FINE},volume=0.26,afade=t=in:d=1,afade=t=out:st={FINE - 3}:d=3[m0]"); f.append('[m0][sc]sidechaincompress=threshold=0.02:ratio=4:attack=100:release=900[m]'); f.append('[11:a]aformat=channel_layouts=stereo[fx];[v][m][fx]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.8:level=disabled[o]')
    o = P('output', 'Video_legge_bilancio_2027_sanita.mp4'); I = sum((['-i', P('voce', f'v{j}.mp3')] for j in range(1, 10)), [])
    run(['ffmpeg', '-v', 'error', '-y', *I, '-i', '/dev/shm/bil/m2.wav', '-i', mu, '-i', fruscio(), '-filter_complex', ';'.join(f), '-map', '10:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-t', str(FINE), o])
    r = subprocess.run(['ffmpeg', '-i', o, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(o, os.path.getsize(o) // 10**6, 'MB', re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1], re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1])
if __name__ == '__main__':
    a = sys.argv[1:]
    if 'prepara' in a:
        with Pool(4) as p: p.map(cmd, [i for i, c in enumerate(SC) if 'clip' in c and not os.path.exists(P('lavoro', f'c{i}.mp4'))], 1)
        print('durata', FINE, [(i, c['t']) for i, c in enumerate(SC)])
    elif 'anteprima' in a:
        for t in map(float, a[a.index('anteprima') + 1:]): im = fr(t); im.resize((im.width // 3, im.height // 3), Image.LANCZOS).save(P('lavoro', f'a_{FMT}_{t:06.2f}.jpg'), quality=88)
    elif 'audio' in a: audio()
    else:
        N = int(FINE * FPS); k = 32; st = [round(N * i / k) for i in range(k + 1)]
        with Pool(4) as p: out = p.map(pezzo, [(i, st[i], st[i + 1]) for i in range(k)], 1)
        open(P('lavoro', f'l_{FMT}.txt'), 'w').write(''.join(f"file '{o}'\n" for o in out)); run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('lavoro', f'l_{FMT}.txt'), '-c', 'copy', P('lavoro', f'muto_{FMT}.mp4')])
