"""Video «Colpa grave: due binari, una tutela» (voce Luca, senza avatar, senza sottotitoli), 16:9 e 9:16 nativi.
    python3 monta.py prepara 16x9|9x16      clip solo in avanti (1,5x), poi fermo con zoom lento
    python3 monta.py 16x9|9x16 anteprima    fotogrammi in lavoro/
    python3 monta.py 16x9|9x16              lavoro/muto_<f>.mp4   (poi mixa.py)"""
import os, sys, json, subprocess
from multiprocessing import Pool
import numpy as np, qrcode
from PIL import Image, ImageDraw, ImageFont
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a)
FMT = '9x16' if '9x16' in sys.argv else '16x9'; VERT = FMT == '9x16'
W, H = (1080, 1920) if VERT else (1920, 1080); FPS = 30
V, VS, VC, R, B, CH = (0, 99, 59), (0, 50, 31), (111, 214, 160), (214, 4, 43), (255, 255, 255), (191, 227, 207)
dur = lambda p: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p]))
VOCI = [P('voce', f'v{i:02d}.wav') for i in range(11)]; N = 11; GAP, INTRO, CODA = .75, .7, 7.0
SC, t = [], INTRO
for v in VOCI: d = dur(v); SC.append((t, t + d)); t += d + GAP
DUR = SC[-1][1] + CODA
VIS = [(0 if i == 0 else SC[i][0] - GAP / 2, SC[i + 1][0] - GAP / 2 if i < N - 1 else DUR) for i in range(N)]
CLIP = list(range(10)) + [0]
X0, LARG = (70, 940) if VERT else (110, 820)
Y_A, Y_B = (930, 1610) if VERT else (215, 925)
_f = {}
def F(k, px):
    k2 = (k, int(px))
    if k2 not in _f: _f[k2] = ImageFont.truetype(P('font', {'x': 'BarlowCondensed-ExtraBold', 'c': 'BarlowCondensed-Bold', 'b': 'Barlow-Bold', 's': 'Barlow-SemiBold', 'm': 'Barlow-Medium'}[k] + '.ttf'), int(px))
    return _f[k2]
_d = ImageDraw.Draw(Image.new('L', (1, 1)))
ease = lambda x: 1 - (1 - min(max(x, 0), 1)) ** 3
def metti(L, im, x, y, a=1.0):
    if a <= .01: return
    if a < .995: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a)))
    L.alpha_composite(im, (int(x), int(y)))
def righe(testo, f, maxw):
    """a capo bilanciato: stesso numero di righe, ma senza parole sole in fondo"""
    r0 = _righe(testo, f, maxw); m = maxw
    while len(r0) > 1 and m > 60:
        r1 = _righe(testo, f, m - 12)
        if len(r1) > len(r0) or max(_d.textlength(x, font=f) for x in r1) > maxw: break
        m -= 12; r0 = r1
    return r0
def _righe(testo, f, maxw):
    out, r = [], ''
    for p in testo.split():
        q = (r + ' ' + p).strip()
        if _d.textlength(q, font=f) > maxw and r: out.append(r); r = p
        else: r = q
    return out + [r]
def testo_img(s, f, col, maxw, inter):
    rr = righe(s, f, maxw); h = int(f.size * inter); im = Image.new('RGBA', (int(maxw) + 6, h * len(rr) + int(f.size * .22)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for j, r in enumerate(rr): d.text((0, j * h), r, font=f, fill=col)
    return im
# --- elementi: ognuno restituisce (altezza, funzione disegna(L, x, y, avanzamento, dt)) dato il fattore di scala s
def T(s_, px, col=B, k='x', inter=.98):
    def fai(s):
        im = testo_img(s_, F(k, px * s), col, LARG, inter); return im.height, lambda L, x, y, p, dt: metti(L, im, x, y + 26 * (1 - p), p)
    return fai
def NUM(v, px, col=B, suf=' €', nota=None):
    def fai(s):
        f = F('x', px * s); fn = F('s', 40 * s); h = int(px * s * .98); nt = testo_img(nota, fn, B, LARG, 1.15) if nota else None
        def dis(L, x, y, p, dt):
            n = v * ease(dt / .9); tx = f'{int(round(n)):,}'.replace(',', '.') + suf
            im = testo_img(tx, f, col, 5000, .98).crop((0, 0, LARG + 60, h + 20)); metti(L, im, x, y, p)
            if nt: metti(L, nt, x, y + h + 14 * s, p)
        return h + (nt.height + int(14 * s) if nt else 0), dis
    return fai
def COPPIA(a, na, b, nb, t2):
    """due numeroni affiancati; il secondo entra dopo t2 secondi dal primo"""
    def fai(s):
        f = F('x', 190 * s); fn = F('s', 36 * s); c = LARG // 2 - 10
        ia, ib = testo_img(a, f, B, c + 40, 1), testo_img(b, f, B, c + 40, 1); na_, nb_ = testo_img(na, fn, B, c - 20, 1.15), testo_img(nb, fn, B, c - 20, 1.15)
        h = int(206 * s)
        def dis(L, x, y, p, dt):
            metti(L, ia, x, y, p); metti(L, na_, x, y + h, p); q = ease((dt - t2) / .45); metti(L, ib, x + c + 20, y + 26 * (1 - q), q); metti(L, nb_, x + c + 20, y + h, q)
        return h + max(na_.height, nb_.height), dis
    return fai
def FASCIA(s_, col, px=46):
    def fai(s):
        f = F('b', px * s); im0 = testo_img(s_, f, B, LARG - 56 * s, 1.16); bb = im0.getbbox(); h = int(im0.height + 34 * s); w = int(bb[2] + 56 * s)
        im = Image.new('RGBA', (w, h), col + (255,)); im.alpha_composite(im0, (int(28 * s), int(14 * s)))
        def dis(L, x, y, p, dt):
            q = max(1, int(w * ease(dt / .5))); L.alpha_composite(im.crop((0, 0, q, h)), (int(x), int(y)))
        return h, dis
    return fai
def VOCE(n, s_, px=44):
    def fai(s):
        fn = F('x', 92 * s); im = testo_img(s_, F('s', px * s), B, LARG - 96 * s, 1.15); h = max(im.height, int(84 * s)); nn = testo_img(str(n), fn, VC, 200, 1)
        return h, lambda L, x, y, p, dt: (metti(L, nn, x, y - 14 * s + 20 * (1 - p), p), metti(L, im, x + 90 * s, y + (h - im.height) / 2 + 20 * (1 - p), p))
    return fai
def RIGA(a, b):
    def fai(s):
        fa, fb = F('s', 42 * s), F('x', 82 * s); h = int(96 * s)
        def dis(L, x, y, p, dt):
            im = Image.new('RGBA', (LARG, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); d.text((0, h * .62), a, font=fa, fill=B, anchor='ls'); d.text((LARG, h * .72), b, font=fb, fill=B, anchor='rs')
            d.rectangle((0, h - 3, LARG * p, h - 1), fill=(255, 255, 255, 130)); metti(L, im, x, y, p)
        return h, dis
    return fai
def BARRA(t2):
    """400.000 €: 60.000 davanti alla Corte dei conti, 340.000 che restano (entrano dopo t2)"""
    def fai(s):
        bh = int(84 * s); g = int(LARG * .15); fn, fs = F('x', 104 * s), F('s', 38 * s); h = int(bh + 160 * s)
        def dis(L, x, y, p, dt):
            d = ImageDraw.Draw(L); q = ease((dt - t2) / .8); d.rectangle((x, y, x + LARG, y + bh), outline=(255, 255, 255, 200), width=3)
            d.rectangle((x, y, x + int(g * p), y + bh), fill=(0, 150, 88, 255))
            if q > 0: d.rectangle((x + g + 5, y, x + g + 5 + int((LARG - g - 5) * q), y + bh), fill=R + (255,))
            metti(L, A, x, y + bh + 8 * s, p); metti(L, A2, x, y + bh + 112 * s, p); metti(L, C, x + LARG * .5, y + bh + 8 * s, q); metti(L, C2, x + LARG * .5, y + bh + 112 * s, q)
        A, A2, C, C2 = testo_img('60.000 €', fn, VC, LARG, 1), testo_img('Corte dei conti', fs, B, LARG, 1.1), testo_img('340.000 €', fn, (255, 120, 140), LARG, 1), testo_img('e gli altri?', fs, B, LARG, 1.1)
        return h, dis
    return fai
def LINEA():
    """dal fatto alla prescrizione: cinque tacche"""
    def fai(s):
        h = int(150 * s); f = F('s', 36 * s)
        def dis(L, x, y, p, dt):
            d = ImageDraw.Draw(L); yy = y + 34 * s; a, b = x + 18 * s, x + LARG - 24 * s; q = ease(dt / 1.6); xx = a + (b - a) * q
            d.rectangle((a, yy - 7 * s, b, yy + 7 * s), fill=(255, 255, 255, 70)); d.rectangle((a, yy - 7 * s, xx, yy + 7 * s), fill=VC + (255,))
            for i in range(6):
                c = a + (b - a) * i / 5
                if c <= xx + 2: r = (20 if i in (0, 5) else 12) * s; d.ellipse((c - r, yy - r, c + r, yy + r), fill=(R if i == 5 else B) + (255,), outline=B + (255,), width=4)
            metti(L, i1, x, yy + 34 * s, p); metti(L, i2, x + LARG - w2 - 4, yy + 34 * s, ease((dt - 1.3) / .4))
        i1, i2 = testo_img('Il fatto', f, B, LARG, 1.1), testo_img('Prescrizione', f, B, LARG, 1.1); w2 = i2.getbbox()[2]
        return h, dis
    return fai
def PASSI(tt):
    def fai(s):
        f = F('c', 58 * s); vv = ['Controlla', 'Attiva', 'Scarica il certificato']; h = int(84 * s) * (2 if VERT else 2); im = [testo_img(v, f, VS, LARG, 1) for v in vv]
        def dis(L, x, y, p, dt):
            xx, yy = x, y
            for v, i_, t_ in zip(vv, im, tt):
                w = i_.getbbox()[2] + 44 * s
                if xx + w > x + LARG: xx, yy = x, yy + 84 * s
                q = ease((dt - t_) / .35)
                if q > 0:
                    c = Image.new('RGBA', (int(w), int(72 * s)), B + (255,)); c.alpha_composite(i_, (int(22 * s), int(4 * s))); metti(L, c, xx, yy + 18 * (1 - q), q)
                xx += w + 14 * s
        return h, dis
    return fai
G = lambda n: ('gap', n)
SCENE = [
 [(.1, T('Un errore', 168)), (2.95, T('Due binari', 168, VC)), G(18), (7.7, T('Colpa grave: che cosa cambia con la legge 1/2026', 50, B, 's', 1.15))],
 [(.4, T('Legge 1/2026', 60, VC, 'c')), (4.2, T('Alla Corte dei conti c’è un tetto', 100)), G(22), (7.4, COPPIA('30%', 'del danno, al massimo', '2×', 'lo stipendio lordo annuo', 3.4)), G(26), (13.3, FASCIA('Vale la cifra più bassa', V))],
 [(.1, T('Un esempio', 100)), G(14), (1.5, RIGA('Danno', '400.000 €')), G(8), (4.0, RIGA('Stipendio lordo annuo', '30.000 €')), G(34), (6.3, BARRA(3.5))],
 [(.1, T('Il secondo binario', 104)), G(10), (1.55, T('L’amministrazione può andare dal giudice civile', 52, B, 's', 1.14)), G(24), (5.2, T('Nessun tetto', 168, (255, 120, 140))), G(20), (7.1, FASCIA('Cassazione, Sezioni Unite, 25 agosto 2026: le due azioni possono convivere', V, 40))],
 [(.4, T('Corte dei conti: i tempi', 60, VC, 'c')), (4.2, T('5 anni', 220)), G(16), (4.8, LINEA()), G(8), (5.6, T('Dal fatto, non da quando si scopre', 50, B, 's', 1.14)), G(22), (8.05, FASCIA('Salvo danno nascosto con dolo', R, 42))],
 [(1.5, T('1 gennaio 2027', 146)), G(8), (4.0, T('Polizza obbligatoria per chi assume incarichi di gestione di risorse pubbliche', 50, B, 's', 1.14)), G(28), (9.1, T('Chi, esattamente?', 80, VC)), (11.0, T('Un elenco ufficiale non c’è', 50, B, 's', 1.14)), G(24), (12.8, FASCIA('Conta quello che fai davvero, non la qualifica', V, 44))],
 [(.3, T('Professioni sanitarie', 100)), G(8), (3.0, T('Copertura già prevista dalla legge 24/2017', 50, B, 's', 1.14)), G(34), (6.7, T('Tutti gli altri', 100)), G(8), (9.7, T('Non aspettare di sapere se sei obbligato', 50, B, 's', 1.14)), G(24), (12.4, FASCIA('Il rischio c’è lo stesso', R))],
 [(.4, T('Per gli iscritti CISL FP', 60, VC, 'c')), (1.8, T('Polizza base compresa nella tessera', 92)), G(16), (4.3, NUM(250000, 190, B, ' €', 'a persona')), G(18), (6.4, T('Nessuna franchigia', 54, VC, 'b', 1.2)), (7.4, T('Nessun massimale aggregato', 54, VC, 'b', 1.2)), G(16), (9.4, FASCIA('È tua: non la dividi con nessuno', V))],
 [(.8, T('Tre domande a ogni polizza', 108)), G(30), (3.45, VOCE(1, 'Certificato personale, dalla compagnia o dal broker?', 48)), G(20), (7.9, VOCE(2, 'Vale anche davanti al giudice civile?', 48)), G(20), (10.2, VOCE(3, 'Posso leggerla tutta?', 48))],
 [(1.2, T('31 dicembre', 128, (255, 120, 140))), (1.6, T('scadono le polizze di quest’anno', 48, B, 's', 1.14)), G(14), (3.35, T('1 gennaio', 128, VC)), (3.7, T('partono le nuove', 48, B, 's', 1.14)), G(24), (5.8, T('Area riservata: mag.fpcisl.it', 56, B, 'c')), G(12), (7.6, PASSI((0, .75, 1.5)))],
]
def imposta(i):
    s = 1.12 if VERT else 1.1
    while True:
        fl, y = [], 0
        for e in SCENE[i]:
            if e[0] == 'gap': y += e[1] * s; continue
            h, dis = e[1](s); fl.append((y, e[0], dis)); y += h + 6 * s
        if y <= Y_B - Y_A or s < .6: break
        s -= .03
    y0 = Y_A + (Y_B - Y_A - y) / 2
    return [(y0 + a, b, c) for a, b, c in fl], round(s, 2)
# --- fissi: velo, logo, linea ferroviaria delle scene ---
def velo():
    if VERT: a = np.clip((np.linspace(0, 1, H)[:, None] - .34) / .15, 0, 1) * 226; a = np.maximum(a, np.clip(1 - np.linspace(0, 1, H)[:, None] / .16, 0, 1) * 150); a = np.repeat(a, W, 1)
    else: a = np.clip(1.42 - np.linspace(0, 1, W)[None, :] * 1.75, 0, 1) * 228; a = np.repeat(a, H, 0); a = np.maximum(a, np.clip((np.linspace(0, 1, H)[:, None] - .84) / .12, 0, 1) * 170)
    v = Image.new('RGBA', (W, H), (0, 30, 18, 255)); v.putalpha(Image.fromarray(a.astype(np.uint8), 'L')); return v
VELO = velo()
_l = Image.open(P('logo.png')).convert('RGBA'); _w = 210 if not VERT else 230; _l = _l.resize((_w, round(_w * _l.height / _l.width)), Image.LANCZOS)
LOGO = Image.new('RGBA', (_l.width + 40, _l.height + 28), B + (255,)); LOGO.alpha_composite(_l, (20, 14))
def fissi(L, i, t):
    L.alpha_composite(LOGO, (X0, 60 if not VERT else 120)); d = ImageDraw.Draw(L); y = 1010 if not VERT else 1700; a, b = X0, W - X0
    pos = lambda j: a + (b - a) * j / (N - 1); u, v = VIS[i]; q = min(1, max(0, (t - u) / (v - u))); xx = pos(i) + (pos(min(i + 1, N - 1)) - pos(i)) * q
    d.rectangle((a, y - 3, b, y + 3), fill=(255, 255, 255, 90)); d.rectangle((a, y - 3, xx, y + 3), fill=VC + (255,))
    for j in range(N):
        r = 9 if j <= i else 6; d.ellipse((pos(j) - r, y - r, pos(j) + r, y + r), fill=(B if j <= i else (150, 180, 165)) + (255,))
    d.ellipse((xx - 13, y - 13, xx + 13, y + 13), fill=R + (255,), outline=B + (255,), width=4)
# --- chiusura con contatti ---
CONT = [('AOUP Padova', ['Achille Pagliaro 391 127 1018', 'Giovanna Vullo 389 928 5301', 'cisl.fp@aopd.veneto.it']), ('ULSS 6 Euganea', ['Fabio Turato 335 686 5715', 'Brenda Bergo 339 313 5967', 'Emiliano Bedon 346 743 0752', 'Alessandro Piovan 335 746 9671']), ('ULSS 5 Polesana', ['Carlo Cogo 335 109 9506']), ('IOV', ['Fabio Turato 335 686 5715'])]
def pannello():
    w, h = (940, 1010) if VERT else (1700, 560); im = Image.new('RGBA', (w, h), B + (255,)); d = ImageDraw.Draw(im); d.rectangle((0, 0, w, 12), fill=V); d.rectangle((0, 12, w, 18), fill=R)
    q = qrcode.QRCode(border=0); q.add_data('https://mag.fpcisl.it'); q.make(fit=True); qi = q.make_image(fill_color=VS, back_color='white').convert('RGBA')
    d.text((44, 46), 'Il tuo delegato di riferimento', font=F('x', 66 if VERT else 62), fill=VS)
    cols = [(44, 150), (490, 150), (44, 430), (490, 430)] if VERT else [(44, 150), (640, 150), (44, 380), (640, 430)]
    for (x, y), (tt, rr) in zip(cols, CONT):
        d.text((x, y), tt, font=F('c', 44), fill=V)
        for j, r in enumerate(rr): d.text((x, y + 54 + j * 43), r, font=F('s', 30 if VERT else 33), fill=(22, 36, 29))
    if VERT: qi = qi.resize((250, 250), Image.NEAREST); im.alpha_composite(qi, (44, 700)); xq, yq = 330, 700
    else: qi = qi.resize((230, 230), Image.NEAREST); im.alpha_composite(qi, (1330, 60)); xq, yq = 1240, 312
    d.text((xq, yq), 'mag.fpcisl.it', font=F('x', 62), fill=V)
    d.multiline_text((xq, yq + 72), 'Il portale delle polizze.\nIl vademecum completo:\nchiedilo al tuo delegato.', font=F('s', 33), fill=(22, 36, 29), spacing=8)
    if VERT: d.text((44, 962), 'fp.padova.rovigo@cisl.it', font=F('s', 28), fill=(80, 95, 87))
    else: d.text((44, 505), 'fp.padova.rovigo@cisl.it', font=F('s', 28), fill=(80, 95, 87))
    return im
PAN = pannello()
def chiusura(L, dt):
    L.alpha_composite(Image.new('RGBA', (W, H), (0, 40, 25, int(170 * ease(dt / .6)))))
    y = 330 if VERT else 205; tt = testo_img('Un errore può capitare. Affrontarlo da soli, no.', F('x', 100 if VERT else 92), B, W - 2 * X0, .98); p = ease((dt - .2) / .5); metti(L, tt, X0, y + 26 * (1 - p), p)
    p = ease((dt - 4.4) / .6); metti(L, PAN, X0, (570 if VERT else 375) + 50 * (1 - p), p)
def disegna(i, t, fondo, fl):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L.alpha_composite(VELO); dt = t - SC[i][0]
    if i == N - 1: chiusura(L, dt)
    else:
        for y, t0, dis in fl:
            if dt >= t0: dis(L, X0, y, ease((dt - t0) / .45), dt - t0)
    fissi(L, i, t); fondo.alpha_composite(L); return fondo
def prepara():
    LU = 18.5
    def uno(c):
        o = P('lavoro', f'av_{FMT}_{c}.mp4'); W2, H2 = W * 3 // 2, H * 3 // 2
        return subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-i', P('clip', f'{FMT}_{c}.mp4'), '-vf', f"scale={W2}:{H2}:force_original_aspect_ratio=increase:flags=lanczos,crop={W2}:{H2},setpts=1.5*PTS,fps={FPS},tpad=stop_mode=clone:stop_duration={LU},trim=duration={LU},zoompan=z='1+0.10*on/({LU}*{FPS})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}", '-an', '-c:v', 'libx264', '-crf', '16', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', o])
    v = [int(x) for x in sys.argv if x.isdigit()] or list(range(10))
    for j in range(0, len(v), 4):
        for p in [uno(c) for c in v[j:j + 4]]: assert p.wait() == 0
def fotogramma(i, t):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-ss', f'{t - VIS[i][0]:.2f}', '-i', P('lavoro', f'av_{FMT}_{CLIP[i]}.mp4'), '-frames:v', '1', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], capture_output=True).stdout
    return Image.frombytes('RGBA', (W, H), r)
def rendi(i):
    x, y = VIS[i]; n = round(y * FPS) - round(x * FPS); o = P('lavoro', f'pz_{FMT}_{i}.mp4'); fl = imposta(i)[0] if i < N - 1 else None
    inn = subprocess.Popen(['ffmpeg', '-v', 'error', '-i', P('lavoro', f'av_{FMT}_{CLIP[i]}.mp4'), '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgba', '-'], stdout=subprocess.PIPE)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-preset', 'fast', '-crf', '18', '-threads', '2', '-pix_fmt', 'yuv420p', o], stdin=subprocess.PIPE)
    for f in range(n):
        t = x + f / FPS; im = disegna(i, t, Image.frombytes('RGBA', (W, H), inn.stdout.read(W * H * 4)), fl); g = min(1, (f + 1) / 8 if i else t / .5, (n - f) / 8 if i < N - 1 else (DUR - t) / .9)
        im = im.convert('RGB')
        if g < 1: im = im.point(lambda v: int(v * max(g, 0)))
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); assert enc.wait() == 0; inn.wait(); return o
if __name__ == '__main__':
    if 'prepara' in sys.argv: prepara()
    elif 'anteprima' in sys.argv:
        for i in range(N):
            if i < N - 1: fl, s = imposta(i); print(i, 'scala', s)
            else: fl = None
            t = SC[i][1] - .05 if i < N - 1 else DUR - 2; disegna(i, t, fotogramma(i, t), fl).convert('RGB').resize((W // 2, H // 2)).save(P('lavoro', f'ante_{FMT}_{i:02d}.jpg'), quality=88)
    else:
        with Pool(os.cpu_count()) as p: pz = p.map(rendi, sorted(range(N), key=lambda i: VIS[i][0] - VIS[i][1]), 1)
        open(P('lavoro', f'l_{FMT}.txt'), 'w').write(''.join(f"file 'pz_{FMT}_{i}.mp4'\n" for i in range(N)))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', P('lavoro', f'l_{FMT}.txt'), '-c', 'copy', P('lavoro', f'muto_{FMT}.mp4')], check=True)
        json.dump({'scene': SC, 'vis': VIS, 'durata': DUR}, open(P('lavoro', f'tempi_{FMT}.json'), 'w')); print('ok', round(DUR, 1))
