# Audio

## Voce
ElevenLabs, voce **«Luca Ward»** (nel workspace di Achille, voice_id `tVdVcJPudubxmTmAw4tE`), modello **eleven_v4**. Testo in `copione.md`. Tono: annunciatore da sala giochi, enfatico e ironico.
Misurare le pause per i tempi delle scene: `ffmpeg -i voce.mp3 -af silencedetect=noise=-35dB:d=0.25 -f null -`

## Musica (ElevenLabs Music, strumentale, originale)
> Instrumental chiptune 8-bit and 16-bit retro video game soundtrack for a 60-second ad, no vocals. 0-4s: arcade cabinet power-on and bright title jingle. 4-24s: bouncy, quirky platformer theme at 130 BPM, interrupted three times by a short descending 'game over' jingle. 24-28s: slow, sad, minimal chip melody with a ticking countdown. 28-30s: big power-up fanfare. 30-46s: energetic, heroic chiptune with driving drums, rising arpeggios, feel-good. 46-52s: dramatic boss-battle tension with low bass, then a triumphant hero chord. 52-60s: happy victory theme ending with a final coin sound.

Volume sotto la voce: 18–20%; più alto nelle pause e nei jingle.

## Effetti sonori (ElevenLabs Sound Effects o librerie libere, stile 8 bit)
Accensione del cabinato · blip di selezione · salto · jingle di game over (3 volte, uguale) · sorso di caffè · power down · bolle "blop" · notifiche · battito e tic del countdown · fanfara del power-up · monete · conteggio punti · "level up" · grillo · "player joined" · ruggito del boss · flip delle carte · moneta nella fessura · spegnimento CRT.
Gli effetti non devono mai coprire la voce.
