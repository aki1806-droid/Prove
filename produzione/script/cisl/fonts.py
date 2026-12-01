import re, subprocess, base64
UA='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36'
url='https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,400..900&family=Inter:wght@400;500;600;700;800&family=Fraunces:ital,wght@1,600&display=swap'
css=subprocess.run(['curl','-sS','-A',UA,url],capture_output=True,text=True).stdout
out=[]
for block in re.findall(r'/\*\s*([a-z-]+)\s*\*/\s*(@font-face\s*{[^}]*})',css):
    sub,b=block
    if sub not in ('latin','latin-ext'): continue
    u=re.search(r'url\((https[^)]+)\)',b).group(1)
    data=subprocess.run(['curl','-sS',u],capture_output=True).stdout
    b=b.replace(u,'data:font/woff2;base64,'+base64.b64encode(data).decode())
    out.append(b)
open('fonts.css','w').write('\n'.join(out)); print(len(out),'facce', sum(len(x) for x in out)//1024,'KB')
