"""Scarica le clip image_to_video delle Leggende (account 1, connettore) appena sono pronte: legge
pdro-leggende-di-corsia/clip_ids.txt (righe «NN/S0k video_id») e salva pdro-leggende-NN-*/clip_ai/S0k.mp4.
Interroga lo stato con la chiave API (lettura gratuita). Gira finché trova clip mancanti.
    python3 segui_clip.py [minimo NN]"""
import glob, os, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
import heygen_api as h
PR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
MIN = int(sys.argv[1]) if len(sys.argv) > 1 else 16
while True:
    manca = 0
    for r in open(f'{PR}/pdro-leggende-di-corsia/clip_ids.txt'):
        p = r.split()
        if len(p) != 2 or '/' not in p[0] or int(p[0].split('/')[0]) < MIN: continue
        n, s = p[0].split('/'); dd = glob.glob(f'{PR}/pdro-leggende-{n}-*')
        if not dd: continue
        dest = f'{dd[0]}/clip_ai/{s}.mp4'
        if os.path.exists(dest): continue
        d = h.chiama('GET', f'/v3/models/videos/{p[1]}')
        if d['status'] == 'completed':
            h.scarica_url(d['video_url'], dest); print(p[0], 'scaricata', flush=True)
        elif d['status'] in ('failed', 'cancelled'):
            print(p[0], 'FALLITA', d.get('failure_message'), flush=True)
        else:
            manca += 1
    if not manca and '--sempre' not in sys.argv: break
    time.sleep(30)
