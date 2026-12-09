# Stile, grafica e ritmo

## Estetica
Videogioco arcade anni '90 in pixel art 16 bit, ma con i colori del marchio CISL FP Padova Rovigo. Il tono è giocoso ed energico; la sconfitta è comica, mai umiliante.

## Colori
Verde scuro #103e38 · verde 2 #164c42 · lime #d8e6ae · crema #f7f6f0 · ambra #f2b84b.
Solo per l'interfaccia di gioco: rosso GAME OVER #e23b3b, verde POWER-UP #5fe36b.

## Caratteri (in `assets/font/`)
- **Press Start 2P** (licenza OFL, testo in `OFL-PressStart2P.txt`): tutte le scritte di gioco, in maiuscolo. Dimensioni multiple di 8 (32, 48, 64, 96 px) per restare nitide. Ombra netta di 4 px, senza sfocatura.
- **Inter Black / ExtraBold**: solo per didascalie e link, dove serve leggibilità.

## Effetti visivi
- **Pixel netti**: ridimensionare le immagini solo con nearest neighbor; niente sfocature sulle scritte.
- **CRT**: linee orizzontali (scanlines) leggerissime, al 6–8%, e una vignettatura scura sui bordi.
- **Accensione e spegnimento CRT** all'inizio e alla fine.
- **Scossa** su GAME OVER, POWER-UP e boss; **flash bianco** di 2 fotogrammi sul POWER-UP.
- **Testi che compaiono lettera per lettera** come nei dialoghi dei videogiochi, con un piccolo "blip" sonoro.
- **Contatori a punteggio**: cifre a 3 o 4 posizioni con zeri iniziali (000 → 792).
- **HUD**: cuori/vite in alto a sinistra, punteggio in alto a destra, sempre nella zona sicura.

## Ritmo
- Scene 3–5 rapide: 4 secondi l'una, ciascuna chiusa da GAME OVER.
- Scena 6: un respiro più lento.
- Dalla scena 7 il ritmo esplode e la musica cambia (vedi `audio.md`).
- Nessuna inquadratura ferma per più di un secondo: ogni immagine ha almeno uno zoom lento o una parallasse.
