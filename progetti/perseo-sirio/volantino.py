"""Volantino Fondo Perseo Sirio nello stile della serie CISL FP verde e giallo (riferimenti in ref/).
ChatGPT gpt-image-2.6-flare, una sola richiesta, senza riprovare. La chiave la mette il proxy.
    python3 volantino.py            -> img/volantino_grezzo.png
I contatti si scrivono dopo, a mano, con contatti.py (i modelli sbagliano i numeri)."""
import base64, os, sys
from openai import OpenAI

QUI = os.path.dirname(os.path.abspath(__file__))
os.makedirs(f'{QUI}/img', exist_ok=True)
OUT = f'{QUI}/img/volantino_grezzo.png'
REF = [f'{QUI}/ref/df4b7c81-28f1-4334-a1ed-e2c31e3196f2.jpg', f'{QUI}/ref/e373c335-9f83-4c05-930c-0a6b72ba3c49.jpg']

PROMPT = """Create a NEW vertical union flyer in exactly the same graphic style, layout system, colour palette, typography and logo treatment as the reference flyers (same series). Keep the identical CISL FP PADOVA ROVIGO logo in a white rounded box at top left, copied faithfully from the references. Same look: glossy hyper-detailed semi-caricature illustration, green and yellow brand colours, bold italic condensed headlines with yellow brush-stroke highlights, green rounded info cards with white line icons, big glowing gold banner, dark green footer.

New scene (building your future pension): on a sunny construction site at golden hour, the same recurring character from the references (curly dark hair, big moustache, joyful laughing expression) dressed as a builder in a green and yellow work jacket and a yellow hard hat with a small CISL FP PADOVA ROVIGO badge, proudly laying a shiny gold brick on top of a growing tower of three big gold bricks. The three bricks are engraved, from bottom to top: "TFR", "1% TUO", "+1% DELL'ENTE". Behind him, at the top of the tower, a small warm cosy house with a garden and a bench at sunset, symbol of a serene retirement. No other characters, nobody in blue, no rival.

All text in Italian, spelled EXACTLY as written, no extra text:

Headline top right, huge, two lines: "LA TUA PENSIONE" / "SI COSTRUISCE OGGI"
Subtitle: "Fondo Perseo Sirio: il fondo pensione dei dipendenti pubblici."

Four green cards on the right, each with a white line icon:
"+1% DALL'AMMINISTRAZIONE – se versi anche tu almeno l'1%"
"DEDUCIBILE – fino a 5.300 euro l'anno dal reddito"
"TASSE PIÙ LEGGERE – sulla prestazione dal 15% fino al 9%"
"SENZA SCOPO DI LUCRO – vigilato dalla COVIP"

Big gold glowing banner in the lower middle: "SANITÀ, REGIONI ED ENTI LOCALI, MINISTERI, UNIVERSITÀ E RICERCA"

Cream info box with a green calendar icon: "Assunto dal 2019? Hai 6 mesi per scegliere: se non scegli, aderisci per silenzio-assenso. Chiedi a noi prima di decidere."

Closing slogan, two lines, white then yellow brush highlight: "IL FUTURO NON SI ASPETTA." / "SI COSTRUISCE."

At the very bottom, leave a plain solid dark green band covering the bottom 13% of the image, completely EMPTY, with no text, no icons and no logos in it (contact details will be added later)."""

if os.path.exists(OUT):
    sys.exit('già fatto: ' + OUT)
c = OpenAI(api_key='proxy-injected')
try:
    r = c.images.edit(model='gpt-image-2.6-flare', image=[open(p, 'rb') for p in REF], prompt=PROMPT,
                      size='1024x1536', n=1)
    open(OUT, 'wb').write(base64.b64decode(r.data[0].b64_json)); print('ok', OUT)
except Exception as e:
    print('ERRORE', e)
