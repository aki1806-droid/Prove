"""Monta le voci delle due varianti: taglia ai silenzi tra i blocchi e mette pause decise a mano.
    python3 assembla.py  ->  A-montata.wav, A-tempi.json, B-montata.wav, B-tempi.json"""
import json, subprocess
V = {
 'A': dict(src='A_t1.mp3', tempo=1.04, testa=0.7, coda=4.0,
           blocchi=[(0, 5.19), (5.80, 9.41), (10.04, 16.18), (16.64, 20.92), (21.32, 25.96), (26.36, 33.6)],
           pause=[0.9, 0.9, 1.0, 0.8, 1.1]),
 'B': dict(src='B_t1.mp3', tempo=1.0, testa=1.2, coda=4.5,
           blocchi=[(0, 2.42), (3.03, 13.35), (13.88, 24.48), (24.92, 32.15), (32.60, 40.88), (41.29, 52.4)],
           pause=[1.0, 1.1, 1.2, 1.0, 1.2]),
}
for k, v in V.items():
    parti, tempi, t = [], [], v['testa']
    filt = []
    for i, (a, b) in enumerate(v['blocchi']):
        d = (b - a) / v['tempo']
        filt.append(f"[0:a]atrim={a}:{b},asetpts=PTS-STARTPTS,atempo={v['tempo']},afade=t=in:d=0.03,afade=t=out:st={max(d-0.05,0)}:d=0.05[b{i}]")
        tempi.append([round(t, 3), round(t + d, 3)])
        t += d + (v['pause'][i] if i < len(v['pause']) else 0)
    tot = t + v['coda']
    sil = lambda s, n: f"aevalsrc=0:d={s}:s=44100:c=mono[{n}]"
    seq = []
    filt.append(sil(v['testa'], 's0')); seq.append('[s0]')
    for i in range(len(v['blocchi'])):
        seq.append(f'[b{i}]')
        if i < len(v['pause']):
            filt.append(sil(v['pause'][i], f'p{i}')); seq.append(f'[p{i}]')
    filt.append(sil(v['coda'], 'sc')); seq.append('[sc]')
    filt.append(''.join(seq) + f'concat=n={len(seq)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[out]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', v['src'], '-filter_complex', ';'.join(filt), '-map', '[out]',
                    '-ar', '48000', '-ac', '1', f'{k}-montata.wav'], check=True)
    json.dump(dict(blocchi=tempi, durata=round(tot, 3)), open(f'{k}-tempi.json', 'w'), indent=1)
    print(k, round(tot, 2), tempi)
