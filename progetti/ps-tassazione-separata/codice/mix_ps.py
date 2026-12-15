#!/usr/bin/env python3
"""Voce Luca + effetti sintetici (bip del monitor, colpo del timbro). Niente musica. Scrive lavoro/audio.wav."""
import subprocess, numpy as np, wave
SR = 48000; DUR = 105.0
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', 'voce/voce_v4b.wav', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
v = np.frombuffer(raw, np.float32)
out = np.zeros(int(DUR * SR), np.float32); out[:len(v)] += v[:len(out)]
def bip(t, f=1000, d=0.12, g=0.12):
    n = int(d * SR); x = np.arange(n) / SR; s = np.sin(2 * np.pi * f * x) * np.exp(-x * 18) * g
    i = int(t * SR); out[i:i + n] += s[:len(out) - i]
def colpo(t, g=0.5):
    n = int(0.5 * SR); x = np.arange(n) / SR
    s = (np.sin(2 * np.pi * 60 * x) * np.exp(-x * 9) + np.random.default_rng(1).normal(0, 1, n) * np.exp(-x * 40) * 0.4) * g
    i = int(t * SR); out[i:i + n] += s
for t in (0.35, 1.2, 2.05): bip(t, 880)          # monitor in codice rosso
for t in (2.9, 3.6): bip(t, 1320, g=0.08)       # battito «buona notizia»
colpo(27.12)                                     # timbro RAGIONE
for t in (62.86, 63.72, 67.04, 68.0): bip(t, 1500, 0.06, 0.05)   # voci del cedolino
out = np.clip(out, -1, 1)
st = np.repeat((out * 32767).astype(np.int16)[:, None], 2, 1)
with wave.open('lavoro/audio_grezzo.wav', 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(st.tobytes())
subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', 'lavoro/audio_grezzo.wav', '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-ar', str(SR), 'lavoro/audio.wav'], check=True)
