# Registro — CISL FP Pictures stagione 2

## 13/12/2026 — voci e immagini dei trailer 1-4

**Immagini:** 32 con ChatGPT gpt-image-2.6-flare, 1024×1536 (`img/t1a`…`t4h`). Controllate a vista: ospedale
realistico, niente scritte. Alcune (t1a, t1c, t1e, t3a, t4b, t4c) hanno bande nere sopra e sotto: si tagliano al montaggio.

**Narratore «Luca» HeyGen Voice** (cf500e21…, connettore account 1), una traccia per trailer con `[pause]` fra i blocchi,
tempi delle parole in `strumenti/pictures2/luca-p2-N.json`:

| trailer | durata grezza |
|---|---|
| 1 Il colpo degli arretrati | 38,96 s |
| 2 Agente in reperibilità | 41,63 s |
| 3 Naufraghi della notte | 38,30 s |
| 4 L'arringa | 38,80 s |

**Achille (S6), ElevenLabs diretto** eleven_v4, «Achille nuovo 1» KerPEYZvLEWNATg4AARX, una generazione per trailer:

| trailer | durata | crediti ElevenLabs |
|---|---|---|
| 1 | 12,32 s | 93 |
| 2 | 14,48 s | 114 |
| 3 | 11,84 s | 91,5 |
| 4 | 14,48 s | 112,5 |

## 13/12/2026 — clip del trailer 1 (HeyGen account 1, connettore) — lavoro FERMATO da Achille

Inviate 7 clip image_to_video, 6 s, modello happywan-prime, 720p (40 crediti l'una), prima dello stop.
Saldo prima dell'invio: 1.186 crediti premium. Asset immagini (account 1): t1a e682a633…, t4g 0d69312d99bd449895294c54a1b7bf9e.

| immagine | video_id |
|---|---|
| t1a | 02a0bf5075845b118e752be39b63b74c |
| t1b | d934711073a35b258e79174be89200d3 |
| t1c | 9a03d0d717f354dab9634b27767f611c |
| t1d | 34e3152ab0be574e91bbc6dcb5616482 |
| t1e | 4c97abe390e055b39ff8c9a25de4996d |
| t1f | 3117f3b869b25e14b8089d80023ecd9a |
| t1g | 27d685bcb70351e088e6200e166ece2c |

Non inviate: Higgsfield, ElevenLabs, Heygen 2, chiave API.

## 13/12/2026 — Achille: «facciamo solo 2 trailer» (1 e 2); clip del trailer 2 miste

Trailer 3 e 4 sospesi (voci e immagini restano pronte).

Higgsfield Seedance 2.5 (start_image, 5 s, 9:16, 35 crediti l'una, saldo prima 385,02):

| immagine | media_id | job_id |
|---|---|---|
| t2a | 25523bf1-d2a7-4760-b822-ab8128d926bd | c504a8f3-681b-4772-a9e0-5ceee915b276 |
| t2b | 14727db7-a4f5-4216-bbcd-54b3d06339b8 | 3eb2303a-0d41-46eb-8464-bee054e41a1f |
| t2c | e51f14ea-f219-44bc-be28-77e965906c3e | 0b53da40-615c-4d88-b7e1-9d7eb6ffd223 |
| t2d | 26662b4c-8581-48e9-83ce-70deccdd9844 | 0e39b77a-4e5a-4a15-b8e6-1d970925a502 |

ElevenLabs bytedance-seedance-v2.5 (flow mKtUVsVjZbrafRgFnFJr; stima 14.093 crediti, addebitati 7.046 l'una):

| immagine | node_id | session_id |
|---|---|---|
| t2e | 4PoZUr72JK7xMxVI8N3B | gZlqIsP380ZaDwThorxH |
| t2f | azOa9WNmDc3FpYmuT6in | 3q3g11vmXHJMkZarm9U6 |
| t2g | 9GqGcPc8loL3HwghTDes | FFO1PS2Ybws1NxYzbm8o |

## 13/12/2026 — clip scaricate, avatar di chiusura

- Le 14 clip sono tutte complete e scaricate in `clip/` (fuori da git). Clip HeyGen connettore: **20 crediti l'una** (non 40),
  782×1174, 6 s; Higgsfield 720×1280, 5 s; ElevenLabs 786×1178, 5 s. Bande nere da tagliare in t1c, t1e, t1f, t2f.
- Achille S6 (ElevenLabs diretto, atempo 1,12) caricato come asset dell'account 1: T1 `2e052070803d4073a1c27298e7379fbb`,
  T2 `f6415bef87f54a2c88930f7d7353c6a0`.
- Avatar «Aki with a lapel microphone», webm 1080p, connettore account 1: T1 `2968362e7e7ece7de80a3ef7c7e402ef` (11,1 s),
  T2 `e633e42200020cd4b3fd6000a1a791c7` (13,0 s). Costo dei due: 9 crediti. Saldo account 1: **1.037**.
- Musica dal catalogo HeyGen: T1 colpo grosso `1c79d16abba2448492ecd79b116153f5`, T2 spionaggio
  `4ddceb87c2c24f6bb85726873f99e612`; tappeto per S5-S6 `133f4f91a02a4ed89d41d74a34e63938`. «braam» della stagione 1.

## 13/12/2026 — montaggio dei trailer 1 e 2 (`strumenti/pictures2/monta.py`)

- Uscite in `output/` (fuori da git), 1080×1920 e 1920×1080, 30 fps, −16,5 LUFS:
  - Il colpo degli arretrati: 52,0 s (S1 7,8 · S2 6,0 · S3 7,8 · S4 7,4 · S5 10,7 · S6 12,4);
  - Agente in reperibilità: 56,9 s (S1 8,4 · S2 6,4 · S3 7,8 · S4 6,7 · S5 13,3 · S6 14,3).
- Logo in alto a sinistra; «Recensioni di fantasia» leggibile in S4; nessun sottotitolo impresso. Musica a −20 dB circa fino a S5,
  poi il tappeto. «braam» su S1, sul titolo e su S3. Avatar in basso a destra senza cornice; contatti AOUP nella scheda sopra.
- t2h è uscita come dittico: in S5 e S6 si usa un riquadro per volta (crop), senza rigenerare.
- In attesa che Achille li veda: niente Robin prima del suo OK.

## 13/12/2026 — programmazione su Robin (Achille: «uno al giorno dalle 19:00»)

- Copia d'archivio su HeyGen account 1 (https://resource2.heygen.ai/video/<asset_id>/original.mp4):
  colpo 9:16 `45d9776ff3f64f2b88cfbde53a9455d5`, 16:9 `5d08ac3ff93e42e4a9b8f42330cd3de0`;
  reperibilità 9:16 `ef31f5ffcf0d45588904f45b6a8f4ab2`, 16:9 `55edb641c4884471b4fe687f40a287ad`.
- YouTube CISL FP AOUP aveva già il limite di 5 post al giorno il 13 e il 14/12: si parte dal 15.
- Robin **1321432**: Il colpo degli arretrati, mar 15/12 19:00; Robin **1321433**: Agente in reperibilità, mer 16/12 19:00.
  Versione 9:16 sui canali AOUP: YouTube 18260, TikTok 18053, Instagram 18045 (Reel), Facebook 29022 e 18051 (Reel).
  Due commenti (Facebook due voci, Instagram e YouTube in uno), etichette AI attive, label «CISL FP Pictures 2».

## 13/12/2026 — trailer 3 «Naufraghi della notte» (Achille: pacchetto Equilibrio su Higgsfield, voci Higgsfield, avatar HeyGen 1)

- Preventivo a nove pacchetti su tutti i connettori; scelto il 5, Equilibrio: 2 clip MAGI-2 (12,5) + 5 Grok 1.5 Lite (5).
- Voci rifatte su Higgsfield, `elevenlabs_v4`: narratore «Luca» (fc6a1779…) e Achille «Achille-1» (5ea65dbf…), un pezzo
  per frase (`strumenti/pictures2/hf-p2-3.json`, audio in `hf3/`, fuori da git) così i tagli non chiedono trascrizione.
  0,23–0,9 crediti a pezzo. Due pezzi rifiutati al primo invio per il limite di 8 lavori contemporanei (mai partiti),
  rimandati subito. Atempo: Luca 1,10, Achille 1,08. Il trailer 3 suona diverso dai trailer 1-2 (Luca HeyGen Voice):
  scelta di Achille.
- Immagini su Higgsfield: t3a 1edcc409…, t3b 446a2bac…, t3c 6b15de21…, t3d 7144914c…, t3e c90391a5…, t3f e1aa353a…,
  t3g 7e6a8b36…
- Clip: MAGI-2 t3a 011b5971…, t3d 19d81e51…; Grok t3b 17f6147f…, t3c 40940dab…, t3e e2f21a14…, t3f 8905cd07…,
  t3g 60711848… (Grok esce 768×1168).
- Musica HeyGen catalogo `11f633986c4549f98bb759163bd86036` («dark tense cinematic survival»), 53 s.
- Avatar «Aki with a lapel microphone», webm 1080p, connettore account 1: audio asset `8b5c42480e4a4c43be2926df4b281ebf`,
  video `9203266a0b7d428d74512cd5a50f7e08`.

### Trailer 3: montaggio e costo vero (13/12/2026)
- Montati 9:16 e 16:9, 57,3 s (S1 8,6 · S2 6,6 · S3 9,4 · S4 7,1 · S5 13,5 · S6 12,1), volume medio −19,5 dB, picco −3,2 dB.
- t3a (MAGI-2) ha una banda nera in alto: ritaglio `1080:1800:0:110` in BANDE. t3d è pulita.
- Speso: Higgsfield 55,06 crediti (2963,16 → 2908,1: MAGI 25, Grok 25, voci ~5,06); HeyGen 1 connettore 4 crediti per l'avatar (981 → 977).
  Nessuna spesa su chiave API HeyGen, Heygen 2 ed ElevenLabs.
- In attesa del giudizio di Achille; niente Robin finché non dà l'OK.
- Copia d'archivio su HeyGen account 1: 9:16 `5fbc995faa7e4364ab79a0f801787bb8`, 16:9 `77f3369b22c54384a0c70290256bf6f1`.
- Robin **1324386**: Naufraghi della notte, gio 17/12 19:00, 9:16 su Facebook 29022 e 18051 (Reel), Instagram 18045 (Reel),
  TikTok 18053; due commenti, etichette AI. **YouTube 18260 escluso**: il limite di 5 post al giorno è pieno il 17, 18, 19 e 21/12;
  il 20/12 è libero. Robin **1324399**: YouTube 18260, dom 20/12 19:00 (Achille).

## 13-14/12/2026 — trailer 4 «L'arringa» (Achille: pacchetto 5 Equilibrio su Higgsfield, voci Higgsfield, avatar Heygen 2)

- Voci Higgsfield `elevenlabs_v4`: 10 pezzi «Luca» + chiusura «Achille-1» (`strumenti/pictures2/hf-p2-4.json`, audio in `hf4/`).
- Clip dalle immagini ChatGPT t4a-t4g: MAGI-2 t4a (aula piena) e t4d (aula vuota); Grok 1.5 Lite t4b, t4c, t4e, t4f, t4g.
  Nessuna banda nera sulle MAGI-2 questa volta.
- Musica HeyGen catalogo `8ab7e92ccd774da183bb0a3681bf2829` («dark tense cinematic legal atmosphere»), 80 s.
- Avatar **Heygen 2**, look `ded19f7e23e74c14b6cd70a483ea9943` (cardigan beige, mani giunte), Avatar 6 Turbo, webm 1080p 9:16:
  audio asset `a9e046e7d8524e31b1c8d011cb7d36bc`, video `a9f60e3950fea023978b80aa7f25fb9a`. Trasparenza pulita.
  Il webm è a tutta larghezza (1080×1920): nel montaggio righe 40-1100, appoggiato in basso a destra, bordo sinistro sfumato
  (`avatar_foto` in `monta.py`), mai cornice. 9:16 largo 880, 16:9 largo 720.
- Montati 9:16 e 16:9, 58,96 s (S1 9,0 · S2 6,6 · S3 8,5 · S4 7,3 · S5 12,9 · S6 14,7), volume medio −19,5 dB, picco −2,7 dB.
- Speso: Higgsfield 54,83 crediti (2908,1 → 2853,27: MAGI 25, Grok 25, voci 4,83); **Heygen 2 5 crediti per 13,4 s di avatar
  (88 → 83), primo costo misurato su quell'account**. Nessuna spesa su HeyGen 1 (connettore e chiave API) ed ElevenLabs.
- Heygen 2: premium a 0 fino al 30/12, restano 83 crediti aggiuntivi.
- In attesa del giudizio di Achille; niente Robin finché non dà l'OK.

## 14/12/2026 — trailer 5 «Chi ha rubato la pausa?» (Achille: pacchetto 5 Equilibrio con clip ElevenLabs, voci Higgsfield, avatar Heygen 2)

- Immagini ChatGPT t5a-t5h (giallo, accento verde). Voci Higgsfield `elevenlabs_v4`: 10 pezzi «Luca» + chiusura «Achille-1»
  (`strumenti/pictures2/hf-p2-5.json`, audio in `hf5/`).
- Clip **ElevenLabs**, flow `FyqXuVJpUGgTa5OwVIR8`: Kling 2.5 Turbo (5 s, 1176×1764 verticale, nitide) e Veo 3.1 Lite.
  **Veo 3.1 Lite ignora «verticale»: esce 1280×720 16:9, 8 s, con audio.** Non rilanciata: nel 9:16 è ritagliata al centro ed
  è più morbida. Per i prossimi verticali su ElevenLabs meglio Kling.
- Costo vero ElevenLabs: 9.240 crediti (78.749 → 69.509, ≈ 1,52 $); i costi addebitati non coincidono con le stime `estimate_only`.
- Musica HeyGen catalogo `981a86ae17974e0090511cd515768386`, 92 s.
- Avatar **Heygen 2**, look `690f805f4f5b4963af6b680cc3f71bc9` (maglione nero alla scrivania), webm 1080p 9:16:
  audio asset `543baf8f49024c8e9b3619fe6ff55bcb`, video `70e06bfee322eb229704df7809c9772a`. Trasparenza pulita.
  Montaggio: righe 320-1260 (testa e spalle, mani escluse), 9:16 largo 1040, 16:9 largo 760, alone chiaro perché il maglione è
  nero (`alone=True`), mai cornice.
- Montati 9:16 e 16:9, 58,36 s (S1 8,4 · S2 6,5 · S3 9,4 · S4 8,1 · S5 12,1 · S6 13,8), volume medio −19,4 dB, picco −1,6 dB.
  Seconda passata: critica spezzata su tre righe (usciva dal quadro), avatar ingrandito, alone più visibile.
- Speso: ElevenLabs 9.240 crediti; Higgsfield 5,29 (voci, 2853,27 → 2847,98); Heygen 2 4 crediti per 12,6 s (83 → 79).
  Nessuna spesa su HeyGen 1 (connettore 977, chiave API 1,12 $). Immagini ChatGPT in dollari, non misurate.
- In attesa del giudizio di Achille; niente Robin finché non dà l'OK.

## 14/12/2026 — trailer 6 «La compagnia della progressione» (Achille: clip ElevenLabs Kling, voci Higgsfield, avatar Heygen 2 maglione crema)

- **ChatGPT non disponibile**: l'API OpenAI ha risposto 429 «no credits remaining» a tutte e otto le richieste (nessun
  addebito, nessun nuovo tentativo). Achille ha scelto **Higgsfield GPT Image 2.6** (2:3, alta, 2k): stesso stile della serie.
  t6b e t6h sono uscite come collage di tre riquadri: rifatte (Achille) con «una sola immagine, niente collage».
  t6a era in letterbox: tolte le bande nere (1360×1560) e ricaricata su Higgsfield per la clip.
- Clip **ElevenLabs Kling 2.5 Turbo**, flow `OcNTnpT17t9to9nOXEr9`: sette clip da 5 s, verticali 1172×1764 (t6a 1344×1540),
  **2.121 crediti l'una, addebitati per intero** (sul trailer 5 erano stati la metà).
- Voci Higgsfield `elevenlabs_v4`: 10 pezzi «Luca» + chiusura «Achille-1» (`hf-p2-6.json`, `hf6/`).
- Musica HeyGen catalogo `afae7377af7547738f5a971e71e89e5c` («heroic fantasy adventure orchestra»), 94 s, abbassata di 6 dB.
- Avatar **Heygen 2**, look `29605ba211d24a55bccc96c39cb2d8b4` (maglione crema), webm 1080p 9:16: audio asset
  `552577f8039849f889ac25cb4bd71949`, video `bbbdb6b17078af38311e12330a74781d`. Trasparenza pulita; righe 100-1280 (mani escluse),
  9:16 largo 900, 16:9 largo 720, nessun alone (maglione chiaro), mai cornice.
- Montati 9:16 e 16:9, 62,69 s (S1 10,4 · S2 7,8 · S3 10,0 · S4 8,3 · S5 12,1 · S6 14,0), volume medio −19,8 dB, picco −1,4 dB.
- Speso: ElevenLabs 14.847 crediti (69.509 → 54.662, ≈ 2,45 $); Higgsfield 35,29 (2847,98 → 2812,69: 10 immagini + 11 voci);
  Heygen 2 4 crediti (79 → 75). Nessuna spesa su HeyGen 1 (connettore 977, chiave API 1,12 $) né su OpenAI.
- In attesa del giudizio di Achille; niente Robin finché non dà l'OK.

## 14/12/2026 — trailer 4, 5 e 6 programmati su Robin
Un post per trailer, 9:16, alle 19:00, su Facebook 29022 + 18051 (Reel), Instagram 18045 (Reel), TikTok 18053 e
YouTube 18260 insieme (giorni scelti con meno di 5 YouTube in calendario); due commenti, etichette AI.
- Robin **1325733**: L'arringa, mer 23/12 19:00.
- Robin **1325734**: Chi ha rubato la pausa?, sab 26/12 19:00.
- Robin **1325735**: La compagnia della progressione, lun 28/12 19:00.
