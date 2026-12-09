# Montaggio dei promo «Il Volo delle Radici in regalo». Uso: python3 monta.py 1 [9x16|16x9]
import json, subprocess, sys, os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(QUI, *a)
NUM = sys.argv[1]; FMT = sys.argv[2] if len(sys.argv) > 2 else '9x16'
W, H = (1080, 1920) if FMT == '9x16' else (1920, 1080)
V = W < H
# zone sicure: 9:16 niente nei 250 px in alto e nei 420 in basso
TOP, BOT = (250, 420) if V else (90, 150)
FPS = 30
NOTTE, BLU, CREMA, ARG, ORO = (11, 27, 51), (18, 41, 74), (255, 252, 246), (201, 207, 218), (195, 154, 78)
F = dict(corsivo=P('font', 'CormorantGaramond-Italic[wght].ttf'), garamond=P('font', 'eb-garamond-latin-400-normal.ttf'),
         garamond_c=P('font', 'eb-garamond-latin-400-italic.ttf'), jost=P('font', 'Jost[wght].ttf'))
COP = [P('pacchetto', 'materiali', 'copertine', n) for n in
       ('1_il_volo_delle_radici.png', '2_mappe_silenziose.png', '3_eredita_invisibili.png')]
LAV = P('montaggio' + NUM + '_' + FMT); os.makedirs(LAV, exist_ok=True)
S = W / 1080 if V else H / 1080 * 0.95   # scala dei caratteri


def font(k, px, peso=None):
    f = ImageFont.truetype(F[k], int(px * S))
    if peso and k in ('corsivo', 'jost'):
        try: f.set_variation_by_axes([peso])
        except Exception: pass
    return f


def spaziato(d, xy, testo, f, fill, track, anchor_center=True):
    # Jost maiuscolo spaziato: lettera per lettera
    larg = sum(d.textlength(c, font=f) for c in testo) + track * (len(testo) - 1)
    x, y = xy; x = x - larg / 2 if anchor_center else x
    for c in testo:
        d.text((x, y), c, font=f, fill=fill); x += d.textlength(c, font=f) + track
    return larg


def ombra_testo(img, disegna):
    # testo con un'ombra morbida per leggerlo sulle immagini
    m = Image.new('RGBA', img.size, (0, 0, 0, 0)); disegna(ImageDraw.Draw(m), (0, 0, 0, 200))
    m = m.filter(ImageFilter.GaussianBlur(int(6 * S))); img.alpha_composite(m)
    disegna(ImageDraw.Draw(img), None)


def righe_centrate(img, righe, cy, ombra=True):
    """righe: [(testo, chiave_font, px, colore, track, interlinea)] centrate intorno a cy"""
    d = ImageDraw.Draw(img)
    alt = [int(r[2] * S * r[5]) for r in righe]; y = cy - sum(alt) / 2
    pos = []
    for r, a in zip(righe, alt): pos.append(y); y += a

    def dis(dd, col):
        for (t, k, px, c, tr, il), yy in zip(righe, pos):
            f = font(k, px, 450 if k == 'jost' else None)
            if tr: spaziato(dd, (W / 2, yy), t, f, col or c, tr * S)
            else: dd.text((W / 2, yy), t, font=f, fill=col or c, anchor='ma')
    if ombra: ombra_testo(img, dis)
    else: dis(d, None)


def tela(colore=None):
    return Image.new('RGBA', (W, H), colore + (255,) if colore else (0, 0, 0, 0))


def copertina(i, alt):
    c = Image.open(COP[i]).convert('RGBA'); return c.resize((int(c.width * alt / c.height), alt), Image.LANCZOS)


def incolla_copertina(img, c, cx, cy, bagliore=True):
    x, y = int(cx - c.width / 2), int(cy - c.height / 2)
    if bagliore:   # la luce calda della lanterna
        g = Image.new('RGBA', img.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(g)
        r = int(c.height * 0.75); gd.ellipse((cx - r, cy + c.height * 0.1 - r * 0.6, cx + r, cy + c.height * 0.1 + r * 0.6), fill=(255, 170, 80, 90))
        img.alpha_composite(g.filter(ImageFilter.GaussianBlur(int(c.height * 0.25))))
    sh = Image.new('RGBA', img.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle((x + 10, y + 18, x + c.width + 10, y + c.height + 18), fill=(0, 0, 0, 170))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(int(14 * S))))
    img.alpha_composite(c, (x, y))
    return x, y


def bollino(img, x, y, r):
    d = ImageDraw.Draw(img); d.ellipse((x - r, y - r, x + r, y + r), fill=ORO + (255,), outline=CREMA + (255,), width=max(2, int(r * 0.05)))
    f = font('jost', r * 0.36 / S, 500)
    d.text((x, y - r * 0.2), 'IN', font=f, fill=NOTTE, anchor='mm'); d.text((x, y + r * 0.22), 'REGALO', font=f, fill=NOTTE, anchor='mm')


def tre_copertine(img, cy, alt, regalo=True, bagliore=False):
    cs = [copertina(i, alt) for i in range(3)]; gap = int(alt * 0.12)
    tot = sum(c.width for c in cs) + 2 * gap; x = (W - tot) / 2; pos = []
    for c in cs:
        incolla_copertina(img, c, x + c.width / 2, cy, bagliore); pos.append((x, cy - c.height / 2, c)); x += c.width + gap
    if regalo:
        x0, y0, c = pos[0]; bollino(img, int(x0 + c.width * 0.86), int(y0 + c.height * 0.1), int(alt * 0.2))


def cartello_offerta(img, riga1='FINO A LUNEDÌ 14 DICEMBRE, ORE 20'):
    if V:
        righe_centrate(img, [(riga1, 'jost', 40, ORO, 4, 1.7), ('Il Volo delle Radici, in regalo', 'corsivo', 92, CREMA, 0, 1.25),
                             ('a chi viene il 22 e compra Eredità Invisibili', 'garamond', 44, ARG, 0, 1.3)], 560)
        tre_copertine(img, 1080, 400)
    else:
        righe_centrate(img, [(riga1, 'jost', 40, ORO, 4, 1.7), ('Il Volo delle Radici, in regalo', 'corsivo', 92, CREMA, 0, 1.25),
                             ('a chi viene il 22 e compra Eredità Invisibili', 'garamond', 44, ARG, 0, 1.3)], 255)
        tre_copertine(img, 640, 380)


def chiusura(img):
    cy = (TOP + H - BOT) / 2
    righe_centrate(img, [('MARTEDÌ 22 DICEMBRE · ORE 16:30', 'jost', 46, ORO, 5, 2.0), ('Patronato dell\'Arcella · Padova', 'corsivo', 80, CREMA, 0, 1.6),
                         ('Prenota e aderisci dal link', 'garamond', 50, ARG, 0, 1.3)], cy, ombra=False)


def etichetta(img, testo):
    y = TOP + 40 * S if V else TOP + 10
    # alone scuro dietro all'etichetta, per leggerla anche sul cielo chiaro
    g = Image.new('RGBA', img.size, (0, 0, 0, 0)); cy0 = y + 52 * S
    ImageDraw.Draw(g).ellipse((W / 2 - 520 * S, cy0 - 110 * S, W / 2 + 520 * S, cy0 + 110 * S), fill=NOTTE + (105,))
    img.alpha_composite(g.filter(ImageFilter.GaussianBlur(int(75 * S))))
    righe_centrate(img, [(testo, 'jost', 44, ORO, 6, 1.2)], y + 30 * S)


def citazione(img, righe, cy, px=78):
    righe_centrate(img, [(r, 'corsivo', px, CREMA, 0, 1.3) for r in righe], cy)


# ---------- sorgenti video ----------
def fondo_clip(nome, t0, dur, fy=0.5, zoom=0.0):
    """filtro che porta una clip a W×H coprendo il quadro (fy: dove tenere il centro in verticale), con un lento zoom"""
    src = P('clip', nome + '.mp4')
    z = f",zoompan=z='1+{zoom}*on/({dur}*{FPS})':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS}" if zoom else ''
    vf = (f"setpts=PTS-STARTPTS,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase,"
          f"crop={W}:{H}:(iw-{W})/2:(ih-{H})*{fy}{z},setsar=1")
    return ['-ss', str(t0), '-t', str(dur), '-i', src], vf


def fermo(nome, t, out, scuro=0.55, sfoca=6, fy=0.5):
    """un fotogramma della clip, portato a W×H, scurito e sfocato: fa da fondo alle soste"""
    tmp = os.path.join(LAV, 'f.png')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(t), '-i', P('clip', nome + '.mp4'), '-frames:v', '1', tmp], check=True)
    im = Image.open(tmp).convert('RGB'); s = max(W / im.width, H / im.height)
    im = im.resize((math.ceil(im.width * s), math.ceil(im.height * s)), Image.LANCZOS)
    x = (im.width - W) // 2; y = int((im.height - H) * fy); im = im.crop((x, y, x + W, y + H))
    if sfoca: im = im.filter(ImageFilter.GaussianBlur(sfoca))
    im = Image.blend(im, Image.new('RGB', im.size, NOTTE), 1 - scuro)
    im.convert('RGBA').save(out); return out


def scena(idx, dur, fondo, sopra=None, zoom=0.04):
    """fondo: ('clip', nome, t0, fy) | ('img', png) | ('tinta',) ; sopra: png RGBA. Scrive scenaNN.mp4"""
    out = os.path.join(LAV, f'scena{idx:02d}.mp4'); args = []; fc = []
    rifai = os.environ.get('RIFAI', '')
    if os.path.exists(out) and rifai != 'tutto' and str(idx) not in rifai.split(','): return out
    if fondo[0] == 'clip':
        a, vf = fondo_clip(fondo[1], fondo[2], dur, fondo[3]); args += a
        extra = ',' + fondo[4] if len(fondo) > 4 and fondo[4] else ''
        fc.append(f'[0:v]{vf}{extra}[b]')
    else:
        png = fondo[1] if fondo[0] == 'img' else None
        if png is None:
            png = os.path.join(LAV, f'tinta{idx}.png'); sfumato_notte().save(png)
        args += ['-loop', '1', '-t', str(dur), '-i', png]
        n = int(dur * FPS)
        fc.append(f"[0:v]scale={W * 2}:{H * 2},zoompan=z='1+{zoom}*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},setsar=1[b]")
    if sopra:
        args += ['-loop', '1', '-t', str(dur), '-i', sopra]
        fc.append(f'[1:v]format=rgba,fade=in:st=0:d=0.5:alpha=1[s];[b][s]overlay=0:0:format=auto[v]')
    else: fc.append('[b]null[v]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', ';'.join(fc), '-map', '[v]', '-t', str(dur),
                    '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '16', '-pix_fmt', 'yuv420p', out], check=True)
    return out


def sfumato_notte():
    # blu notte con un solo punto di luce calda, molto tenue
    im = Image.new('RGB', (W, H), NOTTE); g = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(g)
    r = int(min(W, H) * 0.7); d.ellipse((W / 2 - r, H * 0.55 - r, W / 2 + r, H * 0.55 + r), fill=BLU + (255,))
    im.paste(g.filter(ImageFilter.GaussianBlur(r // 2)), (0, 0), g.filter(ImageFilter.GaussianBlur(r // 2)))
    return im.convert('RGBA')


def png(img, nome):
    p = os.path.join(LAV, nome); img.save(p); return p


# ---------- sottotitoli ----------
def blocchi_sottotitoli(parole, spenti):
    """gruppi di parole lunghi al massimo ~34 caratteri, interrotti a fine frase"""
    out = []; cur = []
    for w in parole:
        if any(a <= w['t0'] < b for a, b in spenti): continue
        cur.append(w); testo = ' '.join(x['text'] for x in cur)
        if len(testo) > 30 or w['text'][-1] in '.?!:»' or (w['text'][-1] == ',' and len(testo) > 18):
            out.append((cur[0]['t0'], cur[-1]['t1'] + 0.15, testo)); cur = []
    if cur: out.append((cur[0]['t0'], cur[-1]['t1'] + 0.15, ' '.join(x['text'] for x in cur)))
    # niente buchi brevi tra un blocco e l'altro
    for i in range(len(out) - 1):
        if out[i + 1][0] - out[i][1] < 0.35: out[i] = (out[i][0], out[i + 1][0], out[i][2])
    return out


def srt(blocchi, path):
    def tc(t):
        ms = int(round(t * 1000)); return f'{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}'
    with open(path, 'w') as f:
        for i, (a, b, t) in enumerate(blocchi, 1): f.write(f'{i}\n{tc(a)} --> {tc(b)}\n{t}\n\n')


def png_sottotitolo(testo, i):
    img = tela(); y = H - BOT - (95 * S if V else 60 * S)
    f = font('garamond', 54 if V else 50)

    def dis(d, col):
        d.text((W / 2, y), testo, font=f, fill=col or CREMA, anchor='ms')
    ombra_testo(img, dis); ombra_testo(img, dis)
    return png(img, f'sub{i:02d}.png')


# ---------- montaggio finale ----------
def unisci(scene, durate, dissolvenza, sottotitoli, audio, out):
    args = []; fc = []
    for s in scene: args += ['-i', s]
    t = durate[0]; prev = '[0:v]'
    for i in range(1, len(scene)):
        off = t - dissolvenza
        fc.append(f'{prev}[{i}:v]xfade=transition=fade:duration={dissolvenza}:offset={off:.3f}[x{i}]'); prev = f'[x{i}]'
        t = off + durate[i]
    n = len(scene)
    for j, (a, b, p) in enumerate(sottotitoli):
        args += ['-i', p]
        fc.append(f"{prev}[{n + j}:v]overlay=0:0:enable='between(t,{a:.3f},{b:.3f})'[y{j}]"); prev = f'[y{j}]'
    # grana fine da pellicola
    fc.append(f'{prev}noise=alls=5:allf=t,format=yuv420p[v]')
    args += ['-i', audio]
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *args, '-filter_complex', ';'.join(fc), '-map', '[v]', '-map', f'{n + len(sottotitoli)}:a',
                    '-r', str(FPS), '-c:v', 'libx264', '-preset', 'slow', '-crf', '21', '-maxrate', '14M', '-bufsize', '28M', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', out], check=True)
    return t


if __name__ == '__main__':
    import importlib.util
    spec = importlib.util.spec_from_file_location('v', P(f'video{NUM}.py')); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    m.costruisci(sys.modules[__name__])
