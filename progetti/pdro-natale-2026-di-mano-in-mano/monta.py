"""«Di mano in mano», Natale 2026, CISL FP per tutta la sanità, voce Luca. python3 monta.py prepara | anteprima t.. | (niente) | audio | largo"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
Q = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [Q, os.path.join(Q, '..', 'strumenti')]
from cinema import Film, ease, W, H
from professioni import P
O = (246, 214, 150); DUR = 131; R0, R1 = 104.6, 121.8  # titoli: tutte le professioni
S = [(0, 's1', 'Infermieri'), (9.6, 's2', 'Personale amministrativo'), (12.8, 's3', 'Operatori tecnici'), (16.8, 's4', 'Medici'), (20.0, 's5', 'Operatori socio sanitari'), (24.0, 's6', 'Tecnici di laboratorio biomedico'), (29.8, 's7', 'Biologi'),
     (32.6, 's8', 'Tecnici di radiologia medica'), (35.4, 's9', 'Fisici sanitari'), (38.2, 's10', 'Farmacisti'), (41.5, 's11', 'Dietisti'), (44.7, 's12', 'Fisioterapisti'), (48.0, 's13', 'Logopedisti'), (50.8, 's14', 'Igienisti dentali'), (53.6, 's15', 'Psicologi'),
     (57.2, 's16', 'Tecnici della riabilitazione\npsichiatrica'), (62.3, 's17', 'Educatori professionali'), (65.8, 's18', 'Assistenti sociali'), (70.2, 's19', 'Assistenti sanitari'), (73.6, 's20', 'Tecnici della prevenzione,\nvigilanza e ispezione'),
     (77.8, 's21', 'Dirigenti professionali,\ntecnici e amministrativi'), (83.4, 's22', 'Ostetriche'), (88.9, 's24', None), (97.0, 's25', None), (101.2, 's23', None), (121.4, 's23w', None)]  # s23w: la stessa immagine, larga, ferma
# clip s6 tagliata a 3,45 s: dopo, la goccia esce dalla provetta
CLIP = {n for n in ('s1', 's5', 's6', 's12', 's16', 's17', 's18', 's22', 's23') if os.path.exists(os.path.join(Q, 'clip', n + '.mp4'))}
SCENE = [{'t': t, ('clip' if n in CLIP else 'img'): n.rstrip('w'), 'z': (1.02, 1.12) if n[:3] == 's23' else (1.10, 1.18) if n not in CLIP else (1.10, 1.14), 'c': (.5, .5) if n[:3] == 's23' else (.5, .42)} for t, n, _ in S]
TESTI = [dict(s='Di mano in mano', px=132, y=150, da=.9, a=5.9)]
for i, (t, n, e) in enumerate(S):
    if e: TESTI.append(dict(s=e, px=80, it=True, w=700, y=1430, col=(255, 236, 196), su=.6, da=6.6 if i == 0 else t + .35, a=S[i + 1][0] + .35))
TESTI += [dict(s='Buon Natale', px=164, y=66, da=122.0), dict(s='a tutte le mani della sanità', px=84, it=True, y=236, col=O, da=123.5), dict(logo=1, y=450, da=125.4, largo=270)]
VOCE = [(0, 3.95, 2.4), (4.36, 6.4, 7.0), (7.70, 9.6, 10.0), (10.52, 13.65, 13.2), (14.50, 16.5, 17.1), (17.33, 20.12, 20.4), (21.07, 23.9, 24.6), (24.69, 25.68, 28.1), (26.33, 27.3, 30.3), (28.03, 29.27, 33.1), (29.55, 31.1, 35.8), (31.97, 34.22, 38.6), (34.72, 36.75, 41.9), (37.47, 38.95, 45.2), (39.41, 40.25, 48.7), (40.74, 41.75, 51.4),
        (42.78, 45.15, 54.0), (45.97, 50.32, 57.6), (50.69, 52.67, 62.8), (53.49, 56.7, 66.2), (57.2, 59.5, 70.6), (60.03, 63.0, 74.0), (63.87, 68.28, 78.2), (69.24, 73.1, 83.9), (74.05, 76.15, 89.4), (76.65, 80.98, 92.1), (81.63, 84.38, 97.5), (85.24, 87.46, 102.0), (87.95, 88.88, 122.2), (89.7, 92.05, 125.8)]
class Coro(Film):
    """aggiunge i titoli con tutte le professioni, che salgono come scintille sopra la candela"""
    def rullo(s):
        if 'rullo' not in s.c:
            f = s.font(50, False, 600); d = ImageDraw.Draw(Image.new('L', (9, 9))); righe, r = [], ''
            for p in P:
                q = r + '  ·  ' + p if r else p
                if d.textlength(q, font=f) > 930: righe.append(r); r = p
                else: r = q
            righe.append(r); h = 82; im = Image.new('RGBA', (W, h * len(righe) + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
            for j, r in enumerate(righe):
                x = (W - d.textlength(r, font=f)) / 2
                for k, p in enumerate(r.split('  ·  ')):
                    if k: d.text((x, j * h + 10), '  ·  ', font=f, fill=O); x += d.textlength('  ·  ', font=f)
                    d.text((x, j * h + 10), p, font=f, fill=(255, 250, 240)); x += d.textlength(p, font=f)
            a = im.getchannel('A').filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(255, int(v * 1.7))); o = Image.new('RGBA', im.size); o.putalpha(a); o.alpha_composite(im)
            s.c['rullo'] = o; y = np.arange(H); s.c['sfuma'] = np.float32(np.clip((y - 150) / 170, 0, 1) * np.clip((1640 - y) / 190, 0, 1))[:, None]
        return s.c['rullo']
    def quadro(s, i, t):
        im = super().quadro(i, t)
        if not S[i][2]: return im
        if 'fascia' not in s.c: s.c['fascia'] = Image.fromarray(np.uint8(np.repeat(np.clip((np.arange(H) - 1220) / 330, 0, 1)[:, None] ** 1.2 * 175, W, 1)))
        im = im.copy(); im.paste((4, 8, 18), (0, 0), s.c['fascia']); return im
    def fr(s, t):
        L = super().fr(t)
        if R0 - .5 < t < R1 + .5:
            im = s.rullo(); v = ease((t - R0 + .5) / 1.2) * ease((R1 + .5 - t) / 1.0); L = Image.blend(L, Image.new('RGB', (W, H)), .45 * v)
            y = 1640 - (t - R0) / (R1 - R0) * (im.height + 1640 - 150); M = Image.new('RGBA', (W, H), (0, 0, 0, 0)); M.paste(im, (0, int(round(y))))
            a = np.asarray(M.getchannel('A'), np.float32) * s.c['sfuma']; L.paste(M.convert('RGB'), (0, 0), Image.fromarray(np.uint8(a)))
        return L
F = Coro(Q, DUR, SCENE, TESTI, neve=lambda t: .5 * min(1, max(0, (t - 97) / 3)), logo='logo.webp')
if __name__ == '__main__': F.main(VOCE, 'm.mp3', "if(lt(t,7),0.95,if(lt(t,88),0.66,if(lt(t,104),0.74,if(lt(t,122),1.05,0.85))))", 'Di_mano_in_mano')
