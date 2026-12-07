"""Motore comune dei piloti delle nuove serie (reel 9:16 per l'AOUP).
Ogni pilota scrive solo la regia: scene, elementi grafici, fondo di chiusura, colori.
Livelli: clip animate (lavoro/clip/N.mp4) -> grafica disegnata fotogramma per fotogramma -> avatar webm in chiusura.
Avatar: testa e spalle, taglio fuori quadro in basso, alone chiaro; mai una cornice."""
import math, os, random, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1080, 1920, 25
QUI = os.path.dirname(os.path.abspath(__file__)) + '/'
LOGO_PNG = QUI + '../../pdro-bugiardino-dati-alla-mano/logo_cisl_fp_padova_rovigo.png'
CONTATTI = [('Achille Pagliaro', '391 127 1018'), ('Giovanna Vullo', '389 928 5301')]
MAIL = 'cisl.fp@aopd.veneto.it'
MOTTO = 'Conoscenze. Competenze. Opportunità.'


def run(*a):
    subprocess.run([str(x) for x in a], check=True)


def durata(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)


# ---------- pezzi grafici generici ----------
def testo(s, f, col, ombra=False, alone=None, stroke=0, scol=None):
    b = f.getbbox(s); w, h = b[2] - b[0] + 24, b[3] + 24
    im = Image.new('RGBA', (w + 24, h + 24), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if ombra or alone:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0))
        c = (alone or (0, 0, 0)) + (190,)
        ImageDraw.Draw(sh).text((12 - b[0] + (3 if ombra else 0), 12 + (5 if ombra else 0)), s, font=f, fill=c,
                                stroke_width=6 if alone else 0, stroke_fill=c)
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(im)
    d.text((12 - b[0], 12), s, font=f, fill=col, stroke_width=stroke, stroke_fill=scol)
    return im


def ruota(im, g): return im.rotate(g, resample=Image.BICUBIC, expand=True) if g else im


def pila(righe, gap=-14, allinea='c'):
    w = max(r.width for r in righe); h = sum(r.height for r in righe) + gap * (len(righe) - 1)
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); y = 0
    for r in righe:
        x = 0 if allinea == 'l' else int((w - r.width) / 2); im.alpha_composite(r, (x, y)); y += r.height + gap
    return im


def carta(w, h, seed, fondo=(238, 224, 192), macchia=(214, 192, 146), bruciato=(120, 80, 40), bordo=None, frast=4, ombra=True):
    """foglio di carta con macchie e bordo scurito; bordo = funzione(draw, pad, w, h) per filetti e ornamenti"""
    r = random.Random(seed); pad = 34
    im = Image.new('RGBA', (w + 2 * pad, h + 2 * pad), (0, 0, 0, 0))
    pts = []
    for x in range(0, w + 1, 18): pts.append((pad + x, pad + r.uniform(-frast, frast)))
    for y in range(0, h + 1, 18): pts.append((pad + w + r.uniform(-frast, frast), pad + y))
    for x in range(w, -1, -18): pts.append((pad + x, pad + h + r.uniform(-frast, frast)))
    for y in range(h, -1, -18): pts.append((pad + r.uniform(-frast, frast), pad + y))
    if ombra:
        sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).polygon([(x + 6, y + 12) for x, y in pts], fill=(20, 10, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(12)))
    c = Image.new('RGBA', im.size, fondo + (255,)); mm = Image.new('RGBA', im.size, (0, 0, 0, 0)); dm = ImageDraw.Draw(mm)
    for _ in range(int(w * h / 2500)):
        x, y, rr = r.uniform(0, im.width), r.uniform(0, im.height), r.uniform(6, 40)
        dm.ellipse((x - rr, y - rr, x + rr, y + rr), fill=r.choice([macchia, tuple(min(255, v + 12) for v in fondo)]) + (r.randint(20, 60),))
    c = Image.alpha_composite(c, mm.filter(ImageFilter.GaussianBlur(6)))
    v = Image.new('L', im.size, 0); dv = ImageDraw.Draw(v)
    for i in range(22): dv.rectangle((pad + i, pad + i, pad + w - i, pad + h - i), outline=int(150 * (1 - i / 22) ** 2))
    c = Image.composite(Image.new('RGBA', im.size, bruciato + (255,)), c, v.filter(ImageFilter.GaussianBlur(4)))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).polygon(pts, fill=255)
    im.paste(c, (0, 0), m)
    if bordo: bordo(ImageDraw.Draw(im), pad, w, h)
    return im


def su_carta(contenuto, seed, pad=(50, 26), larg=None, **kw):
    w = larg or contenuto.width + 2 * pad[0]; h = contenuto.height + 2 * pad[1]
    p = carta(w, h, seed, **kw); p.alpha_composite(contenuto, (int((p.width - contenuto.width) / 2), 34 + pad[1])); return p


def logo_su_carta(lato=230, seed=3, **kw):
    lg = Image.open(LOGO_PNG).convert('RGBA'); lg.thumbnail((lato, lato))
    p = carta(lg.width + 70, lg.height + 60, seed, **kw); p.alpha_composite(lg, (69, 64)); return ruota(p, 2)


# ---------- regia ----------
class Reel:
    def __init__(self, R, SC, DUR, T_ACH, nome, musica_db=-20, sfx_db=-9, flash=(255, 236, 196), av_veloce=1.0,
                 alone=(255, 240, 200), logo=None, logo_pos=None):
        self.R = R; self.L = R + 'lavoro/'; self.M = self.L + 'montaggio/'
        os.makedirs(self.M, exist_ok=True); os.makedirs(R + 'output', exist_ok=True)
        self.SC, self.DUR, self.T_ACH, self.nome = SC, DUR, T_ACH, nome
        self.musica_db, self.sfx_db, self.flash, self.av_veloce, self.alone = musica_db, sfx_db, flash, av_veloce, alone
        self.logo, self.logo_pos = logo, logo_pos          # logo_pos(t) -> (x, y) o None
        self.E = []; self.extra = []                          # extra: funzioni (fotogramma, t)
        self.fondo_fine = None                                # funzione che salva lavoro/montaggio/fondo_fine.png
        self.AV = dict(crop='crop=1080:1080:440:0', h=760)

    def el(self, img, cx, cy, t_in, t_out=None, ing='fade'):
        if t_out is None: t_out = next(b for a, b, c in self.SC if a <= t_in < b)
        self.E.append(dict(img=img, cx=cx, cy=cy, t=t_in, out=t_out, ing=ing))

    def stato(self, e, t):
        a = t - e['t']; DUR = self.DUR
        if a < 0 or t >= e['out'] + (0.0 if e['out'] >= DUR else 0.15): return None
        fo = 1.0 if e['out'] >= DUR or t < e['out'] else max(0, 1 - (t - e['out']) / 0.15)
        k = e['ing']; ease = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
        if k == 'slam':
            p = ease(a / 0.2); return (min(1, a / 0.08) * fo, 1.45 - 0.45 * p + (0.025 * math.sin(a * 36) * math.exp(-a * 8) if a > 0.2 else 0), 0, 0, 1, 1)
        if k == 'pop':
            p = min(1, a / 0.3); return (min(1, a / 0.1) * fo, 0.6 + 0.48 * math.sin(p * math.pi / 2) - 0.08 * max(0, (p - 0.7) / 0.3), 0, 0, 1, 1)
        if k == 'slideL': return (min(1, a / 0.12) * fo, 1, -1200 * (1 - ease(a / 0.4)), 0, 1, 1)
        if k == 'slideR': return (min(1, a / 0.12) * fo, 1, 1200 * (1 - ease(a / 0.4)), 0, 1, 1)
        if k == 'vola':   # foglio che arriva dall'alto ruotando un poco
            p = ease(a / 0.5); return (min(1, a / 0.12) * fo, 1, 60 * (1 - p), -700 * (1 - p), 1, 1)
        if k == 'scrivi': return (fo, 1, 0, 0, ease(a / 0.7), 1)
        if k == 'srotola': return (min(1, a / 0.1) * fo, 1, 0, 0, 1, ease(a / 0.5))
        return (min(1, a / 0.6) * fo, 1, 0, 0, 1, 1)

    def disegna(self, t):
        fr = Image.new('RGBA', (W, H), (0, 0, 0, 0))
        if self.logo is not None and self.logo_pos:
            pos = self.logo_pos(t)
            if pos: fr.alpha_composite(self.logo, pos)
        for e in self.E:
            s = self.stato(e, t)
            if not s: continue
            al, sc, dx, dy, vx, vy = s; im = e['img']; cx, cy = e['cx'], e['cy']
            if vx < 1: im = im.crop((0, 0, max(1, int(im.width * vx)), im.height)); cx = e['cx'] - e['img'].width / 2 + im.width / 2
            if vy < 1:
                hh = max(1, int(im.height * vy)); y0 = int((im.height - hh) / 2); im = im.crop((0, y0, im.width, y0 + hh))
            if abs(sc - 1) > 0.005: im = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.BILINEAR)
            if al < 1: im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * al)))
            fr.alpha_composite(im, (int(cx + dx - im.width / 2), int(cy + dy - im.height / 2)))
        for f in self.extra: f(fr, t)
        for a, b, _ in self.SC[1:]:
            if 0 <= t - a < 0.14:
                fr.alpha_composite(Image.new('RGBA', (W, H), self.flash + (int(170 * (1 - (t - a) / 0.14)),)))
        return fr

    def grafica(self):
        out = self.M + 'grafica.mov'
        if os.path.exists(out): return out
        p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                              '-c:v', 'qtrle', out + '.tmp.mov'], stdin=subprocess.PIPE)
        for i in range(int(self.DUR * FPS)): p.stdin.write(self.disegna(i / FPS).tobytes())
        p.stdin.close(); p.wait(); os.rename(out + '.tmp.mov', out); return out

    def fondo(self, colore='eq=contrast=1.04:saturation=1.06'):
        out = self.M + 'fondo.mp4'
        if os.path.exists(out): return out
        parti = []
        for a, b, c in self.SC:
            d = b - a; o = self.M + f'f_{c}.mp4'
            if c == 'fine':
                run('ffmpeg', '-v', 'error', '-y', '-loop', 1, '-i', self.M + 'fondo_fine.png', '-t', d, '-vf',
                    f"scale=1188:2112,zoompan=z='1+0.0012*on':x='(iw-iw/zoom)/2':y='(ih-ih/zoom)/2':d=1:s={W}x{H}:fps={FPS},format=yuv420p",
                    '-r', FPS, '-c:v', 'libx264', '-crf', 16, o)
            else:
                src = self.L + f'clip/{c}.mp4'
                base = f'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920,{colore}'
                if d <= durata(src) - 0.05: fc = f'[0:v]{base},fps={FPS},format=yuv420p[v]'
                else: fc = f'[0:v]{base},fps={FPS},split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1:a=0,format=yuv420p[v]'   # avanti e indietro
                run('ffmpeg', '-v', 'error', '-y', '-i', src, '-an', '-filter_complex', fc, '-map', '[v]', '-t', d, '-c:v', 'libx264', '-crf', 16, o)
            parti.append(o)
        with open(self.M + 'lista.txt', 'w') as f: f.write(''.join(f"file '{p}'\n" for p in parti))
        run('ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', 0, '-i', self.M + 'lista.txt', '-c', 'copy', out); return out

    def audio(self, narr='audio/narr.wav', chiusura='audio/chiusura.wav', musica='audio/musica_raw.wav', sfx='audio/pagina.mp3', voci_extra=()):
        """voci_extra: [(file, istante)] per serie a più voci"""
        L, DUR, T = self.L, self.DUR, self.T_ACH; out = self.M + 'audio.wav'
        tagli = [a for a, b, c in self.SC[1:]]
        ins = ['-i', L + narr, '-i', L + chiusura, '-i', L + musica]
        for f, _ in voci_extra: ins += ['-i', L + f]
        for _ in tagli: ins += ['-i', L + sfx]
        ms = int(T * 1000); n0 = 3 + len(voci_extra)
        fc = [f'[0:a]apad=whole_dur={DUR}[n]', f'[1:a]adelay={ms}|{ms},apad=whole_dur={DUR}[c]',
              f"[2:a]atrim=0:{DUR},volume={self.musica_db}dB,afade=in:d=1.0,volume=enable='gte(t,{T})':volume=0.75,afade=out:st={DUR - 2.5}:d=2.5[m]"]
        for i, (_, t) in enumerate(voci_extra):
            d = int(t * 1000); fc.append(f'[{3 + i}:a]adelay={d}|{d}[x{i}]')
        for i, a in enumerate(tagli):
            d = int(max(0, a - 0.45) * 1000); fc.append(f'[{n0 + i}:a]volume={self.sfx_db}dB,adelay={d}|{d}[p{i}]')
        lab = '[n][c][m]' + ''.join(f'[x{i}]' for i in range(len(voci_extra))) + ''.join(f'[p{i}]' for i in range(len(tagli)))
        fc.append(lab + f'amix=inputs={3 + len(voci_extra) + len(tagli)}:normalize=0:duration=first,atrim=0:{DUR}[a]')
        run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ar', 48000, '-ac', 2, self.M + 'audio_grezzo.wav')
        s = subprocess.run(['ffmpeg', '-i', self.M + 'audio_grezzo.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        g = {k: re.search(k + r':\s+(-?[\d.]+)', s).group(1) for k in ('Input Integrated', 'Input True Peak', 'Input LRA', 'Input Threshold')}
        run('ffmpeg', '-v', 'error', '-y', '-i', self.M + 'audio_grezzo.wav', '-af',
            f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={g['Input Integrated']}:measured_TP={g['Input True Peak']}:measured_LRA={g['Input LRA']}:measured_thresh={g['Input Threshold']}:linear=true",
            '-ar', 48000, out)
        return out

    def finale(self, **kw_audio):
        nome = self.R + 'output/' + self.nome; T = self.T_ACH; AV = self.AV
        vel = f'PTS/{self.av_veloce}' if self.av_veloce != 1 else 'PTS'
        a = self.alone
        fc = (f"[0:v][1:v]overlay=0:0[g];"
              f"[2:v]format=rgba,{AV['crop']},scale=-1:{AV['h']},setpts={vel}+{T}/TB,split[av][av2];"
              f"[av2]lutrgb=r={a[0]}:g={a[1]}:b={a[2]},colorchannelmixer=aa=0.5,gblur=sigma=14[alone];"
              f"[g][alone]overlay=x=W-w+30:y=H-h+20:eof_action=repeat:enable='gte(t,{T})'[g2];"
              f"[g2][av]overlay=x=W-w+30:y=H-h+20:eof_action=repeat:enable='gte(t,{T})',format=yuv420p[v]")
        run('ffmpeg', '-v', 'error', '-y', '-i', self.fondo(), '-i', self.grafica(), '-c:v', 'libvpx-vp9', '-i', self.L + 'avatar/avatar.webm',
            '-i', self.audio(**kw_audio), '-filter_complex', fc, '-map', '[v]', '-map', '3:a', '-t', self.DUR, '-c:v', 'libx264', '-crf', 18,
            '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', FPS, '-c:a', 'aac', '-b:a', '192k', '-map_metadata', -1, '-movflags', '+faststart', nome)
        print(nome)

    def main(self, **kw_audio):
        if 'prova' in sys.argv:
            for t in map(float, sys.argv[2:]): self.disegna(t).save(self.M + f'prova_{t}.png')
            return
        if 'anteprima' in sys.argv:      # grafica sopra le immagini fisse, per controllare l'impaginazione
            ts = list(map(float, sys.argv[2:])); out = Image.new('RGB', (540 * len(ts), 960))
            for i, t in enumerate(ts):
                c = next(c for a, b, c in self.SC if a <= t < b)
                src = self.L + f'img/{c}.png' if c != 'fine' else self.M + 'fondo_fine.png'
                if c == 'fine' and not os.path.exists(src) and self.fondo_fine: self.fondo_fine()
                b = Image.open(src).convert('RGBA').resize((1080, 1930)).crop((0, 5, 1080, 1925)) if os.path.exists(src) else Image.new('RGBA', (W, H), (90, 90, 90, 255))
                b.alpha_composite(self.disegna(t)); out.paste(b.convert('RGB').resize((540, 960)), (540 * i, 0))
            out.save(self.M + 'anteprima.jpg', quality=85); print(self.M + 'anteprima.jpg'); return
        if self.fondo_fine: self.fondo_fine()
        self.finale(**kw_audio)
