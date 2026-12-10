# «Il meteo del concorso» — registro di produzione

Kit di Achille (9/12/2026). Scelte chieste prima di cominciare: voce **«Luca» clonata in HeyGen** (stessa voce del
provino ElevenLabs, eleven_v4 via `create_speech`; copiata anche su Heygen 2), destinatari **provinciale**, animazione
**connettore HeyGen**, Robin: **non programmato**, prima lo guarda Achille.

| passo | cosa | costo |
|---|---|---|
| voce | «Luca» cf500e21bbb4478c9930e18bcc021680, un take con i tempi dei caratteri (`lavoro/voce_heygen.json`), `atempo` 1,15, 0,5 s di respiro prima del blocco 6 | connettore HeyGen |
| clip | 12 × `image_to_video` 1080×1620, 8 s, 24 fps, id in `clip.json`; nessuna rifatta | 257 crediti HeyGen per voci e 36 clip dei tre video (1705 → 1448) |
| musica ed effetti | ElevenLabs eleven_music_v2_5 + eleven_text_to_sound_v3, sessioni in `el_sessioni.txt` | crediti ElevenLabs |

## Montaggio
- Motore comune nuovo: `strumenti-kit/motore_kit.py` (scene, tempi dalla voce, didascalie, transizioni) e `strumenti-kit/mix_kit.py`.
- `tempi.json`: tempi FINALI di scene e didascalie. `codice/render_*.py` disegna, `codice/mix_*.py` fa l'audio (loudnorm −16).
- Volti sempre scoperti: controllati sui fotogrammi di anteprima, scritte spostate dove coprivano.

## Risultato (9/12/2026)
`output/video-meteo-del-concorso-9x16.mp4` (non nel repository): 1080×1920, 30 fps, **63,1 s**, **27,8 MB** (x264 due passate 3,4 Mbit/s), audio −16,0 LUFS, picco −2,2 dB. Mandato ad Achille per la revisione; **non** programmato su Robin.

## Programmazione su Robin

Programmato il 10/12/2026 («Programma tutto»), ore 08:40 Europe/Rome, profilo provinciale.

- Social (Facebook 29022 + 18051, Instagram 18045, TikTok 18053, Telegram 30474 + 30477): post **1306882**, mar 15/12. Etichette AI su Facebook, Instagram e TikTok. Due commenti (altri social + domanda nello stile del post).
- YouTube 18260: post **1306883**, mar 15/12, con l'etichetta «contenuti alterati o sintetici» (contains_synthetic_media).
- Video su Robin: https://d2zf8b1xpl1udp.cloudfront.net/t1bj4oqh2qjfh1saye3pdgz1iny4.mp4
