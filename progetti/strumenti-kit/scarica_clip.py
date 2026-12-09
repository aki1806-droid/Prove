"""Scarica le clip Heygen 2 di un progetto leggendo i video_url dal transcript: python3 scarica_clip.py progetto"""
import json, glob, re, subprocess, sys, os
p = sys.argv[1]; ids = json.load(open(f'{p}/clip.json'))
url = {}
for f in glob.glob('/root/.claude/projects/*/*.jsonl'):
    for l in open(f):
        for m in re.finditer(r'\\?"video_id\\?":\\?"([0-9a-f]{32})\\?".{0,200}?\\?"video_url\\?":\\?"(https://resource2\.heygen\.ai/[^"\\]+\.mp4)', l):
            url[m.group(1)] = m.group(2)
os.makedirs(f'{p}/lavoro/clip', exist_ok=True)
for n, v in ids.items():
    out = f'{p}/lavoro/clip/{n}.mp4'
    subprocess.run(['curl', '-sS', '-o', out, url[v]], check=True)
    d = f'{p}/lavoro/clip/{n}'; os.makedirs(d, exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', out, '-q:v', '3', f'{d}/%04d.jpg'], check=True)
    print(n, len(os.listdir(d)))
