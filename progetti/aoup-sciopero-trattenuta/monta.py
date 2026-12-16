"""Reel 9:16 «Quel meno in busta paga è un più» (AOUP, trattenuta sciopero).

Voce ElevenLabs (media/audio/voce.mp3) accelerata di ATEMPO; tempi delle parole da parole.json.
Sfondi: clip Higgsfield in media/clip/c1..c6.mp4. Grafiche disegnate in PIL fotogramma per fotogramma.
Uso: python3 monta.py [anteprima t1 t2 ...]   (senza argomenti rende tutto il reel)
"""
import os, sys, json, math, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

QUI = os.path.dirname(os.path.abspath(__file__))
P = lambda *a: os.path.join(QUI, *a)
W, H, FPS = 1080, 1920, 30
ATEMPO, LEAD, TAIL = 1.08, 0.35, 2.6

PAROLE = [w for w in json.load(open(P('parole.json')))['words'] if w.get('type', 'word') == 'word']
def T(t): return t / ATEMPO + LEAD                       # tempo della voce originale -> tempo del video
def tw(frase, dopo=0.0):
    """Inizio (tempo video) della prima occorrenza di 'frase' dopo il tempo originale 'dopo'."""
    pz = [p.lower().strip(',.?:;!') for p in frase.split()]
    for i, w in enumerate(PAROLE):
        if w['start'] < dopo: continue
        ok = all(i + k < len(PAROLE) and PAROLE[i + k]['text'].lower().strip(',.?:;!') == pz[k] for k in range(len(pz)))
        if ok: return T(w['start'])
    raise SystemExit(f'frase non trovata: {frase}')
FINE_VOCE = T(PAROLE[-1]['end'])
DUR = FINE_VOCE + TAIL

# ---------------- font e colori ----------------
FD = P('media', 'font'); os.makedirs(FD, exist_ok=True)
def _mont(w):
    p = f'{FD}/m{w}.ttf'
    if not os.path.exists(p):
        from fontTools.ttLib import TTFont
        f = TTFont(P('..', 'strumenti', 'leggende', 'font', f'montserrat-latin-{w}-normal.woff2')); f.flavor = None; f.save(p)
    return p
_fc = {}
def F(k, px):
    key = (k, int(px))
    if key not in _fc:
        path = {'m8': _mont('800'), 'm9': _mont('900'), 'i': '/usr/share/fonts/opentype/inter/Inter-Bold.otf',
                'ib': '/usr/share/fonts/opentype/inter/Inter-Black.otf', 'is': '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf',
                'im': '/usr/share/fonts/opentype/inter/Inter-Medium.otf'}[k]
        if not os.path.exists(path): path = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
        _fc[key] = ImageFont.truetype(path, int(px))
    return _fc[key]

VERDE, VERDE_S, VERDE_C = (0, 122, 58), (0, 52, 30), (214, 242, 224)
GIALLO, ROSSO, BIANCO, NERO = (255, 204, 0), (214, 38, 48), (255, 255, 255), (18, 22, 20)
MENO = '−'

def ease(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
def spring(x):
    x = max(0.0, min(1.0, x))
    return 1 - math.exp(-6 * x) * math.cos(9 * x)
def comparsa(t, t0, d=0.35): return ease((t - t0) / d)

def testo_box(d, xy, s, font, fill, anchor='la', stroke=0, sfill=NERO):
    d.text(xy, s, font=font, fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sfill)

def a_capo(s, font, larg):
    righe, cur = [], ''
    for p in s.split():
        prova = (cur + ' ' + p).strip()
        if font.getlength(prova) <= larg: cur = prova
        else: righe.append(cur); cur = p
    if cur: righe.append(cur)
    return righe

def layer(): return Image.new('RGBA', (W, H), (0, 0, 0, 0))

def incolla(base, lay, alpha=1.0, dy=0, scala=1.0, centro=None):
    if alpha <= 0: return
    if scala != 1.0:
        cx, cy = centro or (W // 2, H // 2)
        nw, nh = int(W * scala), int(H * scala)
        lay = lay.resize((nw, nh), Image.BICUBIC)
        tmp = layer(); tmp.alpha_composite(lay, (int(cx - cx * scala), int(cy - cy * scala))) if False else None
        off = (int(cx - cx * scala), int(cy - cy * scala))
        tmp = layer(); tmp.paste(lay, off, lay); lay = tmp
    if alpha < 1.0:
        a = lay.getchannel('A').point(lambda v: int(v * alpha)); lay = lay.copy(); lay.putalpha(a)
    if dy:
        tmp = layer(); tmp.paste(lay, (0, int(dy)), lay); lay = tmp
    base.alpha_composite(lay)

# ---------------- oggetti grafici ----------------
LOGO = Image.open(P('..', 'pdro-bando-792-post', 'asset', 'logo.png')).convert('RGBA')

def pillola_logo(lay, x, y, h=92):
    d = ImageDraw.Draw(lay)
    lw = int(LOGO.width * (h - 20) / LOGO.height)
    d.rounded_rectangle((x + 6, y + 6, x + lw + 34, y + h + 6), 18, fill=VERDE_S)
    d.rounded_rectangle((x, y, x + lw + 28, y + h), 18, fill=BIANCO)
    lay.paste(LOGO.resize((lw, h - 20), Image.LANCZOS), (x + 14, y + 10))

def chip(lay, x, y, s, font, bg=VERDE_S, fg=GIALLO, pad=(22, 12), anchor='l'):
    d = ImageDraw.Draw(lay)
    tw_ = font.getlength(s); asc, desc = font.getmetrics(); h = asc + desc
    if anchor == 'c': x = x - (tw_ + 2 * pad[0]) / 2
    d.rounded_rectangle((x + 6, y + 6, x + tw_ + 2 * pad[0] + 6, y + h + 2 * pad[1] + 6), 14, fill=(0, 0, 0, 90))
    d.rounded_rectangle((x, y, x + tw_ + 2 * pad[0], y + h + 2 * pad[1]), 14, fill=bg)
    d.text((x + pad[0], y + pad[1]), s, font=font, fill=fg)
    return h + 2 * pad[1]

def cartello(lay, y, righe, font, bg=BIANCO, fg=NERO, evid=None, larg=900, pad=34, ombra=VERDE_S, hl=VERDE):
    """Cartello bianco centrato a più righe; evid = parole da colorare."""
    d = ImageDraw.Draw(lay)
    asc, desc = font.getmetrics(); lh = int((asc + desc) * 1.12)
    tl = []
    for r in righe: tl += a_capo(r, font, larg - 2 * pad)
    bw = max(font.getlength(r) for r in tl) + 2 * pad; bh = lh * len(tl) + 2 * pad - (lh - asc - desc)
    x0 = (W - bw) / 2
    d.rounded_rectangle((x0 + 10, y + 10, x0 + bw + 10, y + bh + 10), 26, fill=ombra)
    d.rounded_rectangle((x0, y, x0 + bw, y + bh), 26, fill=bg)
    for k, r in enumerate(tl):
        xx = x0 + pad; yy = y + pad + k * lh
        for p in r.split(' '):
            col = hl if evid and p.strip(',.:;').lower() in evid else fg
            d.text((xx, yy), p, font=font, fill=col); xx += font.getlength(p + ' ')
    return bh

def segno(lay, cx, cy, r, s, col, fg=BIANCO):
    d = ImageDraw.Draw(lay)
    d.ellipse((cx - r + 10, cy - r + 12, cx + r + 10, cy + r + 12), fill=(0, 0, 0, 110))
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=col)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=BIANCO, width=8)
    t = int(r * 0.22); l = int(r * 0.55)
    d.rounded_rectangle((cx - l, cy - t, cx + l, cy + t), t, fill=fg)
    if s == '+': d.rounded_rectangle((cx - t, cy - l, cx + t, cy + l), t, fill=fg)

# ---------------- sottotitoli ----------------
def gruppi_sottotitoli():
    g, cur = [], []
    for w in PAROLE:
        cur.append(w)
        fine_frase = w['text'][-1] in '.?:!,'
        if len(cur) >= 5 or (fine_frase and len(cur) >= 2) or w['text'][-1] in '.?:!':
            g.append(cur); cur = []
    if cur: g.append(cur)
    return g
SUB = gruppi_sottotitoli()
SOST = {'ottantotto': '88', 'novantotto': '98', 'novantotto.': '98.', 'settantuno': '71', 'quarantadue.': '42.',
        'diciassette': '17', 'cinquantasei': '56', 'meno': MENO.join(['', '']) if False else 'meno'}

def sottotitoli(lay, t, y=1600):
    for g in SUB:
        a, b = T(g[0]['start']), T(g[-1]['end']) + 0.25
        if a - 0.05 <= t < b:
            f = F('m8', 58); d = ImageDraw.Draw(lay)
            parole = [SOST.get(w['text'].lower(), w['text']) for w in g]
            tot = f.getlength(' '.join(parole)); x = (W - tot) / 2
            if tot > W - 80:
                f = F('m8', int(58 * (W - 80) / tot)); tot = f.getlength(' '.join(parole)); x = (W - tot) / 2
            for w, s in zip(g, parole):
                attiva = T(w['start']) <= t
                d.text((x, y), s, font=f, fill=GIALLO if attiva else BIANCO, stroke_width=6, stroke_fill=NERO)
                x += f.getlength(s + ' ')
            return

# ---------------- scene ----------------
SC = [  # (inizio video, clip, nome)
    (0.0, 1, 'gancio'),
    (tw('ecco cos\'è successo') - 0.25, 3, 'algoritmo'),
    (tw('Questo mese') - 0.2, 4, 'sistemato'),
    (tw('Un esempio vero') - 0.2, 2, 'cedolino'),
    (tw('E quel meno') - 0.2, 5, 'lavagna'),
    (tw('Quella riga non') - 0.2, 6, 'rimborso'),
    (tw('Hai ancora un dubbio') - 0.2, 6, 'contatti'),
]
def scena(t):
    k = 0
    for i, s in enumerate(SC):
        if t >= s[0]: k = i
    a = SC[k][0]; b = SC[k + 1][0] if k + 1 < len(SC) else DUR
    return k, a, b

# sfondi: ogni scena legge la sua clip rallentata fino a coprirla (max 2x), poi tiene l'ultimo fotogramma con zoom lento
def leggi_clip(n, durata, sfoca=False, inverti=False):
    src = P('media', 'clip', f'c{n}.mp4')
    clipd = float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]))
    fatt = min(2.0, max(1.0, durata / clipd))
    vf = f'setpts={fatt}*PTS,fps={FPS},scale=1098:1952:force_original_aspect_ratio=increase,crop={W}:{H}'
    if inverti: vf = 'reverse,' + vf
    if sfoca: vf += ',gblur=sigma=18,eq=brightness=-0.18:saturation=0.8'
    out = subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-vf', vf, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True, check=True).stdout
    fr = np.frombuffer(out, np.uint8).reshape(-1, H, W, 3)
    return fr

_cache = {}
def sfondo(k, t, a, b):
    if k not in _cache:
        n = SC[k][1]
        _cache.clear()
        _cache[k] = leggi_clip(n, b - a, sfoca=SC[k][2] in ('cedolino', 'contatti'), inverti=SC[k][2] == 'contatti')
    fr = _cache[k]
    i = int((t - a) * FPS)
    if i < len(fr): im = fr[i]
    else:
        extra = (i - len(fr) + 1) / FPS
        z = 1 + 0.012 * extra
        im = fr[-1]
        if z > 1.001:
            pil = Image.fromarray(im); nw, nh = int(W * z), int(H * z)
            pil = pil.resize((nw, nh), Image.BILINEAR).crop(((nw - W) // 2, (nh - H) // 2, (nw - W) // 2 + W, (nh - H) // 2 + H))
            return pil.convert('RGBA')
    return Image.fromarray(im).convert('RGBA')

def sfumatura(base, alto=0.0, basso=0.55):
    g = np.zeros((H, 1), np.float32)
    ys = np.linspace(0, 1, H)
    g[:, 0] = np.clip((ys - 0.6) / 0.4, 0, 1) * basso + np.clip((0.25 - ys) / 0.25, 0, 1) * alto
    a = (g * 255).astype(np.uint8)
    lay = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), np.repeat(a, W, 1)]), 'RGBA')
    base.alpha_composite(lay)

# ---------- grafiche per scena ----------
def g_gancio(L, t):
    chip(L, 60, 210, 'BUSTA PAGA · VOCE SCIOPERO', F('m9', 40))
    t_meno, t_resp, t_non, t_anzi = tw('un meno che'), tw('Respira'), tw('non ti hanno'), tw('Anzi')
    if t < t_anzi:
        if t >= t_meno:
            s = spring((t - t_meno) / 0.6)
            lay = layer(); segno(lay, W // 2, 1000, 150, '-', ROSSO)
            d = ImageDraw.Draw(lay); d.text((W // 2 + 130, 820), '?', font=F('m9', 190), fill=GIALLO, stroke_width=8, stroke_fill=NERO)
            incolla(L, lay, scala=max(0.01, s), centro=(W // 2, 1000))
        if t >= t_resp:
            c = comparsa(t, t_resp)
            lay = layer(); cartello(lay, 1190, ['Respira.'], F('m9', 80), evid={'respira'})
            incolla(L, lay, alpha=c, dy=(1 - c) * 40)
        if t >= t_non:
            c = comparsa(t, t_non)
            lay = layer(); cartello(lay, 1350, ['Non ti hanno tolto niente in più.'], F('m8', 58), larg=920)
            incolla(L, lay, alpha=c, dy=(1 - c) * 40)
    else:
        s = spring((t - t_anzi) / 0.7)
        lay = layer(); segno(lay, W // 2, 1000, 170, '+', VERDE)
        incolla(L, lay, scala=max(0.01, s), centro=(W // 2, 1000))
        c = comparsa(t, t_anzi)
        lay = layer(); cartello(lay, 1230, ['Anzi.'], F('m9', 96), evid={'anzi'})
        incolla(L, lay, alpha=c)

def g_algoritmo(L, t):
    chip(L, 60, 210, 'COSA È SUCCESSO', F('m9', 40))
    t1, t2 = tw('In passato'), tw('più alta del dovuto')
    if t >= t1 - 0.1:
        c = comparsa(t, t1 - 0.1)
        lay = layer(); cartello(lay, 1020, ["In passato l'algoritmo calcolava la trattenuta per lo sciopero"], F('m8', 56), larg=940)
        incolla(L, lay, alpha=c, dy=(1 - c) * 40)
    if t >= t2:
        s = spring((t - t2) / 0.6)
        lay = layer(); chip(lay, W // 2, 1310, 'UN PO\' PIÙ ALTA DEL DOVUTO', F('m9', 60), bg=ROSSO, fg=BIANCO, anchor='c')
        incolla(L, lay, scala=max(0.01, s), centro=(W // 2, 1350))

def g_sistemato(L, t):
    t0, t1, t2 = tw('Questo mese'), tw('Ti è stato restituito'), tw('e la trattenuta è stata')
    c = comparsa(t, t0)
    lay = layer(); chip(lay, W // 2, 230, 'QUESTO MESE: TUTTO SISTEMATO', F('m9', 52), anchor='c')
    incolla(L, lay, alpha=c, dy=(1 - c) * -30)
    for k, (tt, num, txt, col) in enumerate([(t1, '1', 'Ti è stato restituito quello trattenuto prima', VERDE),
                                              (t2, '2', 'La trattenuta è stata applicata di nuovo: quella giusta', VERDE_S)]):
        if t < tt: continue
        c = comparsa(t, tt, 0.4)
        lay = layer(); d = ImageDraw.Draw(lay)
        y = 990 + k * 250; f = F('m8', 50); righe = a_capo(txt, f, 720)
        hh = max(190, 70 * len(righe) + 60)
        d.rounded_rectangle((70, y + 10, W - 50, y + hh + 10), 28, fill=VERDE_S)
        d.rounded_rectangle((60, y, W - 60, y + hh), 28, fill=BIANCO)
        d.ellipse((95, y + hh / 2 - 60, 215, y + hh / 2 + 60), fill=col)
        d.text((155, y + hh / 2), num, font=F('m9', 74), fill=GIALLO, anchor='mm')
        for r, s in enumerate(righe): d.text((250, y + hh / 2 - 35 * len(righe) + r * 70), s, font=f, fill=NERO)
        incolla(L, lay, alpha=c, dy=(1 - c) * 60)

def riga_cedolino(d, x, y, larg, valori, evid=None, h=86):
    cols = [0.0, 0.40, 0.55, 0.73, 0.80, 1.0]   # bordi colonne: descrizione | qtà | unitario | tipo | importo
    if evid: d.rounded_rectangle((x - 8, y - 6, x + larg + 8, y + h - 6), 12, fill=evid)
    f = F('i', 34)
    for k, v in enumerate(valori):
        xa, xb = x + cols[k] * larg, x + cols[k + 1] * larg
        if k == 0: d.text((xa + 10, y + h / 2 - 6), v, font=f, fill=NERO, anchor='lm')
        else: d.text((xb - 10, y + h / 2 - 6), v, font=f, fill=NERO, anchor='rm')

def g_cedolino(L, t):
    t0 = tw('a febbraio'); t1 = tw('Adesso quegli'); t2 = tw('e se ne trattengono'); t3 = tw('Risultato')
    chip(L, 60, 210, 'UN ESEMPIO VERO', F('m9', 40))
    # prima
    c = comparsa(t, t0 - 0.2)
    lay = layer(); d = ImageDraw.Draw(lay)
    d.rounded_rectangle((60, 330, W - 60, 500), 26, fill=BIANCO)
    d.text((100, 415), 'A febbraio trattenuti', font=F('m8', 48), fill=NERO, anchor='lm')
    d.text((W - 100, 415), f'{MENO}88,98 €', font=F('ib', 66), fill=ROSSO, anchor='rm')
    incolla(L, lay, alpha=c, dy=(1 - c) * 30)
    if t < t1 - 0.3: return
    # cedolino ridisegnato di questo mese
    c = comparsa(t, t1 - 0.3, 0.45)
    lay = layer(); d = ImageDraw.Draw(lay)
    x0, y0, x1 = 60, 560, W - 60; larg = x1 - x0 - 60
    d.rounded_rectangle((x0 + 10, y0 + 10, x1 + 10, y0 + 590), 24, fill=VERDE_S)
    d.rounded_rectangle((x0, y0, x1, y0 + 580), 24, fill=BIANCO)
    d.rounded_rectangle((x0, y0, x1, y0 + 90), 24, fill=VERDE_C); d.rectangle((x0, y0 + 50, x1, y0 + 90), fill=VERDE_C)
    d.text((x0 + 30, y0 + 45), 'Busta paga di questo mese', font=F('m8', 40), fill=VERDE_S, anchor='lm')
    hf = F('is', 24); cols = [0.0, 0.40, 0.55, 0.73, 0.80, 1.0]
    for k, hname in enumerate(['VOCE', 'QTÀ', 'UNITARIO', 'TIPO', 'IMPORTO']):
        xa, xb = x0 + 30 + cols[k] * larg, x0 + 30 + cols[k + 1] * larg
        d.text(((xa + 10) if k == 0 else (xb - 10), y0 + 130), hname, font=hf, fill=(90, 100, 95), anchor='lm' if k == 0 else 'rm')
    d.line((x0 + 30, y0 + 160, x1 - 30, y0 + 160), fill=(200, 215, 205), width=3)
    incolla(L, lay, alpha=c, dy=(1 - c) * 50)
    righe = [(t1, ['SCIOPERO', '1,20', '74,1534', MENO, f'88,98{MENO}'], (225, 248, 232), 'RIMBORSO', '+88,98 €', VERDE),
             (t2, ['SCIOPERO', '1,00', '71,4223', MENO, '71,42'], (253, 232, 232), 'TRATTENUTA GIUSTA', f'{MENO}71,42 €', ROSSO)]
    for k, (tt, val, ev, et, imp, col) in enumerate(righe):
        if t < tt: continue
        c = comparsa(t, tt, 0.4)
        lay = layer(); d = ImageDraw.Draw(lay)
        y = y0 + 190 + k * 190
        riga_cedolino(d, x0 + 30, y, larg, val, evid=ev)
        d.text((x0 + 40, y + 120), et, font=F('m9', 34), fill=col, anchor='lm')
        d.text((x1 - 40, y + 120), imp, font=F('ib', 44), fill=col, anchor='rm')
        incolla(L, lay, alpha=c, dy=(1 - c) * 30)
    if t >= t3:
        s = spring((t - t3) / 0.7)
        lay = layer(); d = ImageDraw.Draw(lay)
        y = 1180
        d.rounded_rectangle((70, y + 12, W - 50, y + 262), 30, fill=VERDE_S)
        d.rounded_rectangle((60, y, W - 60, y + 250), 30, fill=VERDE)
        d.text((W // 2, y + 70), f'88,98 {MENO} 71,42', font=F('ib', 52), fill=VERDE_C, anchor='mm')
        d.text((W // 2, y + 170), '+17,56 € a te', font=F('ib', 100), fill=GIALLO, anchor='mm')
        incolla(L, lay, scala=max(0.01, s), centro=(W // 2, y + 125))

def g_lavagna(L, t):
    t0, t1, t2, t3, t4 = tw('Guarda bene'), tw('uno nella colonna'), tw('uno accanto'), tw('E in algebra'), tw('fa più')
    gesso = (245, 245, 235)
    chip(L, 60, 210, 'IL MENO CHE SPAVENTA', F('m9', 40))
    if t >= t0 - 0.2:
        c = comparsa(t, t0 - 0.2)
        lay = layer(); d = ImageDraw.Draw(lay)
        d.text((W // 2, 420), 'La riga del rimborso', font=F('m8', 52), fill=gesso, anchor='mm')
        f = F('i', 46); y = 520
        x = (W - sum(f.getlength(s) for s, _ in [('SCIOPERO  1,20  74,1534', 0), (MENO, 0), ('88,98', 0), (MENO, 0)]) - 64 * 3) / 2
        pezzi = [('SCIOPERO  1,20  74,1534', gesso), (MENO, GIALLO), ('88,98', gesso), (MENO, GIALLO)]
        pos = []
        for s, col in pezzi:
            d.text((x, y), s, font=f, fill=col); w_ = f.getlength(s)
            pos.append((x + w_ / 2, y + 28)); x += w_ + 64
        incolla(L, lay, alpha=c)
        for k, (tt, cx, lab) in enumerate([(t1, pos[1][0], 'colonna TIPO'), (t2, pos[3][0], 'accanto all\'importo')]):
            if t < tt: continue
            p = ease((t - tt) / 0.5)
            lay = layer(); d = ImageDraw.Draw(lay)
            d.arc((cx - 46, 520 - 14, cx + 46, 520 + 78), -90, -90 + 360 * p, fill=GIALLO, width=8)
            yy = 640 + k * 130
            d.line((cx, 600, cx, yy), fill=GIALLO, width=5)
            d.ellipse((cx - 30, yy, cx + 30, yy + 60), fill=GIALLO)
            d.text((cx, yy + 30), str(k + 1), font=F('m9', 40), fill=NERO, anchor='mm')
            fl = F('m8', 42); lw = fl.getlength(lab)
            d.text((min(cx - 45, W - 60) - lw, yy + 30), lab, font=fl, fill=GIALLO, anchor='lm')
            incolla(L, lay, alpha=min(1, p * 2))
    if t >= t3:
        c = comparsa(t, t3, 0.4)
        lay = layer(); d = ImageDraw.Draw(lay)
        f = F('ib', 130); y = 1000
        # (−) × (−) = (+) scritto in gesso, un pezzo alla volta
        pezzi = [('(' + MENO + ')', gesso, t3), ('×', gesso, tw('meno per') + 0.15), ('(' + MENO + ')', gesso, tw('per meno') + 0.1),
                 ('=', gesso, tw('fa più') - 0.1), ('(+)', (120, 235, 150), t4)]
        tot = sum(f.getlength(s) for s, _, _ in pezzi) + 30 * (len(pezzi) - 1)
        sc = min(1.0, (W - 160) / tot); f = F('ib', int(130 * sc)); tot = sum(f.getlength(s) for s, _, _ in pezzi) + 30 * sc * (len(pezzi) - 1)
        x = (W - tot) / 2
        for s, col, tt in pezzi:
            if t >= tt: d.text((x, y), s, font=f, fill=col)
            x += f.getlength(s) + 30 * sc
        incolla(L, lay, alpha=c)
        if t >= t4:
            s = spring((t - t4) / 0.6)
            lay = layer(); chip(lay, W // 2, 1250, 'MENO PER MENO FA PIÙ', F('m9', 56), bg=VERDE, fg=BIANCO, anchor='c')
            incolla(L, lay, scala=max(0.01, s), centro=(W // 2, 1290))

def g_rimborso(L, t):
    t0, t1, t2 = tw('Quella riga non'), tw('è un rimborso'), tw('un piccolo vantaggio')
    c = comparsa(t, t0)
    lay = layer(); cartello(lay, 300, ['Non è una trattenuta:'], F('m8', 60)); incolla(L, lay, alpha=c, dy=(1 - c) * 30)
    if t >= t1:
        s = spring((t - t1) / 0.6)
        lay = layer(); chip(lay, W // 2, 470, 'È UN RIMBORSO', F('m9', 96), bg=VERDE, fg=GIALLO, anchor='c')
        incolla(L, lay, scala=max(0.01, s), centro=(W // 2, 540))
    if t >= t2:
        c = comparsa(t, t2)
        lay = layer(); cartello(lay, 1270, ['Un piccolo vantaggio per chi lavora'], F('m8', 54), evid={'vantaggio'})
        incolla(L, lay, alpha=c, dy=(1 - c) * 40)

def g_contatti(L, t):
    t0, t1, t2 = tw('Hai ancora un dubbio'), tw('Scrivici'), tw('CISL FP')
    c = comparsa(t, t0)
    lay = layer(); cartello(lay, 300, ['Dubbi sulla tua busta paga?'], F('m9', 66), evid={'busta', 'paga?'})
    incolla(L, lay, alpha=c, dy=(1 - c) * 30)
    if t >= t1:
        c = comparsa(t, t1, 0.45)
        lay = layer(); d = ImageDraw.Draw(lay)
        y = 560
        d.rounded_rectangle((70, y + 12, W - 50, y + 652), 30, fill=(0, 0, 0, 120))
        d.rounded_rectangle((60, y, W - 60, y + 640), 30, fill=VERDE_S)
        d.text((W // 2, y + 80), 'Scrivici: te la spieghiamo', font=F('m8', 50), fill=BIANCO, anchor='mm')
        d.text((W // 2, y + 145), 'riga per riga', font=F('m9', 60), fill=GIALLO, anchor='mm')
        d.line((120, y + 215, W - 120, y + 215), fill=(40, 110, 70), width=3)
        d.text((W // 2, y + 290), 'cisl.fp@aopd.veneto.it', font=F('i', 56), fill=BIANCO, anchor='mm')
        d.text((W // 2, y + 390), 'WhatsApp', font=F('m8', 36), fill=GIALLO, anchor='mm')
        d.text((W // 2, y + 460), 'Achille 391 127 1018', font=F('i', 54), fill=BIANCO, anchor='mm')
        d.text((W // 2, y + 545), 'Giovanna Vullo 389 928 5301', font=F('i', 54), fill=BIANCO, anchor='mm')
        incolla(L, lay, alpha=c, dy=(1 - c) * 50)
    if t >= t2:
        c = comparsa(t, t2, 0.4)
        lay = layer(); pillola_logo(lay, (W - 300) // 2, 1300, 120)
        d = ImageDraw.Draw(lay)
        d.text((W // 2, 1480), 'Azienda Ospedale Università di Padova', font=F('m8', 40), fill=BIANCO, anchor='mm', stroke_width=5, stroke_fill=VERDE_S)
        incolla(L, lay, alpha=c, dy=(1 - c) * 30)

GRAF = dict(gancio=g_gancio, algoritmo=g_algoritmo, sistemato=g_sistemato, cedolino=g_cedolino,
            lavagna=g_lavagna, rimborso=g_rimborso, contatti=g_contatti)

def fotogramma(t):
    k, a, b = scena(t)
    base = sfondo(k, t, a, b)
    sfumatura(base, alto=0.45, basso=0.7)
    L = layer()
    if SC[k][2] != 'contatti': pillola_logo(L, W - 330, 70, 86)
    GRAF[SC[k][2]](L, t)
    if SC[k][2] != 'contatti' or t < FINE_VOCE: sottotitoli(L, t)
    base.alpha_composite(L)
    # dissolvenza di 0,25 s fra le scene
    return base.convert('RGB')

def rendi():
    os.makedirs(P('media', 'output'), exist_ok=True)
    muto = P('media', 'output', 'muto.mp4')
    n = int(DUR * FPS)
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', muto], stdin=subprocess.PIPE)
    k_prima, ultimo, congelato, t_cambio = None, None, None, -9
    for i in range(n):
        t = i / FPS
        im = fotogramma(t)
        k = scena(t)[0]
        if k_prima is not None and k != k_prima: congelato, t_cambio = ultimo, t
        if congelato is not None and t - t_cambio < 0.25:
            im = Image.blend(congelato, im, (t - t_cambio) / 0.25)
        k_prima, ultimo = k, im
        enc.stdin.write(im.tobytes())
        if i % 150 == 0: print(f'{t:5.1f}/{DUR:.1f}', flush=True)
    enc.stdin.close(); enc.wait()
    mixa(muto)

def mixa(muto):
    SU = P('..', 'strumenti', 'oggetti', 'suoni')
    out = P('media', 'output', 'Reel_trattenuta_sciopero_9x16.mp4')
    effetti = [(SC[i][0], 'timbro.mp3' if SC[i][2] in ('cedolino', 'contatti') else 'riser.mp3') for i in range(1, len(SC))]
    ing = ['-i', muto, '-i', P('media', 'audio', 'voce.mp3'), '-stream_loop', '-1', '-i', f'{SU}/musica.mp3']
    fc = [f'[1:a]atempo={ATEMPO},adelay={int(LEAD*1000)}|{int(LEAD*1000)},apad,atrim=0:{DUR:.2f},asplit=2[v][vs]',
          f'[2:a]atrim=0:{DUR:.2f},volume=0.16,afade=t=out:st={DUR-1.8:.2f}:d=1.8[m]',
          '[m][vs]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=350[md]']
    mix = ['[v]', '[md]']
    for j, (tt, f) in enumerate(effetti):
        ing += ['-i', f'{SU}/{f}']
        st = max(0, tt - (1.4 if f == 'riser.mp3' else 0.0))
        fc.append(f'[{3+j}:a]volume={0.22 if f == "riser.mp3" else 0.30},adelay={int(st*1000)}|{int(st*1000)}[e{j}]'); mix.append(f'[e{j}]')
    fc.append(f'{"".join(mix)}amix=inputs={len(mix)}:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[a]')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', *ing, '-filter_complex', ';'.join(fc), '-map', '0:v', '-map', '[a]',
                    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{DUR:.2f}', out], check=True)
    print(out)

if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'anteprima':
        ts = [float(x) for x in sys.argv[2:] if not x.endswith(".jpg")]
        ims = [fotogramma(t).resize((360, 640)) for t in ts]
        s = Image.new('RGB', (360 * len(ims), 640))
        for i, im in enumerate(ims): s.paste(im, (i * 360, 0))
        s.save(sys.argv[-1] if sys.argv[-1].endswith('.jpg') else '/tmp/claude-0/s/782035574644/scratchpad/ante.jpg')
        print('scene', [(round(a, 2), n) for a, _, n in SC], 'durata', round(DUR, 2))
    elif len(sys.argv) > 1 and sys.argv[1] == 'mixa':
        mixa(P('media', 'output', 'muto.mp4'))
    else:
        rendi()
