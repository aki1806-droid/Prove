"""Vademecum «Una goccia d'inchiostro» (colpa grave, enti locali): 8 pagine A4, immagini del video, nessun costo.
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
def alto(n, foto, h, pos, tit, sot, corpo):
    return f'''<section class="pag"><div class="foto" style="height:{h}mm;background-image:url(foto/{foto}.jpg);background-position:{pos}"></div>
<div class="carta" style="top:{h - 13}mm;{strappo(n, giu=False, lati=False, a=2.6)}"><h2>{tit}</h2><p class="sot">{sot}</p>{corpo}</div><footer><span>Una goccia d'inchiostro. Colpa grave negli enti locali</span><b>{n}</b></footer></section>'''
def lato(n, foto, dx, pos, tit, sot, corpo, w=68):
    b = f'right:0;width:{w}mm' if dx else f'left:0;width:{w}mm'; c = f'left:14mm;right:{w + 8}mm' if dx else f'left:{w + 8}mm;right:14mm'
    return f'''<section class="pag"><div class="foto" style="top:0;bottom:0;{b};background-image:url(foto/{foto}.jpg);background-position:{pos}"></div>
<div class="col" style="{c}"><h2>{tit}</h2><p class="sot">{sot}</p>{corpo}</div><footer style="{c}"><span>Una goccia d'inchiostro. Colpa grave negli enti locali</span><b>{n}</b></footer></section>'''

p1 = f'''<section class="pag cop"><div class="ct"><h1>Una goccia<br>d'inchiostro</h1>{S('Colpa grave: che cosa sapere<br>se lavori in un ente locale', 'g')}</div>
<div class="logo">{S('<img src="../logo.png">', 'b')}</div><div class="giu">{S('Vademecum per il personale amministrativo', 'v')}{S('di Comuni, Province e Unioni di Comuni', 'c')}</div></section>'''

p2 = alto(2, 's3', 132, '50% 42%', 'Non ogni errore è colpa grave', 'Un termine sfuggito, un calcolo sbagliato, una firma messa di fretta. Per la legge 1/2026 la colpa grave è qualcosa di più preciso.', f'''
<div class="due"><div><h3 class="r">È colpa grave</h3><ul><li>la violazione manifesta delle norme</li><li>il travisamento dei fatti</li><li>affermare un fatto che gli atti escludono senza alcun dubbio, o negarne uno che provano</li></ul></div>
<div><h3>Non è colpa grave</h3><ul><li>seguire gli orientamenti prevalenti dei giudici</li><li>seguire il parere di un'autorità competente</li></ul><p>Contano anche quanto era chiara la norma e quanto era grave la violazione.</p></div></div>
{S('<b>In pratica.</b> Quando una norma è dubbia, la tua difesa comincia prima della firma: chiedi un parere, scrivi perché hai deciso così e conserva tutto nel fascicolo.', 'v t')}
<p class="fonte">Se c'è dolo, cioè se il danno è voluto, i limiti di cui parliamo nelle prossime pagine non valgono e nessuna polizza copre.</p>''')

p3 = alto(3, 's4', 100, '50% 46%', 'Il primo argine: la Corte dei conti', 'Per la colpa grave la somma che puoi essere condannato a pagare ha due limiti. Vale sempre il più basso.', f'''
<div class="lim"><div><strong>30%</strong><span>del danno accertato</span></div><div><strong>2 annualità</strong><span>il doppio della tua retribuzione lorda annua</span></div></div>
<h3>Due esempi, con 28.000 € lordi l'anno</h3>
<table><tr><th>Danno</th><th>Il 30%</th><th>Il doppio della retribuzione</th><th>Massimo alla Corte dei conti</th><th>Resta fuori dal tetto</th></tr>
<tr><td>100.000 €</td><td>30.000 €</td><td>56.000 €</td><td class="v">30.000 €</td><td class="r">70.000 €</td></tr><tr><td>300.000 €</td><td>90.000 €</td><td>56.000 €</td><td class="v">56.000 €</td><td class="r">244.000 €</td></tr></table>
<div class="porta"><div class="pf"></div><div><h3 class="r">L'altra porta: il giudice civile</h3><p>Per lo stesso fatto l'amministrazione può rivolgersi anche al giudice civile. Lì il tetto non c'è: può chiedere la parte che resta fuori. Le Sezioni Unite della Cassazione hanno ribadito il doppio binario il 25 agosto 2026.</p>
<p><b>Per questo conta la polizza:</b> se paga solo dopo una condanna della Corte dei conti, l'altra porta resta scoperta.</p></div></div>
<p class="fonte">Importi inventati per spiegare il calcolo. Sul tetto è stata sollevata una questione davanti alla Corte costituzionale (Corte dei conti, ordinanza n. 9/2026).</p>''')

p4 = alto(4, 's6', 128, '50% 62%', 'Chi governa, chi prepara l\'atto', 'Negli enti locali c\'è un dettaglio che riguarda proprio gli uffici.', f'''
<div class="due"><div><h3>Sindaco, assessori, consiglieri</h3><p>La loro <b>buona fede si presume</b>, fino a prova contraria e salvo il dolo, quando l'atto è stato proposto, vistato o firmato dai responsabili degli uffici e non ci sono pareri formali contrari.</p></div>
<div><h3 class="r">Tu che prepari, visti o firmi</h3><p>Per te la legge <b>non scrive la stessa presunzione</b>. Non significa essere colpevoli: significa che quello che hai scritto, e quello che hai segnalato, conta molto.</p></div></div>
<h3>Prima di firmare: una domanda per ogni ufficio</h3>
<div class="uff">{''.join(f'<div><b>{a}</b><span>{b}</span></div>' for a, b in (('Determine', 'Istruttoria e motivazione sono nel fascicolo, comprensibili anche a chi le leggerà tra anni?'), ('Impegni di spesa', 'La copertura finanziaria è attestata prima di ordinare?'), ('Gare e contratti', 'È scritto perché hai scelto quella procedura e quell\'operatore?'), ('Tributi', 'I termini di decadenza e prescrizione sono in un calendario condiviso?'), ('Certificati', 'I dati sono stati controllati sulla banca dati, non a memoria?')))}</div>
<p class="fonte">Le domande sono suggerimenti di buona pratica, non un elenco previsto dalla legge.</p>''')

p5 = lato(5, 's7', False, '50% 50%', 'Cinque anni, e una data che si sposta', 'Il tempo, almeno, è più chiaro di prima.', f'''
<h3>Il conto parte dal fatto</h3><p>Davanti alla Corte dei conti il diritto al risarcimento si prescrive in <b>cinque anni dal fatto dannoso</b>, anche se il danno viene scoperto dopo.</p>
<div class="linea"><div><i></i><b>15 marzo 2026</b><span>il fatto</span></div><div><i class="w"></i><b>2029</b><span>la scoperta</span></div><div><i class="r"></i><b>15 marzo 2031</b><span>prescrizione</span></div></div>
<p>Se il danno è stato nascosto con dolo, i cinque anni partono dalla scoperta. Davanti al giudice civile valgono i termini del codice civile.</p>
<h3 style="margin-top:4mm">La polizza obbligatoria</h3><div class="date">{S('<s>1° gennaio 2027</s>', 'c')}{S('1° gennaio 2028', 'v')}</div>
<p>Il 22 dicembre 2026 il Consiglio dei ministri ha approvato il rinvio con il decreto Milleproroghe.</p>
<p>L'obbligo riguarda <b>chi assume incarichi che comportano la gestione di risorse pubbliche</b>. Un elenco ufficiale non esiste: secondo i primi orientamenti conta quello che fai davvero, non la qualifica.</p>
{S('<b>È rinviato l\'obbligo, non il rischio.</b> La responsabilità c\'è già oggi, con o senza obbligo di polizza.', 'r t')}
<p class="fonte">Al 29 dicembre 2026 non ci risulta ancora la pubblicazione del decreto in Gazzetta Ufficiale. Il testo può cambiare con la conversione in legge.</p>''')

p6 = alto(6, 's9', 122, '50% 30%', 'La carta assorbente', 'La polizza base CISL FP per la colpa grave è compresa nella tessera, senza costi aggiuntivi.', f'''
<div class="mass"><div><strong>300.000 €</strong><span>per ogni iscritto</span></div><div><strong>10 anni</strong><span>di retroattività: copre anche fatti già avvenuti, che oggi non conosci</span></div></div>
<div class="due"><div><ul class="ok"><li><b>Senza franchigia</b></li><li><b>Senza massimale aggregato:</b> quella somma non la dividi con nessuno</li><li><b>Certificato personale</b>, da scaricare quando ti serve</li></ul></div>
<div><ul class="ok"><li><b>Vale alla Corte dei conti</b></li><li><b>Vale davanti al giudice civile</b></li><li><b>Comprende la rivalsa</b> del tuo ente</li></ul></div></div>
<h3>Che cosa puoi aggiungere</h3><p>Massimale più alto, danni materiali, sicurezza sul lavoro, anticorruzione e trasparenza, attività dei tecnici, tutela legale. Il tuo delegato ti aiuta a scegliere in base a quello che fai.</p>
{S('<b>Ricorda due cose.</b> La copertura vale finché sei iscritto, e va confermata ogni anno: quelle del 2026 scadono il 31 dicembre.', 'v t')}
<p class="fonte">Fanno fede le condizioni di polizza pubblicate nell'area riservata.</p>''')

p7 = alto(7, 's10', 88, '50% 52%', 'Tre gesti, da oggi', '', f'''
<div class="tre"><div><em>1</em><b>Chiedi un parere scritto</b><span>Nel dubbio, all'autorità competente. Una telefonata non lascia traccia.</span></div><div><em>2</em><b>Pretendi il testo completo</b><span>Di qualunque polizza, senza parti oscurate, con un certificato a tuo nome.</span></div><div><em>3</em><b>Controlla la copertura</b><span>Entra nell'area riservata e verifica che sia attiva.</span></div></div>
<h3>Un modello per chiedere un parere</h3>
<div class="om"><div class="mod" style="{strappo(71)}"><p><b>Oggetto:</b> richiesta di parere su <u></u></p><p>In relazione al procedimento <u></u>, segnalo che la norma <u></u> può essere interpretata in modi diversi e che ne derivano effetti differenti per l'ente.</p><p>Chiedo pertanto un parere scritto sul seguente punto: <u class="l"></u></p><p>Segnalo che il termine per l'adozione dell'atto è il <u></u>. Allego i documenti utili.</p><p>Data e firma <u></u></p></div></div>
<h3>Cinque domande da fare a ogni polizza</h3><ol class="cinque"><li>Vale anche davanti al giudice civile, o solo dopo una condanna della Corte dei conti?</li><li>C'è un massimale aggregato? Quante persone lo dividono?</li><li>Copre le richieste del mio stesso ente?</li><li>Quanti anni di retroattività prevede?</li><li>Il certificato lo rilascia la compagnia o il broker?</li></ol>''')

p8 = alto(8, 's11', 138, '50% 78%', 'Non farlo a mani nude', 'Tu tieni in piedi una città di carta, ogni giorno. Noi siamo accanto a chi firma.', f'''
{S('<b>Ti è arrivata una contestazione?</b> Non rispondere da solo e non aspettare: contatta subito il tuo delegato, che ti aiuta con i tempi e con la denuncia del sinistro.', 'r t')}
<div class="fin"><div><h3>Per qualsiasi dubbio</h3><p>Contatta il tuo delegato di riferimento o scrivi a</p><p class="mail">fp.padova.rovigo@cisl.it</p><p class="ass"><b>Assistenza polizze:</b> assicurazionicislfp@magitaliagroup.com, 06 85306580</p></div>
<div class="qrs">{qr('https://mag.fpcisl.it')}<b>mag.fpcisl.it</b><span>attiva o controlla la polizza</span></div><img class="lg" src="../logo.png"></div>
<p class="fonte"><b>Fonti.</b> Legge 7 gennaio 2026, n. 1, che modifica la legge 14 gennaio 1994, n. 20. Cassazione, Sezioni Unite, ordinanza n. 24765 del 25 agosto 2026. Corte dei conti: Lombardia, parere n. 102/2026; Seconda sezione centrale d'appello, ordinanza n. 9/2026. Consiglio dei ministri n. 203 del 22 dicembre 2026. Massimale e retroattività comunicati dalla CISL FP Padova Rovigo il 29 dicembre 2026. Il vademecum informa e non sostituisce le condizioni di polizza né un parere legale.</p>''')

f = lambda n, p, w, s='normal': f"@font-face{{font-family:{n};font-weight:{w};font-style:{s};src:url('../font/{p}.ttf')}}"
css = f('BC', 'BarlowCondensed-Bold', 700) + ''.join(f('B', 'Barlow-' + p, w) for p, w in (('Regular', 400), ('Medium', 500), ('SemiBold', 600), ('Bold', 700))) + f('C', 'CormorantGaramond-Italic[wght]', '300 700', 'italic') + f'''
@page{{size:A4;margin:0}}*{{box-sizing:border-box;margin:0;padding:0}}body{{font:400 11pt/1.42 B;color:#1a2a22;-webkit-print-color-adjust:exact}}
.pag{{position:relative;width:210mm;height:297mm;overflow:hidden;page-break-after:always;background:{CA}}}.pag:last-child{{page-break-after:auto}}.foto{{position:absolute;left:0;right:0;top:0;background-size:cover}}
.carta{{position:absolute;left:0;right:0;bottom:0;background:{CA};padding:10mm 14mm 0;display:flex;flex-direction:column;gap:4.4mm}}.col{{position:absolute;top:15mm;bottom:18mm;display:flex;flex-direction:column;gap:4mm}}
h1{{font:italic 600 72pt/.86 C;color:{CA};text-shadow:0 1mm 6mm rgba(0,30,18,.8)}}h2{{font:italic 600 38pt/.98 C;color:{VS};letter-spacing:-.3px}}h3{{font:700 17pt/1.1 BC;color:{V}}}h3.r{{color:{R}}}.sot{{font:500 12.6pt/1.4 B;margin-top:-2mm;color:#33463c}}
footer{{position:absolute;left:14mm;right:14mm;bottom:7mm;display:flex;justify-content:space-between;align-items:baseline;font-size:8.8pt;color:#5b6b63}}footer b{{font:700 15pt/1 BC;color:{V}}}
.om{{filter:drop-shadow(.6mm 1mm 1.1mm rgba(0,25,14,.32));width:max-content;max-width:100%}}.om:has(.mod){{width:100%}}.st{{font:700 21pt/1.14 BC;padding:2.6mm 5mm 3mm;width:max-content;max-width:100%}}.st.v{{background:{V};color:#fff}}.st.r{{background:{R};color:#fff}}.st.c,.st.g{{background:#FBF6E9;color:{VS}}}.st.b{{background:#fff}}.st.t{{font:500 11.4pt/1.42 B;padding:4mm 6mm 4.2mm;width:auto}}
.due{{display:grid;grid-template-columns:1fr 1fr;gap:9mm}}ul{{list-style:none;margin-top:1.5mm}}li{{padding:1.7mm 0;border-top:.25mm solid #cdd0b8;line-height:1.36}}.due p{{margin-top:1.8mm}}.fonte{{font-size:8.8pt;line-height:1.4;color:#52625a}}
.lim{{display:grid;grid-template-columns:1fr 1.5fr;gap:8mm}}.lim strong,.mass strong{{display:block;font:700 44pt/1 BC;color:{V}}}.lim div,.mass div{{border-top:1mm solid {V};padding-top:1.5mm}}
table{{border-collapse:collapse;width:100%;margin-top:-1.5mm}}th{{font:600 9.4pt/1.25 B;text-align:left;vertical-align:bottom;padding:1.5mm 2mm 1.5mm 0;color:#445}}td{{font:700 16pt/1.1 BC;padding:2.4mm 2mm 2.4mm 0;border-top:.25mm solid #b9bfa6;white-space:nowrap}}td.v{{color:{V}}}td.r{{color:{R}}}
.porta{{display:grid;grid-template-columns:52mm 1fr;gap:8mm;align-items:stretch}}.pf{{background:url(foto/s5.jpg) 60% 72%/165%;min-height:52mm}}.porta p{{margin-top:1.8mm}}
.uff{{display:grid;gap:0;margin-top:-1.5mm}}.uff div{{display:grid;grid-template-columns:38mm 1fr;gap:5mm;border-top:.25mm solid #cdd0b8;padding:1.8mm 0;align-items:baseline}}.uff b{{font:700 14pt/1.1 BC;color:{VS}}}
.linea{{position:relative;display:flex;justify-content:space-between;margin:1mm 0}}.linea::before{{content:'';position:absolute;left:1mm;right:14mm;top:2.1mm;height:1mm;background:{V}}}.linea div{{position:relative}}.linea i{{display:block;width:5.2mm;height:5.2mm;border-radius:50%;background:{VS};margin-bottom:1.6mm}}.linea .w{{background:{CA};border:1mm solid {V}}}.linea .r{{background:{R}}}.linea b{{display:block;font:700 13.5pt/1.1 BC;white-space:nowrap}}.linea span{{font-size:10pt}}
.date{{display:flex;flex-direction:column;gap:2mm}}.date .st.v{{font-size:32pt}}s{{text-decoration-color:{R};text-decoration-thickness:1mm}}
.mass{{display:grid;grid-template-columns:1fr 1fr;gap:9mm}}.mass strong{{font-size:50pt}}.mass span{{font-weight:500}}.ok{{margin-top:0}}
.tre{{display:grid;grid-template-columns:repeat(3,1fr);gap:7mm;margin-top:-2mm}}.tre em{{font:700 38pt/1 BC;color:{R};display:block}}.tre b{{display:block;font:700 15pt/1.1 BC;color:{VS};margin:.5mm 0 1mm}}.tre span{{line-height:1.38;display:block;font-size:10.6pt}}
.mod{{background:#fff;padding:5mm 7mm 5.5mm}}.mod p{{margin:1.2mm 0;line-height:1.6}}.mod u{{display:inline-block;width:42mm;border-bottom:.3mm solid #7c8b83;height:4mm;text-decoration:none}}.mod u.l{{width:78mm}}
.cinque{{margin:-1.5mm 0 0 6mm}}.cinque li{{padding:1.15mm 0 1.15mm 1mm;border-top:.25mm solid #cdd0b8}}.cinque li::marker{{color:{R};font-weight:700}}
.fin{{display:grid;grid-template-columns:1fr 36mm 38mm;gap:7mm;align-items:start}}.mail{{font:700 19pt/1.3 BC;color:{V};white-space:nowrap}}.ass{{font-size:10pt;margin-top:1.5mm}}.qr{{width:29mm;height:29mm;display:block;margin-bottom:1.5mm}}.qrs b{{display:block;font:700 13pt/1.1 BC;color:{V}}}.qrs span{{font-size:9pt;line-height:1.3;display:block}}.lg{{width:38mm;background:#fff;padding:2mm}}
.cop{{background:url(foto/s1.jpg) 50% 0%/cover}}.cop .ct{{position:absolute;left:16mm;top:15mm;display:flex;flex-direction:column;gap:6mm}}.logo{{position:absolute;right:13mm;bottom:15mm}}.logo img{{width:38mm;display:block}}.giu{{position:absolute;left:13mm;bottom:15mm;display:flex;flex-direction:column;gap:1.5mm}}'''
if __name__ == '__main__':
    h = f'<!doctype html><html lang="it"><head><meta charset="utf-8"><title>Una goccia d\'inchiostro. Vademecum colpa grave per gli enti locali, CISL FP Padova Rovigo</title><style>{css}</style></head><body>' + p1 + p2 + p3 + p4 + p5 + p6 + p7 + p8 + '</body></html>'
    open(P('vademecum.html'), 'w').write(re.sub(r"(?<=[A-Za-zÀ-ÿ])'(?=[A-Za-zÀ-ÿ0-9])", '’', h))
    subprocess.run(['node', P('rendi.js')], check=True)
