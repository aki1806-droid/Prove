#!/usr/bin/env python3
"""Mix audio di «L'allenamento»: voce «Luca» 1,15x, musica originale ElevenLabs, effetti. Uscita lavoro/audio.wav."""
import os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "codice")); sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
import render_allenamento as R
from mix_kit import mix
tp, SC, D = R.tp, R.SC, R.P.durata

SFX = [("passi", 0.0, 0.5), ("cassa", 0.45, 0.6), ("cassa", tp("Settecentonovantadue") - 0.1, 0.4),
       ("fogli", SC["s03"] + 0.1, 0.55), ("cassa", tp("Fiato corto") - 0.05, 0.4),
       ("neon", SC["s04"] + 0.1, 0.4), ("cassa", tp("Gambe pesanti") - 0.05, 0.4),
       ("notifiche", SC["s05"] + 0.1, 0.4), ("cassa", tp("Nessuna direzione") - 0.05, 0.4),
       ("battito", SC["s06"] + 0.2, 0.6),
       ("tamburi", SC["s07"] + 0.0, 0.5), ("tamburi", SC["s08"] + 0.0, 0.4),
       ("cronometro", SC["s09"] + 0.2, 0.45), ("cassa", tp("non in gara") - 0.05, 0.45),
       ("scale", SC["s10"] + 0.05, 0.45), ("porta", SC["s11"] - 0.3, 0.4),
       ("tamburi", SC["s11"] + 0.05, 0.35), ("colpo", tp("Pronto") - 0.05, 0.6),
       ("cassa", SC["s13"] + 0.05, 0.4), ("cassa", tp("Settanta") - 0.05, 0.35),
       ("cronometro", SC["s14"] + 0.15, 0.35), ("colpo", tp("Inizia adesso") - 0.05, 0.4)]

if __name__ == "__main__":
    fine = min(62.0, D)
    mix(BASE, [(0, fine, 0, 0, 1.6)], f"if(lt(t,0.6),0.5,if(gt(t,{D - 1.6:.2f}),0.5,0.19))", SFX)
