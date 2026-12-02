# PDRO · «Riavvolgiamo il nastro» · Arretrati PS/SUEM: tassazione separata (reel 9:16, 116 s)

Pacchetto di Achille del 2/12/2026 (`00_ISTRUZIONI_CLAUDE_CODE.md`, `SCRIPT.md`, frame, clip animate, foto). Fonte:
comunicazione aziendale del 2/12/2026, prot. 86229. Testi del pacchetto usati così come sono.

## Scelte di Achille (2/12)
- HeyGen: **Heygen 2**, avatar **cardigan beige mani giunte** `ded19f7e23e74c14b6cd70a483ea9943` (webm, 9:16, 1080p).
- Voce: **ElevenLabs diretto**, eleven_v4. Narratore **Luca Ward** `tVdVcJPudubxmTmAw4tE` (richiesto a lavoro avviato:
  le take con «Voce calda 40 v4» sono state scartate); Achille «Achille nuovo 1» `KerPEYZvLEWNATg4AARX`, atempo 1,12.
- Destinatari: **entrambi**. Due versioni:
  - `..._AOUP.mp4`: chiusura con l'avatar a testa e spalle in basso a destra, scheda con tutte e due le mail
    (fp.padova.rovigo@cisl.it e cisl.fp@aopd.veneto.it, aggiunta in `grafiche/S09A_mail2.jpg`);
  - `..._PROVINCIALE.mp4`: «il video provinciale senza avatar», scheda originale del pacchetto.
- Robin: prima si manda il video ad Achille.

## Produzione
- Voci: flow ElevenLabs `EMYCqR0IAhVTvcsaR1ID`, sessioni in `voci_sessioni.json`. Scena 1 rifatta perché Luca Ward diceva
  «indemità» (riscritta «dell'indennità, di Pronto Soccorso,»). Take scelte in `scegli_take.py` (trascrizione locale).
- Musica synthwave (eleven_music_v2_5, 130 s) e suoni VHS (rewind, clunk, timbro, glitch, FF, pop) generati in quel flow.
- Foto animate Heygen 2 image_to_video (5 s, 1080p, ritaglio verticale): ps_notte 04ed149098ae41b8b6900a987faa378a,
  e_uff ad150c575292489e9c723c772ae9b69d, n_consegne 93e0974e071d49f38051189f0291a1d2.
- Avatar Heygen 2: video 30366c08e771889da8ce299550457004 (audio asset 7fcd74959d8d4ee287a3ea1f5a174592).
- Montaggio `monta.py`: clip del pacchetto → foto con OSD VHS → frame con push-in; disturbo VHS sui tagli; spunte della
  scena 7 a tempo con la voce; ● REC che lampeggia; sottotitoli Montserrat bianchi con bordo nero in basso.

## Consegna
| versione | copia d'invio | asset account 1 |
|---|---|---|
| AOUP (con avatar) | `PDRO_PS_Tassazione_Separata_Avevamo_Ragione_AOUP_invio.mp4` 28 MB | 87fbc5daf887483aa3c74a9e6381378c |
| provinciale (senza avatar) | `PDRO_PS_Tassazione_Separata_Avevamo_Ragione_PROVINCIALE_invio.mp4` 28 MB | 6ec49c6433a44ae8b66d89d0227d422d |
Link: `https://resource2.heygen.ai/video/<asset>/original.mp4`. Non ancora programmato su Robin.
