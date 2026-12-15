# Welfare 2026 – «I buoni da 350 €: come si usano» · PROVINCIALE

Dalla guida di Achille (`originale/Guida-buoni-welfare-2026.pdf`, informazioni verificate sul portale il 15/12/2026).
Due prodotti: la guida rifatta graficamente (stessi contenuti, logo CISL FP Padova Rovigo, font, immagini) e un video 9:16.

Scelte di Achille (15/12/2026):
- destinatari **provinciale**; voce **Luca su Higgsfield** (element fc6a1779-e2cb-4d6c-afe3-a68856a912be, elevenlabs_v4);
- pacchetto **Equilibrio alto, clip metà HeyGen 1 e metà Higgsfield**: Higgsfield s1 e s14 Seedance 2.5, s8 Grok;
  HeyGen 1 (connettore, image_to_video) s4, s10, s13; 14 immagini Higgsfield GPT Image 2.6;
- **niente avatar**; Robin **dopo che Achille vede**.

## Video (~2'30")

| # | fondo | voce |
|---|---|---|
| 1 | clip HF Seedance | [warmly] Hai TRECENTOCINQUANTA euro di welfare. Ma come si spendono, davvero? Ci sono tre strade: i buoni delle grandi catene, i negozi sotto casa con un'app, e gli acquisti online. [confident] Vediamole insieme. |
| 2 | grafica portale | Entri da esse esse esse regione veneto, punto welfare, punto it. A sinistra c'è «I miei crediti», con il tuo saldo. In «Buoni acquisto» trovi il catalogo: centosettantasette buoni, tra spesa, carburante e shopping. |
| 3 | grafica 4 regole | Prima di ordinare, quattro regole. Si paga solo con il credito: niente carta. Un buono per ogni ordine. Il buono consegnato non si annulla. E il credito scade il trenta novembre duemilaventisette. |
| 4 | clip HeyGen 1 | Strada numero uno: i buoni delle catene. Scegli il marchio e il taglio, spunta «Sì» sulle condizioni, e premi «Ordina ora». Il voucher arriva in «Ordini», e per mail. |
| 5 | grafica scheda | Leggi sempre la scheda del buono: tipologia, validità, punti vendita e condizioni. Cambiano da marchio a marchio. Molte card vanno attivate entro un anno, molte non danno resto, e alcuni buoni vanno spesi tutti in una volta. |
| 6 | grafica tagli da 1 € | [playful] Un trucco: i tagli da un euro. Se ti avanzano sette euro, prendi sette buoni da un euro, e non perdi niente. |
| 7 | grafica cassa / online | In negozio mostri o stampi il buono con il codice a barre. Online, inserisci il codice al momento del pagamento. [serious] Attenzione: i buoni Amazon non ci sono. |
| 8 | clip HF Grok | Strada numero due: i negozi sotto casa. Il parrucchiere, il panificio, il bar, l'ottico. Qui si usa l'app WelfareFinder. |
| 9 | grafica caricare | Nel portale scegli WelfareFinder, buono da venticinque o da cinquanta euro, e ordini. Scarichi l'app WelfareFinder, non la versione Business, ti registri, premi «Riscatta» e inserisci il codice. Il credito nell'app dura cinque anni. |
| 10 | clip HeyGen 1 + telefono | In negozio cerchi l'attività, scrivi l'importo esatto e premi «Invia». Niente buoni da stampare, e niente resto. |
| 11 | grafica invita negozio | Il tuo negozio non c'è? Nell'app premi «Invita negozio»: per il negoziante è gratis, senza commissioni. [serious] Ma prima di convertire tutto, controlla che in zona ci siano negozi che ti interessano: il credito caricato non torna sul portale. |
| 12 | grafica domande | Puoi comprare anche per i familiari previsti dalle regole fiscali. Un ordine ancora «In attesa» si annulla con un ticket. E se perdi il buono, lo ritrovi in «Ordini». |
| 13 | clip HeyGen 1 | Per l'assistenza: zero due, trenta quarantacinque, settanta trentacinque, dal lunedì al venerdì, chiamando dal cellulare registrato. Oppure apri un ticket dal pulsante «Assistenza». |
| 14 | clip HF Seedance + delegati | [warmly] E per qualunque dubbio, ci siamo noi. Chiama il tuo delegato CISL FP: trovi i numeri qui sotto, e la guida completa nel post. |

## Guida grafica

Stessi 7 capitoli e stessi testi della guida di Achille; copertina con immagine, un'immagine per capitolo, logo CISL FP
Padova Rovigo, font Montserrat (titoli) e Inter (testo), colori CISL (verde, giallo), ultima pagina con i delegati di
tutti i territori e fp.padova.rovigo@cisl.it.

## Come è stato fatto (15/12/2026)

- **Tutto su Higgsfield** (Achille, a lavoro avviato: «Fai tutto su higgsfield»): le clip s4, s10 e s13, previste su HeyGen 1,
  sono passate a Grok Imagine 1.5 Lite come s8. HeyGen 1 non è stato usato.
- 14 immagini GPT Image 2.6 (8 per la guida, 6 verticali per le clip), 2 clip Seedance 2.5 (s1, s14), 4 Grok (s4, s8, s10, s13),
  14 pezzi di voce Luca (elevenlabs_v4).
- Spesa Higgsfield da transazioni: immagini 28 + Seedance 70 + Grok 20 + voce 13,11 = **131,11 crediti** (stima 115 + 120 HeyGen).
- Guida: `guida/guida.html` → `guida/Guida_buoni_welfare_2026.pdf` (9 pagine A4, screenshot del portale presi dalla guida originale).
- Video: `voce.py`, `monta.py`, `mixa.py` → `output/Guida_buoni_welfare_provinciale.mp4` (2:46, −13,7 LUFS).

## Pubblicazione

- 15/12/2026, YouTube **fuori elenco** (Robin post 1334380): https://www.youtube.com/watch?v=kdYA2yXa0xQ
