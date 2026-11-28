"""«La CISL FP c'è»: schede animate (render.js) + servizi TNE e Telenuovo + voce Luca Ward + musica. 16:9, 25 fps.
    python3 monta.py <cartella progetto>"""
import os, subprocess, sys
D = os.path.abspath(sys.argv[1]); Q = os.path.dirname(os.path.abspath(__file__)); P = os.path.dirname(D)
SEG = f'{D}/segmenti'; os.makedirs(SEG, exist_ok=True)
run = lambda *a: subprocess.run(a, check=True)
ff = lambda *a: run('ffmpeg', '-nostdin', '-hide_banner', '-loglevel', 'error', '-y', *a)
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]))
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '25', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']
MUS = f'{D}/audio/musica_nodo.mp3'


def scheda(nome, voce, coda, sfondo, mus0):
    """scheda animata: 0,6 s, la voce (se c'è), poi `coda` secondi; musica sotto (−20 dB con la voce, −10 dB senza)"""
    dv = dur(f'{D}/audio/voce_{voce}.mp3') if voce else 0
    T = round(0.6 + dv + coda, 2)
    run('node', f'{Q}/render.js', D, nome, str(T), sfondo)
    o = f'{SEG}/{nome}.mp4'
    ins = ['-framerate', '25', '-i', f'{D}/fotogrammi_{nome}/f%05d.jpg', '-ss', str(mus0), '-i', MUS]
    vol = f"if(between(t,0.4,{0.6 + dv + 0.2:.2f}),0.10,0.30)" if voce else '0.30'
    fc = f"[1:a]atrim=0:{T},asetpts=PTS-STARTPTS,volume='{vol}':eval=frame,afade=t=in:d=0.6,afade=t=out:st={T - 0.8}:d=0.8[m]"
    if voce:
        ins += ['-i', f'{D}/audio/voce_{voce}.mp3']
        fc += f";[2:a]adelay=600|600[v];[m][v]amix=inputs=2:duration=first:normalize=0[a]"
    else:
        fc += ';[m]anull[a]'
    ff(*ins, '-filter_complex', fc, '-map', '0:v', '-map', '[a]', '-t', str(T), *ENC, o)
    return o


def servizio(nome, src, a, b, etichetta):
    """servizio TV: tagliato, 25 fps, dissolvenze, volume −16 LUFS e la fascetta con la fonte nei primi 6 s"""
    o = f'{SEG}/{nome}.mp4'; d = b - a
    tag = f'{SEG}/{nome}_tag.png'
    run('python3', '-c', f'''
from PIL import Image, ImageDraw, ImageFont
import glob
f = (glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf', recursive=True) or glob.glob('/usr/share/fonts/**/*Bold*.ttf', recursive=True))[0]
fo = ImageFont.truetype(f, 34); t = "{etichetta}"
im = Image.new('RGBA', (1920, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
w = d.textlength(t, font=fo); x, y = 1920 - 70 - w - 48, 70
d.rounded_rectangle((x, y, x + w + 48, y + 66), 16, fill=(6, 52, 31, 225)); d.text((x + 24, y + 13), t, font=fo, fill=(255, 255, 255))
im.save("{tag}")''')
    ff('-ss', str(a), '-t', str(d), '-i', src, '-loop', '1', '-t', '6.5', '-i', tag, '-filter_complex',
       f"[0:v]fps=25,scale=1920:1080,setsar=1,fade=in:st=0:d=0.5,fade=out:st={d - 0.6:.2f}:d=0.6[b];"
       f"[1:v]format=rgba,fade=in:st=0.6:d=0.5:alpha=1,fade=out:st=5.8:d=0.6:alpha=1[t];[b][t]overlay=0:0:eof_action=pass[v];"
       f"[0:a]aresample=48000,afade=t=in:d=0.4,afade=t=out:st={d - 0.6:.2f}:d=0.6,loudnorm=I=-16:TP=-1.5:LRA=11[a]",
       '-map', '[v]', '-map', '[a]', *ENC, o)
    return o


parti = [scheda('apertura', 'apertura', 1.2, 'img/sfondo_ospedale.jpg', 0),
         scheda('tne', 'tne', 1.0, 'img/sfondo_ospedale.jpg', 16),
         servizio('serv_tne', f'{P}/pdro-intervista-vullo-aggressione/PDRO_Intervista_Vullo_aggressione_Sant_Antonio.mp4', 0, 135.0,
                  'Servizio di TG Padova · TNE'),
         scheda('richieste', None, 8.6, 'img/sfondo_ingresso.jpg', 25),
         scheda('telenuovo', 'telenuovo', 1.0, 'img/sfondo_ingresso.jpg', 35),
         servizio('serv_telenuovo', f'{P}/pdro-servizio-telenuovo-aggressioni/PDRO_Servizio_Telenuovo_aggressioni_Sant_Antonio.mp4', 0, 151.0,
                  'Servizio di Telenuovo · TgPadova'),
         scheda('chiusura', 'chiusura', 5.0, 'img/sfondo_ospedale.jpg', 45)]
lst = f'{SEG}/lista.txt'; open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parti))
out = f'{D}/PDRO_La_CISL_FP_c_e_aggressioni_Sant_Antonio.mp4'
ff('-f', 'concat', '-safe', '0', '-i', lst, '-c:v', 'libx264', '-preset', 'slow', '-crf', '19', '-pix_fmt', 'yuv420p',
   '-af', 'loudnorm=I=-16:TP=-1.5:LRA=11', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', out)
print('montato', out, dur(out))
