"""Volantino social 1080×1350 (e storia 1080×1920) della promo radio.  python3 volantino.py -> output/*.png"""
from grafica import *
import numpy as np

def fondo(W, H):
    im = Image.open(P('img', 'A_studio.png')).convert('RGB')
    s = max(W / im.width, H * 0.62 / im.height); im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    base = Image.new('RGB', (W, H), NOTTE); base.paste(im, ((W - im.width) // 2, 0))
    a = np.linspace(0, 1, H)[:, None]; g = np.clip((a - 0.25) / 0.3, 0, 1)
    ov = (np.array(NOTTE)[None, None] * g[..., None] + np.array(base)[..., :] * (1 - g[..., None]) * 0.85)
    return Image.fromarray(ov.astype(np.uint8)).convert('RGBA')

def volantino(W, H, y0, hl=340):
    im = fondo(W, H); d = ImageDraw.Draw(im)
    im.alpha_composite(etichetta('SABATO 12 DICEMBRE', 64, rot=-2), (50, y0))
    d.text((W / 2, y0 + 170), 'Achille Pagliaro in radio', font=F('m9', 66), fill=BIANCO, anchor='mm')
    d.text((W / 2, y0 + 240), 'ospite di StoryTime su Radio Canale Italia', font=F('im', 38), fill=CREMA, anchor='mm')
    d.text((W / 2, y0 + 320), 'I miei libri e l\'importanza della comunicazione', font=F('i', 36), fill=AMBRA, anchor='mm')
    yl = y0 + 380
    for j, (t1, t2, col) in enumerate(LIBRI):
        b = ombra(libro(t1, t2, col, int(hl * 0.74), hl), r=12)
        im.alpha_composite(b, (int(W / 2 + (j - 1) * 320 - b.width / 2), yl))
    yb = yl + hl + 50
    d.rounded_rectangle((60, yb, W - 60, yb + 230), 26, fill=(255, 255, 255, 235))
    d.text((W / 2, yb + 48), 'Ascoltami dalle 10 alle 24', font=F('m9', 46), fill=NOTTE, anchor='mm')
    d.text((W / 2, yb + 112), 'canaleitalia.it/radio', font=F('m9', 52), fill=ROSSO, anchor='mm')
    d.text((W / 2, yb + 180), '«Ascolta Radio StoryTime» → la tua regione → Play', font=F('im', 32), fill=(60, 66, 80), anchor='mm')
    return im.convert('RGB')

volantino(1080, 1350, 350, 300).save(P('output', 'Volantino_radio_StoryTime_1080x1350.png'))
volantino(1080, 1920, 900).save(P('output', 'Volantino_radio_StoryTime_storia_1080x1920.png'))
print('ok')
