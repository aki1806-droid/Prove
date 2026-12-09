#!/usr/bin/env python3
"""Mix audio di «La ricetta del concorso»: voce 1,15x con 1 s di pausa dopo «È la ricetta», musica rimontata, effetti.
Uscita lavoro/audio.wav. Tempi nel tempo finale (tempi.json)."""
import subprocess, os
L = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "lavoro")
DUR = 66.7
SFX = [("applauso", 0.4, 0.35), ("ooh", 8.3, 0.6),
       ("bollore", 10.75, 0.45), ("fogli", 11.6, 0.45), ("timbro", 14.7, 0.9),
       ("tazzine", 18.25, 0.45), ("russare", 20.0, 0.55), ("timbro", 20.1, 0.9),
       ("frullatore", 21.3, 0.4), ("boom", 24.25, 0.8), ("timbro", 24.34, 0.9), ("trombone", 24.9, 0.45),
       ("sospiro", 25.9, 0.6), ("coro", 28.75, 0.55), ("arpa", 28.9, 0.45),
       ("matita", 33.4, 0.5), ("ding", 35.7, 0.45), ("ding", 36.85, 0.45), ("ding", 39.15, 0.45), ("ding", 40.45, 0.45),
       ("timer", 41.4, 0.3), ("grilli", 42.15, 0.3), ("slurp", 43.0, 0.5), ("risate", 45.45, 0.45),
       ("fanfara", 48.1, 0.45), ("applauso", 48.6, 0.35), ("campanello", 51.1, 0.6), ("campanello", 53.95, 0.6),
       ("applauso", 60.0, 0.4), ("coro", 63.8, 0.4)]

def run(inp, fc, out):
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inp + ["-filter_complex", ";".join(fc), "-map", "[o]", "-ar", "48000", "-ac", "2", out], check=True)

def montaggio(src, pezzi, vol, out):
    """pezzi: (inizio, fine, quando, fade_in, fade_out)"""
    n = len(pezzi); fc = [f"[0:a]asplit={n}" + "".join(f"[m{k}]" for k in range(n))]
    for k, (a, b, at, fi, fo) in enumerate(pezzi):
        f = f"[m{k}]atrim={a}:{b},asetpts=PTS-STARTPTS"
        if fi: f += f",afade=t=in:d={fi}"
        if fo: f += f",afade=t=out:st={b-a-fo:.2f}:d={fo}"
        fc.append(f + f",adelay={int(at*1000)+1}:all=1[n{k}]")
    fc.append("".join(f"[n{k}]" for k in range(n)) + f"amix=inputs={n}:normalize=0:duration=longest,apad=whole_dur={DUR},volume='{vol}':eval=frame[o]")
    run(["-i", src], fc, out)

if __name__ == "__main__":
    # voce: due pezzi
    fc = ["[0:a]asplit=2[va][vb]",
          "[va]atrim=0:27.6,asetpts=PTS-STARTPTS[v0]",
          "[vb]atrim=27.6,asetpts=PTS-STARTPTS,adelay=28601:all=1[v1]",
          f"[v0][v1]amix=inputs=2:normalize=0:duration=longest,apad=whole_dur={DUR}[o]"]
    run(["-i", f"{L}/voce_t.wav"], fc, f"{L}/mix_voce.wav")
    # musica: sigla e scherzo fino alla scena 6 (si spegne), poi riprende dalla ripartenza del brano (36 s) e chiude col finale
    montaggio(f"{L}/musica.mp3", [(0, 25.7, 0, 0, 0.6), (36.0, 58.3, 28.6, 0.15, 0.3), (52.4, 68.5, 50.6, 0.3, 0)],
              "if(lt(t,0.3),0.5,if(gt(t,65.6),0.55,0.2))", f"{L}/mix_musica.wav")
    inp, fc = [], []
    for i, (n, t, v) in enumerate(SFX):
        inp += ["-i", f"{L}/sfx/{n}.mp3"]; fc.append(f"[{i}:a]volume={v},adelay={int(t*1000)+1}:all=1[s{i}]")
    fc.append("".join(f"[s{i}]" for i in range(len(SFX))) + f"amix=inputs={len(SFX)}:normalize=0:duration=longest,apad=whole_dur={DUR},volume=0.55[o]")
    run(inp, fc, f"{L}/mix_fx.wav")
    run(["-i", f"{L}/mix_voce.wav", "-i", f"{L}/mix_musica.wav", "-i", f"{L}/mix_fx.wav"],
        [f"[0:a][1:a][2:a]amix=inputs=3:normalize=0:duration=longest,atrim=0:{DUR},loudnorm=I=-16:TP=-1.5:LRA=11[o]"], f"{L}/audio.wav")
    print("ok")
