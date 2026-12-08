# Leggende di corsia – proposta (1/12)

Filone di 15 reel nato da «Jack O'Lantern – versione sindacale» (pdro-halloween-jack). Anteprima: https://claude.ai/artifact/9G3rjftqQFdSAMt4UrHqQR
Copertine di stile: ElevenLabs gpt-image-2.5-sunburst, flow N7PLYILP0VkHhf3OBJGt (15 x 190 crediti). In attesa delle scelte di Achille.

## Puntate 16-24 (8/12)

Richiesta di Achille: «fai solo le nuove leggende». Testi, titoli, tavole delle differenze e chiusure **scritti da Claude, da
approvare** (`nuove_16_24.py`, poi `copioni.json` e `produzione.json`).

| n | titolo | fonte |
|---|---|---|
| XVI | Il reparto cucito | Frankenstein |
| XVII | Il dottor Turno e mister Straordinario | Lo strano caso del dottor Jekyll e del signor Hyde |
| XVIII | Il ritratto nell'armadietto | Il ritratto di Dorian Gray |
| XIX | Il cavaliere senza firma | La leggenda di Sleepy Hollow |
| XX | La stanza di Barbablù | Barbablù |
| XXI | La nave che non attracca | L'Olandese volante |
| XXII | Il cuore sotto il pavimento | Il cuore rivelatore |
| XXIII | La dama bianca della notte | La leggenda della dama bianca |
| XXIV | Il pendolo delle scadenze | Il pozzo e il pendolo |

Strada di produzione, diversa dalle 01-15 per non consumare il portafoglio API:
- **voci** ElevenLabs diretto, eleven_v4, un take: narratore Luca Ward `tVdVcJPudubxmTmAw4tE`, Achille «Achille nuovo 1»
  `KerPEYZvLEWNATg4AARX`; flow `bGQgx9Wg6Gvs0TLB8dDQ` (sessioni in `voci_sessioni.json`, testi in `voci_testi.json`);
- **allineamento** locale (`strumenti/leggende/allinea.py`, faster-whisper) e regia automatica (`genera_regia.py`);
- **immagini** connettore HeyGen account 1, `create_image` gpt-image-2.6 9:16 (2 crediti l'una, 45 + 2 rifatte: 22/S05 aveva
  uno stendardo con un simbolo, 23/S02 respinta dal filtro e riscritta); controllate a fogli (`foglio.py`);
- **clip** connettore HeyGen account 1, `image_to_video` 8 s 1080p (~7 crediti l'una), id in `clip_ids.txt`, scaricate da
  `segui_clip.py` con la sola lettura dell'API;
- **avatar** Heygen 2, look crema `29605ba211d24a55bccc96c39cb2d8b4`, webm 9:16 1080p (id in `avatar_ids.txt`);
- **montaggio** `monta.py`; corretti in `motore.html` il sottotitolo della fonte (si rimpicciolisce se esce dai bordi, serviva
  per Jekyll) e la larghezza della targhetta in alto e del bottone «Iscriviti a CISL FP», che tagliavano il testo.
- Dopo un riavvio del container il collegamento `strumenti/chicedomani/node_modules/playwright` va rifatto
  (`ln -sfn /opt/node22/lib/node_modules/playwright ...`), e ogni cartella nuova vuole il suo `logo.png`.

Archivi (account 1): vedi `asset.json` (16-24 aggiunti a fine montaggio).
