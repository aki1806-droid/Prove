# Nuove serie (proposta del 6/12)

Dopo le «Leggende di corsia», Achille ha chiesto idee ancora più creative. Dieci idee proposte; Achille ha scartato la 2
(Ex voto) e la 5 (Tarocchi) e ha chiesto di sviluppare le altre otto.

- serie.json: per ogni serie look, voci, formato, dieci puntate, copione del pilota, chiusura di Achille (testi di Claude).
- img/: copertine di prova Higgsfield gpt_image_2_6, 16:9 (8 x 0,75 crediti).
- pagina.py → index.html, pubblicata: https://claude.ai/artifact/9dcUrsNGj9q5AuvvbGXSBH
- In attesa delle scelte di Achille: quali serie produrre, voce, account HeyGen, destinatari, date.

## Scelte di Achille (7/12)
- Tutte e otto le serie. Voce: ElevenLabs diretto, eleven_v4 (narratori dalla libreria, Achille nuovo 1 in chiusura).
- HeyGen: connettore (account 1), avatar «Aki with a lapel microphone» scontornato nella chiusura.
- Solo AOUP. Prima gli otto piloti, mandati ad Achille; poi le altre nove puntate delle serie approvate. Niente Robin per ora.
- Si parte finito il video «Permessi studio 2027: è uscita la graduatoria».

## Piloti: piano di produzione (7/12)
Ordine: bestiario, atlante, ombre, radio, popup, noir, mani, opera. Testi: `pilota`, `scene` e `achille` di serie.json
(scritti da Claude, approvati come proposta il 6/12; si segnalano di nuovo alla consegna).
Narratori dalla libreria ElevenLabs (italiano), da confermare all'ascolto della prima presa:
- bestiario (grave, da amanuense): Dade M «Mysterious Suspense Narrator» crp9JXf4ooIgqN7mGOp9
- atlante (caldo, diario di viaggio): Tommaso Eramo l8vQQC0zE2DCDPdibD4n
- noir (roco, ironico): Roberto «Deep Italian Male Narrator» 32vqZVYOe7sQVGys0soJ
- le altre (narratrice dolce, maestra, radio a tre voci, recitativo): da scegliere al loro turno.
Chiusura sempre Achille nuovo 1 (KerPEYZvLEWNATg4AARX) e avatar «Aki with a lapel microphone» webm scontornato, contatti AOUP.
Stesso motore del reel «Permessi studio 2027» (progetti/pdro-permessi-studio-2027-graduatoria/monta.py), adattato al look di ogni serie.

## Pilota 1 · Bestiario «La Chimera dello Straordinario» (7/12)
Cartella `piloti/bestiario/` (monta.py, voce.txt; lavoro/ e output/ fuori dal repository).
- Voce narratore Dade M, flow T0DKFFiTjpXuc8InStOc, presa A EuctQ0G9F59lbrpyKIbj (64,7 s → 57,7 s con atempo 1,12), 842 crediti a presa.
- Chiusura Achille nuovo 1, flow l3umbeO4x35Ov3yf3gdR, presa A Sfo0HnlvLPc50FZF02n3 (14,3 s), 222 crediti a presa.
- Immagini Higgsfield gpt_image_2_6 9:16 (6), animate con HeyGen connettore image_to_video 1080p 8 s:
  621190bfe28e4f7fbf60c8e401c74cf6, 0c4a8aec261941859052514275f0cf8e, 34f8a7b665b14d5587bba577c0123a5a,
  6ba2ced55f724bcc834925b25465da3f, 37a4698e7f154ce8a6f4a42f1aba6699, 695523dfd65b4169bd1b13ab132f8abf.
- Avatar: audio asset 65553f21e95748c3938256d234862334 (NON accelerato), webm 69e24ef4ceca0e068e38d0331ad796cb;
  nel montaggio il webm si accelera di 1,12 con setpts.
- Musica HeyGen 7da4ce7909324665bb88c3d003c365ed (liuto e flauto medievali), voltapagina 9b77ef762e4f45f2 a ogni stacco.
- Scene più lunghe della clip (8 s): avanti e indietro, non rallentate.
- Video finito: 72,4 s, −14 LUFS, archivio asset c44549cb146746e4a4c336c546c8b9fc, inviato ad Achille.

## Pilota 2 · Atlante «L'Isola del Part-time» (7/12)
- Narratore Tommaso Eramo, flow wFKb1Jw4qMJtBDPaBb6x; chiusura Achille, flow e9T78qShng7LZ33rR8h6.
- Audio di chiusura caricato già accelerato (1,12): il webm va a velocità normale. Prima clip del 3 vira dal seppia al blu: accettata.
- Video finito: 51,2 s, −14,8 LUFS, picco −1,5; archivio asset 01637a62f2b54f2296d228f1592fbf6f, inviato ad Achille.

## Pilota 3 · Teatro d'ombre «La lanterna» (7/12)
Cartella `piloti/ombre/` (monta.py, font IM Fell). Cartigli di carta nera a festoni; il telo si spegne e si riaccende fra i quadri.
- Narratrice Serena PS6wM7QnnPTUDE3t4bbl, flow PA7Q1U9afzFmWpCa35PA, presa A JMSk9zF0Jxb4iKQfJc03, atempo 1,06 (42,2 s).
- Chiusura Achille, flow NdnrnUIptHHy2kwsxkYw, presa A qFsCsO9VjJa0k9G4yr6o, atempo 1,12 (10,65 s).
- Clip image_to_video: dfc6527ed6a74fc19d3d9af60368d505, 62345956549445779e81bc05ca068df3, b768ef8ba0b74483a5056c124b61fefe,
  3204d0be3ea44ebc8af969a3ab4e1d37, 5b909f77c6bb470d98135c6d2bf23a29, 70bb64517507482684665d6cea8d39de.
- Avatar: audio asset ae6cc111348d4993b7e096ab439ccd6d (accelerato), webm 11e104c132f8d2f8a3e1d94a19fabb49.
- Musica HeyGen db40ee75415c40218439e80f6ae31070 (carillon e archi), whoosh 00caa739b2b0a74c agli stacchi.
