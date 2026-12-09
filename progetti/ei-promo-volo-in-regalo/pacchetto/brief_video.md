# Brief dei 3 video promozionali (per Claude Code)

Tre video per l'offerta «Il Volo delle Radici in regalo», valida da giovedì 10 dicembre ore 9:00 a lunedì 14 dicembre ore 20:00. Il messaggio di fondo è uno solo: **i tre libri di Achille Pagliaro sono tre tappe di un unico cammino** (le radici, la rotta, l'eredità) e chi viene il 22 a prendere la terza riceve in regalo la prima.

## Regola numero uno: tre video diversi

Ognuno ha una forma propria, scritta in testa al suo `scene.md`, che viene prima di ogni altra indicazione. Non devono somigliare tra loro né ai trailer già pubblicati (niente dinosauro, niente fortino, niente cronometro da telecronaca).

1. *La domanda*: un unico movimento lungo un sentiero al crepuscolo, con tre soste.
2. *Il carretto*: tutto ruota intorno a una bilancia a due piatti che alla fine torna in pari.
3. *Tre passi*: nessuna voce, solo cartelli, una clessidra e il conto alla rovescia.

## Regole tecniche

- Verticale 9:16, 1080×1920, 30 fps, H.264 e AAC. Produrre anche la versione 16:9 (1920×1080) di ciascuno, reimpaginata e non ritagliata.
- Voce (video 1 e 2): ElevenLabs, voce «Achille nuovo 1», modello `eleven_multilingual_v2`, un solo passaggio per video, ritmo da racconto e nessuna accelerazione. Le righe vuote in `voce.txt` sono pause vere, di almeno 0,6 secondi (1,2 prima delle frasi tra virgolette).
- Post della voce: solo `loudnorm=I=-16:TP=-1.5`. Tempi delle scene ricavati dalla trascrizione con i tempi per parola.
- Clip in movimento generate come nei video precedenti, partendo quando serve dai fotogrammi in `materiali/fotogrammi`. Nessun volto, nessun volto di bambini: mani, oggetti, luoghi.
- Musica: pianoforte o archi leggeri, sotto la voce almeno 18 dB più basso. Il tema non è lo stesso nei tre video. Livello finale -14 LUFS.

## Stile comune

- Palette: blu notte `#0B1B33`, blu `#12294A`, crema `#FFFCF6`, argento `#C9CFDA`, oro `#C39A4E` per date, scadenze e bollino «IN REGALO».
- Caratteri: Cormorant corsivo per i titoli, EB Garamond per i testi, Jost maiuscolo spaziato per date e scadenze. Le citazioni dei libri in corsivo.
- Luce: crepuscolo blu con un solo punto di luce calda. Grana fine da pellicola.
- Testo a schermo: massimo tre righe, centrato, niente nei 250 px in alto e nei 420 px in basso. Sottotitoli sempre consegnati.
- Le copertine si usano solo dai file in `materiali/copertine`, mai ridisegnate o generate.

## Cartello dell'offerta (identico nei tre video, almeno 4 secondi)

- Riga 1 (Jost, oro): FINO A LUNEDÌ 14 DICEMBRE, ORE 20
- Riga 2 (Cormorant corsivo): Il Volo delle Radici, in regalo
- Riga 3 (EB Garamond): a chi viene il 22 e compra Eredità Invisibili
- Sotto, le tre copertine in fila, con il bollino «IN REGALO» sulla prima.

## Chiusura (identica nei tre video)

Fondo blu notte, «MARTEDÌ 22 DICEMBRE · ORE 16:30», sotto «Patronato dell'Arcella · Padova», sotto «Prenota e aderisci dal link». Ultimi due secondi senza voce.

## Vincoli

- Nessun nome di familiari, nessun logo, nessun riferimento a organizzazioni, nessun riferimento a come sono fatte voce e immagini.
- La voce si sintetizza esattamente da `voce.txt`; le frasi a schermo sono identiche a quelle di `scene.md`.
- Non dire che l'ebook è gratis su Amazon: dire solo che il link arriva subito e che va preso entro il 14.

## Consegna

In `output/promo/`: `promo_N_9x16.mp4`, `promo_N_16x9.mp4`, `promo_N_copertina.jpg`, `promo_N.srt`. Far approvare il video 1 prima degli altri.

## Link

- Modulo (prenotazione e offerta): https://forms.gle/iLEJNnZUCxLGuUz68
- Il Volo delle Radici su Amazon: https://www.amazon.it/dp/B0CY9Y987M
- Eredità Invisibili su Amazon: https://amzn.eu/d/0dczxFNi
