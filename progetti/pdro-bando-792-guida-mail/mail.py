"""Mail SendFox «Guida domanda concorso 792 infermieri» (stile vertenze, come la guida welfare)."""
F = "font-family:Montserrat,-apple-system,'Segoe UI',Roboto,Helvetica,Arial,sans-serif;"
U = 'https://uploads.sendfox.com/media/'
IMG = dict(hero=U+'R0BeF9C5Iah0iTPEG2yuekcZhrWlalYmZ3l6r7NL.gif', cop=U+'slp66AN8elZUMEsIj9hmpkImPnUjqt0blEdjpdqm.png',
           c1=U+'DcLB9Fgm5xB2lfHtBGjiYtI6DuU58SgfrlINY2aB.jpg', c2=U+'VoEiTg9OnAlVq8f8LZWCcdOroWtIh0h7dQMKj4RM.jpg',
           c3=U+'1ooKkcsd1gByYriXAYe1QdMakaF9yn6G4grVwXlp.jpg', v1=U+'uNN87ywvlD2BidHHadvAyFwsxWIqAFZYA9D1Cg45.gif',
           v2=U+'oo2zDRDO6BzwOzOQPo3hpYswf6hygjOizw25EvSZ.jpg', sq=U+'peioS6nY3ykPBplunaKuQ7qYyUu64Uh0D3aUzKzO.jpg',
           logo=U+'faTW0Qjt84APeB7o3zoPGVVQqsDoPdsaYJwOsJMq174317')
GUIDA = 'https://drive.google.com/file/d/1mG1dhM_r_oDEnBdhcEciqpu4jagPa0LQ/view?usp=sharing'
V1, V2 = 'https://www.youtube.com/watch?v=1TvtIRqSqh4', 'https://forms.gle/3EeP7CzejVYUKFuv5'
BANDO = 'https://bur.regione.veneto.it/BurvServices/pubblica/DettaglioConcorso.aspx?id=597571'
PORTALE = 'https://azeroveneto.concorsismart.it/ui/public-area/intro-card'
T = 'role="presentation" cellpadding="0" cellspacing="0" border="0"'

def bottone(testo, url, bg, col, cls='pulse'):
    return (f'<table {T}><tr><td class="{cls}" style="background:{bg};border-radius:40px;box-shadow:0 6px 0 rgba(0,0,0,.18);">'
            f'<a href="{url}" style="display:inline-block;padding:16px 30px;font-size:16px;font-weight:800;color:{col};text-decoration:none;{F}">{testo}</a></td></tr></table>')

def capitolo(img, num, col, tag, tit, txt, bg):
    return (f'<table width="100%" {T} style="background:{bg};border-radius:18px;margin-bottom:14px;overflow:hidden;"><tr>'
            f'<td class="stack" width="170" valign="top" style="padding:0;"><img src="{img}" width="170" alt="" style="display:block;width:170px;height:auto;border:0;border-radius:18px 0 0 18px;" class="full"></td>'
            f'<td class="stack" valign="middle" style="padding:16px 20px;{F}"><p style="margin:0;"><span style="background:{col};color:#fff;font-size:11px;font-weight:800;padding:4px 10px;border-radius:20px;letter-spacing:1px;">{num} · {tag}</span></p>'
            f'<p style="margin:10px 0 0;font-size:18px;font-weight:800;color:#06331a;line-height:1.25;">{tit}</p>'
            f'<p style="margin:6px 0 0;font-size:14px;line-height:1.55;color:#26332b;">{txt}</p></td></tr></table>')

def video(img, url, n, tit, durata, azione='▶ Guarda su YouTube →'):
    return (f'<td class="stack" valign="top" width="50%" style="padding:0 6px;"><table width="100%" {T} style="background:#ffffff;border-radius:16px;"><tr><td style="padding:10px;{F}">'
            f'<a href="{url}"><img src="{img}" width="260" alt="{tit}" style="display:block;width:100%;max-width:260px;height:auto;border:0;border-radius:12px;"></a>'
            f'<p style="margin:12px 0 0;font-size:11px;font-weight:800;color:#c8102e;letter-spacing:1.5px;">{durata}</p>'
            f'<p style="margin:4px 0 0;font-size:16px;font-weight:800;color:#06331a;line-height:1.3;">{tit}</p>'
            f'<p style="margin:10px 0 4px;"><a href="{url}" style="font-size:13px;font-weight:800;color:#007a3a;text-decoration:none;">{azione}</a></p></td></tr></table></td>')

def deleg(terr, col, righe):
    r = ''.join(f'<p style="margin:8px 0 0;font-size:13px;color:#26332b;line-height:1.3;">{n}<br><a href="tel:+39{t.replace(" ","")}" style="color:#007a3a;font-size:15px;font-weight:800;text-decoration:none;white-space:nowrap;">{t}</a></p>' for n, t in righe)
    return (f'<td class="stack" valign="top" width="33%" style="padding:0 5px 10px;"><table width="100%" {T} style="background:#ffffff;border-radius:14px;border-top:5px solid {col};">'
            f'<tr><td style="padding:14px 14px 16px;{F}"><p style="margin:0;font-size:12px;font-weight:800;color:#06331a;text-transform:uppercase;letter-spacing:1px;">{terr}</p>{r}</td></tr></table></td>')

STYLE = '''<style>
@keyframes pulse{0%,100%{transform:scale(1)}50%{transform:scale(1.06)}}
.pulse{animation:pulse 1.6s ease-in-out infinite}
@media only screen and (max-width:600px){
 .stack{display:block!important;width:100%!important;max-width:100%!important;padding-left:0!important;padding-right:0!important}
 .full{width:100%!important;border-radius:18px 18px 0 0!important}
 .h1{font-size:28px!important}.pad{padding-left:20px!important;padding-right:20px!important}
}
</style>'''

pre = 'La tua guida alla domanda per i 792 posti da infermiere: 26 schede passo passo, il video tutorial e il corso gratuito.'
h = f'''{STYLE}<div style="display:none;font-size:1px;color:#e9f4ec;line-height:1px;max-height:0;max-width:0;opacity:0;overflow:hidden;">{pre}&#8203;&#8203;&#8203;&#8203;</div>
<table width="100%" {T} style="background:#e9f4ec;"><tr><td align="center" style="padding:24px 12px;">
<table width="620" {T} style="width:100%;max-width:620px;">
<tr><td style="padding:0 8px 14px;"><table width="100%" {T}><tr><td align="left"><img src="{IMG['logo']}" width="110" alt="CISL FP" style="display:block;width:110px;height:auto;border:0;"></td>
<td align="right" style="{F}"><span style="background:#c8102e;color:#ffffff;font-size:11px;font-weight:800;padding:6px 12px;border-radius:20px;letter-spacing:.5px;">CONCORSO 792 · GUIDA</span></td></tr></table></td></tr>
<tr><td style="background:#ffffff;border-radius:24px;overflow:hidden;box-shadow:0 10px 30px rgba(6,51,26,.12);"><table width="100%" {T}>

<tr><td style="padding:0;"><a href="{GUIDA}"><img src="{IMG['hero']}" width="620" alt="Concorso 792 infermieri: la guida alla domanda" style="display:block;width:100%;height:auto;border:0;border-radius:24px 24px 0 0;"></a></td></tr>

<tr><td class="pad" style="background:#06331a;background-image:linear-gradient(135deg,#06331a 0%,#007a3a 100%);padding:34px 34px 36px;{F}">
<p style="margin:0;font-size:12px;font-weight:800;color:#9be15d;letter-spacing:3px;text-transform:uppercase;">Ciao {{{{contact.first_name | e grazie}}}} 👋</p>
<p class="h1" style="margin:12px 0 0;font-size:34px;font-weight:900;color:#ffffff;line-height:1.12;">La tua guida è qui.<br><span style="color:#ffd200;">792 posti, una domanda fatta bene.</span></p>
<table width="100%" {T} style="margin-top:22px;"><tr>
<td class="stack" valign="middle" style="padding-right:18px;{F}"><p style="margin:0 0 20px;font-size:15px;color:#eef5f0;line-height:1.65;">Grazie per averla richiesta. Sono 26 schede, da seguire una alla volta: dalla ricerca del concorso sul portale di Azienda Zero fino alla ricevuta, con i campi da compilare, gli esempi e i controlli da fare prima di inviare.</p>
{bottone('📘 Apri la guida (PDF)', GUIDA, '#ffd200', '#06331a')}
<p style="margin:14px 0 0;font-size:13px;color:#9be15d;font-weight:700;">⏳ Scadenza: 14 gennaio 2027, ore 18:00</p></td>
<td class="stack" width="190" valign="middle" align="center" style="padding-top:10px;"><a href="{GUIDA}"><img src="{IMG['cop']}" width="180" alt="Copertina della guida" style="display:block;width:180px;height:auto;border:0;border-radius:6px;"></a></td>
</tr></table></td></tr>

<tr><td class="pad" style="padding:32px 34px 8px;{F}"><p style="margin:0 0 4px;font-size:12px;font-weight:800;color:#007a3a;text-transform:uppercase;letter-spacing:2px;">Cosa trovi nella guida</p>
<p style="margin:0 0 18px;font-size:22px;font-weight:900;color:#06331a;">Tre momenti da non sbagliare</p>
{capitolo(IMG['c1'], '01', '#007a3a', 'ACCESSO', 'Entrare nel portale', "Accesso con identità digitale, ricerca del concorso AZERO/2026/068/CON e prima compilazione dell'anagrafica.", '#eaf6ee')}
{capitolo(IMG['c2'], '02', '#e0a800', 'TITOLI E SERVIZI', 'Laurea, albo, servizi e allegati', "Come dichiarare titoli di studio, iscrizione all'albo ed esperienze di lavoro senza errori, e quali documenti caricare.", '#fff6cc')}
{capitolo(IMG['c3'], '03', '#c8102e', 'INVIO', 'Contributo, controlli e ricevuta', "Il contributo di 15 €, la verifica finale prima di inviare e la ricevuta da conservare. Una domanda inviata non si corregge a piacere.", '#fdecee')}
</td></tr>

<tr><td style="padding:26px 28px 28px;background:#e3f3e8;background-image:linear-gradient(180deg,#eaf6ee 0%,#d4eedc 100%);{F}">
<p style="margin:0 0 4px;padding:0 6px;font-size:12px;font-weight:800;color:#007a3a;text-transform:uppercase;letter-spacing:2px;">Non sei da solo</p>
<p style="margin:0 0 16px;padding:0 6px;font-size:22px;font-weight:900;color:#06331a;">🎬 Il video e il corso gratuito</p>
<table width="100%" {T}><tr>{video(IMG['v1'], V1, 1, 'Il tutorial: la domanda schermata per schermata', 'TUTORIAL')}{video(IMG['v2'], V2, 2, 'Il corso online gratuito di preparazione al concorso', 'CORSO', '✍️ Iscriviti al corso →')}</tr></table></td></tr>

<tr><td style="padding:0;"><img src="{IMG['sq']}" width="620" alt="I delegati CISL FP" style="display:block;width:100%;height:auto;border:0;"></td></tr>
<tr><td class="pad" style="padding:26px 29px 18px;background:#f4faf6;{F}">
<p style="margin:0 0 4px;padding:0 5px;font-size:12px;font-weight:800;color:#007a3a;text-transform:uppercase;letter-spacing:2px;">Ti sei bloccato?</p>
<p style="margin:0 0 16px;padding:0 5px;font-size:22px;font-weight:900;color:#06331a;">📞 Chiama il tuo delegato</p>
<table width="100%" {T}><tr>
{deleg('AOUP Padova', '#007a3a', [('Achille', '391 127 1018'), ('Giovanna', '389 928 5301')])}
{deleg('ULSS 6 Euganea e IOV', '#ffd200', [('Fabio', '335 686 5715'), ('Brenda', '339 313 5967'), ('Emiliano', '346 743 0752'), ('Alessandro', '335 746 9671')])}
{deleg('ULSS 5 Polesana', '#c8102e', [('Carlo', '335 109 9506')])}
</tr></table>
<p style="margin:6px 0 0;text-align:center;font-size:15px;font-weight:800;"><a href="mailto:fp.padova.rovigo@cisl.it" style="color:#007a3a;text-decoration:none;">✉️ fp.padova.rovigo@cisl.it</a></p></td></tr>

<tr><td class="pad" style="padding:26px 34px 6px;{F}"><table width="100%" {T} style="background:#06331a;background-image:linear-gradient(135deg,#06331a 0%,#007a3a 100%);border-radius:18px;"><tr><td style="padding:22px 24px;{F}">
<p style="margin:0;font-size:12px;font-weight:800;color:#9be15d;text-transform:uppercase;letter-spacing:2px;">I link ufficiali</p>
<p style="margin:6px 0 0;font-size:19px;font-weight:900;color:#ffffff;">Bando e portale di Azienda Zero</p>
<p style="margin:6px 0 16px;font-size:14px;line-height:1.6;color:#e6fff0;">Leggi il bando prima di cominciare. La domanda si fa solo online, sul portale ConcorsiSmart, entro il 14 gennaio 2027 alle 18.</p>
<table {T}><tr><td style="padding:0 10px 10px 0;">{bottone('📄 Leggi il bando', BANDO, '#ffd200', '#06331a', '')}</td><td style="padding:0 0 10px;">{bottone('💻 Vai al portale', PORTALE, '#ffffff', '#06331a', '')}</td></tr></table></td></tr></table></td></tr>

<tr><td align="center" class="pad" style="padding:24px 34px 30px;{F}font-size:14.5px;color:#26332b;line-height:1.65;">📲 <strong style="color:#06331a;">Più siamo, più contiamo.</strong><br>Hai un collega o un neolaureato che vuole partecipare? Giragli questa mail: una domanda sbagliata può costare il posto.</td></tr>

<tr><td align="center" style="background:#06331a;padding:26px 34px;border-radius:0 0 24px 24px;{F}">
<p style="margin:0;font-size:15px;font-weight:800;color:#ffffff;">CISL FP Padova Rovigo</p>
<p style="margin:6px 0 0;font-size:11px;font-weight:700;color:#9be15d;text-transform:uppercase;letter-spacing:2.5px;">Meno attese · Più diritti</p>
<p style="margin:14px 0 0;font-size:11px;color:#d5e4da;line-height:1.7;">Hai ricevuto questa mail perché hai chiesto la guida alla domanda del concorso 792 con il modulo CISL FP.<br>Non vuoi più ricevere queste comunicazioni? <a href="{{{{unsubscribe_url}}}}" style="color:#ffffff;text-decoration:underline;">Cancella l'iscrizione</a></p></td></tr>
</table></td></tr></table></td></tr></table>'''
open('mail-guida.html', 'w').write(h)
print(len(h))
