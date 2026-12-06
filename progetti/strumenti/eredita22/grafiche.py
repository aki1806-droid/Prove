"""Grafiche dei video del 22 dicembre (palette e caratteri del brief): testi a schermo, cartello, chiusura, libro sul tavolo.
Importato da monta.py."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1080, 1920
FONDO = (9, 21, 33); BLU = (26, 40, 54); ARGENTO = (152, 162, 165); TESTO = (238, 242, 244); ORO = (176, 141, 87)
FD = '/home/user/Prove/progetti/strumenti/eredita/font/eb/'
F = lambda s, st='Regular': ImageFont.truetype(f'{FD}EBG-{st}.ttf', s)
COP = '/home/user/Prove/progetti/ei-p1-l-invito/pacchetto/copertina_fronte.png'
TOP, BASSO = 250, H - 420          # niente testo sopra 250 px e sotto 1500 px


def fondo_notte():
    im = Image.new('RGB', (W, H), FONDO)
    alone = Image.new('L', (W, H), 0); d = ImageDraw.Draw(alone)
    d.ellipse((-200, 300, W + 200, 1500), fill=150)
    alone = alone.filter(ImageFilter.GaussianBlur(220))
    return Image.composite(Image.new('RGB', (W, H), BLU), im, alone)


def righe(d, testo, font, cx, y, col, interl=1.22):
    """Scrive righe centrate a partire da y; ritorna la y finale."""
    for r in testo.split('\n'):
        w = d.textlength(r, font=font); d.text((cx - w / 2, y), r, font=font, fill=col)
        y += int(font.size * interl)
    return y


def testo_png(testo, out, corsivo=True, size=66, posizione='basso'):
    """Testo a schermo trasparente, con una sfumatura scura dietro per leggerlo sopra le immagini."""
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    f = F(size, 'Italic' if corsivo else 'Medium'); n = testo.count('\n') + 1; h = int(size * 1.22) * n
    y0 = BASSO - h - 40 if posizione == 'basso' else (H - h) // 2
    ombra = Image.new('L', (W, H), 0); do = ImageDraw.Draw(ombra)
    do.rectangle((0, y0 - 150, W, y0 + h + 150), fill=150); ombra = ombra.filter(ImageFilter.GaussianBlur(90))
    base = Image.new('RGBA', (W, H), FONDO + (0,)); base.putalpha(ombra)
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); righe(ImageDraw.Draw(sh), testo, f, W / 2, y0 + 3, (0, 0, 0, 200))
    sh = sh.filter(ImageFilter.GaussianBlur(4))
    im = Image.alpha_composite(Image.alpha_composite(base, sh), im)
    righe(ImageDraw.Draw(im), testo, f, W / 2, y0, TESTO)
    im.save(out)


def adatta(d, testo, st, size, maxw):
    while d.textlength(testo, font=F(size, st)) > maxw: size -= 1
    return F(size, st)


def cartello(out):
    im = fondo_notte(); d = ImageDraw.Draw(im)
    f1 = adatta(d, 'MARTEDÌ 22 DICEMBRE · ORE 16:30', 'SemiBold', 80, 990)
    f2 = adatta(d, "Patronato dell'Arcella · Padova", 'Medium', 76, 990)
    f3 = F(60, 'Italic')
    y = 720
    d.line((W / 2 - 60, y - 70, W / 2 + 60, y - 70), fill=ARGENTO, width=2)
    y = righe(d, 'MARTEDÌ 22 DICEMBRE · ORE 16:30', f1, W / 2, y, ORO) + 34
    y = righe(d, "Patronato dell'Arcella · Padova", f2, W / 2, y, ORO) + 50
    d.line((W / 2 - 60, y, W / 2 + 60, y), fill=ARGENTO, width=2)
    righe(d, 'Ingresso gratuito su prenotazione', f3, W / 2, y + 50, TESTO)
    im.save(out)


def testo_su_notte(testo, out, size=110):
    im = fondo_notte(); d = ImageDraw.Draw(im)
    f = F(size, 'Italic'); n = testo.count('\n') + 1
    righe(d, testo, f, W / 2, (H - int(size * 1.22) * n) // 2, TESTO)
    im.save(out)


def chiusura(frase, out_fondo, out_cop):
    """Fondo della chiusura (frase in alto, titolo, autore, invito) e la copertina a parte, che monta.py ingrandisce."""
    im = fondo_notte(); d = ImageDraw.Draw(im)
    fq = F(66, 'Italic'); y = righe(d, frase, fq, W / 2, 270, TESTO, 1.18)
    ct = Image.open(COP).convert('RGB'); cw = 480; ch = int(ct.height * cw / ct.width)
    ct.resize((cw, ch), Image.LANCZOS).save(out_cop)
    yc = max(y + 36, 420); cy = yc + ch // 2
    yt = yc + ch + 48
    yt = righe(d, 'Eredità Invisibili', F(76, 'SemiBold'), W / 2, yt, TESTO)
    yt = righe(d, 'Achille Pagliaro', F(50), W / 2, yt + 2, ARGENTO)
    righe(d, 'Prenota il tuo posto: link nel post', F(50, 'Italic'), W / 2, yt + 28, TESTO)
    im.save(out_fondo)
    return cy, yt + 28 + 52


def libro_sul_tavolo(tavolo, out):
    """La copertina vera appoggiata sul tavolo, con ombra e una leggera rotazione."""
    bg = Image.open(tavolo).convert('RGB').resize((W, int(W * 1344 / 752)), Image.LANCZOS)
    bg = bg.crop((0, (bg.height - H) // 2, W, (bg.height - H) // 2 + H))
    ct = Image.open(COP).convert('RGBA'); cw = 600; ch = int(ct.height * cw / ct.width)
    ct = ct.resize((cw, ch), Image.LANCZOS)
    m = 60; tela = Image.new('RGBA', (cw + 2 * m, ch + 2 * m), (0, 0, 0, 0))
    ombra = Image.new('RGBA', tela.size, (0, 0, 0, 0)); ImageDraw.Draw(ombra).rectangle((m + 18, m + 26, m + cw + 18, m + ch + 26), fill=(0, 0, 0, 170))
    tela = Image.alpha_composite(ombra.filter(ImageFilter.GaussianBlur(22)), tela); tela.alpha_composite(ct, (m, m))
    tela = tela.rotate(-4, resample=Image.BICUBIC, expand=True)
    luce = Image.new('RGBA', tela.size, (255, 200, 140, 0))
    bg = bg.convert('RGBA'); bg.alpha_composite(tela, ((W - tela.width) // 2, 720 - tela.height // 2 + 60))
    bg.convert('RGB').save(out)
