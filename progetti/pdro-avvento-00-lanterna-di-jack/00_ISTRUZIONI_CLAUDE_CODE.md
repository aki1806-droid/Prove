# ISTRUZIONI PER CLAUDE CODE – CALENDARIO DELL'AVVENTO – "La lanterna di Jack"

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
- Atmosfera: fiaba della buonanotte con un velo di mistero (leggenda di Jack della lanterna), che diventa calda e luminosa.
- Musica: carillon + archi pizzicati, 70–80 BPM, −22 dB sotto la voce. Stop totale nella scena 5, ripartenza nella 6, crescendo con campane nella 7.
- Effetti: clic di interruttore a ogni finestra, campanellino, legno della porticina, ronzio di neon nel buio.
- La barra di lucine in alto è il "contatore" dell'Avvento: si accende scena dopo scena.
- Tipografia: titoli in Cinzel Decorative, citazioni in IM Fell English corsivo (già nei frame).

## Regole fisse
1. Progetto 9:16, 30 fps. Cambio visivo ogni 2–3 s (alterna i frame A/B/C della scena, push-in, parallasse leggera).
2. Avatar SOLO nell'ultima scena, in basso a destra; la scheda contatti resta leggibile a sinistra.
3. Nessun numero in cifre nella narrazione (verificato); max 90 parole per scena (max 51).
4. Zip sotto i 30 MB (verificato).

## Extra: 24 finestre quotidiane
In `allegati/finestre_storie/` ci sono 24 card 1080×1920 (dall'1 al 24 dicembre) con i testi in `TESTI_FINESTRE.md`: una al giorno come storia o stato WhatsApp. **Il video esce il 30 novembre** come prologo. Dal 1° al 25 dicembre la storia continua con una puntata al giorno (pacchetti `PDRO_Lanterna_di_Jack_Settimana_1…4`): ogni giorno pubblica la puntata e la card della finestra corrispondente.

## Checklist
- [ ] Account HeyGen confermato da Achille
- [ ] Dicitura "storia di fantasia" nella descrizione
- [ ] Contatti: Achille 391 127 1018 · Giovanna Vullo 389 928 5301 · fp.padova.rovigo@cisl.it
