"""Scarica dal transcript gli audio ElevenLabs per session_id: python3 scarica_el.py dir sess=nome ..."""
import json, glob, re, subprocess, sys
d = sys.argv[1]; want = dict(a.split('=') for a in sys.argv[2:])
url = {}
for p in glob.glob('/root/.claude/projects/*/*.jsonl'):
    for l in open(p):
        if 'content_generation' not in l: continue
        for m in re.finditer(r'content_generation/([A-Za-z0-9]+)/([A-Za-z0-9]+)/content\.mp3\?Expires=(\d+)&KeyName=assets-cdn-key-1&Signature=([A-Za-z0-9_\-=%]+)', l.replace('\\u0026', '&')):
            s = m.group(1)
            if s in want: url[s] = m.group(0)
for s, n in want.items():
    u = 'https://elevenlabsusercontent.com/database/workspace/42ad1d6601b14957b60e12df5f5ba63d/' + url[s]
    subprocess.run(['curl', '-sS', '-o', f'{d}/{n}.mp3', u]); print(n, 'ok')
