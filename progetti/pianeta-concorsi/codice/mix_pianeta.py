#!/usr/bin/env python3
"""Mix audio di «Il pianeta dei concorsi»: voce «Luca» 1,15x, musica originale ElevenLabs, effetti. Uscita lavoro/audio.wav."""
import os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "codice")); sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
import render_pianeta as R
from mix_kit import mix
tp, SC, D = R.tp, R.SC, R.P.durata

SFX = [("alba", 0.0, 0.5), ("matita", tp("settecentonovantadue") - 0.2, 0.5),
       ("fuoco", SC["s02"] + 0.6, 0.55), ("matita", SC["s02"] + 0.9, 0.45),
       ("ramo", SC["s03"] + 0.1, 0.55), ("oops", tp("Non reggono"), 0.6),
       ("gufi", SC["s04"] + 0.2, 0.45), ("oops", tp("Troppo") + 0.05, 0.6),
       ("ali", SC["s05"] + 0.1, 0.55), ("oops", tp("Ha perso"), 0.6),
       ("vento", SC["s06"] + 0.1, 0.35),
       ("acqua", SC["s07"] + 0.05, 0.55), ("matita", tp("Il corso"), 0.4),
       ("passiacqua", SC["s08"] + 0.1, 0.5), ("matita", tp("Ventiquattro") + 0.5, 0.45), ("matita", tp("ognuno") + 0.5, 0.45),
       ("sassi", tp("un sasso") - 0.1, 0.5),
       ("matita", SC["s09"] + 0.05, 0.4), ("oops", tp("Sbaglia"), 0.4), ("matita", tp("riprova"), 0.4),
       ("grilli", SC["s10"] + 0.1, 0.4), ("gufi", SC["s10"] + 1.4, 0.3),
       ("branco", SC["s11"] + 0.2, 0.45),
       ("accordo", tp("È pronto") - 0.05, 0.5),
       ("matita", SC["s13"] + 0.1, 0.45), ("matita", tp("Settanta") - 0.05, 0.45),
       ("matita", SC["s14"] + 0.05, 0.45), ("accordo", tp("Poche") - 0.1, 0.4)]

if __name__ == "__main__":
    mix(BASE, [(0, D + 0.2, 0, 0, 1.6)], f"if(lt(t,0.8),0.5,if(gt(t,{D - 1.6:.2f}),0.5,0.2))", SFX)
