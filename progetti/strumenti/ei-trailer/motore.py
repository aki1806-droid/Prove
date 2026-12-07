"""Motore comune dei trailer EI 22/12 (2–6), ricavato da trailer1.py.
Ogni trailer ha un suo script (t2.py … t6.py) che crea un Trailer e definisce le scene con il costruttore Scena.
Legge lavoro/tN/voce.wav, parole.json, capoversi.json (da voce.py) e le clip in lavoro/clip/; scrive output/trailer/.
Uso dagli script: python3 tN.py [9x16] [16x9] [srt] [copertina] [tempi]"""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = '/home/user/Prove/progetti/ei-22dic-trailer-e-sala/'
L = R + 'lavoro/'
FD = '/home/user/Prove/progetti/strumenti/eredita/font/eb/'
COP = R + 'pacchetto/materiali/copertina_fronte.png'
OUT = R + 'output/trailer/'
FPS = 30
FONDO, BLU, ARG, TESTO, ORO = (9, 21, 33), (26, 40, 54), (152, 162, 165), (238, 242, 244), (176, 141, 87)
F = lambda s, st='Regular': ImageFont.truetype(f'{FD}EBG-{st}.ttf', s)
DIM = {'9x16': (1080, 1920), '16x9': (1920, 1080)}
GRANA = 'noise=alls=5:allf=t'          # resa da pellicola, grana fine


def run(c):
    subprocess.run(c, check=True)


def durata(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)


def lufs(f):
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', f, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.search(r'I:\s+(-?[\d.]+) LUFS', r.split('Summary')[-1]).group(1))


# ---------------- grafica ----------------
def cartello(righe, fmt, y=None, corpo=None, corsivo=False, colori=None, ombra=True, centro=False, larg=None, interl=1.32):
    """PNG trasparente a pieno formato con il testo centrato (max 3 righe per blocco)."""
    Wd, Hd = DIM[fmt]
    im = Image.new('RGBA', (Wd, Hd), (0, 0, 0, 0))
    corpo = corpo or (66 if fmt == '9x16' else 58)
    f = F(corpo, 'Italic' if corsivo else 'Regular')
    larg = larg or (960 if fmt == '9x16' else (1500 if centro else 900))
    out = []
    for r_ in righe:
        parole, riga = r_.split(), ''
        for p in parole:
            prova = (riga + ' ' + p).strip()
            if f.getlength(prova) <= larg: riga = prova
            else: out.append(riga); riga = p
        out.append(riga)
    lh = int(corpo * interl)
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
        larghezza = max(f.getlength(t) for t in out)
        ImageDraw.Draw(sh).rounded_rectangle((cx - larghezza / 2 - 40, y0 - 30, cx + larghezza / 2 + 40, y0 + lh * len(out) + 10),
                                             radius=60, fill=(5, 10, 18, 120))
        sh = sh.filter(ImageFilter.GaussianBlur(22))
        sh.alpha_composite(im); im = sh
    return im


def fondo_blu(fmt, nero=False):
    Wd, Hd = DIM[fmt]
    if nero: return Image.new('RGB', (Wd, Hd), (0, 0, 0))
    im = Image.new('RGB', (Wd, Hd), FONDO)
    g = Image.new('L', (Wd, Hd), 0); dg = ImageDraw.Draw(g)
    dg.ellipse((Wd * 0.1, Hd * 0.25, Wd * 0.9, Hd * 0.75), fill=60)
    g = g.filter(ImageFilter.GaussianBlur(Wd // 5))
    im.paste(Image.new('RGB', (Wd, Hd), BLU), (0, 0), g)
    return im


def libro_png(path, x, y, h, rot=0.0, buio=0.35, caldo=0.22, ombra=True):
    """copertina vera appoggiata nella clip (coordinate 1080x1920): luce calda da destra, ombra morbida sotto."""
    if os.path.exists(path): return path
    w = int(h * 1748 / 2481)
    lib = Image.open(COP).convert('RGBA').resize((w, h), Image.LANCZOS)
    grad = Image.linear_gradient('L').rotate(90).resize((w, h))
    b = Image.new('RGBA', (w, h), (10, 8, 20, 0)); b.putalpha(Image.eval(grad, lambda g: int(150 - g * buio)))
    lib.alpha_composite(b)
    c = Image.new('RGBA', (w, h), (255, 165, 70, 0)); c.putalpha(Image.eval(grad, lambda g: int(g * caldo)))
    lib.alpha_composite(c)
    if rot: lib = lib.rotate(rot, expand=True, resample=Image.BICUBIC)
    base = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
    if ombra:
        om = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0))
        ImageDraw.Draw(om).rectangle((x + 14, y + 18, x + lib.width + 22, y + lib.height + 16), fill=(0, 0, 0, 150))
        base.alpha_composite(om.filter(ImageFilter.GaussianBlur(18)))
    base.alpha_composite(lib, (x, y))
    base.save(path)
    return path


# ---------------- trailer ----------------
class Trailer:
    def __init__(self, n, titolo, gancio, scene_cap, coda=2.3, gancio_corsivo=True, grade='', musica=(), sale_fine=True,
                 anticipo=0.25):
        self.n, self.titolo, self.gancio_testo, self.gancio_corsivo = n, titolo, gancio, gancio_corsivo
        self.GANCIO, self.CODA = 2.5, coda
        self.T = L + f't{n}/'
        self.grade, self.musica, self.sale_fine = grade, musica, sale_fine
        self.W = json.load(open(self.T + 'parole.json'))
        self.CAP = json.load(open(self.T + 'capoversi.json'))
        self.VOCE = durata(self.T + 'voce.wav')
        r = subprocess.run(['ffmpeg', '-nostdin', '-i', self.T + 'voce.wav', '-af', 'silencedetect=n=-42dB:d=0.25', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        self.SIL = [(float(b) - float(d), float(b)) for b, d in re.findall(r'silence_end: ([\d.]+) \| silence_duration: ([\d.]+)', r)]
        self.SC = scene_cap
        ks = sorted(scene_cap)
        self.N = ks[-1]
        self.INI = {k: (0.0 if k == 1 else self.cap(scene_cap[k][0])[0] - anticipo) for k in ks}
        self.FIN = {k: self.INI[k + 1] for k in ks[:-1]}
        self.FIN[self.N] = self.VOCE + coda
        self.TOT = self.G(self.FIN[self.N])
        self.scene = {}
        self.M = self.T + 'montaggio/'

    G = lambda self, t: t + self.GANCIO

    def snap(self, t):
        for a, b in self.SIL:
            if a - 0.05 <= t <= b: return b
        return t

    def _hits(self, p):
        return [w for w in self.W if re.sub(r"[^\wàèéìòù]", '', w[0].lower().replace("'", '')) == p.replace("'", '')]

    def parola(self, p, n=1, fine=False):
        h = self._hits(p)[n - 1]
        return h[2] if fine else self.snap(h[1])

    def cap(self, i):
        return self.snap(self.CAP[i - 1]['inizio']), self.CAP[i - 1]['fine']

    def scena(self, k):
        def reg(fn): self.scene[k] = fn; return fn
        return reg

    # ---------- una scena ----------
    def scena_video(self, k, fmt):
        os.makedirs(self.M, exist_ok=True)
        out = self.M + f'{fmt}_S{k:02d}.mp4'
        if os.path.exists(out): return out
        s = Scena(self, k, fmt)
        if k == 1: s.gancio_pre()
        self.scene[k](s)
        s.chiudi(out)
        return out

    def monta(self, fmt):
        parti = [self.scena_video(k, fmt) for k in sorted(self.SC)]
        lst = self.M + f'{fmt}_lista.txt'
        open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parti))
        run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', self.M + f'{fmt}_video.mkv'])
        # voce + ambiente delle scene + musica (≥ 18 dB sotto la voce; sale dopo la voce se sale_fine)
        ins = ['-i', self.M + f'{fmt}_video.mkv', '-i', self.T + 'voce.wav']
        fc = [f"[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(self.GANCIO * 1000)}|{int(self.GANCIO * 1000)}[voce]",
              "[0:a]volume=0.5[amb]"]
        lab = ['[amb]', '[voce]']
        fine_voce = self.G(self.VOCE)
        for m, mu in enumerate(self.musica):
            f = L + 'musica/' + mu['file']
            g = 10 ** ((-35.5 - lufs(f)) / 20) * mu.get('gain', 1.0)
            da = mu['da']; a = mu.get('a') or self.TOT
            dur = a - da
            loop = ['-stream_loop', '-1'] if mu.get('loop', True) else []
            ins += loop + ['-i', f]; i = ins.count('-i') - 1
            sale = (f"volume='if(lt(t,{fine_voce - da:.3f}),{g:.4f},{g:.4f}+{0.33 * g / 0.085:.4f}*min(1,(t-{fine_voce - da:.3f})/1.2))':eval=frame,"
                    if (self.sale_fine and mu.get('sale', True)) else f"volume={g:.4f},")
            fc.append(f"[{i}:a]atrim=start={mu.get('src', 0)}:duration={dur:.3f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                      + sale + f"afade=in:d={mu.get('fin', 2.5)},afade=out:st={dur - mu.get('fout', 1.6):.3f}:d={mu.get('fout', 1.6)},"
                      f"adelay={int(da * 1000)}|{int(da * 1000)}[m{m}]")
            lab.append(f'[m{m}]')
        fc.append(''.join(lab) + f"amix=inputs={len(lab)}:normalize=0,atrim=duration={self.TOT}[mix]")
        tmp = self.M + f'{fmt}_mix.wav'
        run(['ffmpeg', '-v', 'error', '-y'] + ins + ['-filter_complex', ';'.join(fc), '-map', '[mix]', '-c:a', 'pcm_s16le', tmp])
        r = subprocess.run(['ffmpeg', '-nostdin', '-i', tmp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                           capture_output=True, text=True).stderr
        j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
        ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
              f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
        os.makedirs(OUT, exist_ok=True)
        fin = OUT + f'trailer_{self.n}_{fmt}.mp4'
        run(['ffmpeg', '-v', 'error', '-y', '-i', self.M + f'{fmt}_video.mkv', '-i', tmp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
             '-af', ln + ',aresample=48000', '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1',
             '-metadata', f'title={self.titolo} · Eredità Invisibili', '-metadata', 'artist=Achille Pagliaro', '-movflags', '+faststart', fin])
        print('fatto', fin, round(self.TOT, 2), flush=True)

    def copertina(self):
        for fmt in ('9x16', '16x9'):
            im = fondo_blu(fmt).convert('RGBA')
            im.alpha_composite(cartello([self.gancio_testo], fmt, y=960 if fmt == '9x16' else 540, corsivo=self.gancio_corsivo,
                                        corpo=78 if fmt == '9x16' else 70, ombra=False, centro=True))
            im.convert('RGB').save(OUT + f'trailer_{self.n}_copertina{"" if fmt == "9x16" else "_16x9"}.jpg', quality=92)

    def srt(self):
        import difflib
        norm = lambda x: re.sub(r"[^a-zàèéìòù0-9 ]", ' ', x.lower().replace("'", ' ').replace('’', ' ')).split()
        testo = '\n'.join(c['testo'] for c in self.CAP)
        frasi = [f.strip() for f in re.findall(r'[^.?!:\n]+[.?!:]?', testo) if f.strip()]
        rw, rf = [], []
        for k, f in enumerate(frasi):
            for t in norm(f): rw.append(t); rf.append(k)
        hw, hi = [], []
        for i, w in enumerate(self.W):
            for t in norm(w[0]): hw.append(t); hi.append(i)
        r2h = {}
        for a_, b_, n in difflib.SequenceMatcher(None, rw, hw, autojunk=False).get_matching_blocks():
            for j in range(n): r2h[a_ + j] = hi[b_ + j]
        cues = []
        for k, f in enumerate(frasi):
            idx = [i for i in range(len(rw)) if rf[i] == k and i in r2h]
            if not idx: continue
            cues.append([self.snap(self.W[r2h[idx[0]]][1]), self.W[r2h[idx[-1]]][2], f])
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
            f = f.replace('ventidue', '22').replace('sedici e trenta', '16:30')
            f = f[0].upper() + f[1:]
            righe = a_capo(f); gr = [righe[i:i + 2] for i in range(0, len(righe), 2)]
            tot = sum(len(' '.join(g)) for g in gr); t = a_
            for g in gr:
                d = (b_ - a_) * len(' '.join(g)) / tot
                out.append(f"{n}\n{ft(self.G(t))} --> {ft(self.G(t + d))}\n" + '\n'.join(g) + '\n'); n += 1; t += d
        open(OUT + f'trailer_{self.n}.srt', 'w').write('\n'.join(out))
        print(n - 1, 'sottotitoli')

    def main(self):
        os.makedirs(OUT, exist_ok=True)
        args = sys.argv[1:] or ['9x16', '16x9', 'srt', 'copertina']
        for k in sorted(self.SC): print(k, round(self.G(self.INI[k]), 2), round(self.FIN[k] - self.INI[k], 2), flush=True)
        print('totale', round(self.TOT, 2), flush=True)
        for a in args:
            if a == 'tempi': continue
            elif a == 'srt': self.srt()
            elif a == 'copertina': self.copertina()
            elif a.startswith('S'):   # anteprima di una scena: S07:9x16
                k, fmt = a[1:].split(':'); print(self.scena_video(int(k), fmt))
            else: self.monta(a)


class Scena:
    """costruttore del grafo ffmpeg di una scena; tempi in secondi dall'inizio della scena"""
    def __init__(self, tr, k, fmt):
        self.tr, self.k, self.fmt = tr, k, fmt
        self.Wd, self.Hd = DIM[fmt]
        self.D = round((tr.FIN[k] - tr.INI[k]) + (tr.GANCIO if k == 1 else 0), 3)
        self.t0 = tr.INI[k] - (tr.GANCIO if k == 1 else 0)
        self.g0 = tr.GANCIO if k == 1 else 0.0     # inizio della base (dopo il gancio)
        self.L = round(self.D - self.g0, 3)          # durata della base
        self.ins, self.fc, self.ov, self.aud = [], [], [], []
        self.pre = None           # durata del gancio da concatenare davanti
        self.pieno = False        # base a tutto schermo (blu/nero): testo centrato in 16:9
        self.extra = []           # filtri sulla base prima delle sovrimpressioni
        self.n = 0

    # tempi
    def rel(self, tv): return round(tv - self.t0, 3)
    def w(self, p, n=1): return self.rel(self.tr.parola(p, n))
    def we(self, p, n=1): return self.rel(self.tr.parola(p, n, fine=True))
    def capo(self, i): return self.rel(self.tr.cap(i)[0])
    def capo_fine(self, i): return self.rel(self.tr.cap(i)[1])

    def _in(self, *a):
        self.ins.extend(a); return self.ins.count('-i') + self.ins.count('-f') * 0 - 1

    def _lab(self, p='x'):
        self.n += 1; return f'{p}{self.n}'

    # ---------- immagini ----------
    def clip(self, nome, a=0.0, dur=None, vel=None, sopra=None, grade=None, inverti=False, specchio=False, zoom=None, b=None):
        """una clip ridotta al formato, lunga dur (rallentata se serve, mai accelerata se vel è None).
        sopra: png 1080x1920 sovrapposto al fotogramma 9:16 (es. il libro). Restituisce l'etichetta."""
        f = L + f'clip/{nome}.mp4'
        cd = durata(f)
        dur = dur or self.L
        disp = (b or cd) - a
        v = vel or max(1.0, dur / (disp - 0.05))
        self.ins.extend(['-i', f]); i = self.ins.count('-i') - 1
        lab = self._lab('c')
        g = f"[{i}:v]trim=start={a}" + (f":end={b}" if b else '') + ",setpts=PTS-STARTPTS"
        if inverti: g += ",reverse"
        g += f",setpts=PTS*{v:.4f},fps={FPS},scale=1098:1920,crop=1080:1920,setsar=1"
        if specchio: g += ",hflip"
        if zoom:  # zoom lento: (inizio, fine) in percento
            z0, z1 = zoom
            g += (f",scale=w='trunc(1080*({z0}+({z1}-{z0})*t/{dur})/100/2)*2':h='trunc(1920*({z0}+({z1}-{z0})*t/{dur})/100/2)*2':eval=frame,"
                  f"crop=1080:1920")
        gr = self.tr.grade if grade is None else grade
        if gr: g += ',' + gr
        g += ',' + GRANA
        if v > 1.0: g += ",minterpolate=fps=30:mi_mode=blend"
        if sopra:
            self.ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(dur + 1), '-i', sopra]); ip = self.ins.count('-i') - 1
            g += f"[{lab}p];[{lab}p][{ip}:v]overlay=0:0:format=auto,format=yuv420p"
        g += f",trim=duration={dur},setpts=PTS-STARTPTS"
        if self.fmt == '16x9':
            g += (f",split[{lab}a][{lab}b];[{lab}a]scale=1920:-2,crop=1920:1080,boxblur=30:3,eq=brightness=-0.18:saturation=0.8[{lab}bg];"
                  f"[{lab}b]scale=-2:1080,setsar=1[{lab}fg];[{lab}bg][{lab}fg]overlay=x=W-w-130:y=0,setsar=1")
        self.fc.append(g + f",format=yuv420p[{lab}]")
        return lab

    def fermo(self, lab, dur):
        """allunga un'etichetta fino a dur con il fermo immagine dell'ultimo fotogramma"""
        l2 = self._lab('f')
        self.fc.append(f"[{lab}]tpad=stop_mode=clone:stop_duration={dur},trim=duration={dur},setpts=PTS-STARTPTS[{l2}]")
        return l2

    def fisso(self, im, dur=None, pieno=True):
        dur = dur or self.L
        p = L + f't{self.tr.n}/tmp_{self.fmt}_{self.k}_{self._lab("i")}.png'
        im.save(p)
        self.ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(dur), '-i', p]); i = self.ins.count('-i') - 1
        lab = self._lab('b')
        self.fc.append(f"[{i}:v]format=yuv420p,setsar=1,trim=duration={dur},setpts=PTS-STARTPTS[{lab}]")
        if pieno: self.pieno = True
        return lab

    def blu(self, dur=None): return self.fisso(fondo_blu(self.fmt), dur)
    def nero(self, dur=None): return self.fisso(fondo_blu(self.fmt, nero=True), dur)

    def seq(self, pezzi, xfade=0.0):
        """pezzi: etichette o (etichetta, durata) da concatenare; imposta la base"""
        labs = [p if isinstance(p, str) else p[0] for p in pezzi]
        if len(labs) == 1: return self.base(labs[0])
        if xfade:
            cur = labs[0]; acc = durs = None
            # dissolvenze incrociate: servono le durate
            dd = [p[1] for p in pezzi]
            off = 0.0
            for j in range(1, len(labs)):
                off += dd[j - 1] - xfade
                l2 = self._lab('x')
                self.fc.append(f"[{cur}][{labs[j]}]xfade=transition=fade:duration={xfade}:offset={off:.3f}[{l2}]")
                cur = l2
            return self.base(cur)
        l2 = self._lab('s')
        self.fc.append(''.join(f'[{l}]' for l in labs) + f"concat=n={len(labs)}:v=1:a=0[{l2}]")
        return self.base(l2)

    def base(self, lab):
        self._base = lab; return lab

    def filtro(self, f):
        """filtro aggiuntivo sulla base, es. drawtext"""
        self.extra.append(f)

    # ---------- testo ----------
    def testo(self, righe, da, a=None, fade=0.5, fout=0.5, **kw):
        if isinstance(righe, str): righe = [righe]
        if self.fmt == '16x9' and self.pieno and 'centro' not in kw: kw['centro'] = True
        if self.fmt == '16x9':
            # posizioni e corpi scritti per il 9:16
            if kw.get('y') is not None: kw['y'] = min(930, max(150, int(kw['y'] * 1080 / 1920 + (0 if kw.get('centro') else 0))))
            if kw.get('corpo'): kw['corpo'] = int(kw['corpo'] * 0.86)
        im = cartello(righe, self.fmt, **kw)
        self.ov.append((im, da, self.D if a is None else a, fade, fout))

    def immagine(self, im, da, a=None, fade=0.5, fout=0.5):
        self.ov.append((im, da, self.D if a is None else a, fade, fout))

    # ---------- suono ----------
    def amb(self, nome, a=0.0, at=0.0, d=None, vol=0.2):
        """suono d'ambiente della clip (lavoro/clip/nome.mp4)"""
        self.aud.append((L + f'clip/{nome}.mp4', a, at, d or (self.D - at), vol, False))

    def sfx(self, file, at=0.0, vol=0.3, a=0.0, d=None, loop=False):
        self.aud.append((L + 'musica/' + file, a, at, d, vol, loop))

    # ---------- comuni ----------
    def gancio_pre(self):
        self.pre = self.tr.GANCIO

    def evento(self, da=0.3):
        self.base(self.blu())
        im = cartello(['MARTEDÌ 22 DICEMBRE · ORE 16:30', "Patronato dell'Arcella · Padova", 'Ingresso gratuito su prenotazione'],
                      self.fmt, y=960 if self.fmt == '9x16' else 540, corpo=50 if self.fmt == '9x16' else 56,
                      colori={0: ORO, 1: ORO}, ombra=False, centro=True)
        assert self.D - da >= 3.0, self.D
        self.ov.append((im, da, self.D - 0.3, 0.7, 0.5))

    def chiusura(self, frase):
        D = self.L
        bg = self.blu()
        cw, cx, cy = (560, 540, 660) if self.fmt == '9x16' else (470, 1440, 540)
        ch = int(cw * 2481 / 1748)
        cp = L + f'tmp_cop_{cw}.png'
        if not os.path.exists(cp): Image.open(COP).convert('RGB').resize((cw * 2, ch * 2), Image.LANCZOS).save(cp)
        self.ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(D), '-i', cp]); ic = self.ins.count('-i') - 1
        z = f"(1+0.06*t/{D})"
        self.fc.append(f"[{ic}:v]scale=w='trunc({cw}*{z}/2)*2':h='trunc({ch}*{z}/2)*2':eval=frame,setsar=1[cop]")
        self.fc.append(f"[{bg}][cop]overlay=x='{cx}-w/2':y='{cy}-h/2':eval=frame,format=yuv420p,setsar=1[chi]")
        self.base('chi')
        self.pieno = False
        if self.fmt == '9x16':
            fr = cartello([frase], self.fmt, y=1300, corpo=50, corsivo=True)
            pr = cartello(['Prenota il tuo posto: link nel post'], self.fmt, y=1460, corpo=44)
        else:
            fr = cartello([frase], self.fmt, y=470, corpo=52, corsivo=True)
            pr = cartello(['Prenota il tuo posto: link nel post'], self.fmt, y=690, corpo=42)
        self.ov.append((fr, 0.6, D - 0.1, 0.8, 0.5))
        self.ov.append((pr, 1.6, D - 0.1, 0.8, 0.5))

    # ---------- uscita ----------
    def chiudi(self, out):
        D = self.D
        cur = self._base
        if self.pre:
            # gancio: la frase da sola su blu notte, poi la scena
            G = self.pre
            bg = fondo_blu(self.fmt).convert('RGBA')
            bg.alpha_composite(cartello([self.tr.gancio_testo], self.fmt, y=960 if self.fmt == '9x16' else 540,
                                        corsivo=self.tr.gancio_corsivo, corpo=72 if self.fmt == '9x16' else 64, centro=True, ombra=False))
            p = L + f't{self.tr.n}/tmp_{self.fmt}_gancio.png'
            bg.convert('RGB').save(p)
            self.ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(G), '-i', p]); ig = self.ins.count('-i') - 1
            self.fc.append(f"[{ig}:v]format=yuv420p,setsar=1,fade=in:st=0:d=0.3,fade=out:st={G - 0.35}:d=0.35[gg]")
            self.fc.append(f"[gg][{cur}]concat=n=2:v=1:a=0[gb]"); cur = 'gb'
        for e in self.extra:
            l2 = self._lab('e'); self.fc.append(f"[{cur}]{e}[{l2}]"); cur = l2
        for j, (im, a, b, fd, fo) in enumerate(self.ov):
            a = max(0.0, a)
            p = L + f't{self.tr.n}/tmp_{self.fmt}_{self.k}_ov{j}.png'
            im.save(p)
            self.ins.extend(['-loop', '1', '-framerate', str(FPS), '-t', str(D + 1), '-i', p]); ii = self.ins.count('-i') - 1
            b = min(b, D)
            self.fc.append(f"[{ii}:v]format=rgba,fade=in:st={a:.3f}:d={fd}:alpha=1,fade=out:st={max(a + fd, b - fo):.3f}:d={fo}:alpha=1[o{j}]")
            l2 = self._lab('t'); self.fc.append(f"[{cur}][o{j}]overlay=0:0:format=auto[{l2}]"); cur = l2
        self.fc.append(f"[{cur}]trim=duration={D},setpts=PTS-STARTPTS,format=yuv420p[vout]")
        if self.aud:
            al = []
            for j, (f, a, at, d, vol, loop) in enumerate(self.aud):
                d = d or (D - at)
                if loop: self.ins.extend(['-stream_loop', '-1'])
                self.ins.extend(['-i', f]); ia = self.ins.count('-i') - 1
                self.fc.append(f"[{ia}:a]atrim=start={a}:duration={d},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo,"
                               f"apad,atrim=duration={d},volume={vol},afade=in:d=0.15,afade=out:st={max(0, d - 0.3)}:d=0.3,"
                               f"adelay={int(at * 1000)}|{int(at * 1000)}[x{j}]")
                al.append(f'[x{j}]')
            # base di silenzio lunga esattamente D: con un solo suono che parte tardi (adelay) amix chiudeva prima della scena
            self.ins.extend(['-f', 'lavfi', '-t', str(D), '-i', 'anullsrc=r=48000:cl=stereo']); iz = self.ins.count('-i') - 1
            self.fc.append(f"[{iz}:a]asetpts=PTS-STARTPTS[zz]")
            self.fc.append('[zz]' + ''.join(al) + f"amix=inputs={len(al) + 1}:duration=first:normalize=0,atrim=duration={D},"
                           f"afade=in:d=0.3,afade=out:st={D - 0.3}:d=0.3[aout]")
        else:
            self.ins.extend(['-f', 'lavfi', '-t', str(D), '-i', 'anullsrc=r=48000:cl=stereo']); ia = self.ins.count('-i') - 1
            self.fc.append(f"[{ia}:a]atrim=duration={D}[aout]")
        tmp = out.replace('.mp4', '.mov')
        r = subprocess.run(['ffmpeg', '-v', 'error', '-y'] + self.ins + ['-filter_complex', ';'.join(self.fc), '-map', '[vout]', '-map', '[aout]',
                            '-r', str(FPS), '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le',
                            '-t', str(D), tmp], capture_output=True, text=True)
        if r.returncode:
            print(';\n'.join(self.fc), file=sys.stderr); print(r.stderr[-3000:], file=sys.stderr); sys.exit(f'scena {self.k} {self.fmt}')
        os.rename(tmp, out)
