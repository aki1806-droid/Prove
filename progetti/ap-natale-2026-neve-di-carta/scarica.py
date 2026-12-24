"""Scarica le generazioni Higgsfield di generazioni.json leggendo gli indirizzi dalla trascrizione della sessione (o da file.json gia' salvato)."""
import json,re,glob,os,urllib.request
def coda(f,n=6_000_000):
    h=open(f,'rb'); h.seek(0,2); h.seek(max(0,h.tell()-n)); return h.read().decode('utf8','ignore')
from concurrent.futures import ThreadPoolExecutor
Q=os.path.dirname(os.path.abspath(__file__));P=lambda *a:os.path.join(Q,*a)
g=json.load(open(P('generazioni.json'))); ind=json.load(open(P('file.json'))) if os.path.exists(P('file.json')) else {}
for f in glob.glob('/root/.claude/projects/-home-user/*.jsonl'):
    for u in re.findall(r'https://d8j0ntlcm91z4\.cloudfront\.net/[\w/.-]+?\.(?:mp4|mp3|png|wav)',coda(f)):
        m=re.search(r'_([0-9a-f]{8}-[0-9a-f-]{27})\.',u)
        if m: ind[m[1]]=u
tutti=[(ind[j],P(k,i+'.'+ind[j].rsplit('.',1)[1])) for k,d in g.items() for i,j in d.items() if j in ind]
for k in g: os.makedirs(P(k),exist_ok=True)
json.dump({j:ind[j] for d in g.values() for j in d.values() if j in ind},open(P('file.json'),'w'),indent=0)
def s(x):
    if not os.path.exists(x[1]): urllib.request.urlretrieve(*x)
with ThreadPoolExecutor(8) as e: list(e.map(s,tutti))
print(len(tutti),'file')
