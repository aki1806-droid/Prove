"""Anima le illustrazioni di un kit con la chiave API HeyGen (portafoglio API), tutte in parallelo.

    python3 anima_api.py progetto [secondi]     legge progetto/prompt_clip.json
Carica ogni immagine (asset.json), lancia image_to_video heygen-video-1 1080p (clip.json), aspetta, scarica in
lavoro/clip/<nome>.mp4 ed estrae i fotogrammi in lavoro/clip/<nome>/%04d.jpg. Riprende da dove si era fermato.
"""
import json, os, subprocess, sys, time
sys.path.insert(0, '/home/user/Prove/progetti/strumenti')
import heygen_api as H

p = sys.argv[1]; dur = int(sys.argv[2]) if len(sys.argv) > 2 else 8
prompt = json.load(open(f'{p}/prompt_clip.json'))
fa = f'{p}/asset.json'; fc = f'{p}/clip.json'
ass = json.load(open(fa)) if os.path.exists(fa) else {}
clip = json.load(open(fc)) if os.path.exists(fc) else {}
for n in prompt:
    if n not in ass:
        ass[n] = H.asset(f'{p}/kit/immagini/{n}.jpg'); json.dump(ass, open(fa, 'w'), indent=1)
for n, pr in prompt.items():
    if n not in clip:
        d = H.chiama('POST', '/v3/models/videos', {'model': 'heygen-video-1', 'mode': 'image_to_video', 'prompt': pr,
                                                    'image': {'type': 'asset_id', 'asset_id': ass[n]}, 'duration': dur,
                                                    'resolution': '1080p'})
        clip[n] = d['video_id']; json.dump(clip, open(fc, 'w'), indent=1); print('lanciata', n, d['video_id'], flush=True)
os.makedirs(f'{p}/lavoro/clip', exist_ok=True)
resta = {n: v for n, v in clip.items() if not os.path.isdir(f'{p}/lavoro/clip/{n}')}
while resta:
    for n, v in list(resta.items()):
        d = H.chiama('GET', f'/v3/models/videos/{v}')
        if d['status'] == 'completed':
            out = f'{p}/lavoro/clip/{n}.mp4'; H.scarica_url(d['video_url'], out)
            fr = f'{p}/lavoro/clip/{n}'; os.makedirs(fr + '_tmp', exist_ok=True)
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-q:v', '3', f'{fr}_tmp/%04d.jpg'], check=True)
            os.rename(fr + '_tmp', fr); del resta[n]
            print('pronta', n, d.get('width'), d.get('height'), len(os.listdir(fr)), flush=True)
        elif d['status'] in ('failed', 'cancelled'):
            print('FALLITA', n, d['status'], d.get('failure_message'), flush=True); del resta[n]
    if resta: time.sleep(20)
print('fine', p)
