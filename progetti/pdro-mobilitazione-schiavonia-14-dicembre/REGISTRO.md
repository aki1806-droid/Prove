# Registro – «Il turno che non finisce» · presidio ULSS 6 Euganea, 14 dicembre 2026 (Schiavonia)

5 dicembre 2026 · reel 9:16, 1080×1920, 30 fps, **124,3 s**, nessun avatar. Destinatari: **solo ULSS 6** (Achille).

## Scelte
- **HeyGen**: «Heygen 2» (Achille), solo per animare le due foto del pacchetto (image_to_video, 6 s, senza audio):
  corsia c3a585d5342a473b872867a0b37a7bef, presidio f83b24bed83a429592a17b46d37ac7d6 → clip_ai/ (scale=1098:1920,crop).
- **Voce**: «Luca Ward» (tVdVcJPudubxmTmAw4tE, voce dello spazio ElevenLabs di Achille; il nome è solo un'etichetta,
  confermato da Achille il 5/12), eleven_v4, ElevenLabs diretto, due take per scena (voci_sessioni.json).
  Take scelte con scegli_take.py (whisper medium): 01 take 2, le altre take 1 (09 forzata: la 2 dice «Appuntamento il
  lunedì»). Atempo 1,04 e mezzo secondo di silenzio dopo «trecento», come da regia.
  Prima versione (stessa mattina) con «CISL FP – Voce calda 40 v4» del pacchetto, sostituita su richiesta di Achille:
  take in audio/take_vocecalda/, sessioni in voci_sessioni_vocecalda.json.
- **Musica**: ElevenLabs eleven_music_v2_5 (122 s, tesa, poi coro senza parole; verificato con whisper: nessuna parola),
  atempo 0,926 perché l'apertura corale cada sull'inizio della scena 7; −20 dB sotto la voce, sale negli ultimi 2 s.
  Effetti: badge e notifica nuovi (ElevenLabs), timbro/pop/hit/whoosh dai progetti precedenti.
- **Contatti**: la scheda finale del pacchetto (S10A) aveva Achille e Giovanna; sostituita con i delegati ULSS 6
  (Turato, Bergo, Bedon, Piovan) e fp.padova.rovigo@cisl.it → grafiche/S10A_ulss6.jpg (crea_contatti.py).
- Regia: clip del pacchetto, foto animate, frame con push-in; etichette (S02B), figure a ondate (S04A) e spunte
  (S07A/B) che compaiono a tempo con la voce; flash bianco di 3 fotogrammi sul bip del badge, poi tagli secchi;
  sottotitoli in fascia bassa sopra il nastro giallo. In scena 2 il telefono (C2) va alla fine, dove la voce dice
  «il riposo è solo una casella sul turno», che è lo sticker della clip.

- **Versione 3 (5/12, richiesta di Achille: «più chiaro dall'inizio che è una mobilitazione, tensione sin da subito»)**:
  - scena 00 nuova, 6,5 s: voce Luca Ward «Quattordici dicembre. Il personale dell'ULSS sei scende in piazza. Ecco
    perché.» (frase scritta da Claude, scelta da Achille); a schermo, a tempo con le parole, «14 DICEMBRE · LA CISL FP ·
    SCENDE IN PIAZZA · OSPEDALE DI SCHIAVONIA» su fondo scuro con alone rosso pulsante e nastri gialli (apertura.py);
    colpi sonori su ogni scritta e un effetto d'allarme ElevenLabs in sottofondo;
  - etichetta fissa rossa «● PRESIDIO · 14/12» (pallino lampeggiante) sotto il logo per tutto il resto del video;
  - musica più presente nelle pause: sale a 0,26 e si abbassa da sola sotto la voce (sidechain); atempo 0,9;
  - testi parlati delle scene 01–10 invariati. Durata 130,8 s, −15,6 LUFS.

## File
- PDRO_Mobilitazione_Schiavonia_14_dicembre_ULSS6.mp4 · _invio.mp4 (sotto i 30 MB)
- Archivio account 1: https://resource2.heygen.ai/video/c3846c91793e4187b6131ca84135a2e6/original.mp4 (versione 3, con
  l'apertura di mobilitazione; la 2, Luca Ward senza apertura: c39f05e652cb42979458bf86f7faec15; la prima, Voce calda:
  5f143a9416d047638619fe8a01d657a4)
- TESTO_POST_ULSS6.md: testo del pacchetto con i contatti ULSS 6 e i due commenti (da approvare)

## Robin
Non programmato: Achille ha chiesto di vederlo prima.
