# Vertenze AOUP — modulo Google, mail automatiche e passaggi da completare

Documento di passaggio, scritto il 14 dicembre 2026. Contiene tutto quello che
serve per finire il lavoro da un altro ambiente: cosa esiste già, cosa manca,
i passi in ordine e lo script completo.

## 1. A che punto siamo

| Cosa | Stato |
|---|---|
| Mail sulle vertenze aggiornata a dicembre | Bozza su SendFox, **non inviata** |
| Mail 1 «Adesione ricevuta: ti richiamiamo noi» | Attiva su SendFox |
| Mail 2 «Prenota il tuo appuntamento per la vertenza» | Attiva su SendFox |
| Modulo Google delle adesioni | **Da creare**: lo fa lo script al punto 4 |
| Link nuovi nei pulsanti della mail sulle vertenze | **Da fare** dopo il modulo (punto 6) |
| Dieci post e due video | Fatti; le voci dei video sono da rifare (punto 8) |

Test già inviati ad achille.pagliaro@cisl.it: mail 1, mail 2 e mail sulle
vertenze (quest'ultima ancora con i vecchi link Formly).

## 2. Come funziona il giro

1. La persona apre il modulo Google e sceglie una o più vertenze.
2. La risposta finisce in una riga del foglio Google.
3. Ogni 5 minuti lo script manda le righe nuove (con consenso privacy) alla
   lista SendFox «Adesioni» → parte la **mail 1**: «ti richiamiamo per un
   appuntamento».
4. Sul foglio, accanto a ogni riga, c'è la casella **«Invia link
   appuntamento»**. Quando la spunti, entro 5 minuti lo script mette quella
   persona nella lista «Invito appuntamento» → parte la **mail 2** con il
   pulsante TidyCal. Parte una volta sola per riga.

SendFox non spedisce all'istante: di solito entro 10–15 minuti.

## 3. Riferimenti SendFox

Account: CISL FP PADOVA ROVIGO, mittente achille.pagliaro@cisl.it.

| Oggetto | ID |
|---|---|
| Lista «Vertenze AOUP – Adesioni dal modulo Google» | 694035 |
| Lista «Vertenze AOUP – Invito a prenotare l'appuntamento (TidyCal)» | 694036 |
| Automazione «1. Conferma adesione (modulo Google)» | 126975 |
| Automazione «2. Invito a prenotare l'appuntamento (TidyCal)» | 126976 |
| Mail 1 (campagna dell'automazione 1) | 3169074 |
| Mail 2 (campagna dell'automazione 2) | 3169075 |
| Bozza «Vertenze AOUP – il punto di dicembre (BOZZA, da confermare)» | 3169008 |
| Lista destinataria della bozza: «CISL FP AOUP settembre 2026» | 679893 |

Link TidyCal usato nella mail 2 (senza la coda `?utm_source=…`):
`https://tidycal.com/aki1806/appuntamenti-cisl-1r6qvey`

Vecchi link Formly ancora presenti nella bozza 3169008, da sostituire:

| Vertenza | Link Formly attuale |
|---|---|
| Festivo infrasettimanale | `https://form.getformly.com/f/ug983Z` |
| Indennità durante le ferie | `https://form.getformly.com/f/9AYmxv` |
| Buoni pasto | `https://form.getformly.com/f/kkwFYZ` |

Il link del festivo compare anche sull'immagine di testata e su quella dei
3.000 euro: va sostituito anche lì.

## 4. Creare il modulo (da fare una volta)

1. Su sendfox.com → **Settings → API** crea un *Personal Access Token* e copialo.
2. Vai su **script.google.com → Nuovo progetto**. Cancella tutto e incolla lo
   script del punto 9.
3. **Ingranaggio (Impostazioni progetto) → Proprietà dello script** → aggiungi
   una proprietà di nome `SENDFOX_TOKEN` con il token come valore.
4. Torna nell'editor, scegli la funzione **`installa`** → **Esegui** → accetta
   le autorizzazioni di Google.
5. Nel registro in basso compaiono il link del modulo e quello del foglio.

Lo script crea:
- il modulo «Vertenze CISL FP – Aderisci»;
- il foglio «Vertenze AOUP – Adesioni dal modulo», con la scheda delle
  risposte e la scheda **«Link per la mail»**;
- il controllo automatico ogni 5 minuti (funzione `controlla`).

Campi del modulo: Nome, Cognome, Email, Cellulare, Reparto / Unità operativa,
«A quali vertenze vuoi aderire?» (scelta multipla: Festivo infrasettimanale,
Indennità di turno durante le ferie, Buoni pasto), note facoltative, Consenso
privacy. Il testo del consenso è una formula generica: va fatto verificare.

Lo script non è stato provato su Google: è stata controllata solo la sintassi.

## 5. Prova

1. Compila il modulo con una tua email.
2. Entro 5 minuti nella riga del foglio compare «Inviato …» nella colonna
   «Stato adesione (SendFox)» e accanto la casella «Invia link appuntamento».
3. Entro 10–15 minuti arriva la mail 1 (guardare anche Promozioni e Spam).
4. Spunta la casella: entro 5 minuti compare «Inviato …» nella colonna «Stato
   appuntamento (SendFox)», poi arriva la mail 2.

Se qualcosa non va:
- **«Errore 401»** nella colonna di stato: il token non è letto. Controlla che
  la proprietà si chiami esattamente `SENDFOX_TOKEN`.
- **Nessuna riga lavorata, nessun errore**: manca l'attivatore (icona sveglia
  in Apps Script). Esegui a mano `controlla`, oppure crea un attivatore a tempo
  ogni 5 minuti su `controlla`.
- **«Il modulo esiste già»** rieseguendo `installa`: è una protezione. Per
  rifarlo da zero cancella le proprietà `ID_FOGLIO` e `ID_MODULO`.

## 6. Sostituire i link nella mail sulle vertenze

Dopo il punto 4, nel foglio, scheda **«Link per la mail»**, ci sono tre link
che aprono il modulo con la vertenza giusta già spuntata.

Nella bozza SendFox 3169008 vanno sostituiti così:

| Link Formly | Diventa il link della riga |
|---|---|
| `https://form.getformly.com/f/ug983Z` (4 volte) | Festivo infrasettimanale |
| `https://form.getformly.com/f/9AYmxv` (2 volte) | Indennità di turno durante le ferie |
| `https://form.getformly.com/f/kkwFYZ` (2 volte) | Buoni pasto |

L'HTML della bozza è anche nel repository, in
`email/vertenze-2026-12/mail.html` (lì le immagini hanno il segnaposto `IMG/`,
che nella bozza è
`https://cdn.jsdelivr.net/gh/aki1806-droid/Prove@8fb83a82e70f2e93001397b607d9de8f8225b460/email/vertenze-2026-12/`).

I link dei moduli Google contengono `&`: nell'HTML vanno scritti `&amp;`.

Fatta la sostituzione, mandare un nuovo test ad achille.pagliaro@cisl.it e
provare i tre pulsanti. Vanno aggiornati anche i tre link in
`email/vertenze-2026-12/post/testi-dei-post.md`.

## 7. Invio della mail sulle vertenze

La bozza non è programmata. Si invia solo dopo l'approvazione di Achille e
dopo aver sostituito i link. Oggetto: «Vertenze: una vinta, due in corsa. E
tu?». Sui buoni pasto dice «sentenza rinviata», senza nuova data.

## 8. Video: voci da rifare

I due video in `email/vertenze-2026-12/video/` hanno la voce fatta con Seed
Audio 1.0 di Higgsfield. Regola decisa da Achille il 14 dicembre 2026 e
scritta in `CLAUDE.md`: **sempre `eleven_v4`, mai più Seed Audio**, e avvisare
se esce un modello più avanzato.

Su Higgsfield il motore ElevenLabs (`text2speech_v2`, variante `elevenlabs`)
accetta le voci clonate «Achille-1» e «Luca» ma non permette di scegliere né
di verificare la versione. In sospeso la scelta di Achille fra:

- ElevenLabs diretto (`eleven_v4` certo; la voce di Luca è da verificare);
- HeyGen come passante (`eleven_v4` certo; la voce di Luca è da verificare);
- Higgsfield variante ElevenLabs (entrambe le voci, versione ignota).

Per rimontare: `email/vertenze-2026-12/src/build-video.js` (istruzioni in
testa al file). Le dodici battute sono nei sorgenti di
`email/vertenze-2026-12/src/video.html`; l'ordine è sei per video.

## 9. Lo script completo

File nel repository: `email/vertenze-2026-12/modulo/modulo-vertenze.gs`
(ramo `ccr-bd5cbfaf-eza1av`).

```javascript
/**
 * VERTENZE AOUP — MODULO GOOGLE → SENDFOX
 *
 * Cosa fa:
 *  1. installa()  — da eseguire UNA volta. Crea il modulo Google, il foglio delle
 *     risposte, i tre link con la vertenza già spuntata e il controllo automatico.
 *  2. controlla() — gira da solo ogni 5 minuti:
 *     - ogni nuova adesione (con consenso privacy) entra nella lista SendFox
 *       «Adesioni» → parte la mail «Adesione ricevuta: ti richiamiamo noi»;
 *     - ogni riga in cui spunti la casella «Invia link appuntamento» entra nella
 *       lista «Invito appuntamento» → parte la mail con il link TidyCal.
 *
 * Prima di eseguire: Impostazioni progetto (ingranaggio) → Proprietà dello script
 * → aggiungi SENDFOX_TOKEN con il Personal Access Token di SendFox.
 */

const LISTA_ADESIONI = 694035;      // SendFox: «Vertenze AOUP – Adesioni dal modulo Google»
const LISTA_APPUNTAMENTO = 694036;  // SendFox: «Vertenze AOUP – Invito a prenotare l'appuntamento (TidyCal)»

const TITOLO_MODULO = 'Vertenze CISL FP – Aderisci';
const NOME_FOGLIO = 'Vertenze AOUP – Adesioni dal modulo';

const VERTENZE = [
  'Festivo infrasettimanale',
  'Indennità di turno durante le ferie',
  'Buoni pasto'
];

const COL_FLAG = 'Invia link appuntamento';
const COL_STATO_1 = 'Stato adesione (SendFox)';
const COL_STATO_2 = 'Stato appuntamento (SendFox)';

const CHIAVI = {
  nome: ['nome'],
  cognome: ['cognome'],
  email: ['email', 'e-mail', 'mail'],
  consenso: ['privacy', 'consenso']
};
const CONSENSO_NEGATIVO = ['', 'false', 'no', '0', 'non accetto'];

/** Da eseguire UNA volta. */
function installa() {
  const props = PropertiesService.getScriptProperties();
  if (props.getProperty('ID_FOGLIO')) {
    throw new Error('Il modulo esiste già. Per rifarlo da zero cancella le proprietà ID_FOGLIO e ID_MODULO.');
  }

  const form = FormApp.create(TITOLO_MODULO);
  form.setDescription(
    'Compila il modulo per aderire alle vertenze collettive della CISL FP Padova Rovigo ' +
    'all\'Azienda Ospedale-Università di Padova. Bastano due minuti: poi ti richiamiamo noi ' +
    'per fissare un appuntamento e verificare la tua posizione.');
  form.setCollectEmail(false);
  form.setProgressBar(false);
  form.setShowLinkToRespondAgain(false);
  form.setConfirmationMessage(
    'Adesione ricevuta. Tra pochi minuti ti arriva una mail di conferma: ' +
    'un delegato ti richiamerà per fissare un appuntamento.');
  try { form.setRequireLogin(false); } catch (e) { /* solo account Workspace */ }

  form.addTextItem().setTitle('Nome').setRequired(true);
  form.addTextItem().setTitle('Cognome').setRequired(true);
  form.addTextItem().setTitle('Email')
    .setHelpText('Qui ti mandiamo la conferma.')
    .setValidation(FormApp.createTextValidation().requireTextIsEmail()
      .setHelpText('Scrivi un indirizzo email valido.').build())
    .setRequired(true);
  form.addTextItem().setTitle('Cellulare')
    .setHelpText('Ti richiamiamo a questo numero.')
    .setRequired(true);
  form.addTextItem().setTitle('Reparto / Unità operativa').setRequired(true);

  const vertenze = form.addCheckboxItem()
    .setTitle('A quali vertenze vuoi aderire?')
    .setHelpText('Puoi sceglierne una o più.')
    .setChoiceValues(VERTENZE)
    .setRequired(true);

  form.addParagraphTextItem().setTitle('Vuoi dirci altro? (facoltativo)');

  form.addCheckboxItem()
    .setTitle('Consenso privacy')
    .setHelpText(
      'Acconsento al trattamento dei miei dati personali da parte di CISL FP Padova Rovigo ' +
      'per essere ricontattato sulle vertenze e ricevere comunicazioni via email.')
    .setChoiceValues(['Acconsento'])
    .setRequired(true);

  const ss = SpreadsheetApp.create(NOME_FOGLIO);
  form.setDestination(FormApp.DestinationType.SPREADSHEET, ss.getId());
  props.setProperty('ID_FOGLIO', ss.getId());
  props.setProperty('ID_MODULO', form.getId());

  // I link per la mail: il modulo si apre con la vertenza già spuntata.
  const link = ss.insertSheet('Link per la mail');
  link.appendRow(['Cosa', 'Link']);
  link.appendRow(['Modulo (nessuna vertenza spuntata)', form.getPublishedUrl()]);
  VERTENZE.forEach(v => {
    const url = form.createResponse()
      .withItemResponse(vertenze.createResponse([v]))
      .toPrefilledUrl();
    link.appendRow([v, url]);
  });
  link.appendRow(['Per modificare il modulo', form.getEditUrl()]);
  link.setColumnWidth(1, 280).setColumnWidth(2, 700);

  ScriptApp.getProjectTriggers()
    .filter(t => t.getHandlerFunction() === 'controlla')
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('controlla').timeBased().everyMinutes(5).create();

  Logger.log('MODULO:  ' + form.getPublishedUrl());
  Logger.log('FOGLIO:  ' + ss.getUrl());
  Logger.log('Fatto. I link per la mail sono nel foglio, scheda «Link per la mail».');
}

function trovaColonna(intestazioni, parole, escludi) {
  for (const parola of parole) {
    const i = intestazioni.findIndex((h, idx) =>
      escludi.indexOf(idx) === -1 && h.indexOf(parola) > -1);
    if (i > -1) return i;
  }
  return -1;
}

function colonnaOCrea(sheet, intestazioni, titolo) {
  let c = intestazioni.indexOf(titolo.toLowerCase());
  if (c === -1) {
    c = intestazioni.length;
    sheet.getRange(1, c + 1).setValue(titolo).setFontWeight('bold');
    intestazioni.push(titolo.toLowerCase());
  }
  return c;
}

function aggiungiASendFox(token, lista, email, nome, cognome) {
  const risposta = UrlFetchApp.fetch('https://api.sendfox.com/contacts', {
    method: 'post',
    contentType: 'application/json',
    headers: { Authorization: 'Bearer ' + token },
    payload: JSON.stringify({ email: email, first_name: nome, last_name: cognome, lists: [lista] }),
    muteHttpExceptions: true
  });
  const codice = risposta.getResponseCode();
  return (codice >= 200 && codice < 300)
    ? 'Inviato ' + Utilities.formatDate(new Date(), 'Europe/Rome', 'dd/MM/yyyy HH:mm')
    : 'Errore ' + codice + ': ' + risposta.getContentText().slice(0, 150);
}

/** Gira da solo ogni 5 minuti. Si può anche eseguire a mano. */
function controlla() {
  const props = PropertiesService.getScriptProperties();
  const token = props.getProperty('SENDFOX_TOKEN');
  if (!token) throw new Error('Manca SENDFOX_TOKEN nelle proprietà dello script');
  const idFoglio = props.getProperty('ID_FOGLIO');
  if (!idFoglio) throw new Error('Esegui prima installa()');

  const blocco = LockService.getScriptLock();
  if (!blocco.tryLock(1000)) return; // un altro controllo è in corso
  try {
    const sheet = SpreadsheetApp.openById(idFoglio).getSheets().find(s => s.getFormUrl());
    if (!sheet) throw new Error('Foglio delle risposte non trovato');
    const lastRow = sheet.getLastRow();
    if (lastRow < 2) return;

    const intestazioni = sheet.getRange(1, 1, 1, sheet.getLastColumn()).getValues()[0]
      .map(h => String(h).trim().toLowerCase());
    const cFlag = colonnaOCrea(sheet, intestazioni, COL_FLAG);
    const cStato1 = colonnaOCrea(sheet, intestazioni, COL_STATO_1);
    const cStato2 = colonnaOCrea(sheet, intestazioni, COL_STATO_2);
    const nostre = [cFlag, cStato1, cStato2];

    const cCognome = trovaColonna(intestazioni, CHIAVI.cognome, nostre);
    const cNome = trovaColonna(intestazioni, CHIAVI.nome, nostre.concat([cCognome]));
    const cEmail = trovaColonna(intestazioni, CHIAVI.email, nostre);
    const cConsenso = trovaColonna(intestazioni, CHIAVI.consenso, nostre);
    if (cEmail === -1) throw new Error('Colonna email non trovata');

    const dati = sheet.getRange(2, 1, lastRow - 1, intestazioni.length).getValues();

    dati.forEach((riga, i) => {
      const r = i + 2;
      const email = String(riga[cEmail]).trim().toLowerCase();
      const nome = cNome > -1 ? String(riga[cNome]).trim() : '';
      const cognome = cCognome > -1 ? String(riga[cCognome]).trim() : '';

      // 1 · Nuova adesione → mail «ti richiamiamo noi»
      if (!riga[cStato1]) {
        const cella = sheet.getRange(r, cStato1 + 1);
        sheet.getRange(r, cFlag + 1).insertCheckboxes();
        if (!email || email.indexOf('@') < 1) {
          cella.setValue('Saltato: email non valida');
        } else if (cConsenso > -1 &&
            CONSENSO_NEGATIVO.indexOf(String(riga[cConsenso]).trim().toLowerCase()) > -1) {
          cella.setValue('Saltato: niente consenso privacy');
        } else {
          try { cella.setValue(aggiungiASendFox(token, LISTA_ADESIONI, email, nome, cognome)); }
          catch (e) { cella.setValue('Errore: ' + String(e).slice(0, 150)); }
        }
        SpreadsheetApp.flush();
        return;
      }

      // 2 · Casella spuntata → mail con il link TidyCal (una volta sola)
      if (riga[cFlag] === true && !riga[cStato2] &&
          String(riga[cStato1]).indexOf('Inviato') === 0) {
        const cella = sheet.getRange(r, cStato2 + 1);
        try { cella.setValue(aggiungiASendFox(token, LISTA_APPUNTAMENTO, email, nome, cognome)); }
        catch (e) { cella.setValue('Errore: ' + String(e).slice(0, 150)); }
        SpreadsheetApp.flush();
      }
    });
  } finally {
    blocco.releaseLock();
  }
}
```
