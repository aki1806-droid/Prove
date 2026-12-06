# PDRO · Concorso 792 infermieri Azienda Zero + gruppo Telegram (reel 9:16, provinciale)

Kit di Achille del 2/12/2026 (`PROMPT-PER-CLAUDE-CODE.md`, `brief/`, `materiali/`, `testi/`). Fonte dei dati: delibera DG
Azienda Zero n. 764 del 1/12/2026 (`brief/dati-verificati.md`). Copione di `brief/voce-narrante.txt` usato senza modifiche.

## Scelte di Achille (2/12)
- Videoclip: **Heygen 2 image-to-video** dalle foto del kit (al posto di Higgsfield: 35 crediti a clip in 720p, saldo 161).
- Voce: **Luca Ward**, ElevenLabs diretto, eleven_v4 (flow EMYCqR0IAhVTvcsaR1ID, take 1 sessione y7ooLXD0kCKoVtKjD1k8).
- Destinatari: **provinciale**. Robin: prima mandarlo ad Achille.
- Fotogrammi delle 8 scene (`anteprima/fotogrammi_8_scene.jpg`) approvati con «Ok».

## Produzione
- Clip Heygen 2 (1080p, 6 s): reparto 651f767146bf4982921c8988b4a6b4cb, studio 5e773626bdc74b44941da62f7ac52864,
  alba 474d38c4c36642fe8be9638e0604f3ad, corridoio 2aab6b4c1e804ae7ad387dd8189b04a5.
- Grafiche in codice: `grafica/scene.html` (movimento a molla), `grafica/rendi.js` (fotogramma per fotogramma → ProRes con alfa).
- Musica strumentale ElevenLabs (sessione 8lMkd280BqaERwkOrqSu, controllata: nessuna parte cantata), bassa sotto la voce.
- `monta.py 60` / `monta.py 20`: dissolvenze morbide, sottotitoli bruciati Poppins 64 (massimo due righe), file .srt.
- QR: 600 px su fondo bianco, a schermo 10,4 s (60 s) e 7,9 s (corta); **verificato con un lettore (OpenCV)** anche a 360×640:
  porta a https://t.me/+N7Wn1hXP1Uk2ZjU0.
- Testi a schermo aggiunti da Claude (dalle parole della voce e dai dati verificati): «Dopo la scadenza la scelta non si
  cambia.», «Data delle prove», «Ancora non ci sono», «Tre prove e i titoli», «Entra nel gruppo Telegram dei candidati» (copertina).

## Consegna (`output/`)
| file | durata | asset account 1 |
|---|---|---|
| concorso-792-60s.mp4 (24 MB) | 59,6 s | d41926513804414da28bbae4ee1b4dd0 |
| concorso-792-20s.mp4 (6,5 MB) | 23,1 s | 93b9df2f8b3443448228a435f8986dc9 |
| copertina.png, concorso-792-60s.srt, concorso-792-20s.srt | | |
La corta tiene le scene 1, 3, 7, 8; per stare vicino ai 20 s nella scena 7 la voce salta «per chi questo concorso lo vuole
fare davvero». Il QR deve restare almeno 6 s, quindi non scende sotto i 23 s. Non ancora programmato su Robin.

## Robin (3/12, Achille: «Pubblica adesso anche il video del concorso infermieri su tutti i social»)
- Post **1273189**, 3/12 alle 8:55: versione da 60 s su Sanità Social Club 29022, pagina 18051, Instagram 18045 (reel),
  TikTok 18053. Media Robin 2509682. Testo Facebook = `testi-pronti.md` n. 3 + delegati di tutti i territori;
  Instagram/TikTok = n. 6 (link in bio). Commenti: Telegram + altri social, e «Tu per quale azienda concorri? 📍 Scrivilo
  qui sotto 👇 e tagga il collega che lo stava aspettando.» (adattato dal n. 4).
- **YouTube**: i giorni fino all'11/12 sono pieni (limite 5 al giorno): post **1273190** il 12/12 alle 18:10.
- Nota: nel commento n. 8 del kit TikTok è scritto @cislfpaoup; l'account giusto è @cislfpaop.
