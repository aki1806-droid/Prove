# Registro – Schiavonia 14/12, varianti A e B (solo ULSS 6)

Richiesta di Achille (10/12/2026): «altre 2 varianti del video per il 14 dicembre in ULSS 6, cambia un po' tutto».
Scelte: A «Conto alla rovescia» + B «Lettera ai cittadini»; voce ElevenLabs diretto, Luca Ward
(tVdVcJPudubxmTmAw4tE), eleven_v4; HeyGen: connettore (account 1); Robin: non ancora, prima le vede.

## Voce (ElevenLabs)
| | flow | take scelta | crediti |
|---|---|---|---|
| A | 0oJH5CRwqpadvDAftED3 | A_t1 | 326 × 2 take |
| B | bT81zopNRbMyB3ovaWF9 | B_t1 | 486 × 2 take |

Tagli su silencedetect (-40 dB, 0,15 s), non sui tempi delle parole (sfasati di ~0,25 s). Durate montate: A 39,3 s, B 61,16 s.

## Musica ed effetti (ElevenLabs)
| | sessione | crediti |
|---|---|---|
| musica A (eleven_music_v2_5, 45 s) | EaIupA1kdRUQUs5sKHqa | 450 |
| musica B (eleven_music_v2_5, 65 s) | 9Za4CSC5bxJkfNxie4cd | 450 |
| colpo sui numeri | 4e3fSnNPVBbGal1Gw4tV | 8 |
| vibrazione telefono | Oib5d2efEt1NJTrzEKc9 | 8 |
| penna sul foglio | bNs7wFOSrB7IaitYQuAi | 8 |

## Immagini e clip (connettore HeyGen, account 1)
Immagini nano-banana-2.1, 9:16, 2 crediti l'una (in `img/`).
| clip | video_id image_to_video (happywan-prime, 6 s, 1080p) |
|---|---|
| A_orologio | 15c9ab9206715d909e071aa0345b9976 |
| A_telefono | 61f97fd2f52e51c69c42b65c57d5eb32 |
| B_mani | 4e999a1f533b5e63bf28fc5fda2af483 |
| B_postazione | a1424e0079dd5f4b9b3c6e006bc8fbbd |
| B_piazza | 1c5a0b40a03a55d982e7e6f7c908532e |
| B_scrivania | 2007e69cbccb59ec9c82d13521b6f15e |

Ogni clip: 40 crediti premium. Tempi di coda lunghissimi il 10/12: A_orologio pronta dopo ~48 min, A_telefono
dopo ~93 min; le quattro di B ancora in coda alle 20:30. L'anteprima mandata ad Achille usa le foto con un
lento zoom (ffmpeg zoompan) al posto delle clip.

## Montaggio
`python3 monta.py A|B` (video muto, PIL + ffmpeg) poi `python3 mixa.py A|B` (voce, musica abbassata sotto la voce,
effetti, loudnorm -14 LUFS). Uscite in `output/` (non nel repository). Misurato: A -14,2 LUFS, B -13,9 LUFS.

## Post
`TESTO_POST.md`: testi e due commenti per ciascuna variante, scritti da Claude, da approvare.

## Consegne
- A definitiva (clip HeyGen vere): copia d'archivio account 1, asset 7a37b388dd0e4b9194f6a41accd4c507,
  https://resource2.heygen.ai/video/7a37b388dd0e4b9194f6a41accd4c507/original.mp4
