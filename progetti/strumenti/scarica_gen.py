"""python3 scarica_gen.py <progetto>: scarica img/clip/voce di generazioni.json e la musica HeyGen, leggendo gli indirizzi dalla trascrizione della sessione."""
import json,re,sys,os,glob,urllib.request
from concurrent.futures import ThreadPoolExecutor
d=sys.argv[1].rstrip('/'); g=json.load(open(d+'/generazioni.json')); f=max(glob.glob('/root/.claude/projects/-home-user/*.jsonl'),key=os.path.getmtime)
h=open(f,'rb'); h.seek(0,2); h.seek(max(0,h.tell()-5_000_000)); s=h.read().decode('utf8','ignore').replace('\\u0026','&'); L=[]
for k,e in g.items():
    if not isinstance(e,dict): continue
    for n,j in e.items():
        m=re.search(r'https://heygen-product[^"\\ ]*'+j+r'[^"\\ ]*' if 'musica' in k else r'https://d8j0[^"\\ ]*'+j+r'\.\w{3}',s)
        if not m: print('manca',k,n); continue
        o=d+'/musica/m.mp3' if 'musica' in k else f'{d}/{k}/{n}'+m[0][-4:]
        if not os.path.exists(o): L.append((m[0],o))
with ThreadPoolExecutor(8) as e: list(e.map(lambda x:urllib.request.urlretrieve(*x),L))
print(len(L),'scaricati')
