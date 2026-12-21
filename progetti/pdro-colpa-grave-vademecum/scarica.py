"""Scarica le generazioni Higgsfield di generazioni.json leggendo gli indirizzi dalla trascrizione della sessione (o da file.json gia' salvato)."""
import json,re,glob,os,urllib.request
from concurrent.futures import ThreadPoolExecutor
Q=os.path.dirname(os.path.abspath(__file__));P=lambda *a:os.path.join(Q,*a)
g=json.load(open(P('generazioni.json'))); ind=json.load(open(P('file.json'))) if os.path.exists(P('file.json')) else {}
for f in glob.glob('/root/.claude/projects/-home-user/*.jsonl'):
    for u in re.findall(r'https://d8j0ntlcm91z4\.cloudfront\.net/[\w/.-]+?\.(?:mp4|mp3|png|wav)',open(f,errors='ignore').read()):
        m=re.search(r'_([0-9a-f]{8}-[0-9a-f-]{27})\.',u)
        if m: ind[m[1]]=u
tutti=[]
for k,d in g.items():
    for i,j in d.items():
        if j not in ind: print('manca',k,i); continue
        ext=ind[j].rsplit('.',1)[1]; c,_,fm=k.partition('_')
        dst={'voce':P('voce',f'r{int(i):02d}.{ext}'),'img':P('img',f'{fm}_{i}.{ext}'),'clip':P('clip',f'{fm}_{i}.{ext}')}[c]
        tutti.append((ind[j],dst))
json.dump({j:ind[j] for d in g.values() for j in d.values() if j in ind},open(P('file.json'),'w'),indent=0)
def s(x):
    if not os.path.exists(x[1]): urllib.request.urlretrieve(*x)
with ThreadPoolExecutor(8) as e: list(e.map(s,tutti))
print(len(tutti),'file')
