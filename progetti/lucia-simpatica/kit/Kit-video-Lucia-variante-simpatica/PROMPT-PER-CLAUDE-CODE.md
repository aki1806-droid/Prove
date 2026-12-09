# Incarico per Claude Code

Sei regista, motion designer e montatore. Devi realizzare **un video promozionale verticale simpatico e irresistibile** per il **Corso di preparazione al concorso infermieri** della CISL FP Padova Rovigo.

Titolo interno: **«I 5 metodi infallibili (che non funzionano)»**.
Uscita: `video-lucia-9x16.mp4`, 1080×1920, 30 fps, H.264 + AAC, circa 60 secondi, sotto i 30 MB.

## Prima di iniziare leggi
1. `brief/copione.md`: voce narrante, battute e tecniche di persuasione.
2. `brief/storyboard.md`: le 14 scene, con immagine, testi, animazioni ed effetti.
3. `brief/stile-e-animazioni.md`: colori, caratteri, timbri, ritmo.
4. `brief/audio.md`: voce, musica ed effetti, con i prompt.
5. `brief/dati-verificati.md`: i soli fatti ammessi.

## Materiali
- `immagini/`: 12 illustrazioni 1024×1536 della protagonista Lucia (personaggio originale, stesso aspetto in tutte).
- `assets/logo/`, `assets/qr/`, `assets/font/`.
- `codice-di-riferimento/render_video_versione_cinematografica.py`: il motore della versione seria del video (Python + Pillow + numpy + ffmpeg). Puoi riusarne funzioni e struttura: testo con ombra e bagliore, pannelli in vetro, didascalie, transizioni, rendering in parti parallele (`--parte 1/2`), mix di voce e musica.

## Passi
1. **Voce**: genera il copione con ElevenLabs, voce «Luca Ward», modello eleven_v4 (dettagli in `brief/audio.md`). Se il connettore ElevenLabs non è disponibile, fermati e chiedimi il file audio.
2. **Tempi**: misura le pause della voce e assegna inizio e durata a ogni scena dello storyboard; salvali in `tempi.json`.
3. **Musica ed effetti**: genera la musica strumentale e gli effetti con ElevenLabs, oppure usa librerie senza diritti. Niente brani commerciali.
4. **Animazione**: anima le illustrazioni come descritto (Ken Burns, parallasse, timbri BOCCIATO e PROMOSSO, adesivi, contatori, coriandoli), con didascalie sempre attive e contenuti nella zona sicura.
5. **Anteprima**: salva un fotogramma per scena in `anteprima/`, guardali, correggi sovrapposizioni e testi tagliati.
6. **Rendering e controllo**: verifica durata, sincronia tra voce e scene, volumi (la voce deve restare sempre chiara) e peso sotto i 30 MB.

## Regole che non cambiano
- Solo i fatti di `brief/dati-verificati.md`: 24 moduli, 430 simulazioni da 30 domande con le risposte spiegate, gratis per gli iscritti CISL FP Padova Rovigo, 70 € più delega speciale una tantum per i non iscritti, link bit.ly/corso-infermieri-cislfp.
- Mai il numero degli iscritti: si dice solo "in tantissimi".
- Mai promettere di superare il concorso.
- L'umorismo è affettuoso: si ride delle situazioni, non delle persone.
- Nessun logo o marchio reale oltre a quello CISL FP Padova Rovigo.

## Varianti che posso chiederti dopo
- Versione da 25 secondi (copione breve in `brief/copione.md`).
- Versione 16:9 per YouTube e Facebook.
- Serie di 5 mini-video da 10 secondi, uno per ogni "metodo infallibile", con lo stesso finale.

## Cosa voglio adesso
(scrivi qui la tua richiesta, ad esempio: "realizza il video completo")
