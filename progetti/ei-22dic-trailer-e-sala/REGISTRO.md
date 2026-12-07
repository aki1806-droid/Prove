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

## Pubblicazione
Niente su Robin finché Achille non approva.

## Da fare
- [ ] OK di Achille su trailer 1 e film 02/14
- [ ] trailer 2–6
- [ ] film di sala 01, 03–13 e `sala_tutti_muto`
