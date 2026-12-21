"""Vademecum «Colpa grave: due binari, una tutela» -> PDF A4, due versioni di contatti.
    python3 crea.py            (genera html e PDF in output/ e le anteprime in lavoro/)"""
import os, math, subprocess, base64, io, sys
import qrcode, qrcode.image.svg
Q = os.path.dirname(os.path.abspath(__file__)); P = lambda *a: os.path.join(Q, *a)
V, VS, R, CH, LU = '#00633B', '#00321F', '#D6042B', '#E8F2ED', '#BFE3CF'

def qr(u):
    q = qrcode.QRCode(border=0, error_correction=qrcode.constants.ERROR_CORRECT_M); q.add_data(u); q.make(fit=True)
    m = q.get_matrix(); n = len(m)
    d = ''.join(f'M{x} {y}h1v1h-1z' for y, r in enumerate(m) for x, c in enumerate(r) if c)
    return f'<svg class="qr" viewBox="0 0 {n} {n}"><path d="{d}" fill="{VS}"/></svg>'

# ---------- copertina: un binario che si divide in due ----------
def copertina_svg():
    W, H, OR, BO = 210, 297, 118, 330           # mm: orizzonte e bordo
    pr = lambda X, z: (105 + X / (1 + .11 * z), OR + (BO - OR) / (1 + .11 * z))
    sm = lambda a: max(0, min(1, a)) ** 2 * (3 - 2 * max(0, min(1, a)))
    dev = lambda z, s: s * 9.0 * max(0, z - 2) ** 2 / (max(0, z - 2) + 16)
    G, o = 40, []
    zz = [i * .4 for i in range(0, 200)] + [80 * 1.06 ** i for i in range(0, 90)]
    def lato(s, off): return [pr(dev(z, s) + off, z) for z in zz]
    def poli(a, b, f, op=1): return f'<path d="M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in a + b[::-1]) + f'Z" fill="{f}" opacity="{op}"/>'
    for s in (-1, 1): o.append(poli(lato(s, -G * 1.75), lato(s, G * 1.75), '#0A4A30'))
    for s in (-1, 1):                              # traversine
        z = 0
        while z < 110:
            a, b = pr(dev(z, s) - G * 1.4, z), pr(dev(z, s) + G * 1.4, z)
            c, d = pr(dev(z + .34, s) + G * 1.4, z + .34), pr(dev(z + .34, s) - G * 1.4, z + .34)
            o.append('<path d="M' + 'L'.join(f'{x:.2f} {y:.2f}' for x, y in (a, b, c, d)) + 'Z" fill="#062A1B"/>'); z += 1.0
    for s, col in ((-1, '#FFFFFF'), (1, '#FF3B57')):
        for off in (-G, G):
            o.append(poli(lato(s, off - 2.6), lato(s, off + 2.6), col))
    return f'''<svg class="bg" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice">
<defs><linearGradient id="ci" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#00301E"/><stop offset="1" stop-color="#0B8A54"/></linearGradient>
<linearGradient id="te" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#0D6A44"/><stop offset="1" stop-color="#00301E"/></linearGradient></defs>
<rect width="{W}" height="{OR + .5}" fill="url(#ci)"/><rect y="{OR}" width="{W}" height="{H - OR}" fill="url(#te)"/>
{''.join(o)}</svg>'''

# ---------- schema del doppio binario ----------
BINARI = f'''<svg viewBox="0 0 740 250" class="schema">
<g fill="none" stroke-linecap="butt"><path d="M0 125H120C190 125 190 62 260 62H740" stroke="{V}" stroke-width="26"/><path d="M0 125H120C190 125 190 188 260 188H740" stroke="{R}" stroke-width="26"/>
<path d="M0 125H122" stroke="{VS}" stroke-width="26"/>
<path d="M0 125H120C190 125 190 62 260 62H740M0 125H120C190 125 190 188 260 188H740" stroke="#fff" stroke-width="2.5" stroke-dasharray="3 9"/></g>
<circle cx="60" cy="125" r="21" fill="#fff" stroke="{VS}" stroke-width="7"/>
<g font-family="BC" font-weight="800" fill="{VS}"><text x="2" y="88" font-size="23">Lo stesso fatto</text></g>
<g>{''.join(f'<circle cx="{x}" cy="{y}" r="13" fill="#fff" stroke="{c}" stroke-width="6"/>' for y, c in ((62, V), (188, R)) for x in (330, 520, 690))}</g>
<g font-family="B" font-weight="600" font-size="15.5" fill="#16241d" text-anchor="middle">
<text x="330" y="28">Procura contabile</text><text x="520" y="28">Corte dei conti</text><text x="672" y="28">con tetto</text>
<text x="330" y="231">Amministrazione</text><text x="520" y="231">Giudice civile</text><text x="672" y="231">senza tetto</text></g></svg>'''

def barra(nome, danno, lorda):
    a, b = danno * .3, lorda * 2; m = min(a, b); f = lambda x: f'{x:,.0f}'.replace(',', '.') + ' €'
    pc = m / danno * 100
    return f'''<div class="es"><div class="et"><b>{nome}</b><span>Danno accertato {f(danno)} · retribuzione lorda annua {f(lorda)}</span></div>
<div class="bar"><i style="width:{max(pc, 12):.1f}%"></i></div>
<div class="esv"><div><strong>{f(m)}</strong><span>il massimo davanti alla Corte dei conti</span></div><div class="r"><strong>{f(danno - m)}</strong><span>la parte che l'amministrazione può ancora chiedere al giudice civile</span></div></div>
<p>Il 30% sarebbe {f(a)}, il doppio della retribuzione {f(b)}: vale il più basso dei due.</p></div>'''

def pagina(n, titolo, corpo, cls=''):
    return f'''<section class="pag {cls}"><div class="rot"><i></i><i></i></div>
<header><span class="staz"></span><h2>{titolo}</h2></header><div class="corpo">{corpo}</div>
<footer><span>Colpa grave: due binari, una tutela</span><b>{n}</b></footer></section>'''

def documento(ver):
    if ver == 'AOUP':
        sede = 'AOUP Padova'
        cont = '''<div class="ct uno"><h4>Azienda Ospedale-Università di Padova</h4><p><b>Achille Pagliaro</b> 391 127 1018</p><p><b>Giovanna Vullo</b> 389 928 5301</p><p>cisl.fp@aopd.veneto.it</p></div>'''
    else:
        sede = 'Padova Rovigo'
        cont = '''<div class="ct"><h4>AOUP Padova</h4><p><b>Achille Pagliaro</b> 391 127 1018</p><p><b>Giovanna Vullo</b> 389 928 5301</p><p>cisl.fp@aopd.veneto.it</p></div>
<div class="ct"><h4>ULSS 6 Euganea</h4><p><b>Fabio Turato</b> 335 686 5715</p><p><b>Brenda Bergo</b> 339 313 5967</p><p><b>Emiliano Bedon</b> 346 743 0752</p><p><b>Alessandro Piovan</b> 335 746 9671</p></div>
<div class="ct"><h4>ULSS 5 Polesana</h4><p><b>Carlo Cogo</b> 335 109 9506</p></div><div class="ct"><h4>IOV</h4><p><b>Fabio Turato</b> 335 686 5715</p></div>'''
    cop = f'''<section class="pag cop">{copertina_svg()}<div class="logo"><img src="logo.png"></div>
<div class="tit"><h1>Colpa grave</h1><p class="sot">Due binari, una tutela</p></div>
<div class="bott"><div class="bl"><b>Corte dei conti</b><span>il danno ha un tetto</span></div><div class="br"><b>Giudice civile</b><span>nessun tetto</span></div></div>
<div class="fas"><b>Vademecum per chi lavora nella sanità pubblica</b><span>La legge 1/2026, l'obbligo di polizza dal 1° gennaio 2027, la copertura per gli iscritti</span></div></section>'''
    p2 = pagina(2, 'In un minuto', f'''<p class="lead">Dal 22 gennaio 2026 la legge n. 1 mette un tetto a quanto la Corte dei conti può chiedere a chi sbaglia per colpa grave. Però l'amministrazione può andare anche dal giudice civile, dove quel tetto non c'è.</p>
<div class="num4"><div><strong>30%</strong><span>del danno accertato: il massimo che la Corte dei conti può mettere a carico di chi ha sbagliato per colpa grave</span></div>
<div><strong>2×</strong><span>la retribuzione lorda annua: il secondo limite. Tra i due vale il più basso</span></div>
<div><strong>5 anni</strong><span>dal fatto: poi l'azione della Corte dei conti è prescritta, salvo occultamento doloso</span></div>
<div class="ro"><strong>1.1.2027</strong><span>parte l'obbligo di polizza per chi assume incarichi di gestione di risorse pubbliche</span></div></div>
<h3>Che cosa fare adesso</h3><ol class="passi"><li><b>Controlla se la tua copertura è attiva.</b> Quella compresa nella tessera va attivata nell'area riservata e confermata ogni anno.</li>
<li><b>Segnati il 31 dicembre 2026.</b> Le polizze colpa grave in corso scadono quel giorno; le nuove partono dal 1° gennaio 2027.</li>
<li><b>Scarica il certificato assicurativo</b> e conservalo: è la prova della tua copertura.</li>
<li><b>Hai incarichi con responsabilità di spesa?</b> Valuta con il delegato un massimale più alto.</li></ol>''')
    p3 = pagina(3, "Quando è colpa grave", '''<p class="lead">Un errore, da solo, non basta. La legge 1/2026 ha scritto nero su bianco che cosa conta come colpa grave davanti alla Corte dei conti.</p>
<div class="due"><div class="col no"><h3>È colpa grave</h3><ul><li>Violare in modo manifesto le norme da applicare</li><li>Travisare il fatto</li><li>Affermare un fatto che gli atti escludono senza alcun dubbio</li><li>Negare un fatto che risulta senza alcun dubbio dagli atti</li></ul></div>
<div class="col si"><h3>Non è colpa grave</h3><ul><li>Seguire gli indirizzi prevalenti dei giudici</li><li>Seguire il parere di un'autorità competente</li></ul></div></div>
<h3>Che cosa pesa nella valutazione</h3><div class="tre"><div><b>Quanto era chiara la norma</b><span>Una regola confusa pesa meno di una precisa.</span></div><div><b>Quanto era inescusabile</b><span>Contano le condizioni in cui hai agito.</span></div><div><b>Quanto è grave l'inosservanza</b><span>Una svista non è una violazione macroscopica.</span></div></div>
<div class="nota"><b>Se c'è dolo o arricchimento illecito</b> i limiti della legge non si applicano, e nessuna polizza copre chi ha agito apposta.</div>
<div class="nota ver"><b>Il consiglio pratico.</b> Metti per iscritto dubbi, carenze e richieste di indicazioni. La legge tiene conto anche del concorso dell'amministrazione nel danno: ciò che hai segnalato può fare la differenza.</div>''')
    p4 = pagina(4, 'Il tetto: come si calcola', f'''<p class="lead">Davanti alla Corte dei conti ci sono due limiti insieme: <b>non più del 30% del danno</b> e, comunque, <b>non più del doppio della retribuzione lorda</b> dell'anno in cui è iniziata la condotta, di quello prima o di quello dopo.</p>
{barra('Esempio 1', 20000, 30000)}{barra('Esempio 2', 400000, 30000)}
<div class="nota"><b>Attenzione al secondo esempio.</b> Il massimale base di 250.000 € copre ampiamente la parte della Corte dei conti (60.000 €), ma non un'intera richiesta civile da 400.000 €. Chi gestisce appalti, acquisti o somme importanti dovrebbe valutare l'estensione.</div>
<p class="fonte">Importi inventati per spiegare il calcolo. Il tetto è contestato: con l'ordinanza n. 9/2026 la Corte dei conti (Seconda sezione centrale d'appello) ha chiesto alla Corte costituzionale di valutarne la legittimità. Al 21 dicembre 2026 non ci risulta una decisione.</p>''')
    p5 = pagina(5, 'Il doppio binario', f'''<p class="lead">Per lo stesso fatto possono partire due procedimenti diversi. Le Sezioni Unite della Cassazione lo hanno ribadito il 25 agosto 2026: le due azioni tutelano interessi diversi e possono convivere.</p>
{BINARI}
<table><tr><th></th><th class="v">Corte dei conti</th><th class="r">Giudice civile</th></tr>
<tr><td>Chi agisce</td><td>La Procura contabile</td><td>L'amministrazione danneggiata</td></tr>
<tr><td>Quanto può chiedere</td><td>Al massimo il 30% del danno e il doppio della retribuzione</td><td>L'intero danno, secondo il codice civile</td></tr>
<tr><td>Entro quando</td><td>5 anni dal fatto</td><td>I termini del codice civile, che sono altri</td></tr></table>
<h3>Perché l'amministrazione può andare avanti</h3><p>Se la Corte dei conti riconosce solo una parte del danno, il resto rimane scoperto. C'è chi sostiene che l'ente non possa semplicemente rinunciarci, e che i dirigenti che non provano a recuperarlo rischino di risponderne a loro volta. Su questo punto non c'è ancora una regola certa.</p>
<div class="nota ver"><b>Che cosa significa per te.</b> Una polizza che paga solo dopo una condanna della Corte dei conti protegge un binario su due.</div>''')
    p6 = pagina(6, 'Cinque anni, da quando', '''<p class="lead">Prima della riforma si discuteva se i cinque anni partissero dal fatto o da quando il danno veniva scoperto. Ora la legge è chiara: <b>si parte dal fatto</b>, anche se l'amministrazione lo scopre più tardi.</p>
<svg viewBox="0 0 740 190" class="schema"><g font-family="B" font-weight="600" font-size="15.5" fill="#16241d">
<path d="M30 95H710" stroke="#C9D8D0" stroke-width="14"/><path d="M90 95H590" stroke="#00633B" stroke-width="14"/>
<g fill="#fff" stroke="#00633B" stroke-width="5">'''+''.join(f'<circle cx="{90+i*100}" cy="95" r="9"/>' for i in range(1,5))+'''</g>
<circle cx="90" cy="95" r="16" fill="#fff" stroke="#00321F" stroke-width="7"/><circle cx="590" cy="95" r="16" fill="#D6042B" stroke="#fff" stroke-width="4"/>
<text x="90" y="58" text-anchor="middle">Il fatto</text><text x="590" y="58" text-anchor="middle">Prescrizione</text>'''+''.join(f'<text x="{90+i*100}" y="138" text-anchor="middle">{i}{"° anno"}</text>' for i in range(1,6))+'''<text x="390" y="172" text-anchor="middle" font-weight="500" fill="#4b5b53">Il danno può essere scoperto in qualunque momento: il conto non riparte</text></g></svg>
<div class="nota"><b>L'eccezione.</b> Se il danno è stato nascosto con dolo, con una condotta attiva o violando un obbligo di comunicazione, i cinque anni partono dalla scoperta.</div>
<h3>Retroattività e postuma, in parole semplici</h3><div class="due"><div class="col si"><h4>Retroattività</h4><p>Quanto indietro nel tempo può essere il fatto. Con 5 anni sei coperto se la richiesta arriva oggi per un errore di quattro anni fa.</p></div>
<div class="col si"><h4>Postuma</h4><p>Per quanto tempo resti coperto dopo aver smesso di lavorare. Serve a chi va in pensione: la richiesta può arrivare dopo.</p></div></div>
<div class="nota ver"><b>Un esempio.</b> Fatto del 10 marzo 2026: davanti alla Corte dei conti si prescrive il 10 marzo 2031, anche se l'azienda se ne accorge nel 2030. L'azione civile segue invece i termini del codice civile, che possono essere più lunghi.</div><p>La polizza amministrativa in convenzione ha di base <b>5 anni di retroattività e 5 di postuma</b>: la stessa misura della prescrizione contabile. Quella sanitaria arriva a 10 e 10.</p>''')
    p7 = pagina(7, "L'obbligo dal 1° gennaio 2027", '''<p class="lead">La legge dice che chiunque assuma un incarico che comporta <b>la gestione di risorse pubbliche</b>, e per questo risponde alla Corte dei conti, deve avere una polizza per colpa grave prima di iniziare. Il decreto Milleproroghe ha rinviato l'obbligo al 1° gennaio 2027.</p>
<h3>Riguarda anche me?</h3><div class="sem"><div class="s1"><b>Sì, con ogni probabilità</b><span>Hai poteri di gestione: dirigi, firmi atti di spesa, sei responsabile di un procedimento o di un contratto.</span></div>
<div class="s2"><b>Non è ancora chiaro</b><span>Non decidi le spese, ma usi, custodisci o ordini beni e risorse dell'azienda.</span></div>
<div class="s3"><b>Obbligo già in vigore</b><span>Eserciti una professione sanitaria: la copertura per colpa grave è già prevista dalla legge 24/2017 (Gelli).</span></div></div>
<h3>Che cosa dice la Corte dei conti</h3><p>Conta <b>quello che fai davvero</b>, non la qualifica: è un criterio funzionale. Nel parere n. 102/2026 la Sezione Lombardia ha anche lasciato intendere che l'obbligo riguarderà soprattutto chi ha funzioni gestionali in senso proprio. Un elenco ufficiale dei destinatari però non esiste.</p>
<div class="nota ver"><b>Il nostro consiglio.</b> In attesa di un chiarimento, attiva la copertura comunque. Non perché sia obbligatoria per tutti, ma perché il rischio c'è a prescindere dall'obbligo e per gli iscritti la polizza base è compresa nella tessera.</div>
<div class="nota"><b>Una novità da conoscere.</b> Dal 2027, nei procedimenti per danno patrimoniale anche l'assicurazione dovrà essere chiamata in causa.</div>''')
    p8 = pagina(8, 'La copertura CISL FP', '''<p class="lead">Due polizze, a seconda del rischio. La base è compresa nella tessera, senza costi aggiuntivi, e si attiva nell'area riservata.</p>
<table class="pol"><tr><th></th><th class="v">Amministrativa</th><th class="v2">Sanitaria</th></tr>
<tr><td>Per chi</td><td>Dipendenti, funzionari, dirigenti</td><td>Professionisti e operatori sanitari, medici esclusi</td></tr>
<tr><td>Massimale</td><td><strong>250.000 €</strong></td><td><strong>250.000 €</strong></td></tr>
<tr><td>Massimale aggregato</td><td>Assente</td><td>Assente</td></tr><tr><td>Franchigia</td><td>Nessuna</td><td>Nessuna</td></tr>
<tr><td>Retroattività</td><td>5 anni</td><td>10 anni</td></tr><tr><td>Postuma</td><td>5 anni</td><td>10 anni</td></tr>
<tr><td>Si può estendere</td><td>Massimale fino a 5 milioni, retroattività illimitata, postuma 10 anni</td><td>Massimali più alti con le integrative</td></tr>
<tr><td>Compagnia</td><td>Lloyd's</td><td>Lloyd's</td></tr></table>
<h3>Su entrambi i binari</h3><p>La polizza amministrativa opera davanti alla Corte dei conti e per la rivalsa dell'ente, e vale anche in caso di condanna da parte di altri organi di giustizia civile e amministrativa dello Stato.</p>
<h3>Che cosa si può aggiungere alla polizza amministrativa</h3><div class="tag"><span>Danni materiali fino a 500.000 €, mezzi compresi</span><span>Sicurezza sul lavoro, d.lgs. 81/2008</span><span>Responsabile anticorruzione e trasparenza</span><span>Responsabilità professionale dei tecnici</span><span>Attività di dirigente sindacale</span><span>Tutela legale civile e penale</span></div>
<div class="nota"><b>Vale finché sei iscritto.</b> Se lasci il sindacato, la copertura decade nello stesso momento.</div>
<p class="fonte">Condizioni della convenzione 2026. Per il 2027 fanno fede le condizioni di polizza pubblicate nell'area riservata.</p>''')
    cas = lambda n, a, on: ''.join(f'<i class="{"on" if j < on else ""}"></i>' for j in range(n))
    p9 = pagina(9, 'Sette domande a ogni polizza', f'''<p class="lead">Prima di firmare una polizza, o di fidarti di un volantino, chiedi le condizioni ufficiali della compagnia e controlla questi punti.</p>
<ol class="check"><li><b>Mi danno un certificato personale?</b> Deve rilasciarlo la compagnia o il broker. Una dichiarazione del sindacato non è un certificato assicurativo.</li>
<li><b>C'è un massimale aggregato?</b> Se c'è, cerca la cifra e chiedi quante persone lo dividono.</li>
<li><b>Vale anche davanti al giudice civile?</b> O paga solo dopo una sentenza della Corte dei conti?</li>
<li><b>Copre le richieste del mio ente?</b> È il primo che può chiederti i danni: controlla che non sia tra i «terzi esclusi».</li>
<li><b>Ci sono limiti più bassi nascosti?</b> Per esempio per i danni materiali o ai mezzi.</li>
<li><b>Quanti anni di retroattività e di postuma?</b> Con meno di cinque anni resti scoperto su una parte del rischio.</li>
<li><b>Posso leggerla tutta?</b> Se ti danno una polizza con parti oscurate, chiedila integrale: è un tuo diritto.</li></ol>
<h3>Il massimale aggregato, visto da vicino</h3><div class="due agg"><div class="col si"><h4>Senza aggregato</h4><div class="pers">{''.join('<span><em></em><u></u></span>' for _ in range(8))}</div><p>Ognuno ha il suo massimale intero.</p></div>
<div class="col no"><h4>Con aggregato</h4><div class="pers cond">{''.join('<span><em></em></span>' for _ in range(8))}</div><div class="unico"></div><p>Una sola somma per tutti: quando finisce, finisce per tutti.</p></div></div>
<div class="nota ver"><b>La convenzione CISL FP</b> prevede un certificato personale rilasciato da un soggetto abilitato, nessun massimale aggregato e la copertura della rivalsa dell'ente. Fai le stesse sette domande anche a noi: è giusto così.</div>''')
    p10 = pagina(10, 'Come si attiva', f'''<div class="att"><ol class="passi gr"><li><b>Entra nell'area riservata</b> con numero di tessera e numero di controllo, dal sito cislfp.it.</li><li><b>Scegli la polizza</b> amministrativa o sanitaria. In dubbio, chiedi al delegato.</li><li><b>Conferma l'attivazione</b> e, se serve, aggiungi le estensioni.</li><li><b>Scarica il certificato</b> e tienilo con i documenti di lavoro.</li></ol>
<div class="qrs">{qr('https://mag.fpcisl.it')}<b>mag.fpcisl.it</b><span>il portale delle polizze</span></div></div>
<div class="cal"><div><strong>31 dicembre 2026</strong><span>scadono le polizze colpa grave in corso</span></div><div class="ro"><strong>1° gennaio 2027</strong><span>partono le nuove coperture e l'obbligo di legge</span></div><div><strong>Ogni anno</strong><span>l'attivazione va confermata: per il 2026 il termine era il 31 gennaio</span></div></div>
<div class="nota"><b>Ti è arrivata una contestazione?</b> Non aspettare e non rispondere da solo. Chiama subito il delegato: ti aiuta a denunciare il sinistro dal portale e a capire i tempi.</div>
<h3>Il tuo delegato di riferimento</h3><div class="cts {'solo' if ver == 'AOUP' else ''}">{cont}</div>
<p class="ass"><b>Assistenza polizze:</b> assicurazionicislfp@magitaliagroup.com, 06 85306580</p>
<div class="fonti"><b>Fonti.</b> Legge 7 gennaio 2026 n. 1, che modifica l'art. 1 della legge 20/1994. D.l. 200/2025 convertito dalla legge 26/2026 (rinvio al 1° gennaio 2027). Cassazione, Sezioni Unite, ord. n. 24765 del 25 agosto 2026. Corte dei conti, Lombardia, parere n. 102/2026; Seconda sezione centrale d'appello, ord. n. 9/2026. Legge 24/2017. Schede CISL FP sulla colpa grave, 8 gennaio 2026, e avvisi del portale MAG letti il 21 dicembre 2026. Il vademecum informa e non sostituisce le condizioni di polizza né un parere legale.</div>''', 'ult')
    css = f'''@font-face{{font-family:BC;font-weight:600;src:url(font/BarlowCondensed-SemiBold.ttf)}}@font-face{{font-family:BC;font-weight:700;src:url(font/BarlowCondensed-Bold.ttf)}}@font-face{{font-family:BC;font-weight:800;src:url(font/BarlowCondensed-ExtraBold.ttf)}}
@font-face{{font-family:B;font-weight:400;src:url(font/Barlow-Regular.ttf)}}@font-face{{font-family:B;font-weight:500;src:url(font/Barlow-Medium.ttf)}}@font-face{{font-family:B;font-weight:600;src:url(font/Barlow-SemiBold.ttf)}}@font-face{{font-family:B;font-weight:700;src:url(font/Barlow-Bold.ttf)}}
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}body{{font:400 10.6pt/1.42 B;color:#16241d;-webkit-print-color-adjust:exact}}
.pag{{position:relative;width:210mm;height:297mm;overflow:hidden;page-break-after:always;background:#fff;padding:0 16mm 0 34mm}}.pag:last-child{{page-break-after:auto}}
.rot{{position:absolute;left:13mm;top:0;bottom:0;width:9mm;background:repeating-linear-gradient(180deg,{CH} 0 2.2mm,#fff 2.2mm 6mm)}}.rot i{{position:absolute;top:0;bottom:0;width:1.8mm;background:{V};left:1mm}}.rot i+i{{left:auto;right:1mm;background:{R}}}
header{{padding-top:17mm;position:relative}}.staz{{position:absolute;left:-23mm;top:18.2mm;width:13mm;height:13mm;border-radius:50%;background:#fff;border:2.6mm solid {VS}}}
h2{{font:800 41pt/1 BC;color:{VS};letter-spacing:-.4px}}h3{{font:700 18pt/1.1 BC;color:{V};margin-top:1mm}}h4{{font:700 14.5pt/1.1 BC;color:{VS}}}
.corpo{{margin-top:6mm;display:flex;flex-direction:column;gap:4.4mm}}.lead{{font-size:13pt;line-height:1.4;font-weight:500;color:#22362c}}.lead b{{color:{V}}}
footer{{position:absolute;left:34mm;right:16mm;bottom:8mm;display:flex;justify-content:space-between;align-items:baseline;font-size:8.6pt;color:#5b6b63}}footer b{{font:800 15pt/1 BC;color:{VS}}}
.num4{{display:grid;grid-template-columns:1fr 1fr;gap:3.5mm}}.num4>div{{background:{V};color:#fff;padding:5mm 5.5mm 5.5mm;min-height:43mm}}.num4>div:nth-child(2){{background:{VS}}}.num4>div:nth-child(3){{background:{CH};color:{VS}}}.num4 .ro{{background:{R}}}.num4 strong{{display:block;font:800 47pt/1 BC;margin-bottom:2mm}}.num4 span{{font-size:11pt;line-height:1.35;font-weight:500;display:block}}
.passi,.check{{list-style:none;counter-reset:p}}.passi li,.check li{{counter-increment:p;position:relative;padding:0 0 3mm 12mm}}.passi li::before,.check li::before{{content:counter(p);position:absolute;left:0;top:-.6mm;font:800 22pt/1 BC;color:{R};width:9mm}}.passi li:last-child{{padding-bottom:0}}
.due{{display:grid;grid-template-columns:1fr 1fr;gap:4mm}}.col{{padding:5mm 5.5mm;background:{CH}}}.col.no{{background:#FCEBEE}}.col.no h3,.col.no h4{{color:{R}}}.col ul{{list-style:none;margin-top:2.5mm}}.col li{{padding:1.7mm 0;border-top:.3mm solid rgba(0,50,31,.16);font-weight:500}}.col p{{margin-top:1.5mm}}
.tre{{display:grid;grid-template-columns:repeat(3,1fr);gap:4mm}}.tre div{{border-top:1.2mm solid {V};padding-top:2.5mm}}.tre b{{display:block;font:700 13.5pt/1.15 BC;color:{VS};margin-bottom:1mm}}
.nota{{background:#FCEBEE;padding:4mm 5mm;line-height:1.42}}.nota b{{color:#A90322}}.nota.ver{{background:{V};color:#fff}}.nota.ver b{{color:#fff}}
.es{{border-top:.4mm solid #b9ccc2;padding-top:3.5mm}}.et{{display:flex;justify-content:space-between;align-items:baseline}}.et b{{font:700 16pt/1 BC;color:{VS}}}.et span{{font-weight:500}}.bar{{height:11mm;background:{R};margin:3mm 0 2.5mm}}.bar i{{display:block;height:100%;background:{V};border-right:1mm solid #fff}}.esv{{display:grid;grid-template-columns:1fr 1fr;gap:5mm}}.esv strong{{display:block;font:800 29pt/1 BC;color:{V}}}.esv .r strong{{color:{R}}}.esv span{{font-size:10pt}}.es p{{margin-top:2mm;color:#4b5b53}}
.fonte{{font-size:8.8pt;line-height:1.4;color:#4b5b53}}.schema{{width:100%;display:block}}
table{{width:100%;border-collapse:collapse;font-size:10.4pt}}th{{font:700 15pt/1 BC;text-align:left;color:#fff;padding:2.6mm 3.5mm}}th.v{{background:{V}}}th.r{{background:{R}}}th.v2{{background:{VS}}}td{{padding:2.35mm 3.5mm;border-bottom:.3mm solid #c9d8d0;vertical-align:top}}td:first-child{{font-weight:700;color:{VS};padding-left:0;width:36mm}}td+td{{width:62mm}}.pol strong{{font:800 20pt/1 BC;color:{V}}}
.sem{{display:grid;gap:2mm}}.sem div{{display:grid;grid-template-columns:47mm 1fr;gap:5mm;align-items:center;padding:3.6mm 5mm;background:{CH}}}.sem b{{font:700 14.5pt/1.1 BC}}.s1{{background:{VS}!important;color:#fff}}.s3{{background:{V}!important;color:#fff}}
.tag{{display:flex;flex-wrap:wrap;gap:2mm}}.tag span{{border:.5mm solid {V};color:{VS};font-weight:600;font-size:9.8pt;padding:1.2mm 3mm}}
.check li{{padding-bottom:2.5mm}}.pers{{display:grid;grid-template-columns:repeat(8,1fr);gap:1mm;margin:3mm 0 0}}.pers span{{display:flex;flex-direction:column;align-items:center;gap:1.2mm}}.pers em{{width:4.6mm;height:4.6mm;border-radius:50%;background:{VS}}}.pers u{{width:5mm;height:12mm;background:{V}}}.unico{{height:12mm;margin-top:1.2mm;background:linear-gradient(90deg,{R} 0 22%,#f3c3cb 22%)}}
.att{{display:grid;grid-template-columns:1fr 36mm;gap:8mm}}.qrs{{text-align:center;font-size:9pt}}.qr{{width:34mm;height:34mm;display:block;margin:0 auto 2mm}}.qrs b{{display:block;font:700 13pt/1.1 BC;color:{V}}}
.cal{{display:grid;grid-template-columns:repeat(3,1fr)}}.cal div{{background:{V};color:#fff;padding:4mm 4.5mm}}.cal div+div+div{{background:{VS}}}.cal .ro{{background:{R}}}.cal strong{{display:block;white-space:nowrap;font:800 16pt/1 BC;margin-bottom:1.5mm}}.cal span{{font-size:9.8pt;line-height:1.3;display:block}}
.cts{{display:grid;grid-template-columns:1fr 1fr;gap:3mm 8mm}}.cts.solo{{grid-template-columns:1fr}}.ct{{border-top:1mm solid {V};padding-top:2mm}}.ct h4{{color:{V}}}.ct p{{line-height:1.5;white-space:nowrap}}.uno p{{font-size:14pt}}.uno h4{{font-size:18pt;margin-bottom:1mm}}.fonti{{font-size:7.9pt;line-height:1.38;color:#4b5b53}}.ult .corpo{{gap:3.7mm}}
.cop{{padding:0;color:#fff}}.bg{{position:absolute;inset:0;width:100%;height:100%}}.logo{{position:absolute;left:14mm;top:13mm;background:#fff;padding:3mm 4.5mm}}.logo img{{height:16mm;display:block}}
.tit{{position:absolute;left:14mm;right:10mm;top:40mm}}h1{{font:800 107pt/.86 BC;letter-spacing:-2px}}.sot{{font:600 33pt/1 BC;margin-top:9mm;color:{LU}}}
.bott>div{{position:absolute;top:101.5mm;font-size:12pt;line-height:1.25;font-weight:500}}.bott b{{display:block;font:700 20pt/1 BC;margin-bottom:.8mm}}.bl{{left:14mm}}.br{{right:14mm;text-align:right}}
.fas{{position:absolute;left:0;right:0;bottom:0;background:#fff;color:{VS};padding:7mm 14mm 8mm}}.fas b{{display:block;font:700 22pt/1.05 BC;color:{V}}}.fas span{{font-size:12pt;font-weight:500}}'''
    return f'<!doctype html><html lang="it"><head><meta charset="utf-8"><title>Colpa grave: due binari, una tutela. Vademecum CISL FP {sede}</title><style>{css}</style></head><body>{cop}{p2}{p3}{p4}{p5}{p6}{p7}{p8}{p9}{p10}</body></html>'

for ver, nome in (('PROV', 'Vademecum_colpa_grave_CISL_FP_Padova_Rovigo'), ('AOUP', 'Vademecum_colpa_grave_AOUP_Padova')):
    import re; open(P(f'vademecum_{ver}.html'), 'w').write(re.sub(r"(?<=[A-Za-zÀ-ÿ])'(?=[A-Za-zÀ-ÿ0-9])", '’', documento(ver)))
    subprocess.run(['node', P('rendi.js'), P(f'vademecum_{ver}.html'), P('output', nome + '.pdf'), ver], check=True)
