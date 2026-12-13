"""Montaggio del video Perseo Sirio (provinciale, senza avatar).
Voce Luca Ward (HeyGen passante, eleven_v4) con [pause] fra le 7 scene, atempo 1,16.
Sfondi: clip Higgsfield (clip/cN.mp4) o, se manca, l'immagine img/cN.png con zoom lento.
Grafiche CISL (titoli corsivi su pennellata gialla, card verdi, banner oro) agganciate alle parole del narratore.
    python3 monta.py            -> output/Perseo_Sirio_CISL_FP_9x16.mp4 e _16x9.mp4"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
LAV = f'{QUI}/output/_lav'
os.makedirs(LAV, exist_ok=True)
W, H, FPS = 1080, 1920, 30
ATEMPO, LEAD, CODA = 1.16, 0.6, 5.0
ANTON = f'{QUI}/../cisl-fp-pictures-stagione-2/font/Anton-Regular.ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
INTERB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
LOGO = f'{QUI}/../strumenti/oggetti/logo_card.png'
VERDE, VERDES, GIALLO, BIANCO, ORO = (8, 92, 46), (6, 52, 30), (255, 214, 0), (255, 255, 255), (232, 178, 58)


def sh(*a):
    subprocess.run(a, check=True)


def font(f, s):
    return ImageFont.truetype(f, s)


# ---------- voce e tempi ----------
def voce():
    d = json.load(open(f'{QUI}/voce/ward.json'))
    ws = [w for w in d['word_timestamps'] if w['word'] not in ('<start>', '<end>')]
    sh('ffmpeg', '-v', 'error', '-y', '-i', f'{QUI}/voce/ward-grezzo.mp3', '-af',
       f'atempo={ATEMPO},adelay={int(LEAD * 1000)}:all=1', '-ar', '48000', f'{LAV}/voce.wav')
    t = lambda x: LEAD + x / ATEMPO
    parole = [(w['word'], t(w['start']), t(w['end'])) for w in ws]
    tagli = [(s + e) / 2 for p, s, e in parole if p == '[pause]']
    fine_voce = max(e for p, s, e in parole if p != '[pause]')
    return [p for p in parole if p[0] != '[pause]'], tagli, fine_voce


def quando(parole, pezzo, dopo=0.0):
    """inizio della prima parola che contiene `pezzo` dopo il tempo `dopo`"""
    for p, s, e in parole:
        if s >= dopo and pezzo.lower() in p.lower():
            return s
    sys.exit(f'parola non trovata: {pezzo} dopo {dopo:.1f}')


# ---------- grafiche ----------
def corsivo(im, k=0.18):
    w, h = im.size
    pad = int(h * k)
    out = Image.new('RGBA', (w + pad, h), (0, 0, 0, 0))
    out.paste(im, (pad, 0))
    return out.transform(out.size, Image.AFFINE, (1, k, -pad * 0, 0, 1, 0), Image.BICUBIC)


def testo_img(t, f, col, ombra=True):
    b = f.getbbox(t)
    w, h = b[2] - b[0] + 40, b[3] - b[1] + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if ombra:
        sh_ = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        ImageDraw.Draw(sh_).text((20 - b[0] + 5, 20 - b[1] + 6), t, font=f, fill=(0, 0, 0, 170))
        im = Image.alpha_composite(im, sh_.filter(ImageFilter.GaussianBlur(6)))
        d = ImageDraw.Draw(im)
    d.text((20 - b[0], 20 - b[1]), t, font=f, fill=col)
    return im


def pennellata(w, h, col, seme=1):
    """rettangolo con bordi irregolari, come la pennellata gialla dei volantini"""
    import random
    r = random.Random(seme)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    pts = []
    for i in range(13):
        pts.append((int(w * i / 12), r.randint(0, int(h * 0.12))))
    for i in range(12, -1, -1):
        pts.append((int(w * i / 12), h - r.randint(0, int(h * 0.12))))
    d.polygon(pts, fill=col)
    for k in range(6):
        y = r.randint(int(h * 0.1), int(h * 0.9))
        d.line([(w - r.randint(0, 40), y), (w + 0, y + r.randint(-6, 6))], fill=col, width=r.randint(4, 10))
    return im


def titolo(righe, fname):
    """righe: [(testo, dimensione, stile)] stile: 'giallo' = testo verde scuro su pennellata gialla, 'bianco' = bianco"""
    pezzi = []
    for i, (t, s, st) in enumerate(righe):
        f = font(ANTON, s)
        if st == 'giallo':
            ti = testo_img(t, f, VERDES, ombra=False)
            pw, ph = ti.width + 60, int(ti.height * 1.02)
            p = pennellata(pw, ph, GIALLO + (255,), seme=i + len(t))
            p.alpha_composite(ti, (30, (ph - ti.height) // 2))
            pezzi.append(corsivo(p, 0.16))
        else:
            pezzi.append(corsivo(testo_img(t, f, BIANCO if st == 'bianco' else GIALLO), 0.16))
    w = max(p.width for p in pezzi)
    h = sum(p.height for p in pezzi) - 18 * (len(pezzi) - 1)
    im = Image.new('RGBA', (W, h + 20), (0, 0, 0, 0))
    y = 0
    for p in pezzi:
        im.alpha_composite(p, ((W - p.width) // 2, y))
        y += p.height - 18
    im.save(f'{LAV}/{fname}.png')
    return im.height


def scheda(righe, fname, larg=900, fondo='verde'):
    """card arrotondata: fondo verde con bordo oro (o oro con testo verde). righe: [(testo, font, dim, colore)]"""
    fs = [(t, font(f, s), c) for t, f, s, c in righe]
    hh = [f.getbbox(t)[3] - f.getbbox(t)[1] for t, f, c in fs]
    h = sum(hh) + 26 * (len(fs) - 1) + 80
    im = Image.new('RGBA', (W, h + 30), (0, 0, 0, 0))
    om = Image.new('RGBA', im.size, (0, 0, 0, 0))
    x0 = (W - larg) // 2
    ImageDraw.Draw(om).rounded_rectangle([x0 + 6, 14, x0 + larg + 6, h + 14], 34, fill=(0, 0, 0, 150))
    im = Image.alpha_composite(im, om.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(im)
    if fondo == 'oro':
        g = Image.new('RGBA', (larg, h), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g)
        for y in range(h):
            k = y / h
            gd.line([(0, y), (larg, y)], fill=(int(255 - 20 * k), int(226 - 50 * k), int(92 - 50 * k), 255))
        m = Image.new('L', (larg, h), 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, larg - 1, h - 1], 34, fill=255)
        im.paste(g, (x0, 0), m)
        d.rounded_rectangle([x0, 0, x0 + larg, h], 34, outline=(255, 246, 190), width=4)
    else:
        d.rounded_rectangle([x0, 0, x0 + larg, h], 34, fill=VERDE + (240,), outline=ORO, width=5)
    y = 40
    for (t, f, c), hl in zip(fs, hh):
        w = d.textlength(t, font=f)
        d.text(((W - w) / 2, y - f.getbbox(t)[1]), t, font=f, fill=c)
        y += hl + 26
    im.save(f'{LAV}/{fname}.png')
    return im.height


def logo():
    lg = Image.open(LOGO).convert('RGBA').crop((120, 70, 330, 190))
    lg = lg.resize((int(lg.width * 1.4), int(lg.height * 1.4)), Image.LANCZOS)
    im = Image.new('RGBA', (lg.width + 50, lg.height + 40), (0, 0, 0, 0))
    om = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0))
    ImageDraw.Draw(om).rounded_rectangle([15, 19, im.width + 15, im.height + 19], 30, fill=(0, 0, 0, 120))
    out = om.filter(ImageFilter.GaussianBlur(8))
    ImageDraw.Draw(out).rounded_rectangle([15, 15, im.width + 15, im.height + 15], 30, fill=(255, 255, 255, 255))
    out.alpha_composite(lg, (15 + 25, 15 + 20))
    out.save(f'{LAV}/logo.png')


def velo():
    """scurimento in alto (titoli) e in basso (card): leggibilità su qualsiasi sfondo"""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for y in range(H):
        a = 0
        if y < 900:
            a = int(150 * (1 - y / 900) ** 1.3)
        if y > 1150:
            a = max(a, int(170 * ((y - 1150) / 770) ** 1.4))
        d.line([(0, y), (W, y)], fill=(0, 20, 10, a))
    im.save(f'{LAV}/velo.png')


# ---------- sfondi ----------
def sfondo(n, dur, out):
    clip = f'{QUI}/clip/c{n}.mp4'
    vf = f'scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS}'
    if os.path.exists(clip):
        cd = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', clip],
                                  capture_output=True, text=True).stdout)
        if dur <= cd * 1.5:      # rallenta
            k = dur / cd
            f = f'[0:v]{vf},setpts={k:.4f}*PTS,trim=duration={dur:.3f}[v]'
        else:                    # avanti e indietro, poi rallenta
            k = dur / (2 * cd)
            f = (f'[0:v]{vf},split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1[c];'
                 f'[c]setpts={k:.4f}*PTS,trim=duration={dur:.3f}[v]')
        sh('ffmpeg', '-v', 'error', '-y', '-i', clip, '-filter_complex', f, '-map', '[v]', '-an',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out)
    else:
        fr = int(dur * FPS) + 1
        z = (f'scale=2160:-1,zoompan=z=\'1.0+0.10*on/{fr}\':x=\'iw/2-(iw/zoom/2)\':y=\'ih/2-(ih/zoom/2)\':'
             f'd={fr}:s={W}x{H}:fps={FPS},setsar=1,trim=duration={dur:.3f}')
        sh('ffmpeg', '-v', 'error', '-y', '-loop', '1', '-i', f'{QUI}/img/c{n}.png', '-vf', z,
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', out)


def main():
    parole, tagli, fine_voce = voce()
    fine = fine_voce + CODA
    bordi = [0.0] + tagli + [fine]
    print('scene:', ' '.join(f'{b:.2f}' for b in bordi))
    # sfondi con dissolvenze incrociate di 0,4 s
    X = 0.4
    for i in range(7):
        sfondo([1, 2, 3, 4, 5, 6, 7][i], bordi[i + 1] - bordi[i] + (X if i < 6 else 0), f'{LAV}/s{i + 1}.mp4')
    ins = []
    for i in range(7):
        ins += ['-i', f'{LAV}/s{i + 1}.mp4']
    f, prev, off = '', '[0:v]', 0.0
    for i in range(1, 7):
        off = bordi[i] - 0 if i == 1 else bordi[i]
        f += f'{prev}[{i}:v]xfade=transition=fade:duration={X}:offset={bordi[i]:.3f}[x{i}];'
        prev = f'[x{i}]'
    sh('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', f.rstrip(';'), '-map', prev,
       '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-t', f'{fine:.3f}', f'{LAV}/fondo.mp4')

    # grafiche: (png, inizio, fine, y, scivolamento)
    logo(); velo()
    q = lambda pz, d=0.0: quando(parole, pz, d)
    B = bordi
    G = []
    hT = titolo([('LA TUA PENSIONE', 118, 'bianco'), ('SI COSTRUISCE OGGI', 118, 'giallo')], 't1')
    G.append(('t1', q('costruisce') - 0.2, B[1], 1400))
    titolo([('FONDO PERSEO SIRIO', 112, 'giallo')], 't2a')
    scheda([('il fondo pensione dei dipendenti pubblici', INTERB, 40, BIANCO)], 't2b', 940)
    scheda([('1° MATTONE', ANTON, 64, VERDES), ('IL TUO TFR', ANTON, 104, VERDES)], 't2c', 640, 'oro')
    G += [('t2a', B[1] + 0.1, B[2], 340), ('t2b', q('fondo', B[1]) + 0.6, B[2], 510), ('t2c', q('TFR', B[1]) - 0.5, B[2], 1240)]
    scheda([('2° MATTONE', ANTON, 56, VERDES), ('1% TUO', ANTON, 110, VERDES)], 't3a', 620, 'oro')
    scheda([('3° MATTONE', ANTON, 56, VERDES), ('+1% DALL\'AMMINISTRAZIONE', ANTON, 74, VERDES)], 't3b', 940, 'oro')
    scheda([('solo se aderisci', INTERB, 46, GIALLO)], 't3c', 560)
    G += [('t3a', q('secondo', B[2]) - 0.1, B[3], 340), ('t3b', q('terzo', B[2]) - 0.1, B[3], 700),
          ('t3c', q('aderisci', B[2]) - 0.3, B[3], 1040)]
    scheda([('DEDUCIBILE', ANTON, 84, GIALLO), ('fino a 5.300 € l\'anno', INTERB, 54, BIANCO),
            ('dal reddito', INTER, 40, BIANCO)], 't4a', 860)
    titolo([('TASSE: DAL 15%', 120, 'bianco'), ('FINO AL 9%', 140, 'giallo')], 't4b')
    scheda([('sulla prestazione, con gli anni di iscrizione', INTER, 38, BIANCO)], 't4c', 960)
    t4b = q('quindici', B[3]) - 0.6
    G += [('t4a', q('deduce', B[3]) - 0.2, t4b - 0.1, 340), ('t4b', t4b, B[4], 330), ('t4c', t4b + 0.8, B[4], 760)]
    scheda([('SENZA SCOPO DI LUCRO', ANTON, 76, GIALLO), ('vigilato dalla COVIP', INTERB, 50, BIANCO)], 't5a', 860)
    G.append(('t5a', B[4] + 0.1, B[5], 340))
    for k, (parola, et) in enumerate([('sanità', 'SANITÀ'), ('regioni', 'REGIONI ED ENTI LOCALI'), ('ministeri', 'MINISTERI'),
                                     ('università', 'UNIVERSITÀ E RICERCA')]):
        scheda([(et, ANTON, 62, VERDES)], f't5c{k}', 760, 'oro')
        G.append((f't5c{k}', q(parola, B[4]) - 0.15, B[5], 1030 + k * 165))
    titolo([('ASSUNTO', 120, 'bianco'), ('DAL 2019?', 130, 'giallo')], 't6a')
    scheda([('6 MESI', ANTON, 120, VERDES), ('PER SCEGLIERE', ANTON, 66, VERDES)], 't6b', 620, 'oro')
    scheda([('Se non scegli:', INTERB, 46, BIANCO), ('adesione per silenzio-assenso', INTERB, 50, GIALLO)], 't6c', 940)
    G += [('t6a', B[5] + 0.1, B[6], 340), ('t6b', q('sei', B[5] + 1.0) - 0.1, B[6], 1060),
          ('t6c', q('Se', q('scegliere', B[5]) + 0.1) - 0.1, B[6], 1500)]
    scheda([('Prima di decidere, parlane con noi', INTERB, 50, BIANCO)], 't7a', 940)
    titolo([('IL FUTURO NON SI ASPETTA.', 96, 'bianco'), ('SI COSTRUISCE.', 138, 'giallo')], 't7b')
    scheda([('CISL FP Padova Rovigo', ANTON, 64, GIALLO), ('fp.padova.rovigo@cisl.it', INTERB, 46, BIANCO),
            ('AOUP: Achille 391 127 1018 · Giovanna Vullo 389 928 5301', INTER, 28, BIANCO),
            ('ULSS 6: Fabio Turato 335 686 5715 · Brenda Bergo 339 313 5967', INTER, 28, BIANCO),
            ('ULSS 6: Emiliano Bedon 346 743 0752 · Alessandro Piovan 335 746 9671', INTER, 28, BIANCO),
            ('IOV: Fabio Turato 335 686 5715 · ULSS 5: Carlo Cogo 335 109 9506', INTER, 28, BIANCO)], 't7c', 1040)
    t7b = q('futuro', B[6]) - 0.2
    G += [('t7a', B[6] + 0.1, t7b, 360), ('t7b', t7b, fine, 340), ('t7c', q('Padova', B[6]) - 0.2, fine, 1080)]

    # composizione
    ins = ['-i', f'{LAV}/fondo.mp4', '-loop', '1', '-i', f'{LAV}/velo.png', '-loop', '1', '-i', f'{LAV}/logo.png']
    f = '[0:v][1:v]overlay=0:0:shortest=1[b0];[b0][2:v]overlay=46:60[b1];'
    prev = '[b1]'
    for k, (nome, t0, t1, y) in enumerate(G):
        ins += ['-loop', '1', '-t', f'{fine:.3f}', '-i', f'{LAV}/{nome}.png']
        j = k + 3
        a = 0.35
        f += (f'[{j}:v]format=rgba,fade=in:st={t0:.3f}:d={a}:alpha=1,fade=out:st={t1 - 0.3:.3f}:d=0.3:alpha=1[g{k}];'
              f'{prev}[g{k}]overlay=x=\'if(lt(t,{t0:.3f}+{a}),-70*(1-(t-{t0:.3f})/{a}),0)\':y={y}'
              f':enable=\'between(t,{t0 - 0.05:.3f},{t1:.3f})\'[b{k + 2}];')
        prev = f'[b{k + 2}]'
    f += f'{prev}fade=in:st=0:d=0.5,fade=out:st={fine - 0.8:.3f}:d=0.8[v];'
    # audio: voce + musica sotto, più alta nella coda
    ins += ['-i', f'{LAV}/voce.wav', '-stream_loop', '-1', '-i', f'{QUI}/suoni/musica.wav']
    va, mu = len(G) + 3, len(G) + 4
    f += (f'[{mu}:a]atrim=0:{fine:.3f},volume=\'if(lt(t,{fine_voce:.2f}),0.16,0.34)\':eval=frame,'
          f'afade=in:st=0:d=0.8,afade=out:st={fine - 2.5:.3f}:d=2.5[m];'
          f'[{va}:a][m]amix=inputs=2:duration=longest:normalize=0,atrim=0:{fine:.3f},loudnorm=I=-16:TP=-1.5:LRA=11[a]')
    out = f'{QUI}/output/Perseo_Sirio_CISL_FP_9x16.mp4'
    sh('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', f, '-map', '[v]', '-map', '[a]', '-r', str(FPS),
       '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
       '-ar', '48000', '-t', f'{fine:.3f}', '-movflags', '+faststart', out)
    # 16:9: sfondo sfocato e verticale al centro
    o2 = out.replace('9x16', '16x9')
    sh('ffmpeg', '-v', 'error', '-y', '-i', out, '-filter_complex',
       '[0:v]split[a][b];[a]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=30:3,'
       'eq=brightness=-0.12[bg];[b]scale=-2:1080[fg];[bg][fg]overlay=(W-w)/2:0[v]', '-map', '[v]', '-map', '0:a',
       '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'copy', '-movflags', '+faststart', o2)
    json.dump({'bordi': bordi, 'grafiche': G}, open(f'{LAV}/scene.json', 'w'), indent=1)
    print(out, o2, f'{fine:.1f} s')


if __name__ == '__main__':
    main()
