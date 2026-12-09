#!/usr/bin/env python3
"""Mix audio di «I 5 metodi infallibili»: voce (1,15x, con due pause), musica rimontata, effetti. Uscita lavoro/audio.wav"""
import subprocess, os
L = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lavoro")
DUR = 82.4
SFX = [("braam",0.0,0.9),("boing",4.25,0.7)] + [("pop",6.6+i*0.13,0.5) for i in range(5)] + [
 ("starnuto",12.4,0.6),("timbro",17.1,0.9),("slurp",19.9,0.6),("ronzio",21.6,0.35),("timbro",23.5,0.9),
 ("notifiche",26.5,0.45),("timbro",30.5,0.9),("arpa",32.0,0.5),("timbro",36.6,0.9),("ukulele",37.6,0.5),
 ("timbro",40.25,1.0),("graffio",41.72,0.8),("timbro",46.24,0.9),("coro",46.24,0.55),
 ("contatore",49.84,0.45),("contatore",52.26,0.45),("grilli",55.8,0.35),("miao",58.3,0.6),("applauso",59.55,0.45),
 ("coro",64.3,0.6),("pop",67.43,0.6),("pop",70.08,0.6),("pop",74.5,0.5),("pop",75.3,0.5),("pop",76.5,0.5),("accordo",80.6,0.6)]
def run(inp, fc, out):
    subprocess.run(["ffmpeg","-y","-v","error"]+inp+["-filter_complex",";".join(fc),"-map","[o]","-ar","48000","-ac","2",out], check=True)
# voce in tre pezzi
fc = ["[0:a]asplit=3[va][vb][vc]"]
for k,(a,b,at) in enumerate([(0,41.72,0),(41.72,64.93,42.52),(64.93,None,67.33)]):
    tr = f"atrim={a}" + (f":{b}" if b else "")
    fc.append(f"[v{'abc'[k]}]{tr},asetpts=PTS-STARTPTS,adelay={int(at*1000)+1}:all=1[v{k}]")
fc.append(f"[v0][v1][v2]amix=inputs=3:normalize=0:duration=longest,apad=whole_dur={DUR}[o]")
run(["-i", f"{L}/voce_t.wav"], fc, f"{L}/mix_voce.wav")
# musica rimontata: intro, pizzicato fino allo stop, groove dopo la svolta
fc = ["[0:a]asplit=3[ma][mb][mc]"]
for k,(a,b,at,fi,fo) in enumerate([(0,3.65,0,0,0.3),(10.08,47.5,4.3,0.5,0.15),(51.28,91.0,42.5,0.2,0)]):
    f = f"[m{'abc'[k]}]atrim={a}:{b},asetpts=PTS-STARTPTS"
    if fi: f += f",afade=t=in:d={fi}"
    if fo: f += f",afade=t=out:st={b-a-fo:.2f}:d={fo}"
    fc.append(f + f",adelay={int(at*1000)+1}:all=1[m{k}]")
fc.append(f"[m0][m1][m2]amix=inputs=3:normalize=0:duration=longest,apad=whole_dur={DUR},volume='if(between(t,62.9,67.2),0.55,if(lt(t,1.2),0.6,0.2))':eval=frame[o]")
run(["-i", f"{L}/musica.mp3"], fc, f"{L}/mix_musica.wav")
inp, fc = [], []
for i,(n,t,v) in enumerate(SFX):
    inp += ["-i", f"{L}/sfx/{n}.mp3"]
    fc.append(f"[{i}:a]volume={v},adelay={int(t*1000)+1}:all=1[s{i}]")
fc.append("".join(f"[s{i}]" for i in range(len(SFX))) + f"amix=inputs={len(SFX)}:normalize=0:duration=longest,apad=whole_dur={DUR},volume=0.55[o]")
run(inp, fc, f"{L}/mix_fx.wav")
run(["-i",f"{L}/mix_voce.wav","-i",f"{L}/mix_musica.wav","-i",f"{L}/mix_fx.wav"],
    [f"[0:a][1:a][2:a]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},loudnorm=I=-16:TP=-1.5:LRA=11[o]"], f"{L}/audio.wav")
print("ok")
