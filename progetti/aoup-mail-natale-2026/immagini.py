"""Immagini e GIF della mail di auguri AOUP (tutto locale, dalle immagini dei film di Natale: nessun costo)."""
import subprocess, os, random, math, sys, shutil
from PIL import Image, ImageDraw, ImageFont, ImageFilter
B = '..'; T = f'{B}/pdro-natale-2026-il-posto-a-tavola'; FI = f'{B}/pdro-natale-2026-la-finestra-accesa/img'; NO = f'{B}/pdro-natale-2026-il-tuo-nome/img'
FD = f'{B}/ap-natale-2026-le-tacche-sulla-porta/font'
fonts = os.listdir(FD)
REG = f'{FD}/' + next(f for f in fonts if 'talic' not in f); ITA = f'{FD}/' + next(f for f in fonts if 'talic' in f)
TMP = '/tmp/claude-0/s/782035574644/scratchpad/mailtmp'
def ft(p, s, w=600):
    f = ImageFont.truetype(p, s)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
def cover(im, W, H, cx=.5, cy=.5, z=1.0):
    s = max(W/im.width, H/im.height)*z; im = im.resize((round(im.width*s), round(im.height*s)), Image.LANCZOS)
    x, y = int((im.width-W)*cx), int((im.height-H)*cy); return im.crop((x, y, x+W, y+H))
def gif(fr, nome, fps, col=160):
    d = f'{TMP}/{nome}'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for i, f in enumerate(fr): f.save(f'{d}/{i:03d}.png')
    subprocess.run(['ffmpeg','-v','error','-y','-framerate',str(fps),'-i',f'{d}/%03d.png','-lavfi',f'split[a][b];[a]palettegen=max_colors={col}:stats_mode=full[p];[b][p]paletteuse=dither=bayer:bayer_scale=4','-loop','0',f'img/{nome}.gif'], check=True)
    shutil.rmtree(d); print(nome, os.path.getsize(f'img/{nome}.gif')//1024, 'KB')
def fiocchi(n, W, H, N, seed=3):
    r = random.Random(seed)
    return [(r.uniform(0,W), r.uniform(0,H), r.choice([1.2,1.6,2.1,2.8]), r.uniform(0,6.28), r.uniform(4,12), r.randint(130,235)) for _ in range(n)]
def neve(im, fl, k, N):
    W, H = im.size; o = Image.new('RGBA', (W*2, H*2), (0,0,0,0)); d = ImageDraw.Draw(o)
    for x, y, r, f, a, al in fl:
        yy = (y + H*k/N) % H; xx = (x + a*math.sin(2*math.pi*k/N + f)) % W
        d.ellipse([2*(xx-r), 2*(yy-r), 2*(xx+r), 2*(yy+r)], fill=(255,255,255,al))
    return Image.alpha_composite(im.convert('RGBA'), o.resize((W,H), Image.LANCZOS)).convert('RGB')
def scritta(d, y, t, f, col, W):
    d.text((W/2, y), t, font=f, fill=col, anchor='mm')
def velo(im, y0, y1, a0, a1, col=(4,20,16)):
    o = Image.new('RGBA', im.size, (0,0,0,0)); d = ImageDraw.Draw(o)
    for y in range(y0, y1): d.line([(0,y),(im.width,y)], fill=col+(int(a0+(a1-a0)*(y-y0)/(y1-y0)),))
    return Image.alpha_composite(im.convert('RGBA'), o).convert('RGB')

def hero():
    W, H, N = 600, 760, 24
    b = cover(Image.open(f'{T}/img/s8.png').convert('RGB'), W, H, .5, .30); b = velo(b, 0, 330, 150, 0)
    d = ImageDraw.Draw(b)
    scritta(d, 108, 'Buon Natale', ft(REG, 100), (255,255,255), W)
    scritta(d, 184, 'a chi c’è sempre', ft(ITA, 46), (246,214,150), W)
    fl = fiocchi(70, W, H, N); gif([neve(b, fl, k, N) for k in range(N)], 'hero', 10, 128)
def play(im, k=0, N=1):
    d = ImageDraw.Draw(im, 'RGBA'); cx, cy = im.width/2, im.height/2; p = .5-.5*math.cos(2*math.pi*k/N)
    R = 46; a = R+4+16*p; d.ellipse([cx-a,cy-a,cx+a,cy+a], outline=(255,255,255,int(210*(1-p))), width=3)
    d.ellipse([cx-R,cy-R,cx+R,cy+R], fill=(216,0,39,240)); d.polygon([(cx-14,cy-22),(cx-14,cy+22),(cx+24,cy)], fill='white'); return im
def piatto():
    d = f'{TMP}/p'; shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    subprocess.run(['ffmpeg','-v','error','-y','-ss','10','-t','2.4','-i',f'{T}/output/Il_posto_a_tavola_9x16.mp4','-vf','fps=5,crop=1080:972:0:300,scale=520:468,hqdn3d=3',f'{d}/%02d.png'], check=True)
    f = sorted(os.listdir(d)); n = len(f); gif([play(Image.open(f'{d}/{x}').convert('RGB'), k*2 % n, n) for k, x in enumerate(f)], 'piatto', 6, 72)
def finestre():
    W, H = 600, 480; a = cover(Image.open(f'{FI}/s10.png').convert('RGB'), W, H, .5, .55)
    # si accendono: maschera delle parti calde e luminose, rivelata dal centro verso l'esterno
    g = a.convert('L'); m = Image.new('L', (W,H), 0); mp = m.load(); px = a.load()
    for y in range(H):
        for x in range(W):
            r,_,bl = px[x,y]
            if r > 52 and r > bl*1.02: mp[x,y] = 255
    m = m.filter(ImageFilter.MaxFilter(7)).filter(ImageFilter.GaussianBlur(2))
    spento = Image.merge('RGB', [g.point(lambda v, k=k, c=c: int(c+v*k)) for k, c in ((.10,14),(.14,22),(.22,42))])
    buio = Image.composite(spento, a, m); N = 12; fr = []
    for k in range(N+1):
        R = k/N*W*.62; c = Image.new('L',(W,H),0); ImageDraw.Draw(c).ellipse([W/2-R,H*.42-R,W/2+R,H*.42+R], fill=255)
        fr.append(Image.composite(a, buio, c.filter(ImageFilter.GaussianBlur(6))))
    gif([fr[0]]*3 + fr + [fr[-1]]*14, 'finestre', 7, 128)
def foto():
    for n, s, cy in (('carrelli',f'{FI}/s2.png',.12),('accoglienza',f'{FI}/s3.png',.2),('radiologia',f'{FI}/s4.png',.2),('laboratorio',f'{FI}/s5.png',.15),('fisio',f'{FI}/s6.png',.3),
                     ('oss',f'{FI}/s7.png',.12),('nascita',f'{T}/img/s5.png',.35),('mano',f'{T}/img/s2.png',.25)):
        cover(Image.open(s).convert('RGB'), 540, 540, .5, cy).save(f'img/{n}.jpg', quality=84, optimize=True)
def chiusura():
    W, H, N = 600, 500, 24; b = cover(Image.open(f'{FI}/s9.png').convert('RGB'), W, H, .5, .45)
    fl = fiocchi(60, W, H, N, 8); gif([neve(b, fl, k, N) for k in range(N)], 'bimbo', 10, 128)
if __name__ == '__main__': os.makedirs(TMP, exist_ok=True); globals()[sys.argv[1]]()
