"""Scrive REGISTRO.md di una puntata dell'Avvento.  python3 registro_puntata.py NN asset_id"""
import glob, os, subprocess, sys
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
n, a = sys.argv[1], sys.argv[2]; d = glob.glob(f'{P}/pdro-avvento-{n}-*')[0]
v = glob.glob(f'{d}/PDRO_*.mp4')[0]
du = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
g = int(n)
open(f'{d}/REGISTRO.md', 'w').write(f"""# Avvento {n} – «La lanterna di Jack», puntata del {g} dicembre

Solo AOUP · 9:16 · {du:.1f} s · uscita prevista il {g} dicembre alle 7:00, con la scheda finestra del giorno come storia.

- **Voce narrante**: Luca Ward (tVdVcJPudubxmTmAw4tE), eleven_v4, ElevenLabs diretto, una passata, atempo 1,12.
- **Chiusura**: Achille, voce «Achille nuovo 1» (KerPEYZvLEWNATg4AARX) + avatar Heygen 2 maglione crema
  (29605ba211d24a55bccc96c39cb2d8b4), webm, in basso a destra, senza cornice.
- **Immagini**: clip Heygen 2 image_to_video dalle grafiche del pacchetto (camera fissa), neve in sovrimpressione.
  Strumenti: `strumenti/avvento/clip_puntata.py`, `neve_sopra.sh`, `monta_puntate.sh`; id delle clip in `audio/sessioni.txt`.
- **Suoni**: musica della serie (carillon), porticina, campanellino, soffio della fiamma, clic.
- **Contatti**: cisl.fp@aopd.veneto.it nella scheda finale e nel TESTO_POST; «Storia di fantasia» nel post.
- **Asset HeyGen (account 1)**: {a} – https://resource2.heygen.ai/video/{a}/original.mp4
- **Robin**: da programmare dopo l'OK di Achille (7:00 puntata, 7:05 storia della finestra; Facebook 29022 + 18051; due commenti).
""")
print(os.path.basename(d), f'{du:.1f}')
