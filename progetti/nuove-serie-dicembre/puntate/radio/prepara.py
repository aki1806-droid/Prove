"""Radio Notte, puntate 2-10: prepara l'audio di una puntata.
python3 prepara.py SLUG url_speaker url_elsa url_dario url_achille

Ogni voce è una presa unica eleven_v4 (ElevenLabs diretto) con le sue battute separate da una riga vuota, nell'ordine del
copione. Le battute si ritagliano coi tempi delle parole di ElevenLabs, scritti in parole/SLUG.json
({voce: [[inizio, fine] di ogni battuta]}, più ACHILLE: {frammento: istante} per la grafica di chiusura); senza quel
file si prova con le N-1 pause più lunghe (ma eleven_v4 fra battute della stessa presa pausa poco: meglio i tempi). Poi si mettono in fila con i rumori di scena e si scrive:
  SLUG/lavoro/audio/narr.wav        radiodramma (voci, filtro radio sullo speaker, rumori)
  SLUG/lavoro/audio/chiusura.wav    Achille con atempo 1,12, e chiusura_1_12.mp3 da caricare per l'avatar
  SLUG/lavoro/tempi.json            istanti di ogni battuta e rumore, scene, T_ACH e DUR per monta.py
Stampa la durata delle battute ritagliate, per controllare che il taglio sia giusto (devono seguire la lunghezza del testo)."""
import json, os, re, shutil, subprocess, sys

Q = os.path.dirname(os.path.abspath(__file__)) + '/'
P = Q + '../../piloti/radio/lavoro/audio/'
run = lambda *a: subprocess.run([str(x) for x in a], check=True)
RADIO = 'highpass=f=320,lowpass=f=3600,acompressor=threshold=-18dB:ratio=3,volume=1.0'
VOCI = ('SPEAKER', 'ELSA', 'DARIO')
# rumore: (file, dB, filtro, di quanto avanza la scena dopo che parte, durata della didascalia)
RUMORI = {
    'sintonia': ('sintonia.wav', -6, None, 1.5, 1.6),
    'fruscio': ('static.mp3', -20, 'atrim=0:2.5,afade=out:st=1.8:d=0.7', 1.0, 1.6),
    'beep': ('beep.mp3', -24, 'atrim=0:4,afade=out:st=3:d=1', 0.7, 1.6),
    'passi': ('passi.wav', -14, None, 1.1, 1.5),
    'notifica': ('notifica.wav', -16, None, 0.8, 1.4),
    'notifiche': ('notifiche.wav', -16, None, 1.9, 2.0),
    'telefono': ('telefono.wav', -16, None, 2.6, 2.6),
    'carta': ('carta.wav', -14, None, 0.9, 1.4),
    'silenzio': (None, 0, None, 1.6, 1.6),
}


def suoni(L):
    for f in ('sintonia.wav', 'static.mp3', 'beep.mp3', 'passi.wav', 'musica_raw.wav'):
        shutil.copy(P + f, L + f)
    lav = lambda nome, expr, d, extra='': run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', f"aevalsrc='{expr}':d={d}:s=48000",
                                               '-af', 'aformat=channel_layouts=mono' + extra, L + nome)
    # notifica: due note brevi, come un telefono in tasca
    nota = lambda f, a: f"0.5*sin(2*PI*{f}*t)*exp(-14*(t-{a}))*gte(t,{a})"
    lav('notifica.wav', nota(1320, 0) + '+' + nota(1760, 0.12), 0.8, ',afade=out:st=0.6:d=0.2')
    # notifiche: cinque notifiche una dopo l'altra, sempre più fitte
    lav('notifiche.wav', '+'.join(nota(1320 + 110 * (i % 2), a) + '+' + nota(1760, a + 0.1) for i, a in enumerate([0, 0.5, 0.9, 1.2, 1.45])), 2.0,
        ',afade=out:st=1.7:d=0.3')
    # telefono del reparto: due squilli a 425 Hz modulati
    lav('telefono.wav', '0.35*sin(2*PI*425*t)*(0.6+0.4*sin(2*PI*25*t))*(lt(mod(t,1.3),0.9))', 2.6, ',afade=out:st=2.3:d=0.3')
    # carta: fruscio di fogli
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anoisesrc=color=white:d=1.0:a=0.4', '-af',
        "highpass=f=1500,lowpass=f=7000,volume='0.3+0.7*abs(sin(2*PI*3*t))':eval=frame,afade=in:d=0.05,afade=out:st=0.7:d=0.3,aformat=channel_layouts=mono",
        '-ar', 48000, L + 'carta.wav')


def dura(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True,
                                text=True).stdout)


def taglia(f, n):
    """[(inizio, fine)] delle n battute nella presa: le n-1 pause interne più lunghe sono i confini"""
    s = subprocess.run(['ffmpeg', '-i', f, '-af', 'silencedetect=noise=-42dB:d=0.12', '-f', 'null', '-'], capture_output=True, text=True).stderr
    a = [float(x) for x in re.findall(r'silence_start: ([\d.]+)', s)]
    b = [float(x) for x in re.findall(r'silence_end: ([\d.]+)', s)]
    D = dura(f); sil = list(zip(a, b + [D] * (len(a) - len(b))))
    ini = sil[0][1] if sil and sil[0][0] < 0.05 else 0.0
    fin = sil[-1][0] if sil and sil[-1][1] >= D - 0.05 else D
    interne = [p for p in sil if p[0] > ini + 0.05 and p[1] < fin - 0.05]
    confini = sorted(sorted(interne, key=lambda p: p[1] - p[0], reverse=True)[:n - 1])
    if len(confini) < n - 1: sys.exit(f'{f}: trovate {len(confini) + 1} battute invece di {n}')
    tagli, a0 = [], ini
    for p in confini: tagli.append((max(0, a0 - 0.04), p[0] + 0.08)); a0 = p[1]
    tagli.append((max(0, a0 - 0.04), min(D, fin + 0.1)))
    return tagli


def main(slug, urls):
    pu = next(p for p in json.load(open(Q + 'copioni.json'))['puntate'] if p['slug'] == slug)
    R = Q + slug + '/'; L = R + 'lavoro/audio/'; os.makedirs(L, exist_ok=True)
    for v, u in zip(VOCI + ('ACHILLE',), urls): run('curl', '-sS', '-L', '-o', L + v.lower() + '_A.mp3', u)
    run('ffmpeg', '-v', 'error', '-y', '-i', L + 'achille_A.mp3', '-af', 'atempo=1.12', '-ar', 48000, L + 'chiusura.wav')
    run('ffmpeg', '-v', 'error', '-y', '-i', L + 'chiusura.wav', '-b:a', '192k', L + 'chiusura_1_12.mp3')
    suoni(L)
    battute = {v: [x for s in pu['scene'] for x in s['x'] if x.get('v') == v] for v in VOCI}
    par = json.load(open(Q + 'parole/' + slug + '.json')) if os.path.exists(Q + 'parole/' + slug + '.json') else {}
    tagli = {}
    for v in VOCI:
        if v in par:     # [inizio della prima parola, fine dell'ultima] di ogni battuta, dai tempi di ElevenLabs
            b = par[v]; D = dura(L + v.lower() + '_A.mp3')
            tagli[v] = [(max(0, a - 0.05), min(e + 0.15, b[j + 1][0] - 0.02 if j + 1 < len(b) else D)) for j, (a, e) in enumerate(b)]
            if len(b) != len(battute[v]): sys.exit(f'{v}: {len(b)} tempi per {len(battute[v])} battute')
        else:
            tagli[v] = taglia(L + v.lower() + '_A.mp3', len(battute[v]))
    usati = {v: 0 for v in VOCI}
    ev, sc, t = [], [], 0.0
    for k, s in enumerate(pu['scene']):
        if k: t += 0.45
        sc.append(0.0 if k == 0 else round(t - 0.25, 2))
        for x in s['x']:
            if 'r' in x:
                f, db, flt, av, dd = RUMORI[x['r']]
                ev.append(dict(tipo='r', r=x['r'], d=x['d'], t=round(t, 2), dur=dd, file=f, db=db, flt=flt, scena=k)); t += av
            else:
                v = x['v']; a, b = tagli[v][usati[v]]; usati[v] += 1
                ev.append(dict(tipo='v', v=v, testo=x['t'], i=x.get('i'), t=round(t, 2), dur=round(b - a, 2), a=a, b=b, scena=k)); t += b - a + 0.3
    T_ACH = round(t + 0.15, 2); dach = dura(L + 'chiusura.wav'); DUR = round(T_ACH + dach + 1.7, 2)
    SC = [(sc[k], sc[k + 1] if k + 1 < len(sc) else round(T_ACH - 0.3, 2), str(k + 1)) for k in range(len(sc))] + [(round(T_ACH - 0.3, 2), DUR, 'fine')]
    json.dump(dict(eventi=ev, SC=SC, T_ACH=T_ACH, DUR=DUR, dur_achille=round(dach, 2)), open(R + 'lavoro/tempi.json', 'w'), ensure_ascii=False, indent=1)
    # traccia del radiodramma
    ins, fc, lab = [], [], ''
    for i, e in enumerate(x for x in ev if x['tipo'] == 'v' or x['file']):
        d = int(e['t'] * 1000)
        if e['tipo'] == 'v':
            ins += ['-i', L + e['v'].lower() + '_A.mp3']
            fc.append(f"[{i}:a]atrim={e['a']}:{e['b']},asetpts=PTS-STARTPTS,aformat=channel_layouts=mono,afade=in:d=0.03,"
                      f"afade=out:st={e['b'] - e['a'] - 0.06}:d=0.06" + (f',{RADIO}' if e['v'] == 'SPEAKER' else '') + f',adelay={d}[e{i}]')
        else:
            ins += ['-i', L + e['file']]
            fc.append(f"[{i}:a]aformat=channel_layouts=mono" + (f",{e['flt']}" if e['flt'] else '') + f",volume={e['db']}dB,adelay={d}[e{i}]")
        lab += f'[e{i}]'
    n = lab.count('[')
    fc.append(lab + f'amix=inputs={n}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR}[a]')
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ar', 48000, '-ac', 1, L + 'narr.wav')
    for e in ev:
        if e['tipo'] == 'v': print(f"{e['t']:6.2f} {e['dur']:5.2f}s {len(e['testo']) / e['dur']:5.1f} c/s  {e['v']:7} {e['testo'][:60]}")
    print('T_ACH', T_ACH, 'DUR', DUR, 'SC', [s[0] for s in SC])
    print('chiusura_1_12.mp3', os.path.getsize(L + 'chiusura_1_12.mp3'))


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:6])
