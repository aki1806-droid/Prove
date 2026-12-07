"""Bestiario del Turno, pilota: «La Chimera dello Straordinario». Reel 9:16 per l'AOUP.
python3 monta.py              -> output/Bestiario_01_Chimera_dello_Straordinario_9x16.mp4
python3 monta.py prova t1 t2  -> fotogrammi di prova della sola grafica in lavoro/montaggio/
Voci ElevenLabs eleven_v4 (narratore Dade M, chiusura Achille nuovo 1) con atempo 1,12: i tempi sotto sono già divisi.
L'avatar è stato reso sull'audio NON accelerato: qui il webm si accelera di 1,12 (setpts) e il labiale resta a tempo.
Livelli: clip animate (lavoro/clip/N.mp4) -> grafica disegnata qui -> avatar webm in chiusura."""
import math, os, random, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = os.path.dirname(os.path.abspath(__file__)) + '/'
L = R + 'lavoro/'; M = L + 'montaggio/'; os.makedirs(M, exist_ok=True); os.makedirs(R + 'output', exist_ok=True)
W, H, FPS = 1080, 1920, 25
T_ACH = 58.4                 # entra la voce di Achille
DUR = 72.4
SC = [(0, 7.4, '1'), (7.4, 21.57, '2'), (21.57, 31.07, '3'), (31.07, 41.86, '4'), (41.86, 48.86, '5'), (48.86, 58.3, '6'), (58.3, DUR, 'fine')]
INK, LAPIS, VERM, ORO, PERG, PERG_S = (52, 32, 20), (28, 52, 140), (178, 36, 28), (204, 160, 62), (240, 226, 192), (214, 192, 146)
F = R + 'font/'
def font(n, s): return ImageFont.truetype(F + n, s)
CINZEL = lambda s: font('CinzelDecorative-Black.ttf', s)
CINZEL_B = lambda s: font('CinzelDecorative-Bold.ttf', s)
FELL = lambda s: font('IMFeENrm28P.ttf', s)
FELL_I = lambda s: font('IMFeENit28P.ttf', s)
GOTICO = lambda s: font('UnifrakturMaguntia-Book.ttf', s)


def run(*a):
    subprocess.run([str(x) for x in a], check=True)


# ---------- pezzi grafici ----------
def pergamena(w, h, seed, bordo=True, ombra=True):
    """foglio di pergamena con macchie, bordo scurito e doppio filetto oro/lapislazzuli"""
    r = random.Random(seed); pad = 34
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    pts = []
    for x in range(0, w + 1, 18): pts.append((pad + x, pad + r.uniform(-4, 4)))
    for y in range(0, h + 1, 18): pts.append((pad + w + r.uniform(-4, 4), pad + y))
    for x in range(w, -1, -18): pts.append((pad + x, pad + h + r.uniform(-4, 4)))
    for y in range(h, -1, -18): pts.append((pad + r.uniform(-4, 4), pad + y))
    if ombra:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + 6, y + 12) for x, y in pts], fill=(20, 10, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12)))
    carta = Image.new('RGBA', im.size, PERG + (255,)); macchie = Image.new('RGBA', im.size, (0, 0, 0, 0)); dc = ImageDraw.Draw(macchie)
    for _ in range(int(w * h / 2500)):
        x, y, rr = r.uniform(0, im.width), r.uniform(0, im.height), r.uniform(6, 40)
        c = r.choice([PERG_S, (250, 238, 210), (226, 206, 160)]); dc.ellipse((x - rr, y - rr, x + rr, y + rr), fill=c + (r.randint(20, 60),))
    carta = Image.alpha_composite(carta, macchie.filter(ImageFilter.GaussianBlur(6)))
    # bordo bruciato
    v = Image.new('L', im.size, 0); dv = ImageDraw.Draw(v)
    for i in range(22): dv.rectangle((pad + i, pad + i, pad + w - i, pad + h - i), outline=int(150 * (1 - i / 22) ** 2))
    carta = Image.composite(Image.new('RGBA', im.size, (120, 80, 40, 255)), carta, v.filter(ImageFilter.GaussianBlur(4)))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    im.paste(carta, (0, 0), m)
    if bordo:
        d = ImageDraw.Draw(im)
        d.rectangle((pad + 14, pad + 14, pad + w - 14, pad + h - 14), outline=ORO + (255,), width=5)
        d.rectangle((pad + 24, pad + 24, pad + w - 24, pad + h - 24), outline=LAPIS + (200,), width=2)
        for cx, cy in [(pad + 14, pad + 14), (pad + w - 14, pad + 14), (pad + 14, pad + h - 14), (pad + w - 14, pad + h - 14)]:
            d.regular_polygon((cx, cy, 11), 4, rotation=45, fill=VERM + (255,), outline=ORO + (255,))
    return im


def testo(s, f, col, ombra=False, stroke=0, scol=None, alone=None):
    b = f.getbbox(s); w, h = b[2] - b[0] + 24, b[3] + 24
    im = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if ombra or alone:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((12 - b[0] + (3 if ombra else 0), 12 + (5 if ombra else 0)), s, font=f, fill=(alone or (0, 0, 0)) + (190,),
                                stroke_width=6 if alone else 0, stroke_fill=(alone or (0, 0, 0)) + (190,))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im)
    d.text((12 - b[0], 12), s, font=f, fill=col, stroke_width=stroke, stroke_fill=scol)
    return im


def ruota(im, g): return im.rotate(g, resample=Image.BICUBIC, expand=True)


def cartiglio(righe, seed, pad=(54, 34), larg=None, inclin=0):
    """righe = immagini di testo, impilate su una pergamena"""
    w = larg or (max(t.width for t in righe) + 2 * pad[0]); h = sum(t.height for t in righe) - 14 * (len(righe) - 1) + 2 * pad[1]
    p = pergamena(w, h, seed); y = 34 + pad[1]
    for t in righe:
        p.alpha_composite(t, (int((p.width - t.width) / 2), int(y))); y += t.height - 14
    return ruota(p, inclin) if inclin else p


def fascia(s, f, seed, inclin=-3):
    """nastro vermiglio con scritta oro chiaro"""
    t = testo(s, f, (255, 236, 190)); r = random.Random(seed)
    w, h = t.width + 120, t.height + 30; im = Image.new('RGBA', (w + 60, h + 60), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((36, 40, w + 36, h + 40), fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.polygon([(30, 30), (w + 30, 30), (w + 10, 30 + h / 2), (w + 30, h + 30), (30, h + 30), (50, 30 + h / 2)], fill=VERM + (255,))
    d.line([(52, 40), (w + 8, 40)], fill=ORO + (255,), width=3); d.line([(52, h + 20), (w + 8, h + 20)], fill=ORO + (255,), width=3)
    im.alpha_composite(t, (int((im.width - t.width) / 2), int((im.height - t.height) / 2)))
    return ruota(im, inclin)


def fregio(w):
    im = Image.new('RGBA', (w, 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.line([(0, 20), (w / 2 - 30, 20)], fill=ORO + (255,), width=4); d.line([(w / 2 + 30, 20), (w, 20)], fill=ORO + (255,), width=4)
    d.regular_polygon((w / 2, 20, 16), 4, rotation=45, fill=VERM + (255,), outline=ORO + (255,))
    return im


# logo su pastiglia di pergamena
logo = Image.open(R + '../../../pdro-bugiardino-dati-alla-mano/logo_cisl_fp_padova_rovigo.png').convert('RGBA'); logo.thumbnail((230, 230))
LOGO = pergamena(logo.width + 70, logo.height + 60, 3); LOGO.alpha_composite(logo, (69, 64)); LOGO = ruota(LOGO, 2)


# ---------- elementi e regia ----------
E = []  # img, cx, cy, t_in, t_out, ingresso
def el(img, cx, cy, t_in, t_out, ing='fade'): E.append(dict(img=img, cx=cx, cy=cy, t=t_in, out=t_out, ing=ing))
def fine_di(t): return next(b for a, b, c in SC if a <= t < b)

# S1 0 - 7.4  «Bestiario del Turno, capitolo secondo. Della Chimera dello Straordinario, e di come riconoscerla.»
el(pergamena(920, 470, 11), 540, 300, 0.15, 7.4, 'srotola')
el(testo('BESTIARIO DEL TURNO', CINZEL(50), LAPIS), 540, 175, 0.4, 7.4, 'scrivi')
el(testo('· Capitolo II ·', FELL_I(50), VERM), 540, 240, 1.85, 7.4, 'scrivi')
el(testo('La Chimera', GOTICO(128), INK), 540, 338, 3.43, 7.4, 'scrivi')
el(testo('dello Straordinario', GOTICO(82), INK), 540, 448, 4.15, 7.4, 'scrivi')
# S2 7.4 - 21.57  le tre teste
def testa(num, bestia, frase, seed):
    return cartiglio([testo(f'{num} · {bestia}', CINZEL(40), LAPIS), testo(frase, FELL_I(66), INK)], seed, pad=(50, 22), larg=900)
el(fascia('HA TRE TESTE', CINZEL(78), 20), 540, 340, 7.75, 10.6, 'slam')
el(testa('I', 'AGNELLO', '«Solo per stavolta.»', 21), 540, 1330, 10.95, 21.57, 'slideL')
el(testa('II', 'CAPRA', '«Non c’è nessun altro.»', 22), 540, 1530, 14.7, 21.57, 'slideL')
el(testa('III', 'LEONE', 'non dice niente.', 23), 540, 1730, 18.0, 21.57, 'slideL')
el(fascia('SI MANGIA LE TUE SERE', CINZEL(66), 24), 540, 600, 19.75, 21.57, 'slam')
# S3 21.57 - 31.07  dove vive, di cosa si nutre
def voce_bestiario(titolo, riga1, riga2, seed):
    r = [testo(titolo, CINZEL(42), VERM), testo(riga1, FELL_I(62), INK)] + ([testo(riga2, FELL_I(62), INK)] if riga2 else [])
    return cartiglio(r, seed, pad=(50, 24), larg=920)
el(voce_bestiario('DOVE VIVE', 'nei reparti', 'dove l’organico è corto', 31), 540, 1120, 21.7, 31.07, 'slideL')
el(voce_bestiario('DI COSA SI NUTRE', 'di ore che nessuno conta', None, 32), 540, 1390, 24.1, 31.07, 'slideL')
el(fascia('CRESCE A OGNI «SÌ»', CINZEL(62), 33, inclin=-2), 540, 1590, 27.8, 31.07, 'slam')
# S4 31.07 - 41.86  teme la scrittura
el(testo('INVINCIBILE', CINZEL(96), (255, 236, 190), alone=(40, 20, 5)), 410, 300, 32.25, 41.86, 'slam')
BARRA = dict(t=33.43, x0=150, x1=690, y=300)             # «Si sbagliavano»: la parola viene cancellata
el(testo('Si sbagliavano.', FELL_I(64), (255, 240, 205), alone=(40, 20, 5)), 400, 420, 33.43, 41.86, 'scrivi')
el(fascia('TEME LA SCRITTURA', CINZEL(70), 41), 540, 1010, 36.6, 41.86, 'slam')
for i, (s, t) in enumerate([('le ore annotate', 37.75), ('le richieste messe per iscritto', 38.85), ('i conti fatti', 40.55)]):
    el(cartiglio([testo('— ' + s, FELL_I(60), INK)], 42 + i, pad=(44, 14), larg=840), 540, 1250 + i * 150, t, 41.86, 'slideL')
# S5 41.86 - 48.86  teme il numero
el(fascia('E TEME IL NUMERO', CINZEL(70), 51), 540, 320, 42.2, 48.86, 'slam')
el(cartiglio([testo('UNO CHE CHIEDE', CINZEL(44), LAPIS), testo('è un’eccezione', FELL_I(64), INK)], 52, pad=(50, 20), larg=760), 540, 1590, 43.2, 48.86, 'slideL')
el(cartiglio([testo('UN REPARTO INSIEME', CINZEL(58), VERM), testo('è una regola', FELL_I(84), INK)], 53, pad=(54, 24), larg=960), 540, 1150, 45.6, 48.86, 'slam')
# S6 48.86 - 58.3  come si doma: scritto a inchiostro sulla pagina bianca
el(testo('Come si doma', GOTICO(104), VERM), 540, 300, 48.9, 58.3, 'scrivi')
el(testo('la Chimera', GOTICO(124), INK), 540, 430, 49.6, 58.3, 'scrivi')
el(fregio(560), 540, 540, 50.1, 58.3, 'scrivi')
def regola(n, righe):
    rr = [testo(s, FELL(70), INK) for s in righe]; num = testo(n, CINZEL(78), VERM)
    w = num.width + 10 + max(r.width for r in rr); h = max(num.height, sum(r.height - 16 for r in rr) + 16)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); im.alpha_composite(num, (0, 0)); y = 4
    for r in rr: im.alpha_composite(r, (num.width + 10, y)); y += r.height - 16
    return im
el(regola('I.', ['Annota ogni ora.']), 540, 700, 50.6, 58.3, 'scrivi')
el(regola('II.', ['Chiedi come viene', 'riconosciuta.']), 540, 900, 52.9, 58.3, 'scrivi')
el(regola('III.', ['Non trattare da solo.']), 540, 1120, 55.65, 58.3, 'scrivi')
# FINE 58.3 - DUR  Achille
el(testo('Ogni bestia ha il suo punto debole.', FELL_I(60), INK), 540, 360, 61.7, DUR, 'scrivi')
el(testo('TRASPARENZA', CINZEL(92), VERM), 540, 490, 65.4, DUR, 'slam')
def contatti():
    p = pergamena(940, 330, 61); d = ImageDraw.Draw(p)
    for i, (n, t) in enumerate([('Achille Pagliaro', '391 127 1018'), ('Giovanna Vullo', '389 928 5301')]):
        d.text((90, 80 + i * 86), n, font=FELL_I(62), fill=INK); d.text((940 - 30, 84 + i * 86), t, font=CINZEL_B(50), fill=VERM, anchor='ra')
    d.line([(100, 262), (910, 262)], fill=ORO, width=4)
    d.text((504, 310), 'cisl.fp@aopd.veneto.it', font=FELL(58), fill=LAPIS, anchor='mm')
    return p
el(contatti(), 540, 760, 66.7, DUR, 'srotola')
el(testo('Bestiario del Turno · continua', GOTICO(54), INK), 540, 1010, 69.6, DUR, 'scrivi')
el(testo('Conoscenze. Competenze. Opportunità.', FELL_I(36), INK), 720, 110, 70.2, DUR, 'fade')


def stato(e, t):
    """(alpha, scala, dx, frazione visibile orizzontale, frazione visibile verticale)"""
    a = t - e['t']
    if a < 0 or t >= e['out'] + (0.0 if e['out'] >= DUR else 0.15): return None
    fo = 1.0 if e['out'] >= DUR or t < e['out'] else max(0, 1 - (t - e['out']) / 0.15)
    k = e['ing']; ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
    if k == 'slam':
        p = ease(a / 0.2); return (min(1, a / 0.08) * fo, 1.45 - 0.45 * p + (0.025 * math.sin(a * 36) * math.exp(-a * 8) if a > 0.2 else 0), 0, 1, 1)
    if k == 'slideL': return (min(1, a / 0.12) * fo, 1, -1200 * (1 - ease(a / 0.4)), 1, 1)
    if k == 'scrivi': return (fo, 1, 0, ease(a / 0.7), 1)           # come scritto a mano da sinistra
    if k == 'srotola': return (min(1, a / 0.1) * fo, 1, 0, 1, ease(a / 0.5))
    return (min(1, a / 0.6) * fo, 1, 0, 1, 1)


def disegna(t):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    if t >= 7.4: fr.alpha_composite(LOGO, (W - LOGO.width - 10, 16) if t < SC[-1][0] else (16, 16))
    for e in E:
        s = stato(e, t)
        if not s: continue
        al, sc, dx, vx, vy = s; im = e['img']; cx, cy = e['cx'], e['cy']
        if vx < 1: im = im.crop((0, 0, max(1, int(im.width * vx)), im.height)); cx = e['cx'] - e['img'].width / 2 + im.width / 2
        if vy < 1:
            hh = max(1, int(im.height * vy)); y0 = int((im.height - hh) / 2); im = im.crop((0, y0, im.width, y0 + hh))
        if abs(sc - 1) > 0.005: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
        if al < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * al)))
        fr.alpha_composite(im, (int(cx + dx - im.width / 2), int(cy - im.height / 2)))
    # «Si sbagliavano»: tratto vermiglio che cancella INVINCIBILE
    if BARRA['t'] <= t < 41.86 + 0.15:
        p = min(1, (t - BARRA['t']) / 0.35); d = ImageDraw.Draw(fr)
        x1 = BARRA['x0'] + (BARRA['x1'] - BARRA['x0']) * p
        d.line([(BARRA['x0'], BARRA['y'] + 14), (x1, BARRA['y'] - 6)], fill=VERM + (255,), width=14)
    # lampo color pergamena a ogni stacco
    for a, b, _ in SC[1:]:
        if 0 <= t - a < 0.14:
            fl = Image.new('RGBA', (W, H), (255, 236, 196, int(170 * (1 - (t - a) / 0.14)))); fr.alpha_composite(fl)
    return fr


def grafica():
    out = M + 'grafica.mov'
    if os.path.exists(out): return out
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(disegna(i / FPS).tobytes())
    p.stdin.close(); p.wait(); return out


def fondo_fine():
    run('ffmpeg', '-v', 'error', '-y', '-ss', 3, '-i', L + 'clip/6.mp4', '-frames:v', 1, '-vf', 'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'f6.png')
    b = Image.open(M + 'f6.png').convert('RGB').filter(ImageFilter.GaussianBlur(14))
    b = Image.blend(b, Image.new('RGB', (W, H), PERG), 0.35).convert('RGBA')
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    for y in range(H): dg.line([(0, y), (W, y)], fill=(40, 22, 8, int(150 * max(0, (y / H - 0.55) / 0.45) ** 1.4)))
    Image.alpha_composite(b, g).convert('RGB').save(M + 'fondo_fine.png')


def fondo():
    out = M + 'fondo.mp4'
    if os.path.exists(out): return out
    parti = []
    for a, b, c in SC:
        d = b - a; o = M + f'f_{c}.mp4'
        if c == 'fine':
            run('ffmpeg', '-v', 'error', '-y', '-loop', 1, '-i', M + 'fondo_fine.png', '-t', d, '-vf',
                f"scale=1188:2112,zoompan=z='1+0.0012*on':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{H}:fps={FPS},format=yuv420p", '-r', FPS, '-c:v', 'libx264', '-crf', 16, o)
        else:
            src = L + f'clip/{c}.mp4'
            durc = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src], capture_output=True, text=True).stdout)
            base = 'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920,eq=contrast=1.04:saturation=1.06'
            if d <= durc - 0.05:
                fc = f'[0:v]{base},fps={FPS},format=yuv420p[v]'
            else:   # avanti e indietro: niente rallenty a scatti
                fc = f'[0:v]{base},fps={FPS},split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,format=yuv420p[v]'
            run('ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-filter_complex', fc, '-map', '[v]', '-t', d, '-c:v', 'libx264', '-crf', 16, o)
        parti.append(o)
    with open(M + 'lista.txt', 'w') as f: f.write(''.join(f"file '{p}'\n" for p in parti))
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', 0, '-i', M + 'lista.txt', '-c', 'copy', out); return out


def audio():
    out = M + 'audio.wav'
    tagli = [a for a, b, c in SC[1:]]
    ins = ['-i', L + 'audio/narr.wav', '-i', L + 'audio/chiusura.wav', '-i', L + 'audio/musica_raw.wav'] + sum([['-i', L + 'audio/pagina.mp3'] for _ in tagli], [])
    ms = int(T_ACH * 1000)
    fc = [f'[0:a]apad=whole_dur={DUR}[n]', f'[1:a]adelay={ms}|{ms},apad=whole_dur={DUR}[c]',
          f'[2:a]atrim=0:{DUR},volume=-20dB,afade=in:d=1.0,volume=enable=\'gte(t,{T_ACH})\':volume=0.75,afade=out:st={DUR - 2.5}:d=2.5[m]']
    for i, a in enumerate(tagli):
        d = int(max(0, a - 0.45) * 1000); fc.append(f'[{i + 3}:a]volume=-9dB,adelay={d}|{d}[p{i}]')
    fc.append('[n][c][m]' + ''.join(f'[p{i}]' for i in range(len(tagli))) + f'amix=inputs={3 + len(tagli)}:normalize=0:duration=first,atrim=0:{DUR}[a]')
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ar', 48000, '-ac', 2, M + 'audio_grezzo.wav')
    s = subprocess.run(['ffmpeg', '-i', M + 'audio_grezzo.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    g = {k: re.search(k + r':\s+(-?[\d.]+)', s).group(1) for k in ('Input Integrated', 'Input True Peak', 'Input LRA', 'Input Threshold')}
    run('ffmpeg', '-v', 'error', '-y', '-i', M + 'audio_grezzo.wav', '-af',
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={g['Input Integrated']}:measured_TP={g['Input True Peak']}:measured_LRA={g['Input LRA']}:measured_thresh={g['Input Threshold']}:linear=true",
        '-ar', 48000, out)
    return out


AV = dict(crop='crop=1080:1080:440:0', h=760)   # testa e spalle, taglio fuori quadro in basso; mai cornice


def finale():
    nome = R + 'output/Bestiario_01_Chimera_dello_Straordinario_9x16.mp4'
    fc = (f"[0:v][1:v]overlay=0:0[g];"
          f"[2:v]format=rgba,{AV['crop']},scale=-1:{AV['h']},setpts=PTS/1.12+{T_ACH}/TB,split[av][av2];"
          f"[av2]lutrgb=r=255:g=240:b=200,colorchannelmixer=aa=0.5,gblur=sigma=14[alone];"
          f"[g][alone]overlay=x=W-w+30:y=H-h+20:eof_action=repeat:enable='gte(t,{T_ACH})'[g2];"
          f"[g2][av]overlay=x=W-w+30:y=H-h+20:eof_action=repeat:enable='gte(t,{T_ACH})',format=yuv420p[v]")
    run('ffmpeg', '-v', 'error', '-y', '-i', fondo(), '-i', grafica(), '-c:v', 'libvpx-vp9', '-i', L + 'avatar/avatar.webm', '-i', audio(),
        '-filter_complex', fc, '-map', '[v]', '-map', '3:a', '-t', DUR, '-c:v', 'libx264', '-crf', 18, '-preset', 'slow', '-pix_fmt', 'yuv420p',
        '-r', FPS, '-c:a', 'aac', '-b:a', '192k', '-map_metadata', -1, '-movflags', '+faststart', nome)
    print(nome)


if __name__ == '__main__':
    if 'prova' in sys.argv:
        for t in map(float, sys.argv[2:]): disegna(t).save(M + f'prova_{t}.png')
        sys.exit()
    fondo_fine(); finale()
