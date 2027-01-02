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

## Puntate 25-32, stagione gotica (proposta del 2/1/2027, in attesa delle scelte di Achille)

| n | titolo | fonte | tema |
|---|---|---|---|
| XXV | Il fantasma dell'organico | Il fantasma di Canterville | in pianta organica c'è, in turno no |
| XXVI | La crepa nel muro | La caduta della casa degli Usher | sicurezza: segnalare prima |
| XXVII | Il collega invisibile | L'uomo invisibile | chi pulisce, cucina, trasporta, ripara |
| XXVIII | La voce al telefono | Il fantasma dell'Opera | richiamo nel giorno libero |
| XXIX | Mai più | Il corvo | «si è sempre fatto così» |
| XXX | Il campanaro | Notre-Dame de Paris | schiena e movimentazione dei carichi |
| XXXI | Le ferie sepolte | La sepoltura prematura | ferie non godute |
| XXXII | La festa a porte chiuse | La maschera della morte rossa | aggressioni al personale |

Da verificare sulle fonti prima dei copioni: reperibilità e richiamo, ferie, sicurezza, aggressioni.
Preventivo: 48 immagini, 40 clip da 5 s, 9,6 min di voce, 2 min di avatar. Nessuna spesa fatta.

**Scelte di Achille (2/1/2027: «Confermo, Leggende di corsia, copia in boxcisl»):** pacchetto Equilibrio su Higgsfield; voce Higgsfield
(Luca narratore, Achille-1 in chiusura); solo AOUP; avatar Heygen 2 maglione crema; Robin martedì e venerdì 17:30 dal 23/3 al 16/4/2027
(ora di Roma: dal 28/3 è ora legale); copia dei video finiti in `boxcisl`. Copioni in `COPIONI_25_32.md`, da approvare prima di voci e immagini.

**Copioni approvati il 2/1/2027.** Puntata 25 montata (71,96 s, -15,8 LUFS), mandata ad Achille per l'approvazione prima delle altre sette.
Spesa: Higgsfield 62,06 (voci 5,06, immagini 10, clip 47: MAGI-2 7 s e 5 s, Grok 5, 5 e 7 s a 720p), Heygen 2: 4. Grok a 1080p costa 4 crediti/s, a 720p 1.
Lavori Higgsfield: voci 7874db95, cb0a60f8; immagini c43ba2a2, 3fd2ff3f, 0a0fe895, 1a588921, 7218d4a4; clip 7670a7b2, f3ab9c69, 3bdd6a85,
6f13744e, 6827c22a; avatar Heygen 2 cb5eb8662e0a27175e87904776cb48fa. D.Lgs. 81/2008, artt. 20, 41, 168 e 169: testo riletto, conferma 26 e 30.
Orario Robin: le puntate 15-24 sono a 17:30 UTC, cioè 18:30 a Roma; da chiedere conferma per 25-32.

**Puntata 25 approvata il 2/1/2027.** Robin 1450017, martedì 23/3/2027 18:30 Roma (YouTube, TikTok, Instagram, Facebook 29022 e 18051, Telegram),
media https://d2zf8b1xpl1udp.cloudfront.net/b7szxy9hgqrgm6hopxphj845kyah.mp4 ; copia in boxcisl, album «Leggende di corsia», id 735fed753266b72a961d, MD5 uguale.
Il montaggio sta in /dev/shm: si svuota se il contenitore riparte, si rifà con monta.py.

**Puntata 26 «La crepa nel muro»**, lavori Higgsfield: voci 3930db35, efa173cc; immagini 3667f7af, 7b19fc50, 8926d949, fdf8c575, 75966d58;
clip 55835da0, 2c17e165, 72ec19d2, 29bd421f, 371f4d36. Avatar Heygen 2 be484309eeaa10e306d15e39ad81d974.
