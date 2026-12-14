"""CISL FP Pictures, stagione 2: montaggio dei trailer (solo AOUP), 9:16 e 16:9.
Voce del narratore «Luca» (HeyGen Voice, eccezione scelta da Achille): una traccia per trailer con [pause] fra le cinque
scene, tagliata sui tempi delle parole. Dal trailer 3: voci di Higgsfield («Luca» e «Achille-1»), un pezzo per frase. Chiusura: Achille (ElevenLabs diretto, atempo 1,12) e avatar «Aki with a lapel
microphone» in basso a destra, mai in cornice. Clip in clip/, foto in img/, musica e braam in suoni/ (fuori da git).
    python3 strumenti/pictures2/monta.py 1 [9x16|16x9]
"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter, ImageFont

QUI = os.path.dirname(os.path.abspath(__file__))
P = os.path.abspath(f'{QUI}/../../cisl-fp-pictures-stagione-2')
LOGO = f'{QUI}/../oggetti/logo_card.png'
FPS, GAP = 30, 0.45
ANTON = f'{P}/font/Anton-Regular.ttf'
INTER = '/usr/share/fonts/opentype/inter/Inter-SemiBold.otf'
INTERB = '/usr/share/fonts/opentype/inter/Inter-Bold.otf'
CONTATTI = ['cisl.fp@aopd.veneto.it', 'Achille 391 127 1018', 'Giovanna Vullo 389 928 5301']
# bande nere delle clip (cropdetect): w:h:x:y
BANDE = {'t1c': '782:986:0:82', 't1e': '782:958:0:108', 't1f': '782:1064:0:44', 't2f': '786:1056:0:92', 't3a': '1080:1800:0:110'}

T = {
    1: dict(titolo='IL COLPO DEGLI ARRETRATI', tag='Il colpo più legale della storia.', genere='COLPO GROSSO',
            accento=(232, 178, 58), musica='musica_t1.wav',
            s1=['t1a', 't1b'], s2='t1d', s3=['t1c', 't1d', 't1e', 't1f'], s4='t1b',
            s5=[('t1g', 'NON SERVE NESSUN COLPO.'), ('img:t1h', 'IL TUO CEDOLINO,\nVOCE PER VOCE.\nPER CHI È ISCRITTO.')],
            s6='t1h', critica=('IL PUBBLICO APPLAUDE', '“Finalmente qualcuno\nha controllato.”', 'chi ha ritrovato i suoi soldi'),
            invito='SE IN BUSTA QUALCOSA\nNON TI TORNA, PORTALA DA NOI'),
    2: dict(titolo='AGENTE IN REPERIBILITÀ', tag='Missione: sapere quando sei davvero in servizio.', genere='SPIONAGGIO',
            accento=(229, 56, 59), musica='musica_t2.wav',
            s1=['t2a', 't2b'], s2='t2e', s3=['t2c', 't2d', 't2f', 't2g'], s4='t2a',
            s5=[('img:t2h@1024:768:0:768', 'REGOLE, LIMITI E COMPENSI\nSCRITTI NEL CONTRATTO.'), ('img:t2h@1024:750:0:0', 'PIÙ SIAMO,\nPIÙ CONTIAMO.')],
            s6='t2h@1024:750:0:0', critica=('LA CRITICA È UNANIME', '“Tesissimo, fino\nall\'ultimo squillo.”', 'chi dorme con il telefono sul comodino'),
            invito='SE LA REPERIBILITÀ TI TOGLIE\nPIÙ DI QUANTO TI RESTITUISCE'),
    3: dict(titolo='NAUFRAGHI DELLA NOTTE', tag="Sopravvivere è solo l'inizio.", genere='SOPRAVVIVENZA',
            accento=(84, 170, 232), musica='musica_t3.wav',
            s1=['t3a', 't3c'], s2='t3d', s3=['t3b', 't3d', 't3f', 't3e'], s4='t3c',
            s5=[('t3g', 'NON SEI UN NAUFRAGO.'), ('img:t3h', 'RIPOSI, INDENNITÀ, SALUTE:\nTUTELE CHE VALGONO\nPER TUTTI.')],
            s6='t3h', critica=('IL PUBBLICO NON DORME', '“Ti tiene sveglio fino\nall\'ultimo minuto.”', 'il turno di notte'),
            invito='SE LE TUE NOTTI\nPESANO TROPPO'),
    4: dict(titolo="L'ARRINGA", tag='Ogni diritto merita una difesa.', genere='DRAMMA GIUDIZIARIO',
            accento=(201, 162, 39), musica='musica_t4.wav',
            s1=['t4e', 't4a'], s2='t4d', s3=['t4b', 'img:t4c', 't4c', 't4e'], s4='t4g',
            s5=[('t4f', 'NON DEVI DIFENDERTI\nDA SOLA.'), ('img:t4h', 'CONSULENZA E ASSISTENZA:\nDAL PRIMO DUBBIO\nALLA VERTENZA.')],
            s6='t4h', critica=('IL VERDETTO DEL PUBBLICO', '“Emozionante,\ne giusto.”', 'chi una difesa l\'ha avuta davvero'),
            invito='SE UN TUO DIRITTO\nNON È RISPETTATO',
            # avatar foto di Heygen 2 (9:16 a tutta larghezza): righe 40-1100, appoggiato a destra, bordo sinistro sfumato
            avatar_foto=dict(y0=40, h=1060, w9=880, w16=720)),
    5: dict(titolo='CHI HA RUBATO LA PAUSA?', tag='Un mistero che si ripete a ogni turno.', genere='GIALLO',
            accento=(98, 178, 120), musica='musica_t5.wav',
            s1=['t5a', 'img:t5b'], s2='t5d', s3=['t5b', 't5c', 'img:t5c', 't5e'], s4='img:t5d',
            s5=[('t5f', 'QUI NON SERVE\nUN DETECTIVE.'), ('t5g', 'PAUSE E RIPOSI:\nREGOLE,\nNON FAVORI.')],
            s6='t5h', critica=('LA CRITICA', '“Avvincente, fino\nall\'ultimo minuto\ndi riposo.”', 'chi la pausa non la vede da settimane'),
            invito='SE LE TUE PAUSE\nSPARISCONO',
            avatar_foto=dict(y0=320, h=940, w9=1040, w16=760, alone=True)),
    6: dict(titolo='LA COMPAGNIA DELLA PROGRESSIONE', tag='Ogni passo avanti merita di essere riconosciuto.', genere='FANTASY EPICO',
            accento=(92, 140, 225), musica='musica_t6.wav',
            s1=['t6a', 't6b'], s2='t6d', s3=['t6c', 'img:t6a', 't6e', 't6g'], s4='img:t6d',
            s5=[('t6f', 'QUI NON SERVONO\nMAGIE.'), ('img:t6g', 'PROGRESSIONI\nE DIFFERENZIALI:\nREGOLE E SCADENZE.')],
            s6='t6h', critica=('LA CRITICA', '“Epico, come vedere\nfinalmente l\'aumento\nin busta.”', 'chi aspettava la progressione da dieci anni'),
            invito='SE LA TUA\nPROGRESSIONE\nNON ARRIVA',
            avatar_foto=dict(y0=100, h=1180, w9=900, w16=720)),
}

# Trailer con le voci di Higgsfield (Achille, 13/12): «Luca» e «Achille-1», un pezzo per frase (hf-p2-N.json,
# audio in hfN/NN.mp3), così i tagli non chiedono una trascrizione. ATEMPO: Luca 1,10, Achille 1,08.
ATEMPO_HF = {'luca': 1.10, 'achille': 1.08}
FRASE_GAP = 0.30


def ff(*a):
    subprocess.run(['ffmpeg', '-hide_banner', '-loglevel', 'error', '-y', *a], check=True)


def dur(p):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p],
                                capture_output=True, text=True).stdout)


# ---------- voce ----------
def voce_hf(n, cart):
    pezzi = json.load(open(f'{QUI}/hf-p2-{n}.json'))
    scene, t, files = [], 0.0, []
    for k in range(5):
        pz = [(i, x) for i, x in enumerate(pezzi) if x['scena'] == k]
        frasi, parole, pos, lista = [], [], 0.0, []
        for j, (i, x) in enumerate(pz):
            w = f'{cart}/v{i:02d}.wav'
            ff('-i', f'{QUI}/hf{n}/{i:02d}.mp3', '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,'
               f'silenceremove=start_periods=1:start_threshold=-45dB,areverse,atempo={ATEMPO_HF["luca"]}',
               '-ar', '44100', '-ac', '1', w)
            d = dur(w)
            toks = x['testo'].split()
            parole += [(pos, toks[0])] + [(pos + d * (m + 1) / len(toks), tk) for m, tk in enumerate(toks[1:])]
            # frasi interne a un pezzo: proporzionali ai caratteri
            ini, acc = 0, 0
            tot_c = len(x['testo'])
            for m, tk in enumerate(toks):
                if tk[-1] in '.?' or m == len(toks) - 1:
                    frasi.append((pos + d * acc / tot_c, ' '.join(toks[ini:m + 1])))
                    acc += len(' '.join(toks[ini:m + 1])) + 1; ini = m + 1
            lista.append((w, d)); pos += d + (FRASE_GAP if j < len(pz) - 1 else 0)
        if k == 1:   # S2: il titolo entra quando comincia il secondo pezzo
            parole = [(0.0, 'CISL'), (0.1, 'presenta:'), (lista[0][1] + FRASE_GAP, T[n]['titolo'].split()[0].capitalize())]
        dsc = pos + 0.15 + GAP + (0.25 if k == 3 else 0)
        files.append((lista, dsc))
        scene.append(dict(inizio=t, durata=dsc, frasi=frasi, parole=parole)); t += dsc
    ach = f'{QUI}/achille-p2-{n}-hf.mp3'
    da = dur(ach)
    scene.append(dict(inizio=t, durata=da + 1.2, frasi=[], parole=[]))
    ins, fil, cat = [], [], []
    for lista, dsc in files:
        sc_in = []
        for j, (w, d) in enumerate(lista):
            q = len(ins) // 2
            ins += ['-i', w]
            g = FRASE_GAP if j < len(lista) - 1 else 0
            fil.append(f'[{q}:a]aformat=channel_layouts=mono,apad=pad_dur={g:.3f}[a{q}]'); sc_in.append(f'[a{q}]')
        q0 = len(fil)
        tot_pz = sum(d for _, d in lista) + FRASE_GAP * (len(lista) - 1)
        fil.append(''.join(sc_in) + f'concat=n={len(sc_in)}:v=0:a=1,apad=pad_dur={dsc - tot_pz:.3f}[s{q0}]'); cat.append(f'[s{q0}]')
    q = len(ins) // 2
    ins += ['-i', ach]
    fil.append(f'[{q}:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur=1.2[ach]'); cat.append('[ach]')
    fil.append(''.join(cat) + f'concat=n={len(cat)}:v=0:a=1[o]')
    ff(*ins, '-filter_complex', ';'.join(fil), '-map', '[o]', '-c:a', 'pcm_s16le', f'{cart}/voce.wav')
    return scene


def voce(n, cart):
    if os.path.exists(f'{QUI}/hf-p2-{n}.json'):
        return voce_hf(n, cart)
    j = json.load(open(f'{QUI}/luca-p2-{n}.json'))
    w = j['original_words']
    testo = open(f'{QUI}/luca-p2-{n}-testo.txt').read().split('[pause]')
    blocchi, cur = [], []
    for x in w:
        if x['text'] == 'pause':
            blocchi.append(cur); cur = []
        else:
            cur.append(x)
    blocchi.append(cur)
    assert len(blocchi) == 5 and len(testo) == 5
    src = f'{QUI}/luca-p2-{n}.wav'
    pezzi, scene, t = [], [], 0.0
    for k, b in enumerate(blocchi):
        a0, a1 = max(0, b[0]['start_time'] - 0.08), b[-1]['end_time'] + 0.15
        toks = testo[k].split()
        assert len(toks) == len(b), (k, len(toks), len(b))
        # frasi: si chiude a ogni parola che finisce con . ? :  -> inizio di ogni frase (s, dall'inizio della scena)
        frasi, inizio = [], 0
        for i, tk in enumerate(toks):
            if tk[-1] in '.?' or i == len(toks) - 1:
                frasi.append((b[inizio]['start_time'] - a0, ' '.join(toks[inizio:i + 1]))); inizio = i + 1
        parole = [(x['start_time'] - a0, tk) for x, tk in zip(b, toks)]
        d = a1 - a0 + GAP + (0.25 if k == 3 else 0)
        pezzi.append((a0, a1, d - (a1 - a0)))
        scene.append(dict(inizio=t, durata=d, frasi=frasi, parole=parole)); t += d
    ach = f'{QUI}/achille-p2-{n}-112.mp3'
    da = dur(ach)
    scene.append(dict(inizio=t, durata=da + 1.2, frasi=[], parole=[]))
    fil = ''.join(f'[0:a]atrim={a:.3f}:{b:.3f},asetpts=PTS-STARTPTS,afade=t=in:d=0.02,areverse,afade=t=in:d=0.03,areverse,'
                  f'aresample=44100,aformat=channel_layouts=mono,apad=pad_dur={p:.3f}[p{k}];' for k, (a, b, p) in enumerate(pezzi))
    fil += '[1:a]aresample=44100,aformat=channel_layouts=mono,apad=pad_dur=1.2[p5];'
    fil += ''.join(f'[p{k}]' for k in range(6)) + 'concat=n=6:v=0:a=1[o]'
    ff('-i', src, '-i', ach, '-filter_complex', fil, '-map', '[o]', '-c:a', 'pcm_s16le', f'{cart}/voce.wav')
    return scene


# ---------- grafiche ----------
def font(f, s):
    return ImageFont.truetype(f, s)


def testo(d, xy, s, f, fill, ancora='mm', spazio=1.08, ombra=True):
    x, y = xy
    righe = s.split('\n')
    h = f.size * spazio
    y0 = y - h * (len(righe) - 1) / 2 if ancora[1] == 'm' else y
    for i, r in enumerate(righe):
        p = (x, y0 + i * h)
        if ombra:
            d.text((p[0] + 3, p[1] + 4), r, font=f, fill=(0, 0, 0, 170), anchor=ancora)
        d.text(p, r, font=f, fill=fill, anchor=ancora)


def adatta(s, ff_, mx, W):
    """la dimensione più grande (fino a mx) per cui ogni riga sta in W"""
    for z in range(mx, 20, -4):
        f = font(ff_, z)
        if all(f.getlength(r) <= W for r in s.split('\n')):
            return f
    return font(ff_, 20)


def tela(W, H):
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def velo(W, H, y0, y1, a=200):
    """fascia scura sfumata dietro le scritte (y0-y1 in pixel)"""
    m = Image.new('L', (W, H), 0)
    ImageDraw.Draw(m).rectangle((0, y0, W, y1), fill=a)
    m = m.filter(ImageFilter.GaussianBlur(60))
    v = Image.new('RGBA', (W, H), (0, 0, 0, 255)); v.putalpha(m)
    return v


def g_genere(c, W, H, out):
    im, d = tela(W, H)
    v = H > W
    y = H * (0.80 if v else 0.82)
    im.alpha_composite(velo(W, H, y - 90, y + 90, 150))
    d = ImageDraw.Draw(im)
    f1, f2 = font(INTERB, 30 if v else 26), font(ANTON, 76 if v else 64)
    testo(d, (W / 2, y - 48), 'UN FILM DI GENERE', f1, (235, 235, 235, 255))
    testo(d, (W / 2, y + 22), c['genere'], f2, c['accento'] + (255,))
    im.save(out)


def g_presenta(c, W, H, out):
    im, d = tela(W, H)
    im.alpha_composite(velo(W, H, H * 0.38, H * 0.6, 170)); d = ImageDraw.Draw(im)
    testo(d, (W / 2, H * 0.47), 'CISL FP PICTURES', font(ANTON, 110 if H > W else 120), (255, 255, 255, 255))
    testo(d, (W / 2, H * 0.47 + (100 if H > W else 105)), 'presenta', font(INTER, 46), c['accento'] + (255,))
    im.save(out)


def g_titolo(c, W, H, out):
    im, d = tela(W, H)
    v = H > W
    im.alpha_composite(velo(W, H, H * 0.3, H * 0.68, 190)); d = ImageDraw.Draw(im)
    t = c['titolo'].replace(' DEGLI ', '\nDEGLI ').replace(' IN ', '\nIN ').replace(' DELLA ', '\nDELLA ') if v else c['titolo']
    f = adatta(t, ANTON, 190 if v else 150, W - 120)
    testo(d, (W / 2, H * 0.46), t, f, (255, 255, 255, 255), spazio=1.0)
    ft = adatta(c['tag'], INTER, 44 if v else 42, W - 140)
    testo(d, (W / 2, H * 0.46 + f.size * (1.35 if v else 0.95)), c['tag'], ft, (240, 240, 240, 255))
    # fascia PROSSIMAMENTE
    yb = H * (0.86 if v else 0.86)
    d.rectangle((0, yb - 48, W, yb + 48), fill=c['accento'] + (255,))
    testo(d, (W / 2, yb), 'PROSSIMAMENTE  ·  SOLO PER CHI NON SI ARRENDE', font(ANTON, 52 if v else 50), (20, 20, 20, 255), ombra=False)
    im.save(out)


def g_frase(c, s, W, H, out):
    im, d = tela(W, H)
    v = H > W
    s = s.upper()
    # a capo intorno a 16 caratteri (verticale) o 28 (orizzontale)
    mx, righe, r = (16 if v else 30), [], ''
    for p in s.split():
        if r and len(r) + 1 + len(p) > mx:
            righe.append(r); r = p
        else:
            r = (r + ' ' + p).strip()
    righe.append(r)
    t = '\n'.join(righe)
    y = H * (0.70 if v else 0.74)
    f = adatta(t, ANTON, 120 if v else 96, W - 140)
    im.alpha_composite(velo(W, H, y - f.size * len(righe) * 0.6 - 30, y + f.size * len(righe) * 0.6 + 30, 170)); d = ImageDraw.Draw(im)
    testo(d, (W / 2, y), t, f, (255, 255, 255, 255), spazio=1.14)
    im.save(out)


def g_critica(c, W, H, out_base, n_stelle):
    """n_stelle accese su 5"""
    v = H > W
    im, d = tela(W, H)
    im.alpha_composite(velo(W, H, H * 0.2, H * 0.8, 215)); d = ImageDraw.Draw(im)
    tit, cit, firma = c['critica']
    y = H * (0.30 if v else 0.22)
    testo(d, (W / 2, y), tit, font(ANTON, 84 if v else 72), c['accento'] + (255,))
    # stelle
    r, gap = (58, 140) if v else (46, 110)
    import math
    ys = y + (150 if v else 120)
    for i in range(5):
        cx = W / 2 + (i - 2) * gap
        pts = [(cx + r * math.cos(math.radians(-90 + 36 * k)) * (1 if k % 2 == 0 else 0.45),
                ys + r * math.sin(math.radians(-90 + 36 * k)) * (1 if k % 2 == 0 else 0.45)) for k in range(10)]
        d.polygon(pts, fill=(255, 205, 60, 255) if i < n_stelle else (255, 255, 255, 60))
    f = font(ANTON, 104 if v else 84)
    testo(d, (W / 2, ys + (260 if v else 190)), cit.upper() if not v else cit.upper(), f, (255, 255, 255, 255), spazio=1.05)
    ff_ = adatta('— ' + firma, INTER, 42 if v else 38, W - 160)
    testo(d, (W / 2, ys + (470 if v else 340)), '— ' + firma, ff_, (230, 230, 230, 255))
    testo(d, (W / 2, H * (0.76 if v else 0.80)), 'Recensioni di fantasia', font(INTER, 34 if v else 30), (210, 210, 210, 255))
    im.save(out_base)


def g_contatti(c, W, H, out):
    v = H > W
    im, d = tela(W, H)
    if v:
        x0, y0, x1, y1 = 60, 260, W - 60, 1010
    else:
        x0, y0, x1, y1 = 70, 230, 1010, 1010
    d.rounded_rectangle((x0, y0, x1, y1), 28, fill=(10, 14, 22, 215), outline=c['accento'] + (255,), width=4)
    cx = (x0 + x1) / 2
    fi = adatta(c['invito'], ANTON, 66 if v else 56, x1 - x0 - 80)
    testo(d, (cx, y0 + 120), c['invito'], fi, (255, 255, 255, 255), spazio=1.05)
    d.rectangle((cx - 120, y0 + 225, cx + 120, y0 + 231), fill=c['accento'] + (255,))
    testo(d, (cx, y0 + 300), 'ISCRIVITI ALLA CISL FP', font(ANTON, 64 if v else 58), c['accento'] + (255,))
    fc = font(INTERB, 46 if v else 42)
    for i, s in enumerate(CONTATTI):
        testo(d, (cx, y0 + 400 + i * 74), s, fc, (255, 255, 255, 255))
    testo(d, (cx, y1 - 60), 'Azienda Ospedale-Università di Padova', font(INTER, 34 if v else 30), (215, 215, 215, 255))
    im.save(out)


# ---------- inquadrature ----------
def inquadratura(src, d, W, H, out, scuro=1.0, sfoca=False, ss=0.0):
    """una clip (o una foto con 'img:') per d secondi a tutto schermo; in 16:9 la verticale sta al centro sul suo sfondo sfocato"""
    v = H > W
    if src.startswith('img:'):
        # 'img:t2h@w:h:x:y' prende solo un riquadro della foto (t2h è uscita come dittico)
        nm, _, rq = src[4:].partition('@')
        ins = ['-loop', '1', '-framerate', str(FPS), '-t', f'{d + 0.5:.3f}', '-i', f'{P}/img/{nm}.png']
        base = '[0:v]'
        pre = f'crop={rq},' if rq else ''
    else:
        c = f'{P}/clip/{src}.mp4'
        L = dur(c) - 0.1 - ss
        k = max(1.0, d / L)
        ins = ['-ss', f'{ss:.2f}', '-i', c]
        base = '[0:v]'
        pre = (f'crop={BANDE[src]},' if src in BANDE else '') + f'setpts=PTS*{k:.4f},fps={FPS},'
    eq = f',eq=brightness={-(1 - scuro) * 0.35:.3f}:saturation={0.6 + 0.4 * scuro:.2f}' if scuro < 1 else ''
    zoom = f"zoompan=z='1.0+0.0006*on':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={{S}}:fps={FPS}"
    bl = ',boxblur=12:2' if sfoca else ''
    if v or sfoca:
        fil = (f'{base}{pre}scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},'
               f'{zoom.format(S=f"{W}x{H}")}{bl}{eq},setsar=1,trim=0:{d:.3f},setpts=PTS-STARTPTS,format=yuv420p[v]')
    else:
        fil = (f'{base}{pre}split[a][b];[a]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},boxblur=30:3,'
               f'eq=brightness=-0.18:saturation=0.7[bg];[b]scale=-2:{H}:flags=lanczos[fg];[bg][fg]overlay=(W-w)/2:0,'
               f'{zoom.format(S=f"{W}x{H}")}{eq},setsar=1,trim=0:{d:.3f},setpts=PTS-STARTPTS,format=yuv420p[v]')
    ff(*ins, '-filter_complex', fil, '-map', '[v]', '-t', f'{d:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-crf', '16',
       '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-an', out)


def scena(cart, nome, shots, sovr, d, W, H):
    """shots: [(src, dur, opts)] in fila con un lampo nero di 0,1 s fra l'una e l'altra; sovr: [(png, t0, t1)]"""
    parti = []
    for i, (src, sd, op) in enumerate(shots):
        p = f'{cart}/_{nome}_{i}.mp4'
        inquadratura(src, sd, W, H, p, **op); parti.append(p)
    ins = sum([['-i', p] for p in parti], [])
    fil, acc = [], []
    for i in range(len(parti)):
        fil.append(f'[{i}:v]fade=in:st=0:d={0.12 if i else 0.2}[s{i}]'); acc.append(f'[s{i}]')
    fil.append(''.join(acc) + f'concat=n={len(parti)}:v=1:a=0[c0]')
    cur = 'c0'
    for j, (png, t0, t1) in enumerate(sovr):
        k = len(parti) + j
        ins += ['-loop', '1', '-framerate', str(FPS), '-t', f'{d:.3f}', '-i', png]
        fil.append(f"[{k}:v]format=rgba,fade=in:st={t0:.3f}:d=0.25:alpha=1,fade=out:st={max(t0, t1 - 0.2):.3f}:d=0.2:alpha=1[o{j}];"
                   f"[{cur}][o{j}]overlay=0:0:enable='between(t,{t0:.3f},{t1:.3f})'[c{j + 1}]")
        cur = f'c{j + 1}'
    fil.append(f'[{cur}]format=yuv420p[v]')
    out = f'{cart}/{nome}.mp4'
    ff(*ins, '-filter_complex', ';'.join(fil), '-map', '[v]', '-t', f'{d:.3f}', '-r', str(FPS), '-c:v', 'libx264', '-crf', '16',
       '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out)
    for p in parti:
        os.remove(p)
    return out


def monta(n, fmt):
    c = T[n]
    W, H = (1080, 1920) if fmt == '9x16' else (1920, 1080)
    cart = f'{P}/output/_lav{n}_{fmt}'; os.makedirs(cart, exist_ok=True)
    sc = voce(n, cart)
    g = lambda s: f'{cart}/{s}.png'
    S1, S2, S3, S4, S5, S6 = sc
    # S1 gancio: due clip, etichetta del genere sulla seconda
    h = S1['durata'] / 2
    g_genere(c, W, H, g('genere'))
    v1 = scena(cart, 'S1', [(c['s1'][0], h, {}), (c['s1'][1], S1['durata'] - h, {})], [(g('genere'), h + 0.2, S1['durata'])], S1['durata'], W, H)
    # S2 titolo: «CISL FP Pictures presenta», poi il titolo all'inizio della parola che segue «presenta:»
    tt = next(t for (t, w), (_, w2) in zip(S2['parole'][1:], S2['parole']) if w2.lower().startswith('presenta'))
    g_presenta(c, W, H, g('presenta')); g_titolo(c, W, H, g('titolo'))
    v2 = scena(cart, 'S2', [(c['s2'], S2['durata'], {'scuro': 0.55, 'ss': 0.5})],
               [(g('presenta'), 0.1, tt - 0.05), (g('titolo'), tt, S2['durata'])], S2['durata'], W, H)
    # S3 trailer: una clip per frase, con la frase a schermo
    fr = S3['frasi']
    tg = [t for t, _ in fr][1:] + [S3['durata']]
    shots, sov = [], []
    t0 = 0.0
    for i, ((ts, s), te) in enumerate(zip(fr, tg)):
        te = te - 0.06 if i + 1 < len(fr) else te
        shots.append((c['s3'][i % len(c['s3'])], te - t0, {'scuro': 0.85, 'ss': 0.3})); g_frase(c, s, W, H, g(f'f3_{i}'))
        sov.append((g(f'f3_{i}'), max(t0, ts - 0.1), te)); t0 = te
    v3 = scena(cart, 'S3', shots, sov, S3['durata'], W, H)
    # S4 critica: stelle che si accendono una a una
    for k in range(6):
        g_critica(c, W, H, g(f'crit{k}'), k)
    dd = S4['durata']
    sov = [(g(f'crit{k}'), 0.3 + 0.35 * (k - 1) if k else 0, 0.3 + 0.35 * k if k < 5 else dd) for k in range(6)]
    v4 = scena(cart, 'S4', [(c['s4'], dd, {'scuro': 0.45, 'sfoca': True})], sov, dd, W, H)
    # S5 colpo di scena: due inquadrature, cambio alla seconda frase
    t5 = S5['frasi'][1][0] if len(S5['frasi']) > 1 else S5['durata'] / 2
    shots = [(c['s5'][0][0], t5, {'scuro': 0.9}), (c['s5'][1][0], S5['durata'] - t5, {'scuro': 0.9})]
    g_frase(c, c['s5'][0][1].replace('\n', ' '), W, H, g('f5_0')); g_frase(c, c['s5'][1][1].replace('\n', ' '), W, H, g('f5_1'))
    v5 = scena(cart, 'S5', shots, [(g('f5_0'), 0.3, t5), (g('f5_1'), t5 + 0.2, S5['durata'])], S5['durata'], W, H)
    # S6 chiusura: foto scura, scheda dei contatti, avatar in basso a destra
    g_contatti(c, W, H, g('contatti'))
    v6 = scena(cart, 'S6', [('img:' + c['s6'], S6['durata'], {'scuro': 0.4, 'sfoca': True})], [(g('contatti'), 0.4, S6['durata'] + 1)],
               S6['durata'], W, H)
    # catena, logo, avatar, audio
    lista = f'{cart}/lista.txt'
    open(lista, 'w').write(''.join(f"file '{p}'\n" for p in (v1, v2, v3, v4, v5, v6)))
    tot = sum(s['durata'] for s in sc)
    t6 = S6['inizio']
    av = f'{P}/avatar/t{n}.webm'
    af = c.get('avatar_foto')
    ch = af['h'] if af else 1072
    if v_ := (H > W):
        aw = af['w9'] if af else 800; ax, ay = W - aw + (60 if af else 70), H - round(ch * aw / 1080)
    else:
        aw = af['w16'] if af else 1000; ax, ay = W - aw + 40, H - round(ch * aw / 1080)
    taglio = (f"crop=1080:{af['h']}:0:{af['y0']}" if af else 'crop=1080:1072:420:0')
    sfuma = (",geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='alpha(X,Y)*min(1,X/90)'" if af else '')
    logo = Image.open(LOGO)
    if not v_:   # nel 16:9 il logo sta nello stesso angolo, ritagliato
        L2 = Image.new('RGBA', (W, H), (0, 0, 0, 0)); L2.alpha_composite(logo.crop((0, 0, 1080, 1080)))
        logo = L2
    logo.save(g('logo'))
    braam = [S1['inizio'] + h, S2['inizio'] + tt, S3['inizio']]
    ins = ['-f', 'concat', '-safe', '0', '-i', lista, '-loop', '1', '-i', g('logo'),
           '-itsoffset', f'{t6:.3f}', '-c:v', 'libvpx-vp9', '-i', av,
           '-i', f'{cart}/voce.wav', '-i', f'{P}/suoni/{c["musica"]}', '-i', f'{P}/suoni/tappeto.wav']
    ins += sum([['-i', f'{P}/suoni/braam.mp3'] for _ in braam], [])
    m5 = S5['inizio']
    fil = [f'[0:v][1:v]overlay=0:0:shortest=1[l]',
           # avatar: il busto (x 440-1520 del webm), scalato, con il taglio sul bordo basso; ombra morbida dietro
           f'[2:v]fps={FPS},format=rgba,{taglio},scale={aw}:-2:flags=lanczos{sfuma},fade=in:st={t6:.3f}:d=0.4:alpha=1,split[av][om]',
           ('[om]lutrgb=r=255:g=245:b=225,boxblur=luma_radius=40:alpha_radius=40,colorchannelmixer=aa=0.85[al]' if af and af.get('alone') else
            '[om]lutrgb=r=0:g=0:b=0,boxblur=luma_radius=24:alpha_radius=24,colorchannelmixer=aa=0.55[al]'),
           f"[l][al]overlay=x={ax - (0 if af and af.get('alone') else 20)}:y={ay + (0 if af and af.get('alone') else 16)}:eof_action=pass[l2];[l2][av]overlay=x={ax}:y={ay}:eof_action=pass,format=yuv420p[v]",
           '[3:a]aformat=channel_layouts=stereo,volume=1.0[vo]',
           f'[4:a]aloop=loop=-1:size=2e9,atrim=0:{m5 + 0.6:.3f},aformat=channel_layouts=stereo,volume=0.13,afade=t=out:st={m5 - 0.2:.3f}:d=0.6[mu]',
           f'[5:a]aloop=loop=-1:size=2e9,atrim=0:{tot - m5:.3f},aformat=channel_layouts=stereo,volume=0.09,afade=t=in:d=1.2,'
           f'afade=t=out:st={tot - m5 - 2.0:.3f}:d=2.0,adelay={int(m5 * 1000)}|{int(m5 * 1000)}[ta]']
    mix = ['[vo]', '[mu]', '[ta]']
    for j, t in enumerate(braam):
        fil.append(f'[{6 + j}:a]aformat=channel_layouts=stereo,volume=0.5,adelay={int(t * 1000)}|{int(t * 1000)}[b{j}]'); mix.append(f'[b{j}]')
    fil.append(''.join(mix) + f'amix=inputs={len(mix)}:duration=first:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[au]')
    os.makedirs(f'{P}/output', exist_ok=True)
    nome = {1: 'CISL_FP_Pictures_2_Il_colpo_degli_arretrati', 2: 'CISL_FP_Pictures_2_Agente_in_reperibilita',
            3: 'CISL_FP_Pictures_2_Naufraghi_della_notte', 4: 'CISL_FP_Pictures_2_L_arringa', 5: 'CISL_FP_Pictures_2_Chi_ha_rubato_la_pausa',
            6: 'CISL_FP_Pictures_2_La_compagnia_della_progressione'}[n] + f'_{fmt}'
    out = f'{P}/output/{nome}.mp4'
    ff(*ins, '-filter_complex', ';'.join(fil), '-map', '[v]', '-map', '[au]', '-t', f'{tot:.3f}', '-r', str(FPS),
       '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-movflags', '+faststart', out)
    json.dump([{k: v for k, v in s.items() if k != 'parole'} for s in sc], open(f'{cart}/scene.json', 'w'), ensure_ascii=False, indent=1)
    print(nome, f'{tot:.2f} s', ' '.join(f'S{i + 1}:{s["durata"]:.1f}' for i, s in enumerate(sc)))


if __name__ == '__main__':
    monta(int(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else '9x16')
