# REGISTRO — Eredità Invisibili · 10 video dei capitoli per la presentazione del 22 dicembre (8/12/2026)

Pacchetti di Achille (zip EI_01 … EI_10) in `pacchetti/`: testi, scene e regia **non modificati** (media fuori da git).
Video da proiettare in sala prima della lettura di ogni capitolo. Strumenti in `strumenti/ei-capitoli/`.

## Scelte di Achille (8/12)
- Voce: **ElevenLabs diretto**, eleven_v4, «Luca Ward» (tVdVcJPudubxmTmAw4tE), testi di `voce_testi/` con i tag.
- Foto animate: **Heygen 2** (image_to_video heygen-video-1, 8 s, 1080p, uscita 1890×1080 a 24 fps).
- Foto dubbie lasciate così: e06a (capelli lunghi mossi), e10b (manica arricciata), e04b (volto del padre sfocato).

## Voce
- Flow ElevenLabs rJO6s7FOGjZiHdoV5dih: una generazione per video, scene separate da `[long pause]` (14.491 caratteri,
  ~14.200 crediti), poi divisione per scena (`dividi.py`: faster-whisper medium, prima parola di ogni scena, taglio a metà
  del silenzio). Nessun atempo: è una lettura lenta.
- Verifica testo/trascrizione scena per scena; i passaggi dubbi ritrascritti da soli. Rifatte:
  - EI_02 scena 2 («me l'ha messo» invece di «me lo ha messo»): presa 2 di due;
  - EI_09 scene 4–5 («le ho trovati» invece di «li ho trovati»): presa 1 di due, tagliata a 17,4 s nel silenzio.
  - Restano come falsi allarmi di trascrizione: «con chiglie» (conchiglie), «si è esistito» (sia esistito, 3 prese su 3
    uguali), «quand'è», «quell'attenzione», 07 «piani/pieni», 06 «strappato dalle mani» (c'è, saltato solo dalla
    trascrizione lunga).
- Testo approvato con un refuso lasciato com'è: EI_01 scena 2 «Non era un cosa» (letto così).

## Foto animate (Heygen 2)
Asset in `strumenti/ei-capitoli/asset.json`, video in `clip.json`. Prompt unico: movimento minimo, push-in lento per le A,
pull-out lento per le B, nessun volto rivolto alla camera, nessuna persona o scritta aggiunta. Controllate su tre
fotogrammi ciascuna. **e04b non usata**: nella clip il volto del padre diventa nitido → foto originale ferma con zoom lento.

## Montaggio (`monta.py`, `etichette.py`)
- Sequenza del pacchetto: C1 + voce 1 (dal 3° s) → S01A zoom lento | foto A | foto B | C2 → S04A (musica −3 dB) | S05A,
  4 s di silenzio con la musica che sale, dissolvenza 1,2 s su S05B tenuto 5 s, nero. Dissolvenze di 1 s, 1,9 s di respiro.
- Clip rallentate fino a 2× con fusione di fotogrammi e, se serve, avanti e indietro; sopra, le etichette del frame
  S02A/S03A rifatte in trasparenza (Playfair Display 700 / 600 corsivo, OFL, in `font/`).
- Musica: un solo brano per tutti e dieci, pianoforte e violoncello lento dal catalogo HeyGen (20c2c419…, 128 s), −22 dB
  sotto la voce (RMS), sale di 10 dB nel silenzio finale. Finale −16 LUFS, picco −1,5 dB.
- Sottotitoli: non messi (facoltativi in sala; «niente scritte superflue»).

## Consegna (8/12)
Tutti controllati su 12 fotogrammi ciascuno (sequenza, etichette, dissolvenze, cartello finale, nero) e in loudness.
Link: `https://resource2.heygen.ai/video/<asset>/original.mp4` (account HeyGen 1, caricati con `consegna.py`).

| video | durata | LUFS / picco | asset |
|---|---|---|---|
| EI_01 Quando gli allievi diventano maestri | 1:54,5 | −15,8 / −1,5 | bbdfd83aa9e34f018c57266d171a0f85 |
| EI_02 Il tempo dei sassi | 1:45,6 | −15,9 / −1,4 | b1e18a01b0834d6586282d5aea0dc836 |
| EI_03 Geografie dell'istante | 1:43,9 | −15,8 / −1,4 | eb4ffb5f9d9946ee9b49595d80eb9401 |
| EI_04 La febbre della lentezza | 1:43,4 | −15,8 / −1,4 | 46b7241d50394a5d972d0cb9bb149c1f |
| EI_05 Parole senza velo | 1:48,4 | −15,9 / −1,3 | 13a8ac78f15143aa9b6191ccb75ade5e |
| EI_06 Lacrime senza vergogna | 1:36,0 | −16,0 / −1,5 | abf2c85e55444b60b766f84123a67554 |
| EI_07 Stelle sul marciapiede | 1:39,7 | −16,0 / −1,1 | 42210d5a00314bb7addcc188e3b73fbe |
| EI_08 Cadere mille volte | 1:47,1 | −15,8 / −1,4 | 432daa9408d44cbaad3434466539c5a3 |
| EI_09 Perdonare in due minuti | 1:41,8 | −15,7 / −1,5 | e65e4a45ecc84910a67b72bf94e64546 |
| EI_10 L'eredità che fluisce in entrambe le direzioni | 1:47,7 | −15,9 / −1,3 | 330c4e2daf474e1cb17efe73f584e638 |

Durate sotto la forbice del pacchetto (1:50–2:15) tranne l'01: la voce legge al suo passo naturale, senza rallentarla.
Achille (8/12): vanno bene così, nessun allungamento. Robin: nulla programmato.

## EI_11 «Amare senza condizioni» (capitolo XVI) – video di prova, 8/12/2026

- Achille: «Facciamo la prova di un ulteriore video, un capitolo in più». Scelte: capitolo XVI «Amare senza condizioni»;
  copione scritto da Claude dal libro; voce Luca Ward su ElevenLabs diretto e animazioni su Heygen 2, come EI_01–10;
  **immagini fatte con ChatGPT** (Achille, 8/12).
- Copione in `pacchetti/EI_11_Amare_senza_condizioni/SCRIPT.md` (207 parole, ~1:50), in attesa di approvazione.
- Immagini: Achille ha precisato «voglio che usi la API di openai». Generate con l API OpenAI (gpt-image-2, 1536×1024 high;
  la chiave la aggiunge il proxy, non è nel repository), tre su tre buone al primo colpo: e11a ingresso, e11b mani, e11c tavolo.
  Script `strumenti/ei-capitoli/openai_img.py`, prompt in `PROMPT_IMMAGINI_CHATGPT.md`.
- Citazione per C2: «Il loro amore non ha un termometro.»
- 8/12: Achille approva il copione. Voce Luca Ward, una generazione (sessione EVgMMQzIqAskgwPkpSEU, 1.344 crediti, 79,9 s);
  divisa con dividi.py, somiglianza 0,97–1,00. L'unico scarto, «Li bambini» nella scena 4, era di Whisper: riascoltata
  la finestra da sola, legge «I bambini vedono».
- Clip Heygen 2: e11a b9420279ee6a4b719df37f9a99c9f00a (il piccolo verso il papà), e11b e23b478464d845b6add37d60eff363f6
  (mano nel vialetto). Nessun volto, buone tutte e due.
- Grafiche e clip C1/C2 fatte da Claude (non c'era un pacchetto): `strumenti/ei-capitoli/grafiche11.py`; cartello finale
  con «Credevo di crescerli. Mi stavano ricrescendo.»
- Montaggio monta.py: **1:39,3**, −15,9 LUFS, picco −1,4 dB.
  Consegna: https://resource2.heygen.ai/video/2a6a13c18d004aef98f5fa962e1939c6/original.mp4
