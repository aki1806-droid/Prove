"""Tre reel 9:16 dal montaggio 16:9 (stessi pezzi, nessun costo in più).
    python3 reel.py [1 2 3]  ->  media/output/Reel_792_N.mp4   (dopo monta.py rendi)
Sezioni normali: schermata sopra, colonna delle schede sotto. Intermezzi e grafiche larghe: quadro intero su fondo sfocato.
Sottotitoli grandi dai tempi delle parole, titolo-gancio fisso in alto."""
import json, os, re, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
import monta as M

RW, RH, FPS = 1080, 1920, 30
OUT = M.P('media', 'output'); os.makedirs(OUT, exist_ok=True)
SU = M.P('..', 'strumenti', 'oggetti', 'suoni')
REEL = {1: ('Il concorso da 792: come trovarlo ed entrare', [3, 4, 5]),
        2: ("Prima e seconda scelta: non sbagliare l'azienda", [10]),
        3: ('Inviata davvero? I controlli finali', [22, 23, 26])}
SOST = [('settecentonovantadue', '792'), ('quindici euro', '15 €'), ('duemilaventisei', '2026'), ('duemilaventisette', '2027'),
        ('quattordici gennaio', '14 gennaio'), ('ore diciotto', 'ore 18'), ('zero sessantotto', '068'), ('ventiquattro moduli', '24 moduli'),
        ('centonovantacinque', '195'), ('quattrocentotrenta', '430'), ('dodicimilanovecento', '12.900'), ('ULSS tre', 'ULSS 3'),
        ('quattro, cinque, sette, otto, nove', '4, 5, 7, 8, 9'), ('ULSS uno', 'ULSS 1'), ('ULSS due', 'ULSS 2'), ('ULSS sei', 'ULSS 6')]

def sottotitoli(sez):
    pw = [w for w in M.VJ[sez]['parole'] if w.get('type', 'word') == 'word']; gr, g = [], []
    for w in pw:
        g.append(w); s = ' '.join(x['text'] for x in g)
        if len(s) > 26 or re.search(r'[.!?:,]$', w['text']) and len(s) > 12: gr.append(g); g = []
    if g: gr.append(g)
    out = []
    for g in gr:
        s = ' '.join(x['text'] for x in g)
        for a, b in SOST: s = re.sub(re.escape(a), b, s, flags=re.I)
        out.append((g[0]['start'], g[-1]['end'] + 0.12, s))
    return out

FONDO = None
def fondo():
    global FONDO
    if FONDO is None:
        import numpy as np
        a = np.linspace(0, 1, RH)[:, None, None]; g = (np.array((0, 92, 46)) * (1 - a) + np.array((0, 34, 20)) * a).repeat(RW, 1)
        FONDO = Image.fromarray(g.astype('uint8'), 'RGB')
    return FONDO.copy()

def gancio(titolo):
    im = Image.new('RGBA', (RW, 330), (0, 0, 0, 0)); im.alpha_composite(M.LOGO, (40, 40))
    c = M.chip('TUTORIAL · CONCORSO 792 INFERMIERI', 24); im.alpha_composite(c, (RW - 40 - c.width, 52))
    t = M.testo_im(titolo, M.F('m9', 62), M.BIANCO, RW - 100, 1.05); im.alpha_composite(t, (50, 140)); return im

def frame_reel(fr, p, tl, gan, subs, finale):
    out = fondo().convert('RGBA'); i = p['sez']
    t = tl - p.get('lead', 0)
    if i == 10 and p['tipo'] == 'sez' and t >= M.tw(10, 'Se la prima scelta', -0.3):
        lista10(out, t); ysub = 1720
    elif p['tipo'] == 'bump' or i == 26:
        bg = fr.resize((int(1920 * RH / 1080), RH)).crop((int((1920 * RH / 1080 - RW) / 2), 0, int((1920 * RH / 1080 + RW) / 2), RH))
        bg = bg.filter(ImageFilter.GaussianBlur(30)).point(lambda v: int(v * 0.45)); out.paste(bg)
        box = (0, 0, 1215, 1080) if p['tipo'] == 'bump' else (60, 120, 1600, 1000)
        pz = fr.crop(box); h = int(pz.height * RW / pz.width); out.paste(pz.resize((RW, h), Image.LANCZOS), (0, 400 if p['tipo'] == 'bump' else 520))
        ysub = 1500
    else:
        sc = fr.crop((M.CX, M.CY, M.CX + M.CW, M.CY + M.CH)).resize((880, int(M.CH * 880 / M.CW)), Image.LANCZOS)
        m = M.MASCHERA.resize(sc.size); out.paste(sc, (100, 300), m)
        col = fr.crop((M.RX - 10, 128, M.RX + M.RW + 10, 830)); s = 900 / col.width
        out.paste(col.resize((900, int(col.height * s)), Image.LANCZOS), (90, 300 + sc.height + 15)); ysub = 300 + sc.height - 120
    out.alpha_composite(gan)
    if p['tipo'] == 'sez':
        t = tl - p['lead']
        for a, b, s in subs:
            if a <= t < b:
                im = M.testo_im(s, M.F('m9', 56), M.BIANCO, RW - 120, 1.05, stroke=5, sf=M.NERO)
                out.alpha_composite(im, (int(RW / 2 - im.width / 2), int(ysub - im.height / 2))); break
    if finale:
        c = M.chip('GUIDA COMPLETA: VIDEO SU YOUTUBE', 34, padx=30, pady=16); out.alpha_composite(c, (int(RW / 2 - c.width / 2), RH - 170))
    return out.convert('RGB')

def lista10(out, t):
    """le due liste dell'azienda, impaginate in verticale"""
    k, tw = M.k, M.tw; ev = t >= tw(10, 'Un esempio', -0.1)
    M.incolla(out, M.chip('PRIMA SCELTA TRA QUESTE?', 34, padx=26, pady=14), 60, 320)
    l1 = M.lista('PRIMA SCELTA', M.PRIME, 'AOU Padova' if ev else None, 960, M.VERDE); M.incolla(out, l1, 60, 400)
    t3 = tw(10, 'Puoi scegliere solo', -0.2)
    if t >= t3:
        b = k(t, t3, 0.5); d = ImageDraw.Draw(out)
        d.polygon([(RW / 2 - 40, 1000), (RW / 2 + 40, 1000), (RW / 2, 1050)], fill=M.GIALLO + (int(255 * b),))
        M.incolla(out, M.chip('SERVE UNA SECONDA OPZIONE, SOLO TRA:', 30, padx=24, pady=12), 60, 1062, b)
        l2 = M.lista('SECONDA OPZIONE', M.SECONDE, 'ULSS 6 Euganea' if ev else None, 960, (27, 58, 140)); M.incolla(out, l2, 60, 1130 + 40 * (1 - b), b)
    if ev: M.incolla(out, M.chip('ESEMPIO: PADOVA + ULSS 6 EUGANEA', 34, padx=26, pady=14), 60, 1500, k(t, tw(10, 'Un esempio'), 0.3))
    y = 1500
    for s_, f in [('Non è una seconda domanda', 'La seconda opzione'), ('Già di ruolo lì? Non puoi sceglierla', 'E ricorda'), ('Dopo la scadenza non si cambia', 'Dopo la scadenza')]:
        ts = tw(10, f, -0.1)
        if t >= ts and not ev or (ev and f != 'La seconda opzione' and t >= ts):
            pass
    att = [(s_, tw(10, f, -0.1)) for s_, f in [('Non è una seconda domanda', 'La seconda opzione'), ('Già di ruolo lì? Non puoi sceglierla', 'E ricorda'), ('Dopo la scadenza non si cambia', 'Dopo la scadenza')]]
    vis = [x for x in att if t >= x[1]]
    if vis and not (ev and t < att[1][1]):
        s_, ts = vis[-1]
        M.incolla(out, M.chip(s_, 34, fg=M.BIANCO, bg=M.ROSSO if 'scadenza' in s_ else M.NERO, r=20, padx=26, pady=14), 60, 1590, k(t, ts))

def fai(n):
    titolo, sezioni = REEL[n]; pezzi = [p for p in M.PEZZI if p['sez'] in sezioni]
    gan = gancio(titolo); muto = os.path.join(M.LAV, f'reel{n}_muto.mp4')
    tot = sum(p['dur'] for p in pezzi)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{RW}x{RH}', '-r', f'{FPS}', '-i', '-',
                            '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', muto], stdin=subprocess.PIPE)
    t0 = 0.0; voci = []
    for p in pezzi:
        f = M.Flusso(['-i', os.path.join(M.LAV, f"pezzo_{p['n']:02d}.mp4")], 1920, 1080)
        subs = sottotitoli(p['sez']) if p['tipo'] == 'sez' else []
        if p['tipo'] == 'sez': voci.append((p['sez'], t0 + p['lead']))
        for fi in range(int(round(p['dur'] * FPS))):
            fr = f.frame(); tl = fi / FPS
            enc.stdin.write(frame_reel(fr, p, tl, gan, subs, t0 + tl > tot - 4).tobytes())
        f.chiudi(); t0 += p['dur']
    enc.stdin.close(); enc.wait()
    ing, fil, vv = ['-i', muto], [], []
    for j, (s, t) in enumerate(voci, 1):
        ing += ['-i', M.P('audio', f'v{s:02d}.mp3')]; fil.append(f'[{j}:a]aresample=48000,adelay={int(t * 1000)}:all=1[v{j}]'); vv.append(f'[v{j}]')
    m = len(voci) + 1; ing += ['-stream_loop', '-1', '-i', f'{SU}/musica.mp3']
    fil.append(f'{"".join(vv)}amix=inputs={len(vv)}:normalize=0,asplit=2[voce][k]')
    fil.append(f'[{m}:a]aresample=48000,atrim=0:{t0},volume=0.22,afade=t=out:st={t0 - 2}:d=2[mu]')
    fil.append('[mu][k]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[md]')
    fil.append(f'[voce][md]amix=inputs=2:normalize=0,atrim=0:{t0},loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89[o]')
    out = os.path.join(OUT, f'Reel_792_{n}.mp4')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ing, '-filter_complex', ';'.join(fil), '-map', '0:v', '-map', '[o]', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{t0}', out], check=True)
    print(out, round(t0, 1))

if __name__ == '__main__':
    for n in [int(x) for x in sys.argv[1:]] or [1, 2, 3]: fai(n)
