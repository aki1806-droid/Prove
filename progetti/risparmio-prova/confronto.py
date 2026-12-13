#!/usr/bin/env python3
"""Confronto alla cieca: stesse clip, lettere A-F a caso, griglia 3x2 in loop e foglio di fotogrammi.
La chiave (lettera -> strada) va in chiave.json e NON si mostra ad Achille finché non ha scelto."""
import json, os, random, subprocess

QUI = os.path.dirname(os.path.abspath(__file__))
CLIP = os.path.join(QUI, "clip")
FILE = ["seedance", "grok", "magi", "heygen1", "heygen2", "eleven"]
presenti = [f for f in FILE if os.path.exists(os.path.join(CLIP, f + ".mp4"))]
random.seed(1312)
random.shuffle(presenti)
lettere = "ABCDEF"
chiave = {lettere[i]: f for i, f in enumerate(presenti)}
json.dump(chiave, open(os.path.join(QUI, "chiave.json"), "w"), indent=1)

W, H = 360, 640
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
ins, filt = [], []
for i, (l, f) in enumerate(chiave.items()):
    ins += ["-stream_loop", "1", "-i", os.path.join(CLIP, f + ".mp4")]
    filt.append(f"[{i}:v]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},fps=25,trim=0:10,setpts=PTS-STARTPTS,"
                f"drawtext=fontfile={FONT}:text='{l}':fontsize=64:fontcolor=white:borderw=4:bordercolor=black:x=20:y=16[v{i}]")
n = len(chiave)
lay = "|".join(f"{(k % 3) * W}_{(k // 3) * H}" for k in range(n))
filt.append("".join(f"[v{i}]" for i in range(n)) + f"xstack=inputs={n}:layout={lay}:fill=black[out]")
subprocess.run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", ";".join(filt), "-map", "[out]",
                "-c:v", "libx264", "-crf", "20", "-pix_fmt", "yuv420p", "-an", os.path.join(QUI, "confronto_cieco.mp4")], check=True)

# foglio: per ogni clip 4 fotogrammi (0,5 - 1,7 - 3 - 4,6 s) in riga
righe = []
for i, (l, f) in enumerate(chiave.items()):
    out = os.path.join(QUI, f"_riga{l}.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", os.path.join(CLIP, f + ".mp4"), "-vf",
                    f"select='eq(n\\,12)+eq(n\\,42)+eq(n\\,75)+eq(n\\,115)',scale=270:480:force_original_aspect_ratio=increase,crop=270:480,"
                    f"drawtext=fontfile={FONT}:text='{l}':fontsize=48:fontcolor=white:borderw=4:bordercolor=black:x=12:y=8,tile=4x1",
                    "-frames:v", "1", "-fps_mode", "vfr", out], check=True)
    righe.append(out)
subprocess.run(["ffmpeg", "-y", "-v", "error", *sum([["-i", r] for r in righe], []), "-filter_complex",
                "".join(f"[{i}:v]" for i in range(len(righe))) + f"vstack=inputs={len(righe)}",
                os.path.join(QUI, "foglio_cieco.jpg")], check=True)
for r in righe:
    os.remove(r)
print("lettere:", " ".join(chiave))
