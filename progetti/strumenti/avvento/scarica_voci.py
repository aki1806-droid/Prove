"""Scarica le voci (narratore e chiusura) delle puntate dalle risposte di creative_get_flow_run_status già presenti nella
trascrizione della sessione (o in un file di risultato salvato), cercando per session id.
    python3 scarica_voci.py <file sessioni: NN narr achille [nodo]> [file risultato ...]"""
import glob, json, os, re, subprocess, sys
SERIE = os.environ.get('SERIE', 'pdro-avvento')   # SERIE=pdro-feste per le storie delle Feste
url = {}
fonti = sys.argv[2:] or glob.glob('/root/.claude/projects/-home-user/*.jsonl')
for p in fonti:
    for m in re.finditer(r'content_generation/(\w{20})/(\w{20})/content\.mp3\?Expires=\d+&KeyName=[\w-]+&Signature=[\w=_-]+', open(p, errors='ignore').read().replace('\\u0026', '&')):
        url[m.group(1)] = m.group(0)
for l in open(sys.argv[1]):
    n, a, b = l.split()[:3]
    d = glob.glob(f'{SERIE}-{n}-*')[0]
    for s, f in ((a, 'narratore_grezzo.mp3'), (b, 'achille_grezzo.mp3')):
        if s not in url: print('manca', n, s); continue
        subprocess.run(['curl', '-s', '-o', f'{d}/audio/{f}', 'https://elevenlabsusercontent.com/database/workspace/42ad1d6601b14957b60e12df5f5ba63d/' + url[s]], check=True)
    subprocess.run(f'ffmpeg -nostdin -v error -y -i {d}/audio/achille_grezzo.mp3 -af atempo=1.12 -ar 44100 -ac 1 {d}/audio/S08.wav && '
                   f'ffmpeg -nostdin -v error -y -i {d}/audio/S08.wav -b:a 192k {d}/audio/S08_up.mp3', shell=True, check=True)
    print(n, 'ok')
