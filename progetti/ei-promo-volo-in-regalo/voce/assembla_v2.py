# Voce del video 2: taglia ai confini (silenzi tra i blocchi) e allunga le pause come chiede il brief. Solo loudnorm.
import json, subprocess
SIL=[(2.861,3.180),(5.350,5.811),(11.003,11.419),(15.648,15.982),(20.964,21.338),(25.605,25.989),(30.313,30.619),(38.606,38.961)]
GAP=[0.9,1.3,1.3,1.5,1.6,1.2,0.9,1.0]   # pausa totale dopo ogni blocco: 1,3 prima delle citazioni, 1,5 il silenzio della scena 4, 1,6 entra il piano
END=42.35; HOOK=2.2; CODA=2.0
cuts=[0.0]+[x for s in SIL for x in s]+[END]
segs=[(cuts[2*i],cuts[2*i+1]) for i in range(len(SIL)+1)]
parts=[];t=HOOK;tempi=[]
inp=['-i','voce/v2-grezzo.mp3']; fc=[]
fc.append(f'anullsrc=r=44100:cl=mono,atrim=0:{HOOK}[s0]'); parts.append('[s0]')
for i,(a,b) in enumerate(segs):
    a2=max(0,a-0.04); b2=min(END,b+0.06)
    fc.append(f'[0:a]atrim={a2}:{b2},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono[v{i}]'); parts.append(f'[v{i}]')
    tempi.append(dict(blocco=i,inizio=round(t,3),fine=round(t+b2-a2,3),sorg=[a2,b2])); t+=b2-a2
    g=(GAP[i]-0.1) if i<len(GAP) else CODA
    fc.append(f'anullsrc=r=44100:cl=mono,atrim=0:{g:.3f}[g{i}]'); parts.append(f'[g{i}]'); t+=g
fc.append(''.join(parts)+f'concat=n={len(parts)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[out]')
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(fc),'-map','[out]','-ar','48000','voce/v2-montata.wav'],check=True)
# parole con i tempi nuovi
w=[x for x in json.load(open('voce/v2-parole.json')) if not x['text'].startswith(('<break','time='))]
for x in w:
    for s in tempi:
        if s['sorg'][0]-0.2<=x['start']<=s['sorg'][1]:
            off=s['inizio']-s['sorg'][0]; x['t0']=round(max(x['start'],s['sorg'][0])+off,3); x['t1']=round(x['end']+off,3); x['blocco']=s['blocco']; break
json.dump(dict(totale=round(t,3),blocchi=tempi,parole=w),open('voce/v2-tempi.json','w'),ensure_ascii=False,indent=1)
for s in tempi: print(s['blocco'],s['inizio'],s['fine'])
print('totale',round(t,2))
