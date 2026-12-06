"""Montaggio dei tre video del 22 dicembre: python3 monta.py p1|p2|p3
Scene dal brief (scene.md di ogni pacchetto), tempi dalle parole di audio/parole.json (voce.py)."""
import json, os, subprocess, sys
import grafiche as G
P = '/home/user/Prove/progetti/'
MUS = '/home/user/Prove/progetti/strumenti/eredita22/musica/pianoforte_1.mp3'
X = 0.4          # dissolvenza fra le scene
CODA = 2.0       # ultimi due secondi senza voce

# scena: (parola d'inizio, occorrenza, tipo, parametri, testo a schermo, corsivo)
VIDEO = {
 'p1': dict(dir='ei-p1-l-invito', titolo="L'invito", out='EI_22dic_V1_L_invito_9x16.mp4', scene=[
   ("C'è", 1, 'clip', dict(f='01_tasca'), None, 1),
   ('Era', 1, 'clip', dict(f='02_finestra'), None, 1),
   ('Ero', 1, 'clip', dict(f='03_mani'), 'Ero convinto\ndi essere io il maestro.', 1),
   ('Poi', 1, 'clip', dict(f='03_mani', da=4.0, caldo=1, nero=0.5), 'Poi ho guardato davvero.', 1),
   ('Mentre', 1, 'clip', dict(f='05_cerchio'), 'Mentre credevo di crescerli,\nmi stavano ricrescendo.', 1),
   ('Da', 1, 'libro', {}, None, 1),
   ('Lo', 1, 'cartello', {}, None, 0),
   ("L'ingresso", 1, 'clip', dict(f='08_sedie'), 'Ingresso gratuito su prenotazione', 0),
   ('Prima', 1, 'chiusura', {}, 'Prima dei regali,\nle eredità.', 1)]),
 'p2': dict(dir='ei-p2-il-sasso-in-tasca', titolo='Il sasso in tasca', out='EI_22dic_V2_Il_sasso_in_tasca_9x16.mp4', musica_da=('tieni,', 1), scene=[
   ("C'è", 1, 'clip', dict(f='01_giacca'), "C'è un sasso nella tasca destra\ndella mia giacca.", 1),
   ('Lo', 1, 'clip', dict(f='02_risacca'), None, 1),
   ('Me', 1, 'clip', dict(f='03_dono'), 'Tieni, papà. È bellissimo.', 1),
   ('Non', 1, 'clip', dict(f='04_pugno'), None, 1),
   ('Perché', 1, 'clip', dict(f='05_piedi'), 'Il punto è il tempo\nche ha impiegato a trovarlo.', 1),
   ('Io', 1, 'clip', dict(f='06_telo'), None, 1),
   ('Di', 1, 'libro', {}, 'Eredità Invisibili · su Amazon e in libreria', 0),
   ('Martedì', 1, 'cartello', {}, None, 0),
   ('I', 1, 'chiusura', {}, 'I maestri più grandi\nnon arrivano ancora\nall\'altezza del cuore.', 1)]),
 'p3': dict(dir='ei-p3-domani', titolo='Domani', out='EI_22dic_V3_Domani_9x16.mp4', scene=[
   ('Domani.', 1, 'notte', dict(t='Domani.'), None, 1),
   ('Alle', 1, 'cartello', {}, None, 0),
   ('Ci', 1, 'tre', dict(f=['03a_piano', '03b_leggio', '03c_sedie']), None, 1),
   ('Se', 1, 'clip', dict(f='04_sala'), 'Ingresso gratuito su prenotazione', 0),
   ('Io', 1, 'chiusura', {}, 'Io sarò quello emozionato.', 1)]),
}


def run(*a):
    subprocess.run([str(x) for x in a], check=True)


def durata(f):
    return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f], capture_output=True, text=True).stdout)


def main(k):
    V = VIDEO[k]; D = P + V['dir'] + '/'; M = D + 'montaggio/'; os.makedirs(M, exist_ok=True)
    W = json.load(open(D + 'audio/parole.json')); voce = durata(D + 'audio/voce.wav')

    def t_parola(w, n):
        c = 0
        for x in W:
            if x['w'] == w:
                c += 1
                if c == n: return x['s']
        raise SystemExit(f'parola non trovata: {w} {n}')
    T = [0.0] + [max(0, t_parola(w, n) - 0.12) for w, n, *_ in V['scene'][1:]]
    FINE = voce + CODA; T.append(FINE)
    segs = []
    for i, (w, n, tipo, par, testo, cors) in enumerate(V['scene']):
        d = T[i + 1] - T[i] + (1.0 if i < len(V['scene']) - 1 else 0)
        out = f'{M}s{i:02d}.mp4'; segs.append((out, d, par.get('nero')))
        vf = []
        if tipo == 'clip':
            f = D + 'clip/' + par['f'] + '.mp4'; da = par.get('da', 0); cd = durata(f) - da
            sp = max(0.6, min(1.0, cd / d))      # rallenta se la clip è corta, poi tiene l'ultimo fotogramma
            src = ['-ss', f'{da:.2f}', '-i', f]
            vf.append(f'setpts=PTS/{sp:.4f},tpad=stop_mode=clone:stop_duration=10')
            if par.get('caldo'): vf.append('colorbalance=rs=0.10:gs=0.03:bs=-0.10:rm=0.06:bm=-0.06,eq=brightness=0.04:saturation=1.08')
        elif tipo == 'tre':
            fs = [D + 'clip/' + x + '.mp4' for x in par['f']]; parte = d / 3
            run('ffmpeg', '-nostdin', '-v', 'error', '-y', *sum([['-t', f'{parte + 0.01:.3f}', '-i', x] for x in fs], []), '-filter_complex',
                ''.join(f'[{j}:v]setpts=PTS-STARTPTS,fps=30[v{j}];' for j in range(3)) + '[v0][v1][v2]concat=n=3:v=1[o]', '-map', '[o]', '-c:v', 'libx264', '-crf', '16', M + 'tre.mp4')
            src = ['-i', M + 'tre.mp4']; vf.append('tpad=stop_mode=clone:stop_duration=10')
        else:
            png = f'{M}g{i:02d}.png'
            if tipo == 'cartello': G.cartello(png)
            elif tipo == 'notte': G.testo_su_notte(par['t'], png)
            elif tipo == 'libro': G.libro_sul_tavolo(P + 'ei-p1-l-invito/immagini/06_tavolo.png', png)
            if tipo == 'chiusura':
                cop = f'{M}cop.png'; cy, _ = G.chiusura(testo, png, cop); testo = None
                n = int(d * 30)
                fc = (f"[0:v]fps=30[b];[1:v]scale=w='480*(1+0.06*t/{d:.3f})':h=-1:eval=frame[c];"
                      f"[b][c]overlay=x='(W-w)/2':y='{cy}-h/2':eval=frame,fade=in:st=0:d=0.6[o]")
                run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-loop', '1', '-t', f'{d:.3f}', '-i', png, '-loop', '1', '-t', f'{d:.3f}', '-i', cop,
                    '-filter_complex', fc, '-map', '[o]', '-r', 30, '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out)
                continue
            src = ['-loop', '1', '-i', png]
            z = '0.0006' if tipo == 'libro' else '0.00025'
            vf.append(f"scale=2160:-1,zoompan=z='1+{z}*on':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30")
        vf.append('fps=30,format=yuv420p')
        if testo:
            tp = f'{M}t{i:02d}.png'; G.testo_png(testo, tp, corsivo=bool(cors))
            fc = f"[0:v]{','.join(vf)}[b];[1:v]format=rgba,fade=in:st=0.3:d=0.7:alpha=1[t];[b][t]overlay=0:0[o]"
            run('ffmpeg', '-nostdin', '-v', 'error', '-y', *src, '-loop', '1', '-i', tp, '-t', f'{d:.3f}', '-filter_complex', fc, '-map', '[o]',
                '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out)
        else:
            run('ffmpeg', '-nostdin', '-v', 'error', '-y', *src, '-t', f'{d:.3f}', '-vf', ','.join(vf), '-c:v', 'libx264', '-crf', '16', '-pix_fmt', 'yuv420p', out)
    # catena di dissolvenze: la transizione i→i+1 comincia al tempo T[i+1]; dove il brief vuole il buio, fadeblack
    ins = sum([['-i', s[0]] for s in segs], []); fc = ''; prev = '[0:v]'
    for i in range(1, len(segs)):
        nero = segs[i][2]
        tr, dur = ('fadeblack', nero * 2) if nero else ('fade', X)
        off = T[i] - nero if nero else T[i]
        fc += f"{prev}[{i}:v]xfade=transition={tr}:duration={dur:.3f}:offset={off:.3f}[x{i}];"; prev = f'[x{i}]'
    fc += f"{prev}trim=0:{FINE:.3f},fade=in:st=0:d=0.5[v]"
    # audio: voce + pianoforte almeno 18 dB sotto, che sale un poco solo nei due secondi finali senza voce
    md = V.get('musica_da'); m0 = max(0, t_parola(*md) - 0.6) if md else 0.0
    fa = (f"[{len(segs)}:a]aformat=sample_rates=48000:channel_layouts=stereo[vo];"
          f"[{len(segs) + 1}:a]atrim=start=0.9,asetpts=PTS-STARTPTS,volume=-20.7dB,"
          f"volume='if(lt(t,{voce:.2f}),1,1+1.5*min(1,(t-{voce:.2f})/0.8))':eval=frame,"
          f"afade=in:st=0:d={1.5 if md else 1.0},afade=out:st={FINE - 1.6:.2f}:d=1.6,adelay={int(m0 * 1000)}|{int(m0 * 1000)},"
          f"aformat=sample_rates=48000:channel_layouts=stereo[mu];"
          f"[vo][mu]amix=inputs=2:normalize=0:duration=longest,atrim=0:{FINE:.3f}[a]")
    tmp = M + 'mix.mp4'
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-i', D + 'audio/voce.wav', '-i', MUS, '-filter_complex', fc + ';' + fa,
        '-map', '[v]', '-map', '[a]', '-c:v', 'libx264', '-crf', '18', '-preset', 'slow', '-pix_fmt', 'yuv420p', '-c:a', 'pcm_s16le', '-ar', 48000, M + 'mix.mov')
    # livello finale -14 LUFS (due passate), metadati vuoti salvo titolo e autore
    r = subprocess.run(['ffmpeg', '-nostdin', '-i', M + 'mix.mov', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'],
                       capture_output=True, text=True).stderr
    j = json.loads(r[r.rindex('{'):r.rindex('}') + 1])
    ln = (f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:"
          f"measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true")
    out = D + V['out']
    run('ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', M + 'mix.mov', '-map_metadata', '-1', '-map_chapters', '-1', '-fflags', '+bitexact',
        '-c:v', 'copy', '-af', ln, '-c:a', 'aac', '-b:a', '192k', '-ar', 48000, '-metadata', f'title=Eredità Invisibili · {V["titolo"]}',
        '-metadata', 'artist=Achille Pagliaro', '-metadata', 'author=Achille Pagliaro', '-movflags', '+faststart', out)
    print(out, round(durata(out), 2), 's', 'scene', [round(t, 2) for t in T])


if __name__ == '__main__':
    for k in sys.argv[1:]: main(k)
