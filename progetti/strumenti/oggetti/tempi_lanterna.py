"""«La lanterna di Jack» (Avvento 00): cambi di frame sulle parole, clic e porticina, musica ferma nella scena 5.
    python3 tempi_lanterna.py <cartella progetto>"""
import glob, json, sys
D = sys.argv[1]; AT = 1.12
w = json.load(open(f'{D}/audio/parole_grezzo.json'))['words']
par = [[t for t in open(f).read().split() if any(c.isalnum() for c in t)] for f in sorted(glob.glob(f'{D}/voce_testi/*_narratore.txt'))]
inizi, k = [], 0
for p in par:
    inizi.append(k); k += len(p)


def at(scena, parola, n=1):
    a = inizi[scena - 1]; b = inizi[scena] if scena < len(inizi) else len(w)
    hit = [x for x in w[a:b] if x['text'].strip('.,:;?!…').lower().startswith(parola.lower())][n - 1]
    return round((hit['start'] - w[a]['start']) / AT + 0.2, 2)


B = json.load(open(f'{D}/blocchi.json'))
cut = {1: [0, at(1, 'Ventiquattro') - 0.1], 2: [0, at(2, 'dentro') - 0.2], 3: [0, at(3, 'Marta') - 0.1, at(3, 'Jack') - 0.1],
       4: [0, at(4, 'Dodicesima') - 0.1, at(4, 'Diciottesima') - 0.1], 5: [0, at(5, 'lanterna') - 0.3],
       6: [0, at(6, 'Luca') - 0.1, at(6, 'Jack', 1) - 0.1], 7: [0, at(7, 'Ventiquattro') - 0.1], 8: [0, at(8, 'Noi') - 0.1]}
for s in B['scene']:
    if s['scena'] in cut:
        s['tagli'] = cut[s['scena']]
json.dump(B, open(f'{D}/blocchi.json', 'w'), ensure_ascii=False, indent=1)
ev = [['clic', 'S01', cut[1][1], 0.7], ['porticina', 'S03', cut[3][1], 0.7],
      ['clic', 'S04', 0.05, 0.7], ['clic', 'S04', cut[4][1], 0.7], ['clic', 'S04', cut[4][2], 0.7],
      ['clic', 'S06', cut[6][1], 0.5], ['clic', 'S07', cut[7][1], 0.7], ['clic', 'S08', cut[8][1], 0.5]]
json.dump(ev, open(f'{D}/suoni/eventi.json', 'w'))
tm = {x['id']: x for x in json.load(open(f'{D}/audio/tempi.json'))}
print(tm.get('S05'))
json.dump([['S05', -0.2, 9.0]], open(f'{D}/suoni/silenzio.json', 'w'))
print('tagli', cut); print('eventi', ev)
