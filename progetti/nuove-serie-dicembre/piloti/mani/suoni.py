"""Le mani, pilota «Le quattro del mattino»: monta i suoni veri in lavoro/audio/narr.wav (nessun narratore),
la musica (solo sull'ultima inquadratura) in musica_raw.wav e la voce di Achille in chiusura.wav.
Suoni: ronzio del reparto e acqua generati con ffmpeg; bip, clic e uccelli dal catalogo HeyGen.
python3 suoni.py"""
import os, subprocess
L = os.path.dirname(os.path.abspath(__file__)) + '/lavoro/audio/'
run = lambda *a: subprocess.run([str(x) for x in a], check=True)
DUR, T_MUS = 32.0, 23.0


def genera():
    # ronzio del reparto di notte: rete a 50 Hz e un soffio d'aria, sotto le prime quattro inquadrature
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anoisesrc=color=brown:d=19:a=0.4', '-f', 'lavfi', '-i',
        "aevalsrc='0.05*sin(2*PI*50*t)+0.03*sin(2*PI*100*t)+0.015*sin(2*PI*150*t)':d=19:s=48000", '-filter_complex',
        '[0:a]lowpass=f=500,volume=0.5[n];[1:a]volume=0.8[h];[n][h]amix=inputs=2:normalize=0,afade=in:d=1.2,afade=out:st=16.5:d=2.5,aformat=channel_layouts=mono',
        '-ar', 48000, L + 'ronzio.wav')
    # acqua che scorre dal rubinetto: rumore filtrato con un tremolo irregolare
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anoisesrc=color=white:d=5.2:a=0.6', '-f', 'lavfi', '-i',
        'anoisesrc=color=pink:d=5.2:a=0.5', '-filter_complex',
        '[0:a]bandpass=f=2600:w=3000,tremolo=f=11:d=0.35[a];[1:a]bandpass=f=700:w=700,tremolo=f=6.5:d=0.4[b];'
        '[a][b]amix=inputs=2:normalize=0,aecho=0.7:0.5:23:0.3,volume=34dB,afade=in:d=0.5,afade=out:st=4.4:d=0.8,aformat=channel_layouts=mono',
        '-ar', 48000, L + 'acqua.wav')
    run('ffmpeg', '-v', 'error', '-y', '-i', L + 'beep.mp3', '-af', 'atrim=0:0.45,afade=out:st=0.3:d=0.15,aformat=channel_layouts=mono',
        '-ar', 48000, L + 'bip.wav')


# (file, istante, dB)
SUONI = [
    ('ronzio.wav', 0.0, -10),
    ('bip.wav', 1.2, -30), ('bip.wav', 3.4, -32),
    ('acqua.wav', 4.4, -12),
    ('click.mp3', 11.3, -20),
    ('bip.wav', 12.6, -34),
    ('uccelli.mp3', 18.4, -20),
]


def traccia():
    ins, fc, lab = [], [], ''
    for i, (f, t, db) in enumerate(SUONI):
        ins += ['-i', L + f]; d = int(t * 1000)
        extra = ',afade=in:d=1.5,afade=out:st=4.0:d=2.5' if f == 'uccelli.mp3' else ''
        fc.append(f'[{i}:a]aformat=channel_layouts=mono{extra},volume={db}dB,adelay={d}[s{i}]'); lab += f'[s{i}]'
    fc.append(lab + f'amix=inputs={len(SUONI)}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR}[a]')
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ar', 48000, '-ac', 1, L + 'narr.wav')


def musica():
    """silenzio fino all'ultima inquadratura, poi il pianoforte (22 s)"""
    d = int(T_MUS * 1000)
    run('ffmpeg', '-v', 'error', '-y', '-i', L + 'musica.wav', '-af', f'afade=in:d=1.5,adelay={d}|{d},apad=whole_dur={DUR + 1}',
        '-ar', 48000, '-ac', 2, L + 'musica_raw.wav')
    # stacchi senza effetto: un file muto per il motore
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', 0.2, L + 'muto.wav')


def voce():
    """presa unica di Achille, a velocità naturale: la frase va detta piano"""
    run('ffmpeg', '-v', 'error', '-y', '-i', L + 'achille_A.mp3', '-af', 'atrim=0.06,asetpts=PTS-STARTPTS,afade=out:st=5.3:d=0.1,acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=4',
        '-ar', 48000, '-ac', 1, L + 'chiusura.wav')


if __name__ == '__main__':
    genera(); traccia(); musica(); voce()
    print(L + 'narr.wav')
