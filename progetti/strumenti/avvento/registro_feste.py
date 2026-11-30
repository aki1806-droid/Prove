"""REGISTRO.md di una storia delle Feste.  python3 registro_feste.py NN asset_id [post_id]"""
import glob, os, subprocess, sys
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
n, a = sys.argv[1], sys.argv[2]; post = sys.argv[3] if len(sys.argv) > 3 else None
d = glob.glob(f'{P}/pdro-feste-{n}-*')[0]; v = glob.glob(f'{d}/PDRO_*.mp4')[0]; k = int(n)
du = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', v], capture_output=True, text=True).stdout)
clip = [l.split()[1] for l in open(f'{d}/audio/sessioni.txt') if l.startswith('clip ')]
rob = (f'post {post} il {17 + k} dicembre alle 18:30 su YouTube 18260, TikTok 18053, Instagram reel 18045, Facebook 29022 + 18051, '
       'con i due commenti.') if post else 'da programmare il {} dicembre alle 18:30.'.format(17 + k)
open(f'{d}/REGISTRO.md', 'w').write(f"""# Feste {n} – {os.path.basename(v)[:-4].replace('_', ' ')}

Solo AOUP · 9:16 · {du:.1f} s · uscita il {17 + k} dicembre alle 18:30 (calendario: `robin/CALENDARIO-FESTE-2026.md`).

- **Voce narrante**: Luca Ward (tVdVcJPudubxmTmAw4tE), eleven_v4, ElevenLabs diretto (scelta di Achille del 30/11: il
  narratore è sempre Luca Ward, al posto della «Voce calda 40» del pacchetto), una passata, atempo 1,12.
- **Chiusura**: Achille, voce «Achille nuovo 1» + avatar Heygen 2 maglione crema (29605ba211d24a55bccc96c39cb2d8b4), webm,
  senza cornice (il pacchetto indicava «Aki with a lapel microphone», che su Heygen 2 non c'è).
- **Immagini**: grafiche del pacchetto con lento avvicinamento; animate con Heygen 2 image_to_video a camera fissa:
  {', '.join(clip) or 'nessuna'} (testata e scritte restano ferme sopra la clip). Strumenti: `strumenti/avvento/feste_clip.py`,
  `monta_feste.sh`.
- **Suoni**: musica della serie, campanellino in apertura e in chiusura.
- **Contatti**: cisl.fp@aopd.veneto.it; «Storia di fantasia» nel post.
- **Asset HeyGen (account 1)**: {a} – https://resource2.heygen.ai/video/{a}/original.mp4
- **Robin**: {rob}
""")
print(os.path.basename(d), f'{du:.1f}')
