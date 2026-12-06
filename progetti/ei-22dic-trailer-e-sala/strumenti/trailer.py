"""Montaggio dei trailer (brief_trailer.md): python3 trailer.py 1
Scene da scene.md, tempi dalle parole della voce (pause.py), due formati: 9:16 e 16:9 reimpaginato.
Uscite in output/trailer/: trailer_N_9x16.mp4, trailer_N_16x9.mp4, trailer_N_copertina.jpg, trailer_N.srt"""
import json, os, re, subprocess, sys, difflib
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = '/home/user/Prove/progetti/ei-22dic-trailer-e-sala/'
FD = '/home/user/Prove/progetti/strumenti/eredita/font/eb/'
F = lambda s, st='Regular': ImageFont.truetype(f'{FD}EBG-{st}.ttf', s)
COP = R + 'materiali/copertina_fronte.png'
FONDO = (9, 21, 33); BLU = (26, 40, 54); ARGENTO = (152, 162, 165); TESTO = (238, 242, 244); ORO = (176, 141, 87)
X = 0.4          # dissolvenza fra scene
CODA = 2.0       # ultimi due secondi senza voce
GANCIO = 2.4     # gancio prima della voce
FMT = {'9x16': (1080, 1920), '16x9': (1920, 1080)}

TRAILER = {
 1: dict(dir='A_trailer/trailer_1_il_tirannosauro', titolo='Il tirannosauro', lav='lavoro/t1/',
   gancio='Il litigio è scoppiato\nper un dinosauro\ndi plastica verde.',
   piano='t1_piano.wav', piano_da=7,       # il pianoforte entra con la scena 7 (la frase del piccolo)
   silenzio=6,                              # nella scena 6 i rumori si spengono
   scene=[  # (prime parole, tipo, clip, testo, corsivo, opzioni)
    ('il litigio', 'clip', '01', 'Il tirannosauro.', 0, {}),
    ('il grande lo', 'clip', '02', None, 0, {}),
    ('la trattativa', 'clip', '03', None, 0, dict(crono=30)),
    ('il grande ha urlato', 'due', ('04', '05'), "Non il pianto del dolore.\nQuello dell'ingiustizia.", 0, dict(testo_da='non il pianto')),
    ('io li', 'clip', '06', None, 0, {}),
    ('il pianto', 'clip', '07', None, 0, {}),
    ('facciamo che', 'notte', None, 'Facciamo che il dinosauro\nè di tutti e due\ne va a caccia?', 1, dict(bimbo=1)),
    ('il grande ha esitato', 'clip', '08', 'Va bene. Ma io sono\nquello che lo cavalca.', 1, dict(testo_da='va bene', bimbo=1)),
    ('e hanno', 'clip', '09', "Cinque minuti.\nDall'esplosione alla pace.", 0, dict(testo_da='cinque minuti')),
    ('noi adulti', 'clip', '10', None, 0, {}),
    ('loro tre', 'clip', '11', None, 0, {}),
    ('il capitolo', 'clip', '12', 'Eredità Invisibili · su Amazon e in libreria', 0, dict(libro=1)),
    ('lo presento', 'cartello', None, None, 0, {}),
    ('il mare', 'chiusura', None, 'Il mare è troppo grande e troppo bello\nper attraversarlo con il peso\ndi ciò che non serve più.', 1, {}),
   ]),
}


def run(*a):
    subprocess.run([str(x) for x in a], check=True)


def durata(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)


n = lambda s: re.sub(r'[^a-zàèéìòù0-9]', '', s.lower())


# ---------- grafiche ----------
def fondo_notte(W, H):
    im = Image.new('RGB', (W, H), FONDO)
    alone = Image.new('L', (W, H), 0); d = ImageDraw.Draw(alone)
    d.ellipse((-W * 0.2, H * 0.15, W * 1.2, H * 0.8), fill=150)
    alone = alone.filter(ImageFilter.GaussianBlur(min(W, H) * 0.2))
    return Image.composite(Image.new('RGB', (W, H), BLU), im, alone)


def righe(d, testo, font, cx, y, col, interl=1.22):
    for r in testo.split('\n'):
        w = d.textlength(r, font=font); d.text((cx - w / 2, y), r, font=font, fill=col)
        y += int(font.size * interl)
    return y


def adatta(testo, st, size, maxw):
    d = ImageDraw.Draw(Image.new('L', (1, 1)))
    while max(d.textlength(r, font=F(size, st)) for r in testo.split('\n')) > maxw: size -= 1
    return F(size, st)


def area_testo(fmt):
    """Centro x, larghezza massima e y del testo: in 9:16 sotto, sopra i 420 px bassi; in 16:9 colonna sinistra."""
    if fmt == '9x16': return 540, 960, 'basso'
    return 600, 1000, 'centro'


def testo_png(testo, out, fmt, corsivo=False, size=None):
    W, H = FMT[fmt]; cx, maxw, pos = area_testo(fmt)
    size = size or (66 if fmt == '9x16' else 64)
    f = adatta(testo, 'Italic' if corsivo else 'Medium', size, maxw)
    nr = testo.count('\n') + 1; h = int(f.size * 1.22) * nr
    y0 = (H - 420 - h - 40) if pos == 'basso' else (H - h) // 2
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ombra = Image.new('L', (W, H), 0); do = ImageDraw.Draw(ombra)
    if fmt == '9x16': do.rectangle((0, y0 - 150, W, y0 + h + 150), fill=150)
    else: do.rectangle((cx - maxw // 2 - 60, y0 - 120, cx + maxw // 2 + 60, y0 + h + 120), fill=120)
    ombra = ombra.filter(ImageFilter.GaussianBlur(90))
    base = Image.new('RGBA', (W, H), FONDO + (0,)); base.putalpha(ombra)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); righe(ImageDraw.Draw(sh), testo, f, cx, y0 + 3, (0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    im = Image.alpha_composite(Image.alpha_composite(base, sh), im)
    righe(ImageDraw.Draw(im), testo, f, cx, y0, TESTO)
    im.save(out)


def notte_png(testo, out, fmt, corsivo=True, size=None):
    W, H = FMT[fmt]; im = fondo_notte(W, H); d = ImageDraw.Draw(im)
    size = size or (96 if fmt == '9x16' else 92)
    f = adatta(testo, 'Italic' if corsivo else 'Medium', size, W * 0.86 if fmt == '9x16' else 1500)
    h = int(f.size * 1.22) * (testo.count('\n') + 1)
    righe(d, testo, f, W / 2, (H - h) // 2, TESTO)
    im.save(out)


def cartello_png(out, fmt):
    W, H = FMT[fmt]; im = fondo_notte(W, H); d = ImageDraw.Draw(im)
    mw = 990 if fmt == '9x16' else 1500
    f1 = adatta('MARTEDÌ 22 DICEMBRE · ORE 16:30', 'SemiBold', 80 if fmt == '9x16' else 90, mw)
    f2 = adatta("Patronato dell'Arcella · Padova", 'Medium', 76 if fmt == '9x16' else 84, mw)
    f3 = F(60 if fmt == '9x16' else 62, 'Italic')
    tot = f1.size * 1.22 + 34 + f2.size * 1.22 + 50 + 50 + f3.size * 1.22
    y = (H - tot) / 2 if fmt == '16x9' else 720
    d.line((W / 2 - 60, y - 70, W / 2 + 60, y - 70), fill=ARGENTO, width=2)
    y = righe(d, 'MARTEDÌ 22 DICEMBRE · ORE 16:30', f1, W / 2, y, ORO) + 34
    y = righe(d, "Patronato dell'Arcella · Padova", f2, W / 2, y, ORO) + 50
    d.line((W / 2 - 60, y, W / 2 + 60, y), fill=ARGENTO, width=2)
    righe(d, 'Ingresso gratuito su prenotazione', f3, W / 2, y + 50, TESTO)
    im.save(out)


def chiusura_png(frase, out_fondo, out_cop, fmt):
    """Fondo della chiusura e copertina a parte (zoom 100→106 % in ffmpeg). Ritorna (cx, cy, larghezza copertina)."""
    W, H = FMT[fmt]; im = fondo_notte(W, H); d = ImageDraw.Draw(im)
    ct = Image.open(COP).convert('RGB')
    if fmt == '9x16':
        fq = adatta(frase, 'Italic', 62, 980); y = righe(d, frase, fq, W / 2, 270, TESTO, 1.18)
        cw = 470; ch = int(ct.height * cw / ct.width); yc = max(y + 36, 470); cx, cy = W // 2, yc + ch // 2
        yt = yc + ch + 44
        yt = righe(d, 'Eredità Invisibili', F(72, 'SemiBold'), W / 2, yt, TESTO)
        yt = righe(d, 'Achille Pagliaro', F(48), W / 2, yt + 2, ARGENTO)
        righe(d, 'Prenota il tuo posto: link nel post', F(48, 'Italic'), W / 2, yt + 26, TESTO)
    else:
        ch = 760; cw = int(ct.width * ch / ct.height); cx, cy = 1440, H // 2
        tx = 640; fq = adatta(frase, 'Italic', 58, 1060)
        hq = int(fq.size * 1.18) * (frase.count('\n') + 1); y = (H - hq - 300) // 2
        y = righe(d, frase, fq, tx, y, TESTO, 1.18) + 60
        d.line((tx - 60, y, tx + 60, y), fill=ARGENTO, width=2); y += 40
        y = righe(d, 'Eredità Invisibili', F(68, 'SemiBold'), tx, y, TESTO)
        y = righe(d, 'Achille Pagliaro', F(46), tx, y + 2, ARGENTO)
        righe(d, 'Prenota il tuo posto: link nel post', F(46, 'Italic'), tx, y + 26, TESTO)
    ct.resize((cw, int(ct.height * cw / ct.width)), Image.LANCZOS).save(out_cop)
    im.save(out_fondo)
    return cx, cy, cw


def libro_png(out):
    """La copertina vera appoggiata sul divano della clip 12 (coordinate 1080×1920)."""
    ct = Image.open(COP).convert('RGBA'); cw = 470; ch = int(ct.height * cw / ct.width)
    ct = ct.resize((cw, ch), Image.LANCZOS)
    m = 60; tela = Image.new('RGBA', (cw + 2 * m, ch + 2 * m), (0, 0, 0, 0))
    ombra = Image.new('RGBA', tela.size, (0, 0, 0, 0))
    ImageDraw.Draw(ombra).rectangle((m + 18, m + 26, m + cw + 18, m + ch + 26), fill=(0, 0, 0, 170))
    tela = Image.alpha_composite(ombra.filter(ImageFilter.GaussianBlur(22)), tela); tela.alpha_composite(ct, (m, m))
    tela = tela.rotate(-5, resample=Image.BICUBIC, expand=True)
    im = Image.new('RGBA', (1080, 1920), (0, 0, 0, 0)); im.alpha_composite(tela, (330 - tela.width // 2, 980 - tela.height // 2))
    im.save(out)


# ---------- sottotitoli ----------
def sottotitoli(voce_txt, W, off, out):
    """Parole di voce.txt con i tempi di Whisper (allineamento per sequenza), frasi brevi da due righe."""
    ref = voce_txt.split(); rn = [n(w) for w in ref]
    hyp = []
    for w, s, e in W:
        for t in w.replace("'", "' ").split(): hyp.append((n(t), s, e))
    sm = difflib.SequenceMatcher(None, rn, [h[0] for h in hyp], autojunk=False)
    tempi = [None] * len(ref)
    for a, b, size in sm.get_matching_blocks():
        for k in range(size): tempi[a + k] = (hyp[b + k][1], hyp[b + k][2])
    for i in range(len(ref)):          # buchi (numeri scritti in lettere): interpola
        if tempi[i] is None:
            p = next((tempi[j] for j in range(i - 1, -1, -1) if tempi[j]), (0, 0))
            q = next((tempi[j] for j in range(i + 1, len(ref)) if tempi[j]), p)
            tempi[i] = (p[1], q[0])
    blocchi, cur = [], []
    for i, w in enumerate(ref):
        cur.append(i)
        testo = ' '.join(ref[j] for j in cur)
        fine = w[-1] in '.?!:' or (w[-1] in ',;' and len(testo) > 30) or len(testo) > 70
        if fine: blocchi.append(cur); cur = []
    if cur: blocchi.append(cur)
    ts = lambda t: f'{int(t // 3600):02d}:{int(t % 3600 // 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}'
    righe_srt = []
    for k, b in enumerate(blocchi):
        s, e = tempi[b[0]][0] + off, tempi[b[-1]][1] + off + 0.25
        if k + 1 < len(blocchi): e = min(e, tempi[blocchi[k + 1][0]][0] + off - 0.02)
        t = ' '.join(ref[j] for j in b)
        if len(t) > 42:
            parole = t.split(); best = min(range(1, len(parole)), key=lambda c: abs(len(' '.join(parole[:c])) - len(t) / 2))
            t = ' '.join(parole[:best]) + '\n' + ' '.join(parole[best:])
        righe_srt.append(f'{k + 1}\n{ts(s)} --> {ts(e)}\n{t}\n')
    open(out, 'w').write('\n'.join(righe_srt))


# ---------- montaggio ----------
def main(N):
    V = TRAILER[N]; L = R + V['lav']; M = L + 'montaggio/'; os.makedirs(M, exist_ok=True)
    O = R + 'output/trailer/'; os.makedirs(O, exist_ok=True)
    voce = L + 'audio/voce_t1.wav'; W = json.load(open(voce + '.parole.json')); dv = durata(voce)
    ws = [n(w[0]) for w in W]

    def t_di(frase, da=0):
        key = [n(x) for x in frase.split()]
        for k in range(da, len(ws)):
            if ws[k:k + len(key)] == key: return W[k][1], k
        raise SystemExit('non trovato: ' + frase)
    T, idx, k = [], [], 0
    for sc in V['scene']:
        t, k = t_di(sc[0], k); T.append(t); idx.append(k); k += 1
    T = [GANCIO] + [GANCIO + max(0, t - 0.12) for t in T[1:]]
    # le frasi dei bambini restano mezzo secondo in più: si sposta in avanti l'inizio della scena dopo
    for i, sc in enumerate(V['scene']):
        if sc[5].get('bimbo') and i + 1 < len(T): T[i + 1] += 0.5
    FINE = GANCIO + dv + CODA
    T = [0.0] + T + [FINE]                    # scena 0: il gancio
    scene = [('', 'gancio', None, V['gancio'], 1, {})] + V['scene']
    t_testo = {}
    for i, sc in enumerate(scene):
        if sc[5].get('testo_da'): t_testo[i] = GANCIO + t_di(sc[5]['testo_da'], idx[i - 1])[0] - 0.15 - T[i]

    if not os.path.exists(M + 'libro.png'): libro_png(M + 'libro.png')
    for fmt in FMT:
        Wd, Hd = FMT[fmt]; segs = []
        for i, (frase, tipo, clip, testo, cors, op) in enumerate(scene):
            d = T[i + 1] - T[i] + (X if i < len(scene) - 1 else 0)
            out = f'{M}{fmt}_s{i:02d}.mp4'; segs.append(out)
            if tipo in ('gancio', 'notte', 'cartello'):
                png = f'{M}{fmt}_g{i:02d}.png'
                if tipo == 'cartello': cartello_png(png, fmt)
                else: notte_png(testo, png, fmt)
                zf = f"scale={Wd * 2}:-1,zoompan=z='1+0.0003*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s={Wd}x{Hd}:fps=30"
                run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-loop', 1, '-i', png, '-t', f'{d:.3f}', '-vf', zf + ',format=yuv420p',
                    '-c:v', 'libx264', '-crf', 16, out)
                continue
            if tipo == 'chiusura':
                fondo, cop = f'{M}{fmt}_chiusura.png', f'{M}{fmt}_cop.png'
                cx, cy, cw = chiusura_png(testo, fondo, cop, fmt)
                fc = (f"[0:v]fps=30[b];[1:v]scale=w='{cw}*(1+0.06*t/{d:.3f})':h=-1:eval=frame[c];"
                      f"[b][c]overlay=x='{cx}-w/2':y='{cy}-h/2':eval=frame,format=yuv420p[o]")
                run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-loop', 1, '-t', f'{d:.3f}', '-i', fondo, '-loop', 1, '-t', f'{d:.3f}', '-i', cop,
                    '-filter_complex', fc, '-map', '[o]', '-r', 30, '-c:v', 'libx264', '-crf', 16, out)
                continue
            # clip (una o due), 1080×1920
            clips = clip if tipo == 'due' else (clip,)
            parte = d / len(clips); ins, fc = [], ''
            for j, c in enumerate(clips):
                f = f'{L}clip/{c}.mp4'; sp = max(0.6, min(1.0, durata(f) / parte))
                ins += ['-i', f]
                fc += f'[{j}:v]setpts=PTS/{sp:.4f},tpad=stop_mode=clone:stop_duration=15,trim=0:{parte:.3f},setpts=PTS-STARTPTS,fps=30[c{j}];'
            fc += ''.join(f'[c{j}]' for j in range(len(clips))) + f'concat=n={len(clips)}:v=1[cv];'
            src = '[cv]'
            if op.get('libro'):
                ins += ['-loop', 1, '-i', M + 'libro.png']; li = ins.count('-i') - 1
                fc += f'[cv][{li}:v]overlay=0:0:shortest=1[cl];'; src = '[cl]'
            if fmt == '16x9':
                fc += (f'{src}split[a][b];[a]scale=480:854,crop=480:270:0:292,boxblur=18:2,eq=brightness=-0.22:saturation=0.6,'
                       f'scale=1920:1080,drawbox=c=0x091521@0.45:t=fill[bg];[b]scale=608:1080[fg];[bg][fg]overlay=1172:0[lay];')
                src = '[lay]'
            if op.get('crono'):   # cronometro da telecronaca, da 00:00 a 00:30 lungo la scena
                fs = 110 if fmt == '9x16' else 120
                xx, yy = ('(w-tw)/2', '300') if fmt == '9x16' else ('600-tw/2', '(h-th)/2')
                fc += (f"{src}drawtext=fontfile={FD}EBG-SemiBold.ttf:fontsize={fs}:fontcolor=0xEEF2F4:"
                       f"box=1:boxcolor=0x091521@0.55:boxborderw=26:x={xx}:y={yy}:"
                       f"text='00\\:%{{eif\\:min({op['crono']}\\,floor(t*{op['crono']}/{max(d - X - 0.6, 1):.3f}))\\:d\\:2}}'[cr];")
                src = '[cr]'
            if testo:
                tp = f'{M}{fmt}_t{i:02d}.png'; testo_png(testo, tp, fmt, corsivo=bool(cors))
                ins += ['-loop', 1, '-i', tp]; ti = ins.count('-i') - 1
                t0 = t_testo.get(i, 0.3)
                fc += f'[{ti}:v]format=rgba,fade=in:st={t0:.2f}:d=0.7:alpha=1[tt];{src}[tt]overlay=0:0:shortest=1[fin];'
                src = '[fin]'
            fc += f'{src}format=yuv420p[o]'
            # '-loop 1' vale per l'input che segue: lo metto prima dei png (gia' fatto sopra)
            run('ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-t', f'{d:.3f}', '-filter_complex', fc, '-map', '[o]', '-r', 30,
                '-c:v', 'libx264', '-crf', 16, out)
        # catena di dissolvenze
        ins = sum([['-i', s] for s in segs], []); fc = ''; prev = '[0:v]'
        for i in range(1, len(segs)):
            fc += f"{prev}[{i}:v]xfade=transition=fade:duration={X}:offset={T[i]:.3f}[x{i}];"; prev = f'[x{i}]'
        fc += f"{prev}trim=0:{FINE:.3f},format=yuv420p[v]"
        run('ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-c:v', 'libx264', '-crf', 17,
            '-preset', 'slow', '-pix_fmt', 'yuv420p', f'{M}{fmt}_video.mp4')

    # ---------- audio ----------
    # rumori di stanza: l'audio delle clip, scena per scena, fino alla frase del piccolo; si spengono nella scena del silenzio
    amb, fa = [], ''
    pi = V['piano_da']; si = V['silenzio']
    for i, sc in enumerate(scene[1:pi], start=1):
        clips = sc[2] if sc[1] == 'due' else (sc[2],)
        d = T[i + 1] - T[i]; parte = d / len(clips)
        for c in clips:
            amb.append((f'{L}clip/raw_{c}.mp4', T[i] + clips.index(c) * parte, parte, i == si))
    ins = ['-i', voce, '-i', R + 'lavoro/musica/' + V['piano']]
    for f, *_ in amb: ins += ['-i', f]
    # pianoforte: 18 dB sotto la voce (voce -16 LUFS → piano ~-34), un poco più su negli ultimi due secondi
    pm = subprocess.run(['ffmpeg', '-nostdin', '-i', R + 'lavoro/musica/' + V['piano'], '-af', 'ebur128', '-f', 'null', '-'],
                        capture_output=True, text=True).stderr
    pI = float(re.findall(r'I:\s+(-?[\d.]+) LUFS', pm)[-1]); gp = -35 - pI
    tp0 = T[pi]; dv0 = GANCIO + dv
    fa += (f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,adelay={int(GANCIO * 1000)}|{int(GANCIO * 1000)}[vo];"
           f"[1:a]aformat=sample_rates=48000:channel_layouts=stereo,volume={gp:.2f}dB,"
           f"afade=in:st=0:d=2.5,adelay={int(tp0 * 1000)}|{int(tp0 * 1000)},"
           f"volume='if(lt(t,{dv0:.2f}),1,1+1.2*min(1,(t-{dv0:.2f})/0.8))':eval=frame,afade=out:st={FINE - 1.8:.2f}:d=1.8[mu];")
    lab = []
    for j, (f, t0, d, spegni) in enumerate(amb):
        fo = f'afade=out:st={max(0.1, d * 0.35):.2f}:d={d * 0.5:.2f}' if spegni else f'afade=out:st={max(0, d - 0.3):.2f}:d=0.3'
        fa += (f"[{j + 2}:a]aformat=sample_rates=48000:channel_layouts=stereo,volume=-19dB,atrim=0:{d:.3f},asetpts=PTS-STARTPTS,"
               f"afade=in:st=0:d=0.25,{fo},adelay={int(t0 * 1000)}|{int(t0 * 1000)}[r{j}];")
        lab.append(f'[r{j}]')
    fa += f"[vo][mu]{''.join(lab)}amix=inputs={2 + len(lab)}:normalize=0:duration=longest,atrim=0:{FINE:.3f}[a]"
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', fa, '-map', '[a]', '-c:a', 'pcm_s16le', '-ar', 48000, M + 'mix.wav')
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', M + 'mix.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    for fmt in FMT:
        out = f'{O}trailer_{N}_{fmt}.mp4'
        run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f'{M}{fmt}_video.mp4', '-i', M + 'mix.wav', '-map', '0:v', '-map', '1:a',
            '-map_metadata', '-1', '-map_chapters', '-1', '-fflags', '+bitexact', '-c:v', 'copy', '-af', ln, '-c:a', 'aac', '-b:a', '192k',
            '-ar', 48000, '-shortest', '-metadata', f'title=Eredità Invisibili · {V["titolo"]}', '-metadata', 'artist=Achille Pagliaro',
            '-movflags', '+faststart', out)
        print(out, round(durata(out), 2))
    # copertina e sottotitoli
    cj = f'{M}cop_g.png'; notte_png(V['gancio'], cj, '9x16'); Image.open(cj).convert('RGB').save(f'{O}trailer_{N}_copertina.jpg', quality=92)
    sottotitoli(open(R + V['dir'] + '/voce.txt').read(), W, GANCIO, f'{O}trailer_{N}.srt')
    print('scene', [round(t, 2) for t in T])


if __name__ == '__main__':
    main(int(sys.argv[1]))
