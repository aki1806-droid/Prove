"""Radio Notte, puntate 2-10: montaggio generico, legge copioni.json e SLUG/lavoro/tempi.json (scritto da prepara.py).
python3 monta.py SLUG                        -> SLUG/output/Radio_Notte_NN_Titolo_9x16.mp4
python3 monta.py SLUG anteprima t1 t2 ...    -> SLUG/lavoro/montaggio/anteprima.jpg
Stessa grafica del pilota «Sintonia»: testata RADIO NOTTE con l'ora, sottotitoli col nome di chi parla, didascalie dei
rumori fra parentesi quadre, insegne luminose fatte solo di parole dette nella battuta, chiusura di Achille con i
contatti AOUP. I sottotitoli riportano le battute parola per parola."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../../piloti')
from comune import *

Q = os.path.dirname(os.path.abspath(__file__)) + '/'
SLUG = sys.argv.pop(1)
R = Q + SLUG + '/'
PU = next(p for p in json.load(open(Q + 'copioni.json'))['puntate'] if p['slug'] == SLUG)
TE = json.load(open(R + 'lavoro/tempi.json'))
F = Q + '../../piloti/radio/font/'
DISP = lambda s: ImageFont.truetype(F + 'Tektur-Medium.ttf', s)
CORS = lambda s: ImageFont.truetype(F + 'InstrumentSerif-Italic.ttf', s)
SANS = lambda s: ImageFont.truetype(F + 'WorkSans-Regular.ttf', s)
SANS_B = lambda s: ImageFont.truetype(F + 'WorkSans-Bold.ttf', s)
AMBRA, AMBRA_C, BIANCO, GRIGIO = (255, 172, 56), (255, 214, 150), (246, 242, 234), (178, 186, 200)
VOCI = {'SPEAKER': AMBRA, 'ELSA': (140, 196, 255), 'DARIO': (150, 228, 170)}
T_ACH, DUR = TE['T_ACH'], TE['DUR']
SC = [tuple(s) for s in TE['SC']]
FINE = SC[-1][0]


def a_capo(s, f, larg):
    righe, r = [], ''
    for p in s.split():
        if r and f.getlength(r + ' ' + p) > larg: righe.append(r); r = p
        else: r = (r + ' ' + p).strip()
    return righe + [r]


def riquadro(c, pad=(40, 26), a=200, bordo=None):
    im = Image.new('RGBA', (c.width + 2 * pad[0], c.height + 2 * pad[1]), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), radius=22, fill=(8, 10, 18, a), outline=(bordo + (200,)) if bordo else None, width=3)
    im.alpha_composite(c, pad); return im


def battuta(chi, s):
    col = VOCI[chi]
    righe = [testo(chi, SANS_B(36), col)] + [testo(r, SANS(54), BIANCO) for r in a_capo(s, SANS(54), 880)]
    return riquadro(pila(righe, gap=-6, allinea='l'), bordo=col)


def rumore(s): return testo(f'[ {s} ]', CORS(56), GRIGIO, alone=(0, 0, 0))


def insegna(s, n=120, col=AMBRA, larg=1000):
    while DISP(n).getlength(s) > larg: n -= 4
    return testo(s, DISP(n), col, alone=(120, 50, 0))


def pezzi(s, mx=72):
    """la battuta divisa in frasi, raggruppate fino a mx caratteri: ogni pezzo resta a schermo in proporzione alla lunghezza"""
    fr = [f for f in re.split(r'(?<=[.?!:])\s+', s) if f]; out = []
    for f in fr:
        if out and len(out[-1]) + 1 + len(f) <= mx: out[-1] += ' ' + f
        else: out.append(f)
    return out


fine_sc = lambda k: SC[k][1]
nome = f"Radio_Notte_{PU['n']:02d}_{re.sub(r'[^A-Za-z0-9]+', '_', PU['titolo'].replace('’', '').replace(chr(39), '')).strip('_')}_9x16.mp4"
rv = Reel(R, SC, DUR, T_ACH, nome, musica_db=-24, sfx_db=-22, flash=(255, 190, 110), alone=(255, 200, 140),
          logo=logo_su_carta(180, fondo=(250, 244, 230), bordo=None), logo_pos=lambda t: (W - 200, 14) if t < FINE else None)
el = rv.el
rv.AV = dict(crop='crop=ih:ih:440:0', h=760)     # l'avatar via API esce 1920x1072, quello del connettore 1920x1080

# testata fissa
el(riquadro(pila([testo('RADIO NOTTE', DISP(54), AMBRA), testo(f"{PU['ora']} · la frequenza di chi è sveglio per lavoro", SANS(30), AMBRA_C)], gap=0),
            pad=(30, 16), a=170), 430, 110, 1.7, FINE, ing='scrivi')
# scena 1: ora, nome della radio, titolo
s1 = fine_sc(0)
el(insegna(PU['ora'], 220), 540, 620, 2.0, 4.0, ing='pop')
el(insegna('RADIO NOTTE', 130), 540, 620, 4.0, s1, ing='slam')
el(testo(f"Puntata {PU['n']} · {PU['titolo']}", CORS(70), AMBRA_C, alone=(0, 0, 0)), 540, 760, 4.6, s1, ing='scrivi')

ins = []      # (t, k, immagini) insegne della scena, ognuna resta finché non arriva la successiva
for e in TE['eventi']:
    k = e['scena']
    if e['tipo'] == 'r':
        el(rumore(e['d']), 540, 1340, e['t'] + 0.05, min(e['t'] + e['dur'], fine_sc(k)))
        continue
    if re.match(r'Radio Notte\. (Continua|Fine)\.', e['testo']):
        ins.append((e['t'], k, [(insegna('RADIO NOTTE', 130), 620, 'slam', 0),
                                (testo(e['testo'].split('. ')[1], CORS(110), AMBRA_C, alone=(0, 0, 0)), 780, 'scrivi', 0.7)]))
        continue
    ps = pezzi(e['testo']); tot = sum(len(p) for p in ps); t = e['t']
    for j, p in enumerate(ps):
        d = e['dur'] * len(p) / tot
        el(battuta(e['v'], p), 540, 1560, t, min(t + d + (0.25 if j == len(ps) - 1 else 0), fine_sc(k)), ing='fade'); t += d
    if e.get('i'):
        r = e['i'].split('|')
        ys = [600] if len(r) == 1 else [540, 690]
        ins.append((e['t'] + 0.5, k, [(insegna(x, 118 if len(r) > 1 else 124, AMBRA if j == 0 else AMBRA_C), y, 'slam', 0.6 * j)
                                      for j, (x, y) in enumerate(zip(r, ys))]))
for j, (t, k, ims) in enumerate(ins):
    out = fine_sc(k)
    if j + 1 < len(ins) and ins[j + 1][1] == k: out = min(out, ins[j + 1][0])
    for im, y, ing, dt in ims: el(im, 540, y, t + dt, out, ing=ing)

# chiusura: le parole a schermo compaiono quando Achille le dice (stima in proporzione al testo)
ach, ch = PU['achille'], PU['chiusura']; da = TE['dur_achille']
PAR = json.load(open(Q + 'parole/' + SLUG + '.json')).get('ACHILLE', {}) if os.path.exists(Q + 'parole/' + SLUG + '.json') else {}
quando = lambda frammento: T_ACH + (PAR[frammento] / 1.12 if frammento in PAR else da * ach.lower().index(frammento.lower()) / len(ach))
t_fr = quando(' '.join(ch['frase'][0].split()[:2]))
t_in = max(quando(ch['da']), t_fr + 2.0)
el(insegna('RADIO NOTTE', 64), 300, 110, FINE + 0.1)
el(testo(MOTTO, CORS(40), AMBRA_C, alone=(0, 0, 0)), 330, 190, FINE + 0.3)
el(riquadro(pila([testo(r, CORS(72), BIANCO) for r in ch['frase']], gap=-8), a=170), 540, 420, t_fr, ing='scrivi')
el(insegna(ch['insegna'], 66, larg=990), 540, 620, t_in, ing='slam')


def contatti():
    righe = [testo('CISL FP · Sanità AOUP Padova', DISP(38), AMBRA)]
    for n, t in CONTATTI: righe.append(testo(f'{n}  ·  {t}', SANS(46), BIANCO))
    righe.append(testo(MAIL, SANS_B(46), AMBRA_C))
    return riquadro(pila(righe, gap=4), pad=(44, 28), bordo=AMBRA)
el(contatti(), 540, 900, min(t_in + 1.6, DUR - 3.0), ing='srotola')
el(logo_su_carta(170, fondo=(250, 244, 230), bordo=None), 980, 110, FINE + 0.1)


def fondo_fine():
    M = rv.M
    run('ffmpeg', '-v', 'error', '-y', '-ss', 5, '-i', rv.L + 'clip/1.mp4', '-frames:v', 1, '-vf',
        'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'f1.png')
    b = Image.open(M + 'f1.png').convert('RGB').filter(ImageFilter.GaussianBlur(12))
    Image.blend(b, Image.new('RGB', (W, H), (6, 8, 16)), 0.35).save(M + 'fondo_fine.png')
rv.fondo_fine = fondo_fine

if __name__ == '__main__':
    rv.main(sfx='audio/static.mp3')
