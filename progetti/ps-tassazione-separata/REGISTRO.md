# Registro — Indennità di pronto soccorso: tassazione separata

- Richiesta (15/12/2026): video e volantini, creativi e senza avatar, per dire che l'Agenzia delle Entrate ci ha dato
  ragione (tassazione separata dell'indennità di PS) e ringraziare i delegati di pronto soccorso e SUEM 118.
- Fonte: mail dell'UOC Risorse Umane dell'ULSS 6 Euganea (15/12/2026): interpello della Regione Veneto all'Agenzia delle
  Entrate; indennità di PS erogate ad aprile–maggio 2026 (DGR 83/2026) in tassazione separata, art. 17 lett. b) TUIR,
  come arretrati di anni precedenti; nel cedolino di dicembre 2026 alle voci 25565, 45565, 79900, 97300.
- Scelte di Achille: voce «Luca» su **Higgsfield** (elemento fc6a1779-e2cb-4d6c-afe3-a68856a912be, text2speech_v2,
  motore elevenlabs) · Provinciale · ringraziamento generico ai delegati PS e SUEM 118, senza nomi · su Robin solo dopo
  che li ha visti.
- Voce: 60,3 s grezzi, atempo 1,06 → 56,8 s, −16 LUFS. Sfondi: 5 immagini Higgsfield (gpt_image_2_6, 9:16), senza persone
  né scritte leggibili. Grafica: monitor ECG, sirena rossa/blu, timbro «RAGIONE ✓», voci del cedolino. Effetti sintetici
  (bip del monitor, colpo del timbro), **niente musica**.
- Video: `output/video-ps-tassazione-separata-9x16.mp4`, 1080×1920, 30 fps, 59,8 s, 27,3 MB, −16,1 LUFS, picco −3,8 dB.
- Volantini: `volantini/volantino-1-ragione.png`, `volantino-2-busta-paga.png`, `volantino-3-grazie.png` (1080×1350)
  e `storia-9x16.png`. Testi dei post in `TESTI-SOCIAL.md`.
- Codice: `codice/render_ps.py`, `codice/mix_ps.py`, `codice/volantini_ps.py`.

## Versione 2 (15/12/2026, sera) — correzioni di Achille
- «La voce deve usare un modello elevenlabs v4 in Higgsfield e deve anche usare i tag, poi il video è troppo breve»:
  copione allungato e con i tag (`voce/testo_v4.txt`, 1.832 caratteri), voce Luca su Higgsfield con **elevenlabs_v4**
  (job 0959c0ed-b738-44ce-a1c9-bbe1c24579e5), 102,9 s grezzi, **niente atempo**, silenzi tolti, −16 LUFS.
- «Non scrivere ULSS 6 ma tutte le aziende del Veneto, e i codici lasciali»: rigenerato solo il pezzo della busta paga
  (job 7e3f3bb6-ac71-4a04-aa05-b2ead3354d0f, 18,6 s) e incollato nelle pause a 54,05 e 72,40 s → `voce/voce_v4b.wav`,
  103,2 s; dopo l'inserto la voce è 0,44 s più avanti (`SHIFT` in `render_ps.py`). «Lavori in un'altra azienda?» è
  diventato «Non trovi le voci? Chiedi al tuo delegato di verificarle con te». I quattro codici restano, nel video e nel
  volantino 2; cambiati anche il volantino 2 e il post.
- «Inserisci il logo sempre in alto a sinistra»: targhetta bianca col logo in alto a sinistra in ogni scena del video,
  e nei tre volantini e nella storia (al posto del logo in basso).
- Sfondi nuovi (Higgsfield, gpt_image_2_6, senza persone né scritte leggibili): b6_documenti, b7_interno118,
  b8_calcolatrice, b9_ingresso_alba. Video in 14 scene, 105 s.
- Video: `output/video-ps-tassazione-separata-v4-9x16.mp4`, 1080×1920, 30 fps, 105,0 s, 47,8 MB, −16,0 LUFS, picco −2,5 dB.

## Da fare (Achille)
- Dalla v2 video e post dicono «in tutte le aziende del Veneto» (indicazione di Achille); la mail di partenza era
  dell'ULSS 6, e i codici delle voci sono quelli del suo cedolino.
- «L'Agenzia ci ha dato ragione» è la formula richiesta; l'interpello formalmente l'ha presentato la Regione Veneto
  (lo dicono sia la voce sia i post).

## Pubblicazione (16/12/2026, «Pubblica ora»)
- Post 1337782, pubblicato subito alle 08:28: Facebook Sanità Social Club (29022) ✓, Instagram cislaop (18045) ✓
  https://www.instagram.com/reel/DhAESrpu_XY/, TikTok (18053) ✓, Telegram 30474 e 30477 ✓ (testo ridotto: limite 1.024
  caratteri con video). Facebook 18051 rifiutato («flagged by Facebook»): è la pagina bloccata dal 18/11. Etichette IA su
  tutti, due commenti dove si può.
- YouTube: il post 1337784 è fallito («daily quota exceeded»); 16, 18 e 19/12 sono pieni (limite 5 al giorno), quindi
  rifatto come post 1337865, programmato il **22/12 alle 12:40**, con etichetta «contenuto sintetico».
