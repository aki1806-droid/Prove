# Brief di produzione (per Claude Code)

Video per la prima presentazione di *Eredità Invisibili* di Achille Pagliaro: martedì 22 dicembre 2026, ore 16:30, Patronato dell'Arcella, via Beata Elena Enselmini 8, Padova. Ingresso gratuito su prenotazione. Modera Rosa Maria Volpe, al pianoforte Louis Huang.

In questa cartella: `voce.txt` (testo da sintetizzare), `scene.md` (regia), `post.md` (testo per la pubblicazione), `copertina_fronte.png`, `Eredita_Invisibili_testo.txt` (per controllare le citazioni).

## Regole

- Verticale 9:16, 1080×1920, 30 fps, H.264 e AAC.
- Voce: ElevenLabs, voce «Achille nuovo 1», modello `eleven_multilingual_v2`, un solo passaggio.
- Post della voce: `ffmpeg -i voce_raw.mp3 -af "silenceremove=stop_periods=-1:stop_duration=0.9:stop_threshold=-45dB,atempo=1.12,loudnorm=I=-16:TP=-1.5" voce.wav`. Le pause prima delle frasi chiave e prima della data devono restare: se spariscono, reinserire 0,5 secondi di silenzio.
- Tempi delle scene ricavati dalla trascrizione dell'audio con i tempi per parola.
- Solo clip in movimento, nessun volto parlante. Musica di sottofondo sotto la voce, almeno 18 dB più bassa: pianoforte solo, lento.
- Palette: fondo `#091521`, blu `#1A2836`, argento `#98A2A5`, testo `#EEF2F4`, oro `#B08D57` solo per data e luogo. Carattere EB Garamond, corsivo per le citazioni.
- Testo a schermo: massimo tre righe, centrato, niente nei 250 px in alto e nei 420 px in basso, ingresso in dissolvenza.
- Cartello dell'evento, uguale in tutti i video, tenuto almeno 3 secondi: «MARTEDÌ 22 DICEMBRE · ORE 16:30», sotto «Patronato dell'Arcella · Padova», sotto «Ingresso gratuito su prenotazione».
- Chiusura: `copertina_fronte.png` su fondo blu notte, zoom dal 100 al 106 per cento, titolo, autore e la riga «Prenota il tuo posto: link nel post». Ultimi due secondi senza voce.
- Livello finale -14 LUFS.

## Vincoli

- Mai volti di bambini e mai il volto del padre: mani, piedi, spalle, sagome in controluce, oggetti.
- Nessun nome di familiari. Nessun riferimento a come sono realizzate voce e immagini, né nel video né nei testi.
- Nessun logo, nessuna sigla, nessun riferimento a organizzazioni: l'evento è dell'autore.
- Le frasi a schermo devono essere identiche a quelle di `scene.md`; in caso di dubbio controllare su `Eredita_Invisibili_testo.txt`.
- Data, ora e luogo sempre scritti così: martedì 22 dicembre, ore 16:30, Patronato dell'Arcella, Padova.
- Il video deve reggere anche senza audio.
- Metadati dei file video vuoti, salvo titolo e autore.
