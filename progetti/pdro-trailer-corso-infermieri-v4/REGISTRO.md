# PDRO · Trailer «Corso di preparazione al concorso infermieri – Azienda Zero» (v4, 24 moduli)

Kit di Achille del 3/12/2026 (`PROMPT-PER-CLAUDE-CODE.md`, `brief/`, `materiali/`). Solo i dati di `brief/dati-verificati.md`.

## Scelte (3/12)
- Voce: Achille ha chiesto Luca Ward. **Non usato**: il clone «Luca Ward» dell'account è la voce di una persona reale
  senza liberatoria (il kit stesso lo vieta). Usata «Roberto - Deep Italian Male Narrator» (32vqZVYOe7sQVGys0soJ, libreria
  ElevenLabs, licenza commerciale), eleven_v4, ElevenLabs diretto. `output/voce.wav` separato e allineato per sostituirla
  con uno speaker (o con Luca Ward vero, con liberatoria).
- Destinatari: provinciale con tutti i contatti soliti (delegati AOUP, ULSS 6, ULSS 5, IOV) nella chiusura e nel post.
- Robin: prima mandarlo ad Achille; il kit chiede di pubblicarlo solo con i 24 moduli e le 430 simulazioni caricati su Squadd.

## Produzione
- Flow ElevenLabs EMYCqR0IAhVTvcsaR1ID: voce take 2 (r8ELdtuuxRGvqPiB78CY, 81 s; la take 1 diceva «arriverà» e
  «CISLA»), ganci A/C (LEtRLW9qLNSbqktWkgEt, YYvGtfHVaUdRstNDfoFC), gancio B rifatto (pEzqiLfD5Py7bD0g9Pfp: il primo diceva
  «sotto sotto»), musica (qAt6C7G0HtTpj51dSOE3, 102 s, strumentale verificata), effetti (sessioni in `sessioni.json`).
- Grafiche: `grafica/trailer.html` (11 scene su un'unica linea del tempo, voce a 2,2 s), `grafica/rendi.js` (Playwright → ffmpeg),
  `grafica/copertina.html`. Sottotitoli animati con parole chiave gialle (`grafica/subs.js`, `output/sottotitoli.srt`).
- `monta.py`: mix (battito, silenzio prima di «Sotto», hit sui numeri, tick, timbro, carta, ding, coriandoli, musica spostata
  di 4,8 s per far coincidere l'esplosione con il whip pan), 9:16, 16:9 (verticale al centro su sfondo sfocato), ganci, storie.
- QR del modulo verificato con OpenCV: https://forms.gle/3EeP7CzejVYUKFuv5.
- Testi scritti da Claude: il post (`TESTO_POST.md`) e le scritte brevi a schermo che riprendono la voce e i dati verificati.

## Consegna (3/12)
| file | durata | note |
|---|---|---|
| trailer-corso-9x16.mp4 / _invio (28 MB) | 95 s | asset account 1 078b0afef0e14563bda2cdb287463bc0 |
| trailer-corso-16x9.mp4 / _invio (28 MB) | 95 s | verticale al centro su sfondo sfocato; asset dd9cb8cadc664b15a32120aef0f6c62e |
| gancio-A/B/C.mp4 | 6,0 / 5,2 / 5,6 s | primi secondi alternativi per test A/B |
| storia-i-numeri, storia-8-nuovi-moduli, storia-i-casi-clinici, storia-quanto-costa | 15 s | tagli del trailer |
| sottotitoli.srt, voce.wav, copertine 1080x1920 e 1280x720, crediti.txt | | |
- Controlli: QR leggibile a 1080, a 360×640 e nel 16:9 (OpenCV); loudness −14,4 LUFS; mai più di 3 s fermi (ogni scena ha
  ingressi a molla, contatori o parallasse; grana e linea ECG sempre in movimento).
- Corretti dopo il primo rendering: muro dei moduli più basso (la scritta finale finiva sotto i sottotitoli), sagome dei
  colleghi ridotte (coprivano la scritta), «Poi» minuscolo nel sottotitolo. Rifatti solo i tratti 29,9–41,8 e 57,2–64,8 s.
- Disco pieno durante il montaggio: cancellati gli intermedi già usati del concorso 792 e di «Riavvolgiamo il nastro».
