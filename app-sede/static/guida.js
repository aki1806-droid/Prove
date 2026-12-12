// Guida interattiva: il punto di domanda spiega la pagina in cui sei, «Fammi vedere» ti accompagna passo passo
// illuminando i comandi veri, e la pagina «Guida» raccoglie tutto. Testi e giri sono dati: un oggetto per vista.
"use strict";
(() => {
  const {$, $$, esc, api, io, avviso} = App;
  App.icone.guida = "M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18zM9.6 9.3a2.5 2.5 0 1 1 3.6 2.2c-.8.5-1.2 1-1.2 1.9M12 16.6v.4";
  const RUOLO = io.team ? "team" : io.esterno ? "esterno" : "socio", ADMIN = io.ruolo === "admin";
  const FERMO = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)");
  const fermo = () => !!(FERMO && FERMO.matches);
  const stretto = () => window.innerWidth <= 640;
  const norm = s => String(s || "").toLowerCase().normalize("NFD").replace(/[̀-ͯ]/g, "");
  const MAC = /Mac|iPhone|iPad/.test(navigator.platform || ""), TASTO = MAC ? "⌘K" : "Ctrl+K";

  // ================================================================ I DATI
  // a: a cosa serve la pagina. come: i passi «come si fa», per chi guarda (team, socio, esterno; l'esterno usa quelli del
  // socio se non ne ha di suoi). giro: i passi del giro guidato. Un passo: el (selettore dell'elemento vero; il primo che
  // si vede), t (titolo), x (testo), apri (selettore da premere prima, per entrare in una pagina interna), vai ([vista, par]),
  // menu (il bersaglio sta nel menu laterale). Se il bersaglio non c'è, il passo si salta da solo.
  const G = {
    cruscotto: {
      a: "È la prima pagina del team: dice che cosa c’è da guardare oggi e come sta andando ogni sezione della sede.",
      come: {team: ["Guarda i bottoni gialli in alto: sono le cose che aspettano te. Toccane uno per andarci.", "Scorri «La situazione»: ogni riquadro riassume una sezione. Toccalo per aprirla.",
        "In fondo, «Ultimi movimenti» elenca quello che è appena successo: registrazioni, iscrizioni ai corsi, voti, presenze.", "Se la sede è appena nata, segui i passi di «Per cominciare», uno alla volta."]},
      giro: {team: [
        {el: ".eroe", t: "Il punto della giornata", x: "Qui trovi il saluto e, quando serve, le cose da guardare oggi. Se è tutto in ordine, te lo dice."},
        {el: ".eroe-n .b", t: "Le cose che aspettano te", x: "Ogni bottone giallo è qualcosa da fare: una segnalazione, un’attività scaduta. Un tocco e ci sei."},
        {el: ".passi", t: "Per cominciare", x: "Finché la sede è nuova, questi passi ti dicono da dove partire. Spariscono quando la piattaforma è in uso."},
        {el: ".sezioni", t: "La situazione, sezione per sezione", x: "Un riquadro per ogni sezione, con i suoi numeri. In rosso quelli che chiedono attenzione."},
        {el: ".sez[data-vista]", t: "Un tocco per entrare", x: "Tocca un riquadro per aprire la sezione a cui si riferisce."},
        {el: "#m > .card", t: "Ultimi movimenti", x: "La cronaca della sede: chi si è registrato, chi ha finito un corso, chi ha votato."}]}},
    casa: {
      a: "È la pagina d’ingresso dei soci: gli annunci in evidenza, gli ultimi post dei colleghi e le scorciatoie verso le aree.",
      come: {team: ["Questa è la pagina che i soci vedono appena entrano: guardala per sapere che cosa trovano.", "Per mettere un annuncio «In evidenza», apri il post nella Community e scegli «Fissa in alto».", "Le scorciatoie in alto compaiono da sole per le aree che esistono."],
        socio: ["Leggi «In evidenza»: sono le comunicazioni importanti della sede.", "Tocca una scorciatoia per andare ai corsi, ai sondaggi o alle assemblee.", "In «Ultimi post» trovi quello che scrivono i colleghi: tocca un post per leggerlo e rispondere."],
        esterno: ["Leggi «In evidenza»: sono le comunicazioni che la sede ha scelto per te.", "Tocca una scorciatoia per andare alle aree aperte al tuo profilo.", "Tocca un post per leggerlo tutto e commentare."]},
      giro: {tutti: [
        {el: "#m h1", t: "La tua pagina d’ingresso", x: io.team ? "I soci entrano da qui. Tu la vedi come la vedono loro." : "Ogni volta che entri parti da qui."},
        {el: "#m .griglia, #m [data-vai]", t: "Scorciatoie", x: "Le aree più usate, a un tocco di distanza."},
        {el: '[aria-labelledby="casa_ev"]', t: "In evidenza", x: io.team ? "Qui compaiono i post che fissi in alto nella Community: usali per gli annunci che tutti devono vedere." : "Gli annunci importanti della sede: leggili per primi."},
        {el: '[aria-labelledby="casa_ul"]', t: "Ultimi post", x: "Le ultime cose scritte nella community. Tocca un post per aprirlo."}]}},
    contatti: {
      a: "È la rubrica della sede: tutte le persone che conosci, iscritte e non, ognuna con la sua storia, le note e le cose da fare.",
      come: {team: ["Per aggiungere una persona premi «+ Nuovo contatto» e scrivi almeno il nome.", "Per portare dentro un elenco che hai in Excel salvalo come CSV e premi «Importa».", "Scrivi nella casella di ricerca un pezzo di nome, mail, telefono o matricola.",
        "Filtra per stato (Contatto, Interessato, Iscritto…), per etichetta o per unità operativa.", "Tocca una riga per aprire la scheda: dati, note, cronologia, etichette e attività.", "Spunta più persone per dare a tutte la stessa etichetta in un colpo solo."]},
      giro: {team: [
        {el: "#ct_q", t: "Cerca una persona", x: "Basta un pezzo di nome, di mail, di telefono o la matricola. L’elenco si aggiorna mentre scrivi."},
        {el: "#ct_stati", t: "Elenchi salvati", x: "Ogni scheda è un elenco con i suoi filtri e le sue colonne. Con il + ne salvi uno nuovo."},
        {el: "#ct_et", t: "Filtri", x: "Qui costruisci le condizioni: stato, etichette, reparto, date e i campi che hai aggiunto tu."},
        {el: "#ct_ris tr", t: "Una riga, una persona", x: "Tocca il nome per aprire la scheda. Con la casella a sinistra ne scegli più d’una per etichettarle insieme."},
        {el: "#ct_nuovo, #v_nuovo", t: "Aggiungi un contatto", x: "Serve solo il nome: il resto lo completi quando vuoi."},
        {el: "#ct_imp, #v_imp", t: "Importa da Excel", x: "Carichi un file CSV, controlli l’anteprima e confermi. I doppioni vengono riconosciuti dalla mail."},
        {el: "#ct_esp", t: "Esporta", x: "Scarica l’elenco che stai guardando, con i filtri applicati."}]}},
    percorso: {
      a: "Mostra le persone in colonne, dal primo contatto all’iscrizione: vedi a colpo d’occhio chi è a che punto.",
      come: {team: ["Ogni colonna è uno stato: Contatto, Interessato, Iscritto, Ex iscritto.", "Per spostare una persona trascina la sua scheda in un’altra colonna, oppure usa «Sposta in».", "Tocca il nome per aprire la scheda completa.", "Usa la ricerca per trovare una persona in mezzo alle colonne."]},
      giro: {team: [
        {el: "#pc .colonne", t: "Le colonne del percorso", x: "Da sinistra a destra: chi hai appena conosciuto, chi è interessato, chi si è iscritto."},
        {el: "#pc .col", t: "Una colonna, uno stato", x: "In alto il nome dello stato e quante persone ci sono."},
        {el: "#pc .scheda", t: "Sposta una persona", x: "Trascina la scheda nella colonna giusta, oppure usa «Sposta in» sulla scheda. Il cambio finisce nella cronologia."},
        {el: "#pc_q", t: "Cerca nel percorso", x: "Scrivi un nome per vedere solo quella persona."}]}},
    attivita: {
      a: "Sono le cose da fare del team: che cosa, chi la fa, entro quando e per quale persona.",
      come: {team: ["Scrivi che cosa c’è da fare e premi «Aggiungi».", "Con «Con un contatto…» colleghi l’attività a una persona, dai una scadenza e la assegni a un collega.", "Quando è fatta, spunta la casella: finisce nella cronologia del contatto.", "Passa da «Mie» a «Di tutto il team» o «Scadute» con le linguette."]},
      giro: {team: [
        {el: "#at_f", t: "Aggiungi un’attività", x: "Scrivi che cosa c’è da fare e premi «Aggiungi»: nasce assegnata a te."},
        {el: "#at_piu", t: "Con più dettagli", x: "Da qui scegli la persona a cui si riferisce, la scadenza e il collega che se ne occupa."},
        {el: "#at_s", t: "Mie, di tutti, scadute", x: "Le linguette cambiano quali attività vedi. Il numero dice quante sono."},
        {el: "#at_l > *", t: "Spunta quando è fatta", x: "La casella a sinistra chiude l’attività. «Modifica» serve per cambiarla o eliminarla."},
        {el: "#at_fl", t: "Rivedi quelle fatte", x: "Con questa spunta ricompaiono anche le attività già completate."}]}},
    corsi: {
      a: io.team ? "Qui prepari i corsi della sede: moduli, lezioni con video e dispense, quiz e certificato. I soci vedono solo quelli pubblicati."
        : "Sono le lezioni della sede, da seguire quando vuoi: video, dispense e quiz. Riprendi sempre da dove eri rimasto.",
      come: {team: ["Premi «Nuovo corso» e dagli un titolo: nasce in bozza, i soci non lo vedono.", "Dentro il corso aggiungi moduli e lezioni; in ogni lezione metti testo, video, PDF.", "Se vuoi, aggiungi un quiz alla fine: decidi tu la soglia per superarlo.",
        "Quando è pronto premi «Pubblica». Con «Vedi come un socio» controlli prima il risultato.", "In «Iscritti e andamento» vedi chi segue, chi ha finito e dove le persone si fermano."],
        socio: ["Scegli un corso dal «Catalogo» e tocca la sua scheda.", "Premi «Iscriviti e inizia»: le lezioni si aprono una dopo l’altra.", "Alla fine di ogni lezione premi «Segna come completata».", "Se c’è un quiz, puoi rifarlo quando vuoi.", "Finito il corso, scarichi il certificato dalla pagina del corso."]},
      giro: {team: [
        {el: "#cz_nuovo, #cz_nuovo2", t: "Crea un corso", x: "Basta un titolo. Il corso nasce in bozza: lo vedi solo tu e il team."},
        {el: ".cz-carta", t: "Un corso", x: "La scheda dice se è pubblicato o in bozza, quante lezioni ha e quanti sono iscritti."},
        {el: '.cz-carta [data-vai$="/andamento"]', t: "Come sta andando", x: "Chi è iscritto, chi ha finito e in quale lezione le persone si fermano."},
        {apri: ".cz-carta", el: "#cz_s", t: "La struttura del corso", x: "Moduli e lezioni, nell’ordine in cui i soci li seguono. Le frecce cambiano l’ordine, «Modifica» apre la lezione."},
        {el: "[data-nl]", t: "Aggiungi una lezione", x: "Ogni lezione può avere testo, un video (YouTube, Vimeo o un file), PDF da scaricare e un quiz."},
        {el: '[data-vai$="/anteprima"]', t: "Guarda con gli occhi di un socio", x: "Prima di pubblicare, controlla come si vede."},
        {el: "#cz_pub", t: "Pubblica", x: "Finché è una bozza i soci non vedono niente. Con questo bottone il corso entra nel catalogo, o torna in bozza."},
        {el: "#cz_imp", t: "Impostazioni del corso", x: "Titolo, copertina, certificato, lezioni in ordine obbligato e chi può iscriversi."}],
        socio: [
        {el: "#m .schede", t: "Catalogo e i tuoi corsi", x: "Nel catalogo trovi tutti i corsi aperti a te. In «I miei corsi» quelli a cui sei iscritto."},
        {el: ".cz-carta", t: "Un corso", x: "La scheda dice quante lezioni ha, quanto dura e a che punto sei."},
        {el: ".cz-carta .b", t: "Inizia o riprendi", x: "Un tocco e sei alla prossima lezione da fare."},
        {apri: ".cz-carta", el: ".cz-eroe", t: "La pagina del corso", x: "Qui ti iscrivi, riprendi e, quando hai finito, scarichi il certificato."},
        {el: ".cz-riga", t: "Il programma", x: "Le lezioni una per una. Quelle già fatte hanno il segno di spunta."}]}},
    community: {
      a: io.team ? "È lo spazio dove la sede e i soci si parlano: annunci, domande, notizie dai reparti. Tu apri gli spazi e tieni d’occhio le segnalazioni."
        : "È lo spazio per parlarsi tra colleghi: domande, notizie dai reparti, avvisi della sede. Degli altri vedi solo il nome.",
      come: {team: ["Con «Gestisci gli spazi» crei le stanze a tema: per esempio «Annunci» (scrive solo il team) e «Bacheca».", "Scrivi nel riquadro in alto, aggiungi una foto se serve e premi «Pubblica».", "Per mettere un post in evidenza sulla Casa dei soci premi «Fissa in alto».",
        "Se un socio segnala un contenuto, il bottone «Segnalazioni» diventa giallo: aprilo e decidi se archiviare o eliminare.", "Puoi eliminare qualunque post o commento che non va."],
        socio: ["Scegli uno spazio con le linguette in alto, oppure resta su «Tutti».", "Scrivi nel riquadro, aggiungi una foto se vuoi e premi «Pubblica».", "Sotto ogni post puoi mettere «Mi piace» e commentare.", "I tuoi post e commenti li puoi modificare o eliminare.", "Se qualcosa è offensivo o fuori luogo premi «Segnala»: lo guarda il team."]},
      giro: {team: [
        {el: '#m .schede[role="tablist"]', t: "Gli spazi", x: "Ogni linguetta è una stanza a tema. «Tutti» mostra i post di ogni spazio."},
        {el: "#cm_nuovo", t: "Scrivi un post", x: "Testo, una foto se serve, e «Pubblica». Se sei su «Tutti» scegli prima lo spazio."},
        {el: "#cm_lista [data-post]", t: "Un post", x: "Chi l’ha scritto, in quale spazio e quando. Sotto ci sono i «Mi piace» e i commenti."},
        {el: '#cm_lista [data-fa="fissa"]', t: "Fissa in alto", x: "Un post fissato resta in cima e compare «In evidenza» sulla Casa dei soci: è il modo per fare un annuncio."},
        {el: "#cm_spazi", t: "Gestisci gli spazi", x: "Crea, rinomina o elimina gli spazi. Puoi decidere che in uno spazio pubblichi solo il team."},
        {el: "#cm_cons", t: "Parti con due spazi pronti", x: "Un clic crea «Annunci» e «Bacheca»: è il modo più rapido per cominciare."},
        {el: "#cm_segn", t: "Segnalazioni", x: "Quando un socio segnala un post o un commento lo trovi qui. Il bottone diventa giallo se ce ne sono."}],
        socio: [
        {el: '#m .schede[role="tablist"]', t: "Gli spazi", x: "Ogni linguetta è una stanza a tema. «Tutti» mostra i post di ogni spazio."},
        {el: "#cm_nuovo", t: "Scrivi un post", x: "Una domanda, una notizia dal reparto: scrivi e premi «Pubblica»."},
        {el: "#cm_lista [data-post]", t: "Un post", x: "Chi l’ha scritto, dove e quando. Dei colleghi vedi solo il nome."},
        {el: '#cm_lista [data-fa="commenti"]', t: "Rispondi", x: "Apri i commenti e scrivi la tua risposta. Con «Mi piace» fai sapere che hai letto."},
        {el: '#cm_lista [data-fa="segnala"]', t: "Segnala al team", x: "Se un contenuto è offensivo o contiene dati personali, segnalalo: chi l’ha scritto non viene avvisato."}]}},
    sondaggi: {
      a: io.team ? "Qui chiedi il parere dei soci: prepari le domande, apri il sondaggio e leggi i risultati mentre arrivano."
        : "La sede chiede il tuo parere. Si vota una volta sola per sondaggio e bastano pochi minuti.",
      come: {team: ["Premi «Nuovo sondaggio», scrivi titolo e domande (scelta singola, multipla, scala o testo libero).", "Decidi se è anonimo e se chi vota vede i risultati.", "Resta una bozza finché non premi «Apri ai soci».", "Mentre è aperto vedi partecipazione e risposte in diretta.", "Quando basta premi «Chiudi il sondaggio»; i risultati si scaricano in CSV."],
        socio: ["In «Da votare» trovi i sondaggi aperti: premi «Rispondi».", "Rispondi alle domande e premi «Invia le risposte».", "Si vota una volta sola: controlla prima di inviare.", "Se il sondaggio è anonimo, nessuno può collegare le risposte a te."]},
      giro: {team: [
        {el: "#sn_nuovo", t: "Nuovo sondaggio", x: "Titolo, domande, scadenza. Nasce in bozza: i soci non vedono niente finché non lo apri."},
        {el: "#m .griglia .card", t: "Un sondaggio", x: "Lo stato (bozza, aperto, chiuso), quanti hanno votato e quando chiude."},
        {apri: "#m .griglia [data-apri]", el: '#m [data-fa="apri"], #m [data-fa="chiudi"], #m [data-fa="riapri"]', t: "Apri e chiudi", x: "Da qui apri il sondaggio ai soci e lo chiudi quando hai raccolto abbastanza risposte."},
        {el: '#m [data-fa="duplica"]', t: "Duplica", x: "Per rifare lo stesso sondaggio più avanti senza riscrivere le domande."},
        {el: "#m .card", t: "Anteprima e risultati", x: "Finché è una bozza vedi l’anteprima. Dopo l’apertura qui arrivano partecipazione e risposte."}],
        socio: [
        {el: "#m .griglia .card", t: "Un sondaggio", x: "Il titolo, quante domande ha e fino a quando puoi votare."},
        {el: "#m .griglia [data-apri]", t: "Rispondi", x: "Bastano pochi minuti. Si vota una volta sola."}]}},
    assemblee: {
      a: io.team ? "Qui crei assemblee, riunioni e incontri formativi, raccogli le adesioni e tieni il foglio presenze con il QR."
        : "Gli incontri in programma, la tua risposta e le ore di assemblea che hai usato quest’anno.",
      come: {team: ["Premi «+ Nuovo evento», scrivi data, ora, luogo e le ore riconosciute.", "Salvalo in bozza o pubblicalo subito: i soci lo vedono e dicono se ci saranno.", "Il giorno dell’incontro apri l’evento e premi «Mostra il QR in sala»: chi lo inquadra registra la presenza.", "Chi non ha il telefono lo aggiungi a mano dal foglio presenze.", "In «Ore dell’anno» vedi le ore usate da ognuno rispetto al tetto."],
        socio: ["In «In programma» trovi i prossimi incontri: premi «Partecipo» o «Non partecipo».", "In sala inquadra il QR mostrato sullo schermo: la presenza si registra da sola.", "Se il QR non va, scrivi qui il codice di sei lettere che vedi in sala.", "In alto vedi quante ore di assemblea hai usato quest’anno."]},
      giro: {team: [
        {el: "#as_nuovo", t: "Nuovo evento", x: "Assemblea, riunione o incontro formativo: data, ora, luogo e ore riconosciute."},
        {el: "#m .griglia [data-ev]", t: "Un evento", x: "La scheda dice quando è, chi ha detto che ci sarà e quanti erano presenti."},
        {el: '#m .schede [data-s="ore"]', t: "Ore dell’anno", x: "Le ore di assemblea usate da ogni persona, confrontate con il tetto che imposti tu."},
        {apri: "#m .griglia [data-ev]", el: "#as_qrb", t: "Il QR in sala", x: "Proiettalo o mostralo sul telefono: chi lo inquadra registra la sua presenza."},
        {el: "#as_link", t: "Il link della presenza", x: "È lo stesso indirizzo del QR: puoi copiarlo e mandarlo a chi segue da remoto."},
        {el: "#as_cerca", t: "Il foglio presenze", x: "Cerca una persona e aggiungila a mano se non ha potuto usare il QR."}],
        socio: [
        {el: "#as_pross .card", t: "Un incontro in programma", x: "Data, ora, luogo e, se è un’assemblea, le ore riconosciute."},
        {el: '#as_pross [role="group"]', t: "Di’ se ci sarai", x: "«Partecipo» o «Non partecipo»: aiuta la sede a organizzarsi. Puoi cambiare idea."},
        {el: "#as_cod", t: "Sei in sala?", x: "Inquadra il QR sullo schermo. Se non funziona, scrivi qui il codice di sei lettere."},
        {el: "#m .due .card", t: "Le tue ore", x: "Quante ore di assemblea hai usato quest’anno e quante te ne restano."}]}},
    tavolo: {
      a: "È l’agenda delle trattative: che cosa chiediamo, che cosa si è detto a ogni incontro, chi ha promesso che cosa e per quando.",
      come: {team: ["Premi «+ Nuova trattativa» e scrivi titolo e controparte.", "Aggiungi i punti: ogni richiesta con la nostra posizione e la priorità.", "Dopo ogni incontro registra il verbale e che cosa si è detto su ogni punto.", "Segna gli impegni presi (da noi o dalla controparte) con la scadenza: quelli in ritardo compaiono in «Scadenze».", "Dal «Riepilogo» copi il testo o scarichi il PDF da portare al tavolo."]},
      giro: {team: [
        {el: "#tv_nuova", t: "Nuova trattativa", x: "Un titolo e la controparte: poi aggiungi punti, incontri e impegni."},
        {el: "#m .griglia [data-t]", t: "Una trattativa", x: "Quanti punti sono aperti, quanti ottenuti e quando è stato l’ultimo incontro."},
        {el: "#tv_sc", t: "Scadenze", x: "Gli impegni presi al tavolo che stanno per scadere o sono già in ritardo."},
        {apri: "#m .griglia [data-t]", el: '#m .schede[role="tablist"]', t: "Punti, incontri, impegni", x: "Le linguette dividono la trattativa: le richieste, i verbali, le promesse, la linea del tempo e il riepilogo."},
        {el: "#tv_pr", t: "Aggiungi un punto", x: "Scrivi la richiesta, scegli la priorità e premi «Aggiungi»."},
        {el: "#tv_c [data-p]", t: "Un punto", x: "La richiesta, la nostra posizione, la loro risposta e lo stato: da porre, in discussione, ottenuto…"},
        {el: '#m .schede [data-s="riepilogo"]', t: "Il riepilogo", x: "Tutta la trattativa in una pagina, da copiare o scaricare in PDF."}]}},
    documenti: {
      a: "Contratti, accordi, circolari e regolamenti in un posto solo. La ricerca guarda dentro al testo e dice a che pagina si trova.",
      come: {team: ["Premi «Carica un documento», scegli il PDF e dagli titolo e categoria.", "Decidi se lo vedono anche i soci: senza la spunta resta solo al team.", "Scrivi una parola nella ricerca: trovi le pagine che la contengono.", "Apri un documento per leggerlo pagina per pagina e copiare una citazione con il riferimento.", "Con «Sostituisci il file» carichi una nuova versione: le precedenti restano."],
        socio: ["Scrivi una parola nella ricerca: guarda dentro al testo dei documenti.", "Filtra per categoria o per anno.", "Tocca un risultato per aprire il documento alla pagina giusta.", "Tocca un paragrafo e premi «Copia la citazione» per averlo con il riferimento."]},
      giro: {team: [
        {el: "#dq", t: "Cerca dentro ai documenti", x: "Scrivi una parola: la ricerca legge il testo di ogni pagina, non solo i titoli."},
        {el: "#dcat", t: "Categoria e anno", x: "Restringi l’elenco a un tipo di documento o a un anno."},
        {el: "#dris", t: "L’archivio", x: "Tutti i documenti, dal più recente. Tocca un titolo per aprirlo e leggerlo pagina per pagina."},
        {el: "#dnuovo, #dprimo", t: "Carica un documento", x: "PDF o testo. Viene letto subito, così poi si può cercare dentro. Decidi tu se lo vedono i soci."},
        {el: "#dcatm", t: "Categorie", x: "L’elenco delle categorie lo decidi tu: una per riga."}],
        socio: [
        {el: "#dq", t: "Cerca dentro ai documenti", x: "Scrivi una parola, per esempio «ferie»: trovi le pagine che ne parlano."},
        {el: "#dcat", t: "Categoria e anno", x: "Restringi l’elenco a un tipo di documento o a un anno."},
        {el: "#dris", t: "I documenti", x: "Tocca un titolo per leggere il documento pagina per pagina."}]}},
    regia: {
      a: "Video, lezioni, short, post e newsletter in un posto solo: dall’idea all’uscita, e poi i risultati.",
      come: {team: ["Scrivi un’idea al volo nella casella in alto e premi Invio.", "Con «Nuovo contenuto» aggiungi tipo, canali, data prevista e i passi da fare.", "Nella «Bacheca» sposta ogni contenuto avanti di stato: idea, in lavorazione, pronto, programmato, uscito.", "Nel «Calendario» vedi che cosa esce e quando.", "Dopo l’uscita scrivi i numeri: in «Risultati» vedi che cosa funziona."]},
      giro: {team: [
        {el: "#ridea", t: "Un’idea al volo", x: "Ti è venuta in mente una cosa? Scrivila e premi Invio: finisce tra le idee."},
        {el: "#rnuovo", t: "Nuovo contenuto", x: "Per un contenuto completo: tipo, canali, data, responsabile e la lista dei passi."},
        {el: "#rschede", t: "Quattro modi di guardare", x: "Bacheca per stato, Calendario per data, Elenco con i filtri, Risultati con i numeri."},
        {el: "#rcorpo", t: "La bacheca", x: "Una colonna per ogni stato. Tocca un titolo per aprire il contenuto."},
        {el: "#rcorpo [data-avanti]", t: "Avanti di un passo", x: "Sposta il contenuto allo stato successivo senza aprirlo."},
        {el: "#rimp", t: "Canali e passi", x: "Decidi su quali canali pubblichi e quali passi proporre per ogni tipo di contenuto."}]}},
    automazioni: {
      a: "Le cose ripetitive le fa la piattaforma: quando succede qualcosa (un socio si registra, qualcuno finisce un corso…) partono da sole le azioni che decidi tu.",
      come: {team: ["Parti da una «Ricetta pronta»: premi «Aggiungi», guardala e adattala.", "Oppure premi «Nuova automazione»: scegli quando parte e che cosa fa.", "Le automazioni nascono spente: accendile con l’interruttore.", "Con «Prova» la esegui su una persona scelta da te, per vedere che cosa succede.", "In «Ultime esecuzioni» controlli com’è andata."]},
      giro: {team: [
        {el: "#au_nuova", t: "Nuova automazione", x: "Scegli l’innesco (quando parte) e una o più azioni (che cosa fa)."},
        {el: "#au_elenco .card", t: "Un’automazione", x: "La frase dice quando parte e che cosa fa. Sotto, quante volte è partita e com’è andata l’ultima."},
        {el: '#au_elenco [role="switch"]', t: "Accesa o spenta", x: "Un’automazione spenta non fa niente. Accendila quando sei sicuro."},
        {el: "#au_elenco [data-prova]", t: "Prova", x: "La esegui subito su una persona che scegli tu: così vedi il risultato senza aspettare."},
        {el: "#m .griglia", t: "Ricette pronte", x: "Automazioni già scritte per i casi più comuni. Si aggiungono spente."}]}},
    integrazioni: {
      a: "Sono i servizi esterni che la piattaforma usa: posta, newsletter, voce, video. Le chiavi restano sul server.",
      come: {team: ["Per ogni servizio scrivi i dati richiesti e premi «Salva» (le chiavi le imposta l’amministratore).", "Premi «Prova il collegamento» per controllare che funzioni.", "Collegata la posta, le automazioni possono mandare mail.", "In «Ultime operazioni» vedi che cosa è stato mandato o generato."]},
      giro: {team: [
        {el: "#in_posta", t: "La posta", x: "I dati della casella da cui partono le mail della sede. Senza, le automazioni non possono scrivere."},
        {per: "admin", el: "#in_posta [data-salva]", t: "Salva e prova", x: "Dopo aver salvato premi «Prova il collegamento»: ti dice subito se va."},
        {el: "#in_sendfox", t: "La newsletter", x: "Collega SendFox per mandare i contatti in una lista e scrivere a tutti."},
        {el: "#in_elevenlabs", t: "Voce e video", x: "ElevenLabs legge le lezioni ad alta voce; HeyGen crea i video. Servono solo se li usi."}]}},
    profilo: {
      a: io.team ? "Qui cambi la password, trovi il link d’invito per i soci e, se sei amministratore, gestisci chi entra e le impostazioni generali." : "Qui cambi la tua password.",
      come: {team: ["Per cambiare password scrivi quella attuale e quella nuova (almeno 10 caratteri).", "Copia il link d’invito e mandalo ai soci: chi lo apre si registra da solo.", "L’amministratore aggiunge i colleghi del team, cambia i profili e sospende chi non deve più entrare.", "Nelle impostazioni generali si cambiano nome della sede e colori.", "Il registro elenca le operazioni importanti: chi ha fatto che cosa."],
        socio: ["Scrivi la password attuale e quella nuova (almeno 10 caratteri).", "Premi «Cambia»: dalla prossima volta entri con quella nuova."]},
      giro: {tutti: [
        {el: "#pw", t: "Cambia password", x: "Scrivi quella attuale e quella nuova, di almeno 10 caratteri, poi premi «Cambia»."},
        {per: "team", el: "#inv", t: "Il link d’invito", x: "Mandalo ai soci per mail o in chat: chi lo apre crea da solo il suo profilo."},
        {per: "admin", el: "#ut", t: "Chi entra", x: "Tutti i profili della piattaforma. Da qui cambi il ruolo o sospendi un accesso."},
        {per: "admin", el: "#nu", t: "Aggiungi un collega", x: "Crea il profilo di chi lavora con te: «Team» vede tutto, «Amministratore» può anche cambiare le impostazioni."},
        {per: "admin", el: "#im", t: "Impostazioni generali", x: "Nome della sede, indirizzo pubblico, colori. Valgono per tutti."},
        {per: "admin", el: "#rg", t: "Il registro", x: "Le operazioni importanti, con data e autore."}]}},
    // ---- le sezioni della seconda fase: testo dalla loro descrizione, giro generico che funziona con qualunque pagina
    livelli: {generico: 1, a: "I livelli di accesso decidono chi vede che cosa: ogni livello (Socio, Esterno, o quelli che crei tu) apre alcune aree e ha il suo link d’invito.",
      come: {team: ["Apri un livello per scegliere le aree che vede: community, corsi, sondaggi, documenti…", "Crea un livello nuovo per un gruppo particolare, per esempio i delegati.", "Ogni livello ha il suo link d’invito: chi si registra da lì entra con quel livello.", "Una singola risorsa (un corso, uno spazio, un documento) si può riservare ad alcuni livelli."]}},
    strumenti: {generico: 1, a: io.team ? "Gli strumenti sono cose utili che il team pubblica per i soci: link, pagine, file da scaricare, video, calcolatrici." : "Cose utili preparate dalla sede: link, guide, moduli da scaricare, video, calcolatrici.",
      come: {team: ["Crea uno strumento e scegli il tipo: link, pagina, file, video o calcolatrice.", "Dagli titolo, descrizione, icona e categoria.", "Resta in bozza finché non lo pubblichi.", "Puoi riservarlo ad alcuni livelli."], socio: ["Tocca uno strumento per aprirlo.", "Usa le categorie per trovare quello che ti serve."]}},
    statistiche: {generico: 1, a: "Tutti i numeri della sede in una pagina: iscritti, partecipazione, corsi, community. Con il rapporto in PDF.",
      come: {team: ["Scegli il periodo da guardare.", "Leggi i numeri per sezione: chi entra, chi partecipa, che cosa funziona.", "Scarica il rapporto in PDF per portarlo a una riunione."]}},
    sportello: {generico: 1, a: io.team ? "Lo sportello raccoglie le richieste dei soci: ogni richiesta è una conversazione, da prendere in carico e chiudere." : "Qui scrivi alla sede: una domanda, un problema, una richiesta. La risposta arriva nella stessa conversazione.",
      come: {team: ["Apri una richiesta per leggerla e rispondere.", "Segna a che punto è: aperta, in lavorazione, chiusa.", "Chi scrive riceve una notifica quando rispondi."], socio: ["Scrivi la tua richiesta con un titolo chiaro.", "Quando la sede risponde ti arriva una notifica.", "Puoi continuare a scrivere nella stessa conversazione."]}},
    appuntamenti: {generico: 1, a: io.team ? "Qui decidi quando sei disponibile e vedi chi ha prenotato un appuntamento con il delegato." : "Qui prenoti un appuntamento con il delegato, scegliendo tra gli orari liberi.",
      come: {team: ["Indica i giorni e gli orari in cui ricevi.", "Guarda le prenotazioni in arrivo e confermale.", "Se serve, annulla: la persona viene avvisata."], socio: ["Scegli un giorno e un orario libero.", "Scrivi in due righe di che cosa vuoi parlare.", "Ricevi una notifica quando l’appuntamento è confermato."]}},
    raccolta: {generico: 1, a: "I moduli online sono pagine pubbliche da compilare: chi le compila diventa un contatto della sede.",
      come: {team: ["Crea un modulo e scegli le domande.", "Copia il link pubblico e mettilo dove serve: un volantino, un QR, una chat.", "Ogni risposta crea o aggiorna un contatto.", "Guarda le risposte arrivate."]}},
    campagne: {generico: 1, a: "Le campagne sono mail mandate a gruppi di contatti: parti da un modello, componi la mail a blocchi, guarda l’anteprima, manda una prova a te e poi invia con SendFox o con la posta della sede.",
      come: {team: ["Scegli il gruppo: per etichetta, stato o unità operativa.", "Scrivi oggetto e testo.", "Mandati una prova prima di inviare a tutti.", "Dopo l’invio controlla com’è andata."]}},
    traguardi: {generico: 1, a: io.team ? "Punti, traguardi e classifica: un modo leggero per riconoscere chi partecipa. Decidi tu quanto vale ogni azione." : "I punti che guadagni partecipando, i traguardi che hai ottenuto e, se vuoi, la classifica.",
      come: {team: ["Decidi quanti punti vale ogni azione.", "Attiva o spegni i traguardi.", "Puoi assegnare un traguardo a mano a chi lo merita."], socio: ["Guadagni punti seguendo i corsi, votando, partecipando.", "Guarda i traguardi che hai ottenuto e quelli che mancano.", "Decidi tu se comparire in classifica."]}},
    tessera: {generico: 1, a: "La tessera digitale del socio, con il codice QR da mostrare quando serve.",
      come: {team: ["Controlla i dati che compaiono sulla tessera.", "Inquadra il QR di un socio per verificarne l’iscrizione."], socio: ["Apri la tessera e mostrala dal telefono.", "Il QR serve a farti riconoscere dalla sede."]}},
    ricerca: {titolo: "Cerca", icona: "ricerca", a: "Un solo posto per trovare tutto: pagine, azioni, persone, corsi, post, documenti, sondaggi, assemblee.",
      come: {tutti: [`Premi ${TASTO} oppure «/», o tocca la lente.`, "Scrivi due o tre lettere: i risultati compaiono divisi per gruppo.", "Con le frecce ↑ ↓ scorri, con Invio apri, con Esc chiudi.", "Scrivi «nuovo» per vedere le azioni rapide, come «Nuovo contatto»."]},
      giro: {tutti: [{el: '[data-at="ricerca"]', t: "Cerca dappertutto", x: `La lente apre la ricerca. Dalla tastiera: ${TASTO} oppure «/». Trovi pagine, azioni e contenuti che puoi vedere.`}]}},
    notifiche: {a: "La campanella ti avvisa di quello che ti riguarda. Il numero rosso dice quante notifiche non hai ancora letto.",
      come: {tutti: ["Tocca la campanella per vedere le ultime.", "Tocca una notifica per andare alla pagina giusta: viene segnata come letta.", "Con «Segna tutte come lette» azzeri il numero.", "In «Scegli che cosa ricevere» togli quelle che non ti servono."]},
      giro: {tutti: [{el: '[data-at="notifiche"]', t: "La campanella", x: "Il numero rosso sono le notifiche da leggere. Un tocco apre le ultime."},
        {el: "#nt_plista", t: "Tutte le notifiche", x: "Le ultime 200, dalla più recente. Tocca una riga per aprire la pagina a cui si riferisce."},
        {el: "#nt_ppref", t: "Che cosa ricevere", x: "Togli la spunta ai tipi di notifica che non ti servono. Vale solo per te."}]}},
    guida: {a: "La guida raccoglie le spiegazioni di ogni pagina e i giri guidati. Il punto di domanda la apre sulla pagina in cui sei.",
      come: {tutti: ["Tocca il punto di domanda in qualunque pagina per sapere a cosa serve.", "Premi «Fammi vedere» per un giro guidato: Avanti, Indietro, Salta.", "Dalla tastiera: frecce ← → per muoverti, Esc per uscire.", "Qui nella pagina Guida cerchi tra tutte le spiegazioni."]},
      giro: {tutti: [{el: "#gd_q", t: "Cerca nella guida", x: "Scrivi una parola, per esempio «invito» o «presenze»: restano solo le spiegazioni che ne parlano."},
        {per: "team", el: "#gd_passi", t: "Primi passi", x: "La lista si spunta da sola man mano che usi la piattaforma. La barra dice a che punto sei."},
        {el: "#gd_elenco .gd-voce", t: "Una pagina, una spiegazione", x: "Apri una voce per leggere a cosa serve e come si fa. «Fammi vedere» ti porta lì e ti accompagna."},
        {per: "admin", el: "#gd_msg", t: "Messaggio di benvenuto", x: "È il saluto che i soci leggono la prima volta che entrano. Puoi riscriverlo."},
        {el: '[data-at="guida"]', t: "Sempre a portata di mano", x: "Il punto di domanda è in ogni pagina e spiega quella in cui sei."}]}},
  };
  const GENERICO = v => [
    {el: "#m h1", t: v.titolo, x: (G[v.id] || {}).a || "Il titolo dice dove sei. La riga sotto spiega a che cosa serve la pagina."},
    {el: "#m .b.p", t: "Il comando principale", x: "Il bottone colorato è la cosa che si fa più spesso in questa pagina."},
    {el: "#m .schede", t: "Le linguette", x: "Dividono la pagina in parti: toccane una per cambiare che cosa vedi."},
    {el: "#m .griglia, #m .card, #m .lista, #m table, #m .vuoto", t: "Il contenuto", x: "Qui c’è quello che la pagina contiene. Se è ancora vuota, la scritta al centro dice come cominciare."},
    {el: '[data-at="guida"]', t: "Se ti serve una mano", x: "Il punto di domanda spiega la pagina in cui sei, sempre."}];

  // I giri di benvenuto, uno per tipo di persona.
  const fine = {t: "Tutto qui", x: `Puoi rifare questo giro quando vuoi dal punto di domanda. Buon lavoro, ${io.nome.split(" ")[0]}!`};
  const comuni = [
    {el: '[data-at="ricerca"]', t: "Cerca dappertutto", x: `La lente trova pagine, azioni e contenuti. Dalla tastiera: ${TASTO} oppure «/».`},
    {el: '[data-at="notifiche"]', t: "La campanella", x: io.team ? "Ti avvisa di registrazioni, segnalazioni, richieste, corsi completati." : "Ti avvisa quando esce un corso, si apre un sondaggio o qualcuno ti risponde."},
    {el: '[data-at="guida"]', t: "La guida", x: "In ogni pagina il punto di domanda spiega a cosa serve e ti fa vedere come si usa."}];
  const BENVENUTO = msg => ({
    admin: [
      {t: `Ciao, ${io.nome.split(" ")[0]}!`, x: "Questa è la Sede digitale. In due minuti ti faccio vedere dove sono le cose: Avanti per proseguire, Salta per uscire."},
      {el: "#nav", menu: 1, t: "Il menu", x: "Le sezioni sono raggruppate: Persone, Comunità, Formazione, Sindacale, Contenuti, Strumenti. Un numero giallo segnala qualcosa da guardare."},
      ...comuni,
      {vai: ["cruscotto"], el: ".eroe", t: "Il cruscotto", x: "Ogni mattina parti da qui: le cose da guardare oggi e la situazione sezione per sezione."},
      {vai: ["profilo"], el: "#inv", t: "Invita i soci", x: "Questo è il link d’invito: mandalo ai colleghi e si registrano da soli. È il primo passo per far vivere la sede."},
      {el: "#nu", t: "Fatti aiutare", x: "Da amministratore puoi aggiungere i colleghi del team: vedono tutto, ma solo tu cambi le impostazioni."},
      {vai: ["guida"], el: "#gd_passi", t: "I primi passi", x: "Questa lista si spunta da sola man mano che prepari la sede. Torna qui quando non sai che cosa fare dopo."},
      fine],
    team: [
      {t: `Ciao, ${io.nome.split(" ")[0]}!`, x: "Fai parte del team della sede. In due minuti ti faccio vedere dove sono le cose: Avanti per proseguire, Salta per uscire."},
      {el: "#nav", menu: 1, t: "Il menu", x: "Le sezioni sono raggruppate: Persone, Comunità, Formazione, Sindacale, Contenuti, Strumenti. Un numero giallo segnala qualcosa da guardare."},
      ...comuni,
      {vai: ["cruscotto"], el: ".eroe", t: "Il cruscotto", x: "Parti da qui: le cose da guardare oggi e la situazione sezione per sezione."},
      {vai: ["attivita"], el: "#at_f", t: "Le cose da fare", x: "Le attività del team: quelle assegnate a te le trovi in «Mie»."},
      {vai: ["guida"], el: "#gd_passi", t: "I primi passi", x: "La lista di quello che serve per far partire la sede: si spunta da sola."},
      fine],
    socio: [
      {t: `Ciao, ${io.nome.split(" ")[0]}!`, x: msg || "Ti diamo il benvenuto nella sede digitale."},
      {el: "#nav", menu: 1, t: "Il menu", x: "Da qui raggiungi tutto: la community, i corsi, i sondaggi, le assemblee, i documenti. Un numero giallo segnala qualcosa che ti aspetta."},
      {vai: ["casa"], el: '[aria-labelledby="casa_ev"]', t: "In evidenza", x: "Gli annunci importanti della sede li trovi sempre qui, sulla tua pagina d’ingresso."},
      {el: "#m .griglia, #m [data-vai]", t: "Scorciatoie", x: "Le aree più usate, a un tocco."},
      ...comuni, fine],
    esterno: [
      {t: `Ciao, ${io.nome.split(" ")[0]}!`, x: msg || "Ti diamo il benvenuto."},
      {el: "#nav", menu: 1, t: "Il menu", x: "Qui trovi le aree aperte al tuo profilo: quelle che la sede ha scelto per te."},
      {vai: ["casa"], el: "#m .griglia, #m [data-vai], #m .due", t: "La tua pagina d’ingresso", x: "Da qui parti ogni volta: gli avvisi e le aree a cui puoi accedere."},
      ...comuni, fine],
  })[ADMIN ? "admin" : RUOLO];

  const scegli = o => o ? (o[RUOLO] || (RUOLO === "esterno" && o.socio) || o.tutti || null) : null;
  const titoloDi = id => (G[id] && G[id].titolo) || (App.viste[id] && App.viste[id].titolo) || id;
  function passiGiro(id) {
    const g = G[id], v = App.viste[id] || {id, titolo: titoloDi(id)};
    if (g && !g.generico) { const p = scegli(g.giro); if (p && p.length) return p; }
    return GENERICO(v);
  }
  function vistaCorrente() {
    const id = decodeURIComponent(location.hash.slice(1)).split("/")[0], v = App.viste[id];
    return v && App.permessa(v) ? id : (io.team ? "cruscotto" : "casa");
  }
  // le voci della guida che questa persona può vedere, nell'ordine del menu
  function voci() {
    const ids = Object.values(App.viste).filter(v => App.permessa(v) && v.id !== "guida" && v.id !== "notifiche").sort((a, b) => a.ordine - b.ordine).map(v => v.id);
    return [...ids, "ricerca", "notifiche", "guida"].filter((id, i, tutti) => tutti.indexOf(id) === i).map(id => {
      const g = G[id] || {}, v = App.viste[id] || {};
      return {id, titolo: titoloDi(id), gruppo: v.gruppo !== undefined && !["ricerca", "notifiche", "guida"].includes(id) ? (v.gruppo || "Per cominciare") : "Sempre a portata di mano",
        a: g.a || "Questa sezione non ha ancora una spiegazione dedicata: il giro guidato ti mostra comunque com’è fatta la pagina.", come: scegli(g.come) || [], icona: g.icona || id, apribile: !!App.viste[id]};
    });
  }

  // ================================================================ LO STILE
  const stile = document.createElement("style");
  stile.textContent = `
#gd_velo{position:fixed;inset:0;z-index:80;cursor:default;touch-action:none}
#gd_buco{position:fixed;border-radius:12px;box-shadow:0 0 0 200vmax color-mix(in srgb,var(--ink) 62%,transparent);outline:2px solid var(--oro);outline-offset:0;pointer-events:none;transition:left .28s ease,top .28s ease,width .28s ease,height .28s ease}
#gd_buco.nullo{outline-color:transparent}#gd_buco.incolla,#gd_nuvola.incolla{transition:none}
#gd_nuvola{position:fixed;z-index:81;width:min(360px,calc(100vw - 16px));background:var(--card);color:var(--ink);border-radius:16px;box-shadow:var(--ombra),0 0 0 1px var(--bordo);padding:14px 16px 14px;transition:left .28s ease,top .28s ease,opacity .18s;outline:none}
#gd_nuvola.cambia{opacity:0}
#gd_nuvola h3{font-size:17px;margin:2px 0 6px;overflow-wrap:anywhere}#gd_nuvola p{margin:0 0 12px;color:var(--ink);line-height:1.5;overflow-wrap:anywhere}
.gd-su{display:flex;align-items:center;justify-content:space-between;gap:8px;font-size:12.5px;color:var(--mut)}
.gd-su button{border:0;background:none;font:inherit;color:var(--mut);cursor:pointer;padding:4px 6px;margin:-4px -6px;border-radius:8px}.gd-su button:hover{color:var(--ink);background:var(--grigio2)}
.gd-prog{height:4px;background:var(--grigio2);border-radius:4px;overflow:hidden;margin:0 0 12px}.gd-prog i{display:block;height:100%;background:var(--verde);border-radius:4px;transition:width .28s ease}
.gd-giu{display:flex;gap:8px;justify-content:flex-end;align-items:center}.gd-giu small{margin-right:auto;font-size:12px}
#gd_nuvola.basso{left:8px!important;right:8px;top:auto!important;bottom:8px;width:auto;padding-bottom:max(14px,env(safe-area-inset-bottom))}
#gd_nuvola.alto{left:8px!important;right:8px;top:8px!important;bottom:auto;width:auto}
#gd_dlg{margin:0;left:auto;right:16px;top:16px;width:min(420px,calc(100vw - 20px));max-height:calc(100vh - 32px);padding:0;border-radius:18px;border:1px solid var(--bordo);overflow:hidden}
#gd_dlg::backdrop{background:color-mix(in srgb,var(--ink) 22%,transparent)}
#gd_dlg[open]{display:flex;flex-direction:column;animation:gd-entra .16s ease-out}
@keyframes gd-entra{from{opacity:0;transform:translateX(10px)}to{opacity:1;transform:none}}
.gd-testa{display:flex;gap:10px;align-items:center;padding:14px 12px 12px 16px;border-bottom:1px solid var(--bordo)}.gd-testa .ic{width:34px;height:34px;padding:8px;border-radius:10px;background:var(--verde2);color:var(--verde);flex:none}
.gd-testa div{flex:1;min-width:0}.gd-testa small{display:block;font-size:12px}.gd-testa h2{font-size:18px;overflow-wrap:anywhere}
.gd-corpo{padding:14px 16px 6px;overflow-y:auto;flex:1}.gd-corpo p{margin:0 0 14px}.gd-corpo h3{margin:0 0 6px;font-size:13px;text-transform:uppercase;letter-spacing:.06em;color:var(--mut);font-weight:600}
.gd-come{margin:0 0 14px;padding:0;list-style:none;counter-reset:gd}.gd-come li{position:relative;padding:5px 0 5px 34px;counter-increment:gd;line-height:1.45}
.gd-come li::before{content:counter(gd);position:absolute;left:0;top:5px;width:24px;height:24px;border-radius:50%;background:var(--oro2);font-weight:700;font-size:12.5px;display:grid;place-items:center}
.gd-piede{display:flex;flex-wrap:wrap;gap:8px;padding:12px 16px;border-top:1px solid var(--bordo);background:var(--bg)}
.gd-tasti{font-size:12.5px;color:var(--mut);margin:0 0 12px!important}
.gd-tasto{font:600 11.5px/1 Inter,system-ui,sans-serif;background:var(--grigio2);border:1px solid var(--bordo);border-bottom-width:2px;border-radius:6px;padding:3px 6px;white-space:nowrap;color:var(--ink)}
#gd_offerta{position:fixed;right:18px;bottom:18px;z-index:40;width:min(340px,calc(100vw - 24px));background:var(--card);border:1px solid var(--bordo);border-radius:16px;box-shadow:var(--ombra);padding:14px 16px;animation:gd-sale .25s ease-out}
@keyframes gd-sale{from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:none}}
#gd_offerta b{display:block;font-size:16px;margin-bottom:2px}#gd_offerta p{margin:0 0 12px;color:var(--mut);font-size:14px}
.gd-voce{padding:0}.gd-voce+.gd-voce{margin-top:10px}.gd-voce summary{display:flex;gap:12px;align-items:center;padding:13px 16px;cursor:pointer;list-style:none;border-radius:var(--r)}
.gd-voce summary::-webkit-details-marker{display:none}.gd-voce summary .ic{flex:none;width:34px;height:34px;padding:8px;border-radius:10px;background:var(--verde2);color:var(--verde)}
.gd-voce summary span{flex:1;min-width:0}.gd-voce summary b{display:block}.gd-voce summary small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.gd-voce summary::after{content:"";flex:none;width:8px;height:8px;border-right:2px solid var(--mut);border-bottom:2px solid var(--mut);transform:rotate(45deg);margin:0 4px 4px 0;transition:transform .15s}
.gd-voce[open] summary::after{transform:rotate(225deg);margin-bottom:-4px}.gd-voce[open] summary small{white-space:normal}
.gd-dentro{padding:0 16px 14px 62px}.gd-gruppo{font-size:11px;text-transform:uppercase;letter-spacing:.08em;color:var(--mut);font-weight:600;margin:20px 4px 8px}
.gd-passo{display:flex;gap:12px;align-items:center;padding:10px 2px;border-bottom:1px solid var(--bordo)}.gd-passo:last-child{border-bottom:0}
.gd-passo i{flex:none;width:24px;height:24px;border-radius:50%;border:2px solid var(--bordo);display:grid;place-items:center;font-style:normal;font-size:13px;font-weight:700;color:transparent}
.gd-passo.fatto i{background:var(--verde);border-color:var(--verde);color:var(--card)}.gd-passo span{flex:1;min-width:0}.gd-passo b{display:block}.gd-passo.fatto b{font-weight:500;color:var(--mut)}
.gd-passo small{display:block;line-height:1.4}.gd-passo.fatto small{display:none}
.gd-sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
@media(max-width:640px){#gd_dlg{left:8px;right:8px;top:auto;bottom:8px;width:auto;max-height:calc(100dvh - 70px)}@keyframes gd-entra{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
  #gd_offerta{left:12px;right:12px;bottom:12px;width:auto}.gd-dentro{padding-left:16px}}
@media(prefers-reduced-motion:reduce){#gd_buco,#gd_nuvola,.gd-prog i,.gd-voce summary::after{transition:none}#gd_dlg[open],#gd_offerta{animation:none}}`;
  document.head.append(stile);

  // ================================================================ IL MOTORE DEI GIRI
  const visibile = e => { if (!e || !e.isConnected) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== "hidden"; };
  const trova = sel => { if (!sel) return null; try { return $$(sel).find(visibile) || null; } catch (e) { return null; } };
  const aspetta = (sel, ms) => new Promise(res => { const finoA = Date.now() + ms; (function prova() { const e = trova(sel); if (e || Date.now() > finoA) return res(e); setTimeout(prova, 60); })(); });
  const pausa = ms => new Promise(r => setTimeout(r, ms));
  const nelMenu = e => !!(e && e.closest && e.closest(".lato"));
  const fisso = e => { for (let x = e; x && x !== document.body; x = x.parentElement) { const p = getComputedStyle(x).position; if (p === "fixed" || p === "sticky") return true; } return false; };

  let G_ = null;      // il giro in corso
  async function giro(id, opz = {}) {
    if (G_) await ferma("interrotto");
    $$("dialog[open]").forEach(d => d.close());
    id = id || vistaCorrente();
    // un passo può essere «per: "team"» o «per: "admin"»: gli altri non lo vedono e il conto dei passi torna giusto
    const passi = (opz.passi || passiGiro(id)).filter(p => !p.per || (p.per === "team" ? io.team : io.ruolo === "admin"));
    if (!opz.passi && App.viste[id] && vistaCorrente() !== id) { App.vai(id); await pausa(60); }
    const tst = document.getElementById("toast"); if (tst) tst.remove();      // un avviso rimasto a schermo coprirebbe i bottoni del giro
    const velo = document.createElement("div"); velo.id = "gd_velo"; velo.innerHTML = `<div id="gd_buco" class="nullo"></div>`;
    const nuv = document.createElement("div"); nuv.id = "gd_nuvola"; nuv.tabIndex = -1; nuv.setAttribute("role", "dialog"); nuv.setAttribute("aria-modal", "true"); nuv.setAttribute("aria-labelledby", "gd_t"); nuv.setAttribute("aria-describedby", "gd_x");
    nuv.innerHTML = `<div class="gd-su"><span id="gd_n" aria-live="polite"></span><button type="button" id="gd_salta">Salta</button></div><h3 id="gd_t"></h3><p id="gd_x"></p>
      <div class="gd-prog" aria-hidden="true"><i id="gd_pi"></i></div><div class="gd-giu"><small class="mut" aria-hidden="true">← → per muoverti</small><button type="button" class="b" id="gd_ind">Indietro</button><button type="button" class="b p" id="gd_av">Avanti</button></div>`;
    document.body.append(velo, nuv);
    let finito; const promessa = new Promise(r => finito = r);
    G_ = {id, passi, i: -1, velo, nuv, buco: velo.firstChild, el: null, inizio: location.hash, fuoco: document.activeElement, saltati: [], mostrati: 0, hash: [], occupato: false, finito, quadro: 0, ultimo: "", nome: opz.nome || id};
    $("#gd_av", nuv).onclick = () => muovi(1); $("#gd_ind", nuv).onclick = () => muovi(-1); $("#gd_salta", nuv).onclick = () => ferma("saltato");
    velo.addEventListener("click", e => { e.stopPropagation(); $("#gd_av", nuv).focus(); });
    document.addEventListener("keydown", tasti, true); window.addEventListener("hashchange", cambioPagina);
    segui();
    await muovi(1);
    return promessa;
  }
  function tasti(e) {
    if (!G_) return;
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); ferma("saltato"); }
    else if (e.key === "ArrowRight") { e.preventDefault(); e.stopPropagation(); muovi(1); }
    else if (e.key === "ArrowLeft") { e.preventDefault(); e.stopPropagation(); muovi(-1); }
    else if (e.key === "Tab") {      // il fuoco resta dentro la nuvola
      const bb = $$("button:not([disabled])", G_.nuv).filter(visibile), k = bb.indexOf(document.activeElement); e.preventDefault(); e.stopPropagation();
      (bb[(k + (e.shiftKey ? bb.length - 1 : 1)) % bb.length] || bb[0]).focus();
    } else {                         // durante il giro la tastiera non arriva alla pagina sotto (né alle scorciatoie)
      e.stopPropagation(); if (!G_.nuv.contains(e.target) && (e.key.length === 1 || e.key === "Enter")) e.preventDefault();
    }
  }
  // Se la pagina cambia senza che sia stato il giro a chiederlo (tasto indietro del browser), il giro finisce.
  function cambioPagina() { if (G_ && !G_.occupato && G_.hash[G_.i] !== undefined && location.hash !== G_.hash[G_.i]) ferma("interrotto"); }

  async function muovi(verso) {
    const g = G_; if (!g || g.occupato) return; g.occupato = true;
    try {
      let i = g.i + verso;
      while (true) {
        if (i < 0) return;                                   // prima di questo non c'è niente da mostrare: si resta dove si è
        if (i >= g.passi.length) { g.occupato = false; return ferma(g.mostrati ? "finito" : "vuoto"); }
        const p = g.passi[i]; let el = null, ok = true;
        if (verso < 0) {
          if (g.hash[i] === undefined) { i--; continue; }      // all'andata era stato saltato
          // tornando su un passo mostrato in un'altra pagina, si torna prima a quella pagina
          if (location.hash !== g.hash[i]) { location.hash = g.hash[i]; await pausa(80); }
        } else {
          if (p.vai && vistaNon(p.vai)) { if (App.viste[p.vai[0]] && App.permessa(App.viste[p.vai[0]])) { App.vai(p.vai[0], p.vai[1]); await pausa(80); } else ok = false; }
          // «apri» preme un comando per entrare in una pagina interna; se il bersaglio c'è già (ci siamo già dentro) non serve
          if (ok && p.apri && !trova(p.el)) { const a = await aspetta(p.apri, 1500); if (a) { a.click(); await pausa(80); } else ok = false; }
        }
        if (ok && p.el) {
          document.body.classList.toggle("menu", !!p.menu && window.innerWidth <= 900);
          if (p.menu && window.innerWidth <= 900) await pausa(fermo() ? 30 : 240);
          // sulla pagina già disegnata (stesso indirizzo del passo mostrato) un bersaglio che manca si salta quasi subito
          el = await aspetta(p.el, p.vai || p.apri || verso < 0 ? 5000 : g.i >= 0 && g.hash[g.i] === location.hash ? 350 : 1400);
          if (!el) ok = false;
        }
        if (G_ !== g) return;
        if (ok) { g.el = el; g.i = i; g.hash[i] = location.hash; break; }
        if (!g.saltati.includes(i)) g.saltati.push(i);
        i += verso;
      }
      mostra();
    } finally { if (G_ === g) g.occupato = false; }
  }
  const vistaNon = ([v, par]) => { const [a, ...r] = decodeURIComponent(location.hash.slice(1)).split("/"); return a !== v || (par !== undefined && r.join("/") !== par) || (par === undefined && r.length > 0 && r.join("/") !== ""); };

  function mostra() {
    const g = G_, p = g.passi[g.i], nuv = g.nuv;
    // il conto non tiene dentro i passi saltati né quelli che su questa pagina, per questa persona, non hanno bersaglio
    const n = g.hash.slice(0, g.i).filter(h => h !== undefined).length + 1; let mancano = 0, k = g.i + 1;
    for (; k < g.passi.length; k++) { const q = g.passi[k]; if (q.vai || q.apri) break; if (q.el && !trova(q.el)) mancano++; }
    const totale = Math.max(n, g.passi.length - (g.i + 1 - n) - mancano), ultimo = n === totale && k >= g.passi.length;
    if (!p.menu) document.body.classList.remove("menu");
    g.mostrati++;
    $("#gd_t", nuv).textContent = p.t; $("#gd_x", nuv).textContent = p.x;
    $("#gd_n", nuv).textContent = `Passo ${n} di ${totale}`; $("#gd_pi", nuv).style.width = Math.round(100 * n / totale) + "%";
    $("#gd_ind", nuv).disabled = !g.hash.slice(0, g.i).some(h => h !== undefined); $("#gd_av", nuv).textContent = ultimo ? "Fine" : "Avanti"; $("#gd_salta", nuv).hidden = ultimo;
    g.buco.classList.toggle("nullo", !g.el); g.ultimo = "";
    if (g.el && !nelMenu(g.el) && !fisso(g.el)) {      // porta il bersaglio in vista, lasciando posto alla nuvola (sotto o sopra)
      for (let x = g.el.parentElement; x && x !== document.body; x = x.parentElement)      // linguette e colonne che scorrono di lato
        if (x.scrollWidth > x.clientWidth + 4 && /auto|scroll/.test(getComputedStyle(x).overflowX)) {
          const a = g.el.getBoundingClientRect(), c = x.getBoundingClientRect();
          if (a.left < c.left || a.right > c.right) x.scrollLeft += a.left - c.left - Math.max(8, (c.width - a.width) / 2);
        }
      const r = g.el.getBoundingClientRect(), vh = window.innerHeight, bh = nuv.offsetHeight, alto = r.height > vh - bh - 110;
      const sotto = r.top >= 70 && r.bottom + bh + 26 <= vh, sopra = r.top >= bh + 26 && r.bottom <= vh - 10;
      const va = stretto() ? r.top >= 64 && (alto ? r.top <= 110 : r.bottom <= vh - bh - 24) : alto ? r.top >= 70 && r.top <= 120 : sotto || sopra;
      if (!va) { const dove = Math.max(0, window.scrollY + r.top - (stretto() ? 72 : alto ? 84 : Math.max(84, Math.min((vh - r.height - bh) / 2, vh * .3))));
        window.scrollTo({top: dove, behavior: fermo() || Math.abs(dove - window.scrollY) > vh * 1.2 ? "auto" : "smooth"}); }
    } else if (g.el && nelMenu(g.el)) g.el.scrollIntoView({block: "nearest"});
    $("#gd_av", nuv).focus({preventScroll: true});
  }
  // A ogni fotogramma il ritaglio e la nuvola seguono il bersaglio: scorrimento, ridimensionamento, pagina che si ridisegna.
  function segui() {
    const g = G_; if (!g) return;
    const vw = window.innerWidth, vh = window.innerHeight, nuv = g.nuv, b = g.buco;
    if (g.i >= 0) {
      if (g.el && !g.el.isConnected) g.el = trova(g.passi[g.i].el);     // la pagina si è ridisegnata: si ritrova il bersaglio
      let r = null;
      const q0 = g.el && visibile(g.el) ? g.el.getBoundingClientRect() : null;
      if (q0 && q0.bottom > 8 && q0.top < vh - 8 && q0.right > 8 && q0.left < vw - 8) { const q = q0, m = 6; const x = Math.max(4, q.left - m), y = Math.max(4, q.top - m);
        r = {x, y, w: Math.max(0, Math.min(vw - 4, q.right + m) - x), h: Math.max(0, Math.min(vh - 4, q.bottom + m) - y)}; }
      const bw = nuv.offsetWidth, bh = nuv.offsetHeight, firma = [r && r.x, r && r.y, r && r.w, r && r.h, vw, vh, bw, bh, g.i].join(",");
      if (firma !== g.ultimo) {
        g.ultimo = firma;
        const insegue = g.posto === g.i; g.posto = g.i; b.classList.toggle("incolla", insegue); nuv.classList.toggle("incolla", insegue);
        nuv.classList.remove("basso", "alto");
        if (stretto()) {       // sul telefono la nuvola si attacca in basso; in alto solo se in basso coprirebbe il bersaglio
          const giu0 = r ? r.y + r.h : 0, sopra = !!r && (giu0 - Math.max(r.y, bh + 16)) > (Math.min(giu0, vh - bh - 22) - r.y) + 1;      // dove il bersaglio si vede di più
          nuv.classList.add(sopra ? "alto" : "basso"); nuv.style.left = ""; nuv.style.top = "";
          if (r && !sopra) r.h = Math.max(0, Math.min(r.h, vh - bh - 22 - r.y));      // un bersaglio lungo si illumina fin dove comincia la nuvola
          else if (r && sopra && r.y < bh + 16) { const giu = r.y + r.h; r.y = bh + 16; r.h = Math.max(0, giu - r.y); }
        } else if (!r) { nuv.style.left = (vw - bw) / 2 + "px"; nuv.style.top = Math.max(16, (vh - bh) / 2) + "px"; }
        else {
          const dentro = (x, y) => x >= 8 && y >= 8 && x + bw <= vw - 8 && y + bh <= vh - 8, sx = Math.min(Math.max(8, r.x), vw - bw - 8), sy = Math.min(Math.max(8, r.y), vh - bh - 8);
          const posti = [[sx, r.y + r.h + 12], [sx, r.y - bh - 12], [r.x + r.w + 12, sy], [r.x - bw - 12, sy]];
          let posto = posti.find(([x, y]) => dentro(x, y));
          if (!posto) {      // bersaglio troppo grande: se ne illumina la parte alta e la nuvola sta subito sotto
            if (r.y <= vh - bh - 90) { r.h = vh - bh - 28 - r.y; posto = [sx, r.y + r.h + 12]; }
            else { const giu = r.y + r.h; r.y = Math.max(r.y, bh + 28); r.h = Math.max(0, giu - r.y); posto = [sx, r.y - bh - 12]; }
          }
          nuv.style.left = posto[0] + "px"; nuv.style.top = posto[1] + "px";
        }
        b.classList.toggle("nullo", !r);
        if (r) Object.assign(b.style, {left: r.x + "px", top: r.y + "px", width: r.w + "px", height: r.h + "px"});
        else Object.assign(b.style, {left: vw / 2 + "px", top: vh / 2 + "px", width: "0px", height: "0px"});
      }
    }
    g.quadro = requestAnimationFrame(segui);
  }
  async function ferma(come) {
    const g = G_; if (!g) return; G_ = null;
    cancelAnimationFrame(g.quadro); document.removeEventListener("keydown", tasti, true); window.removeEventListener("hashchange", cambioPagina);
    g.velo.remove(); g.nuv.remove(); document.body.classList.remove("menu");
    if (location.hash !== g.inizio && come !== "interrotto" && g.nome !== "benvenuto") location.hash = g.inizio;     // un giro che è entrato in una pagina interna riporta al punto di partenza
    if (g.fuoco && g.fuoco.isConnected) g.fuoco.focus({preventScroll: true});
    const esito = {id: g.nome, esito: come, mostrati: g.mostrati, totale: g.passi.length, saltati: g.saltati.map(i => ({passo: i + 1, el: g.passi[i].el || "", titolo: g.passi[i].t}))};
    App.guida.ultimo = esito;
    if (come === "vuoto") avviso("Qui non c’è ancora niente da mostrare: riprova quando la pagina ha dei contenuti.");
    if (come === "finito") { api("/api/guida/stato", {json: {giro: g.nome}}); }
    g.finito(esito); return esito;
  }

  // ================================================================ IL RIQUADRO D'AIUTO (il punto di domanda)
  let dlg, chiAveva;
  function aiuto(bottone) {
    if (G_) return;
    if (!dlg) { dlg = document.createElement("dialog"); dlg.id = "gd_dlg"; dlg.setAttribute("aria-labelledby", "gd_dt"); document.body.append(dlg);
      dlg.addEventListener("click", e => { if (e.target === dlg) dlg.close(); });
      dlg.addEventListener("close", () => { if (chiAveva && chiAveva.isConnected && !G_) chiAveva.focus(); }); }
    if (dlg.open) return dlg.close();
    if (document.querySelector("dialog[open]")) return;
    chiAveva = bottone || document.activeElement;
    const id = vistaCorrente(), v = voci().find(x => x.id === id) || {id, titolo: titoloDi(id), a: (G[id] || {}).a || "", come: scegli((G[id] || {}).come) || [], icona: id};
    dlg.innerHTML = `<div class="gd-testa">${App.icona(App.icone[v.icona] ? v.icona : "guida")}<div><small class="mut">Guida · sei in</small><h2 id="gd_dt">${esc(v.titolo)}</h2></div><button type="button" class="b s g" id="gd_dx" aria-label="Chiudi la guida">✕</button></div>
      <div class="gd-corpo"><h3>A cosa serve</h3><p>${esc(v.a)}</p>
        ${v.come.length ? `<h3>Come si fa</h3><ol class="gd-come">${v.come.map(c => `<li>${esc(c)}</li>`).join("")}</ol>` : ""}
        <p class="gd-tasti">Scorciatoie: <kbd class="gd-tasto">${TASTO}</kbd> o <kbd class="gd-tasto">/</kbd> per cercare · nei giri <kbd class="gd-tasto">←</kbd> <kbd class="gd-tasto">→</kbd> <kbd class="gd-tasto">Esc</kbd></p></div>
      <div class="gd-piede"><button type="button" class="b p" id="gd_vedi">Fammi vedere</button><button type="button" class="b" id="gd_tutte">Tutte le guide</button><button type="button" class="b g" id="gd_rib">Rivedi il benvenuto</button></div>`;
    $("#gd_dx", dlg).onclick = () => dlg.close();
    $("#gd_vedi", dlg).onclick = () => { chiAveva = null; dlg.close(); giro(id); };
    $("#gd_tutte", dlg).onclick = () => { dlg.close(); App.vai("guida"); };
    $("#gd_rib", dlg).onclick = () => { chiAveva = null; dlg.close(); benvenuto(); };
    dlg.showModal(); $("#gd_vedi", dlg).focus();
  }
  App.attrezzo("guida", {titolo: "Guida: a cosa serve questa pagina", ordine: 30, azione: aiuto});

  // ================================================================ IL BENVENUTO
  let stato = null;
  const leggiStato = async () => stato || (stato = await api("/api/guida/stato"));
  async function benvenuto() {
    const s = await leggiStato();
    api("/api/guida/stato", {json: {benvenuto: true}});
    return giro("benvenuto", {passi: BENVENUTO(io.team ? "" : s.messaggio), nome: "benvenuto"});
  }
  // La prima volta che una persona entra le si offre il giro con un cartoncino in basso, che non blocca la pagina.
  // Non lo si mostra ai browser pilotati da un programma (prove automatiche): coprirebbe i comandi che stanno premendo.
  async function offri() {
    if (navigator.webdriver) return;
    const s = await leggiStato(); if (s.errore || s.benvenuto || G_ || $("#gd_offerta")) return;
    const c = document.createElement("div"); c.id = "gd_offerta"; c.setAttribute("role", "region"); c.setAttribute("aria-label", "Benvenuto");
    c.innerHTML = `<b>Ti diamo il benvenuto, ${esc(io.nome.split(" ")[0])}</b><p>${esc(io.team ? "Vuoi un giro di due minuti per vedere dove sono le cose?" : s.messaggio)}</p>
      <div class="barra" style="margin:0"><button type="button" class="b p" id="gd_osi">Fammi fare un giro</button><button type="button" class="b g" id="gd_ono">Più tardi</button></div>`;
    document.body.append(c);
    const visto = () => { c.remove(); if (stato) stato.benvenuto = true; };
    $("#gd_osi", c).onclick = () => { visto(); benvenuto(); };
    $("#gd_ono", c).onclick = () => { visto(); api("/api/guida/stato", {json: {benvenuto: true}}); avviso("Va bene. Il giro lo ritrovi nel punto di domanda."); };
  }
  if (document.readyState === "complete") setTimeout(offri, 900); else window.addEventListener("load", () => setTimeout(offri, 900));

  // ================================================================ LA PAGINA «GUIDA»
  App.registra("guida", {titolo: "Guida", gruppo: "Altro", ordine: 97, async disegna(m, par) {
    stato = null;
    const [s, pp] = await Promise.all([leggiStato(), io.team ? api("/api/guida/passi") : Promise.resolve(null)]);
    const tutte = voci(), fatti = new Set(s.giri || []), gruppi = [];
    tutte.forEach(v => { let g = gruppi.find(x => x.nome === v.gruppo); if (!g) gruppi.push(g = {nome: v.gruppo, voci: []}); g.voci.push(v); });
    m.innerHTML = `<h1>Guida</h1><p class="sotto">Come si usa la piattaforma, pagina per pagina. Apri una voce per leggere a cosa serve; «Fammi vedere» ti porta lì e ti accompagna passo passo.</p>
      <div class="barra"><input type="search" id="gd_q" placeholder="Cerca nella guida: invito, presenze, password…" aria-label="Cerca nella guida" style="flex:1;min-width:200px;max-width:460px"><button class="b" id="gd_rb">Rivedi il giro di benvenuto</button></div>
      ${pp && pp.passi && pp.passi.length ? `<section class="card" id="gd_passi" aria-labelledby="gd_pt"><div class="barra" style="margin:0 0 8px"><h2 id="gd_pt" style="flex:1">Primi passi</h2><b>${pp.fatti} di ${pp.totale}</b></div>
        <div class="prog" role="progressbar" aria-valuemin="0" aria-valuemax="${pp.totale}" aria-valuenow="${pp.fatti}" aria-label="Primi passi fatti"><i style="width:${pp.percento}%"></i></div>
        <p class="sotto" style="margin:8px 0 4px">${pp.fatti === pp.totale ? "Hai fatto tutto: la sede è avviata." : "La lista si spunta da sola: non devi segnare niente a mano."}</p>
        <div>${pp.passi.map(p => `<div class="gd-passo ${p.fatto ? "fatto" : ""}"><i aria-hidden="true">✓</i><span><b>${esc(p.titolo)}</b><small class="mut">${esc(p.testo)}</small></span><span class="gd-sr">${p.fatto ? "fatto" : "da fare"}</span>
          ${p.fatto || !App.viste[p.vista] ? "" : `<button class="b s" data-passo="${esc(p.vista)}">Vai</button>`}</div>`).join("")}</div></section>` : ""}
      <div id="gd_elenco">${gruppi.map(g => `<div data-gruppo><h2 class="gd-gruppo">${esc(g.nome)}</h2>${g.voci.map(v => `<details class="card gd-voce" data-id="${esc(v.id)}" data-cerca="${esc(norm([v.titolo, v.a, ...v.come].join(" ")))}">
          <summary>${App.icona(App.icone[v.icona] ? v.icona : "guida")}<span><b>${esc(v.titolo)} ${fatti.has(v.id) ? App.pill("giro fatto", "verde") : ""}</b><small class="mut">${esc(v.a)}</small></span></summary>
          <div class="gd-dentro">${v.come.length ? `<ol class="gd-come">${v.come.map(c => `<li>${esc(c)}</li>`).join("")}</ol>` : ""}
            <div class="barra" style="margin:0"><button class="b p s" data-giro="${esc(v.id)}">Fammi vedere</button>${v.apribile && v.id !== "guida" ? `<button class="b s" data-apri="${esc(v.id)}">Apri la pagina</button>` : ""}</div></div></details>`).join("")}</div>`).join("")}</div>
      <div class="card" id="gd_niente" hidden>${App.vuoto("Niente con queste parole", "Prova con una parola sola, per esempio «corso» o «password».")}</div>
      <div class="gd-sr" role="status" aria-live="polite" id="gd_voce"></div>
      ${s.admin ? `<section class="card" id="gd_msg" style="margin-top:20px" aria-labelledby="gd_mt"><h2 id="gd_mt">Messaggio di benvenuto</h2><p class="sotto" style="margin-bottom:8px">È il saluto che soci ed esterni leggono la prima volta che entrano, insieme all’invito a fare il giro guidato.</p>
        <textarea id="gd_mx" maxlength="600" rows="3" aria-label="Messaggio di benvenuto">${esc(s.messaggio)}</textarea>
        <div class="barra" style="margin:10px 0 0"><button class="b p" id="gd_ms">Salva</button><button class="b" id="gd_mr" ${s.personalizzato ? "" : "disabled"}>Torna a quello di partenza</button><span class="spazio"></span><small class="mut" id="gd_mc"></small></div><div class="err" id="gd_me" role="alert"></div></section>` : ""}`;
    const q = $("#gd_q", m), filtra = () => { const pp = norm(q.value).split(/\s+/).filter(Boolean); let n = 0;
      $$(".gd-voce", m).forEach(d => { const ok = pp.every(p => d.dataset.cerca.includes(p)); d.hidden = !ok; if (ok) n++; if (pp.length) d.open = ok && n <= 3; });
      $$("[data-gruppo]", m).forEach(g => g.hidden = !$$(".gd-voce", g).some(d => !d.hidden)); $("#gd_niente", m).hidden = n > 0;
      if (pp.length) $("#gd_voce", m).textContent = n ? (n === 1 ? "1 spiegazione trovata" : n + " spiegazioni trovate") : "Nessuna spiegazione trovata"; };
    q.addEventListener("input", filtra);
    $("#gd_rb", m).onclick = () => benvenuto();
    $$("[data-passo]", m).forEach(b => b.onclick = () => App.vai(b.dataset.passo));
    $$("[data-apri]", m).forEach(b => b.onclick = () => App.vai(b.dataset.apri));
    $$("[data-giro]", m).forEach(b => b.onclick = () => giro(b.dataset.giro));
    if (s.admin) {
      const x = $("#gd_mx", m), conta = () => { $("#gd_mc", m).textContent = `${x.value.length} di 600 caratteri`; }; conta(); x.addEventListener("input", conta);
      const salva = async testo => { const r = await api("/api/guida/messaggio", {json: {messaggio: testo}}); if (r.errore) { $("#gd_me", m).textContent = r.errore; return; }
        $("#gd_me", m).textContent = ""; x.value = r.messaggio; conta(); $("#gd_mr", m).disabled = !r.personalizzato; stato = null; avviso(testo ? "Messaggio salvato." : "Messaggio riportato a quello di partenza."); };
      $("#gd_ms", m).onclick = () => salva(x.value.trim()); $("#gd_mr", m).onclick = () => salva("");
    }
    if (par) { const d = $(`.gd-voce[data-id="${CSS.escape(par)}"]`, m); if (d) { d.open = true; d.scrollIntoView({block: "center"}); $("summary", d).focus({preventScroll: true}); } }
  }});

  App.guida = {giro, benvenuto, aiuto, ferma: () => ferma("saltato"), dati: G, passi: passiGiro, voci, ultimo: null, inCorso: () => !!G_};
})();
