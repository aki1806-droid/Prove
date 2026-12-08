# ISTRUZIONI PER CLAUDE CODE – Eredità Invisibili · Video 10 di 10
## Conclusione · «L'eredità che fluisce in entrambe le direzioni»

**Se per animare le foto usi HeyGen, PRIMA chiedi ad Achille quale accesso usare** (connettore, chiave API o «Heygen 2»). Non generare nulla prima della risposta.

## Obiettivo
Video da **proiettare durante la presentazione del libro** *Eredità Invisibili* di Achille Pagliaro, prima della lettura o del commento di questo capitolo. Deve creare silenzio in sala: ritmo lento, immagini calde, voce che legge. Niente avatar, niente loghi sindacali, niente scritte superflue.

## Formato
16:9 orizzontale · 1920×1080 · 30 fps · durata circa 2 min 05 s · 5 scene · H.264 ad alta qualità (CRF 18) per il proiettore, audio AAC 192k.

## Voce
- ElevenLabs · voce "Luca Ward" (voice ID tVdVcJPudubxmTmAw4tE), modello eleven_v4 con tag – voce narrante, nessun avatar.
- Testi in `voce_testi/` così come sono. Stabilità alta, ritmo lento, pause naturali: è una lettura, non uno spot. Tra una scena e l'altra lascia 1,5–2 secondi di respiro.
- Sottotitoli (facoltativi in sala, utili se il video gira anche sui social): testi puliti in `sottotitoli_senza_tag/`, font serif chiaro (Playfair Display o Cormorant), crema `#F6F3EA` con ombra morbida, mai sopra le parti scritte dei frame.

## Materiali
- `grafiche/` – frame 1920×1080 pronti (titolo, foto con etichetta, citazione, chiusura, cartello finale)
- `img/` – le due illustrazioni originali (16:9) da animare con image-to-video, 5–8 s, audio off, movimenti minimi
- `clip_animate/C1_titolo.mp4` – apertura animata, 6 s, muta
- `clip_animate/C2_citazione.mp4` – la frase del capitolo che si scrive lettera per lettera, 6 s, muta
- `SCRIPT.md`, `blocchi.json`, `ANTEPRIMA.png`

## Estetica
- Palette del brand La Parola Giusta: blu notte `#032B54`, oro `#C39951`, crema `#F6F3EA`.
- Caratteri: Cinzel (maiuscoletto dei titoli), Playfair Display corsivo (titoli e frasi).
- Transizioni: solo dissolvenze incrociate lente (0,8–1,2 s). Mai tagli secchi, mai zoom veloci.
- Musica: pianoforte solo o piano e archi, lento (60–70 BPM), malinconico ma luminoso, −22 dB sotto la voce; sale nei 4 secondi di silenzio finali. Stessa traccia per tutti i dieci video, così in sala suonano come una serie.

## Sequenza
1. **Apertura** – C1 + voce della scena 1.
2. **Il racconto** – foto A animata.
3. **La svolta** – foto B animata.
4. **La frase** – C2 poi frame S04A.
5. **Chiusura** – frase finale, silenzio, cartello «Eredità Invisibili · Achille Pagliaro», nero.

## Checklist
- [ ] Voce "Luca Ward" su tutte le scene, nessun avatar
- [ ] Durata tra 1 min 50 s e 2 min 15 s
- [ ] Prova sul proiettore o su un grande schermo: i testi chiari devono restare leggibili
- [ ] Export finale: `EI_10_*.mp4`, 1920×1080
