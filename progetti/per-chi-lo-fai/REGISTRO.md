# «Per chi lo fai» — registro di produzione

Kit di Achille (9/12/2026). Scelte chieste prima di cominciare: voce **«Luca»** su HeyGen, destinatari
**provinciale**, accesso HeyGen **chiave API** (portafoglio a parte dello stesso account), Robin: **non programmato**,
prima lo guarda Achille.

| passo | cosa | costo |
|---|---|---|
| voce | «Luca» cf500e21bbb4478c9930e18bcc021680 via `POST /v3/voices/speech` (elevenlabs, eleven_v4, it) con `strumenti-kit/heygen_api.py voce`; i tempi arrivano **per parola**, non per carattere: `strumenti-kit/voce_api.py` li porta nel formato di `voce_heygen.json`. `atempo` 1,15, 0,5 s di respiro prima del blocco 6 (il corso) | portafoglio API: $0,43 per le tre voci |
| clip | 12 × heygen-video-1 `image_to_video` 8 s 1080p (1080×1620, 24 fps) con `strumenti-kit/anima_api.py` (prompt in `prompt_clip.json`, asset in `asset.json`, video in `clip.json`); nessuna rifatta | $0,60 a clip: $7,20 a video, $21,60 per i tre. Portafoglio API **$23,93 → $1,90** |
| musica | ElevenLabs eleven_music_v2_5 (900 crediti); le impostazioni riportano «Instrumental: Off» anche se il prompt chiede solo strumentale: da ascoltare | crediti ElevenLabs |
| effetti | 11 × eleven_text_to_sound_v3 (17 crediti l'uno); sessioni in `el_sessioni.txt` | crediti ElevenLabs |

## Montaggio
- Motore comune `strumenti-kit/motore_kit.py` + `mix_kit.py`, più il nuovo `strumenti-kit/cinema_kit.py` (titoli da trailer con
  spaziatura che si allarga e corpo che si adatta da solo a 990 px, grana di pellicola, fughe di luce, barre di velocità, bande
  nere, taglio a nero di 4 fotogrammi fra i tre momenti difficili).
- `tempi.json`: tempi finali. `codice/render_*.py` disegna, `codice/mix_*.py` fa l'audio (loudnorm −16).
- Volti sempre scoperti: controllati su un foglio dei fotogrammi 1/96/190 di ogni clip e sulle anteprime; le scritte stanno
  sopra o sotto il viso a seconda della clip.

## Stile
Dramma intimo: titoli piccoli in Lora Italic bianco caldo (font copiato dal kit di Pianeta: il kit ha solo Inter), solo dissolvenze. Le cifre «in Inter sottile» del brief sono in Lora Regular, perché un Inter sottile non c'è. Prezzi con la dicitura dello storyboard «+ delega speciale una tantum».

## Risultato (9/12/2026)
`output/video-per-chi-lo-fai-9x16.mp4`: 1080×1920, 30 fps, **62,5 s**, **26,9 MB** (due passate 3,3 Mbit/s), −15,6 LUFS, picco −1,3 dB. Non nel repository. Mandato ad Achille per la revisione; **non** programmato su Robin.

## Programmazione su Robin

Programmato il 10/12/2026 («Programma tutto»), ore 08:40 Europe/Rome, profilo provinciale.

- Social (Facebook 29022 + 18051, Instagram 18045, TikTok 18053, Telegram 30474 + 30477): post **1306892**, sab 19/12. Etichette AI su Facebook, Instagram e TikTok. Due commenti (altri social + domanda nello stile del post).
- YouTube 18260: post **1306893**, sab 19/12, con l'etichetta «contenuti alterati o sintetici» (contains_synthetic_media).
- Video su Robin: https://d2zf8b1xpl1udp.cloudfront.net/vwf3tao9j2mgcihnz8pf7f7rv8m8.mp4
