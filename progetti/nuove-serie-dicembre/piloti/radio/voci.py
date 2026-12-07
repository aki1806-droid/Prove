"""Radio Notte, pilota «Sintonia»: monta la traccia del radiodramma (tre voci più i rumori di scena) in lavoro/audio/narr.wav
e la musica in lavoro/audio/musica_raw.wav. Le prese sono una per voce (flow ElevenLabs MXabXHchXNGEIoTijmjR);
le battute si ritagliano coi tempi delle parole restituiti da ElevenLabs. Lo speaker passa dal filtro «radio».
python3 voci.py"""
import os, subprocess
L = os.path.dirname(os.path.abspath(__file__)) + '/lavoro/audio/'
run = lambda *a: subprocess.run([str(x) for x in a], check=True)

# (file, inizio, fine nella presa, istante nel video, filtro)
RADIO = 'highpass=f=320,lowpass=f=3600,acompressor=threshold=-18dB:ratio=3,volume=1.0'
BATTUTE = [
    ('speaker_A.mp3', 0.20, 6.35, 1.60, RADIO),    # Sono le due e dieci. Questa è Radio Notte…
    ('elsa_A.mp3',    0.05, 6.95, 9.00, None),     # Il letto dodici dorme…
    ('dario_A.mp3',   0.13, 4.10, 17.40, None),    # Elsa, hanno scritto in chat…
    ('elsa_A.mp3',    7.95, 9.30, 21.90, None),    # Domani è il mio riposo.
    ('dario_A.mp3',   4.93, 7.02, 23.80, None),    # Lo so. Hanno scritto lo stesso.
    ('elsa_A.mp3',   10.37, 14.00, 27.80, None),   # Ogni volta dico di sì…
    ('speaker_A.mp3', 6.60, 12.45, 32.50, RADIO),  # A chi ci ascolta dai reparti…
    ('elsa_A.mp3',   15.00, 18.35, 39.20, None),   # Dario… tu sai chi chiamare, domattina?
    ('dario_A.mp3',   8.05, 10.15, 43.00, None),   # Sì. Ma intanto scriviamolo.
    ('speaker_A.mp3', 12.85, 14.95, 45.80, RADIO), # Radio Notte. Continua.
]
# rumori: (file, istante, dB, filtro aggiuntivo)
RUMORI = [
    ('sintonia.wav', 0.00, -6, None),
    ('beep.mp3', 8.30, -24, 'atrim=0:4,afade=out:st=3:d=1'),
    ('passi.wav', 16.30, -14, None),
    ('static.mp3', 26.40, -20, None),
    ('drone.mp3', 26.50, -22, 'afade=in:d=1'),
]
DUR = 49.0


def sintonia():
    """fruscio e fischio di manopola che gira, 1,8 s"""
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anoisesrc=color=pink:d=1.8:a=0.5', '-f', 'lavfi', '-i',
        "aevalsrc='0.12*sin(2*PI*(1400-500*t)*t)+0.06*sin(2*PI*(600+900*t)*t)':d=1.8:s=48000", '-filter_complex',
        '[0:a]bandpass=f=1800:w=1400,volume=0.6[n];[1:a]volume=0.8[s];[n][s]amix=inputs=2:normalize=0,afade=in:d=0.15,afade=out:st=1.3:d=0.5,aformat=channel_layouts=mono',
        '-ar', 48000, L + 'sintonia.wav')


def passi():
    """quattro passi morbidi sul pavimento del reparto"""
    ins, fc = [], []
    for i in range(4):
        ins += ['-i', L + 'tap.mp3']; d = int(i * 480)
        fc.append(f'[{i}:a]aformat=channel_layouts=mono,adelay={d},volume={0.8 + 0.1 * (i % 2)}[p{i}]')
    fc.append(''.join(f'[p{i}]' for i in range(4)) + 'amix=inputs=4:normalize=0,lowpass=f=2500,aecho=0.6:0.4:60:0.25[a]')
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ar', 48000, L + 'passi.wav')


def traccia():
    ins, fc, lab = [], [], ''
    for i, (f, a, b, t, flt) in enumerate(BATTUTE):
        ins += ['-i', L + f]; d = int(t * 1000)
        fc.append(f'[{i}:a]atrim={a}:{b},asetpts=PTS-STARTPTS,aformat=channel_layouts=mono,afade=in:d=0.03,afade=out:st={b - a - 0.06}:d=0.06'
                  + (f',{flt}' if flt else '') + f',adelay={d}[v{i}]'); lab += f'[v{i}]'
    n = len(BATTUTE)
    for j, (f, t, db, flt) in enumerate(RUMORI):
        ins += ['-i', L + f]; d = int(t * 1000)
        fc.append(f'[{n + j}:a]aformat=channel_layouts=mono' + (f',{flt}' if flt else '') + f',volume={db}dB,adelay={d}[r{j}]'); lab += f'[r{j}]'
    fc.append(lab + f'amix=inputs={n + len(RUMORI)}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR}[a]')
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ar', 48000, '-ac', 1, L + 'narr.wav')


def musica():
    """il brano dura 30 s: due giri incrociati"""
    run('ffmpeg', '-v', 'error', '-y', '-i', L + 'musica30.wav', '-i', L + 'musica30.wav', '-filter_complex',
        '[0:a][1:a]acrossfade=d=4:c1=tri:c2=tri[a]',
        '-map', '[a]', '-ar', 48000, L + 'musica_lunga.wav')
    run('ffmpeg', '-v', 'error', '-y', '-i', L + 'musica_lunga.wav', '-i', L + 'musica30.wav', '-filter_complex',
        '[0:a][1:a]acrossfade=d=4:c1=tri:c2=tri[a]', '-map', '[a]', '-ar', 48000, L + 'musica_raw.wav')


if __name__ == '__main__':
    sintonia(); passi(); traccia(); musica()
    print(L + 'narr.wav')
