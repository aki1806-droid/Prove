# Prompt: video promozionale del calcolatore arretrati

Copia tutto quello che sta sotto la linea in una nuova sessione.

---

Realizza un video promozionale verticale per il calcolatore degli arretrati di CISL FP Padova Rovigo.

## Prima di generare
Leggi `REGOLE-SEMPRE.md`, `PREVENTIVO.md` e `HEYGEN-2.md`. Poi, in un solo messaggio, leggi i saldi veri, presentami almeno otto preventivi su tutti i connettori e chiedimi: strada per la voce, account HeyGen e avatar (se serve), strumento per immagini e clip, quando programmare su Robin. Non generare nulla che costi crediti prima della mia scelta. Se una generazione fallisce, fermati e spiegami.

## Obiettivo
Chi guarda deve compilare il modulo per ricevere il calcolatore: https://forms.gle/UAkqUVka3AJycbVB8

- **Pubblico:** personale del comparto della sanità pubblica di Padova e Rovigo (AOUP, ULSS 6, ULSS 5, IOV).
- **Formato:** 9:16, 1080×1920, 30 fps, circa 45 secondi. Deve capirsi anche senza audio.
- **Tono:** un collega preparato che parla chiaro. Niente enfasi da pubblicità, niente promesse.

## Stile
- Colori CISL FP: verde `#00633A`, verde medio `#0E8150`, rosso `#D80027`, bianco. Niente giallo, niente blu.
- Titoli grandi, bianchi su verde. Font: `arretrati/src/font/next.woff2`. Logo: `arretrati/src/logo.webp`.
- Elementi ricorrenti: il cerchio verde dietro le persone, l'arco bianco e rosso, le onde verde, rossa e bianca.
- Riferimenti visivi: `arretrati/promo/post-1-lancio.png` e `arretrati/promo/1-locandina-A4.pdf`.
- Persone: riusa quelle già create in `arretrati/src/foto/` (inf, oss, tsrm, amm, man, dubbio, cinque, corridoio, cedolino, delegata), così il video somiglia all'app e si spende meno.
- L'app si mostra con **registrazioni vere** dello schermo da https://aki1806-droid.github.io/calendario-cisl/arretrati/ a 390 px di larghezza. Mai un'interfaccia inventata dall'IA.

## Voce
Sempre `eleven_v4`, una sola sorgente per tutto il video. Ritmo tranquillo, una pausa breve dopo la domanda iniziale.

> Quanti arretrati ti spettano, con il nuovo contratto della sanità?
>
> Un infermiere a tempo pieno da gennaio duemilaventicinque può arrivare a circa duemilaottocento euro lordi. Gli operatori socio sanitari, a quasi duemiladuecento.
>
> E tu?
>
> Abbiamo preparato un calcolatore gratuito. Scegli area e profilo. Segni i mesi in cui hai lavorato. E leggi il lordo, il netto indicativo e lo stipendio dal duemilaventisette.
>
> Tocchi un mese, e vedi da dove viene ogni euro.
>
> È una stima, non un cedolino. Ma quando il cedolino arriva, sai cosa controllare.
>
> Compila il modulo: il calcolatore ti arriva via mail.
>
> CISL FP Padova Rovigo.

## Scene
I tempi sono indicativi: comanda la voce.

| # | tempo | immagine | testo a schermo |
|---|---|---|---|
| 1 | 0–4 s | `dubbio` davanti al cerchio verde, allarga le braccia | Quanti arretrati ti spettano? |
| 2 | 4–13 s | `inf`, poi `oss`: le cifre salgono accanto a loro | Infermiere 2.841 € lordi / Operatore socio-sanitario 2.168 € lordi. Sotto, piccolo: «Stima a tempo pieno da gennaio 2025, pagamento a febbraio 2027» |
| 3 | 13–15 s | taglio netto su verde pieno | E tu? |
| 4 | 15–26 s | app vera: scelta di area e profilo, dito sui mesi, totale che cresce | 1. Area e profilo / 2. I tuoi mesi / 3. La tua cifra |
| 5 | 26–30 s | app vera: tocco su un mese, si aprono i pezzi del conto | Da dove viene ogni euro |
| 6 | 30–36 s | `cedolino`: mani che confrontano il foglio con la penna rossa | È una stima, non un cedolino |
| 7 | 36–42 s | `corridoio`: i colleghi camminano verso di noi | Compila il modulo, ti arriva via mail |
| 8 | 42–45 s | chiusura verde con logo e onde | Link nel post. CISL FP Padova Rovigo |

## Prompt per le clip (da immagine a video)
Servono solo per le scene 1, 6 e 7. Le altre si animano al montaggio, gratis. Una clip da 5 secondi per scena, senza audio.

**Scena 1**, dall'immagine `dubbio` su fondo verde pieno:
> Medium shot, locked camera. The young healthcare worker looks at the camera, raises his eyebrows, slowly opens both hands in a friendly "who knows?" gesture, then gives a small smile. Natural, subtle movement. Plain solid dark green background stays unchanged. Same face, same white uniform, same stethoscope. No text, no logos.

**Scena 6**, dall'immagine `cedolino`:
> Over-the-shoulder close shot, very slow push-in. A nurse in a white uniform moves a red pen down a printed sheet, stops at one line and underlines it. Soft window light, shallow depth of field. The printed text stays blurred and unreadable. Realistic hands, calm pace. No added text, no logos.

**Scena 7**, dall'immagine `corridoio`:
> Wide shot, slow backward tracking. A group of hospital workers in green and white uniforms walks toward the camera along a bright corridor at sunrise, talking and smiling. Natural walking pace, consistent faces and uniforms, warm light from the windows on the left. No patients, no text, no logos.

Da evitare in tutte: mani deformate, volti che cambiano, scritte inventate, loghi di altri enti, movimenti bruschi.

## Montaggio
- Le clip vanno solo in avanti, mai avanti e indietro. Se la scena dura di più: rallentare fino a 1,5 volte, poi fermo sull'ultimo fotogramma con zoom lentissimo.
- Sottotitoli in italiano per tutto il parlato, bianchi con fondo verde scuro, lontani dai bordi coperti dai pulsanti dei social (circa 250 px in alto e 400 px in basso).
- Le cifre salgono una volta sola e poi restano ferme almeno 2 secondi.
- Musica leggera e discreta, sotto la voce di almeno 18 dB. Nessun effetto sonoro sui numeri.

## Controlli prima di consegnare
- [ ] Le cifre coincidono con l'app: infermiere 2.841 €, operatore socio-sanitario 2.168 €.
- [ ] Nel parlato si sente «operatori socio sanitari», mai la sigla.
- [ ] Si legge «lordi» accanto a ogni cifra e si dice che è una stima.
- [ ] Mai «hai diritto a» o «riceverai»: il contratto diventa definitivo solo con la firma, prevista per il 4 gennaio 2027.
- [ ] Persone uguali dall'inizio alla fine, nessuna scritta inventata.
- [ ] Guardato una volta senza audio: si capisce cosa fare.
- [ ] Etichetta IA attiva su ogni canale.

## Testi per pubblicarlo
**Titolo YouTube:** Arretrati sanità pubblica: calcola quanto ti spetta

**Descrizione (tutti i canali):**
Quanti arretrati ti spettano con il contratto della sanità pubblica 2025–2027? Lascia nome e mail e ti mandiamo il calcolatore gratuito: https://forms.gle/UAkqUVka3AJycbVB8
È una stima, non un cedolino. Video con immagini create con l'intelligenza artificiale.
CISL FP Padova Rovigo
#arretrati #sanitàpubblica #CCNLsanità #infermieri #OSS #CISLFP

**Commenti:** quelli del post 1 in `POST.md`. Su TikTok nessun commento.

Alla fine dimmi quanto hai speso per ogni connettore e il saldo riletto di tutti.
