#!/usr/bin/env python3
"""Mix audio di «Il meteo del concorso»: voce «Luca» 1,15x, musica originale ElevenLabs, effetti. Uscita lavoro/audio.wav."""
import os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "codice")); sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
import render_meteo as R
from mix_kit import mix
tp, SC, D = R.tp, R.SC, R.P.durata

SFX = [("blip", 0.1, 0.5), ("swoosh", 0.55, 0.5), ("swoosh", tp("Zona") - 0.1, 0.45), ("contatore", tp("Posti"), 0.35),
       ("blip", SC["s02"] + 0.35, 0.5), ("blip", SC["s02"] + 0.95, 0.45),
       ("fogli", SC["s03"] + 0.1, 0.6), ("swoosh", tp("domenica") - 0.25, 0.5),
       ("tuono", SC["s04"] + 0.85, 0.55), ("sorso", SC["s04"] + 2.0, 0.6), ("swoosh", tp("Visibilità") + 0.05, 0.5),
       ("notifiche", SC["s05"] + 0.3, 0.45), ("sirena", tp("Allerta") - 0.02, 0.45),
       ("vento", SC["s06"] + 0.2, 0.4),
       ("alba", SC["s07"] + 0.05, 0.6),
       ("ding", tp("Ventiquattro") + 1.1, 0.45), ("ding", tp("ognuno") + 0.8, 0.45),
       ("contatore", SC["s09"] + 0.1, 0.35), ("vento", tp("Vento a favore"), 0.35),
       ("grilli", SC["s10"] + 0.1, 0.4), ("sorso", SC["s10"] + 1.6, 0.35),
       ("folla", SC["s11"] + 0.3, 0.4),
       ("fanfara", tp("sereno. Su") - 0.05, 0.45),
       ("swoosh", SC["s13"] + 0.1, 0.45), ("swoosh", tp("Settanta") - 0.05, 0.45),
       ("ding", SC["s14"] + 0.4, 0.45), ("swoosh", tp("linea a te") - 0.2, 0.45)]

if __name__ == "__main__":
    # il brano segue già la struttura del video (sigla, tre guai, piano, schiarita, groove, chiusura)
    mix(BASE, [(0, min(65.0, D + 0.2), 0, 0, 1.2)],
        f"if(lt(t,0.6),0.5,if(gt(t,{D - 1.4:.2f}),0.5,0.2))", SFX)
