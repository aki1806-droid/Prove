# Come si scrive un modulo di «Sede digitale»

Piattaforma per una sede sindacale (CISL FP Padova Rovigo): CRM dei contatti, community dei soci,
corsi, sondaggi, assemblee, tavolo di trattativa, archivio documenti, regia dei contenuti,
automazioni, integrazioni. Flask + SQLite, un solo processo gunicorn con thread, niente build
del frontend. Tutti i testi che l'utente legge sono in italiano semplice.

Due tipi di persone entrano: il **team** (ruoli `admin` e `team`) e i **soci** (ruolo `socio`,
si registrano con un link d'invito; ogni socio ha un `contatto_id`).

## File di un modulo

- `moduli/<nome>.py` — tabelle, rotte, inneschi, azioni, riquadri. Viene importato da solo.
- `static/<nome>.js` — le viste. Viene caricato da solo (dopo `nucleo.js`, prima di `zz_avvio.js`).

Un modulo tocca **solo i suoi file**. Non si modificano `nucleo.py`, `app.py`, `static/nucleo.js`,
`static/app.css`, `static/zz_avvio.js`, i template: se manca qualcosa nel nucleo, lo si scrive nel
resoconto finale invece di cambiarlo.

## Backend (`from nucleo import …`)

```python
from flask import Blueprint, jsonify, request, g, send_file
from nucleo import (schema, db, righe, una, ora, oggi, testo, errore, registro, imp, metti_imp,
                    accesso, solo_team, solo_admin, evento, innesco, azione, riquadro, FILE)

bp = Blueprint("sondaggi", __name__)          # il nome del blueprint = nome del modulo
schema("""create table if not exists sondaggi(id integer primary key, …);""")
```

- `schema(sql)`: solo `create table/index if not exists`. Prefisso delle tabelle = nome del modulo.
  Le tabelle del nucleo che si possono leggere e collegare: `contatti(id, nome, cognome, email,
  telefono, matricola, uo, profilo, stato, fonte, note, creato, aggiornato)`, `etichette`,
  `contatti_etichette`, `utenti(id, email, nome, ruolo, contatto_id, attivo)`.
- `righe(sql, par)` → lista di dict; `una(sql, par)` → dict o None; `db()` per scrivere (poi `db().commit()`).
- `testo(j, "campo", n)` ripulisce e accorcia un campo di testo. `ora()` e `oggi()` sono ISO.
- `errore("messaggio", 400)` → risposta JSON `{errore}`. Ogni risposta d'errore ha la chiave `errore`
  con una frase che dice cosa non va e come rimediare.
- Decoratori: `@accesso` (team e soci), `@solo_team`, `@solo_admin`. Dentro: `g.utente`
  (dict: id, email, nome, ruolo, contatto_id) e `g.team` (bool). Controllano già sessione e CSRF.
- Rotte sotto `/api/<nome>/…`. Un socio vede e modifica solo ciò che è suo o pubblicato:
  ogni rotta `@accesso` deve controllarlo.
- File caricati: in `os.path.join(FILE, "<nome>")`, nome su disco generato (mai quello dell'utente),
  serviti da una rotta protetta con `send_file`. Tipi ammessi controllati. Mai in `static/`.
- `evento("nome_evento", contatto_id, chiave=valore…)`: scrive la cronologia del contatto e fa
  partire le automazioni. Va chiamato **dopo** il commit, per ogni fatto che conta.
- `innesco("nome_evento", "Frase in italiano", ["campo_su_cui_filtrare"])`: dichiara l'evento,
  così compare tra gli inneschi delle automazioni.
- `@azione("nome", "Frase", [dict(nome=…, etichetta=…, tipo="testo"|"lungo"|"scelta", scelte=lista di (valore, etichetta) o funzione)])`
  su una funzione `f(contatto_id, parametri, dati_evento) -> testo breve`: un'azione che le
  automazioni possono eseguire.
- `@riquadro` su una funzione senza argomenti che restituisce una lista di
  `dict(titolo, valore, nota="", vista="<id vista>", tono=""|"bene"|"attenzione")`: numeri per il cruscotto.
- `nucleo.contatto_per_email(email, nome, cognome, fonte=…)` trova o crea un contatto;
  `nucleo.metti_etichetta(contatto_id, "Nome")`; `nucleo.cronologia(contatto_id)`.

Sicurezza: query sempre con parametri; nessun segreto restituito dalle API; niente HTML dell'utente
reso tale e quale (il frontend passa tutto da `esc`).

## Frontend (`static/<nome>.js`)

Niente script inline, niente CDN, niente `alert/confirm/prompt`. Uno IIFE che registra le viste:

```js
"use strict";
(() => {
  const {$, $$, esc, api, io, data, dataOra, avviso, dialogo, chiudi, conferma, modulo, pill, vuoto} = App;
  App.registra("sondaggi", {titolo: "Sondaggi", gruppo: "Comunità", ordine: 40, soloTeam: false,
    async disegna(m, par) { m.innerHTML = `<h1>Sondaggi</h1><p class="sotto">…</p>…`; }});
})();
```

- `App.registra(id, {titolo, gruppo, ordine, soloTeam, nascosta, disegna(m, par)})`. L'indirizzo è
  `#id` o `#id/parametro` (`par`); `App.vai(id, par)` naviga. Gruppi del menu: `""` (in alto),
  `"Persone"`, `"Comunità"`, `"Formazione"`, `"Sindacale"`, `"Contenuti"`, `"Strumenti"`, `"Altro"`.
- `io`: `{id, nome, ruolo, team}`. Con `io.team` falso si mostra la versione per i soci.
- `api(url, {json, method, body})` → JSON già letto; se c'è `.errore` va mostrato vicino al comando
  (classe `err`) o con `avviso(testo, "rosso")`.
- `dialogo(html, {largo})` apre la finestra e restituisce il contenitore; gli elementi con
  `data-chiudi` la chiudono; `chiudi()`. `conferma(testo, "Elimina")` → Promise<bool>.
- `modulo(el)` raccoglie i campi con `name`. `pill(testo, "verde|oro|rosso|blu")`, `vuoto(titolo, testo)`.
- `App.conto(idVista, n)` mette un numero accanto alla voce di menu.
- Classi di `app.css` da usare (non scrivere colori propri, al massimo `style` per misure):
  `card griglia due tre kpi k barra spazio b (p oro r g on s) campi tutta pill tw lista cresce vuoto
  avviso (rosso verde) schede prog colonne col scheda avatar err ok mut sotto` e `table`, `dl`.
- Ogni vista: titolo `<h1>`, una riga `.sotto` che dice a cosa serve, stato vuoto che spiega come
  cominciare, funziona a 390 px senza scorrimento orizzontale della pagina (le tabelle in `.tw`).
- Tutto ciò che arriva dal server passa da `esc()` prima di finire in `innerHTML`.

## Prova prima di consegnare

Python: `/tmp/claude-0/-home-user-Prove/d5c3443b-aeed-5de2-893c-dcf2c4990eef/scratchpad/venv/bin/python`
(ha flask, reportlab, pillow; se serve altro, `pip install` lì e aggiungilo a `requirements.txt`).
Modello di prova: `…/scratchpad/prova_sede.py` (crea admin e una socia con il client di test).
Ogni modulo ha la sua prova `…/scratchpad/prova_sede_<nome>.py` con **una cartella dati sua**
(`SEDE_DATI=…/scratchpad/dati-sede-<nome>`), dati di fantasia, controlli su: permessi (socio contro
team), casi d'errore, eventi generati. Poi una prova nel browser con Playwright
(`NODE_PATH=$(npm root -g)`, `createRequire(import.meta.url)("playwright")`), avviando il server su
una porta propria con `SEDE_HTTP=1 SEDE_CODICE=… PORTA=<porta> python app.py`, a 390 e 1280 px:
nessun errore JavaScript, nessuno scorrimento orizzontale, i comandi principali funzionano.
Si ferma solo il server che si è avviato, con il suo pid. Niente commit e niente push.
