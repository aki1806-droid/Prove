# Stile e animazioni

## Look
- **Claymation** (plastilina in stop-motion): colori caldi, crema, verde acqua, azzurro delle divise, legno e terracotta.
- **Chef Rita** è un personaggio originale: capelli scuri ricci raccolti, cappello da cuoco, divisa azzurra da infermiera, grembiule bianco con un cuore verde acqua. È uguale in tutte le immagini; per nuove scene usa `brief/prompt-immagini.md` con l'immagine `00-chef-rita.jpg` come riferimento.
- Niente croce rossa, niente marchi o programmi TV esistenti.

## Colori
| Uso | Colore |
|---|---|
| Cartellini | crema `#FFF4DC` con bordo tratteggiato verde acqua `#2A9D8F` |
| Testo principale | marrone cioccolato `#3B2A20` |
| Accento | arancio pomodoro `#E76F51` (timbri degli errori) |
| Accento positivo | verde salvia `#5FAD56` (spunte) e oro `#F4C95D` (ingrediente segreto) |
| Didascalie | bianco su fascia `#000000` al 55% |

## Font
- **Poppins Bold** per titoli e cartellini (libero, Google Fonts).
- **Inter ExtraBold** per didascalie e prezzi (in `assets/font/`).

## Animazioni chiave
1. **Effetto stop-motion**: aggiorna la posizione delle immagini 12 volte al secondo invece di 30 (tieni fermo ogni passo per 2–3 fotogrammi) e aggiungi un leggerissimo tremolio di 1–2 pixel.
2. **Cartellini**: entrano con un rimbalzo (scala 0,6 → 1,08 → 1) e una rotazione casuale tra −4° e +4°.
3. **Timbri**: scala 2 → 1 in 4 fotogrammi, poi scossa dello schermo di 8 pixel per 6 fotogrammi.
4. **Vapore e scintille**: particelle morbide generate in Python (cerchi sfocati che salgono e svaniscono).
5. **Contatori**: numeri che salgono con un'accelerazione morbida (24 e 430).
6. **Passaggi tra scene**: pagina di ricettario che si gira, oppure una "macchia" di plastilina che si allarga e scopre la scena dopo.
7. **Finale**: QR che pulsa al ritmo della musica, coriandoli di plastilina, sipario.

## Ritmo
Le tre ricette sbagliate sono veloci (4–5 secondi l'una) e finiscono tutte allo stesso modo, con timbro e pausa comica: lo schema ripetuto fa ridere. La scena 6 rallenta di colpo. Dalla 7 in poi il ritmo sale fino al finale.
