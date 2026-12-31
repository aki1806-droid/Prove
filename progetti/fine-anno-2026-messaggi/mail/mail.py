"""Le due mail di fine anno (SendFox). python3 mail.py [link video CISL] [link video autore] -> cisl.html, autore.html (immagini da immagini.json se c'e', altrimenti img/)"""
import os, sys, json
Q = os.path.dirname(os.path.abspath(__file__)); URL = json.load(open(Q + '/immagini.json')) if os.path.exists(Q + '/immagini.json') and '--locale' not in sys.argv else {}
a = [x for x in sys.argv[1:] if not x.startswith('--')]; VC = a[0] if a else 'https://www.youtube.com/@CISLFPAOUP'; VA = a[1] if len(a) > 1 else 'https://www.youtube.com/'
SE = "font-family:'Cormorant Garamond',Georgia,'Times New Roman',serif;"; SA = "font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"
T = 'role="presentation" cellpadding="0" cellspacing="0" border="0"'
STILE = '''<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500;1,600&display=swap');
@media only screen and (max-width:600px){.pad{padding-left:24px!important;padding-right:24px!important}.col{display:block!important;width:100%!important;box-sizing:border-box}}
</style>'''
def fai(chi, conto):
    def u(k): return URL.get(conto, {}).get(k, 'img/' + k)
    def p(t, px=21, col=None, mb=16, st=''): return f'<p style="margin:0 0 {mb}px;{SE}font-size:{px}px;line-height:1.48;color:{col or chi["testo"]};{st}">{t}</p>'
    def riga(c, pad, bg, al='center'): return f'<tr><td align="{al}" class="pad" style="padding:{pad};background:{bg};">{c}</td></tr>'
    def larga(k, alt, bg, link=None, w=620):
        im = f'<img src="{u(k)}" width="{w}" alt="{alt}" style="display:block;width:100%;max-width:{w}px;height:auto;border:0;">'
        return f'<tr><td style="padding:0;background:{bg};line-height:0;">' + (f'<a href="{link}">{im}</a>' if link else im) + '</td></tr>'
    def tasto(t, link, bg, col='#ffffff'): return f'<table {T} align="center"><tr><td style="background:{bg};border-radius:40px;"><a href="{link}" style="display:inline-block;padding:17px 34px;{SA}font-size:17px;font-weight:700;color:{col};text-decoration:none;">{t}</a></td></tr></table>'
    return u, p, riga, larga, tasto
def guscio(corpo, fuori, dentro, pre): return f'''{STILE}
<div style="display:none;max-height:0;overflow:hidden;">{pre}</div>
<table width="100%" {T} style="background:{fuori};"><tr><td align="center" style="padding:0;">
<table width="620" {T} style="width:100%;max-width:620px;background:{dentro};">
{corpo}
</table></td></tr></table>'''
# ---------------------------------------------------------------- CISL FP
N, V, ORO, PANNA = '#04140f', '#00633A', '#f6d696', '#fbf4e4'
u, p, riga, larga, tasto = fai(dict(testo=PANNA), 'cisl')
CONTO = [('10', 'Le volte che hai detto «ci penso io», e nessuno ha saputo quanto ti costava.'), ('9', 'I giorni in cui sei tornato a casa senza parole, perché le avevi date tutte agli altri.'), ('8', 'Le porte che hai tenuto aperte cinque minuti in più, per una persona sola.'),
         ('7', 'I colleghi che ti hanno coperto le spalle. E tu le loro.'), ('6', 'Le cene che si sono raffreddate.'), ('5', 'Gli sbagli che hai rimesso a posto in silenzio, la mattina dopo.'), ('4', 'Le volte che hai pensato: adesso basta.'), ('3', 'Le volte che ti hanno detto grazie, e hai risposto: di niente.'), ('2', 'Le mani. Le tue. Quest’anno è passato tutto da lì.')]
def numero(i, n, t):
    foto = f'<td width="50%" valign="middle" style="padding:0;line-height:0;"><img src="{u("d" + n + ".jpg")}" width="310" alt="{n}" style="display:block;width:100%;height:auto;border:0;"></td>'
    al = 'left' if i % 2 == 0 else 'right'
    testo = f'<td width="50%" valign="middle" align="{al}" style="padding:10px 20px;"><p style="margin:0 0 4px;{SE}font-size:76px;line-height:1.12;font-style:italic;font-weight:600;color:{ORO};">{n}</p><p style="margin:0;{SE}font-size:21px;line-height:1.28;color:{PANNA};">{t}</p></td>'
    return f'<tr><td style="padding:0;background:{N if i % 2 == 0 else "#08231a"};"><table width="100%" {T}><tr>{foto + testo if i % 2 == 0 else testo + foto}</tr></table></td></tr>'
def tel(n, t): return f'<td class="col" width="50%" align="center" style="padding:6px;{SA}font-size:15px;color:#3b4a43;">{n}<br><a href="tel:+39{t.replace(" ", "")}" style="font-size:20px;font-weight:700;color:#00633A;text-decoration:none;white-space:nowrap;">{t}</a></td>'
cisl = guscio('\n'.join([
    larga('conto.gif', 'Dieci secondi: dieci, nove, otto, fino a Buon 2027', N, VC),
    riga(p('Stasera conteremo tutti insieme, all’indietro, per dieci secondi.', 28, '#ffffff', 10, 'line-height:1.28;') + p('Noi vorremmo contare in un altro modo.', 25, ORO, 0, 'font-style:italic;'), '38px 44px 40px', N),
    *[numero(i, n, t) for i, (n, t) in enumerate(CONTO)],
    larga('uno.jpg', 'Una persona sola, in piedi in una piazza innevata, dentro un raggio di luce', N),
    riga(p('Uno. Tu.', 62, ORO, 14, 'font-style:italic;font-weight:600;line-height:1;') + p('Non era niente.<br>Era la vita degli altri, che ha retto anche perché c’eri tu.', 26, '#ffffff', 0, 'line-height:1.32;'), '34px 44px 44px', N),
    riga(p('Guardalo con chi stasera è accanto a te', 31, '#ffffff', 8, 'line-height:1.2;') + p('«Dieci secondi», un minuto e mezzo di video.', 20, '#d8efe3', 22) + tasto('▶&nbsp; Guarda il video', VC, '#D80027'), '38px 40px 44px', V),
    larga('festa.jpg', 'Colleghi di mestieri diversi, abbracciati, guardano i fuochi sulla città', N),
    riga(p('Non ti promettiamo un anno facile.', 26, '#ffffff', 10) + p('Ti promettiamo che, quando penserai «adesso basta», non dovrai pensarlo da solo.', 26, '#ffffff', 22, 'line-height:1.35;') + p('Buon 2027', 58, ORO, 0, 'font-style:italic;font-weight:600;line-height:1;'), '38px 44px 46px', N),
    f'''<tr><td align="center" class="pad" style="padding:32px 34px 30px;background:#ffffff;"><img src="{u('logo.png')}" width="190" alt="CISL FP Padova Rovigo" style="display:block;width:190px;height:auto;border:0;margin:0 auto 16px;">
<p style="margin:0 0 14px;{SA}font-size:15px;line-height:1.55;color:#3b4a43;">Anche nel 2027, per qualunque cosa, siamo qui.</p>
<table width="100%" {T}><tr>{tel('Achille Pagliaro', '391 127 1018')}{tel('Giovanna Vullo', '389 928 5301')}</tr></table>
<p style="margin:14px 0 22px;{SA}font-size:16px;"><a href="mailto:cisl.fp@aopd.veneto.it" style="color:#00633A;font-weight:700;">cisl.fp@aopd.veneto.it</a></p>
{tasto('Entra nel canale WhatsApp', 'https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R', '#00633A')}</td></tr>''',
    f'<tr><td align="center" class="pad" style="padding:22px 34px 30px;background:#020c09;{SA}font-size:12px;line-height:1.7;color:#a9bdb4;">CISL FP Padova Rovigo<br>Ricevi questa mail perché sei tra i nostri iscritti. <a href="{{{{unsubscribe_url}}}}" style="color:#ffffff;">Cancella l’iscrizione</a></td></tr>']), '#020c09', N, 'Dieci, le volte che hai detto «ci penso io». Uno, tu.')
# ---------------------------------------------------------------- Achille autore
C, B, TX = '#f7ecd4', '#1d2a5c', '#3a271a'
u, p, riga, larga, tasto = fai(dict(testo=TX), 'autore')
PD = '34px 52px 30px'
autore = guscio('\n'.join([
    larga('penna.gif', 'L’agenda nuova: una goccia d’inchiostro sta per cadere sulla pagina bianca', C, VA),
    riga(p('Una volta, l’ultimo giorno dell’anno, si faceva una cosa che oggi non fa più nessuno. Si prendeva l’agenda vecchia, si apriva quella nuova, e si ricopiavano i nomi.', 23) + p('Uno per uno, a mano.', 23) + p('Sembrava un lavoro da niente. Era il bilancio più sincero della vita.', 23, mb=0), '14px 52px 32px', C, 'left'),
    larga('inchiostro.jpg', 'Figure d’inchiostro corrono fuori dalla pagina di un’agenda', C),
    riga(p('C’erano i nomi che la mano scriveva da sola, senza guardare.', 23) + p('C’erano quelli su cui la penna rallentava: ci sentiamo ancora, noi due?', 23) + p('E poi c’era un nome che non serviva più ricopiare. A quel telefono non avrebbe risposto nessuno.', 23, mb=0), PD, C, 'left'),
    larga('poltrona.jpg', 'Una poltrona accanto al telefono, e la presenza leggera di chi la occupava', C),
    riga(p('La penna restava lì, sospesa, un minuto intero.', 23, mb=0), '34px 52px 0', C, 'left'),
    larga('riga.gif', 'E alla fine lo scrivevi lo stesso.', C),
    riga(p('Io credo che l’amore sia questo.', 34, '#ffffff', 10, 'font-style:italic;font-weight:600;line-height:1.2;') + p('Dare un posto, nella pagina nuova, a chi non può più occuparlo.', 26, '#f3e6c8', 26, 'line-height:1.32;') + tasto('▶&nbsp; Guarda «L’agenda nuova»', VA, '#f6d696', B), '42px 44px 46px', B),
    larga('foglio.jpg', 'Una donna scrive a lume di candela, e i nomi sul foglio diventano persone', C),
    riga(p('Stasera, prima dei brindisi, prova.', 30, B, 12, 'font-style:italic;font-weight:600;') + p('Prendi un foglio e scrivi i nomi che vuoi portare con te. Non quelli che dovresti. Quelli che, se mancassero, l’anno non saprebbe da che parte cominciare.', 23) + p('Io la pagina te l’ho preparata.', 23, mb=0), '36px 52px 24px', C, 'left'),
    riga(f'<a href="{u("pagina.jpg")}"><img src="{u("pagina.jpg")}" width="440" alt="I nomi che voglio portare con me: una pagina da stampare e riempire" style="display:block;width:100%;max-width:440px;height:auto;border:0;"></a><div style="height:22px;line-height:22px;">&nbsp;</div>' + tasto('Apri la pagina e stampala', u('pagina.jpg'), B), '6px 40px 40px', C),
    larga('finestra.jpg', 'Una donna guarda la propria immagine riflessa nella finestra', C),
    riga(p('Poi guarda se hai dimenticato qualcuno.', 23) + p('Di solito è sempre lo stesso nome, ed è il tuo.', 28, B, 16, 'font-style:italic;font-weight:600;line-height:1.3;') + p('Scrivilo. In alto, con la calligrafia più bella che hai. Anche tu meriti di entrare nell’anno nuovo, con le tue crepe e con quello che ancora non hai il coraggio di sperare.', 23) + p('Io il mio foglio l’ho cominciato. E se stai leggendo queste righe, ci sei anche tu.', 23, mb=26) + p('Che il nuovo anno ti trovi accanto ai nomi giusti.', 23, mb=20) + p('Buon 2027,', 23, mb=0) + p('Achille Pagliaro', 44, B, 24, 'font-style:italic;font-weight:600;line-height:1.2;') + p('<b>P.S.</b> Se ti va, rispondi a questa mail con un nome solo. Il primo che la tua mano scriverebbe.', 20, '#6d5237', 0), '36px 52px 46px', C, 'left'),
    f'<tr><td align="center" class="pad" style="padding:22px 34px 30px;background:#1a0d05;{SA}font-size:12px;line-height:1.7;color:#cbb894;">Achille Pagliaro, autore<br>Ricevi questa mail perché sei tra le persone con cui condivido le mie parole. <a href="{{{{unsubscribe_url}}}}" style="color:#ffffff;">Cancella l’iscrizione</a></td></tr>']), '#1a0d05', C, 'E alla fine lo scrivi lo stesso.')
for n, h in (('cisl', cisl), ('autore', autore)): open(f'{Q}/{n}.html', 'w').write(h); print(n, len(h.encode()))
