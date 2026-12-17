"""Immagine 1080x1350 del post «Chiedi la guida alla domanda 792» (riuso, nessun costo)."""
import subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter
SP = '/tmp/claude-0/s/782035574644/scratchpad/'
M8, M9 = '../pdro-cartellino-fine-anno/lavoro/font/m800.ttf', '../pdro-cartellino-fine-anno/lavoro/font/m900.ttf'
f = lambda p, s: ImageFont.truetype(p, s)
SCURO, VERDE, GIALLO, ROSSO = (6, 51, 26), (0, 99, 59), (255, 210, 0), (214, 4, 43)
W, H = 1080, 1350
foto = Image.open('../pdro-bando-792-tutorial/media/img/img8.png').convert('RGB')
s = max(W / foto.width, 760 / foto.height); foto = foto.resize((round(foto.width * s), round(foto.height * s)), Image.LANCZOS)
x = (foto.width - W) // 2; foto = foto.crop((x, 0, x + W, 760))
im = Image.new('RGB', (W, H), SCURO); im.paste(foto, (0, 0)); d = ImageDraw.Draw(im, 'RGBA')
for y in range(260): d.line([(0, 500 + y), (W, 500 + y)], fill=SCURO + (int(255 * (y / 260) ** 1.4),))
logo = Image.open('../pdro-bando-792-post/asset/logo.png').convert('RGBA'); logo = logo.resize((230, round(logo.height * 230 / logo.width)))
d.rounded_rectangle([40, 40, 40 + 250, 40 + logo.height + 20], 18, fill=(255, 255, 255, 240)); im.paste(logo, (50, 50), logo)
d.rounded_rectangle([700, 590, 1040, 670], 40, fill=GIALLO); d.text((870, 630), '792 POSTI', font=f(M9, 44), fill=SCURO, anchor='mm')
d.text((60, 700), 'CONCORSO INFERMIERI · AZIENDA ZERO', font=f(M8, 30), fill=(155, 225, 93))
d.text((60, 745), 'La domanda,', font=f(M9, 92), fill='white')
d.text((60, 845), 'passo passo.', font=f(M9, 92), fill=GIALLO)
for i, t in enumerate(['✓ 26 schede, fino alla ricevuta', '✓ Video tutorial e corso gratuito', '✓ Scadenza: 14 gennaio 2027, ore 18']):
    d.text((60, 985 + i * 56), t.replace('✓', '•'), font=f(M8, 36), fill=(238, 245, 240))
d.rounded_rectangle([60, 1180, 700, 1280], 50, fill=ROSSO); d.text((380, 1230), 'Chiedi la guida gratis', font=f(M9, 40), fill='white', anchor='mm')
subprocess.run(['pdftoppm', '-f', '1', '-l', '1', '-r', '50', '-png', '../pdro-bando-792-tutorial/guida/guida-aggiornata.pdf', SP + 'pc'], check=True)
cop = Image.open(SP + 'pc-01.png').convert('RGB'); cop = cop.resize((250, round(cop.height * 250 / cop.width)), Image.LANCZOS).rotate(-6, expand=True, fillcolor=SCURO)
sh = Image.new('L', (W, H), 0); ImageDraw.Draw(sh).rectangle([800, 1010, 800 + cop.width - 20, 1010 + cop.height - 20], fill=170)
im.paste((0, 15, 8), mask=sh.filter(ImageFilter.GaussianBlur(14))); im.paste(cop, (790, 990))
im.save('post-guida.jpg', quality=88)
