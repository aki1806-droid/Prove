# «La ricetta del concorso» — registro di produzione

Kit di Achille (9/12/2026), richiesta: «Anima entrambi come l'ultimo» (stessa pipeline di `lucia-simpatica`, versione animata).
Scelte valide da Lucia: voce **ElevenLabs diretto**, destinatari **provinciale**, animazione **Heygen 2**; Robin: **non programmato**, prima lo guarda Achille.

| passo | cosa | costo |
|---|---|---|
| voce | Luca Ward `tVdVcJPudubxmTmAw4tE`, eleven_v4, un take; `atempo` 1,15 → 64,64 s | ElevenLabs |
| musica | eleven_music_v2_5, 70 s, strumentale (whisper: nessuna voce) | 900 crediti EL |
| effetti | 15 nuovi (eleven_text_to_sound_v3, ~17 crediti l'uno) + 7 ripresi da Lucia | ~255 crediti EL |
| clip | 12 × Heygen 2 `image_to_video` heygen-video-1 1080p (1080×1620, 24 fps), id in `clip.json`; nessuna rifatta | 118 crediti Heygen 2 per le 24 clip dei due video (223 → 105) |

## Montaggio
- `tempi.json`: tempi FINALI; 1,0 s di pausa inserita dopo «È la ricetta» (27,6 s del grezzo accelerato), durata 66,7 s.
- `codice/render_ricetta.py` (motore derivato da Lucia): stop-motion a 12 posizioni al secondo con tremolio di 1–2 px
  (anche le clip girano a 12 fps), cartellini crema con bordo tratteggiato verde acqua (Poppins Bold), timbri pomodoro
  2→1 in 4 fotogrammi con scossa di 8 px, passaggi a «macchia di plastilina», lista della spesa con spunte e contatori
  24/430, menù prezzi affiancati, QR che pulsa, coriandoli di plastilina, sipario finale.
- Volti di Rita sempre scoperti: lista e prezzi in alto, inquadratura spostata verso il basso.
- `codice/mix_ricetta.py`: voce in due pezzi; musica che si spegne sulla scena 6 («Non è colpa della cuoca») e riparte
  dalla ripresa del brano (36 s) + finale; 30 effetti; loudnorm −16.
- Allineamento verificato con whisper sul mix della voce.

## Risultato (9/12/2026)
`output/video-ricetta-del-concorso-9x16.mp4` (non nel repository): 1080×1920, 30 fps, **66,7 s**, **26,0 MB**
(x264 a due passate a 3 Mbit/s, `strumenti-kit/codifica.sh`), audio −16,3 LUFS, picco −1,5 dB. Mandato ad Achille.

## Programmazione su Robin (9/12/2026)
- Social: post **1306582**, venerdì 11/12 alle 8:40, su FB 29022 + 18051, IG 18045, TikTok 18053 e Telegram 30474 + 30477; etichetta IA, due commenti.
- YouTube 18260: post **1306584**, domenica 13/12 alle 8:40 (il 12/12 YouTube era pieno), senza etichetta sintetica perché è un cartone.
