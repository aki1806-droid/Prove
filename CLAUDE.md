# La Parola Giusta — canale YouTube di Achille Pagliaro

Questo repo tiene lo standard di produzione dei video del canale.
**Prima di produrre o modificare un video, leggi `produzione/STANDARD.md`.**
`produzione/METODO.md` è la stessa cosa in forma operativa ed esportabile: la
pipeline passo per passo e, in testa, le domande da fare ad Achille prima di
cominciare.
`produzione/MASTER.md` è la versione madre, valida per qualunque video o
corso: tema, colori e durata sono variabili da compilare in testa, e tutto il
resto — quanti caratteri scrivere, quanti blocchi, quante scene — si ricava da
quelle con un'aritmetica fissa.
È la modalità predefinita: va applicata senza che venga richiesta ogni volta.

In due righe: avatar mai scontornato e mai coperto da grafiche, e molte slide
a piena inquadratura — una per ogni concetto e per ogni elenco, non solo per
le frasi chiave.

## La voce non ha più una risposta sola: si chiede

**Ogni volta che si propone o si comincia un video, PRIMA di generare
qualunque cosa va chiesto ad Achille con quale strumento fare la voce.** Non è
una decisione già presa come le altre: è l'unica cosa che si domanda sempre.

Le strade sono due, tutte e due con la stessa voce e lo stesso modello
`eleven_v4`:

| | come | costo di una lezione da 10 minuti |
|---|---|---|
| **ElevenLabs diretto** | `creative_create_flow` + nodi `tts` | ~10.400 crediti ElevenLabs (**$1,73**), più ~1.000 crediti di trascrizione per verificare i tagli |
| **HeyGen come passante** | `create_speech`, `engine: "elevenlabs"`, `settings: {"model_id": "eleven_v4"}` | **~31 crediti** del piano HeyGen (voce: 30–31 a lezione dalla 7.2 alla 7.5, 39 sulla sola 7.1; render: 1), e **la trascrizione di verifica non serve**: i confini si costruiscono con una pausa e `confini_heygen.py` li trova da solo |

Misurato il 13 ottobre 2026 su cinque campioni, non stimato: **1 credito ogni
16,7 secondi** di grezzo, arrotondati per eccesso **a ogni chiamata** — perciò
le tracce lunghe, non un blocco per chiamata. Sulla prima lezione vera, la
7.1, la voce è costata **39 crediti** e il render **1**; sulla 7.2, con un
grezzo della stessa lunghezza (703 s contro 704) e il saldo letto subito
prima e subito dopo, **30**; poi **31, 31 e 30** sulla 7.3, 7.4 e 7.5. I 39
della 7.1 sono rimasti l'eccezione, senza spiegazione.

**Due cose erano aperte e sono state chiuse la sera stessa del 13 ottobre:**

1. **il limite del timeout sta fra 3.097 e 3.401 caratteri.** 2.243, 2.526 e
   3.097 passano; 3.401 va in timeout a 60 secondi. Un copione da 10.400
   caratteri va in **quattro o cinque tracce** sotto i ~2.900 (la 7.1 ne ha
   usate cinque, perché le pause di confine allungano il testo);
2. **HeyGen è il 3,3% più LENTO**, non più veloce: 15,71 contro 16,25
   caratteri al secondo sul grezzo. (Il «5% più veloce» del 13 ottobre era un
   errore di confronto: un campione da 229 caratteri contro la media di una
   traccia intera, e i campioni corti hanno meno pause di frase.) Con HeyGen
   l'`atempo` va portato da 1,12 a **1,16**, e **le due sorgenti non si
   mescolano dentro lo stesso corso**.

**Non si usano mai** il TTS proprio di HeyGen (`heygen_voice`, `starfish`,
`orca`) né il Video Agent per la voce: quelli producono balbettii e artefatti,
verificato più volte. La strada HeyGen di cui sopra non è il loro TTS: è
ElevenLabs fatturato da HeyGen.

**Prova chiusa, decisione aperta.** Il modulo 7 del corso LNV, cinque
lezioni, è stato fatto tutto con la strada HeyGen per deciderla sui fatti:
**161 crediti** di voce più 5 di render, **213 confini su 213** giusti al
primo colpo senza trascrizione, e due cose imparate — il parametro `speed`
viene ignorato (si rallenta in post con `PIANO` e `ATEMPO` di `tagli.py`) e
il costo è stabile a 30–31 crediti a lezione. I numeri sono in
`produzione/registri/lnv-modulo-7.md`. **La scelta della strada da tenere è
di Achille**: finché non la fa, i video nuovi restano su ElevenLabs diretto,
e la domanda sullo strumento si fa comunque ogni volta.

## Per chi è il video: si chiede sempre anche questo

**Dal 21 ottobre 2026, ogni volta che Achille propone un video, insieme alla domanda sulla voce va chiesto se è per il
provinciale** (CISL FP Padova Rovigo, quindi tutti i territori: AOUP Padova, ULSS 6 Euganea, ULSS 5 Polesana) **o solo
per l'Azienda Ospedale-Università di Padova.** Da questo dipendono testi, didascalie, canali WhatsApp e contatti: per il
provinciale si citano tutti e tre i territori e i delegati di ciascuno (`metodo/REFERENTI-CISL-FP.md`); per l'AOUP solo
quelli dell'AOUP.

## HeyGen: connettore prima, poi la chiave API

Dal 27 ottobre 2026: quando i crediti del connettore HeyGen finiscono, si usa la chiave API dello **stesso account**
(aki.pagliaro@gmail.com), che ha un portafoglio a parte. Lo strumento è `progetti/strumenti/heygen_api.py` (voci
eleven_v4, asset, avatar anche webm, effetti sonori dal catalogo HeyGen). La chiave non va mai nel repository (è pubblico):
sta negli ambienti come segreto di rete di tipo **Bearer** per `api.heygen.com`, che il proxy aggiunge da
solo; in alternativa `HEYGEN_API_KEY` o `/root/.config/heygen/api_key`.

## HeyGen: tre strade, si chiede sempre quale

La regola completa, in forma portatile per qualunque progetto, è in **`metodo/HEYGEN-2.md`**.

Dal 15 novembre 2026 (Achille) c'è un terzo accesso a HeyGen, il connettore **«Heygen 2»** (strumenti `mcp__Heygen_2__*`),
oltre al connettore HeyGen (`mcp__Heygen__*`) e alla chiave API. **Prima di ogni video si chiede ad Achille quale dei tre
usare**, insieme alle domande su voce e destinatari. Heygen 2 è un **account diverso**: verificato il 15/11, piano Pro con
2.000 crediti premium (rinnovo al 30/11) più 335 aggiuntivi. **Non ha l'avatar «Aki with a lapel microphone»**
(e6d73d660d354b94b0a50c9692b7c34e, «avatar look not found»): ha i suoi avatar privati («Achille Digital», «AKI 2»,
«Sindacalista CISL FP» e altri). Asset, video e voci di un account non si vedono dall'altro.

**Avatar da usare su Heygen 2** (indicati da Achille il 15/11, verificati: pronti, stesso gruppo 077af0c52e344e008baf027e8100f676):

| look ID | com'è | formato |
|---|---|---|
| `29605ba211d24a55bccc96c39cb2d8b4` | maglione color crema, sfondo chiaro neutro | verticale 608×1080 |
| `d9da868060f946c7a5b04dd81fc99938` | giacca e cravatta blu, alla scrivania, grattacieli dietro | orizzontale 1920×1080 |
| `ded19f7e23e74c14b6cd70a483ea9943` | cardigan beige su maglietta bianca, mani giunte | verticale 608×1080 |
| `690f805f4f5b4963af6b680cc3f71bc9` | maglione nero, alla scrivania, finestre della città dietro | verticale 1536×2752 |
| `c5076ef10dd44a2b8ef08a90392e9f9d` | cardigan beige al microfono da podcast, libreria e lampada | orizzontale 2752×1536 |

Sono **avatar foto** (photo_avatar), ma secondo Achille (15/11) si usano **esattamente come sull'altro account**, compreso
il webm senza sfondo: stesse impostazioni di «Aki with a lapel microphone» (create_video_from_avatar, audio come asset
dello stesso account, webm, 1080p). Alla prima prova si controllano trasparenza e labiale.

## «OSS» a voce: sempre «operatori socio sanitari»

Dal 3 novembre 2026 (Achille): nei testi parlati, **OSS si dice sempre per esteso**, «operatori socio sanitari» (al
singolare «operatore socio sanitario»), anche se il pacchetto scrive la sigla. Nelle grafiche e nei testi dei post la
sigla OSS può restare. Prima di generare le voci si controllano i `voce_testi/` con `grep -n OSS`.

## Mail di contatto per l'AOUP: cisl.fp@aopd.veneto.it

Dal 18 novembre 2026 (Achille): in tutti i materiali **per l'AOUP** (video, volantini, mail, post) la mail di contatto è
sempre **cisl.fp@aopd.veneto.it**, insieme ad Achille 391 127 1018 e Giovanna Vullo 389 928 5301.
`fp.padova.rovigo@cisl.it` resta la mail della struttura provinciale (materiali provinciali, piè di pagina con le sedi).

## Facebook AOUP: sempre tutte e due le pagine

Dal 29 novembre 2026 (Achille): nei caricamenti per l'AOUP su Robin si mettono **entrambe** le pagine Facebook,
**Sanità Social Club** (profilo 29022, collegata il 29/11) e **CISL FP - Sanità AOUP Social Club** (18051, bloccata da Facebook
dal 18/11 con OAuthException 368, ma va lasciata nei post). Quindi i canali AOUP sono: YouTube 18260, TikTok 18053,
Instagram 18045, Facebook 29022 e 18051.

## Ogni post ha due commenti

Dal 30 novembre 2026 (Achille): **ogni post** pubblicato sui social ha sempre due commenti:
1. un commento che **invita agli altri social** (YouTube, Instagram, TikTok, Facebook, canale WhatsApp);
2. un commento **con lo stesso stile comunicativo del post** (una domanda, un invito a raccontare o a taggare un collega,
   nel tono della serie).
Su Facebook vanno in `platform_options.facebook.comments` (due voci). Instagram e YouTube accettano un solo primo commento
(`instagram.comment`, `youtube.comment`): lì i due testi vanno insieme nello stesso commento. TikTok non ha commenti da API.
Le storie non hanno commenti. Canali AOUP: YouTube https://www.youtube.com/@CISLFPAOUP, Instagram
https://www.instagram.com/cislaop, TikTok https://www.tiktok.com/@cislfpaop, Facebook https://www.facebook.com/sanitasocialclub,
WhatsApp https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R.

## I figli di Achille: due bambini maschi

Dal 6 dicembre 2026 (Achille): nei video e nelle immagini sui suoi figli (Eredità Invisibili e simili) sono **sempre due
bambini maschi**, fratelli, «il grande» e «il piccolo»: capelli corti da maschietto, mai chignon, trecce o vestitini.
L'adulto con loro è il papà. Ogni immagine si controlla per questo prima di animarla.

## Immagini e clip: si chiede sempre con quale strumento

Dal 10 dicembre 2026 (Achille): **prima di generare qualunque immagine o clip animata si chiede ad Achille con quale
strumento farla**, proponendo ogni volta tutte le opzioni, insieme alle altre domande fisse (voce, destinatari, HeyGen,
Robin). Non si sceglie da soli, nemmeno quando una strada è già stata usata nel progetto.

**Immagini**
- Higgsfield, connettore (`generate_image`)
- ElevenLabs, connettore (`creative_generate_image`)
- HeyGen, connettore dell'account 1 (`create_image`, nano-banana, 2 crediti l'una)
- Heygen 2, account 2 (`mcp__Heygen_2__create_image`)
- ChatGPT, API OpenAI (`gpt-image-2.6-flare`): la chiave è un segreto di rete per `api.openai.com`, all'SDK si passa
  il segnaposto `proxy-injected`

**Clip animate**
- Higgsfield, connettore (`generate_video`)
- Higgsfield, API con Seedance 2.5 (`progetti/higgsfield-seedance/main.py`; serve la chiave `HF_KEY`)
- ElevenLabs, connettore (`creative_generate_video`)
- HeyGen, connettore dell'account 1 (`image_to_video`, happywan-prime): 40 crediti per una clip da 6 s, e il 10/12
  la coda ha tenuto le clip in attesa da 48 minuti a oltre due ore
- Heygen 2, account 2 (`mcp__Heygen_2__image_to_video`)

Nella domanda si dicono, quando si sanno, costo e tempi di ogni strada. Una generazione non riuscita non si rilancia da
sola: ci si ferma e si spiega.

## Preventivo sempre: almeno otto pacchetti su tutti i connettori

**È una delle domande di sempre**, insieme a voce, destinatari, account HeyGen e avatar, strumento per immagini e clip,
programmazione Robin. Regola completa: **`metodo/PREVENTIVO.md`**. In breve (Achille, 13/12/2026: «voglio sempre
preventivi, ma anche alternative di qualità», «almeno 8 preventivi con combinazioni e qualità diverse», «anche gli altri
connettori e strumenti, non solo Higgsfield»):

- **prima di ogni progetto**, e quando cambia dimensione, si leggono i saldi veri di tutti i portafogli (Higgsfield connettore e API, HeyGen 1 connettore e chiave API, Heygen 2,
  ElevenLabs);
- si presentano **almeno otto pacchetti** per lo stesso contenuto: Cinema, Cinema sulle copertine, Qualità piena,
  Equilibrio alto, Equilibrio, Mezze clip, Risparmio, Mezze clip risparmio, Solo immagini
  (`python3 progetti/strumenti/preventivo.py ... --matrice`);
- **ogni pacchetto su tutti i connettori e strumenti**: clip su Higgsfield, HeyGen 1, Heygen 2 ed ElevenLabs; immagini
  anche su ChatGPT; voce sulle tre strade eleven_v4; avatar su HeyGen 1 e Heygen 2;
- costi nella valuta di ogni piattaforma con la percentuale di saldo, misurati o stimati, in tabella pacchetti ×
  connettori, poi **una raccomandazione** motivata;
- **mai sotto la qualità 2**; ogni funzione nuova si quota **prima** di spendere; ogni spesa si registra con
  `preventivo.py registra` e a fine progetto si confronta il costo vero col preventivo.
- **al termine di ogni lavoro** si dice sempre quanto si è speso, connettore per connettore, e il saldo riletto di
  **ogni** connettore (Higgsfield connettore, Higgsfield API, HeyGen 1 connettore e chiave API, Heygen 2, ElevenLabs), anche di quelli non usati.
  Higgsfield API (Achille, 14/12): `python3 progetti/strumenti/hf_api_saldo.py` verifica la chiave; il saldo in dollari
  l'API non lo dà (nessun endpoint), si legge su console.higgsfield.ai e lo si dice.

Listino, qualità e regole di risparmio gratis: `metodo/RISPARMIO.md`.

## Voce: dal 13/12/2026 le strade sono tre

Achille (13/12): la voce si può fare anche con **Higgsfield**, oltre che con ElevenLabs diretto e HeyGen passante.
Sempre modello eleven_v4, sempre la domanda sullo strumento prima di cominciare.

| strada | come | voce di Achille | costo misurato |
|---|---|---|---|
| ElevenLabs diretto | `creative_generate_speech`, `eleven_v4` | `KerPEYZvLEWNATg4AARX` («Achille nuovo 1») | ~440 crediti ElevenLabs al minuto |
| HeyGen passante | `heygen_api.py voce` (chiave API, account 1) | `9b851842ce54449fb9ff501751ca0271` | ~3,6 crediti HeyGen al minuto |
| Higgsfield | `generate_audio`, model `elevenlabs_v4`, `dialogue` con `voice_type: element` | `5ea65dbf-4833-47b1-9236-5ab7eb70452c` («Achille-1», clonata il 13/12 dall'intervista StoryTime) | ~4,6 crediti Higgsfield al minuto |
| Higgsfield, narratore | come sopra | `fc6a1779-e2cb-4d6c-afe3-a68856a912be` («Luca», clone della voce Luca Ward di HeyGen, 13/12) | ~4,6 crediti Higgsfield al minuto |

I connettori HeyGen e Heygen 2 con `create_speech` usano HeyGen Voice (il TTS proprio di HeyGen): restano vietati.
Le sorgenti non si mescolano dentro la stessa serie o lo stesso corso. Higgsfield non dà i tempi delle parole: per
tagli e sottotitoli serve una trascrizione. Dettagli e prove: `metodo/RISPARMIO.md`.

## Gemini (API Google): dal 13/12/2026

Achille (13/12): Gemini si aggiunge tra le API. La chiave è un segreto di rete dell'ambiente «Aki 3» per
`generativelanguage.googleapis.com`: non si chiede, non si cerca nei file, la aggiunge il proxy.
- **Verificata il 13/12** sull'endpoint compatibile OpenAI (`/v1beta/openai/models`: risposta 200, 70 modelli).
- Il segreto è salvato con l'intestazione `Authorization` (Bearer), e l'endpoint nativo (`/v1beta/models/...`) risponde 401.
  Per usare i modelli d'immagine con l'API nativa l'intestazione va cambiata in `x-goog-api-key` nelle impostazioni
  dell'ambiente (Network secrets).
- **Immagini**: `gemini-3-pro-image` (Nano Banana Pro), `gemini-3.1-flash-image`, `gemini-3.1-flash-lite-image`,
  `gemini-2.5-flash-image`. Gemini entra nella domanda sullo strumento per le immagini, accanto alle altre cinque strade.
- **Clip**: con questa chiave non si vede nessun modello Veo; due richieste a `/v1beta/openai/videos` (con e senza immagine) rifiutate con 400 senza costi (13/12).
- Ci sono anche voci TTS Gemini (non si usano: la voce resta eleven_v4) e la musica Lyria 3.
- Costo: si quota prima della prima immagine; ogni spesa si registra con `preventivo.py registra gemini ...`.
- **Prova immagine del 13/12**: `/images/generations` non serve i modelli Gemini (404, solo `predict`); `/chat/completions`
  con `gemini-3-pro-image` genera l'immagine ma l'accesso compatibile non la restituisce («Unhandled generated data mime
  type: image/jpeg»), e l'immagine probabilmente si paga lo stesso (~0,13 $). **Finché il segreto ha l'intestazione
  `Authorization`, Gemini non serve né per immagini né per clip**: serve `x-goog-api-key` e l'API nativa.

## Clip: mai avanti e indietro

Dal 18 dicembre 2026 (Achille: «non mi piace il fatto che le clip vanno avanti e indietro, è fastidioso, non farlo mai
a meno che non sia un effetto utile»): **nel montaggio le clip non si mandano mai a ping-pong** (avanti e poi al
contrario, `reverse` + `concat`). Se la scena dura più della clip, la clip va solo in avanti (rallentata fino a 1,5×) e
poi resta sull'ultimo fotogramma con una spinta in avanti lentissima su tutta la scena (zoom 1,00 → 1,10), oppure si
passa a un'altra clip o immagine. Il contrario si usa solo quando è un effetto voluto e utile al racconto (un
riavvolgimento, un «torniamo indietro»), e lo si dice ad Achille. Esempio pronto: `prepara()` in
`progetti/pdro-report-aoup-17dic/monta.py`.

## Mai scrivere «immagini prodotte con l'IA» nei contenuti

Dal 25 dicembre 2026 (Achille: «Non scrivere più immagini prodotte con ai, mai più, per nessun contenuto»): **in nessun
contenuto** (testi dei post, commenti, descrizioni YouTube, messaggi WhatsApp, mail, volantini, guide, video) si scrive una
frase come «Immagini e voce realizzate con l'intelligenza artificiale». Vale per CISL e per le pagine d'autore, e supera
le vecchie note di regia che la chiedevano. Le etichette IA native delle piattaforme (opzioni di Robin) sono un'altra cosa:
si impostano nelle opzioni del post, mai nel testo. Prima di programmare: `grep -niE "intelligenza artificiale|con (l')?IA" POST.md`.

## Pagine d'autore di Achille: i canali fissi su Robin

Dal 27 dicembre 2026 (Achille: «aggiungi achillepagliaro ai canali fissi»): i post da autore vanno sempre su YouTube
«Achille Pagliaro» 18261, TikTok «Cartografi dell'Anima» 24681, Instagram «cartografidellanima» 18047 **e
«achillepagliaro» 32831** (collegato il 27/12), Facebook «Achille Pagliaro» 12322 e «La Rotta Giusta» 12323.
Su Instagram i due commenti vanno in uno solo, come sempre.
**La Parola Giusta su Instagram compare due volte** (20526 e 32830, stesso account «laparolagiustaofficial»): se ne usa
uno solo, il 20526, altrimenti il post esce doppio.

## Copia dei video nello smart storage: si chiede sempre in quale box

Dal 2 gennaio 2027 (Achille): **per ogni video che produciamo si chiede sempre in quale box dello smart storage mettere
una copia**. È una delle domande di sempre; se non ha risposto all'inizio, si chiede alla consegna del video finito.
- Si propongono le box: `box`, `box2`, `box3`, `boxautore`, `boxcisl`, oppure una nuova. Non si sceglie da soli, nemmeno
  se la volta prima ne ha indicata una. Le cartelle `agora-video`, `prova-agora` e `lavoro` non sono box.
- Lo storage si raggiunge con il connettore «Server Aruba», come utente `desktop`, in `/home/desktop/smart-storage/`.
- Le box sono gallerie con un indice: un file messo a mano nella cartella non si vede. Si carica dal programma della box, sul
  server e come utente `desktop`: `curl --unix-socket /run/archivio-box/<box>.sock -H "X-Box3: 1" -H "Content-Type: video/mp4"
  -T file.mp4 -X POST "http://localhost/api/carica?album=...&nome=..."` (provato il 2/1 su boxautore e boxcisl, poi si controlla
  con `/api/elenco`: stato «pronto»). Il server prende il video dall'URL che ha già su Robin. Il connettore scade a 60 secondi:
  i caricamenti si avviano in sottofondo e, se scade, si guarda l'elenco prima di ripetere. Il file resta in `originali/` con un
  nome in codice; il nome leggibile sta nell'indice. `box` e `box2` hanno un programma diverso, da verificare.
- Si copia il video finito, con un nome leggibile e la data. Mai sovrascrivere o cancellare file già presenti: prima si
  guarda se il nome esiste. Dopo la copia si confrontano dimensione e impronta con l'originale e si dice il percorso.
