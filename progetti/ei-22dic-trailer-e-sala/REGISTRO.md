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
