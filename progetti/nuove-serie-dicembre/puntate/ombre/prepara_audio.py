"""python3 prepara_audio.py CARTELLA url_narratrice url_achille : scarica le due voci in CARTELLA/lavoro/audio,
narratrice con atempo 1,06 (narr.wav), Achille con atempo 1,12 (chiusura.wav e chiusura_1_12.mp3 per l'avatar),
copia musica e stacco del pilota; stampa la dimensione di chiusura_1_12.mp3 per il caricamento su HeyGen"""
import os, shutil, subprocess, sys
d = sys.argv[1] + '/lavoro/audio/'; os.makedirs(d, exist_ok=True)
run = lambda *a: subprocess.run([str(x) for x in a], check=True)
run('curl', '-s', '-o', d + 'narr_A.mp3', sys.argv[2]); run('curl', '-s', '-o', d + 'chiusura_A.mp3', sys.argv[3])
run('ffmpeg', '-v', 'error', '-y', '-i', d + 'narr_A.mp3', '-af', 'atempo=1.06', '-ar', 48000, d + 'narr.wav')
run('ffmpeg', '-v', 'error', '-y', '-i', d + 'chiusura_A.mp3', '-af', 'atempo=1.12', '-ar', 48000, d + 'chiusura.wav')
run('ffmpeg', '-v', 'error', '-y', '-i', d + 'chiusura.wav', '-b:a', '192k', d + 'chiusura_1_12.mp3')
P = os.path.dirname(os.path.abspath(__file__)) + '/../../piloti/ombre/lavoro/audio/'
for f in ('musica_raw.wav', 'pagina.mp3'): shutil.copy(P + f, d + f)
print(os.path.getsize(d + 'chiusura_1_12.mp3'))
