"""Le mani, pilota: «Le quattro del mattino». Reel 9:16 di 34 s per l'AOUP.
python3 suoni.py                        -> lavoro/audio/ (prima di tutto)
python3 monta.py                        -> output/Le_mani_01_Le_quattro_del_mattino_9x16.mp4
python3 monta.py anteprima t1 t2 ...    -> lavoro/montaggio/anteprima.jpg
Solo mani, mai volti, nessun narratore: suoni veri e nessuna musica fino all'ultima inquadratura.
La frase a schermo la dice Achille fuori campo (Achille nuovo 1, eleven_v4, velocità naturale): come vuole la serie,
qui l'avatar non compare."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/..')
from comune import *

R = os.path.dirname(os.path.abspath(__file__)) + '/'
F = R + 'font/'
SER = lambda s: ImageFont.truetype(F + 'InstrumentSerif-Regular.ttf', s)
SER_I = lambda s: ImageFont.truetype(F + 'InstrumentSerif-Italic.ttf', s)


def JOST(s, peso=500):
    f = ImageFont.truetype(F + 'Jost.ttf', s); f.set_variation_by_axes([peso]); return f


BIANCO, CREMA, ALBA = (250, 247, 240), (238, 228, 212), (246, 196, 170)

T_ACH = 24.0
DUR = 34.0
SC = [(0, 4.4, '1'), (4.4, 9.2, '2'), (9.2, 13.9, '3'), (13.9, 18.4, '4'), (18.4, 23.0, '5'), (23.0, DUR, 'fine')]


def scritta(s, f, col=BIANCO): return testo(s, f, col, alone=(0, 0, 0))


rv = Reel(R, SC, DUR, T_ACH, 'Le_mani_01_Le_quattro_del_mattino_9x16.mp4', musica_db=-7, sfx_db=-60, flash=(0, 0, 0))
el = rv.el

# l'ora, piccola, come un orologio di reparto: è l'unica scritta prima della frase
for a, b, c in SC[:-1]:
    ora = {'1': '04:00', '2': '04:07', '3': '04:21', '4': '04:38', '5': '05:52'}[c]
    el(scritta(ora, JOST(46, 400), CREMA), 540, 1700, a + 0.5, b - 0.1, ing='fade')
el(scritta('LE MANI', JOST(40, 600), CREMA), 540, 1630, 0.5, 4.3, ing='fade')

# FINE 23.0 - DUR: la frase, poi la firma
el(scritta('Alle quattro del mattino', SER_I(86)), 540, 640, T_ACH - 0.1, ing='scrivi')
el(scritta('c’è qualcuno', SER(118)), 540, 770, T_ACH + 1.45, ing='scrivi')
el(scritta('che lavora per te.', SER(118)), 540, 900, T_ACH + 2.3, ing='scrivi')
el(scritta('Noi lavoriamo per lui.', SER_I(92), ALBA), 540, 1090, T_ACH + 3.6, ing='fade')


def firma():
    righe = [testo('CISL FP · Sanità AOUP Padova', JOST(40, 600), BIANCO)]
    for n, t in CONTATTI: righe.append(testo(f'{n}  ·  {t}', JOST(40, 400), CREMA))
    righe.append(testo(MAIL, JOST(40, 500), ALBA))
    return pila(righe, gap=6)
el(logo_su_carta(210, fondo=(250, 246, 238), bordo=None), 540, 1290, T_ACH + 5.0, ing='fade')
el(firma(), 540, 1590, T_ACH + 5.4, ing='fade')
el(scritta(MOTTO, SER_I(46), CREMA), 540, 1830, T_ACH + 5.8, ing='fade')


def fondo_fine():
    M = rv.M
    run('ffmpeg', '-v', 'error', '-y', '-ss', 7.5, '-i', rv.L + 'clip/5.mp4', '-frames:v', 1, '-vf',
        'scale=1098:1920:force_original_aspect_ratio=increase,crop=1080:1920', M + 'f5.png')
    b = Image.open(M + 'f5.png').convert('RGB').filter(ImageFilter.GaussianBlur(16))
    Image.blend(b, Image.new('RGB', (W, H), (14, 16, 28)), 0.45).save(M + 'fondo_fine.png')
rv.fondo_fine = fondo_fine


def audio(**kw_audio):
    """il mix del motore, ma con i picchi (bip, clic) contenuti prima del loudnorm: è un pezzo quasi muto e senza
    limitatore resterebbe a -18 LUFS"""
    rv.audio(**kw_audio); M = rv.M
    run('ffmpeg', '-v', 'error', '-y', '-i', M + 'audio_grezzo.wav', '-af', 'alimiter=limit=0.25:attack=2:release=60:level=false', M + 'audio_lim.wav')
    s = subprocess.run(['ffmpeg', '-i', M + 'audio_lim.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=summary', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    g = {k: re.search(k + r':\s+(-?[\d.]+)', s).group(1) for k in ('Input Integrated', 'Input True Peak', 'Input LRA', 'Input Threshold')}
    run('ffmpeg', '-v', 'error', '-y', '-i', M + 'audio_lim.wav', '-af',
        f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={g['Input Integrated']}:measured_TP={g['Input True Peak']}:measured_LRA={g['Input LRA']}:measured_thresh={g['Input Threshold']}:linear=true",
        '-ar', 48000, M + 'audio.wav')
    return M + 'audio.wav'


def finale(**kw_audio):
    """come quello del motore, ma senza avatar: solo mani"""
    nome = R + 'output/' + rv.nome
    run('ffmpeg', '-v', 'error', '-y', '-i', rv.fondo(colore='eq=contrast=1.02:saturation=0.92'), '-i', rv.grafica(), '-i', audio(**kw_audio),
        '-filter_complex', '[0:v][1:v]overlay=0:0,format=yuv420p[v]', '-map', '[v]', '-map', '2:a', '-t', DUR, '-c:v', 'libx264', '-crf', 18,
        '-preset', 'slow', '-pix_fmt', 'yuv420p', '-r', FPS, '-c:a', 'aac', '-b:a', '192k', '-map_metadata', -1, '-movflags', '+faststart', nome)
    print(nome)
rv.finale = finale

if __name__ == '__main__':
    rv.main(sfx='audio/muto.wav')
