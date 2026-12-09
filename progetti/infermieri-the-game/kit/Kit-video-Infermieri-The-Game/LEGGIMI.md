# Kit video «INFERMIERI: THE GAME»
Terza variante del video promozionale del **Corso di preparazione al concorso infermieri** – CISL FP Padova Rovigo, dicembre 2026

Il concorso diventa un videogioco arcade anni '90 in pixel art. Due giocatori, **Sara** e **Marco**, affrontano i livelli sbagliati: il labirinto delle fotocopie, la notte infinita a colpi di caffè, la palude dei vocali. Ogni livello finisce in **GAME OVER**. Poi trovano il **POWER-UP**, cioè il corso: 24 livelli di videolezioni e 430 simulazioni. Entrano in modalità multigiocatore e arrivano al **boss finale**, la prova, finalmente pronti. Finale: «Niente gettoni: ci vuole solo un minuto. Premi start!».

Formato: verticale 9:16 (1080×1920), circa 58 secondi, per Reels, TikTok, Shorts, Stories, WhatsApp e Telegram.

Questo zip **non contiene il video**: contiene tutto quello che serve per farlo costruire a Claude Code.

## Come si usa
1. Scompatta lo zip in una cartella del computer.
2. Apri la cartella con Claude Code.
3. Incolla come primo messaggio il contenuto di `PROMPT-PER-CLAUDE-CODE.md`.
4. Claude Code genera la voce «Luca Ward» con ElevenLabs, la musica chiptune e gli effetti 8 bit, anima le immagini e consegna `video-the-game-9x16.mp4`.

## Cosa contiene

| Cartella / file | Contenuto |
|---|---|
| `PROMPT-PER-CLAUDE-CODE.md` | L'incarico completo da incollare in Claude Code |
| `brief/copione.md` | La voce dell'annunciatore, con la tecnica di persuasione di ogni battuta |
| `brief/storyboard.md` | Le 14 scene: immagine, scritte di gioco, animazione, effetto sonoro |
| `brief/stile-e-animazioni.md` | Pixel art, effetto CRT, font, colori, ritmo |
| `brief/audio.md` | Voce, musica chiptune ed effetti 8 bit, con i prompt per ElevenLabs |
| `brief/dati-verificati.md` | I soli numeri e fatti da usare |
| `brief/testi-social.md` | Didascalie pronte per Instagram, Facebook, TikTok, WhatsApp e Telegram |
| `brief/prompt-immagini.md` | I prompt usati con l'API OpenAI, per rifare o aggiungere scene con gli stessi personaggi |
| `immagini/` | 12 illustrazioni in pixel art 1024×1536 generate con l'API OpenAI (gpt-image-2) |
| `assets/` | Font pixel Press Start 2P (licenza OFL) e Inter, logo CISL FP Padova Rovigo, QR code del corso |
| `codice-di-riferimento/` | Il motore del video cinematografico già fatto, da riusare come base |

## Cosa serve sul computer
Python 3 con Pillow e numpy, ffmpeg e un account ElevenLabs con la voce «Luca Ward». Claude Code installa il resto.
