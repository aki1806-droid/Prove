import json,re,subprocess,sys
B={x['id']:x['text'] for x in json.load(open('blocchi.json'))}
# blocco: testo della prima parte
SP={'s03':"Partiamo dal numero. Sette euro.",
    's04':"Nel frattempo è cambiato tutto. Il caffè, il panino, il pranzo al bar sotto l'ufficio.",
    's09':"La proposta porta la firma del deputato Silvio Giovine, di Fratelli d'Italia.",
    's20':"E in alcuni comparti la distanza è ancora più grande."}
def ff(*a): return subprocess.run(['ffmpeg',*a],capture_output=True,text=True).stderr
def dur(p): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],capture_output=True,text=True).stdout)
out={}
for b,prima in SP.items():
    assert B[b].startswith(prima)
    p=f'mp3u/{b}.mp3'; D=dur(p)
    nat=json.load(open('durate_nat.json'))[b]
    e=ff('-i',p,'-af','silencedetect=noise=-45dB:d=0.08','-f','null','-')
    s=[(float(a),float(c)) for a,c in zip(re.findall(r'silence_start: ([\d.]+)',e),re.findall(r'silence_end: ([\d.]+)',e))]
    att=len(prima)/len(B[b])*nat
    cand=[x for x in s if x[1]<nat-0.3]
    best=min(cand,key=lambda x:abs((x[0]+x[1])/2-att))
    t=round((best[0]+best[1])/2,3)
    ff('-y','-i',p,'-t',str(t),'-c:a','libmp3lame','-b:a','128k','-ar','44100','-ac','1',f'mp3u/{b}a.mp3')
    ff('-y','-ss',str(t),'-i',p,'-c:a','libmp3lame','-b:a','128k','-ar','44100','-ac','1',f'mp3u/{b}b.mp3')
    out[b]={'taglio':t,'atteso':round(att,2),'silenzi':[(round(a,2),round(c,2)) for a,c in s],'a':round(dur(f'mp3u/{b}a.mp3'),2),'b':round(dur(f'mp3u/{b}b.mp3'),2)}
    print(b,out[b])
json.dump(out,open('spezzati.json','w'),indent=1)
