"""Post Robin delle storie delle Feste: una al giorno dal 18 dicembre alle 18:30, canali AOUP, due commenti.
    python3 post_feste.py righe.json > posts.json      righe: [[NN, url_video, commento_di_stile], ...]"""
import glob, json, os, sys
P = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TIT = {1: 'Caro Babbo Natale', 2: 'Canto di Natale in corsia', 3: 'La renna di riserva', 4: "Il presepe dell'ospedale",
       5: 'La tombola dei diritti', 6: 'Babbo Natale segreto', 7: 'Meteo in corsia', 8: 'Il lievito madre', 9: 'Buoni propositi',
       10: 'La Befana fa i conti'}
INV = ("📲 Seguici anche sugli altri canali CISL FP AOUP:\n▶️ YouTube: https://www.youtube.com/@CISLFPAOUP\n"
       "📸 Instagram: https://www.instagram.com/cislaop\n🎵 TikTok: https://www.tiktok.com/@cislfpaop\n"
       "👥 Facebook: https://www.facebook.com/sanitasocialclub\n💬 Canale WhatsApp: https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R")
IG = "📲 Seguici anche su YouTube @CISLFPAOUP, TikTok @cislfpaop, Facebook Sanità Social Club e sul canale WhatsApp CISL FP AOUP: https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R"
YT = "📲 Seguici anche su Instagram https://www.instagram.com/cislaop · TikTok https://www.tiktok.com/@cislfpaop · Facebook https://www.facebook.com/sanitasocialclub · WhatsApp https://whatsapp.com/channel/0029Vb3QaUS1HsppE8X4ow0R"
out = []
for n, vid, com in json.load(open(sys.argv[1])):
    k = int(n); d = glob.glob(f'{P}/pdro-feste-{n}-*')[0]; tit = f'{TIT[k]} · Storie delle Feste CISL FP'
    out.append({'social_profile_ids': [29022, 18260, 18053, 18045, 18051], 'content': open(f'{d}/TESTO_POST.md').read().strip(),
                'media_urls': [vid], 'platform_options': {
                    'facebook': {'post_type': 'reels', 'comments': [INV, com]}, 'instagram': {'post_type': 'reels', 'comment': com + '\n\n' + IG},
                    'tiktok': {'title': tit, 'privacy': 'PUBLIC_TO_EVERYONE'},
                    'youtube': {'title': tit + ' #Shorts', 'privacy': 'public', 'notify_subscribers': True, 'comment': com + '\n\n' + YT}},
                'post_status': 'scheduled', 'publish_time': f'2026-12-{17 + k:02d}T18:30:00', 'timezone': 'Europe/Rome',
                'labels': ['Feste 2026', 'AOUP', f'Feste {n}']})
json.dump(out, sys.stdout, ensure_ascii=True)
