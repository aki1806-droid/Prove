/**
 * GUIDA BUONI WELFARE 2026 → SENDFOX
 * File da AGGIUNGERE (non sostituire) nel progetto Apps Script del
 * «Generatore moduli CISL FP»: in Apps Script, «+» accanto a File → Script,
 * nome «GuidaWelfareSendFox», incolla tutto questo testo.
 * Tutti i nomi finiscono con _GW per non toccare il generatore né gli altri script.
 *
 * Ogni 5 minuti legge le risposte nuove del modulo «Buoni welfare 2026: ricevi
 * la guida gratuita» e aggiunge il contatto alla lista SendFox 694304.
 * L'automazione SendFox 127060 manda subito la mail con guida e video.
 *
 * Serve la proprietà dello script SENDFOX_TOKEN (la stessa delle altre automazioni).
 */

const SENDFOX_LIST_ID_GW = 694304;
// Il foglio delle risposte si riconosce da questa domanda, ovunque sia
const IMPRONTA_GW = 'qualcosa che non ti è chiaro sui buoni';
const STATO_GW = 'Stato SendFox';
const NO_CONSENSO_GW = ['', 'false', 'no', '0', 'non accetto'];

function trovaFoglio_GW() {
  return SpreadsheetApp.getActive().getSheets().find(function (s) {
    if (s.getLastRow() < 1 || s.getLastColumn() < 1) return false;
    const h = s.getRange(1, 1, 1, s.getLastColumn()).getValues()[0].join(' | ').toLowerCase();
    return h.indexOf(IMPRONTA_GW) > -1 && h.indexOf('informazioni cronologiche') > -1;
  });
}

function colonna_GW(h, parole, escludi) {
  for (const p of parole) {
    const i = h.findIndex(function (x, idx) { return idx !== escludi && x.indexOf(p) > -1; });
    if (i > -1) return i;
  }
  return -1;
}

function processaGuidaWelfare_GW() {
  const token = PropertiesService.getScriptProperties().getProperty('SENDFOX_TOKEN');
  if (!token) throw new Error('Manca SENDFOX_TOKEN nelle proprietà dello script');
  const sheet = trovaFoglio_GW();
  if (!sheet) return; // il modulo non ha ancora un foglio risposte
  const lastRow = sheet.getLastRow();
  if (lastRow < 2) return;

  let lastCol = sheet.getLastColumn();
  const h = sheet.getRange(1, 1, 1, lastCol).getValues()[0].map(function (x) { return String(x).trim().toLowerCase(); });
  let cStato = h.indexOf(STATO_GW.toLowerCase());
  if (cStato === -1) {
    cStato = lastCol;
    sheet.getRange(1, cStato + 1).setValue(STATO_GW);
    lastCol += 1;
    h.push(STATO_GW.toLowerCase());
  }
  const cCognome = colonna_GW(h, ['cognome'], -1);
  const cNome = colonna_GW(h, ['nome'], cCognome);
  const cEmail = colonna_GW(h, ['indirizzo e-mail', 'e-mail', 'email'], -1);
  const cPrivacy = h.indexOf('privacy');
  if (cEmail === -1) throw new Error('Colonna email non trovata');

  const dati = sheet.getRange(2, 1, lastRow - 1, lastCol).getValues();
  dati.forEach(function (riga, i) {
    if (riga[cStato]) return; // già lavorata
    const cella = sheet.getRange(i + 2, cStato + 1);
    const email = String(riga[cEmail]).trim().toLowerCase();
    if (!email || email.indexOf('@') < 1) { cella.setValue('Saltato: email non valida'); return; }
    if (cPrivacy > -1 && NO_CONSENSO_GW.indexOf(String(riga[cPrivacy]).trim().toLowerCase()) > -1) {
      cella.setValue('Saltato: niente consenso privacy'); return;
    }
    try {
      const r = UrlFetchApp.fetch('https://api.sendfox.com/contacts', {
        method: 'post',
        contentType: 'application/json',
        headers: { Authorization: 'Bearer ' + token },
        payload: JSON.stringify({
          email: email,
          first_name: cNome > -1 ? String(riga[cNome]).trim() : '',
          last_name: cCognome > -1 ? String(riga[cCognome]).trim() : '',
          lists: [SENDFOX_LIST_ID_GW]
        }),
        muteHttpExceptions: true
      });
      const c = r.getResponseCode();
      cella.setValue(c >= 200 && c < 300
        ? 'Inviato ' + Utilities.formatDate(new Date(), 'Europe/Rome', 'dd/MM/yyyy HH:mm')
        : 'Errore ' + c + ': ' + r.getContentText().slice(0, 150));
    } catch (e) {
      cella.setValue('Errore: ' + String(e).slice(0, 150));
    }
    SpreadsheetApp.flush();
  });
}

/** Da eseguire UNA volta: controllo automatico ogni 5 minuti. */
function attivaGuidaWelfare_GW() {
  ScriptApp.getProjectTriggers()
    .filter(function (t) { return t.getHandlerFunction() === 'processaGuidaWelfare_GW'; })
    .forEach(function (t) { ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('processaGuidaWelfare_GW').timeBased().everyMinutes(5).create();
}
