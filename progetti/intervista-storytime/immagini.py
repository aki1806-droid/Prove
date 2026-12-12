"""Immagini ChatGPT (gpt-image-2.6-flare), una richiesta per immagine, senza riprovare. La chiave la mette il proxy.
    python3 immagini.py NOME [NOME ...]   (in parallelo)"""
import base64, sys
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
c = OpenAI(api_key='proxy-injected')
STILE = ' Cinematic, realistic photograph, warm natural light, soft film grain, shallow depth of field, no text, no letters, no logos.'
PROMPT = {
 'mano': 'Close-up of a nurse in light blue scrubs gently holding the hand of an elderly patient lying in a hospital bed, '
         'evening light from the window, quiet and tender moment, faces out of focus.',
 'mappa': 'An old hand-drawn paper map spread on a wooden table at dawn, a brass compass on it, a cup of tea, '
          'soft mist outside the window, calm and silent atmosphere.',
 'silenzio': 'A man seen from behind sitting alone on a wooden bench at the edge of a misty lake at sunrise, '
             'perfect stillness, birds far away, contemplative silence.',
 'eredita': 'A father lying on the grass in a park with his two young sons, brothers about 5 and 8 years old with short boyish '
            'haircuts, wearing t-shirts and shorts, all three looking up in wonder at a dandelion seed floating in golden afternoon light, '
            'seen from slightly above, joyful and tender. Exactly two boys and one man, no girls.',
 'specchi': 'A man standing in a dim room surrounded by several tall antique mirrors, each mirror shows a slightly different '
            'reflection of him, moody and introspective, warm and blue tones.',
 'ascolto': 'Two adults sitting on a park bench in autumn, one speaking softly with eyes down, the other listening with full attention, '
            'leaning slightly forward, warm afternoon light, intimate and respectful.',
 'turno': 'A meeting room table with several people talking over each other, one woman silently waiting with her mouth slightly open '
          'to speak, others gesturing, slightly chaotic, seen from the side, office daylight.',
 'lettura': 'A person reading a book in an armchair next to a window at dusk, a warm lamp, the pages softly lit, '
            'a stack of books on the floor, peaceful and absorbed.',
}
def fa(k):
    r = c.images.generate(model='gpt-image-2.6-flare', prompt=PROMPT[k] + STILE, size='1024x1536', n=1)
    open(f'img/{k}.png', 'wb').write(base64.b64decode(r.data[0].b64_json)); return k
with ThreadPoolExecutor(4) as ex:
    for k in ex.map(lambda k: (lambda: fa(k))() if True else None, sys.argv[1:]): print(k, 'ok', flush=True)
