"""Noir di corsia: avatar e clip animate con la chiave API di HeyGen (account 1, portafoglio API), dal 9/12/2026.
python3 media_api.py SLUG img url1 ... url6   scarica le immagini (create_image del connettore) in lavoro/img e fa foglio.jpg
python3 media_api.py SLUG clip                carica lavoro/img/1..6.png, le anima (heygen-video-1, 8 s, 1080p) in parallelo,
                                              scarica lavoro/clip/1..6.mp4 e fa il foglio lavoro/clip.jpg
python3 media_api.py SLUG avatar              carica chiusura_1_12.mp3 e fa il video di Achille (look Aki with a lapel
                                              microphone, webm), lo scarica in lavoro/avatar/avatar.webm
Ogni passo scrive saldo prima e dopo in lavoro/costi.txt."""
import json, os, subprocess, sys, threading
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../../strumenti')
import heygen_api as hg

Q = os.path.dirname(os.path.abspath(__file__)) + '/'
LOOK = 'e6d73d660d354b94b0a50c9692b7c34e'
MOTO = ('Slow cinematic film noir motion: rain streaming down the window glass, shadows of the venetian blinds drifting slowly, '
        'dust in the light beam, very slow camera push-in. Black and white. People stay still and seen from behind. No text.')


def saldo(): return hg.chiama('GET', '/v3/users/me')['wallet']['remaining_balance']


def nota(L, s):
    with open(L + 'costi.txt', 'a') as f: f.write(s + '\n')
    print(s)


def foglio(cartella, n, fr, uscita, w=216, h=384):
    from PIL import Image
    o = Image.new('RGB', (w * n, h * len(fr))); tmp = cartella + '_f.png'
    for i in range(1, n + 1):
        for j, t in enumerate(fr):
            src = f'{cartella}{i}.mp4' if t is not None else f'{cartella}{i}.png'
            a = ['-ss', str(t)] if t is not None else []
            subprocess.run(['ffmpeg', '-v', 'error', '-y', *a, '-i', src, '-frames:v', '1', '-vf', f'scale={w}:{h}', tmp], check=True)
            o.paste(Image.open(tmp), (w * (i - 1), h * j))
    os.remove(tmp); o.save(uscita); print(uscita)


def main():
    slug, cosa = sys.argv[1], sys.argv[2]; L = Q + slug + '/lavoro/'
    if cosa == 'img':
        d = L + 'img/'; os.makedirs(d, exist_ok=True)
        for i, u in enumerate(sys.argv[3:], 1): subprocess.run(['curl', '-sS', '-L', '-o', f'{d}{i}.png', u], check=True)
        foglio(d, len(sys.argv) - 3, [None], L + 'foglio.jpg', 272, 480); return
    s0 = saldo()
    if cosa == 'clip':
        d = L + 'clip/'; os.makedirs(d, exist_ok=True)
        ids = [hg.asset(L + f'img/{i}.png') for i in range(1, 7)]
        th = [threading.Thread(target=hg.anima, args=(a, MOTO, f'{d}{i}.mp4', 8)) for i, a in enumerate(ids, 1)]
        for t in th: t.start()
        for t in th: t.join()
        foglio(d, 6, [0.5, 4, 7.5], L + 'clip.jpg')
    elif cosa == 'avatar':
        os.makedirs(L + 'avatar', exist_ok=True)
        a = hg.asset(L + 'audio/chiusura_1_12.mp3')
        v = hg.avatar(LOOK, a, True, f'Noir di corsia {slug}')
        hg.scarica(v, L + 'avatar/avatar.webm')
        nota(L, f'avatar: audio {a}, video {v}')
    s1 = saldo(); nota(L, f'{cosa}: saldo API {s0} -> {s1} $ (costo {s0 - s1:.2f} $)')


if __name__ == '__main__':
    main()
