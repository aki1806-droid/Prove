# ISTRUZIONI PER CLAUDE CODE – LA LANTERNA DI JACK – Puntata 19 (19 dicembre)

**PRIMA DI TUTTO:** chiedi ad Achille su quale dei suoi due account HeyGen lavorare. Non generare né modificare nulla prima della risposta.

## Obiettivo
Avvicinare i colleghi alla CISL FP Padova Rovigo e invitarli a iscriversi, con una storia di fantasia, calda e memorabile. Nessun attacco ad altre sigle.

## Voci
- Scene narrate: ElevenLabs · "CISL FP – Voce calda 40 v4" (voice ID JKBPFityf4CgC86y2ep8), modello eleven_v4 con tag – voce fuori campo. Usa i testi di `voce_testi/*_narratore.txt` così come sono (tag tra parentesi quadre e MAIUSCOLE di enfasi). Genera due versioni per scena e tieni la migliore.
- Ultima scena: ElevenLabs · "Achille nuovo 1 v4" (atempo 1.12) + avatar HeyGen "Aki with a lapel microphone" in basso a destra.
- Sottotitoli: testi puliti in `sottotitoli_senza_tag/` (bianco con bordo, fascia bassa, mai sopra l'avatar).

## Materiali
- `grafiche/` – frame 1080×1920 (JPG) già con il logo ufficiale CISL FP Padova Rovigo in alto a sinistra: non aggiungerlo di nuovo
- `img/` – illustrazioni originali (16:9) da animare con image-to-video (5 s, audio off, lento push-in) per le scene indicate; in alternativa usa i frame statici con zoom lento (Ken Burns)
- `allegati/` – logo e materiali extra
- `SCRIPT.md`, `blocchi.json`, `TESTO_POST.md`

## Regia generale
- Serie quotidiana: una puntata al giorno dal 1° al 25 dicembre, dopo il video-prologo del 30 novembre. Stessa sigla visiva ogni giorno: la porticina col numero che si apre.
- Durata: 45–60 secondi a puntata. Musica: carillon + archi, 72 BPM, −22 dB (stessa traccia per tutta la serie, così diventa riconoscibile).
- Le lucine in alto sono il contatore dell'Avvento: ogni giorno se ne accende una in più.
- Puntate 21–25: arco finale (la notte più lunga, la luce che passa, la vigilia, il biglietto di Jack). Ritmo più lento e cinematografico.

## Regole fisse
1. Progetto 9:16, 30 fps. Cambio visivo ogni 2–3 s (alterna i frame A/B/C della scena, push-in, parallasse leggera).
2. Avatar SOLO nell'ultima scena, in basso a destra; la scheda contatti resta leggibile a sinistra.
3. Nessun numero in cifre nella narrazione (verificato); max 90 parole per scena (max 31).
4. Zip sotto i 30 MB (verificato).

## Checklist
- [ ] Account HeyGen confermato da Achille
- [ ] Dicitura "storia di fantasia" nella descrizione
- [ ] Contatti: Achille 391 127 1018 · Giovanna Vullo 389 928 5301 · fp.padova.rovigo@cisl.it
