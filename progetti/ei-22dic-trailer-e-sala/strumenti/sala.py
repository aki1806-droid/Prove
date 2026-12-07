"""Film di sala (brief_sala.md): python3 sala.py 02 14
1920×1080, 25 fps, 2 s di nero in testa, dissolvenza al nero e 4 s di nero in coda, nessuna voce.
Cartelli esattamente da regia.md, EB Garamond (maiuscole ≥54 px), lettura 4 s + 0,4 s a parola, dissolvenze di 1 s.
Uscite in output/sala/: _muto.mp4, _piano.mp4, _alta.mp4 (muto ad alto bitrate per il proiettore); per il 14 anche _ciclo.mp4."""
import json, math, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

R = '/home/user/Prove/progetti/ei-22dic-trailer-e-sala/'
FD = '/home/user/Prove/progetti/strumenti/eredita/font/eb/'
F = lambda s, st='Regular': ImageFont.truetype(f'{FD}EBG-{st}.ttf', s)
W, H, FPS = 1920, 1080, 25
TESTO = (238, 242, 244); FONDO = (9, 21, 33)
XF = 2.0          # dissolvenza lunga fra le immagini
TESTA, CODA_NERO, AL_NERO = 2.0, 4.0, 2.0
TEMA = R + 'lavoro/musica/sala_tema.wav'

FILM = {
 '02': dict(nome='la_mattina', durata=100,
   clip=[('s02_1', 0, 15), ('s02_2', 13, 30), ('s02_3', 28, 44), ('s02_4', 42, 58), ('s02_5', 56, 74), ('s02_6', 72, 86), ('s02_7', 84, 94)],
   cartelli=[(1.5, "C'è una mattina che porto con me\ncome si porta una pietra liscia in tasca,\nda toccare nei momenti di smarrimento.", 0),
             (19, 'Il caffè si raffreddava nella tazza.', 0),
             (32, 'Le briciole della colazione\ndisegnavano una costellazione sul tavolo.', 0),
             (47, 'Li guardavo.', 0),
             (75, 'Mentre credevo di crescerli,\nmi stavano ricrescendo.', 0)],
   piano=dict(da_cartello=1, fine_prima_di=1)),
 '14': dict(nome='in_entrambe_le_direzioni', durata=150,
   clip=[('s14_1', 0, 15), ('s14_2', 13, 30), ('s14_3', 28, 48), ('s14_4', 46, 62), ('s14_5', 60, 76), ('s14_6', 74, 144)],
   cartelli=[(3, 'Torno al giardino.', 0),
             (17, 'Le eredità invisibili\nnon si tramandano una volta sola.', 0),
             (30, "Si offrono ogni giorno, da loro a me, da me\na loro, in quella direzione doppia che è la sola\ndirezione in cui l'amore sa muoversi davvero.", 0),
             (51, 'E io, ancora, sto imparando a tenerle.', 0),
             (80, 'Adesso tocca a te. Porta il tuo sasso.', 0)],
   resta_ultimo=True, ciclo='s14_6',
   piano=dict(da_cartello=0)),
}


def run(*a):
    subprocess.run([str(x) for x in a], check=True)


def durata(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f],
                                capture_output=True, text=True).stdout)


def lettura(testo):
    return 4 + 0.4 * len(testo.split())


def cartello_png(testo, out, corsivo):
    """Centrato, al massimo tre righe, nel margine del 10 %: maiuscole ≥54 px (EB Garamond: corpo ≥82)."""
    st = 'Italic' if corsivo else 'Regular'; size = 92
    d0 = ImageDraw.Draw(Image.new('L', (1, 1)))
    while max(d0.textlength(r, font=F(size, st)) for r in testo.split('\n')) > W * 0.8 and size > 82: size -= 1
    f = F(size, st)
    cap = f.getbbox('H')[3] - f.getbbox('H')[1]
    larg = max(d0.textlength(r, font=f) for r in testo.split('\n'))
    assert cap >= 54 and larg <= W * 0.8 and testo.count('\n') < 3, (testo, cap, larg)
    nr = testo.count('\n') + 1; lh = int(size * 1.25); h = lh * nr
    y0 = int(H * 0.9) - h - 40                                   # in basso, dentro il margine del 10 %
    ombra = Image.new('L', (W, H), 0); ImageDraw.Draw(ombra).rectangle((0, y0 - 140, W, H), fill=175)
    ombra = ombra.filter(ImageFilter.GaussianBlur(110))
    im = Image.new('RGBA', (W, H), FONDO + (0,)); im.putalpha(ombra)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    for k, r in enumerate(testo.split('\n')):
        ds.text((W / 2 - d0.textlength(r, font=f) / 2, y0 + k * lh + 3), r, font=f, fill=(0, 0, 0, 210))
    im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5)))
    d = ImageDraw.Draw(im)
    for k, r in enumerate(testo.split('\n')):
        d.text((W / 2 - d.textlength(r, font=f) / 2, y0 + k * lh), r, font=f, fill=TESTO)
    im.save(out)
    return cap


def main(NN):
    V = FILM[NN]; C = R + 'lavoro/sala/clip/'; M = R + f'lavoro/sala/montaggio/{NN}/'; os.makedirs(M, exist_ok=True)
    O = R + 'output/sala/'; os.makedirs(O, exist_ok=True)
    base = f'{O}sala_{NN}_{V["nome"]}'
    CONT = V['durata'] - TESTA - CODA_NERO           # parte con le immagini, dissolvenza al nero compresa
    # controlli di regia: almeno 3 s di sola immagine fra un cartello e l'altro
    cart = [(t, tx, c, lettura(tx) + 2) for t, tx, c in V['cartelli']]
    for a, b in zip(cart, cart[1:]):
        assert b[0] - (a[0] + a[3]) >= 3, ('meno di 3 s fra i cartelli', a[1], b[1])
    if V.get('resta_ultimo'): t, tx, c, _ = cart[-1]; cart[-1] = (t, tx, c, CONT - t)   # resta fino alla dissolvenza al nero
    assert cart[-1][0] + cart[-1][3] <= CONT + 0.01
    # immagini: ogni clip rallentata a misura del suo spazio, catena di dissolvenze lunghe
    ins, fc = [], ''
    for j, (c, a, b) in enumerate(V['clip']):
        f = f'{C}lento_{c}.mp4'; d = b - a; dl = durata(f)
        if c == V.get('ciclo'):
            # avanti e indietro: si ripete senza stacco
            fc += f'[{j}:v]split[p{j}][q{j}];[q{j}]reverse[r{j}];[p{j}][r{j}]concat=n=2:v=1,loop=loop=-1:size={int(dl * 2 * FPS)},trim=0:{d:.2f},setpts=PTS-STARTPTS,fps={FPS},settb=AVTB,format=yuv420p[c{j}];'
        else:
            k = max(1.0, d / dl)
            fc += f'[{j}:v]setpts={k:.4f}*PTS,fps={FPS},trim=0:{d:.2f},setpts=PTS-STARTPTS,settb=AVTB,format=yuv420p[c{j}];'
        ins += ['-i', f]
    prev = '[c0]'
    for j in range(1, len(V['clip'])):
        fc += f'{prev}[c{j}]xfade=transition=fade:duration={XF}:offset={V["clip"][j][1]:.2f}[x{j}];'; prev = f'[x{j}]'
    # resa da pellicola: colori poco saturi, grana fine
    fc += f'{prev}trim=0:{CONT:.2f},eq=saturation=0.86:contrast=1.02,noise=alls=5:allf=t,format=yuv420p[img];'
    prev = '[img]'
    for k, (t, tx, c, dd) in enumerate(cart):
        png = f'{M}cartello_{k + 1}.png'; cap = cartello_png(tx, png, c)
        ins += ['-loop', 1, '-t', f'{dd:.2f}', '-i', png]; ii = ins.count('-i') - 1
        fade_out = '' if V.get('resta_ultimo') and k == len(cart) - 1 else f',fade=out:st={dd - 1:.2f}:d=1:alpha=1'
        fc += (f'[{ii}:v]format=rgba,fade=in:st=0:d=1:alpha=1{fade_out},setpts=PTS+{t:.2f}/TB[t{k}];'
               f'{prev}[t{k}]overlay=0:0:eof_action=pass[o{k}];')
        prev = f'[o{k}]'
        print(f'cartello {k + 1}: {t:.1f}–{t + dd:.1f} s (+{TESTA:.0f}), maiuscole {cap} px')
    fc += (f'{prev}fade=out:st={CONT - AL_NERO:.2f}:d={AL_NERO},tpad=start_duration={TESTA}:stop_duration={CODA_NERO}:color=black,'
           f'format=yuv420p[v]')
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', fc, '-map', '[v]', '-r', FPS, '-c:v', 'libx264', '-crf', 8,
        '-preset', 'slow', '-pix_fmt', 'yuv420p', M + 'master.mp4')
    meta = ['-map_metadata', '-1', '-map_chapters', '-1', '-fflags', '+bitexact', '-movflags', '+faststart']
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', M + 'master.mp4', '-an', '-c:v', 'libx264', '-crf', 17, '-preset', 'slow',
        '-pix_fmt', 'yuv420p', '-r', FPS, *meta, base + '_muto.mp4')
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', M + 'master.mp4', '-an', '-c:v', 'libx264', '-b:v', '40M', '-maxrate', '50M',
        '-bufsize', '80M', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', FPS, *meta, base + '_alta.mp4')
    # pianoforte solo: il tema, livello moderato (-20 LUFS), dissolvenze morbide
    p = V['piano']; t0 = TESTA + cart[p['da_cartello']][0]
    t1 = TESTA + cart[-1][0] - p['fine_prima_di'] if p.get('fine_prima_di') else V['durata'] - CODA_NERO
    tm = durata(TEMA)
    pm = subprocess.run(['ffmpeg', '-nostdin', '-i', TEMA, '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    g = -20 - float(re.findall(r'I:\s+(-?[\d.]+) LUFS', pm)[-1])
    dd = t1 - t0
    # quante volte serve il tema (incrociato di 3 s) per coprire dd: calcolato, non a mano
    # (il 7/12 «volte=2» sul 14 lasciava il filtro in attesa di audio che non c'era e ffmpeg girava a vuoto)
    st = tm - 3; volte = max(1, math.ceil((dd - 3) / st))
    tot = volte * st + 3
    rami = ''.join(f'[m{i}]' for i in range(volte))
    fa = f'[0:a]aformat=sample_rates=48000:channel_layouts=stereo,asplit={volte}{rami};' if volte > 1 else '[0:a]aformat=sample_rates=48000:channel_layouts=stereo[m0];'
    for i in range(volte):
        f_in = 'afade=in:st=0:d=3,' if i else ''
        f_out = f'afade=out:st={st:.2f}:d=3,' if i < volte - 1 else ''
        dl = f'adelay={int(i * st * 1000)}|{int(i * st * 1000)},' if i else ''
        fa += f'[m{i}]{f_in}{f_out}{dl}apad=whole_dur={tot:.2f}[a{i}];'
    fa += ''.join(f'[a{i}]' for i in range(volte)) + f'amix=inputs={volte}:normalize=0:duration=shortest,' if volte > 1 else '[a0]'
    fa += (f'volume={g:.2f}dB,atrim=0:{dd:.2f},afade=in:st=0:d=2,afade=out:st={max(0, dd - 4):.2f}:d=4,'
           f'adelay={int(t0 * 1000)}|{int(t0 * 1000)}[a]')
    w = M + 'piano.wav'
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', TEMA, '-filter_complex', fa, '-map', '[a]', '-t', V['durata'], '-ar', 48000, w)
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', base + '_muto.mp4', '-i', w, '-filter_complex', '[1:a]apad[a]', '-map', '0:v',
        '-map', '[a]', '-shortest', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', *meta, base + '_piano.mp4')
    print(f'piano {t0:.1f}–{t1:.1f} s')
    if V.get('ciclo'):
        # coda in ciclo: il cerchio avanti e indietro con l'ultimo cartello, si ripete senza stacco
        f = f'{C}lento_{V["ciclo"]}.mp4'
        run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', f, '-loop', 1, '-i', f'{M}cartello_{len(cart)}.png', '-filter_complex',
            '[0:v]split[a][b];[b]reverse[r];[a][r]concat=n=2:v=1,eq=saturation=0.86:contrast=1.02,noise=alls=5:allf=t[c];'
            '[c][1:v]overlay=0:0:shortest=1,format=yuv420p[v]', '-map', '[v]', '-r', FPS, '-c:v', 'libx264', '-crf', 16,
            '-pix_fmt', 'yuv420p', *meta, base + '_ciclo.mp4')
    for s in ('_muto', '_piano', '_alta'): print(base + s + '.mp4', round(durata(base + s + '.mp4'), 2))


if __name__ == '__main__':
    for nn in sys.argv[1:]: main(nn)
