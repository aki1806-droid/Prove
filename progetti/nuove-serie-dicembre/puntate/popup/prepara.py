"""Libro pop-up, puntate 2-10: python3 prepara.py SLUG url_narratrice url_achille
Scarica le due voci eleven_v4 (maestra Lea, Achille nuovo 1) in SLUG/lavoro/audio, tutte e due con atempo 1,12 come il pilota:
narr.wav, chiusura.wav e chiusura_1_12.mp3 da caricare per l'avatar. Copia musica, voltapagina e «pop» del pilota.
Stampa le durate: i tempi delle scene si ricavano dalle parole di ElevenLabs divise per 1,12."""
import os, shutil, subprocess, sys
Q = os.path.dirname(os.path.abspath(__file__)) + '/'
d = Q + sys.argv[1] + '/lavoro/audio/'; os.makedirs(d, exist_ok=True)
run = lambda *a: subprocess.run([str(x) for x in a], check=True)
run('curl', '-sS', '-L', '-o', d + 'narr_A.mp3', sys.argv[2]); run('curl', '-sS', '-L', '-o', d + 'chiusura_A.mp3', sys.argv[3])
for a, b in (('narr_A.mp3', 'narr.wav'), ('chiusura_A.mp3', 'chiusura.wav')):
    run('ffmpeg', '-v', 'error', '-y', '-i', d + a, '-af', 'atempo=1.12', '-ar', 48000, d + b)
run('ffmpeg', '-v', 'error', '-y', '-i', d + 'chiusura.wav', '-b:a', '192k', d + 'chiusura_1_12.mp3')
P = Q + '../../piloti/popup/lavoro/audio/'
for f in ('musica_raw.wav', 'pagina.mp3', 'pop.mp3'): shutil.copy(P + f, d + f)
du = lambda f: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)
print('narr', round(du(d + 'narr.wav'), 2), 'chiusura', round(du(d + 'chiusura.wav'), 2))
