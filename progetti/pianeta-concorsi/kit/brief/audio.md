# Audio

## Voce
ElevenLabs, voce **«Luca Ward»** (nel workspace di Achille, voice_id `tVdVcJPudubxmTmAw4tE`), modello **eleven_v4**. Testo in `copione.md`. Tono: narratore di documentari naturalistici: sussurrato, meravigliato, solenne e ironico, con pause comiche prima delle battute secche.
Misurare le pause per i tempi delle scene: `ffmpeg -i voce.mp3 -af silencedetect=noise=-35dB:d=0.25 -f null -`

## Musica (ElevenLabs Music, strumentale, originale)
> Instrumental original orchestral music for a 60-second nature documentary parody ad, no vocals. 0-6s: majestic sweeping strings and french horn at dawn. 6-21s: light curious pizzicato and woodwinds, interrupted three times by a small comic bassoon 'oops' sting. 21-25s: tender solo cello. 25-29s: shimmering wonder with harp and celesta. 29-44s: hopeful, flowing adventure theme with strings and light percussion. 44-49s: solemn uplifting swell. 49-60s: warm grand finale fading out with birdsong.

Volume sotto la voce: 18–20%; più alto nelle pause.

## Effetti sonori (ElevenLabs Sound Effects o librerie libere)
Natura all'alba · click di messa a fuoco · fruscio e ramo che si spezza · gufi e sorsi · ali e notifiche · vento lieve · acqua e coro morbido · passi sull'acqua · sassolini e ding · grilli · passi del branco · accordo solenne · tema finale.
Gli effetti non devono mai coprire la voce.
