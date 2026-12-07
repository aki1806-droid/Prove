"""Trailer 1 «Il tirannosauro» (EI 22/12): python3 trailer1.py [9x16|16x9 ...]
Legge lavoro/t1/voce.wav, parole.json, capoversi.json (da voce.py), le clip in lavoro/clip/t1_NN.mp4,
la musica lavoro/musica/trailer1_piano.wav e la copertina del pacchetto. Scrive output/trailer/.
Regia da pacchetto/A_trailer/trailer_1_il_tirannosauro/scene.md; testi a schermo identici."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = '/home/user/Prove/progetti/ei-22dic-trailer-e-sala/'
L = R + 'lavoro/'
T = L + 't1/'
FD = '/home/user/Prove/progetti/strumenti/eredita/font/eb/'
COP = R + 'pacchetto/materiali/copertina_fronte.png'
OUT = R + 'output/trailer/'
FPS = 30
FONDO, BLU, ARG, TESTO, ORO = (9, 21, 33), (26, 40, 54), (152, 162, 165), (238, 242, 244), (176, 141, 87)
GANCIO = 2.5          # secondi di gancio prima della voce
CODA = 2.3            # ultimi secondi senza voce
F = lambda s, st='Regular': ImageFont.truetype(f'{FD}EBG-{st}.ttf', s)

def run(c):
    subprocess.run(c, check=True)

# ---------- tempi ----------
W = json.load(open(T + 'parole.json'))
CAP = json.load(open(T + 'capoversi.json'))
VOCE = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', T + 'voce.wav'], capture_output=True, text=True).stdout)
r = subprocess.run(['ffmpeg', '-nostdin', '-i', T + 'voce.wav', '-af', 'silencedetect=n=-42dB:d=0.25', '-f', 'null', '-'], capture_output=True, text=True).stderr
SIL = [(float(b) - float(d), float(b)) for b, d in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', r)]

def snap(t):
    """un inizio di parola che cade in una pausa va alla fine della pausa"""
    for a, b in SIL:
        if a - 0.05 <= t <= b: return b
    return t

def parola(p, n=1):
    hits = [w for w in W if re.sub(r'[^\wàèéìòù]', '', w[0].lower()) == p]
    return snap(hits[n - 1][1])

def cap(i):  # capoverso 1-based: inizio vero (dopo la pausa) e fine
    return snap(CAP[i - 1]['inizio']), CAP[i - 1]['fine']

# scena → capoversi
SCENE_CAP = {1: [1, 2], 2: [3], 3: [4], 4: [5], 5: [6], 6: [7], 7: [8], 8: [9], 9: [10, 11], 10: [12], 11: [13], 12: [14], 13: [15], 14: [16]}
INI = {k: (0.0 if k == 1 else cap(v[0])[0] - 0.25) for k, v in SCENE_CAP.items()}
FIN = {k: INI[k + 1] for k in range(1, 14)}
FIN[14] = VOCE + CODA
G = lambda t: t + GANCIO   # tempo di voce → tempo del video
TOT = G(FIN[14])

# ---------- testi ----------
def cartello(righe, fmt, y=None, corpo=None, corsivo=False, colori=None, ombra=True, centro=False):
    """PNG trasparente a pieno formato con il testo centrato (max 3 righe)."""
    Wd, Hd = (1080, 1920) if fmt == '9x16' else (1920, 1080)
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    corpo = corpo or (66 if fmt == '9x16' else 58)
    f = F(corpo, 'Italic' if corsivo else 'Regular')
    larg = 960 if fmt == '9x16' else 900
    # a capo automatico
    out = []
    for r_ in righe:
        parole, riga = r_.split(), ''
        for p in parole:
            prova = (riga + ' ' + p).strip()
            if f.getlength(prova) <= larg: riga = prova
            else: out.append(riga); riga = p
        out.append(riga)
    assert len(out) <= 3, out
    lh = int(corpo * 1.32)
    if y is None: y = (1180 if fmt == '9x16' else 540)
    cx = Wd // 2 if (fmt == '9x16' or centro) else 560
    y0 = y - lh * len(out) // 2
    if fmt == '9x16': assert y0 >= 250 and y0 + lh * len(out) <= 1500, (y0, out)
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); d = ImageDraw.Draw(im)
    for n, t in enumerate(out):
        c = (colori or {}).get(n, TESTO)
        ds.text((cx, y0 + n * lh), t, font=f, fill=(0, 0, 0, 200), anchor='ma')
        d.text((cx, y0 + n * lh), t, font=f, fill=c + (255,), anchor='ma')
    if ombra:
        # velatura scura morbida dietro il testo, per leggerlo anche sulle immagini piene
        larghezza = max(f.getlength(t) for t in out)
        ImageDraw.Draw(sh).rounded_rectangle((cx - larghezza / 2 - 40, y0 - 30, cx + larghezza / 2 + 40, y0 + lh * len(out) + 10), radius=60, fill=(5, 10, 18, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(22))
        sh.alpha_composite(im); im = sh
    return im

def png(im, nome):
    p = L + 'tmp_' + nome + '.png'; im.save(p); return p

# ---------- immagini fisse ----------
def fondo_blu(fmt):
    Wd, Hd = (1080, 1920) if fmt == '9x16' else (1920, 1080)
    im = Image.new('RGB', (Wd, Hd), FONDO)
    # una luce appena più chiara al centro, da notte blu
    g = Image.new('L', (Wd, Hd), 0); dg = ImageDraw.Draw(g)
    dg.ellipse((Wd * 0.1, Hd * 0.25, Wd * 0.9, Hd * 0.75), fill=60)
    g = g.filter(ImageFilter.GaussianBlur(Wd // 5))
    im.paste(Image.new('RGB', (Wd, Hd), BLU), (0, 0), g)
    return im

def chiusura_png(fmt):
    """fondo blu notte con la copertina (che poi si zooma) — la copertina è un livello a parte"""
    return fondo_blu(fmt)

# ---------- clip ----------
def clip_in(nome, fmt, inizio=0.0, durata=None, lento=1.0, freeze_da=None, muto=False):
    """restituisce (args input, filtro video su [i:v], filtro audio) per una clip 1080x1890 → formato"""
    return dict(f=L + 'clip/' + nome + '.mp4', ss=inizio, lento=lento, muto=muto)

def libro_seguito(D, v):
    """fotogrammi RGBA 1080x1920 del libro trasformati con la traccia della clip t1_12 (traccia.py)"""
    import numpy as np
    d = L + 't1/libro_seq'
    if os.path.exists(d + '/fatto'): return d
    os.makedirs(d, exist_ok=True)
    A = [np.array(a) for a in json.load(open(L + 't1/traccia_t1_12.json'))]
    h = 380; w = int(h * 1748 / 2481)
    lib = Image.open(COP).convert('RGBA').resize((w, h), Image.LANCZOS)
    # luce calda della lampada da destra, più scuro a sinistra
    grad = Image.linear_gradient('L').rotate(90).resize((w, h))
    buio = Image.new('RGBA', (w, h), (10, 8, 20, 0)); buio.putalpha(Image.eval(grad, lambda g: int(150 - g * 0.35)))
    lib.alpha_composite(buio)
    caldo = Image.new('RGBA', (w, h), (255, 165, 70, 0)); caldo.putalpha(Image.eval(grad, lambda g: int(g * 0.22)))
    lib.alpha_composite(caldo)
    lib = lib.rotate(-4, expand=True, resample=Image.BICUBIC)
    base = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    # ombra sul cuscino, verso sinistra
    om = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    ImageDraw.Draw(om).polygon([(330, 1222), (560, 1222), (470, 1250), (250, 1250)], fill=(0, 0, 0, 170))
    ImageDraw.Draw(om).rectangle((318, 860, 590, 1222), fill=(0, 0, 0, 90))
    om = om.filter(ImageFilter.GaussianBlur(16))
    base.alpha_composite(om); base.alpha_composite(lib, (330, 1225 - lib.height))
    n = int(round(D * FPS)) + 2
    for i in range(n):
        t = i / FPS / v * FPS          # fotogramma sorgente (la clip è rallentata di v)
        j = min(int(t), len(A) - 2); f = t - j
        M = A[j] * (1 - f) + A[j + 1] * f if t < len(A) - 1 else A[-1]
        Mi = np.linalg.inv(np.vstack([M, [0, 0, 1]]))[:2]
        im = base.transform((1080, 1920), Image.AFFINE, tuple(Mi.flatten()), resample=Image.BICUBIC)
        im.save(f'{d}/{i:04d}.png', compress_level=1)
    open(d + '/fatto', 'w').write('ok')
    return d

def scena_video(k, fmt):
    """costruisce montaggio/fmt_SNN.mp4: video della scena + audio d'ambiente (o silenzio)."""
    D = round((FIN[k] - INI[k]) + (GANCIO if k == 1 else 0), 3)
    Wd, Hd = (1080, 1920) if fmt == '9x16' else (1920, 1080)
    M = L + 't1/montaggio/'; os.makedirs(M, exist_ok=True)
    out = M + f'{fmt}_S{k:02d}.mp4'
    if os.path.exists(out): return out
    t0 = INI[k] - (GANCIO if k == 1 else 0)   # tempo di voce all'inizio della scena (negativo nel gancio)
    rel = lambda tv: round(tv - t0, 3)        # tempo di voce → tempo nella scena
    ins, fc, ov = [], [], []                  # input, filtri, sovrimpressioni (png, da, a, fade)
    stanza = 0.0                              # volume dell'ambiente (0 = muto)

    def clip(nome, a=0.0, dur=None, vel=None, tag='v'):
        """una clip ridotta al formato; vel: fattore di rallentamento automatico se None"""
        f = L + f'clip/{nome}.mp4'
        cd = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
        dur = dur or D
        disp = cd - a
        v = vel or max(1.0, dur / (disp - 0.05))
        ins.extend(['-i', f]); i = ins.count('-i') - 1
        if fmt == '9x16':
            g = f"[{i}:v]trim=start={a},setpts=(PTS-STARTPTS)*{v:.4f},fps={FPS},scale=1098:1920,crop=1080:1920,setsar=1"
        else:
            g = (f"[{i}:v]trim=start={a},setpts=(PTS-STARTPTS)*{v:.4f},fps={FPS},split[a{tag}][b{tag}];"
                 f"[a{tag}]scale=1920:-2,crop=1920:1080,boxblur=30:3,eq=brightness=-0.18:saturation=0.8[bg{tag}];"
                 f"[b{tag}]scale=-2:1080,setsar=1[fg{tag}];[bg{tag}][fg{tag}]overlay=x=W-w-130:y=0,setsar=1")
        g += f",trim=duration={dur},setpts=PTS-STARTPTS"
        if v > 1.0:  # rallentamento morbido
            g += ",minterpolate=fps=30:mi_mode=blend"
        return i, g, v

    def fermo(i, g, dur, tag):
        return g + f",tpad=stop_mode=clone:stop_duration={dur}"

    if k == 1:
        # gancio: frase da sola su blu notte, poi la clip
        bg = png(fondo_blu(fmt), f'{fmt}_blu')
        ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(GANCIO), '-i', bg]); ib = ins.count('-i') - 1
        i, g, v = clip('t1_01', dur=D - GANCIO)
        fc.append(f"[{ib}:v]format=yuv420p,setsar=1[g0]"); fc.append(g + '[c1]')
        fc.append("[g0][c1]concat=n=2:v=1:a=0[base]")
        ov.append((png(cartello(['Il litigio è scoppiato per un dinosauro di plastica verde.'], fmt, y=960 if fmt == '9x16' else 540, corsivo=True, centro=True), f'{fmt}_gancio'), 0.3, GANCIO - 0.15, 0.5))
        ov.append((png(cartello(['Il tirannosauro.'], fmt, corpo=84 if fmt == '9x16' else 72), f'{fmt}_s1'), rel(parola('tirannosauro')), D - 0.2, 0.6))
        stanza = 0.22
        aud = [('t1_01', 0, GANCIO, D)]
    elif k == 2:
        i, g, v = clip('t1_02'); fc.append(g + '[base]'); stanza = 0.25
        aud = [('t1_02', 0, 0, D)]
    elif k == 3:
        i, g, v = clip('t1_03'); fc.append(g + '[base]'); stanza = 0.25
        aud = [('t1_03', 0, 0, D)]
    elif k == 4:
        # montaggio a scatti: piedi, dinosauro strappato, piedi, corpo seduto di spalle; poi fermo immagine
        tn = rel(parola('non', 1 + sum(1 for w in W if re.sub(r'[^\w]', '', w[0].lower()) == 'non' and w[1] < INI[4])))
        pezzi = [('t1_04', 0.0, 1.6), ('t1_03', 6.5, 1.3), ('t1_04', 2.2, 1.6), ('t1_03', 8.6, 1.0), ('t1_04', 4.0, 1.5)]
        resto = tn - sum(p[2] for p in pezzi)
        pezzi.append(('t1_05', 0.0, max(1.5, resto)))
        lab = []
        for n, (nome, a, d) in enumerate(pezzi):
            i, g, v = clip(nome, a=a, dur=d, vel=1.0, tag=f'p{n}'); fc.append(g + f'[p{n}]'); lab.append(f'[p{n}]')
        fc.append(''.join(lab) + f"concat=n={len(lab)}:v=1:a=0,tpad=stop_mode=clone:stop_duration={D}[lungo]")
        fc.append(f"[lungo]trim=duration={D},setpts=PTS-STARTPTS[base]")
        ov.append((png(cartello(['Non il pianto del dolore.', "Quello dell'ingiustizia."], fmt), f'{fmt}_s4'), tn, D - 0.2, 0.5))
        stanza = 0.3
        aud = [('t1_04', 0.0, 0, 1.6), ('t1_03', 6.5, 1.6, 1.3), ('t1_04', 2.2, 2.9, 1.6), ('t1_03', 8.6, 4.5, 1.0), ('t1_04', 4.0, 5.5, 1.5)]
    elif k == 5:
        i, g, v = clip('t1_06'); fc.append(g + '[base]'); stanza = 0.2
        aud = [('t1_06', 0, 0, D)]
    elif k == 6:
        i, g, v = clip('t1_07'); fc.append(g + '[base]'); stanza = 0.0   # silenzio: tutti i rumori si spengono
        aud = []
    elif k == 7:
        bg = png(fondo_blu(fmt), f'{fmt}_blu')
        ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(D), '-i', bg]); ib = ins.count('-i') - 1
        fc.append(f"[{ib}:v]format=yuv420p,setsar=1[base]")
        ov.append((png(cartello(['Facciamo che il dinosauro è di tutti e due e va a caccia?'], fmt, y=960 if fmt == '9x16' else 540, corsivo=True, corpo=72 if fmt == '9x16' else 62, centro=True), f'{fmt}_s7'), 0.5, D + 0.5, 0.8))
        aud = []
    elif k == 8:
        i, g, v = clip('t1_08'); fc.append(g + '[base]'); stanza = 0.12
        ov.append((png(cartello(['Va bene.', 'Ma io sono quello che lo cavalca.'], fmt, corsivo=True), f'{fmt}_s8'), rel(parola('va', 2)), D + 0.5, 0.5))
        aud = [('t1_08', 0, 0, D)]
    elif k == 9:
        i, g, v = clip('t1_09'); fc.append(g + '[base]'); stanza = 0.12
        ov.append((png(cartello(['Cinque minuti.', "Dall'esplosione alla pace."], fmt), f'{fmt}_s9'), rel(parola('cinque')), D - 0.2, 0.5))
        aud = [('t1_09', 0, 0, D)]
    elif k == 10:
        i, g, v = clip('t1_10'); fc.append(g + '[base]'); stanza = 0.1
        aud = [('t1_10', 0, 0, D)]
    elif k == 11:
        i, g, v = clip('t1_11'); fc.append(g + '[base]'); stanza = 0.1
        aud = [('t1_11', 0, 0, D)]
    elif k == 12:
        i, g, v = clip('t1_12'); fc.append(g + '[c]')
        # la copertina vera, appoggiata allo schienale accanto al dinosauro, che segue lo zoom della camera
        seq = libro_seguito(D, v)
        ins.extend(['-framerate', str(FPS), '-i', seq + '/%04d.png']); il = ins.count('-i') - 1
        if fmt == '16x9':
            fc.append(f"[{il}:v]scale=608:1080[lb]")
            fc.append(f"[c][lb]overlay=x=W-w-130:y=0:format=auto,format=yuv420p[base]")
        else:
            fc.append(f"[c][{il}:v]overlay=0:0:format=auto,format=yuv420p[base]")
        ov.append((png(cartello(['Eredità Invisibili · su Amazon e in libreria'], fmt, y=520 if fmt == '9x16' else 540, corpo=54 if fmt == '9x16' else 58), f'{fmt}_s12'), rel(parola('libro')), D - 0.2, 0.6))
        stanza = 0.08
        aud = [('t1_12', 0, 0, D)]
    elif k == 13:
        bg = png(fondo_blu(fmt), f'{fmt}_blu')
        ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(D), '-i', bg]); ib = ins.count('-i') - 1
        fc.append(f"[{ib}:v]format=yuv420p,setsar=1[base]")
        cx = 'c'
        im = cartello(['MARTEDÌ 22 DICEMBRE · ORE 16:30', "Patronato dell'Arcella · Padova", 'Ingresso gratuito su prenotazione'],
                      fmt, y=960 if fmt == '9x16' else 540, corpo=50 if fmt == '9x16' else 56, colori={0: ORO, 1: ORO}, ombra=False)
        if fmt == '16x9':
            im2 = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); im2.alpha_composite(im, (400, 0)); im = im2
        ov.append((png(im, f'{fmt}_s13'), rel(parola('presento')) - 0.4, D - 0.3, 0.7))
        aud = []
    elif k == 14:
        bg = png(fondo_blu(fmt), f'{fmt}_blu')
        ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(D), '-i', bg]); ib = ins.count('-i') - 1
        # copertina con zoom 100→106 %
        if fmt == '9x16':
            cw, cx, cy = 560, 540, 660
        else:
            cw, cx, cy = 470, 1440, 540
        ch = int(cw * 2481 / 1748)
        cp = L + f'tmp_cop_{cw}.png'
        Image.open(COP).convert('RGB').resize((cw * 2, ch * 2), Image.LANCZOS).save(cp)
        ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(D), '-i', cp]); ic = ins.count('-i') - 1
        z = f"(1+0.06*t/{D})"
        fc.append(f"[{ic}:v]scale=w='trunc({cw}*{z}/2)*2':h='trunc({ch}*{z}/2)*2':eval=frame,setsar=1[cop]")
        fc.append(f"[{ib}:v][cop]overlay=x='{cx}-w/2':y='{cy}-h/2':eval=frame,format=yuv420p,setsar=1[base]")
        if fmt == '9x16':
            frase = cartello(['Il mare è troppo grande e troppo bello per attraversarlo con il peso di ciò che non serve più.'], fmt, y=1290, corpo=50, corsivo=True)
            pren = cartello(['Prenota il tuo posto: link nel post'], fmt, y=1460, corpo=44)
        else:
            frase = cartello(['Il mare è troppo grande e troppo bello per attraversarlo con il peso di ciò che non serve più.'], fmt, y=470, corpo=52, corsivo=True)
            pren = cartello(['Prenota il tuo posto: link nel post'], fmt, y=690, corpo=42)
        ov.append((png(frase, f'{fmt}_s14'), 0.6, D - 0.1, 0.8))
        ov.append((png(pren, f'{fmt}_s14b'), 1.6, D - 0.1, 0.8))
        aud = []
    # sovrimpressioni con dissolvenza
    cur = '[base]'
    if k == 3:
        # cronometro da telecronaca fino a 00:30, alla fine di «trenta secondi»
        fine30 = rel([w for w in W if re.sub(r'[^\w]', '', w[0].lower()) == 'secondi'][0][2])
        a30 = 0.4
        fs = 70 if fmt == '9x16' else 60
        x = '(w-tw)/2' if fmt == '9x16' else '560-tw/2'
        y = '300' if fmt == '9x16' else '120'
        expr = f"min(30\\,floor(30*max(0\\,t-{a30})/({fine30}-{a30})))"
        fc.append(f"{cur}drawtext=fontfile={FD}EBG-Medium.ttf:fontsize={fs}:fontcolor=0xEEF2F4:shadowcolor=black@0.7:shadowx=2:shadowy=2:"
                  f"text='00\\:%{{eif\\:{expr}\\:d\\:2}}':x={x}:y={y}:enable='gte(t,{a30})'[cr]")
        cur = '[cr]'
    for n, (p, a, b, fd) in enumerate(ov):
        ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(D + 1), '-i', p]); ii = ins.count('-i') - 1
        b = min(b, D)
        fc.append(f"[{ii}:v]format=rgba,fade=in:st={a:.3f}:d={fd}:alpha=1,fade=out:st={max(a + fd, b - 0.5):.3f}:d=0.5:alpha=1[o{n}]")
        fc.append(f"{cur}[o{n}]overlay=0:0:format=auto[t{n}]"); cur = f'[t{n}]'
    fc.append(f"{cur}trim=duration={D},setpts=PTS-STARTPTS,format=yuv420p[vout]")
    # audio d'ambiente: pezzi delle clip (a, inizio nella scena, durata)
    if aud and stanza > 0:
        alab = []
        for n, (nome, a, at, d) in enumerate(aud):
            if nome == 't1_05': continue
            ins.extend(['-i', L + f'clip/{nome}.mp4']); ia = ins.count('-i') - 1
            fc.append(f"[{ia}:a]atrim=start={a}:duration={d},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                      f"apad,atrim=duration={d},volume={stanza},adelay={int(at * 1000)}|{int(at * 1000)}[x{n}]")
            alab.append(f'[x{n}]')
        fc.append(''.join(alab) + f"amix=inputs={len(alab)}:normalize=0,apad,atrim=duration={D},afade=in:d=0.3,afade=out:st={D - 0.3}:d=0.3[aout]")
    else:
        ins.extend(['-f', 'lavfi', '-t', str(D), '-i', 'anullsrc=r=48000:cl=stereo']); ia = ins.count('-i') - 1
        fc.append(f"[{ia}:a]atrim=duration={D}[aout]")
    run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[vout]', '-map', '[aout]',
         '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-t', str(D), out.replace('.mp4', '.mov')])
    os.rename(out.replace('.mp4', '.mov'), out)
    return out

def monta(fmt):
    M = L + 't1/montaggio/'
    parti = [scena_video(k, fmt) for k in range(1, 15)]
    lst = M + f'{fmt}_lista.txt'
    open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parti))
    run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', M + f'{fmt}_video.mkv'])
    # musica: entra con la frase del piccolo (scena 7), sotto la voce di almeno 18 dB, sale negli ultimi 2 s
    t7 = G(INI[7]) + 0.4
    fine_voce = G(VOCE)
    durm = TOT - t7
    mus = (f"[2:a]atrim=duration={durm},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
           f"volume='if(lt(t,{fine_voce - t7}),0.085,0.085+0.33*min(1,(t-{fine_voce - t7})/1.2))':eval=frame,"
           f"afade=in:d=2.5,afade=out:st={durm - 1.6}:d=1.6,adelay={int(t7 * 1000)}|{int(t7 * 1000)}[mus]")
    voce = f"[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(GANCIO * 1000)}|{int(GANCIO * 1000)}[voce]"
    fc = f"{voce};{mus};[0:a]volume=0.5[amb];[amb][voce][mus]amix=inputs=3:normalize=0,atrim=duration={TOT}[mix]"
    tmp = M + f'{fmt}_mix.wav'
    run(['ffmpeg', '-v', 'error', '-y', '-i', M + f'{fmt}_video.mkv', '-i', T + 'voce.wav', '-i', L + 'musica/trailer1_piano.wav',
         '-filter_complex', fc, '-map', '[mix]', '-c:a', 'pcm_s16le', tmp])
    # -14 LUFS in due passate
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    os.makedirs(OUT, exist_ok=True)
    fin = OUT + f'trailer_1_{fmt}.mp4'
    run(['ffmpeg', '-v', 'error', '-y', '-i', M + f'{fmt}_video.mkv', '-i', tmp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
         '-af', ln + ',aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1',
         '-metadata', 'title=Il tirannosauro · Eredità Invisibili', '-metadata', 'artist=Achille Pagliaro', '-movflags', '+faststart', fin])
    print('fatto', fin, round(TOT, 2))

def copertina():
    for fmt in ('9x16', '16x9'):
        im = fondo_blu(fmt).convert('RGBA')
        im.alpha_composite(cartello(['Il litigio è scoppiato per un dinosauro di plastica verde.'], fmt, y=960 if fmt == '9x16' else 540, corsivo=True, corpo=78 if fmt == '9x16' else 66, ombra=False)
                           if fmt == '9x16' else _centra(cartello(['Il litigio è scoppiato per un dinosauro di plastica verde.'], fmt, y=540, corsivo=True, corpo=66, ombra=False)))
        im.convert('RGB').save(OUT + f'trailer_1_copertina{"" if fmt == "9x16" else "_16x9"}.jpg', quality=92)

def _centra(im):
    out = Image.new('RGBA', im.size, (0, 0, 0, 0)); out.alpha_composite(im, (400, 0)); return out

def srt():
    """sottotitoli dal testo approvato, tempi dalle parole trascritte allineate (difflib); due righe da 42 caratteri"""
    import difflib
    norm = lambda x: re.sub(r"[^a-zàèéìòù0-9 ]", ' ', x.lower().replace("'", ' ').replace('’', ' ')).split()
    testo = '\n'.join(c['testo'] for c in CAP)
    frasi = [f.strip() for f in re.findall(r'[^.?!:\n]+[.?!:]?', testo) if f.strip()]
    rw, rf = [], []
    for k, f in enumerate(frasi):
        for t in norm(f): rw.append(t); rf.append(k)
    hw, hi = [], []
    for i, w in enumerate(W):
        for t in norm(w[0]): hw.append(t); hi.append(i)
    r2h = {}
    for a_, b_, n in difflib.SequenceMatcher(None, rw, hw, autojunk=False).get_matching_blocks():
        for j in range(n): r2h[a_ + j] = hi[b_ + j]
    cues = []
    for k, f in enumerate(frasi):
        idx = [i for i in range(len(rw)) if rf[i] == k and i in r2h]
        if not idx: continue
        cues.append([snap(W[r2h[idx[0]]][1]), W[r2h[idx[-1]]][2], f])
    # le frasi senza parole riconosciute restano attaccate alla precedente; nessuna sovrapposizione
    for i in range(len(cues) - 1):
        cues[i][1] = min(cues[i][1] + 0.3, cues[i + 1][0] - 0.05)
    def a_capo(x, w=42):
        out, r_ = [], ''
        for p in x.split():
            if len((r_ + ' ' + p).strip()) > w: out.append(r_.strip()); r_ = p
            else: r_ += ' ' + p
        out.append(r_.strip()); return out
    ft = lambda t: '%02d:%02d:%02d,%03d' % (int(t) // 3600, int(t) % 3600 // 60, int(t) % 60, int(round((t % 1) * 1000)) % 1000)
    out, n = [], 1
    for a_, b_, f in cues:
        f = f.replace('ventidue', '22').replace('sedici e trenta', '16:30')  # a schermo in cifre
        righe = a_capo(f); gr = [righe[i:i + 2] for i in range(0, len(righe), 2)]
        tot = sum(len(' '.join(g)) for g in gr); t = a_
        for g in gr:
            d = (b_ - a_) * len(' '.join(g)) / tot
            out.append(f"{n}\n{ft(G(t))} --> {ft(G(t + d))}\n" + '\n'.join(g) + '\n'); n += 1; t += d
    open(OUT + 'trailer_1.srt', 'w').write('\n'.join(out))
    print(n - 1, 'sottotitoli')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    for k in range(1, 15): print(k, round(G(INI[k]), 2), round(FIN[k] - INI[k], 2))
    for fmt in sys.argv[1:] or ['9x16', '16x9']:
        if fmt == 'srt': srt(); continue
        if fmt == 'copertina': copertina(); continue
        monta(fmt)
