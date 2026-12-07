# Eredità Invisibili 22/12 · trailer e video di sala

Pacchetto di Achille (zip del 6/12): 6 trailer (A_trailer) e 14 film di sala (B_video_sala). Primo giro: trailer 1 + sala 02 e 14.
Scelte di Achille: voce ElevenLabs diretto eleven_v4 «Achille nuovo 1» (il brief diceva multilingual_v2), ritmo naturale senza
atempo; clip con il connettore HeyGen (account 1); prima consegna e poi, dopo l'OK, Robin.

**Regola (Achille, 6/12): i figli sono sempre DUE BAMBINI MASCHI**, fratelli, «il grande» e «il piccolo»: capelli corti, mai
chignon o vestitini; l'adulto è il papà. Tre immagini di sala sono state rifatte per questo.

## Cambio di container (6/12 sera)
Il container è stato sostituito a metà lavoro: persi lo zip e tutti i file non committati. Ripristinati dalla trascrizione
della sessione: voce.txt, scene.md e post.md del trailer 1, regia.md di sala 02 e 14, brief_sala.md, il brief dei trailer
(ricostruito, quasi intero), gli script. Voce, immagini e clip riscaricate dagli URL originali. **Per i trailer 2-6 e gli
altri film di sala serve di nuovo lo zip.**

## Trailer 1 «Il tirannosauro»
- Voce: flow ElevenLabs RLwu4V9EnTCdnFHcMh8G, due prese da 1.668 crediti; scelta la A (testo esatto, verificato con Whisper).
  `strumenti/pause.py`: pause minime 0,6 s ai capoversi e 1,2 s prima delle frasi dei bambini, +5,5 s; 114,98 s a -16 LUFS.
- Immagini Higgsfield gpt_image_2_6 (9:16), clip HeyGen image_to_video 1080p (5-10 s), portate a 1080×1920.
- Musica: pianoforte dal catalogo HeyGen 2c2319a469bc473ebe6e2143b89ee311 (65 s), entra sulla frase del piccolo.
- Montaggio `strumenti/trailer.py 1`: gancio 2,4 s, 14 scene, cronometro 00:30, copertina vera sul divano, cartello, chiusura.

## Sala 02 e 14
- Immagini 16:9, stesso giardino (s14 generate con s02_5 come riferimento), clip HeyGen 10-15 s rallentate 1,4× con
  interpolazione a 25 fps. Tema di pianoforte 8db4d341b47c48dfaa7377d98d119191 (58 s) per entrambi.
- Montaggio `strumenti/sala.py 02 14`: cartelli EB Garamond, maiuscole 59-61 px, lettura 4 s + 0,4 s a parola.

### Consegna trailer 1 (6/12 sera)
- `output/trailer/trailer_1_9x16.mp4` e `_16x9.mp4`: 119,4 s, -14,0 LUFS, picco -1,1 dBFS; copertina jpg, `trailer_1.srt` (48 sottotitoli).
- Archivio HeyGen account 1: 9:16 `2b22bf6aa10b4743a54da0054e1506ec`, 16:9 `d829c1f039aa42429ca8ea63296c1f23`
  (https://resource2.heygen.ai/video/<asset_id>/original.mp4).
- Scene (s): gancio 0 · 2,4 · 12,78 · 16,22 · 26,28 · 38,52 · 44,98 · 55,84 (frase del piccolo, entra il piano) · 61,5 · 70,88 ·
  77,06 · 85,34 · 90,04 · 100,86 (cartello) · 111,56 (chiusura) · 119,38.
- 16:9 reimpaginato: clip a destra su fondo sfocato e velato di blu notte, testi nella colonna sinistra.
- Rumori di stanza: l'audio generato con le clip (controllato con Whisper: nessuna voce), -19 dB, fino alla frase del piccolo.

## Film di sala 02 e 14 consegnati (7/12)

- **02 «La mattina»**: 94 s; pianoforte da 21 a 76 s (finisce 1 s prima dell'ultimo cartello). Archivio `_piano`: `2502225b551840e69438538eb3953dbf`.
- **14 «In entrambe le direzioni»**: 150 s; il tema, incrociato di 3 s, suona tre volte da 5 a 146 s. Archivio `_piano`:
  `2656b277a11041b797ad430f3de0c9e4`; `_ciclo` (41,9 s, il cerchio di sassi avanti e indietro con l'ultimo cartello):
  `1f61e32dde11491e82461f5db02560f7`.
- In `output/sala/` per ciascuno anche `_muto` (crf 17) e `_alta` (40 Mbit/s, per il proiettore), non archiviati.
- Fotogrammi controllati: due bambini maschi, capelli corti, il papà; cartelli dentro i margini.
- Corretto `sala.py`: il numero di passaggi del tema ora si calcola dalla durata (con «volte=2» il 14 restava senza musica
  dopo i 118 s e ffmpeg girava a vuoto); la musica si prepara in un wav e poi si unisce al video.
- Link: `https://resource2.heygen.ai/video/<asset_id>/original.mp4`.
