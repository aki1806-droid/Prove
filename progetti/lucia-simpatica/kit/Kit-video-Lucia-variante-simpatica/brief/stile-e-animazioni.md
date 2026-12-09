# Stile, animazioni e ritmo

## Tono
Commedia leggera e affettuosa. Il narratore è serissimo, le situazioni sono buffe: è il contrasto a far ridere. Mai prendere in giro gli infermieri: Lucia è simpatica, competente, solo un po' sommersa.

## Colori (come il marchio CISL FP Padova Rovigo)
- Verde scuro #103e38 · verde 2 #164c42 · lime #d8e6ae · crema #f7f6f0 · ambra #f2b84b
- Solo per i timbri: rosso BOCCIATO #d7262e e verde PROMOSSO #2fa84f

## Caratteri (in `assets/font/`)
- **Inter Black / ExtraBold**: etichette, numeri, timbri, adesivi.
- **Lora** (SemiBold): frasi della voce narrante in sovrimpressione, per il tono "documentario".

## Elementi grafici ricorrenti
- **Adesivo "METODO N.X"**: rettangolo crema con bordo verde scuro, leggermente ruotato (-4°), entra con rimbalzo.
- **Timbro BOCCIATO**: rosso, contorno doppio, ruotato di 12°, entra grande (scala 2,5 → 1) in 0,15 secondi, con scossa dello schermo e polvere d'inchiostro. Il quinto è più grande degli altri.
- **Timbro PROMOSSO**: stesso stile, verde, nella scena 8.
- **Contatori**: numeri Inter Black ambra con bagliore.
- **Didascalie**: sempre attive, frase per frase, fondo nero al 50%.

## Animazione delle illustrazioni
Le immagini sono fisse: vanno rese vive senza deformarle.
- Ken Burns: zoom lento dal 100% al 108% o carrellata verticale.
- Parallasse 2.5D dove serve (scene 1, 7, 12): staccare Lucia dallo sfondo (ad esempio con `rembg`) e muovere i due piani a velocità diverse.
- Micro-movimenti: leggero "respiro" (scala ±1%), vibrazione nella scena del caffè, dondolio del ferro di cavallo.
- Transizioni: tendina diagonale verde con l'adesivo del metodo successivo; graffio con schermo nero alla svolta.

## Ritmo
- Le cinque scene dei metodi sono veloci, 4–5 secondi l'una: ognuna ha la sua battuta e il suo timbro.
- Dopo la svolta il ritmo si allarga: più musica, più respiro.
- Nessuna scena senza movimento per più di un secondo.
