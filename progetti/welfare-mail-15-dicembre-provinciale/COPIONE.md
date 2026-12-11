# Welfare 2026 – «La mail che vale 350 euro» · versione PROVINCIALE

Rifacimento di `../aoup-welfare-mail-15-dicembre` per tutta la provincia (richiesta di Achille, 11/12/2026).
**Testi nuovi (scene 1 e 9) scritti da Claude, da approvare.** Le scene 2–8 sono identiche alla versione AOUP.

Scelte di Achille (11/12/2026):
- voce: **Luca** (cf500e21bbb4478c9930e18bcc021680), HeyGen passante (API account 1), eleven_v4, atempo 1,06;
- destinatari: **provinciale** (AOUP, ULSS 6 Euganea, ULSS 5 Polesana, IOV); i fatti del volantino valgono per tutti;
- **niente avatar**: apertura con la notifica, chiusura con la scheda dei delegati di tutti i territori;
- immagini e clip: nessuna nuova, si riusano le due clip Higgsfield della versione AOUP (s3, s5);
- Robin: nessuna programmazione finché Achille non vede il video.

| # | cambia rispetto all'AOUP | voce |
|---|---|---|
| 1 | telefono al centro, etichetta «PADOVA · ROVIGO», niente avatar | [warmly] Lavori in sanità a Padova o a Rovigo? [excited] Martedì quindici dicembre controlla la posta: sta per arrivarti una mail che vale TRECENTOCINQUANTA euro. |
| 2–8 | uguali | uguali |
| 9 | scheda «Il tuo delegato CISL FP» con i delegati per territorio (`metodo/REFERENTI-CISL-FP.md`) e fp.padova.rovigo@cisl.it; coda di 4 s per leggerla | [warmly] Un risultato degli accordi sindacali firmati in Regione. [softly] E per ogni dubbio, contatta il tuo delegato CISL FP: trovi i numeri qui sotto. |

Testata: logo CISL FP Padova Rovigo + «WELFARE 2026 · PADOVA ROVIGO».

Lavorazione: `python3 voce.py` (taglio sui tempi delle parole + atempo) → `python3 monta.py` → `python3 mixa.py`.
