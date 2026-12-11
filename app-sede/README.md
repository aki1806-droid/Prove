# Sede digitale

Piattaforma unica per la sede: contatti e percorso (CRM), attività, corsi con quiz e
certificato, community, sondaggi, assemblee e presenze, agenda del tavolo, archivio
documenti con ricerca, regia dei contenuti, automazioni e integrazioni
(posta, SendFox, ElevenLabs, HeyGen, Higgsfield), livelli di accesso (anche per esterni),
statistiche, guida interattiva, ricerca, notifiche, sportello, appuntamenti, moduli online,
campagne mail, traguardi, tessera digitale, strumenti personalizzabili.

- **Installare o aggiornare** (da root sul server): `bash installa.sh [dominio]`.
  Si può rilanciare: aggiorna il codice, non tocca i dati (`/var/lib/sede`).
- **Primo accesso**: il codice di attivazione stampato dall'installatore crea l'amministratore.
- **Soci**: entrano con il link d'invito (Profilo e impostazioni).
- **Chiavi dei servizi esterni**: si inseriscono solo dentro l'app, in «Integrazioni».
  Non vanno mai scritte nel codice né in questo repository.
- **Nuovi moduli**: vedi `MODULI.md`. Dopo aver aggiunto file, rigenerare `elenco.txt`.

Nel repository c'è solo il codice: dati, file caricati e chiavi restano sul server.
