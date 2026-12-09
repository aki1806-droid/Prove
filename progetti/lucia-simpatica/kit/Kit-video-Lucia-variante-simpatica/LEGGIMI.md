# Kit video «I 5 metodi infallibili (che non funzionano)»
Variante simpatica del video promozionale del **Corso di preparazione al concorso infermieri** – CISL FP Padova Rovigo, dicembre 2026

Protagonista: **Lucia**, un'infermiera dei cartoni animati che prova tutti i "metodi infallibili" per vincere il concorso: la fotocopia del 2009, il quattordicesimo caffè, il gruppo chat con 312 vocali, il cornetto portafortuna e il classico «tanto è a crocette». Ognuno finisce con un timbro rosso BOCCIATO. Poi scopre l'unico metodo che funziona: allenarsi con il corso.

Formato: verticale 9:16 (1080×1920), circa 60 secondi, per Reels, TikTok, Shorts, Stories, WhatsApp e Telegram.

Questo zip **non contiene il video**: contiene tutto quello che serve per farlo costruire a Claude Code.

## Come si usa
1. Scompatta lo zip in una cartella del computer.
2. Apri la cartella con Claude Code.
3. Incolla come primo messaggio il contenuto di `PROMPT-PER-CLAUDE-CODE.md`.
4. Claude Code genera la voce «Luca Ward» con ElevenLabs, anima le illustrazioni, aggiunge musica, effetti sonori e didascalie, e consegna `video-lucia-9x16.mp4`.

## Cosa contiene

| Cartella / file | Contenuto |
|---|---|
| `PROMPT-PER-CLAUDE-CODE.md` | L'incarico completo da incollare in Claude Code |
| `brief/copione.md` | Il testo della voce con le indicazioni di recitazione e la tecnica di persuasione di ogni battuta |
| `brief/storyboard.md` | Le 14 scene: immagine, testo a schermo, animazione, effetto sonoro |
| `brief/stile-e-animazioni.md` | Colori, caratteri, timbri, adesivi, ritmo e regole del montaggio |
| `brief/audio.md` | Voce, musica ed effetti sonori, con i prompt per ElevenLabs |
| `brief/dati-verificati.md` | I soli numeri e fatti da usare |
| `brief/testi-social.md` | Didascalie pronte per Instagram, Facebook, TikTok, WhatsApp e Telegram |
| `brief/prompt-immagini.md` | I prompt usati con l'API OpenAI, per rifare o aggiungere scene con la stessa Lucia |
| `immagini/` | 12 illustrazioni verticali 1024×1536 generate con l'API OpenAI (gpt-image-2): il personaggio e 11 scene |
| `assets/` | Logo CISL FP Padova Rovigo, QR code del corso, font Inter e Lora (licenza libera) |
| `codice-di-riferimento/` | Il motore del video cinematografico già fatto, da cui Claude Code può riprendere titoli animati, didascalie, look e montaggio |

## Cosa serve sul computer
Python 3 con Pillow e numpy, ffmpeg e un account ElevenLabs con la voce «Luca Ward». Claude Code installa il resto.
