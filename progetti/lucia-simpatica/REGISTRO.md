# Lucia — «I 5 metodi infallibili (che non funzionano)»

Video promozionale del corso di preparazione al concorso infermieri (Azienda Zero, 792 posti), CISL FP Padova Rovigo.
Kit di partenza: `kit/Kit-video-Lucia-variante-simpatica/` (brief, copione approvato, storyboard 14 scene; immagini e
asset non nel repository).

## Scelte di Achille (9/12/2026)
- Voce: **ElevenLabs diretto** (Luca Ward `tVdVcJPudubxmTmAw4tE`, eleven_v4, una ripresa).
- Destinatari: **provinciale**.
- Musica ed effetti: **ElevenLabs**.
- Robin: **nessuna programmazione**, prima lo guarda lui.

## Passi
| passo | cosa | costo |
|---|---|---|
| voce | flow `rJO6s7FOGjZiHdoV5dih`, sessione `fUy5sXckEjajtnV8IMU6`: 90,24 s di grezzo | 1.679 crediti |
| effetti | 17 effetti `eleven_text_to_sound_v3` (braam, boing, pop, starnuto, slurp, ronzio, notifiche, arpa, ukulele, timbro, graffio, coro, applauso, miao, grilli, contatore, accordo) | 17 × 17 = 289 crediti |
| musica | `eleven_music_v2_5`, 91 s, strumentale (stop a 47,5–51,3 s) | 900 crediti |
| montaggio | `codice/render_lucia.py` (motore sugli helper del codice di riferimento) + `codice/mix_lucia.py`; tempi in `tempi.json` | — |

## Durata: ~82 s invece di ~60
Il copione approvato (1.677 caratteri) letto da Luca Ward dura **90 s**: non sta in 60 s senza tagliare il testo.
Voce accelerata **1,15×** (78,5 s), più due pause inserite: 0,8 s dopo «Famose ultime parole» (graffio del disco e
schermo nero) e 1,6 s dopo «Lucia entra così» (la scena da eroe). Totale **82,4 s**.
Per arrivare a 60 s servirebbe un copione più corto (c'è la versione da 25 s nel kit).

## Note
- Whisper legge «Sta vidrando» al posto di «vibrando» (anche col modello medium; con il suggerimento legge «vibrando»):
  da ascoltare a 23,3 s.
- La musica è rimontata in tre pezzi (intro, pizzicato fino allo stop, groove dopo la svolta) per far cadere lo stop
  sulla svolta a 41,7 s.
- Parallasse 2.5D non fatta (niente scontorno): Ken Burns, vibrazione, dondolio, carrellata e raggi di luce.

## Risultato (9/12/2026)
`output/video-lucia-9x16.mp4` (non nel repository): 1080×1920, 30 fps, **82,4 s**, **27,9 MB** (x264 a due passate,
2,55 Mbit/s), audio −16,3 LUFS, picco −1,5 dB. Mandato ad Achille per la visione; **non programmato su Robin**.

## Versione animata (9/12/2026, richiesta di Achille: «animare quelle immagini»)
Strumento scelto da Achille: **Heygen 2**, `image_to_video` heygen-video-1 a 1080p (esce 1080×1620, 24 fps); 12 clip,
id in `clip.json`. Costo: **7 crediti ogni 8 s** di clip (misurato: 322 → 315); in tutto 14 generazioni.
- Due rifatte: il personaggio (lo sfondo diventava rosa) e il finale (stacca su un primo piano; anche la seconda lo fa a
  4,5 s, quindi se ne usano i primi 108 fotogrammi avanti e indietro, sotto le schede e il QR).
- Il motore legge i fotogrammi delle clip (`lavoro/clip/<immagine>/`) al posto delle immagini ferme; tolti i movimenti
  finti che si sommavano a quelli delle clip. Scena 1: campo largo rallentato, poi stacco veloce sul viso su «Lucia».
- Le scene 8–9 proseguono la stessa clip della svolta (14 s), le scene 13–14 la clip finale.
- Uscita: `output/video-lucia-9x16-animato.mp4`, stesso audio della prima versione.

## Robin (9/12, Achille: «Programma anche questo per domani mattina»)
- Media Robin 2588299 (versione animata, 27,96 MB).
- Post **1306199**, gio 10/12 alle 8:40: Sanità Social Club 29022, pagina 18051 (reel), Instagram 18045 (reel),
  TikTok 18053, Telegram 30474 (gruppo concorso 792) e 30477 (Sanità Social Club). Testi dal kit (`testi-social.md`);
  Facebook con i delegati di tutti i territori (provinciale); Instagram e TikTok «link in bio»; Telegram = testo WhatsApp/Telegram.
  Commenti: altri social + «Tagga il collega che sta ancora usando il metodo n.2 ☕👇 E il tuo metodo infallibile qual è?».
  Etichetta IA su Instagram, Facebook e TikTok (cartone animato, quindi su YouTube no).
- **YouTube** 18260: il 10/12 era pieno (5 al giorno), l'11/12 libero → post **1306205** ven 11/12 alle 8:40.
