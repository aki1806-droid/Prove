#!/usr/bin/env python3
"""Copione di «Un anno al tavolo» (versione del 6 dicembre 2026).
Scrive parte-1.json, parte-2.json, parte-3.json (blocchi: id, testo per la voce, scena)
e voce-N.txt (il testo da dare a ElevenLabs, un blocco per riga)."""
import json, os
QUI = os.path.dirname(os.path.abspath(__file__))
N = 12  # firme dell'anno

def acc(n, giorno, mese, titolo, tipo, sotto, chip=None, timbro="FIRMATO"):
    return {"tipo": "accordo", "passo": n, "giorno": giorno, "mese": mese, "anno": "2026", "titolo": titolo,
            "etichetta": tipo, "sotto": sotto, "chip": chip or [], "timbro": timbro}

P1 = [
("Un anno al tavolo. Dodici firme in undici mesi, all'Azienda Ospedale Università di Padova. A ogni tavolo c'era la Cisl effe pi, con la sua firma. Ecco cosa abbiamo portato a casa. Uno per uno.",
 {"tipo": "copertina", "foto": "immagini/03-trattativa.jpg", "titolo": "Un anno|al tavolo", "sotto": "Gli accordi del comparto · Azienda Ospedale-Università Padova · 2026", "firma": "CISL FP PADOVA ROVIGO"}),
("Da gennaio a novembre: progettualità, risorse regionali, carriera, part time, ferie solidali, lavoro agile, coordinatori, e le regole dello sciopero. Tutti con la firma della Cisl effe pi.",
 {"tipo": "tabellone", "kicker": "GENNAIO – NOVEMBRE 2026", "titolo": "Dodici firme in undici mesi",
  "caselle": [["27 GEN", "Progettualità 2025"], ["10 FEB", "Nuova Pediatria"], ["15 APR", "Progettualità 2026"], ["14 LUG", "Risorse L.R. 26"],
              ["14 LUG", "Integrazione progetti"], ["14 LUG", "Progressioni tra aree"], ["8 SET", "Part time"], ["8 SET", "Ferie solidali"],
              ["25 SET", "Lavoro agile"], ["25 SET", "DEP 2026"], ["18 NOV", "Coordinatori"], ["20 NOV", "Sciopero"]]}),
("In tutto, quasi sei milioni di euro destinati a progetti, welfare e differenziali economici. E altri quattro milioni e duecentottantaseimila euro per il premio di produttività del duemilaventicinque.",
 {"tipo": "numero", "kicker": "IN TUTTO", "numero": "≈ 6 milioni €", "etichetta": "per progetti, welfare e differenziali economici", "nota": "più 4.286.894 € di premio di produttività 2025", "foto": "immagini/27-salvadanaio.jpg"}),
("Primo capitolo: i soldi in busta.",
 {"tipo": "capitolo", "n": "1", "kicker": "CAPITOLO UNO", "titolo": "I soldi in busta", "sotto": "Progetti, notti, reperibilità, quote e welfare", "foto": "immagini/25-cedolino.jpg"}),
("Ventisette gennaio: l'integrazione delle progettualità duemilaventicinque. Trecentocinquemila euro recuperati dai residui dei fondi.",
 acc(1, "27", "GENNAIO", "Integrazione progettualità 2025", "Preintesa", "305.000 € recuperati dai residui dei fondi 2024")),
("Trecento euro ai tecnici di radiologia, per la carenza di organico. Cento euro all'area ambulatoriale. Ottanta euro per ogni uscita del trasporto neonatale. Una quota ai tutor didattici, e un riconoscimento a chi ha cambiato sede.",
 {"tipo": "barre", "kicker": "27 GENNAIO · 305.000 €", "titolo": "Dove vanno i residui", "barre": [
   {"etichetta": "Area ambulatoriale", "valore": 95, "testo": "95.000 €"}, {"etichetta": "Trasferimenti di sede", "valore": 60, "testo": "60.000 €"},
   {"etichetta": "Progetti tecnico-amministrativi", "valore": 50, "testo": "50.000 €"}, {"etichetta": "Tecnici di radiologia", "valore": 35, "testo": "35.000 €"},
   {"etichetta": "Tutor didattici", "valore": 30, "testo": "30.000 €"}, {"etichetta": "Trasporto neonatale", "valore": 20, "testo": "20.000 €"}]}),
("Quindici aprile: le progettualità duemilaventisei. Un milione e centosessantacinquemila euro.",
 acc(2, "15", "APRILE", "Progettualità specifiche 2026", "Preintesa", "1.165.000 € di progetti e il conguaglio della produttività 2025")),
("Cinquecentomila euro per i reparti hub. Quattro euro per ogni giorno di presenza nelle aree ad alta complessità. Due euro e cinquanta nelle degenze vicine alle semintensive.",
 {"tipo": "schede", "kicker": "PROGETTUALITÀ 2026 · REPARTI HUB", "titolo": "Chi lavora dove è più dura", "schede": [
   ["500.000 €", "per i reparti hub"], ["4 €", "al giorno nelle aree ad alta complessità"], ["2,50 €", "al giorno nelle degenze vicine alle semintensive"]]}),
("Gettoni per i rientri improvvisi: settanta euro per infermieri e professionisti sanitari, sessanta per gli operatori socio sanitari. E d'estate, i pacchetti di turni aggiuntivi: fino a centoventi euro per una notte.",
 {"tipo": "schede", "kicker": "PROGETTUALITÀ 2026 · 265.000 €", "titolo": "Gettoni e pacchetti estivi", "foto": "immagini/24-cambio-turno.jpg", "schede": [
   ["70 €", "gettone · infermieri e professionisti sanitari"], ["60 €", "gettone · operatori socio sanitari"], ["120 €", "pacchetto estivo · una notte"]]}),
("I gettoni sono stati usati più del previsto. Così è arrivata una bozza che aggiunge altri trentacinquemila euro. Attenzione: è una bozza, ancora da firmare.",
 {"tipo": "numero", "kicker": "BOZZA DI PREINTESA · DA FIRMARE", "numero": "+35.000 €", "etichetta": "ai gettoni emergenza: da 265.000 a 300.000 €", "nota": "bozza trasmessa dall'Azienda, non ancora firmata", "timbro": "BOZZA"}),
("E poi: trenta euro l'ora per l'assistenza continuativa. Tre euro al giorno ad ausiliari e operatori tecnici nei servizi disagiati. Trecentocinquantamila euro per i progetti del personale tecnico e amministrativo. E il car pooling aziendale.",
 {"tipo": "elenco", "kicker": "PROGETTUALITÀ 2026", "titolo": "E ancora", "voci": ["30 € l'ora · assistenza continuativa H24", "3 € al giorno · ausiliari e OTAA nei servizi disagiati", "350.000 € · progetti del personale tecnico e amministrativo", "Car pooling aziendale"]}),
("Nello stesso accordo, il conguaglio della produttività duemilaventicinque: quattro milioni e duecentottantaseimila euro. Pagati, in un'unica soluzione.",
 {"tipo": "numero", "kicker": "CONGUAGLIO PRODUTTIVITÀ 2025", "numero": "4.286.894 €", "etichetta": "pagati in un'unica soluzione", "nota": "accordo del 15 aprile 2026", "timbro": "PAGATO", "foto": "immagini/27-salvadanaio.jpg"}),
("E un impegno sul tempo: tre settimane di ferie d'estate, di cui almeno due consecutive. Anche per chi lavora su sei giorni.",
 {"tipo": "numero", "kicker": "FERIE D'ESTATE · IMPEGNO DELL'AZIENDA", "numero": "3 settimane", "etichetta": "garantite, di cui almeno due consecutive", "nota": "anche con l'orario su sei giorni", "foto": "immagini/26-calendario-ferie.jpg"}),
("Quattordici luglio: le risorse regionali della legge ventisei. Oltre tre milioni di euro di riferimento per il duemilaventisei.",
 acc(3, "14", "LUGLIO", "Legge regionale 26 · risorse 2026", "Preintesa", "oltre 3 milioni di euro di riferimento per il 2026")),
("Notti e reperibilità valgono cinquanta centesimi in più l'ora. Così un turno di reperibilità di dodici ore passa da ventuno euro e sessanta a ventisette euro e sessanta.",
 {"tipo": "confronto", "kicker": "NOTTI E PRONTA DISPONIBILITÀ · +0,50 € L'ORA", "titolo": "Dodici ore di reperibilità", "foto": "immagini/23-oss-notte.jpg",
  "sinistra": {"etichetta": "Prima", "valore": "21,60 €", "nota": "1,80 € l'ora"}, "destra": {"etichetta": "Adesso", "valore": "27,60 €", "nota": "1,80 € + 0,50 € l'ora"}}),
("Nelle degenze arriva una quota fino a seicentocinquanta euro l'anno. Fino a quattrocento nelle terapie intensive, in piastra ostetrica, e dove c'è già un'altra indennità.",
 {"tipo": "schede", "kicker": "L.R. 26 · QUOTE PER LE AREE PIÙ COMPLESSE", "titolo": "Una quota ogni anno", "schede": [
   ["650 €", "fino a, l'anno · degenze mediche, chirurgiche e pediatriche"], ["400 €", "fino a, l'anno · terapie intensive, piastra ostetrica, degenze con altra indennità"]]}),
("E trecentocinquanta euro di welfare. Per sanitari e sociosanitari li prevede la Regione. Al tavolo li abbiamo ottenuti anche per il personale tecnico, amministrativo e professionale: duecentotrentamila euro in più. E il buono duemilaventisei arriva su una nuova piattaforma: DoubleYou.",
 {"tipo": "confronto", "kicker": "WELFARE IN BUONI ACQUISTO", "titolo": "350 € a testa", "foto": "immagini/05-spesa.jpg",
  "sinistra": {"etichetta": "La Regione", "valore": "350 €", "nota": "a sanitari e sociosanitari"}, "destra": {"etichetta": "Ottenuto al tavolo", "valore": "350 € anche ai PTA", "nota": "230.000 € in più · buono 2026 su DoubleYou"}, "neutro": True}),
("Lo stesso giorno, l'integrazione delle progettualità: altri quattrocentomila euro.",
 acc(4, "14", "LUGLIO", "Progettualità 2026 · integrazione", "Preintesa", "altri 400.000 € di progetti")),
("Cinquecento euro ai coordinatori. Trecento ai tecnici sanitari. Cinquanta centesimi in più l'ora su notti e reperibilità anche per il ruolo tecnico. E la quota della radiologia in pronto soccorso sale da quattro a sette euro al giorno.",
 {"tipo": "schede", "kicker": "14 LUGLIO · INTEGRAZIONE", "titolo": "Chi ci guadagna", "schede": [
   ["500 €", "ai coordinatori, per il 2026"], ["300 €", "ai tecnici sanitari, per il 2026"], ["+0,50 €", "l'ora su notti e reperibilità anche al ruolo tecnico"], ["4 → 7 €", "al giorno · Radiologia in Pronto Soccorso"]]}),
("Chi è stato trasferito nella nuova Pediatria riceve quattrocento euro se è coordinatore, trecento o duecento tutti gli altri. E duecento euro vanno anche alla dialisi.",
 {"tipo": "schede", "kicker": "14 LUGLIO · INTEGRAZIONE", "titolo": "Chi ha cambiato sede", "schede": [
   ["400 €", "coordinatori trasferiti"], ["300 · 200 €", "tutti gli altri"], ["200 €", "dialisi"]]}),
]

P2 = [
("Secondo capitolo: la carriera.",
 {"tipo": "capitolo", "n": "2", "kicker": "CAPITOLO DUE", "titolo": "La carriera", "sotto": "Differenziali economici, progressioni, coordinatori", "foto": "immagini/04-coordinatrice.jpg"}),
("Venticinque settembre: i differenziali economici duemilaventisei. Seicentoventimila euro, con decorrenza dal primo gennaio.",
 acc(5, "25", "SETTEMBRE", "Differenziali economici (DEP) 2026", "Preintesa", "620.000 € · decorrenza 1° gennaio 2026")),
("Con i seicentoventimila euro del duemilaventisei e gli ottocentoventimila del duemilaventicinque, la Cisl ha portato ai differenziali economici oltre un milione e quattrocentomila euro in due anni.",
 {"tipo": "numero", "kicker": "DIFFERENZIALI ECONOMICI · DUE ANNI", "numero": "1.440.000 €", "etichetta": "ai DEP, grazie alla firma della CISL", "nota": "DEP 2025: 820.000 € + DEP 2026: 620.000 €"}),
("Partecipi d'ufficio, senza domanda, se hai almeno tre anni di anzianità e nessuna progressione dal duemilaventitré. La valutazione vale sessanta punti, l'esperienza quaranta. E il dieci per cento delle risorse va prima a chi aspetta da almeno dieci anni senza nessuna progressione.",
 {"tipo": "schede", "kicker": "DEP 2026 · COME SI CONQUISTA", "titolo": "D'ufficio, senza domanda", "schede": [
   ["60", "punti · valutazione 2023-2025"], ["40", "punti · esperienza professionale"], ["10%", "riservato a chi aspetta da almeno 10 anni"]]}),
("Quattordici luglio: il nuovo regolamento per passare all'area superiore. Venti posti nei profili tecnici e amministrativi, dieci per i collaboratori amministrativi. Con una selezione interna.",
 acc(6, "14", "LUGLIO", "Progressioni tra aree", "Regolamento", "20 posti nei profili tecnici e amministrativi · selezione interna")),
("E diciotto novembre: i coordinatori. Ad aprile l'Azienda proponeva cinquecento euro a quarantacinque di loro. Abbiamo firmato mille euro in più all'anno, per tutti e centosei.",
 acc(7, "18", "NOVEMBRE", "Coordinatori · nuova fascia economica", "Preintesa", "+1.000 € l'anno a tutti gli incarichi di coordinamento, dal 2027", ["NOVITÀ"])),
("Dal primo gennaio duemilaventisette, la fascia tre passa da settemila a ottomila euro. La fascia quattro, da ottomila a novemila. Da ventiduemila e cinquecento euro, a centoseimila. Diventa efficace con il parere del Collegio sindacale.",
 {"tipo": "confronto", "kicker": "COORDINATORI · DA APRILE A NOVEMBRE", "titolo": "Da 22.500 € a 106.000 €", "foto": "immagini/04-coordinatrice.jpg",
  "sinistra": {"etichetta": "Aprile · proposta dell'Azienda", "valore": "500 €", "nota": "solo a 45 coordinatori"}, "destra": {"etichetta": "18 novembre · firmato", "valore": "+1.000 €", "nota": "a tutti e 106 · 7.000 → 8.000 e 8.000 → 9.000"}}),
("Terzo capitolo: il tempo e la famiglia.",
 {"tipo": "capitolo", "n": "3", "kicker": "CAPITOLO TRE", "titolo": "Il tempo e la famiglia", "sotto": "Part time, ferie solidali, lavoro agile", "foto": "immagini/26-calendario-ferie.jpg"}),
("Otto settembre: il part time. Centotrentacinque posti a bando per quattro anni: settantasei per gli infermieri, diciannove per gli operatori socio sanitari. E l'impegno ad aggiungerne circa venti ogni anno. Bando entro la fine dell'anno, graduatorie entro marzo duemilaventisette.",
 acc(8, "8", "SETTEMBRE", "Part time · 135 posti", "Accordo", "per 4 anni · 76 infermieri, 19 operatori socio sanitari · circa 20 in più ogni anno")),
("Lo stesso giorno, le ferie solidali. Puoi donarle a un collega che assiste un figlio minore, e ora anche un genitore, un figlio maggiorenne o il coniuge. Fino a trenta giorni per ogni richiesta, nel totale anonimato.",
 acc(9, "8", "SETTEMBRE", "Ferie e riposi solidali", "Accordo", "estese a genitori, figli maggiorenni e coniuge · fino a 30 giorni, in anonimato")),
("Venticinque settembre: il nuovo regolamento del lavoro agile. Fino a otto giornate al mese, con la precedenza a chi ha figli fino a dodici anni, a chi ha una disabilità grave e a chi assiste un familiare. E il diritto alla disconnessione, dalle venti alle otto.",
 acc(10, "25", "SETTEMBRE", "Regolamento lavoro agile", "Regolamento", "fino a 8 giornate al mese · priorità a chi assiste · disconnessione dalle 20 alle 8")),
("E per la nuova Pediatria, una dichiarazione congiunta: le richieste di trasferimento non accolte saranno riviste con priorità.",
 acc(11, "10", "FEBBRAIO", "Nuova Pediatria", "Dichiarazione congiunta", "le richieste di trasferimento non accolte saranno riviste con priorità")),
("Quarto capitolo: le regole.",
 {"tipo": "capitolo", "n": "4", "kicker": "CAPITOLO QUATTRO", "titolo": "Le regole", "sotto": "Sciopero e servizi essenziali", "foto": "immagini/01-assemblea.jpg"}),
("Venti novembre: l'accordo sui servizi minimi in caso di sciopero. Le regole di prima erano del duemila. Ventisei anni fa.",
 acc(12, "20", "NOVEMBRE", "Sciopero e servizi essenziali", "Accordo integrativo", "sostituisce le regole aziendali del 20 aprile 2000", ["NOVITÀ"])),
("Adesso chi è comandato lo sa almeno cinque giorni prima. Può farsi sostituire da un collega, fino a settantadue ore prima. E l'Azienda non può sostituire chi sciopera, né cambiare i carichi di lavoro per svuotare lo sciopero.",
 {"tipo": "schede", "kicker": "20 NOVEMBRE · LE REGOLE NUOVE", "titolo": "Il diritto di sciopero, scritto bene", "schede": [
   ["5 giorni", "prima: chi è comandato lo sa"], ["72 ore", "prima: puoi farti sostituire da un collega"], ["2 divieti", "per l'Azienda: niente sostituti, niente carichi cambiati"]]}),
]

P3 = [
("Quinto capitolo: oltre gli accordi aziendali. Le vertenze, e le campagne.",
 {"tipo": "capitolo", "n": "5", "kicker": "CAPITOLO CINQUE", "titolo": "Oltre gli accordi", "sotto": "Pronto Soccorso, sentenze, vertenze e campagne", "foto": "immagini/06-tribunale.jpg"}),
("In Regione, al tavolo sull'indennità di pronto soccorso, c'erano solo i sindacati che hanno firmato il contratto nazionale. La Cisl effe pi ha firmato. Oltre quarantaquattro milioni di euro, dal duemilaventitré al duemilaventisei, per tutto il personale dei pronto soccorso del Veneto.",
 {"tipo": "numero", "kicker": "INDENNITÀ DI PRONTO SOCCORSO · VENETO", "numero": "44 milioni €", "etichetta": "oltre, dal 2023 al 2026, per i Pronto Soccorso del Veneto", "nota": "al tavolo regionale: solo chi ha firmato il contratto nazionale"}),
("Un acconto ogni mese: trecentoquaranta euro per il ruolo sanitario, duecentocinquanta per il ruolo tecnico e gli operatori socio sanitari, centoquaranta per gli amministrativi.",
 {"tipo": "schede", "kicker": "INDENNITÀ DI PRONTO SOCCORSO", "titolo": "L'acconto ogni mese", "schede": [
   ["340 €", "ruolo sanitario"], ["250 €", "ruolo tecnico e operatori socio sanitari"], ["140 €", "personale amministrativo"]]}),
("Ma sugli arretrati le trattenute erano troppo alte. Lo abbiamo contestato. Il nove giugno abbiamo chiesto la tassazione separata. Il due settembre, il ricalcolo e la restituzione.",
 {"tipo": "elenco", "kicker": "ARRETRATI DI PRONTO SOCCORSO · LA TASSAZIONE", "titolo": "Le trattenute vanno ricalcolate", "voci": ["Aprile 2026 · arretrati tassati come stipendio dell'anno", "9 giugno · chiesta la tassazione separata", "2 settembre · chiesti ricalcolo e restituzione"]}),
("E il due dicembre è arrivata la risposta: l'Agenzia delle Entrate conferma la tassazione separata. Il ricalcolo arriva con la busta di dicembre. Te l'avevamo detto.",
 {"tipo": "numero", "kicker": "2 DICEMBRE 2026 · COMUNICAZIONE DELL'AZIENDA", "numero": "Tassazione separata", "etichetta": "confermata dall'Agenzia delle Entrate", "nota": "ricalcolo automatico nel conguaglio di dicembre 2026", "timbro": "CONFERMATO", "piccolo": True}),
("Festivi infrasettimanali. Il quattordici maggio il Tribunale di Padova ci ha dato ragione. Riconosciuto il compenso per trentaquattro giornate, con gli arretrati e gli interessi legali: oltre tremila euro.",
 {"tipo": "numero", "kicker": "TRIBUNALE DI PADOVA · SENTENZA DEL 14 MAGGIO 2026", "numero": "34", "etichetta": "giornate festive infrasettimanali riconosciute", "nota": "arretrati e interessi legali: oltre 3.000 €", "timbro": "VINTA", "foto": "immagini/06-tribunale.jpg"}),
("Ora la vertenza è collettiva. Chi ha lavorato nei festivi infrasettimanali può verificare la sua posizione e chiedere gli arretrati degli ultimi cinque anni. Ogni mese che passa può essere un pezzo di diritto perso.",
 {"tipo": "frase", "frase": "Ogni mese che passa può essere un pezzo di diritto perso.", "fonte": "Festivi infrasettimanali · ora la vertenza è collettiva"}),
("E sui turni, due nuove battaglie. L'indennità di turno anche durante le ferie: dopo una sentenza della Cassazione, la causa è partita in Azienda. E il buono pasto ai turnisti, quando il turno supera le sei ore e la pausa non si può fare davvero.",
 {"tipo": "schede", "kicker": "CHI LAVORA SU TURNI", "titolo": "Due nuove battaglie", "foto": "immagini/21-pasto-corridoio.jpg", "schede": [
   ["Turno in ferie", "indennità anche durante le ferie · Cassazione 25528/2025 · in causa"], ["Buono pasto", "oltre le sei ore, senza mensa · sentenza attesa"]]}),
("Chi cura conta: la campagna di ascolto in Azienda, con il questionario, i banchetti e le assemblee nei reparti. E basta violenza: aggressioni, minacce e insulti contro chi cura sono inaccettabili, anche quando colpiscono il personale amministrativo.",
 {"tipo": "schede", "kicker": "LE CAMPAGNE", "titolo": "Ascolto e rispetto", "foto": "immagini/12-corridoio-insieme.jpg", "schede": [
   ["Chi cura, conta", "questionario, banchetti, assemblee nei reparti"], ["Basta violenza", "aggressioni, minacce e insulti sono inaccettabili"]]}),
("E non solo vertenze. Giornate di formazione contro la violenza e per la valorizzazione delle donne. E il ventiquattro novembre, al Patronato dell'Arcella, Sentirsi per sentire: l'ascolto di sé come antidoto alla violenza.",
 {"tipo": "elenco", "kicker": "NON SOLO VERTENZE", "titolo": "Formazione e valore delle donne", "voci": ["Oltre il silenzio", "Non solo oggi, ma ogni giorno", "Sentirsi per sentire · 24 novembre 2026"]}),
("Sesto capitolo: la partita ancora aperta. Quattro tavoli che non lasciamo cadere.",
 {"tipo": "capitolo", "n": "6", "kicker": "CAPITOLO SEI", "titolo": "La partita aperta", "sotto": "Quattro tavoli che non lasciamo cadere", "foto": "immagini/08-postazione-vuota.jpg"}),
("Primo: il regolamento degli incentivi per le funzioni tecniche. Lo chiediamo da gennaio duemilaventicinque. A luglio abbiamo consegnato una proposta completa: incarichi formalizzati prima, criteri oggettivi, pagamenti in tempi certi. Così com'è, la bozza dell'Azienda non la firmiamo.",
 {"tipo": "elenco", "kicker": "PARTITA APERTA 1 · FUNZIONI TECNICHE", "titolo": "Il regolamento degli incentivi", "timbro": "NON FIRMIAMO", "voci": ["Incarichi formalizzati prima", "Criteri oggettivi", "Pagamenti in tempi certi"]}),
("Secondo: il personale. Il piano dei fabbisogni dell'Azienda è identico fino al duemilaventinove: per il comparto, nessuna crescita. E le prestazioni aggiuntive scendono. Noi chiediamo un piano straordinario di assunzioni.",
 {"tipo": "numero", "kicker": "PARTITA APERTA 2 · IL PERSONALE", "numero": "2029", "etichetta": "fino ad allora il piano dei fabbisogni del comparto non cresce", "nota": "4.880,6 unità a tempo pieno nel 2026, 2027, 2028 e 2029", "foto": "immagini/08-postazione-vuota.jpg"}),
("Terzo: l'Oncoematologia pediatrica. Per il personale, il secondo trasferimento in pochi mesi, senza alcuna responsabilità. Abbiamo chiesto supporto, turni e riposi rispettati, e un riconoscimento economico. La disponibilità di chi lavora non è una risorsa gratuita e illimitata.",
 {"tipo": "frase", "frase": "La disponibilità di chi lavora non è una risorsa gratuita e illimitata.", "fonte": "Partita aperta 3 · Oncoematologia pediatrica"}),
("Quarto: gli incarichi professionali. I bandi per i tutor erano promessi entro novembre: li stiamo seguendo. E serve un impegno scritto per il duemilaventisette, per riconoscere le competenze avanzate di chi lavora in Azienda.",
 {"tipo": "elenco", "kicker": "PARTITA APERTA 4 · INCARICHI PROFESSIONALI", "titolo": "Un impegno per il 2027", "voci": ["Bandi dei tutor: promessi entro novembre", "La quota tutor non sostituisce l'incarico", "Nuovi incarichi per le competenze avanzate"]}),
("E restano da chiudere: il contratto nazionale, firmato come ipotesi e in attesa della firma definitiva. Il regolamento unico del part time. Le risorse regionali del duemilaventisette. La banca delle ferie solidali.",
 {"tipo": "elenco", "kicker": "DA FAR RISPETTARE", "titolo": "E ancora da chiudere", "voci": ["Contratto nazionale: firma definitiva", "Regolamento unico del part time", "Risorse regionali L.R. 26 per il 2027", "Banca aziendale delle ferie solidali"]}),
("Una cosa va detta chiaramente. Chi non ha firmato il contratto nazionale non era seduto al tavolo delle risorse. Nessuno degli accordi economici che hai visto porta la sua firma. Adesso qualcuno vorrebbe pontificare.",
 {"tipo": "frase", "frase": "Chi non ha firmato il contratto nazionale non era seduto al tavolo delle risorse.", "foto": "immagini/03-trattativa.jpg"}),
("Noi portiamo fatti. Ogni cifra che hai visto è scritta in un accordo firmato dalla Cisl, o in una sentenza che abbiamo vinto. Loro?",
 {"tipo": "finale", "frase": "Noi portiamo fatti.|Loro?", "sotto": "Ogni cifra è scritta in un accordo firmato dalla CISL o in una sentenza.", "foto": "immagini/03-trattativa.jpg"}),
("Cisl effe pi Padova Rovigo. Per qualsiasi dubbio sul tuo caso, contatta il tuo delegato. Più siamo, più contiamo.",
 {"tipo": "chiusura", "frase": "Più siamo, più contiamo.", "azione": "CISL FP Padova Rovigo · Azienda Ospedale-Università Padova"}),
]

k = 0
for n, P in enumerate((P1, P2, P3), 1):
    bl = []
    for t, s in P:
        k += 1
        bl.append({"id": "s%02d" % k, "testo": t, "scena": s})
    json.dump(bl, open(os.path.join(QUI, f"parte-{n}.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(QUI, f"voce-{n}.txt"), "w").write("\n\n".join(t for t, _ in P))
    print(n, len(P), "blocchi", sum(len(t) for t, _ in P), "caratteri")
