#!/usr/bin/env python3
"""
Monta «Un anno al tavolo» (versione dicembre 2026).

    python3 monta2.py

Legge parte-1/2/3.json e, in lavoro/:
  p1..p3/grezzo.mp3   le tre tracce di ElevenLabs
  p1..p3/parole.json  i tempi parola per parola (Scribe), da cui si ricavano i confini
  scene/sNN/          i fotogrammi dell'entrata scritti da scene2.mjs
  musica.mp3          il tappeto musicale
Scrive un-anno-al-tavolo.mp4 accanto a questo file.

Voce: stessi tagli e stesso filtro dei mini video (../mini/monta.py).
Scena: entrata animata, poi l'ultimo fotogramma con una spinta lenta in avanti.
Audio: voce a -16 LUFS, musica sotto, un colpo sordo quando cade il timbro e un
soffio all'apertura dei capitoli.
"""
import json, os, sys, wave
from concurrent.futures import ThreadPoolExecutor
import numpy as np

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "mini"))
from monta import allinea, silenzi, pezzi, sottotitolo, durata, sh, tempo_ass, FILTRO, CODA, FPS  # noqa: E402

LAV = os.path.join(QUI, "lavoro")
ZOOM = 0.035          # spinta in avanti sull'immagine ferma
TIMBRO = 1.15         # secondi dall'inizio della scena in cui cade il timbro
SR = 48000


def tagli_parte(n, blocchi):
    lav = os.path.join(LAV, f"p{n}")
    grezzo = os.path.join(lav, "grezzo.mp3")
    tot = durata(grezzo)
    tagli = allinea(blocchi, json.load(open(os.path.join(lav, "parole.json"))), tot)
    sil = silenzi(grezzo, 0.12)
    for i in range(1, len(tagli) - 1):
        vicini = [((a + b) / 2, b - a) for a, b in sil if abs((a + b) / 2 - tagli[i]) < 0.9]
        if vicini:
            m = max(vicini, key=lambda x: x[1] - abs(x[0] - tagli[i]) * 0.5)
            tagli[i] = m[0]
        else:
            print(f"  ATTENZIONE parte {n} taglio {i} a {tagli[i]:.2f} s: nessun silenzio vicino")
    return grezzo, tagli


def voce(b, grezzo, a, z):
    w = os.path.join(LAV, "blocchi", b["id"] + ".wav")
    sh("ffmpeg", "-y", "-ss", f"{a:.3f}", "-to", f"{z:.3f}", "-i", grezzo,
       "-af", FILTRO + f",apad=pad_dur={CODA}", "-ar", str(SR), "-ac", "2", w)
    return durata(w)


def scena(b, dur):
    d = os.path.join(LAV, "scene", b["id"])
    fr = sorted(f for f in os.listdir(d) if f.endswith(".png"))
    out = os.path.join(LAV, "clip", b["id"] + ".mp4")
    fermi = max(1, round(dur * FPS) - len(fr))
    if os.path.exists(out) and os.path.getmtime(out) > os.path.getmtime(os.path.join(d, fr[-1])):
        return out          # gia' fatta, e i fotogrammi non sono cambiati
    sh("ffmpeg", "-y", "-framerate", str(FPS), "-i", os.path.join(d, "f%04d.png"),
       "-loop", "1", "-framerate", str(FPS), "-i", os.path.join(d, fr[-1]),
       "-filter_complex",
       f"[1:v]scale=3840:2160:flags=lanczos,zoompan=z='1+{ZOOM}*on/{fermi}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
       f":d={fermi}:s=1920x1080:fps={FPS},trim=end_frame={fermi},setpts=PTS-STARTPTS[z];"
       f"[0:v]scale=1920:1080[e];[e][z]concat=n=2:v=1:a=0,format=yuv420p[v]",
       "-map", "[v]", "-r", str(FPS), "-c:v", "libx264", "-crf", "16", "-preset", "veryfast", out)
    return out


def effetti(eventi, tot):
    """Una traccia sola con i colpi dei timbri e i soffi dei capitoli."""
    rng = np.random.default_rng(7)
    x = np.zeros(int((tot + 1) * SR), dtype=np.float32)
    t = np.arange(int(0.45 * SR)) / SR
    colpo = np.sin(2 * np.pi * (95 * t - 55 * t * t)) * np.exp(-t / 0.07) * 0.55
    nw = int(0.8 * SR)
    r = rng.standard_normal(nw + 400)
    r = np.convolve(r, np.ones(400) / 400, mode="valid")[:nw]
    soffio = r / np.abs(r).max() * np.sin(np.pi * np.arange(nw) / nw) ** 2 * 0.22
    for tipo, quando in eventi:
        s = colpo if tipo == "colpo" else soffio
        i = int(quando * SR)
        x[i:i + len(s)] += s[:len(x) - i]
    p = os.path.join(LAV, "effetti.wav")
    with wave.open(p, "w") as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(SR)
        f.writeframes((np.clip(x, -1, 1) * 32767).astype(np.int16).tobytes())
    return p


def main():
    for d in ("blocchi", "clip"):
        os.makedirs(os.path.join(LAV, d), exist_ok=True)
    lavori, blocchi = [], []
    for n in (1, 2, 3):
        bl = json.load(open(os.path.join(QUI, f"parte-{n}.json")))
        grezzo, tagli = tagli_parte(n, bl)
        for i, b in enumerate(bl):
            lavori.append((b, grezzo, tagli[i], tagli[i + 1]))
        blocchi += bl
    with ThreadPoolExecutor(8) as ex:
        dur = list(ex.map(lambda a: voce(*a), lavori))
    with ThreadPoolExecutor(4) as ex:
        clip = list(ex.map(lambda a: scena(*a), zip(blocchi, dur)))
    # la durata vera di ogni scena e' quella del video, a fotogrammi interi
    dur = [max(round(d * FPS), 62) / FPS for d in dur]
    tot = sum(dur)

    righe, eventi, t0 = [], [], 0.0
    for b, d in zip(blocchi, dur):
        sc = b["scena"]
        if sc["tipo"] == "capitolo":
            eventi.append(("soffio", t0 + 0.05))
        if sc["tipo"] == "accordo" or sc.get("timbro"):
            eventi.append(("colpo", t0 + TIMBRO))
        parl = d - CODA
        pz = pezzi(sottotitolo(b["testo"]), 62)
        tc = sum(len(p) for p in pz) or 1
        t = t0
        for p in pz:
            dt = parl * len(p) / tc
            righe.append((t, t + dt, p)); t += dt
        t0 += d
    ass = os.path.join(LAV, "sottotitoli.ass")
    with open(ass, "w") as f:
        f.write("[Script Info]\nScriptType: v4.00+\nPlayResX: 1920\nPlayResY: 1080\n\n[V4+ Styles]\n"
                "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
                "Style: S,Inter SemiBold,46,&H00FFFFFF,&H00FFFFFF,&H00101A14,&H80000000,0,0,0,0,100,100,0,0,3,10,0,2,200,200,44,1\n\n"
                "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
        for a, z, p in righe:
            f.write(f"Dialogue: 0,{tempo_ass(a)},{tempo_ass(z)},S,,0,0,0,,{p}\n")

    lista = os.path.join(LAV, "lista.txt")
    open(lista, "w").write("".join(f"file '{c}'\n" for c in clip))
    alista = os.path.join(LAV, "alista.txt")
    open(alista, "w").write("".join(f"file '{os.path.join(LAV, 'blocchi', b['id'] + '.wav')}'\n" for b in blocchi))
    sh("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", alista, "-c:a", "pcm_s16le", os.path.join(LAV, "voce.wav"))
    fx = effetti(eventi, tot)
    finale = os.path.join(QUI, "un-anno-al-tavolo.mp4")
    sfuma = tot - 3.0
    sh("ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-i", os.path.join(LAV, "voce.wav"),
       "-stream_loop", "-1", "-i", os.path.join(LAV, "musica.mp3"), "-i", fx,
       "-filter_complex",
       f"[0:v]subtitles={ass}:fontsdir=/usr/share/fonts,fade=t=in:st=0:d=0.5,fade=t=out:st={tot-0.6:.2f}:d=0.6[v];"
       f"[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,aresample={SR}[vo];"
       f"[2:a]loudnorm=I=-31:TP=-6:LRA=7,aresample={SR},afade=t=in:d=1.5,afade=t=out:st={sfuma:.2f}:d=3[mu];"
       f"[3:a]aresample={SR},volume=0.5,pan=stereo|c0=c0|c1=c0[fx];"
       f"[vo][mu][fx]amix=inputs=3:normalize=0:duration=first,alimiter=limit=0.89[a]",
       "-map", "[v]", "-map", "[a]", "-t", f"{tot:.3f}",
       "-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p",
       "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", finale)
    json.dump({"durate": dur, "totale": tot, "eventi": eventi}, open(os.path.join(LAV, "durate.json"), "w"))
    print(f"un-anno-al-tavolo.mp4: {tot:.1f} s ({int(tot//60)}'{int(tot%60):02d}\"), {len(blocchi)} scene")


if __name__ == "__main__":
    main()
