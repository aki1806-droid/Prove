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
