# Registro — CISL FP «Buoni pasto statali: via il tetto dei 7 euro?»

## Versione 2 — consegnata il 1° dicembre 2026 (Heygen 2)

| campo | valore |
|---|---|
| account | **Heygen 2** (account 2), scelto da Achille dopo l'esaurimento dei crediti dell'account 1 |
| per chi | **solo AOUP** — chiusura con cisl.fp@aopd.veneto.it, Achille 391 127 1018, Giovanna Vullo 389 928 5301 |
| video 16:9 | `69fd3fdefce81c34ec7e614e3293c956` — **239,4 s (3:59)**, 1080p, 30 scene |
| short 9:16 | `17664f27d1d0a2c1843e6b3520717f9e` — **77,8 s**, 1080p, 8 scene |
| avatar 16:9 | `c5076ef10dd44a2b8ef08a90392e9f9d` cardigan beige al microfono (orizzontale), scelto da Achille |
| avatar 9:16 | `ded19f7e23e74c14b6cd70a483ea9943` cardigan beige mani giunte (verticale) |
| sottotitoli | **non impressi**; SRT a parte: `cisl-buoni-pasto-16x9.srt`, `cisl-buoni-pasto-short.srt` |
| originale 16:9 | https://resource2.heygen.ai/video/229d51f24734429580046a244856010b/original.mp4 (83,7 MB, risponde 206) |
| originale short | https://resource2.heygen.ai/video/3fdd817aba114d7e88f8051108dcce15/original.mp4 (33,4 MB, risponde 206) |
| copie d'invio | 16:9 28,4 MB (855 kbps, due passate) · short 28,2 MB (2.832 kbps) |
| batch Heygen 2 | `a3720e382a12426584beef65b3c9fe3b` (62 file) · `9c034a53d392443ab25e09756ef2b52b` (chiusura AOUP) · `81c718ae942348f8bf8ed6453876c135` (originali) |
| id | `copioni/cisl-bp-assets-heygen2.json`, scene in `copioni/cisl-bp-scene16-heygen2.json` e `cisl-bp-scene9-heygen2.json` |

**Una trappola nuova**: in 9:16 `create_video_from_studio` **non ritaglia** un avatar
orizzontale, lo mette in una striscia su fondo bianco. Il primo short
(`933ed8e14423896a98fad8afdeaa2919`) è uscito così ed è stato scartato: nei verticali
si usa un look verticale.

**Controlli fatti**: foglio di fotogrammi di tutti e due (un fotogramma ogni 8 s nel
16:9, ogni 2,5 s nello short), `ffmpeg -v error` pulito su originali e copie, durate
contro l'attesa (239,6 → 239,4 s).
**Non fatto**: il controllo del labiale per correlazione (§4 delle regole) — con
`create_video_from_studio` l'audio è quello caricato, quindi lo scarto è zero per
costruzione, ma non l'ho misurato.

### Da fare (Achille)
- Approvare i testi social in `cisl-buoni-pasto-post.md` e il link del canale WhatsApp AOUP.
- Data e ora su Robin.
- Verificare prima di pubblicare se l'emendamento Giovine è stato approvato o modificato.
- Musica: non aggiunta.

## Versione 1 — bloccata (account 1 senza crediti)

Video informativo CISL FP dall'articolo de *Il Messaggero* del 30 novembre 2026
(p. 12, «Buoni pasto per gli statali, aumento in Manovra. "Via il limite dei 7
euro"»). Stesse regole del canale — avatar intero e mai coperto, una slide per
ogni concetto ed elenco, voce tagliata e accelerata — con la palette CISL FP al
posto di quella de La Parola Giusta.

| campo | valore |
|---|---|
| stato | **montaggio pronto, render bloccato**: crediti HeyGen esauriti (3 su 5.000, reset il 5 dicembre 2026) |
| video 16:9 | tentativo `3b35b0c6f14ce8de57a6a03b3b8d2788` — fallito `AVATAR_VIDEO_GENERATION_OUT_OF_CREDIT` |
| short 9:16 | tentativo `c5da42b562a224d098ac739f5c5ac8e3` — fallito, stesso motivo |
| scene | 16:9: 30 — copertina, 6 avatar, 17 slide animate, 3 immagini, 3 clip, chiusura · 9:16: 8 |
| durata attesa | 16:9: 239,6 s (3 + 226,6 di parlato + 10) · 9:16: 75,3 s |
| copione | 3.908 caratteri in 24 blocchi, media 162 |
| voce | «Achille nuovo 1» `KerPEYZvLEWNATg4AARX`, `eleven_v4`, **ElevenLabs diretto** (scelta di Achille), una traccia sola, 1,12× in post |
| flow ElevenLabs | `3GvOOcnGqNuu3Ep2qoav` · traccia A nodo `bFgsmHmMtZlwHy1iv7EQ`, sessione `RlT1HPDtI11EX0FHbt7W` |
| costo voce | 3.954 crediti ElevenLabs + 505 di prova + 47 di controprova + 76 di prova dei tagli interni |
| riprese | Higgsfield: 3 video Seedance 2.5 1080p 5 s, 3 immagini GPT Image 2.6 2K |
| batch HeyGen | `281fc13226c34299964df2c183ccebaf`, 67 file, tutti `completed` — id in `copioni/cisl-bp-assets.json` |
| avatar | `89cf01e0c22547169c460186be0c67a8` «Aki in his studio», verificato esistente il 1° dicembre |

## Per rimontare

Le liste di scene sono in `copioni/cisl-bp-scene16.json` e
`copioni/cisl-bp-scene9.json`, già con gli asset_id permanenti: basta passarle
a `create_video_from_studio` (16:9 o 9:16, 1080p,
`caption: {file_format: "srt", style: "default"}`). Non serve rigenerare niente.

## Palette e grafica

Verde scuro `#06331a` · verde `#009640` · rosso `#c8102e` · giallo `#ffd200`
(quelli della mail del kit CISL FP). Titoli Archivo 900 al 75% di larghezza,
testo Inter, citazioni Fraunces corsivo. Logo CISL FP Padova Rovigo in un
badge bianco in alto a sinistra, sempre alla stessa coordinata (il PNG ha il
fondo bianco ed è piccolo, 225×109: va bene a quella misura, non oltre).
Generatore nuovo: `script/cisl/gen.mjs`, con i layout `cover`, `ticket`,
`prezzi`, `barre`, `cartellino`, `statement`, `flusso`, `split`, `quote`,
`giant`, `memo`, `elenco`, `closing`, in 16:9 e 9:16.

## Tagli

**23 confini, 21 giusti alla prima passata.** Due erano spostati, entrambi
con la stessa firma: la coda breve dopo una frase fatta («L'ha perso nel
carrello.» in `s06`, «Noi ci saremo.» in `s24`) finiva nel blocco dopo.
`correggi` li ha spostati di +1,45 e +0,85 s, e una controprova da 47
crediti li ha confermati. `s05` risultava «senza coda» solo perché lo
scriba ha scritto «17,3» in cifre.

**Quattro blocchi sono spezzati in due scene** (`spezza.py`): la prima frase
su una ripresa, il resto sulla slide — `s03` (immagine del buono → biglietto
da 7 €), `s04` (clip del bar → grafico), `s09` (aula parlamentare →
emendamento Giovine), `s20` (vassoio della mensa → «4 €»). I quattro tagli
interni sono verificati per trascrizione.

## Le scelte fatte al posto di Achille — da confermare

- **Brand: CISL FP Padova Rovigo**, perché è l'unico logo CISL FP presente;
  slogan in chiusura «Meno attese · Più diritti».
- **Nessun aneddoto**: in un video di notizia sindacale una testimonianza
  inventata sembrerebbe vera. I dati sono tutti dell'articolo.
- **Un conto derivato**, dichiarato a schermo: 7 € ÷ 1,249 = 5,60 € di potere
  d'acquisto sui soli alimentari, base ottobre 2021.
- **Il grafico di `c04` è illustrativo** e lo dice («Andamento illustrativo»):
  l'articolo dà la variazione 2021–2025, non la serie dal 2012.
- **Lo short** prende 7 blocchi del montato (`s02`, `s05`, `s10`, `s11`,
  `s12`, `s16`, `s25`) e la chiusura da 3 s: niente voce nuova.
- Citazioni di Chierchia riportate come nell'articolo; Battaglia
  (Confsal-Unsa) e lo scontro delle Regioni sulla sanità sono rimasti fuori
  per tenere il video sul buono pasto.
