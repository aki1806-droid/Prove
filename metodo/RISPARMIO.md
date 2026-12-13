# Risparmio crediti: listino, preventivo, regole

Richiesta di Achille, 13/12/2026: spendere il meno possibile su ogni connettore mantenendo la stessa qualità.
Niente modello da addestrare: un **listino misurato**, un **preventivo** prima di ogni progetto, **regole fisse**, e una
**prova alla cieca** le cui scelte diventano regole (è questo l'"addestramento").

File: `progetti/strumenti/listino.json` (prezzi), `progetti/strumenti/preventivo.py` (preventivo e registro),
`progetti/strumenti/costi.csv` (registro di ogni spesa reale), `progetti/risparmio-prova/` (prova alla cieca).

## 1. Listino misurato (13/12/2026)

Clip da 5 s dalla stessa immagine (i lingotti di Perseo Sirio), saldo letto prima e dopo:

| strada | modello | costo | in euro circa | uscita |
|---|---|---|---|---|
| Higgsfield | Grok Video 1.5 Lite | **5** crediti | | 768×1168 |
| Higgsfield | MAGI-2 1080p, senza audio | **12,5** | | 1080p |
| Higgsfield | Seedance 2.5 bozza 480p (stima) | 15 | | 480p |
| Higgsfield | Seedance 2.5 720p (finora lo standard) | **35** | | 720×1280 |
| HeyGen account 1 | image_to_video happywan-prime | **17** | | 782×1174 |
| Heygen 2 | image_to_video happywan-prime | **17** | | 782×1174 |
| ElevenLabs | ltx-v2-fast | **727** | 0,12 $ | 1080×1920, 6 s |
| ElevenLabs | seedance-v2.5-flash (stima) | 9.163 | 1,51 $ | |
| ElevenLabs | seedance-v2.5 (stima) | 14.005 | 2,31 $ | |

Immagini: Higgsfield gpt_image_2_6 **1** credito (media, 1k) o **2** (alta, 2k); HeyGen create_image **2**; ChatGPT API in
dollari, non misurato.
Voce eleven_v4: HeyGen passante ~**3,6 crediti al minuto**; ElevenLabs diretto ~**1.040 crediti al minuto** più la
trascrizione. Avatar HeyGen account 1: ~9 crediti per 12 s.

Saldi al 13/12 sera: Higgsfield **46,52** (Plus; atteso ~16 dopo la prova: +30 non spiegati, da verificare con `transactions`), HeyGen 1 **1.020** (rinnovo 5/1), Heygen 2 **88 add-on, 0 premium, piano
"creator"** (non Pro come scritto in HEYGEN-2.md; rinnovo 30/12), ElevenLabs **~79.400** (rinnovo 14/12).

## 2. Regole fisse

1. **Preventivo sempre, con almeno otto alternative su tutti i connettori** (regola completa: `metodo/PREVENTIVO.md`) (Achille, 13/12: «voglio sempre preventivi, ma anche alternative
   di qualità»; poi, lo stesso giorno: «ogni volta per lo stesso contenuto mi fai almeno 8 preventivi con combinazioni e
   qualità diverse»). Prima di ogni progetto si leggono i saldi e si lancia
   `python3 progetti/strumenti/preventivo.py --immagini N --clip N --voce MIN [--solo higgsfield] --saldi ...`, che propone
   nove pacchetti sullo stesso contenuto:
   1. **Cinema**: tutte le clip su una strada «pregiata» (Seedance 2.5), immagini q3;
   2. **Cinema sulle copertine**: copertine (un terzo delle clip) pregiate, le altre q3 economiche (MAGI-2);
   3. **Qualità piena**: tutto q3 sulla strada che pesa meno;
   4. **Equilibrio alto**: copertine pregiate, le altre q2;
   5. **Equilibrio**: copertine q3 economiche, le altre q2;
   6. **Mezze clip**: metà clip q3, l'altra metà diventa immagini q3 animate gratis al montaggio;
   7. **Risparmio**: tutto q2;
   8. **Mezze clip risparmio**: metà clip q2, il resto immagini q2 animate al montaggio;
   9. **Solo immagini**: nessuna clip, un'immagine q3 per ogni clip, animata al montaggio.
   Si presentano tutti (almeno otto) nella domanda sugli strumenti, con il totale per piattaforma. La scelta resta di
   Achille. Nessun pacchetto scende sotto la qualità 2: la qualità 1 serve solo per le bozze; se in una piattaforma non c'è
   una strada q3 (es. la voce con `--solo higgsfield`) si usa la q2 e lo si dice.
   **Sempre su tutti i connettori** (Achille, 13/12: «i preventivi devono riguardare anche gli altri connettori e
   strumenti non solo higgsfield»): si lancia con `--matrice`, che ripete i nove pacchetti con le clip su ogni
   connettore (Higgsfield, HeyGen 1, Heygen 2, ElevenLabs), le immagini su ogni strumento (Higgsfield, HeyGen 1, OpenAI)
   e la voce su ogni strada (ElevenLabs, HeyGen API, Higgsfield). `--solo` solo se Achille chiede una piattaforma.
2. **Animare solo ciò che deve muoversi.** Zoom, panoramiche, rallenti, ping-pong, testi, luci e particelle si fanno
   gratis in montaggio (ffmpeg zoompan, setpts, reverse). Una clip pagata solo quando il soggetto deve fare un'azione.
3. **Una clip, più usi.** Una clip da 5 s rallentata e in ping-pong copre 10–15 s di scena; la stessa serve al 9:16 e al 16:9.
4. **Bozza, poi finale.** Si prova la clip sulla strada più economica accettata; si rigenera in qualità piena solo se Achille
   la approva e la bozza non basta.
5. **Mai pagare l'audio dei modelli video**: musica ed effetti vengono dal catalogo HeyGen o da file già nostri.
6. **Voce sempre dalla strada HeyGen passante** quando Achille non dice altro: costa circa 300 volte meno di ElevenLabs
   diretto a parità di voce e modello (eleven_v4). La domanda sulla voce si fa comunque.
7. **Immagini su Higgsfield gpt_image_2_6** (stesso modello di ChatGPT, 1–2 crediti) se Achille accetta; ChatGPT API resta
   per le modifiche con riferimenti multipli.
8. **Le clip ElevenLabs solo quando il saldo è ampio** (dopo il rinnovo del 14): se la voce va con ElevenLabs diretto,
   i suoi crediti si tengono per la voce. ltx-v2-fast è solo bozza.
9. **Tutto ciò che si paga si archivia** (`progetti/<progetto>/clip`, `img`) e si riusa: sfondi, mascotte, scene ricorrenti.
   Prima di generare si cerca nell'archivio dei progetti simili.
10. **Registrare ogni spesa**: `preventivo.py registra <via> <modello> <costo> <progetto>`. Con i dati veri il listino si
    corregge da solo nel tempo.
11. Una generazione fallita **non si rilancia** da sola (regola di sempre).

## 3. Prova alla cieca (13/12/2026)

Stessa immagine, stesso prompt, sei strade. In `progetti/risparmio-prova/` il confronto anonimo A–F; la chiave è in
`chiave.json`. Achille sceglie quali sono accettabili senza sapere quanto costano: ogni scelta entra qui sotto come regola.

**Qualità provvisorie** in `listino.json` (3 piena, 2 buona, 1 bozza), date guardando i fotogrammi: Seedance, MAGI-2
qualità 3; HeyGen happywan-prime e Grok Lite qualità 2; ElevenLabs ltx-v2-fast qualità 1 (i lingotti quasi non si muovono).

**Esito:** in attesa della scelta di Achille. Le lettere che accetta passano a qualità 3 (o 2), le altre scendono.

**Provato il 13/12 sera:** Seedance 2.5 sull'account 1 di HeyGen (`image_to_video`, model `seedance-2.5`, 720p, 5 s)
costa **39 crediti** (1.020 → 981), circa 8 minuti di coda, e la qualità è la stessa di Seedance su Higgsfield (stessi
movimenti, 786×1178). Costa poco più dei 35 di Higgsfield, ma HeyGen ha circa 1.000 crediti al mese contro le poche
decine di Higgsfield: **è la strada di qualità piena con più capienza**, e il preventivo la propone da sola.

## 4. Prova delle voci (13/12/2026 sera)

Stessa frase (182 caratteri, ~12 s), modello eleven_v4 dovunque. In `progetti/risparmio-prova/voci/` le quattro voci
anonime (`voce_1..4.mp3`, `voci_cieco.mp3` con 1-4 bip prima di ognuna); la chiave è in `chiave.json`, non nel repository.

| strada | voce | costo misurato | al minuto |
|---|---|---|---|
| ElevenLabs diretto | Achille nuovo 1 (clonata) | 91 crediti ElevenLabs (1,5 centesimi $) | ~440 |
| HeyGen passante, chiave API | Achille nuovo 1 (clonata) | 1 credito HeyGen API | ~3,6 |
| Higgsfield elevenlabs_v4 | Julian (catalogo Higgsfield) | 0,92 crediti | ~4,6 |
| Higgsfield elevenlabs_v4_turbo | Julian (catalogo Higgsfield) | 0,6 crediti | ~3 |

- **Voce di Achille clonata su Higgsfield il 13/12**: elemento `5ea65dbf-4833-47b1-9236-5ab7eb70452c` («Achille-1»,
  voice_type `element`), da 75 s veri dell'intervista a Radio StoryTime (33,3–108,6 s). Si usa con `elevenlabs_v4`.
  Appena creata, `elevenlabs_v4_turbo` ha risposto «Reference element is not ready»; `elevenlabs_v4` ha funzionato.
  **La clonazione è costata circa 40 crediti Higgsfield** (saldo da 45 a 4,08): costo non chiesto prima, errore da non
  ripetere. Prima di ogni clonazione o funzione nuova si legge il prezzo e lo si dice ad Achille.
- **Voce «Luca» (narratore Luca Ward) clonata su Higgsfield il 13/12**: elemento `fc6a1779-e2cb-4d6c-afe3-a68856a912be`
  (voice_type `element`), da 69 s generati con la voce HeyGen `e4bd8d8a357f41a99502309874733c16` (eleven_v4, chiave API,
  ~1 credito HeyGen; testo in `progetti/risparmio-prova/voci/testo_luca.txt`). Uso autorizzato CISL FP, esteso da Achille
  a Higgsfield il 13/12. Costo letto sul saldo: clonazione 40 crediti, prova da 12,3 s 0,92 (3004,08 → 2963,16).
- I connettori HeyGen (account 1) e Heygen 2 con `create_speech` ora usano **HeyGen Voice**, il TTS proprio di HeyGen:
  è vietato dalla regola sulla voce e non è stato provato. La strada HeyGen per eleven_v4 resta solo la chiave API.
- Il costo di ElevenLabs diretto misurato oggi (~440 al minuto) è meno della metà di quello scritto finora (1.040).

**Esito:** in attesa dell'ascolto alla cieca di Achille.
