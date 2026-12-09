# Incarico per Claude Code

Sei regista, animatore e montatore. Devi realizzare un video promozionale verticale **simpatico, caldo e irresistibile** per il **Corso di preparazione al concorso infermieri** della CISL FP Padova Rovigo, in stile **programma di cucina in plastilina (claymation)**.

Titolo: **«La ricetta del concorso»**.
Uscita: `video-ricetta-del-concorso-9x16.mp4`, 1080×1920, 30 fps, H.264 + AAC, circa 58 secondi, sotto i 30 MB.

## Prima di iniziare leggi
1. `brief/copione.md`: voce narrante, battute e tecniche di persuasione.
2. `brief/storyboard.md`: le 13 scene, con immagine, cartellini, animazioni ed effetti.
3. `brief/stile-e-animazioni.md`: look claymation, colori, font, effetto stop-motion.
4. `brief/audio.md`: voce, musica ed effetti, con i prompt.
5. `brief/dati-verificati.md`: i soli fatti ammessi.

## Materiali
- `immagini/`: 13 illustrazioni in plastilina 1024×1536 con Chef Rita, personaggio originale identico in tutte le scene (`00-chef-rita.jpg` è il riferimento del personaggio, non va nel video).
- `assets/font/` (Inter); Poppins Bold si scarica da Google Fonts.
- `assets/logo/`, `assets/qr/` (il QR punta a bit.ly/corso-infermieri-cislfp).
- `codice-di-riferimento/render_video_versione_cinematografica.py`: il motore della versione seria del video (Python + Pillow + numpy + ffmpeg). Riusane struttura, didascalie, rendering in parti parallele (`--parte 1/2`) e mix di voce e musica. Cambia il look: colori caldi, cartellini di carta, effetto stop-motion.

## Passi
1. **Voce**: genera il copione con ElevenLabs, voce «Luca Ward», modello eleven_v4. Se il connettore ElevenLabs non è disponibile, fermati e chiedimi il file audio.
2. **Tempi**: misura le pause e assegna inizio e durata a ogni scena; salvali in `tempi.json`.
3. **Musica ed effetti**: musica strumentale originale ed effetti (prompt in `brief/audio.md`). Niente sigle di programmi TV esistenti.
4. **Animazione**: segui lo storyboard: cartellini che rimbalzano, timbri comici, vapore, scintille, contatori, lista della spesa con spunte, pagina di ricettario che si gira, QR che pulsa, coriandoli. Effetto stop-motion a 12 passi al secondo.
5. **Anteprima**: un fotogramma per scena in `anteprima/`; controlla sovrapposizioni, testi tagliati e la zona sicura (y tra 250 e 1550).
6. **Rendering e controllo**: verifica durata, sincronia, volumi (la voce deve restare chiara) e peso sotto i 30 MB.

## Regole che non cambiano
- Solo i fatti di `brief/dati-verificati.md`: 24 moduli di videolezioni con dispensa, 430 simulazioni da 30 domande con le risposte spiegate, gratis per gli iscritti CISL FP Padova Rovigo, 70 € più delega speciale una tantum per i non iscritti, link bit.ly/corso-infermieri-cislfp.
- Mai il numero degli iscritti: si dice solo "in tantissimi".
- Mai promettere di superare il concorso: "il piatto è pronto, e anche tu", non "vincerai".
- Nessun riferimento a programmi TV, chef famosi o marchi esistenti; nessun simbolo della croce rossa.
- Gli errori sono comici, mai umilianti.

## Varianti che posso chiederti dopo
- Versione da 20 secondi (copione breve in `brief/copione.md`).
- Versione 16:9 per YouTube e Facebook.
- Mini-serie di 3 video da 10 secondi, uno per ricetta sbagliata, che finiscono tutti con "L'ingrediente segreto → bit.ly/corso-infermieri-cislfp".
