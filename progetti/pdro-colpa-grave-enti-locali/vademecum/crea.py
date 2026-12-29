"""Vademecum «Colpa grave negli enti locali»: 14 pagine A4, immagini del video, nessun costo.
python3 crea.py -> vademecum.html e PDF qui accanto, anteprime in ../lavoro/v-*.png"""
import os, re, random, subprocess, qrcode
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a)
V, VS, R, CA, CH = '#00633B', '#00291A', '#C80A2C', '#F7F1E3', '#E9E6D0'

def strappo(seme, su=True, giu=True, lati=True, a=1.1):
    """bordo irregolare di carta, come le strisce del video (in mm)"""
    r = random.Random(seme); n = 34; pt = []
    j = lambda on: f'{r.uniform(0, a):.2f}mm' if on else '0mm'
    k = lambda on: f'calc(100% - {j(on)})'
    pt += [f'{100 * i / n:.1f}% {j(su)}' for i in range(n + 1)]; pt += [f'{k(lati)} {100 * i / 9:.1f}%' for i in range(1, 9)]
    pt += [f'{100 - 100 * i / n:.1f}% {k(giu)}' for i in range(n + 1)]; pt += [f'{j(lati)} {100 - 100 * i / 9:.1f}%' for i in range(1, 9)]
    return 'clip-path:polygon(' + ','.join(pt) + ')'
def qr(u):
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data(u); q.make(fit=True)
    m = q.get_matrix(); d = ''.join(f'M{x} {y}h1v1h-1z' for y, r in enumerate(m) for x, c in enumerate(r) if c)
    return f'<svg class="qr" viewBox="0 0 {len(m)} {len(m)}"><path d="{d}" fill="{VS}"/></svg>'
S = lambda t, cl='', n=0: f'<div class="om"><div class="st {cl}" style="{strappo(n or len(t))}">{t}</div></div>'
FT = lambda n, st='': f'<footer style="{st}"><img src="../logo.png"><span>Colpa grave negli enti locali. Guida pratica</span><b>{n}</b></footer>'
def alto(n, foto, h, pos, tit, sot, corpo):
    return f'''<section class="pag"><div class="foto" style="height:{h}mm;background-image:url(foto/{foto}.jpg);background-position:{pos}"></div>
<div class="carta" style="top:{h - 13}mm;{strappo(n, giu=False, lati=False, a=2.6)}"><h2>{tit}</h2><p class="sot">{sot}</p>{corpo}</div>{FT(n)}</section>'''
def lato(n, foto, dx, pos, tit, sot, corpo, w=60):
    b = f'right:0;width:{w}mm' if dx else f'left:0;width:{w}mm'; c = f'left:14mm;right:{w + 8}mm' if dx else f'left:{w + 8}mm;right:14mm'
    return f'''<section class="pag"><div class="foto" style="top:0;bottom:0;{b};background-image:url(foto/{foto}.jpg);background-position:{pos}"></div>
<div class="col" style="{c}"><h2>{tit}</h2><p class="sot">{sot}</p>{corpo}</div>{FT(n, c)}</section>'''
UL = lambda *r, c='': f'<ul class="{c}">' + ''.join(f'<li>{x}</li>' for x in r) + '</ul>'
FO = lambda t: f'<p class="fonte">{t}</p>'

p1 = f'''<section class="pag cop"><div class="ct"><h1>Colpa grave<br>negli enti locali</h1>{S('Che cosa rischi, quanto puoi pagare<br>e come proteggerti', 'g')}</div>
<div class="logo">{S('<img src="../logo.png">', 'b')}</div><div class="giu">{S('Guida pratica per chi lavora', 'v')}{S('in Comuni, Province e Unioni di Comuni', 'c')}</div></section>'''

p2 = alto(2, 's2', 96, '50% 50%', 'La guida in un minuto', 'Un errore sul lavoro può diventare una richiesta di risarcimento. Ecco i punti da ricordare.', f'''
<div class="min">{''.join(f'<div><strong>{a}</strong><span>{b}</span></div>' for a, b in (('30%', 'del danno: il massimo che puoi pagare davanti alla Corte dei conti per colpa grave'), ('2 annualità', 'di retribuzione lorda: il secondo limite. Vale sempre il più basso dei due'), ('Nessun tetto', 'davanti al giudice civile, dove l\'ente può chiedere il resto'), ('5 anni', 'dal fatto: poi il danno non si può più chiedere alla Corte dei conti'), ('1.1.2028', 'la nuova data prevista per l\'obbligo di polizza'), ('300.000 €', 'il massimale della polizza base compresa nella tessera CISL FP, con 10 anni di retroattività')))}</div>
<h3>Che cosa trovi dentro</h3><div class="ind">{''.join(f'<div><b>{n}</b><span>{t}</span></div>' for n, t in ((3, 'Che cos\'è la colpa grave'), (4, 'Quanto puoi pagare'), (5, 'Il giudice civile'), (6, 'Chi governa e chi prepara gli atti'), (7, 'Ufficio per ufficio'), (8, 'Il parere scritto che ti protegge'), (9, 'I cinque anni di prescrizione'), (10, 'L\'obbligo di polizza'), (11, 'La polizza CISL FP'), (12, 'Come attivarla e come scegliere'), (13, 'Se arriva una contestazione'), (14, 'Contatti e fonti')))}</div>''')

p3 = alto(3, 's3', 100, '50% 40%', 'Che cos\'è la colpa grave', 'Non ogni errore lo è. La legge 1/2026 la definisce in modo preciso.', f'''
<div class="due"><div><h3 class="r">È colpa grave</h3>{UL('violare in modo manifesto le norme', 'travisare i fatti', 'affermare un fatto che gli atti escludono senza alcun dubbio, o negarne uno che provano')}</div>
<div><h3>Non è colpa grave</h3>{UL('seguire gli indirizzi prevalenti dei giudici', 'seguire il parere di un\'autorità competente')}</div></div>
<h3>Che cosa guarda il giudice</h3><p>Quanto erano chiare e precise le norme, quanto era grave la violazione e se era scusabile. Una norma confusa, applicata con attenzione, non pesa come una regola chiara ignorata.</p>
<h3>Quando rispondi solo se c'è dolo</h3><p>Per alcuni accordi la colpa, anche grave, non basta: serve la volontà di causare il danno. Vale per le <b>conciliazioni</b> in mediazione o in giudizio e, nei <b>tributi</b>, per accertamento con adesione, accordi di mediazione, conciliazioni giudiziali e transazioni fiscali.</p>
{S('<b>In pratica.</b> Se una norma è dubbia, la tua difesa comincia prima della firma: chiedi un parere, scrivi perché hai deciso così, conserva tutto nel fascicolo.', 'v t')}''')

p4 = alto(4, 's4', 74, '50% 46%', 'Quanto puoi pagare', 'Davanti alla Corte dei conti, per la colpa grave, ci sono due limiti. Vale sempre il più basso.', f'''
<div class="lim"><div><strong>30%</strong><span>del danno accertato</span></div><div><strong>2 annualità</strong><span>il doppio della retribuzione lorda dell'anno in cui è iniziata la condotta, di quello prima o di quello dopo</span></div></div>
<h3>Tre esempi, con 28.000 € lordi l'anno</h3>
<table><tr><th>Danno</th><th>Il 30%</th><th>Due annualità</th><th>Massimo alla Corte dei conti</th><th>Resta fuori dal tetto</th></tr>
<tr><td>20.000 €</td><td>6.000 €</td><td>56.000 €</td><td class="v">6.000 €</td><td class="r">14.000 €</td></tr><tr><td>100.000 €</td><td>30.000 €</td><td>56.000 €</td><td class="v">30.000 €</td><td class="r">70.000 €</td></tr><tr><td>300.000 €</td><td>90.000 €</td><td>56.000 €</td><td class="v">56.000 €</td><td class="r">244.000 €</td></tr></table>
<div class="due"><div><h3>Che cosa può ridurre la somma</h3><p>Il giudice tiene conto anche del <b>concorso dell'amministrazione</b>: carenze di personale, istruzioni mancanti o sbagliate. Per questo vanno segnalate per iscritto.</p></div>
<div><h3 class="r">Non c'è solo il denaro</h3><p>Nei casi più gravi la Corte può disporre la <b>sospensione dalla gestione di risorse pubbliche</b>, da sei mesi a tre anni.</p></div></div>
<p><b>Se paghi tutto.</b> Il pagamento spontaneo degli importi indicati nella sentenza definitiva fa cessare ogni altro effetto della condanna.</p>
{FO('Importi inventati per spiegare il calcolo. I limiti non valgono in caso di dolo o di illecito arricchimento. Sul tetto è stata sollevata una questione davanti alla Corte costituzionale (Corte dei conti, ordinanza n. 9/2026).')}''')

p5 = alto(5, 's5', 104, '50% 66%', 'Il giudice civile: lì il tetto non c\'è', 'Per lo stesso fatto possono aprirsi due strade. Si chiama doppio binario, e le Sezioni Unite della Cassazione lo hanno ribadito il 25 agosto 2026.', f'''
<table class="cfr"><tr><th></th><th>Corte dei conti</th><th class="r">Giudice civile</th></tr><tr><td>Chi agisce</td><td>La Procura contabile</td><td>L'amministrazione danneggiata</td></tr><tr><td>Quanto può chiedere</td><td>Al massimo il 30% del danno e due annualità lorde</td><td>Il danno non risarcito, senza tetto</td></tr><tr><td>Entro quando</td><td>Cinque anni dal fatto</td><td>I termini del codice civile</td></tr></table>
<h3>Che cosa vuol dire, in numeri</h3><p>Danno di 100.000 €. La Corte dei conti può condannarti al massimo a 30.000 €. Per gli altri <b>70.000 €</b> il tuo ente può rivolgersi al giudice civile.</p>
<h3>Perché l'ente potrebbe farlo</h3><p>C'è chi sostiene che l'amministrazione non possa rinunciare alla parte rimasta scoperta, perché anche quella rinuncia sarebbe un danno per le casse pubbliche. Una regola certa, su questo, ancora non c'è.</p>
{S('<b>Per questo conta la polizza.</b> Se paga solo dopo una condanna della Corte dei conti, l\'altra strada resta scoperta.', 'r t')}''')

p6 = alto(6, 's6', 122, '50% 60%', 'Chi governa e chi prepara gli atti', 'Negli enti locali c\'è una regola che riguarda da vicino gli uffici.', f'''
<div class="due"><div><h3>Sindaco, assessori, consiglieri</h3><p>La loro <b>buona fede si presume</b>, fino a prova contraria e salvo il dolo, quando l'atto è stato proposto, vistato o firmato dai responsabili degli uffici e non ci sono pareri formali contrari.</p></div>
<div><h3 class="r">Tu che proponi, visti o firmi</h3><p>Per te la legge <b>non scrive la stessa presunzione</b>. Non vuol dire essere colpevoli: vuol dire che conta molto quello che hai scritto e quello che hai segnalato.</p></div></div>
<h3>Tre abitudini che ti proteggono</h3>{UL('<b>Il parere contrario si mette per iscritto.</b> Se non sei d\'accordo, un\'obiezione a voce non risulta da nessuna parte.', '<b>Le carenze si segnalano.</b> Organico ridotto, scadenze impossibili, istruzioni mancanti: una mail protocollata vale più di un ricordo.', '<b>La motivazione resta nel fascicolo.</b> Chi legge tra quattro anni deve capire perché hai deciso così.')}''')

p7 = f'''<section class="pag"><div class="foto" style="height:50mm;background-image:url(foto/s1.jpg);background-position:50% 47%"></div><div class="carta" style="top:40mm;{strappo(7, giu=False, lati=False, a=2.6)}"><h2>Ufficio per ufficio</h2><p class="sot">Gli errori che possono pesare e la domanda da farti prima di firmare.</p>
<table class="uf"><tr><th>Ufficio</th><th>Che cosa può andare storto</th><th>Prima di firmare</th></tr>{''.join(f'<tr><td>{a}</td><td>{b}</td><td>{c}</td></tr>' for a, b, c in (
('Segreteria e atti', 'Una determina con motivazione generica o istruttoria incompleta', 'Chi non conosce la pratica capirebbe perché ho deciso così?'),
('Ragioneria', 'Una spesa ordinata senza impegno e senza copertura', 'L\'impegno è registrato e la copertura è attestata?'),
('Gare e contratti', 'Affidamento diretto poco motivato, proroghe ripetute, penali non applicate', 'È scritto perché ho scelto questa procedura e questo operatore?'),
('Tributi', 'Avvisi notificati tardi, crediti lasciati prescrivere', 'La scadenza è in un calendario che vede anche un collega?'),
('Anagrafe e stato civile', 'Dati non verificati, certificati rilasciati a chi non ne ha titolo', 'Ho controllato sulla banca dati e non a memoria?'),
('Edilizia e attività produttive', 'Oneri calcolati male, termini scaduti, controlli non fatti', 'Il conteggio è allegato e qualcun altro può rifarlo?'),
('Personale', 'Indennità o permessi riconosciuti senza i requisiti', 'Quale norma o contratto lo prevede? È citato nell\'atto?'),
('Patrimonio e sociale', 'Canoni non riscossi, contributi dati senza verifiche', 'I requisiti sono documentati nel fascicolo?')))}</table>
{S('<b>Se segui progetti PNRR.</b> Per ritardi superiori al 10% imputabili al responsabile dell\'attuazione, la legge prevede una sanzione da 150 € fino a due annualità del trattamento economico lordo.', 'r t')}
{FO('Esempi per orientarsi: non ogni errore di questo tipo è colpa grave, decide sempre il caso concreto.')}</div>{FT(7)}</section>'''

p8 = alto(8, 's10', 70, '50% 31%', 'Il parere scritto che ti protegge', 'Chi segue il parere di un\'autorità competente non è in colpa grave. Lo dice la legge.', f'''
<h3>Il Comune può chiederlo alla Corte dei conti</h3><p>Comuni, Province e Città metropolitane possono chiedere un parere sulla <b>contabilità pubblica</b> alla sezione regionale di controllo. La richiesta la fa l'ente, non il singolo dipendente: proponila tu, per iscritto, al tuo responsabile.</p>
<div class="tre"><div><em>30 giorni</em><span>è il termine entro cui la sezione deve rispondere</span></div><div><em>Silenzio</em><span>vale come assenso alla soluzione proposta dall'ente. Se l'ente non ne ha proposta una, vale come no</span></div><div><em>Effetto</em><span>chi adotta un atto conforme al parere non risponde per colpa grave</span></div></div>
{S('<b>Il consiglio.</b> Nella richiesta scrivi sempre la soluzione che proponi: è quella che vale se la risposta non arriva.', 'v t')}
<h3>Un modello da adattare</h3>
<div class="om"><div class="mod" style="{strappo(71)}"><p><b>Al responsabile del servizio.</b> Oggetto: richiesta di parere su <u></u></p><p>Nel procedimento <u></u> la norma <u></u> può essere letta in modi diversi, con effetti differenti per l'ente.</p><p>Propongo questa soluzione: <u class="l"></u> per questi motivi: <u class="l"></u></p><p>Chiedo un parere scritto, o che l'ente lo richieda all'autorità competente. L'atto va adottato entro il <u></u></p><p>Allego i documenti. Data, firma e protocollo <u></u></p></div></div>''')

p9 = lato(9, 's7', False, '50% 50%', 'I cinque anni di prescrizione', 'Dopo questo termine la Corte dei conti non può più chiederti il danno.', f'''
<h3>Il conto parte dal fatto</h3><p>I cinque anni si contano <b>dal fatto dannoso</b>, non da quando qualcuno lo scopre.</p>
<div class="linea"><div><i></i><b>15 marzo 2026</b><span>il fatto</span></div><div><i class="w"></i><b>2029</b><span>la scoperta</span></div><div><i class="r"></i><b>15 marzo 2031</b><span>prescrizione</span></div></div>
<h3>L'eccezione</h3><p>Se il danno è stato nascosto con dolo, con un comportamento attivo o violando un obbligo di comunicazione, i cinque anni partono dalla scoperta.</p>
<h3>Davanti al giudice civile</h3><p>Valgono i termini del codice civile, che possono essere diversi e più lunghi.</p>
<h3>Vale anche per il passato</h3><p>Le nuove regole si applicano anche ai procedimenti già aperti, se alla data di entrata in vigore della legge non c'era una sentenza definitiva.</p>
{S('<b>Conserva i documenti.</b> Tieni copia di pareri, segnalazioni e motivazioni per tutto il tempo in cui ti potrebbero servire, anche se cambi ufficio.', 'v t')}''')

p10 = alto(10, 's8', 100, '50% 42%', 'L\'obbligo di polizza', 'Doveva partire a gennaio 2027. Il Governo ha approvato il rinvio, ma il rischio c\'è già oggi.', f'''
<div class="date">{S('<s>1° gennaio 2027</s>', 'c')}{S('1° gennaio 2028', 'v')}</div>
<div class="due"><div><h3>Chi riguarda</h3><p>Chi assume un incarico che comporta la <b>gestione di risorse pubbliche</b> ed è soggetto alla Corte dei conti. La polizza va stipulata <b>prima</b> di assumere l'incarico.</p></div>
<div><h3>Riguarda anche me?</h3><p>Un elenco ufficiale non esiste. Secondo i primi orientamenti conta quello che fai davvero, non la qualifica.</p></div></div>
<table class="sem"><tr><td class="a">Molto probabile</td><td>Dirigi un servizio, firmi impegni di spesa, sei responsabile di un procedimento o di un contratto</td></tr><tr><td class="b">Non ancora chiaro</td><td>Prepari gli atti ma non decidi, maneggi denaro o beni dell'ente</td></tr></table>
{S('<b>È rinviato l\'obbligo, non il rischio.</b> La responsabilità non dipende dalla polizza obbligatoria: per questo consigliamo a tutti di attivare la copertura già adesso.', 'r t')}
{FO('Rinvio approvato dal Consiglio dei ministri il 22 dicembre 2026 con il decreto Milleproroghe. Al 29 dicembre 2026 non ci risulta ancora la pubblicazione in Gazzetta Ufficiale, e il testo può cambiare con la conversione in legge. La tabella è una nostra lettura prudente, non un elenco di legge.')}''')

p11 = alto(11, 's9', 92, '50% 30%', 'La polizza CISL FP', 'La copertura base per la colpa grave è compresa nella tessera, senza costi aggiuntivi.', f'''
<div class="mass"><div><strong>300.000 €</strong><span>di massimale per ogni iscritto</span></div><div><strong>10 anni</strong><span>di retroattività: copre anche fatti già avvenuti, che oggi non conosci</span></div></div>
<div class="due"><div>{UL('<b>Senza franchigia</b>', '<b>Senza massimale aggregato:</b> quella somma non la dividi con nessuno', '<b>Spese legali</b> comprese nei limiti di polizza', '<b>Certificato personale</b> da scaricare', c='ok')}</div>
<div>{UL('<b>Vale alla Corte dei conti</b>', '<b>Vale davanti al giudice civile</b>', '<b>Comprende la rivalsa</b> del tuo ente', '<b>Per tutti:</b> dipendenti, funzionari, dirigenti', c='ok')}</div></div>
<h3>Le parole da conoscere</h3><p><b>Massimale:</b> la somma più alta che la compagnia paga. <b>Retroattività:</b> quanto indietro nel tempo può essere il fatto. <b>Aggregato:</b> una somma unica divisa tra tutti gli assicurati, che può finire. <b>Franchigia:</b> la parte che resta a tuo carico.</p>
<h3>Che cosa puoi aggiungere</h3><p>Massimale più alto, danni materiali, sicurezza sul lavoro, anticorruzione e trasparenza, attività dei tecnici, tutela legale. Il delegato ti aiuta a scegliere in base a quello che fai.</p>
{FO('La copertura vale finché sei iscritto e non copre il dolo. Fanno fede le condizioni di polizza pubblicate nell\'area riservata.')}''')

p12 = alto(12, 's10', 82, '50% 88%', 'Come attivarla e come scegliere', 'Le coperture del 2026 finiscono il 31 dicembre. Le nuove partono dal 1° gennaio 2027.', f'''
<h3>Attivala in quattro passi</h3><div class="pas"><ol><li><b>Prendi la tessera:</b> servono il numero di tessera e il numero di controllo</li><li><b>Entra nell'area riservata</b> su mag.fpcisl.it</li><li><b>Conferma la polizza</b> amministrativa e aggiungi le estensioni che ti servono</li><li><b>Scarica il certificato</b> e controlla che riporti il tuo nome e le date</li></ol><div class="qrs">{qr('https://mag.fpcisl.it')}<b>mag.fpcisl.it</b></div></div>
<h3>Sei domande da fare a ogni polizza</h3><ol class="cinque"><li><b>Vale anche davanti al giudice civile?</b> O solo dopo una condanna della Corte dei conti?</li><li><b>C'è un massimale aggregato?</b> Quante persone lo dividono?</li><li><b>Copre le richieste del mio stesso ente?</b> A volte è escluso.</li><li><b>Quanti anni di retroattività prevede?</b> Con meno di cinque resti in parte scoperto.</li><li><b>Chi rilascia il certificato?</b> Devono essere la compagnia o il broker.</li><li><b>Posso leggere il testo completo?</b> Senza parti oscurate: è un tuo diritto.</li></ol>''')

p13 = alto(13, 's6', 78, '92% 37%;background-size:165%', 'Se arriva una contestazione', 'Può essere una lettera dell\'ente, una richiesta di danni o un invito a dedurre della Procura contabile.', f'''
<div class="pas u"><ol><li><b>Non rispondere da solo.</b> Anche una mail scritta di fretta può pesare.</li><li><b>Segna la data</b> in cui l'hai ricevuta: i termini possono partire da lì.</li><li><b>Chiama subito il delegato,</b> che ti aiuta con la denuncia alla compagnia e con i tempi.</li><li><b>Raccogli i documenti:</b> atti, pareri, mail, segnalazioni, ordini di servizio.</li></ol></div>
<h3>Le domande più frequenti</h3><div class="faq">{''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in (('Preparo gli atti ma non li firmo. Rischio?', 'Può succedere: conta il contributo che hai dato, non solo la firma.'), ('La legge vale per fatti di prima del 2026?', 'Sì, se non c\'era già una sentenza definitiva.'), ('Se lascio il sindacato resto coperto?', 'No: la copertura vale finché sei iscritto.'), ('E se vado in pensione?', 'Nelle condizioni 2026 restavi coperto per altri 5 anni. Controlla quelle nuove.'), ('La polizza copre anche il dolo?', 'No, nessuna polizza copre chi causa il danno apposta.'), ('La mia assicurazione partecipa al giudizio?', 'Sì: la legge 1/2026 prevede che nei procedimenti sia chiamata anche la compagnia.')))}</div>''')

p14 = alto(14, 's11', 132, '50% 78%', 'Non sei da solo', 'Ogni giorno la tua firma tiene in piedi un pezzo di ente pubblico. Noi siamo accanto a chi firma.', f'''
<div class="fin"><div><h3>Per qualsiasi dubbio</h3><p>Contatta il tuo delegato di riferimento o scrivi a</p><p class="mail">fp.padova.rovigo@cisl.it</p><p class="ass"><b>Assistenza polizze:</b> assicurazionicislfp@magitaliagroup.com, <nobr>06 85306580</nobr></p></div>
<div class="qrs">{qr('https://mag.fpcisl.it')}<b>mag.fpcisl.it</b><span>attiva o controlla la polizza</span></div><div class="qrs">{qr('https://cislfp.it/iscriviti')}<b>cislfp.it/iscriviti</b><span>se non sei ancora iscritto</span></div></div>
{FO('<b>Fonti.</b> Legge 7 gennaio 2026, n. 1, articoli 1, 2, 4 e 6, che modifica la legge 14 gennaio 1994, n. 20. Cassazione, Sezioni Unite, ordinanza n. 24765 del 25 agosto 2026. Corte dei conti: Lombardia, parere n. 102/2026; Seconda sezione centrale d\'appello, ordinanza n. 9/2026. Consiglio dei ministri n. 203 del 22 dicembre 2026. Scheda «Colpa grave amministrativa» CISL FP dell\'8 gennaio 2026; massimale e retroattività aggiornati dalla CISL FP Padova Rovigo il 29 dicembre 2026.')}
{FO('Aggiornata al 29 dicembre 2026. La guida informa e non sostituisce le condizioni di polizza né un parere legale.')}''')

f = lambda n, p, w, s='normal': f"@font-face{{font-family:{n};font-weight:{w};font-style:{s};src:url('../font/{p}.ttf')}}"
css = f('BC', 'BarlowCondensed-Bold', 700) + ''.join(f('B', 'Barlow-' + p, w) for p, w in (('Regular', 400), ('Medium', 500), ('SemiBold', 600), ('Bold', 700))) + f('C', 'CormorantGaramond-Italic[wght]', '300 700', 'italic') + f'''
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}body{{font:400 11pt/1.42 B;color:#1a2a22;-webkit-print-color-adjust:exact}}
.pag{{position:relative;width:210mm;height:297mm;overflow:hidden;page-break-after:always;background:{CA}}}.pag:last-child{{page-break-after:auto}}.foto{{position:absolute;left:0;right:0;top:0;background-size:cover}}
.carta{{position:absolute;left:0;right:0;bottom:0;background:{CA};padding:10mm 14mm 0;display:flex;flex-direction:column;gap:4.4mm}}.col{{position:absolute;top:15mm;bottom:18mm;display:flex;flex-direction:column;gap:4mm}}
h1{{font:700 64pt/.92 BC;letter-spacing:-.8px;color:{CA};text-shadow:0 1mm 6mm rgba(0,30,18,.8)}}h2{{font:italic 600 36pt/.98 C;color:{VS};letter-spacing:-.3px}}h3{{font:700 17pt/1.1 BC;color:{V}}}h3.r{{color:{R}}}.sot{{font:500 12.6pt/1.4 B;margin-top:-2mm;color:#33463c}}
footer{{position:absolute;left:14mm;right:14mm;bottom:5mm;display:flex;align-items:center;gap:5mm;font-size:8.8pt;color:#5b6b63}}footer img{{height:11.5mm;background:#fff;padding:1mm 1.6mm}}footer b{{margin-left:auto}}footer b{{font:700 15pt/1 BC;color:{V}}}
.om{{filter:drop-shadow(.6mm 1mm 1.1mm rgba(0,25,14,.32));width:max-content;max-width:100%}}.om:has(.mod){{width:100%}}.st{{font:700 21pt/1.14 BC;padding:2.6mm 5mm 3mm;width:max-content;max-width:100%}}.st.v{{background:{V};color:#fff}}.st.r{{background:{R};color:#fff}}.st.c,.st.g{{background:#FBF6E9;color:{VS}}}.st.b{{background:#fff}}.st.t{{font:500 11.4pt/1.42 B;padding:4mm 6mm 4.2mm;width:auto}}
.due{{display:grid;grid-template-columns:1fr 1fr;gap:9mm}}ul{{list-style:none;margin-top:1.5mm}}li{{padding:1.7mm 0;border-top:.25mm solid #cdd0b8;line-height:1.36}}.due p{{margin-top:1.8mm}}.fonte{{font-size:8.8pt;line-height:1.4;color:#52625a}}
.lim{{display:grid;grid-template-columns:1fr 1.5fr;gap:8mm}}.lim strong,.mass strong{{display:block;font:700 44pt/1 BC;color:{V}}}.lim div,.mass div{{border-top:1mm solid {V};padding-top:1.5mm}}
table{{border-collapse:collapse;width:100%;margin-top:-1.5mm}}th{{font:600 9.4pt/1.25 B;text-align:left;vertical-align:bottom;padding:1.5mm 2mm 1.5mm 0;color:#445}}td{{font:700 16pt/1.1 BC;padding:2.4mm 2mm 2.4mm 0;border-top:.25mm solid #b9bfa6;white-space:nowrap}}td.v{{color:{V}}}td.r{{color:{R}}}
.porta{{display:grid;grid-template-columns:52mm 1fr;gap:8mm;align-items:stretch}}.pf{{background:url(foto/s5.jpg) 60% 72%/165%;min-height:52mm}}.porta p{{margin-top:1.8mm}}
.uff{{display:grid;gap:0;margin-top:-1.5mm}}.uff div{{display:grid;grid-template-columns:38mm 1fr;gap:5mm;border-top:.25mm solid #cdd0b8;padding:1.8mm 0;align-items:baseline}}.uff b{{font:700 14pt/1.1 BC;color:{VS}}}
.linea{{position:relative;display:flex;justify-content:space-between;margin:1mm 0}}.linea::before{{content:'';position:absolute;left:1mm;right:14mm;top:2.1mm;height:1mm;background:{V}}}.linea div{{position:relative}}.linea i{{display:block;width:5.2mm;height:5.2mm;border-radius:50%;background:{VS};margin-bottom:1.6mm}}.linea .w{{background:{CA};border:1mm solid {V}}}.linea .r{{background:{R}}}.linea b{{display:block;font:700 13.5pt/1.1 BC;white-space:nowrap}}.linea span{{font-size:10pt}}
.date{{display:flex;align-items:center;gap:5mm}}.date .st.v{{font-size:32pt}}s{{text-decoration-color:{R};text-decoration-thickness:1mm}}
.mass{{display:grid;grid-template-columns:1fr 1fr;gap:9mm}}.mass strong{{font-size:50pt}}.mass span{{font-weight:500}}.ok{{margin-top:0}}
.tre{{display:grid;grid-template-columns:repeat(3,1fr);gap:7mm;margin-top:-2mm}}.tre em{{font:700 38pt/1 BC;color:{R};display:block}}.tre b{{display:block;font:700 15pt/1.1 BC;color:{VS};margin:.5mm 0 1mm}}.tre span{{line-height:1.38;display:block;font-size:10.6pt}}
.mod{{background:#fff;padding:5mm 7mm 5.5mm}}.mod p{{margin:1.2mm 0;line-height:1.6}}.mod u{{display:inline-block;width:42mm;border-bottom:.3mm solid #7c8b83;height:4mm;text-decoration:none}}.mod u.l{{width:78mm}}
.cinque{{margin:-1.5mm 0 0 6mm}}.cinque li{{padding:1.15mm 0 1.15mm 1mm;border-top:.25mm solid #cdd0b8}}.cinque li::marker{{color:{R};font-weight:700}}
.fin{{display:grid;grid-template-columns:1fr 34mm 34mm;gap:7mm;align-items:start}}.mail{{font:700 19pt/1.3 BC;color:{V};white-space:nowrap}}.ass{{font-size:10pt;margin-top:1.5mm}}.qr{{width:29mm;height:29mm;display:block;margin-bottom:1.5mm}}.qrs b{{display:block;font:700 13pt/1.1 BC;color:{V}}}.qrs span{{font-size:9pt;line-height:1.3;display:block}}.lg{{width:38mm;background:#fff;padding:2mm}}
.min{{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm 8mm}}.min div{{border-top:1mm solid {V};padding-top:1.5mm}}.min strong{{display:block;font:700 25pt/1.05 BC;color:{V}}}.min span{{line-height:1.34;display:block;font-size:10.4pt}}.ind{{display:grid;grid-template-columns:1fr 1fr;grid-auto-flow:column;grid-template-rows:repeat(6,auto);gap:0 9mm;margin-top:-1mm}}.ind div{{display:flex;gap:4mm;border-top:.25mm solid #cdd0b8;padding:1.3mm 0}}.ind b{{font:700 13pt/1.25 BC;color:{R};width:7mm}}
.cfr td,.uf td,.sem td{{font:400 10.8pt/1.34 B;white-space:normal;vertical-align:top;padding:2.1mm 5mm 2.1mm 0}}.cfr th{{font:700 16pt/1.1 BC;color:{V}}}.cfr th.r{{color:{R}}}.cfr td:first-child,.uf td:first-child{{font:700 13pt/1.15 BC;color:{VS};width:36mm}}.uf td{{font-size:10pt;padding:1.9mm 5mm 1.9mm 0}}.uf td:nth-child(2){{width:68mm}}.uf th{{font:700 12.5pt/1.1 BC;color:{V}}}
.sem td:first-child{{font:700 13.5pt/1.2 BC;width:42mm;color:{R}}}.sem td.b{{color:#7a5a00!important}}.tre em{{font-size:24pt!important}}
.pas{{display:grid;grid-template-columns:1fr 34mm;gap:8mm;margin-top:-1mm}}.pas.u{{grid-template-columns:1fr}}.pas ol{{list-style:none;counter-reset:p}}.pas li{{counter-increment:p;position:relative;padding:1.7mm 0 1.7mm 10mm}}.pas li:first-child{{border-top:0}}.pas li::before{{content:counter(p);position:absolute;left:0;top:.9mm;font:700 20pt/1 BC;color:{R}}}
.faq{{display:grid;grid-template-columns:1fr 1fr;gap:0 9mm;margin-top:-1mm}}.faq div{{border-top:.25mm solid #cdd0b8;padding:2mm 0}}.faq b{{display:block;font:700 13pt/1.15 BC;color:{VS};margin-bottom:.6mm}}.faq span{{line-height:1.36;display:block;font-size:10.6pt}}
.cop{{background:url(foto/s1.jpg) 50% 0%/cover}}.cop .ct{{position:absolute;left:16mm;top:15mm;display:flex;flex-direction:column;gap:6mm}}.logo{{position:absolute;right:13mm;bottom:15mm}}.logo img{{width:38mm;display:block}}.giu{{position:absolute;left:13mm;bottom:15mm;display:flex;flex-direction:column;gap:1.5mm}}'''
if __name__ == '__main__':
    h = f'<!doctype html><html lang="it"><head><meta charset="utf-8"><title>Colpa grave negli enti locali. Guida pratica CISL FP Padova Rovigo</title><style>{css}</style></head><body>' + p1 + p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9 + p10 + p11 + p12 + p13 + p14 + '</body></html>'
    open(P('vademecum.html'), 'w').write(re.sub(r"(?<=[A-Za-zÀ-ÿ])'(?=[A-Za-zÀ-ÿ0-9])", '’', h))
    subprocess.run(['node', P('rendi.js')], check=True)
