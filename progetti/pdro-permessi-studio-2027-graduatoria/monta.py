"""Permessi studio 2027 - è uscita la graduatoria. Reel 9:16 per l'AOUP.
python3 monta.py            -> output/PDRO_Permessi_studio_2027_graduatoria_9x16.mp4
Voce ElevenLabs (eleven_v4, Achille nuovo 1) con atempo 1,12: i tempi sotto sono già divisi per 1,12.
Livelli: clip (lavoro/clip/N.mp4) -> grafiche disegnate qui fotogramma per fotogramma -> avatar webm in chiusura."""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = os.path.dirname(os.path.abspath(__file__)) + '/'
L = R + 'lavoro/'; M = L + 'montaggio/'; os.makedirs(M, exist_ok=True); os.makedirs(R + 'output', exist_ok=True)
W, H, FPS = 1080, 1920, 25
DUR = 35.8
SC = [(0, 5.6, '1'), (5.6, 13.6, '2'), (13.6, 20.3, '3'), (20.3, 26.5, '4'), (26.5, DUR, 'fine')]
VERDE, VERDE_S, ROSSO, LIME, BIANCO = (0, 134, 62), (0, 70, 40), (213, 24, 38), (190, 232, 40), (255, 255, 255)
F = R + 'font/'
def font(n, s): return ImageFont.truetype(F + n, s)
ANTON = lambda s: font('Anton-Regular.ttf', s)
BARLOW = lambda s: font('BarlowCondensed-ExtraBoldItalic.ttf', s)
MANO = lambda s: font('Caveat.ttf', s)
rnd = random.Random(7)


def run(*a):
    subprocess.run([str(x) for x in a], check=True)


# ---------- pezzi grafici ----------
def strappo(w, h, col, seed, ombra=True, frastaglio=10):
    """rettangolo con bordi strappati (carta) o a pennellata"""
    r = random.Random(seed); pad = 30
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pts = []
    for x in range(0, w + 1, 14): pts.append((pad + x, pad + r.uniform(-frastaglio, frastaglio)))
    for y in range(0, h + 1, 14): pts.append((pad + w + r.uniform(-frastaglio, frastaglio), pad + y))
    for x in range(w, -1, -14): pts.append((pad + x, pad + h + r.uniform(-frastaglio, frastaglio)))
    for y in range(h, -1, -14): pts.append((pad + r.uniform(-frastaglio, frastaglio), pad + y))
    if ombra:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + 8, y + 12) for x, y in pts], fill=(0, 0, 0, 120))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(10))); d = ImageDraw.Draw(im)
    d.polygon(pts, fill=col + (255,))
    return im


def pennellata(w, h, col, seed, inclina=-4):
    """pennellata ruvida come nel volantino: strappo con setole e rotazione"""
    im = strappo(w, h, col, seed, ombra=False, frastaglio=16)
    r = random.Random(seed + 1); d = ImageDraw.Draw(im)
    for _ in range(int(w / 6)):
        x = r.uniform(20, w + 40); y = r.choice([r.uniform(10, 40), r.uniform(h + 20, h + 50)])
        d.line([(x, y), (x + r.uniform(10, 60), y + r.uniform(-3, 3))], fill=col + (r.randint(90, 230),), width=r.randint(2, 6))
    return im.rotate(inclina, resample=Image.BICUBIC, expand=True)


def testo(s, f, col, ombra=True, stroke=0, scol=None):
    b = f.getbbox(s); w, h = b[2] - b[0] + 20, b[3] + 20
    im = Image.new('RGBA', (w + 20, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if ombra:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((14 - b[0], 16), s, font=f, fill=(0, 0, 0, 170))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5))); d = ImageDraw.Draw(im)
    d.text((10 - b[0], 10), s, font=f, fill=col, stroke_width=stroke, stroke_fill=scol)
    return im


def inclina(im, g=-4): return im.rotate(g, resample=Image.BICUBIC, expand=True)


def su(base, top, cx, cy):
    """mette top al centro di base"""
    out = base.copy(); out.alpha_composite(top, (int(cx - top.width / 2), int(cy - top.height / 2))); return out


def blocco_su_fondo(righe, fondo_col, seed, pad=(50, 30), pennello=False, inclin=-3):
    w = max(t.width for t in righe) + 2 * pad[0]; h = sum(t.height for t in righe) - 10 * (len(righe) - 1) + 2 * pad[1]
    f = pennellata(w, h, fondo_col, seed, 0) if pennello else strappo(w, h, fondo_col, seed)
    y = (f.height - h) / 2 + pad[1]
    for t in righe:
        f.alpha_composite(t, (int((f.width - t.width) / 2), int(y))); y += t.height - 10
    return inclina(f, inclin)


# logo su pastiglia di carta
logo = Image.open(R + '../pdro-bugiardino-dati-alla-mano/logo_cisl_fp_padova_rovigo.png').convert('RGBA'); logo.thumbnail((330, 330))
LOGO = strappo(logo.width + 50, logo.height + 40, BIANCO, 3); LOGO.alpha_composite(logo, (55, 50)); LOGO = inclina(LOGO, 2)

# chiusura: fondo verde con la foto sfocata e una pennellata rossa
def fondo_fine():
    run('ffmpeg', '-v', 'error', '-y', '-ss', 6.5, '-i', L + 'clip/4.mp4', '-frames:v', 1, '-vf', 'scale=1098:1920,crop=1080:1920', M + 'f4.png')
    b = Image.open(M + 'f4.png').convert('RGB').filter(ImageFilter.GaussianBlur(28))
    v = Image.new('RGB', (W, H), VERDE_S); b = Image.blend(b, v, 0.72).convert('RGBA')
    g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dg = ImageDraw.Draw(g)
    for y in range(H): dg.line([(0, y), (W, y)], fill=(0, 30, 18, int(170 * (y / H) ** 1.5)))
    b = Image.alpha_composite(b, g)
    p = pennellata(1300, 260, ROSSO, 41, -9); b.alpha_composite(p, (-160, 1380))
    p2 = pennellata(900, 70, VERDE, 42, -9); b.alpha_composite(p2, (300, 1290))
    for _ in range(900):
        x, y = rnd.randint(0, W), rnd.randint(0, H); b.putpixel((x, y), (255, 255, 255, 60))
    b.convert('RGB').save(M + 'fondo_fine.png')


# ---------- elementi e regia (secondi sulla voce già accelerata) ----------
E = []  # (img, cx, cy, t_in, t_out, ingresso)
def el(img, cx, cy, t_in, t_out, ing='pop'): E.append(dict(img=img, cx=cx, cy=cy, t=t_in, out=t_out, ing=ing))

# S1  0 - 5.6   «Turno finito, libri sotto il braccio... me le hanno date, le centocinquanta ore?»
el(inclina(testo('TURNO FINITO.', ANTON(150), BIANCO), -4), 540, 1180, 0.15, 3.45, 'slideL')
el(blocco_su_fondo([testo('ME LE HANNO', ANTON(120), BIANCO, False), testo('DATE?', ANTON(190), BIANCO, False)], ROSSO, 11, pennello=True, inclin=-4),
   560, 1470, 3.45, 5.6, 'slam')
# S2  5.6 - 13.6  «È uscita la graduatoria. Il sette dicembre... permessi studio duemilaventisette.»
el(blocco_su_fondo([testo('È USCITA LA', ANTON(110), VERDE_S, False), testo('GRADUATORIA', ANTON(150), VERDE_S, False)], BIANCO, 21, inclin=-3),
   540, 640, 5.68, 13.6, 'slam')
el(inclina(blocco_su_fondo([testo('AOUP  ·  7 DICEMBRE 2026', BARLOW(62), VERDE_S, False)], LIME, 22, pad=(36, 14), inclin=0), -3), 560, 900, 7.25, 13.6, 'wipe')
el(inclina(testo('PERMESSI STUDIO', ANTON(130), BIANCO), -4), 540, 1200, 11.4, 13.6, 'slam')
el(blocco_su_fondo([testo('2027', ANTON(300), BIANCO, False)], ROSSO, 23, pennello=True, inclin=-4), 560, 1580, 11.85, 13.6, 'slam')
# S3  13.6 - 20.3  «Sono fino a centocinquanta ore retribuite a persona, dal primo gennaio al trentuno dicembre»
el(inclina(testo('FINO A', ANTON(110), BIANCO), -4), 300, 520, 13.65, 20.3, 'slideL')
CONTA = dict(t0=14.2, t1=15.05, cx=520, cy=800)   # contatore 0 -> 150 su pennellata rossa
el(pennellata(820, 330, ROSSO, 31, -4), 520, 810, 14.05, 20.3, 'wipe')
el(inclina(testo('ORE', ANTON(140), LIME), -4), 900, 905, 15.0, 20.3, 'slam')
el(blocco_su_fondo([testo('RETRIBUITE A PERSONA', ANTON(92), VERDE_S, False)], BIANCO, 32, pad=(40, 20), inclin=-3), 540, 1130, 15.1, 20.3, 'slam')
el(inclina(blocco_su_fondo([testo('DAL 1° GENNAIO', BARLOW(84), VERDE_S, False), testo('AL 31 DICEMBRE 2027', BARLOW(84), VERDE_S, False)],
   LIME, 33, pad=(40, 16), inclin=0), -3), 540, 1380, 17.15, 20.3, 'wipe')
# S4  20.3 - 26.5  «Hai presentato domanda? Tre passi: apri..., cerca..., verifica l'esito.»
el(blocco_su_fondo([testo('HAI PRESENTATO DOMANDA?', ANTON(92), BIANCO, False)], VERDE, 41, pad=(40, 22), pennello=True, inclin=-3), 540, 1060, 20.35, 26.5, 'slam')
def passo(n, s, seed):
    c = Image.new('RGBA', (130, 130), (0, 0, 0, 0)); ImageDraw.Draw(c).ellipse((5, 5, 125, 125), fill=ROSSO)
    c = su(c, testo(str(n), ANTON(90), BIANCO, False), 65, 62)
    t = testo(s, ANTON(68), VERDE_S, False)
    card = strappo(t.width + 190, 150, BIANCO, seed); card.alpha_composite(c, (40, int((card.height - 130) / 2))); card.alpha_composite(t, (185, int((card.height - t.height) / 2 + 4)))
    return inclina(card, -2)
for n, (s, t) in enumerate([('APRI LA GRADUATORIA', 22.5), ('CERCA LA TUA POSIZIONE', 24.1), ("VERIFICA L'ESITO", 25.35)]):
    el(passo(n + 1, s, 50 + n), 520, 1250 + n * 190, t, 26.5, 'slideL')
# S5  26.5 - fine  chiusura con avatar
el(inclina(testo('Per chiarimenti, scrivici.', MANO(104), LIME), -5), 540, 430, 26.55, DUR, 'wipe')
def contatti():
    righe = [('Achille Pagliaro', '391 127 1018'), ('Giovanna Vullo', '389 928 5301')]
    card = strappo(960, 390, BIANCO, 61); d = ImageDraw.Draw(card)
    for i, (n, t) in enumerate(righe):
        d.text((70, 60 + i * 105), n, font=BARLOW(72), fill=VERDE_S); d.text((960 - 20, 60 + i * 105), t, font=ANTON(74), fill=ROSSO, anchor='ra')
    d.line([(70, 285), (930, 285)], fill=LIME, width=6)
    d.text((500, 345), 'cisl.fp@aopd.veneto.it', font=BARLOW(66), fill=VERDE_S, anchor='mm')
    return inclina(card, -2)
el(contatti(), 540, 740, 27.2, DUR, 'slam')
el(blocco_su_fondo([testo('CONDIVIDILO CON CHI', ANTON(70), BIANCO, False), testo("ASPETTA L'ESITO", ANTON(86), BIANCO, False)], ROSSO, 71, pad=(40, 18), pennello=True, inclin=-4),
   330, 1095, 31.9, DUR, 'slam')
el(inclina(testo('Conoscenze. Competenze. Opportunità.', BARLOW(44), BIANCO), -2), 775, 150, 33.6, DUR, 'fade')


def stato(e, t):
    """(alpha, scala, dx, frazione visibile) dell'elemento al tempo t"""
    a = t - e['t']
    if a < 0 or t >= e['out'] + (0.0 if e['out'] >= DUR else 0.12): return None
    fo = 1.0 if e['out'] >= DUR or t < e['out'] else max(0, 1 - (t - e['out']) / 0.12)
    k = e['ing']; ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
    if k == 'slam':
        p = ease(a / 0.18); return (min(1, a / 0.08) * fo, 1.55 - 0.55 * p + (0.03 * math.sin(a * 40) * math.exp(-a * 9) if a > 0.18 else 0), 0, 1)
    if k == 'pop':
        p = min(1, a / 0.3); s = 0.6 + 0.48 * math.sin(p * math.pi / 2) - 0.08 * max(0, (p - 0.7) / 0.3); return (min(1, a / 0.1) * fo, s, 0, 1)
    if k == 'slideL':
        return (min(1, a / 0.1) * fo, 1, -1200 * (1 - ease(a / 0.32)), 1)
    if k == 'wipe':
        return (fo, 1, 0, ease(a / 0.4))
    return (min(1, a / 0.5) * fo, 1, 0, 1)


def disegna(t):
    fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    lg = LOGO if t > 0.15 else None
    if lg: fr.alpha_composite(lg, (24, 40))
    for e in E:
        s = stato(e, t)
        if not s: continue
        al, sc, dx, vis = s; im = e['img']
        if vis < 1: im = im.crop((0, 0, max(1, int(im.width * vis)), im.height)); cx = e['cx'] - e['img'].width / 2 + im.width / 2
        else: cx = e['cx']
        if abs(sc - 1) > 0.005: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
        if al < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * al)))
        fr.alpha_composite(im, (int(cx + dx - im.width / 2), int(e['cy'] - im.height / 2)))
        if e is E[9 - 0] and False: pass
    # contatore delle ore
    if CONTA['t0'] - 0.1 <= t < 20.3:
        p = min(1, max(0, (t - CONTA['t0']) / (CONTA['t1'] - CONTA['t0']))); n = int(round(150 * (1 - (1 - p) ** 2)))
        im = inclina(testo(str(n), ANTON(300), BIANCO), -4)
        if t >= CONTA['t1']:
            a = t - CONTA['t1']; sc = 1 + 0.12 * math.exp(-a * 8) * math.cos(a * 30)
            im = im.resize((int(im.width * sc), int(im.height * sc)))
        fr.alpha_composite(im, (int(CONTA['cx'] - 80 - im.width / 2), int(CONTA['cy'] - im.height / 2)))
    # lampo bianco a ogni stacco
    for a, b, _ in SC[1:]:
        if 0 <= t - a < 0.12:
            fl = Image.new('RGBA', (W, H), (255, 255, 255, int(200 * (1 - (t - a) / 0.12)))); fr.alpha_composite(fl)
    return fr


def grafica():
    out = M + 'grafica.mov'
    if os.path.exists(out): return out
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'qtrle', out], stdin=subprocess.PIPE)
    for i in range(int(DUR * FPS)):
        p.stdin.write(disegna(i / FPS).tobytes())
    p.stdin.close(); p.wait(); return out


def fondo():
    out = M + 'fondo.mp4'
    if os.path.exists(out): return out
    parti = []
    for a, b, c in SC:
        d = b - a; o = M + f'f_{c}.mp4'
        if c == 'fine':
            run('ffmpeg', '-v', 'error', '-y', '-loop', 1, '-i', M + 'fondo_fine.png', '-t', d, '-vf',
                f"scale=1188:2112,zoompan=z='1+0.0015*on':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{H}:fps={FPS},format=yuv420p", '-r', FPS, '-c:v', 'libx264', '-crf', 16, o)
        else:
            run('ffmpeg', '-v', 'error', '-y', '-i', L + f'clip/{c}.mp4', '-t', d, '-an', '-vf',
                f'scale=1098:1920,crop=1080:1920,eq=contrast=1.06:saturation=1.08,colorbalance=gs=0.03:bs=0.02,fps={FPS},format=yuv420p',
                '-c:v', 'libx264', '-crf', 16, o)
        parti.append(o)
    with open(M + 'lista.txt', 'w') as f: f.write(''.join(f"file '{p}'\n" for p in parti))
    run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', 0, '-i', M + 'lista.txt', '-c', 'copy', out); return out


def audio():
    out = M + 'audio.wav'; t5 = 26.45
    wh = [L + f'audio/whoosh{i % 3}.mp3' for i in range(4)]
    tagli = [a for a, b, c in SC[1:]]
    ins = ['-i', L + 'audio/voce.wav', '-i', L + 'audio/musica.wav'] + sum([['-i', w] for w in wh], [])
    fc = ['[0:a]adelay=0|0,apad=whole_dur=%s[v]' % DUR,
          f'[1:a]atrim=0:{DUR},volume=-21dB,afade=in:d=0.4,afade=out:st={DUR - 2.2}:d=2.2[m]']
    for i, a in enumerate(tagli):
        ms = int(max(0, a - 0.35) * 1000); fc.append(f'[{i + 2}:a]volume=-12dB,adelay={ms}|{ms}[w{i}]')
    fc.append('[v][m]' + ''.join(f'[w{i}]' for i in range(len(tagli))) + f'amix=inputs={2 + len(tagli)}:normalize=0:duration=first,atrim=0:{DUR}[a]')
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ar', 48000, '-ac', 2, M + 'audio_grezzo.wav')
    s = subprocess.run(['ffmpeg', '-i', M + 'audio_grezzo.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    import re
    g = {k: re.search(k + r':\s+(-?[\d.]+)', s).group(1) for k in ('Input Integrated', 'Input True Peak', 'Input LRA', 'Input Threshold')}
    run('ffmpeg', '-v', 'error', '-y', '-i', M + 'audio_grezzo.wav', '-af',
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={g['Input Integrated']}:measured_TP={g['Input True Peak']}:measured_LRA={g['Input LRA']}:measured_thresh={g['Input Threshold']}:linear=true",
        '-ar', 48000, out)
    return out


AV = dict(t=26.45, crop='crop=1080:1080:440:0', h=760)   # testa e spalle, taglio fuori quadro in basso


def finale():
    nome = R + 'output/PDRO_Permessi_studio_2027_graduatoria_9x16.mp4'
    av = L + 'avatar/avatar.webm'
    fc = (f"[0:v][1:v]overlay=0:0[g];"
          f"[2:v]format=rgba,{AV['crop']},scale=-1:{AV['h']},setpts=PTS+{AV['t']}/TB,split[av][av2];"
          f"[av2]lutrgb=r=255:g=255:b=255,colorchannelmixer=aa=0.5,gblur=sigma=14[alone];"
          f"[g][alone]overlay=x=W-w+30:y=H-h+20:eof_action=repeat:enable='gte(t,{AV['t']})'[g2];"
          f"[g2][av]overlay=x=W-w+30:y=H-h+20:eof_action=repeat:enable='gte(t,{AV['t']})',format=yuv420p[v]")
    run('ffmpeg', '-v', 'error', '-y', '-i', fondo(), '-i', grafica(), '-c:v', 'libvpx-vp9', '-i', av, '-i', audio(), '-filter_complex', fc,
        '-map', '[v]', '-map', '3:a', '-t', DUR, '-c:v', 'libx264', '-crf', 18, '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', FPS,
        '-c:a', 'aac', '-b:a', '192k', '-map_metadata', -1, '-movflags', '+faststart', nome)
    print(nome)


if __name__ == '__main__':
    if 'prova' in sys.argv:
        for t in map(float, sys.argv[2:]): disegna(t).save(M + f'prova_{t}.png')
        sys.exit()
    fondo_fine(); finale()
