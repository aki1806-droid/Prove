#!/usr/bin/env python3
"""Mix audio di «Il conto alla rovescia»: voce «Luca» 1,15x, musica originale ElevenLabs, effetti. Uscita lavoro/audio.wav."""
import os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "codice")); sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
import render_conto as R
from mix_kit import mix
tp, SC, D = R.tp, R.SC, R.P.durata

SFX = [("tictac", 0.0, 0.55), ("battito", 1.2, 0.45), ("respiro", SC["s02"] + 0.2, 0.45),
       ("fogli", SC["s03"] + 0.1, 0.45), ("penna", tp("La mattina") + 0.3, 0.4),
       ("caffe", SC["s04"] + 0.1, 0.4), ("vibrazioni", SC["s05"] + 0.1, 0.4),
       ("piano", SC["s06"] + 0.2, 0.5), ("penna", SC["s08"] + 0.2, 0.45), ("battito", SC["s08"] + 1.2, 0.35),
       ("cronometro", SC["s09"] + 0.2, 0.45), ("vento", SC["s10"] + 0.0, 0.4),
       ("tictac", SC["s12"] + 0.0, 0.45), ("ultimo", tp("tu sarai") - 0.45, 0.6)]

if __name__ == "__main__":
    fine = min(60.0, D)
    mix(BASE, [(0, fine, 0, 0, 1.6)], f"if(lt(t,0.6),0.5,if(gt(t,{D - 1.6:.2f}),0.5,0.19))", SFX)
