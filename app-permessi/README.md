# Permessi sindacali

Gestionale dei permessi sindacali, in due parti collegate.

1. **Richiesta e rilascio.** I delegati compilano un modulo in rete (link riservato).
   Il team valuta: se approva, l'app compila il «Modulo richiesta permessi sindacali»
   dell'Azienda in PDF, con la firma, e lo spedisce a chi ha chiesto e al team.
   Se respinge, scrive il motivo e parte la mail.
2. **Rendiconto.** Le ore approvate si scalano da sole dal montante dell'anno, per
   tipo di permesso (art. 10 dirigenti, art. 10 RSU, art. 13; l'art. 15 non è
   retribuito e si registra soltanto). Statistiche per mese, persona e unità operativa,
   residuo, ritmo, proiezione a fine anno, avvisi, registro in CSV.

In più: revoche (restituiscono le ore), annullo di un permesso approvato, inserimento
diretto dal team (anche per le ore usate prima dell'app), pagina con cui chi ha chiesto
segue la pratica, profilo di sola consultazione, registro delle operazioni, copia.

**Dati sensibili.** Nel repository c'è solo il codice. Firma, PDF, database e password
della posta stanno sul server, in `PERMESSI_DATI`, e non vanno mai messi qui.

## Com'è fatta

`app.py` (Flask + SQLite), `modulo.py` (il modulo ridisegnato in PDF con reportlab),
`templates/` (modulo pubblico, pagina di stato, pannello del team).

## Installazione sul server (Ubuntu con nginx)

Da root; lo stesso comando serve poi per aggiornare:

    curl -fsSL https://raw.githubusercontent.com/aki1806-droid/prove/claude/relaxed-albattani-01536v/app-permessi/installa.sh | bash

Poi, nel pannello, **Impostazioni**: caricare la firma, scrivere gli indirizzi del team
e i dati della casella di posta da cui spedire.

## Prova in locale

    pip install -r requirements.txt
    PERMESSI_CODICE=prova PERMESSI_HTTP=1 python app.py
