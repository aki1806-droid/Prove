"""Le mani: scarica in suoni/ gli effetti del catalogo HeyGen (account 1) e copia quelli del pilota.
python3 libreria.py"""
import json, os, shutil, subprocess, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../../strumenti')
import heygen_api as hg
Q = os.path.dirname(os.path.abspath(__file__)) + '/'; S = Q + 'suoni/'; P = Q + '../../piloti/mani/lavoro/audio/'
# nome: (ricerca, id)
CAT = {'pagina': ('page turn', '9b77ef762e4f45f2'), 'penna': ('pen writing on paper', '4de5bc1dbd9d3657'),
       'tap': ('soft piano', '19bd1766de8cc714'), 'guanto': ('latex glove snap', 'd1df010fe987dfc5'),
       'colpo': ('door close', '8d4ae3b6d7018833'), 'tasti': ('typing keyboard', 'e401e115a4d1c08b'),
       'armadietto': ('handshake', '16f02aa01300616d'), 'applausi': ('applause small room', '0a051ee00d11c49e')}
for nome, (q, i) in CAT.items():
    d = hg.chiama('GET', '/v3/audio/sounds?' + urllib.parse.urlencode({'type': 'sound_effects', 'query': q, 'limit': 10, 'min_score': 0.3}))
    lst = d if isinstance(d, list) else d.get('sounds') or d.get('items') or []
    u = next(s['audio_url'] for s in lst if s['id'] == i)
    subprocess.run(['curl', '-sS', '-L', '-o', S + nome + '.mp3', u], check=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', S + nome + '.mp3', '-ac', '1', '-ar', '48000', S + nome + '.wav'], check=True)
    print(nome, i)
for f, n in (('ronzio.wav', 'ronzio.wav'), ('acqua.wav', 'acqua.wav'), ('bip.wav', 'bip.wav'), ('musica.wav', 'piano.wav'), ('uccelli.mp3', 'uccelli.mp3')):
    shutil.copy(P + f, S + n)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', P + 'click.mp3', '-ac', '1', '-ar', '48000', S + 'click.wav'], check=True)
