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
