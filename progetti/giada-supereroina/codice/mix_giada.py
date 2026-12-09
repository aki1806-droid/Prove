#!/usr/bin/env python3
"""Mix audio di «Giada: le origini di un'eroina»: voce «Luca» 1,15x, musica originale ElevenLabs, effetti. Uscita lavoro/audio.wav."""
import os, sys
BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(BASE, "codice")); sys.path.insert(0, os.path.join(BASE, "..", "strumenti-kit"))
import render_giada as R
from mix_kit import mix
tp, SC, D = R.tp, R.SC, R.P.durata

SFX = [("grancassa", 0.0, 0.55), ("pagina", 1.85, 0.6), ("pagina", tp("settecentonovantadue") - 0.2, 0.35),
       ("grancassa", SC["s02"] + 0.05, 0.5),
       ("ruggito", SC["s03"] + 0.05, 0.5), ("pow", SC["s03"] + 0.3, 0.45), ("timbro", tp("Sconfitta", 0), 0.6),
       ("orologio", SC["s04"] + 0.05, 0.4), ("sorso", tp("armata") + 0.25, 0.55), ("timbro", tp("Sconfitta", 1), 0.6),
       ("notifiche", SC["s05"] + 0.05, 0.45), ("timbro", tp("Sconfitta", 2), 0.6),
       ("pioggia", SC["s06"] + 0.05, 0.45), ("pioggia", SC["s06"] + 2.6, 0.35),
       ("coro", SC["s07"] + 0.0, 0.5),
       ("pagineding", tp("Ventiquattro") + 0.6, 0.45), ("pagineding", tp("ognuno") + 0.5, 0.45),
       ("pow", tp("Ogni errore"), 0.4), ("colpi", tp("un colpo") - 0.05, 0.45), ("pow", tp("messo a segno"), 0.4),
       ("citta", SC["s10"] + 0.1, 0.4),
       ("fanfara", SC["s11"] + 0.1, 0.45),
       ("battito", SC["s12"] + 0.1, 0.55), ("grancassa", tp("E lei") - 0.02, 0.5),
       ("pagina", SC["s13"] + 0.05, 0.4), ("pagina", tp("Settanta") - 0.05, 0.4),
       ("pagina", SC["s14"] + 0.05, 0.5), ("pow", tp("Il prossimo") - 0.1, 0.35), ("pagina", D - 0.75, 0.6)]

if __name__ == "__main__":
    fine = min(60.0, D + 0.2)
    mix(BASE, [(0, fine, 0, 0, 1.4)], f"if(lt(t,0.6),0.5,if(gt(t,{D - 1.4:.2f}),0.5,0.2))", SFX)
