# Smistamento Calendari

Web app per smistare i calendari agli iscritti a partire dal PDF mensile delle deleghe
(«DELEGHE <MESE> <ANNO>», Azienda Ospedale Università Padova).

- **Filtri** per reparto (sede), qualifica, stato di consegna, iniziale del cognome, ricerca libera.
- **PDF** dell'elenco filtrato, raggruppato per reparto (anche una pagina per reparto), con colonne
  «Consegnato» e «Firma / note».
- **Flag di consegna** riga per riga o in blocco; il registro tiene chi e quando.
- **Due livelli di accesso**:
  - *Amministratori*: vedono tutto, importano il PDF mensile, approvano i delegati e assegnano i reparti.
  - *Delegati*: si iscrivono scegliendo il reparto; dopo l'approvazione vedono e segnano solo i
    reparti assegnati.
- Importazione mensile: gli iscritti si riconoscono per matricola, le consegne già segnate restano.

## Dati personali
Il repo è pubblico: **nessun dato degli iscritti va committato** (`.gitignore` esclude PDF e database).
I dati vivono solo nel database sul server (`/var/lib/smistamento-calendari`), con backup giornaliero
in `/var/backups/smistamento-calendari`.

## Installazione su VPS (Ubuntu)
```bash
DOMINIO=calendari.esempio.it ADMIN_EMAIL=... ADMIN_PASSWORD=... bash deploy/install.sh
```
Per aggiornare il codice basta rilanciare lo script (con il solo `DOMINIO`).

## Sviluppo locale
```bash
cd app && pip install -r requirements.txt
ADMIN_EMAIL=a@b.it ADMIN_PASSWORD=provaprova COOKIE_SECURE=0 flask --app app run
```
