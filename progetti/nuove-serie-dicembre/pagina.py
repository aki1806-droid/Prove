import json, html
S = json.load(open('serie.json'))
E = html.escape
ACC = {1:'#d9a441',3:'#c98b4e',4:'#f0a54a',6:'#e2833a',7:'#5fa8d3',8:'#d8d8d8',9:'#8fb8de',10:'#d2463c'}
tess = ''.join(f'<a class="t" href="#{s["id"]}" style="--a:{ACC[s["n"]]}"><img src="img/{s["n"]:02d}.jpg" alt=""><span><b>{E(s["titolo"])}</b><i>{E(s["sotto"])}</i></span></a>' for s in S)
sez = ''
for s in S:
    pt = ''.join(f'<li><b>{E(t)}</b><span>{E(x)}</span></li>' for t, x in s['puntate'])
    sc = ''.join(f'<li><span class="sn">{i}</span><p>{E(t)}</p></li>' for i, t in enumerate(s['scene'], 1))
    sez += f'''<section id="{s['id']}" class="serie" style="--a:{ACC[s['n']]}">
<div class="testa"><img src="img/{s['n']:02d}.jpg" alt="Copertina di prova: {E(s['titolo'])}">
<div class="info"><h2>{E(s['titolo'])}</h2><p class="sotto">{E(s['sotto'])}</p>
<dl><div><dt>Com'è</dt><dd>{E(s['look'])}</dd></div><div><dt>Voci</dt><dd>{E(s['voce'])}</dd></div><div><dt>Formato</dt><dd>{E(s['formato'])}</dd></div></dl></div></div>
<div class="corpo"><div><h3>Le dieci puntate</h3><ol class="pt">{pt}</ol></div>
<div><h3>Pilota: «{E(s['pilota'])}»</h3><ol class="sc">{sc}</ol><p class="ach"><b>Achille</b> {E(s['achille'])}</p><p class="nota">{E(s['note'])}</p></div></div></section>'''
out = f'''<title>Otto nuove serie</title>
<meta name="claude:viewport-fit-sides" content="cover">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,600;0,700;1,500&family=Inter:wght@400;500;600&display=swap">
<style>
/* VOICE work: una proposta da scegliere, tono da cartellone di stagione
   IDEA il cartellone di una stagione teatrale: otto spettacoli, ognuno con la sua locandina
   PICTURE il mosaico delle otto copertine di prova, poi una locandina grande per serie
   COLOUR fondo inchiostro notte, testo carta, un accento proprio per ogni serie preso dalla sua copertina
   TYPE Cormorant Garamond per i titoli + Inter per il testo
   LAYOUT laptop: titolo sopra, mosaico 4x2; ogni serie locandina+schede, poi puntate e pilota in due colonne. Telefono: tutto in colonna */
:root{{color-scheme:dark;--bg:#101318;--sup:#181c23;--riga:#2a303a;--ink:#eee9df;--mut:#a8a296}}
*{{box-sizing:border-box;min-width:0}}
body{{background:var(--bg);color:var(--ink);font:16px/1.55 Inter,system-ui,sans-serif;margin:0;overflow-x:clip}}
.band{{padding-block:clamp(28px,4vw,56px);padding-left:max(5vw,16px,env(safe-area-inset-left,0px));padding-right:max(5vw,16px,env(safe-area-inset-right,0px))}}
.wrap{{max-width:1240px;margin:0 auto}}
h1{{font:700 clamp(40px,6vw,64px)/1.02 "Cormorant Garamond",Georgia,serif;letter-spacing:-.01em;margin:0 0 10px}}
.lead{{color:var(--mut);max-width:70ch;margin:0 0 26px}}
.mosaico{{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px}}
.t{{position:relative;display:block;color:var(--ink);text-decoration:none;aspect-ratio:16/10;overflow:hidden;border:1px solid var(--riga)}}
.t img{{width:100%;height:100%;object-fit:cover;display:block;transition:transform .4s}}
.t:hover img,.t:focus-visible img{{transform:scale(1.04)}}
.t:focus-visible{{outline:2px solid var(--a)}}
.t span{{position:absolute;inset:auto 0 0 0;padding:28px 12px 10px;background:linear-gradient(transparent,rgba(8,10,14,.92));display:grid;gap:2px}}
.t b{{font:700 21px/1.1 "Cormorant Garamond",Georgia,serif;color:#fff;border-left:3px solid var(--a);padding-left:8px}}
.t i{{font-style:normal;font-size:13px;color:#d6d0c4;line-height:1.35}}
.serie{{border-top:1px solid var(--riga);padding-top:clamp(28px,4vw,48px);margin-top:clamp(28px,4vw,48px);scroll-margin-top:12px}}
.testa{{display:grid;grid-template-columns:minmax(0,1.1fr) minmax(0,1fr);gap:28px;align-items:start}}
.testa img{{width:100%;aspect-ratio:16/10;object-fit:cover;border:1px solid var(--riga)}}
h2{{font:700 clamp(32px,4vw,46px)/1.04 "Cormorant Garamond",Georgia,serif;margin:0;color:var(--a)}}
.sotto{{font:italic 500 21px/1.35 "Cormorant Garamond",Georgia,serif;margin:6px 0 16px}}
dl{{margin:0;display:grid;gap:12px}}
dt{{font-size:13px;font-weight:600;color:var(--a)}}
dd{{margin:2px 0 0;color:var(--ink)}}
.corpo{{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:28px;margin-top:26px}}
h3{{font:700 24px/1.1 "Cormorant Garamond",Georgia,serif;margin:0 0 12px}}
.pt{{list-style:none;margin:0;padding:0;counter-reset:p;display:grid;gap:0}}
.pt li{{counter-increment:p;display:grid;grid-template-columns:2.2em 1fr;column-gap:8px;padding:7px 0;border-bottom:1px solid var(--riga)}}
.pt li::before{{content:counter(p);grid-row:span 2;font:700 20px/1 "Cormorant Garamond",Georgia,serif;color:var(--a)}}
.pt b{{font-weight:600}}
.pt span{{font-size:14px;color:var(--mut)}}
.sc{{list-style:none;margin:0;padding:0;display:grid;gap:10px}}
.sc li{{display:grid;grid-template-columns:1.6em 1fr;gap:10px;background:var(--sup);padding:10px 12px;border:1px solid var(--riga)}}
.sn{{font:700 20px/1.2 "Cormorant Garamond",Georgia,serif;color:var(--a)}}
.sc p{{margin:0}}
.ach{{margin:12px 0 0;padding:12px;border:1px solid var(--a)}}
.ach b{{color:var(--a);margin-right:6px}}
.nota{{color:var(--mut);font-size:14px;margin:12px 0 0}}
.fine{{color:var(--mut);font-size:14px;border-top:1px solid var(--riga);margin-top:48px;padding-top:16px}}
@media(max-width:900px){{.mosaico{{grid-template-columns:repeat(2,minmax(0,1fr))}}.testa,.corpo{{grid-template-columns:1fr}}}}
@media(prefers-reduced-motion:reduce){{.t img{{transition:none}}}}
</style>
<div class="band"><div class="wrap">
<h1>Otto nuove serie</h1>
<p class="lead">Dopo le Leggende di corsia: otto mondi visivi nuovi, ognuno con dieci puntate e il copione del pilota. Le immagini sono copertine di prova, i testi li ho scritti io: correggi, taglia o scegli.</p>
<nav class="mosaico" aria-label="Le otto serie">{tess}</nav>
{sez}
<p class="fine">Per ogni serie da produrre vanno scelti, come sempre: strumento per la voce, account HeyGen (con l'avatar), destinatari (provinciale o solo AOUP) e date su Robin. Nessun fatto contrattuale nei copioni: le regole citate sono di buon senso, i dettagli vanno verificati puntata per puntata.</p>
</div></div>'''
open('index.html', 'w').write(out)
