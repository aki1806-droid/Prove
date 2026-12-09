# Voci

## Clone HeyGen della voce narrante dei kit concorso (9/12/2026)
- Account: connettore HeyGen (Pro, 1.705 crediti al 9/12).
- voice_id **cf500e21bbb4478c9930e18bcc021680**, nome **«Luca»** (scelto da Achille), clone istantaneo, italiano.
- Primo clone, stesso campione: 22a2845237684ef0a810f80f43cc1166 «Narratore carismatico (kit concorso)», doppione cancellato il 9/12 con l'ok di Achille.
- Sorgente: clone ElevenLabs di Achille `tVdVcJPudubxmTmAw4tE` (etichetta «Luca Ward», categoria cloned, non di libreria);
  Achille il 9/12: «Luca Ward è solo un'etichetta».
- Campione: le tracce voce di Lucia, Ricetta e The Game concatenate, silenzi oltre 0,7 s tolti, 3 min 47 s, mp3 192k (asset e42b56fa8e624f3cb96ea837830ae0d0).
- Rumore di fondo non rimosso (le tracce sono già pulite).
- **Heygen 2** (account diverso, 9/12): voice_id **e85190caf1a64a3a8aa2471e91493b5b**, nome «Luca», stesso campione
  (passato per URL dall'asset del connettore HeyGen).

## Voce con la chiave API HeyGen (9/12/2026)
Per «L'allenamento», «Per chi lo fai» e «Il conto alla rovescia» la voce «Luca» (cf500e21bbb4478c9930e18bcc021680) è stata fatta
con la chiave API (`heygen_api.py voce`, `POST /v3/voices/speech`, elevenlabs eleven_v4): la voce del connettore funziona anche
dall'API. La risposta dà i tempi **per parola** (con i segnaposto `[pause]`), non per carattere: `voce_api.py <progetto>` li
converte in `voce_heygen.json` + `voce_heygen.wav` per il motore. Costo: $0,43 per tre voci da ~65 s.
