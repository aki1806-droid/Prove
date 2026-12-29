"""«Una goccia d'inchiostro» (colpa grave, enti locali), voce Luca, 9:16 e 16:9. Clip solo in avanti, poi ferme con zoom lento.
python3 monta.py prepara | 9x16|16x9 anteprima t.. | 9x16|16x9 | audio 9x16|16x9
img/ clip/ lavoro/ output/ in /dev/shm: si riscaricano con ../strumenti/scarica_gen.py da generazioni.json."""
import os, sys, math, re, subprocess
from multiprocessing import Pool
import numpy as np, av
from PIL import Image, ImageDraw, ImageFont, ImageFilter
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a)
FMT = '16x9' if '16x9' in sys.argv else '9x16'; O = FMT == '16x9'; W, H = (1920, 1080) if O else (1080, 1920); FPS = 30
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(max(x, 0), 1))
V, VS, R, CARTA, FONDO = (0, 99, 59), (0, 58, 36), (200, 10, 44), (246, 239, 222), (18, 48, 33)
# --- voce: capitolo, file, da, a, pausa prima
VO = [('1', 0, 0, 14.75, .9), ('2', 0, 15.6, 30.95, .9), ('3', 2, 0, 13.35, 1.0), ('4', 2, 14.2, 28.25, .9), ('5', 0, 60.4, 75.3, 1.1),
      ('6', 1, 0, 10.85, 1.0), ('7', 1, 11.7, 26.55, 1.0), ('8', 3, 0, 15.75, 1.0), ('9', 1, 42.2, 59.5, 1.0), ('10', 1, 60.42, 70.45, 1.2)]
A, VOCE, _t = {}, [], 0
for n, g, a, b, p in VO: _t += p; A[n] = (a, _t); VOCE.append((g, a, b, _t)); _t += b - a
T = lambda n, x: round(A[n][1] + x - A[n][0], 2)      # x = secondi nel grezzo
FINE = round(_t + 6.6); DISS = .7
S = lambda t, **k: dict(t=round(t, 2), **k)
SC = [S(0, clip='s1', z=(1, 1.04)), S(T('1', 9.0) - .4, img='s3', z=(1.5, 1.62), c=(.6, .42)), S(T('1', 11.18) - .7, clip='s2', r=1.3, z=(1, 1.03)),
      S(T('2', 15.6) - .5, clip='s3', z=(1, 1.03)), S(T('2', 23.96) - .5, img='s3', z=(1.85, 2.0), c=(.6, .40)),
      S(T('3', 0) - .6, clip='s4', z=(1, 1.05)), S(T('4', 14.2) - .5, img='s4', z=(1.12, 1.25), c=(.6, .5)), S(T('4', 20.9) - .4, clip='s5', z=(1, 1.03)),
      S(T('5', 60.4) - .6, clip='s6', r=1.5, z=(1, 1.02)), S(T('5', 71.5) - .4, img='s6', z=(1.75, 1.95), c=(.80, .36)),
      S(T('6', 0) - .6, clip='s7', z=(1, 1.05)), S(T('7', 11.7) - .6, clip='s8', z=(1, 1.04)), S(T('7', 20.3) - .4, img='s8', z=(1.3, 1.45), c=(.35, .3)), S(T('7', 24.32) - .5, clip='s2', r=1.0, z=(1.05, 1.08)),
      S(T('8', 0) - .6, clip='s9', z=(1, 1.05)), S(T('9', 42.2) - .6, clip='s10', r=1.0, dur=2.4, z=(1, 1)), S(T('9', 44.36) - .3, img='s10', z=(1.35, 1.45), c=(.5, .33)),
      S(T('9', 48.8) - .3, img='s10', z=(1.35, 1.45), c=(.52, .48)), S(T('9', 54.72) - .3, img='s10', z=(1.35, 1.45), c=(.5, .72)), S(T('10', 60.42) - .7, clip='s11', z=(1, 1.03))]
# --- testi su strisce di carta: gruppi (da, a, [strisce]); striscia = (quando, testo, corpo, stile, [barra])
G = lambda da, a, *r, **k: dict(da=da, a=a, r=r, **k)
z = lambda n, x: T(n, x)
GR = [G(.5, z('1', 3.9), (.5, 'Una goccia\nd’inchiostro', 170, 'titolo'), (1.5, 'Colpa grave: che cosa sapere\nse lavori in un ente locale', 52, 'c')),
      G(z('1', 4.3), z('1', 8.9), (z('1', 4.35), 'Determine', 74, 'c'), (z('1', 5.2), 'Impegni di spesa', 74, 'v'), (z('1', 6.4), 'Gare', 74, 'c'), (z('1', 6.95), 'Tributi', 74, 'v'), (z('1', 7.7), 'Certificati', 74, 'c'), griglia=1),
      G(z('2', 23.9), z('2', 31.2), (z('2', 23.95), 'Non ogni errore è colpa grave', 72, 'v'), (z('2', 27.3), 'Violazione manifesta delle norme', 62, 'c'), (z('2', 29.5), 'Fatti travisati', 62, 'c')),
      G(z('3', 2.0), z('3', 13.6), (z('3', 2.05), 'Davanti alla Corte dei conti', 56, 'v'), (z('3', 6.0), 'Massimo il 30% del danno', 80, 'c'), (z('3', 9.1), 'Mai oltre 2 annualità lorde', 80, 'c'), (z('3', 11.85), 'Vale la cifra più bassa', 56, 'r')),
      G(z('4', 15.2), z('4', 20.6), (z('4', 15.3), 'Danno: 100.000 €', 92, 'c'), (z('4', 17.4), 'Corte dei conti: massimo 30.000 €', 62, 'v'), (z('4', 18.2), 'Con stipendio lordo annuo da 15.000 € in su', 42, 'c')),
      G(z('4', 21.3), z('4', 28.7), (z('4', 21.6), 'E gli altri 70.000 €?', 84, 'r'), (z('4', 24.6), 'Giudice civile: nessun tetto', 66, 'c'), basso=1, fondo=1850),
      G(z('5', 60.9), z('5', 71.0), (z('5', 61.0), 'Negli enti locali', 56, 'v'), (z('5', 68.7), 'Chi governa: buona fede presunta', 66, 'c'), (z('5', 69.6), 'Fino a prova contraria e salvo il dolo', 44, 'c')),
      G(z('5', 72.4), z('5', 75.9), (z('5', 72.5), 'Chi prepara l’atto:\npresunzione non scritta', 74, 'r')),
      G(z('6', 3.9), z('6', 11.2), (z('6', 5.0), '5 anni dal fatto', 104, 'v'), (z('6', 6.6), 'Anche se il danno si scopre dopo', 58, 'c'), (z('6', 8.6), 'Salvo occultamento doloso', 44, 'c')),
      G(z('7', 13.4), z('7', 20.0), (z('7', 14.2), '1° gennaio 2027', 84, 'barrato', z('7', 17.9)), (z('7', 18.3), '1° gennaio 2028', 104, 'v'), (z('7', 18.7), 'Decreto approvato dal Governo il 22/12/2026', 42, 'c')),
      G(z('7', 21.6), z('7', 24.0), (z('7', 21.7), 'Rinviato l’obbligo', 84, 'c'), (z('7', 23.0), 'Non il rischio', 104, 'r')),
      G(z('8', 1.3), z('8', 16.1), (z('8', 1.4), 'Polizza base CISL FP, in tessera', 54, 'v'), (z('8', 4.3), '300.000 € per ogni iscritto', 84, 'c')),
      G(z('8', 6.3), z('8', 16.1), (z('8', 6.4), 'Senza franchigia', 52, 'c'), (z('8', 7.6), 'Senza massimale aggregato', 52, 'c'), (z('8', 12.0), 'Vale anche davanti al giudice civile', 52, 'c'), (z('8', 13.8), 'Retroattività: 10 anni', 68, 'v'), basso=1),
      G(z('9', 42.3), z('9', 44.3), (z('9', 42.3), 'Tre gesti, da oggi', 104, 'v')),
      G(z('9', 44.4), z('9', 48.7), (z('9', 44.45), '1. Chiedi un parere scritto', 80, 'c')),
      G(z('9', 48.8), z('9', 54.6), (z('9', 48.9), '2. Testo completo\ne certificato a tuo nome', 80, 'c')),
      G(z('9', 54.7), z('9', 60.0), (z('9', 54.8), '3. Copertura attiva? Controlla', 80, 'c'), (z('9', 56.2), 'Area riservata: mag.fpcisl.it', 52, 'v')),
      G(z('10', 67.0), 1e9, (z('10', 67.05), '', 0, 'logo'), (z('10', 69.2), 'Accanto a chi firma', 92, 'v')),
      G(z('10', 70.6), 1e9, (z('10', 70.7), 'Per qualsiasi dubbio contatta\nil tuo delegato di riferimento', 46, 'c'), (z('10', 71.2), 'fp.padova.rovigo@cisl.it', 52, 'v'), (z('10', 71.7), 'Legge 7 gennaio 2026, n. 1 · Condizioni: mag.fpcisl.it', 38, 'c'), basso=1)]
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
        else: y = g.get('fondo', 1735) - tot if g.get('basso') else (90 if g['da'] < 1 else 150)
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
    c = SC[i]; f = P('clip', c['clip'] + '.mp4'); need = fine(i) - c['t'] + DISS; r = c.get('r') or min(max(need / 5.0, 1), 1.5)
    run(['ffmpeg', '-v', 'error', '-y', '-i', f, '-vf', f'setpts={r}*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale=1080:1920:flags=lanczos:force_original_aspect_ratio=increase,crop=1080:1920,unsharp=5:5:0.4', '-t', str(need + .1), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '15', '-g', '15', '-threads', '1', P('lavoro', f'c{i}.mp4')])
def scena(i, t):
    c = SC[i]; dt = max(0, t - c['t']); u = dt / (fine(i) + DISS - c['t'])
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
    z0, z1 = c['z']; zz = z0 + (z1 - z0) * u; cx, cy = c.get('c', (.5, .5)); pw = 900 if O else W; w = im.width / zz; h = w * H / pw
    if O and 'c' not in c: cy = .52
    x = min(max(im.width * cx - w / 2, 0), im.width - w); y = min(max(im.height * cy - h / 2, 0), im.height - h)
    return im.resize((pw, H), Image.BICUBIC, box=(x, y, x + w, y + h))
def lato(t):
    """16:9: 1 = quadro a destra con le scritte a sinistra, 0 = quadro al centro"""
    if 'iv' not in _c:
        I = []
        for g in sorted(GR, key=lambda g: g['da']):
            if I and g['da'] - I[-1][1] < 3.2: I[-1][1] = max(I[-1][1], g['a'])
            else: I.append([g['da'], g['a']])
        I[0][0] = -9; _c['iv'] = I
    return max(ease((t - a + 1.0) / 1.0) * ease((b + 1.1 - t) / 1.0) for a, b in _c['iv'])
def fr(t):
    i = max(j for j, c in enumerate(SC) if c['t'] <= t + 1e-6); L = scena(i, t); d = t - SC[i]['t']
    if i and d < DISS: L = Image.blend(scena(i - 1, t), L, ease(d / DISS))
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
def audio():
    mu = P('lavoro', f'muto_{FMT}.mp4'); f = []
    for j, (g, a, b, q) in enumerate(VOCE): f.append(f'[{g}:a]aresample=48000,aformat=channel_layouts=stereo,volume={(1, .93, .92, .9)[g]},atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b - a - .1}:d=0.1,adelay={int(q * 1000)}:all=1[b{j}]')
    # goccia: un «plop» sintetico quando tocca la carta (due volte)
    pl = [SC[2]['t'] + 2.75 * 1.3, SC[13]['t'] + 2.75]
    for j, q in enumerate(pl): f.append(f"aevalsrc='0.5*exp(-22*t)*sin(2*PI*(260*t+1500*t*t))|0.5*exp(-22*t)*sin(2*PI*(260*t+1500*t*t))':s=48000:d=0.4,aecho=0.8:0.6:70|140:0.35|0.2,volume=0.55,adelay={int(q * 1000)}:all=1[p{j}]")
    n = len(VOCE); f.append(''.join(f'[b{j}]' for j in range(n)) + f'amix=inputs={n}:normalize=0:duration=longest,loudnorm=I=-16:TP=-2:LRA=11,aresample=48000,apad,atrim=0:{FINE},asplit[v][sc]')
    f.append(f"[4:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{FINE},volume=0.55,afade=t=in:d=1,afade=t=out:st={FINE - 3}:d=3[m0]"); f.append('[m0][sc]sidechaincompress=threshold=0.02:ratio=3:attack=100:release=900[m]'); f.append('[v][m][p0][p1]amix=inputs=4:normalize=0:duration=first,alimiter=limit=0.8:level=disabled[o]')
    o = P('output', f'Una_goccia_d_inchiostro_{FMT}.mp4'); I = sum((['-i', P('voce', f'g{j}.mp3')] for j in range(4)), [])
    run(['ffmpeg', '-v', 'error', '-y', *I, '-i', P('musica', 'm2.wav'), '-i', mu, '-filter_complex', ';'.join(f), '-map', '5:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '224k', '-movflags', '+faststart', '-t', str(FINE), o])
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
        N = int(FINE * FPS); k = 16; st = [round(N * i / k) for i in range(k + 1)]
        with Pool(4) as p: out = p.map(pezzo, [(i, st[i], st[i + 1]) for i in range(k)], 1)
        open(P('lavoro', f'l_{FMT}.txt'), 'w').write(''.join(f"file '{o}'\n" for o in out)); run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('lavoro', f'l_{FMT}.txt'), '-c', 'copy', P('lavoro', f'muto_{FMT}.mp4')])
