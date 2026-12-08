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
- Video finito: 54,3 s, −13,9 LUFS, picco −1,2; archivio asset 427f27eadaeb4c0bb6206d97525c1375, inviato ad Achille.

## Pilota 4 · Radio Notte «Sintonia» (7/12)
Cartella `piloti/radio/` (voci.py monta la traccia del radiodramma, monta.py il video; font Tektur, Instrument Serif, Work Sans).
- Voci eleven_v4, flow MXabXHchXNGEIoTijmjR, una presa per voce a velocità naturale, battute ritagliate coi tempi delle parole:
  speaker Andy M DLMxnwJE0a28JQLTMJPJ (presa m67QMDtYfuIXORtbDPaP, filtro «radio»), Elsa Rossana MuTiG4dbrEGYEy3XP4iP
  (reipBSkmN29zoOOCfQN1), Dario Leonardo 0LVgsGv7iIw8nIYdxLEw, accento veneto (3lPCXFEcvXZYiKxw54lx);
  Achille NLXlLpVxZmrSQBE5CoRF, atempo 1,12. Costo: 270 + 348 + 211 + 172 crediti.
- Immagini Higgsfield gpt_image_2_6 (personaggi sempre di spalle o solo mani); clip image_to_video
  5a14b779084048d588d021d3d007351f, 14d6c22bb11240b9b52707b2eacfb6f6, 4549878e57f842048b4d47d86cb19eb7,
  b7a26d33996147cc98725796ca412dc7, 2e6e7a8a329847f1a301e34f66c252d9, 9e4c787948764ea6a84815377feb730a.
- Avatar: audio asset 7936a5dcaef94159aedf9f977b5d1441 (accelerato), webm f3aa1346e35a2f658896629b581a26f3.
- Musica HeyGen 840e359d8fe743bbbbe5d6c5dfa25845 (lo-fi jazz notturno, 30 s, tre giri incrociati); rumori HeyGen: bip
  fdf2e61f3bb914d2, fruscio a2f560c12861f5a8 (anche agli stacchi), passo 19bd1766de8cc714, drone f36cf186798d8d4c;
  sintonia della manopola generata con ffmpeg.
- Sottotitoli con il nome di chi parla e didascalie dei rumori: si capisce anche senza audio.
- Video finito: 59,7 s, −13,9 LUFS, picco −1,3; archivio asset eb91f30cf65f420194fb60daa150d6c9, inviato ad Achille.

## Pilota 5 · Il Libro pop-up «Il cedolino» (7/12)
Cartella `piloti/popup/` (monta.py; font Bricolage Grotesque, Lora, Nothing You Could Do). Cartoncini colorati che saltano su con un «pop».
- Maestra Lea V4hbKpM9VBIJ9lKaWBjM, flow gSpHYUz51t7SbKNmIIa3, presa khtdklOouL3iQtEHpqva (42,9 s → 38,3 con atempo 1,12), 612 crediti.
- Chiusura Achille pwTsohsF0Byp3ZIW2dyR (148 crediti), atempo 1,12; audio asset 1d0a6b5e9af44ead88d491ea9b348ee3, webm a7d226db32e757b020310d80fdaab79e.
- Clip: b05b0a5a440c4c1b9660d6b5cdb2337d, b77cb262a75f4d098dc6abc6f2a9c3e0, fc85dffa64864facbd1df732b3fb12a1,
  bdf01e636d2a4bb794beacc3fba1e3e1, cdec2e3d98454fd9b79a9ad0dc88a700, ff06f120fb8944ce840a6f91e602fa31.
- Musica HeyGen 6453a0aba8804c9993de56e51f8e6c90 (glockenspiel e chitarra), voltapagina 9b77ef762e4f45f2, pop 13175e257d71f2fa.
- Volutamente generale: nessun codice o importo, come chiedono le note della serie.
- Video finito: 48,8 s, −14,7 LUFS; archivio asset 6d17b8019f93457ba910f5e95de8f58f, inviato ad Achille.

## Pilota 6 · Noir di corsia «La donna che non prese le ferie» (7/12)
Cartella `piloti/noir/` (monta.py; font Gloock, IBM Plex Mono, IBM Plex Serif Italic). Bianco e nero, l'unico colore è il rosso dei timbri.
- Narratore Roberto 32vqZVYOe7sQVGys0soJ, flow qpzJzeJQovrxZFJGqu5P, presa Ke7cFWBnIpro01OOjBR8 (→ 38,6 s con atempo 1,12), 749 crediti.
- Chiusura Achille pyUIy3iRjqC4NNu0FN7j (163 crediti), atempo 1,12; audio asset 8c02206e18d146d4a470bcdb32dbe316, webm d07ebfbebd5769414f551056a9d240bc.
- Immagini 4 e 5 rigenerate senza sigarette. Clip: 19a70b0bb8a94c45b8180e1565786dc0, 9ab8c294f8f740c3a53f909e0ce09142,
  767c77b30da048c29dd7d1413a183292, 778abf19039a4dada0fb35640cd58e44, 4375ba38df94457ca50eb1d7c816365e, 90aefe8f5fa1436aa34b26e91b96b95a.
- Musica HeyGen 189c6f06c39947ab921183b43c7252b0 (jazz noir con tromba), tasto di macchina da scrivere fa6fa6ac02aa27fe agli stacchi,
  pioggia generata con ffmpeg sotto tutto il racconto.
- Video finito: 49,3 s, −14,3 LUFS, picco −1,4; archivio asset 5a778b1399724c7a87e071eef7d69e38, inviato ad Achille.

## Pilota 7 · Le mani «Le quattro del mattino» (7/12)
Cartella `piloti/mani/` (suoni.py monta i suoni, monta.py il video; font Instrument Serif, Jost). Solo mani, nessun narratore.
- Frase di Achille fuori campo, Achille nuovo 1, flow 2ax2ACHZhyPvL0mw4z4U, presa SUflCTOKlkrvw8Hst3ax (5,4 s, velocità naturale), 88 crediti.
  Come vuole la serie l'avatar non compare: nessun credito HeyGen per l'avatar.
- Clip image_to_video: d8835fd3869f44b5b8e400d6a50bae4c, 95bf4deccc794fa19764823f6f74faed, 1a4e57ebbd6f44b4bf96cad17d476bd3,
  eeae1035324a4ee6b2ccbb726e61dc32, f2f2b9c6ca7d45068fb3808da9df350b.
- Suoni: ronzio e acqua generati con ffmpeg; bip fdf2e61f3bb914d2, clic 09a80f87b76086e4, uccelli all'alba 527e4d439314ac50.
  Musica solo sull'ultima inquadratura: pianoforte HeyGen 692f75d19ba1459592f1c5fc60d7aa79.
- Livelli: è quasi muto, quindi prima del loudnorm un limitatore sui picchi (`audio()` in monta.py); ambiente fra −22 e −29 LUFS, voce e piano a −10.
- Video finito: 34,0 s, −14,9 LUFS, picco −1,2; archivio asset 63b044914afa45f7bc3171c7c2ef3c8d, inviato ad Achille.

## Pilota 8 · Opera buffa «La Traviata del turno di notte» (7/12)
Cartella `piloti/opera/` (voci.py monta la traccia, monta.py il video; font Cinzel, Cormorant Garamond). Flow ElevenLabs ZmEfIkvVb9HCVa1Dqe1r.
- Prova di canto fatta come chiedeva la serie: ElevenLabs Music eleven_music_v2_5 canta in italiano il libretto dato nel prompt.
  Aria di Violetta loBjANMpjoRoEVh0gWT9 (30 s, 900 crediti; la trascrizione sente «giorno» al posto di «turno» nel primo verso),
  coro e finale odaxYj4G9FYEDM1USWje (30 s, 900 crediti, parola per parola). Trascrizioni di verifica: 165 + 165 crediti.
- Recitativo Dade M crp9JXf4ooIgqN7mGOp9 oBAlO9jyXG5nCnajm2oh (104 crediti), velocità naturale.
- Chiusura Achille OqyHneRSJnCtxlu7Difq (162 crediti), atempo 1,12 (+3 dB nel mix); audio asset b8f6870df2e44cebb497bb6dd76e303e,
  webm c267c5691f3dddf6a6101402f9ced2ce.
- Clip: 22b3dd9fee504e7e8826c60743f93713, 0f1a4a7fc2fe46b4a187809533dbcdd5, 8afe8853058d4f5cbca691fd89bc4fe1,
  a302d7677d194550830f7f6d1c7ef5e7, da6d9c86ecd54368b725e978f358e8c9, 27bae8dd00a245c383d6853a8c203d80, ef6a6129b2224fa8b2bb084088a91af0 (scena 7, coro).
- Musica HeyGen: preludio pizzicato 451765a484b349b8addfda6fbe47cca8 sotto il recitativo, archi 008897bb97e148ad801cf0c7f413ae11 sotto Achille;
  applausi 0a051ee00d11c49e dopo l'aria e dopo il finale.
- Video finito: 80,0 s, −14,1 LUFS, picco −1,1; archivio asset 23908fe36bee47a4af181b6f1bc1b54f, inviato ad Achille.

# Le puntate (dal 7/12)
Achille (7/12): «porta avanti tutte tranne il bestiario e al suo posto vai avanti con le favole gotiche» = nove nuove Leggende
di corsia. Una serie alla volta: atlante, ombre, radio, popup, noir, mani, opera, poi le Leggende. Immagini con HeyGen
`create_image` (account 1, gpt-image-2.6, 9:16: **2 crediti l'una**), clip image_to_video 8 s 1080p sullo stesso account.
Cartelle in `puntate/<serie>/NN-slug/` (monta.py nel repository; lavoro/ e output/ no). Testi scritti da Claude, da segnalare.

## Atlante delle terre di corsia
Copioni in `puntate/atlante/copioni.json`; stile comune in `puntate/atlante/stile.py` (font, carte, legenda, chiusura),
`scarica_clip.py` scarica le sei clip e fa il foglio di controllo. Musica e voltapagina quelli del pilota.

### Tavola I · Il Mare delle Notti (7/12)
- Narratore flow D6Mf68pmHQEnEyVH4ogO (632 crediti, 38,7 s → 34,6 s); Achille flow rivPzmS5yYAHB3u1MMsf (153 crediti).
- Avatar: audio asset 0c0826bc4eed43b6bcc4638f4f65b29d (accelerato), webm 3895eea5667d4fa53c7f4e6c48af29dd.
- Clip: 9b573ffcd3b54892844371839e9d101c, 0502d547c7f04b9dbb48247dfdb5d58d, b9b7a4bb1247453ea2f75894ef02e8d1,
  7ae4edcf60004475be4a47ffc302008a, 635421ecc5fd4f51b1c43d88ce4ab8df, b9d0869d78784bd280e964c91df3ba73.
- Video finito: 46,4 s, −15,0 LUFS; archivio asset 434ab754951a40bea596dfac07c345d1, inviato ad Achille.

### Tavola II · I Monti del Turno Doppio (7/12)
- Narratore flow Y751ADk5AUzxus3h1DXF (615 crediti); Achille flow GhyuJxKHb8FqJxsoIfRI (154 crediti).
- Avatar: audio asset da1991039ad1440ba409d3cf9a499e5a, webm 9e90921874b1c9cc5cd09b1fa9a093f8.
- Clip: 13b33ef1b9a4422883ca8aa885e26968, 79330bfceec04135946b3bbf36799c37, 6df849aaac3f4251a38ac2cf5fa8b124,
  0223ea035faf4c72b32207e28e1ecb08, 30ce829d925649c29fa7c25d05697ae2, d1eca59a63544e81a83908aea4bc01b7.
- Video finito: 46,3 s, −14,8 LUFS, picco −1,4; archivio asset e291323d047c40bfa4282e7fe7958895, inviato ad Achille.

### Tavola IV · La Palude delle Graduatorie (7/12)
- Narratore flow rdYks7e6ltP5W4pE9hTr (658 crediti); Achille flow kN2GwrH7I4zP93Q5V2bs (171 crediti).
- Avatar: audio asset ca22bd7026134213929f9482503ed0f2, webm 71bcd77785fe3586bf0687ae7a888875.
- Clip: 8752d778403a474cbf2ce7c8b45b81bb, a799d57766de4b4db2d4ccda2479cf28, d263d1b0a01a44a190f3feb0bc282586,
  7d49da8700034f4289e144748f887f6c, 8c3081df0e254936a4a2a8dcb3623ac5, 40e8d1c0e0d144fba4df81301976539b.
- Video finito: 48,3 s, −14,9 LUFS, picco −1,5; archivio asset 6b7111d0a138484786650f8245b05483, inviato ad Achille.

### Tavola V · Il Deserto dell'Organico (7/12)
- Narratore flow LifyznGGcAEuUAHPVa0t (653 crediti, 40,8 s); Achille flow uG7cqkgAIieDdJPCO590 (150 crediti).
- Avatar: audio asset 44485ff50e7c44a2aa4c04a175f222fd, webm 603ba2267195bf7c62a8eb70bb9e6c9a.
- Clip: c214fcdd1a594faf9efa705d93ab1f03, aea0429775534036b37088f0b8d58fc5, 5c7cfb6a436f410399b887e43d1fedf8,
  82ce8496ea3c4cf5bacf66b299254eb6, 7c86303ac7714b74b91c37b429f68f05, 03271bb16af749f3a12505673ff47aea.
- Video finito: 48,1 s, −14,8 LUFS; archivio asset cfa69fa1716e48c0b3f8974f4adcc465, inviato ad Achille.

### Tavola VI · Il Porto delle Ferie (7/12)
- Narratore flow nBdR5J0fr11DkYQJSevk (641 crediti); Achille flow hOJp94q2wsTt7iSfw4JS (140 crediti).
- Avatar: audio asset 87fa84e632694512b36d2ea5253edb7a, webm b46c64228a3db0baa3409a8c858748d8.
- Clip: 7d9a812b60464ddba69d74254022bf37, 6c9662e9df6c47239fee492d37d8316a, 22e2705027e04c4e9e63345c5a768aab,
  8f4a8a45ecd84dd794268a84bf593a7e, ea47e5682adb4af59a53d825585a7fff, 25a66ead27604865ad6ed3d18b28957d.
- Video finito: 44,7 s, −14,8 LUFS; archivio asset 97bdff6922fb4ce28230f873aaffce9f, inviato ad Achille.

### Tavola VII · Lo Stretto dei Permessi (7/12)
- Narratore flow jqKayWeg9H7fFPs82Kj3 (633 crediti); Achille flow bbSSs2kFC1NnuUO0Pl6g (165 crediti).
- Avatar: audio asset f4d3a7a605ec439abc8d335ec73f47dc, webm fb2458d3d2358ea8c14f65ffd9329f2e.
- Clip: 8db63d8a1f144c4ab7cb80d93a09af6d, a444e764947a466f8e002ea3377478ce, 7c73aa8023ea492fa02e8d556d407169,
  ce91bdc28bb0407ba17fb1d2801bf63e, 09a39b5b79ee401eaab40c0e13f2c747, 8412ecb01b3842ed889227341f7c9ccb.
- Video finito: 46,9 s, −14,6 LUFS; archivio asset 81e7c73c54a34809957dea47e162cd6a, inviato ad Achille.

### Tavola VIII · La Foresta dei Moduli (7/12)
- Narratore flow dXaU7lOF5ES8hUBOABud (633 crediti); Achille flow L5L3bWwT9KaFvl1ebqnb (143 crediti).
- Avatar: audio asset 1ee0e7d93e3a4498b11247d4807f75ff, webm e6e5bf064e5b7fafb8a48a6939592026.
- Clip: eafece0681f54f0c96ed570390f12c1c, 787e984abab2483b93b8cd7d4aab49cd, 88695109609e4ed0906c3dc53cb52a0c,
  8dede78238fa4300b4fd8c14e91703b7, 0b4d810a1d6e4e619dd98b044bbb1aed, 9ab9dbdea81b40db8ee907c244658436.
- Video finito: 46,0 s, −14,8 LUFS, picco −1,5; archivio asset 9696b333d2254029ad4292d354e4c611, inviato ad Achille.

### Tavola IX · L'Arcipelago della Formazione (7/12)
- Narratore flow SeE3NubXqP3QJfWhn095 (624 crediti, 37,7 s); Achille flow gY054Nh2tiaOXGMl3dq2 (154 crediti).
- Avatar: audio asset d022256421974d178eb7120d24ec503c, webm 99a8e06ef5efb295708b35e055388543.
- Clip: d59c3680c4db4c9090f3683ce8b7fbe6, fc8c94914b0b43e58822593fc381c569, 08eda9b1183b4bc294a03807b3ff40be,
  4463327e1b1047ea9bf8774159caddc1, 0f02bfdf44e04a799f6c6753f1224c3e, 8426904dc0c8401397dd74b52a2c6b9f.
- Video finito: 44,6 s, −14,8 LUFS; archivio asset c2cb8655c73546178b17cefa5815f37b, inviato ad Achille.

### Tavola X · La Terra di Noi, finale (7/12)
- Narratore flow BRl46b5IQueazEAvxi0c (572 crediti, 36,2 s); Achille flow aybvcXiDeSnukjGK44VQ (142 crediti).
- Avatar: audio asset 6ab2859732324696a624dd74891b60af, webm 51cbba41132ebaeb06458c877f32b39d.
- Clip: f48835c5653144889ac79ffce033b1d6, 21cfb3004f284282bc170bc477ea3650, fd257571cb5d4ddf9a14698fd00a0be9,
  3da8fefc25ea4c8dbfaab08bad2f962b, 1843fd2bfd634af9928b60cea463b964, ae58790acb4a4f4faf1e41d90fb1d5a2.
- Video finito: 42,8 s, −14,6 LUFS; archivio asset de790f19ca8b44958deb7f01f745d738, inviato ad Achille.
  Con la Tavola X la serie Atlante è completa.

## Teatro d'ombre (puntate 2-10)

Copioni in `puntate/ombre/copioni.json`, **scritti da Claude, da approvare**. Narratrice Serena PS6wM7QnnPTUDE3t4bbl
(atempo 1,06), chiusura Achille nuovo 1 (atempo 1,12), avatar e6d73d660d354b94b0a50c9692b7c34e su connettore HeyGen,
immagini HeyGen gpt-image-2.6 e clip heygen-video-1 8 s 1080p. Grafica comune in `puntate/ombre/stile.py`.
Attenzione: `monta.py` riusa `lavoro/montaggio/grafica.mov` se esiste; dopo una modifica alle scritte va cancellato.

### 2 · Il guardiano delle chiavi (7/12)
- Narratrice flow wPeVleGPijaoVB9qnTK1 (574 crediti, 36,1 s); Achille nVhrE8tA5VIWGObPhvGa (172 crediti).
- Avatar: audio asset c1725953a7c0461cb4252fba99473c0e, webm a775815275cde0c9ff13bd6db81f101a.
- Prima versione con cartiglio e morale fuori dal bordo: corretto `chiusura()` in stile.py e rifatto il render.
- Video finito: 46,2 s, −13,6 LUFS, picco −1,4; archivio asset d534955a70d54913bb25f8b38d23a739, inviato.

### 3 · Il filo (7/12)
- Narratrice flow QBnI1XNxKk0BspXtKuOC (596 crediti, 37,9 s); Achille WnCX26VRtASKf5Xh6R80 (149 crediti).
- Avatar: audio asset ca094832640c4660a75d8ea79834528d, webm 63f8b7e97336d73f539d0be3d2554dce.
- Video finito: 46,2 s, −13,6 LUFS, picco −1,3; archivio asset 49946568436a4c19908d18fd2510222b, inviato.

### 4 · Il pozzo delle ore (7/12)
- Narratrice flow D3ilaK9nZgqwgVGtJMeq (596 crediti, 37,3 s); Achille EJfEopNenuSoYFM4B6k7 (142 crediti).
- Avatar: audio asset 445da4ecbfa349ae8e973432a1e314c1, webm 98f8446fcad68795a3b1c1cc31fc60b2.
- Video finito: 45,6 s, −13,5 LUFS, picco −1,4; archivio asset 28a749fcf9944deaa42fbd5795b43825, inviato.

### 5 · La scala senza gradini (7/12)
- Narratrice flow 8EN44MTFL4cJ1WccwJcu (592 crediti, 36,6 s); Achille y6pI99Fjxwegf4Rqob3E (161 crediti).
- Avatar: audio asset 42e83d6402a1446489df34502deb6d52, video 9afb87b8253c39141addf472780f7db6.
- Video finito: 46,6 s, −13,7 LUFS, picco −1,4; archivio asset 454c647736174b6da624a6c46d7c367f, inviato.

### 6 · Le due ombre (8/12)
- Narratrice flow i8H7jWonyM229sGCZYh6 (581 crediti, 36,4 s); Achille APtsdg2t9kr9feVozOLv (164 crediti).
- Avatar: audio asset 2ebade1675c343c9ba346886e9bebae2, webm 08074d198ce7b61cfb853e9a66058b9c.
- Immagine 3 rifiutata dal filtro (ombra che «schiaccia» l'uomo): rifatta come ombra sul muro. Immagine 6 rifatta perché
  aveva forme simili a virus.
- Saldo HeyGen account 1 all'inizio della 6: 2.725 crediti premium (rinnovo 5/1/2027).

- Didascalie: tolte due frasi tra virgolette inventate («Sarà colpa mia?», «È normale»), sostituite con parole della narrazione.
- Video finito: 46,6 s, −13,7 LUFS, picco −1,1; archivio asset 6e45296759a446b6ad215a5d2225fa31, inviato.

### 7 · Il ponte di carta (8/12)
- Narratrice flow iFGrNG1j9ir9TrxWaIU0 (573 crediti, 36,3 s); Achille pzLPpuDG1wnA9pYGsote (140 crediti).
- Avatar: audio asset 33c5a881de454f49805a67effba70371, webm d21a7f7410e8548e42fd8e3c81048054.
- Didascalie riallineate parola per parola alla narrazione («Ne aggiunse un altro…», «cominciarono a passare…»).
- Video finito: 45,6 s, −14,1 LUFS, picco −1,4; archivio asset 4873acaf0f294a268cc5b75eb78d1d07, inviato.

### 8 · La voce nel muro (8/12)
- Narratrice flow N01fPvoqHz7usrqPT6wv (603 crediti, 36,9 s); Achille TEqaBlFJ41jJXt3UenLM (145 crediti).
- Avatar: audio asset e325b3b3e46d495f8a1f0533f55387da, webm 3297c1270b0c2127f5c41cd75e8cb575.
- Immagine 2 (aggressione verbale): nessun contatto fisico, solo il dito puntato e le grida; passata al filtro.
- Video finito: 46,6 s, −13,6 LUFS, picco −1,3; archivio asset 9c994eb78b404caeae8eb06ed37cc750, inviato.

### 9 · Il seme (8/12)
- Narratrice flow i5Xz4KBxYlDcONv8Lw9u (576 crediti, 35,6 s); Achille dEOf95tL2mkd5SEoEOPx (150 crediti).
- Avatar: audio asset 46d6a04780eb4a63b59c6e923871303b, webm 6181e13b9dd8331472758c929648ba71.
- Immagini: il seme e l'albero hanno un piccolo volto disegnato (stile favola), tenuti.
- Video finito: 45,2 s, −13,6 LUFS, picco −1,3; archivio asset 1fb619cc0dc742fd89c4f4ae96949d3c, inviato.

### Teatro d'ombre 10 «Il cerchio» (8/12)
- Narratrice: flow ia0eAp7WArOXMouyXJZB (583 crediti ElevenLabs, 35,04 s); Achille: flow NJMrD0jHSpGlVc6ea37m (144 crediti).
- Audio avatar: asset a1d78fe2679b48de8f5a5b5a77964eb4; webm 5b41eb0aafac85adfefca8256573e46c.
- Risultato: 44,4 s, −13,5 LUFS, picco −1,4 dBFS. Archivio: asset a91e0eb1460142659f0476d190415409.
- Serie Teatro d'ombre completa (10 puntate). Testi scritti da Claude, da approvare.

### Radio Notte, puntate 2-10
- Copioni in `puntate/radio/copioni.json` (scritti da Claude l'8/12, da approvare).

## Radio Notte, puntate 2-10 (motore in puntate/radio/)
Voci ElevenLabs diretto eleven_v4 (speaker Andy, Elsa Rossana, Dario Leonardo, Achille nuovo 1), una presa per voce; tagli
coi tempi delle parole in `puntate/radio/parole/`. Immagini dal connettore HeyGen (gpt-image-2.6, 2 crediti l'una).
Dal 8/12, su indicazione di Achille, **avatar e clip con la chiave API** (portafoglio API): 3,95 $ a puntata
(avatar circa 9 s + 6 clip da 8 s). L'avatar via API esce 1920x1072: il taglio segue l'altezza del video.

### Radio Notte 2 «Il messaggio delle tre» (8/12)
- Voci: flow eZsNAiQiQAOPa0WWPlW3 (speaker, 251), YWn1iQMevdTJx7Ve2QdF (Elsa, 193), t8Q3S31zvh77qK1ULCXC (Dario, 270),
  KbAAH35VhptkqaNvcLpq (Achille, 153).
- Avatar API: audio 52f8393d19ab415f90a5de3451acd7b0, video e1a336fde7153f2debf17e8c8ea84e03. Saldo API 130,22 → 126,27 $.
- Risultato 55,8 s, −14,0 LUFS, picco −1,3. Archivio f9d7825154b14321a4279df48111862f.

### Radio Notte 3 «Chi chiama» (8/12)
- Voci: flow AcjmTgUPyfRQKZJlcXKi (226), 1JFw2WouvJsWlkbeqEcN (169), qOXKeOYzWFcFPHhScmpF (233), r27bYB3zy0bACa4QdtTY (151).
- Avatar API: audio 6b3a3872dff5497984e25dc65c99e618, video cd2084a39bfdf068b42c010310e70297. Saldo API 126,27 → 122,32 $.
- Risultato 53,0 s, −14,5 LUFS, picco −1,4. Archivio 3c7e72c9afba4804a73174c3ed9338a0.

### Radio Notte 4 «Interferenze» (8/12)
- Voci: flow vvT6FJUnCy2v9xoYrRXW (speaker, 226), N0pZNMkuIZuJLJgL1qPZ (Elsa, 192), ZCDHmXHa8aJOfYhuAIEF (Dario, 131),
  mIPj97veqHWxpzyr3rXP (Achille, 154).
- Avatar API: audio cae1b7563c1143ed81cbd254e37e4077, video ba6c1cf39af88ac9ac3979c5b9ab2182. Saldo API 122,32 → 118,40 $.
- Risultato 47,8 s, −14,4 LUFS, picco −1,1. Archivio d817bd014f8f4fd192f9307b6f50cd18.

### Radio Notte 5 «Il notturno che non finisce» (8/12)
- Voci: flow BRK2C6IZffsVmHpoxjtK (speaker, 240), v1TjAJs353crWFwv9dJu (Elsa, 160), h9xhEEUuG5ZSPLnR9SoN (Dario, 187),
  6DYMtlwyWFhUcgcU2CQj (Achille, 139). T_ACH 38,57, durata prevista 48,8 s.
- Avatar API: audio 4ea7f544114b4978aadf5b257bce8c47, video bb76646874a69a9edd990726fcdb9f9e (0,32 $); clip 3,60 $. Saldo API 118,40 → 114,48 $.
- Risultato 48,8 s, −14,2 LUFS, picco −1,1. Archivio 3a0a6b4c90dd452f9e9fac65b3c961fe.

### Radio Notte 6 «La lettera» (8/12)
- Voci: flow RLUAahpVQrCNAV99m2sg (speaker, 198), kyYpeCavDqwauqs3Uobw (Elsa, 199), RxLT5pZkfkHCOiWL5JJP (Dario, 107),
  cZY64aKw9sWh5XIDDjgK (Achille, 160). T_ACH 35,48, durata prevista 46,3 s.
- Avatar API 0,35 $, clip 3,60 $. Saldo API 114,48 → 110,53 $.
- Risultato 46,3 s, −14,4 LUFS, picco −1,4. Archivio 730610208eb14962b66c200b832cfb60.

### Radio Notte 7 «Silenzio radio» (8/12)
- Voci: flow 3zkEUAwFnQKbix96h3nv (speaker, 233), 2ck497FmZKPxLhJup4px (Elsa, 167), zt3ePROFmEHnToxSNZmY (Dario, 129),
  NIyNeFSw0dsarifPB8x4 (Achille, 123). T_ACH 39,36, durata prevista 48,7 s.
- Avatar API 0,28 $, clip 3,60 $. Saldo API 110,53 → 106,65 $.
- Risultato 48,7 s, −14,3 LUFS, picco −0,9. Archivio b126fb4b51744fd8a54083af026fa539.

### Radio Notte 8 «Il coro» (8/12)
- Voci: flow 454xnpHRlsIkqWGDVUl2 (speaker, 214), OY3IvzcjKr4AMM3aDpFe (Elsa, 139), IpZRObya2MvgAkduq59z (Dario, 220),
  KXrIAXHKs8t2YoiXP50j (Achille, 146). T_ACH 36,83, durata prevista 47,7 s.
- Avatar API 0,35 $, clip 3,60 $. Saldo API 106,65 → 102,70 $.
- Risultato 47,7 s, −13,8 LUFS, picco −1,1. Archivio b15e2d8179c94b53b696c3fc5e705f69.

### Radio Notte 9 «L'alba» (8/12)
- Voci: flow hZIUEf4cpONz1T254Goo (speaker, 238), 5GdeSOIEpeqYifMYBXLx (Elsa, 94), 5ceZUe9HcZlcFaRkq1O7 (Dario, 217),
  bHtsONPUcsWxVLofnhLE (Achille, 154). T_ACH 34,62, durata prevista 45,7 s.
- Avatar API 0,35 $, clip 3,60 $. Saldo API 102,70 → 98,75 $.
- Risultato 45,7 s, −14,0 LUFS, picco −1,1. Archivio cc7a810b65934eb6a5e6368922aca472.

### Radio Notte 10 «L'ultima frequenza» (8/12)
- Voci: flow bZJPug3tVn9zdVATCTx3 (speaker, 228), N9xk5CxvF7Q4FHCPQbgL (Elsa, 241), 8A0yFnq1xApWHldBDc89 (Dario, 107),
  uuquCteDqIfxmaV6DmDy (Achille, 143). T_ACH 36,27, durata prevista 47,2 s.
- Avatar API 0,35 $, clip 3,60 $. Saldo API 98,75 → 94,80 $.
- Risultato 47,2 s, −14,3 LUFS, picco −1,4. Archivio 5cc859bfe15744a0b7629a6e5602a762.

**Radio Notte completa (8/12):** le dieci puntate sono finite e inviate ad Achille, testi scritti da Claude da approvare.
Prossima serie: popup.

## Il Libro pop-up (dicembre 2026, solo AOUP)

Testi scritti da Claude, dati dal discorso dell'assemblea del 7/12/2026 (ipotesi CCNL 2025-27 in attesa di firma
definitiva). Tre temi sostituiti perché non coperti dal discorso: cambio turno → «Il tempo che conta», infortunio →
«L'aggressione», formazione obbligatoria → «Il buono welfare». Voci eleven_v4 ElevenLabs diretto (Lea + Achille),
avatar e clip con la chiave API (account 1), immagini dal connettore HeyGen.

| ep | titolo | durata | asset d'archivio |
|---|---|---|---|
| 2 | Il permesso | 52,3 s | 693d499cc0a84629b7ed735887aff24b |
| 3 | La graduatoria | 50,4 s | ee7435a33f7245f69388ed2283661b8c |
| 4 | Le ferie | 57,8 s | 3c01610173de482198c1658a611c56f0 |
| 5 | Il tempo che conta | 52,4 s | fd4ee729ad3e4264ab93fe9689a940ec |
| 6 | L'aggressione | 50,8 s | c6b564841ebf49d1b3790b1a0f8cf16d |
| 7 | La progressione | 54,3 s | a3009e30fdb44fc39a86d069a2c3ed46 |
| 8 | Il buono welfare | 55,9 s | bbf9bbaa9daa40f0bd1b0cfd9d10acb4 |
| 9 | Il part-time | 54,2 s | e7fec6f0a9ae45d6bfb5731da4e91f61 |
| 10 | La trattativa | 54,7 s | 84227555fd4e42aaa470d075aeb37ce6 |

Serie chiusa l'8/12/2026: dieci puntate (la 1 è il pilota), voci ElevenLabs diretto eleven_v4, avatar e clip con la chiave API
dell'account 1, immagini gpt-image-2.6 dal connettore HeyGen. Nessuna programmazione su Robin. Attenzione ai glifi: «→» non
esiste nei font della serie (nell'ep10 usciva un quadratino, corretto in «da … a …»).

Attenzione: `comune.py` riusa `lavoro/montaggio/grafica.mov` se esiste. Dopo aver cambiato un testo in `monta.py`
va cancellato quel file, altrimenti il nuovo render riporta la grafica vecchia (successo con la didascalia della 4).
