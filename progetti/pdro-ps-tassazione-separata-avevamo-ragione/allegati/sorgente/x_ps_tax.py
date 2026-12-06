# "RIAVVOLGIAMO IL NASTRO" – vittoria CISL FP sulla tassazione separata degli arretrati PS/SUEM
import sys, subprocess; sys.path.insert(0, '/home/claude/st')
from lib_x import *
from lib import stamp, check_item, check_voice, preview

MONO = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf', s)
DJ = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', s)
NAVY = (8, 12, 26); NAVY2 = (14, 26, 52); G1 = VERDE; G2 = VSCURO; Y = GIALLO; R = ROSSO; PAPERW = (252, 251, 246)
TAG = 'CI AVEVAMO RAGIONE'; NS = 9
FONTE = 'Comunicazione aziendale del 2 dicembre 2026, prot. 86229'

# ------------------------------------------------------------ effetti VHS
def vhs(im, shift=5, lines=True, seed=1, band=True):
    rgb = im.convert('RGB'); r, g, b = rgb.split()
    r = ImageChops.offset(r, shift, 0); b = ImageChops.offset(b, -shift, 0)
    out = Image.merge('RGB', (r, g, b)).convert('RGBA')
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if lines:
        for y in range(0, H, 4): d.line([(0, y), (W, y)], fill=(0, 0, 0, 38), width=1)
    if band:
        rnd = random.Random(seed); y0 = rnd.randint(300, 1600)
        for k in range(rnd.randint(2, 4)):
            yy = y0 + k * rnd.randint(8, 30); d.rectangle([0, yy, W, yy + rnd.randint(2, 7)], fill=(255, 255, 255, rnd.randint(25, 60)))
    out.alpha_composite(L); return out

from PIL import ImageChops

def noise(im, a=22, seed=1):
    rnd = random.Random(seed); n = Image.effect_noise((W // 3, H // 3), 60).resize((W, H)).convert('L')
    L = Image.merge('RGBA', (n, n, n, Image.new('L', (W, H), a))); im.alpha_composite(L); return im

def osd(im, left, right=None, col=BIANCO, y=228):
    d = ImageDraw.Draw(im); f = MONO(54)
    for dx, dy, c in ((4, 4, (0, 0, 0)), (0, 0, col)): d.text((60 + dx, y + dy), left, font=f, fill=c)
    if right:
        tw = f.getlength(right)
        for dx, dy, c in ((4, 4, (0, 0, 0)), (0, 0, col)): d.text((W - 60 - tw + dx, y + dy), right, font=f, fill=c)
    return im

def frame_chrome(im, frac):
    chrome(im, frac, TAG, tagbg=(255, 214, 0, 245), tagfg=NERO, lights=False)
    d = ImageDraw.Draw(im); d.rectangle([60, 300, W - 60, 306], fill=(255, 255, 255, 60)); d.rectangle([60, 300, 60 + (W - 120) * frac, 306], fill=Y)
    return im

def check_icon(d, cx, cy, r, col=G1):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col)
    d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)], fill=BIANCO, width=max(6, int(r * .22)))

def sticker2(im, xy, text, bg=Y, fg=NERO, size=46, angle=-6, maxw=520):
    f = BK(size); ls = wrap(text, f, maxw); lh = int(size * 1.2); w = int(max(f.getlength(l) for l in ls)) + 70; h = lh * len(ls) + 50
    s = Image.new('RGBA', (w + 40, h + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(s)
    d.rounded_rectangle([26, 30, w + 26, h + 30], 22, fill=(0, 0, 0, 110)); d.rounded_rectangle([14, 14, w + 14, h + 14], 22, fill=bg)
    for i, l in enumerate(ls): d.text((14 + (w - f.getlength(l)) / 2, 36 + i * lh), l, font=f, fill=fg)
    s = s.rotate(angle, expand=True, resample=Image.BICUBIC); im.alpha_composite(s, (int(xy[0] - s.width / 2), int(xy[1] - s.height / 2))); return im

# ------------------------------------------------------------ oggetti grafici
def payslip(title, sub, rows, hl=None, w=900):
    """rows: (simbolo, testo, valore, colore)"""
    rh = 118; h = 250 + rh * len(rows) + 60
    p = Image.new('RGBA', (w, h), PAPERW + (255,)); d = ImageDraw.Draw(p)
    d.rectangle([0, 0, w, 150], fill=G2); d.text((44, 26), title, font=BK(54), fill=BIANCO); d.text((46, 92), sub, font=SB(32), fill=(190, 230, 205))
    d.text((44, 182), 'VOCE', font=BK(28), fill=(120, 126, 130)); d.text((w - 44 - BK(28).getlength('IMPORTO'), 182), 'IMPORTO', font=BK(28), fill=(120, 126, 130))
    y = 232
    for k, (sym, lab, val, col) in enumerate(rows):
        if hl is not None and k == hl: d.rounded_rectangle([18, y - 8, w - 18, y + rh - 14], 18, fill=(255, 236, 140))
        if sym == 'ok': check_icon(d, 74, y + 46, 30, col)
        elif sym:
            d.ellipse([44, y + 16, 104, y + 76], fill=col); d.text((74 - DJ(36).getlength(sym) / 2, y + 22), sym, font=DJ(36), fill=BIANCO)
        f = fit(BO, lab, w - 400, 38, 26); d.text((128, y + 24), lab, font=f, fill=NERO)
        fv = BK(40); d.text((w - 44 - fv.getlength(val), y + 22), val, font=fv, fill=col if sym else NERO)
        d.line([(30, y + rh - 14), (w - 30, y + rh - 14)], fill=(220, 222, 214), width=2); y += rh
    for x in range(0, w, 28): d.polygon([(x, h), (x + 14, h - 16), (x + 28, h)], fill=(0, 0, 0, 0))
    return p

def drop(im, p, xy, ang=0):
    s = Image.new('RGBA', (p.width + 80, p.height + 80), (0, 0, 0, 0)); s.paste((0, 0, 0, 120), (40, 52, 40 + p.width, 52 + p.height)); s = s.filter(ImageFilter.GaussianBlur(18))
    s.alpha_composite(p, (40, 40)); s = s.rotate(ang, expand=True, resample=Image.BICUBIC)
    im.alpha_composite(s, (int(xy[0] - s.width / 2), int(xy[1] - s.height / 2))); return im

def document(w=860, h=1000):
    p = Image.new('RGBA', (w, h), PAPERW + (255,)); d = ImageDraw.Draw(p)
    d.text((50, 50), 'INTERPELLO', font=BK(64), fill=G2)
    d.text((52, 132), 'Regione del Veneto  ›  Agenzia delle Entrate', font=SB(34), fill=(70, 76, 80))
    d.line([(50, 196), (w - 50, 196)], fill=G1, width=5)
    d.text((50, 226), 'Oggetto: arretrati indennità', font=BO(36), fill=NERO); d.text((50, 272), 'Pronto Soccorso e SUEM 2023-2025', font=BO(36), fill=NERO)
    rnd = random.Random(4); y = 360
    for k in range(9):
        ww = rnd.randint(int(w * .55), w - 110); d.rounded_rectangle([50, y, 50 + ww, y + 18], 9, fill=(210, 212, 206)); y += 46
    d.rounded_rectangle([50, y + 20, w - 50, y + 150], 18, fill=(232, 244, 236))
    d.text((80, y + 44), 'Tassazione separata', font=BK(42), fill=G2); d.text((80, y + 98), 'art. 17, comma 1, lett. b) TUIR', font=SB(32), fill=G2)
    return p

# ------------------------------------------------------------ scene
def s1a(frac):
    im = vcrop('ps_notte', .62, 1.05); im = ImageEnhance.Brightness(im.convert('RGB')).enhance(.42).convert('RGBA')
    grad_over(im, 400, 1700, NAVY, 60, 230); im = vhs(im, 6, seed=1)
    y = big(im, 560, ['AVEVAMO', 'RAGIONE.'], BK, 190, BIANCO, hl=('RAGIONE.',), hlcol=Y, hlfg=NERO)
    txt(im, y + 40, 'Arretrati del Pronto Soccorso:\ntassazione separata.', SB, 56, BIANCO, 900)
    frame_chrome(im, frac); osd(im, '▶ PLAY', 'DIC 2026'); return im

def s1b(frac):
    im = solid(NAVY, NAVY2, 3); noise(im, 26, 3); im = vhs(im, 8, seed=2)
    big(im, 560, ['LO DICEVAMO', 'DA SEMPRE.'], BK, 120, BIANCO)
    stamp(im, (W // 2, 1180), 'CONFERMATO', R, -9, 120)
    txt(im, 1420, 'dall\'Agenzia delle Entrate', SB, 54, BIANCO, 900)
    frame_chrome(im, frac); osd(im, '▶ PLAY', 'DIC 2026'); return im

def s2a(frac):
    im = solid((20, 20, 30), (6, 8, 16), 5); noise(im, 60, 5); im = vhs(im, 12, seed=5)
    d = ImageDraw.Draw(im); f = MONO(250); t = '◀◀'; d.text(((W - f.getlength(t)) / 2, 560), t, font=f, fill=BIANCO)
    f2 = MONO(130); t2 = 'REW'; d.text(((W - f2.getlength(t2)) / 2, 860), t2, font=f2, fill=BIANCO)
    big(im, 1130, ['APRILE 2026'], BK, 110, Y)
    txt(im, 1300, 'Riavvolgiamo il nastro.', SB, 58, BIANCO)
    frame_chrome(im, frac); osd(im, '◀◀ REW', 'APR 2026'); return im

def s2b(frac):
    im = solid(NAVY2, NAVY, 6); im = vhs(im, 3, seed=6, band=False)
    p = payslip('CEDOLINO · APRILE 2026', 'competenze del mese', [
        ('', 'Stipendio tabellare', '€ ••••', NERO), ('', 'Indennità del mese', '€ •••', NERO),
        ('!', 'ARRETRATI PS/SUEM 2023-2025', '€ •••••', R), ('', 'Ritenute IRPEF', '− € ••••', NERO)], hl=2)
    drop(im, p, (W // 2, 960), -2)
    sticker2(im, (W // 2 + 200, 1500), 'TRE ANNI IN UNA BUSTA', Y, NERO, 50, 5)
    frame_chrome(im, frac); osd(im, '■ PAUSE', 'APR 2026'); return im

def s3a(frac):
    im = solid(NAVY, NAVY2, 7); noise(im, 18, 7); im = vhs(im, 4, seed=7, band=False); d = ImageDraw.Draw(im)
    big(im, 380, ['TRE ANNI', 'SCHIACCIATI', 'IN UN MESE.'], BK, 116, BIANCO, hl=('IN UN MESE.',), hlcol=R, hlfg=BIANCO)
    # tre blocchi compressi in una scatola "aprile"
    x0, y0 = 140, 1000; d.rounded_rectangle([x0 - 20, y0 - 20, W - x0 + 20, y0 + 340], 30, outline=Y, width=8)
    d.text((x0, y0 - 80), 'APRILE', font=BK(54), fill=Y)
    bw = (W - 2 * x0 - 40) / 3
    for k, yr in enumerate(('2023', '2024', '2025')):
        xx = x0 + k * (bw + 20); d.rounded_rectangle([xx, y0 + 30, xx + bw, y0 + 290], 22, fill=G1)
        f = BK(74); d.text((xx + (bw - f.getlength(yr)) / 2, y0 + 120), yr, font=f, fill=BIANCO)
        for j in range(4): d.line([(xx + 14 + j * 8, y0 + 40), (xx + 14 + j * 8, y0 + 280)], fill=(0, 0, 0, 60), width=3)
    sticker2(im, (W // 2, 1560), 'Neanche in Pronto Soccorso si fanno tre turni in uno.', Y, NERO, 42, -3, 760)
    frame_chrome(im, frac); osd(im, '▶ PLAY', 'APR 2026'); return im

def s3b(frac):
    im = solid(NAVY2, NAVY, 8); im = vhs(im, 3, seed=8, band=False); d = ImageDraw.Draw(im)
    big(im, 380, ['COME È', 'STATO TASSATO', 'E COME ANDAVA.'], BK, 96, BIANCO, hl=('E COME ANDAVA.',), hlcol=Y, hlfg=NERO)
    rows = [('TASSAZIONE ORDINARIA', 'come se fosse lo stipendio di aprile: l\'aliquota sale', R, 860, 'ERRATA'),
            ('TASSAZIONE SEPARATA', 'aliquota media dei due anni precedenti', G1, 560, 'GIUSTA')]
    y = 860
    for lab, sub, col, bl, badge in rows:
        panel(im, (70, y, W - 70, y + 330), (255, 255, 255, 240)); d = ImageDraw.Draw(im)
        d.text((110, y + 34), lab, font=BK(48), fill=col); d.text((110, y + 100), sub, font=fit(SB, sub, 860, 34, 26), fill=(60, 66, 70))
        d.rounded_rectangle([110, y + 180, 110 + bl, y + 260], 20, fill=col)
        fb = BK(38); d.text((130, y + 198), badge, font=fb, fill=BIANCO)
        y += 380
    txt(im, 1640, 'di regola, a parità di somme, si paga meno', SB, 40, (210, 220, 230), 900, sh=False)
    frame_chrome(im, frac); osd(im, '▶ PLAY', 'APR 2026'); return im

def s4a(frac):
    im = vcrop('e_uff', .5, 1.0); im = ImageEnhance.Color(im.convert('RGB')).enhance(.5).convert('RGBA'); grad_over(im, 300, 1800, NAVY, 140, 235)
    im = vhs(im, 4, seed=9)
    p = torn_paper(920, 560, PAPERW, 7, 'tblr'); d = ImageDraw.Draw(p); y = 110
    for ln in wrap('«Sono arretrati di anni passati: vanno a tassazione separata.»', PFB(70), 780): d.text((70, y), ln, font=PFB(70), fill=INKX); y += 88
    d.text((70, y + 26), '— CISL FP, dal primo giorno', font=BO(40), fill=G1)
    place(im, p, (W // 2, 860), -1.5)
    big(im, 1300, ['E NON ABBIAMO', 'MAI MOLLATO.'], BK, 100, BIANCO, hl=('MAI MOLLATO.',), hlcol=G1, hlfg=BIANCO)
    frame_chrome(im, frac); osd(im, '▶▶ FF', 'MAG–NOV'); return im

def s4b(frac):
    im = solid(NAVY, NAVY2, 10); im = vhs(im, 3, seed=10, band=False); d = ImageDraw.Draw(im)
    big(im, 380, ['IL NASTRO', 'DELLA VERTENZA'], BK, 104, BIANCO)
    steps = [('LA SEGNALAZIONE', 'gli arretrati arrivano tassati come stipendio'), ('IL CONFRONTO', 'ai tavoli, nelle assemblee, nei reparti'),
             ('LA RICHIESTA', 'applicare la tassazione separata'), ('LA CONFERMA', 'l\'Agenzia delle Entrate ci dà ragione')]
    y = 720; x = 170
    d.line([(x, y + 40), (x, y + 40 + 3 * 250)], fill=(255, 255, 255, 120), width=8)
    for k, (a, b) in enumerate(steps):
        last = k == 3; col = Y if last else G1
        d.ellipse([x - 40, y, x + 40, y + 80], fill=col, outline=BIANCO, width=6)
        if last: check_icon(d, x, y + 40, 34, (230, 170, 0))
        d.text((x + 80, y), a, font=BK(54), fill=Y if last else BIANCO); d.text((x + 82, y + 72), b, font=fit(SB, b, 760, 38, 26), fill=(210, 220, 230))
        y += 250
    frame_chrome(im, frac); osd(im, '▶▶ FF', 'MAG–NOV'); return im

def s5a(frac):
    im = solid((236, 238, 232), (214, 218, 210), 11); grain(im, 8)
    drop(im, document(), (W // 2, 1010), 2)
    stamp(im, (W // 2 + 110, 1110), 'CONFERMATO', R, -14, 118)
    frame_chrome(im, frac); osd(im, '▶ PLAY', 'NOV 2026', NERO)
    return im

def s5b(frac):
    im = solid(G1, G2, 12); grain(im, 10); vignette(im, 110); im = vhs(im, 3, seed=12, band=False)
    big(im, 420, ['VALE PER', 'TUTTE LE', 'AZIENDE', 'SANITARIE', 'DEL VENETO.'], BK, 130, BIANCO, hl=('DEL VENETO.',), hlcol=Y, hlfg=NERO)
    pillx(im, (0, 1330), 'art. 17, c. 1, lett. b) TUIR', (255, 255, 255), G2, BK(44), center=True)
    txt(im, 1490, 'La Regione ha già attivato la software house per il ricalcolo.', SB, 44, BIANCO, 860)
    frame_chrome(im, frac); osd(im, '▶ PLAY', 'NOV 2026'); return im

def s6a(frac):
    im = solid(NAVY2, NAVY, 13); im = vhs(im, 3, seed=13, band=False)
    big(im, 370, ['DICEMBRE:', 'SI SISTEMA.'], BK, 120, BIANCO, hl=('SI SISTEMA.',), hlcol=Y, hlfg=NERO)
    p = payslip('CEDOLINO · DICEMBRE 2026', 'conguaglio fiscale di fine anno', [
        ('↺', 'Restituzione tassazione ordinaria', '+', G1), ('%', 'Ritenuta a tassazione separata', '−', (230, 150, 0)),
        ('ok', 'IRPEF riallineata', 'OK', G1)], hl=2)
    drop(im, p, (W // 2, 1150), 1.5)
    txt(im, 1650, 'Quanto cambia dipende dalla posizione di ciascuno.', SB, 40, (210, 220, 230), 900, sh=False)
    frame_chrome(im, frac); osd(im, '▶ PLAY', 'DIC 2026'); return im

def s6b(frac):
    im = solid(NAVY, NAVY2, 14); noise(im, 14, 14); im = vhs(im, 3, seed=14, band=False)
    big(im, 520, ['IL RICALCOLO', 'È AUTOMATICO.'], BK, 116, BIANCO, hl=('È AUTOMATICO.',), hlcol=G1, hlfg=BIANCO)
    txt(im, 900, 'Avviene nel conguaglio fiscale della busta paga di dicembre, per tutte le posizioni interessate.', SB, 54, BIANCO, 880)
    sticker2(im, (W // 2, 1400), 'Il fisco riavvolge il nastro. Noi lo avevamo già fatto.', Y, NERO, 44, -4, 760)
    frame_chrome(im, frac); osd(im, '▶ PLAY', 'DIC 2026'); return im

def s7a(frac):
    im = vcrop('n_consegne', .5, 1.0); im = ImageEnhance.Brightness(im.convert('RGB')).enhance(.5).convert('RGBA'); grad_over(im, 300, 1900, NAVY, 160, 240)
    big(im, 370, ['TU COSA', 'DEVI FARE?'], BK, 120, BIANCO, hl=('DEVI FARE?',), hlcol=Y, hlfg=NERO)
    y = 760
    for k, t in enumerate(['Tieni la busta paga di APRILE 2026.', 'Controlla quella di DICEMBRE, alla voce conguaglio.', 'Qualcosa non torna? Portala in sede: la guardiamo insieme.']):
        y = check_item(im, y, t, k + 1, G1, 48)
    frame_chrome(im, frac); osd(im, '▶ PLAY', 'DIC 2026'); return im

def s8a(frac):
    im = solid(G1, G2, 15); grain(im, 10); vignette(im, 120); im = vhs(im, 4, seed=15)
    big(im, 470, ['QUANDO', 'UNA COSA', 'È GIUSTA,', 'NON SI', 'MOLLA.'], BK, 150, BIANCO, hl=('MOLLA.',), hlcol=Y, hlfg=NERO)
    txt(im, 1450, 'Oggi lo dice anche l\'Agenzia delle Entrate.', SB, 52, BIANCO, 900)
    frame_chrome(im, frac); osd(im, '● REC', 'CISL FP'); return im

def s9(frac):
    bg = vcrop('ps_notte', .3, 1.05); bg = ImageEnhance.Brightness(bg.convert('RGB').filter(ImageFilter.GaussianBlur(14))).enhance(.5).convert('RGBA')
    im = finale(bg, 1.0, TAG, ['UN SINDACATO', 'CHE NON MOLLA.'], 'Iscriviti a CISL FP Padova Rovigo.', hl=('CHE NON MOLLA.',), lights=False)
    return im

# ------------------------------------------------------------ testi
V = [
 "Ve lo avevamo detto. E adesso è nero su bianco: gli arretrati dell'indennità di Pronto Soccorso andavano tassati a parte. Riavvolgiamo il nastro.",
 "Aprile duemilaventisei. In busta paga arrivano gli arretrati dell'indennità di Pronto Soccorso e del SUEM: tre anni, dal duemilaventitré al duemilaventicinque, pagati tutti insieme.",
 "Il problema? Tre anni schiacciati in un solo mese, e tassati come se fossero lo stipendio di aprile. Con la tassazione ordinaria l'aliquota sale e, di regola, si pagano più tasse del dovuto.",
 "La CISL FP lo ha detto fin dal primo giorno: sono arretrati di anni passati, e vanno a tassazione separata. Lo abbiamo ripetuto ai tavoli, nelle assemblee, in ogni reparto. Senza mollare mai.",
 "E adesso arriva la conferma. La Regione Veneto ha presentato un interpello all'Agenzia delle Entrate, e la risposta è positiva: si applica la tassazione separata prevista dal testo unico delle imposte. Vale per tutte le aziende sanitarie del Veneto.",
 "Cosa succede adesso? Con il conguaglio fiscale di dicembre le posizioni interessate vengono ricalcolate: si restituisce la tassazione ordinaria e si trattiene quella separata. Il ricalcolo è automatico. Quanto cambia, dipende dalla situazione di ciascuno.",
 "Tu cosa devi fare? Tieni la busta paga di aprile. Controlla quella di dicembre, alla voce conguaglio. E se qualcosa non ti torna, portala da noi: la guardiamo insieme.",
 "Quando una cosa è giusta, non si molla. Oggi lo dice anche l'Agenzia delle Entrate.",
 "Sono Achille Pagliaro, CISL FP Padova Rovigo. Su questa vicenda non abbiamo mai cambiato idea, e oggi arriva la conferma. È una vittoria di chi lavora in Pronto Soccorso e nel SUEM, giorno e notte. Se vuoi un sindacato che non molla, iscriviti a CISL FP. Ci trovi qui.",
]
VT = [
 "[confident] Ve lo avevamo detto. [short pause] E adesso è NERO SU BIANCO: gli arretrati dell'indennità di Pronto Soccorso andavano tassati a parte. [short pause] [playful] Riavvolgiamo il nastro.",
 "[storytelling] Aprile duemilaventisei. In busta paga arrivano gli arretrati dell'indennità di Pronto Soccorso e del SUEM: [short pause] tre anni, dal duemilaventitré al duemilaventicinque, pagati tutti insieme.",
 "[ironic] Il problema? [short pause] Tre anni SCHIACCIATI in un solo mese, e tassati come se fossero lo stipendio di aprile. [serious] Con la tassazione ordinaria l'aliquota sale e, di regola, si pagano più tasse del dovuto.",
 "[determined] La CISL FP lo ha detto fin dal primo giorno: sono arretrati di anni passati, e vanno a tassazione SEPARATA. [short pause] Lo abbiamo ripetuto ai tavoli, nelle assemblee, in ogni reparto. Senza mollare mai.",
 "[excited] E adesso arriva la conferma. [short pause] La Regione Veneto ha presentato un interpello all'Agenzia delle Entrate, e la risposta è POSITIVA: si applica la tassazione separata prevista dal testo unico delle imposte. Vale per tutte le aziende sanitarie del Veneto.",
 "[calm] Cosa succede adesso? Con il conguaglio fiscale di dicembre le posizioni interessate vengono ricalcolate: [short pause] si restituisce la tassazione ordinaria e si trattiene quella separata. Il ricalcolo è automatico. Quanto cambia, dipende dalla situazione di ciascuno.",
 "[warm] Tu cosa devi fare? [short pause] Tieni la busta paga di aprile. Controlla quella di dicembre, alla voce conguaglio. E se qualcosa non ti torna, portala da noi: la guardiamo INSIEME.",
 "[proud] Quando una cosa è giusta, [short pause] non si molla. [short pause] Oggi lo dice anche l'Agenzia delle Entrate.",
 V[8],
]

def build():
    fr = lambda i: i / NS
    return [
     dict(t='Hook – AVEVAMO RAGIONE', tipo='CLIP GRAFICA + FOTO', chi='n', img='ps_notte', frames=[s1a(fr(1)), s1b(fr(1))],
          regia='Apri con `allegati/clip_animate/C1_avevamo_ragione.mp4` (testo cinetico che sbatte sullo schermo + glitch VHS). Poi frame S01B con il timbro CONFERMATO che cade (vedi C4). Primi 2 secondi senza logo animato: impatto immediato.'),
     dict(t='Rewind – Aprile 2026', tipo='CLIP GRAFICA', chi='n', frames=[s2a(fr(2)), s2b(fr(2))],
          regia='`clip_animate/C2_rewind.mp4`: effetto riavvolgimento VHS, il contatore scorre all\'indietro da DIC a APR 2026. Poi il cedolino di aprile (S02B) entra dal basso, la riga degli arretrati si evidenzia in giallo. SFX: fruscio nastro + "clunk" di pausa.'),
     dict(t='Tre anni schiacciati', tipo='CLIP GRAFICA', chi='n', frames=[s3a(fr(3)), s3b(fr(3))],
          regia='`clip_animate/C3_schiacciati.mp4`: tre blocchi 2023-2024-2025 cadono nella scatola APRILE e vengono compressi. Sticker ironico con pop. Poi S03B: le due barre crescono da sinistra (rossa ERRATA, verde GIUSTA).'),
     dict(t='La CISL FP lo diceva', tipo='GRAFICA + FOTO', chi='n', img='e_uff', frames=[s4a(fr(4)), s4b(fr(4))],
          regia='Fast-forward VHS (▶▶ FF) tra i mesi: il foglio con la citazione entra con fruscio di carta; poi la timeline della vertenza si disegna dall\'alto, l\'ultimo nodo (giallo) si accende con un "tic".'),
     dict(t='Interpello – CONFERMATO', tipo='CLIP GRAFICA', chi='n', frames=[s5a(fr(5)), s5b(fr(5))],
          regia='`clip_animate/C4_timbro_confermato.mp4`: il documento dell\'interpello, poi il timbro rosso CONFERMATO cade con scala 160%→100% e scossa dello schermo. SFX: "thump" del timbro. Poi S05B su verde, righe che entrano una alla volta.'),
     dict(t='Dicembre – conguaglio', tipo='CLIP GRAFICA', chi='n', frames=[s6a(fr(6)), s6b(fr(6))],
          regia='`clip_animate/C5_conguaglio.mp4`: il cedolino di dicembre si compila riga per riga (↺ restituzione, % separata, ✓ IRPEF riallineata). Poi S06B con lo sticker ironico.'),
     dict(t='Cosa devi fare', tipo='GRAFICA + FOTO', chi='n', img='n_consegne', frames=[s7a(fr(7))],
          regia='Le tre spunte entrano una alla volta, sincronizzate con la voce (pop + check che si disegna).'),
     dict(t='Il messaggio', tipo='GRAFICA', chi='n', frames=[s8a(fr(8))],
          regia='Frase chiave in grande, una riga alla volta; mezzo secondo di silenzio prima di "MOLLA.". OSD "● REC" che lampeggia.'),
     dict(t='Chiusura – Achille', tipo='AVATAR', chi='a', frames=[s9(1.0)],
          regia='Avatar in basso a destra, scheda contatti a sinistra. Tono fiero ma sobrio, nessun trionfalismo contro nessuno.'),
    ]

# ------------------------------------------------------------ clip animate (MP4 muti, 1080×1920, 30 fps)
FPS = 30
def ease(t): return 1 - (1 - t) ** 3
def back(t, s=1.7): t -= 1; return t * t * ((s + 1) * t + s) + 1

def encode(frames_fn, n, out, frac=None, crf=26):
    p = subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf {crf} -pix_fmt yuv420p -movflags +faststart "{out}"',
                         shell=True, stdin=subprocess.PIPE)
    for i in range(n):
        im = frames_fn(i).convert('RGBA')
        if frac is not None: frame_chrome(im, frac)
        p.stdin.write(im.convert('RGB').tobytes())
    p.stdin.close(); p.wait()

def scaled_paste(im, layer, s, cx, cy, a=1.0, ang=0):
    l = layer.resize((max(1, int(layer.width * s)), max(1, int(layer.height * s))), Image.BICUBIC)
    if ang: l = l.rotate(ang, expand=True, resample=Image.BICUBIC)
    if a < 1: l.putalpha(l.getchannel('A').point(lambda v: int(v * a)))
    im.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))

def text_layer(t, f, col, bg=None, fg=None):
    tw = int(f.getlength(t)); h = int(f.size * 1.3); L = Image.new('RGBA', (tw + 60, h + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if bg: d.rounded_rectangle([0, 0, tw + 60, h + 10], 22, fill=bg); d.text((30, f.size * .08), t, font=f, fill=fg)
    else: d.text((30, f.size * .08), t, font=f, fill=col)
    return L

def clip1(out):  # AVEVAMO RAGIONE – testo cinetico
    base = vcrop('ps_notte', .62, 1.05); base = ImageEnhance.Brightness(base.convert('RGB')).enhance(.42).convert('RGBA'); grad_over(base, 400, 1700, NAVY, 60, 230)
    L1 = text_layer('AVEVAMO', BK(190), BIANCO); L2 = text_layer('RAGIONE.', BK(190), None, Y, NERO)
    stp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); stamp(stp, (W // 2, 1300), 'TASSAZIONE SEPARATA', G1, -6, 70); stp = stp.crop((0, 1100, W, 1500))
    def f(i):
        t = i / FPS; z = 1 + .04 * t / 4; b = base.resize((int(W * z), int(H * z))).crop((0, 0, W, H)); im = b.copy()
        sh = 0
        if t > .25: a = min(1, (t - .25) / .18); s = 2.2 - 1.2 * ease(a); scaled_paste(im, L1, s, W / 2, 680, a); sh = 18 if t < .5 else 0
        if t > .8: a = min(1, (t - .8) / .18); s = 2.2 - 1.2 * ease(a); scaled_paste(im, L2, s, W / 2, 900, a); sh = 22 if t < 1.05 else sh
        if t > 1.7: a = min(1, (t - 1.7) / .2); scaled_paste(im, stp, 1.5 - .5 * ease(a), W / 2, 1300, a); sh = 14 if t < 1.9 else sh
        im = vhs(im, 6 + (14 if sh else 0), seed=i // 3)
        if sh: im = ImageChops.offset(im, random.randint(-sh, sh), random.randint(-sh, sh))
        osd(im, '▶ PLAY', 'DIC 2026')
        return im
    encode(f, int(FPS * 3.6), out, 1/9)

def clip2(out):  # REWIND
    months = ['DIC', 'NOV', 'OTT', 'SET', 'AGO', 'LUG', 'GIU', 'MAG', 'APR']
    stat = [noise(solid((20, 20, 30), (6, 8, 16), k), 70, k) for k in range(4)]
    def f(i):
        t = i / FPS; im = stat[i % 4].copy(); d = ImageDraw.Draw(im)
        k = min(len(months) - 1, int(t / 2.6 * len(months)))
        fm = MONO(250); tt = '◀◀'; off = 30 * math.sin(t * 25)
        d.text(((W - fm.getlength(tt)) / 2 + off, 560), tt, font=fm, fill=BIANCO)
        f2 = MONO(130); d.text(((W - f2.getlength('REW')) / 2, 860), 'REW', font=f2, fill=BIANCO)
        lab = f'{months[k]} 2026'; f3 = BK(140); d.text(((W - f3.getlength(lab)) / 2, 1120), lab, font=f3, fill=Y if k == len(months) - 1 else BIANCO)
        # bande di tracking che scorrono
        yy = int((t * 1400) % H); d.rectangle([0, yy, W, yy + 60], fill=(255, 255, 255, 50)); d.rectangle([0, (yy + 700) % H, W, (yy + 700) % H + 20], fill=(255, 255, 255, 70))
        im = vhs(im, 10 + int(6 * abs(math.sin(t * 9))), seed=i)
        osd(im, '◀◀ REW' if k < len(months) - 1 else '■ PAUSE', f'00:{59 - i % 60:02d}:{(i * 7) % 60:02d}')
        return im
    encode(f, int(FPS * 3.4), out, 2/9, 31)

def clip3(out):  # tre anni schiacciati
    base = solid(NAVY, NAVY2, 7); noise(base, 18, 7)
    big(base, 380, ['TRE ANNI', 'SCHIACCIATI', 'IN UN MESE.'], BK, 116, BIANCO, hl=('IN UN MESE.',), hlcol=R, hlfg=BIANCO)
    blocks = []
    for yr in ('2023', '2024', '2025'):
        L = Image.new('RGBA', (240, 260), (0, 0, 0, 0)); d = ImageDraw.Draw(L); d.rounded_rectangle([0, 0, 240, 260], 22, fill=G1)
        d.text(((240 - BK(74).getlength(yr)) / 2, 90), yr, font=BK(74), fill=BIANCO); blocks.append(L)
    def f(i):
        t = i / FPS; im = base.copy(); d = ImageDraw.Draw(im)
        # scatola che si restringe
        sq = ease(min(1, max(0, (t - 1.6) / .6))); bx0 = 140 + 120 * sq; bx1 = W - 140 - 120 * sq
        d.rounded_rectangle([bx0 - 20, 980, bx1 + 20, 1340], 30, outline=Y, width=8); d.text((bx0, 920), 'APRILE', font=BK(54), fill=Y)
        inner = bx1 - bx0 - 40; bw = inner / 3
        for k, L in enumerate(blocks):
            st = .25 + k * .35; a = min(1, max(0, (t - st) / .4)); yy = -300 + (1160 + 300) * ease(a)
            sx = (bw) / 240; cx = bx0 + 20 + bw * k + bw / 2
            if a > 0: scaled_paste(im, L.resize((max(1, int(240 * sx * (1 - .25 * sq))), 260)), 1, cx, yy)
        if t > 2.4:
            a = min(1, (t - 2.4) / .25); sticker2(im, (W // 2, 1560), 'Neanche in Pronto Soccorso si fanno tre turni in uno.', Y, NERO, int(42 * (0.6 + .4 * back(a))), -3, 760)
        im = vhs(im, 4 + (10 if 1.6 < t < 2.2 else 0), seed=i // 4, band=False)
        osd(im, '▶ PLAY', 'APR 2026'); return im
    encode(f, int(FPS * 4.0), out, 3/9)

def clip4(out):  # timbro CONFERMATO
    base = solid((236, 238, 232), (214, 218, 210), 11); grain(base, 8)
    doc = document()
    st = Image.new('RGBA', (W, H), (0, 0, 0, 0)); stamp(st, (W // 2, H // 2), 'CONFERMATO', R, -14, 118); st = st.crop(st.getbbox())
    def f(i):
        t = i / FPS; im = base.copy()
        a = ease(min(1, t / .6)); drop(im, doc, (W // 2, 1010 + (1 - a) * 600), 2 - 4 * (1 - a))
        sh = 0
        if t > 1.3:
            b = min(1, (t - 1.3) / .22); scaled_paste(im, st, 1.6 - .6 * ease(b), W // 2 + 110, 1110, min(1, b * 1.5)); sh = 20 if t < 1.62 else 0
        if sh: im = ImageChops.offset(im, random.randint(-sh, sh), random.randint(-sh, sh))
        osd(im, '▶ PLAY', 'NOV 2026', NERO); return im
    encode(f, int(FPS * 3.2), out, 5/9)

def clip5(out):  # conguaglio dicembre
    base = solid(NAVY2, NAVY, 13)
    big(base, 370, ['DICEMBRE:', 'SI SISTEMA.'], BK, 120, BIANCO, hl=('SI SISTEMA.',), hlcol=Y, hlfg=NERO)
    rows = [('↺', 'Restituzione tassazione ordinaria', '+', G1), ('%', 'Ritenuta a tassazione separata', '−', (230, 150, 0)), ('ok', 'IRPEF riallineata', 'OK', G1)]
    slips = [payslip('CEDOLINO · DICEMBRE 2026', 'conguaglio fiscale di fine anno', rows[:k] + [('', '', '', NERO)] * (3 - k), hl=(2 if k == 3 else None)) for k in range(4)]
    def f(i):
        t = i / FPS; im = base.copy()
        k = 0 if t < .9 else 1 if t < 1.6 else 2 if t < 2.3 else 3
        a = ease(min(1, t / .5)); drop(im, slips[k], (W // 2, 1150 + (1 - a) * 700), 1.5)
        im = vhs(im, 3, seed=i // 5, band=False); osd(im, '▶ PLAY', 'DIC 2026'); return im
    encode(f, int(FPS * 3.6), out, 6/9)

# ------------------------------------------------------------ pacchetto
REGIA = """- Concept: **"RIAVVOLGIAMO IL NASTRO"**. Estetica VHS anni '90 (scanline, leggero sdoppiamento RGB, scritte OSD tipo videoregistratore: ▶ PLAY, ◀◀ REW, ■ PAUSE, ▶▶ FF, ● REC) che incontra la grafica pulita CISL FP: blu notte, verde CISL, giallo evidenziatore.
- Racconto: oggi (dicembre, vittoria) → rewind ad aprile (arretrati tassati male) → fast-forward della vertenza → timbro CONFERMATO dell'Agenzia delle Entrate → cosa succede a dicembre → cosa fare → messaggio → Achille.
- Tono: fiero, chiaro, con un tocco di ironia (sticker gialli). Mai trionfalismo contro qualcuno, nessun attacco ad altre sigle o all'azienda: il merito è dei lavoratori del PS e del SUEM.
- Musica: synthwave/retro-pop energico ma pulito, 100–110 BPM, −20 dB sotto la voce. SFX VHS: fruscio, "clunk" del tasto, rewind, timbro. Momento di silenzio di mezzo secondo prima del timbro CONFERMATO e prima di "MOLLA."
- Barra di avanzamento gialla sotto il logo (già disegnata nei frame) e OSD in alto (già nei frame)."""

ANIM = """## Clip grafiche animate (pronte, mute)
In `allegati/clip_animate/` trovi cinque clip MP4 1080×1920, 30 fps, senza audio, generate dalle stesse grafiche dei frame:

| Clip | Scena | Durata | Cosa fa |
|---|---|---|---|
| `C1_avevamo_ragione.mp4` | 1 | 3,6 s | AVEVAMO / RAGIONE. sbattono sullo schermo (scala 220%→100%, scossa, glitch VHS), poi il timbro TASSAZIONE SEPARATA |
| `C2_rewind.mp4` | 2 | 3,4 s | Riavvolgimento VHS: il mese scorre all'indietro da DIC ad APR 2026, poi ■ PAUSE |
| `C3_schiacciati.mp4` | 3 | 4,0 s | I blocchi 2023-2024-2025 cadono nella scatola APRILE che si stringe; sticker ironico con pop |
| `C4_timbro_confermato.mp4` | 5 | 3,2 s | Il documento dell'interpello entra dal basso, il timbro CONFERMATO cade con scossa |
| `C5_conguaglio.mp4` | 6 | 3,6 s | Il cedolino di dicembre si compila riga per riga fino a "IRPEF riallineata" |

Usale all'inizio della rispettiva scena, poi passa ai frame statici (con push-in lento). Se la voce della scena è più lunga, congela l'ultimo fotogramma della clip con un leggero zoom.
Puoi rigenerarle o allungarle: lo script Python che le crea è in `allegati/sorgente/x_ps_tax.py` (funzioni clip1…clip5, PIL + ffmpeg).

## Effetti da aggiungere in montaggio
- Tra le scene: transizione "tracking VHS" (banda di disturbo orizzontale 4–6 fotogrammi) oppure cut secco sul "clunk".
- Scena 3B: le barre ERRATA/GIUSTA crescono da sinistra in 0,6 s.
- Scena 4B: la linea della timeline si disegna dall'alto, i nodi si accendono uno alla volta.
- Scena 7: le spunte entrano una alla volta, a tempo con la voce.
- Scena 8: "● REC" lampeggia (0,5 s acceso / 0,5 s spento).
- Sottotitoli: fascia bassa, bianco con bordo nero, mai sopra cedolini o timbri (spostali sopra se serve).

## Correttezza dei contenuti
- Fonte: comunicazione aziendale del 2 dicembre 2026, prot. 86229. Non mostrare il logo dell'azienda.
- Non promettere rimborsi o importi: il video dice "quanto cambia dipende dalla situazione di ciascuno" e "di regola".
- Nei cedolini gli importi sono volutamente oscurati (€ ••••): non sostituirli con cifre.
"""

def instructions(tot):
    return f"""# ISTRUZIONI PER CLAUDE CODE – "Riavvolgiamo il nastro" · Arretrati PS/SUEM: tassazione separata

**PRIMA DI TUTTO:** chiedi ad Achille su quale dei suoi due account HeyGen lavorare. Non generare né modificare nulla prima della risposta.

## Obiettivo
Rivendicare con orgoglio il risultato della CISL FP Padova Rovigo: l'Agenzia delle Entrate, rispondendo all'interpello della Regione Veneto, conferma che gli arretrati 2023-2025 dell'indennità di Pronto Soccorso/SUEM pagati ad aprile 2026 vanno a **tassazione separata** (art. 17, c. 1, lett. b TUIR). Il ricalcolo avviene con il conguaglio di dicembre 2026. Invitare a iscriversi. Nessun attacco ad altre sigle.

## Formato
Reel 9:16 · 1080×1920 · 30 fps · durata stimata ~{round(tot/2.4)} s ({tot} parole) · 9 scene.

## Voci
- Scene 1-8: {VOCE_N}. Usa i testi di `voce_testi/*_narratore.txt` così come sono (tag tra parentesi quadre, MAIUSCOLE di enfasi). Due take per scena, tieni la migliore.
- Scena 9: {VOCE_A}.
- Sottotitoli: testi puliti in `sottotitoli_senza_tag/`.

## Materiali
- `grafiche/` – frame 1080×1920 già con il logo ufficiale CISL FP Padova Rovigo in alto a sinistra: non aggiungerlo di nuovo
- `allegati/clip_animate/` – le cinque clip grafiche animate
- `img/` – foto da animare con image-to-video (5 s, audio off, push-in lento) per le scene 1, 4 e 7
- `allegati/` – logo e script sorgente delle clip
- `SCRIPT.md`, `blocchi.json`, `TESTO_POST.md`

## Regia generale
{REGIA}

{ANIM}
## Regole fisse
1. Cambio visivo ogni 2–3 s (clip → frame A → frame B, push-in, parallasse).
2. Avatar SOLO nell'ultima scena, in basso a destra; la scheda contatti resta leggibile a sinistra.
3. Nessun numero in cifre nella narrazione (verificato); max 90 parole per scena.
4. Zip sotto i 30 MB (verificato).

## Checklist
- [ ] Account HeyGen confermato da Achille
- [ ] Clip animate inserite nelle scene 1, 2, 3, 5, 6
- [ ] Nessun importo inventato, nessun logo aziendale
- [ ] Contatti: Achille 391 127 1018 · Giovanna Vullo 389 928 5301 · fp.padova.rovigo@cisl.it
"""

POST = """⏪ RIAVVOLGIAMO IL NASTRO: AVEVAMO RAGIONE.

Ad aprile gli arretrati 2023-2025 dell'indennità di Pronto Soccorso e SUEM sono arrivati in busta tutti insieme, tassati come se fossero lo stipendio del mese.
La CISL FP lo ha detto dal primo giorno: sono arretrati di anni passati, vanno a TASSAZIONE SEPARATA.

✅ Oggi l'Agenzia delle Entrate, rispondendo all'interpello della Regione Veneto, lo conferma: si applica la tassazione separata (art. 17, c. 1, lett. b TUIR), per tutte le aziende sanitarie del Veneto.
📅 Con il conguaglio fiscale della busta paga di DICEMBRE le posizioni vengono ricalcolate in automatico.

👉 Tieni il cedolino di aprile, controlla quello di dicembre e, se qualcosa non torna, portalo in sede: lo guardiamo insieme.

Quando una cosa è giusta, non si molla. 💚
Iscriviti a CISL FP Padova Rovigo.
📞 Achille Pagliaro 391 127 1018
📞 Giovanna Vullo 389 928 5301
✉️ fp.padova.rovigo@cisl.it

#CISLFP #ProntoSoccorso #SUEM #TassazioneSeparata #AvevamoRagione #PadovaRovigo #Sanità"""

if __name__ == '__main__':
    NAME = 'PDRO_PS_Tassazione_Separata_Avevamo_Ragione'
    B = '/home/claude/st/out/' + NAME
    S = build()
    cdir = '/home/claude/st/out/_clips_ps/'; os.makedirs(cdir, exist_ok=True)
    if '--noclip' not in sys.argv:
        clip1(cdir + 'C1_avevamo_ragione.mp4'); clip2(cdir + 'C2_rewind.mp4'); clip3(cdir + 'C3_schiacciati.mp4')
        clip4(cdir + 'C4_timbro_confermato.mp4'); clip5(cdir + 'C5_conguaglio.mp4')
    al = [(cdir + c, 'clip_animate/' + c) for c in sorted(os.listdir(cdir))]
    al += [('/home/claude/st/x_ps_tax.py', 'sorgente/x_ps_tax.py')]
    frames = pack(NAME, 'RIAVVOLGIAMO IL NASTRO – Arretrati PS/SUEM: avevamo ragione', 'Vertenza tassazione arretrati Pronto Soccorso', S, V, VT, POST,
                  FONTE + ' (risposta positiva dell\'Agenzia delle Entrate all\'interpello della Regione Veneto).', REGIA, allegati=al, do_zip=False)
    tot = sum(len(v.split()) for v in V)
    sc = open(B + '/SCRIPT.md').read().replace('> Storia di fantasia: personaggi e situazioni sono inventati. Indicarlo nella descrizione del post.\n\n', '')
    open(B + '/SCRIPT.md', 'w').write(sc + '\n---\n' + ANIM)
    open(B + '/00_ISTRUZIONI_CLAUDE_CODE.md', 'w').write(instructions(tot))
    preview(frames, OUT + 'Anteprima_PS_Tassazione_Separata.png', 'RIAVVOLGIAMO IL NASTRO · Avevamo ragione')
    zp = OUT + NAME + '.zip'
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(B):
            for fl in files: p = os.path.join(root, fl); z.write(p, os.path.join(NAME, os.path.relpath(p, B)))
    mb = os.path.getsize(zp) / 1e6; assert mb <= 30, mb
    print(NAME, tot, 'parole', round(mb, 1), 'MB')
