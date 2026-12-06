# Leggende di corsia 01 — «Il pifferaio delle voci» (pilota)

Serie «Leggende di corsia» (15 puntate, dal Jack O'Lantern di Halloween). **Solo AOUP.** Copioni scritti da Claude, in attesa
dell'OK di Achille (../pdro-leggende-di-corsia/copioni.json, pagina https://claude.ai/artifact/VmyqWXaBmGGRc9ww56RD1P).

## Scelte (Achille, 01/12/2026)
- Voce: **ElevenLabs diretto**, eleven_v4. Narratore Luca Ward (tVdVcJPudubxmTmAw4tE), Achille «Achille nuovo 1»
  (KerPEYZvLEWNATg4AARX). Una passata ciascuno, atempo 1,12 (59,1 s + 14,0 s). Narratore 1.100 crediti, Achille 237.
- HeyGen: **Heygen 2**, avatar maglione crema 29605ba211d24a55bccc96c39cb2d8b4, webm 9:16 1080p (video fa1adff7972b80deae3cf7af50a7cf6e,
  audio asset d9c444ff608947f282b157f5c2f942a0).
- Robin: due a settimana (proposta: martedì e venerdì 18:30 dal 29/12), solo dopo l'OK.

## Immagini e clip
- 5 illustrazioni gpt-image-2.5-sunburst 9:16 2K (~275 crediti l'una), flow N7PLYILP0VkHhf3OBJGt; in grafiche/ (jpg).
- 5 clip Heygen 2 image_to_video, 8 s, 1080p (escono 1080x1890 → scale 1098:1920, crop 1080:1920), rallentate alla scena:
  S01 817befb9…, S02 98b8722d…, S03 4d609b44…, S04 67bc785c…, S05 7401013d….

## Grafica e montaggio (../strumenti/leggende/)
- motore.html + rendi.mjs: canvas 1080x1920, IM Fell English SC/italic e Montserrat, parole chiave a tempo sulle parole della
  voce (trascrizione eleven_scribe_v1), braci, titolo a colpi, tavola «Le differenze», chiusura con contatti AOUP
  (Achille 391 127 1018, Giovanna Vullo 389 928 5301, cisl.fp@aopd.veneto.it).
- monta.py: scene 1-5 clip + parole, 6 tavola a schermo pieno, 7 chiusura con avatar a testa e spalle in basso a destra,
  taglio sul bordo inferiore, **nessuna cornice**. Dissolvenze 0,6 s centrate sui cambi di scena.
- Suoni dal catalogo HeyGen (musica «Flautista Oscuro» 1e23bfd9…, vento, boom, whoosh, scintille, pagina, colpi), −16 LUFS.
- Regia della puntata: grafica/regia.json.

## Uscita (01/12/2026)
| Video | Durata | Asset HeyGen (account 1) |
|---|---|---|
| PDRO_Leggende_01_Il-pifferaio-delle-voci (1080x1920, 25 fps) | 1:17 | 0bfdce0aed1a468ba4886458213042a2 |
https://resource2.heygen.ai/video/0bfdce0aed1a468ba4886458213042a2/original.mp4 — −16,6 LUFS, picco −1,4 dBFS.
Copia d'invio 29,8 MB. Fuori da git.

## Correzione (01/12/2026, Achille: errore di pronuncia «arrètrati»)
Voce del narratore e di Achille rifatte con «arretràti» scritto con l'accento (eleven_v4); parole riallineate in locale
(../strumenti/leggende/allinea.py), avatar crema rifatto (video 6eca3f385dbde036641927478ba7a07f, audio fccfc7b9…).
Nuova uscita 1:15, asset **f76d5407e19046639d58fefab67a86d3** (sostituisce 0bfdce0a…). Stessa correzione sulla 07.
