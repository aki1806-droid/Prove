# ISTRUZIONI PER CLAUDE CODE – "Il turno che non finisce" · Mobilitazione ULSS 6 Euganea, 14 dicembre 2026

**PRIMA DI TUTTO:** chiedi ad Achille quale accesso HeyGen usare (connettore, chiave API o «Heygen 2»), se serve HeyGen per animare le foto. Non generare né modificare nulla prima della risposta.

## Obiettivo
Portare più persone possibile al presidio CISL FP di **lunedì 14 dicembre 2026, dalle 12:30 alle 14:30, davanti all'Ospedale di Schiavonia**, spiegando in modo chiaro e coinvolgente perché si scende in piazza: carenza di personale, turni insostenibili, richiami continui, servono assunzioni. Nessun attacco ad altre sigle.

## Formato
Reel 9:16 · 1080×1920 · 30 fps · durata stimata ~115 s (275 parole) · 10 scene · **nessun avatar, solo voce narrante**.

## Voce
- Tutte le scene: ElevenLabs · "CISL FP – Voce calda 40 v4" (voice ID JKBPFityf4CgC86y2ep8), modello eleven_v4 con tag – voce fuori campo. Usa i testi di `voce_testi/*_narratore.txt` così come sono (tag tra parentesi quadre, MAIUSCOLE di enfasi). Due versioni per scena, tieni la migliore.
- Nel parlato "OSS" si dice sempre "operatori socio sanitari" (già scritto così nei testi).
- Sottotitoli: testi puliti in `sottotitoli_senza_tag/`.

## Materiali
- `grafiche/` – frame 1080×1920 già con il logo ufficiale CISL FP Padova Rovigo in alto a sinistra: non aggiungerlo di nuovo
- `allegati/clip_animate/` – le cinque clip grafiche animate
- `img/` – foto da animare con image-to-video (5 s, audio off, push-in lento) per le scene 1, 6, 8 e 10
- `allegati/` – logo, volantino originale, script sorgente
- `SCRIPT.md`, `blocchi.json`, `TESTO_POST.md`

## Regia generale
- Concept: **"IL TURNO CHE NON FINISCE"**. Estetica da manifesto di presidio: fondo antracite, rosso allarme, giallo dei nastri di segnalazione, verde CISL. Oggetti quotidiani che raccontano il disagio: il cartellino presenze, lo smartphone che suona nel giorno di riposo, la griglia dei posti persi, il calendario dell'appuntamento.
- Racconto: il turno che non finisce → i richiami e le ferie saltate → i numeri (300 posti persi, mancano 150 infermieri e 100 OSS) → non è un reparto, è tutta l'azienda → "ieri eroi, oggi richiamati" → cosa chiediamo → riguarda tutti → appuntamento 14 dicembre a Schiavonia → chiusura.
- Tono: fermo, orgoglioso, con un tocco di ironia amara (sticker gialli). Si critica l'organizzazione del lavoro, non le persone. Nessun attacco ad altre sigle.
- **Nessun avatar**: solo voce narrante, dall'inizio alla fine.
- Musica: cinematica tesa all'inizio (pulsazione, ticchettio di orologio), che si apre in un tema corale e determinato dalla scena 7 in poi; −20 dB sotto la voce. SFX: bip del badge, notifiche, timbro, pop delle spunte.

## Clip grafiche animate (pronte, mute)
In `allegati/clip_animate/` ci sono cinque clip MP4 1080×1920, 30 fps, senza audio, con il logo e la barra di avanzamento già presenti:

| Clip | Scena | Durata | Cosa fa |
|---|---|---|---|
| `C1_cartellino.mp4` | 1 | 4,2 s | Il cartellino presenze si compila giorno per giorno, poi il timbro rosso RICHIAMATO cade con una scossa |
| `C2_telefono.mp4` | 2 | 4,0 s | Tre notifiche arrivano sullo smartphone nel giorno di riposo (vibrazione), poi lo sticker ironico |
| `C3_trecento.mp4` | 3 | 3,6 s | La griglia di 300 pallini verdi si svuota fino all'ultimo: 300 posti persi |
| `C4_servizi.mp4` | 5 | 4,4 s | I servizi dell'ULSS entrano uno alla volta fino a riempire lo schermo, poi "È TUTTA L'AZIENDA." |
| `C5_appuntamento.mp4` | 9 | 4,0 s | Il calendario cade su LUNEDÌ 14 DICEMBRE, il segnaposto su Schiavonia, poi l'orario 12:30–14:30 |

Usale all'inizio della rispettiva scena, poi passa ai frame statici con push-in lento. Se la voce è più lunga, congela l'ultimo fotogramma con un leggero zoom. Lo script che le genera è in `allegati/sorgente/x_schiavonia.py`.

## Effetti da aggiungere in montaggio
- Transizioni: "flash" bianco di 3 fotogrammi sul bip del badge, poi tagli secchi a ritmo.
- Scena 4: le figure stilizzate compaiono a ondate.
- Scena 7: le spunte si disegnano una alla volta, a tempo con la voce.
- Scena 9: tenere l'appuntamento sullo schermo almeno 3 secondi.
- Sottotitoli: fascia bassa, bianco con bordo nero, sopra il nastro giallo (mai sopra cartellino, telefono o calendario).

## Correttezza dei contenuti
- Fonte: volantino CISL FP per la mobilitazione del personale dell'ULSS 6 Euganea (in `allegati/`). Numeri e richieste sono quelli del volantino: non aggiungerne altri.
- Nessun logo dell'ULSS 6 né immagini riconoscibili dell'ospedale di Schiavonia: le foto in `img/` sono illustrazioni generiche.

## Regole fisse
1. Cambio visivo ogni 2–3 s.
2. Nessun numero in cifre nella narrazione (verificato); max 90 parole per scena.
3. Zip sotto i 30 MB (verificato).

## Checklist
- [ ] Accesso HeyGen confermato da Achille (solo se si animano le foto con HeyGen)
- [ ] Data, luogo e orario corretti su schermo: lunedì 14 dicembre 2026, Ospedale di Schiavonia, 12:30–14:30
- [ ] Contatti: Achille 391 127 1018 · Giovanna Vullo 389 928 5301 · fp.padova.rovigo@cisl.it
