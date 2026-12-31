"""Motore «cinema» (Natale 2026): scene in dissolvenza, grana, vignettatura, neve, poche parole in Cormorant.
Ogni progetto ha un monta.py con: W,H fissi 1080x1920, SCENE, TESTI, VOCE (tagli), MUSICA. Vedi pdro-natale-2026-il-posto-a-tavola."""
import os, sys, math, re, subprocess
from multiprocessing import Pool
import numpy as np, av
from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter
W, H, FPS = 1080, 1920, 30
ease = lambda x: (lambda q: q * q * (3 - 2 * q))(min(max(x, 0), 1))
class Film:
    def __init__(s, q, dur, scene, testi, neve=lambda t: 0, logo=None, diss=.8):
        s.q, s.dur, s.scene, s.testi, s.neve, s.logo, s.diss, s.c, s.r = q, dur, scene, testi, neve, logo, diss, {}, {}
        rng = np.random.default_rng(12); s.fiocchi = rng.random((150, 6))
    def P(s, *a): return os.path.join(s.q, *a)
    def fine(s, i): return s.scene[i + 1]['t'] if i + 1 < len(s.scene) else s.dur
    def prepara(s):
        """clip a 30 fps, solo in avanti, rallentate al massimo 1,5x"""
        os.makedirs(s.P('lavoro'), exist_ok=True)
        def cmd(i, c):
            f = s.P('clip', c['clip'] + '.mp4'); d = float(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v', '-show_entries', 'stream=duration', '-of', 'csv=p=0', f]).split()[0]) - c.get('da', 0)
            r = c.get('r') or min(max((s.fine(i) + s.diss - c['t']) / d, 1), 1.5)
            return ['ffmpeg', '-v', 'error', '-y', '-ss', str(c.get('da', 0)), '-i', f, '-vf', f'setpts={r}*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:vsbmc=1,scale={W}:{H}:flags=lanczos:force_original_aspect_ratio=increase,crop={W}:{H},unsharp=5:5:0.45', '-t', str(s.fine(i) - c['t'] + s.diss + .1), '-an', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', '-g', '15', '-threads', '1', s.P('lavoro', f'c{i}.mp4')]
        L = [cmd(i, c) for i, c in enumerate(s.scene) if 'clip' in c and os.path.exists(s.P('clip', c['clip'] + '.mp4')) and not os.path.exists(s.P('lavoro', f'c{i}.mp4'))]  # per rifare una clip si cancella lavoro/cN.mp4
        with Pool(4) as p: p.map(_run, L, 1)
    def video(s, i, dt):
        n = int(dt * FPS); r = s.r.get(i)
        if r is None or n < r[1]: 
            ct = av.open(s.P('lavoro', f'c{i}.mp4')); r = s.r[i] = [ct.decode(video=0), -1, None]
        while r[1] < n:
            try: r[2] = next(r[0]).to_image()
            except StopIteration: break
            r[1] += 1
        ultimo = r[1]; im = r[2]
        if ultimo < 0: raise RuntimeError(i)
        return im
    def quadro(s, i, t):
        c = s.scene[i]; dt = max(0, t - c['t']); d = s.fine(i) + s.diss - c['t']; u = dt / d
        if 'clip' in c: im = s.video(i, dt)
        elif 'img' in c:
            if i not in s.c: s.c[i] = Image.open(s.P('img', c['img'] + '.png')).convert('RGB')
            im = s.c[i]
        else:
            if i not in s.c:
                y, x = np.mgrid[0:H, 0:W]; g = np.clip(1 - np.hypot((x - 540) / 900, (y - 1000) / 1300), 0, 1)[..., None]; s.c[i] = Image.fromarray(np.uint8(np.array(c['col'][0]) * (1 - g) + np.array(c['col'][1]) * g))
            return s.c[i]
        z0, z1 = c.get('z', (1.0, 1.10)); z = z0 + (z1 - z0) * u; cx, cy = c.get('c', (.5, .5)); w = min(im.width, im.height * W / H) / z; h = w * H / W
        x = min(max(im.width * cx - w / 2, 0), im.width - w); y = min(max(im.height * cy - h / 2, 0), im.height - h)
        return im.resize((W, H), Image.BICUBIC, box=(x, y, x + w, y + h))
    def font(s, px, it, w):
        k = ('f', px, it, w)
        if k not in s.c: s.c[k] = ImageFont.truetype(s.P('font', 'CormorantGaramond%s[wght].ttf' % ('-Italic' if it else '')), px); s.c[k].set_variation_by_axes([w])
        return s.c[k]
    def scritta(s, x):
        k = ('t', x['s'], x['px'])
        if k not in s.c:
            f = s.font(x['px'], x.get('it', False), x.get('w', 600)); righe = x['s'].split('\n'); h = int(x['px'] * 1.08); im = Image.new('RGBA', (W, h * len(righe) + 120), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            for j, r in enumerate(righe):
                l = d.textlength(r, font=f); assert l <= 960, (r, l); d.text(((W - l) / 2, 50 + j * h), r, font=f, fill=x.get('col', (255, 250, 240)))
            a = im.getchannel('A').filter(ImageFilter.GaussianBlur(16)).point(lambda v: min(255, int(v * 1.5))); o = Image.new('RGBA', im.size, x.get('ombra', (0, 0, 0)) + (0,)); o.putalpha(a); o.alpha_composite(im); s.c[k] = o
        return s.c[k]
    def fr(s, t):
        i = max(j for j, c in enumerate(s.scene) if c['t'] <= t + 1e-6); L = s.quadro(i, t); d = t - s.scene[i]['t']
        ds = s.scene[i].get('diss', s.diss)  # 'diss' per scena: stacchi più rapidi della dissolvenza del film
        if i and d < ds: L = Image.blend(s.quadro(i - 1, t), L, ease(d / ds))
        A = np.asarray(L, np.float32)
        if 'vig' not in s.c:
            y, x = np.mgrid[0:H, 0:W]; s.c['vig'] = np.float32(1 - .42 * np.clip(np.hypot((x - 540) / 760, (y - 960) / 1260) - .45, 0, 1) ** 1.4)[..., None]; g = np.random.default_rng(3); s.c['gr'] = [np.float32(g.normal(0, 3.0, (H, W, 1))) for _ in range(6)]
        buio = ease(t / 1.4) * ease((s.dur - t) / 1.6); A = A * s.c['vig'] + s.c['gr'][int(t * FPS) % 6]
        v = max((x.get('velo', 0) * s.alfa(x, t) for x in s.testi), default=0)
        if v > 0:
            if 'vl' not in s.c: s.c['vl'] = np.float32(np.clip(1.25 - np.arange(H) / 1000, 0, 1))[:, None, None]
            A = A * (1 - v * s.c['vl'])
        L = Image.fromarray(np.uint8(np.clip(A, 0, 255)))
        n = s.neve(t)
        if n > 0:
            G = Image.new('L', (W // 2, H // 2)); dr = ImageDraw.Draw(G)
            for a, b, c, e, f, g in s.fiocchi[:int(150 * min(n, 1))]:
                r = 1 + 4 * c ** 3; y = (b * 1100 + t * (26 + 70 * c)) % 1040 - 40; x = (a * 620 + 26 * math.sin(t * (.4 + e) + f * 6) + t * 7) % 600 - 30; dr.ellipse([x - r, y - r, x + r, y + r], fill=int(110 + 130 * g))
            G = G.filter(ImageFilter.GaussianBlur(1.2)).resize((W, H), Image.BILINEAR); G = ImageChops.multiply(G, s.finestra()) if getattr(s, 'vetro', None) else G; L.paste((255, 240, 212), (0, 0), G)
        for x in s.testi:
            a = s.alfa(x, t)
            if a > .01:
                im = s.scritta(x) if 's' in x else s.targa(x); im = im.copy() if a < .995 else im
                if a < .995: im.putalpha(im.getchannel('A').point(lambda q: int(q * a)))
                L.paste(im, ((W - im.width) // 2, int(x['y'] + 14 * (1 - ease((t - x['da']) / 1.2)))), im)
        return L if buio > .999 else Image.blend(Image.new('RGB', (W, H)), L, buio)
    def finestra(s):
        """neve solo dentro il riquadro s.vetro = (x0, y0, x1, y1), con bordo morbido"""
        if 'fin' not in s.c: m = Image.new('L', (W, H)); ImageDraw.Draw(m).rectangle(s.vetro, fill=255); s.c['fin'] = m.filter(ImageFilter.GaussianBlur(24))
        return s.c['fin']
    def alfa(s, x, t): return ease((t - x['da']) / x.get('su', .9)) * ease((x.get('a', 1e9) - t) / .7)
    def targa(s, x):
        if 'targa' not in s.c:
            l = Image.open(s.P(s.logo)).convert('RGBA'); w = x.get('largo', 380); l = l.resize((w, round(l.height * w / l.width)), Image.LANCZOS); c = Image.new('RGBA', (w + 70, l.height + 56), (0, 0, 0, 0)); ImageDraw.Draw(c).rounded_rectangle([0, 0, c.width - 1, c.height - 1], 28, fill=(255, 255, 255)); c.alpha_composite(l, (35, 28)); s.c['targa'] = c
        return s.c['targa']
    def pezzo(s, a):
        i, da, b = a; o = s.P('lavoro', f'p{i}.mp4'); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', '30', '-i', '-', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '21', '-pix_fmt', 'yuv420p', '-threads', '1', o], stdin=subprocess.PIPE)
        for n in range(da, b): p.stdin.write(s.fr(n / FPS).tobytes())
        p.stdin.close(); assert p.wait() == 0; s.r.clear(); return o
    def render(s):
        N = int(s.dur * FPS); k = 12; st = [round(N * i / k) for i in range(k + 1)]
        global _F; _F = s
        with Pool(4) as po: out = po.map(_pezzo, [(i, st[i], st[i + 1]) for i in range(k)], 1)
        open(s.P('lavoro', 'l.txt'), 'w').write(''.join(f"file '{o}'\n" for o in out)); _run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', s.P('lavoro', 'l.txt'), '-c', 'copy', s.P('lavoro', 'muto.mp4')]); [os.remove(o) for o in out]
    def audio(s, voce, musica, volume, nome):
        """voce: (da, a, quando) nel grezzo -> nel video; volume: espressione ffmpeg per la musica"""
        f = [f'[0:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-15.5:TP=-2:LRA=11,aresample=48000,asplit={len(voce)}' + ''.join(f'[a{i}]' for i in range(len(voce)))]
        for i, (a, b, q) in enumerate(voce): f.append(f'[a{i}]atrim={a}:{b},asetpts=PTS-STARTPTS,afade=t=in:d=0.03,afade=t=out:st={b - a - .12}:d=0.12,adelay={int(q * 1000)}:all=1[b{i}]')
        f.append(''.join(f'[b{i}]' for i in range(len(voce))) + f'amix=inputs={len(voce)}:normalize=0:duration=longest,aresample=48000:async=1:first_pts=0,apad,atrim=0:{s.dur},asplit[v][sc]')
        f.append(f"[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{s.dur},volume='{volume}':eval=frame,afade=t=in:d=1.2,afade=t=out:st={s.dur - 3}:d=3[m0]"); f.append('[m0][sc]sidechaincompress=threshold=0.02:ratio=2.6:attack=120:release=1100[m]'); f.append('[v][m]amix=inputs=2:normalize=0:duration=first,alimiter=limit=0.8:level=disabled[o]')
        o = s.P('output', nome + '_9x16.mp4'); os.makedirs(s.P('output'), exist_ok=True)
        _run(['ffmpeg', '-v', 'error', '-y', '-i', s.P('voce', 'voce.mp3'), '-i', s.P('musica', musica), '-i', s.P('lavoro', 'muto.mp4'), '-filter_complex', ';'.join(f), '-map', '2:v', '-map', '[o]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-t', str(s.dur), o])
        r = subprocess.run(['ffmpeg', '-i', o, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr; print(o, re.findall(r'I:\s+(-?[\d.]+) LUFS', r)[-1], re.findall(r'Peak:\s+(-?[\d.]+)', r)[-1])
    def largo(s, nome):
        _run(['ffmpeg', '-v', 'error', '-y', '-i', s.P('output', nome + '_9x16.mp4'), '-filter_complex', '[0:v]split[a][b];[a]scale=480:-2,crop=480:270,gblur=sigma=14,scale=1920:1080,eq=brightness=-0.10:saturation=0.9[f];[b]scale=-2:1080:flags=lanczos[c];[f][c]overlay=(W-w)/2:0,format=yuv420p', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'copy', '-movflags', '+faststart', s.P('output', nome + '_16x9.mp4')])
    def main(s, voce, musica, volume, nome):
        a = sys.argv[1:]
        if 'prepara' in a: s.prepara()
        elif 'anteprima' in a:
            for t in map(float, a[1:]): s.fr(t).resize((360, 640), Image.LANCZOS).save(s.P('lavoro', f'ant_{t:05.2f}.jpg'), quality=88)
        elif 'audio' in a: s.audio(voce, musica, volume, nome)
        elif 'largo' in a: s.largo(nome)
        else: s.render()
def _pezzo(a): return _F.pezzo(a)
def _run(c): subprocess.run(c, check=True)
