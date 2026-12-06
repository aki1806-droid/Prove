# Trailer del corso – istruzioni per Claude Code

Realizza un video-trailer di circa 95 secondi per il "Corso di preparazione al concorso infermieri – Azienda Zero" di CISL FP Padova Rovigo. Deve essere il video più curato e accattivante che sai fare: ritmo da trailer, grafiche animate ricche, suono lavorato.

## Leggi in quest'ordine
1. `brief/concept-creativo.md` – idea, elementi attrattivi obbligatori, suono, ganci.
2. `brief/storyboard.md` – 11 scene con tempi e animazioni (edizione con 24 moduli).
3. `brief/voce-narrante.txt` – testo, direzione della voce e nota su Luca Ward.
4. `brief/dati-verificati.md` – gli unici numeri ammessi.
5. `brief/marchio.md` – colori, font, tono.

## Vincoli
- NESSUN avatar e nessuna persona che parla.
- Solo dati di `dati-verificati.md`. Niente numeri di iscritti ad altri corsi, niente percentuali di promossi, niente scadenze.
- Voce: NON clonare né imitare Luca Ward. Usa una voce maschile profonda da trailer con licenza commerciale, oppure lascia lo spazio per la registrazione di uno speaker. Consegna `voce.wav` separato.
- Musica ed effetti solo liberi da diritti (indica la fonte in `crediti.txt`).

## Tecnica consigliata
Remotion (React) oppure HTML/CSS/Canvas + GSAP renderizzato con Playwright e ffmpeg. 30 fps, 1080x1920.
Costruisci componenti riusabili: `LineaECG`, `Contatore`, `Timbro`, `ParolaCinetica`, `CartellaClinica3D`, `MuroModuli` (24 tessere, 8 nuove in giallo), `MiniQuiz`, `CartelloPrezzo`, `QRComposto`, `Coriandoli`.

## Consegna
- `trailer-corso-9x16.mp4` e `trailer-corso-16x9.mp4`
- 3 varianti dei primi 3 secondi (ganci A, B, C)
- 4 clip da 15 s per le storie
- `sottotitoli.srt`, `voce.wav`, copertine 1080x1920 e 1280x720, `crediti.txt`

## Novità di questa versione
Il corso è passato da 16 a 24 moduli, da 230 a 430 simulazioni (12.900 domande) ed è aggiornato al Codice deontologico 2025. Nessun numero della versione precedente (16, 131, 15, 230, 6.900) deve comparire.

## Controlli finali
- Mai più di 3 secondi senza movimento.
- Ogni numero coincide con `dati-verificati.md`.
- Comprensibile anche senza audio.
- QR finale fermo almeno 6 secondi e leggibile da telefono.
