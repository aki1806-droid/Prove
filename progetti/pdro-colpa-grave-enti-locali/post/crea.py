"""Due grafiche 4:5 (1080x1350, esportate a 2x) per i social. python3 crea.py -> post_1.png, post_2.png"""
import os, sys, subprocess
Q = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(Q, '..', 'vademecum')); from crea import strappo, V, VS, R
S = lambda t, cl, px, n: f'<div class="om"><div class="st {cl}" style="font-size:{px}px;{strappo(n, a=.9)}">{t}</div></div>'
LG = '<div class="lg om"><div style="' + strappo(5, a=.9) + '"><img src="../logo.png"></div></div>'
css = f'''@font-face{{font-family:BC;src:url(../font/BarlowCondensed-Bold.ttf)}}@font-face{{font-family:X;src:url(../font/BarlowCondensed-ExtraBold.ttf)}}*{{box-sizing:border-box;margin:0}}body{{width:1080px;height:1350px;position:relative;overflow:hidden;font-family:BC;background-size:cover}}
.om{{filter:drop-shadow(3px 6px 7px rgba(0,20,10,.45));width:max-content}}.st{{padding:.2em .42em .24em;line-height:1.08;width:max-content}}.v{{background:{V};color:#fff}}.r{{background:{R};color:#fff}}.c{{background:#FBF6E9;color:{VS}}}
h1{{font:92px/.95 X;color:#FBF6E9;letter-spacing:-1px;text-shadow:0 4px 26px rgba(0,25,14,.9)}}.a,.b{{position:absolute;left:56px;display:flex;flex-direction:column;gap:12px;align-items:flex-start}}.a{{top:52px}}.b{{bottom:52px}}
.lg{{position:absolute;right:50px;bottom:52px}}.lg>div{{background:#fff;padding:16px 20px}}.lg img{{width:215px;display:block}}'''
doc = {1: ('s3', '50% 58%', f'<div class="a"><h1>Lavori in Comune?<br>Un errore può<br>costarti caro</h1></div><div class="b">{S("Corte dei conti: fino al 30% del danno", "c", 50, 3)}{S("Giudice civile: nessun tetto", "r", 62, 8)}{S("Chiedi la guida gratuita CISL FP", "v", 44, 2)}</div>{LG}'),
       2: ('s11', '50% 100%', f'<div class="a" style="gap:14px"><h1 style="font-size:84px">Polizza colpa grave<br>compresa nella tessera</h1>{S("300.000 € per ogni iscritto", "v", 74, 4)}{S("10 anni di retroattività", "c", 62, 9)}</div><div class="b">{S("Senza franchigia", "c", 46, 6)}{S("Attivala su mag.fpcisl.it", "r", 50, 7)}</div>{LG}')}
for n, (f, pos, h) in doc.items():
    open(os.path.join(Q, f'post_{n}.html'), 'w').write(f'<!doctype html><meta charset="utf-8"><style>{css}</style><body style="background-image:linear-gradient(180deg,rgba(0,32,20,.72) 0,rgba(0,32,20,.35) 32%,rgba(0,32,20,0) 48%),url(../vademecum/foto/{f}.jpg);background-position:{pos}">{h}</body>')
subprocess.run(['node', '-e', "const {chromium}=require('playwright');(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:2});for(const n of [1,2]){await p.goto('file://'+process.argv[1]+'/post_'+n+'.html');await p.evaluate(()=>document.fonts.ready);await p.screenshot({path:process.argv[1]+'/post_'+n+'.png'})}await b.close()})()", Q], check=True)
