"""Immagini ChatGPT (gpt-image-2.6-flare) dei trailer 1-4: una richiesta per immagine, senza riprovare.
La chiave la mette il proxy (segnaposto proxy-injected).
    python3 immagini.py NOME [NOME ...]      oppure    python3 immagini.py tutte"""
import base64, os, sys
from concurrent.futures import ThreadPoolExecutor
from openai import OpenAI
c = OpenAI(api_key='proxy-injected')
QUI = os.path.dirname(os.path.abspath(__file__))
STILE = (' Photorealistic cinematic film still, anamorphic movie trailer look, dramatic lighting, film grain, '
         'Italian public hospital setting, realistic adult people, no text, no letters, no numbers, no logos.')
GENERE = {
 't1': ' Heist movie style, cool teal and amber grading, slick and confident.',
 't2': ' Spy thriller style, night, deep blues with neon reflections, tense.',
 't3': ' Survival drama style, darkness with isolated pools of warm light, lonely and quiet.',
 't4': ' Courtroom drama style, warm golden light, solemn and emotional.',
}
P = {
 't1a': 'Four hospital workers in scrubs and a white coat walking side by side toward the camera down a long hospital corridor in slow motion, determined faces.',
 't1b': 'Close-up of hands spreading payslips and photocopies across a table under a single hanging lamp, a magnifying glass and a red pen.',
 't1c': 'A nurse in her forties studying a payslip at a kitchen table at night, highlighter in hand, some lines circled in red, frowning.',
 't1d': 'An old metal archive drawer sliding open, packed with paper folders, dust in a beam of light, like a bank vault being opened.',
 't1e': 'A male nurse taking off his glasses and looking straight ahead with a sly confident half smile, city lights reflected in the window behind.',
 't1f': 'Overhead view of a small group of hospital colleagues around a table covered in papers, planning together, one pointing at a sheet.',
 't1g': 'A union representative in a sweater with a lanyard and a nurse sitting side by side at a desk, checking a payslip line by line, friendly and focused.',
 't1h': 'A plain blank plastic membership card lying on a wooden desk next to a coffee cup and a pen, golden light, shallow depth of field.',
 't2a': 'A smartphone glowing on a bedside table at night, a man in bed in the background with eyes wide open, waiting for the call.',
 't2b': 'A hospital technician in a dark jacket grabbing a backpack and car keys by the front door at two in the morning, coat half on.',
 't2c': 'A family dinner table abandoned mid-meal, a pushed-back chair, a fork on the plate, a phone lighting up on the tablecloth.',
 't2d': 'A small car driving fast through rainy night streets toward a lit hospital, wet asphalt with neon reflections, seen from behind.',
 't2e': 'A silhouette in a long coat walking through the sliding glass doors of a hospital emergency entrance at night, backlit.',
 't2f': 'Extreme close-up of tired but alert eyes reflected in a car rear-view mirror at night, red traffic light glow.',
 't2g': 'Operating room lights switching on at night, two staff in scrubs and caps preparing instruments quickly.',
 't2h': 'A union representative and a hospital worker talking across a desk with an open contract booklet between them, warm office light, reassuring.',
 't3a': 'Wide shot of a hospital building at night with only one floor lit, an island of light in a sea of darkness.',
 't3b': 'A nurse alone at the nurses station at three in the morning, a paper coffee cup, monitors glowing, tired eyes.',
 't3c': 'A long dark hospital corridor at night with a single lit doorway at the far end.',
 't3d': 'Call lights glowing above several patient room doors in a dark hospital corridor, all at the same time.',
 't3e': 'A nurse at a window looking at a very faint pale dawn far on the horizon, her reflection in the glass.',
 't3f': 'Two night shift colleagues sharing a quick break in a tiny staff room, exhausted but smiling, steam from mugs.',
 't3g': 'Shift change at dawn in a hospital ward, the night team handing over to the morning team, warm sunrise light.',
 't3h': 'A union representative talking with a night nurse outside the hospital at sunrise, both holding coffee, a reassuring moment.',
 't4a': 'A woman in her thirties in a simple blazer standing in the middle of a crowded wood-paneled courtroom, every face turned toward her, light from tall windows.',
 't4b': 'A woman sitting at her kitchen table holding a formal letter with a disappointed expression, envelopes piled beside her.',
 't4c': 'Hands turning pages of a thick dense document, a wall calendar behind with one date circled in red.',
 't4d': 'An empty courtroom with wooden benches and a judge bench, a single beam of sunlight through high windows.',
 't4e': 'A woman waiting alone on a bench in a long marble hallway of a courthouse, small in the frame.',
 't4f': 'A union advisor and a woman sitting side by side reading documents together at a table, the advisor pointing at a paragraph, supportive.',
 't4g': 'The same woman and the advisor walking up the steps of a courthouse together, confident, morning light.',
 't4h': 'Tall double wooden doors opening onto bright warm light, seen from inside a dark hallway.',
}


def fa(k):
    out = f'{QUI}/img/{k}.png'
    if os.path.exists(out):
        return k + ' già fatta'
    try:
        r = c.images.generate(model='gpt-image-2.6-flare', prompt=P[k] + GENERE[k[:2]] + STILE, size='1024x1536', n=1)
        open(out, 'wb').write(base64.b64decode(r.data[0].b64_json)); return k + ' ok'
    except Exception as e:
        return f'{k} ERRORE {e}'


nomi = sorted(P) if sys.argv[1:] == ['tutte'] else sys.argv[1:]
with ThreadPoolExecutor(6) as ex:
    for r in ex.map(fa, nomi):
        print(r, flush=True)
