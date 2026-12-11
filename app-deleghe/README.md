# Deleghe CISL FP

Archivio mensile degli elenchi delle deleghe sindacali, con statistiche comparative.
Ogni mese si carica il PDF dell'elenco: l'app lo legge, controlla che la somma delle
righe coincida con il totale scritto nel PDF, salva i dati nel database e butta il file.

**Dati sensibili.** L'archivio contiene nomi e adesione sindacale. In questo repository
c'è solo il codice: mai PDF, mai il database, mai esportazioni. L'app si usa solo dietro
accesso con password e solo in HTTPS.

## Cosa fa

- **Panoramica**: deleghe attive, trattenute, nuove, cessate e a zero, mese per mese.
- **Confronto fra due mesi** qualunque (mese prima, stesso mese dell'anno prima, da inizio
  anno): nuove, cessate, cambi di sede, di profilo e di trattenuta, con ricerca, CSV e stampa.
- **Anno per anno**: saldo, entrate e uscite, media, trattenute dell'anno, e lo stesso
  mese messo a confronto negli anni.
- **Profili e sedi**: ripartizione e andamento nel tempo di ogni voce.
- **Persone**: ricerca in tutto l'archivio e storia mese per mese di ciascuno.
- **Da ricontattare**: chi è uscito o è sceso a zero nell'ultimo mese, con esito e nota.
- **Altre sigle**: iscritti di ogni sigla mese per mese (numeri complessivi dei tabulati),
  con quota, posizione e distacco della CISL e le variazioni messe a fianco.
- **Da guardare**: avvisi automatici dopo ogni caricamento (uscite dalla stessa sede,
  trattenute azzerate o anomale, cali ripetuti, contatti ancora da fare).
- **Obiettivo**: numero di deleghe e scadenza, con quanto manca e la proiezione al ritmo attuale.
- **Riepilogo da copiare**: il mese in poche righe, solo numeri, per messaggi e mail.
- **Nuovi da accogliere**: i nuovi iscritti del mese, con l'esito «benvenuto dato».
- **Fedeltà e rientri**: tenuta, anzianità in elenco, chi rientra, chi esce entro tre mesi.
- **Profilo di sola consultazione**: utenti che vedono tutto ma non modificano nulla.
- **Archivio**: caricamento, elenchi presenti, copia di sicurezza, utenti, registro.

## Com'è fatta

`app.py` (Flask + SQLite), `parser.py` (lettura del PDF con `pdftotext -bbox`),
`templates/` (una pagina, JavaScript senza librerie). Il database sta in `DELEGHE_DATI`.

## Installazione sul server di Achille (Ubuntu con nginx già attivo)

Sul server c'è già un altro sito dietro nginx, quindi l'app gira come servizio
(`deleghe.service`, porta interna 8017) e nginx la pubblica sul suo sottodominio.
Da root, un solo comando (lo stesso serve poi per aggiornare):

    curl -fsSL https://raw.githubusercontent.com/aki1806-droid/prove/claude/relaxed-albattani-01536v/app-deleghe/installa.sh | bash

Alla fine stampa l'indirizzo e il codice di attivazione. I dati stanno in
`/var/lib/deleghe`, con una copia automatica ogni notte in `/var/lib/deleghe/copie`.

## In alternativa: Docker, su un server vuoto

    echo "DELEGHE_DOMINIO=deleghe.esempio.it" > .env
    echo "DELEGHE_CODICE=$(openssl rand -hex 12)" >> .env
    docker compose up -d --build

Il dominio deve già puntare al server. Al primo accesso l'app chiede il codice di
attivazione e fa scegliere nome utente e password; dopo, il codice non serve più.

## Prova in locale

    pip install -r requirements.txt     # serve anche poppler-utils
    DELEGHE_CODICE=prova DELEGHE_HTTP=1 python app.py
