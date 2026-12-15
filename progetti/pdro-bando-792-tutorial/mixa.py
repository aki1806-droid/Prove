"""Audio e unione del tutorial 792 (16:9): pezzi muti -> video, voce per sezione, musica abbassata sotto la voce, effetti, -14 LUFS.
Scrive anche i sottotitoli .srt (numeri in cifre) per YouTube.
    python3 mixa.py  ->  media/output/Tutorial_792_infermieri_16x9.mp4  e  sottotitoli_16x9.srt"""
import json, os, re, subprocess
QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
LAV = P('media', 'lavoro'); OUT = P('media', 'output'); os.makedirs(OUT, exist_ok=True)
SU = P('..', 'strumenti', 'oggetti', 'suoni')
T = json.load(open(os.path.join(LAV, 'tempi.json'))); PEZZI, DUR = T['pezzi'], T['durata']

# 1. video: concatenazione dei pezzi
lista = os.path.join(LAV, 'lista.txt')
open(lista, 'w').write(''.join(f"file 'pezzo_{p['n']:02d}.mp4'\n" for p in PEZZI))
muto = os.path.join(LAV, 'video_muto.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lista, '-c', 'copy', muto], check=True)

# 2. audio
ing, filtri, voci, n = ['-i', muto], [], [], 1
for p in PEZZI:
    if p['tipo'] != 'sez': continue
    ing += ['-i', P('audio', f"v{p['sez']:02d}.mp3")]
    filtri.append(f"[{n}:a]aresample=48000,adelay={int(p['voce'] * 1000)}:all=1[v{n}]"); voci.append(f'[v{n}]'); n += 1
ing += ['-stream_loop', '-1', '-i', f'{SU}/musica.mp3']; m = n; n += 1
effetti = []
for p in PEZZI:
    if p['tipo'] == 'bump':
        effetti += [('riser.mp3', max(0, p['t0'] - 1.6), 0.30), ('timbro.mp3', p['t0'] + 0.4, 0.45)]
fx = []
for j, (f, t, vol) in enumerate(effetti):
    ing += ['-i', f'{SU}/{f}']
    filtri.append(f'[{n}:a]aresample=48000,volume={vol},adelay={int(t * 1000)}:all=1[e{j}]'); fx.append(f'[e{j}]'); n += 1
filtri.append(f'{"".join(voci)}amix=inputs={len(voci)}:normalize=0,asplit=2[voce][chiave]')
filtri.append(f'[{m}:a]aresample=48000,atrim=0:{DUR},volume=0.22,afade=t=in:d=1.0,afade=t=out:st={DUR - 3}:d=3[mus]')
filtri.append('[mus][chiave]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[musd]')
filtri.append(f'[voce][musd]{"".join(fx)}amix=inputs={2 + len(fx)}:normalize=0,atrim=0:{DUR},loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=0.89[out]')
out = os.path.join(OUT, 'Tutorial_792_infermieri_16x9.mp4')
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ing, '-filter_complex', ';'.join(filtri), '-map', '0:v', '-map', '[out]',
                '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', '-t', f'{DUR}', out], check=True)
print(out)

# 3. sottotitoli (le parole come le dice la voce, i numeri in cifre)
SOST = [('settecentonovantadue', '792'), ('quindici euro', '15 €'), ('duemilaventisette', '2027'), ('duemilaventisei', '2026'),
        ('duemilaventiquattro', '2024'), ('sedici dicembre', '16 dicembre'), ('quattordici gennaio', '14 gennaio'), ('alle diciotto', 'alle 18'),
        ('ore diciotto', 'ore 18'), ('ventisei', '26'), ('ventiquattro moduli', '24 moduli'), ('centonovantacinque', '195'),
        ('quattrocentotrenta', '430'), ('dodicimilanovecento', '12.900'), ('elle esse enne ti uno', 'L/SNT1'), ("all'ottanta per cento", "all'80%"),
        ('settantacinque per cento', '75%'), ('zero sessantotto', '068'), ('AZERO, 2026, 068, CON', 'AZERO/2026/068/CON'),
        ('ULSS tre, quattro, cinque, sette, otto, nove', 'ULSS 3, 4, 5, 7, 8, 9'), ('ULSS uno', 'ULSS 1'), ('ULSS due', 'ULSS 2'), ('ULSS sei', 'ULSS 6'),
        ('ULSS tre', 'ULSS 3'), ('Uno:', '1:'), ('Due:', '2:'), ('Tre:', '3:'), ('Quattro:', '4:'), ('Cinque:', '5:'), ('Sei:', '6:'),
        ('al massimo dieci', 'al massimo 10'), ('quattro cose', '4 cose'), ('sei tappe', '6 tappe'), ('tre cose', '3 cose')]
def srt_t(x): h, r = divmod(x, 3600); m_, s = divmod(r, 60); return f'{int(h):02d}:{int(m_):02d}:{int(s):02d},{int(round((s % 1) * 1000)) % 1000:03d}'
righe, k = [], 1
for p in PEZZI:
    if p['tipo'] != 'sez': continue
    pw = [w for w in json.load(open(P('audio', f"v{p['sez']:02d}.json")))['parole'] if w.get('type', 'word') == 'word']
    gruppi, g = [], []
    for w in pw:
        g.append(w); testo = ' '.join(x['text'] for x in g)
        if len(testo) > 38 or re.search(r'[.!?:]$', w['text']) and len(testo) > 14: gruppi.append(g); g = []
    if g: gruppi.append(g)
    for g in gruppi:
        testo = ' '.join(x['text'] for x in g)
        for a, b in SOST: testo = re.sub(re.escape(a), b, testo, flags=re.I) if a[0].islower() else testo.replace(a, b)
        a_, b_ = p['voce'] + g[0]['start'], p['voce'] + g[-1]['end'] + 0.15
        righe.append(f'{k}\n{srt_t(a_)} --> {srt_t(b_)}\n{testo}\n'); k += 1
open(os.path.join(OUT, 'sottotitoli_16x9.srt'), 'w').write('\n'.join(righe))
print('srt', k - 1)
