# REGISTRO — Eredità Invisibili · tre video per la presentazione del 22 dicembre (6/12/2026)

Pacchetti di Achille (zip «Eredita_Invisibili_22dic_Video_1/2/3»): testi, scene e post **non modificati**.
Cartelle: `ei-p1-l-invito`, `ei-p2-il-sasso-in-tasca`, `ei-p3-domani` (ognuna con `pacchetto/`; il testo intero del libro
e i media non vanno nel repository).

## Scelte di Achille (6/12)
- Voce: **ElevenLabs diretto, eleven_v4**, voce «Achille nuovo 1» (KerPEYZvLEWNATg4AARX). Il brief chiedeva
  eleven_multilingual_v2: vale la regola fissa eleven_v4.
- Clip: immagini Higgsfield (gpt_image_2_6, 9:16) animate con **Heygen 2** (image_to_video heygen-video-1, 1080p).
- Musica: pianoforte solo **generato** (ElevenLabs eleven_music_v2_5, strumentale, 60 s; usata la prima delle due versioni,
  la più uniforme: LRA 3,7).
- Robin: **prima mandarli**; nulla programmato.

## Voce
Flow ElevenLabs RLwu4V9EnTCdnFHcMh8G, due prove per video, trascritte con faster-whisper (trascrivi.py): testo identico.
Scelte: V1 prova 1, V2 prova 1, V3 prova 2 (nella 1 «Eredità» suonava «Eridità»).
voce.py: pause oltre 0,9 s accorciate a 0,9 s (restano quelle prima delle frasi chiave e della data), atempo 1,12,
loudnorm -16. Durate voce: V1 38,0 s · V2 40,5 s · V3 18,3 s; più 2 s finali senza voce.

## Immagini e clip
immagini.json (prompt e stile), clip.json (video Heygen 2), asset.json (asset delle immagini su Heygen 2).
Rifatte tre immagini venute con persone dove il brief non ne vuole (risacca, leggìo, tavolo). Bambini solo di spalle,
mani e piedi; dell'adulto solo mani. Clip 4 crediti premium ogni 5 s (8 s per finestra, mani, telo).

## Montaggio (monta.py, grafiche.py)
EB Garamond (OFL, istanze statiche in ../eredita/font/eb), palette del brief, oro solo per data e luogo.
Testi a schermo identici a scene.md, corsivo per le citazioni, dentro la fascia 250–1500 px, in dissolvenza.
Cartello uguale nei tre video (data e ora / luogo / ingresso gratuito su prenotazione), sempre più di 3 s.
V1 scena 4: buio a metà della dissolvenza, poi la stessa clip più calda. V2: il pianoforte entra su «tieni, papà».
Libro: la copertina vera appoggiata sul tavolo (nessuna copertina inventata). Chiusura: copertina su blu notte,
zoom 100→106%, titolo, autore, «Prenota il tuo posto: link nel post». Musica ≥18 dB sotto la voce, sale solo negli
ultimi 2 s. Livello finale −14 LUFS (due passate). Metadati: solo titolo e autore.

## Consegna (6/12)
| video | durata | LUFS / picco | asset d'archivio (account 1) |
|---|---|---|---|
| V1 «L'invito» | 40,0 s | −13,9 / −1,9 dB | a192a041a8104e12a3b93652446d60c9 |
| V2 «Il sasso in tasca» | 42,5 s | −14,0 / −1,8 dB | 0a810d50ec944220a1fc0c6f9a3da57f |
| V3 «Domani» | 20,3 s | −13,9 / −1,6 dB | ef1450a48e78426ea0d1ff675edab64a |

Link: `https://resource2.heygen.ai/video/<asset_id>/original.mp4`. 1080×1920, 30 fps, H.264 + AAC.
Copie d'invio `_invio.mp4` sotto i 30 MB. Robin: nulla programmato, in attesa dell'OK di Achille.

## Robin (6/12, dopo l'OK di Achille)
Pagina autore = Facebook «Achille Pagliaro» (12322) + Instagram cartografidellanima (18047), come gli altri post della
presentazione; Shorts su YouTube «Achille Pagliaro» (18261). Reel, testi da post.md, due commenti (scritti da Claude).
| post | quando (Roma) | dove |
|---|---|---|
| 1287767 | 9/12 21:00 | V1 FB + IG |
| 1287768 | 10/12 21:00 | V1 YouTube Shorts |
| 1287769 | 14/12 21:00 | V2 FB + IG |
| 1287770 | 15/12 21:00 | V2 YouTube Shorts |
| 1287771 | 21/12 12:30 | V3 FB + IG |
| 1287772 | 21/12 18:00 | V3 YouTube Shorts (lo stesso giorno: il 22 «Domani» sarebbe sbagliato) |
