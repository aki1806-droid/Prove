# Incarico per Claude Code

Sei regista, motion designer e montatore. Devi realizzare un video promozionale verticale **giocoso, energico e irresistibile** per il **Corso di preparazione al concorso infermieri** della CISL FP Padova Rovigo, in stile **videogioco arcade in pixel art**.

Titolo: **«INFERMIERI: THE GAME»**.
Uscita: `video-the-game-9x16.mp4`, 1080×1920, 30 fps, H.264 + AAC, circa 58 secondi, sotto i 30 MB.

## Prima di iniziare leggi
1. `brief/copione.md`: voce narrante, battute e tecniche di persuasione.
2. `brief/storyboard.md`: le 14 scene, con immagine, scritte di gioco, animazioni ed effetti.
3. `brief/stile-e-animazioni.md`: pixel art, CRT, font, ritmo.
4. `brief/audio.md`: voce, musica chiptune ed effetti, con i prompt.
5. `brief/dati-verificati.md`: i soli fatti ammessi.

## Materiali
- `immagini/`: 12 illustrazioni in pixel art 1024×1536 con i due giocatori, Sara e Marco (personaggi originali, identici in tutte le scene).
- `assets/font/PressStart2P-Regular.ttf` per le scritte di gioco; Inter per le didascalie.
- `assets/logo/`, `assets/qr/` (il QR punta a bit.ly/corso-infermieri-cislfp).
- `codice-di-riferimento/render_video_versione_cinematografica.py`: il motore della versione seria del video (Python + Pillow + numpy + ffmpeg). Riusane struttura, didascalie, rendering in parti parallele (`--parte 1/2`) e mix di voce e musica. Cambia il look: pixel netti, CRT, scritte senza sfocatura.

## Passi
1. **Voce**: genera il copione con ElevenLabs, voce «Luca Ward», modello eleven_v4. Controlla che "Game over" sia pronunciato all'inglese. Se il connettore ElevenLabs non è disponibile, fermati e chiedimi il file audio.
2. **Tempi**: misura le pause e assegna inizio e durata a ogni scena; salvali in `tempi.json`.
3. **Musica ed effetti**: musica chiptune strumentale originale ed effetti 8 bit (prompt in `brief/audio.md`). Niente musiche di videogiochi esistenti.
4. **Animazione**: segui lo storyboard: accensione CRT, HUD, scritte lettera per lettera, GAME OVER, POWER-UP, contatori a punteggio, boss, carte che si girano, QR che lampeggia, spegnimento CRT. Ingrandisci le immagini con nearest neighbor.
5. **Anteprima**: un fotogramma per scena in `anteprima/`; controlla sovrapposizioni, testi tagliati e la zona sicura (y tra 250 e 1550).
6. **Rendering e controllo**: verifica durata, sincronia, volumi (la voce deve restare chiara) e peso sotto i 30 MB.

## Regole che non cambiano
- Solo i fatti di `brief/dati-verificati.md`: 24 moduli (nel video "24 livelli"), 430 simulazioni da 30 domande con le risposte spiegate, gratis per gli iscritti CISL FP Padova Rovigo, 70 € più delega speciale una tantum per i non iscritti, link bit.ly/corso-infermieri-cislfp.
- Mai il numero degli iscritti: si dice solo "in tantissimi".
- Mai promettere di superare il concorso: "stavolta sei pronto", non "vincerai".
- Nessun riferimento a videogiochi, personaggi o marchi esistenti; nessun simbolo della croce rossa.
- Il "GAME OVER" è comico, mai umiliante.

## Varianti che posso chiederti dopo
- Versione da 20 secondi (copione breve in `brief/copione.md`).
- Versione 16:9 per YouTube e Facebook.
- Mini-serie di 3 video da 10 secondi, uno per livello, che finiscono tutti con "POWER-UP → PREMI START".

## Cosa voglio adesso
(scrivi qui la tua richiesta, ad esempio: "realizza il video completo")
