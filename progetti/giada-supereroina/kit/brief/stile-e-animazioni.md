# Stile e animazioni

## Look
- **Fumetto pop art (retinatura, inchiostro, onomatopee)**.
- **Giada** è un personaggio originale, uguale in tutte le immagini. Per nuove scene usa `brief/prompt-immagini.md` con `immagini/00-giada.jpg` come riferimento.
- Niente croce rossa, niente supereroi, fumetti, case editrici o marchi esistenti.

## Grafica
Grafica da fumetto: riquadri didascalia gialli con bordo nero, onomatopee in esplosioni a stella, timbri «SCONFITTA» rosso-arancio, retinatura sullo sfondo. Font: Bangers (libero, Google Fonts) per onomatopee e titoli, Inter per didascalie. Colori: verde acqua `#1A9E8F`, giallo `#FFD23F`, arancio `#FF6B35`, nero `#111111`, bianco.

## Animazioni chiave
1. **Scritte**: entrano con un piccolo rimbalzo (scala 0,6 → 1,08 → 1), mai sfocate.
2. **Timbri o bollini dei tre fallimenti**: scala 2 → 1 in 4 fotogrammi, poi scossa dello schermo di 8 pixel per 6 fotogrammi.
3. **Particelle** (fogli, pioggia, scintille, stelle): generate in Python, leggere, che non coprono mai i volti.
4. **Contatori**: numeri che salgono con accelerazione morbida (24 e 430).
5. **La svolta** (scena 7): lampo morbido, colori più saturi e luce calda che invade lo schermo.
6. **Finale**: QR che pulsa a tempo di musica, chiusura con un movimento all'indietro.

## Ritmo
I tre fallimenti sono veloci (4–5 secondi l'uno). La scena 6 rallenta di colpo, quasi ferma. Dalla 7 in poi il ritmo sale fino al finale.
