# Audio

## Voce
ElevenLabs, voce **«Luca Ward»** (nel workspace di Achille, voice_id `tVdVcJPudubxmTmAw4tE`), modello **eleven_v4**. Testo in `copione.md`. Tono: narratore da film sportivo: voce ruvida, ritmata, motivante, come un allenatore, con pause comiche prima delle battute secche.
Misurare le pause per i tempi delle scene: `ffmpeg -i voce.mp3 -af silencedetect=noise=-35dB:d=0.25 -f null -`

## Musica (ElevenLabs Music, strumentale, originale)
> Instrumental original sports movie score, 60 seconds, no vocals. 0-6s: lone breathing, footsteps and a deep drum hit, sunrise synth pad. 6-21s: heavy, slow groove with stumbling rhythm, three hard stops. 21-25s: silence with a heartbeat. 25-29s: first strong drum, rising strings. 29-46s: powerful training montage with driving drums, rhythmic strings and electric guitar. 46-52s: epic peak. 52-60s: triumphant resolution.

Volume sotto la voce: 18–20%; più alto nelle pause.

## Effetti sonori (ElevenLabs Sound Effects o librerie libere)
Passi e respiro · colpo di cassa · fogli che cadono · ronzio del neon · notifiche · battito · tamburi · cronometro · passi sulle scale · porta che si apre · colpo orchestrale.
Gli effetti non devono mai coprire la voce.
