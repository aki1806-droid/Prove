"""Immagini ChatGPT (gpt-image-2.6-flare), una richiesta per immagine, senza riprovare. La chiave la mette il proxy."""
import base64, sys
from openai import OpenAI
c = OpenAI(api_key='proxy-injected')
PROMPT = {
 'A_studio': 'Vertical 9:16 photograph of a small warm radio broadcast studio at night: a professional broadcast microphone on a '
             'boom arm in the foreground, headphones on a wooden desk, a stack of three hardcover books beside it, a glowing red '
             '"ON AIR" sign on the wall behind, soft bokeh, warm amber and deep blue tones, cinematic, realistic, no people, no other text.',
 'C_mattina': 'Vertical 9:16 photograph of a cozy home kitchen table on a sunny Saturday morning: a vintage wooden radio switched on with a '
              'warm glowing dial, a steaming cup of coffee, a stack of three hardcover books, soft golden sunlight through the window, '
              'warm tones, cinematic, realistic, no people, no text.',
 'D_ascolto': 'Vertical 9:16 photograph of an adult woman sitting on a sofa by a window wearing headphones, smiling while listening, '
              'holding an open book on her lap, a smartphone beside her, soft natural daylight, warm tones, shallow depth of field, '
              'realistic, candid, no text.',
 'E_microfono': 'Vertical 4:5 photograph, close-up of a vintage chrome broadcast microphone in the lower half of the frame, warm amber '
               'bokeh lights and a softly glowing red on-air lamp in the dark blue background, plenty of empty dark space in the '
               'upper part, cinematic, realistic, no people, no text, no letters.',
 'F_parole': 'Vertical photograph of an old wooden desk seen from above at a slight angle: an open notebook with blank pages, a '
             'fountain pen, a cup of coffee, a small vintage radio and a pair of reading glasses, warm soft window light, calm '
             'and intimate mood, plenty of empty space in the center, realistic, no people, no text, no letters, no writing.',
 'B_dialogo': 'Vertical 9:16 photograph, two adults sitting at a small cafe table by a window talking warmly: one speaks with an open '
              'hand gesture, the other listens attentively and smiles, two cups of coffee, soft natural afternoon light, warm tones, '
              'shallow depth of field, faces partly in soft focus, realistic, candid, no text.',
}
for k in sys.argv[1:]:
    r = c.images.generate(model='gpt-image-2.6-flare', prompt=PROMPT[k], size='1024x1536', n=1)
    open(f'img/{k}.png', 'wb').write(base64.b64decode(r.data[0].b64_json)); print(k, 'ok')
