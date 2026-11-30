# Sanità Social Club – video verticale da 60 secondi

Fatto il 30 novembre 2026 dal kit `kit-video-1min-sanita-social-club.zip` (cartelle `brief/` e `assets/`).

- **Voce:** ElevenLabs diretto (scelta di Achille), «Achille nuovo 1», `eleven_v4`, una sola presa, 48,1 s, 777 crediti.
  La trascrizione di verifica (Scribe) è gratuita: i tempi delle parole stanno in `voce/parole.json`.
- **Videoclip:** due soli, per scelta di Achille (Higgsfield `seedance_2_5`, 9:16, 5 s, 35 crediti l'uno):
  corridoio all'alba (scena 1) e caffè in cucinetta (scena 6). Le scene 3 e 8 usano le immagini del kit,
  ritagliate senza le scritte, con zoom lento.
- **Montaggio:** `python3 video.py anteprima` disegna un fotogramma per scena; `python3 video.py render`
  produce il video, la versione sottotitolata e `sottotitoli.srt` in `out/`. La voce non è accelerata:
  i 60 secondi si ottengono con le pause fra i blocchi (tagli in `CUT`, pause in `PAD`).
- **Audio:** voce, tappeto e battito sintetici generati dal codice; nessuna musica di terzi.
- **Durata:** 60,2 s, 1080×1920, 30 fps, H.264 + AAC.
