"""PUT dei file a Higgsfield: gli URL firmati si leggono dalla trascrizione, mai stampati."""
import re,subprocess,sys,glob
T=max(glob.glob('/root/.claude/projects/-home-user/88c49a3c*.jsonl'));t=open(T,errors='ignore').read()
for a in sys.argv[1:]:
    mid,f=a.split('=')
    u=re.findall(r'https://upload\.higgsfield\.ai/[^"\\\' ]*'+mid+r'[^"\\\' ]*X-Amz-Signature=[0-9a-f]{64}',t)[-1]
    print(f,subprocess.run(['curl','-s','-o','/dev/null','-w','%{http_code}','-X','PUT','-H','Content-Type: image/png','--data-binary','@'+f,u],capture_output=True,text=True).stdout)
