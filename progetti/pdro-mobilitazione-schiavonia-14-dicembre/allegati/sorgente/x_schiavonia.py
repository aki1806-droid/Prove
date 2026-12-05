# "IL TURNO CHE NON FINISCE" – mobilitazione ULSS 6 Euganea, 14 dicembre 2026, Ospedale di Schiavonia
import sys, subprocess; sys.path.insert(0, '/home/claude/st')
from lib_x import *
from lib import stamp, check_item, preview
import x_ps_tax as X
from x_ps_tax import MONO, DJ, sticker2, drop, check_icon, scaled_paste, ease, back, text_layer
from PIL import ImageChops

INK = (16, 18, 22); INK2 = (34, 36, 42); R = ROSSO; Y = GIALLO; G1 = VERDE; G2 = VSCURO; PAPER = (246, 243, 234)
TAG = '14 DICEMBRE · SCHIAVONIA'; NS = 10; FPS = 30

def chrome2(im, frac):
    chrome(im, frac, TAG, tagbg=R + (245,), tagfg=BIANCO, lights=False)
    d = ImageDraw.Draw(im); d.rectangle([60, 300, W - 60, 306], fill=(255, 255, 255, 60)); d.rectangle([60, 300, 60 + (W - 120) * frac, 306], fill=R)
    return im

def poster_bg(c1=INK, c2=INK2, seed=1, stripes=True):
    im = solid(c1, c2, seed); grain(im, 10)
    if stripes:  # nastro di cantiere/allarme in basso, come i cartelli di presidio
        L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
        for x in range(-200, W + 200, 90): d.polygon([(x, H - 70), (x + 45, H - 70), (x + 105, H), (x + 60, H)], fill=Y + (255,))
        d.rectangle([0, H - 70, W, H - 66], fill=NERO + (255,)); im.alpha_composite(L)
        ImageDraw.Draw(im).polygon([(0, H), (0, H)], fill=NERO)
    return im

def photo_bg(name, fx=.5, br=.45, top=300, bot=1800):
    im = vcrop(name, fx, 1.05); im = ImageEnhance.Brightness(im.convert('RGB')).enhance(br).convert('RGBA'); grad_over(im, top, bot, INK, 40, 235); return im

# ------------------------------------------------------------ oggetti grafici
def cartellino(rows, w=880):
    """rows: (giorno, entrata, uscita, nota, colore_nota)"""
    rh = 112; h = 230 + rh * len(rows) + 40
    p = Image.new('RGBA', (w, h), PAPER + (255,)); d = ImageDraw.Draw(p)
    d.rectangle([0, 0, w, 140], fill=INK); d.text((40, 26), 'CARTELLINO PRESENZE', font=BK(46), fill=BIANCO); d.text((42, 86), 'turni del mese · reparto', font=SB(30), fill=(190, 190, 190))
    for x, t in ((40, 'GIORNO'), (260, 'ENTRATA'), (480, 'USCITA'), (680, 'NOTE')): d.text((x, 166), t, font=BK(24), fill=(120, 120, 120))
    y = 210
    for g, e, u, n, c in rows:
        d.line([(30, y), (w - 30, y)], fill=(215, 210, 196), width=2)
        d.text((40, y + 30), g, font=BK(40), fill=INK); d.text((260, y + 28), e, font=MONO(44), fill=INK); d.text((480, y + 28), u, font=MONO(44), fill=INK)
        if n:
            fn = BK(30); tw = fn.getlength(n); d.rounded_rectangle([670, y + 28, 690 + tw, y + 80], 12, fill=c); d.text((680, y + 36), n, font=fn, fill=BIANCO)
        y += rh
    return p

def phone(msgs, w=700, h=1060):
    p = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.rounded_rectangle([0, 0, w, h], 80, fill=(12, 12, 14)); d.rounded_rectangle([22, 22, w - 22, h - 22], 62, fill=(236, 238, 242))
    d.rounded_rectangle([w / 2 - 80, 38, w / 2 + 80, 76], 19, fill=(12, 12, 14))
    d.text((70, 110), 'Domenica · RIPOSO', font=BK(34), fill=(90, 96, 104)); d.text((70, 156), '07:42', font=BK(110), fill=INK)
    y = 330
    for who, t in msgs:
        f = SB(34); ls = wrap(t, f, w - 210); bh = 80 + 44 * len(ls)
        d.rounded_rectangle([50, y, w - 50, y + bh], 30, fill=(255, 255, 255)); d.ellipse([74, y + 24, 122, y + 72], fill=R)
        d.text((140, y + 22), who, font=BK(28), fill=(110, 110, 110))
        for i, l in enumerate(ls): d.text((140, y + 62 + i * 44), l, font=f, fill=INK)
        y += bh + 24
    return p

def person(d, x, y, s, col):
    d.ellipse([x - s * .32, y, x + s * .32, y + s * .64], fill=col)
    d.rounded_rectangle([x - s * .5, y + s * .72, x + s * .5, y + s * 1.5], int(s * .3), fill=col)

def calendar_page(w=520, h=600):
    p = Image.new('RGBA', (w, h), (255, 255, 255, 255)); d = ImageDraw.Draw(p)
    d.rectangle([0, 0, w, 150], fill=R); t = 'DICEMBRE'; d.text(((w - BK(64).getlength(t)) / 2, 38), t, font=BK(64), fill=BIANCO)
    for x in (120, w - 120): d.ellipse([x - 18, -18, x + 18, 18], fill=(40, 40, 40))
    f = BK(300); t = '14'; d.text(((w - f.getlength(t)) / 2, 150), t, font=f, fill=INK)
    t = 'LUNEDÌ'; d.text(((w - BK(56).getlength(t)) / 2, 500), t, font=BK(56), fill=R)
    return p

def pin(size=200, col=R):
    p = Image.new('RGBA', (size, int(size * 1.35)), (0, 0, 0, 0)); d = ImageDraw.Draw(p)
    d.ellipse([0, 0, size, size], fill=col); d.polygon([(size * .18, size * .72), (size * .82, size * .72), (size / 2, size * 1.33)], fill=col)
    d.ellipse([size * .3, size * .3, size * .7, size * .7], fill=BIANCO); return p

# ------------------------------------------------------------ scene
def s1a(fr):
    im = photo_bg('corsia_notte', .6, .5); y = big(im, 520, ['IL TURNO', 'CHE NON', 'FINISCE.'], BK, 170, BIANCO, hl=('FINISCE.',), hlcol=R, hlfg=BIANCO)
    txt(im, y + 30, 'ULSS 6 Euganea: la disponibilità è diventata la regola.', SB, 50, BIANCO, 900); chrome2(im, fr); return im

def s1b(fr):
    im = poster_bg(seed=2)
    drop(im, cartellino([('LUN', '07:00', '19:12', 'STRAORD.', (230, 140, 0)), ('MAR', '07:00', '19:30', 'STRAORD.', (230, 140, 0)),
                         ('MER', '—', '—', 'RIPOSO', G1), ('GIO', '—', '—', 'FERIE', G1), ('VEN', '13:00', '21:00', '', None)]), (W // 2, 960), -2)
    stamp(im, (W // 2 + 120, 1065), 'RICHIAMATO', R, -12, 96)
    txt(im, 1560, 'Riposi e ferie? Sul turno ci sono. In reparto, molto meno.', SB, 44, BIANCO, 880); chrome2(im, fr); return im

def s2a(fr):
    im = poster_bg((40, 10, 14), INK, 3)
    drop(im, phone([('Coordinamento', 'Ciao! Domani riesci a rientrare? Manca personale 🙏'.replace(' 🙏', '')),
                    ('Coordinamento', 'Ti sposto in un altro reparto, solo per qualche giorno.'),
                    ('Azienda', 'Le ferie di agosto sono rinviate.')]), (W // 2, 1030), 0)
    sticker2(im, (W // 2 + 170, 470), 'IL RIPOSO? UNA CASELLA SUL TURNO.', Y, NERO, 44, 5, 560); chrome2(im, fr); return im

def s2b(fr):
    im = poster_bg(seed=4)
    big(im, 380, ['TAPPARE', 'I BUCHI', 'NON È', 'ORGANIZZARE.'], BK, 120, BIANCO, hl=('ORGANIZZARE.',), hlcol=Y, hlfg=NERO)
    y = 1080
    for t in ['ferie rinviate', 'richiami durante i riposi', 'spostamenti tra reparti', 'prestazioni aggiuntive e reperibilità']:
        pillx(im, (0, y), t.upper(), (255, 255, 255), INK, BK(40), center=True); y += 110
    chrome2(im, fr); return im

def s3a(fr, lost=300):
    im = poster_bg(seed=5); d = ImageDraw.Draw(im)
    f = BK(260); t = '300'; d.text(((W - f.getlength(t)) / 2, 330), t, font=f, fill=R)
    txt(im, 620, 'POSTI DI LAVORO PERSI\nNEGLI ULTIMI 4 ANNI', BK, 62, BIANCO, 960)
    cols, rows = 20, 15; s = 40; x0 = (W - cols * s) / 2 + s / 2; y0 = 890
    for k in range(cols * rows):
        cx = x0 + (k % cols) * s; cy = y0 + (k // cols) * s
        if k < lost: d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], outline=(150, 60, 66), width=4)
        else: d.ellipse([cx - 13, cy - 13, cx + 13, cy + 13], fill=G1)
    txt(im, 1530, 'Ogni cerchio vuoto è un collega che non c\'è più.', SB, 44, (220, 220, 220), 900, sh=False); chrome2(im, fr); return im

def s4a(fr):
    im = poster_bg(seed=6); d = ImageDraw.Draw(im)
    big(im, 360, ['MANCANO', 'ALMENO'], BK, 110, BIANCO)
    for k, (n, lab, cols, col) in enumerate(((150, 'INFERMIERI', 15, R), (100, 'OPERATORI SOCIO SANITARI', 10, (230, 140, 0)))):
        y0 = 660 + k * 560; panel(im, (60, y0, W - 60, y0 + 520), (255, 255, 255, 18)); d = ImageDraw.Draw(im)
        d.text((100, y0 + 30), str(n), font=BK(130), fill=col); d.text((100 + BK(130).getlength(str(n)) + 30, y0 + 90), lab, font=fit(BK, lab, 560, 50, 30), fill=BIANCO)
        s = 56 if cols == 10 else 54; rows = n // cols; xs = (W - cols * s) / 2 + s / 2
        for i in range(n):
            person(d, xs + (i % cols) * s, y0 + 200 + (i // cols) * 30, 17, col + (255,))
    txt(im, 1800, '…oltre a medici, tecnici e amministrativi.', SB, 40, (220, 220, 220), 900, sh=False); chrome2(im, fr); return im

def s5a(fr):
    im = poster_bg(seed=7)
    big(im, 360, ['NON È UN', 'REPARTO.', 'È TUTTA', "L'AZIENDA."], BK, 120, BIANCO, hl=("L'AZIENDA.",), hlcol=R, hlfg=BIANCO)
    aree = ['Terapie intensive', 'Sale operatorie', 'Pronto soccorso', 'Aree mediche', 'Aree chirurgiche', 'Trasporto interno', 'Farmacie',
            'Distretti', 'Salute mentale', 'Riabilitazione', 'Poliambulatori', 'Servizi tecnici', 'Amministrazione']
    x, y = 70, 1000; f = BK(36)
    for a in aree:
        tw = f.getlength(a.upper()) + 50
        if x + tw > W - 70: x = 70; y += 92
        d = ImageDraw.Draw(im); d.rounded_rectangle([x, y, x + tw, y + 72], 36, outline=BIANCO, width=4); d.text((x + 25, y + 15), a.upper(), font=f, fill=BIANCO); x += tw + 18
    chrome2(im, fr); return im

def s6a(fr):
    im = photo_bg('corsia_notte', .62, .55, 900, 1900)
    big(im, 380, ['IERI CI', 'CHIAMAVANO', 'EROI.'], BK, 130, BIANCO)
    sticker2(im, (W // 2, 1080), 'Oggi ci chiamano… per rientrare dal riposo.', Y, NERO, 50, -3, 820)
    chrome2(im, fr); return im

def s6b(fr):
    im = poster_bg(G2, (4, 40, 20), 8, stripes=False)
    txt(im, 420, 'Se i cittadini ricevono ancora cure di qualità, è grazie a chi lavora.', SB, 60, BIANCO, 900)
    big(im, 900, ['MA LA', 'DISPONIBILITÀ', 'NON PUÒ ESSERE', 'LA SOLUZIONE.'], BK, 100, BIANCO, hl=('LA SOLUZIONE.',), hlcol=Y, hlfg=NERO)
    chrome2(im, fr); return im

DEM = ['Un piano straordinario e immediato di assunzioni', 'Organici adeguati ai carichi di lavoro reali', 'Basta prestazioni aggiuntive per coprire le carenze',
       'Rispetto di ferie, riposi e diritti contrattuali', 'Salute, sicurezza e dignità di chi lavora', 'Vera conciliazione tra vita e lavoro',
       'Una programmazione con impegni e tempi certi']

def s7(fr, part):
    im = poster_bg(seed=9 + part); y = big(im, 360, ['CHIEDIAMO:'], BK, 130, BIANCO, hl=('CHIEDIAMO:',), hlcol=R, hlfg=BIANCO) + 40
    items = DEM[:4] if part == 0 else DEM[4:]
    for k, t in enumerate(items): y = check_item(im, y, t, k + 1, G1, 44) + 26
    chrome2(im, fr); return im

def s8a(fr):
    im = photo_bg('presidio', .5, .5, 700, 1900)
    big(im, 420, ['RIGUARDA', 'TUTTI.'], BK, 160, BIANCO, hl=('TUTTI.',), hlcol=G1, hlfg=BIANCO)
    txt(im, 900, 'Difendere chi cura significa difendere la sicurezza delle cure e il diritto alla salute di tutta la comunità.', SB, 54, BIANCO, 900)
    chrome2(im, fr); return im

def s9a(fr):
    im = poster_bg(seed=11); d = ImageDraw.Draw(im)
    big(im, 360, ['APPUNTAMENTO'], BK, 110, Y)
    drop(im, calendar_page(), (330, 860), -4)
    pin_ = pin(170); im.alpha_composite(pin_, (700, 600))
    d = ImageDraw.Draw(im); d.text((610, 860), 'OSPEDALE DI', font=BK(44), fill=BIANCO); d.text((610, 914), 'SCHIAVONIA', font=BK(64), fill=BIANCO)
    d.text((610, 1000), 'davanti all\'ingresso', font=SB(36), fill=(210, 210, 210))
    panel(im, (70, 1260, W - 70, 1460), (255, 255, 255, 245)); d = ImageDraw.Draw(im)
    t = '12:30 – 14:30'; f = BK(110); d.text(((W - f.getlength(t)) / 2, 1290), t, font=f, fill=R)
    txt(im, 1530, 'Medici, infermieri, ostetriche, OSS, tecnici, riabilitazione, prevenzione, amministrativi.', SB, 42, BIANCO, 900, sh=False)
    chrome2(im, fr); return im

def s10(fr):
    bg = vcrop('presidio', .5, 1.05); bg = ImageEnhance.Brightness(bg.convert('RGB').filter(ImageFilter.GaussianBlur(10))).enhance(.5).convert('RGBA')
    return finale(bg, 1.0, TAG, ['BASTA PROMESSE.', 'PARTECIPIAMO', 'TUTTI.'], 'Lunedì 14 dicembre · Ospedale di Schiavonia · 12:30–14:30',
                  cap='DIFENDIAMO LA SANITÀ PUBBLICA', capcol=R, hl=('TUTTI.',), lights=False)

# ------------------------------------------------------------ testi
V = [
 "Timbri l'entrata. Timbri l'uscita. Poi il telefono suona di nuovo: «Domani riesci a rientrare?». Per chi lavora all'ULSS sei Euganea non è più un'eccezione. È diventata la regola.",
 "Ferie rinviate. Richiami in servizio durante i riposi. Spostamenti da un reparto all'altro. Prestazioni aggiuntive e reperibilità usate per tappare i buchi. Ormai il riposo è solo una casella sul turno.",
 "I numeri parlano chiaro. Negli ultimi quattro anni sono andati persi trecento posti di lavoro.",
 "Oggi mancano almeno centocinquanta infermieri e cento operatori socio sanitari. E poi medici, tecnici, amministrativi e tante altre figure indispensabili.",
 "E non è un reparto in difficoltà. Terapie intensive, sale operatorie, pronto soccorso, aree mediche e chirurgiche, farmacie, distretti, salute mentale, riabilitazione, servizi tecnici e amministrativi. È tutta l'azienda.",
 "Durante l'emergenza ci chiamavano eroi. Oggi ci chiamano… per rientrare dal riposo. Se i cittadini ricevono ancora cure di qualità, è grazie a chi lavora. Ma la disponibilità del personale non può essere la soluzione.",
 "Per questo chiediamo un piano straordinario di assunzioni, organici adeguati ai carichi reali, basta prestazioni aggiuntive per coprire le carenze, il rispetto di ferie, riposi e diritti contrattuali, la tutela della salute e della sicurezza, la conciliazione tra vita e lavoro, e impegni con tempi certi.",
 "Questa mobilitazione riguarda tutti: lavoratori e cittadini. Perché difendere chi cura significa difendere la sicurezza delle cure e il diritto alla salute di tutta la comunità.",
 "Appuntamento lunedì quattordici dicembre, davanti all'ospedale di Schiavonia, dalle dodici e trenta alle quattordici e trenta. Medici, infermieri, ostetriche, operatori socio sanitari, tecnici, amministrativi: ci siamo tutti.",
 "Basta promesse. Servono risposte. Difendiamo il lavoro, difendiamo la sanità pubblica. Quattordici dicembre, ospedale di Schiavonia. Partecipiamo tutti.",
]
VT = [
 "[tired] Timbri l'entrata. [short pause] Timbri l'uscita. [short pause] Poi il telefono suona di nuovo: [ironic] «Domani riesci a rientrare?». [serious] Per chi lavora all'ULSS sei Euganea non è più un'eccezione. È diventata la REGOLA.",
 "[serious] Ferie rinviate. Richiami in servizio durante i riposi. Spostamenti da un reparto all'altro. Prestazioni aggiuntive e reperibilità usate per tappare i buchi. [ironic] Ormai il riposo è solo una casella sul turno.",
 "[serious] I numeri parlano chiaro. [short pause] Negli ultimi quattro anni sono andati persi TRECENTO posti di lavoro.",
 "[serious] Oggi mancano almeno CENTOCINQUANTA infermieri e CENTO operatori socio sanitari. [short pause] E poi medici, tecnici, amministrativi e tante altre figure indispensabili.",
 "[determined] E non è un reparto in difficoltà. Terapie intensive, sale operatorie, pronto soccorso, aree mediche e chirurgiche, farmacie, distretti, salute mentale, riabilitazione, servizi tecnici e amministrativi. [short pause] È TUTTA l'azienda.",
 "[ironic] Durante l'emergenza ci chiamavano eroi. [short pause] Oggi ci chiamano… per rientrare dal riposo. [warm] Se i cittadini ricevono ancora cure di qualità, è grazie a chi lavora. [firm] Ma la disponibilità del personale non può essere la soluzione.",
 "[determined] Per questo chiediamo un piano straordinario di assunzioni, organici adeguati ai carichi reali, basta prestazioni aggiuntive per coprire le carenze, il rispetto di ferie, riposi e diritti contrattuali, la tutela della salute e della sicurezza, la conciliazione tra vita e lavoro, e impegni con tempi certi.",
 "[warm] Questa mobilitazione riguarda TUTTI: lavoratori e cittadini. Perché difendere chi cura significa difendere la sicurezza delle cure e il diritto alla salute di tutta la comunità.",
 "[energetic] Appuntamento lunedì quattordici dicembre, davanti all'ospedale di Schiavonia, dalle dodici e trenta alle quattordici e trenta. [short pause] Medici, infermieri, ostetriche, operatori socio sanitari, tecnici, amministrativi: ci siamo TUTTI.",
 "[determined] Basta promesse. [short pause] Servono risposte. Difendiamo il lavoro, difendiamo la sanità pubblica. [short pause] Quattordici dicembre, ospedale di Schiavonia. [proud] Partecipiamo tutti.",
]

def build():
    fr = lambda i: i / NS
    return [
     dict(t='Hook – Il turno che non finisce', tipo='CLIP + FOTO', chi='n', img='corsia_notte', frames=[s1a(fr(1)), s1b(fr(1))],
          regia='Apri con `clip_animate/C1_cartellino.mp4`: il badge timbra (suono "bip"), gli orari del cartellino scorrono, il timbro rosso RICHIAMATO cade sul giorno di riposo. Poi la foto della corsia di notte animata (push-in lento) con il titolo.'),
     dict(t='Il telefono che suona', tipo='CLIP GRAFICA', chi='n', frames=[s2a(fr(2)), s2b(fr(2))],
          regia='`clip_animate/C2_telefono.mp4`: le notifiche arrivano una alla volta sullo smartphone (suono di notifica, vibrazione). Poi S02B: le quattro etichette entrano una per riga, a tempo con la voce.'),
     dict(t='300 posti persi', tipo='CLIP GRAFICA', chi='n', frames=[s3a(fr(3))],
          regia='`clip_animate/C3_trecento.mp4`: la griglia di 300 pallini verdi si spegne pallino dopo pallino fino a restare vuota, mentre il contatore sale a 300. Silenzio di mezzo secondo dopo "trecento".'),
     dict(t='Mancano infermieri e OSS', tipo='GRAFICA', chi='n', frames=[s4a(fr(4))],
          regia='Le figure stilizzate compaiono a ondate (prima i 150 infermieri, poi i 100 OSS), con un leggero "pop" sonoro. Nel parlato si dice sempre "operatori socio sanitari".'),
     dict(t='Tutta l\'azienda', tipo='CLIP GRAFICA', chi='n', frames=[s5a(fr(5))],
          regia='`clip_animate/C4_servizi.mp4`: le etichette dei servizi entrano una alla volta a ritmo con la voce, fino a riempire lo schermo.'),
     dict(t='Eroi… da richiamare', tipo='FOTO + GRAFICA', chi='n', img='corsia_notte', frames=[s6a(fr(6)), s6b(fr(6))],
          regia='Foto dell\'infermiera stanca animata (respiro, luce che sfarfalla). Lo sticker ironico entra con un pop dopo "Oggi ci chiamano…" (pausa comica). Poi S06B su verde.'),
     dict(t='Cosa chiediamo', tipo='GRAFICA', chi='n', frames=[s7(fr(7), 0), s7(fr(7), 1)],
          regia='Le sette richieste: spunte che si disegnano una alla volta (4 nel primo frame, 3 nel secondo), a tempo con la voce.'),
     dict(t='Riguarda tutti', tipo='FOTO + GRAFICA', chi='n', img='presidio', frames=[s8a(fr(8))],
          regia='Foto del presidio animata (bandiere che si muovono, push-in lento).'),
     dict(t='L\'appuntamento', tipo='CLIP GRAFICA', chi='n', frames=[s9a(fr(9))],
          regia='`clip_animate/C5_appuntamento.mp4`: il calendario si sfoglia fino a LUNEDÌ 14 DICEMBRE, il segnaposto cade su "Ospedale di Schiavonia", l\'orario compare. Tenere il frame finale almeno 3 secondi: è l\'informazione da ricordare.'),
     dict(t='Chiusura', tipo='GRAFICA FINALE', chi='n', img='presidio', frames=[s10(1.0)],
          regia='Nessun avatar: chiude la voce narrante. Scritte che entrano una riga alla volta, poi la scheda contatti e il pulsante rosso. Ultimi 2 secondi in silenzio con la musica che sale.'),
    ]

# ------------------------------------------------------------ clip animate
def encode(fn, n, out, frac, crf=27):
    p = subprocess.Popen(f'ffmpeg -y -v error -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r {FPS} -i - -c:v libx264 -preset veryfast -crf {crf} -pix_fmt yuv420p -movflags +faststart "{out}"',
                         shell=True, stdin=subprocess.PIPE)
    for i in range(n): im = fn(i).convert('RGBA'); chrome2(im, frac); p.stdin.write(im.convert('RGB').tobytes())
    p.stdin.close(); p.wait()

def clip1(out):
    base = poster_bg(seed=2)
    rows = [('LUN', '07:00', '19:12', 'STRAORD.', (230, 140, 0)), ('MAR', '07:00', '19:30', 'STRAORD.', (230, 140, 0)),
            ('MER', '—', '—', 'RIPOSO', G1), ('GIO', '—', '—', 'FERIE', G1), ('VEN', '13:00', '21:00', '', None)]
    cards = [cartellino(rows[:k] + [('', '', '', '', None)] * (5 - k)) for k in range(6)]
    st = Image.new('RGBA', (W, H), (0, 0, 0, 0)); stamp(st, (W // 2, H // 2), 'RICHIAMATO', R, -12, 96); st = st.crop(st.getbbox())
    def f(i):
        t = i / FPS; im = base.copy(); k = min(5, int(t / .45)); a = ease(min(1, t / .4))
        drop(im, cards[k], (W // 2, 960 + (1 - a) * 700), -2); sh = 0
        if t > 2.9:
            b = min(1, (t - 2.9) / .22); scaled_paste(im, st, 1.7 - .7 * ease(b), W // 2 + 120, 1065, min(1, b * 1.5)); sh = 18 if t < 3.2 else 0
        if sh: im = ImageChops.offset(im, random.randint(-sh, sh), random.randint(-sh, sh))
        return im
    encode(f, int(FPS * 4.2), out, 1 / NS)

def clip2(out):
    base = poster_bg((40, 10, 14), INK, 3)
    msgs = [('Coordinamento', 'Ciao! Domani riesci a rientrare? Manca personale'), ('Coordinamento', 'Ti sposto in un altro reparto, solo per qualche giorno.'),
            ('Azienda', 'Le ferie di agosto sono rinviate.')]
    ph = [phone(msgs[:k]) for k in range(4)]
    def f(i):
        t = i / FPS; im = base.copy(); k = 0 if t < .6 else 1 if t < 1.5 else 2 if t < 2.4 else 3
        wob = 10 * math.sin(t * 60) if any(abs(t - s) < .25 for s in (.6, 1.5, 2.4)) else 0
        drop(im, ph[k], (W // 2 + wob, 1030), 0)
        if t > 3.0: a = min(1, (t - 3.0) / .25); sticker2(im, (W // 2 + 170, 470), 'IL RIPOSO? UNA CASELLA SUL TURNO.', Y, NERO, int(44 * (.6 + .4 * back(a))), 5, 560)
        return im
    encode(f, int(FPS * 4.0), out, 2 / NS)

def clip3(out):
    def f(i):
        t = i / FPS; lost = int(300 * ease(min(1, max(0, (t - .3) / 2.6))))
        im = s3a(0, lost); d = ImageDraw.Draw(im)
        return im
    # il contatore è già "300" nei frame: qui la griglia si svuota progressivamente
    encode(f, int(FPS * 3.6), out, 3 / NS)

def clip4(out):
    aree = ['Terapie intensive', 'Sale operatorie', 'Pronto soccorso', 'Aree mediche', 'Aree chirurgiche', 'Trasporto interno', 'Farmacie',
            'Distretti', 'Salute mentale', 'Riabilitazione', 'Poliambulatori', 'Servizi tecnici', 'Amministrazione']
    base = poster_bg(seed=7)
    def f(i):
        t = i / FPS; im = base.copy(); n = min(len(aree), int(t / .25))
        x, y = 70, 1000; fnt = BK(36)
        for a in aree[:n]:
            tw = fnt.getlength(a.upper()) + 50
            if x + tw > W - 70: x = 70; y += 92
            d = ImageDraw.Draw(im); d.rounded_rectangle([x, y, x + tw, y + 72], 36, outline=BIANCO, width=4); d.text((x + 25, y + 15), a.upper(), font=fnt, fill=BIANCO); x += tw + 18
        if t > 3.4: big(im, 360, ['NON È UN', 'REPARTO.', 'È TUTTA', "L'AZIENDA."], BK, 120, BIANCO, hl=("L'AZIENDA.",), hlcol=R, hlfg=BIANCO)
        else: big(im, 360, ['NON È UN', 'REPARTO.'], BK, 120, BIANCO)
        return im
    encode(f, int(FPS * 4.4), out, 5 / NS)

def clip5(out):
    base = poster_bg(seed=11); big(base, 360, ['APPUNTAMENTO'], BK, 110, Y)
    cal = calendar_page(); pn = pin(170)
    def f(i):
        t = i / FPS; im = base.copy()
        a = ease(min(1, t / .5)); drop(im, cal, (330, 860 + (1 - a) * 900), -4 * a)
        if t > .9:
            b = min(1, (t - .9) / .35); yy = -300 + (600 + 300) * (back(b) if b < 1 else 1); im.alpha_composite(pn, (700, int(min(yy, 640))))
        if t > 1.4:
            d = ImageDraw.Draw(im); d.text((610, 860), 'OSPEDALE DI', font=BK(44), fill=BIANCO); d.text((610, 914), 'SCHIAVONIA', font=BK(64), fill=BIANCO)
            d.text((610, 1000), 'davanti all\'ingresso', font=SB(36), fill=(210, 210, 210))
        if t > 2.0:
            c = min(1, (t - 2.0) / .3); panel(im, (70, 1260, W - 70, 1460), (255, 255, 255, int(245 * c))); d = ImageDraw.Draw(im)
            tt = '12:30 – 14:30'; fnt = BK(110); d.text(((W - fnt.getlength(tt)) / 2, 1290), tt, font=fnt, fill=R + (int(255 * c),))
        return im
    encode(f, int(FPS * 4.0), out, 9 / NS)

REGIA = """- Concept: **"IL TURNO CHE NON FINISCE"**. Estetica da manifesto di presidio: fondo antracite, rosso allarme, giallo dei nastri di segnalazione, verde CISL. Oggetti quotidiani che raccontano il disagio: il cartellino presenze, lo smartphone che suona nel giorno di riposo, la griglia dei posti persi, il calendario dell'appuntamento.
- Racconto: il turno che non finisce → i richiami e le ferie saltate → i numeri (300 posti persi, mancano 150 infermieri e 100 OSS) → non è un reparto, è tutta l'azienda → "ieri eroi, oggi richiamati" → cosa chiediamo → riguarda tutti → appuntamento 14 dicembre a Schiavonia → chiusura.
- Tono: fermo, orgoglioso, con un tocco di ironia amara (sticker gialli). Si critica l'organizzazione del lavoro, non le persone. Nessun attacco ad altre sigle.
- **Nessun avatar**: solo voce narrante, dall'inizio alla fine.
- Musica: cinematica tesa all'inizio (pulsazione, ticchettio di orologio), che si apre in un tema corale e determinato dalla scena 7 in poi; −20 dB sotto la voce. SFX: bip del badge, notifiche, timbro, pop delle spunte."""

ANIM = """## Clip grafiche animate (pronte, mute)
In `allegati/clip_animate/` ci sono cinque clip MP4 1080×1920, 30 fps, senza audio, con il logo e la barra di avanzamento già presenti:

| Clip | Scena | Durata | Cosa fa |
|---|---|---|---|
| `C1_cartellino.mp4` | 1 | 4,2 s | Il cartellino presenze si compila giorno per giorno, poi il timbro rosso RICHIAMATO cade con una scossa |
| `C2_telefono.mp4` | 2 | 4,0 s | Tre notifiche arrivano sullo smartphone nel giorno di riposo (vibrazione), poi lo sticker ironico |
| `C3_trecento.mp4` | 3 | 3,6 s | La griglia di 300 pallini verdi si svuota fino all'ultimo: 300 posti persi |
| `C4_servizi.mp4` | 5 | 4,4 s | I servizi dell'ULSS entrano uno alla volta fino a riempire lo schermo, poi "È TUTTA L'AZIENDA." |
| `C5_appuntamento.mp4` | 9 | 4,0 s | Il calendario cade su LUNEDÌ 14 DICEMBRE, il segnaposto su Schiavonia, poi l'orario 12:30–14:30 |

Usale all'inizio della rispettiva scena, poi passa ai frame statici con push-in lento. Se la voce è più lunga, congela l'ultimo fotogramma con un leggero zoom. Lo script che le genera è in `allegati/sorgente/x_schiavonia.py`.

## Effetti da aggiungere in montaggio
- Transizioni: "flash" bianco di 3 fotogrammi sul bip del badge, poi tagli secchi a ritmo.
- Scena 4: le figure stilizzate compaiono a ondate.
- Scena 7: le spunte si disegnano una alla volta, a tempo con la voce.
- Scena 9: tenere l'appuntamento sullo schermo almeno 3 secondi.
- Sottotitoli: fascia bassa, bianco con bordo nero, sopra il nastro giallo (mai sopra cartellino, telefono o calendario).

## Correttezza dei contenuti
- Fonte: volantino CISL FP per la mobilitazione del personale dell'ULSS 6 Euganea (in `allegati/`). Numeri e richieste sono quelli del volantino: non aggiungerne altri.
- Nessun logo dell'ULSS 6 né immagini riconoscibili dell'ospedale di Schiavonia: le foto in `img/` sono illustrazioni generiche.
"""

def instructions(tot):
    return f"""# ISTRUZIONI PER CLAUDE CODE – "Il turno che non finisce" · Mobilitazione ULSS 6 Euganea, 14 dicembre 2026

**PRIMA DI TUTTO:** chiedi ad Achille quale accesso HeyGen usare (connettore, chiave API o «Heygen 2»), se serve HeyGen per animare le foto. Non generare né modificare nulla prima della risposta.

## Obiettivo
Portare più persone possibile al presidio CISL FP di **lunedì 14 dicembre 2026, dalle 12:30 alle 14:30, davanti all'Ospedale di Schiavonia**, spiegando in modo chiaro e coinvolgente perché si scende in piazza: carenza di personale, turni insostenibili, richiami continui, servono assunzioni. Nessun attacco ad altre sigle.

## Formato
Reel 9:16 · 1080×1920 · 30 fps · durata stimata ~{round(tot/2.4)} s ({tot} parole) · 10 scene · **nessun avatar, solo voce narrante**.

## Voce
- Tutte le scene: {VOCE_N}. Usa i testi di `voce_testi/*_narratore.txt` così come sono (tag tra parentesi quadre, MAIUSCOLE di enfasi). Due versioni per scena, tieni la migliore.
- Nel parlato "OSS" si dice sempre "operatori socio sanitari" (già scritto così nei testi).
- Sottotitoli: testi puliti in `sottotitoli_senza_tag/`.

## Materiali
- `grafiche/` – frame 1080×1920 già con il logo ufficiale CISL FP Padova Rovigo in alto a sinistra: non aggiungerlo di nuovo
- `allegati/clip_animate/` – le cinque clip grafiche animate
- `img/` – foto da animare con image-to-video (5 s, audio off, push-in lento) per le scene 1, 6, 8 e 10
- `allegati/` – logo, volantino originale, script sorgente
- `SCRIPT.md`, `blocchi.json`, `TESTO_POST.md`

## Regia generale
{REGIA}

{ANIM}
## Regole fisse
1. Cambio visivo ogni 2–3 s.
2. Nessun numero in cifre nella narrazione (verificato); max 90 parole per scena.
3. Zip sotto i 30 MB (verificato).

## Checklist
- [ ] Accesso HeyGen confermato da Achille (solo se si animano le foto con HeyGen)
- [ ] Data, luogo e orario corretti su schermo: lunedì 14 dicembre 2026, Ospedale di Schiavonia, 12:30–14:30
- [ ] Contatti: Achille 391 127 1018 · Giovanna Vullo 389 928 5301 · fp.padova.rovigo@cisl.it
"""

POST = """⏱️ IL TURNO CHE NON FINISCE.

Ferie rinviate, richiami durante i riposi, spostamenti continui, prestazioni aggiuntive per tappare i buchi.
All'ULSS 6 Euganea in quattro anni si sono persi 300 posti di lavoro. Mancano almeno 150 infermieri e 100 OSS, oltre a medici, tecnici e amministrativi.

La disponibilità del personale non può essere la soluzione.

📣 La CISL FP scende in piazza a difesa della sanità pubblica padovana.
📅 Lunedì 14 dicembre 2026
🕧 Dalle 12:30 alle 14:30
📍 Davanti all'Ospedale di Schiavonia

Chiediamo un piano straordinario di assunzioni, organici adeguati, il rispetto di ferie, riposi e diritti, e impegni con tempi certi.

Difendere chi cura significa difendere la salute di tutti. PARTECIPIAMO TUTTI! 💚

CISL FP Padova Rovigo
📞 Achille Pagliaro 391 127 1018 · Giovanna Vullo 389 928 5301
✉️ fp.padova.rovigo@cisl.it

#CISLFP #ULSS6 #Schiavonia #SanitàPubblica #ServonoAssunzioni #14Dicembre"""

if __name__ == '__main__':
    NAME = 'PDRO_Mobilitazione_Schiavonia_14_dicembre'
    B = '/home/claude/st/out/' + NAME
    S = build()
    cdir = '/home/claude/st/out/_clips_schiavonia/'; os.makedirs(cdir, exist_ok=True)
    if '--noclip' not in sys.argv:
        clip1(cdir + 'C1_cartellino.mp4'); clip2(cdir + 'C2_telefono.mp4'); clip3(cdir + 'C3_trecento.mp4')
        clip4(cdir + 'C4_servizi.mp4'); clip5(cdir + 'C5_appuntamento.mp4')
    al = [(cdir + c, 'clip_animate/' + c) for c in sorted(os.listdir(cdir))]
    al += [('/home/claude/st/x_schiavonia.py', 'sorgente/x_schiavonia.py'),
           ('/mnt/user-data/attachments/a7bd61ea-3829-5e2f-af4e-31b77a67de88/518d2c1b-DOC-20261205-WA0005.pdf', 'volantino_mobilitazione_14_dicembre.pdf')]
    frames = pack(NAME, 'IL TURNO CHE NON FINISCE – Mobilitazione ULSS 6 Euganea, 14 dicembre', 'Mobilitazione ULSS 6 Euganea', S, V, VT, POST,
                  'Volantino CISL FP "La CISL FP scende in piazza a difesa della sanità pubblica padovana" (presidio del 14/12/2026 all\'Ospedale di Schiavonia).', REGIA,
                  allegati=al, do_zip=False)
    tot = sum(len(v.split()) for v in V)
    sc = open(B + '/SCRIPT.md').read().replace('> Storia di fantasia: personaggi e situazioni sono inventati. Indicarlo nella descrizione del post.\n\n', '')
    open(B + '/SCRIPT.md', 'w').write(sc + '\n---\n' + ANIM)
    open(B + '/00_ISTRUZIONI_CLAUDE_CODE.md', 'w').write(instructions(tot))
    preview(frames, OUT + 'Anteprima_Mobilitazione_Schiavonia.png', 'IL TURNO CHE NON FINISCE · 14 dicembre, Schiavonia')
    zp = OUT + NAME + '.zip'
    with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, files in os.walk(B):
            for fl in files: p = os.path.join(root, fl); z.write(p, os.path.join(NAME, os.path.relpath(p, B)))
    mb = os.path.getsize(zp) / 1e6; assert mb <= 30, mb
    print(NAME, tot, 'parole', round(mb, 1), 'MB')
