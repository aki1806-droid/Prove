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

## Pubblicazione
Niente su Robin finché Achille non approva.

## Da fare
- [ ] OK di Achille su trailer 1 e film 02/14
- [ ] trailer 2–6
- [ ] film di sala 01, 03–13 e `sala_tutti_muto`
