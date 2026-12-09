#!/usr/bin/env python3
"""Mix audio comune dei video-kit: voce HeyGen accelerata (con le pause di tempi.json), musica, effetti.
Uso da un mix_*.py di progetto:  mix(base, musica_pezzi, vol_musica, sfx, vol_fx=0.55)
  musica_pezzi: (inizio, fine, quando, fade_in, fade_out) sul file lavoro/audio/musica.mp3
  sfx: (nome, istante_finale, volume) con i file lavoro/audio/<nome>.mp3
Uscita lavoro/audio.wav, normalizzata a -16 LUFS."""
import json, os, subprocess

def run(inp, fc, out):
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "48000", "-ac", "2", out], check=True)

def mix(base, musica_pezzi, vol_musica, sfx, vol_fx=0.55, vol_voce=1.0):
    L = os.path.join(base, "lavoro"); TM = json.load(open(os.path.join(base, "tempi.json"))); DUR = TM["durata"]
    at, rit = TM["atempo"], TM["ritardo"]
    # voce: accelerata, tagliata nei punti di pausa, ogni pezzo ritardato del suo scarto
    tagli = TM["tagli_voce"]; punti = [0.0] + [c for c, _ in tagli]; extra = [0.0]
    for _, s in tagli: extra.append(extra[-1] + s)
    n = len(punti); fc = [f"[0:a]atempo={at},asplit={n}" + "".join(f"[v{k}]" for k in range(n))]
    for k in range(n):
        a = punti[k] / at; b = punti[k+1] / at if k + 1 < n else None
        tr = f"atrim={a:.3f}" + (f":{b:.3f}" if b else "")
        fc.append(f"[v{k}]{tr},asetpts=PTS-STARTPTS,adelay={int((rit + a + extra[k]) * 1000) + 1}:all=1[w{k}]")
    fc.append("".join(f"[w{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,volume={vol_voce},apad=whole_dur={DUR}[o]")
    run(["-i", f"{L}/voce_heygen.wav"], fc, f"{L}/mix_voce.wav")
    # musica rimontata
    m = len(musica_pezzi); fc = [f"[0:a]asplit={m}" + "".join(f"[m{k}]" for k in range(m))]
    for k, (a, b, q, fi, fo) in enumerate(musica_pezzi):
        f = f"[m{k}]atrim={a}:{b},asetpts=PTS-STARTPTS"
        if fi: f += f",afade=t=in:d={fi}"
        if fo: f += f",afade=t=out:st={b-a-fo:.2f}:d={fo}"
        fc.append(f + f",adelay={int(q*1000)+1}:all=1[n{k}]")
    fc.append("".join(f"[n{k}]" for k in range(m)) + f"amix=inputs={m}:normalize=0:duration=longest,apad=whole_dur={DUR},volume='{vol_musica}':eval=frame[o]")
    run(["-i", f"{L}/audio/musica.mp3"], fc, f"{L}/mix_musica.wav")
    # effetti
    inp, fc = [], []
    for i, (nm, t, v) in enumerate(sfx):
        inp += ["-i", f"{L}/audio/{nm}.mp3"]; fc.append(f"[{i}:a]volume={v},adelay={int(max(0, t)*1000)+1}:all=1[s{i}]")
    fc.append("".join(f"[s{i}]" for i in range(len(sfx))) + f"amix=inputs={len(sfx)}:normalize=0:duration=longest,apad=whole_dur={DUR},volume={vol_fx}[o]")
    run(inp, fc, f"{L}/mix_fx.wav")
    run(["-i", f"{L}/mix_voce.wav", "-i", f"{L}/mix_musica.wav", "-i", f"{L}/mix_fx.wav"],
        [f"[0:a][1:a][2:a]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},loudnorm=I=-16:TP=-1.5:LRA=11[o]"], f"{L}/audio.wav")
    print("audio ok", DUR)
