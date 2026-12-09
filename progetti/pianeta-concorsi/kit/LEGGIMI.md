# Kit video «Il pianeta dei concorsi»
Settima variante del video promozionale del **Corso di preparazione al concorso infermieri** – CISL FP Padova Rovigo, dicembre 2026

Il concorso diventa un documentario naturalistico. Il narratore osserva una specie rara, **l'Infermiere candidato**, nel suo ambiente: costruisce nidi di fotocopie, si abbevera al caffè nelle ore notturne, viene travolto dalla migrazione dei vocali. Poi scopre una **sorgente**: il corso. Il giorno della prova lo vediamo avanzare tranquillo verso la meta.

Formato: verticale 9:16 (1080×1920), circa 58 secondi, per Reels, TikTok, Shorts, Stories, WhatsApp e Telegram.

Questo zip **non contiene il video**: contiene tutto quello che serve per farlo costruire a Claude Code.

## Come si usa
1. Scompatta lo zip in una cartella del computer.
2. Apri la cartella con Claude Code.
3. Incolla come primo messaggio il contenuto di `PROMPT-PER-CLAUDE-CODE.md`.
4. Claude Code genera la voce «Luca Ward» con ElevenLabs, la musica e gli effetti, anima le immagini e consegna `video-pianeta-dei-concorsi-9x16.mp4`.

## Cosa contiene

| Cartella / file | Contenuto |
|---|---|
| `PROMPT-PER-CLAUDE-CODE.md` | L'incarico completo da incollare in Claude Code |
| `brief/copione.md` | La voce narrante, con la tecnica di persuasione di ogni battuta, e la versione da 20 secondi |
| `brief/storyboard.md` | Le 13 scene: immagine, scritte, animazioni ed effetti sonori |
| `brief/stile-e-animazioni.md` | Look, grafica, colori, ritmo |
| `brief/audio.md` | Voce, musica ed effetti, con i prompt per ElevenLabs |
| `brief/dati-verificati.md` | I soli numeri e fatti da usare |
| `brief/testi-social.md` | Didascalie pronte per Instagram, Facebook, TikTok, YouTube, WhatsApp e Telegram |
| `brief/prompt-immagini.md` | I prompt usati con l'API OpenAI, per rifare o aggiungere scene con lo stesso personaggio |
| `immagini/` | 13 illustrazioni 1024×1536 generate con l'API OpenAI (gpt-image-2) |
| `assets/` | Font Inter, logo CISL FP Padova Rovigo, QR code del corso |
| `codice-di-riferimento/` | Il motore del video cinematografico già fatto, da riusare come base |

## Cosa serve sul computer
Python 3 con Pillow e numpy, ffmpeg e un account ElevenLabs con la voce «Luca Ward». Claude Code installa il resto.
