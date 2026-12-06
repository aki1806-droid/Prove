> Ricostruito dalla sessione dopo il cambio di container: mancano le righe 24-33 del brief originale (riportate a parte sotto).

# Brief dei 6 trailer (per Claude Code)

Sei trailer di circa due minuti per *Eredità Invisibili* di Achille Pagliaro e per la sua prima presentazione: martedì 22 dicembre 2026, ore 16:30, Patronato dell'Arcella, via Beata Elena Enselmini 8, Padova. Ingresso gratuito su prenotazione.

## La regola numero uno: sei film diversi

Questi trailer non devono somigliarsi tra loro né somigliare ai video già fatti. Ognuno ha una **forma** propria, scritta in testa al suo `scene.md`, e quella forma viene prima di ogni altra indicazione:

1. *Il tirannosauro*: tutto all'altezza di un giocattolo, da telecronaca ironica a tenerezza.
2. *Poi passa*: un solo luogo, un dialogo di tre battute scritto sullo schermo.
3. *Stringi il pugno*: un trailer che lo spettatore fa con la propria mano, con un cronometro.
4. *Ti voglio bene, papà*: una confessione che comincia a schermo nero.
5. *Domani ne facciamo uno più bello*: costruzione, vento, e il film che torna indietro.
6. *Sarò felice quando*: un elenco muto, poi un ritmo di cucchiaio che diventa musica.

Se due trailer finiti si somigliano per ritmo, apertura o musica, uno dei due va rifatto.

## Regole tecniche

- Verticale 9:16, 1080×1920, 30 fps, H.264 e AAC. Durata tra 1:50 e 2:15. Produrre anche la versione 16:9 (1920×1080) di ciascuno, reimpaginata e non ritagliata: serve per YouTube e per la sala.
- Voce: ElevenLabs, voce «Achille nuovo 1», modello `eleven_multilingual_v2`. Un passaggio per trailer. Ritmo naturale da racconto, non da spot: non applicare accelerazioni.
- Post della voce: solo `loudnorm=I=-16:TP=-1.5`. Le pause scritte in `voce.txt` come righe vuote sono vere pause: almeno 0,6 secondi ciascuna, 1,2 prima delle frasi dei bambini.
- Tempi delle scene ricavati dalla trascrizione dell'audio con i tempi per parola.
- Chiusura: `../materiali/copertina_fronte.png` su fondo blu notte, zoom dal 100 al 106 per cento, la frase finale indicata in `scene.md` e la riga «Prenota il tuo posto: link nel post». Ultimi due secondi senza voce.

## Vincoli

- Mai volti di bambini e mai il volto del padre: mani, piedi, spalle, sagome in controluce, oggetti. Anche gli estranei (l'uomo del supermercato) mai di fronte.
- Nessun nome di familiari: solo «il grande», «il piccolo», «mio figlio».
- Nessun riferimento a come sono realizzate voce e immagini, né nel video né nei testi.
- Nessun logo, nessuna sigla, nessun marchio leggibile (nemmeno nel supermercato), nessun riferimento a organizzazioni.
- La voce si sintetizza esattamente da `voce.txt`. Le scene sono vere e vengono dal libro: non aggiungere dettagli che cambino i fatti (età, luoghi, parole dette).
- Le frasi a schermo devono essere identiche a quelle di `scene.md`.
- Ogni trailer deve reggere anche senza audio: per questo i sottotitoli vanno sempre consegnati.

## Consegna

In `output/trailer/`: `trailer_N_9x16.mp4`, `trailer_N_16x9.mp4`, `trailer_N_copertina.jpg`, `trailer_N.srt`. Finire e far approvare il trailer 1 prima degli altri.

## Link

- Prenotazione: https://forms.gle/iLEJNnZUCxLGuUz68
- Amazon: https://amzn.eu/d/0dczxFNi
- La Feltrinelli: https://www.lafeltrinelli.it/eredita-invisibile-maestri-che-non-libro-achille-pagliaro/e/9788893606431

## Righe 24-33 (dal grep della sessione)

- Solo clip in movimento, generate come nei video precedenti. Nessun volto parlante.
25-- Musica e suono: indicati scena per scena. Il pianoforte non parte mai dall'inizio e non è mai lo stesso tema in due trailer. Sotto la voce, almeno 18 dB più basso. I rumori d'ambiente (cassa, cucchiaio, vento, passi) contano quanto la musica.
26-- Livello finale -14 LUFS.
27-
28:## Stile comune (l'unica cosa che li tiene insieme)
29-
30-- Palette: fondo `#091521`, blu `#1A2836`, argento `#98A2A5`, testo `#EEF2F4`, oro `#B08D57` solo per data e luogo. Carattere EB Garamond, corsivo per le frasi dei bambini.
31:- Luce: sera e interni caldi, o notte blu con un solo punto di luce calda. Resa da pellicola, grana fine. Riferimenti in `../materiali/riferimenti_stile/` (servono per atmosfera e colore, non come fotogrammi).
32-- Testo a schermo: massimo tre righe, centrato, niente nei 250 px in alto e nei 420 px in basso. Le frasi dei bambini restano mezzo secondo in più.
33-- Cartello dell'evento, identico in tutti, almeno 3 secondi: «MARTEDÌ 22 DICEMBRE · ORE 16:30», sotto «Patronato dell'Arcella · Padova», sotto «Ingresso gratuito su prenotazione».
34-- Chiusura: `../materiali/copertina_fronte.png` su fondo blu notte, zoom dal 100 al 106 per cento, la frase finale indicata in `scene.md` e la riga «Prenota il tuo posto: link nel post». Ultimi due secondi senza voce.
--
40:- Nessun riferimento a come sono realizzate voce e immagini, né nel video né nei testi.
41-- Nessun logo, nessuna sigla, nessun marchio leggibile (nemmeno nel supermercato), nessun riferimento a organizzazioni.
42-- La voce si sintetizza esattamente da `voce.txt`. Le scene sono vere e vengono dal libro: non aggiungere dettagli che cambino i fatti (età, luoghi, parole dette).
43-- Le frasi a schermo devono essere identiche a quelle di `scene.md`.
