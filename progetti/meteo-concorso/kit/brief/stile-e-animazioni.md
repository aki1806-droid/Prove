# Stile e animazioni

## Look
- **Diorama in miniatura 3D (effetto giocattolo, tilt-shift)**.
- **Tommaso** è un personaggio originale, uguale in tutte le immagini. Per nuove scene usa `brief/prompt-immagini.md` con `immagini/00-tommaso.jpg` come riferimento.
- Niente croce rossa, niente programmi meteo, conduttori o marchi esistenti.

## Grafica
Grafica da previsioni del tempo: barre inferiori stile telegiornale, icone meteo arrotondate, legenda, bollino di allerta. Font Poppins Bold e Inter. Colori: azzurro cielo `#4FA3E0`, blu notte `#1D3557`, giallo sole `#FFC93C`, arancio allerta `#F28C28`, bianco.

## Animazioni chiave
1. **Scritte**: entrano con un piccolo rimbalzo (scala 0,6 → 1,08 → 1), mai sfocate.
2. **Timbri o bollini dei tre fallimenti**: scala 2 → 1 in 4 fotogrammi, poi scossa dello schermo di 8 pixel per 6 fotogrammi.
3. **Particelle** (fogli, pioggia, scintille, stelle): generate in Python, leggere, che non coprono mai i volti.
4. **Contatori**: numeri che salgono con accelerazione morbida (24 e 430).
5. **La svolta** (scena 7): lampo morbido, colori più saturi e luce calda che invade lo schermo.
6. **Finale**: QR che pulsa a tempo di musica, chiusura con un movimento all'indietro.

## Ritmo
I tre fallimenti sono veloci (4–5 secondi l'uno). La scena 6 rallenta di colpo, quasi ferma. Dalla 7 in poi il ritmo sale fino al finale.
