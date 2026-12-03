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
