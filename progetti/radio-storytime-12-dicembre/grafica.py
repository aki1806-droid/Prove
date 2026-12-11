"""Grafica comune (font, colori, pezzi PIL) per volantino e video della promo radio StoryTime."""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
QUI = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(QUI, *a)
FD = P('lavoro', 'font'); os.makedirs(FD, exist_ok=True)
def _mont(w):
    p = f'{FD}/m{w}.ttf'
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont
        f = TTFont(P('..', 'strumenti', 'leggende', 'font', f'montserrat-latin-{w}-normal.woff2')); f.flavor = None; f.save(p)
    return p
_c = {}
def F(k, px):
    if (k, px) not in _c:
        _c[(k, px)] = ImageFont.truetype({'m8': _mont('800'), 'm9': _mont('900'), 'i': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                                          'im': '/usr/share/fonts/opentype/inter/Inter-Medium.otf'}[k], int(px))
    return _c[(k, px)]
NOTTE, CREMA, ROSSO, AMBRA, BIANCO, NERO = (14, 20, 38), (250, 243, 230), (226, 45, 45), (255, 183, 77), (255, 255, 255), (16, 16, 20)
LIBRI = [('Il Volo', 'delle Radici', (38, 92, 70)), ('Mappe', 'Silenziose', (36, 60, 120)), ('Eredità', 'Invisibili', (150, 70, 40))]

def scritta(testo, f, fill, stroke=0, sf=NERO, pad=10):
    bb = ImageDraw.Draw(Image.new('RGBA', (1, 1))).textbbox((0, 0), testo, font=f, stroke_width=stroke)
    im = Image.new('RGBA', (bb[2] - bb[0] + 2 * pad, bb[3] - bb[1] + 2 * pad), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((pad - bb[0], pad - bb[1]), testo, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf); return im

def etichetta(testo, px, fg=NERO, bg=AMBRA, rot=0, padx=30, pady=16):
    s = scritta(testo, F('m9', px), fg, pad=0)
    im = Image.new('RGBA', (s.width + 2 * padx, s.height + 2 * pady), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 14, fill=bg + (255,))
    im.alpha_composite(s, (padx, pady))
    return im.rotate(rot, expand=True, resample=Image.BICUBIC) if rot else im

def on_air(px=54):
    s = scritta('ON AIR', F('m9', px), BIANCO, pad=0)
    im = Image.new('RGBA', (s.width + 110, s.height + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 16, fill=ROSSO + (255,))
    r = s.height // 2; cy = im.height // 2
    d.ellipse((26, cy - r // 2, 26 + r, cy + r // 2 + (r % 2)), fill=BIANCO + (255,))
    im.alpha_composite(s, (40 + r, 20)); return im

def libro(t1, t2, col, w=280, h=400):
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), 14, fill=col + (255,))
    d.rectangle((0, 0, 22, h - 1), fill=tuple(int(c * 0.7) for c in col) + (255,))
    d.line((48, 60, w - 30, 60), fill=AMBRA + (255,), width=4); d.line((48, h - 70, w - 30, h - 70), fill=AMBRA + (255,), width=4)
    f = F('m9', 40 if w >= 260 else 30)
    d.text((48 + (w - 78) / 2, h / 2 - 28), t1, font=f, fill=CREMA, anchor='mm')
    d.text((48 + (w - 78) / 2, h / 2 + 28), t2, font=F('m8', f.size * 0.75), fill=CREMA, anchor='mm')
    d.text((48 + (w - 78) / 2, h - 40), 'Achille Pagliaro', font=F('im', f.size * 0.5), fill=(235, 225, 205), anchor='mm')
    return im

def ombra(im, r=18, alfa=120, off=(0, 14)):
    o = Image.new('RGBA', (im.width + 4 * r, im.height + 4 * r), (0, 0, 0, 0))
    m = im.getchannel('A').point(lambda v: alfa if v > 10 else 0)
    o.paste((0, 0, 0, 255), (2 * r + off[0], 2 * r + off[1]), m)
    o = o.filter(ImageFilter.GaussianBlur(r)); o.alpha_composite(im, (2 * r, 2 * r)); return o

def onde(w, h, fase=0.0, col=AMBRA):
    import math
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); n = 41
    for i in range(n):
        x = 10 + i * (w - 20) / (n - 1)
        a = (0.25 + 0.75 * abs(math.sin(i * 0.55 + fase))) * (1 - abs(i - n / 2) / (n / 2) * 0.6) * h / 2
        d.rounded_rectangle((x - 5, h / 2 - a, x + 5, h / 2 + a), 5, fill=col + (255,))
    return im

COPERTINE = ['copertina_volo_delle_radici.png', 'copertina_mappe_silenziose.png', 'copertina_eredita_invisibili.png']  # da Higgsfield
def copertina(i, h, wmax=None):
    """Copertina originale alta h (larghezza al massimo wmax), angoli appena smussati e bordo sottile."""
    im = Image.open(P('img', COPERTINE[i])).convert('RGBA')
    s = h / im.height
    if wmax and im.width * s > wmax: s = wmax / im.width
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 8, fill=255)
    im.putalpha(m); ImageDraw.Draw(im).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 8, outline=(255, 255, 255, 90), width=2)
    return im
