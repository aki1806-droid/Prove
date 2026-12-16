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

## Installazione con Docker
```bash
cp .env.esempio .env   # compila SECRET_KEY e ADMIN_PASSWORD
docker compose up -d --build
```
L'app risponde su `127.0.0.1:8010`: va pubblicata dietro un proxy HTTPS.

## Installazione su VPS (Ubuntu) senza Docker
```bash
DOMINIO=calendari.esempio.it ADMIN_EMAIL=... ADMIN_PASSWORD=... bash deploy/install.sh
```
Lo script installa Python, Caddy (HTTPS automatico), il servizio systemd e il backup giornaliero.
Per aggiornare il codice basta rilanciare lo script (con il solo `DOMINIO`).

## Primo utilizzo
1. Entra con l'email e la password dell'amministratore, poi cambia la password da *Profilo*.
2. *Importa PDF* → carica il PDF delle deleghe del mese.
3. Manda ai delegati il link `/iscrizione`: scelgono il reparto, tu li approvi da *Utenti*.

## Sviluppo locale
```bash
cd app && pip install -r requirements.txt
ADMIN_EMAIL=a@b.it ADMIN_PASSWORD=provaprova COOKIE_SECURE=0 flask --app app run
```
