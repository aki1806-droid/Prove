# Guida domanda concorso 792: cosa resta da fare (Achille, 3 minuti)

Tutto il resto è pronto dal 17/12/2026. Stesso schema della guida welfare.

## Cosa c'è già
- **Guida PDF su Drive**, aperta a chi ha il link (la versione aggiornata, 26 schede):
  https://drive.google.com/file/d/1mG1dhM_r_oDEnBdhcEciqpu4jagPa0LQ/view
- **SendFox**: lista «Guida domanda concorso 792 – Richieste dal modulo Google» (ID **694714**), automazione
  **127191** «Guida domanda concorso 792 – Invio guida (modulo Google)», **attiva**, una mail subito (campagna
  3174855). HTML: `mail-guida.html` (generato da `mail.py`). Test inviato il 17/12 ad achille.pagliaro@cisl.it.
- **Foglio Google** «Generatore moduli CISL FP», scheda **«Guida domanda concorso 792»** con titolo, descrizione,
  messaggio finale e domande già scritte.
- **Script** `guida792-sendfox.gs` (in questa cartella), **post** `POST.md` con immagine `post-guida.jpg`.

## Passi
1. **Crea il modulo.** Nel foglio, scheda «Guida domanda concorso 792» → menu **«Moduli CISL FP» → «Crea il modulo
   da questa scheda»**. I link compaiono nelle righe 12–15 e nasce una scheda «Risposte del modulo N».
2. **Aggiungi lo script, senza cancellare niente.** Estensioni → Apps Script → nel pannello File **«+» → Script**,
   nome `Guida792SendFox`, incolla tutto `guida792-sendfox.gs`, salva. Il codice già presente (generatore e
   guida welfare) non va toccato.
3. **Token.** Impostazioni progetto → Proprietà dello script: `SENDFOX_TOKEN` c'è già (lo usa la guida welfare).
4. **Attiva.** Scegli la funzione `attivaGuida792_G792` → Esegui → accetta le autorizzazioni. Compare un attivatore
   (icona sveglia) per `processaGuida792_G792` ogni 5 minuti.
5. **Prova.** Compila il modulo con una tua mail, privacy sì. Entro 5 minuti, nella scheda delle risposte, la colonna
   «Stato SendFox» dice «Inviato gg/mm/aaaa hh:mm». La mail arriva in 10–15 minuti (guarda anche Promozioni e Spam).
6. Scrivi «fatto» a Claude: verifica lui lista e automazione, mette il link breve nel post e te lo fa vedere prima
   di programmarlo su Robin.

Errori: «Errore 401» = token non letto; nessuna riga lavorata = manca l'attivatore (rieseguire
`attivaGuida792_G792` o lanciare a mano `processaGuida792_G792`).
