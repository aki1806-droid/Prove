"""Piano dei tagli: ogni short è una lista di pezzi (prima parole, ultime parole) cercati nella trascrizione parola per parola.
    python3 piano.py  ->  stampa i tempi trovati e scrive lavoro/piano.json"""
import json, re
P = json.load(open('lavoro/trascrizione.json'))
W = [w for s in P for w in s['words']]
norm = lambda s: re.sub(r"[^\wàèéìòù']", '', s.lower())
NW = [norm(w['w']) for w in W]
def cerca(frase, dopo=0.0):
    f = [norm(x) for x in re.sub(r"(\w)'", r"\1 '", frase).split()]
    for i in range(len(W)):
        if W[i]['s'] >= dopo and NW[i:i + len(f)] == f: return i, i + len(f) - 1
    raise SystemExit(f'non trovato: {frase!r} dopo {dopo}')
def pezzo(inizio, fine, dopo=0.0):
    a, _ = cerca(inizio, dopo); _, b = cerca(fine, W[a]['s'])
    return {'a': a, 'b': b, 's': W[a]['s'], 'e': W[b]['e']}
# correzioni degli errori di Whisper nei sottotitoli
CORR = {'voti.': 'vuoti.', 'estare': 'stare', 'diflesso': 'riflesso', 'silenziosi': 'silenziose', 'infermiera': 'infermiere',
        "l'ottanta": "l'80%", 'giusta.it': 'giusta.it'}
SHORT = {
  'esserci': dict(titolo=('ESSERCI', 'Dal lavoro di infermiere alla scrittura'), sfondi=['mano', 'ascolto', 'mano'], pezzi=[
      ('quando le persone soffrono', 'riempire dei voti.'),
      ('Molte volte vedevo', 'essere presenti.')]),
  'mappe': dict(titolo=('MAPPE SILENZIOSE', 'Come facciamo a non perderci?'), libro=1, sfondi=['mappa', 'silenzio', 'mappa', 'silenzio', 'lettura'], pezzi=[
      ('Mappe silenziose nasce', 'a non perderci?'),
      ('Siamo in un mondo', 'di questo mondo.'),
      ('In mappe silenziose ho provato', 'a rallentare.'),
      ('Una cosa che ho trovato', 'dove ti porta.')]),
  'eredita': dict(titolo=('EREDITÀ INVISIBILI', 'Quello che i figli insegnano'), libro=2, sfondi=['eredita', 'specchi', 'eredita', 'specchi', 'eredita'], pezzi=[
      ('Io sono padre', 'due bambini'),
      ('mi sono accorto mentre', 'vogliono gli altri')]),
  'parola': dict(titolo=('LA PAROLA GIUSTA', 'Non esiste. E a volte va taciuta.'), sfondi=['turno', 'ascolto', 'turno', 'ascolto'], pezzi=[
      ('io sostengo che non esiste', 'la parola giusta'),
      ('per dire che non esiste', 'silenzi sono giusti'),
      ('forse la parola giusta non solo', 'le parole degli altri'),
      ('leggevo una statistica', 'dobbiamo ascoltare')]),
  'consiglio': dict(titolo=('IL CONSIGLIO', 'Leggere. E ascoltare.'), sfondi=['lettura', 'ascolto', 'lettura'], pezzi=[
      ('di leggere di leggere molto', 'aprire la mente'),
      ('persona non debba per forza', 'quello che ci circonda')]),
  'trailer': dict(titolo=('INTERVISTA', 'Achille Pagliaro a Radio StoryTime'), sfondi=['mano', 'ascolto', 'mappa', 'eredita', 'turno', 'lettura'], pezzi=[
      ('quando le persone soffrono', 'essere ascoltate'),
      ('non è tanto importante', 'essere presenti.'),
      ('Come facciamo nel percorrere', 'a non perderci?'),
      ('erano loro che stavano', 'insegnando a me'),
      ('non esiste la parola giusta ma', 'silenzi sono giusti'),
      ("non c'è bisogno di accademia", 'predisposti ad ascoltare')]),
}
if __name__ == '__main__':
    out = {}
    for k, v in SHORT.items():
        ps, dopo = [], 0.0
        for a, b in v['pezzi']:
            p = pezzo(a, b, dopo); ps.append(p); dopo = p['e']
        out[k] = dict(v, pezzi=ps)
        tot = sum(p['e'] - p['s'] for p in ps)
        print(f'{k}: {tot:.1f} s')
        for p in ps: print(f"   {p['s']:6.1f}-{p['e']:6.1f}  {' '.join(w['w'].strip() for w in W[p['a']:p['b'] + 1])[:150]}")
    json.dump(out, open('lavoro/piano.json', 'w'), ensure_ascii=False, indent=1)
