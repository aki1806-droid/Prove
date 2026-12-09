#!/usr/bin/env python3
"""Mix audio di «Per chi lo fai»: voce «Luca» 1,15x, musica originale ElevenLabs, effetti. Uscita lavoro/audio.wav."""
import os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "codice")); sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
import render_perchi as R
from mix_kit import mix
tp, SC, D = R.tp, R.SC, R.P.durata

SFX = [("caffettiera", 0.1, 0.4), ("cucchiaino", SC["s02"] + 0.4, 0.45),
       ("bus", SC["s03"] + 0.1, 0.4), ("reparto", SC["s04"] + 0.1, 0.4), ("cucina", SC["s05"] + 0.1, 0.35),
       ("pioggia", SC["s06"] + 0.0, 0.45), ("pioggia", SC["s06"] + 2.2, 0.3),
       ("matita", SC["s08"] + 0.2, 0.5), ("tazza", SC["s09"] + 0.3, 0.45),
       ("citta", SC["s10"] - 0.1, 0.4), ("risate", SC["s11"] + 0.2, 0.35),
       ("porta", SC["s12"] + 0.1, 0.4)]

if __name__ == "__main__":
    fine = min(63.0, D)
    mix(BASE, [(0, fine, 0, 0, 2.0)], f"if(lt(t,0.8),0.5,if(gt(t,{D - 2.0:.2f}),0.5,0.19))", SFX)
