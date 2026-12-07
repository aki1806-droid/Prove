"""Opera buffa, pilota «La Traviata del turno di notte»: monta la traccia del melodramma in lavoro/audio/narr.wav
(recitativo parlato, aria e coro cantati, applausi) e il tappeto musicale in musica_raw.wav (preludio sotto il
recitativo, archi sotto Achille). Aria e coro: ElevenLabs Music eleven_music_v2_5, flow ZmEfIkvVb9HCVa1Dqe1r.
python3 voci.py"""
import os, subprocess
L = os.path.dirname(os.path.abspath(__file__)) + '/lavoro/audio/'
run = lambda *a: subprocess.run([str(x) for x in a], check=True)

T_ARIA, T_CORO, T_ACH, DUR = 8.4, 38.4, 68.6, 80.0
# (file, istante, LUFS del pezzo prima del mix)
PEZZI = [('recit_A.mp3', 0.8, -16), ('aria.mp3', T_ARIA, -16), ('coro.mp3', T_CORO, -16),
         ('applausi.mp3', 37.7, -24), ('applausi.mp3', 67.2, -22)]


def pari(f, lufs, out):
    run('ffmpeg', '-v', 'error', '-y', '-i', L + f, '-af', f'loudnorm=I={lufs}:TP=-2:LRA=14', '-ar', 48000, '-ac', 2, out)


def traccia():
    ins, fc, lab = [], [], ''
    for i, (f, t, lufs) in enumerate(PEZZI):
        tmp = L + f'_p{i}.wav'; pari(f, lufs, tmp); ins += ['-i', tmp]; d = int(t * 1000)
        fc.append(f'[{i}:a]adelay={d}|{d}[p{i}]'); lab += f'[p{i}]'
    fc.append(lab + f'amix=inputs={len(PEZZI)}:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR}[a]')
    run('ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[a]', '-ar', 48000, '-ac', 2, L + 'narr.wav')


def musica():
    """preludio in pizzicato sotto il recitativo, poi silenzio (cantano loro), poi archi sotto Achille"""
    d = int((T_ACH - 0.6) * 1000)
    run('ffmpeg', '-v', 'error', '-y', '-i', L + 'preludio.wav', '-i', L + 'coda.wav', '-filter_complex',
        f'[0:a]atrim=0:{T_ARIA + 0.8},afade=in:d=0.6,afade=out:st={T_ARIA - 0.6}:d=1.4,volume=6dB[a];'
        f'[1:a]afade=in:d=1.2,volume=6dB,adelay={d}|{d}[b];[a][b]amix=inputs=2:normalize=0,apad=whole_dur={DUR + 1}[m]',
        '-map', '[m]', '-ar', 48000, '-ac', 2, L + 'musica_raw.wav')
    run('ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', 0.2, L + 'muto.wav')


if __name__ == '__main__':
    traccia(); musica()
    for i in range(len(PEZZI)):
        p = L + f'_p{i}.wav'
        if os.path.exists(p): os.remove(p)
    print(L + 'narr.wav')
