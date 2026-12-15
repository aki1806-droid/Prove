# Guida buoni welfare: cosa resta da fare su Chrome

Da incollare in una sessione di Claude con l'estensione Claude in Chrome collegata
(o da seguire a mano). Tutto il resto è già pronto (15/12/2026).

## Cosa c'è già
- **Guida PDF su Drive**, aperta a chi ha il link:
  https://drive.google.com/file/d/1kdu9fGFZ85pGv2Uv01W6uD3OCqaeXwlK/view
- **SendFox**: lista «Guida buoni welfare 2026 – Richieste dal modulo Google» (ID **694304**),
  automazione **127060** «Guida buoni welfare 2026 – Invio guida (modulo Google)», **attiva**,
  una mail subito (campagna 3170968). HTML: `mail-guida.html`.
- **Foglio Google** «Generatore moduli CISL FP»
  (https://docs.google.com/spreadsheets/d/1nIyVLkjBFL8ZjRwWyKZfaz3ymkp9Sx222KDE0S5q2mw/edit),
  scheda **«Guida buoni welfare 2026»** con titolo, descrizione, messaggio finale e domande già scritte.
- **Script** `guida-sendfox.gs` (in questa cartella) e **post** `POST.md`.

## Passi

1. **Crea il modulo.** Nel foglio, scheda «Guida buoni welfare 2026» → menu **«Moduli CISL FP» → «Crea il modulo
   da questa scheda»**. Il generatore scrive i link nelle righe 12–15 (Link per compilare, Link breve…) e crea una
   scheda «Risposte del modulo N».
2. **Aggiungi lo script (senza cancellare niente).** Estensioni → Apps Script. Nel pannello File premi **«+» → Script**,
   nome `GuidaWelfareSendFox`, incolla tutto il contenuto di `guida-sendfox.gs`, salva.
   ATTENZIONE: il codice già presente è il generatore di moduli: non va toccato.
3. **Token.** Impostazioni progetto (ingranaggio) → Proprietà dello script: deve esserci `SENDFOX_TOKEN`.
   Se manca, lo crea e lo incolla **Achille** (sendfox.com → Settings → API → Personal Access Token).
   Il token non va mai scritto in chat né in un file.
4. **Attiva.** Nell'editor scegli la funzione `attivaGuidaWelfare_GW` → Esegui → accetta le autorizzazioni.
   Deve comparire un attivatore (icona sveglia) per `processaGuidaWelfare_GW` ogni 5 minuti.
5. **Prova.** Compila il modulo con una mail di Achille, consenso privacy sì. Entro 5 minuti nella scheda delle
   risposte compare la colonna «Stato SendFox» con «Inviato gg/mm/aaaa hh:mm». La mail arriva in 10–15 minuti
   (guardare anche Promozioni e Spam).
   Verifiche: SendFox `list-lists` (lista 694304, 1 contatto) e `get-automation 127060` (scheduled/sent saliti).
   Errori: «Errore 401» = token sbagliato o nome proprietà diverso; nessuna riga lavorata = manca l'attivatore,
   rieseguire `attivaGuidaWelfare_GW` o lanciare a mano `processaGuidaWelfare_GW`.
6. **Post.** Sostituire `[LINK MODULO]` in `POST.md` con il link breve del modulo, committare, mostrare il post ad
   Achille. Solo dopo il suo via: Robin, canali provinciali/AOUP (YouTube 18260 solo se c'è un video, TikTok 18053,
   Instagram 18045, Facebook 29022 e 18051, Telegram 30477), con i due commenti (Facebook due voci in `comments`,
   Instagram un commento con i due testi, TikTok niente).
