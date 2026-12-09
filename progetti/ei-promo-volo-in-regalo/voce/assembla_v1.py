# Voce del video 1: taglia ai confini (silenzi tra i blocchi) e allunga le pause come chiede il brief. Solo loudnorm.
import json, subprocess
SIL=[(3.953,4.569),(7.951,8.469),(13.527,14.207),(16.711,17.297),(22.009,22.569),(26.150,26.704),(30.765,30.956),(38.428,38.832)]
GAP=[2.4,1.3,1.6,0.9,1.3,0.9,0.8,0.8]   # pausa totale dopo ogni blocco
END=39.89; HOOK=2.6; CODA=2.6
cuts=[0.0]+[x for s in SIL for x in s]+[END]
segs=[(cuts[2*i],cuts[2*i+1]) for i in range(len(SIL)+1)]
parts=[];t=HOOK;tempi=[]
inp=['-i','voce/v1-grezzo.mp3']; fc=[]
fc.append(f'anullsrc=r=44100:cl=mono,atrim=0:{HOOK}[s0]'); parts.append('[s0]')
for i,(a,b) in enumerate(segs):
    a2=max(0,a-0.04); b2=min(END,b+0.06)
    fc.append(f'[0:a]atrim={a2}:{b2},asetpts=PTS-STARTPTS,aresample=44100,aformat=channel_layouts=mono[v{i}]'); parts.append(f'[v{i}]')
    tempi.append(dict(blocco=i,inizio=round(t,3),fine=round(t+b2-a2,3),sorg=[a2,b2])); t+=b2-a2
    g=(GAP[i]-0.1) if i<len(GAP) else CODA
    fc.append(f'anullsrc=r=44100:cl=mono,atrim=0:{g:.3f}[g{i}]'); parts.append(f'[g{i}]'); t+=g
fc.append(''.join(parts)+f'concat=n={len(parts)}:v=0:a=1,loudnorm=I=-16:TP=-1.5[out]')
subprocess.run(['ffmpeg','-v','error','-y',*inp,'-filter_complex',';'.join(fc),'-map','[out]','-ar','48000','voce/v1-montata.wav'],check=True)
# parole con i tempi nuovi
w=[x for x in json.load(open('voce/v1-parole.json')) if not x['text'].startswith(('<break','time='))]
for x in w:
    for s in tempi:
        if s['sorg'][0]-0.2<=x['start']<=s['sorg'][1]:
            off=s['inizio']-s['sorg'][0]; x['t0']=round(max(x['start'],s['sorg'][0])+off,3); x['t1']=round(x['end']+off,3); x['blocco']=s['blocco']; break
json.dump(dict(totale=round(t,3),blocchi=tempi,parole=w),open('voce/v1-tempi.json','w'),ensure_ascii=False,indent=1)
for s in tempi: print(s['blocco'],s['inizio'],s['fine'])
print('totale',round(t,2))
