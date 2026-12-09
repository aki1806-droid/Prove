#!/usr/bin/env python3
"""Mix audio di «Infermieri: The Game»: voce 1,08x con le pause di tempi.json, chiptune rimontata, effetti 8 bit.
Uscita lavoro/audio.wav. Tempi nel tempo finale."""
import json, os, subprocess
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
L = os.path.join(BASE, "lavoro")
TM = json.load(open(os.path.join(BASE, "tempi.json"))); DUR = TM["durata"]; CUTS = TM["tagli_voce"]
SFX = [("accensione", 0.0, 0.6), ("punti", 1.75, 0.35), ("blip", 3.4, 0.3), ("blip", 5.9, 0.5), ("blip", 6.15, 0.5), ("levelup", 6.5, 0.4),
       ("salto", 7.6, 0.5), ("salto", 8.6, 0.5), ("gameover", 10.18, 0.6),
       ("slurp", 13.9, 0.45), ("powerdown", 15.24, 0.6), ("gameover", 16.22, 0.6),
       ("blop", 17.8, 0.5), ("notifiche", 18.1, 0.3), ("gameover", 19.9, 0.6),
       ("battito", 21.35, 0.6), ("fanfara_pu", 26.0, 0.7), ("monete", 26.1, 0.6),
       ("levelup", 30.15, 0.45), ("punti", 30.2, 0.45), ("punti", 33.42, 0.45),
       ("grilli", 38.0, 0.3), ("slurp", 39.0, 0.35),
       ("joined", 41.9, 0.5), ("joined", 42.2, 0.5), ("joined", 42.5, 0.5), ("joined", 42.8, 0.5),
       ("ruggito", 43.8, 0.6), ("levelup", 45.94, 0.5), ("flip", 46.72, 0.7), ("flip", 49.44, 0.7),
       ("moneta_fessura", 54.2, 0.6), ("blip", 56.16, 0.5), ("crt_off", 61.65, 0.7)]

def run(inp, fc, out):
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "48000", "-ac", "2", out], check=True)

def montaggio(src, pezzi, vol, out):
    n = len(pezzi); fc = [f"[0:a]asplit={n}" + "".join(f"[m{k}]" for k in range(n))]
    for k, (a, b, at, fi, fo) in enumerate(pezzi):
        f = f"[m{k}]atrim={a}:{b},asetpts=PTS-STARTPTS"
        if fi: f += f",afade=t=in:d={fi}"
        if fo: f += f",afade=t=out:st={b-a-fo:.2f}:d={fo}"
        fc.append(f + f",adelay={int(at*1000)+1}:all=1[n{k}]")
    fc.append("".join(f"[n{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={DUR},volume='{vol}':eval=frame[o]")
    run(["-i", src], fc, out)

if __name__ == "__main__":
    # voce: un pezzo per ogni tratto fra due pause
    bordi = [0.0] + [c for c, _ in CUTS]; n = len(bordi)
    fc = [f"[0:a]asplit={n}" + "".join(f"[v{k}]" for k in range(n))]
    ritardo = 0.0
    for k in range(n):
        if k > 0: ritardo += CUTS[k-1][1]
        tr = f"atrim={bordi[k]}" + (f":{bordi[k+1]}" if k + 1 < n else "")
        fc.append(f"[v{k}]{tr},asetpts=PTS-STARTPTS,adelay={int((bordi[k] + ritardo)*1000)+1}:all=1[w{k}]")
    fc.append("".join(f"[w{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={DUR}[o]")
    run(["-i", f"{L}/voce_t.wav"], fc, f"{L}/mix_voce.wav")
    # musica: sigla e platform fino alla scena 6 (si abbassa), poi dalla fanfara (29 s del brano) alla fine
    montaggio(f"{L}/musica.mp3", [(0.6, 22.2, 0, 0, 0.8), (29.0, 65.0, 25.9, 0.1, 0)],
              "if(lt(t,0.5),0.45,if(between(t,21.3,25.9),0.07,if(gt(t,61.1),0.45,0.19)))", f"{L}/mix_musica.wav")
    inp, fc = [], []
    for i, (nome, t, v) in enumerate(SFX):
        inp += ["-i", f"{L}/sfx/{nome}.mp3"]; fc.append(f"[{i}:a]volume={v},adelay={int(t*1000)+1}:all=1[s{i}]")
    fc.append("".join(f"[s{i}]" for i in range(len(SFX))) + f"amix=inputs={len(SFX)}:normalize=0:duration=longest,apad=whole_dur={DUR},volume=0.55[o]")
    run(inp, fc, f"{L}/mix_fx.wav")
    run(["-i", f"{L}/mix_voce.wav", "-i", f"{L}/mix_musica.wav", "-i", f"{L}/mix_fx.wav"],
        [f"[0:a][1:a][2:a]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},loudnorm=I=-16:TP=-1.5:LRA=11[o]"], f"{L}/audio.wav")
    print("ok")
