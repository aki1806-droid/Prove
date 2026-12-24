"""Mail di auguri di Natale 2026 per gli iscritti AOUP (SendFox). python3 mail.py [link del video] -> mail.html"""
import sys
VIDEO = sys.argv[1] if len(sys.argv) > 1 else 'https://www.youtube.com/@CISLFPAOUP'
M = 'https://uploads.sendfox.com/media/'
I = dict(hero='2ocElPSKgInyL2SvmwVCpNLQiRnyOrH24VFIPIhb.gif', piatto='jrMUFenIKLswowaecdyKcFIRFbiqwKNLSjKZCdup.gif', finestre='6jAVXnmJ18jkpkHZZFeDmduFD4zowEQkAPZgPazW.gif', bimbo='oZoC9onDDMzhfGTbd3MVBMW94egkNDn6hlnIlb6g.gif',
         carrelli='ixst6idAafdNQYJ5VSRiwDnu1kVJwVIs4IARJS9g.jpg', accoglienza='hCZF1KPjimwWA45vYQuKK6ExJw3lhbC92wLn1cBF.jpg', radiologia='xF8ItwtTVqkWv6WmwqUUPcAH2J3du3fl6MEaL0uv.jpg', laboratorio='S7aQaCvEDZVkq1dsjrRU071CKMT06HwjIZIHYi1E.jpg',
         fisio='g2kXtdgaOMPCxrVhMcWKZnp7M9RmUhFjTxSTrp5n.jpg', oss='lPsPUXuteReSFG4634HCrIWj1TRK39h03PYwcIQj.jpg', nascita='erLp448S6cvMvZE2Rmmg3abeg2N5MMne8D31xkb3.jpg', mano='E9q5d6sQK0oLMdoSh8WXls9NXXCY9UGyEm3Pguyf.jpg', logo='faTW0Qjt84APeB7o3zoPGVVQqsDoPdsaYJwOsJMq174317')
I = {k: M + v for k, v in I.items()}
SE = "font-family:'Cormorant Garamond',Georgia,'Times New Roman',serif;"; SA = "font-family:-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"
T = 'role="presentation" cellpadding="0" cellspacing="0" border="0"'
N, V, ORO, PANNA = '#06201b', '#0b3329', '#f6d696', '#fbf4e4'
def p(t, px=20, col=PANNA, mb=16, st=''): return f'<p style="margin:0 0 {mb}px;{SE}font-size:{px}px;line-height:1.5;color:{col};{st}">{t}</p>'
def riga(c, pad='0', bg=N): return f'<tr><td align="center" class="pad" style="padding:{pad};background:{bg};">{c}</td></tr>'
def larga(k, alt, link=None):
    im = f'<img src="{I[k]}" width="620" alt="{alt}" style="display:block;width:100%;max-width:620px;height:auto;border:0;">'
    return f'<tr><td style="padding:0;background:{N};line-height:0;">' + (f'<a href="{link}">{im}</a>' if link else im) + '</td></tr>'
def foto(k, t):
    return (f'<td width="50%" valign="top" style="padding:7px;"><img src="{I[k]}" width="266" alt="{t}" style="display:block;width:100%;height:auto;border:0;border-radius:14px;">'
            f'<p style="margin:9px 4px 4px;{SE}font-size:18px;line-height:1.3;color:{PANNA};font-style:italic;">{t}</p></td>')
F = [('carrelli', 'Alle sei, chi spinge i carrelli nei corridoi vuoti'), ('accoglienza', 'Alle otto, chi dice «venga, l’accompagno»'), ('radiologia', 'Chi trattiene il fiato insieme a te'), ('laboratorio', 'Chi cerca una risposta in una goccia'),
     ('fisio', 'Chi ti rimette in piedi, un passo alla volta'), ('oss', 'Chi pettina un uomo anziano, perché arrivano i nipoti'), ('nascita', 'Chi, alle tre, vede nascere un bambino'), ('mano', 'Chi tiene la mano a uno sconosciuto')]
G = ''.join('<tr>' + foto(*F[i]) + foto(*F[i+1]) + '</tr>' for i in range(0, 8, 2))
def tasto(t, u, bg, col): return f'<table {T} align="center"><tr><td class="batte" style="background:{bg};border-radius:40px;"><a href="{u}" style="display:inline-block;padding:17px 34px;{SA}font-size:17px;font-weight:700;color:{col};text-decoration:none;">{t}</a></td></tr></table>'
def tel(n, t): return f'<td class="col" width="50%" align="center" style="padding:6px;{SA}font-size:15px;color:#3b4a43;">{n}<br><a href="tel:+39{t.replace(" ", "")}" style="font-size:20px;font-weight:700;color:#00633A;text-decoration:none;white-space:nowrap;">{t}</a></td>'
h = f'''<style>
@import url('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,500;0,600;1,500&display=swap');
@keyframes batte{{0%,100%{{transform:scale(1)}}50%{{transform:scale(1.05)}}}}
@keyframes luce{{0%,100%{{opacity:1}}50%{{opacity:.55}}}}
.batte{{animation:batte 2.2s ease-in-out infinite}} .luce{{animation:luce 2.6s ease-in-out infinite}}
@media only screen and (max-width:600px){{.pad{{padding-left:22px!important;padding-right:22px!important}}.col{{display:block!important;width:100%!important;box-sizing:border-box}}}}
@media (prefers-reduced-motion:reduce){{.batte,.luce{{animation:none}}}}
</style>
<table width="100%" {T} style="background:#03110e;"><tr><td align="center" style="padding:0;">
<table width="620" {T} style="width:100%;max-width:620px;background:{N};">
{larga('hero', 'Buon Natale a chi c’è sempre: una lunga tavolata sotto la neve, con un posto che aspetta')}
{riga(p('La notte di Natale, in tante case, c’è un posto vuoto a tavola.', 28, '#ffffff', 18) + p('Il piatto è coperto con un altro piatto, perché resti caldo. Nessuno lo tocca.') + p('È di chi è di turno. Di chi stanotte sta tenendo la mano a uno sconosciuto.') + p('Se quel posto è il tuo, sappi una cosa.', mb=6) + p('Non è vuoto.<br>È il posto più pieno della tavola.', 30, ORO, 0, 'font-style:italic;line-height:1.3;'), '40px 44px 40px')}
{larga('piatto', 'Guarda il video «Il posto a tavola»', VIDEO)}
{riga(p('Il posto a tavola', 34, '#ffffff', 6, 'line-height:1.15;') + p('Un minuto, per te. Guardalo con chi ti aspetta a casa.', 19, PANNA, 22) + tasto('▶&nbsp; Guarda il video', VIDEO, '#D80027', '#ffffff'), '30px 40px 46px', V)}
{larga('finestre', 'Un ospedale di notte: le finestre si accendono una a una e disegnano un albero di Natale')}
{riga(p('In ospedale c’è una finestra accesa a ogni ora.', 28, '#ffffff', 12, 'line-height:1.25;') + p('Dietro ci sei anche tu.', 24, ORO, 0, 'font-style:italic;'), '34px 40px 22px')}
<tr><td style="padding:0 14px 10px;background:{N};"><table width="100%" {T}>{G}</table></td></tr>
{riga(p('E chi cucina, pulisce, ripara, trasporta, prepara un farmaco, tiene in ordine le carte, risponde al telefono, organizza i turni degli altri. Ogni professione, nessuna esclusa.', 20, PANNA, 0), '16px 44px 40px')}
{riga('<p class="luce" style="margin:0 0 10px;font-size:34px;line-height:1;">🕯️</p>' + p('Grazie.', 40, '#ffffff', 10, 'line-height:1.1;') + p('Per il lavoro che fai, anche quando nessuno lo vede.<br>E per aver scelto di farlo insieme a noi.', 21, PANNA, 0), '40px 40px 42px', V)}
{larga('bimbo', 'Un bambino saluta da una finestra illuminata, mentre fuori nevica')}
{riga(p('Che il nuovo anno ti restituisca un po’ del tempo che regali agli altri.', 26, '#ffffff', 18, 'line-height:1.35;') + p('Buon Natale, a te e a chi ti aspetta.', 28, ORO, 0, 'font-style:italic;line-height:1.3;'), '36px 44px 44px')}
<tr><td align="center" class="pad" style="padding:32px 34px 30px;background:#ffffff;"><img src="{I['logo']}" width="190" alt="CISL FP Padova Rovigo" style="display:block;width:190px;height:auto;border:0;margin:0 auto 16px;">
<p style="margin:0 0 14px;{SA}font-size:15px;line-height:1.55;color:#3b4a43;">Per qualunque cosa, siamo qui: scrivici o chiama.</p>
<table width="100%" {T}><tr>{tel('Achille Pagliaro', '391 127 1018')}{tel('Giovanna Vullo', '389 928 5301')}</tr></table>
<p style="margin:14px 0 22px;{SA}font-size:16px;"><a href="mailto:cisl.fp@aopd.veneto.it" style="color:#00633A;font-weight:700;">cisl.fp@aopd.veneto.it</a></p>
{tasto('Entra nel canale WhatsApp', 'https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R', '#00633A', '#ffffff')}</td></tr>
<tr><td align="center" class="pad" style="padding:22px 34px 30px;background:#03110e;{SA}font-size:12px;line-height:1.7;color:#a9bdb4;">CISL FP · Azienda Ospedale-Università di Padova<br>Immagini, video e voce sono realizzati con l’intelligenza artificiale.<br>Ricevi questa mail perché sei tra i nostri iscritti. <a href="{{{{unsubscribe_url}}}}" style="color:#ffffff;">Cancella l’iscrizione</a></td></tr>
</table></td></tr></table>'''
open(__file__.replace('mail.py', 'mail.html'), 'w').write(h); print(len(h.encode()))
