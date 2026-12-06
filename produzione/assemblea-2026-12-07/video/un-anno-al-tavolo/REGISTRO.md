# Un anno al tavolo — versione del 6 dicembre 2026

Rifacimento completo del video «Un anno al tavolo» (l'originale, 9'35", è il file
`VID-20261206-WA0009.mp4` che Achille ha passato da Google Drive il 6 dicembre).
Il testo dell'originale è stato trascritto e usato come base; grafica, voce e
montaggio sono nuovi.

`COPIONE.md` è una prima stesura sbagliata (partiva dalla puntata 7 di «Diritto
al punto», che non è questo video): **non vale più**. Il copione vero è in
`copione.py`.

## Cosa cambia rispetto all'originale

| Punto | Originale | Adesso |
|---|---|---|
| Conteggio | 10 accordi in 9 mesi | 12 firme in 11 mesi |
| Coordinatori | assenti dagli accordi, citati fra le cose aperte | preintesa del 18/11: +1.000 € l'anno dal 2027, per tutti e 106 |
| Sciopero | assente | accordo del 20/11 sui servizi minimi, dopo 26 anni |
| Capitoli | 5 | 6: soldi in busta, carriera, tempo e famiglia, regole, oltre gli accordi, partita aperta |
| Pronto Soccorso | richiesta di tassazione separata ancora aperta | confermata il 2/12, ricalcolo con la busta di dicembre |
| Premio di produttività 2025 | da pagare | pagato, in un'unica soluzione |
| Gettoni | 70 e 60 € | aggiunta la bozza che integra il fondo di 35.000 € (dichiarata come bozza) |
| Welfare | 350 € | aggiunto il passaggio a DoubleYou |
| Personale | — | piano dei fabbisogni identico fino al 2029 |
| Invito all'evento del 24/11 | in chiusura | tolto (l'evento è passato: resta citato fra le iniziative) |
| Lessico | «OSS» | «operatore socio sanitario» |

**Il finale.** Achille ha chiesto di tenerlo com'è. Una frase è stata però
ritoccata perché resti vera: l'accordo sullo sciopero del 20/11 porta anche la
firma di FP CGIL e UIL FP, quindi non si può più dire che «nessun accordo»
porta la loro firma. Ora dice: «Chi non ha firmato il contratto nazionale non
era seduto al tavolo delle risorse. Nessuno degli accordi economici che hai
visto porta la sua firma.»

## Come è fatto

- **Copione**: `copione.py` scrive `parte-1/2/3.json` (54 blocchi) e `voce-N.txt`.
- **Scene**: `scene2.mjs` (Playwright), 1920×1080, font Bitter + Inter, verde e oro,
  foglio di calendario e timbro «FIRMATO» per ogni accordo.
  `BASE=0 TOTALE=54 node scene2.mjs parte-1.json lavoro/scene` (BASE 20 e 35 per le altre due).
- **Voce**: ElevenLabs diretto, modello `eleven_v4`, voce Luca Ward
  (`tVdVcJPudubxmTmAw4tE`), tre tracce nel flow `Tcdts50nQTvgykvVduiU`.
  Confini dei blocchi dai tempi parola per parola di Scribe (gratis dentro il flow).
- **Musica**: brano strumentale generato con ElevenLabs (150 s, in ciclo, 15 LU sotto la voce).
- **Montaggio**: `python3 monta2.py` → `un-anno-al-tavolo.mp4` (9'30").
  `atempo` 1,12, voce a −16 LUFS, sottotitoli impressi.

## Costi

| Voce | Crediti ElevenLabs |
|---|---|
| Voce, parte 1 | 3.398 |
| Voce, parte 2 | 2.556 |
| Voce, parte 3 | 3.811 |
| Musica | 900 |
| Trascrizioni Scribe | 0 |
| **Totale** | **10.665** |

## Fonti

Le stesse della presentazione dell'assemblea (`../../slide/genera.js`), compresi i
documenti arrivati il 2 dicembre. Nessuna cifra è stata aggiunta a memoria.

## Da sapere

- L'audio non è stato ascoltato da una persona: i tagli sono verificati sui
  tempi di Scribe e sui silenzi, ma un ascolto intero prima di proiettarlo serve.
- I file video e audio non sono nel repository (`.gitignore`): si rifanno con i
  comandi sopra, ma la voce andrebbe rigenerata (costa i crediti in tabella).
