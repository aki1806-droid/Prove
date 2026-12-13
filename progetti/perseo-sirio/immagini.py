"""Immagini ChatGPT (gpt-image-2.6-flare) del video Perseo Sirio: una richiesta per immagine, senza riprovare.
c1 usa i volantini CISL come riferimento (stesso personaggio); le altre sono render 3D smeraldo e oro.
    python3 immagini.py tutte   oppure   python3 immagini.py c1 c3"""
import base64, os, sys
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
c = OpenAI(api_key='proxy-injected')
QUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(f'{QUI}/img', exist_ok=True)
NOTXT = ' No text, no letters, no numbers, no logos, no watermark.'
STILE3D = (' Premium cinematic 3D render, modern tech keynote style, deep emerald green studio background with soft '
           'volumetric light, warm gold rim light, glossy reflective floor, polished gold and frosted emerald glass materials, '
           'shallow depth of field, ultra detailed photorealistic materials, vertical composition with calm empty space in '
           'the upper third for titles.' + NOTXT)
P = {
 'c1': ('Vertical illustration in exactly the same style as the reference flyers (glossy hyper-detailed semi-caricature, '
        'green and yellow palette) but WITHOUT any text, logo box, cards or banners: only the scene. The same recurring '
        'character (curly dark hair, big moustache, joyful laughing expression) dressed as a builder in a green and yellow '
        'work jacket and a yellow hard hat, carefully laying a shiny gold brick on top of a small tower of gold bricks on a '
        'sunny construction site at golden hour, scaffolding behind, warm sun flare. Plain gold bricks with nothing written '
        'on them. Calm sky in the upper third.' + NOTXT),
 'c2': 'Three large polished gold bricks floating in mid-air above a glossy dark emerald floor, about to stack on top of each other, sparkles of gold dust.' + STILE3D,
 'c3': 'A tall clear glass jar on a glossy surface half full of shiny gold coins, more gold coins falling into it from above, coins glinting.' + STILE3D,
 'c4': 'A big elegant glowing gold arrow pointing downward, descending in front of a frosted glass dial gauge whose needle points to the low end, abstract tick marks without numbers.' + STILE3D,
 'c5': 'A community of dozens of glossy rounded abstract figurines (sphere head on a smooth rounded body, no faces) standing together on a glossy floor, most frosted emerald glass, several polished gold as if newly joined, connected by thin glowing gold lines.' + STILE3D,
 'c6': 'An elegant glass and gold hourglass with golden sand flowing, next to a glossy emerald desk calendar block with one day highlighted by a gold ring, no numbers on the calendar.' + STILE3D,
 'c7': ('Cinematic vertical photograph at sunset: a cosy Italian country house with green shutters and a flowering garden, '
        'a wooden bench in the foreground under a tree, warm golden light, gentle lens flare, serene and hopeful, '
        'calm sky in the upper third, no people.' + NOTXT),
}
REF = [f'{QUI}/ref/df4b7c81-28f1-4334-a1ed-e2c31e3196f2.jpg', f'{QUI}/ref/e373c335-9f83-4c05-930c-0a6b72ba3c49.jpg']


def fa(k):
    out = f'{QUI}/img/{k}.png'
    if os.path.exists(out):
        return k + ' già fatta'
    try:
        if k == 'c1':
            r = c.images.edit(model='gpt-image-2.6-flare', image=[open(p, 'rb') for p in REF], prompt=P[k], size='1024x1536', n=1)
        else:
            r = c.images.generate(model='gpt-image-2.6-flare', prompt=P[k], size='1024x1536', n=1)
        open(out, 'wb').write(base64.b64decode(r.data[0].b64_json)); return k + ' ok'
    except Exception as e:
        return f'{k} ERRORE {e}'


nomi = sorted(P) if sys.argv[1:] == ['tutte'] else sys.argv[1:]
with ThreadPoolExecutor(7) as ex:
    for r in ex.map(fa, nomi):
        print(r, flush=True)
