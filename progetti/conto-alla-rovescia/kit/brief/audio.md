# Audio

## Voce
ElevenLabs, voce **«Luca Ward»** (nel workspace di Achille, voice_id `tVdVcJPudubxmTmAw4tE`), modello **eleven_v4**. Testo in `copione.md`. Tono: narratore di trailer thriller: voce bassa, tesa, poi calda e decisa, con pause comiche prima delle battute secche.
Misurare le pause per i tempi delle scene: `ffmpeg -i voce.mp3 -af silencedetect=noise=-35dB:d=0.25 -f null -`

## Musica (ElevenLabs Music, strumentale, originale)
> Instrumental original cinematic trailer music, 60 seconds, no vocals. 0-6s: deep ticking clock and low drone, sparse heartbeat. 6-21s: tense minimal pulse with muted piano notes and rising strings, three short hits separating three moments. 21-25s: near silence, a single soft piano note. 25-29s: warm swell, hope. 29-46s: driving emotional build with strings, piano ostinato and percussion following a heartbeat tempo. 46-50s: huge cinematic hit as the clock reaches zero. 50-60s: warm, confident resolution that fades.

Volume sotto la voce: 18–20%; più alto nelle pause.

## Effetti sonori (ElevenLabs Sound Effects o librerie libere)
Tic-tac profondo · battito · respiro · fogli e penna · macchinetta del caffè · vibrazioni del telefono · silenzio · penna · cronometro · vento · ultimo tic con colpo orchestrale.
Gli effetti non devono mai coprire la voce.
