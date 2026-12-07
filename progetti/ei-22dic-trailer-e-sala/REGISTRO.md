# Eredità Invisibili 22/12 – trailer e video di sala – registro

Pacchetto `Eredita_Invisibili_22dic_Trailer_e_Video_sala.zip` (6 trailer + 14 film di sala per l'incontro del 22/12).
Testi del pacchetto non modificati. Voce e clip generate il 6/12 sera nella sessione «GENERATORE DI VIDEO AVANZATI»
(morta per disco pieno), recuperate il 7/12 senza rigenerare nulla: tutti gli ID sono in `ID.md`.
Ordine del pacchetto: prima il trailer 1 e i film 02 e 14, poi **OK di Achille**, poi il resto.

## Trailer 1 «Il tirannosauro» (uscita consigliata mar 8/12 ore 21)
- **Voce**: ElevenLabs diretto, «Achille nuovo 1», `eleven_v4` (regola del canale; il brief chiedeva multilingual_v2),
  presa `dox55gAAR0m032glO2Si`, identica a `voce.txt` (verificato con faster-whisper). Pause rifatte con
  `strumenti/ei-trailer/voce.py`: 0,6 s tra capoversi, 1,2 s prima delle frasi dei bambini; voce 119,9 s.
- **Clip**: 12 clip HeyGen connettore (account 1), 9:16. Due fratelli maschi, mai volti di bambini né del padre.
  Clip t1_11 (divano, coperta): pantofole a coniglio e calzini **rosa**, da segnalare ad Achille (rigenerabile).
  Audio di t1_05 muto (allucinazione «Buon appetito»).
- **Montaggio**: `strumenti/ei-trailer/trailer1.py` (gancio 2,5 s, 14 scene, cronometro 00:00→00:30, libro vero
  appoggiato allo schienale seguito col tracking ORB `traccia.py`, scheda evento, copertina finale con zoom 100→106%).
  Musica: pianoforte dal catalogo HeyGen (royalty-free), −36 LUFS sotto la voce, sale a fine voce. Finale −14 LUFS, picco −1,3 dB.
- **Uscita** (fuori da git, `output/trailer/`): `trailer_1_9x16.mp4` 124,7 s, `trailer_1_16x9.mp4` (clip a destra
  su fondo sfocato, testo a sinistra), `trailer_1.srt` (45 battute), `trailer_1_copertina.jpg`, `trailer_1_copertina_16x9.jpg`.

## Film di sala 02 «La mattina» e 14 «In entrambe le direzioni»
- 13 clip HeyGen 16:9 (ID in `ID.md`), rallentate con minterpolate; s_09 usata solo 0–6,5 s (dopo compare un profilo).
- `strumenti/ei-trailer/sala.py`: 1920×1080, 25 fps, dissolvenze 2 s, cartelli EB Garamond 90 px (maiuscole 59 px),
  tempo di lettura 4 s + 0,4 s a parola; pianoforte (catalogo HeyGen) nella versione `_piano`.
- Uscite per film: `_alta` (alto bitrate per proiezione), `_muto`, `_piano`; per il 14 anche `_ciclo` (circa 2 min,
  senza testo, per l'attesa finale). `sala_tutti_muto` si fa solo quando ci sono tutti e 14.

## Film di sala 01, 03–13 e `sala_tutti_muto` (7/12)
- **Clip**: 47 clip HeyGen connettore (account 1), 16:9 1080p, ID in `ID.md`; rallentate con minterpolate a fusione.
- **Montaggio**: `strumenti/ei-trailer/sala2.py` (stesso stile di `sala.py`: 2 s di nero in testa, dissolvenza e 4 s di nero
  in coda, cartelli EB Garamond letti da `regia.md` parola per parola, corsivo per le frasi dei bambini, 4 s + 0,4 s a parola,
  almeno 3 s di sola immagine tra un cartello e l'altro). `python3 sala2.py prova` controlla tempi e distanze di tutti i film.
- **Pianoforte**: un brano diverso per film dal catalogo HeyGen (`lavoro/musica/`), versione `_piano` a −18,5/−20,4 LUFS,
  picco ≤ −1,9 dB (02 e 14 erano −18,8 e −19,0). Film 01: una nota sola ogni 20 s; film 12 in silenzio fino alla mano sul
  ginocchio; film 13 il tema si interrompe sul vento e riprende quando il film torna indietro.
- **Film 01** anche in versione `_ciclo` (231 s, chiusura senza stacco verificata sul primo e ultimo fotogramma).
- **Clip scartate per le regole** (in `lavoro/clip/scartate/`): 07c scarpe da bambina, 07d scarpe vuote, 08a volti (due
  prese; la terza con sagome nere), 10a volto di bambino, 13c gonna, **11b chignon** del bambino in volo (due prese ancora
  scartate: coda di cavallo e profilo del padre; poi una senza salto). L'11 usa la quarta presa (berretti, padre di spalle)
  per volo e abbraccio, e non usa più la sa11c.
- **Usate con limiti**: 10d fino a 11 s (dopo la testa si gira), cerchi di sassi dell'01 un po' diversi tra le clip, 08a
  sagome nere distese tutte simili, scarpe «piccole» della 07c che sembrano grandi.
- **Uscite** (fuori da git, `output/sala/`): `_alta`, `_muto`, `_piano` per ogni film, `sala_01_…_ciclo`,
  `sala_tutti_muto.mp4` (i 14 `_muto` in ordine con 5 s di nero tra uno e l'altro, `strumenti/ei-trailer/sala_tutti.py`).

## Asset HeyGen (account 1, link diretti `https://resource2.heygen.ai/video/<id>/original.mp4`, verificati 206)
| file | asset |
|---|---|
| trailer_1_9x16 | 9ee604e8aac14b3d8087fd8b4fd54907 |
| trailer_1_16x9 | 981b43780eb94b24b3a681543322f5bc |
| sala_02 muto | 96d4ba714f624d8bb886b454591d4f51 |
| sala_02 piano | 79707d10dd874f649affeb012b776f14 |
| sala_02 alta (ricompressa a 181 MB, ~14,5 Mbit/s) | 3cb51273cb764dc3903a876c1a558e1d |
| sala_14 muto | 30e34e5277ab46dda3853add5a0ce006 |
| sala_14 piano (190 MB) | e34a2627c8cf490093b09da565fd9890 |
| sala_14 alta (188 MB, ~10 Mbit/s) | 41555ee6907c4736b0ba9301c8434ece |
| sala_14 ciclo (189 MB, ~13 Mbit/s) | a7aab04937fb4105ab586f5a8f2214c0 |

Copie d'invio < 30 MB in `output/invio/` (passata singola con tetto di bitrate: il doppio passaggio di libx264 qui si rompe
sul file delle statistiche MB-tree). Gli `_alta` originali (271 e 571 MB) restano solo nel container.

## Scelte di Achille (7/12)
OK al trailer 1; trailer 2–6 con voce **ElevenLabs diretto** (eleven_v4) e clip dal **connettore HeyGen** (account 1);
trailer 1 **non** ancora su Robin; clip t1_11 (pantofole rosa) lasciata così.

## Trailer 2–6 (7/12)
Voce ElevenLabs diretto (eleven_v4, «Achille nuovo 1»), una presa per trailer, pause rifatte con `voce.py` più i silenzi
chiesti dalle scene (argomento 5, json). Clip dal connettore HeyGen (account 1), ID in `ID.md`. Montaggio con il motore
comune `strumenti/ei-trailer/motore.py` e uno script per trailer (`t2.py` … `t6.py`): gancio 2,5 s, scheda evento ≥3 s,
chiusura con copertina 100→106%, mix −14 LUFS, pianoforte dal catalogo HeyGen (tema diverso per trailer, mai dall'inizio).

| trailer | durata | forma | note |
|---|---|---|---|
| 2 «Poi passa» | 2:07 | fila alla cassa, bip, frasi su blu nel silenzio, piano sul sorriso | scena 7: l'uomo di tre quarti da dietro (orecchio, guancia, punta del naso) come chiede la scena |
| 3 «Stringi il pugno» | 1:56 | solo mani su blu, cronometro 0:00→1:02 fermo su «Adesso apri», drone | segni delle unghie rossi nel palmo (1:12): da far valutare |
| 4 «Ti voglio bene, papà» | 1:52 | 18 s di nero, le tre condizioni che restano, luce sulla frase del bambino | libro sul comodino su fermo immagine con spinta (la camera della clip si muoveva) |
| 5 «Domani ne facciamo uno più bello» | 1:55 | schermo diviso, timelapse, vento (piano fermo), vento al contrario, parole una alla volta | t5_10 usata da 4 s: prima c'è una ciocca di capelli lunghi |
| 6 «Sarò felice quando» | 2:01 | elenco dei «quando», agenda, calendario che scorre, nero, cucchiaio, risata, piano dopo | risata dall'audio di t6_09a; niente musica negli ultimi 2 s |

Clip scartate per le regole: t2_09 (volto), t4_06c, t4_07, t4_072, t4_10, parti di t2_05/t2_07 dopo i primi secondi (volti),
t5_10 1–3 s (capelli lunghi). Due fratelli maschi a capelli corti, adulto sempre di spalle.

Correzioni al motore del 7/12: audio di scena su base di silenzio lunga quanto la scena (con un solo suono che partiva
tardi la traccia usciva corta e tutto il resto scivolava: era sparita la risata del t6); tempi di sovrimpressione mai negativi.

### Asset HeyGen trailer 2–6 (account 1, verificati 206)
| file | asset |
|---|---|
| trailer_2_9x16 (copia 158 MB) | df215dda6f134193b6418bf0071231d0 |
| trailer_2_16x9 | 5ebd58f937834890965665d6882c0dcd |
| trailer_3_9x16 (copia 150 MB) | 41341eabcad341118c27916c62707101 |
| trailer_3_16x9 | 278d55129faf4ad7ad071ae7e180cf93 |
| trailer_4_9x16 (copia 147 MB) | 6eb47bf74efb4b78aa8b16657cba3882 |
| trailer_4_16x9 | 8d42b4e9883d43648f5c98464bd00c1c |
| trailer_5_9x16 (copia 147 MB) | 3167d6cff49343ccbdb3e1d2b7bfec62 |
| trailer_5_16x9 | 0c3107f23166408da1ac0a5b460dccee |
| trailer_6_9x16 (copia 149 MB) | 7234993dbbb842fdba4b5cdd49fb3f29 |
| trailer_6_16x9 | 8c619b711a094793a9bb30030b80daaf |

Copie d'invio 20–23 MB in `output/invio/` (`strumenti/ei-trailer/compressa.py`), sottotitoli e copertine in `output/trailer/`.

## Pubblicazione (Robin, programmata il 7/12 su «Programma tutti» di Achille)
Tutto alle 21:00 Europe/Rome, etichette «Eredità Invisibili» e «Trailer 22/12». Post principale 9:16 su FB Achille
Pagliaro (12322) e La Rotta Giusta (12323) come reels, IG cartografidellanima (18047) reels, TikTok Cartografi dell'Anima
(24681); il giorno dopo YouTube Achille Pagliaro (18261) in 16:9, pubblico, con notifica. Testo = post.md parola per
parola. Commenti: FB tre voci (evento, invito agli altri social, domanda nello stile del trailer); IG e YouTube un solo
commento con i tre testi insieme; TikTok senza commenti.

| trailer | principale | data | YouTube | data |
|---|---|---|---|---|
| 1 Il tirannosauro | 1292728 | mar 8/12 | 1292729 | mer 9/12 |
| 2 Poi passa | 1292730 | gio 10/12 | 1292735 | ven 11/12 |
| 3 Stringi il pugno | 1292731 | sab 12/12 | 1292736 | dom 13/12 |
| 4 Ti voglio bene, papà | 1292732 | mar 15/12 | 1292737 | mer 16/12 |
| 5 Domani ne facciamo uno più bello | 1292733 | gio 17/12 | 1292738 | ven 18/12 |
| 6 Sarò felice quando | 1292734 | sab 19/12 | 1292739 | dom 20/12 |

## Da fare
- [x] OK di Achille su trailer 1 e film 02/14 (implicito in «Programma tutti e poi passa agli altri video», 7/12)
- [x] trailer 2–6, programmati su Robin
- [ ] film di sala 01, 03–13 e `sala_tutti_muto`
