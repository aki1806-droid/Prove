# Audio

## Voce narrante
- ElevenLabs, voce **«Luca Ward»** (nel workspace di Achille; voice_id `tVdVcJPudubxmTmAw4tE`), modello **eleven_v4** (gestisce i tag di recitazione tra parentesi quadre).
- Testo: `copione.md`, sezione "Testo pulito".
- Dopo la generazione, misurare le pause per allineare le scene:
  `ffmpeg -i voce.mp3 -af silencedetect=noise=-35dB:d=0.25 -f null -`

## Musica (ElevenLabs Music, strumentale)
Prompt suggerito:
> Instrumental comedic underscore for a 60-second ad, no vocals. 0-5s: fake epic trailer intro with deep brass hit. 5-30s: playful pizzicato strings, bassoon and light percussion, mischievous and quirky, with a short pause every 4-5 seconds for a comedic stamp hit. 30s: record scratch and one second of silence. 31-48s: upbeat, warm, motivating pop-orchestral groove with claps. 48-52s: short epic choir swell. 52-60s: bright, happy ending with a final chord. 110 BPM.

Volume nel mix: 15–18% sotto la voce, più alto nelle pause e nel coro della scena 12.

## Effetti sonori (ElevenLabs Sound Effects o libreria libera)
"BRAAAM" da trailer · boing da cartone · pop per le scritte · starnuto · slurp di caffè · ronzio elettrico · raffica di notifiche · arpa magica · ukulele che si interrompe · timbro "TUNK" (5 volte, sempre uguale) · graffio di disco · coro epico · applauso con risate · miagolio · accordo finale.
Gli effetti non devono mai coprire la voce.
