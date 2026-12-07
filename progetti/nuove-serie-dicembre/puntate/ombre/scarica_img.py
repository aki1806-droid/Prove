"""python3 scarica_img.py CARTELLA url1 ... url6 : scarica le immagini create_image in CARTELLA/lavoro/img/1..6.png
e fa il foglio CARTELLA/lavoro/foglio.jpg"""
import subprocess, sys, os
d = sys.argv[1] + '/lavoro/img/'; os.makedirs(d, exist_ok=True)
for i, u in enumerate(sys.argv[2:], 1): subprocess.run(['curl', '-s', '-o', f'{d}{i}.png', u], check=True)
n = len(sys.argv) - 2
ins = sum([['-i', f'{d}{i}.png'] for i in range(1, n + 1)], [])
fc = ';'.join(f'[{i}]scale=272:480[s{i}]' for i in range(n)) + ';' + ''.join(f'[s{i}]' for i in range(n)) + f'hstack={n}'
subprocess.run(['ffmpeg', '-v', 'error', '-y', *ins, '-filter_complex', fc, sys.argv[1] + '/lavoro/foglio.jpg'], check=True)
print(sys.argv[1] + '/lavoro/foglio.jpg')
