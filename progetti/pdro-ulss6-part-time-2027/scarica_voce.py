import json,glob,re,urllib.request
def coda(f,n=6_000_000):
    h=open(f,'rb'); h.seek(0,2); h.seek(max(0,h.tell()-n)); return h.read().decode('utf8','ignore')
t=coda(glob.glob('/root/.claude/projects/-home-user/88c49a3c*.jsonl')[0])
u=[x for x in re.findall(r'https://elevenlabsusercontent\.com/[^"\\ ]*PMFPhvbZ86zH0L6uFOu5/content\.mp3\?Expires[^"\\ ]*',t)][-1]
urllib.request.urlretrieve(u,'voce/achille.mp3')
W=[];s=t.replace('\\"','"')
for m in re.finditer(r'"words":\[\{"text"',s):
    try: W=json.JSONDecoder().raw_decode(s[m.start()+8:m.start()+60000])[0]
    except ValueError: continue
W=[(w['text'],w['start'],w['end']) for w in W if not w['text'].startswith('[')]
json.dump(W,open('parole.json','w'),ensure_ascii=False); print(len(W),W[0],W[-1])
