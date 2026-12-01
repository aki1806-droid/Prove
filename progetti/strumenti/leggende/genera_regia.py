"""Regia automatica di una puntata delle «Leggende di corsia» dal copione e dai tempi delle parole (audio/parole.json):
scritte chiave sulle frasi brevi di ogni scena, tavola delle differenze sulle frasi della scena 6, suoni sui cambi.
    python3 genera_regia.py <progetto> <n>     -> grafica/ep.json, grafica/regia.json"""
import json, os, re, sys
D = os.path.abspath(sys.argv[1]); N = sys.argv[2]
QUI = os.path.dirname(os.path.abspath(__file__)); PR = os.path.dirname(os.path.dirname(QUI))
C = {e['n']: e for e in json.load(open(f'{PR}/pdro-leggende-di-corsia/copioni.json'))}[N]
PROD = json.load(open(f'{PR}/pdro-leggende-di-corsia/produzione.json'))['ep'][N]
P = json.load(open(f'{D}/audio/parole.json'))
os.makedirs(f'{D}/grafica', exist_ok=True)
json.dump({'n': N, 'titolo': C['titolo'], 'fonte': C['fonte'], 'romano': PROD['romano'], 'off': 0.8},
          open(f'{D}/grafica/ep.json', 'w'), ensure_ascii=False)

# indice delle parole: le parole del copione sono in P nello stesso ordine
k = 0; scene = []
for s in C['scene']:
    frasi = [f for f in re.split(r'(?<=[.!?])\s+', s.strip()) if f]
    fr = []
    for f in frasi:
        n = len(f.split()); fr.append({'testo': f, 'i0': k, 'i1': k + n - 1}); k += n
    scene.append(fr)
assert k == len(P), (k, len(P))
a = lambda i: P[i]['a']; b = lambda i: P[i]['b']
bordi = [a(sc[0]['i0']) for sc in scene[1:]]


DEBOLI = {'il', 'lo', 'la', 'i', 'gli', 'le', 'un', 'una', 'uno', 'di', 'a', 'da', 'in', 'con', 'su', 'per', 'tra', 'fra', 'e', 'o',
          'che', 'del', 'della', 'dei', 'delle', 'al', 'alla', 'ai', 'nel', 'nella', 'sul', 'sulla', 'non', 'si', 'ci', 'ti', 'mi', 'lo', 'chi', 'è', 'ha', 'sono', 'era'}


def righe(testo, i0):
    """una, due o tre righe bilanciate (al massimo 19 caratteri), mai una parola debole a fine riga;
    ogni riga ha l'ancora della sua prima parola"""
    w = testo.split(); n = len(w); best = None
    import itertools
    for nr in (1, 2, 3):
        for tagli in itertools.combinations(range(1, n), nr - 1):
            pezzi = [w[x:y] for x, y in zip((0,) + tagli, tagli + (n,))]
            L = [len(' '.join(p)) for p in pezzi]
            if max(L) > 19:
                continue
            costo = max(L) + 8 * nr + sum(8 for p in pezzi[:-1] if p[-1].lower().strip(',:;') in DEBOLI)
            if best is None or costo < best[0]:
                best = (costo, tagli, pezzi)
    if best is None:
        return [[testo, 'a', round(a(i0), 3)]] * 9   # troppo lunga: scartata dal chiamante
    out = []; pos = 0
    for p in best[2]:
        out.append([' '.join(p), 'p', round(a(i0 + pos), 3)]); pos += len(p)
    out[-1][1] = 'a'
    return out


EL = [{'k': 'testata'}, {'k': 'braci', 'n': 45, 'alto': 0.9}]
fine_titolo = 6.2
EL.append({'k': 'titolo', 't': 0.4, 'fino': fine_titolo})
ultimo = fine_titolo + 0.3; scritte = 0
for si, sc in enumerate(scene[:5]):
    fine_scena = bordi[si] - 0.25
    prese = 0
    for f in sc:
        n = len(f['testo'].split())
        if n > 7 or n < 2:
            continue
        t0, t1 = a(f['i0']), b(f['i1'])
        if t0 < ultimo + 0.5 or t1 > fine_scena + 0.3:
            continue
        rr = righe(f['testo'], f['i0'])
        if len(rr) > 3 or max(len(r[0]) for r in rr) > 22:
            continue
        size = 92 if max(len(r[0]) for r in rr) <= 17 else 80
        EL.append({'k': 'parola', 't': round(t0, 3), 'fino': round(min(t1 + 0.35, fine_scena), 3), 'size': size,
                   'y': 1500 if len(rr) < 3 else 1440, 'righe': rr})
        ultimo = t1 + 0.35; prese += 1; scritte += 1
        if prese == 2:
            break

# tavola: dopo «Ecco la differenza.» le frasi a coppie (lui / noi)
s6 = scene[5][1:]
tt = [a(f['i0']) for f in s6[:6]]
while len(tt) < 6:
    tt.append((tt[-1] if tt else bordi[4] + 1.5) + 1.3)
dif = {'t': [round(x, 3) for x in tt]}
ult = s6[-1]['testo'] if s6 else ''
if len(ult) <= 14 and len(ult.split()) <= 3:
    dif['finale'] = ult; dif['finale_t'] = round(a(s6[-1]['i0']), 3)

suoni = [['boom', 0.25, 0.55], ['vento', 0.0, 0.32]]
for j, x in enumerate(bordi[:4]):
    suoni.append(['whoosh', round(x - 0.4, 3), 0.4])
suoni += [['drone', round(bordi[2] - 0.3, 3), 0.5], ['vento', round(bordi[2], 3), 0.26], ['boom', round(bordi[3] - 0.2, 3), 0.45]]
for e in EL:
    if e['k'] == 'parola':
        suoni.append(['scintilla' if len(suoni) % 2 else 'pagina', round(e['t'] - 0.08, 3), 0.32])
for x in dif['t']:
    suoni.append(['colpo', round(x, 3), 0.33])
suoni.append(['boom', round(dif.get('finale_t', P[-1]['a']), 3), 0.55])

coda = max(1.4, round(dif['t'][-1] - P[-1]['b'] + 2.2, 2))   # l'ultima casella resta almeno due secondi
R = {'bordi': [round(x, 3) for x in bordi], 'coda_racconto': coda, 'coda_achille': 1.6, 'racconto': EL,
     'differenze': dif, 'chiusura': PROD['chiusura'], 'suoni': suoni}
json.dump(R, open(f'{D}/grafica/regia.json', 'w'), ensure_ascii=False, indent=1)
print(os.path.basename(D), 'scritte', scritte, 'finale', dif.get('finale'), 'bordi', R['bordi'])
