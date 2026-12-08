"""Genera copioni.json del Noir di corsia (fascicoli 2-10; il pilota è il fascicolo 1). Testi di Claude, da segnalare ad Achille.
Fonti dei fatti: discorso dell'assemblea del 7/12/2026 (ipotesi di CCNL: vestizione, turni, art. 34 aggressioni, cedolino);
d.lgs. 165/2001 art. 55-bis (difesa con il sindacato); d.lgs. 81/2008 (rappresentanti per la sicurezza). Il resto è racconto."""
import json
ST = ('Vertical black and white 1940s film noir photograph, high contrast, deep shadows, hard light through venetian blinds, '
      'rain on the windows, cinematic grain. ')
NO = ' Any person is seen only from behind or as a dark silhouette, faces never visible. No cigarettes, no smoke, no readable text, no letters, no logos.'
P = [
 (2, '02-il-cedolino-scomparso', 'Il caso del cedolino scomparso', 'le voci che mancano in busta paga', [
  "Fascicolo numero due. Mezzanotte, pioggia di traverso. L'uomo posò sulla mia scrivania una busta paga tutta stropicciata.",
  "Diceva che mancava qualcosa. Non sapeva cosa, né da quando. Sapeva solo che a fine mese i conti non tornavano.",
  "Lessi il cedolino riga per riga, come si legge una lettera anonima. Ogni voce ha un nome, un codice, una cifra.",
  "L'indizio era nei mesi di ferie: proprio quando lui era in ferie, l'indennità di turno calava. Nessuno se n'era accorto.",
  "Seconda regola del mestiere: il cedolino non si guarda, si confronta. Mese con mese.",
  "Uscì nella pioggia con due buste paga sotto il braccio. Adesso sapeva cosa cercare."],
  "Sono Achille Pagliaro, CISL FP Padova Rovigo. Se qualcosa in busta paga non torna, portala da noi: la guardiamo insieme, voce per voce. Ci trovi qui.",
  ('Il cedolino', 'SI CONTROLLA', 'VOCE PER VOCE'), [
  'a private detective office at night: a desk lit by a single lamp, a crumpled pay envelope on the desk, rain streaming down the window behind, a man in a trench coat seen from behind standing at the door',
  'close-up of a man\'s hands holding a crumpled sheet of paper under a desk lamp, rain shadows on the wall, the sheet blurred and unreadable',
  'a detective seen from behind leaning over a desk, reading a long sheet of paper with a magnifying glass under a desk lamp, venetian blind shadows across the room',
  'a wall calendar and two sheets of paper pinned side by side on a cork board with string between them, lit by a flashlight beam, shadows of rain on the wall',
  'two sheets of paper side by side on a desk under a lamp, a fountain pen and a magnifying glass, venetian blind stripes of light across them',
  'a man in a coat seen from behind walking away down a wet city street at night under street lamps, holding papers under his arm, rain falling']),
 (3, '03-i-minuti-di-vestizione', 'Il mistero dei minuti di vestizione', 'il tempo di vestizione', [
  "Fascicolo numero tre. Le sei e quaranta, spogliatoio. Lei mi aspettava già in divisa, con l'orologio in mano.",
  "Il suo caso era piccolo, diceva. Dieci minuti al giorno: il tempo per cambiarsi, prima e dopo il turno. Non risultavano da nessuna parte.",
  "Feci due conti. Dieci minuti per ogni turno, per ogni collega, per un anno intero. Non era un caso piccolo. Era tempo di vita.",
  "L'indizio era nel nuovo contratto, ancora un'ipotesi: fino a dieci minuti per vestizione e svestizione dentro l'orario, se risultano dalle timbrature.",
  "Terza regola del mestiere: il tempo che non timbri, per gli altri non l'hai mai lavorato.",
  "Uscì nella pioggia e passò dal marcatempo. Prima di cambiarsi, questa volta."],
  "Sono Achille Pagliaro, CISL FP Padova Rovigo. Vestirsi è già lavoro: quei minuti li trattiamo al tavolo con l'Azienda, non per ordine di servizio. Ci trovi qui.",
  ('Vestirsi', 'È GIÀ LAVORO', 'TEMPO DA TIMBRARE'), [
  'a hospital locker room at dawn, rows of metal lockers, a woman in a nurse uniform seen from behind holding a pocket watch, light through a small barred window',
  'a pocket watch hanging on a chain in front of a row of metal lockers, dramatic side light, long shadows',
  'a wall clock in a dim hospital corridor at night, the hands at twenty to seven, long shadows of venetian blinds on the floor',
  'a vintage time clock punch machine on a wall with a row of time cards in a rack, lit by a hard beam of light',
  'a time card being pushed into a vintage punch clock by a hand, dramatic light and shadow',
  'a woman in a long coat seen from behind walking out of a hospital entrance into the rain at night, lamp light reflecting on the wet ground']),
 (4, '04-delitto-al-cambio-turno', 'Delitto al cambio turno', 'i cambi turno imposti', [
  "Fascicolo numero quattro. Sabato sera. Lui entrò senza bussare, con il telefono acceso in mano.",
  "Un messaggio: domani, turno di notte. L'aveva scoperto così, il giorno prima. E non era la prima volta.",
  "Il colpevole non aveva un volto. Solo un foglio dei turni che cambiava di continuo, senza preavviso.",
  "L'indizio era nel nuovo contratto, ancora un'ipotesi: turni pubblicati entro il venti del mese prima. Undici ore di riposo. Mai più di dodici ore di fila.",
  "Quarta regola del mestiere: un cambio turno imposto si annota. Data, ora, chi l'ha chiesto.",
  "Uscì nella pioggia scrivendo sul taccuino. Il primo appunto di un lungo fascicolo."],
  "Sono Achille Pagliaro, CISL FP Padova Rovigo. I turni si programmano, non si improvvisano. Se cambiano sempre all'ultimo momento, scrivici. Ci trovi qui.",
  ('I turni si programmano,', 'NON SI IMPROVVISANO', 'ANNOTA TUTTO'), [
  'a man in a coat seen from behind standing in the doorway of a dark detective office at night, the glow of a phone screen in his hand, rain on the window',
  'close-up of a glowing phone screen in a dark room at night, rain drops on a window behind, the screen blurred with no readable text',
  'a large paper shift schedule grid pinned on a hospital corridor wall, many cells crossed out and rewritten, hard flashlight beam, no readable text',
  'a wall calendar with a red pencil circle around one day, a clock and a bed with a folded uniform below, dramatic side light, no readable text',
  'a small notebook open on a desk with a pencil, under a lamp, venetian blind stripes, handwriting blurred and unreadable',
  'a man seen from behind walking in the rain at night under a streetlamp, writing in a small notebook']),
 (5, '05-il-testimone-silenzioso', 'Il testimone silenzioso', 'le aggressioni non segnalate', [
  "Fascicolo numero cinque. Notte fonda, Pronto Soccorso. Il testimone stava seduto in fondo al corridoio e non parlava.",
  "Aveva visto un collega spinto contro il muro da un parente. Niente di grave, gli avevano detto. Lascia stare.",
  "È così che spariscono le aggressioni: non nei verbali, ma nei silenzi. Se nessuno scrive, non è successo niente.",
  "L'indizio era all'articolo trentaquattro del nuovo contratto, ancora un'ipotesi: avvocato pagato, supporto psicologico, trenta giorni di ferie solidali dei colleghi.",
  "Quinta regola del mestiere: ogni aggressione si segnala. Anche quella che sembra niente.",
  "Il testimone si alzò. Fuori pioveva ancora. Ma adesso aveva deciso di parlare."],
  "Sono Achille Pagliaro, CISL FP Padova Rovigo. Le tutele non arrivano da sole: vanno chieste subito. Se succede a te o a un collega, chiamaci quel giorno stesso. Ci trovi qui.",
  ('Se ti aggrediscono,', 'CHIAMACI SUBITO', 'QUEL GIORNO STESSO'), [
  'a long empty hospital emergency corridor at night, a lone figure in scrubs seen from behind sitting on a bench at the far end, hard light and deep shadows',
  'the shadow of two figures on a corridor wall, one pushing the other against the wall, only shadows visible, dramatic noir lighting',
  'an empty chair in a dark corridor next to a closed door, a single light bulb above, rain shadows on the floor',
  'a heavy closed book of rules and a fountain pen on a desk under a lamp, a pair of glasses resting on it, no readable text',
  'a hand holding a pen over a blank report form on a desk under a lamp, venetian blind light stripes, form unreadable',
  'a figure in scrubs seen from behind standing up from a bench in a dark hospital corridor, walking toward a bright doorway']),
 (6, '06-il-tredicesimo-armadietto', 'La chiave del tredicesimo armadietto', 'gli spazi e la sicurezza', [
  "Fascicolo numero sei. Lo spogliatoio del piano interrato, la luce che va e viene. Lei teneva in mano una chiave che non apriva niente.",
  "L'armadietto tredici non si chiudeva da mesi. Dentro, ogni notte, la borsa e il telefono di chi era di turno.",
  "Nessun ladro, per ora. Solo una serratura rotta, una lampada spenta e una segnalazione fatta a voce, mai arrivata da nessuna parte.",
  "L'indizio: in ogni azienda ci sono i rappresentanti dei lavoratori per la sicurezza. E lo spazio in cui ti cambi fa parte della sicurezza.",
  "Sesta regola del mestiere: un guasto segnalato a voce è un guasto che resta. Si scrive, con la data.",
  "Uscì nella pioggia con la chiave in tasca. Domani la segnalazione sarebbe partita per iscritto."],
  "Sono Achille Pagliaro, CISL FP Padova Rovigo. Anche lo spogliatoio è un posto di lavoro. Se qualcosa non va, segnalalo per iscritto e mandacene copia. Ci trovi qui.",
  ('Anche lo spogliatoio', 'È SICUREZZA', 'SEGNALA PER ISCRITTO'), [
  'a basement hospital locker room at night with a flickering ceiling light, rows of metal lockers, a woman seen from behind holding up an old key',
  'a metal locker door hanging slightly open with a broken lock, a handbag visible inside, hard flashlight beam, no numbers or text',
  'a broken light bulb hanging from a ceiling in a dark basement corridor, cobweb shadows, a single beam of light from a door',
  'a hard hat and a first aid sign shape on a wall above a row of lockers, lit by a flashlight beam, no readable text',
  'a hand writing on a sheet of paper on a clipboard under a lamp, an old key resting next to it, venetian blind shadows, writing unreadable',
  'a woman in a coat seen from behind walking up the stairs out of a basement into the rainy night, an old key in her hand']),
 (7, '07-il-bando-che-nessuno-lesse', 'Il bando che nessuno lesse', 'le scadenze dei bandi', [
  "Fascicolo numero sette. Lui arrivò in ritardo, con un foglio stampato e la faccia di chi ha perso un treno.",
  "Un bando. Proprio quello che aspettava da anni. Scaduto da due giorni.",
  "Il bando era stato pubblicato, tutto regolare. Solo che nessuno glielo aveva detto, e lui non era andato a cercarlo.",
  "L'indizio era in fondo alla pagina, in piccolo: la data di scadenza e i documenti da allegare. Due righe che valgono un posto.",
  "Settima regola del mestiere: i bandi non ti cercano. Sei tu che li cerchi, e li leggi fino all'ultima riga.",
  "Uscì nella pioggia. Il prossimo bando l'avrebbe visto per primo."],
  "Sono Achille Pagliaro, CISL FP Padova Rovigo. Quando esce un bando lo scriviamo sul nostro canale WhatsApp. Iscriviti, e non perdere la scadenza. Ci trovi qui.",
  ('I bandi', 'NON TI CERCANO', 'LEGGI LA SCADENZA'), [
  'a man in a wet trench coat seen from behind standing in a detective office doorway holding a single printed sheet, rain on the window, desk lamp',
  'an empty train platform at night in the rain, the red tail lights of a departing train in the distance, a figure seen from behind',
  'a notice board in a dim hospital hallway covered with pinned sheets of paper, one beam of light on it, all text blurred and unreadable',
  'a magnifying glass over the bottom of a printed page on a desk, under a lamp, the text blurred and unreadable',
  'a desk with a stack of papers, an open calendar and an alarm clock under a lamp, venetian blind stripes, no readable text',
  'a man seen from behind walking in the rain at night toward a lit doorway, folding a sheet of paper into his coat pocket']),
 (8, '08-un-fascicolo-di-troppo', 'Un fascicolo di troppo', 'le contestazioni disciplinari', [
  "Fascicolo numero otto. Lei posò sulla scrivania una busta chiusa, come se scottasse.",
  "Una contestazione disciplinare. Poche righe, un fatto, una data. E la paura di aver già perso.",
  "Conoscevo quelle lettere. Fanno rumore, ma non sono una condanna. Sono l'inizio di un procedimento, con le sue regole.",
  "L'indizio era nella legge: c'è un termine per difendersi, e alla difesa si può andare con un rappresentante sindacale.",
  "Ottava regola del mestiere: a una contestazione non si risponde d'istinto. Si legge, si conta il tempo, si chiede aiuto.",
  "Uscì nella pioggia con la busta aperta. Non era più sola a leggerla."],
  "Sono Achille Pagliaro, CISL FP Padova Rovigo. Se ti arriva una contestazione, non rispondere da sola o da solo: portacela subito. Ci trovi qui.",
  ('Una contestazione', 'NON SI AFFRONTA DA SOLI', 'PORTACELA SUBITO'), [
  'a sealed envelope lying on a detective desk under a lamp, a woman\'s gloved hand just pulling away from it, rain on the window behind',
  'a woman seen from behind sitting in a chair in front of a detective desk, hands clasped, venetian blind light stripes across the room',
  'a thick file folder on a desk tied with a string, a lamp casting a hard shadow, no readable text',
  'an hourglass on a desk next to an open letter, hard side light, the letter blurred and unreadable',
  'two silhouettes sitting side by side at a desk reading a single sheet of paper under a lamp, seen from behind',
  'a woman in a coat seen from behind walking in the rain at night under a streetlamp, holding an open envelope']),
 (9, '09-ombre-sulla-graduatoria', 'Ombre sulla graduatoria', 'le graduatorie', [
  "Fascicolo numero nove. Una graduatoria appesa al muro, e un nome tre posti più in basso del dovuto.",
  "Era il suo. Aveva contato i punti a casa, due volte. Il risultato non era quello.",
  "Nessun complotto, probabilmente. Un titolo non contato, un servizio letto male. Le ombre, nelle graduatorie, sono quasi sempre errori.",
  "L'indizio era nel bando: dice come si controlla la graduatoria e entro quando si può chiedere una correzione.",
  "Nona regola del mestiere: il punteggio non si accetta sulla fiducia. Si rifà il conto, titolo per titolo.",
  "Uscì nella pioggia con i suoi documenti in tasca. Le ombre si erano già accorciate."],
  "Sono Achille Pagliaro, CISL FP Padova Rovigo. Se il tuo punteggio non torna, portaci i documenti: lo ricontiamo insieme. Ci trovi qui.",
  ('Il punteggio', 'SI RICONTA', 'TITOLO PER TITOLO'), [
  'a long list sheet pinned on a dark hospital corridor wall, a figure seen from behind reading it with a flashlight, all text blurred and unreadable',
  'a kitchen table at night with papers, an old mechanical adding machine and a lamp, rain on the window behind, no readable text',
  'deep shadows of venetian blinds falling across a wall covered with pinned papers, a magnifying glass hanging on a string',
  'a hand holding a magnifying glass over a printed document on a desk under a lamp, text blurred and unreadable',
  'a stack of certificates and documents being counted one by one by a hand on a desk under a lamp, no readable text',
  'a man seen from behind walking in the rain at night, the streetlamps casting long shadows that are getting shorter toward a bright doorway']),
 (10, '10-caso-chiuso', 'Caso chiuso', 'finale: il detective non lavora da solo', [
  "Fascicolo numero dieci, l'ultimo. Smise di piovere verso le sei. Sulla scrivania c'erano nove fascicoli, uno sopra l'altro.",
  "Ferie, cedolini, turni, aggressioni, bandi. Casi diversi, sempre lo stesso finale: qualcuno che pensava di essere solo.",
  "Ve lo confesso: non ho mai risolto un caso da solo. Dietro di me c'era sempre qualcuno che sapeva dove cercare.",
  "L'indizio, alla fine, era sempre lo stesso: le carte. Quello che è scritto si può difendere.",
  "Ultima regola del mestiere: un detective da solo è solo un uomo con un cappello. Una squadra è un'indagine.",
  "Spensi la lampada e uscii. Fuori era giorno. Caso chiuso."],
  "Sono Achille Pagliaro, CISL FP Padova Rovigo. Nessuno indaga da solo: le tue pratiche le seguiamo insieme, dall'inizio alla fine. Ci trovi qui.",
  ('Nessuno indaga', 'DA SOLO', 'CASO CHIUSO'), [
  'a detective desk at dawn with a tall stack of nine file folders under a lamp, the rain stopping on the window, first light outside',
  'nine file folders fanned out on a desk under a lamp, a pocket watch, a key, an envelope and a notebook resting on them, no readable text',
  'a group of silhouettes seen from behind standing together in a hospital corridor at dawn, long shadows, light at the end of the corridor',
  'a stack of papers tied with string on a desk, a fountain pen resting on top, hard morning light through the blinds, no readable text',
  'a fedora hat resting on an empty desk chair in a detective office, venetian blind light stripes, morning light',
  'a detective in a trench coat and hat seen from behind walking out of a building into a bright morning street after the rain, puddles reflecting the sky'])]
out = []
for n, slug, tit, tema, scene, ach, chiusa, img in P:
    out.append(dict(n=n, slug=slug, titolo=tit, tema=tema, scene=scene, achille=ach,
                    chiusura=dict(frase=chiusa[0], parola=chiusa[1], timbro=chiusa[2]), img=[ST + p + '.' + NO for p in img]))
json.dump(out, open('copioni.json', 'w'), ensure_ascii=False, indent=1)
print(len(out), [sum(len(s) for s in x['scene']) for x in out])
