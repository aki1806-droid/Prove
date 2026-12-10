# Simulatore Higgsfield

Webapp pubblicata: https://claude.ai/artifact/HMfXPxL6KXetxcNZNpPDBa

Dati letti il 10/12/2026: connettore.json (179 modelli, stime gratuite) e api.json (123 voci del listino API).
Equivalenza predefinita 0,0378 $/credito ricavata da Seedance 2.5 a 720p ($0,2647/s API contro 7 cr/s connettore).

## Versione 2 (10/12/2026)
- Sezione «Voglio fare…»: descrizione libera, analisi con Claude (capability sample, strumento cerca_listino) o veloce a regole;
  combinazioni con costi per servizio, prompt per passo e prompt per Claude Code.
- servizi.json: HeyGen account 1 e 2, ElevenLabs, OpenAI, con saldi letti il 10/12 e costi misurati dai registri (fonte su ogni voce).
- Sezione «Tariffe e saldi»: piano, rinnovo, valore del credito e tutte le tariffe di ogni servizio.

## Versione 3 (10/12/2026)

Grafica nuova con menu laterale (Progetta, Calcola, Consulta) e saldi in fondo; su telefono diventa una barra in alto.

- **Studio dei prompt**: ogni scelta (destinatari, formato, stile, luce, inquadratura, movimento, tono, colori, testo,
  modelli, strumento per la voce, accesso HeyGen e look di Heygen 2, musica, sottotitoli, data Robin) riscrive subito i
  prompt per immagine, clip, voce e chiusura, e il prompt completo per Claude Code con le decisioni già prese. Costo
  in tempo reale, varianti, «Rifinisci con Claude» (capacità `sample`), invio al piano.
- **Storyboard**: scene con tipo, durata e modello, timeline proporzionale, costi per scena, caratteri di voce
  necessari, invio al piano o allo Studio.
- **Ottimizzatore** nel piano: per ogni riga un modello dello stesso tipo che costa meno, con «Applica» e «Applica tutti».
- **Budget**: quante clip, immagini o minuti di voce dà un certo budget su ciascun saldo.
- **Scadenze**: giorni al rinnovo, spesa al giorno per non perdere crediti, avviso sotto i 7 giorni.
- **Storico e preferiti**: le analisi restano salvate (ultime 25) e si riaprono; stella sui modelli e filtro «solo preferiti».

I dati restano in `connettore.json`, `api.json`, `servizi.json`; la memoria del browser usa la chiave `hfsim.v3`.
