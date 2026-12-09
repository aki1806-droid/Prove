# «Infermieri: The Game» — registro di produzione

Kit di Achille (9/12/2026), richiesta: «Anima entrambi come l'ultimo» (stessa pipeline di `lucia-simpatica`, versione animata).
Voce **ElevenLabs diretto**, destinatari **provinciale**, animazione **Heygen 2**; Robin: **non programmato**.

| passo | cosa | costo |
|---|---|---|
| voce | Luca Ward, eleven_v4, un take; `atempo` **1,08** (a 1,15 era 54,7 s, troppo di corsa) → 58,23 s | ElevenLabs |
| musica | chiptune eleven_music_v2_5, 65 s, strumentale (whisper: nessuna voce) | 900 crediti EL |
| effetti | 16 nuovi 8 bit + grilli, notifiche, slurp da Lucia | ~270 crediti EL |
| clip | 12 × Heygen 2 heygen-video-1 1080p, id in `clip.json`; la 11 a schermo vuoto per scriverci dentro | vedi Ricetta (118 crediti per entrambi) |

## Montaggio
- `tempi.json`: pause inserite (`tagli_voce`: secondo del grezzo accelerato, pausa): +0,8 dopo «infermiere», +0,5 dopo
  ogni GAME OVER, +0,4 prima di «Power-up», +0,4 dopo «Premi start»; durata 62,5 s.
- `codice/render_game.py`: pixel netti (nearest neighbor), Press Start 2P in multipli di 8 con ombra netta di 4 px,
  scanline ~7% e vignettatura, accensione e spegnimento CRT, HUD (cuori e SCORE), testi a macchina da scrivere,
  GAME OVER rosso con desaturazione e scossa, POWER-UP con flash di 2 fotogrammi e monete, contatori 24/430,
  boss con barra, carte pixel che si girano dentro lo schermo del cabinato, QR, PREMI START lampeggiante.
  ▶ ♥ ✓ non esistono nel font: disegnati come sprite. Passaggi a mosaico di pixel.
- `codice/mix_game.py`: voce rimontata da `tempi.json`, musica abbassata sulla scena 6 e ripresa dalla fanfara (29 s), 34 effetti, loudnorm −16.

## Risultato (9/12/2026)
`output/video-the-game-9x16.mp4` (non nel repository): 1080×1920, 30 fps, **62,5 s**, **24,5 MB**, audio −16,6 LUFS,
picco −1,4 dB. Mandato ad Achille.

## Programmazione su Robin (9/12/2026)
- Social: post **1306583**, sabato 12/12 alle 8:40, su FB 29022 + 18051, IG 18045, TikTok 18053 e Telegram 30474 + 30477; etichetta IA, due commenti.
- YouTube 18260: post **1306585**, lunedì 14/12 alle 8:40, senza etichetta sintetica perché è un cartone.
