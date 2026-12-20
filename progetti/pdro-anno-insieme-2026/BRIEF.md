# «2026. Un anno insieme» — video per il Consiglio Generale CISL FP Padova Rovigo

Brief di Achille (19/12/2026), in sintesi:
- 16:9 1920x1080, almeno 6-7 minuti, da proiettare in sala; cronaca in ordine di data di tutte le iniziative gennaio-dicembre 2026.
- Effetto regia, non diapositive: foto in cornici (polaroid, pellicola, bordo verde CISL, pagine di album/diario), dissolvenze,
  scorrimenti, foto che si sovrappongono come un album che si sfoglia, ken burns su ogni foto.
- Linea del tempo con i mesi che avanza per tutto il video, data in evidenza a ogni iniziativa («17 SETTEMBRE – 7 PIAZZE»).
- Clip di raccordo generate (3-6 s) per aprire i capitoli e i cambi di stagione; titoli e numeri animati, mappa delle sedi.
- Testi bianchi con ombra, leggibili da fondo sala. Colori CISL verde, rosso, bianco.
- Numeri solo se sono nei post. Niente cifre, nomi o fatti inventati. Niente nomi in sovrimpressione tranne cariche pubbliche citate nei post.
- Scartare i post della CISL nazionale senza attività locale e le grafiche solo informative (tabelle, guide, convenzioni).
- Struttura: apertura (~30 s), Inverno, Primavera, Estate, Autunno, Novembre, Dicembre, chiusura (~40 s: linea del tempo che si
  riavvolge, mosaico dei volti che si ricompone nel logo; «Grazie a chi c'era. Il 2027 lo costruiamo insieme»).
- Voce «Luca» su Higgsfield; la narrazione completa va approvata da Achille PRIMA di generare l'audio.
- Musica strumentale royalty free, che cresce verso il finale, con ducking sotto la voce.
- Materiale: testi_post_2026.md, post_2026.json, immagini_2026.zip (279 immagini AAAA-MM-GG_postNNN_N.jpg) in materiale/ (non nel repository).
- File da produrre o chiedere: sotto i 30 MB, divisi in più zip se serve.

Scelte di Achille (19/12): **Equilibrio alto su Higgsfield** (immagini gpt_image_2_6; 5 clip Seedance 2.5 sulle copertine, 9 Grok;
preventivo ~256 crediti HF); **musica dal catalogo HeyGen** (royalty free); **foto vere solo con zoom e pan**, nessuna animazione IA;
niente avatar; niente Robin (proiezione in sala). Destinatari: provinciale.

## Musica: candidati dal catalogo HeyGen (19/12, `heygen_api.py musica`)
Brani brevi (20-90 s): si concatenano per capitolo, dal calmo al pieno.
- Calmi (apertura, inverno, novembre): 2c2319a469bc473ebe6e2143b89ee311 piano che cresce piano (65 s) ·
  8d02fec6977c4ae99667593977ccd4ff piano e archi caldi (58 s) · 5bce53a274f243b8ac88d6611232adee (49 s)
- In crescita (primavera, estate, autunno): fa9fddde92a84153b6a089040cf2de0d da piano rado a pieno (87 s) ·
  b303b6b1f6c942a8965988990016816e archi e ottoni (74 s) · 879bad4e1f2142c9b8f1a1079fe9320e (70 s)
- Finale: e8c0d14141aa43d99ba83563f3dfca80 crescendo (60 s) · a198d320ce434d688bcdbef4b0f71c40 (55 s)

## Fatto (19/12/2026)

- Narrazione approvata: `NARRAZIONE.md` (con il 20 marzo aggiunto su richiesta di Achille).
- Voce «Luca» su Higgsfield, 30 tracce (`paragrafi.json`, `voce.py`): 5 min 56 s, 30,59 crediti.
- 14 immagini ponte gpt_image_2_6 (14 crediti) e 14 clip (5 Seedance 2.5 + 9 Grok, 220 crediti): `ponti.json`.
- Musica dal catalogo HeyGen: ec14c91b (calma), 0f3594b1 (crescita), e864a4dc (finale).
- Montaggio `monta.py` (album di foto vere solo con zoom e spostamenti, linea del tempo, mappa dei 6 ospedali, numeri
  animati, mosaico finale), mix `mixa.py`. Durata 7:11, 1920×1080.
- Video completo: https://resource2.heygen.ai/video/ae4fd38837c54990b70d223ff2f87746/original.mp4 (199 MB)
- Versione leggera in 5 parti sotto i 30 MB: `output/Anno_insieme_2026_parteNdi5.mp4` (non nel repository).

## Correzioni di Achille (20/12/2026)
- Agosto: tolto «Il tavolo va male»; il 4 dicembre il patrocinio è dell'ULSS 5 Polesana (non della Regione).
- Nuovo passaggio sulle AFT (articoli del 12/12, 300 lavoratori senza certezze) dopo la sanità privata.
- Nuovo capitolo «Crescere — La formazione che apre le porte» tra Novembre e Dicembre: progressioni verticali,
  concorso OSS Azienda Zero, concorso infermieri (792 posti, 24 moduli, 195 lezioni, 430 simulazioni); nessun numero
  di iscritti; per le progressioni non si dice «gratuito» (offerta da verificare). Il corso OSS tolto da agosto.
- Voce: 9 tracce Luca (paragrafi 15, 16, 23 rifatti; 30-35 nuovi), 10,12 crediti Higgsfield. Ordine di lettura in
  `ORDINE` di monta.py. Clip 14 = studio.jpg del corso infermieri animata al montaggio (gratis).
- Musica in quattro tratti: m1, m2 (180 s), m1b, m3. Durata 8:18. Archivio HeyGen 1: asset f743e6bb99b7427782aa42bf12fbe0f1.
