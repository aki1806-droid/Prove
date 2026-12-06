# ISTRUZIONI PER CLAUDE CODE – "Riavvolgiamo il nastro" · Arretrati PS/SUEM: tassazione separata

**PRIMA DI TUTTO:** chiedi ad Achille su quale dei suoi due account HeyGen lavorare. Non generare né modificare nulla prima della risposta.

## Obiettivo
Rivendicare con orgoglio il risultato della CISL FP Padova Rovigo: l'Agenzia delle Entrate, rispondendo all'interpello della Regione Veneto, conferma che gli arretrati 2023-2025 dell'indennità di Pronto Soccorso/SUEM pagati ad aprile 2026 vanno a **tassazione separata** (art. 17, c. 1, lett. b TUIR). Il ricalcolo avviene con il conguaglio di dicembre 2026. Invitare a iscriversi. Nessun attacco ad altre sigle.

## Formato
Reel 9:16 · 1080×1920 · 30 fps · durata stimata ~117 s (280 parole) · 9 scene.

## Voci
- Scene 1-8: ElevenLabs · "CISL FP – Voce calda 40 v4" (voice ID JKBPFityf4CgC86y2ep8), modello eleven_v4 con tag – voce fuori campo. Usa i testi di `voce_testi/*_narratore.txt` così come sono (tag tra parentesi quadre, MAIUSCOLE di enfasi). Due take per scena, tieni la migliore.
- Scena 9: ElevenLabs · "Achille nuovo 1 v4" (atempo 1.12) + avatar HeyGen "Aki with a lapel microphone" in basso a destra.
- Sottotitoli: testi puliti in `sottotitoli_senza_tag/`.

## Materiali
- `grafiche/` – frame 1080×1920 già con il logo ufficiale CISL FP Padova Rovigo in alto a sinistra: non aggiungerlo di nuovo
- `allegati/clip_animate/` – le cinque clip grafiche animate
- `img/` – foto da animare con image-to-video (5 s, audio off, push-in lento) per le scene 1, 4 e 7
- `allegati/` – logo e script sorgente delle clip
- `SCRIPT.md`, `blocchi.json`, `TESTO_POST.md`

## Regia generale
- Concept: **"RIAVVOLGIAMO IL NASTRO"**. Estetica VHS anni '90 (scanline, leggero sdoppiamento RGB, scritte OSD tipo videoregistratore: ▶ PLAY, ◀◀ REW, ■ PAUSE, ▶▶ FF, ● REC) che incontra la grafica pulita CISL FP: blu notte, verde CISL, giallo evidenziatore.
- Racconto: oggi (dicembre, vittoria) → rewind ad aprile (arretrati tassati male) → fast-forward della vertenza → timbro CONFERMATO dell'Agenzia delle Entrate → cosa succede a dicembre → cosa fare → messaggio → Achille.
- Tono: fiero, chiaro, con un tocco di ironia (sticker gialli). Mai trionfalismo contro qualcuno, nessun attacco ad altre sigle o all'azienda: il merito è dei lavoratori del PS e del SUEM.
- Musica: synthwave/retro-pop energico ma pulito, 100–110 BPM, −20 dB sotto la voce. SFX VHS: fruscio, "clunk" del tasto, rewind, timbro. Momento di silenzio di mezzo secondo prima del timbro CONFERMATO e prima di "MOLLA."
- Barra di avanzamento gialla sotto il logo (già disegnata nei frame) e OSD in alto (già nei frame).

## Clip grafiche animate (pronte, mute)
In `allegati/clip_animate/` trovi cinque clip MP4 1080×1920, 30 fps, senza audio, generate dalle stesse grafiche dei frame:

| Clip | Scena | Durata | Cosa fa |
|---|---|---|---|
| `C1_avevamo_ragione.mp4` | 1 | 3,6 s | AVEVAMO / RAGIONE. sbattono sullo schermo (scala 220%→100%, scossa, glitch VHS), poi il timbro TASSAZIONE SEPARATA |
| `C2_rewind.mp4` | 2 | 3,4 s | Riavvolgimento VHS: il mese scorre all'indietro da DIC ad APR 2026, poi ■ PAUSE |
| `C3_schiacciati.mp4` | 3 | 4,0 s | I blocchi 2023-2024-2025 cadono nella scatola APRILE che si stringe; sticker ironico con pop |
| `C4_timbro_confermato.mp4` | 5 | 3,2 s | Il documento dell'interpello entra dal basso, il timbro CONFERMATO cade con scossa |
| `C5_conguaglio.mp4` | 6 | 3,6 s | Il cedolino di dicembre si compila riga per riga fino a "IRPEF riallineata" |

Usale all'inizio della rispettiva scena, poi passa ai frame statici (con push-in lento). Se la voce della scena è più lunga, congela l'ultimo fotogramma della clip con un leggero zoom.
Puoi rigenerarle o allungarle: lo script Python che le crea è in `allegati/sorgente/x_ps_tax.py` (funzioni clip1…clip5, PIL + ffmpeg).

## Effetti da aggiungere in montaggio
- Tra le scene: transizione "tracking VHS" (banda di disturbo orizzontale 4–6 fotogrammi) oppure cut secco sul "clunk".
- Scena 3B: le barre ERRATA/GIUSTA crescono da sinistra in 0,6 s.
- Scena 4B: la linea della timeline si disegna dall'alto, i nodi si accendono uno alla volta.
- Scena 7: le spunte entrano una alla volta, a tempo con la voce.
- Scena 8: "● REC" lampeggia (0,5 s acceso / 0,5 s spento).
- Sottotitoli: fascia bassa, bianco con bordo nero, mai sopra cedolini o timbri (spostali sopra se serve).

## Correttezza dei contenuti
- Fonte: comunicazione aziendale del 2 dicembre 2026, prot. 86229. Non mostrare il logo dell'azienda.
- Non promettere rimborsi o importi: il video dice "quanto cambia dipende dalla situazione di ciascuno" e "di regola".
- Nei cedolini gli importi sono volutamente oscurati (€ ••••): non sostituirli con cifre.

## Regole fisse
1. Cambio visivo ogni 2–3 s (clip → frame A → frame B, push-in, parallasse).
2. Avatar SOLO nell'ultima scena, in basso a destra; la scheda contatti resta leggibile a sinistra.
3. Nessun numero in cifre nella narrazione (verificato); max 90 parole per scena.
4. Zip sotto i 30 MB (verificato).

## Checklist
- [ ] Account HeyGen confermato da Achille
- [ ] Clip animate inserite nelle scene 1, 2, 3, 5, 6
- [ ] Nessun importo inventato, nessun logo aziendale
- [ ] Contatti: Achille 391 127 1018 · Giovanna Vullo 389 928 5301 · fp.padova.rovigo@cisl.it
