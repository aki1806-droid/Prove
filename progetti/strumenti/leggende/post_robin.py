"""Testi e post Robin delle «Leggende di corsia»: due a settimana, martedì e venerdì alle 18:30 dal 29 dicembre 2026,
canali AOUP (YouTube 18260, TikTok 18053, Instagram 18045, Facebook 29022 + 18051), due commenti per post.
    python3 post_robin.py testi                    -> TESTO_POST.md in ogni puntata
    python3 post_robin.py post asset.json > p.json -> post per posts_bulk_create (asset.json: {"NN": url_video})"""
import datetime, glob, json, os, sys
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
C = json.load(open(f'{P}/pdro-leggende-di-corsia/copioni.json'))
INV = ("📲 Seguici anche sugli altri canali CISL FP AOUP:\n▶️ YouTube: https://www.youtube.com/@CISLFPAOUP\n"
       "📸 Instagram: https://www.instagram.com/cislaop\n🎵 TikTok: https://www.tiktok.com/@cislfpaop\n"
       "👥 Facebook: https://www.facebook.com/sanitasocialclub\n💬 Canale WhatsApp: https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R")
IG = "📲 Seguici anche su YouTube @CISLFPAOUP, TikTok @cislfpaop, Facebook Sanità Social Club e sul canale WhatsApp CISL FP AOUP: https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R"
YT = "📲 Seguici anche su Instagram https://www.instagram.com/cislaop · TikTok https://www.tiktok.com/@cislfpaop · Facebook https://www.facebook.com/sanitasocialclub · WhatsApp https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R"
# commento nello stile della serie: una domanda che invita a raccontare
STILE = {'01': "E a te è mai arrivata una «voce» senza firma? 🎶 Raccontaci com'è andata a finire.",
         '02': "Qual è la «notizia» più lunga di naso che hai letto in bacheca? 🤥 Scrivila qui sotto.",
         '03': "Ti è mai capitato di firmare in fretta e scoprire dopo l'ultima riga? ✍️ Tagga un collega che legge sempre tutto.",
         '04': "Quanti minuti ti ha «bevuto» il Conte questa settimana? 🧛 Raccontacelo nei commenti.",
         '05': "Chi è il lupo mannaro del tuo reparto dopo tre notti di fila? 🐺 Taggalo (con affetto).",
         '06': "Qual è stato il tuo labirinto di moduli più lungo? 🧵 Raccontaci come ne sei uscito.",
         '07': "Qual è il canto delle sirene che hai sentito più spesso in corsia? 🧜 Scrivilo qui sotto.",
         '08': "Qual è la domanda che non hai mai avuto il coraggio di fare? 🛡️ Scrivila qui: la facciamo insieme.",
         '09': "Nel tuo reparto chi spinge sempre il masso? 🪨 Tagga il collega che merita una lanterna.",
         '10': "Ti ha mai fatto girare in tondo il Mazariol delle scadenze? 🍄 Raccontaci dove ti ha portato.",
         '11': "Qual è il «dolcetto» che ti hanno offerto e poi hai pagato caro? 🍬 Raccontacelo.",
         '12': "Conosci un gigante d'argilla che dice sempre sì? 🗿 Taggalo: è ora che sappia cosa gli spetta.",
         '13': "Qual è la novità del contratto che hai scoperto troppo tardi? 😴 Scrivila qui sotto.",
         '14': "Chi è il barone «me la cavo da solo» del tuo reparto? 🎩 Taggalo e lanciagli la corda.",
         '15': "Qual è la sigla del cedolino che ti fa più paura? 🏺 Scrivila nei commenti: te la spieghiamo."}


def data(i):
    d = datetime.date(2026, 12, 29); n = 0
    while True:
        if d.weekday() in (1, 4):
            if n == i:
                return d
            n += 1
        d += datetime.timedelta(days=1)


def cartella(n):
    return glob.glob(f'{P}/pdro-leggende-{n}-*')[0]


if sys.argv[1] == 'testi':
    for e in C:
        diff = '\n'.join(f'❌ {a}  ✅ {b}' for a, b in e['diff'])
        t = (f"🕯️ Leggende di corsia · {e['titolo']}\n\n"
             f"Ogni fiaba ha il suo mostro. In ospedale, a volte, ha la forma di una voce, di un modulo o di una promessa. "
             f"Questa volta la leggenda è ispirata a «{e['fonte']}».\n\n"
             f"Le differenze:\n{diff}\n\n"
             f"Hai un dubbio su contratto, turni, permessi o cedolino? Scrivici: ti rispondiamo con le carte in mano.\n"
             f"📧 cisl.fp@aopd.veneto.it\n📞 Achille 391 127 1018 · Giovanna Vullo 389 928 5301\n\n"
             f"#CISLFP #AOUPadova #LeggendeDiCorsia #Sanità #Infermieri #Diritti")
        open(f"{cartella(e['n'])}/TESTO_POST.md", 'w').write(t + '\n')
    print('testi', len(C))
else:
    A = json.load(open(sys.argv[2])); out = []
    for i, e in enumerate(C):
        n = e['n']
        if n not in A:
            continue
        tit = f"{e['titolo']} · Leggende di corsia CISL FP"; com = STILE[n]
        out.append({'social_profile_ids': [29022, 18260, 18053, 18045, 18051], 'content': open(f'{cartella(n)}/TESTO_POST.md').read().strip(),
                    'media_urls': [A[n]], 'platform_options': {
                        'facebook': {'post_type': 'reels', 'comments': [INV, com]}, 'instagram': {'post_type': 'reels', 'comment': com + '\n\n' + IG},
                        'tiktok': {'title': tit, 'privacy': 'PUBLIC_TO_EVERYONE'},
                        'youtube': {'title': tit + ' #Shorts', 'privacy': 'public', 'notify_subscribers': True, 'comment': com + '\n\n' + YT}},
                    'post_status': 'scheduled', 'publish_time': f'{data(i).isoformat()}T18:30:00', 'timezone': 'Europe/Rome',
                    'labels': ['Leggende di corsia', 'AOUP', f'Leggende {n}']})
    json.dump(out, sys.stdout, ensure_ascii=False)
