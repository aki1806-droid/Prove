"""Post Robin di una puntata della Lanterna di Jack (puntata alle 7:00, storia della finestra alle 7:05).
    python3 post_robin.py righe.json > posts.json
righe.json: [[NN, url_video, url_storia_o_null, commento_di_stile, giorno_youtube_o_null], ...]"""
import glob, json, os, sys
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
INV = ("📲 Seguici anche sugli altri canali CISL FP AOUP:\n▶️ YouTube: https://www.youtube.com/@CISLFPAOUP\n"
       "📸 Instagram: https://www.instagram.com/cislaop\n🎵 TikTok: https://www.tiktok.com/@cislfpaop\n"
       "👥 Facebook: https://www.facebook.com/sanitasocialclub\n💬 Canale WhatsApp: https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R")
IG = "📲 Seguici anche su YouTube @CISLFPAOUP, TikTok @cislfpaop, Facebook Sanità Social Club e sul canale WhatsApp CISL FP AOUP: https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R"
YT = "📲 Seguici anche su Instagram https://www.instagram.com/cislaop · TikTok https://www.tiktok.com/@cislfpaop · Facebook https://www.facebook.com/sanitasocialclub · WhatsApp https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R"
out = []
for n, vid, sto, com, ytg in json.load(open(sys.argv[1])):
    d = glob.glob(f'{P}/pdro-avvento-{n}-*')[0]; g = int(n)
    nome = os.path.basename(d)[len(f'pdro-avvento-{n}-'):].replace('-', ' ').capitalize()
    tit = f'La lanterna di Jack · Finestra {g} – {nome}' if g < 25 else 'La lanterna di Jack · Natale – Il biglietto di Jack'
    testo = open(f'{d}/TESTO_POST.md').read().strip()
    lab = ['Avvento 2026', 'AOUP', f'Finestra {g}']
    yt = {'title': tit + ' #Shorts', 'privacy': 'public', 'notify_subscribers': True, 'comment': com + '\n\n' + YT}
    po = {'facebook': {'post_type': 'reels', 'comments': [INV, com]}, 'instagram': {'post_type': 'reels', 'comment': com + '\n\n' + IG},
          'tiktok': {'title': tit, 'privacy': 'PUBLIC_TO_EVERYONE'}}
    prof = [29022, 18053, 18045, 18051]
    if ytg is None or ytg == g: prof.insert(1, 18260); po['youtube'] = yt
    out.append({'social_profile_ids': prof, 'content': testo, 'media_urls': [vid], 'platform_options': po, 'post_status': 'scheduled',
                'publish_time': f'2026-12-{g:02d}T07:00:00', 'timezone': 'Europe/Rome', 'labels': lab})
    if ytg is not None and ytg != g:   # YouTube a parte, il giorno indicato alle 7:30, senza «Domani si apre…»
        t2 = '\n'.join(l for l in testo.split('\n') if not l.startswith('Domani si apre')).replace('\n\n\n', '\n\n')
        out.append({'social_profile_ids': [18260], 'content': t2, 'media_urls': [vid], 'platform_options': {'youtube': yt},
                    'post_status': 'scheduled', 'publish_time': f'2026-12-{ytg:02d}T07:30:00', 'timezone': 'Europe/Rome', 'labels': lab})
    if sto:
        out.append({'social_profile_ids': [18045, 29022, 18051], 'content': f'Finestra {g} aperta 🕯️ La lanterna di Jack, ogni giorno fino a Natale.',
                    'media_urls': [sto], 'platform_options': {'instagram': {'post_type': 'story'}, 'facebook': {'post_type': 'story'}},
                    'post_status': 'scheduled', 'publish_time': f'2026-12-{g:02d}T07:05:00', 'timezone': 'Europe/Rome',
                    'labels': ['Avvento 2026', 'AOUP', 'Storia finestra']})
json.dump(out, sys.stdout, ensure_ascii=False)
