import json,re,sys,base64,urllib.request,concurrent.futures as cf
md=open(sys.argv[1]).read(); out=sys.argv[2]; model=sys.argv[3]
stile=re.search(r'## STILE.*?```\n(.*?)```',md,re.S).group(1).strip()
items=re.findall(r'### (e11\w)\.jpg.*?```\n(.*?)```',md,re.S)
def go(it):
    n,p=it
    body=json.dumps({"model":model,"prompt":stile+"\n\n"+p.strip(),"size":"1536x1024","quality":"high","n":1}).encode()
    r=urllib.request.Request("https://api.openai.com/v1/images/generations",body,{"Content-Type":"application/json"})
    try: d=json.load(urllib.request.urlopen(r,timeout=300))
    except urllib.error.HTTPError as e: return n,e.read().decode()[:400]
    open(f"{out}/{n}.png","wb").write(base64.b64decode(d["data"][0]["b64_json"])); return n,"ok"
with cf.ThreadPoolExecutor(3) as ex:
    for r in ex.map(go,items): print(*r,flush=True)
