# Audio

## Voce
ElevenLabs, voce **«Luca Ward»** (nel workspace di Achille, voice_id `tVdVcJPudubxmTmAw4tE`), modello **eleven_v4**. Testo in `copione.md`. Tono: narratore di trailer di supereroi: epico, ma con ironia e calore, con pause comiche prima delle battute secche.
Misurare le pause per i tempi delle scene: `ffmpeg -i voce.mp3 -af silencedetect=noise=-35dB:d=0.25 -f null -`

## Musica (ElevenLabs Music, strumentale, originale)
> Instrumental original music for a 60-second superhero comic book trailer parody ad, no vocals. 0-5s: bold orchestral hit and heroic brass fanfare opening. 5-21s: punchy action music with staccato strings and drums, interrupted three times by a comic 'defeat' sting (descending brass wah). 21-25s: soft, sad solo piano with rain ambience. 25-29s: powerful rising energy swell with choir-like synth. 29-44s: driving heroic training montage with drums and electric guitar. 44-49s: epic tension then a heroic chord. 49-60s: triumphant hero theme ending with a final orchestral hit.

Volume sotto la voce: 18–20%; più alto nelle pause.

## Effetti sonori (ElevenLabs Sound Effects o librerie libere)
Pagina che si gira · grancassa · ruggito di carta · colpi da fumetto (3 volte) · orologio · sorso · ronzio di notifiche · pioggia · coro epico ed energia · pagine e ding · colpi a ritmo · città di notte · fanfara · battito · tema finale.
Gli effetti non devono mai coprire la voce.
